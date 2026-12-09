"""MusicalEvent domain model (TDD sections 11.2 and 16.1.1).

Validated at construction. Numbers must be finite, non-boolean reals and are
stored as floats. ``velocity`` is normalized (0.0 to 1.0); adapters convert MIDI
velocity by dividing by 127.
"""

# Validation checks untyped runtime input, so isinstance checks on annotated
# fields are intentional.
# pyright: reportUnnecessaryIsInstance=false

from dataclasses import dataclass

from svs.domain.errors import InvalidDurationError, ValidationError
from svs.domain.musical_note import MusicalNote
from svs.domain.numeric import finite_float, short_repr


@dataclass(frozen=True)
class MusicalEvent:
    note: MusicalNote
    start_time_seconds: float
    duration_seconds: float
    velocity: float

    def __post_init__(self) -> None:
        if not isinstance(self.note, MusicalNote):
            raise ValidationError(f"note must be a MusicalNote, got {short_repr(self.note)}")
        start = finite_float(self.start_time_seconds)
        if start is None or start < 0.0:
            raise ValidationError(
                f"start_time_seconds must be a finite number >= 0, "
                f"got {short_repr(self.start_time_seconds)}"
            )
        duration = finite_float(self.duration_seconds)
        if duration is None or duration <= 0.0:
            raise InvalidDurationError(
                f"duration_seconds must be a finite number above 0, "
                f"got {short_repr(self.duration_seconds)}"
            )
        velocity = finite_float(self.velocity)
        if velocity is None or not 0.0 <= velocity <= 1.0:
            raise ValidationError(
                f"velocity must be a number from 0.0 to 1.0, got {short_repr(self.velocity)}"
            )
        object.__setattr__(self, "start_time_seconds", start)
        object.__setattr__(self, "duration_seconds", duration)
        object.__setattr__(self, "velocity", velocity)
