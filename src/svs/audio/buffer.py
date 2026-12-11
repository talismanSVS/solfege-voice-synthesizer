"""AudioBuffer: validated, immutable-by-convention audio sample container.

Mono data has shape ``(frames,)`` and stereo data ``(frames, 2)``. Samples are
stored as a read-only float64 NumPy array copied from the caller's data. NaN,
infinities, and empty data are rejected at construction (TDD section 30.1.1).
Values beyond [-1.0, 1.0] are allowed as mixing headroom; clipping protection
is applied at the output stage.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

from typing import Any

import numpy as np
from numpy.typing import NDArray

from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError
from svs.domain.numeric import short_repr

_VALID_CHANNELS = (1, 2)


class AudioBuffer:
    def __init__(self, samples: Any, sample_rate: int, channels: int = 1) -> None:
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"Sample rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        if (
            isinstance(channels, bool)
            or not isinstance(channels, int)
            or channels not in _VALID_CHANNELS
        ):
            raise AudioError(f"Channel count must be 1 or 2, got {short_repr(channels)}")

        try:
            source = np.asarray(samples)  # no copy for arrays: the size is checked first
            if source.ndim >= 1 and source.shape[0] > MAX_FRAMES:
                raise AudioError(
                    f"Audio buffer has {source.shape[0]} frames; the maximum is {MAX_FRAMES}"
                )
            data = np.array(source, dtype=np.float64, copy=True)
        except (TypeError, ValueError, OverflowError) as error:
            raise AudioError(f"Samples must be numeric: {error}") from error

        if data.size == 0:
            raise AudioError("Audio buffer is empty: at least one frame is required")
        expected_dims = 1 if channels == 1 else 2
        if data.ndim != expected_dims or (channels == 2 and data.shape[1] != 2):
            raise AudioError(
                f"Samples of shape {data.shape} do not match {channels} channel(s); "
                "expected (frames,) for mono or (frames, 2) for stereo"
            )
        invalid = int((~np.isfinite(data)).sum())
        if invalid:
            raise AudioError(f"Samples must be finite: {invalid} NaN or infinite value(s) found")

        # Back the array with immutable bytes so callers cannot re-enable writing.
        frozen: NDArray[np.float64] = np.ndarray(
            shape=data.shape, dtype=np.float64, buffer=data.tobytes()
        )
        self._samples = frozen
        self._sample_rate = sample_rate
        self._channels = channels

    @property
    def samples(self) -> NDArray[np.float64]:
        return self._samples

    @property
    def sample_rate(self) -> int:
        return self._sample_rate

    @property
    def channels(self) -> int:
        return self._channels

    @property
    def frame_count(self) -> int:
        return int(self._samples.shape[0])

    def __len__(self) -> int:
        return self.frame_count

    @property
    def duration_seconds(self) -> float:
        return self.frame_count / self._sample_rate

    @property
    def peak(self) -> float:
        return float(np.abs(self._samples).max())

    @property
    def rms(self) -> float:
        return float(np.sqrt(np.mean(np.square(self._samples))))

    def __repr__(self) -> str:
        return (
            f"AudioBuffer(frames={self.frame_count}, sample_rate={self._sample_rate}, "
            f"channels={self._channels})"
        )
