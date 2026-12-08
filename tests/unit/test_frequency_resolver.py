"""Unit tests for FrequencyResolver (QA_TEST_PLAN section 10.2).

Covers TC-FREQ-001 .. TC-FREQ-008.

TDD status: GREEN. FrequencyResolver is implemented in
src/svs/domain/frequency_resolver.py and all tests pass.

Interface (TDD sections 13.1 and 13.1.1; SRS-NOTE-002, SRS-NOTE-005):

    svs.domain.frequency_resolver.FrequencyResolver(reference_frequency=440.0)
        DEFAULT_REFERENCE_FREQUENCY = 440.0, A4_MIDI = 69
        MIN/MAX_REFERENCE_FREQUENCY = 400.0 / 480.0 Hz (inclusive)
        reference_frequency   read-only property, fixed at construction
        resolve(midi_number: int) -> float
            f = reference_frequency * 2 ** ((midi_number - 69) / 12)
    NoteParser(frequency_resolver=None) uses the given resolver.

Error behavior:
  - resolve(): inputs outside 0-127, non-integers, and bool raise
    InvalidNoteError (SRS-ERR-001), matching NoteParser.from_midi.
  - Constructor: an invalid reference frequency raises ConfigurationError.

Numerical tolerance (QA_TEST_PLAN section 7.3): relative 1e-9 for formula
checks, absolute 1e-6 Hz for 6-decimal references, absolute 5e-4 Hz for the
rounded section 8.1 table.
"""

import math
from itertools import pairwise

import pytest

from svs.domain.errors import ConfigurationError, InvalidNoteError
from svs.domain.frequency_resolver import FrequencyResolver
from svs.domain.note_parser import NoteParser

REL_TOL = 1e-9
ABS_TOL_HZ = 1e-6


@pytest.fixture
def resolver() -> FrequencyResolver:
    return FrequencyResolver()


# --------------------------------------------------------------------------
# TC-FREQ-001 - Resolve A4 Reference Frequency
# --------------------------------------------------------------------------
def test_freq_001_a4_is_440(resolver):
    assert resolver.resolve(69) == pytest.approx(440.0, rel=REL_TOL)


def test_freq_001_reference_constants(resolver):
    # A4_FREQUENCY was replaced by DEFAULT_REFERENCE_FREQUENCY (TDD 13.1.1).
    assert FrequencyResolver.DEFAULT_REFERENCE_FREQUENCY == 440.0
    assert FrequencyResolver.A4_MIDI == 69
    assert resolver.reference_frequency == 440.0


def test_freq_001_returns_float(resolver):
    assert isinstance(resolver.resolve(69), float)


# --------------------------------------------------------------------------
# TC-FREQ-002 - Resolve C4 Frequency
# --------------------------------------------------------------------------
def test_freq_002_c4(resolver):
    assert resolver.resolve(60) == pytest.approx(261.625565, abs=ABS_TOL_HZ)


# Baseline test data, QA plan section 8.1.
@pytest.mark.parametrize(
    "midi, hz",
    [
        (60, 261.626),
        (62, 293.665),
        (64, 329.628),
        (65, 349.228),
        (67, 391.995),
        (69, 440.000),
        (71, 493.883),
        (72, 523.251),
    ],
)
def test_freq_002_baseline_table(resolver, midi, hz):
    assert resolver.resolve(midi) == pytest.approx(hz, abs=5e-4)


# --------------------------------------------------------------------------
# TC-FREQ-003 - Verify Frequency Formula
# --------------------------------------------------------------------------
@pytest.mark.parametrize("midi", [60, 69, 72])
def test_freq_003_matches_formula(resolver, midi):
    expected = 440.0 * 2 ** ((midi - 69) / 12)
    assert resolver.resolve(midi) == pytest.approx(expected, rel=REL_TOL)


@pytest.mark.parametrize("midi", range(0, 128))
def test_freq_003_formula_over_full_range(resolver, midi):
    expected = 440.0 * 2 ** ((midi - 69) / 12)
    assert resolver.resolve(midi) == pytest.approx(expected, rel=REL_TOL)


def test_freq_003_semitone_ratio(resolver):
    # Adjacent semitones differ by 2 ** (1/12).
    ratio = resolver.resolve(61) / resolver.resolve(60)
    assert ratio == pytest.approx(2 ** (1 / 12), rel=REL_TOL)


# --------------------------------------------------------------------------
# TC-FREQ-004 - Verify Octave Frequency Relationship
# --------------------------------------------------------------------------
def test_freq_004_c5_is_double_c4(resolver):
    assert resolver.resolve(72) == pytest.approx(2 * resolver.resolve(60), rel=REL_TOL)


@pytest.mark.parametrize("midi", range(0, 116))
def test_freq_004_octave_doubling_everywhere(resolver, midi):
    assert resolver.resolve(midi + 12) == pytest.approx(2 * resolver.resolve(midi), rel=REL_TOL)


def test_freq_004_strictly_monotonic(resolver):
    freqs = [resolver.resolve(m) for m in range(128)]
    assert all(a < b for a, b in pairwise(freqs))


# --------------------------------------------------------------------------
# TC-FREQ-005 - Verify Frequency Resolver Boundary Values
# --------------------------------------------------------------------------
@pytest.mark.parametrize("midi, hz", [(0, 8.175799), (127, 12543.853951)])
def test_freq_005_boundaries(resolver, midi, hz):
    value = resolver.resolve(midi)

    assert math.isfinite(value)
    assert value > 0
    assert value == pytest.approx(hz, abs=ABS_TOL_HZ)


# --------------------------------------------------------------------------
# TC-FREQ-006 - Verify Invalid Frequency Inputs
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [-1, 128, -100, 1000])
def test_freq_006_reject_out_of_range(resolver, bad):
    with pytest.raises(InvalidNoteError) as excinfo:
        resolver.resolve(bad)

    assert str(bad) in str(excinfo.value)


@pytest.mark.parametrize("bad", [60.5, 60.0, "60", None, True, False, float("nan"), float("inf")])
def test_freq_006_reject_non_integer(resolver, bad):
    # bool is an int subclass; it must not silently become MIDI 0/1.
    with pytest.raises(InvalidNoteError):
        resolver.resolve(bad)  # type: ignore[arg-type]


def test_freq_006_resolver_remains_operational_after_error(resolver):
    with pytest.raises(InvalidNoteError):
        resolver.resolve(-1)

    assert resolver.resolve(69) == pytest.approx(440.0, rel=REL_TOL)


# --------------------------------------------------------------------------
# Cross-component consistency (not a numbered TC)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("midi", range(0, 128))
def test_resolver_agrees_with_note_parser(resolver, midi):
    assert NoteParser().from_midi(midi).frequency == pytest.approx(
        resolver.resolve(midi), rel=REL_TOL
    )


# --------------------------------------------------------------------------
# TC-FREQ-007 - Verify Configurable Reference Pitch (SRS-NOTE-005)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("reference", [440.0, 415.0, 432.0, 442.0])
def test_freq_007_a4_equals_reference(reference):
    resolver = FrequencyResolver(reference_frequency=reference)

    assert resolver.reference_frequency == reference
    assert resolver.resolve(69) == pytest.approx(reference, rel=REL_TOL)


@pytest.mark.parametrize("reference", [415.0, 432.0, 442.0])
@pytest.mark.parametrize("midi", [0, 60, 69, 72, 127])
def test_freq_007_matches_formula(reference, midi):
    resolver = FrequencyResolver(reference_frequency=reference)
    expected = reference * 2 ** ((midi - 69) / 12)

    assert resolver.resolve(midi) == pytest.approx(expected, rel=REL_TOL)


def test_freq_007_default_is_440():
    assert FrequencyResolver().reference_frequency == 440.0
    assert FrequencyResolver().resolve(69) == pytest.approx(440.0, rel=REL_TOL)


def test_freq_007_integer_reference_accepted():
    assert FrequencyResolver(reference_frequency=432).resolve(69) == pytest.approx(
        432.0, rel=REL_TOL
    )


def test_freq_007_octave_and_semitone_relationships_preserved():
    resolver = FrequencyResolver(reference_frequency=432.0)

    assert resolver.resolve(72) == pytest.approx(2 * resolver.resolve(60), rel=REL_TOL)
    assert resolver.resolve(61) / resolver.resolve(60) == pytest.approx(2 ** (1 / 12), rel=REL_TOL)


def test_freq_007_reference_is_immutable():
    resolver = FrequencyResolver(reference_frequency=432.0)

    with pytest.raises(AttributeError):
        resolver.reference_frequency = 440.0  # type: ignore[misc]
    assert resolver.reference_frequency == 432.0


def test_freq_007_note_parser_follows_reference():
    parser = NoteParser(FrequencyResolver(reference_frequency=432.0))
    a4 = parser.parse("A4")
    c4 = parser.parse("C4")

    assert a4.frequency == pytest.approx(432.0, rel=REL_TOL)
    assert c4.frequency == pytest.approx(432.0 * 2 ** (-9 / 12), rel=REL_TOL)


@pytest.mark.parametrize("text", ["C4", "C#4", "A4", "G9"])
def test_freq_007_note_identity_independent_of_reference(text):
    default = NoteParser().parse(text)
    tuned = NoteParser(FrequencyResolver(reference_frequency=415.0)).parse(text)

    assert tuned.note_name == default.note_name
    assert tuned.pitch_class == default.pitch_class
    assert tuned.octave == default.octave
    assert tuned.midi_number == default.midi_number
    assert tuned.frequency != default.frequency


def test_freq_007_note_parser_default_unchanged():
    assert NoteParser().parse("A4").frequency == pytest.approx(440.0, rel=REL_TOL)


# --------------------------------------------------------------------------
# TC-FREQ-008 - Verify Invalid Reference Pitch (SRS-NOTE-005)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("reference", [400.0, 480.0])
def test_freq_008_boundaries_accepted(reference):
    assert FrequencyResolver(reference_frequency=reference).reference_frequency == reference


@pytest.mark.parametrize(
    "bad",
    [
        399.99,
        480.01,
        0,
        -440.0,
        float("nan"),
        float("inf"),
        float("-inf"),
        "440",
        None,
        True,
        False,
        [440.0],
    ],
)
def test_freq_008_invalid_reference_rejected(bad):
    with pytest.raises(ConfigurationError) as excinfo:
        FrequencyResolver(reference_frequency=bad)  # type: ignore[arg-type]

    # The message identifies the offending value.
    assert str(bad) in str(excinfo.value)


def test_freq_008_configuration_error_belongs_to_documented_tree():
    from svs.domain.errors import SVSError

    assert issubclass(ConfigurationError, SVSError)


# Integers too large to convert to a float must fail in a controlled way.
@pytest.mark.parametrize("huge", [10**400, -(10**400)], ids=["positive", "negative"])
def test_freq_008_oversized_integer_rejected_as_configuration_error(huge):
    with pytest.raises(ConfigurationError):
        FrequencyResolver(reference_frequency=huge)
