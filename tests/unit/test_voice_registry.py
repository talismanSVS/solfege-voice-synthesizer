"""Unit tests for VoiceRegistry (QA_TEST_PLAN section 10.5, registry cases).

Covers TC-VOICE-001, TC-VOICE-002, TC-VOICE-003, TC-VOICE-007, plus
TC-VOICE-008 (registry load validation; approved 2026-12-08). Profile parameter-bound
validation (TC-VOICE-004) and
VoiceRangeValidator (TC-VOICE-005/006) are separate, later test sets.

TDD status: GREEN. VoiceRegistry is implemented in
src/svs/voices/registry.py and all tests pass.

Interface (TDD section 23, VPC_Spec sections 2, 4, 7 and 8, CD section 1):

    svs.domain.voice_profile.VoiceProfile   frozen dataclass, VPC_Spec 7.1:
        voice_id, display_name, minimum_frequency, maximum_frequency,
        harmonic_profile (tuple), formants (read-only mapping vowel -> (F1, F2, F3)),
        attack_seconds, decay_seconds, sustain_level, release_seconds,
        vibrato_enabled, vibrato_rate_hz, vibrato_depth,
        breathiness, brightness, reverb_amount,
        consonant_intensity=1.0, pan=0.0, range_policy="strict"
    svs.voices.registry.VoiceRegistry(voices_directory)
        loads every *.json profile in the directory (JSON keys per CD section 1)
        get(voice_id) -> VoiceProfile      raises VoiceNotFoundError if unknown
        list() -> list[VoiceProfile]
    svs.domain.errors.VoiceNotFoundError < SVSError, ConfigurationError (CD section 3)

The shipped MVP profiles live in config/voices/ (VPC_Spec 2.2): soprano.json,
alto.json, tenor.json, bass.json, with ranges and harmonics from CD sections
5 and 6. Exact timbral parameters (ADSR, vibrato, brightness...) are not
prescribed here (QA plan 10.5).

ASSUMPTIONS needing Grace/Tim confirmation:
  - Module paths above (specs name the classes and the `voices/` package).
  - The registry takes its directory as a constructor argument (no implicit
    default location), so tests are isolated from local configuration except
    the explicit shipped-profile tests.
  - voice_id lookup is case-sensitive; "Alto" is not "alto" (no silent
    substitution, TC-VOICE-003).
  - Registry load failures (missing directory, malformed JSON, missing
    required key, the rejected `name` key, duplicate voice_id) raise
    ConfigurationError (CD section 3).
  - The formants mapping is read-only (CD section 1).
  - Valid JSON of the wrong shape or type (top-level non-object, wrong nested
    types, bool where a number is required) raises ConfigurationError, per the
    CD rule "invalid profile files raise ConfigurationError". Value bounds
    (e.g. min < max, ranges 0..1) belong to TC-VOICE-004.
  - TC-VOICE-008 has no SRS ID; it traces to CD section 1 and VPC_Spec
    section 8.
"""

import dataclasses
import json
from pathlib import Path
from typing import Any

import pytest

from svs.domain.errors import ConfigurationError, SVSError, VoiceNotFoundError
from svs.domain.voice_profile import VoiceProfile
from svs.voices.registry import VoiceRegistry

SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"

# CD sections 4, 5, 6 (A4 = 440 Hz).
MVP_VOICES = {
    "soprano": (261.63, 880.00, (1.0, 0.75, 0.50, 0.30, 0.15)),
    "alto": (174.61, 698.46, (1.0, 0.70, 0.45, 0.25, 0.10)),
    "tenor": (130.81, 440.00, (1.0, 0.65, 0.40, 0.22, 0.08)),
    "bass": (82.41, 329.63, (1.0, 0.60, 0.35, 0.15, 0.05)),
}
BASELINE_FORMANTS = {
    "a": (800, 1150, 2900),
    "e": (500, 1700, 2500),
    "i": (300, 2200, 3000),
    "o": (500, 900, 2400),
}


def profile_json(**overrides: Any) -> dict[str, Any]:
    """A valid profile document in the VPC_Spec section 4 JSON shape."""
    doc: dict[str, Any] = {
        "voice_id": "custom",
        "display_name": "Custom Voice",
        "minimum_frequency": 200.0,
        "maximum_frequency": 600.0,
        "harmonics": [1.0, 0.5, 0.25],
        "formants": {k: list(v) for k, v in BASELINE_FORMANTS.items()},
        "adsr": {
            "attack_seconds": 0.07,
            "decay_seconds": 0.11,
            "sustain_level": 0.65,
            "release_seconds": 0.23,
        },
        "vibrato": {"enabled": True, "rate_hz": 5.5, "depth": 0.02},
        "breathiness": 0.15,
        "brightness": 0.45,
        "reverb_amount": 0.25,
    }
    doc.update(overrides)
    return doc


def write_profiles(directory: Path, *docs: dict[str, Any]) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    for doc in docs:
        (directory / f"{doc['voice_id']}.json").write_text(json.dumps(doc), encoding="utf-8")
    return directory


@pytest.fixture
def shipped() -> VoiceRegistry:
    return VoiceRegistry(SHIPPED_VOICES)


# --------------------------------------------------------------------------
# TC-VOICE-001 - Load Default Voice Profiles
# --------------------------------------------------------------------------
def test_voice_001_shipped_profiles_load(shipped):
    profiles = shipped.list()

    assert len(profiles) >= 4
    assert all(isinstance(p, VoiceProfile) for p in profiles)
    assert set(MVP_VOICES) <= {p.voice_id for p in profiles}


def test_voice_001_voice_ids_are_unique(shipped):
    ids = [p.voice_id for p in shipped.list()]

    assert len(ids) == len(set(ids))


def test_voice_001_every_profile_has_required_fields(shipped):
    for p in shipped.list():
        assert p.voice_id and p.display_name
        assert 0 < p.minimum_frequency < p.maximum_frequency
        assert len(p.harmonic_profile) > 0
        assert all(h >= 0 for h in p.harmonic_profile)
        assert p.attack_seconds >= 0 and p.decay_seconds >= 0 and p.release_seconds >= 0
        assert 0 <= p.sustain_level <= 1
        assert isinstance(p.vibrato_enabled, bool)
        assert p.vibrato_rate_hz > 0 and p.vibrato_depth >= 0
        for unit_value in (p.breathiness, p.brightness, p.reverb_amount):
            assert 0 <= unit_value <= 1
        assert p.range_policy in {"strict", "octave_shift", "pitch_clamp"}


def test_voice_001_lookup_returns_listed_profiles(shipped):
    for p in shipped.list():
        assert shipped.get(p.voice_id) == p


def test_voice_001_list_returns_a_copy(shipped):
    first = shipped.list()
    first.clear()

    assert len(shipped.list()) >= 4


def test_voice_001_loads_from_an_arbitrary_directory(tmp_path):
    registry = VoiceRegistry(write_profiles(tmp_path, profile_json(voice_id="one")))

    assert [p.voice_id for p in registry.list()] == ["one"]


def test_voice_001_extra_profile_files_are_added_not_required_to_be_mvp(tmp_path):
    registry = VoiceRegistry(
        write_profiles(
            tmp_path,
            profile_json(voice_id="first"),
            profile_json(voice_id="second"),
        )
    )

    assert {p.voice_id for p in registry.list()} == {"first", "second"}


# --------------------------------------------------------------------------
# TC-VOICE-002 - Retrieve Voice by Identifier
# --------------------------------------------------------------------------
def test_voice_002_alto_identity_and_values(shipped):
    alto = shipped.get("alto")

    assert alto.voice_id == "alto"
    assert alto.display_name == "Alto"
    assert alto.minimum_frequency == pytest.approx(174.61)
    assert alto.maximum_frequency == pytest.approx(698.46)
    assert alto.harmonic_profile == pytest.approx((1.0, 0.7, 0.45, 0.25, 0.1))
    assert dict(alto.formants) == BASELINE_FORMANTS


def test_voice_002_values_are_preserved_exactly(tmp_path):
    registry = VoiceRegistry(write_profiles(tmp_path, profile_json()))
    p = registry.get("custom")

    assert p.display_name == "Custom Voice"
    assert (p.minimum_frequency, p.maximum_frequency) == (200.0, 600.0)
    assert p.harmonic_profile == (1.0, 0.5, 0.25)
    assert isinstance(p.harmonic_profile, tuple)
    assert dict(p.formants) == BASELINE_FORMANTS
    assert (p.attack_seconds, p.decay_seconds) == (0.07, 0.11)
    assert (p.sustain_level, p.release_seconds) == (0.65, 0.23)
    assert (p.vibrato_enabled, p.vibrato_rate_hz, p.vibrato_depth) == (True, 5.5, 0.02)
    assert (p.breathiness, p.brightness, p.reverb_amount) == (0.15, 0.45, 0.25)


def test_voice_002_optional_fields_default(tmp_path):
    p = VoiceRegistry(write_profiles(tmp_path, profile_json())).get("custom")

    assert p.consonant_intensity == 1.0
    assert p.pan == 0.0
    assert p.range_policy == "strict"


def test_voice_002_optional_fields_are_read_when_present(tmp_path):
    doc = profile_json(consonant_intensity=0.5, pan=-0.25, range_policy="octave_shift")
    p = VoiceRegistry(write_profiles(tmp_path, doc)).get("custom")

    assert (p.consonant_intensity, p.pan, p.range_policy) == (0.5, -0.25, "octave_shift")


def test_voice_002_profile_is_immutable(shipped):
    alto = shipped.get("alto")

    with pytest.raises(dataclasses.FrozenInstanceError):
        alto.minimum_frequency = 1.0  # type: ignore[misc]
    with pytest.raises(TypeError):
        alto.formants["a"] = (1, 2, 3)  # type: ignore[index]


def test_voice_002_repeated_get_returns_equal_profiles(shipped):
    assert shipped.get("alto") == shipped.get("alto")


# --------------------------------------------------------------------------
# TC-VOICE-003 - Reject Unknown Voice Identifier
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["nonexistent", "", "Alto", "ALTO", " alto", "alto ", "soprano2"])
def test_voice_003_unknown_voice_rejected(shipped, bad):
    with pytest.raises(VoiceNotFoundError) as excinfo:
        shipped.get(bad)

    # The message identifies the requested voice.
    assert repr(bad) in str(excinfo.value) or bad in str(excinfo.value)


@pytest.mark.parametrize("bad", [None, 42, ["alto"]])
def test_voice_003_non_string_identifier_rejected(shipped, bad):
    with pytest.raises(VoiceNotFoundError):
        shipped.get(bad)  # type: ignore[arg-type]


def test_voice_003_no_silent_substitution(tmp_path):
    registry = VoiceRegistry(write_profiles(tmp_path, profile_json(voice_id="only")))

    with pytest.raises(VoiceNotFoundError):
        registry.get("other")


def test_voice_003_error_belongs_to_documented_tree():
    assert issubclass(VoiceNotFoundError, SVSError)


def test_voice_003_registry_remains_operational_after_error(shipped):
    with pytest.raises(VoiceNotFoundError):
        shipped.get("nonexistent")

    assert shipped.get("alto").voice_id == "alto"


# --------------------------------------------------------------------------
# TC-VOICE-007 - Verify Soprano, Alto, Tenor, and Bass Profiles
# --------------------------------------------------------------------------
@pytest.mark.parametrize("voice_id, parts", list(MVP_VOICES.items()))
def test_voice_007_mvp_profile_identity_range_and_harmonics(shipped, voice_id, parts):
    low, high, harmonics = parts
    p = shipped.get(voice_id)

    assert p.voice_id == voice_id
    assert p.display_name == voice_id.capitalize()
    assert p.minimum_frequency == pytest.approx(low, abs=0.005)
    assert p.maximum_frequency == pytest.approx(high, abs=0.005)
    assert p.harmonic_profile == pytest.approx(harmonics)


@pytest.mark.parametrize("voice_id", list(MVP_VOICES))
def test_voice_007_profile_is_usable_by_synthesis(shipped, voice_id):
    p = shipped.get(voice_id)

    assert all(isinstance(h, float) for h in p.harmonic_profile)
    assert p.harmonic_profile[0] == 1.0
    assert set(p.formants) >= {"a", "e", "i", "o"}
    for vowel in "aeio":
        f1, f2, f3 = p.formants[vowel]
        assert 0 < f1 < f2 < f3


def test_voice_007_each_profile_is_independently_selectable(shipped):
    profiles = [shipped.get(v) for v in MVP_VOICES]

    assert len({p.voice_id for p in profiles}) == 4
    # Selecting one never changes another.
    assert [shipped.get(v) for v in MVP_VOICES] == profiles


def test_voice_007_profiles_are_timbrally_distinct(shipped):
    harmonics = {shipped.get(v).harmonic_profile for v in MVP_VOICES}

    assert len(harmonics) == 4


def test_voice_007_ranges_descend_from_soprano_to_bass(shipped):
    lows = [shipped.get(v).minimum_frequency for v in ("soprano", "alto", "tenor", "bass")]
    highs = [shipped.get(v).maximum_frequency for v in ("soprano", "alto", "tenor", "bass")]

    assert lows == sorted(lows, reverse=True)
    assert highs == sorted(highs, reverse=True)


# --------------------------------------------------------------------------
# TC-VOICE-008 - Registry load validation (VPC_Spec section 8; CD section 1)
# --------------------------------------------------------------------------
def test_voice_008_missing_directory_rejected(tmp_path):
    with pytest.raises(ConfigurationError):
        VoiceRegistry(tmp_path / "does-not-exist")


def test_voice_008_malformed_json_rejected(tmp_path):
    (tmp_path / "broken.json").write_text("{ not json", encoding="utf-8")

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert "broken.json" in str(excinfo.value)


@pytest.mark.parametrize(
    "missing",
    [
        "voice_id",
        "display_name",
        "minimum_frequency",
        "maximum_frequency",
        "harmonics",
        "formants",
        "adsr",
        "vibrato",
        "breathiness",
        "brightness",
        "reverb_amount",
    ],
)
def test_voice_008_missing_required_key_rejected(tmp_path, missing):
    doc = profile_json()
    del doc[missing]
    (tmp_path / "custom.json").write_text(json.dumps(doc), encoding="utf-8")

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert missing in str(excinfo.value)


def test_voice_008_name_key_is_not_accepted_for_display_name(tmp_path):
    doc = profile_json()
    doc["name"] = doc.pop("display_name")
    (tmp_path / "custom.json").write_text(json.dumps(doc), encoding="utf-8")

    with pytest.raises(ConfigurationError):
        VoiceRegistry(tmp_path)


def test_voice_008_duplicate_voice_id_rejected(tmp_path):
    (tmp_path / "a.json").write_text(json.dumps(profile_json()), encoding="utf-8")
    (tmp_path / "b.json").write_text(json.dumps(profile_json()), encoding="utf-8")

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert "custom" in str(excinfo.value)


def test_voice_008_ignores_non_json_files(tmp_path):
    write_profiles(tmp_path, profile_json())
    (tmp_path / "README.txt").write_text("not a profile", encoding="utf-8")

    assert [p.voice_id for p in VoiceRegistry(tmp_path).list()] == ["custom"]


def _write_raw(directory: Path, text: str) -> None:
    (directory / "custom.json").write_text(text, encoding="utf-8")


@pytest.mark.parametrize("text", ["[]", "[1, 2]", '"alto"', "42", "null", "true"])
def test_voice_008_top_level_must_be_an_object(tmp_path, text):
    _write_raw(tmp_path, text)

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert "custom.json" in str(excinfo.value)


def _with(path: tuple[str, ...], value: Any) -> dict[str, Any]:
    doc = profile_json()
    node = doc
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    return doc


MALFORMED_PROFILES = {
    "voice_id_empty": _with(("voice_id",), ""),
    "voice_id_blank": _with(("voice_id",), "   "),
    "display_name_empty": _with(("display_name",), ""),
    "display_name_blank": _with(("display_name",), "  "),
    "formants_empty": _with(("formants",), {}),
    "formants_missing_vowel": {**profile_json(), "formants": {"a": [800, 1150, 2900]}},
    "formants_extra_vowel": _with(("formants", "u"), [350, 600, 2400]),
    "voice_id_not_string": _with(("voice_id",), 5),
    "display_name_not_string": _with(("display_name",), ["Alto"]),
    "min_freq_string": _with(("minimum_frequency",), "200"),
    "max_freq_bool": _with(("maximum_frequency",), True),
    "harmonics_not_list": _with(("harmonics",), "1.0"),
    "harmonics_number": _with(("harmonics",), 5),
    "harmonic_not_number": _with(("harmonics",), [1.0, "x"]),
    "formants_not_object": _with(("formants",), [[800, 1150, 2900]]),
    "formant_wrong_length": _with(("formants", "a"), [800, 1150]),
    "formant_not_list": _with(("formants", "a"), 800),
    "formant_not_number": _with(("formants", "a"), [800, "x", 2900]),
    "adsr_not_object": _with(("adsr",), [0.05, 0.1, 0.8, 0.2]),
    "adsr_missing_key": {**profile_json(), "adsr": {"attack_seconds": 0.05}},
    "adsr_value_string": _with(("adsr", "attack_seconds"), "0.05"),
    "vibrato_not_object": _with(("vibrato",), True),
    "vibrato_missing_key": {**profile_json(), "vibrato": {"enabled": True}},
    "vibrato_enabled_not_bool": _with(("vibrato", "enabled"), "yes"),
    "vibrato_enabled_int": _with(("vibrato", "enabled"), 1),
    "vibrato_rate_string": _with(("vibrato", "rate_hz"), "5"),
    "breathiness_string": _with(("breathiness",), "0.1"),
    "brightness_bool": _with(("brightness",), True),
    "reverb_none": _with(("reverb_amount",), None),
    "pan_string": profile_json(pan="left"),
    "consonant_intensity_string": profile_json(consonant_intensity="high"),
}


@pytest.mark.parametrize("case", list(MALFORMED_PROFILES))
def test_voice_008_malformed_structure_or_types_rejected(tmp_path, case):
    _write_raw(tmp_path, json.dumps(MALFORMED_PROFILES[case]))

    with pytest.raises(ConfigurationError) as excinfo:
        VoiceRegistry(tmp_path)

    assert "custom.json" in str(excinfo.value)


def test_voice_008_one_bad_file_rejects_the_whole_load(tmp_path):
    write_profiles(tmp_path, profile_json(voice_id="good"))
    (tmp_path / "bad.json").write_text("[]", encoding="utf-8")

    with pytest.raises(ConfigurationError):
        VoiceRegistry(tmp_path)
