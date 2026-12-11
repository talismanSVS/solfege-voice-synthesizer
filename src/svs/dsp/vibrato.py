"""VibratoProcessor: an instantaneous-frequency curve with vibrato (TDD section 20.4).

Sample ``i`` (at ``t = i / sample_rate``) has the frequency
``base * (1 + depth * sin(2*pi*rate*(t - delay)))`` once ``t >= delay`` and exactly
``base`` before that. This is a control curve only; it does not make an oscillator
use it.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math

import numpy as np
from numpy.typing import NDArray

from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
)
from svs.domain.numeric import finite_float, short_repr
from svs.synthesis.oscillator import MAX_DURATION_SECONDS


class VibratoProcessor:
    def generate_frequency_curve(
        self,
        base_frequency: float,
        duration_seconds: float,
        rate_hz: float,
        depth: float,
        sample_rate: int,
        delay_seconds: float = 0.0,
        enabled: bool = True,
    ) -> NDArray[np.float64]:
        if (
            isinstance(sample_rate, bool)
            or not isinstance(sample_rate, int)
            or not 0 < sample_rate <= MAX_SAMPLE_RATE
        ):
            raise AudioError(
                f"Sample rate must be an integer from 1 to {MAX_SAMPLE_RATE}, "
                f"got {short_repr(sample_rate)}"
            )
        base = finite_float(base_frequency)
        if base is None or base <= 0.0:
            raise InvalidNoteError(
                f"Base frequency must be a finite number above 0 Hz, got "
                f"{short_repr(base_frequency)}"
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
        rate = finite_float(rate_hz)
        if rate is None or rate <= 0.0:
            raise ConfigurationError(
                f"rate_hz must be a finite number above 0, got {short_repr(rate_hz)}"
            )
        if rate >= sample_rate / 2:
            raise ConfigurationError(
                f"rate_hz must be below half the sample rate ({sample_rate / 2:g} Hz), "
                f"got {short_repr(rate_hz)}"
            )
        fraction = finite_float(depth)
        if fraction is None or not 0.0 <= fraction < 1.0:
            raise ConfigurationError(
                f"depth must be a number from 0 up to (not including) 1, got {short_repr(depth)}"
            )
        delay = finite_float(delay_seconds)
        if delay is None or delay < 0.0:
            raise ConfigurationError(
                f"delay_seconds must be a finite number >= 0, got {short_repr(delay_seconds)}"
            )
        if not isinstance(enabled, bool):
            raise ConfigurationError(f"enabled must be a bool, got {short_repr(enabled)}")

        nyquist = sample_rate / 2
        if base * (1.0 + fraction) >= nyquist:
            raise AudioError(
                f"The highest vibrato frequency {base * (1.0 + fraction)} Hz is at or above "
                f"the Nyquist limit {nyquist} Hz for sample rate {sample_rate}"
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

        if not enabled or fraction == 0.0:
            curve = np.full(frames, base, dtype=np.float64)
        else:
            time = np.arange(frames, dtype=np.float64) / sample_rate
            modulation = np.zeros(frames, dtype=np.float64)
            active = time >= delay
            modulation[active] = np.sin(2.0 * math.pi * rate * (time[active] - delay))
            curve = base * (1.0 + fraction * modulation)
        curve.setflags(write=False)
        return curve
