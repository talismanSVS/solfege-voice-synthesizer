"""Command-line interface (TDD section 35, TSD section 39, SRS-CLI-001 to 004).

A thin layer over the public API: ``sing``, ``render``, ``validate`` and ``voices``. Run as
``python -m svs`` or through the installed ``svs`` console script; both call ``main``.

Exit codes: 0 success; 1 an ``SVSError`` (``error: <message>`` on stderr); 2 a usage error;
3 an unexpected internal error (``internal error: <Type>: <message>`` on stderr). Results go
to stdout, problems to stderr. Malformed numeric syntax is a usage error (2); a well-formed
but out-of-range value is reported by the API as an ``SVSError`` (1). ``KeyboardInterrupt``
and other process-level interrupts are not caught.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from typing import Any

from svs import __version__
from svs.api import SolfegeVoiceSynthesizer
from svs.composition.parser import CompositionParser
from svs.domain.errors import SVSError

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_INTERNAL = 3

_DEFAULT_SAMPLE_RATE = 44100


def _add_voices_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--voices-directory", default=None, help="directory of voice profiles (default: built-in)"
    )


def _add_output_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--sample-rate", type=int, default=_DEFAULT_SAMPLE_RATE)
    parser.add_argument("--bit-depth", type=int, default=16)
    parser.add_argument("--seed", type=int, default=0)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="svs", allow_abbrev=False, description="Solfège Voice Synthesizer"
    )
    parser.add_argument("--version", action="version", version=f"svs {__version__}")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    sing = commands.add_parser("sing", allow_abbrev=False, help="synthesize one note to a WAV file")
    sing.add_argument("--note", required=True)
    sing.add_argument("--duration", required=True, type=float, help="seconds")
    sing.add_argument("--voice", required=True)
    sing.add_argument("--output", required=True, help="output .wav file")
    sing.add_argument("--velocity", type=float, default=0.8)
    _add_output_options(sing)
    _add_voices_option(sing)

    render = commands.add_parser("render", allow_abbrev=False, help="render a JSON composition")
    render.add_argument("--input", required=True, help="composition JSON file")
    render.add_argument("--output", required=True, help="output .wav file")
    render.add_argument("--channels", type=int, default=1)
    render.add_argument("--clipping", default="normalize")
    _add_output_options(render)
    _add_voices_option(render)

    validate = commands.add_parser(
        "validate", allow_abbrev=False, help="check a composition without rendering it"
    )
    validate.add_argument("--input", required=True, help="composition JSON file")
    _add_voices_option(validate)

    voices = commands.add_parser("voices", allow_abbrev=False, help="list available voices")
    _add_voices_option(voices)
    return parser


def _validate(synth: SolfegeVoiceSynthesizer, path: str) -> None:
    composition = CompositionParser().parse_file(path)
    events = 0
    for track in composition.tracks:
        synth.get_voice(track.voice_id)
        for index, event in enumerate(track.events):
            try:
                synth.map_solfege(event.note.note_name)
            except SVSError as error:
                raise type(error)(f"track {track.track_id!r}, event {index}: {error}") from error
            events += 1
    print(f"Valid: {composition.title} ({len(composition.tracks)} tracks, {events} events)")


def _run(args: Any) -> None:
    synth = SolfegeVoiceSynthesizer(
        args.voices_directory, getattr(args, "sample_rate", _DEFAULT_SAMPLE_RATE)
    )
    if args.command == "voices":
        for voice_id in synth.list_voices():
            print(voice_id)
    elif args.command == "validate":
        _validate(synth, args.input)
    elif args.command == "sing":
        syllable = synth.map_solfege(args.note).syllable
        audio = synth.synthesize_note(
            args.note, args.duration, args.voice, args.velocity, args.seed
        )
        synth.export_wav(audio, args.output, args.bit_depth)
        print(
            f"Wrote {args.output} ({args.note} = {syllable}, {args.voice}, "
            f"{audio.duration_seconds:.2f} s)"
        )
    else:
        audio = synth.render_file(args.input, args.channels, args.clipping, args.seed)
        synth.export_wav(audio, args.output, args.bit_depth)
        print(f"Wrote {args.output} ({audio.duration_seconds:.2f} s, {audio.channels} channel(s))")


def main(argv: Sequence[str] | None = None) -> int:
    """Run a command and return its exit code; never raises SystemExit."""
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as stop:
        code = stop.code
        return code if isinstance(code, int) else (EXIT_OK if code is None else EXIT_USAGE)
    try:
        _run(args)
    except SVSError as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_ERROR
    except Exception as error:  # noqa: BLE001 - last resort: report without a traceback
        print(f"internal error: {type(error).__name__}: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    return EXIT_OK
