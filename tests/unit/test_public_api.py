"""Unit tests for the public Python API (TDD section 34, TSD section 38, SRS-API-001 to 005).

TDD status: GREEN. The contract below (DECISIONS 1 to 8, with the Grace review amendments
below) was approved by the Product Owner on 2026-12-11 and is recorded in TDD 34.1.
Implementation: svs.api and the `svs` package exports. Cases TC-API-001 to 008 are in
QA section 13.4.

Scope: these are delegation and contract checks on the facade. Signal checks (pitch,
velocity) and the deterministic WAV test do not replace the focused component suites or
the pending listening evaluations.

Interface (all names importable from `svs`):

    SolfegeVoiceSynthesizer(voices_directory=None, sample_rate=44100,
                            reverb_decay_seconds=1.5)
        list_voices() -> tuple[str, ...]
        get_voice(voice_id) -> VoiceProfile
        validate_note(note) -> MusicalNote
        map_solfege(note) -> SolfegeResult
        synthesize_note(note, duration, voice, velocity=0.8, seed=0) -> AudioBuffer
        render_composition(composition, channels=1, clipping="normalize", seed=0) -> AudioBuffer
        render_file(path, channels=1, clipping="normalize", seed=0) -> AudioBuffer
        export_wav(audio, path, bit_depth=16) -> None

  - [DECISION 1] One facade class, `svs.SolfegeVoiceSynthesizer` (TSD 38), implemented in
    svs/api.py. It is a thin layer: every call is parser, scheduler, renderer, registry
    or WAV adapter, so API output equals what those components give (tested by
    comparing with OfflineRenderer). The SRS-API-001 names map to the TDD/TSD names:
    load_voice is get_voice and render_sequence is render_composition; no duplicate
    methods are added. map_solfege (SRS and SAD, absent from TDD and TSD) is included.
  - [DECISION 2] Construction. `voices_directory` is a str or Path (default: the
    repository's config/voices, `svs.api.DEFAULT_VOICES_DIRECTORY`; a packaged default
    needs the packaging work that is still unapproved). The registry is read once, so
    later changes to the files do not affect an instance. A missing directory or invalid
    profile raises ConfigurationError (as VoiceRegistry does); a wrong type raises
    ConfigurationError; an invalid sample_rate raises AudioError and an invalid
    reverb_decay_seconds ConfigurationError (as OfflineRenderer does).
  - [DECISION 3] list_voices returns the voice ids sorted, as a tuple. get_voice returns
    the immutable VoiceProfile (VoiceNotFoundError if unknown). validate_note parses a
    note name and returns the MusicalNote (InvalidNoteError); it does not check any
    voice range. map_solfege returns the Fixed-Do SolfegeResult (SolfegeMappingError for
    accidentals).
  - [DECISION 4] synthesize_note renders one event (start 0, the given duration and
    velocity) on a one-event track through the same renderer, so formants, ADSR,
    breathiness, range policy and reverb all apply, and a voice with reverb returns a
    buffer longer than `duration` by the reverb decay time. The result is mono and
    protected with the renderer's default `normalize` clipping; `seed` is passed
    through. Errors keep their types (InvalidNoteError, InvalidDurationError,
    VoiceNotFoundError, VoiceRangeError, ...).
  - [DECISION 5] render_composition schedules the composition (stable start-time order)
    and renders it, so callers need not call the scheduler. render_file parses a JSON
    composition file with CompositionParser and renders it the same way. Both take
    channels, clipping and seed as the renderer does and return the AudioBuffer.
  - [DECISION 6] export_wav(audio, path, bit_depth=16) writes with WavOutputAdapter and
    returns None. There is no one-call render-to-file; the CLI will compose
    render_file and export_wav.
  - [DECISION 7] Errors (SRS-API-005). Every invalid argument to a public method raises
    an SVSError subclass, never TypeError, ValueError, OverflowError or an OS error, and
    nothing is written on failure. The guarantee covers ordinary Python inputs; an
    arbitrary object whose conversion hooks raise is outside the API's control. Messages
    identify the argument or field.
  - [DECISION 8] Public surface. `svs` exports the facade and what API users need to
    build inputs and catch errors: AudioBuffer, Composition, Track, MusicalEvent,
    MusicalNote, VoiceProfile and the exception classes in the SVSError tree. DSP and
    synthesis classes are not exported (TDD 34: low-level classes should not normally be
    required). `svs.__all__` lists exactly these names; additions are compatible changes,
    removals or renames need Product Owner approval.

Tolerance: audio produced through the API is compared exactly with audio from the
underlying components; WAV files are checked with the standard-library reader.
"""

import copy
import json
import wave
from pathlib import Path

import numpy as np
import pytest

import svs
from svs import (
    AudioBuffer,
    AudioError,
    Composition,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
    MusicalEvent,
    MusicalNote,
    SolfegeMappingError,
    SolfegeVoiceSynthesizer,
    SVSError,
    SynthesisError,
    Track,
    ValidationError,
    VoiceNotFoundError,
    VoiceProfile,
    VoiceRangeError,
)
from svs.composition.renderer import OfflineRenderer
from svs.composition.scheduler import CompositionScheduler
from svs.domain.note_parser import NoteParser
from svs.voices.registry import VoiceRegistry

ROOT = Path(__file__).resolve().parents[2]
SHIPPED = ROOT / "config" / "voices"
FIXTURE = ROOT / "tests" / "fixtures" / "ascending_solfege.json"
RATE = 8000
EXPORTED = [
    "SolfegeVoiceSynthesizer",
    "AudioBuffer",
    "Composition",
    "Track",
    "MusicalEvent",
    "MusicalNote",
    "VoiceProfile",
    "SVSError",
    "ValidationError",
    "InvalidNoteError",
    "InvalidDurationError",
    "ConfigurationError",
    "SolfegeMappingError",
    "PhoneticResolutionError",
    "VoiceNotFoundError",
    "VoiceRangeError",
    "AudioError",
    "SynthesisError",
]


def write_voice(directory, voice_id, **overrides):
    profile = json.loads((SHIPPED / "alto.json").read_text(encoding="utf-8"))
    profile.update(voice_id=voice_id, display_name=voice_id.title(), **overrides)
    (directory / f"{voice_id}.json").write_text(json.dumps(profile), encoding="utf-8")


@pytest.fixture
def voices(tmp_path_factory):
    directory = tmp_path_factory.mktemp("voices")
    write_voice(directory, "plain", breathiness=0.0, reverb_amount=0.0)
    write_voice(directory, "breathy", breathiness=0.4, reverb_amount=0.0)
    write_voice(directory, "verb", breathiness=0.0, reverb_amount=0.5)
    write_voice(directory, "shift", breathiness=0.0, reverb_amount=0.0, range_policy="octave_shift")
    return directory


@pytest.fixture
def synth(voices):
    return SolfegeVoiceSynthesizer(voices, RATE, 0.5)


def event(note="C4", start=0.0, duration=0.5, velocity=0.8):
    return MusicalEvent(NoteParser().parse(note), start, duration, velocity)


def song(*tracks):
    return Composition("Test", 120.0, tuple(tracks))


# --- TC-API-008: public surface and construction -----------------------------------------


def test_api_008_the_facade_is_importable_from_the_package():
    assert svs.SolfegeVoiceSynthesizer is SolfegeVoiceSynthesizer
    assert isinstance(SolfegeVoiceSynthesizer(SHIPPED), SolfegeVoiceSynthesizer)


def test_api_008_the_package_exports_exactly_the_documented_names():
    assert sorted(svs.__all__) == sorted(EXPORTED)
    for name in EXPORTED:
        assert hasattr(svs, name)


def test_api_008_dsp_and_synthesis_classes_are_not_exported():
    for name in (
        "OfflineRenderer",
        "AudioMixer",
        "ReverbEffect",
        "SineOscillator",
        "VoiceRegistry",
    ):
        assert name not in svs.__all__


def test_api_008_exported_errors_are_the_domain_errors():
    for name in EXPORTED:
        if name.endswith("Error"):
            assert issubclass(getattr(svs, name), svs.SVSError)
    assert issubclass(InvalidNoteError, ValidationError)
    assert issubclass(InvalidDurationError, ValidationError)


def test_api_008_the_default_voices_are_the_shipped_ones():
    assert SolfegeVoiceSynthesizer().list_voices() == ("alto", "bass", "soprano", "tenor")


def test_api_008_the_default_directory_is_the_repository_config():
    import svs.api

    assert Path(svs.api.DEFAULT_VOICES_DIRECTORY).resolve() == SHIPPED.resolve()


def test_api_008_str_and_path_directories_are_equivalent(voices):
    assert (
        SolfegeVoiceSynthesizer(str(voices)).list_voices()
        == SolfegeVoiceSynthesizer(voices).list_voices()
    )


def test_api_008_default_sample_rate_is_44100():
    audio = SolfegeVoiceSynthesizer(SHIPPED).synthesize_note("C4", 0.1, "alto")

    assert audio.sample_rate == 44100


def test_api_008_a_missing_voice_directory_is_a_configuration_error(tmp_path):
    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(tmp_path / "missing")


@pytest.mark.parametrize("bad", [5, b"voices", ["voices"], True, object()])
def test_api_008_a_wrong_directory_type_is_a_configuration_error(bad):
    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0, -1, 44100.0, "44100", True, 192001])
def test_api_008_an_invalid_sample_rate_is_an_audio_error(voices, bad):
    with pytest.raises(AudioError):
        SolfegeVoiceSynthesizer(voices, bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0.0, 0.05, 10.5, -1.0, float("nan"), "1", True])
def test_api_008_an_invalid_reverb_decay_is_a_configuration_error(voices, bad):
    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(voices, RATE, bad)  # type: ignore[arg-type]


def test_api_008_an_invalid_voice_profile_is_a_configuration_error(tmp_path):
    (tmp_path / "bad.json").write_text("{not json", encoding="utf-8")

    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(tmp_path)


def test_api_008_voices_are_read_once_at_construction(voices):
    synth = SolfegeVoiceSynthesizer(voices, RATE)
    (voices / "plain.json").unlink()

    assert "plain" in synth.list_voices()
    assert synth.synthesize_note("C4", 0.2, "plain").frame_count > 0


def test_api_008_instances_are_independent_and_deterministic(voices):
    first = SolfegeVoiceSynthesizer(voices, RATE).synthesize_note("C4", 0.3, "breathy")
    second = SolfegeVoiceSynthesizer(voices, RATE).synthesize_note("C4", 0.3, "breathy")

    assert np.array_equal(first.samples, second.samples)


def test_api_008_without_the_repository_voices_a_directory_is_required(monkeypatch, tmp_path):
    import svs.api

    monkeypatch.setattr(svs.api, "DEFAULT_VOICES_DIRECTORY", tmp_path / "missing")

    with pytest.raises(ConfigurationError, match="voices directory is required"):
        SolfegeVoiceSynthesizer()
    assert SolfegeVoiceSynthesizer(SHIPPED).list_voices()


# --- TC-API-002: voices ------------------------------------------------------------------


def test_api_002_list_voices_returns_sorted_ids(synth):
    assert synth.list_voices() == ("breathy", "plain", "shift", "verb")
    assert isinstance(synth.list_voices(), tuple)


def test_api_002_get_voice_returns_the_profile(synth):
    profile = synth.get_voice("plain")

    assert isinstance(profile, VoiceProfile)
    assert profile.voice_id == "plain"
    assert profile.breathiness == 0.0


def test_api_002_get_voice_matches_the_registry(voices):
    synth = SolfegeVoiceSynthesizer(voices, RATE)

    assert synth.get_voice("breathy") == VoiceRegistry(voices).get("breathy")


def test_api_002_shipped_voices_have_their_documented_ranges():
    alto = SolfegeVoiceSynthesizer(SHIPPED).get_voice("alto")

    assert alto.minimum_frequency == 174.61
    assert alto.maximum_frequency == 698.46


@pytest.mark.parametrize("bad", ["ghost", "", "ALTO", None, 5, ["alto"]])
def test_api_002_an_unknown_voice_is_a_voice_not_found_error(synth, bad):
    with pytest.raises(VoiceNotFoundError):
        synth.get_voice(bad)  # type: ignore[arg-type]


# --- TC-API-003: notes and solfège -------------------------------------------------------


def test_api_003_validate_note_returns_the_parsed_note(synth):
    note = synth.validate_note("A4")

    assert isinstance(note, MusicalNote)
    assert note.note_name == "A4"
    assert note.midi_number == 69
    assert note.frequency == pytest.approx(440.0, abs=1e-9)


def test_api_003_validate_note_normalizes_flats(synth):
    assert synth.validate_note("Bb3").note_name == "A#3"


@pytest.mark.parametrize("bad", ["", "H4", "C", "C99", "c4 ", 60, None, ["C4"], True])
def test_api_003_validate_note_rejects_invalid_notes(synth, bad):
    with pytest.raises(InvalidNoteError):
        synth.validate_note(bad)  # type: ignore[arg-type]


def test_api_003_validate_note_does_not_check_a_voice_range(synth):
    assert synth.validate_note("C8").note_name == "C8"
    assert synth.validate_note("A0").note_name == "A0"


@pytest.mark.parametrize(
    ("note", "syllable"),
    [
        ("C4", "Do"),
        ("D3", "Re"),
        ("E5", "Mi"),
        ("F4", "Fa"),
        ("G4", "Sol"),
        ("A4", "La"),
        ("B4", "Ti"),
    ],
)
def test_api_003_map_solfege_gives_the_fixed_do_syllable(synth, note, syllable):
    result = synth.map_solfege(note)

    assert result.syllable == syllable
    assert result.mapping_mode == "fixed_do"


def test_api_003_map_solfege_rejects_accidentals_and_invalid_notes(synth):
    with pytest.raises(SolfegeMappingError):
        synth.map_solfege("C#4")
    with pytest.raises(InvalidNoteError):
        synth.map_solfege("nope")


# --- TC-API-001: synthesize_note ---------------------------------------------------------


def test_api_001_synthesize_note_returns_a_mono_buffer(synth):
    audio = synth.synthesize_note("C4", 0.5, "plain")

    assert isinstance(audio, AudioBuffer)
    assert audio.channels == 1
    assert audio.sample_rate == RATE
    assert audio.frame_count == 4000
    assert np.all(np.isfinite(audio.samples))
    assert 0.0 < audio.peak <= 1.0 + 1e-9


def test_api_001_synthesize_note_equals_the_renderer_output(voices, synth):
    registry = VoiceRegistry(voices)
    comp = song(Track("t1", "plain", (event("C4", 0.0, 0.5, 0.8),)))

    expected = OfflineRenderer(registry, RATE, 0.5).render(comp)

    assert np.array_equal(synth.synthesize_note("C4", 0.5, "plain").samples, expected.samples)


def test_api_001_velocity_scales_the_result_before_normalization(synth):
    quiet = synth.synthesize_note("C4", 0.5, "plain", velocity=0.4)
    zero = synth.synthesize_note("C4", 0.5, "plain", velocity=0.0)

    assert 0.0 < quiet.peak < synth.synthesize_note("C4", 0.5, "plain").peak
    assert zero.peak == 0.0


def test_api_001_the_default_velocity_is_0_8(synth):
    assert np.array_equal(
        synth.synthesize_note("C4", 0.4, "plain").samples,
        synth.synthesize_note("C4", 0.4, "plain", velocity=0.8).samples,
    )


def test_api_001_pitch_follows_the_note(synth):
    def fundamental(audio):
        x = audio.samples[int(0.1 * RATE) : int(0.4 * RATE)]
        x = x - x.mean()
        corr = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * len(x))) ** 2)[: len(x)]
        low, high = int(RATE / 1000), int(RATE / 100)
        window = corr[low:high]
        peaks = [
            i
            for i in range(1, len(window) - 1)
            if window[i] >= window[i - 1] and window[i] > window[i + 1]
        ]
        top = max(window[i] for i in peaks)
        return RATE / (low + min(i for i in peaks if window[i] >= 0.9 * top))

    low = fundamental(synth.synthesize_note("C4", 0.5, "plain"))
    high = fundamental(synth.synthesize_note("C5", 0.5, "plain"))

    assert low == pytest.approx(261.6, rel=0.02)
    assert high == pytest.approx(523.3, rel=0.02)


def test_api_001_a_reverb_voice_is_longer_by_the_decay(synth):
    audio = synth.synthesize_note("C4", 0.5, "verb")

    assert audio.frame_count == 4000 + 4000


def test_api_001_the_seed_changes_only_the_noise(synth):
    plain_a = synth.synthesize_note("C4", 0.3, "plain", seed=1)
    plain_b = synth.synthesize_note("C4", 0.3, "plain", seed=2)
    noisy_a = synth.synthesize_note("C4", 0.3, "breathy", seed=1)
    noisy_b = synth.synthesize_note("C4", 0.3, "breathy", seed=2)

    assert np.array_equal(plain_a.samples, plain_b.samples)
    assert not np.array_equal(noisy_a.samples, noisy_b.samples)


def test_api_001_the_voice_range_policy_applies(synth):
    shifted = synth.synthesize_note("C6", 0.3, "shift")

    assert shifted.frame_count == 2400
    with pytest.raises(VoiceRangeError):
        synth.synthesize_note("C6", 0.3, "plain")


@pytest.mark.parametrize("bad", ["", "H4", 60, None])
def test_api_001_an_invalid_note_is_an_invalid_note_error(synth, bad):
    with pytest.raises(InvalidNoteError):
        synth.synthesize_note(bad, 0.5, "plain")


@pytest.mark.parametrize("bad", [0, -1, 0.0, float("nan"), float("inf"), "1", None, True, 10**400])
def test_api_001_an_invalid_duration_is_an_invalid_duration_error(synth, bad):
    with pytest.raises(InvalidDurationError):
        synth.synthesize_note("C4", bad, "plain")


def test_api_001_an_overlong_duration_is_a_controlled_error(synth):
    with pytest.raises(SVSError):
        synth.synthesize_note("C4", 601.0, "plain")


@pytest.mark.parametrize("bad", ["ghost", "", None, 5])
def test_api_001_an_unknown_voice_is_rejected(synth, bad):
    with pytest.raises(SVSError):
        synth.synthesize_note("C4", 0.5, bad)  # type: ignore[arg-type]
    if isinstance(bad, str) and bad:
        with pytest.raises(VoiceNotFoundError, match="ghost"):
            synth.synthesize_note("C4", 0.5, bad)


@pytest.mark.parametrize("bad", [-0.1, 1.1, float("nan"), "0.5", None, True])
def test_api_001_an_invalid_velocity_is_a_validation_error(synth, bad):
    with pytest.raises(ValidationError):
        synth.synthesize_note("C4", 0.5, "plain", velocity=bad)


@pytest.mark.parametrize("bad", [-1, 2**32, 1.5, "0", None, True])
def test_api_001_an_invalid_seed_is_a_configuration_error(synth, bad):
    with pytest.raises(ConfigurationError):
        synth.synthesize_note("C4", 0.5, "plain", seed=bad)


def test_api_001_the_sharp_note_is_a_solfege_mapping_error(synth):
    with pytest.raises(SolfegeMappingError):
        synth.synthesize_note("C#4", 0.5, "plain")


# --- TC-API-004: render_composition ------------------------------------------------------


def test_api_004_render_composition_matches_the_renderer_for_ordered_input(voices, synth):
    comp = song(Track("t1", "plain", (event("C4", 0.0, 0.3), event("E4", 0.4, 0.3))))

    expected = OfflineRenderer(VoiceRegistry(voices), RATE, 0.5).render(comp)

    assert np.array_equal(synth.render_composition(comp).samples, expected.samples)


def test_api_004_out_of_order_events_are_scheduled_first(voices, synth):
    ordered = song(Track("t1", "plain", (event("C4", 0.0, 0.3), event("E4", 0.4, 0.3))))
    shuffled = song(Track("t1", "plain", (event("E4", 0.4, 0.3), event("C4", 0.0, 0.3))))

    assert np.array_equal(
        synth.render_composition(shuffled).samples, synth.render_composition(ordered).samples
    )
    assert np.array_equal(
        synth.render_composition(shuffled).samples,
        OfflineRenderer(VoiceRegistry(voices), RATE, 0.5)
        .render(CompositionScheduler().schedule(shuffled))
        .samples,
    )


def test_api_004_channels_clipping_and_seed_are_passed_through(synth):
    comp = song(
        Track("n", "breathy", (event("C4", 0.0, 0.3, 1.0),)),
        *[Track(f"t{i}", "plain", (event("C4", 0.0, 0.3, 1.0),)) for i in range(4)],
    )

    stereo = synth.render_composition(comp, channels=2)
    none = synth.render_composition(comp, clipping="none")
    seeded = synth.render_composition(comp, seed=9)

    assert stereo.channels == 2
    assert none.peak > 1.0
    assert not np.array_equal(seeded.samples, synth.render_composition(comp).samples)


def test_api_004_multiple_voices_render_together(synth):
    comp = song(
        Track("a", "plain", (event("C4", 0.0, 0.3),)),
        Track("b", "breathy", (event("G4", 0.1, 0.3),)),
    )

    audio = synth.render_composition(comp)

    assert audio.frame_count == round(0.4 * RATE)
    assert audio.peak <= 1.0 + 1e-9


@pytest.mark.parametrize("bad", [None, "song", {"tracks": []}, Track("t", "plain", ()), 5])
def test_api_004_a_non_composition_is_a_synthesis_error(synth, bad):
    with pytest.raises(SynthesisError):
        synth.render_composition(bad)  # type: ignore[arg-type]


def test_api_004_an_empty_composition_is_a_validation_error(synth):
    with pytest.raises(ValidationError):
        synth.render_composition(song())


def test_api_004_an_unknown_voice_names_the_track(synth):
    with pytest.raises(VoiceNotFoundError, match="lead"):
        synth.render_composition(song(Track("lead", "ghost", (event(),))))


# --- TC-API-005: render_file -------------------------------------------------------------


def test_api_005_render_file_renders_the_baseline_composition():
    synth = SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5)

    audio = synth.render_file(FIXTURE)

    assert isinstance(audio, AudioBuffer)
    assert audio.frame_count >= 8 * RATE
    assert 0.0 < audio.peak <= 1.0 + 1e-9


def test_api_005_render_file_equals_parse_then_render_composition():
    from svs.composition.parser import CompositionParser

    synth = SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5)

    from_file = synth.render_file(FIXTURE)
    from_composition = synth.render_composition(CompositionParser().parse_file(FIXTURE))

    assert np.array_equal(from_file.samples, from_composition.samples)


def test_api_005_a_str_path_and_a_path_object_agree():
    synth = SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5)

    assert np.array_equal(
        synth.render_file(str(FIXTURE)).samples, synth.render_file(FIXTURE).samples
    )


def test_api_005_options_are_passed_through():
    synth = SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5)

    assert synth.render_file(FIXTURE, channels=2).channels == 2
    assert not np.array_equal(
        synth.render_file(FIXTURE, seed=3).samples, synth.render_file(FIXTURE).samples
    )


def test_api_005_a_composition_in_beats_renders_the_same_as_in_seconds(tmp_path, voices):
    seconds = json.loads(FIXTURE.read_text(encoding="utf-8"))
    beats = copy.deepcopy(seconds)
    beats["time_unit"] = "beats"
    for item in beats["tracks"][0]["events"]:
        item["start"] *= 2
        item["duration"] *= 2
    (tmp_path / "s.json").write_text(json.dumps(seconds), encoding="utf-8")
    (tmp_path / "b.json").write_text(json.dumps(beats), encoding="utf-8")
    synth = SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5)

    assert np.array_equal(
        synth.render_file(tmp_path / "s.json").samples,
        synth.render_file(tmp_path / "b.json").samples,
    )


def test_api_005_a_missing_file_is_a_validation_error(synth, tmp_path):
    with pytest.raises(ValidationError, match="not found"):
        synth.render_file(tmp_path / "missing.json")


def test_api_005_malformed_json_is_a_validation_error(synth, tmp_path):
    target = tmp_path / "bad.json"
    target.write_text("{", encoding="utf-8")

    with pytest.raises(ValidationError, match="malformed JSON"):
        synth.render_file(target)


def test_api_005_an_unknown_voice_in_the_file_is_reported(synth, tmp_path):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["tracks"][0]["voice"] = "ghost"
    target = tmp_path / "ghost.json"
    target.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(VoiceNotFoundError, match="alto"):
        synth.render_file(target)


def test_api_005_an_invalid_field_is_reported_with_its_path(synth, tmp_path):
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["tracks"][0]["events"][2]["duration"] = -1
    target = tmp_path / "negative.json"
    target.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(InvalidDurationError, match=r"tracks\[0\]\.events\[2\]\.duration"):
        synth.render_file(target)


@pytest.mark.parametrize("bad", [None, 5, b"x.json", ["x.json"]])
def test_api_005_a_wrong_path_type_is_a_validation_error(synth, bad):
    with pytest.raises(ValidationError):
        synth.render_file(bad)  # type: ignore[arg-type]


# --- TC-API-006: export_wav --------------------------------------------------------------


def test_api_006_export_wav_writes_a_readable_file(synth, tmp_path):
    audio = synth.synthesize_note("C4", 0.5, "plain")
    target = tmp_path / "do.wav"

    result = synth.export_wav(audio, target)

    assert result is None
    with wave.open(str(target), "rb") as reader:
        assert reader.getnchannels() == 1
        assert reader.getframerate() == RATE
        assert reader.getnframes() == audio.frame_count
        assert reader.getsampwidth() == 2


def test_api_006_export_wav_accepts_keyword_arguments_and_24_bit(synth, tmp_path):
    audio = synth.synthesize_note("C4", 0.2, "plain")
    target = tmp_path / "do24.wav"

    synth.export_wav(audio=audio, path=target, bit_depth=24)

    with wave.open(str(target), "rb") as reader:
        assert reader.getsampwidth() == 3


def test_api_006_a_stereo_render_is_exported_as_two_channels(synth, tmp_path):
    audio = synth.render_composition(song(Track("t1", "plain", (event(),))), channels=2)

    synth.export_wav(audio, tmp_path / "stereo.wav")

    with wave.open(str(tmp_path / "stereo.wav"), "rb") as reader:
        assert reader.getnchannels() == 2


def test_api_006_the_exported_file_is_deterministic(synth, tmp_path):
    audio = synth.synthesize_note("C4", 0.3, "breathy", seed=4)

    synth.export_wav(audio, tmp_path / "a.wav")
    synth.export_wav(synth.synthesize_note("C4", 0.3, "breathy", seed=4), tmp_path / "b.wav")

    assert (tmp_path / "a.wav").read_bytes() == (tmp_path / "b.wav").read_bytes()


@pytest.mark.parametrize("bad", [12, 8, 32, "16", None, True])
def test_api_006_an_invalid_bit_depth_is_a_configuration_error(synth, tmp_path, bad):
    audio = synth.synthesize_note("C4", 0.2, "plain")

    with pytest.raises(ConfigurationError):
        synth.export_wav(audio, tmp_path / "x.wav", bit_depth=bad)

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("bad", [None, "audio", [0.1, 0.2], np.zeros(10), 5])
def test_api_006_a_non_buffer_is_an_audio_error(synth, tmp_path, bad):
    with pytest.raises(AudioError):
        synth.export_wav(bad, tmp_path / "x.wav")  # type: ignore[arg-type]

    assert list(tmp_path.iterdir()) == []


def test_api_006_an_invalid_path_is_an_audio_error(synth, tmp_path):
    audio = synth.synthesize_note("C4", 0.2, "plain")

    with pytest.raises(AudioError):
        synth.export_wav(audio, tmp_path / "missing" / "x.wav")
    with pytest.raises(AudioError):
        synth.export_wav(audio, tmp_path / "x.txt")
    with pytest.raises(AudioError):
        synth.export_wav(audio, None)  # type: ignore[arg-type]


def test_api_006_a_buffer_above_full_scale_is_rejected_not_clipped(synth, tmp_path):
    comp = song(*[Track(f"t{i}", "plain", (event(velocity=1.0),)) for i in range(12)])
    loud = synth.render_composition(comp, clipping="none")

    with pytest.raises(AudioError):
        synth.export_wav(loud, tmp_path / "loud.wav")

    assert list(tmp_path.iterdir()) == []


def test_api_006_the_whole_flow_uses_only_public_names(tmp_path):
    synth = SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5)
    audio = synth.render_file(FIXTURE)
    synth.export_wav(audio, tmp_path / "ascending.wav")

    with wave.open(str(tmp_path / "ascending.wav"), "rb") as reader:
        assert reader.getnframes() == audio.frame_count


# --- TC-API-007: error reporting (SRS-API-005) -------------------------------------------


@pytest.mark.parametrize("bad", [None, "x", [], {}, b"x", object(), True])
@pytest.mark.parametrize(
    "call",
    [
        lambda s, v: s.get_voice(v),
        lambda s, v: s.validate_note(v),
        lambda s, v: s.map_solfege(v),
        lambda s, v: s.synthesize_note(v, 0.5, "plain"),
        lambda s, v: s.synthesize_note("C4", v, "plain"),
        lambda s, v: s.synthesize_note("C4", 0.5, v),
        lambda s, v: s.synthesize_note("C4", 0.5, "plain", velocity=v),
        lambda s, v: s.synthesize_note("C4", 0.5, "plain", seed=v),
        lambda s, v: s.render_composition(v),
        lambda s, v: s.render_composition(song(Track("t", "plain", (event(),))), channels=v),
        lambda s, v: s.render_composition(song(Track("t", "plain", (event(),))), clipping=v),
        lambda s, v: s.render_file(v),
        lambda s, v: s.export_wav(v, "x.wav"),
    ],
)
def test_api_007_wrong_argument_types_raise_only_svs_errors(synth, call, bad):
    with pytest.raises(SVSError):
        call(synth, bad)


@pytest.mark.parametrize("bad", [-1, 2**32, 1.5, "0", None, True])
def test_api_007_an_invalid_seed_is_rejected_by_every_rendering_method(synth, bad):
    comp = song(Track("t", "plain", (event(),)))

    with pytest.raises(ConfigurationError):
        synth.render_composition(comp, seed=bad)
    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5).render_file(FIXTURE, seed=bad)


@pytest.mark.parametrize("bad", [0, 3, True, "2", None])
def test_api_007_invalid_channels_are_rejected_by_every_rendering_method(synth, bad):
    comp = song(Track("t", "plain", (event(),)))

    with pytest.raises(ConfigurationError):
        synth.render_composition(comp, channels=bad)
    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5).render_file(FIXTURE, channels=bad)


@pytest.mark.parametrize("bad", ["soft", "NORMALIZE", None, True])
def test_api_007_invalid_clipping_is_rejected_by_every_rendering_method(synth, bad):
    comp = song(Track("t", "plain", (event(),)))

    with pytest.raises(ConfigurationError):
        synth.render_composition(comp, clipping=bad)
    with pytest.raises(ConfigurationError):
        SolfegeVoiceSynthesizer(SHIPPED, RATE, 0.5).render_file(FIXTURE, clipping=bad)


@pytest.mark.parametrize("bad", ["x", None, [1], {}, 1.5, True])
def test_api_007_an_invalid_bit_depth_never_leaks_a_native_exception(synth, tmp_path, bad):
    audio = synth.synthesize_note("C4", 0.2, "plain")

    with pytest.raises(SVSError):
        synth.export_wav(audio, tmp_path / "x.wav", bit_depth=bad)


def test_api_007_messages_identify_the_problem(synth):
    with pytest.raises(InvalidNoteError, match="H4"):
        synth.validate_note("H4")
    with pytest.raises(VoiceNotFoundError, match="ghost"):
        synth.get_voice("ghost")
    with pytest.raises(InvalidDurationError, match="duration"):
        synth.synthesize_note("C4", -1, "plain")


def test_api_007_a_failed_call_leaves_the_instance_usable(synth):
    with pytest.raises(SVSError):
        synth.synthesize_note("H4", 0.5, "plain")

    assert synth.synthesize_note("C4", 0.2, "plain").frame_count > 0


def test_api_007_every_error_is_in_the_svs_error_tree(synth, tmp_path):
    failures = [
        lambda: synth.validate_note("x"),
        lambda: synth.get_voice("x"),
        lambda: synth.synthesize_note("C4", 0, "plain"),
        lambda: synth.render_file(tmp_path / "missing.json"),
        lambda: synth.render_composition(song()),
        lambda: synth.export_wav("x", tmp_path / "x.wav"),  # type: ignore[arg-type]
    ]

    for failure in failures:
        with pytest.raises(SVSError):
            failure()
