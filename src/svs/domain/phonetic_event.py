"""PhoneticEvent domain model (Canonical Definitions section 2).

The vowel duration is derived, not stored:
``duration_seconds - onset_duration_seconds - ending_duration_seconds``.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class PhoneticEvent:
    syllable: str
    onset: str | None
    vowel: str
    ending: str | None
    duration_seconds: float
    onset_duration_seconds: float = 0.0
    ending_duration_seconds: float = 0.0
