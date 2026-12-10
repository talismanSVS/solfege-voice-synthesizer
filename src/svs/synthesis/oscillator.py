"""SineOscillator: renders a sine tone as a mono AudioBuffer (TDD section 45.4.1).

Sample ``n`` is ``amplitude * sin(2*pi*frequency*n/sample_rate + phase)``. Each
call renders one event and keeps no state, so identical inputs give identical
output and no phase error accumulates.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math

import numpy as np

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError, InvalidDurationError, InvalidNoteError
from svs.domain.numeric import finite_float, short_repr

MAX_DURATION_SECONDS = 600.0


class SineOscillator:
    def __init__(self, sample_rate: int = 44100) -> None:
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"Sample rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        self._sample_rate = sample_rate

    @property
    def sample_rate(self) -> int:
        return self._sample_rate

    def generate(
        self,
        frequency: float,
        duration_seconds: float,
        amplitude: float = 1.0,
        phase: float = 0.0,
    ) -> AudioBuffer:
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
        level = finite_float(amplitude)
        if level is None or not 0.0 <= level <= 1.0:
            raise AudioError(f"Amplitude must be a number in [0, 1], got {short_repr(amplitude)}")
        offset = finite_float(phase)
        if offset is None:
            raise AudioError(f"Phase must be a finite number of radians, got {short_repr(phase)}")

        nyquist = self._sample_rate / 2
        if hz >= nyquist:
            raise AudioError(
                f"Frequency {hz} Hz is at or above the Nyquist limit {nyquist} Hz "
                f"for sample rate {self._sample_rate}"
            )
        frames = math.floor(seconds * self._sample_rate + 0.5)
        if frames > MAX_FRAMES:
            raise InvalidDurationError(
                f"Duration {seconds} s is {frames} frames at {self._sample_rate} Hz; "
                f"the maximum is {MAX_FRAMES}"
            )
        if frames < 1:
            raise InvalidDurationError(
                f"Duration {seconds} s is shorter than one frame at {self._sample_rate} Hz"
            )

        index = np.arange(frames, dtype=np.float64)
        samples = level * np.sin(2.0 * math.pi * hz * index / self._sample_rate + offset)
        return AudioBuffer(samples, self._sample_rate)
