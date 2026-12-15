"""Tests for validating render options before any work is done.

Status: GREEN. Proposed by Colin on 2026-12-14; approved by the Product Owner on 2026-12-14 with the
two changes after Grace's review (an exact exception class, one more CLI case).
Requirements: SRS-CORE-003 (offline rendering), SRS-CLI-003 (the render command),
SRS-API-004 and 005 (rendering and controlled errors); the owner observation "late
render-option validation"
recorded in the handoff log since the CLI review (2026-12-11).
QA cases: TC-RENDER-008 to TC-RENDER-011 (new; TC-RENDER-001 to 007 cover the renderer).
TDD: sections 27.3, 31.1 and 34.1.

Today ``OfflineRenderer.render`` checks ``channels`` and ``clipping`` only in the final
``AudioMixer.mix`` call, after every event of every track has been synthesized. A bad value
(``--channels 3``, ``clipping="soft"``) therefore fails correctly but only after all the DSP
work, and ``SolfegeVoiceSynthesizer.render_file`` and ``svs render`` parse the whole composition
file first. Nothing wrong is ever written, so this is an efficiency and feedback defect, not a
correctness one. These tests pin the contract that the options are checked first.

[DECISION 1] One definition. ``svs.audio.mixer`` gains ``validate_mix_options(channels,
    clipping) -> None``, the two checks ``AudioMixer.mix_detailed`` already makes, with the same
    messages and ``ConfigurationError``; the mixer calls it, and so does the renderer, so the
    rules cannot drift apart. The mixer's own behavior does not change. Alternative: copy the
    checks into the renderer. Rejected: two copies.
[DECISION 2] The renderer. ``OfflineRenderer.render`` (and so ``render_to_wav``, the API and the
    CLI) validates ``channels`` and then ``clipping`` immediately after the composition type and
    the seed, before the voices are looked up and before anything is synthesized. When several
    arguments are wrong the first in this order is reported: composition type, seed, channels,
    clipping, then the composition's contents (voices, empty composition, timeline). The new
    order moves an option error ahead of an unknown voice or an empty composition, which used to
    be reported first. ``render_to_wav`` keeps ``bit_depth`` first (its adapter is created
    first) and writes nothing. The messages are unchanged and, being about the call and not a
    track or event, carry no track or event prefix.
[DECISION 3] The API. ``render_composition`` needs nothing more (the renderer checks first).
    ``render_file`` validates ``channels`` and ``clipping`` *before reading and parsing the
    file*, so a bad option is reported even when the file is missing or malformed, and the
    parser is never called. Alternative: leave the parse first. Rejected: parsing a file of up
    to 10 MiB to report an option error that costs nothing to find.
[DECISION 4] The CLI changes only through the API: ``svs render --channels 3`` or ``--clipping
    soft`` exits 1 with the same ``error:`` line, no output file and no synthesis, now also when
    the input file is missing. Argparse usage errors (``--channels x``) stay exit 2.
[DECISION 5] Out of scope: ``seed``, ``bit_depth`` and ``sample_rate`` (already checked first),
    the mixer's other checks (empty track list, sample-rate mismatch, size limit), any new
    option, any change to a valid option's output, and the ``AudioBuffer`` /
    ``FormantProcessor`` frame-guard decision.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from svs.api import SolfegeVoiceSynthesizer
from svs.audio.mixer import CLIPPING_STRATEGIES, AudioMixer, validate_mix_options
from svs.cli import main
from svs.composition.models import Composition, Track
from svs.composition.parser import CompositionParser
from svs.composition.renderer import OfflineRenderer
from svs.domain.errors import (
    ConfigurationError,
    SynthesisError,
    ValidationError,
    VoiceNotFoundError,
)
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.synthesis.additive import AdditiveVocalSynthesisEngine
from svs.voices.registry import VoiceRegistry

ROOT = Path(__file__).resolve().parents[2]
VOICES = ROOT / "config" / "voices"
FIXTURE = ROOT / "tests" / "fixtures" / "ascending_solfege.json"
RATE = 22050
BAD_CHANNELS = [0, 3, -1, True, False, "2", None, 1.0, 2.5, [2]]
BAD_CLIPPING = ["soft", "NORMALIZE", "", None, True, 1, ["none"]]


class Spy(AdditiveVocalSynthesisEngine):
    def __init__(self) -> None:
        self.calls: list[object] = []

    def synthesize(self, event: Any, voice_profile: Any, sample_rate: Any) -> Any:
        self.calls.append(event)
        return super().synthesize(event, voice_profile, sample_rate)


def note_composition(voice: str = "alto") -> Composition:
    event = MusicalEvent(NoteParser().parse("C4"), 0.0, 0.3, 0.8)
    return Composition("t", 120.0, (Track("t1", voice, (event,)),))


def renderer(spy: Spy | None = None) -> OfflineRenderer:
    return OfflineRenderer(VoiceRegistry(VOICES), RATE, engine=spy)


@pytest.fixture
def synthesis_calls(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    """Counts every event synthesized by the real engine, however it is reached."""
    calls: list[object] = []
    original = AdditiveVocalSynthesisEngine.synthesize

    def counting(self: Any, event: Any, voice_profile: Any, sample_rate: Any) -> Any:
        calls.append(event)
        return original(self, event, voice_profile, sample_rate)

    monkeypatch.setattr(AdditiveVocalSynthesisEngine, "synthesize", counting)
    return calls


@pytest.fixture
def parse_calls(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    calls: list[object] = []
    original = CompositionParser.parse_file

    def counting(self: Any, path: Any) -> Any:
        calls.append(path)
        return original(self, path)

    monkeypatch.setattr(CompositionParser, "parse_file", counting)
    return calls


# ------------------------------------------------- TC-RENDER-008: one shared definition


def test_render_008_the_strategies_are_the_three_known_ones():
    assert tuple(CLIPPING_STRATEGIES) == ("normalize", "hard_clip", "none")


@pytest.mark.parametrize("channels", [1, 2])
@pytest.mark.parametrize("clipping", ["normalize", "hard_clip", "none"])
def test_render_008_valid_options_are_accepted(channels, clipping):
    assert validate_mix_options(channels, clipping) is None


@pytest.mark.parametrize("bad", BAD_CHANNELS)
def test_render_008_invalid_channels_are_rejected_with_the_mixer_message(bad):
    with pytest.raises(ConfigurationError, match="channels must be 1 or 2, got") as direct:
        validate_mix_options(bad, "normalize")
    with pytest.raises(ConfigurationError) as mixer:
        AudioMixer().mix([], channels=bad)
    assert str(direct.value) == str(mixer.value)


@pytest.mark.parametrize("bad", BAD_CLIPPING)
def test_render_008_invalid_clipping_is_rejected_with_the_mixer_message(bad):
    with pytest.raises(ConfigurationError, match="clipping must be one of") as direct:
        validate_mix_options(1, bad)
    with pytest.raises(ConfigurationError) as mixer:
        AudioMixer().mix([], clipping=bad)
    assert str(direct.value) == str(mixer.value)


def test_render_008_channels_are_checked_before_clipping():
    with pytest.raises(ConfigurationError, match="channels"):
        validate_mix_options(3, "soft")


def test_render_008_the_message_names_the_valid_strategies_and_the_value():
    with pytest.raises(ConfigurationError) as raised:
        validate_mix_options(1, "soft")
    assert str(raised.value) == "clipping must be one of normalize, hard_clip, none, got 'soft'"
    with pytest.raises(ConfigurationError) as raised:
        validate_mix_options(3, "none")
    assert str(raised.value) == "channels must be 1 or 2, got 3"


# --------------------------------------------- TC-RENDER-009: the renderer fails fast


@pytest.mark.parametrize("bad", BAD_CHANNELS)
def test_render_009_invalid_channels_fail_before_any_synthesis(bad):
    spy = Spy()
    with pytest.raises(ConfigurationError, match="channels must be 1 or 2") as raised:
        renderer(spy).render(note_composition(), channels=bad)
    assert spy.calls == []
    assert "track" not in str(raised.value)
    assert "event" not in str(raised.value)


@pytest.mark.parametrize("bad", BAD_CLIPPING)
def test_render_009_invalid_clipping_fails_before_any_synthesis(bad):
    spy = Spy()
    with pytest.raises(ConfigurationError, match="clipping must be one of") as raised:
        renderer(spy).render(note_composition(), clipping=bad)
    assert spy.calls == []
    assert "track" not in str(raised.value)


def test_render_009_a_long_composition_is_rejected_without_rendering_any_of_it():
    events = tuple(
        MusicalEvent(NoteParser().parse("C4"), 0.5 * index, 0.4, 0.8) for index in range(40)
    )
    spy = Spy()
    with pytest.raises(ConfigurationError):
        renderer(spy).render(Composition("long", 120.0, (Track("t1", "alto", events),)), channels=3)
    assert spy.calls == []


@pytest.mark.parametrize("bad", [3, 0, True])
def test_render_009_render_to_wav_checks_channels_first_and_writes_nothing(tmp_path, bad):
    spy = Spy()
    with pytest.raises(ConfigurationError, match="channels"):
        renderer(spy).render_to_wav(note_composition(), tmp_path / "a.wav", channels=bad)
    assert spy.calls == []
    assert list(tmp_path.iterdir()) == []


def test_render_009_render_to_wav_checks_clipping_first_and_writes_nothing(tmp_path):
    spy = Spy()
    with pytest.raises(ConfigurationError, match="clipping"):
        renderer(spy).render_to_wav(note_composition(), tmp_path / "a.wav", clipping="soft")
    assert spy.calls == []
    assert list(tmp_path.iterdir()) == []


def test_render_009_the_bit_depth_is_still_reported_first_by_render_to_wav(tmp_path):
    with pytest.raises(ConfigurationError, match="bit_depth"):
        renderer().render_to_wav(
            note_composition(), tmp_path / "a.wav", bit_depth=12, channels=3, clipping="soft"
        )


def test_render_009_when_several_arguments_are_wrong_the_first_in_order_is_reported():
    with pytest.raises(ConfigurationError, match="seed"):
        renderer().render(note_composition(), channels=3, clipping="soft", seed=-1)
    with pytest.raises(ConfigurationError, match="channels"):
        renderer().render(note_composition(), channels=3, clipping="soft")
    with pytest.raises(SynthesisError, match="composition"):
        renderer().render("not a composition", channels=3)  # type: ignore[arg-type]


def test_render_009_an_option_error_now_comes_before_voice_and_content_errors():
    with pytest.raises(ConfigurationError, match="channels"):
        renderer().render(note_composition("no-such-voice"), channels=3)
    with pytest.raises(ConfigurationError, match="clipping"):
        renderer().render(Composition("empty", 120.0, ()), clipping="soft")
    # With valid options the old errors are unchanged.
    with pytest.raises(VoiceNotFoundError, match="no-such-voice"):
        renderer().render(note_composition("no-such-voice"))
    with pytest.raises(ValidationError, match="no events"):
        renderer().render(Composition("empty", 120.0, ()))


@pytest.mark.parametrize("channels", [1, 2])
@pytest.mark.parametrize("clipping", ["normalize", "hard_clip", "none"])
def test_render_009_valid_options_render_as_before(channels, clipping):
    spy = Spy()
    audio = renderer(spy).render(note_composition(), channels=channels, clipping=clipping)
    assert audio.channels == channels
    assert len(spy.calls) == 1


def test_render_009_a_rejected_call_leaves_the_renderer_usable_and_deterministic():
    r = renderer()
    first = r.render(note_composition(), seed=5)
    with pytest.raises(ConfigurationError):
        r.render(note_composition(), channels=3)
    with pytest.raises(ConfigurationError):
        r.render(note_composition(), clipping="soft")
    second = r.render(note_composition(), seed=5)
    assert (first.samples == second.samples).all()


# ------------------------------------------------------- TC-RENDER-010: the public API


@pytest.mark.parametrize(("option", "bad"), [("channels", 3), ("clipping", "soft")])
def test_render_010_render_composition_fails_before_any_synthesis(synthesis_calls, option, bad):
    synth = SolfegeVoiceSynthesizer(sample_rate=RATE)
    with pytest.raises(ConfigurationError, match=option):
        synth.render_composition(note_composition(), **{option: bad})
    assert synthesis_calls == []


@pytest.mark.parametrize(("option", "bad"), [("channels", 3), ("clipping", "soft")])
def test_render_010_render_file_fails_before_parsing_or_synthesis(
    synthesis_calls, parse_calls, option, bad
):
    synth = SolfegeVoiceSynthesizer(sample_rate=RATE)
    with pytest.raises(ConfigurationError, match=option):
        synth.render_file(FIXTURE, **{option: bad})
    assert parse_calls == []
    assert synthesis_calls == []


def test_render_010_a_bad_option_is_reported_even_for_a_missing_or_malformed_file(
    tmp_path, parse_calls
):
    synth = SolfegeVoiceSynthesizer(sample_rate=RATE)
    with pytest.raises(ConfigurationError, match="channels"):
        synth.render_file(tmp_path / "absent.json", channels=3)
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    with pytest.raises(ConfigurationError, match="clipping"):
        synth.render_file(broken, clipping="soft")
    assert parse_calls == []


def test_render_010_with_valid_options_a_missing_file_is_still_a_validation_error(tmp_path):
    synth = SolfegeVoiceSynthesizer(sample_rate=RATE)
    with pytest.raises(ValidationError, match="not found"):
        synth.render_file(tmp_path / "absent.json")


def test_render_010_the_api_error_is_the_same_as_the_renderers():
    synth = SolfegeVoiceSynthesizer(sample_rate=RATE)
    with pytest.raises(ConfigurationError) as api:
        synth.render_composition(note_composition(), channels=3)
    with pytest.raises(ConfigurationError) as direct:
        renderer().render(note_composition(), channels=3)
    assert str(api.value) == str(direct.value)


def test_render_010_valid_options_through_the_api_are_unchanged():
    synth = SolfegeVoiceSynthesizer(sample_rate=RATE)
    audio = synth.render_file(FIXTURE, channels=2, clipping="hard_clip")
    assert audio.channels == 2


# --------------------------------------------------------- TC-RENDER-011: the command


def render_argv(output: Path, *extra: str, source: Path = FIXTURE) -> list[str]:
    return [
        "render",
        "--input",
        str(source),
        "--output",
        str(output),
        "--sample-rate",
        str(RATE),
    ] + list(extra)


@pytest.mark.parametrize(
    ("option", "value", "message"),
    [
        ("--channels", "3", "channels must be 1 or 2, got 3"),
        ("--channels", "0", "channels must be 1 or 2, got 0"),
        ("--clipping", "soft", "clipping must be one of normalize, hard_clip, none, got 'soft'"),
    ],
)
def test_render_011_a_bad_option_exits_one_with_one_error_line_and_does_no_work(
    tmp_path, capsys, synthesis_calls, parse_calls, option, value, message
):
    output = tmp_path / "out.wav"
    assert main(render_argv(output, option, value)) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"error: {message}\n"
    assert not output.exists()
    assert parse_calls == []
    assert synthesis_calls == []


def test_render_011_a_bad_option_is_reported_before_a_missing_input_file(tmp_path, capsys):
    argv = render_argv(tmp_path / "out.wav", "--channels", "3", source=tmp_path / "absent.json")
    assert main(argv) == 1
    assert "channels must be 1 or 2" in capsys.readouterr().err


def test_render_011_a_bad_clipping_is_reported_before_a_missing_input_file(
    tmp_path, capsys, synthesis_calls, parse_calls
):
    argv = render_argv(tmp_path / "out.wav", "--clipping", "soft", source=tmp_path / "absent.json")
    assert main(argv) == 1
    assert "clipping must be one of" in capsys.readouterr().err
    assert parse_calls == []
    assert synthesis_calls == []
    assert not (tmp_path / "out.wav").exists()


def test_render_011_a_missing_input_file_with_valid_options_is_unchanged(tmp_path, capsys):
    assert main(render_argv(tmp_path / "out.wav", source=tmp_path / "absent.json")) == 1
    assert "not found" in capsys.readouterr().err


def test_render_011_valid_options_still_render_and_write_the_file(tmp_path, capsys):
    output = tmp_path / "out.wav"
    assert main(render_argv(output, "--channels", "2", "--clipping", "hard_clip")) == 0
    assert output.read_bytes()[:4] == b"RIFF"
    assert "2 channel(s)" in capsys.readouterr().out


def test_render_011_a_non_numeric_channels_value_is_still_a_usage_error(tmp_path, capsys):
    assert main(render_argv(tmp_path / "out.wav", "--channels", "x")) == 2
    assert capsys.readouterr().out == ""


def test_render_011_the_fixture_is_a_valid_composition():
    json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert FIXTURE.is_file()
