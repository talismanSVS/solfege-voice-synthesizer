"""VoiceRegistry: loads voice profiles from JSON files (TDD section 23).

The registry reads every ``*.json`` file in a directory at construction. Any
invalid file raises ``ConfigurationError`` naming the file, and one bad file
rejects the whole load. Numeric fields must be finite, and the value bounds
from VPC_Spec section 8 (for example minimum frequency below maximum) are
enforced at load time.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import json
import math
from pathlib import Path
from types import MappingProxyType
from typing import Any, cast

from svs.domain.errors import ConfigurationError, VoiceNotFoundError
from svs.domain.voice_profile import VoiceProfile


def _fail(file: str, message: str) -> ConfigurationError:
    return ConfigurationError(f"{file}: {message}")


def _require(doc: dict[str, Any], key: str, file: str, where: str = "") -> Any:
    if key not in doc:
        raise _fail(file, f"missing required key '{where}{key}'")
    return doc[key]


def _string(value: Any, name: str, file: str) -> str:
    if not isinstance(value, str):
        raise _fail(file, f"'{name}' must be a string, got {value!r}")
    return value


def _non_empty_string(value: Any, name: str, file: str) -> str:
    text = _string(value, name, file)
    if not text.strip():
        raise _fail(file, f"'{name}' must not be empty")
    return text


def _number(value: Any, name: str, file: str) -> float:
    # bool is an int subclass but is not a valid number here.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise _fail(file, f"'{name}' must be a number, got {value!r}")
    try:
        number = float(value)
    except OverflowError:
        # An integer too large to represent as a float.
        raise _fail(file, f"'{name}' is too large to be a valid number") from None
    if not math.isfinite(number):
        raise _fail(file, f"'{name}' must be a finite number, got {value!r}")
    return number


def _boolean(value: Any, name: str, file: str) -> bool:
    if not isinstance(value, bool):
        raise _fail(file, f"'{name}' must be true or false, got {value!r}")
    return value


def _object(value: Any, name: str, file: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise _fail(file, f"'{name}' must be an object, got {value!r}")
    return cast("dict[str, Any]", value)


def _number_list(value: Any, name: str, file: str) -> list[float]:
    if not isinstance(value, list):
        raise _fail(file, f"'{name}' must be a list of numbers, got {value!r}")
    return [_number(item, name, file) for item in cast("list[Any]", value)]


_VOWELS = ("a", "e", "i", "o")


_RANGE_POLICIES = ("strict", "octave_shift", "pitch_clamp")


def _check_bounds(profile: VoiceProfile, file: str) -> None:
    """Enforce the VPC_Spec section 8 / Canonical Definitions section 1 bounds."""
    if not profile.minimum_frequency > 0:
        raise _fail(file, "'minimum_frequency' must be greater than 0")
    if not profile.minimum_frequency < profile.maximum_frequency:
        raise _fail(file, "'minimum_frequency' must be less than 'maximum_frequency'")
    if not profile.harmonic_profile:
        raise _fail(file, "'harmonics' must not be empty")
    if any(weight < 0 for weight in profile.harmonic_profile):
        raise _fail(file, "'harmonics' values must be 0 or greater")
    if not any(weight > 0 for weight in profile.harmonic_profile):
        raise _fail(file, "'harmonics' must contain at least one value above 0")

    non_negative = {
        "adsr.attack_seconds": profile.attack_seconds,
        "adsr.decay_seconds": profile.decay_seconds,
        "adsr.release_seconds": profile.release_seconds,
        "vibrato.depth": profile.vibrato_depth,
        "consonant_intensity": profile.consonant_intensity,
    }
    for name, value in non_negative.items():
        if value < 0:
            raise _fail(file, f"'{name}' must be 0 or greater, got {value!r}")

    if not profile.vibrato_rate_hz > 0:
        raise _fail(
            file, f"'vibrato.rate_hz' must be greater than 0, got {profile.vibrato_rate_hz!r}"
        )

    if not profile.vibrato_depth < 1:
        raise _fail(file, f"'vibrato.depth' must be less than 1, got {profile.vibrato_depth!r}")

    unit_range = {
        "adsr.sustain_level": profile.sustain_level,
        "breathiness": profile.breathiness,
        "brightness": profile.brightness,
        "reverb_amount": profile.reverb_amount,
    }
    for name, value in unit_range.items():
        if not 0 <= value <= 1:
            raise _fail(file, f"'{name}' must be between 0 and 1, got {value!r}")

    if not -1 <= profile.pan <= 1:
        raise _fail(file, f"'pan' must be between -1 and 1, got {profile.pan!r}")
    if profile.range_policy not in _RANGE_POLICIES:
        raise _fail(
            file,
            f"'range_policy' must be one of {', '.join(_RANGE_POLICIES)}, "
            f"got {profile.range_policy!r}",
        )


def _parse_profile(raw: Any, file: str) -> VoiceProfile:
    doc = _object(raw, "profile", file)

    formants: dict[str, tuple[float, float, float]] = {}
    for vowel, triple in _object(_require(doc, "formants", file), "formants", file).items():
        values = _number_list(triple, f"formants.{vowel}", file)
        if len(values) != 3:
            raise _fail(file, f"'formants.{vowel}' must have 3 values (F1, F2, F3)")
        formants[vowel] = (values[0], values[1], values[2])

    if sorted(formants) != list(_VOWELS):
        raise _fail(
            file,
            f"'formants' must define exactly the vowels a, e, i, o, got {sorted(formants)}",
        )

    adsr = _object(_require(doc, "adsr", file), "adsr", file)
    vibrato = _object(_require(doc, "vibrato", file), "vibrato", file)

    return VoiceProfile(
        voice_id=_non_empty_string(_require(doc, "voice_id", file), "voice_id", file),
        display_name=_non_empty_string(_require(doc, "display_name", file), "display_name", file),
        minimum_frequency=_number(
            _require(doc, "minimum_frequency", file), "minimum_frequency", file
        ),
        maximum_frequency=_number(
            _require(doc, "maximum_frequency", file), "maximum_frequency", file
        ),
        harmonic_profile=tuple(_number_list(_require(doc, "harmonics", file), "harmonics", file)),
        formants=MappingProxyType(formants),
        attack_seconds=_number(
            _require(adsr, "attack_seconds", file, "adsr."), "adsr.attack_seconds", file
        ),
        decay_seconds=_number(
            _require(adsr, "decay_seconds", file, "adsr."), "adsr.decay_seconds", file
        ),
        sustain_level=_number(
            _require(adsr, "sustain_level", file, "adsr."), "adsr.sustain_level", file
        ),
        release_seconds=_number(
            _require(adsr, "release_seconds", file, "adsr."), "adsr.release_seconds", file
        ),
        vibrato_enabled=_boolean(
            _require(vibrato, "enabled", file, "vibrato."), "vibrato.enabled", file
        ),
        vibrato_rate_hz=_number(
            _require(vibrato, "rate_hz", file, "vibrato."), "vibrato.rate_hz", file
        ),
        vibrato_depth=_number(_require(vibrato, "depth", file, "vibrato."), "vibrato.depth", file),
        breathiness=_number(_require(doc, "breathiness", file), "breathiness", file),
        brightness=_number(_require(doc, "brightness", file), "brightness", file),
        reverb_amount=_number(_require(doc, "reverb_amount", file), "reverb_amount", file),
        consonant_intensity=_number(
            doc.get("consonant_intensity", 1.0), "consonant_intensity", file
        ),
        pan=_number(doc.get("pan", 0.0), "pan", file),
        range_policy=_string(doc.get("range_policy", "strict"), "range_policy", file),
    )


class VoiceRegistry:
    def __init__(self, voices_directory: Path | str) -> None:
        directory = Path(voices_directory)
        if not directory.is_dir():
            raise ConfigurationError(f"Voice directory not found: {directory}")

        profiles: dict[str, VoiceProfile] = {}
        for path in sorted(directory.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                raise _fail(path.name, f"cannot read profile: {error}") from error
            profile = _parse_profile(raw, path.name)
            _check_bounds(profile, path.name)
            if profile.voice_id in profiles:
                raise _fail(path.name, f"duplicate voice_id {profile.voice_id!r}")
            profiles[profile.voice_id] = profile
        self._profiles = profiles

    def get(self, voice_id: str) -> VoiceProfile:
        if not isinstance(voice_id, str) or voice_id not in self._profiles:
            raise VoiceNotFoundError(f"Unknown voice: {voice_id!r}")
        return self._profiles[voice_id]

    def list(self) -> list[VoiceProfile]:
        return list(self._profiles.values())
