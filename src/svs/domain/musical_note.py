"""MusicalNote domain model (TDD section 11.1)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MusicalNote:
    midi_number: int
    note_name: str
    pitch_class: str
    octave: int
    frequency: float
