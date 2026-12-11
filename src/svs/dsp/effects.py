"""AudioEffect interface and EffectChain (TDD sections 22.1 and 22.2).

An effect transforms a mono signal and returns a mono ``AudioBuffer``. Parameters
are set at construction; ``process`` keeps no state. ``EffectChain`` applies a
sequence of effects in order and is itself an effect, so chains nest.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

from abc import ABC, abstractmethod
from collections.abc import Sized
from typing import Any, cast

import numpy as np

from svs.audio.buffer import AudioBuffer
from svs.audio.limits import MAX_FRAMES, MAX_SAMPLE_RATE
from svs.domain.errors import AudioError, ConfigurationError
from svs.domain.numeric import short_repr


class AudioEffect(ABC):
    @abstractmethod
    def process(self, samples: Any, sample_rate: int) -> AudioBuffer:
        """Apply the effect to ``samples`` (a 1-D array-like) at ``sample_rate``."""


class EffectChain(AudioEffect):
    def __init__(self, effects: Any) -> None:
        if not isinstance(effects, (list, tuple)):
            raise ConfigurationError(
                f"effects must be a list or tuple of AudioEffect, got {short_repr(effects)}"
            )
        members: list[AudioEffect] = []
        for effect in cast(list[Any], list(effects)):  # pyright: ignore[reportUnknownArgumentType]
            if not isinstance(effect, AudioEffect):
                raise ConfigurationError(
                    f"Every effect must be an AudioEffect, got {short_repr(effect)}"
                )
            members.append(effect)
        self._effects = tuple(members)

    @property
    def effects(self) -> tuple[AudioEffect, ...]:
        return self._effects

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
        if not self._effects:
            if not isinstance(samples, np.ndarray) and isinstance(samples, Sized):
                length = len(samples)  # any sized input is checked before any conversion
                if length > MAX_FRAMES:
                    raise AudioError(f"Input has {length} frames; the maximum is {MAX_FRAMES}")
            return AudioBuffer(samples, sample_rate)
        result = self._effects[0].process(samples, sample_rate)
        for effect in self._effects[1:]:
            result = effect.process(result.samples, sample_rate)
        return result
