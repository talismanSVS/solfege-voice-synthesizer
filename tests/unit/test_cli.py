"""Unit tests for the command-line interface (QA_TEST_PLAN section 14.2, TC-CLI-001 to 005).

TDD status: GREEN. The contract below (DECISIONS 1 to 7, with the Grace review amendments)
was approved by the Product Owner on 2026-12-11 and is recorded in TDD 35.2. Implementation:
svs.cli and svs.__main__. Cases TC-CLI-001 to 007 are in QA section 14.2.

Requirements: SRS-CLI-001 to 004, SRS-COMP-006, SRS-ERR-001, SRS-ERR-004, SRS-AUDIO-002.
Design: TDD 35 (the CLI is a thin layer over the application service and does not call
low-level synthesis), TSD 39, SAD 26.

Interface:

    svs.cli.main(argv=None) -> int       runs a command and returns the exit code
    python -m svs ...                    svs/__main__.py calls sys.exit(main())

    svs sing --note N --duration S --voice V --output FILE
             [--velocity 0.8] [--seed 0] [--sample-rate 44100] [--bit-depth 16]
             [--voices-directory DIR]
    svs render --input FILE --output FILE [--channels 1] [--clipping normalize]
             [--seed 0] [--sample-rate 44100] [--bit-depth 16] [--voices-directory DIR]
    svs validate --input FILE [--voices-directory DIR]
    svs voices [--voices-directory DIR]

  - [DECISION 1] Entry point. `main(argv=None)` parses `argv` (default `sys.argv[1:]`),
    runs the command and returns the exit code; it never raises SystemExit or an
    exception. `python -m svs` runs it. There is no installed `svs` console command
    because packaging (pyproject metadata and entry points) is not approved yet; the
    documented command is `python -m svs`, and the CLI examples in the docs read
    `svs ...` as shorthand for it.
  - [DECISION 2] Syntax follows TSD 39 and QA TC-CLI-001 to 005: named options, with
    `--input` for compositions. The SRS-CLI-003 example (a positional composition file)
    is conceptual and is not followed. Option abbreviations (`--out`) are not accepted,
    so the interface is explicit and future options cannot make a prefix ambiguous.
    `--help` works for the program and each command.
  - [DECISION 3] Thin layer. Every command is `SolfegeVoiceSynthesizer` (and the
    composition parser for `validate`). Options mirror the API: `--voices-directory`
    (default: the API default), `--sample-rate`, `--bit-depth`, `--seed`, `--channels`,
    `--clipping`, `--velocity`. The CLI repeats none of the API's validation: a bad
    value reaches the API and comes back as a controlled error.
  - [DECISION 4] Exit codes: 0 success; 1 an SVSError (input, configuration or I/O
    problem, reported as one line `error: <message>` on stderr, no traceback); 2 a usage
    error (missing, unknown or malformed argument, no command; usage text on stderr);
    3 an unexpected internal error (`internal error: <Type>: <message>` on stderr, no
    traceback). `--help` prints to stdout and returns 0. Results go to stdout, problems
    to stderr, and a failed command writes nothing to stdout.
  - [DECISION 5] Output. `sing` prints one line with the output path, the note, its
    syllable and the voice (`Wrote do.wav (C4 = Do, alto, 1.50 s)`); `render` prints the
    path, duration and channel count; `validate` prints `Valid: <title> (N tracks, M
    events)`; `voices` prints one voice id per line, sorted, and nothing else.
  - [DECISION 6] `validate` parses the file strictly (the same checks as the parser),
    then checks that every track's voice exists and every note has a Fixed-Do syllable
    (so it catches an unknown voice or a sharp that render would reject), and does not
    synthesize anything. It does not check voice ranges or time limits; those are applied
    at render time (the API has no validation-only method, and adding one needs its own
    approval).
  - [DECISION 7] Files. The output is written only after a complete render; an existing
    file is replaced atomically and left unchanged when the command fails. The output
    must end in `.wav`. Nothing is created for a failed command.

Argument semantics: malformed numeric syntax (for example `--velocity loud`) is a usage
error (exit 2); a well-formed but out-of-range value (a sample rate of 0, a velocity of 1.5,
channels of 3, a negative seed) is reported by the API and is exit 1. The "no traceback"
guarantee covers ordinary exceptions only: KeyboardInterrupt and other process-level
interrupts are not caught. `validate` does not guarantee that a composition will render:
voice ranges and timeline limits can still fail at render time.

Tolerance: output files are read back with the standard-library wave module; exit codes
and messages are compared exactly or by the substrings named in each test.
"""

import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import pytest

import svs.api
from svs.cli import main

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
SHIPPED = ROOT / "config" / "voices"
FIXTURE = ROOT / "tests" / "fixtures" / "ascending_solfege.json"
RATE = "8000"


def write_voice(directory, voice_id, **overrides):
    profile = json.loads((SHIPPED / "alto.json").read_text(encoding="utf-8"))
    profile.update(voice_id=voice_id, display_name=voice_id.title(), **overrides)
    (directory / f"{voice_id}.json").write_text(json.dumps(profile), encoding="utf-8")


@pytest.fixture
def voices(tmp_path_factory):
    directory = tmp_path_factory.mktemp("voices")
    write_voice(directory, "plain", breathiness=0.0, reverb_amount=0.0)
    write_voice(directory, "breathy", breathiness=0.4, reverb_amount=0.0)
    write_voice(directory, "alto", reverb_amount=0.0)
    return directory


@pytest.fixture
def out(tmp_path):
    return tmp_path / "out"


def run(capsys, *argv):
    code = main(list(argv))
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def read_wav(path):
    with wave.open(str(path), "rb") as reader:
        return (
            reader.getnchannels(),
            reader.getframerate(),
            reader.getnframes(),
            reader.getsampwidth(),
        )


def write_composition(path, mutate=None):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    if mutate is not None:
        mutate(data)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


# --- TC-CLI-001: sing --------------------------------------------------------------------


def test_cli_001_the_documented_command_writes_a_wav_file(capsys, tmp_path):
    target = tmp_path / "do.wav"

    code, stdout, stderr = run(
        capsys, "sing", "--note", "C4", "--duration", "1.5", "--voice", "alto",
        "--output", str(target),
    )  # fmt: skip

    assert (code, stderr) == (0, "")
    channels, rate, frames, width = read_wav(target)
    assert (channels, rate, width) == (1, 44100, 2)
    assert frames >= round(1.5 * 44100)
    assert str(target) in stdout
    assert "Do" in stdout and "alto" in stdout and "C4" in stdout


def test_cli_001_the_output_equals_the_api_output(capsys, voices, out):
    out.mkdir()
    target = out / "api.wav"

    code, _, _ = run(
        capsys, "sing", "--note", "E4", "--duration", "0.5", "--voice", "breathy",
        "--output", str(target), "--voices-directory", str(voices), "--sample-rate", RATE,
        "--seed", "5", "--velocity", "0.6",
    )  # fmt: skip

    reference = svs.SolfegeVoiceSynthesizer(voices, int(RATE))
    reference.export_wav(
        reference.synthesize_note("E4", 0.5, "breathy", 0.6, 5), out / "reference.wav"
    )
    assert code == 0
    assert target.read_bytes() == (out / "reference.wav").read_bytes()


def test_cli_001_options_change_the_file(capsys, voices, out):
    out.mkdir()
    base = ["sing", "--note", "C4", "--duration", "0.3", "--voice", "plain",
            "--voices-directory", str(voices), "--sample-rate", RATE]  # fmt: skip

    run(capsys, *base, "--output", str(out / "a.wav"))
    run(capsys, *base, "--output", str(out / "b.wav"), "--bit-depth", "24")
    run(capsys, *base, "--output", str(out / "c.wav"), "--velocity", "0.2")

    assert read_wav(out / "a.wav")[3] == 2
    assert read_wav(out / "b.wav")[3] == 3
    assert (out / "a.wav").read_bytes() != (out / "c.wav").read_bytes()


def test_cli_001_every_solfege_syllable_is_reported(capsys, voices, out):
    out.mkdir()
    expected = {"C4": "Do", "D4": "Re", "E4": "Mi", "F4": "Fa", "G4": "Sol", "A4": "La", "B4": "Ti"}

    for note, syllable in expected.items():
        code, stdout, _ = run(
            capsys, "sing", "--note", note, "--duration", "0.2", "--voice", "plain",
            "--output", str(out / f"{note}.wav"), "--voices-directory", str(voices),
            "--sample-rate", RATE,
        )  # fmt: skip

        assert code == 0
        assert f"{note} = {syllable}" in stdout


def test_cli_001_an_existing_file_is_replaced(capsys, voices, out):
    out.mkdir()
    target = out / "do.wav"
    target.write_bytes(b"old")

    code, _, _ = run(
        capsys, "sing", "--note", "C4", "--duration", "0.2", "--voice", "plain",
        "--output", str(target), "--voices-directory", str(voices), "--sample-rate", RATE,
    )  # fmt: skip

    assert code == 0
    assert target.read_bytes()[:4] == b"RIFF"


@pytest.mark.parametrize(
    ("note", "duration", "voice", "velocity", "needle"),
    [
        ("H4", "0.5", "plain", "0.8", "H4"),
        ("C#4", "0.5", "plain", "0.8", "C#"),
        ("C4", "0", "plain", "0.8", "duration"),
        ("C4", "-1", "plain", "0.8", "duration"),
        ("C4", "nan", "plain", "0.8", "duration"),
        ("C4", "inf", "plain", "0.8", "duration"),
        ("C4", "601", "plain", "0.8", "600"),
        ("C4", "0.5", "ghost", "0.8", "ghost"),
        ("C6", "0.5", "plain", "0.8", "C6"),
        ("C4", "0.5", "plain", "1.5", "velocity"),
        ("C4", "0.5", "plain", "-0.1", "velocity"),
    ],
)
def test_cli_001_invalid_values_are_a_controlled_error(
    capsys, voices, out, note, duration, voice, velocity, needle
):
    out.mkdir()

    code, stdout, stderr = run(
        capsys, "sing", "--note", note, "--duration", duration, "--voice", voice,
        "--velocity", velocity, "--output", str(out / "x.wav"),
        "--voices-directory", str(voices), "--sample-rate", RATE,
    )  # fmt: skip

    assert code == 1
    assert stdout == ""
    assert stderr.startswith("error: ")
    assert needle in stderr
    assert "Traceback" not in stderr
    assert list(out.iterdir()) == []


@pytest.mark.parametrize("name", ["x.mp3", "x", "x.wav.txt"])
def test_cli_001_the_output_must_be_a_wav_file(capsys, voices, out, name):
    out.mkdir()

    code, _, stderr = run(
        capsys, "sing", "--note", "C4", "--duration", "0.2", "--voice", "plain",
        "--output", str(out / name), "--voices-directory", str(voices), "--sample-rate", RATE,
    )  # fmt: skip

    assert code == 1
    assert ".wav" in stderr
    assert list(out.iterdir()) == []


def test_cli_001_a_missing_output_directory_is_a_controlled_error(capsys, voices, out):
    code, _, stderr = run(
        capsys, "sing", "--note", "C4", "--duration", "0.2", "--voice", "plain",
        "--output", str(out / "nope" / "x.wav"), "--voices-directory", str(voices),
        "--sample-rate", RATE,
    )  # fmt: skip

    assert code == 1
    assert stderr.startswith("error: ")


@pytest.mark.parametrize(
    ("option", "value"),
    [("--sample-rate", "0"), ("--sample-rate", "192001"), ("--bit-depth", "12")],
)
def test_cli_001_invalid_audio_settings_are_a_controlled_error(capsys, voices, out, option, value):
    out.mkdir()

    code, _, stderr = run(
        capsys, "sing", "--note", "C4", "--duration", "0.2", "--voice", "plain",
        "--output", str(out / "x.wav"), "--voices-directory", str(voices), option, value,
    )  # fmt: skip

    assert code == 1
    assert stderr.startswith("error: ")
    assert list(out.iterdir()) == []


def test_cli_001_a_failed_command_leaves_an_existing_file_unchanged(capsys, voices, out):
    out.mkdir()
    target = out / "keep.wav"
    target.write_bytes(b"keep me")

    code, _, _ = run(
        capsys, "sing", "--note", "H4", "--duration", "0.2", "--voice", "plain",
        "--output", str(target), "--voices-directory", str(voices),
    )  # fmt: skip

    assert code == 1
    assert target.read_bytes() == b"keep me"


# --- TC-CLI-002: render ------------------------------------------------------------------


def test_cli_002_the_baseline_composition_is_rendered(capsys, tmp_path):
    target = tmp_path / "composition.wav"

    code, stdout, stderr = run(
        capsys, "render", "--input", str(FIXTURE), "--output", str(target),
        "--sample-rate", RATE,
    )  # fmt: skip

    assert (code, stderr) == (0, "")
    channels, rate, frames, width = read_wav(target)
    assert (channels, rate, width) == (1, int(RATE), 2)
    assert frames >= 8 * int(RATE)
    assert str(target) in stdout and "channel" in stdout


def test_cli_002_the_output_equals_the_api_output(capsys, out):
    out.mkdir()

    run(capsys, "render", "--input", str(FIXTURE), "--output", str(out / "cli.wav"),
        "--sample-rate", RATE, "--seed", "3", "--channels", "2")  # fmt: skip

    reference = svs.SolfegeVoiceSynthesizer(sample_rate=int(RATE))
    reference.export_wav(reference.render_file(FIXTURE, 2, "normalize", 3), out / "api.wav")
    assert (out / "cli.wav").read_bytes() == (out / "api.wav").read_bytes()


def test_cli_002_stereo_and_24_bit_are_supported(capsys, out):
    out.mkdir()

    code, _, _ = run(
        capsys, "render", "--input", str(FIXTURE), "--output", str(out / "s.wav"),
        "--sample-rate", RATE, "--channels", "2", "--bit-depth", "24",
    )  # fmt: skip

    assert code == 0
    assert read_wav(out / "s.wav")[0] == 2
    assert read_wav(out / "s.wav")[3] == 3


def test_cli_002_the_seed_and_clipping_options_are_applied(capsys, voices, out):
    out.mkdir()
    base = ["render", "--input", str(FIXTURE), "--sample-rate", RATE,
            "--voices-directory", str(voices)]  # fmt: skip

    run(capsys, *base, "--output", str(out / "a.wav"), "--seed", "1")
    run(capsys, *base, "--output", str(out / "b.wav"), "--seed", "2")
    code, _, _ = run(capsys, *base, "--output", str(out / "c.wav"), "--clipping", "hard_clip")

    assert code == 0
    assert (out / "a.wav").read_bytes() != (out / "b.wav").read_bytes()


def test_cli_002_the_clipping_option_is_applied_to_a_loud_composition(
    capsys, tmp_path, voices, out
):
    out.mkdir()
    loud = write_composition(
        tmp_path / "loud.json",
        lambda d: d.update(
            tracks=[
                {
                    "track_id": f"t{i}",
                    "voice": "alto",
                    "events": [{"note": "C4", "start": 0, "duration": 0.5, "velocity": 1.0}],
                }
                for i in range(12)
            ]
        ),
    )
    base = [
        "render",
        "--input",
        str(loud),
        "--sample-rate",
        RATE,
        "--voices-directory",
        str(voices),
    ]

    assert run(capsys, *base, "--output", str(out / "hard.wav"), "--clipping", "hard_clip")[0] == 0
    assert run(capsys, *base, "--output", str(out / "norm.wav"))[0] == 0

    reference = svs.SolfegeVoiceSynthesizer(voices, int(RATE))
    reference.export_wav(reference.render_file(loud, 1, "hard_clip", 0), out / "api_hard.wav")
    assert (out / "hard.wav").read_bytes() == (out / "api_hard.wav").read_bytes()
    assert (out / "hard.wav").read_bytes() != (out / "norm.wav").read_bytes()
    with wave.open(str(out / "hard.wav"), "rb") as reader:
        samples = np.frombuffer(reader.readframes(reader.getnframes()), dtype="<i2")
    assert int(np.abs(samples).max()) == 32767


def test_cli_002_rendering_is_deterministic(capsys, out):
    out.mkdir()

    for name in ("a.wav", "b.wav"):
        run(capsys, "render", "--input", str(FIXTURE), "--output", str(out / name),
            "--sample-rate", RATE)  # fmt: skip

    assert (out / "a.wav").read_bytes() == (out / "b.wav").read_bytes()


def test_cli_002_a_composition_in_beats_renders_like_seconds(capsys, tmp_path, out):
    out.mkdir()

    def to_beats(data):
        data["time_unit"] = "beats"
        for item in data["tracks"][0]["events"]:
            item["start"] *= 2
            item["duration"] *= 2

    beats = write_composition(tmp_path / "beats.json", to_beats)

    run(capsys, "render", "--input", str(beats), "--output", str(out / "beats.wav"),
        "--sample-rate", RATE)  # fmt: skip
    run(capsys, "render", "--input", str(FIXTURE), "--output", str(out / "seconds.wav"),
        "--sample-rate", RATE)  # fmt: skip

    assert (out / "beats.wav").read_bytes() == (out / "seconds.wav").read_bytes()


def test_cli_002_missing_malformed_and_invalid_input_are_controlled_errors(capsys, tmp_path, out):
    out.mkdir()
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    negative = write_composition(
        tmp_path / "negative.json", lambda d: d["tracks"][0]["events"][2].update(duration=-1)
    )
    ghost = write_composition(
        tmp_path / "ghost.json", lambda d: d["tracks"][0].update(voice="ghost")
    )
    cases = [
        (tmp_path / "missing.json", "not found"),
        (bad, "malformed JSON"),
        (negative, "tracks[0].events[2].duration"),
        (ghost, "ghost"),
    ]

    for source, needle in cases:
        code, stdout, stderr = run(
            capsys, "render", "--input", str(source), "--output", str(out / "x.wav"),
            "--sample-rate", RATE,
        )  # fmt: skip

        assert code == 1
        assert stdout == ""
        assert stderr.startswith("error: ")
        assert needle in stderr
        assert "Traceback" not in stderr
    assert list(out.iterdir()) == []


@pytest.mark.parametrize(
    ("option", "value"),
    [("--channels", "0"), ("--channels", "3"), ("--clipping", "soft"), ("--seed", "-1")],
)
def test_cli_002_invalid_render_options_are_a_controlled_error(capsys, out, option, value):
    out.mkdir()

    code, _, stderr = run(
        capsys, "render", "--input", str(FIXTURE), "--output", str(out / "x.wav"),
        "--sample-rate", RATE, option, value,
    )  # fmt: skip

    assert code == 1
    assert stderr.startswith("error: ")
    assert list(out.iterdir()) == []


def test_cli_002_a_failed_render_leaves_an_existing_file_unchanged(capsys, tmp_path):
    target = tmp_path / "keep.wav"
    target.write_bytes(b"keep me")

    code, _, _ = run(
        capsys, "render", "--input", str(tmp_path / "missing.json"), "--output", str(target)
    )

    assert code == 1
    assert target.read_bytes() == b"keep me"


def test_cli_002_a_master_the_wav_cannot_hold_is_rejected_without_a_file(capsys, tmp_path, out):
    out.mkdir()
    loud = write_composition(
        tmp_path / "loud.json",
        lambda d: d.update(
            tracks=[
                {
                    "track_id": f"t{i}",
                    "voice": "alto",
                    "events": [{"note": "C4", "start": 0, "duration": 0.5, "velocity": 1.0}],
                }
                for i in range(12)
            ]
        ),
    )

    code, _, stderr = run(
        capsys, "render", "--input", str(loud), "--output", str(out / "loud.wav"),
        "--sample-rate", RATE, "--clipping", "none",
    )  # fmt: skip

    assert code == 1
    assert stderr.startswith("error: ")
    assert list(out.iterdir()) == []


# --- TC-CLI-003: validate ----------------------------------------------------------------


def test_cli_003_a_valid_composition_is_reported_valid(capsys):
    code, stdout, stderr = run(capsys, "validate", "--input", str(FIXTURE))

    assert (code, stderr) == (0, "")
    assert stdout.strip() == "Valid: Ascending Solfège (1 tracks, 8 events)"


def test_cli_003_validation_does_not_synthesize(capsys, monkeypatch):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("audio was rendered")

    for name in ("synthesize_note", "render_composition", "render_file", "export_wav"):
        monkeypatch.setattr(svs.api.SolfegeVoiceSynthesizer, name, forbidden)

    code, stdout, _ = run(capsys, "validate", "--input", str(FIXTURE))

    assert code == 0
    assert stdout.startswith("Valid:")


def test_cli_003_validation_creates_no_files(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    run(capsys, "validate", "--input", str(FIXTURE))

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("mutate", "needle"),
    [
        (lambda d: d.pop("title"), "title"),
        (lambda d: d.update(tempo_bpm=0), "tempo_bpm"),
        (lambda d: d.update(extra=1), "extra"),
        (lambda d: d["tracks"][0]["events"][3].update(duration=0), "events[3].duration"),
        (lambda d: d["tracks"][0]["events"][4].update(velocity=2), "events[4].velocity"),
        (lambda d: d["tracks"][0]["events"][1].update(note="H4"), "events[1].note"),
        (lambda d: d["tracks"][0].update(voice="ghost"), "ghost"),
        (lambda d: d["tracks"][0]["events"][5].update(note="C#4"), "event 5"),
        (lambda d: d.update(mapping_mode="movable_do"), "mapping_mode"),
    ],
)
def test_cli_003_an_invalid_composition_gets_meaningful_information(
    capsys, tmp_path, mutate, needle
):
    source = write_composition(tmp_path / "bad.json", mutate)

    code, stdout, stderr = run(capsys, "validate", "--input", str(source))

    assert code == 1
    assert stdout == ""
    assert stderr.startswith("error: ")
    assert needle in stderr


def test_cli_003_malformed_and_missing_files_are_reported(capsys, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")

    assert run(capsys, "validate", "--input", str(bad))[0] == 1
    code, _, stderr = run(capsys, "validate", "--input", str(tmp_path / "missing.json"))
    assert code == 1
    assert "not found" in stderr


def test_cli_003_voices_are_looked_up_in_the_given_directory(capsys, voices):
    assert (
        run(capsys, "validate", "--input", str(FIXTURE), "--voices-directory", str(voices))[0] == 0
    )
    nobody = SHIPPED.parent  # config/, which holds no voice profiles directly

    code, _, stderr = run(
        capsys, "validate", "--input", str(FIXTURE), "--voices-directory", str(nobody)
    )

    assert code == 1
    assert "alto" in stderr


def test_cli_003_voice_ranges_are_left_to_the_renderer(capsys, tmp_path):
    source = write_composition(
        tmp_path / "high.json", lambda d: d["tracks"][0]["events"][0].update(note="C7")
    )

    assert run(capsys, "validate", "--input", str(source))[0] == 0


# --- TC-CLI-004: voices ------------------------------------------------------------------


def test_cli_004_the_shipped_voices_are_listed_one_per_line(capsys):
    code, stdout, stderr = run(capsys, "voices")

    assert (code, stderr) == (0, "")
    assert stdout == "alto\nbass\nsoprano\ntenor\n"


def test_cli_004_voices_come_from_the_given_directory(capsys, voices):
    code, stdout, _ = run(capsys, "voices", "--voices-directory", str(voices))

    assert code == 0
    assert stdout == "alto\nbreathy\nplain\n"


def test_cli_004_an_empty_directory_lists_nothing(capsys, tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()

    code, stdout, stderr = run(capsys, "voices", "--voices-directory", str(empty))

    assert (code, stdout, stderr) == (0, "", "")


def test_cli_004_a_missing_directory_is_a_controlled_error(capsys, tmp_path):
    code, stdout, stderr = run(capsys, "voices", "--voices-directory", str(tmp_path / "nope"))

    assert code == 1
    assert stdout == ""
    assert stderr.startswith("error: ")


def test_cli_004_an_invalid_profile_is_a_controlled_error(capsys, tmp_path):
    (tmp_path / "bad.json").write_text("{nope", encoding="utf-8")

    code, _, stderr = run(capsys, "voices", "--voices-directory", str(tmp_path))

    assert code == 1
    assert "bad.json" in stderr


def test_cli_004_listing_needs_no_composition(capsys):
    assert run(capsys, "voices")[0] == 0


# --- TC-CLI-005: usage errors ------------------------------------------------------------

SING = ["sing", "--note", "C4", "--duration", "1", "--voice", "alto", "--output", "x.wav"]
RENDER = ["render", "--input", "c.json", "--output", "x.wav"]


@pytest.mark.parametrize("missing", ["--note", "--duration", "--voice", "--output"])
def test_cli_005_sing_reports_each_missing_argument(capsys, missing):
    argv = list(SING)
    index = argv.index(missing)
    del argv[index : index + 2]

    code, stdout, stderr = run(capsys, *argv)

    assert code == 2
    assert stdout == ""
    assert missing in stderr
    assert "usage:" in stderr


@pytest.mark.parametrize("missing", ["--input", "--output"])
def test_cli_005_render_reports_each_missing_argument(capsys, missing):
    argv = list(RENDER)
    index = argv.index(missing)
    del argv[index : index + 2]

    code, _, stderr = run(capsys, *argv)

    assert code == 2
    assert missing in stderr
    assert "usage:" in stderr


def test_cli_005_validate_requires_an_input(capsys):
    code, _, stderr = run(capsys, "validate")

    assert code == 2
    assert "--input" in stderr


def test_cli_005_no_command_is_a_usage_error(capsys):
    code, stdout, stderr = run(capsys)

    assert code == 2
    assert stdout == ""
    assert "usage:" in stderr


@pytest.mark.parametrize(
    "argv",
    [
        ["dance"],
        [
            "sing",
            "--note",
            "C4",
            "--duration",
            "1",
            "--voice",
            "alto",
            "--output",
            "x.wav",
            "--loud",
        ],
        ["voices", "--input", "x.json"],
        ["voices", "extra"],
        ["render", "--input", "c.json", "--output", "x.wav", "positional.json"],
        ["--note", "C4"],
    ],
)
def test_cli_005_unknown_commands_options_and_arguments_are_rejected(capsys, argv):
    code, stdout, stderr = run(capsys, *argv)

    assert code == 2
    assert stdout == ""
    assert "usage:" in stderr


@pytest.mark.parametrize(
    "argv",
    [
        [*SING[:4], "abc", *SING[5:]],
        [*SING, "--velocity", "loud"],
        [*SING, "--seed", "1.5"],
        [*SING, "--sample-rate", "high"],
        [*SING, "--bit-depth", "sixteen"],
        [*RENDER, "--channels", "two"],
    ],
)
def test_cli_005_malformed_numbers_are_usage_errors(capsys, argv):
    code, _, stderr = run(capsys, *argv)

    assert code == 2
    assert "invalid" in stderr


def test_cli_005_option_abbreviations_are_not_accepted(capsys):
    code, _, stderr = run(
        capsys, "sing", "--not", "C4", "--duration", "1", "--voice", "alto", "--output", "x.wav"
    )

    assert code == 2
    assert "usage:" in stderr


def test_cli_005_usage_errors_create_no_files(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    run(capsys, "sing", "--note", "C4")
    run(capsys, "render")

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    "argv", [["--help"], ["sing", "--help"], ["render", "-h"], ["voices", "-h"]]
)
def test_cli_005_help_goes_to_stdout_and_succeeds(capsys, argv):
    code, stdout, stderr = run(capsys, *argv)

    assert (code, stderr) == (0, "")
    assert "usage:" in stdout


def test_cli_005_program_help_lists_the_four_commands(capsys):
    _, stdout, _ = run(capsys, "--help")

    for command in ("sing", "render", "validate", "voices"):
        assert command in stdout


def test_cli_005_main_never_raises_system_exit(capsys):
    for argv in ([], ["--help"], ["bogus"], ["sing"]):
        assert isinstance(main(argv), int)
        capsys.readouterr()


# --- TC-CLI-006: exit codes and streams --------------------------------------------------


def test_cli_006_an_unexpected_error_is_an_internal_error_without_a_traceback(capsys, monkeypatch):
    def broken(*_args, **_kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(svs.api.SolfegeVoiceSynthesizer, "list_voices", broken)

    code, stdout, stderr = run(capsys, "voices")

    assert code == 3
    assert stdout == ""
    assert stderr == "internal error: RuntimeError: boom\n"


def test_cli_006_errors_are_one_line_on_stderr(capsys, tmp_path):
    code, stdout, stderr = run(capsys, "validate", "--input", str(tmp_path / "missing.json"))

    assert code == 1
    assert stdout == ""
    assert stderr.count("\n") == 1
    assert stderr.startswith("error: ")


def test_cli_006_success_writes_nothing_to_stderr(capsys, voices):
    code, _, stderr = run(capsys, "voices", "--voices-directory", str(voices))

    assert (code, stderr) == (0, "")


def test_cli_006_each_command_can_be_run_repeatedly(capsys, voices):
    first = run(capsys, "voices", "--voices-directory", str(voices))
    second = run(capsys, "voices", "--voices-directory", str(voices))

    assert first == second


def test_cli_006_argv_defaults_to_the_process_arguments(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["svs", "voices"])

    code = main()
    captured = capsys.readouterr()

    assert code == 0
    assert captured.out == "alto\nbass\nsoprano\ntenor\n"


def test_cli_006_a_write_failure_leaves_the_existing_file_and_no_temporary_file(
    capsys, voices, out, monkeypatch
):
    import wave

    out.mkdir()
    target = out / "keep.wav"
    target.write_bytes(b"keep me")

    def fail(*_args, **_kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(wave.Wave_write, "writeframes", fail)

    code, stdout, stderr = run(
        capsys, "sing", "--note", "C4", "--duration", "0.2", "--voice", "plain",
        "--output", str(target), "--voices-directory", str(voices), "--sample-rate", RATE,
    )  # fmt: skip

    assert code == 1
    assert stdout == ""
    assert stderr.startswith("error: ")
    assert target.read_bytes() == b"keep me"
    assert [entry.name for entry in out.iterdir()] == ["keep.wav"]


def test_cli_006_a_write_failure_creates_no_file_for_a_new_target(capsys, voices, out, monkeypatch):
    import wave

    out.mkdir()

    def fail(*_args, **_kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(wave.Wave_write, "writeframes", fail)

    code, _, _ = run(
        capsys, "render", "--input", str(FIXTURE), "--output", str(out / "new.wav"),
        "--voices-directory", str(voices), "--sample-rate", RATE,
    )  # fmt: skip

    assert code == 1
    assert list(out.iterdir()) == []


def test_cli_006_a_keyboard_interrupt_is_not_swallowed(capsys, monkeypatch):
    def interrupted(*_args, **_kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(svs.api.SolfegeVoiceSynthesizer, "list_voices", interrupted)

    with pytest.raises(KeyboardInterrupt):
        main(["voices"])
    capsys.readouterr()


@pytest.mark.parametrize(
    ("option", "value"),
    [("--velocity", "1.5"), ("--sample-rate", "0"), ("--seed", "-1"), ("--bit-depth", "7")],
)
def test_cli_006_well_formed_but_out_of_range_values_are_exit_1_not_usage_errors(
    capsys, voices, out, option, value
):
    out.mkdir()

    code, _, stderr = run(
        capsys, "sing", "--note", "C4", "--duration", "0.2", "--voice", "plain",
        "--output", str(out / "x.wav"), "--voices-directory", str(voices), option, value,
    )  # fmt: skip

    assert code == 1
    assert "usage:" not in stderr


# --- TC-CLI-007: running as a module -----------------------------------------------------


def module(*argv, cwd):
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(SRC), env.get("PYTHONPATH", "")])
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "svs", *argv],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=cwd,
        env=env,
        timeout=120,
        check=False,
    )


def test_cli_007_the_module_lists_voices(tmp_path):
    result = module("voices", cwd=tmp_path)

    assert result.returncode == 0
    assert result.stdout.splitlines() == ["alto", "bass", "soprano", "tenor"]
    assert result.stderr == ""


def test_cli_007_the_module_renders_a_note_to_a_file(tmp_path):
    result = module(
        "sing", "--note", "C4", "--duration", "0.3", "--voice", "alto",
        "--output", "do.wav", "--sample-rate", RATE, cwd=tmp_path,
    )  # fmt: skip

    assert result.returncode == 0, result.stderr
    assert read_wav(tmp_path / "do.wav")[1] == int(RATE)
    assert "Do" in result.stdout


def test_cli_007_the_module_validates_the_baseline(tmp_path):
    result = module("validate", "--input", str(FIXTURE), cwd=tmp_path)

    assert result.returncode == 0
    assert result.stdout.strip() == "Valid: Ascending Solfège (1 tracks, 8 events)"


def test_cli_007_exit_codes_reach_the_process(tmp_path):
    usage = module("sing", cwd=tmp_path)
    error = module("validate", "--input", "missing.json", cwd=tmp_path)
    helped = module("--help", cwd=tmp_path)

    assert usage.returncode == 2 and "usage:" in usage.stderr
    assert error.returncode == 1 and error.stderr.startswith("error: ")
    assert helped.returncode == 0 and "usage:" in helped.stdout
    assert "Traceback" not in usage.stderr + error.stderr
