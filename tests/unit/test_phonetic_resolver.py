"""Unit tests for PhoneticResolver (QA_TEST_PLAN section 10.4).

Covers TC-PHON-001 .. TC-PHON-004, plus TC-PHON-005 .. TC-PHON-007 (timing and
duration validation; approved 2026-12-08).

TDD status: GREEN. PhoneticResolver is implemented in
src/svs/phonetics/resolver.py and all tests pass.

Interface (TDD section 15.2, CD sections 2 and 7, SPV_Spec sections 3 and 6):

    svs.domain.phonetic_event.PhoneticEvent   frozen dataclass (CD section 2):
        syllable, onset, vowel, ending, duration_seconds,
        onset_duration_seconds=0.0, ending_duration_seconds=0.0
    svs.phonetics.resolver.PhoneticResolver
        resolve(solfege: SolfegeResult, duration_seconds: float) -> PhoneticEvent
    svs.domain.errors.PhoneticResolutionError, InvalidDurationError (CD section 3)

Canonical decomposition (SPV_Spec 3.2): Do d+o, Re r+e, Mi m+i, Fa f+a,
Sol s+o+l, La l+a, Ti t+i.

ASSUMPTIONS needing Grace/Tim confirmation:
  - Module paths above (specs name the class and the `phonetics/` package, not
    modules).
  - An unsupported syllable (including wrong case such as "sol"), or an
    argument that is not a SolfegeResult, raises PhoneticResolutionError.
  - A duration that is not a positive finite real number (bool excluded)
    raises InvalidDurationError (SRS-ERR-002).
  - TC-PHON-005 to 007 and the contract in TDD 15.2.1 were approved by the
    Product Owner on 2026-12-08.
"""

import dataclasses
import math

import pytest

from svs.domain.errors import (
    InvalidDurationError,
    PhoneticResolutionError,
    SVSError,
    ValidationError,
)
from svs.domain.note_parser import NoteParser
from svs.domain.phonetic_event import PhoneticEvent
from svs.domain.solfege_result import SolfegeResult
from svs.phonetics.resolver import PhoneticResolver
from svs.solfege.mapper import FixedDoMapper

# syllable -> (onset, vowel, ending)  (SPV_Spec 3.2, QA plan 8.3)
DECOMPOSITION = {
    "Do": ("d", "o", None),
    "Re": ("r", "e", None),
    "Mi": ("m", "i", None),
    "Fa": ("f", "a", None),
    "Sol": ("s", "o", "l"),
    "La": ("l", "a", None),
    "Ti": ("t", "i", None),
}
PITCH_CLASS = {"Do": "C", "Re": "D", "Mi": "E", "Fa": "F", "Sol": "G", "La": "A", "Ti": "B"}
CONSONANTS = {"d", "r", "m", "f", "s", "l", "t"}
VOWELS = {"a", "e", "i", "o"}
ABS_TOL = 1e-9


def solfege(syllable: str) -> SolfegeResult:
    return SolfegeResult(
        syllable=syllable,
        source_pitch_class=PITCH_CLASS.get(syllable, "C"),
        mapping_mode="fixed_do",
    )


@pytest.fixture
def resolver() -> PhoneticResolver:
    return PhoneticResolver()


# --------------------------------------------------------------------------
# TC-PHON-001 - Verify Do Phonetic Decomposition
# --------------------------------------------------------------------------
def test_phon_001_do_decomposition(resolver):
    event = resolver.resolve(solfege("Do"), 1.0)

    assert isinstance(event, PhoneticEvent)
    assert event.syllable == "Do"
    assert event.onset == "d"
    assert event.vowel == "o"
    assert event.ending is None


def test_phon_001_sequence_is_ordered_onset_vowel(resolver):
    event = resolver.resolve(solfege("Do"), 1.0)

    sequence = [p for p in (event.onset, event.vowel, event.ending) if p is not None]
    assert sequence == ["d", "o"]


# --------------------------------------------------------------------------
# TC-PHON-002 - Verify Complete Solfege Phonetic Mapping
# --------------------------------------------------------------------------
@pytest.mark.parametrize("syllable, parts", list(DECOMPOSITION.items()))
def test_phon_002_complete_mapping(resolver, syllable, parts):
    onset, vowel, ending = parts
    event = resolver.resolve(solfege(syllable), 1.0)

    assert event.syllable == syllable
    assert event.onset == onset
    assert event.vowel == vowel
    assert event.ending == ending


def test_phon_002_sol_is_the_only_closed_syllable(resolver):
    closed = [s for s in DECOMPOSITION if resolver.resolve(solfege(s), 1.0).ending is not None]

    assert closed == ["Sol"]


def test_phon_002_vowel_assignments_match_spec(resolver):
    vowels = {s: resolver.resolve(solfege(s), 1.0).vowel for s in DECOMPOSITION}

    assert vowels == {"Do": "o", "Re": "e", "Mi": "i", "Fa": "a", "Sol": "o", "La": "a", "Ti": "i"}


# --------------------------------------------------------------------------
# TC-PHON-003 - Verify Unsupported Syllable Handling
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["Xx", "", "Di", "Ra", "sol", "DO", "Do ", "Doh", "C"])
def test_phon_003_unsupported_syllable_rejected(resolver, bad):
    with pytest.raises(PhoneticResolutionError) as excinfo:
        resolver.resolve(solfege(bad), 1.0)

    # The error identifies the offending syllable.
    assert repr(bad) in str(excinfo.value) or bad in str(excinfo.value)


@pytest.mark.parametrize("bad", [None, "Do", 60, {"syllable": "Do"}])
def test_phon_003_non_solfege_result_rejected(resolver, bad):
    with pytest.raises(PhoneticResolutionError):
        resolver.resolve(bad, 1.0)  # type: ignore[arg-type]


def test_phon_003_error_belongs_to_documented_tree():
    assert issubclass(PhoneticResolutionError, SVSError)


def test_phon_003_resolver_remains_operational_after_error(resolver):
    with pytest.raises(PhoneticResolutionError):
        resolver.resolve(solfege("Xx"), 1.0)

    assert resolver.resolve(solfege("Do"), 1.0).vowel == "o"


# --------------------------------------------------------------------------
# TC-PHON-004 - Verify Phonetic Sequence Integrity
# --------------------------------------------------------------------------
@pytest.mark.parametrize("syllable, parts", list(DECOMPOSITION.items()))
def test_phon_004_sequence_integrity(resolver, syllable, parts):
    event = resolver.resolve(solfege(syllable), 1.0)
    sequence = [p for p in (event.onset, event.vowel, event.ending) if p is not None]

    assert len(sequence) == (3 if parts[2] else 2)
    assert event.vowel in VOWELS
    assert event.onset in CONSONANTS
    assert event.ending is None or event.ending in CONSONANTS
    # Order: onset, vowel, then ending; nothing duplicated or omitted.
    assert sequence == [p for p in parts if p is not None]


def test_phon_004_every_inventory_member_is_used(resolver):
    events = [resolver.resolve(solfege(s), 1.0) for s in DECOMPOSITION]
    used_consonants = {p for e in events for p in (e.onset, e.ending) if p}

    assert used_consonants == CONSONANTS
    assert {e.vowel for e in events} == VOWELS


def test_phon_004_event_is_immutable_and_echoes_inputs(resolver):
    event = resolver.resolve(solfege("Mi"), 0.75)

    assert event.duration_seconds == 0.75
    with pytest.raises(dataclasses.FrozenInstanceError):
        event.vowel = "a"  # type: ignore[misc]


def test_phon_004_resolver_is_stateless(resolver):
    first = resolver.resolve(solfege("Sol"), 1.0)
    resolver.resolve(solfege("Do"), 0.1)

    assert resolver.resolve(solfege("Sol"), 1.0) == first


def test_phon_004_works_with_mapper_output(resolver):
    note = NoteParser().parse("G4")
    event = resolver.resolve(FixedDoMapper().map(note), 1.0)

    assert (event.onset, event.vowel, event.ending) == ("s", "o", "l")


# --------------------------------------------------------------------------
# TC-PHON-005 / TC-PHON-006 - timing allocation (CD section 7)
# --------------------------------------------------------------------------
def _durations(resolver, syllable, total):
    e = resolver.resolve(solfege(syllable), total)
    vowel = e.duration_seconds - e.onset_duration_seconds - e.ending_duration_seconds
    return e.onset_duration_seconds, vowel, e.ending_duration_seconds


@pytest.mark.parametrize(
    "syllable, total, expected",
    [
        ("Sol", 1.0, (0.080, 0.840, 0.080)),  # CD section 7 worked example
        ("Do", 0.5, (0.020, 0.480, 0.0)),  # CD section 7 worked example
        ("Sol", 0.25, (0.020, 0.210, 0.020)),  # CD section 7 worked example
    ],
)
def test_phon_005_worked_examples(resolver, syllable, total, expected):
    assert _durations(resolver, syllable, total) == pytest.approx(expected, abs=ABS_TOL)


@pytest.mark.parametrize(
    "syllable, onset_pct, onset_min, onset_max",
    [
        ("Do", 0.04, 0.010, 0.040),  # transient
        ("Ti", 0.04, 0.010, 0.040),  # transient
        ("Fa", 0.08, 0.020, 0.080),  # noise-based
        ("Sol", 0.08, 0.020, 0.080),  # noise-based
        ("Mi", 0.06, 0.020, 0.060),  # nasal
        ("La", 0.08, 0.015, 0.080),  # resonant
        ("Re", 0.06, 0.015, 0.060),  # modulated
    ],
)
def test_phon_005_onset_follows_category_formula(
    resolver, syllable, onset_pct, onset_min, onset_max
):
    # Mid-range duration (no clamping) and a long duration (max clamp).
    mid = resolver.resolve(solfege(syllable), 0.5).onset_duration_seconds
    unclamped = onset_pct * 0.5
    assert mid == pytest.approx(min(max(unclamped, onset_min), onset_max), abs=ABS_TOL)

    long = resolver.resolve(solfege(syllable), 100.0).onset_duration_seconds
    assert long == pytest.approx(onset_max, abs=ABS_TOL)


def test_phon_005_sol_ending_uses_resonant_l_category(resolver):
    # l: 8%, min 15 ms, max 80 ms.
    assert resolver.resolve(solfege("Sol"), 0.1).ending_duration_seconds == pytest.approx(
        0.015, abs=ABS_TOL
    )
    assert resolver.resolve(solfege("Sol"), 100.0).ending_duration_seconds == pytest.approx(
        0.080, abs=ABS_TOL
    )


def test_phon_006_short_note_fallback_scales_proportionally(resolver):
    # Sol at 50 ms: onset 20 ms + ending 15 ms = 35 ms > 40% of 50 ms (20 ms),
    # so both scale to sum 20 ms, keeping the 20:15 ratio.
    onset, vowel, ending = _durations(resolver, "Sol", 0.05)

    assert onset + ending == pytest.approx(0.4 * 0.05, abs=ABS_TOL)
    assert onset / ending == pytest.approx(20 / 15, abs=1e-6)
    assert vowel == pytest.approx(0.6 * 0.05, abs=ABS_TOL)


def test_phon_006_short_note_fallback_single_consonant(resolver):
    # Do at 20 ms: onset clamps up to 10 ms > 40% of 20 ms (8 ms) -> 8 ms.
    onset, vowel, ending = _durations(resolver, "Do", 0.02)

    assert (onset, ending) == pytest.approx((0.008, 0.0), abs=ABS_TOL)
    assert vowel == pytest.approx(0.012, abs=ABS_TOL)


@pytest.mark.parametrize("syllable", list(DECOMPOSITION))
@pytest.mark.parametrize("total", [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 4.0])
def test_phon_006_timing_invariants(resolver, syllable, total):
    e = resolver.resolve(solfege(syllable), total)
    vowel = total - e.onset_duration_seconds - e.ending_duration_seconds

    assert e.onset_duration_seconds >= 0
    assert e.ending_duration_seconds >= 0
    assert e.onset_duration_seconds + e.ending_duration_seconds <= 0.4 * total + ABS_TOL
    assert vowel >= 0.6 * total - ABS_TOL  # the vowel always dominates
    assert (e.ending is None) == (e.ending_duration_seconds == 0.0)


# --------------------------------------------------------------------------
# TC-PHON-007 - duration validation (SRS-ERR-002)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "bad",
    [0, 0.0, -1.0, -0.001, math.nan, math.inf, -math.inf, "1.0", None, True, False, [1.0]],
)
def test_phon_007_invalid_duration_rejected(resolver, bad):
    with pytest.raises(InvalidDurationError) as excinfo:
        resolver.resolve(solfege("Do"), bad)  # type: ignore[arg-type]

    assert str(bad) in str(excinfo.value)


def test_phon_007_error_belongs_to_documented_tree():
    assert issubclass(InvalidDurationError, ValidationError)


def test_phon_007_integer_duration_accepted(resolver):
    assert resolver.resolve(solfege("Do"), 2).duration_seconds == 2


# Integers too large to convert to a float must fail in a controlled way.
@pytest.mark.parametrize("huge", [10**400, -(10**400)], ids=["positive", "negative"])
def test_phon_007_oversized_integer_duration_rejected(resolver, huge):
    with pytest.raises(InvalidDurationError):
        resolver.resolve(solfege("Do"), huge)
