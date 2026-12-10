"""EnvelopeGenerator: a linear ADSR gain curve (TDD section 19.4).

The curve covers the whole event, release included. Sample ``i`` is at
``t = i / sample_rate``; the envelope ends at the last sample's time, where a
release reaches exactly zero. Segments longer than the event are scaled down
proportionally. The result is a control curve (gains in [0, 1]), not audio.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math

import numpy as np
from numpy.typing import NDArray

from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError, ConfigurationError, InvalidDurationError
from svs.domain.numeric import finite_float, short_repr
from svs.synthesis.oscillator import MAX_DURATION_SECONDS

MIN_FRAMES = 2


def _segment_seconds(name: str, value: object) -> float:
    seconds = finite_float(value)
    if seconds is None or seconds < 0.0:
        raise ConfigurationError(f"{name} must be a finite number >= 0, got {short_repr(value)}")
    return seconds


class EnvelopeGenerator:
    def generate(
        self,
        duration_seconds: float,
        sample_rate: int,
        attack_seconds: float,
        decay_seconds: float,
        sustain_level: float,
        release_seconds: float,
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
        attack = _segment_seconds("attack_seconds", attack_seconds)
        decay = _segment_seconds("decay_seconds", decay_seconds)
        release = _segment_seconds("release_seconds", release_seconds)
        sustain = finite_float(sustain_level)
        if sustain is None or not 0.0 <= sustain <= 1.0:
            raise ConfigurationError(
                f"sustain_level must be a number from 0 to 1, got {short_repr(sustain_level)}"
            )

        frames = math.floor(seconds * sample_rate + 0.5)
        if frames > MAX_FRAMES:
            raise InvalidDurationError(
                f"Duration {seconds} s is {frames} frames at {sample_rate} Hz; "
                f"the maximum is {MAX_FRAMES}"
            )
        if frames < MIN_FRAMES:
            raise InvalidDurationError(
                f"Duration {seconds} s is under {MIN_FRAMES} frames at {sample_rate} Hz"
            )
        end_time = (frames - 1) / sample_rate

        total = attack + decay + release
        if total > end_time:
            scale = end_time / total
            attack, decay, release = attack * scale, decay * scale, release * scale

        time = np.arange(frames, dtype=np.float64) / sample_rate
        level = np.full(frames, sustain, dtype=np.float64)
        if decay > 0.0:
            in_decay = (time >= attack) & (time < attack + decay)
            level[in_decay] = 1.0 - (1.0 - sustain) * (time[in_decay] - attack) / decay
        if attack > 0.0:
            in_attack = time < attack
            level[in_attack] = time[in_attack] / attack
        if release > 0.0:
            release_start = end_time - release
            in_release = time >= release_start
            level[in_release] = np.maximum(
                0.0, sustain * (1.0 - (time[in_release] - release_start) / release)
            )
            level[-1] = 0.0
        level.setflags(write=False)
        return level
