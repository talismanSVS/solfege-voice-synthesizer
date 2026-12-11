"""Unit tests for voice-profile parameter validation (QA_TEST_PLAN TC-VOICE-004).

Covers TC-VOICE-004: loading a profile validates frequency range, ADSR,
vibrato, breathiness/brightness, effect (reverb) and the optional parameters
against the documented constraints; invalid profiles are rejected.

TDD status: GREEN. Bound checks (including, since 2026-12-09, at least one harmonic
weight above 0 and vibrato depth below 1) are implemented in
src/svs/voices/registry.py and all tests pass.

Constraints under test (VPC_Spec 3.1 and 8, Canonical Definitions section 1):

    0 < minimum_frequency < maximum_frequency          harmonics: non-empty, each >= 0, one > 0
    attack_seconds >= 0, decay_seconds >= 0, release_seconds >= 0
    0 <= sustain_level <= 1                           vibrato.rate_hz > 0, 0 <= vibrato.depth < 1
    0 <= breathiness, brightness, reverb_amount <= 1
    optional: consonant_intensity >= 0, -1 <= pan <= 1,
              range_policy in {strict, octave_shift, pitch_clamp}

ASSUMPTIONS needing Grace/Tim confirmation:
  - Validation happens when a profile file is loaded by VoiceRegistry
    (VPC_Spec 8 "loading a voice profile JSON file must validate"). No separate
    validator class or direct VoiceProfile(...) construction check is specified.
  - Violations raise ConfigurationError naming the file and the offending
    field; an ordering violation (minimum_frequency >= maximum_frequency)
    names both frequency fields.
  - Approved 2026-12-08 (VPC_Spec 8 and QA_TEST_PLAN TC-VOICE-004):
    non-finite numbers (NaN, infinity) are never valid for any
    numeric field, and bounds apply even when vibrato is disabled. Python's
    json module accepts the non-standard NaN/Infinity tokens, so the registry
    must reject them explicitly.
  - Not tested because no spec constrains them: relationships between
    formant frequencies (e.g. F1 < F2 < F3) and their sign; ADSR time
    upper limits; vibrato rate/depth upper limits (VPC "typically" 4.5-6.5 Hz
    is guidance, not a constraint).
"""

import json
import math
from pathlib import Path
from typing import Any

import pytest
from voice_fixtures import profile_json, write_profiles

from svs.domain.errors import ConfigurationError
from svs.voices.registry import VoiceRegistry

SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"


def load(tmp_path: Path, doc: dict[str, Any]) -> VoiceRegistry:
    return VoiceRegistry(write_profiles(tmp_path, doc))


def nested(path: tuple[str, ...], value: Any) -> dict[str, Any]:
    doc = profile_json()
    node = doc
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return doc


# --------------------------------------------------------------------------
# Shipped profiles conform (the "load a valid profile" step)
# --------------------------------------------------------------------------
def test_voice_004_shipped_profiles_satisfy_every_constraint():
    for p in VoiceRegistry(SHIPPED_VOICES).list():
        assert 0 < p.minimum_frequency < p.maximum_frequency
        assert p.harmonic_profile and all(h >= 0 and math.isfinite(h) for h in p.harmonic_profile)
        assert min(p.attack_seconds, p.decay_seconds, p.release_seconds) >= 0
        assert 0 <= p.sustain_level <= 1
        assert p.vibrato_rate_hz > 0 and p.vibrato_depth >= 0
        for unit_value in (p.breathiness, p.brightness, p.reverb_amount):
            assert 0 <= unit_value <= 1
        assert p.consonant_intensity >= 0
        assert -1 <= p.pan <= 1
        assert p.range_policy in {"strict", "octave_shift", "pitch_clamp"}


# --------------------------------------------------------------------------
# Boundary values that must be ACCEPTED
# --------------------------------------------------------------------------
ACCEPTED = {
    "min_frequency_just_above_zero": (("minimum_frequency",), 0.001),
    "adsr_attack_zero": (("adsr", "attack_seconds"), 0.0),
    "adsr_decay_zero": (("adsr", "decay_seconds"), 0.0),
    "adsr_release_zero": (("adsr", "release_seconds"), 0.0),
    "sustain_zero": (("adsr", "sustain_level"), 0.0),
    "sustain_one": (("adsr", "sustain_level"), 1.0),
    "vibrato_depth_zero": (("vibrato", "depth"), 0.0),
    "vibrato_rate_tiny": (("vibrato", "rate_hz"), 0.001),
    "breathiness_zero": (("breathiness",), 0.0),
    "breathiness_one": (("breathiness",), 1.0),
    "brightness_zero": (("brightness",), 0.0),
    "brightness_one": (("brightness",), 1.0),
    "reverb_zero": (("reverb_amount",), 0.0),
    "reverb_one": (("reverb_amount",), 1.0),
    "harmonics_with_zero_weight": (("harmonics",), [1.0, 0.0, 0.5]),
    "harmonics_single_partial": (("harmonics",), [1.0]),
    "consonant_intensity_zero": (("consonant_intensity",), 0.0),
    "consonant_intensity_large": (("consonant_intensity",), 5.0),
    "pan_left": (("pan",), -1.0),
    "pan_right": (("pan",), 1.0),
    "pan_center": (("pan",), 0.0),
    "policy_strict": (("range_policy",), "strict"),
    "policy_octave_shift": (("range_policy",), "octave_shift"),
    "policy_pitch_clamp": (("range_policy",), "pitch_clamp"),
}


@pytest.mark.parametrize("case", list(ACCEPTED))
def test_voice_004_boundary_values_accepted(tmp_path, case):
    path, value = ACCEPTED[case]

    registry = load(tmp_path, nested(path, value))

    assert [p.voice_id for p in registry.list()] == ["custom"]


def test_voice_004_accepted_boundary_values_are_preserved(tmp_path):
    doc = nested(("adsr", "sustain_level"), 1.0)
    doc["breathiness"] = 0.0
    doc["pan"] = -1.0

    p = load(tmp_path, doc).get("custom")

    assert (p.sustain_level, p.breathiness, p.pan) == (1.0, 0.0, -1.0)


def test_voice_004_integer_values_at_boundaries_accepted(tmp_path):
    doc = nested(("adsr", "sustain_level"), 1)
    doc["breathiness"] = 0

    p = load(tmp_path, doc).get("custom")

    assert (p.sustain_level, p.breathiness) == (1.0, 0.0)


def test_voice_004_minimal_gap_between_min_and_max_accepted(tmp_path):
    doc = nested(("minimum_frequency",), 440.0)
    doc["maximum_frequency"] = 440.001

    assert load(tmp_path, doc).get("custom").maximum_frequency == pytest.approx(440.001)


# --------------------------------------------------------------------------
# Out-of-range values that must be REJECTED  (case -> (document, field named in message))
# --------------------------------------------------------------------------
BOTH_FREQUENCIES = ("minimum_frequency", "maximum_frequency")

REJECTED = {
    "min_frequency_zero": (nested(("minimum_frequency",), 0.0), "minimum_frequency"),
    "min_frequency_negative": (nested(("minimum_frequency",), -1.0), "minimum_frequency"),
    # Ordering violations name both frequency fields; a non-positive maximum
    # names maximum_frequency.
    "min_equals_max": (nested(("minimum_frequency",), 600.0), BOTH_FREQUENCIES),
    "min_above_max": (nested(("minimum_frequency",), 700.0), BOTH_FREQUENCIES),
    "max_below_min": (nested(("maximum_frequency",), 100.0), BOTH_FREQUENCIES),
    "max_negative": (nested(("maximum_frequency",), -600.0), "maximum_frequency"),
    "harmonics_empty": (nested(("harmonics",), []), "harmonics"),
    "harmonics_single_zero": (nested(("harmonics",), [0.0]), "harmonics"),
    "harmonics_all_zero": (nested(("harmonics",), [0.0, 0.0, 0.0]), "harmonics"),
    "harmonic_negative": (nested(("harmonics",), [1.0, -0.1]), "harmonics"),
    "attack_negative": (nested(("adsr", "attack_seconds"), -0.001), "adsr.attack_seconds"),
    "decay_negative": (nested(("adsr", "decay_seconds"), -0.001), "adsr.decay_seconds"),
    "release_negative": (nested(("adsr", "release_seconds"), -0.001), "adsr.release_seconds"),
    "sustain_below_zero": (nested(("adsr", "sustain_level"), -0.01), "adsr.sustain_level"),
    "sustain_above_one": (nested(("adsr", "sustain_level"), 1.01), "adsr.sustain_level"),
    "vibrato_rate_zero": (nested(("vibrato", "rate_hz"), 0.0), "vibrato.rate_hz"),
    "vibrato_rate_negative": (nested(("vibrato", "rate_hz"), -5.0), "vibrato.rate_hz"),
    "vibrato_depth_negative": (nested(("vibrato", "depth"), -0.01), "vibrato.depth"),
    # Approved 2026-12-09 (CD section 1, VPC section 8): depth is a fraction of f0 and must
    # stay below 1.0, otherwise the vibrato frequency would reach zero or go negative.
    "vibrato_depth_one": (nested(("vibrato", "depth"), 1.0), "vibrato.depth"),
    "vibrato_depth_above_one": (nested(("vibrato", "depth"), 1.5), "vibrato.depth"),
    "breathiness_below_zero": (nested(("breathiness",), -0.01), "breathiness"),
    "breathiness_above_one": (nested(("breathiness",), 1.01), "breathiness"),
    "brightness_below_zero": (nested(("brightness",), -0.01), "brightness"),
    "brightness_above_one": (nested(("brightness",), 1.01), "brightness"),
    "reverb_below_zero": (nested(("reverb_amount",), -0.01), "reverb_amount"),
    "reverb_above_one": (nested(("reverb_amount",), 1.01), "reverb_amount"),
    "consonant_intensity_negative": (
        nested(("consonant_intensity",), -0.1),
        "consonant_intensity",
    ),
    "pan_below_minus_one": (nested(("pan",), -1.01), "pan"),
    "pan_above_one": (nested(("pan",), 1.01), "pan"),
    "policy_unknown": (nested(("range_policy",), "bogus"), "range_policy"),
    "policy_wrong_case": (nested(("range_policy",), "Strict"), "range_policy"),
    "policy_empty": (nested(("range_policy",), ""), "range_policy"),
}


@pytest.mark.parametrize("case", list(REJECTED))
def test_voice_004_out_of_range_values_rejected(tmp_path, case):
    doc, field = REJECTED[case]

    with pytest.raises(ConfigurationError) as excinfo:
        load(tmp_path, doc)

    message = str(excinfo.value)
    assert "custom.json" in message
    for name in (field,) if isinstance(field, str) else field:
        assert name in message


def test_voice_004_disabled_vibrato_depth_bound_is_still_enforced(tmp_path):
    doc = nested(("vibrato", "enabled"), False)
    doc["vibrato"]["depth"] = 1.0

    with pytest.raises(ConfigurationError):
        load(tmp_path, doc)


def test_voice_004_disabled_vibrato_is_still_validated(tmp_path):
    doc = nested(("vibrato", "enabled"), False)
    doc["vibrato"]["rate_hz"] = -1.0

    with pytest.raises(ConfigurationError):
        load(tmp_path, doc)


# --------------------------------------------------------------------------
# Non-finite numbers (NaN / infinity) are never valid
# --------------------------------------------------------------------------
NON_FINITE_PATHS = [
    ("minimum_frequency",),
    ("maximum_frequency",),
    ("adsr", "attack_seconds"),
    ("adsr", "decay_seconds"),
    ("adsr", "sustain_level"),
    ("adsr", "release_seconds"),
    ("vibrato", "rate_hz"),
    ("vibrato", "depth"),
    ("breathiness",),
    ("brightness",),
    ("reverb_amount",),
    ("consonant_intensity",),
    ("pan",),
]


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf], ids=["nan", "inf", "-inf"])
@pytest.mark.parametrize("path", NON_FINITE_PATHS, ids=[".".join(p) for p in NON_FINITE_PATHS])
def test_voice_004_non_finite_numbers_rejected(tmp_path, path, value):
    with pytest.raises(ConfigurationError) as excinfo:
        load(tmp_path, nested(path, value))

    assert "custom.json" in str(excinfo.value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf], ids=["nan", "inf", "-inf"])
def test_voice_004_non_finite_harmonic_rejected(tmp_path, value):
    with pytest.raises(ConfigurationError):
        load(tmp_path, nested(("harmonics",), [1.0, value]))


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf], ids=["nan", "inf", "-inf"])
def test_voice_004_non_finite_formant_rejected(tmp_path, value):
    with pytest.raises(ConfigurationError):
        load(tmp_path, nested(("formants", "a"), [800, value, 2900]))


# --------------------------------------------------------------------------
# Integers too large for a float must fail in a controlled way
# --------------------------------------------------------------------------
HUGE_INTEGER = "1" + "0" * 400  # larger than the largest float (about 1.8e308)


def _write_with_huge_integer(directory: Path, path: tuple[str, ...], negative: bool) -> None:
    doc = nested(path, "__HUGE__")
    token = ("-" if negative else "") + HUGE_INTEGER
    text = json.dumps(doc).replace('"__HUGE__"', token)
    (directory / "custom.json").write_text(text, encoding="utf-8")


@pytest.mark.parametrize("negative", [False, True], ids=["positive", "negative"])
@pytest.mark.parametrize(
    "path",
    [*NON_FINITE_PATHS, ("harmonics", 1), ("formants", "a", 1)],
    ids=[
        ".".join(str(k) for k in p)
        for p in [*NON_FINITE_PATHS, ("harmonics", 1), ("formants", "a", 1)]
    ],
)
def test_voice_004_oversized_integer_rejected_as_configuration_error(tmp_path, path, negative):
    _write_with_huge_integer(tmp_path, path, negative)

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert "custom.json" in str(excinfo.value)


# --------------------------------------------------------------------------
# Whole-load behavior
# --------------------------------------------------------------------------
def test_voice_004_one_out_of_range_file_rejects_the_whole_load(tmp_path):
    write_profiles(tmp_path, profile_json(voice_id="good"))
    bad = nested(("breathiness",), 2.0)
    bad["voice_id"] = "bad"
    (tmp_path / "bad.json").write_text(json.dumps(bad), encoding="utf-8")

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert "bad.json" in str(excinfo.value)


def test_voice_004_first_violation_names_a_field_when_several_exist(tmp_path):
    doc = nested(("breathiness",), 5.0)
    doc["brightness"] = -3.0

    with pytest.raises(ConfigurationError) as excinfo:
        load(tmp_path, doc)

    message = str(excinfo.value)
    assert "breathiness" in message or "brightness" in message
