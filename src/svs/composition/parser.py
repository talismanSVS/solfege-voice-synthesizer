"""Composition parser: JSON text, decoded data or a file to a Composition (TDD section 28).

Separates file parsing from domain validation. Strict by design (SRS-SEC-003): unknown and
duplicate keys, non-finite numbers, booleans or strings for numbers and oversized input are
rejected, and nothing in the file is evaluated. The first problem found is reported with its
field path, and no partial composition is returned.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import cast

from svs.composition.models import Composition, Track
from svs.composition.scheduler import CompositionScheduler
from svs.domain.errors import InvalidDurationError, SVSError, ValidationError
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.domain.numeric import finite_float, short_repr

MAX_COMPOSITION_BYTES = 10 * 1024 * 1024
MAX_TRACKS = 64
MAX_EVENTS = 100_000
TIME_UNITS = ("seconds", "beats")
MAPPING_MODES = ("fixed_do",)

_ROOT_REQUIRED = ("title", "tempo_bpm", "tracks")
_ROOT_OPTIONAL = ("mapping_mode", "time_unit")
_TRACK_REQUIRED = ("track_id", "voice", "events")
_EVENT_REQUIRED = ("note", "start", "duration", "velocity")


def _error(path: str, message: str, kind: type[SVSError] = ValidationError) -> SVSError:
    return kind(f"{path}: {message}" if path else message)


def _unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError(f"duplicate key {short_repr(key)}")
        result[key] = value
    return result


def _reject_constant(name: str) -> object:
    raise ValidationError(f"non-finite number {name} is not allowed")


def _object(
    value: object, path: str, required: tuple[str, ...], optional: tuple[str, ...] = ()
) -> dict[str, object]:
    if not isinstance(value, Mapping):
        raise _error(path or "composition", f"must be an object, got {short_repr(value)}")
    data = cast("dict[object, object]", value)
    for key in data:
        if key not in required and key not in optional:
            raise _error(path or "composition", f"unknown field {short_repr(key)}")
    for key in required:
        if key not in data:
            raise _error(f"{path}.{key}" if path else key, "is required")
    return cast("dict[str, object]", data)


def _list(value: object, path: str) -> tuple[object, ...]:
    if not isinstance(value, (list, tuple)):
        raise _error(path, f"must be a list, got {short_repr(value)}")
    return tuple(cast("list[object]", value))


class CompositionParser:
    """Stateless parser."""

    def parse(self, text: str) -> Composition:
        """Parse JSON ``text``."""
        if not isinstance(text, str):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise ValidationError(f"composition text must be a string, got {short_repr(text)}")
        if len(text.encode("utf-8", "surrogatepass")) > MAX_COMPOSITION_BYTES:
            raise ValidationError("composition text is too large")
        try:
            data: object = json.loads(
                text, object_pairs_hook=_unique_pairs, parse_constant=_reject_constant
            )
        except json.JSONDecodeError as error:
            raise ValidationError(
                f"malformed JSON at line {error.lineno} column {error.colno}: {error.msg}"
            ) from error
        except RecursionError as error:
            raise ValidationError("composition is nested too deeply") from error
        return self.parse_data(data)

    def parse_file(self, path: str | Path) -> Composition:
        """Parse a UTF-8 JSON file."""
        if isinstance(path, bytes) or not isinstance(path, (str, Path)):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise ValidationError(f"path must be a string or Path, got {short_repr(path)}")
        target = Path(path)
        if not target.is_file():
            raise ValidationError(f"composition file not found: {target.name}")
        try:
            if target.stat().st_size > MAX_COMPOSITION_BYTES:
                raise ValidationError("composition file is too large")
            text = target.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            raise ValidationError("composition file is not valid UTF-8") from error
        except OSError as error:
            raise ValidationError(f"composition file cannot be read: {error.strerror}") from error
        return self.parse(text)

    def parse_data(self, data: object) -> Composition:
        """Validate already-decoded data (a mapping) and build a Composition."""
        root = _object(data, "", _ROOT_REQUIRED, _ROOT_OPTIONAL)
        title = root["title"]
        if not isinstance(title, str):
            raise _error("title", f"must be a string, got {short_repr(title)}")
        tempo = finite_float(root["tempo_bpm"])
        if tempo is None or tempo <= 0.0:
            raise _error(
                "tempo_bpm",
                f"must be a finite number above 0, got {short_repr(root['tempo_bpm'])}",
            )
        mode = root.get("mapping_mode", "fixed_do")
        if mode not in MAPPING_MODES:
            raise _error("mapping_mode", f"only 'fixed_do' is supported, got {short_repr(mode)}")
        unit = root.get("time_unit", "seconds")
        if unit not in TIME_UNITS:
            raise _error("time_unit", f"must be 'seconds' or 'beats', got {short_repr(unit)}")

        track_items = _list(root["tracks"], "tracks")
        if len(track_items) > MAX_TRACKS:
            raise _error("tracks", f"at most {MAX_TRACKS} tracks are allowed")
        total = 0
        tracks: list[Track] = []
        for index, item in enumerate(track_items):
            where = f"tracks[{index}]"
            fields = _object(item, where, _TRACK_REQUIRED)
            event_items = _list(fields["events"], f"{where}.events")
            total += len(event_items)
            if total > MAX_EVENTS:
                raise _error(f"{where}.events", f"at most {MAX_EVENTS} events are allowed")
            events = tuple(
                self._event(event, f"{where}.events[{position}]", unit == "beats", tempo)
                for position, event in enumerate(event_items)
            )
            try:
                tracks.append(
                    Track(cast("str", fields["track_id"]), cast("str", fields["voice"]), events)
                )
            except SVSError as error:
                raise _error(where, str(error), type(error)) from error
        try:
            return Composition(title, tempo, tuple(tracks))
        except SVSError as error:
            raise _error("tracks", str(error), type(error)) from error

    def _event(self, raw: object, where: str, beats: bool, tempo: float) -> MusicalEvent:
        item = _object(raw, where, _EVENT_REQUIRED)
        try:
            note = NoteParser().parse(cast("str", item["note"]))
        except SVSError as error:
            raise _error(f"{where}.note", str(error), type(error)) from error
        start = finite_float(item["start"])
        if start is None or start < 0.0:
            raise _error(
                f"{where}.start",
                f"must be a finite number >= 0, got {short_repr(item['start'])}",
            )
        duration = finite_float(item["duration"])
        if duration is None or duration <= 0.0:
            raise _error(
                f"{where}.duration",
                f"must be a finite number above 0, got {short_repr(item['duration'])}",
                InvalidDurationError,
            )
        velocity = finite_float(item["velocity"])
        if velocity is None or not 0.0 <= velocity <= 1.0:
            raise _error(
                f"{where}.velocity",
                f"must be a number from 0.0 to 1.0, got {short_repr(item['velocity'])}",
            )
        if beats:
            scheduler = CompositionScheduler()
            try:
                start = scheduler.beats_to_seconds(start, tempo)
                duration = scheduler.beats_to_seconds(duration, tempo)
            except SVSError as error:
                raise _error(where, str(error), type(error)) from error
        return MusicalEvent(note, start, duration, velocity)
