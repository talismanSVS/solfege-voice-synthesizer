"""HarmonicGenerator: a fundamental plus weighted partials (TDD section 17.3).

Sample ``i`` is the sum of ``w_n * sin(2*pi*n*f*i/sample_rate)`` over the retained
harmonics, divided by the sum of every weight in the profile. Harmonic ``n`` is
retained only when ``n * f < sample_rate / 2``; higher ones are omitted, not
aliased. The divisor covers the whole profile, so the output never exceeds 1.0
and the level of the retained partials does not depend on which ones are omitted.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from collections.abc import Sequence
from typing import cast

import numpy as np

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
)
from svs.domain.numeric import finite_float, short_repr
from svs.synthesis.oscillator import MAX_DURATION_SECONDS


def _validated_weights(profile: object) -> list[float]:
    if not isinstance(profile, (list, tuple)) or not profile:
        shown = short_repr(cast(object, profile))
        raise ConfigurationError(f"Harmonic profile must be a non-empty list or tuple, got {shown}")
    weights: list[float] = []
    for value in cast(Sequence[object], profile):
        weight = finite_float(value)
        if weight is None or weight < 0.0:
            raise ConfigurationError(
                f"Harmonic weights must be finite numbers >= 0, got {short_repr(value)}"
            )
        weights.append(weight)
    if not any(weight > 0.0 for weight in weights):
        raise ConfigurationError("Harmonic profile needs at least one weight above 0")
    return weights


class HarmonicGenerator:
    def generate(
        self,
        frequency: float,
        duration_seconds: float,
        sample_rate: int,
        harmonic_profile: list[float] | tuple[float, ...],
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
        hz = finite_float(frequency)
        if hz is None or hz <= 0.0:
            raise InvalidNoteError(
                f"Frequency must be a finite number above 0 Hz, got {short_repr(frequency)}"
            )
        seconds = finite_float(duration_seconds)
        if seconds is None or seconds <= 0.0:
            raise InvalidDurationError(
                f"Duration must be a finite number above 0 seconds, got "
                f"{short_repr(duration_seconds)}"
            )
        if seconds > MAX_DURATION_SECONDS:
            raise InvalidDurationError(
                f"Duration must not exceed {MAX_DURATION_SECONDS:g} seconds, "
                f"got {short_repr(duration_seconds)}"
            )
        # Dividing by the largest weight first keeps every sum below the profile length,
        # so huge finite weights cannot overflow; the result is unchanged by scale.
        raw_weights = _validated_weights(harmonic_profile)
        largest = max(raw_weights)
        weights = [weight / largest for weight in raw_weights]

        nyquist = sample_rate / 2
        if hz >= nyquist:
            raise AudioError(
                f"Frequency {hz} Hz is at or above the Nyquist limit {nyquist} Hz "
                f"for sample rate {sample_rate}"
            )
        frames = math.floor(seconds * sample_rate + 0.5)
        if frames > MAX_FRAMES:
            raise InvalidDurationError(
                f"Duration {seconds} s is {frames} frames at {sample_rate} Hz; "
                f"the maximum is {MAX_FRAMES}"
            )
        if frames < 1:
            raise InvalidDurationError(
                f"Duration {seconds} s is shorter than one frame at {sample_rate} Hz"
            )

        index = np.arange(frames, dtype=np.float64)
        total = np.zeros(frames, dtype=np.float64)
        for number, weight in enumerate(weights, start=1):
            if number * hz >= nyquist:
                break
            total += weight * np.sin(2.0 * math.pi * number * hz * index / sample_rate)
        return AudioBuffer(total / sum(weights), sample_rate)
