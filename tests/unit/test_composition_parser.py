"""Unit tests for the composition parser (QA_TEST_PLAN section 13.1, TC-COMP-001 to 007).

TDD status: GREEN. The contract below was approved by the Product Owner on 2026-12-11
and is recorded in TDD 27.4. Implementation: svs.composition.parser.

Requirements: SRS-COMP-001, SRS-COMP-004, SRS-COMP-005, SRS-COMP-006, SRS-ERR-002,
SRS-ERR-004, SRS-SEC-003. Design: TDD section 27.1 and 28 (the parser separates file
parsing from domain validation and synthesis), TSD section 30.

Interface:

    svs.composition.parser.CompositionParser
        parse(text) -> Composition              JSON text
        parse_data(data) -> Composition         an already-decoded mapping
        parse_file(path) -> Composition         UTF-8 JSON file

  - [DECISION 1] Schema (version 1, the baseline of QA 8.4). Root object: title (string),
    tempo_bpm (number above 0) and tracks (list), all required; mapping_mode and
    time_unit optional. Track object: track_id (string), voice (string; stored as
    Track.voice_id) and events (list), all required. Event object: note (string such as
    "C4"), start, duration and velocity, all required (no invented defaults). Tracks
    and events may be empty lists here; an empty composition is rejected by the
    renderer (TC-RENDER-004), not by the parser.
  - [DECISION 2] Strictness (SRS-SEC-003). Unknown keys at any level, duplicate keys,
    the JSON literals NaN, Infinity and -Infinity, booleans and strings where a number
    is required, and a root that is not an object are all rejected. Nothing in the file
    is evaluated: strings are data.
  - [DECISION 3] Errors. Everything raises ValidationError, or a subclass: an invalid
    note raises InvalidNoteError and an invalid duration InvalidDurationError (SRS-ERR-002).
    Malformed JSON reports the line and column. Every other message starts with the
    field path ("tracks[0].events[2].duration: ...", "tempo_bpm: ..."), so the problem
    is identified (SRS-ERR-004). The first problem found is reported and no partial
    composition is returned.
  - [DECISION 4] Units. The default time unit is seconds, which is what the baseline
    fixture means (one-second events at 120 BPM). time_unit "beats" makes start and
    duration beats, converted with CompositionScheduler.beats_to_seconds at the
    composition tempo. The parser keeps events in file order; ordering is the
    scheduler's job. Measures and ticks are not supported.
  - [DECISION 5] mapping_mode (SRS-COMP-005): optional, default and only accepted value
    "fixed_do". "movable_do" and "chromatic" are rejected as not yet supported. It is
    not stored on Composition (no consumer exists).
  - [DECISION 6] What the parser does not check, because the renderer already does:
    that the voice exists, that the note is inside the voice's range, that the note
    has a solfège syllable (so "C#4" parses), and the 600 s event and 2^25-frame
    limits. Notes are strings; MIDI numbers are not accepted in files yet.
  - [DECISION 7] Limits. Text or file over MAX_COMPOSITION_BYTES (10 MiB), more than
    MAX_TRACKS (64) tracks, more than MAX_EVENTS (100000) events in total, or JSON
    nested too deeply raise ValidationError before any large allocation. A missing
    file, a directory, bad UTF-8 or an unreadable file raise ValidationError.

Tolerance: parsed numbers are compared exactly; beat conversions use an absolute 1e-12.
"""

import copy
import dataclasses
import json
import math
from pathlib import Path

import pytest

import svs.composition.parser as parser_module
from svs.audio.buffer import AudioBuffer
from svs.composition.models import Composition, Track
from svs.composition.parser import CompositionParser
from svs.composition.renderer import OfflineRenderer
from svs.composition.scheduler import CompositionScheduler
from svs.domain.errors import InvalidDurationError, InvalidNoteError, ValidationError
from svs.domain.musical_event import MusicalEvent
from svs.voices.registry import VoiceRegistry

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests" / "fixtures" / "ascending_solfege.json"
REGISTRY = VoiceRegistry(ROOT / "config" / "voices")
NOTES = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]

BASE = {
    "title": "Test",
    "tempo_bpm": 120,
    "tracks": [
        {
            "track_id": "alto",
            "voice": "alto",
            "events": [
                {"note": "C4", "start": 0.0, "duration": 1.0, "velocity": 0.8},
                {"note": "D4", "start": 1.0, "duration": 1.0, "velocity": 0.8},
            ],
        }
    ],
}


def base():
    return copy.deepcopy(BASE)


def with_root(**fields):
    data = base()
    data.update(fields)
    return data


def without_root(key):
    data = base()
    del data[key]
    return data


def with_track(**fields):
    data = base()
    data["tracks"][0].update(fields)
    return data


def without_track(key):
    data = base()
    del data["tracks"][0][key]
    return data


def with_event(**fields):
    data = base()
    data["tracks"][0]["events"][1].update(fields)
    return data


def without_event(key):
    data = base()
    del data["tracks"][0]["events"][1][key]
    return data


def parse(data):
    return CompositionParser().parse_data(data)


def parse_text(text):
    return CompositionParser().parse(text)


def baseline_text():
    return FIXTURE.read_text(encoding="utf-8")


# --- TC-COMP-001: valid composition ------------------------------------------------------


def test_comp_001_the_baseline_fixture_is_parsed():
    comp = CompositionParser().parse_file(FIXTURE)

    assert isinstance(comp, Composition)
    assert comp.title == "Ascending Solfège"
    assert comp.tempo_bpm == 120.0
    assert len(comp.tracks) == 1
    track = comp.tracks[0]
    assert (track.track_id, track.voice_id) == ("alto", "alto")
    assert [e.note.note_name for e in track.events] == NOTES
    assert [e.start_time_seconds for e in track.events] == [float(i) for i in range(8)]
    assert [e.duration_seconds for e in track.events] == [1.0] * 8
    assert [e.velocity for e in track.events] == [0.8] * 8
    assert all(isinstance(e, MusicalEvent) for e in track.events)


def test_comp_001_text_data_and_file_give_equal_compositions():
    from_text = parse_text(baseline_text())
    from_data = parse(json.loads(baseline_text()))
    from_file = CompositionParser().parse_file(FIXTURE)
    from_str_path = CompositionParser().parse_file(str(FIXTURE))

    assert from_text == from_data == from_file == from_str_path


def test_comp_001_parsing_is_repeatable():
    assert parse_text(baseline_text()) == parse_text(baseline_text())


def test_comp_001_the_result_is_frozen_with_tuples():
    comp = parse(base())

    assert isinstance(comp.tracks, tuple)
    assert isinstance(comp.tracks[0].events, tuple)
    with pytest.raises(dataclasses.FrozenInstanceError):
        comp.title = "other"  # type: ignore[misc]


def test_comp_001_events_keep_file_order_and_are_not_sorted():
    data = base()
    data["tracks"][0]["events"].reverse()

    events = parse(data).tracks[0].events

    assert [e.start_time_seconds for e in events] == [1.0, 0.0]


def test_comp_001_multiple_tracks_and_voices_are_parsed():
    data = base()
    data["tracks"].append(
        {
            "track_id": "bass",
            "voice": "bass",
            "events": [{"note": "C3", "start": 0, "duration": 2, "velocity": 1}],
        }
    )

    comp = parse(data)

    assert [(t.track_id, t.voice_id) for t in comp.tracks] == [("alto", "alto"), ("bass", "bass")]
    event = comp.tracks[1].events[0]
    assert (event.start_time_seconds, event.duration_seconds, event.velocity) == (0.0, 2.0, 1.0)
    assert isinstance(event.start_time_seconds, float)


def test_comp_001_empty_tracks_and_events_are_allowed():
    assert parse(with_root(tracks=[])).tracks == ()
    assert parse(with_track(events=[])).tracks[0].events == ()


def test_comp_001_integer_tempo_becomes_a_float():
    comp = parse(with_root(tempo_bpm=90))

    assert comp.tempo_bpm == 90.0
    assert isinstance(comp.tempo_bpm, float)


def test_comp_001_titles_may_be_empty_or_unicode():
    assert parse(with_root(title="")).title == ""
    assert parse(with_root(title="Solfège ♪ 歌")).title == "Solfège ♪ 歌"


def test_comp_001_lists_and_tuples_are_accepted_in_decoded_data():
    data = base()
    data["tracks"] = tuple(data["tracks"])
    data["tracks"][0]["events"] = tuple(data["tracks"][0]["events"])

    assert len(parse(data).tracks[0].events) == 2


def test_comp_001_the_voice_and_note_are_not_checked_against_the_registry():
    comp = parse(with_track(voice="nobody"))
    assert comp.tracks[0].voice_id == "nobody"

    sharp = with_event(note="C#4")
    assert parse(sharp).tracks[0].events[1].note.note_name == "C#4"


def test_comp_001_long_events_and_late_starts_are_left_to_the_renderer():
    comp = parse(with_event(start=1e6, duration=601.0))

    event = comp.tracks[0].events[1]
    assert (event.start_time_seconds, event.duration_seconds) == (1e6, 601.0)


def test_comp_001_code_like_strings_are_plain_data():
    comp = parse(with_root(title="__import__('os').system('echo hi')"))

    assert comp.title == "__import__('os').system('echo hi')"


def test_comp_007_the_baseline_renders_end_to_end():
    comp = CompositionScheduler().schedule(CompositionParser().parse_file(FIXTURE))

    result = OfflineRenderer(REGISTRY, 8000, 0.5).render(comp)

    assert isinstance(result, AudioBuffer)
    assert result.frame_count >= 8 * 8000
    assert 0.0 < result.peak <= 1.0 + 1e-9


# --- TC-COMP-002: malformed JSON ---------------------------------------------------------


@pytest.mark.parametrize(
    "text",
    ["", "   ", "{", '{"title": ', "not json", "[1, 2", "{'title': 'x'}", '{"a": 1,}', "nul", "{]"],
)
def test_comp_002_malformed_json_is_a_controlled_error(text):
    with pytest.raises(ValidationError, match=r"malformed JSON at line \d+ column \d+"):
        parse_text(text)


def test_comp_002_the_error_reports_the_position():
    with pytest.raises(ValidationError, match=r"line 3 "):
        parse_text('{\n  "title": "x",\n  oops\n}')


def test_comp_002_truncating_the_baseline_anywhere_fails_cleanly():
    text = baseline_text()

    for cut in range(0, len(text) - 1, 17):
        with pytest.raises(ValidationError):
            parse_text(text[:cut])


@pytest.mark.parametrize("text", ["[]", "5", '"title"', "null", "true", "[1, 2]"])
def test_comp_002_a_root_that_is_not_an_object_is_rejected(text):
    with pytest.raises(ValidationError, match="object"):
        parse_text(text)


@pytest.mark.parametrize("bad", [None, b"{}", 5, {"title": "x"}, ["x"]])
def test_comp_002_text_must_be_a_string(bad):
    with pytest.raises(ValidationError):
        CompositionParser().parse(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, 5, "x", [], True])
def test_comp_002_decoded_data_must_be_a_mapping(bad):
    with pytest.raises(ValidationError, match="object"):
        CompositionParser().parse_data(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("literal", ["NaN", "Infinity", "-Infinity"])
@pytest.mark.parametrize("field", ["tempo", "start", "duration", "velocity"])
def test_comp_002_non_finite_json_literals_are_rejected(literal, field):
    text = baseline_text()
    replacements = {
        "tempo": ('"tempo_bpm": 120', f'"tempo_bpm": {literal}'),
        "start": ('"start": 1.0', f'"start": {literal}'),
        "duration": ('"duration": 1.0', f'"duration": {literal}'),
        "velocity": ('"velocity": 0.8', f'"velocity": {literal}'),
    }
    old, new = replacements[field]
    assert old in text

    with pytest.raises(ValidationError):
        parse_text(text.replace(old, new, 1))


def test_comp_002_duplicate_keys_are_rejected():
    with pytest.raises(ValidationError, match="duplicate"):
        parse_text('{"title": "a", "title": "b", "tempo_bpm": 120, "tracks": []}')


def test_comp_002_duplicate_keys_in_nested_objects_are_rejected():
    text = baseline_text().replace('"voice": "alto",', '"voice": "alto", "voice": "bass",', 1)

    with pytest.raises(ValidationError, match="duplicate"):
        parse_text(text)


def test_comp_002_extremely_deep_nesting_is_a_controlled_error():
    with pytest.raises(ValidationError):
        parse_text("[" * 200_000 + "]" * 200_000)


def test_comp_002_a_huge_exponent_is_a_controlled_error():
    with pytest.raises(ValidationError, match="tempo_bpm"):
        parse_text('{"title": "x", "tempo_bpm": 1e999, "tracks": []}')


# --- parse_file --------------------------------------------------------------------------


def test_comp_002_a_missing_file_is_a_controlled_error(tmp_path):
    with pytest.raises(ValidationError, match="not found"):
        CompositionParser().parse_file(tmp_path / "missing.json")


def test_comp_002_a_directory_is_a_controlled_error(tmp_path):
    with pytest.raises(ValidationError):
        CompositionParser().parse_file(tmp_path)


def test_comp_002_an_empty_file_is_malformed_json(tmp_path):
    target = tmp_path / "empty.json"
    target.write_bytes(b"")

    with pytest.raises(ValidationError, match="malformed JSON"):
        CompositionParser().parse_file(target)


def test_comp_002_a_file_that_is_not_utf8_is_a_controlled_error(tmp_path):
    target = tmp_path / "bad.json"
    target.write_bytes(b'{"title": "\xff\xfe"}')

    with pytest.raises(ValidationError, match="UTF-8"):
        CompositionParser().parse_file(target)


@pytest.mark.parametrize("bad", [None, 5, b"x.json", ["x.json"]])
def test_comp_002_the_path_must_be_a_string_or_path(bad):
    with pytest.raises(ValidationError):
        CompositionParser().parse_file(bad)  # type: ignore[arg-type]


def test_comp_002_a_file_is_parsed_the_same_wherever_it_lives(tmp_path):
    target = tmp_path / "copy.json"
    target.write_text(baseline_text(), encoding="utf-8")

    assert CompositionParser().parse_file(target) == CompositionParser().parse_file(FIXTURE)


# --- limits ------------------------------------------------------------------------------


def test_comp_002_oversized_text_is_rejected(monkeypatch):
    monkeypatch.setattr(parser_module, "MAX_COMPOSITION_BYTES", 100)

    with pytest.raises(ValidationError, match="too large"):
        parse_text(baseline_text())


def test_comp_002_an_oversized_file_is_rejected_before_it_is_read(monkeypatch, tmp_path):
    target = tmp_path / "big.json"
    target.write_text(baseline_text(), encoding="utf-8")
    monkeypatch.setattr(parser_module, "MAX_COMPOSITION_BYTES", 100)

    def forbidden(*_args, **_kwargs):
        raise AssertionError("the file was read")

    monkeypatch.setattr(Path, "read_text", forbidden)

    with pytest.raises(ValidationError, match="too large"):
        CompositionParser().parse_file(target)


def test_comp_002_the_size_limit_is_a_documented_ten_mebibytes():
    assert parser_module.MAX_COMPOSITION_BYTES == 10 * 1024 * 1024
    assert parser_module.MAX_TRACKS == 64
    assert parser_module.MAX_EVENTS == 100_000


def test_comp_002_too_many_tracks_are_rejected(monkeypatch):
    monkeypatch.setattr(parser_module, "MAX_TRACKS", 2)
    data = base()
    data["tracks"] = [{"track_id": f"t{i}", "voice": "alto", "events": []} for i in range(3)]

    with pytest.raises(ValidationError, match="tracks"):
        parse(data)
    data["tracks"].pop()
    assert len(parse(data).tracks) == 2


def test_comp_002_too_many_events_are_rejected_across_tracks(monkeypatch):
    monkeypatch.setattr(parser_module, "MAX_EVENTS", 3)
    data = base()
    data["tracks"].append(copy.deepcopy(data["tracks"][0]))
    data["tracks"][1]["track_id"] = "second"

    with pytest.raises(ValidationError, match=r"tracks\[1\]\.events"):
        parse(data)


# --- TC-COMP-003: required fields --------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "path"),
    [
        (without_root("title"), "title"),
        (without_root("tempo_bpm"), "tempo_bpm"),
        (without_root("tracks"), "tracks"),
        (without_track("track_id"), r"tracks\[0\]\.track_id"),
        (without_track("voice"), r"tracks\[0\]\.voice"),
        (without_track("events"), r"tracks\[0\]\.events"),
        (without_event("note"), r"tracks\[0\]\.events\[1\]\.note"),
        (without_event("start"), r"tracks\[0\]\.events\[1\]\.start"),
        (without_event("duration"), r"tracks\[0\]\.events\[1\]\.duration"),
        (without_event("velocity"), r"tracks\[0\]\.events\[1\]\.velocity"),
    ],
)
def test_comp_003_a_missing_field_is_reported_with_its_path(data, path):
    with pytest.raises(ValidationError, match=rf"{path}: is required"):
        parse(data)


def test_comp_003_a_missing_field_in_a_later_track_names_that_track():
    data = base()
    data["tracks"].append({"track_id": "b", "voice": "bass"})

    with pytest.raises(ValidationError, match=r"tracks\[1\]\.events"):
        parse(data)


@pytest.mark.parametrize("bad", [5, None, ["x"], {"a": 1}, True])
def test_comp_003_the_title_must_be_a_string(bad):
    with pytest.raises(ValidationError, match="title"):
        parse(with_root(title=bad))


@pytest.mark.parametrize("bad", [None, {}, "tracks", 5, {"a": 1}])
def test_comp_003_tracks_must_be_a_list(bad):
    with pytest.raises(ValidationError, match="tracks"):
        parse(with_root(tracks=bad))


@pytest.mark.parametrize("bad", [None, "alto", 5, ["alto"]])
def test_comp_003_a_track_must_be_an_object(bad):
    with pytest.raises(ValidationError, match=r"tracks\[0\]"):
        parse(with_root(tracks=[bad]))


@pytest.mark.parametrize("bad", [None, {}, "events", 5])
def test_comp_003_events_must_be_a_list(bad):
    with pytest.raises(ValidationError, match=r"tracks\[0\]\.events"):
        parse(with_track(events=bad))


@pytest.mark.parametrize("bad", [None, "C4", 5, ["C4"]])
def test_comp_003_an_event_must_be_an_object(bad):
    data = base()
    data["tracks"][0]["events"][1] = bad

    with pytest.raises(ValidationError, match=r"tracks\[0\]\.events\[1\]"):
        parse(data)


@pytest.mark.parametrize("bad", ["", "   ", None, 5, ["a"]])
def test_comp_003_track_id_must_be_a_non_empty_string(bad):
    with pytest.raises(ValidationError, match=r"tracks\[0\]"):
        parse(with_track(track_id=bad))


@pytest.mark.parametrize("bad", ["", "   ", None, 5, ["a"]])
def test_comp_003_voice_must_be_a_non_empty_string(bad):
    with pytest.raises(ValidationError, match=r"tracks\[0\]"):
        parse(with_track(voice=bad))


def test_comp_003_duplicate_track_ids_are_rejected():
    data = base()
    data["tracks"].append(copy.deepcopy(data["tracks"][0]))

    with pytest.raises(ValidationError, match="unique"):
        parse(data)


@pytest.mark.parametrize(
    ("data", "where", "key"),
    [
        (with_root(extra=1), "composition", "extra"),
        (with_root(Title="x"), "composition", "Title"),
        (with_track(color="red"), r"tracks\[0\]", "color"),
        (with_event(pan=0.5), r"tracks\[0\]\.events\[1\]", "pan"),
        (with_event(**{"__class__": "x"}), r"tracks\[0\]\.events\[1\]", "__class__"),
        (with_root(**{"$ref": "x"}), "composition", r"\$ref"),
    ],
)
def test_comp_003_unknown_fields_are_rejected(data, where, key):
    with pytest.raises(ValidationError, match=rf"{where}: unknown field .*{key}"):
        parse(data)


# --- TC-COMP-004: duration ---------------------------------------------------------------


@pytest.mark.parametrize("duration", [0.001, 0.5, 1, 1.0, 4, 600, 601.0, 1e6])
def test_comp_004_a_positive_duration_is_accepted(duration):
    event = parse(with_event(duration=duration)).tracks[0].events[1]

    assert event.duration_seconds == float(duration)


@pytest.mark.parametrize(
    "duration", [0, 0.0, -1, -0.5, -1e-12, "1", None, True, False, [1], {"a": 1}, 10**400]
)
def test_comp_004_an_invalid_duration_is_rejected(duration):
    with pytest.raises(InvalidDurationError, match=r"tracks\[0\]\.events\[1\]\.duration"):
        parse(with_event(duration=duration))


@pytest.mark.parametrize("duration", [math.nan, math.inf, -math.inf])
def test_comp_004_a_non_finite_duration_is_rejected(duration):
    with pytest.raises(InvalidDurationError, match="duration"):
        parse(with_event(duration=duration))


def test_comp_004_the_first_event_error_is_reported():
    data = base()
    data["tracks"][0]["events"][0]["duration"] = 0
    data["tracks"][0]["events"][1]["duration"] = -1

    with pytest.raises(InvalidDurationError, match=r"events\[0\]\.duration"):
        parse(data)


def test_comp_004_an_invalid_duration_is_also_a_validation_error():
    with pytest.raises(ValidationError):
        parse(with_event(duration=0))


# --- start times and notes ---------------------------------------------------------------


@pytest.mark.parametrize("start", [0, 0.0, 0.25, 7, 1e6])
def test_comp_001_a_valid_start_is_accepted(start):
    assert parse(with_event(start=start)).tracks[0].events[1].start_time_seconds == float(start)


@pytest.mark.parametrize("start", [-1, -1e-9, math.nan, math.inf, "0", None, True, [0], 10**400])
def test_comp_001_an_invalid_start_is_rejected(start):
    with pytest.raises(ValidationError, match=r"tracks\[0\]\.events\[1\]\.start"):
        parse(with_event(start=start))


@pytest.mark.parametrize(
    "note", ["", "H4", "C", "C99", "X#4", "4C", "C4 ", "__import__('os')", 60, None, ["C4"], True]
)
def test_comp_001_an_invalid_note_is_rejected(note):
    with pytest.raises(InvalidNoteError, match=r"tracks\[0\]\.events\[1\]\.note"):
        parse(with_event(note=note))


@pytest.mark.parametrize(
    ("note", "name"),
    [("C4", "C4"), ("A0", "A0"), ("C8", "C8"), ("C#4", "C#4"), ("Bb3", "A#3"), ("F#5", "F#5")],
)
def test_comp_001_valid_notes_are_accepted_and_normalized(note, name):
    assert parse(with_event(note=note)).tracks[0].events[1].note.note_name == name


# --- TC-COMP-005: velocity ---------------------------------------------------------------


@pytest.mark.parametrize("velocity", [0, 0.0, 0.5, 1.0, 1, 0.001, 0.999])
def test_comp_005_velocity_in_range_is_accepted(velocity):
    event = parse(with_event(velocity=velocity)).tracks[0].events[1]

    assert event.velocity == float(velocity)
    assert isinstance(event.velocity, float)


@pytest.mark.parametrize(
    "velocity", [-0.1, 1.1, 2, -1, 127, 1.0000001, math.nan, math.inf, "0.5", None, True, [0.5]]
)
def test_comp_005_velocity_out_of_range_is_rejected(velocity):
    with pytest.raises(ValidationError, match=r"tracks\[0\]\.events\[1\]\.velocity"):
        parse(with_event(velocity=velocity))


def test_comp_005_velocity_reaches_the_events_unchanged():
    data = base()
    data["tracks"][0]["events"][0]["velocity"] = 0.25
    data["tracks"][0]["events"][1]["velocity"] = 0.75

    events = parse(data).tracks[0].events

    assert [e.velocity for e in events] == [0.25, 0.75]


# --- TC-COMP-006: tempo ------------------------------------------------------------------


@pytest.mark.parametrize("tempo", [1, 60, 120, 999.5, 0.001, 300])
def test_comp_006_a_positive_tempo_is_accepted(tempo):
    assert parse(with_root(tempo_bpm=tempo)).tempo_bpm == float(tempo)


@pytest.mark.parametrize(
    "tempo", [0, 0.0, -1, -120.0, math.nan, math.inf, -math.inf, "120", None, True, False, [120]]
)
def test_comp_006_an_invalid_tempo_is_rejected(tempo):
    with pytest.raises(ValidationError, match="tempo_bpm"):
        parse(with_root(tempo_bpm=tempo))


def test_comp_006_an_integer_too_large_for_a_float_is_rejected():
    with pytest.raises(ValidationError, match="tempo_bpm"):
        parse(with_root(tempo_bpm=10**400))


# --- mapping mode and time unit ----------------------------------------------------------


def test_comp_001_mapping_mode_defaults_to_fixed_do_and_accepts_it_explicitly():
    assert parse(base()) == parse(with_root(mapping_mode="fixed_do"))


@pytest.mark.parametrize("mode", ["movable_do", "chromatic", "", "FIXED_DO", None, 1, True])
def test_comp_001_other_mapping_modes_are_rejected(mode):
    with pytest.raises(ValidationError, match="mapping_mode"):
        parse(with_root(mapping_mode=mode))


@pytest.mark.parametrize("unit", ["measures", "ticks", "", "Seconds", None, 1, True])
def test_comp_001_unknown_time_units_are_rejected(unit):
    with pytest.raises(ValidationError, match="time_unit"):
        parse(with_root(time_unit=unit))


def test_comp_001_seconds_is_the_default_time_unit():
    assert parse(base()) == parse(with_root(time_unit="seconds"))


def test_comp_004_in_beats_start_and_duration_follow_the_tempo():
    data = with_root(time_unit="beats", tempo_bpm=120)
    data["tracks"][0]["events"] = [
        {"note": "C4", "start": 2, "duration": 1, "velocity": 0.8},
        {"note": "D4", "start": 4.5, "duration": 0.5, "velocity": 0.8},
    ]

    events = parse(data).tracks[0].events

    assert [(e.start_time_seconds, e.duration_seconds) for e in events] == [
        (1.0, 0.5),
        (2.25, 0.25),
    ]


@pytest.mark.parametrize("tempo", [60, 90, 137.5, 200])
def test_comp_004_beat_conversion_matches_the_scheduler(tempo):
    data = with_root(time_unit="beats", tempo_bpm=tempo)
    data["tracks"][0]["events"] = [{"note": "C4", "start": 3, "duration": 1.5, "velocity": 0.5}]
    scheduler = CompositionScheduler()

    event = parse(data).tracks[0].events[0]

    assert event.start_time_seconds == pytest.approx(
        scheduler.beats_to_seconds(3, tempo), abs=1e-12
    )
    assert event.duration_seconds == pytest.approx(
        scheduler.beats_to_seconds(1.5, tempo), abs=1e-12
    )
    assert event.start_time_seconds == pytest.approx(3 * 60.0 / tempo, abs=1e-12)


def test_comp_004_the_same_events_in_seconds_and_beats_agree():
    seconds = base()
    beats = with_root(time_unit="beats")
    for index, event in enumerate(beats["tracks"][0]["events"]):
        event["start"] = float(index) * 2.0  # 120 BPM: 2 beats = 1 second
        event["duration"] = 2.0

    assert parse(seconds) == parse(beats)


def test_comp_004_the_tempo_stays_in_bpm_in_beat_mode():
    assert parse(with_root(time_unit="beats", tempo_bpm=90)).tempo_bpm == 90.0


def test_comp_004_beat_mode_still_validates_each_event():
    with pytest.raises(InvalidDurationError, match=r"events\[1\]\.duration"):
        parse(with_root(time_unit="beats") | {"tracks": [with_event(duration=0)["tracks"][0]]})


def test_comp_004_a_beat_conversion_that_overflows_is_a_controlled_error():
    data = with_root(time_unit="beats", tempo_bpm=0.001)
    data["tracks"][0]["events"][1]["start"] = 1e308

    with pytest.raises(ValidationError, match=r"events\[1\]"):
        parse(data)


def test_comp_004_beats_then_scheduling_gives_ordered_seconds():
    data = with_root(time_unit="beats", tempo_bpm=60)
    data["tracks"][0]["events"] = [
        {"note": "E4", "start": 2, "duration": 1, "velocity": 0.8},
        {"note": "C4", "start": 0, "duration": 1, "velocity": 0.8},
    ]

    result = CompositionScheduler().schedule(parse(data))

    assert [(e.note.note_name, e.start_time_seconds) for e in result.tracks[0].events] == [
        ("C4", 0.0),
        ("E4", 2.0),
    ]


# --- safety ------------------------------------------------------------------------------


def test_comp_002_nothing_is_returned_when_a_later_track_is_invalid():
    data = base()
    data["tracks"].append(
        {
            "track_id": "bad",
            "voice": "bass",
            "events": [{"note": "C3", "start": 0, "duration": -1, "velocity": 0.5}],
        }
    )

    with pytest.raises(InvalidDurationError, match=r"tracks\[1\]\.events\[0\]\.duration"):
        parse(data)


def test_comp_002_the_input_data_is_not_modified():
    data = base()
    before = copy.deepcopy(data)

    parse(data)

    assert data == before


def test_comp_002_parsed_events_are_not_shared_with_the_input():
    data = base()

    comp = parse(data)
    data["tracks"][0]["events"][0]["note"] = "G4"

    assert comp.tracks[0].events[0].note.note_name == "C4"


def test_comp_002_a_composition_from_a_track_object_is_a_track():
    assert all(isinstance(t, Track) for t in parse(base()).tracks)
