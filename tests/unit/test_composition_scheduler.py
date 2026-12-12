"""Unit tests for the composition scheduler (QA_TEST_PLAN section 13.2, TC-SCHED-001 to 005).

TDD status: GREEN. The contract below was approved by the Product Owner on 2026-12-11
and is recorded in TDD 27.4. Implementation: svs.composition.scheduler.

Requirements: SRS-COMP-002, SRS-COMP-004. Design: TDD section 27.1 (Track Scheduler),
TSD section 31 (seconds are the canonical internal time).

Interface:

    svs.composition.scheduler.CompositionScheduler
        beats_to_seconds(beats, tempo_bpm) -> float
        schedule(composition) -> Composition

  - [DECISION 1] Scope. Seconds are the only time unit the scheduler and the renderer
    see. The scheduler offers the one conversion, beats to seconds, and the ordering
    step. Measures and ticks (TSD section 31 lists them as possible inputs) are not
    implemented; there is no time-signature or tick-resolution definition to test
    against yet.
  - [DECISION 2] beats_to_seconds(beats, tempo_bpm) is `beats * 60 / tempo_bpm`. beats
    is a finite number >= 0 and tempo_bpm a finite number above 0 (booleans, strings
    and NaN or infinity are rejected); a result that overflows to infinity is rejected.
    All of these raise ValidationError.
  - [DECISION 3] schedule(composition) returns a new Composition (title, tempo and track
    order unchanged) whose events in each track are in start-time order. The sort is
    stable: events with equal start times keep their original relative order. No event
    is merged, trimmed, delayed or dropped, so simultaneous and overlapping events pass
    through unchanged. Start times and durations are never altered. The input is not
    modified, and scheduling an already scheduled composition returns an equal one.
    A value that is not a Composition raises SynthesisError (as the renderer does).
  - [DECISION 4] Seeds follow event order. The renderer derives each event's noise seed
    from its index within the track (TDD 27.3), so scheduling a composition whose
    events were out of order changes which event gets which breath noise. This is
    accepted: the audio stays deterministic for a given composition and seed.

Tolerance: start times and durations are compared exactly (scheduling does not compute
them); beats_to_seconds is compared with an absolute 1e-12 against hand-computed
values (QA section 7.3).
"""

import dataclasses
import math

import pytest

from svs.composition.models import Composition, Track
from svs.composition.scheduler import CompositionScheduler
from svs.domain.errors import SynthesisError, ValidationError
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser


def event(note="C4", start=0.0, duration=1.0, velocity=0.8):
    return MusicalEvent(NoteParser().parse(note), start, duration, velocity)


def song(*tracks, tempo=120.0):
    return Composition("Test", tempo, tuple(tracks))


def names(track):
    return [e.note.note_name for e in track.events]


def starts(track):
    return [e.start_time_seconds for e in track.events]


# --- TC-SCHED-001: sequential ------------------------------------------------------------


def test_sched_001_in_order_events_are_unchanged():
    comp = song(Track("t1", "alto", (event("C4", 0.0), event("D4", 1.0), event("E4", 2.0))))

    result = CompositionScheduler().schedule(comp)

    assert result == comp


def test_sched_001_out_of_order_events_are_sorted_by_start_time():
    comp = song(Track("t1", "alto", (event("E4", 2.0), event("C4", 0.0), event("D4", 1.0))))

    result = CompositionScheduler().schedule(comp)

    track = result.tracks[0]
    assert names(track) == ["C4", "D4", "E4"]
    assert starts(track) == [0.0, 1.0, 2.0]


def test_sched_001_start_times_and_durations_are_preserved_exactly():
    original = (event("E4", 2.123456789, 0.333333333), event("C4", 0.1, 0.7))
    comp = song(Track("t1", "alto", original))

    result = CompositionScheduler().schedule(comp)

    assert sorted(result.tracks[0].events, key=lambda e: e.note.note_name) == sorted(
        original, key=lambda e: e.note.note_name
    )
    assert result.tracks[0].events[0].start_time_seconds == 0.1
    assert result.tracks[0].events[1].duration_seconds == 0.333333333


def test_sched_001_each_track_is_ordered_independently():
    comp = song(
        Track("a", "alto", (event("D4", 1.0), event("C4", 0.0))),
        Track("b", "bass", (event("G3", 5.0), event("F3", 4.0), event("E3", 4.5))),
    )

    result = CompositionScheduler().schedule(comp)

    assert [t.track_id for t in result.tracks] == ["a", "b"]
    assert names(result.tracks[0]) == ["C4", "D4"]
    assert names(result.tracks[1]) == ["F3", "E3", "G3"]


def test_sched_001_title_tempo_voice_and_track_order_are_preserved():
    comp = Composition(
        "My Song",
        93.5,
        (Track("z", "bass", (event(),)), Track("a", "alto", (event(),))),
    )

    result = CompositionScheduler().schedule(comp)

    assert isinstance(result, Composition)
    assert result.title == "My Song"
    assert result.tempo_bpm == 93.5
    assert [(t.track_id, t.voice_id) for t in result.tracks] == [("z", "bass"), ("a", "alto")]


def test_sched_001_empty_tracks_and_compositions_pass_through():
    assert CompositionScheduler().schedule(song()) == song()
    assert CompositionScheduler().schedule(song(Track("t1", "alto", ()))) == song(
        Track("t1", "alto", ())
    )


def test_sched_001_the_input_is_not_modified():
    comp = song(Track("t1", "alto", (event("D4", 1.0), event("C4", 0.0))))
    before = names(comp.tracks[0])

    result = CompositionScheduler().schedule(comp)

    assert names(comp.tracks[0]) == before
    assert result is not comp


def test_sched_001_scheduling_is_idempotent():
    scheduler = CompositionScheduler()
    comp = song(Track("t1", "alto", (event("E4", 2.0), event("C4", 0.0), event("D4", 1.0))))

    once = scheduler.schedule(comp)

    assert scheduler.schedule(once) == once


# --- TC-SCHED-002: simultaneous ----------------------------------------------------------


def test_sched_002_simultaneous_events_are_both_kept_at_the_same_time():
    comp = song(Track("t1", "alto", (event("C4", 1.0), event("E4", 1.0))))

    result = CompositionScheduler().schedule(comp)

    assert len(result.tracks[0].events) == 2
    assert starts(result.tracks[0]) == [1.0, 1.0]


def test_sched_002_simultaneous_events_keep_their_original_order():
    comp = song(
        Track(
            "t1",
            "alto",
            (event("G4", 1.0), event("C4", 1.0), event("E4", 1.0), event("A4", 0.5)),
        )
    )

    result = CompositionScheduler().schedule(comp)

    assert names(result.tracks[0]) == ["A4", "G4", "C4", "E4"]


def test_sched_002_identical_events_are_not_deduplicated():
    comp = song(Track("t1", "alto", (event("C4", 1.0), event("C4", 1.0), event("C4", 1.0))))

    assert len(CompositionScheduler().schedule(comp).tracks[0].events) == 3


def test_sched_002_simultaneous_events_in_different_tracks_stay_in_their_tracks():
    comp = song(
        Track("a", "alto", (event("C4", 0.0),)),
        Track("b", "tenor", (event("C3", 0.0),)),
    )

    result = CompositionScheduler().schedule(comp)

    assert names(result.tracks[0]) == ["C4"]
    assert names(result.tracks[1]) == ["C3"]


# --- TC-SCHED-003: overlapping -----------------------------------------------------------


def test_sched_003_overlapping_events_keep_their_full_durations():
    comp = song(Track("t1", "alto", (event("C4", 0.0, 2.0), event("E4", 1.0, 2.0))))

    result = CompositionScheduler().schedule(comp)

    first, second = result.tracks[0].events
    assert (first.start_time_seconds, first.duration_seconds) == (0.0, 2.0)
    assert (second.start_time_seconds, second.duration_seconds) == (1.0, 2.0)
    assert first.start_time_seconds + first.duration_seconds > second.start_time_seconds


def test_sched_003_a_long_event_containing_a_short_one_is_unchanged():
    comp = song(Track("t1", "alto", (event("E4", 1.0, 0.25), event("C4", 0.0, 4.0))))

    result = CompositionScheduler().schedule(comp)

    assert names(result.tracks[0]) == ["C4", "E4"]
    assert [e.duration_seconds for e in result.tracks[0].events] == [4.0, 0.25]


def test_sched_003_events_touching_end_to_start_are_unchanged():
    comp = song(Track("t1", "alto", (event("D4", 1.0, 1.0), event("C4", 0.0, 1.0))))

    result = CompositionScheduler().schedule(comp)

    assert starts(result.tracks[0]) == [0.0, 1.0]
    assert [e.duration_seconds for e in result.tracks[0].events] == [1.0, 1.0]


# --- TC-SCHED-004: seconds are canonical -------------------------------------------------


def test_sched_004_second_based_timing_is_not_scaled_by_the_tempo():
    for tempo in (30.0, 120.0, 240.0):
        comp = song(Track("t1", "alto", (event("C4", 1.5, 0.75),)), tempo=tempo)

        result = CompositionScheduler().schedule(comp)

        assert result.tracks[0].events[0].start_time_seconds == 1.5
        assert result.tracks[0].events[0].duration_seconds == 0.75
        assert result.tempo_bpm == tempo


def test_sched_004_the_baseline_offsets_are_preserved():
    events = tuple(event(n, float(i)) for i, n in enumerate(["C4", "D4", "E4", "F4", "G4"]))

    result = CompositionScheduler().schedule(song(Track("t1", "alto", events)))

    assert starts(result.tracks[0]) == [0.0, 1.0, 2.0, 3.0, 4.0]


def test_sched_004_the_result_is_a_frozen_composition():
    result = CompositionScheduler().schedule(song(Track("t1", "alto", (event(),))))

    with pytest.raises(dataclasses.FrozenInstanceError):
        result.title = "other"  # type: ignore[misc]
    assert isinstance(result.tracks, tuple)
    assert isinstance(result.tracks[0].events, tuple)


@pytest.mark.parametrize("bad", [None, "song", {"tracks": []}, Track("t1", "alto", ()), 5, []])
def test_sched_004_a_non_composition_is_rejected(bad):
    with pytest.raises(SynthesisError):
        CompositionScheduler().schedule(bad)  # type: ignore[arg-type]


def test_sched_004_a_large_composition_is_ordered_correctly():
    count = 2000
    events = tuple(event("C4", float((i * 7919) % count)) for i in range(count))

    result = CompositionScheduler().schedule(song(Track("t1", "alto", events)))

    assert starts(result.tracks[0]) == [float(i) for i in range(count)]


# --- TC-SCHED-005: beats to seconds ------------------------------------------------------


@pytest.mark.parametrize(
    ("beats", "tempo", "expected"),
    [
        (1, 120, 0.5),
        (4, 60, 4.0),
        (3, 90, 2.0),
        (0, 120, 0.0),
        (0.5, 120, 0.25),
        (1, 40, 1.5),
        (2.5, 150, 1.0),
        (8, 240, 2.0),
        (1, 1, 60.0),
        (10, 30, 20.0),
        (1, 60, 1.0),
        (0.25, 100, 0.15),
    ],
)
def test_sched_005_beats_convert_to_seconds_at_the_tempo(beats, tempo, expected):
    result = CompositionScheduler().beats_to_seconds(beats, tempo)

    assert isinstance(result, float)
    assert result == pytest.approx(expected, abs=1e-12)


def test_sched_005_one_beat_at_120_bpm_is_half_a_second_exactly():
    assert CompositionScheduler().beats_to_seconds(1.0, 120.0) == 0.5


def test_sched_005_conversion_is_linear_in_beats():
    scheduler = CompositionScheduler()

    one = scheduler.beats_to_seconds(1, 97.0)

    assert scheduler.beats_to_seconds(7, 97.0) == pytest.approx(7 * one, abs=1e-12)


def test_sched_005_a_faster_tempo_gives_a_shorter_time():
    scheduler = CompositionScheduler()

    assert scheduler.beats_to_seconds(4, 180) < scheduler.beats_to_seconds(4, 90)


def test_sched_005_conversion_does_not_change_the_composition_tempo():
    comp = song(Track("t1", "alto", (event(),)), tempo=90.0)

    CompositionScheduler().beats_to_seconds(1, comp.tempo_bpm)

    assert comp.tempo_bpm == 90.0


@pytest.mark.parametrize("bad", [-1, -0.001, math.nan, math.inf, -math.inf, "1", None, True, False])
def test_sched_005_invalid_beats_are_rejected(bad):
    with pytest.raises(ValidationError):
        CompositionScheduler().beats_to_seconds(bad, 120)


@pytest.mark.parametrize("bad", [0, -1, -120.0, math.nan, math.inf, "120", None, True, False])
def test_sched_005_invalid_tempo_is_rejected(bad):
    with pytest.raises(ValidationError):
        CompositionScheduler().beats_to_seconds(1, bad)


def test_sched_005_a_result_that_overflows_is_rejected():
    with pytest.raises(ValidationError):
        CompositionScheduler().beats_to_seconds(1e308, 1e-3)


def test_sched_005_a_huge_integer_is_rejected_not_an_overflow_error():
    with pytest.raises(ValidationError):
        CompositionScheduler().beats_to_seconds(10**400, 120)
