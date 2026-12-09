"""NoteParser: scientific pitch notation / MIDI number -> MusicalNote.

Conventions: C4 = MIDI 60, A4 = 440 Hz, equal temperament.

Normalization (SRS-NOTE-004): every note is re-derived from its MIDI number
and spelled with sharps, so "Db4" -> "C#4" and "Cb4" -> "B3". Pitch is
never changed by normalization. Parsing is case-sensitive and strict.
"""

# Public methods validate untyped runtime input (SRS-ERR-001), so the isinstance
# checks on annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import re

from svs.domain.errors import InvalidNoteError
from svs.domain.frequency_resolver import FrequencyResolver
from svs.domain.musical_note import MusicalNote

_PITCH_CLASSES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_NATURAL_SEMITONES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_ACCIDENTAL_OFFSET = {"": 0, "#": 1, "b": -1}
_NOTE_PATTERN = re.compile(r"([A-G])([#b]?)(-?\d+)")

_MIN_MIDI = 0
_MAX_MIDI = 127


class NoteParser:
    def __init__(self, frequency_resolver: FrequencyResolver | None = None) -> None:
        self._frequencies = (
            frequency_resolver if frequency_resolver is not None else FrequencyResolver()
        )

    def parse(self, value: str) -> MusicalNote:
        if not isinstance(value, str):
            raise InvalidNoteError(f"Note must be a string, got {value!r}")
        match = _NOTE_PATTERN.fullmatch(value)
        if match is None:
            raise InvalidNoteError(f"Invalid note: {value!r}")
        letter, accidental, octave = match.groups()
        midi = 12 * (int(octave) + 1) + _NATURAL_SEMITONES[letter] + _ACCIDENTAL_OFFSET[accidental]
        if not _MIN_MIDI <= midi <= _MAX_MIDI:
            raise InvalidNoteError(f"Note out of MIDI range 0-127: {value!r}")
        return self.from_midi(midi)

    def from_midi(self, midi_number: int) -> MusicalNote:
        if isinstance(midi_number, bool) or not isinstance(midi_number, int):
            raise InvalidNoteError(f"MIDI number must be an integer, got {midi_number!r}")
        if not _MIN_MIDI <= midi_number <= _MAX_MIDI:
            raise InvalidNoteError(f"MIDI number out of range 0-127: {midi_number}")
        pitch_class = _PITCH_CLASSES[midi_number % 12]
        octave = midi_number // 12 - 1
        return MusicalNote(
            midi_number=midi_number,
            note_name=f"{pitch_class}{octave}",
            pitch_class=pitch_class,
            octave=octave,
            frequency=self._frequencies.resolve(midi_number),
        )
