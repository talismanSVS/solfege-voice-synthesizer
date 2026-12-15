"""AudioMixer: aligns, pans, sums and protects tracks (TDD section 31.1).

Each ``MixerTrack`` is placed on a shared timeline (start rounded half up to a frame),
scaled by its gain and panned into a mono or stereo master, summed in order in float64,
then protected against clipping. The mixer is stateless and deterministic.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from dataclasses import dataclass
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES
from svs.domain.errors import AudioError, ConfigurationError
from svs.domain.numeric import finite_float, short_repr

MAX_TRACK_GAIN = 16.0
CLIPPING_STRATEGIES = ("normalize", "hard_clip", "none")


class MixerTrack:
    """An audio buffer with its start time, gain and pan (immutable)."""

    __slots__ = ("_buffer", "_gain", "_pan", "_start_seconds")

    def __init__(
        self,
        buffer: AudioBuffer,
        start_seconds: float = 0.0,
        gain: float = 1.0,
        pan: float = 0.0,
    ) -> None:
        if not isinstance(buffer, AudioBuffer):
            raise AudioError(f"buffer must be an AudioBuffer, got {short_repr(buffer)}")
        start = finite_float(start_seconds)
        if start is None or start < 0.0:
            raise ConfigurationError(
                f"start_seconds must be a finite number >= 0, got {short_repr(start_seconds)}"
            )
        gain_value = finite_float(gain)
        if gain_value is None or not 0.0 <= gain_value <= MAX_TRACK_GAIN:
            raise ConfigurationError(
                f"gain must be a number from 0 to {MAX_TRACK_GAIN:g}, got {short_repr(gain)}"
            )
        pan_value = finite_float(pan)
        if pan_value is None or not -1.0 <= pan_value <= 1.0:
            raise ConfigurationError(f"pan must be a number from -1 to 1, got {short_repr(pan)}")
        object.__setattr__(self, "_buffer", buffer)
        object.__setattr__(self, "_start_seconds", start)
        object.__setattr__(self, "_gain", gain_value)
        object.__setattr__(self, "_pan", pan_value)

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError(f"MixerTrack is immutable; cannot set {name!r}")

    @property
    def buffer(self) -> AudioBuffer:
        return self._buffer

    @property
    def start_seconds(self) -> float:
        return self._start_seconds

    @property
    def gain(self) -> float:
        return self._gain

    @property
    def pan(self) -> float:
        return self._pan


@dataclass(frozen=True)
class MixResult:
    buffer: AudioBuffer
    peak_before_protection: float
    clipped: bool
    gain_applied: float
    clipped_samples: int


def _add_track(master: NDArray[np.float64], track: MixerTrack, start: int, channels: int) -> None:
    source = track.buffer.samples * track.gain
    stop = start + track.buffer.frame_count
    if channels == 1:
        master[start:stop] += source if track.buffer.channels == 1 else source.mean(axis=1)
    elif track.buffer.channels == 1:
        theta = (track.pan + 1.0) * math.pi / 4.0
        master[start:stop, 0] += math.cos(theta) * source
        master[start:stop, 1] += math.sin(theta) * source
    else:
        master[start:stop, 0] += (1.0 - max(0.0, track.pan)) * source[:, 0]
        master[start:stop, 1] += (1.0 + min(0.0, track.pan)) * source[:, 1]


def validate_mix_options(channels: object, clipping: object) -> None:
    """Check the master options; the renderer and the API call this before doing any work."""
    if isinstance(channels, bool) or not isinstance(channels, int) or channels not in (1, 2):
        raise ConfigurationError(f"channels must be 1 or 2, got {short_repr(channels)}")
    if not isinstance(clipping, str) or clipping not in CLIPPING_STRATEGIES:
        raise ConfigurationError(
            f"clipping must be one of {', '.join(CLIPPING_STRATEGIES)}, got {short_repr(clipping)}"
        )


class AudioMixer:
    def mix(self, tracks: Any, channels: int = 1, clipping: str = "normalize") -> AudioBuffer:
        return self.mix_detailed(tracks, channels, clipping).buffer

    def mix_detailed(
        self, tracks: Any, channels: int = 1, clipping: str = "normalize"
    ) -> MixResult:
        validate_mix_options(channels, clipping)
        if not isinstance(tracks, (list, tuple)) or not tracks:
            raise AudioError(
                f"tracks must be a non-empty list or tuple, got {short_repr(cast(object, tracks))}"
            )

        members: list[MixerTrack] = []
        for entry in cast(list[Any], tracks):  # pyright: ignore[reportUnnecessaryCast]
            if isinstance(entry, AudioBuffer):
                entry = MixerTrack(entry)
            if not isinstance(entry, MixerTrack):
                raise AudioError(
                    f"Each track must be a MixerTrack or AudioBuffer, got {short_repr(entry)}"
                )
            members.append(entry)
        sample_rate = members[0].buffer.sample_rate
        if any(member.buffer.sample_rate != sample_rate for member in members):
            raise AudioError("All tracks must have the same sample rate")

        placed: list[tuple[MixerTrack, int]] = []
        total = 0
        for member in members:
            position = member.start_seconds * sample_rate + 0.5
            if not math.isfinite(position) or position > MAX_FRAMES:
                raise AudioError(
                    f"Track start {member.start_seconds} s is beyond the {MAX_FRAMES}-frame limit"
                )
            start = math.floor(position)
            placed.append((member, start))
            total = max(total, start + member.buffer.frame_count)
        if total > MAX_FRAMES:
            raise AudioError(f"The mix would be {total} frames; the maximum is {MAX_FRAMES}")

        shape = (total, 2) if channels == 2 else (total,)
        master: NDArray[np.float64] = np.zeros(shape, dtype=np.float64)
        for member, start in placed:
            _add_track(master, member, start, channels)

        magnitude = np.abs(master)
        peak = float(magnitude.max())
        over = int((magnitude > 1.0).sum())
        gain_applied = 1.0
        if clipping == "normalize" and peak > 1.0:
            gain_applied = 1.0 / peak
            master = master * gain_applied
        elif clipping == "hard_clip":
            master = np.minimum(np.maximum(master, -1.0), 1.0)
        return MixResult(
            buffer=AudioBuffer(master, sample_rate, channels),
            peak_before_protection=peak,
            clipped=peak > 1.0,
            gain_applied=gain_applied,
            clipped_samples=over,
        )
