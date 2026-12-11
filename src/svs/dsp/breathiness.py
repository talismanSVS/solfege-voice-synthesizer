"""BreathinessProcessor: blends seeded aspiration noise into a vocal signal (TDD 21.2).

``output = (1 - amount) * samples + amount * noise``, where ``noise`` is Gaussian noise
limited to an aspiration band and scaled so its peak equals the input's peak. The
noise depends only on the seed, the frame count and the sample rate, so processing is
stateless and deterministic.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

from collections.abc import Sized
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError, ConfigurationError
from svs.domain.numeric import finite_float, short_repr

BAND_LOW_HZ = 1000.0
BAND_HIGH_HZ = 8000.0
MAX_SEED = 2**32


def _unit_noise(frames: int, sample_rate: int, seed: int) -> NDArray[np.float64]:
    """Band-limited noise with unit peak (unshaped if no frequency bin is in the band)."""
    white = np.random.default_rng(seed).standard_normal(frames)
    high = min(BAND_HIGH_HZ, sample_rate / 2)
    low = min(BAND_LOW_HZ, high / 2)
    frequencies = np.fft.rfftfreq(frames, 1.0 / sample_rate)
    inside = (frequencies >= low) & (frequencies <= high)
    if inside.any():
        spectrum = np.fft.rfft(white)
        spectrum[~inside] = 0.0
        white = np.fft.irfft(spectrum, frames)
    peak = float(np.abs(white).max())
    return white / peak if peak > 0.0 else np.zeros(frames, dtype=np.float64)


class BreathinessProcessor:
    def process(self, samples: Any, amount: float, sample_rate: int, seed: int = 0) -> AudioBuffer:
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"Sample rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        mix = finite_float(amount)
        if mix is None or not 0.0 <= mix <= 1.0:
            raise ConfigurationError(
                f"amount must be a number from 0 to 1, got {short_repr(amount)}"
            )
        if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < MAX_SEED:
            raise ConfigurationError(
                f"seed must be an integer from 0 to {MAX_SEED - 1}, got {short_repr(seed)}"
            )

        if not isinstance(samples, np.ndarray) and isinstance(samples, Sized):
            length = len(samples)  # any sized input is checked before any conversion
            if length > MAX_FRAMES:
                raise AudioError(f"Input has {length} frames; the maximum is {MAX_FRAMES}")
        try:
            source = np.asarray(cast(Any, samples))  # no copy for arrays: the size is checked first
            if source.ndim >= 1 and source.shape[0] > MAX_FRAMES:
                raise AudioError(f"Input has {source.shape[0]} frames; the maximum is {MAX_FRAMES}")
            data = np.array(source, dtype=np.float64)
        except (TypeError, ValueError, OverflowError) as error:
            raise AudioError(f"Samples must be numeric: {error}") from error
        if data.ndim != 1 or data.size == 0:
            raise AudioError("Samples must be a non-empty 1-D array of numbers")
        if not bool(np.isfinite(data).all()):
            raise AudioError("Samples must be finite")

        if mix == 0.0:
            return AudioBuffer(data, sample_rate)
        peak = float(np.abs(data).max())
        if peak == 0.0:
            return AudioBuffer(data, sample_rate)
        noise = _unit_noise(data.size, sample_rate, seed) * peak
        return AudioBuffer((1.0 - mix) * data + mix * noise, sample_rate)
