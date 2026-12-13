"""HarmonicGenerator: a fundamental plus weighted partials (TDD section 17.3).

Sample ``i`` is the sum of ``w_n * sin(2*pi*n*f*i/sample_rate)`` over the retained
harmonics, divided by the sum of every weight in the profile. Harmonic ``n`` is
retained only when ``n * f < sample_rate / 2``; higher ones are omitted, not
aliased. The divisor covers the whole profile, so the output never exceeds 1.0
and the level of the retained partials does not depend on which ones are omitted.

``generate_from_curve`` renders a time-varying frequency curve (for example vibrato): the
phase is the running sum of the curve, ``phase[i] = 2*pi*sum(curve[:i]) / sample_rate``, so
partial ``n`` is ``sin(n * phase[i])`` and a constant curve equals ``generate``. A partial is
retained only if ``n * max(curve) < sample_rate / 2``, so none aliases during a sweep.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from collections.abc import Sequence
from typing import cast

import numpy as np
from numpy.typing import NDArray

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


def _check_frame_count(size: int) -> None:
    if size < 1:
        raise InvalidDurationError("Frequency curve must hold at least one frame")
    if size > MAX_FRAMES:
        raise InvalidDurationError(
            f"Frequency curve has {size} frames; the maximum is {MAX_FRAMES}"
        )


def _validated_curve(curve: object) -> NDArray[np.float64]:
    """A float64 copy of ``curve``; the frame limit is checked before any copy is made."""
    values: NDArray[np.float64]
    if isinstance(curve, np.ndarray):
        array = cast("NDArray[np.generic]", curve)
        if array.ndim != 1 or array.dtype.kind not in "fiu":
            shown = short_repr(cast(object, curve))
            raise InvalidNoteError(f"Frequency curve must be a 1-D array of numbers, got {shown}")
        _check_frame_count(int(array.size))
        values = array.astype(np.float64)
    elif isinstance(curve, (list, tuple)):
        items = cast("Sequence[object]", curve)
        _check_frame_count(len(items))
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in items):
            raise InvalidNoteError("Frequency curve must be a sequence of numbers")
        values = np.asarray(items, dtype=np.float64)
    else:
        raise InvalidNoteError(
            f"Frequency curve must be a sequence of numbers, got {short_repr(curve)}"
        )
    if not bool(np.isfinite(values).all()) or bool((values <= 0.0).any()):
        raise InvalidNoteError("Frequency curve values must be finite numbers above 0 Hz")
    return values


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

    def generate_from_curve(
        self,
        frequency_curve: object,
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
        curve = _validated_curve(frequency_curve)
        nyquist = sample_rate / 2
        peak = float(curve.max())
        if peak >= nyquist:
            raise AudioError(
                f"Frequency {peak} Hz is at or above the Nyquist limit {nyquist} Hz "
                f"for sample rate {sample_rate}"
            )
        raw_weights = _validated_weights(harmonic_profile)
        largest = max(raw_weights)
        weights = [weight / largest for weight in raw_weights]

        phase = 2.0 * math.pi * (curve.cumsum() - curve) / sample_rate
        total = np.zeros(curve.size, dtype=np.float64)
        for number, weight in enumerate(weights, start=1):
            if number * peak >= nyquist:
                break
            total += weight * np.sin(number * phase)
        return AudioBuffer(total / sum(weights), sample_rate)
