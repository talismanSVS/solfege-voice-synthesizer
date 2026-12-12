"""Composition scheduler (TDD section 27.1, TSD section 31).

Seconds are the canonical internal time. The scheduler converts beats to seconds and puts
each track's events in start-time order; it never merges, trims, delays or drops events.
"""

from __future__ import annotations

import dataclasses
import math

from svs.composition.models import Composition
from svs.domain.errors import SynthesisError, ValidationError
from svs.domain.numeric import finite_float, short_repr


class CompositionScheduler:
    """Stateless scheduler."""

    def beats_to_seconds(self, beats: float, tempo_bpm: float) -> float:
        """Convert ``beats`` to seconds at ``tempo_bpm``: ``beats * 60 / tempo_bpm``."""
        count = finite_float(beats)
        tempo = finite_float(tempo_bpm)
        if count is None or count < 0.0:
            raise ValidationError(f"beats must be a finite number >= 0, got {short_repr(beats)}")
        if tempo is None or tempo <= 0.0:
            raise ValidationError(
                f"tempo_bpm must be a finite number above 0, got {short_repr(tempo_bpm)}"
            )
        seconds = count * 60.0 / tempo
        if not math.isfinite(seconds):
            raise ValidationError(
                f"{short_repr(beats)} beats at {short_repr(tempo_bpm)} BPM is not a finite time"
            )
        return seconds

    def schedule(self, composition: Composition) -> Composition:
        """Return ``composition`` with each track's events in stable start-time order."""
        if not isinstance(composition, Composition):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise SynthesisError(
                f"composition must be a Composition, got {short_repr(composition)}"
            )
        tracks = tuple(
            dataclasses.replace(
                track,
                events=tuple(sorted(track.events, key=lambda event: event.start_time_seconds)),
            )
            for track in composition.tracks
        )
        return dataclasses.replace(composition, tracks=tracks)
