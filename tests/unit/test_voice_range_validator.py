"""Unit tests for VoiceRangeValidator (QA_TEST_PLAN TC-VOICE-005 and TC-VOICE-006).

TC-VOICE-005: a note inside the voice's range is accepted.
TC-VOICE-006: a note outside the range is rejected or handled according to the
configured range policy (strict, octave_shift, pitch_clamp), with a meaningful
VoiceRangeError when rejection is required.

TDD status: GREEN. VoiceRangeValidator is implemented in
src/svs/voices/range_validator.py and all tests pass.

Interface (VPC_Spec 6 and 7.2, TDD section 24, CD section 5):

    svs.voices.range_validator.VoiceRangeValidator
        validate(frequency, profile, note_name=None) -> float
            returns the frequency to synthesize (unchanged when in range;
            shifted or clamped per profile.range_policy); raises
            VoiceRangeError when the policy requires rejection.
    svs.domain.errors.VoiceRangeError < SVSError   (CD section 3)

Policies (VPC_Spec 6, CD section 5; bounds inclusive):
    strict        reject any frequency outside [minimum, maximum]
    octave_shift  f * 2**k with the smallest |k| that lands inside the range;
                  VoiceRangeError if no whole-octave shift does
    pitch_clamp   clamp to the nearest bound

Decisions approved by the Product Owner on 2026-12-08 (TDD section 24, VPC_Spec
6 and 7.2, QA_TEST_PLAN TC-VOICE-005/006):
  - Module path svs.voices.range_validator.
  - validate() returns the frequency to synthesize; TDD 24 and VPC 7.2 now show
    `validate(frequency, profile, note_name=None) -> float`.
  - The optional note_name appears in the VoiceRangeError message. Messages
    contain the frequency, voice_id, minimum and maximum rendered with Python's
    default str() of each value; they are not exposed as attributes.
  - Range comparison uses a 0.01 Hz absolute tolerance at both bounds, so the
    rounded CD section 5 bounds still contain the documented endpoint notes
    (soprano C4 = 261.6256 Hz against minimum 261.63; bass E2 = 82.4069 Hz
    against minimum 82.41). A frequency within the tolerance is accepted and
    returned unchanged under every policy.
  - An invalid frequency (NaN, infinity, non-positive, bool, non-number,
    oversized integer) raises InvalidNoteError (SRS-ERR-001).
  - A profile whose range_policy is not one of the three policies (only
    possible by constructing VoiceProfile directly) raises ConfigurationError.
"""

import math
from pathlib import Path
from types import MappingProxyType

import pytest

from svs.domain.errors import ConfigurationError, InvalidNoteError, SVSError, VoiceRangeError
from svs.domain.frequency_resolver import FrequencyResolver
from svs.domain.note_parser import NoteParser
from svs.domain.voice_profile import VoiceProfile
from svs.voices.range_validator import VoiceRangeValidator
from svs.voices.registry import VoiceRegistry

SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
REL = 1e-12


def make_profile(
    minimum: float = 200.0,
    maximum: float = 600.0,
    policy: str = "strict",
    voice_id: str = "test_voice",
) -> VoiceProfile:
    return VoiceProfile(
        voice_id=voice_id,
        display_name="Test Voice",
        minimum_frequency=minimum,
        maximum_frequency=maximum,
        harmonic_profile=(1.0, 0.5),
        formants=MappingProxyType(
            {
                "a": (800.0, 1150.0, 2900.0),
                "e": (500.0, 1700.0, 2500.0),
                "i": (300.0, 2200.0, 3000.0),
                "o": (500.0, 900.0, 2400.0),
            }
        ),
        attack_seconds=0.05,
        decay_seconds=0.1,
        sustain_level=0.8,
        release_seconds=0.2,
        vibrato_enabled=True,
        vibrato_rate_hz=5.0,
        vibrato_depth=0.01,
        breathiness=0.1,
        brightness=0.5,
        reverb_amount=0.2,
        range_policy=policy,
    )


def hz(note: str) -> float:
    return NoteParser().parse(note).frequency


@pytest.fixture
def validator() -> VoiceRangeValidator:
    return VoiceRangeValidator()


@pytest.fixture
def shipped() -> VoiceRegistry:
    return VoiceRegistry(SHIPPED_VOICES)


# --------------------------------------------------------------------------
# TC-VOICE-005 - Verify Voice Range Acceptance
# --------------------------------------------------------------------------
@pytest.mark.parametrize("policy", ["strict", "octave_shift", "pitch_clamp"])
@pytest.mark.parametrize("frequency", [200.0, 200.001, 400.0, 599.999, 600.0])
def test_voice_005_in_range_frequency_returned_unchanged(validator, policy, frequency):
    assert validator.validate(frequency, make_profile(policy=policy)) == frequency


def test_voice_005_boundaries_are_inclusive(validator):
    profile = make_profile(minimum=174.61, maximum=698.46)

    assert validator.validate(174.61, profile) == 174.61
    assert validator.validate(698.46, profile) == 698.46


def test_voice_005_returns_float(validator):
    assert isinstance(validator.validate(300.0, make_profile()), float)
    assert isinstance(validator.validate(300, make_profile()), float)


@pytest.mark.parametrize(
    "voice_id, note",
    [
        ("soprano", "A4"),
        ("soprano", "A5"),
        ("alto", "A4"),
        ("alto", "F5"),
        ("alto", "F3"),
        ("tenor", "C4"),
        ("tenor", "A4"),
        ("tenor", "C3"),
        ("bass", "C3"),
        ("bass", "E4"),
    ],
)
def test_voice_005_shipped_voice_accepts_notes_in_its_range(validator, shipped, voice_id, note):
    frequency = hz(note)

    assert validator.validate(frequency, shipped.get(voice_id)) == frequency


@pytest.mark.parametrize(
    "voice_id, note",
    [
        ("soprano", "C4"),
        ("soprano", "A5"),
        ("alto", "F3"),
        ("tenor", "A4"),
        ("bass", "E2"),
        ("bass", "E4"),
    ],
)
def test_voice_005_documented_endpoint_notes_are_accepted(validator, shipped, voice_id, note):
    # CD section 5 documents soprano as C4-A5, alto F3-F5, tenor C3-A4, bass E2-E4.
    frequency = hz(note)

    assert validator.validate(frequency, shipped.get(voice_id)) == frequency


def test_voice_005_tolerance_constant_is_documented_value():
    assert VoiceRangeValidator.TOLERANCE_HZ == 0.01


@pytest.mark.parametrize("policy", ["strict", "octave_shift", "pitch_clamp"])
@pytest.mark.parametrize("frequency", [199.991, 199.995, 600.005, 600.009])
def test_voice_005_within_tolerance_is_in_range_and_unchanged(validator, policy, frequency):
    assert validator.validate(frequency, make_profile(policy=policy)) == frequency


@pytest.mark.parametrize("frequency", [199.989, 199.9, 600.011, 600.1])
def test_voice_006_just_beyond_tolerance_is_out_of_range(validator, frequency):
    with pytest.raises(VoiceRangeError):
        validator.validate(frequency, make_profile(policy="strict"))


def test_voice_006_clamp_beyond_tolerance_moves_to_the_bound(validator):
    profile = make_profile(policy="pitch_clamp")

    assert validator.validate(199.98, profile) == 200.0
    assert validator.validate(600.02, profile) == 600.0


def test_voice_006_octave_shift_beyond_tolerance_shifts(validator):
    # 1199.98 Hz is just below 1200, so it halves to 599.99 (in range); the
    # tolerance never turns a clearly out-of-range value into an unchanged one.
    assert validator.validate(1199.98, make_profile(policy="octave_shift")) == pytest.approx(
        599.99, rel=REL
    )


def test_voice_005_validator_is_stateless(validator):
    profile = make_profile()
    first = validator.validate(300.0, profile)
    with pytest.raises(VoiceRangeError):
        validator.validate(50.0, profile)

    assert validator.validate(300.0, profile) == first


# --------------------------------------------------------------------------
# TC-VOICE-006 - Verify Voice Range Rejection: strict policy
# --------------------------------------------------------------------------
@pytest.mark.parametrize("frequency", [199.98, 100.0, 1.0, 600.02, 1000.0, 20000.0])
def test_voice_006_strict_rejects_out_of_range(validator, frequency):
    with pytest.raises(VoiceRangeError):
        validator.validate(frequency, make_profile(policy="strict"))


def test_voice_006_strict_is_the_documented_default_example(validator, shipped):
    # CD section 5: C2 is rejected for alto.
    with pytest.raises(VoiceRangeError):
        validator.validate(hz("C2"), shipped.get("alto"))


@pytest.mark.parametrize(
    "voice_id, note",
    [("soprano", "C3"), ("alto", "C2"), ("alto", "C6"), ("tenor", "C6"), ("bass", "C5")],
)
def test_voice_006_shipped_voice_rejects_notes_outside_its_range(
    validator, shipped, voice_id, note
):
    assert shipped.get(voice_id).range_policy == "strict"

    with pytest.raises(VoiceRangeError):
        validator.validate(hz(note), shipped.get(voice_id))


@pytest.mark.parametrize("frequency", [150.0, 700.0])
def test_voice_006_error_message_is_meaningful(validator, frequency):
    profile = make_profile(minimum=174.61, maximum=698.46, voice_id="alto")

    with pytest.raises(VoiceRangeError) as excinfo:
        validator.validate(frequency, profile, note_name="C2")

    message = str(excinfo.value)
    for expected in (frequency, "alto", 174.61, 698.46, "C2"):
        assert str(expected) in message


def test_voice_006_error_message_without_note_name(validator):
    with pytest.raises(VoiceRangeError) as excinfo:
        validator.validate(50.0, make_profile(voice_id="alto"))

    message = str(excinfo.value)
    assert "50.0" in message and "alto" in message


def test_voice_006_error_belongs_to_documented_tree():
    assert issubclass(VoiceRangeError, SVSError)


# --------------------------------------------------------------------------
# TC-VOICE-006 - octave_shift policy
# --------------------------------------------------------------------------
def test_voice_006_octave_shift_down_one_octave(validator):
    # VPC section 6 example: C6 shifts down to C5 for an alto.
    alto = make_profile(minimum=174.61, maximum=698.46, policy="octave_shift")

    assert validator.validate(hz("C6"), alto) == pytest.approx(hz("C5"), rel=REL)


def test_voice_006_octave_shift_up_two_octaves(validator):
    alto = make_profile(minimum=174.61, maximum=698.46, policy="octave_shift")

    assert validator.validate(hz("C2"), alto) == pytest.approx(hz("C4"), rel=REL)


@pytest.mark.parametrize(
    "frequency, expected",
    [(1000.0, 500.0), (150.0, 300.0), (80.0, 320.0), (2400.0, 600.0), (100.0, 200.0)],
)
def test_voice_006_octave_shift_uses_smallest_whole_octave_shift(validator, frequency, expected):
    # Range 200-600 (ratio 3): the first shift that lands inside wins, and
    # a result exactly on a boundary is accepted.
    profile = make_profile(policy="octave_shift")

    assert validator.validate(frequency, profile) == pytest.approx(expected, rel=REL)


def test_voice_006_octave_shift_result_is_in_range_and_octave_related(validator):
    profile = make_profile(policy="octave_shift")

    for frequency in (30.0, 75.0, 130.0, 777.0, 1500.0, 9000.0):
        result = validator.validate(frequency, profile)
        assert 200.0 <= result <= 600.0
        shift = math.log2(result / frequency)
        assert shift == pytest.approx(round(shift), abs=1e-9)


def test_voice_006_octave_shift_without_a_fitting_octave_raises(validator):
    # Range 400-500 (ratio 1.25): 300 -> 600 overshoots, 150... never fits.
    profile = make_profile(minimum=400.0, maximum=500.0, policy="octave_shift")

    with pytest.raises(VoiceRangeError):
        validator.validate(300.0, profile)


def test_voice_006_octave_shift_in_narrow_range_still_accepts_in_range(validator):
    profile = make_profile(minimum=400.0, maximum=500.0, policy="octave_shift")

    assert validator.validate(450.0, profile) == 450.0
    assert validator.validate(225.0, profile) == pytest.approx(450.0, rel=REL)


def test_voice_006_octave_shift_never_changes_in_range_input(validator):
    profile = make_profile(policy="octave_shift")

    assert validator.validate(250.0, profile) == 250.0


# --------------------------------------------------------------------------
# TC-VOICE-006 - pitch_clamp policy
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "frequency, expected",
    [(199.0, 200.0), (50.0, 200.0), (1.0, 200.0), (601.0, 600.0), (5000.0, 600.0)],
)
def test_voice_006_pitch_clamp_moves_to_nearest_bound(validator, frequency, expected):
    assert validator.validate(frequency, make_profile(policy="pitch_clamp")) == expected


def test_voice_006_pitch_clamp_leaves_boundaries_unchanged(validator):
    profile = make_profile(policy="pitch_clamp")

    assert validator.validate(200.0, profile) == 200.0
    assert validator.validate(600.0, profile) == 600.0


def test_voice_006_policy_is_taken_from_the_profile(validator):
    strict = make_profile(policy="strict")
    clamp = make_profile(policy="pitch_clamp")

    with pytest.raises(VoiceRangeError):
        validator.validate(1000.0, strict)
    assert validator.validate(1000.0, clamp) == 600.0


# --------------------------------------------------------------------------
# Invalid input
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "bad",
    [0, 0.0, -1.0, math.nan, math.inf, -math.inf, "440", None, True, False, [440.0], 10**400],
)
def test_validate_invalid_frequency_rejected(validator, bad):
    with pytest.raises(InvalidNoteError):
        validator.validate(bad, make_profile())  # type: ignore[arg-type]


def test_validate_unknown_policy_rejected(validator):
    with pytest.raises(ConfigurationError):
        validator.validate(300.0, make_profile(policy="bogus"))


# --------------------------------------------------------------------------
# Integration with the note pipeline
# --------------------------------------------------------------------------
def test_validate_with_configured_reference_pitch(validator):
    # A 415 Hz reference lowers every note; the same note can fall out of range.
    parser = NoteParser(FrequencyResolver(reference_frequency=415.0))
    profile = make_profile(minimum=430.0, maximum=880.0)

    assert validator.validate(hz("A4"), profile) == 440.0
    with pytest.raises(VoiceRangeError):
        validator.validate(parser.parse("A4").frequency, profile)
