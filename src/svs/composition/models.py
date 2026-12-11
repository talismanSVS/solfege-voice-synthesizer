"""Immutable composition models (TDD section 27).

Events are already expressed in seconds, the canonical internal unit. JSON parsing and
beat-to-second scheduling are separate components.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import cast

from svs.domain.errors import ValidationError
from svs.domain.musical_event import MusicalEvent
from svs.domain.numeric import finite_float, short_repr


def _name(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{label} must be a non-empty string, got {short_repr(value)}")
    return value


@dataclass(frozen=True)
class Track:
    """One voice line: a voice id and its events."""

    track_id: str
    voice_id: str
    events: Sequence[MusicalEvent]

    def __post_init__(self) -> None:
        _name(self.track_id, "track_id")
        _name(self.voice_id, "voice_id")
        raw: object = self.events
        if not isinstance(raw, (list, tuple)):
            raise ValidationError(
                f"events must be a list or tuple of MusicalEvent, got {short_repr(raw)}"
            )
        items: tuple[object, ...] = tuple(cast("list[object]", raw))
        events = tuple(item for item in items if isinstance(item, MusicalEvent))
        if len(events) != len(items):
            raise ValidationError("events must all be MusicalEvent objects")
        object.__setattr__(self, "events", events)


@dataclass(frozen=True)
class Composition:
    """A titled set of tracks with a tempo (kept for the later scheduler)."""

    title: str
    tempo_bpm: float
    tracks: Sequence[Track]

    def __post_init__(self) -> None:
        if not isinstance(self.title, str):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise ValidationError(f"title must be a string, got {short_repr(self.title)}")
        tempo = finite_float(self.tempo_bpm)
        if tempo is None or tempo <= 0:
            raise ValidationError(
                f"tempo_bpm must be a finite number above 0, got {short_repr(self.tempo_bpm)}"
            )
        raw: object = self.tracks
        if not isinstance(raw, (list, tuple)):
            raise ValidationError(f"tracks must be a list or tuple of Track, got {short_repr(raw)}")
        items: tuple[object, ...] = tuple(cast("list[object]", raw))
        tracks = tuple(item for item in items if isinstance(item, Track))
        if len(tracks) != len(items):
            raise ValidationError("tracks must all be Track objects")
        ids = [item.track_id for item in tracks]
        if len(set(ids)) != len(ids):
            raise ValidationError("track ids must be unique")
        object.__setattr__(self, "tempo_bpm", tempo)
        object.__setattr__(self, "tracks", tracks)
