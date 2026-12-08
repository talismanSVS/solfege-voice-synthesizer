"""Unit tests for NoteParser (QA_TEST_PLAN section 10.1).

Covers TC-NOTE-001 .. TC-NOTE-006.

TDD status: GREEN. NoteParser is implemented in src/svs/domain/ and all
tests pass.

Interface (TDD section 11.1 / 12.1, CD section 3):

    svs.domain.musical_note.MusicalNote   frozen dataclass:
        midi_number, note_name, pitch_class, octave, frequency
    svs.domain.note_parser.NoteParser
        parse(value: str) -> MusicalNote          (TDD 12.1)
        from_midi(midi_number: int) -> MusicalNote
            MIDI-domain entry point (not named in the TDD; Product Owner
            to confirm the name).
    svs.domain.errors.InvalidNoteError < ValidationError < SVSError   (CD 3)

Normalization rule (implemented; SRS-NOTE-004 leaves it to implementation):
every note is spelled with sharps, derived from its MIDI number, so "Db4"
becomes "C#4" and "Cb4" becomes "B3". Pending Product Owner approval to
record this in the SRS/TDD.

Conventions: scientific pitch notation, C4 = MIDI 60, A4 = 440 Hz (CD 5).
"""

import dataclasses
import math

import pytest

from svs.domain.errors import InvalidNoteError, SVSError, ValidationError
from svs.domain.musical_note import MusicalNote
from svs.domain.note_parser import NoteParser


@pytest.fixture
def parser() -> NoteParser:
    return NoteParser()


def _expected_frequency(midi_number: int) -> float:
    return 440.0 * 2 ** ((midi_number - 69) / 12)


# --------------------------------------------------------------------------
# TC-NOTE-001 - Parse Valid Musical Note
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "text, pitch_class, octave, midi",
    [
        ("C4", "C", 4, 60),
        ("D4", "D", 4, 62),
        ("E4", "E", 4, 64),
        ("A4", "A", 4, 69),
        ("C5", "C", 5, 72),
    ],
)
def test_note_001_parse_valid_note(parser, text, pitch_class, octave, midi):
    note = parser.parse(text)

    assert isinstance(note, MusicalNote)
    assert note.note_name == text
    assert note.pitch_class == pitch_class
    assert note.octave == octave
    assert note.midi_number == midi
    assert note.frequency == pytest.approx(_expected_frequency(midi))


def test_note_001_result_is_normalized_and_immutable(parser):
    note = parser.parse("C4")

    assert note.frequency > 0
    assert 0 <= note.midi_number <= 127
    with pytest.raises(dataclasses.FrozenInstanceError):
        note.octave = 5  # type: ignore[misc]


def test_note_001_accidentals_per_tdd_examples(parser):
    sharp = parser.parse("F#4")
    flat = parser.parse("Bb3")

    assert sharp.midi_number == 66
    assert sharp.octave == 4
    assert flat.midi_number == 58
    assert flat.octave == 3


# --------------------------------------------------------------------------
# TC-NOTE-002 - Reject Invalid Musical Note
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["H4", "X3", "C##"])
def test_note_002_reject_invalid_note(parser, bad):
    with pytest.raises(InvalidNoteError) as excinfo:
        parser.parse(bad)

    # Error information identifies the invalid input.
    assert bad in str(excinfo.value)


def test_note_002_error_belongs_to_documented_tree():
    assert issubclass(InvalidNoteError, ValidationError)
    assert issubclass(ValidationError, SVSError)


@pytest.mark.parametrize("bad", ["", "   ", "4", "C", "C4 ", "Do4"])
def test_note_002_reject_malformed_text(parser, bad):
    # Empty, octave-less, whitespace-padded, and Solfege-named input
    # (CD 5: scientific pitch notation only, no "Do2"-style names).
    with pytest.raises(InvalidNoteError):
        parser.parse(bad)


@pytest.mark.parametrize("bad", [None, 60, 60.0, ["C4"]])
def test_note_002_reject_non_string_input(parser, bad):
    with pytest.raises(InvalidNoteError):
        parser.parse(bad)  # type: ignore[arg-type]


def test_note_002_parser_remains_operational_after_error(parser):
    with pytest.raises(InvalidNoteError):
        parser.parse("H4")

    assert parser.parse("C4").midi_number == 60


# --------------------------------------------------------------------------
# TC-NOTE-003 - Parse Lowest MIDI Boundary
# --------------------------------------------------------------------------
def test_note_003_lowest_midi_boundary(parser):
    note = parser.from_midi(0)

    assert note.midi_number == 0
    assert note.pitch_class == "C"
    assert note.octave == -1
    assert note.note_name == "C-1"
    assert note.frequency == pytest.approx(_expected_frequency(0))
    assert math.isfinite(note.frequency) and note.frequency > 0


# --------------------------------------------------------------------------
# TC-NOTE-004 - Parse Highest MIDI Boundary
# --------------------------------------------------------------------------
def test_note_004_highest_midi_boundary(parser):
    note = parser.from_midi(127)

    assert note.midi_number == 127
    assert note.pitch_class == "G"
    assert note.octave == 9
    assert note.note_name == "G9"
    assert note.frequency == pytest.approx(_expected_frequency(127))


# --------------------------------------------------------------------------
# TC-NOTE-005 - Reject MIDI Values Outside Supported Range
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [-1, 128])
def test_note_005_reject_out_of_range_midi(parser, bad):
    with pytest.raises(InvalidNoteError) as excinfo:
        parser.from_midi(bad)

    assert str(bad) in str(excinfo.value)


@pytest.mark.parametrize("bad", [60.5, "60", None, True])
def test_note_005_reject_non_integer_midi(parser, bad):
    # bool is an int subclass in Python; True must not silently become MIDI 1.
    with pytest.raises(InvalidNoteError):
        parser.from_midi(bad)  # type: ignore[arg-type]


# --------------------------------------------------------------------------
# TC-NOTE-006 - Verify Musical Note Normalization
# --------------------------------------------------------------------------
@pytest.mark.parametrize("midi", [0, 21, 60, 61, 69, 100, 127])
def test_note_006_name_and_midi_paths_agree(parser, midi):
    from_midi = parser.from_midi(midi)
    from_name = parser.parse(from_midi.note_name)

    assert from_name == from_midi


def test_note_006_enharmonic_spellings_share_pitch(parser):
    sharp = parser.parse("C#4")
    flat = parser.parse("Db4")

    # Normalization must not change the represented pitch.
    assert sharp.midi_number == flat.midi_number == 61
    assert sharp.octave == flat.octave == 4
    assert sharp.frequency == pytest.approx(flat.frequency)


def test_note_006_canonical_spelling_is_sharp(parser):
    assert parser.parse("Db4").note_name == "C#4"
    assert parser.parse("Db4").pitch_class == "C#"
    assert parser.parse("Bb3").note_name == "A#3"
    assert parser.parse("F#4").note_name == "F#4"
    # Octave follows the pitch, not the written digit.
    assert parser.parse("Cb4").note_name == "B3"
    assert parser.parse("B#3").note_name == "C4"


def test_note_006_octave_boundary_spelling(parser):
    # Cb4 / B#3 cross the octave boundary; the pitch must follow the
    # accidental, not the written octave digit.
    assert parser.parse("Cb4").midi_number == 59
    assert parser.parse("B#3").midi_number == 60


@pytest.mark.parametrize(
    "alias", ["C4#", "C-sharp4", "Csharp4", "Do4", "c4 ", "c4", "a4", "db4", "F#4 ", "BB3"]
)
def test_note_006_unsupported_aliases_rejected(parser, alias):
    with pytest.raises(InvalidNoteError):
        parser.parse(alias)


def test_note_006_parse_is_deterministic(parser):
    assert parser.parse("A4") == parser.parse("A4")
    assert parser.parse("A4") == NoteParser().parse("A4")
