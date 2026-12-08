"""SolfegeResult domain model (TDD section 11.3)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SolfegeResult:
    syllable: str
    source_pitch_class: str
    mapping_mode: str
