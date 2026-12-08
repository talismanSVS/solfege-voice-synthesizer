"""Unit tests for SolfegeMapper / FixedDoMapper (QA_TEST_PLAN section 10.3).

Covers TC-SOL-001 .. TC-SOL-005.

TDD status: RED. Written before the implementation exists.

Interface (TDD sections 11.3, 14.1, 14.2):

    svs.domain.solfege_result.SolfegeResult   frozen dataclass:
        syllable, source_pitch_class, mapping_mode
    svs.solfege.mapper.SolfegeMapper          ABC, abstract map(note) -> SolfegeResult
    svs.solfege.mapper.FixedDoMapper          C Do, D Re, E Mi, F Fa, G Sol, A La, B Ti;
                                              mapping_mode == "fixed_do"
    svs.domain.errors.SolfegeMappingError < SVSError   (CD section 3)

ASSUMPTIONS needing Grace/Tim confirmation:
  - Module paths above (specs name classes and the `solfege/` package, not
    modules).
  - Accidentals are rejected with SolfegeMappingError (CD section 3: "includes
    unsupported accidentals before chromatic support"). NoteParser normalizes
    to sharps, so Bb4 reaches the mapper as A#4 and is rejected too.
  - A pitch class outside C..B (only constructible by hand) and a non-
    MusicalNote argument also raise SolfegeMappingError.
  - Chromatic syllables (Di, Ri, ...) are never produced by FixedDoMapper.
"""

import dataclasses
from abc import ABC

import pytest

from svs.domain.errors import SolfegeMappingError, SVSError
from svs.domain.musical_note import MusicalNote
from svs.domain.note_parser import NoteParser
from svs.domain.solfege_result import SolfegeResult
from svs.solfege.mapper import FixedDoMapper, SolfegeMapper

NATURALS = {"C": "Do", "D": "Re", "E": "Mi", "F": "Fa", "G": "Sol", "A": "La", "B": "Ti"}


@pytest.fixture
def parser() -> NoteParser:
    return NoteParser()


@pytest.fixture
def mapper() -> FixedDoMapper:
    return FixedDoMapper()


# --------------------------------------------------------------------------
# TC-SOL-001 - Verify Complete Fixed-Do Mapping
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "text, syllable",
    [
        ("C4", "Do"),
        ("D4", "Re"),
        ("E4", "Mi"),
        ("F4", "Fa"),
        ("G4", "Sol"),
        ("A4", "La"),
        ("B4", "Ti"),
    ],
)
def test_sol_001_fixed_do_mapping(mapper, parser, text, syllable):
    result = mapper.map(parser.parse(text))

    assert isinstance(result, SolfegeResult)
    assert result.syllable == syllable
    assert result.source_pitch_class == text[0]
    assert result.mapping_mode == "fixed_do"


def test_sol_001_no_pitch_class_omitted(mapper, parser):
    syllables = {mapper.map(parser.parse(f"{pc}4")).syllable for pc in NATURALS}

    assert syllables == set(NATURALS.values())
    assert len(syllables) == 7


def test_sol_001_result_is_immutable(mapper, parser):
    result = mapper.map(parser.parse("C4"))

    with pytest.raises(dataclasses.FrozenInstanceError):
        result.syllable = "Re"  # type: ignore[misc]


# --------------------------------------------------------------------------
# TC-SOL-002 - Verify Octave Independence
# --------------------------------------------------------------------------
@pytest.mark.parametrize("octave", [2, 3, 4, 5, 6])
def test_sol_002_c_is_do_in_every_octave(mapper, parser, octave):
    assert mapper.map(parser.parse(f"C{octave}")).syllable == "Do"


@pytest.mark.parametrize("pitch_class", list(NATURALS))
def test_sol_002_octave_does_not_change_syllable(mapper, parser, pitch_class):
    results = {mapper.map(parser.parse(f"{pitch_class}{o}")) for o in range(0, 9)}

    assert len(results) == 1


def test_sol_002_note_is_not_modified_and_pitch_remains_available(mapper, parser):
    note = parser.parse("C5")
    before = dataclasses.replace(note)

    mapper.map(note)

    # Octave, MIDI number, and frequency stay on the note for synthesis.
    assert note == before
    assert (note.octave, note.midi_number) == (5, 72)
    assert note.frequency == pytest.approx(523.251, abs=5e-4)


# --------------------------------------------------------------------------
# TC-SOL-003 - Verify All Seven Natural Pitch Classes Across Octaves
# --------------------------------------------------------------------------
@pytest.mark.parametrize("pitch_class, syllable", list(NATURALS.items()))
@pytest.mark.parametrize("octave", [0, 1, 2, 3, 4, 5, 6, 7, 8])
def test_sol_003_naturals_across_octaves(mapper, parser, pitch_class, syllable, octave):
    result = mapper.map(parser.parse(f"{pitch_class}{octave}"))

    assert result.syllable == syllable
    assert result.source_pitch_class == pitch_class


def test_sol_003_every_natural_midi_note_maps_by_pitch_class(mapper, parser):
    natural_count = 0
    for midi in range(128):
        note = parser.from_midi(midi)
        if len(note.pitch_class) == 1:
            natural_count += 1
            assert mapper.map(note).syllable == NATURALS[note.pitch_class]

    assert natural_count == 75  # 128 MIDI notes minus 53 sharps


# --------------------------------------------------------------------------
# TC-SOL-004 - Verify Unsupported Chromatic Mapping Behavior
# --------------------------------------------------------------------------
@pytest.mark.parametrize("text", ["C#4", "Bb4", "D#4", "F#4", "G#4", "A#4", "Db4", "Eb5"])
def test_sol_004_accidentals_rejected(mapper, parser, text):
    note = parser.parse(text)

    with pytest.raises(SolfegeMappingError) as excinfo:
        mapper.map(note)

    # The error identifies the unsupported pitch class.
    assert note.pitch_class in str(excinfo.value)


def test_sol_004_never_silently_assigns_a_natural_syllable(mapper, parser):
    for midi in range(128):
        note = parser.from_midi(midi)
        if len(note.pitch_class) == 2:
            with pytest.raises(SolfegeMappingError):
                mapper.map(note)


def test_sol_004_error_belongs_to_documented_tree():
    assert issubclass(SolfegeMappingError, SVSError)


def test_sol_004_unknown_pitch_class_rejected(mapper):
    bogus = MusicalNote(midi_number=60, note_name="H4", pitch_class="H", octave=4, frequency=261.6)

    with pytest.raises(SolfegeMappingError):
        mapper.map(bogus)


@pytest.mark.parametrize("bad", [None, "C4", 60, {"pitch_class": "C"}])
def test_sol_004_non_note_input_rejected(mapper, bad):
    with pytest.raises(SolfegeMappingError):
        mapper.map(bad)  # type: ignore[arg-type]


def test_sol_004_mapper_remains_operational_after_error(mapper, parser):
    with pytest.raises(SolfegeMappingError):
        mapper.map(parser.parse("C#4"))

    assert mapper.map(parser.parse("C4")).syllable == "Do"


# --------------------------------------------------------------------------
# TC-SOL-005 - Verify Mapper Interface Contract
# --------------------------------------------------------------------------
def test_sol_005_solfege_mapper_is_abstract():
    assert issubclass(SolfegeMapper, ABC)
    with pytest.raises(TypeError):
        SolfegeMapper()  # type: ignore[abstract]


def test_sol_005_fixed_do_conforms_to_interface(parser):
    mapper: SolfegeMapper = FixedDoMapper()

    assert isinstance(mapper, SolfegeMapper)
    result = mapper.map(parser.parse("G4"))
    assert isinstance(result, SolfegeResult)
    assert {f.name for f in dataclasses.fields(result)} == {
        "syllable",
        "source_pitch_class",
        "mapping_mode",
    }


def test_sol_005_strategy_is_replaceable(parser):
    class ReversedMapper(SolfegeMapper):
        def map(self, note: MusicalNote) -> SolfegeResult:
            return SolfegeResult(
                syllable="X", source_pitch_class=note.pitch_class, mapping_mode="test_double"
            )

    def describe(mapper: SolfegeMapper, text: str) -> str:
        return mapper.map(parser.parse(text)).syllable

    # Consumer code written against the interface works with any strategy.
    assert describe(FixedDoMapper(), "C4") == "Do"
    assert describe(ReversedMapper(), "C4") == "X"


def test_sol_005_mapper_is_stateless(mapper, parser):
    first = mapper.map(parser.parse("E4"))
    mapper.map(parser.parse("A4"))

    assert mapper.map(parser.parse("E4")) == first
