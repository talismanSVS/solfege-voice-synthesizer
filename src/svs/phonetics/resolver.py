"""PhoneticResolver: Solfege syllable -> PhoneticEvent (TDD section 15).

Decomposition follows SPV_Spec 3.2. Onset and ending durations follow the
Canonical Definitions section 7 formula: ``clamp(pct * T, min_s, max_s)`` per
consonant category, scaled proportionally so that onset + ending never exceeds
40% of the note; the vowel receives the remainder.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from numbers import Real

from svs.domain.errors import InvalidDurationError, PhoneticResolutionError
from svs.domain.phonetic_event import PhoneticEvent
from svs.domain.solfege_result import SolfegeResult

# syllable -> (onset, vowel, ending)
_DECOMPOSITION: dict[str, tuple[str, str, str | None]] = {
    "Do": ("d", "o", None),
    "Re": ("r", "e", None),
    "Mi": ("m", "i", None),
    "Fa": ("f", "a", None),
    "Sol": ("s", "o", "l"),
    "La": ("l", "a", None),
    "Ti": ("t", "i", None),
}

# consonant -> (pct of note, min seconds, max seconds)
_TIMING: dict[str, tuple[float, float, float]] = {
    "d": (0.04, 0.010, 0.040),
    "t": (0.04, 0.010, 0.040),
    "f": (0.08, 0.020, 0.080),
    "s": (0.08, 0.020, 0.080),
    "m": (0.06, 0.020, 0.060),
    "l": (0.08, 0.015, 0.080),
    "r": (0.06, 0.015, 0.060),
}

_MAX_CONSONANT_SHARE = 0.40


def _consonant_duration(phoneme: str, total_seconds: float) -> float:
    pct, minimum, maximum = _TIMING[phoneme]
    return min(max(pct * total_seconds, minimum), maximum)


class PhoneticResolver:
    def resolve(self, solfege: SolfegeResult, duration_seconds: float) -> PhoneticEvent:
        if not isinstance(solfege, SolfegeResult):
            raise PhoneticResolutionError(f"Expected a SolfegeResult, got {solfege!r}")
        parts = _DECOMPOSITION.get(solfege.syllable)
        if parts is None:
            raise PhoneticResolutionError(f"Unsupported syllable: {solfege.syllable!r}")
        if (
            isinstance(duration_seconds, bool)
            or not isinstance(duration_seconds, Real)
            or not math.isfinite(duration_seconds)
            or duration_seconds <= 0
        ):
            raise InvalidDurationError(
                f"Duration must be a positive finite number of seconds, got {duration_seconds!r}"
            )

        onset, vowel, ending = parts
        onset_seconds = _consonant_duration(onset, duration_seconds)
        ending_seconds = _consonant_duration(ending, duration_seconds) if ending else 0.0
        limit = _MAX_CONSONANT_SHARE * duration_seconds
        if onset_seconds + ending_seconds > limit:
            scale = limit / (onset_seconds + ending_seconds)
            onset_seconds *= scale
            ending_seconds *= scale

        return PhoneticEvent(
            syllable=solfege.syllable,
            onset=onset,
            vowel=vowel,
            ending=ending,
            duration_seconds=duration_seconds,
            onset_duration_seconds=onset_seconds,
            ending_duration_seconds=ending_seconds,
        )
