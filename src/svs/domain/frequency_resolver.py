"""FrequencyResolver: MIDI note number -> frequency in Hz (TDD sections 13.1, 13.1.1).

Equal temperament: f = r * 2 ** ((midi_number - 69) / 12), where r is the
reference frequency of A4 (default 440 Hz, configurable within 400-480 Hz;
SRS-NOTE-005). The reference is fixed at construction.
"""

# Public methods validate untyped runtime input (SRS-ERR-001), so the isinstance
# checks on annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import math
from numbers import Real

from svs.domain.errors import ConfigurationError, InvalidNoteError

MIN_MIDI = 0
MAX_MIDI = 127


class FrequencyResolver:
    DEFAULT_REFERENCE_FREQUENCY = 440.0
    MIN_REFERENCE_FREQUENCY = 400.0
    MAX_REFERENCE_FREQUENCY = 480.0
    A4_MIDI = 69

    def __init__(self, reference_frequency: float = DEFAULT_REFERENCE_FREQUENCY) -> None:
        if (
            isinstance(reference_frequency, bool)
            or not isinstance(reference_frequency, Real)
            or not math.isfinite(reference_frequency)
            or not (
                self.MIN_REFERENCE_FREQUENCY <= reference_frequency <= self.MAX_REFERENCE_FREQUENCY
            )
        ):
            raise ConfigurationError(
                f"Reference frequency must be a number from "
                f"{self.MIN_REFERENCE_FREQUENCY} to {self.MAX_REFERENCE_FREQUENCY} Hz, "
                f"got {reference_frequency!r}"
            )
        self._reference_frequency = float(reference_frequency)

    @property
    def reference_frequency(self) -> float:
        return self._reference_frequency

    def resolve(self, midi_number: int) -> float:
        if isinstance(midi_number, bool) or not isinstance(midi_number, int):
            raise InvalidNoteError(f"MIDI number must be an integer, got {midi_number!r}")
        if not MIN_MIDI <= midi_number <= MAX_MIDI:
            raise InvalidNoteError(f"MIDI number out of range 0-127: {midi_number}")
        return self._reference_frequency * 2 ** ((midi_number - self.A4_MIDI) / 12)
