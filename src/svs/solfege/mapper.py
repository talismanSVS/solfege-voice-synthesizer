"""Solfege mapping strategies (TDD section 14).

``FixedDoMapper`` maps the seven natural pitch classes to Do..Ti regardless
of octave. Until a chromatic convention is approved (SRS-SOL-004) it rejects
accidentals with ``SolfegeMappingError`` instead of guessing a syllable.
"""

# Public methods validate untyped runtime input, so the isinstance check on the
# annotated parameter is intentional.
# pyright: reportUnnecessaryIsInstance=false

from abc import ABC, abstractmethod

from svs.domain.errors import SolfegeMappingError
from svs.domain.musical_note import MusicalNote
from svs.domain.solfege_result import SolfegeResult


class SolfegeMapper(ABC):
    @abstractmethod
    def map(self, note: MusicalNote) -> SolfegeResult:
        """Map a note to a Solfege result."""


class FixedDoMapper(SolfegeMapper):
    MAPPING = {
        "C": "Do",
        "D": "Re",
        "E": "Mi",
        "F": "Fa",
        "G": "Sol",
        "A": "La",
        "B": "Ti",
    }

    def map(self, note: MusicalNote) -> SolfegeResult:
        if not isinstance(note, MusicalNote):
            raise SolfegeMappingError(f"Expected a MusicalNote, got {note!r}")
        syllable = self.MAPPING.get(note.pitch_class)
        if syllable is None:
            raise SolfegeMappingError(
                f"Fixed-Do mapping does not support pitch class {note.pitch_class!r}"
            )
        return SolfegeResult(
            syllable=syllable,
            source_pitch_class=note.pitch_class,
            mapping_mode="fixed_do",
        )
