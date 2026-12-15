# Solfège Voice Synthesizer (SVS)

A Python platform that turns musical input (MIDI notes or structured events) into sung **Solfège** syllables (Do, Re, Mi, Fa, Sol, La, Ti) using formant-based vocal synthesis.

> **Project status: early implementation.** The specification set and team governance are in place, and development has begun test-first. Implemented so far: `NoteParser` and `FrequencyResolver` (note names or MIDI numbers to normalized notes and frequencies, with a configurable A4 reference pitch) and `SolfegeMapper` with `FixedDoMapper` (natural notes to Do, Re, Mi, Fa, Sol, La, Ti in any octave; accidentals are rejected with `SolfegeMappingError` until a chromatic convention is approved), `PhoneticResolver` (each syllable to onset, vowel, and ending with timed segments per the Canonical Definitions formula), `VoiceRegistry` (validated voice profiles loaded from `config/voices/*.json`), `VoiceRangeValidator` (strict, octave-shift, or pitch-clamp range policies), and `AudioBuffer` (an immutable NumPy float64 mono or stereo sample container with frame-based duration, peak, and RMS; zero-frame buffers and NaN or infinite samples are rejected with `AudioError`, and samples beyond ±1.0 are allowed as mixing headroom), and `SineOscillator` (renders a stateless, deterministic sine tone as a mono `AudioBuffer` with configurable frequency, duration of up to 600 seconds, amplitude from 0 to 1, and starting phase; frequencies at or above Nyquist are rejected), and `HarmonicGenerator` (a fundamental plus weighted partials from a voice's harmonic profile, normalized by the whole profile so output never exceeds ±1; partials at or above Nyquist are omitted rather than aliased, and a profile needs at least one weight above 0, which `VoiceRegistry` now enforces too), and `AdditiveVocalSynthesisEngine` (an interim Phase 3 engine that turns a `SingingEvent` and a voice profile into a mono `AudioBuffer`: the voice's harmonic profile at the note's pitch and duration, scaled by normalized velocity; it uses the `MusicalEvent` and `SingingEvent` models, raises `SynthesisError` for mismatched inputs, and leaves range checking to the caller). On its own the engine applies no formants, ADSR or breathiness, so its output is a harmonic tone, frequency-modulated by the voice's vibrato (below); the offline renderer described below adds formants, the envelope and breathiness, and SRS-SYN-003 and 004 stay partial until the listening evaluations. The `FormantProcessor` is implemented and applied per event by the offline renderer: it shapes a source signal toward a vowel (a, e, i or o) using a cascade of three resonators at the voice profile's F1, F2 and F3, with unity peak gain; formants at or above Nyquist are omitted. The `EnvelopeGenerator` is also implemented and applied per event by the offline renderer: it produces a read-only linear ADSR gain curve whose release is part of the total duration, scaling overlong segments proportionally. The `VibratoProcessor` is implemented too and the engine renders its output: `HarmonicGenerator.generate_from_curve` accumulates the curve into a phase (`phase[i] = 2*pi*sum(curve[:i]) / sample_rate`), so a voice's `vibrato` settings now move the pitch (no delay, no fade-in; a vibrato peak at Nyquist raises `AudioError`), and a voice without vibrato sounds as before. The processor returns a read-only instantaneous-frequency curve, `base * (1 + depth * sin(2*pi*rate*(t - delay)))` after an optional delay and exactly `base` before it, constant when disabled. `depth` must be from 0 up to (not including) 1, `rate_hz` must be above 0 and below half the sample rate, and the curve's peak must stay below Nyquist; invalid vibrato parameters raise `ConfigurationError`, and `VoiceRegistry` enforces the depth bound on voice profiles. The `BreathinessProcessor` is implemented as well and applied per event by the offline renderer: it cross-fades a vocal signal with seeded aspiration noise (`(1 - amount) * samples + amount * noise`), where the noise is limited to roughly 1 to 8 kHz and scaled to the input's own peak, so the output never exceeds the input peak. It is deterministic for a given seed (default 0); an `amount` outside 0 to 1 or an invalid seed raises `ConfigurationError`, and an `amount` of 0 returns the input unchanged. The tests measure the signal only; whether it sounds natural needs a separate listening evaluation, so SRS-EXP-005 is only partly covered. `ReverbEffect` and `EffectChain` (`svs.dsp.effects`, `svs.dsp.reverb`) are implemented too, and the offline renderer applies `ReverbEffect` per track: `ReverbEffect(amount, decay_seconds=1.5, seed=0)` convolves a signal (by FFT) with a seeded, exponentially decaying noise response and cross-fades the result with the dry signal, so the output never exceeds the input peak and an `amount` of 0 returns the input unchanged. The output has the same length as the input, so the tail is cut unless the caller pads the input with silence. `amount` must be 0 to 1 and `decay_seconds` 0.1 to 10, otherwise `ConfigurationError`. `EffectChain` applies a list of effects in order and can nest. The tests measure the signal only (decay time, peak, determinism, order), so the sound still needs a listening evaluation and SRS-EXP-003 is only partly covered. The `AudioMixer` (`svs.audio.mixer`) is implemented too and is the offline renderer's master stage: it places `MixerTrack` entries (a buffer with a start time, a gain of 0 to 16 and a pan of -1 to 1) on one timeline, with each start rounded to a whole frame, and sums them into a mono or stereo master (mono tracks use a constant-power pan, stereo tracks a balance, and pan is ignored in a mono mix). Clipping is handled by `normalize` (the default; scales the whole mix only when its peak exceeds 1.0), `hard_clip` or `none`, and `mix_detailed` also reports the pre-protection peak, whether clipping occurred, the gain applied and the number of clipped samples. An empty track list, tracks with different sample rates, or an output over 2^25 frames raises `AudioError`. Its signal-level behavior (sample rate, channels, gain and clipping protection) is covered by file and signal tests; the choir requirements (simultaneous voices, stereo placement) stay partial until a listening check of the stereo placement exists. The `WavOutputAdapter` (`svs.audio.wav`) is implemented as well and is used by `render_to_wav`, the API's `export_wav()` and the CLI: `WavOutputAdapter(bit_depth=16).write(buffer, path)` saves a mono or stereo `AudioBuffer` as a plain PCM WAV file (16-bit by default, 24-bit configurable; stereo interleaved left then right) that standard readers can open. Samples are rounded without dither, so the same buffer always gives the same bytes. The path must end in `.wav` with an existing parent directory, and an existing file is replaced through a temporary file so a failed export leaves it unchanged. A buffer with any sample above full scale (magnitude over 1.0) is rejected with `AudioError` rather than clipped, so apply the mixer's `normalize` or `hard_clip` first. All audio components share two limits: a sample rate of 1 to 192,000 Hz and at most 2^25 (33,554,432) frames per event or buffer. The `OfflineRenderer` (`svs.composition.renderer`, with the frozen `Track` and `Composition` models in `svs.composition.models`) now ties these components together for an in-memory composition whose events are already in seconds: `OfflineRenderer(voices, sample_rate=44100, reverb_decay_seconds=1.5).render(composition, channels=1, clipping="normalize", seed=0)` returns an `AudioBuffer`, and `render_to_wav(composition, path, bit_depth=16, ...)` renders fully and then writes the file (nothing is written if rendering fails). Each event goes through the solfège syllable, the voice's range policy, phonetics, the additive engine, formants, the voice's ADSR envelope and breathiness; each track is summed and, if its voice has reverb, extended by the decay time so the tail is kept (so a reverb voice's output is longer than its last note); the master is mixed with the voice pan, channel count and clipping mode. Rendering is deterministic: noise seeds derive from `seed`, the track id and the event index, so reordering tracks does not change the audio. Errors keep their type and name the track and event. The render options are checked first: an invalid `channels` (not 1 or 2) or `clipping` (not `normalize`, `hard_clip` or `none`) raises `ConfigurationError` before anything else, and then an empty composition, an unknown voice or a timeline beyond 2^25 frames is rejected before any synthesis (so a bad option is reported ahead of those errors, and the option errors carry no track or event name). The `CompositionParser` (`svs.composition.parser`) and `CompositionScheduler` (`svs.composition.scheduler`) feed it: `CompositionParser().parse_file(path)` (or `parse(text)` / `parse_data(mapping)`) turns a JSON composition (`title`, `tempo_bpm`, and `tracks` of `track_id`, `voice` and `events` with `note`, `start`, `duration` and `velocity`, all required) into a `Composition`, with `start` and `duration` in seconds by default or in beats with `"time_unit": "beats"`. The parser is strict: unknown or duplicate keys, `NaN` or `Infinity`, booleans or strings where a number belongs, files over 10 MiB, more than 64 tracks or 100,000 events, and invalid UTF-8 are rejected with a `ValidationError` whose message gives the field path (`InvalidNoteError` and `InvalidDurationError` for notes and durations), nothing in the file is evaluated, and no partial composition is returned. `mapping_mode` is optional and only `fixed_do` is accepted. The parser keeps file order and does not check voices, ranges or solfège syllables; `CompositionScheduler().schedule(composition)` puts each track's events in stable start-time order without dropping or changing any, and `beats_to_seconds(beats, tempo_bpm)` is `beats * 60 / tempo_bpm`. Because noise seeds follow the event index, sorting an out-of-order file changes which event gets which breath noise (still deterministic). A baseline file is in `tests/fixtures/ascending_solfege.json`. The public API ties these together: `from svs import SolfegeVoiceSynthesizer` and `synth = SolfegeVoiceSynthesizer(voices_directory=None, sample_rate=44100, reverb_decay_seconds=1.5)`, with `list_voices()` (sorted ids), `get_voice(voice_id)`, `validate_note(note)`, `map_solfege(note)`, `synthesize_note(note, duration, voice, velocity=0.8, seed=0)` (one note, mono, through the full renderer chain, so a voice with reverb returns a buffer longer than the note), `render_composition(composition, channels=1, clipping="normalize", seed=0)` (schedules, then renders), `render_file(path, channels=1, clipping="normalize", seed=0)` (checks `channels` and `clipping`, then parses a JSON composition, so a bad option is reported even for a missing or malformed file) and `export_wav(audio, path, bit_depth=16)`. For example, `synth.export_wav(synth.synthesize_note("C4", 1.5, "alto"), "do.wav")`. The SRS names `load_voice` and `render_sequence` are `get_voice` and `render_composition`. The package also exports `AudioBuffer`, `Composition`, `Track`, `MusicalEvent`, `MusicalNote`, `VoiceProfile` and the exception classes (`SVSError` and its subclasses); DSP classes are internal. Every invalid argument raises an `SVSError` subclass rather than a native exception, and nothing is written on failure. The default voices are the packaged profiles of an installed wheel, or the repository's `config/voices` in a source checkout; pass `voices_directory` to use others. Voices are read once when the object is created. The command-line interface runs as `python -m svs` or, once the package is installed, as the `svs` command (`svs ...` in the documents is shorthand for either): `python -m svs sing --note C4 --duration 1.5 --voice alto --output do.wav` writes one note; `python -m svs render --input composition.json --output composition.wav` renders a composition (`--channels 1|2`, `--clipping normalize|hard_clip|none`); `python -m svs validate --input composition.json` parses the file and checks that every track's voice exists and every note has a Fixed-Do syllable, without synthesizing anything (a valid file can still fail to render, because voice ranges and timeline limits are applied at render time; `render` checks `--channels` and `--clipping` before reading the input file, so a bad value exits 1 at once, with no work done and no output file, even if the input is missing); and `python -m svs voices` lists the voice ids, one per line. All commands accept `--voices-directory`, and `sing` and `render` accept `--sample-rate`, `--bit-depth` and `--seed` (`sing` also `--velocity`). Option abbreviations and a positional composition path are not accepted. Results go to stdout; problems go to stderr as a single `error: ...` line with no traceback. Exit codes are 0 for success, 1 for an SVS error, 2 for a usage error such as a missing or malformed argument, and 3 for an unexpected internal error. An output file is written only after a complete render, replaces an existing file atomically, and is left unchanged if the command fails. SRS-CLI-001 is covered by the module CLI and by the installed `svs` console script, tested from a wheel installed into a bare directory. SRS-CORE-001 and SRS-CORE-003 stay partial for the outstanding work: the listening evaluations are pending (vibrato is now rendered). The tests measure the signal only, so listening evaluations of the formants, vibrato, breathiness, reverb and stereo placement are still pending. Measures-and-ticks timing is not supported. Packaging is in place (`pyproject.toml`, setuptools, version 0.1.0) but nothing is published, there is no sdist or release process, and the installed command is tested only locally on Windows. The rest of this document describes the planned product unless stated otherwise.

## Planned capabilities (MVP)

Per [PRD §30](docs/PRD.md), the MVP is a complete end-to-end synthesis path:

```
MIDI note / event → frequency → Fixed-Do mapping → Solfège syllable
  → phonetic components → vocal DSP → ADSR envelope → audio (WAV)
```

Required MVP features:

- MIDI note-to-frequency conversion and Fixed-Do mapping (seven natural syllables)
- Harmonic source generation with basic vowel and consonant processing
- ADSR envelope and vibrato
- At least four voice profiles (JSON-configurable)
- Solo mode and four-voice choir mode
- WAV export (initial rendering mode is offline; real-time scope is defined in the PRD/SRS)
- JSON composition support
- Python API and CLI
- Automated unit tests

## Technology

- Python 3.10 or later ([TSD](docs/TSD.md))
- NumPy-class numerical library for DSP
- pytest-compatible test framework
- Windows is the primary stated platform; MIDI device support depends on the chosen Python MIDI backend

## Planned architecture

Modular, layered, pipeline-based design ([SAD](docs/SAD.md)). Target layout:

```
src/svs/   api, application, domain, solfege, phonetics, synthesis, dsp,
           voices, composition, midi, audio, configuration, infrastructure, cli
config/    voices, mappings, defaults
examples/  compositions, api
tests/     unit, integration, regression, e2e
output/    rendered audio
```

Today only `docs/`, `src/svs/domain/`, `src/svs/solfege/`, `src/svs/phonetics/`, `src/svs/voices/`, `src/svs/audio/`, `src/svs/synthesis/`, `src/svs/dsp/`, `config/voices/` and `tests/unit/` contain content.

## Development setup and testing

Requires Python 3.10 or later. Run all commands from the repository root.

```
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
python -m pip install -r requirements-dev.txt
```

`pyproject.toml` defines the package (`solfege-voice-synthesizer`, import name `svs`, setuptools, NumPy as the only runtime dependency) and the Ruff and Pyright configuration. [tests/conftest.py](tests/conftest.py) puts `src/` on the import path, so no install step is needed to run the tests.

### Installing the package

```
python -m pip install .          # from the repository root
svs --version                    # svs 0.1.0 (also: python -m svs --version)
svs voices                       # alto, bass, soprano, tenor
svs sing --note C4 --duration 1.5 --voice alto --output do.wav
```

The install provides the `svs` command, the `svs` Python package (typed, with a `py.typed` marker) and the four voice profiles, which are built from `config/voices` into the package `svs.voices.profiles`; an installed copy needs no checkout. The only runtime dependency is NumPy (2.2 or later). Setuptools 77 or later is the build backend; it is pinned in `requirements-dev.txt` for the packaging tests, which build a wheel offline, inspect it and install it into a bare directory (TC-PKG-001 to 007, QA 14.3). The version (`0.1.0`) is set in `pyproject.toml` and mirrored by `svs.__version__`. A new subpackage under `src/svs` must be added to the package list in `pyproject.toml`; the wheel tests fail if one is missing.

### Editable install (development)

```
python -m pip install -e .       # from the repository root; needs pip 21.3 or later
svs --version                    # works from any directory
python -m pip uninstall solfege-voice-synthesizer
```

An editable install links the environment to the checkout instead of copying it, so the `svs` command and `python -m svs` work from any directory and edits take effect at once: to the sources (including new modules in an existing package) and to the voice profiles in `config/voices`. The voices come from the checkout's `config/voices`, because the packaged copy `svs.voices.profiles` exists only in a built wheel; so the checkout must stay where it is while the install is in use. Uninstalling removes the package and the `svs` command and leaves the sources alone. A new subpackage needs no reinstall for the import itself, but still needs its `pyproject.toml` entry before a wheel will include it.

The editable-install tests (TC-EDIT-001 to 006, QA 14.5) install a temporary copy of the checkout into new virtual environments that see only copies of NumPy and setuptools (no network, and no host `svs`), then check the metadata, the import location, the default voices, both commands, live edits and uninstall. They need pip 21.3 or later and setuptools 77 or later, and skip with a message otherwise; they add about 30 seconds to a full run. Covered: setuptools' default editable mode on the host platform. Not covered: strict editable mode, installing from the sdist and macOS.

Not done yet: publishing, a release process or tags, installing from the sdist, strict editable mode, macOS checks and a hosted run of the CI package build. The installed command has been tested only locally on Windows; hosted CI has not confirmed it, including on Linux and Python 3.10.

### Running the functional tests

```
python -m pytest tests                                   # whole suite
python -m pytest tests/unit/test_note_parser.py          # one file
python -m pytest tests -k "freq_007"                     # tests matching a name
python -m pytest tests -v                                # verbose
```

Current suite (3859 tests; with the committed `ci.yml` all pass; 23 packaging, CI-build and editable-install tests need `setuptools` (and `build`) and are skipped without them, so a bare Python reports 3413 passed and 23 skipped; the editable-install tests add about 30 seconds): `tests/unit/test_note_parser.py` (TC-NOTE-001 to 006), `tests/unit/test_frequency_resolver.py` (TC-FREQ-001 to 008), `tests/unit/test_solfege_mapper.py` (TC-SOL-001 to 005), `tests/unit/test_phonetic_resolver.py` (TC-PHON-001 to 007), `tests/unit/test_voice_registry.py` and `tests/unit/test_voice_profile_validation.py` (TC-VOICE), `tests/unit/test_voice_range_validator.py` (TC-VOICE-005 and 006), `tests/unit/test_audio_buffer.py` (TC-AUDIO-001 to 005), `tests/unit/test_sine_oscillator.py` (TC-OSC-001 and 002), `tests/unit/test_harmonic_generator.py` (TC-OSC-003 to 005), `tests/unit/test_additive_engine.py` (TC-VOC-001 to 006, interim scope), `tests/unit/test_event_models.py` (`MusicalEvent`, `SingingEvent`, `SynthesisError`), and `tests/unit/test_formant_processor.py` (TC-FORM-001 to 003; TC-FORM-002's listening evaluation is a separate manual step not yet performed), `tests/unit/test_envelope_generator.py` (TC-ADSR-001 to 006, standalone control curve), `tests/unit/test_vibrato_processor.py` (TC-VIB-001 to 005, the frequency curve) and `tests/unit/test_vibrato_rendering.py` (TC-VIB-006 to 015, vibrato in the engine and renderer), `tests/unit/test_breathiness_processor.py` (TC-BREATH-001 to 004, standalone processor), `tests/unit/test_reverb_effect.py` (TC-FX-001 to 004, standalone reverb and effect chain), `tests/unit/test_audio_mixer.py` (TC-MIX-001 to 007, standalone mixer), and `tests/unit/test_wav_output_adapter.py` (TC-WAV-001 to 007, standalone WAV file writer), `tests/unit/test_offline_renderer.py` (TC-RENDER-001 to 007, offline renderer and composition models) and `tests/unit/test_render_option_validation.py` (TC-RENDER-008 to 011, early validation of `channels` and `clipping`) and `tests/unit/test_memory_peak.py` with its helper `tests/unit/memory_probe.py` (TC-MEM-001 to 005, peak memory of the reverb and the renderer; about 35 seconds, Windows and Linux only), `tests/unit/test_composition_scheduler.py` (TC-SCHED-001 to 005) `tests/unit/test_composition_parser.py` (TC-COMP-001 to 007, including the parse, schedule and render baseline) `tests/unit/test_public_api.py` (TC-API-001 to 008, the public facade) `tests/unit/test_cli.py` (TC-CLI-001 to 007, the `python -m svs` commands) `tests/unit/test_packaging.py` (TC-PKG-001 to 007, project metadata, the wheel and an installed copy) `tests/unit/test_ci_package_build.py` (TC-CI-001 to 009, the CI package-build workflow) `tests/unit/test_editable_install.py` (TC-EDIT-001 to 006, the `pip install -e` developer install) and `tests/unit/test_listening_protocol.py` (TC-LISTEN-001 to 008, the listening evaluation package, form and scorer; about 15 seconds) and `tests/unit/test_ci_confirmation.py` (TC-CIHOST-001 to 006, the checker for a hosted CI run's evidence). Each test is named for the [QA test case](docs/QA_TEST_PLAN.md) it verifies (for example `test_note_006_...` covers TC-NOTE-006), and the mapping to requirements is in the [RTM](docs/RTM.md).

Tests are written before the code they verify (see [Team and governance](#team-and-governance)): a new test file should fail first (red), then the implementation makes it pass (green). A pytest cache-directory warning on locked-down Windows machines is harmless; add `-p no:cacheprovider` to silence it.

### Listening evaluation (manual)

The tests measure signals; whether the output sounds right needs a person. `svs.evaluation` makes that session repeatable. It does not judge sound, and no session has been held yet, so the listening-dependent requirements (formants, sustained vowels, vibrato, reverb, breathiness, stereo placement) stay partial.

```
python -m svs.evaluation prepare listening-package
python -m svs.evaluation summarize --record completed_form.json --package listening-package
```

`prepare` renders 22 fixed stimuli from the shipped voices (the seven syllables, a scale, each voice, a sustained note, and A/B pairs for vibrato, breathiness and reverb, plus a four-voice chord in mono and stereo) into a new or empty directory, with `manifest.json` (file hashes, levels, seed, version) and a blank `evaluation_form.json` tied to that manifest. Play the files on consistent equipment and fill in the form: your reviewer id (letters, digits, `_` or `-`; no name or email), date, playback equipment and volume, then a score of 1 to 5 for every stimulus and category (a score below 3 needs a comment). `summarize` first checks that no WAV changed, then prints `result:` (Fail if any score is 1, otherwise Needs Review if any is 2, otherwise Pass), `blind: no` and one result per requirement. It exits 0 whenever it computes a result, 1 for an invalid record or package, and 2 for a usage error. The result is evidence only: it does not change the RTM, and one reviewer's Pass does not make a requirement Covered. The protocol is not blind (stimulus names and order are visible), the stimuli are not loudness-matched, and comments are free text, so keep personal details out of them. See QA 14.6, QMP 49.1 and TDD 42.5.

### Linting, formatting, and type checking

The toolset is [Ruff](https://docs.astral.sh/ruff/) for linting and formatting, and [Pyright](https://microsoft.github.io/pyright/) for type checking. Pyright was chosen over mypy because the project has no mypy plugin needs. Configuration lives in the `[tool.ruff]` and `[tool.pyright]` sections of [pyproject.toml](pyproject.toml).

```
python -m pip install -r requirements-dev.txt

python -m ruff check .            # lint (add --fix for safe auto-fixes)
python -m ruff format --check .   # verify formatting (validation, changes nothing)
python -m ruff format .           # reformat files in place (modifies files)
python -m pyright                 # type check
```

- **Ruff** covers `src/` and `tests/` only (line length 100, Python 3.10 target; rule sets E, W, F, I, B, UP, SIM, N). Documentation is not formatted.
- **Pyright** runs in `strict` mode for `src/` and `standard` mode for `tests/`. It is configured to use the project virtual environment (`.venv` in the repository root), so create the environment there as shown above; this is how it finds pytest. It needs Node.js; the `pyright` package downloads it on first run.
- Before submitting work, run the validation checks (`ruff check .`, `ruff format --check .`, `pyright`) and the test suite; all must pass cleanly. `ruff format .` is for fixing formatting, not a check. Developer tool versions are pinned in [requirements-dev.txt](requirements-dev.txt) (`python -m pip install -r requirements-dev.txt`); the runtime dependency (`numpy>=2.2`) is declared in [pyproject.toml](pyproject.toml).

### Continuous integration

[.github/workflows/ci.yml](.github/workflows/ci.yml) runs on pushes and pull requests to `main` and `development`, as one job (`CI`, a matrix of Ubuntu with Python 3.10 and 3.14). It creates `.venv`, installs `requirements-dev.txt`, then runs in order:

1. `ruff check .`, `ruff format --check .`, `pyright` and `pytest tests`.
2. **Package build:** `python -m build --no-isolation --outdir dist` builds the sdist and then the wheel from it, using the pinned `build` and `setuptools` from `requirements-dev.txt`.
3. **Smoke test:** the wheel is installed into a fresh environment outside the checkout (dependencies resolved normally), then `svs --version`, `svs voices` and `svs sing` run from a directory that is not the repository, and the WAV must start with `RIFF`.
4. **Artifact:** the Python 3.14 leg uploads `dist/` as the workflow artifact `dist`, kept 7 days.

Every step must pass. Nothing is published: there is no PyPI, release or secret, and permissions stay read-only. The package build is a step in the existing job, so no new required status check is needed. `tests/unit/test_ci_package_build.py` (TC-CI-001 to 009) checks the workflow file and runs the same build offline, but it cannot run GitHub Actions: **the package build has not run on GitHub yet**, so the Linux and Python 3.10 results and the uploaded artifact are unconfirmed. Not covered: installing from the sdist, macOS and publishing. (The editable-install tests run in the `pytest` step, not as a separate step.)

The actions are pinned to full commit SHAs (checkout v7.0.1, setup-python v7.1.0, upload-artifact v7.0.2), so update them deliberately. Branch protection is in place for `main` and `development`; to make CI merge-blocking, those rules must list the `CI` matrix checks (one per Python version) as required status checks, and code-owner review must be enabled separately for [CODEOWNERS](.github/CODEOWNERS) to be enforced. These are repository settings, not part of the code. Windows runners are not included yet.

### Confirming a hosted CI run

Hosted CI is still unconfirmed: no test can show that GitHub ran the workflow. `svs.ci_confirmation` checks the *evidence* of a real run offline, so a confirmation can be recorded against something verifiable. It makes no network calls and reads no token.

1. Save three JSON documents for a completed run: `GET /repos/{owner}/{repo}/actions/runs/{id}` and its `/jobs` and `/artifacts` (a browser works for a public repository; a private one needs an authenticated request, which this tool never makes).
2. Take the repository name and the workflow id from the repository's Actions page, not from the run JSON (values copied from the evidence prove nothing).
3. Run:

```
python -m svs.ci_confirmation verify --run run.json --jobs jobs.json --artifacts artifacts.json --commit <40-hex-sha> --repository OWNER/NAME --workflow-id N
```

It prints `confirmed: yes` or `no`, the facts or one `finding:` line per failed check, and a `scope:` line, and exits 0 only when confirmed (1 when not confirmed or the input is invalid, 2 for usage errors). Confirmed means: workflow `CI` at `.github/workflows/ci.yml`, the expected commit, repository and workflow id, completed with success; exactly the Python 3.10 and 3.14 jobs on `ubuntu-latest` with every step successful (the artifact upload on 3.14, skipped on 3.10); and one non-empty, unexpired `dist` artifact from that run. The result covers one commit on Linux only, treats the artifact as existence evidence (not its contents), and says nothing about macOS, Windows, sdist installation or releases; it does not change the RTM. The checker's tests use synthetic documents in GitHub's published shape, so the first real run also checks that shape: if the tool reports a malformed field, the verifier needs fixing before anything is recorded. Record the result, run number and date in the handoff log. See QA 14.7 and TDD 44.2.

### Memory use

Rendering holds several copies of the audio, so a long composition needs far more memory than its output file. The peak was measured in a fresh process (the operating system's peak working set, not `tracemalloc`, which misses the FFT scratch space) on Windows with Python 3.14 and NumPy 2.5.5. "Output bytes" means frames x 8 x channels (one mono second at 44.1 kHz is about 0.35 MB):

| Operation | Extra peak memory |
| --- | --- |
| `ReverbEffect.process` | 4.3 to 8.7 times its input's bytes (it doubles when the input plus the impulse response passes a power of two; a longer decay time can cause that) |
| Render, one voice, no reverb | about 6.3 times the output |
| Render, one voice with reverb | about 11.8 times |
| Render, four voices with reverb (mono) | about 14.8 times |
| Same, stereo | about 7.7 times the (stereo) output |

Memory grows linearly with length and by about one mono buffer per extra track, because every track's master stays in memory until the final mix. These are estimates for planning, with one important caveat: at the 2^25-frame limit they extrapolate to about 2.1 to 2.7 GB for the reverb alone, about 4 GB for a mono render of four reverb voices (for example, ten minutes at 44.1 kHz is about 3 GB) and about 20 GB for 64 such tracks. These use the Windows factors; with the higher Linux (WSL2) factors the same cases are about 4.9 GB and about 34 GB. **Nothing estimates or limits memory before rendering**, so an oversized composition can exhaust memory instead of failing with an error; keep long, many-track renders within what your machine has. The largest sizes actually measured are small (reverb inputs up to 40 MB, render outputs up to 42 MB), the maximum-size figures are extrapolations, and Linux has one hosted CI calibration sample (reverb up to 10.3 times the input, render up to 8.5 and 10.5 times the output) and one WSL2 calibration sample (render up to 18.2 times; WSL2 was also run once more after the adjustment, which only confirms the new ceilings), and there is no macOS measurement.

`tests/unit/test_memory_peak.py` (TC-MEM-001 to 005) pins the memory use with regression ceilings. Most ceilings are 15 to 32 percent above the highest value seen in the environment that set them; the exception is one voice with reverb (14), which was set about 25 percent above Windows exploratory values and sits only about 10.5 percent above the WSL2 value (12.67):

| Check | Ceiling | Measured (Windows / hosted Linux / WSL2 Ubuntu) | Raised because |
| --- | --- | --- | --- |
| Reverb, times its input | 12 | 8.7 / 10.34 / 10.32 | hosted Linux (was 10) |
| Render, one voice, no reverb, times the output | 10 | 6.3 / 8.47 / 8.61 | hosted Linux (was 8) |
| Render, one voice with reverb | 14 | 11.8 / not reported / 12.67 | not raised (set from Windows values) |
| Render, four voices with reverb (mono) | 22 | 14.8 / not reported / 18.17 | WSL2 (was 18) |
| Render, four voices with reverb (stereo) | 15 | 7.7 / 10.48 / 12.54 | hosted Linux (was 10), then WSL2 (was 12) |
| Stereo against mono cost | 1.7 | - / - / 1.38 | WSL2 (was 1.3) |
| Extra mono buffers per extra track | 2.2 | - / 1.52 / 1.83 | hosted Linux (was 1.5), then WSL2 (was 2.0) |

Linux needs more memory than Windows and Linux environments differ from each other (renders were up to 20 percent higher on WSL2 than on the hosted runner), so plan with the higher figures. The ceilings are provisional: each Linux environment gave one calibration sample (WSL2 was executed twice, before and after the adjustment, but the second pass only confirms that the new ceilings hold and says nothing about run-to-run variance), the hosted run reported only its failures and has not been repeated green, and Python 3.10 is not measured. They should not be called stable until a green hosted run records every factor with its Python and NumPy versions and is repeated once, and the adjusted suite should pass again on a repeated WSL2 run. They are regression alarms, not an approved memory requirement: a passing result does not mean the memory use is acceptable. An estimator with a configurable limit, or fewer copies, are possible later changes (not decided). See QA 14.8 and TDD 42.6.

To repeat the Linux measurement on a Windows machine, use a real Linux kernel (WSL2 Ubuntu or Docker), not Git Bash, which runs the Windows Python and measures the Windows peak: create a virtual environment inside the Linux home directory (not in the repository), install `numpy` and `pytest` at the versions in `requirements-dev.txt`, then run `PYTHONPATH=src python -m pytest tests/unit/test_memory_peak.py -p no:cacheprovider` from the checkout (about 35 seconds).

## Roadmap

0.1 Foundation → 0.2 Basic Synthesizer → 0.3 Solfège Voice → 0.4 Expressive Voice → 0.5 Musical Performance → 0.6 Choir → 1.0 Production MVP. Details in [PRD §31–32](docs/PRD.md).

## Documentation

All documents are in [docs/](docs/) (current revision v1.1, Draft, 2026-12-05).

| Document                                                                       | Purpose                                                                                                                                              |
| ------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| [CD.md](docs/CD.md)                                                             | **Canonical definitions**: voice-profile schema/units, `PhoneticEvent`, exception tree, formant baseline. Wins over any conflicting document |
| [PRD.md](docs/PRD.md)                                                           | Product requirements, MVP definition, roadmap, release plan                                                                                          |
| [SRS.md](docs/SRS.md)                                                           | Software requirements specification                                                                                                                  |
| [SAD.md](docs/SAD.md)                                                           | Software architecture                                                                                                                                |
| [TDD.md](docs/TDD.md)                                                           | Technical design                                                                                                                                     |
| [TSD.md](docs/TSD.md)                                                           | Technical specifications (tooling, dependencies)                                                                                                     |
| [SPV_Spec.md](docs/SPV_Spec.md)                                                 | Solfège phoneme and vowel specification                                                                                                             |
| [VPC_Spec.md](docs/VPC_Spec.md)                                                 | Voice-profile configuration specification                                                                                                            |
| [QMP.md](docs/QMP.md)                                                           | Quality management plan                                                                                                                              |
| [QA_TEST_PLAN.md](docs/QA_TEST_PLAN.md)                                         | QA test plan and test cases                                                                                                                          |
| [RTM.md](docs/RTM.md)                                                           | Requirements traceability matrix                                                                                                                     |
| [process/TEAM_CHARTER.md](docs/process/TEAM_CHARTER.md)                         | Team roles and operating rules (PDF copy included)                                                                                                   |
| [process/handoff-coordination_log.md](docs/process/handoff-coordination_log.md) | Agent hand-off and owner-decision log                                                                                                                |

## Team and governance

The project is run by a human Product Owner (Tim Fuller) with AI agents in defined roles (project management, development management, development, DevOps, QA). See the [Team Charter](docs/process/TEAM_CHARTER.md). Key rules:

- **Strict TDD** (Red-Green-Refactor): QA writes failing tests first; implementation follows.
- **Scope and architecture changes** need Product Owner approval.
- **Only the Product Owner** runs repository-mutating Git commands (add, commit, merge, push). Agents work on isolated branches/worktrees and prepare commands for review.
- [CODEOWNERS](.github/CODEOWNERS) requires `@talismanSVS` approval on all changes, including CODEOWNERS itself.

## Contributing

Work is assigned through the charter's workflow; unsolicited changes to requirements, scope, or architecture will not be accepted. Branches: `main` (protected) and `development`.

## License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.
