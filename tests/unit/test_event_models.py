"""Unit tests for MusicalEvent, SingingEvent and SynthesisError (TDD sections 11.2, 11.5, 16.1.1).

TDD status: GREEN. MusicalEvent, SingingEvent and SynthesisError are implemented in
src/svs/domain/ and all tests pass.

These are the inputs of AdditiveVocalSynthesisEngine (see test_additive_engine.py).

Contract approved by the Product Owner on 2026-12-09 (TDD section 16.1.1):

    svs.domain.musical_event.MusicalEvent(note, start_time_seconds, duration_seconds, velocity)
        frozen dataclass; note is a MusicalNote
        start_time_seconds >= 0, duration_seconds > 0, 0.0 <= velocity <= 1.0
    svs.domain.singing_event.SingingEvent(musical_event, solfege, phonetics, voice_id)
        frozen dataclass; no validation of its own
    svs.domain.errors.SynthesisError < SVSError   (CD section 3)

Approved decisions:
  - The TDD models are the internal contract. The SRS/PRD SingingEvent (event ID,
    MIDI note, duration in milliseconds, integer velocity) is the external input
    shape; adapters convert (velocity / 127, milliseconds / 1000).
  - MusicalEvent validates at construction. Numbers must be finite, non-bool reals
    and are stored as float. A bad duration raises InvalidDurationError; a bad start
    time, a bad velocity, or a note that is not a MusicalNote raises ValidationError.
  - SingingEvent only carries its parts; the engine validates what it uses.
  - SynthesisError (already in the CD exception tree) is added to errors.py.
"""

import dataclasses
import math

import pytest

from svs.domain.errors import InvalidDurationError, SVSError, SynthesisError, ValidationError
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.domain.singing_event import SingingEvent
from svs.phonetics.resolver import PhoneticResolver
from svs.solfege.mapper import FixedDoMapper

NOTE = NoteParser().parse("C4")


def _singing_event(voice_id="alto"):
    solfege = FixedDoMapper().map(NOTE)
    phonetics = PhoneticResolver().resolve(solfege, 1.0)
    return SingingEvent(MusicalEvent(NOTE, 0.0, 1.0, 1.0), solfege, phonetics, voice_id)


# --- MusicalEvent ------------------------------------------------------------------------


def test_musical_event_stores_its_fields():
    event = MusicalEvent(NOTE, 0.5, 1.25, 0.8)

    assert event.note == NOTE
    assert event.start_time_seconds == 0.5
    assert event.duration_seconds == 1.25
    assert event.velocity == 0.8


def test_musical_event_is_frozen():
    event = MusicalEvent(NOTE, 0.0, 1.0, 1.0)

    with pytest.raises(dataclasses.FrozenInstanceError):
        event.velocity = 0.5  # type: ignore[misc]


def test_musical_event_equal_events_compare_and_hash_equal():
    first = MusicalEvent(NOTE, 0.0, 1.0, 0.5)
    second = MusicalEvent(NOTE, 0.0, 1.0, 0.5)

    assert first == second
    assert hash(first) == hash(second)
    assert first != MusicalEvent(NOTE, 0.0, 1.0, 0.6)


def test_musical_event_numbers_are_stored_as_floats():
    event = MusicalEvent(NOTE, 0, 2, 1)

    assert (event.start_time_seconds, event.duration_seconds, event.velocity) == (0.0, 2.0, 1.0)
    assert all(
        isinstance(value, float)
        for value in (event.start_time_seconds, event.duration_seconds, event.velocity)
    )


@pytest.mark.parametrize("velocity", [0.0, 0.001, 0.5, 1.0])
def test_musical_event_velocity_bounds_accepted(velocity):
    assert MusicalEvent(NOTE, 0.0, 1.0, velocity).velocity == velocity


@pytest.mark.parametrize("start", [0.0, 0.001, 12.5, 3600.0])
def test_musical_event_start_time_accepted(start):
    assert MusicalEvent(NOTE, start, 1.0, 1.0).start_time_seconds == start


@pytest.mark.parametrize("bad", [-0.001, -1.0, math.nan, math.inf, -math.inf, "0", None, True])
def test_musical_event_invalid_start_time_rejected(bad):
    with pytest.raises(ValidationError):
        MusicalEvent(NOTE, bad, 1.0, 1.0)


@pytest.mark.parametrize("bad", [0, 0.0, -1.0, math.nan, math.inf, "1", None, True, 10**400])
def test_musical_event_invalid_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        MusicalEvent(NOTE, 0.0, bad, 1.0)


@pytest.mark.parametrize("bad", [-0.01, 1.01, 2, math.nan, math.inf, "1", None, True, 10**400])
def test_musical_event_invalid_velocity_rejected(bad):
    with pytest.raises(ValidationError):
        MusicalEvent(NOTE, 0.0, 1.0, bad)


@pytest.mark.parametrize("bad", ["C4", None, 261.63, 60])
def test_musical_event_note_must_be_a_musical_note(bad):
    with pytest.raises(ValidationError):
        MusicalEvent(bad, 0.0, 1.0, 1.0)


# --- SingingEvent ------------------------------------------------------------------------


def test_singing_event_stores_its_parts():
    event = _singing_event("tenor")

    assert event.musical_event.note == NOTE
    assert event.solfege.syllable == "Do"
    assert event.phonetics.vowel == "o"
    assert event.voice_id == "tenor"


def test_singing_event_is_frozen():
    event = _singing_event()

    with pytest.raises(dataclasses.FrozenInstanceError):
        event.voice_id = "bass"  # type: ignore[misc]


def test_singing_event_equality_follows_its_parts():
    assert _singing_event("alto") == _singing_event("alto")
    assert _singing_event("alto") != _singing_event("tenor")


# --- SynthesisError ----------------------------------------------------------------------


def test_synthesis_error_is_part_of_the_svs_tree():
    assert issubclass(SynthesisError, SVSError)
    assert not issubclass(SynthesisError, ValidationError)
