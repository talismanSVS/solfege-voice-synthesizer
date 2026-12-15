"""Listening evaluation protocol (QA 6.6 and 17.7, QMP 47 to 49, TDD 42.5).

The automated tests measure signals; whether the output sounds right needs people. This module
does not judge sound. It makes a listening session repeatable: ``build_listening_package``
renders a fixed set of stimuli with the real renderer and writes them with a manifest and a
blank form bound to that manifest, and ``evaluate_record`` turns a completed form into a
Pass / Fail / Needs Review result plus per-requirement evidence. The result is evidence only; it
never changes the RTM. The protocol is not blind: stimulus ids and the playback order are
visible to the reviewer.

Run it with ``python -m svs.evaluation prepare DIR`` and
``python -m svs.evaluation summarize --record FILE --package DIR``.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime
import hashlib
import json
import re
import shutil
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, cast

import numpy as np

import svs
from svs.api import DEFAULT_VOICES_DIRECTORY
from svs.audio.wav import WavOutputAdapter
from svs.composition.models import Composition, Track
from svs.composition.renderer import OfflineRenderer
from svs.domain.errors import SVSError, ValidationError
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.domain.numeric import short_repr
from svs.domain.voice_profile import VoiceProfile
from svs.voices.registry import VoiceRegistry

CATEGORIES: tuple[str, ...] = (
    "Pitch",
    "Solfège Identity",
    "Vowel Quality",
    "Consonant Articulation",
    "Envelope",
    "Vibrato",
    "Breathiness",
    "Effects",
    "Artifacts",
    "Stereo Placement",
    "Overall Quality",
)
MIN_PASSING_SCORE = 3
REQUIREMENTS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "Vowel Quality": ("SRS-SYN-003",),
        "Envelope": ("SRS-SYN-004",),
        "Vibrato": ("SRS-EXP-002",),
        "Breathiness": ("SRS-EXP-005",),
        "Effects": ("SRS-EXP-003",),
        "Stereo Placement": ("SRS-CHOIR-004",),
        "Overall Quality": ("SRS-CORE-003",),
    }
)

_FORMAT = 1
_BIT_DEPTH = 16
_SCALE_LABELS = {1: "Unacceptable", 2: "Poor", 3: "Acceptable", 4: "Good", 5: "Excellent"}
_MAX_COMMENT = 1000
_MAX_TEXT = 200
_VELOCITY = 0.8
_REVIEWER_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
_STIMULUS_FILE = re.compile(r"[a-z0-9-]+\.wav")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_SYLLABLES = (
    ("do", "C4"),
    ("re", "D4"),
    ("mi", "E4"),
    ("fa", "F4"),
    ("sol", "G4"),
    ("la", "A4"),
    ("ti", "B4"),
)
_SCALE = ("C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5")
_VOICE_NOTES = (("soprano", "C5"), ("alto", "C4"), ("tenor", "C4"), ("bass", "C3"))
_CHOIR = (("soprano", "C5", -0.6), ("alto", "G4", -0.2), ("tenor", "E4", 0.2), ("bass", "C3", 0.6))
_OVERALL = ("Overall Quality",)


@dataclass(frozen=True)
class _Part:
    voice: str
    notes: tuple[tuple[str, float, float], ...]  # note name, start, duration (seconds)
    pan: float = 0.0
    overrides: tuple[tuple[str, object], ...] = ()


@dataclass(frozen=True)
class _Stimulus:
    stimulus_id: str
    categories: tuple[str, ...]
    description: str
    parts: tuple[_Part, ...]
    channels: int = 1


def _one(voice: str, note: str, seconds: float, **overrides: object) -> tuple[_Part, ...]:
    return (_Part(voice, ((note, 0.0, seconds),), 0.0, tuple(sorted(overrides.items()))),)


def _stimuli() -> tuple[_Stimulus, ...]:
    syllable = ("Pitch", "Solfège Identity", "Vowel Quality", "Consonant Articulation")
    items: list[_Stimulus] = [
        _Stimulus(
            f"syllable-{name}", syllable, f"Alto sings {name} on {note}", _one("alto", note, 1.0)
        )
        for name, note in _SYLLABLES
    ]
    scale = tuple((note, 0.6 * index, 0.5) for index, note in enumerate(_SCALE))
    items.append(
        _Stimulus(
            "scale-ascending",
            ("Pitch", "Solfège Identity", "Artifacts"),
            "Alto sings an ascending octave scale",
            (_Part("alto", scale),),
        )
    )
    items.extend(
        _Stimulus(f"voice-{voice}", _OVERALL, f"{voice} sings Do on {note}", _one(voice, note, 1.5))
        for voice, note in _VOICE_NOTES
    )
    items.append(
        _Stimulus(
            "sustained-note",
            ("Envelope", "Artifacts"),
            "Alto sustains Do for three seconds",
            _one("alto", "C4", 3.0),
        )
    )
    items.append(
        _Stimulus(
            "vibrato-off",
            ("Vibrato",),
            "Alto La with vibrato switched off",
            _one("alto", "A4", 3.0, vibrato_enabled=False),
        )
    )
    items.append(
        _Stimulus(
            "vibrato-on", ("Vibrato",), "Alto La with the voice's vibrato", _one("alto", "A4", 3.0)
        )
    )
    items.append(
        _Stimulus(
            "breathiness-none",
            ("Breathiness",),
            "Alto La with no breathiness",
            _one("alto", "A4", 2.0, breathiness=0.0),
        )
    )
    items.append(
        _Stimulus(
            "breathiness-default",
            ("Breathiness",),
            "Alto La with the voice's breathiness",
            _one("alto", "A4", 2.0),
        )
    )
    items.append(
        _Stimulus(
            "breathiness-high",
            ("Breathiness",),
            "Alto La with breathiness 0.5",
            _one("alto", "A4", 2.0, breathiness=0.5),
        )
    )
    items.append(
        _Stimulus(
            "reverb-off",
            ("Effects",),
            "Alto La with reverb switched off",
            _one("alto", "A4", 1.5, reverb_amount=0.0),
        )
    )
    items.append(
        _Stimulus(
            "reverb-on", ("Effects",), "Alto La with the voice's reverb", _one("alto", "A4", 1.5)
        )
    )
    centered = tuple(_Part(voice, ((note, 0.0, 2.0),)) for voice, note, _ in _CHOIR)
    items.append(
        _Stimulus(
            "choir-mono", ("Artifacts", "Overall Quality"), "Four-voice chord in mono", centered
        )
    )
    placed = tuple(_Part(voice, ((note, 0.0, 2.0),), pan) for voice, note, pan in _CHOIR)
    items.append(
        _Stimulus(
            "choir-stereo",
            ("Stereo Placement", "Overall Quality"),
            "Four-voice chord in stereo, soprano left to bass right",
            placed,
            channels=2,
        )
    )
    return tuple(items)


class _Voices:
    """A voice source keyed by track id, so one shipped voice can appear with overrides."""

    def __init__(self, profiles: Mapping[str, VoiceProfile]) -> None:
        self._profiles = profiles

    def get(self, voice_id: str) -> VoiceProfile:
        return self._profiles[voice_id]


def _json_bytes(document: object) -> bytes:
    return (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _render(
    stimulus: _Stimulus, registry: VoiceRegistry, sample_rate: int, seed: int, scratch: Path
) -> tuple[bytes, dict[str, Any]]:
    profiles: dict[str, VoiceProfile] = {}
    tracks: list[Track] = []
    voices: list[dict[str, Any]] = []
    for index, part in enumerate(stimulus.parts):
        track_id = f"t{index}"
        profile = dataclasses.replace(
            registry.get(part.voice), pan=part.pan, **dict(part.overrides)
        )
        profiles[track_id] = profile
        events = tuple(
            MusicalEvent(NoteParser().parse(note), start, length, _VELOCITY)
            for note, start, length in part.notes
        )
        tracks.append(Track(track_id, track_id, events))
        voices.append(
            {
                "voice_id": part.voice,
                "pan": part.pan,
                "notes": [note for note, _, _ in part.notes],
                "overrides": dict(part.overrides),
            }
        )
    audio = OfflineRenderer(_Voices(profiles), sample_rate).render(
        Composition(stimulus.stimulus_id, 120.0, tuple(tracks)),
        channels=stimulus.channels,
        seed=seed,
    )
    path = scratch / f"{stimulus.stimulus_id}.wav"
    WavOutputAdapter(_BIT_DEPTH).write(audio, path)
    data = path.read_bytes()
    samples = audio.samples
    entry: dict[str, Any] = {
        "id": stimulus.stimulus_id,
        "file": path.name,
        "categories": list(stimulus.categories),
        "description": stimulus.description,
        "voices": voices,
        "channels": stimulus.channels,
        "frames": int(samples.shape[0]),
        "duration_seconds": float(samples.shape[0]) / sample_rate,
        "sha256": hashlib.sha256(data).hexdigest(),
        "peak": float(np.abs(samples).max()),
        "rms": float(np.sqrt(np.mean(samples * samples))),
    }
    return data, entry


def build_listening_package(
    directory: str | Path,
    voices_directory: str | Path | None = None,
    sample_rate: int = 44100,
    seed: int = 0,
) -> Path:
    """Render the stimuli into ``directory`` and return the manifest path.

    Everything is rendered before anything is written, so a failure leaves no directory behind.
    A directory that exists and is not empty is refused; nothing is overwritten.
    """
    target = Path(directory)
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise ValidationError(
            f"directory must not exist or must be empty: {short_repr(target.name)}"
        )
    registry = VoiceRegistry(
        DEFAULT_VOICES_DIRECTORY if voices_directory is None else voices_directory
    )
    files: dict[str, bytes] = {}
    entries: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as scratch:
        for stimulus in _stimuli():
            data, entry = _render(stimulus, registry, sample_rate, seed, Path(scratch))
            files[entry["file"]] = data
            entries.append(entry)
    manifest = {
        "format": _FORMAT,
        "software_version": svs.__version__,
        "sample_rate": sample_rate,
        "bit_depth": _BIT_DEPTH,
        "seed": seed,
        "blind": False,
        "categories": list(CATEGORIES),
        "stimuli": entries,
    }
    manifest_bytes = _json_bytes(manifest)
    form = {
        "format": _FORMAT,
        "package_digest": hashlib.sha256(manifest_bytes).hexdigest(),
        "reviewer": {
            "reviewer_id": None,
            "date": None,
            "playback_equipment": None,
            "volume_setting": None,
        },
        "scale": {str(score): label for score, label in _SCALE_LABELS.items()},
        "scores": [
            {"stimulus": entry["id"], "category": category, "score": None, "comment": ""}
            for entry in entries
            for category in entry["categories"]
        ],
        "defect_reference": "",
    }
    target.mkdir(parents=True, exist_ok=True)
    try:
        for name, data in files.items():
            (target / name).write_bytes(data)
        (target / "manifest.json").write_bytes(manifest_bytes)
        (target / "evaluation_form.json").write_bytes(_json_bytes(form))
    except OSError:
        shutil.rmtree(target, ignore_errors=True)
        raise
    return target / "manifest.json"


@dataclass(frozen=True)
class EvaluationSummary:
    """The evidence from one completed record. It never changes a requirement's status."""

    result: str
    reviewer_id: str
    package_digest: str
    category_minimums: Mapping[str, int]
    requirement_results: Mapping[str, str]
    blind: bool = False


def _outcome(scores: Sequence[int]) -> str:
    lowest = min(scores)
    if lowest < 2:
        return "Fail"
    if lowest < MIN_PASSING_SCORE:
        return "Needs Review"
    return "Pass"


def _object(value: object, label: str) -> dict[str, object]:
    if not isinstance(value, Mapping):
        raise ValidationError(f"{label} must be a JSON object, got {short_repr(value)}")
    return {str(key): item for key, item in cast("Mapping[object, object]", value).items()}


def _keys(document: dict[str, object], allowed: set[str], label: str) -> None:
    unknown = sorted(set(document) - allowed)
    if unknown:
        raise ValidationError(f"{label} has unknown key(s): {', '.join(unknown)}")


def _text(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > _MAX_TEXT:
        raise ValidationError(f"{label} must be text of 1 to {_MAX_TEXT} characters")
    return value


def _load_json(path: Path, label: str) -> object:
    try:
        return cast(object, json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        raise ValidationError(f"{label} cannot be read as JSON: {short_repr(path.name)}") from error


def _verify_package(package: Path) -> tuple[dict[str, object], str]:
    """Read the manifest and check every listed WAV against its recorded hash."""
    try:
        manifest_bytes = (package / "manifest.json").read_bytes()
    except OSError as error:
        raise ValidationError(
            f"manifest.json cannot be read in {short_repr(package.name)}"
        ) from error
    manifest = _object(_load_json(package / "manifest.json", "manifest.json"), "manifest")
    stimuli = manifest.get("stimuli")
    if not isinstance(stimuli, list):
        raise ValidationError("manifest stimuli must be a list")
    for raw in cast("list[object]", stimuli):
        item = _object(raw, "manifest stimulus")
        name, expected = item.get("file"), item.get("sha256")
        stimulus_id = short_repr(item.get("id"))
        if not isinstance(name, str) or not _STIMULUS_FILE.fullmatch(name):
            raise ValidationError(f"stimulus {stimulus_id}: file must be a plain .wav file name")
        if not isinstance(expected, str) or not _SHA256.fullmatch(expected):
            raise ValidationError(f"stimulus {stimulus_id}: sha256 is missing or malformed")
        try:
            actual = hashlib.sha256((package / name).read_bytes()).hexdigest()
        except OSError as error:
            raise ValidationError(f"stimulus {stimulus_id}: file {name} is missing") from error
        if actual != expected:
            raise ValidationError(f"stimulus {stimulus_id}: file {name} was modified")
    return manifest, hashlib.sha256(manifest_bytes).hexdigest()


def _reviewer(value: object) -> str:
    reviewer = _object(value, "reviewer")
    _keys(reviewer, {"reviewer_id", "date", "playback_equipment", "volume_setting"}, "reviewer")
    reviewer_id = reviewer.get("reviewer_id")
    if not isinstance(reviewer_id, str) or not _REVIEWER_ID.fullmatch(reviewer_id):
        raise ValidationError(
            "reviewer.reviewer_id must be 1 to 64 letters, digits, '_' or '-' (no names or emails)"
        )
    date = reviewer.get("date")
    try:
        if not isinstance(date, str) or not _DATE.fullmatch(date):
            raise ValueError
        datetime.date.fromisoformat(date)
    except ValueError:
        raise ValidationError(
            f"reviewer.date must be a valid YYYY-MM-DD date, got {short_repr(date)}"
        ) from None
    _text(reviewer.get("playback_equipment"), "reviewer.playback_equipment")
    _text(reviewer.get("volume_setting"), "reviewer.volume_setting")
    return reviewer_id


def _score_row(
    raw: object, index: int, expected: set[tuple[str, str]]
) -> tuple[tuple[str, str], int]:
    where = f"scores[{index}]"
    row = _object(raw, where)
    _keys(row, {"stimulus", "category", "score", "comment"}, where)
    stimulus, category = row.get("stimulus"), row.get("category")
    if (
        not isinstance(stimulus, str)
        or not isinstance(category, str)
        or (stimulus, category) not in expected
    ):
        raise ValidationError(
            f"{where}: unknown stimulus/category {short_repr(stimulus)}/{short_repr(category)}"
        )
    score = row.get("score")
    if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 5:
        raise ValidationError(
            f"{where}: score must be an integer from 1 to 5, got {short_repr(score)}"
        )
    comment = row.get("comment", "")
    if not isinstance(comment, str) or len(comment) > _MAX_COMMENT:
        raise ValidationError(f"{where}: comment must be text of at most {_MAX_COMMENT} characters")
    if score < MIN_PASSING_SCORE and not comment.strip():
        raise ValidationError(f"{where}: a score below {MIN_PASSING_SCORE} needs a comment")
    return (stimulus, category), score


def evaluate_record(record: object, package_directory: str | Path) -> EvaluationSummary:
    """Validate a completed form against its package and summarize it.

    ``record`` is the parsed JSON object or the path of the file. The package's WAV files are
    checked against the manifest first, so a score cannot be accepted for a changed stimulus.
    """
    package = Path(package_directory)
    manifest, digest = _verify_package(package)
    if isinstance(record, (str, Path)):
        record = _load_json(Path(record), "record file")
    document = _object(record, "record")
    _keys(
        document,
        {"format", "package_digest", "reviewer", "scale", "scores", "defect_reference"},
        "record",
    )
    if document.get("format") != _FORMAT:
        raise ValidationError(f"record format must be {_FORMAT}")
    if document.get("package_digest") != digest:
        raise ValidationError("package_digest does not match this package's manifest")
    expected_scale = {str(score): label for score, label in _SCALE_LABELS.items()}
    if document.get("scale") != expected_scale:
        raise ValidationError("record.scale does not match the protocol scale")
    reviewer_id = _reviewer(document.get("reviewer"))
    stimuli = cast("list[object]", manifest["stimuli"])
    expected: set[tuple[str, str]] = set()
    for raw in stimuli:
        item = _object(raw, "manifest stimulus")
        for category in cast("list[str]", item["categories"]):
            expected.add((cast(str, item["id"]), category))
    rows = document.get("scores")
    if not isinstance(rows, list):
        raise ValidationError("scores must be a list")
    scores: dict[tuple[str, str], int] = {}
    for index, raw in enumerate(cast("list[object]", rows)):
        key, score = _score_row(raw, index, expected)
        if key in scores:
            raise ValidationError(f"scores[{index}]: duplicate row for {key[0]}/{key[1]}")
        scores[key] = score
    if scores.keys() != expected:
        raise ValidationError(f"{len(expected - scores.keys())} score row(s) missing")
    by_category: dict[str, list[int]] = {}
    for (_, category), score in scores.items():
        by_category.setdefault(category, []).append(score)
    minimums = {c: min(by_category[c]) for c in CATEGORIES if c in by_category}
    requirements = {
        requirement: _outcome(by_category[category])
        for category, ids in REQUIREMENTS.items()
        for requirement in ids
    }
    return EvaluationSummary(
        result=_outcome(list(scores.values())),
        reviewer_id=reviewer_id,
        package_digest=digest,
        category_minimums=MappingProxyType(minimums),
        requirement_results=MappingProxyType(requirements),
        blind=manifest.get("blind") is True,
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m svs.evaluation", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="write a listening package", allow_abbrev=False)
    prepare.add_argument("directory")
    prepare.add_argument("--voices-directory")
    prepare.add_argument("--seed", type=int, default=0)
    summarize = commands.add_parser("summarize", help="score a completed form", allow_abbrev=False)
    summarize.add_argument("--record", required=True)
    summarize.add_argument("--package", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command; 0 when a result was produced, 1 for an SVS error, 2 for usage errors."""
    arguments = _parser().parse_args(None if argv is None else list(argv))
    try:
        if arguments.command == "prepare":
            print(
                build_listening_package(
                    cast(str, arguments.directory),
                    cast("str | None", arguments.voices_directory),
                    seed=cast(int, arguments.seed),
                )
            )
        else:
            summary = evaluate_record(cast(str, arguments.record), cast(str, arguments.package))
            print(f"result: {summary.result}")
            print(f"blind: {'yes' if summary.blind else 'no'}")
            for requirement, outcome in sorted(summary.requirement_results.items()):
                print(f"{requirement}: {outcome}")
    except SVSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
