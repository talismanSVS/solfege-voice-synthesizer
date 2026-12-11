"""FormantProcessor: shapes a source signal toward a vowel (TDD section 18.4).

A cascade of three second-order resonators centered on the vowel's F1, F2 and F3
(from the voice profile), with fixed bandwidths, scaled to unity peak gain. A formant
at or above Nyquist is omitted. Processing is stateless with zero initial
conditions and returns as many frames as it was given.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from typing import Any, cast

import numpy as np

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError, ConfigurationError, SynthesisError, ValidationError
from svs.domain.numeric import finite_float, short_repr
from svs.domain.voice_profile import VoiceProfile

VOWELS = ("a", "e", "i", "o")
BANDWIDTHS_HZ = (80.0, 100.0, 120.0)
_GAIN_GRID_POINTS = 1 << 15


def _formants(voice_profile: VoiceProfile, vowel: str) -> list[float]:
    if vowel not in voice_profile.formants:
        raise ConfigurationError(f"Voice profile {voice_profile.voice_id!r} has no vowel {vowel!r}")
    entry = cast(object, voice_profile.formants[vowel])
    values = list(cast(Any, entry)) if isinstance(entry, (list, tuple)) else None
    frequencies = None if values is None or len(values) != 3 else [finite_float(v) for v in values]
    if frequencies is None or any(f is None or f <= 0.0 for f in frequencies):
        raise ConfigurationError(
            f"Formants for vowel {vowel!r} must be three finite numbers above 0 Hz, "
            f"got {short_repr(cast(object, entry))}"
        )
    return [f for f in frequencies if f is not None]


def _resonator(center_hz: float, bandwidth_hz: float, sample_rate: int) -> tuple[float, float]:
    radius = math.exp(-math.pi * bandwidth_hz / sample_rate)
    return 2.0 * radius * math.cos(2.0 * math.pi * center_hz / sample_rate), -radius * radius


def _peak_gain(resonators: list[tuple[float, float]]) -> float:
    omega = np.linspace(0.0, math.pi, _GAIN_GRID_POINTS)
    z_inverse = np.exp(-1j * omega)
    response = np.ones_like(z_inverse)
    for a1, a2 in resonators:
        response = response / (1.0 - a1 * z_inverse - a2 * z_inverse * z_inverse)
    return float(np.abs(response).max())


def _filter(samples: list[float], a1: float, a2: float) -> list[float]:
    output: list[float] = []
    previous = before = 0.0
    for value in samples:
        current = value + a1 * previous + a2 * before
        output.append(current)
        before, previous = previous, current
    return output


class FormantProcessor:
    def process(
        self, samples: Any, vowel: str, voice_profile: VoiceProfile, sample_rate: int
    ) -> AudioBuffer:
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"Sample rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        if not isinstance(vowel, str) or vowel not in VOWELS:
            raise ValidationError(f"Vowel must be one of {', '.join(VOWELS)}, got {vowel!r}")
        if not isinstance(voice_profile, VoiceProfile):
            raise SynthesisError(
                f"voice_profile must be a VoiceProfile, got {short_repr(voice_profile)}"
            )
        formants = _formants(voice_profile, vowel)

        try:
            source = np.asarray(samples)  # no copy for arrays: the size is checked first
            if source.ndim >= 1 and source.shape[0] > MAX_FRAMES:
                raise AudioError(f"Input has {source.shape[0]} frames; the maximum is {MAX_FRAMES}")
            data = np.array(source, dtype=np.float64)
        except (TypeError, ValueError, OverflowError) as error:
            raise AudioError(f"Samples must be numeric: {error}") from error
        if data.ndim != 1 or data.size == 0:
            raise AudioError("Samples must be a non-empty 1-D array of numbers")
        if not bool(np.isfinite(data).all()):
            raise AudioError("Samples must be finite")

        nyquist = sample_rate / 2
        if formants[0] >= nyquist:
            raise AudioError(
                f"First formant {formants[0]} Hz is at or above the Nyquist limit "
                f"{nyquist} Hz for sample rate {sample_rate}"
            )
        resonators = [
            _resonator(frequency, bandwidth, sample_rate)
            for frequency, bandwidth in zip(formants, BANDWIDTHS_HZ, strict=True)
            if frequency < nyquist
        ]

        gain = 1.0 / _peak_gain(resonators)
        signal = [float(value) * gain for value in data]
        for a1, a2 in resonators:
            signal = _filter(signal, a1, a2)
        return AudioBuffer(np.array(signal, dtype=np.float64), sample_rate)
