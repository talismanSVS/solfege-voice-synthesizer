"""SingingEvent domain model (TDD sections 11.5 and 16.1.1).

The complete event immediately before synthesis. It carries its parts without
validation of its own; the synthesis engine validates what it uses.
"""

from dataclasses import dataclass

from svs.domain.musical_event import MusicalEvent
from svs.domain.phonetic_event import PhoneticEvent
from svs.domain.solfege_result import SolfegeResult


@dataclass(frozen=True)
class SingingEvent:
    musical_event: MusicalEvent
    solfege: SolfegeResult
    phonetics: PhoneticEvent
    voice_id: str
