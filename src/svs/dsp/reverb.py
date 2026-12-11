"""ReverbEffect: seeded convolution reverb (TDD section 22.2).

The wet signal is the input convolved (by FFT) with an impulse response of Gaussian
noise under an exponential envelope that falls 60 dB over ``decay_seconds``. It is
scaled to the input's peak and cross-faded with the dry signal, so the output never
exceeds the input peak. The output has as many frames as the input (the tail is cut).
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from collections.abc import Sized
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError, ConfigurationError
from svs.domain.numeric import finite_float, short_repr
from svs.dsp.effects import AudioEffect

MIN_DECAY_SECONDS = 0.1
MAX_DECAY_SECONDS = 10.0
MAX_SEED = 2**32
_DECAY_60_DB = math.log(1000.0)  # amplitude factor of 1/1000 is -60 dB


def _impulse_response(decay: float, sample_rate: int, seed: int) -> NDArray[np.float64]:
    length = max(1, round(decay * sample_rate))
    time = np.arange(length, dtype=np.float64) / sample_rate
    noise = np.random.default_rng(seed).standard_normal(length)
    return noise * np.exp(-_DECAY_60_DB * time / decay)


def _convolve(signal: NDArray[np.float64], response: NDArray[np.float64]) -> NDArray[np.float64]:
    """The first ``len(signal)`` samples of the linear convolution, by FFT."""
    size = 1 << (len(signal) + len(response) - 1).bit_length()
    spectrum = np.fft.rfft(signal, size) * np.fft.rfft(response, size)
    return np.fft.irfft(spectrum, size)[: len(signal)]


class ReverbEffect(AudioEffect):
    def __init__(self, amount: float, decay_seconds: float = 1.5, seed: int = 0) -> None:
        mix = finite_float(amount)
        if mix is None or not 0.0 <= mix <= 1.0:
            raise ConfigurationError(
                f"amount must be a number from 0 to 1, got {short_repr(amount)}"
            )
        decay = finite_float(decay_seconds)
        if decay is None or not MIN_DECAY_SECONDS <= decay <= MAX_DECAY_SECONDS:
            raise ConfigurationError(
                f"decay_seconds must be a number from {MIN_DECAY_SECONDS:g} to "
                f"{MAX_DECAY_SECONDS:g}, got {short_repr(decay_seconds)}"
            )
        if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < MAX_SEED:
            raise ConfigurationError(
                f"seed must be an integer from 0 to {MAX_SEED - 1}, got {short_repr(seed)}"
            )
        self._amount = mix
        self._decay = decay
        self._seed = seed

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def decay_seconds(self) -> float:
        return self._decay

    @property
    def seed(self) -> int:
        return self._seed

    def process(self, samples: Any, sample_rate: int) -> AudioBuffer:
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"Sample rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        if not isinstance(samples, np.ndarray) and isinstance(samples, Sized):
            length = len(samples)  # any sized input is checked before any conversion
            if length > MAX_FRAMES:
                raise AudioError(f"Input has {length} frames; the maximum is {MAX_FRAMES}")
        try:
            source = np.asarray(cast(Any, samples))  # no copy for arrays: size checked first
            if source.ndim >= 1 and source.shape[0] > MAX_FRAMES:
                raise AudioError(f"Input has {source.shape[0]} frames; the maximum is {MAX_FRAMES}")
            data = np.array(source, dtype=np.float64)
        except (TypeError, ValueError, OverflowError) as error:
            raise AudioError(f"Samples must be numeric: {error}") from error
        if data.ndim != 1 or data.size == 0:
            raise AudioError("Samples must be a non-empty 1-D array of numbers")
        if not bool(np.isfinite(data).all()):
            raise AudioError("Samples must be finite")

        peak = float(np.abs(data).max())
        if self._amount == 0.0 or peak == 0.0:
            return AudioBuffer(data, sample_rate)
        wet = _convolve(data, _impulse_response(self._decay, sample_rate, self._seed))
        wet_peak = float(np.abs(wet).max())
        if wet_peak > 0.0:
            wet = wet * (peak / wet_peak)
        return AudioBuffer((1.0 - self._amount) * data + self._amount * wet, sample_rate)
