"""Unit tests for the offline renderer (QA_TEST_PLAN section 13.3, TC-RENDER-001 to 007).

TDD status: GREEN. The contract below (DECISIONS 1 to 8) was approved by the Product
Owner on 2026-12-10 and is recorded in TDD 27.3. Implementation:
svs.composition.models and svs.composition.renderer.

Scope: TC-RENDER-001 (single track), 002 (the scale C4 to C5), 003 (multiple tracks),
004 (empty composition), 005 (repeated rendering), 006 (error propagation), 007
(render_to_wav).
Requirements: SRS-CORE-001, SRS-API-004, SRS-COMP-003, SRS-CHOIR-001, SRS-SYN-005,
SRS-REL-001, SRS-REL-003. Design: TDD section 27, TSD section 34, SAD 22.

Scope boundary: JSON parsing, schema validation and beat-to-second scheduling
(TC-COMP-001 to 006, TC-SCHED-001 to 005) are separate milestones. The renderer takes
an in-memory Composition whose events are MusicalEvent objects already in seconds, the
canonical internal unit (TC-SCHED-004). Vibrato is not rendered yet: nothing consumes
the vibrato frequency curve (no phase-accumulating oscillator exists), so the
profile's vibrato settings are ignored and SRS-EXP-002 stays partial.

Interface:

    svs.composition.models.Track(track_id, voice_id, events)
    svs.composition.models.Composition(title, tempo_bpm, tracks)
    svs.composition.renderer.OfflineRenderer(voices, sample_rate=44100,
                                             reverb_decay_seconds=1.5, engine=None)
        render(composition, channels=1, clipping="normalize", seed=0) -> AudioBuffer
        render_to_wav(composition, path, bit_depth=16, channels=1,
                      clipping="normalize", seed=0) -> AudioBuffer

  - [DECISION 1] Models and layout. Track and Composition are frozen. Track needs a
    non-empty track_id and voice_id and a list or tuple of MusicalEvent; Composition
    needs a str title, a finite tempo_bpm above 0 (kept for the later scheduler; the
    renderer ignores it) and a list or tuple of Track with unique ids. Lists are stored
    as tuples. Violations raise ValidationError. Empty tracks or events are allowed at
    construction; emptiness is a render error.
  - [DECISION 2] Construction. `voices` is anything with get(voice_id) -> VoiceProfile,
    else ConfigurationError. sample_rate 1 to 192000 (AudioError); reverb_decay_seconds
    0.1 to 10 (ConfigurationError); `engine` is a VocalSynthesisEngine (default
    AdditiveVocalSynthesisEngine; ConfigurationError otherwise). render validates
    `seed` (int in [0, 2**32), ConfigurationError), `channels` and `clipping`.
  - [DECISION 3] Per-event chain: FixedDoMapper syllable; the voice's range policy
    applied to the note frequency (octave_shift and pitch_clamp change the pitch the
    engine receives); phonetic event for the event duration; engine synthesis;
    FormantProcessor; EnvelopeGenerator from the voice's ADSR; BreathinessProcessor.
    Events are processed in composition order, not sorted by start time.
  - [DECISION 4] Per track: every voice is looked up first (VoiceNotFoundError before any
    synthesis). Events are placed at their start frame (round half up) and summed with
    no protection. If reverb_amount > 0, reverb_decay_seconds of silence is appended and
    ReverbEffect is applied, so the tail is not cut. A track with no events adds nothing.
  - [DECISION 5] Master: AudioMixer with the voice's pan, `channels` and `clipping`;
    default normalize. Output length is the longest track. No tracks, or no events in
    any track, raises ValidationError.
  - [DECISION 6] Seeds: each event's noise seed derives from `seed`, the track_id and
    the event index; the reverb seed from `seed` and the track_id. Identical notes at
    different times get different noise, a different `seed` changes it, and reordering
    tracks does not change any track's audio.
  - [DECISION 7] Errors keep their type; the message is prefixed with the track id (and
    "event N" for event-level errors). A non-Composition raises SynthesisError.
  - [DECISION 8] render_to_wav renders completely first, then writes with
    WavOutputAdapter and returns the buffer. Nothing is written if rendering fails.

Tolerance: exact equality for determinism; absolute 1e-9 for peaks and 1e-12 for exact
sums (QA section 7.3). Pitch is measured by autocorrelation within 1 percent. Listening
quality is a separate manual acceptance step.
"""

import dataclasses
import math
import wave
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.audio.mixer import AudioMixer, MixerTrack
from svs.composition.models import Composition, Track
from svs.composition.renderer import OfflineRenderer
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    SolfegeMappingError,
    SynthesisError,
    ValidationError,
    VoiceNotFoundError,
    VoiceRangeError,
)
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.synthesis.additive import AdditiveVocalSynthesisEngine
from svs.voices.registry import VoiceRegistry

RATE = 22050
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
REGISTRY = VoiceRegistry(SHIPPED_VOICES)
ALTO = REGISTRY.get("alto")
PLAIN = dataclasses.replace(
    ALTO, voice_id="plain", breathiness=0.0, reverb_amount=0.0, pan=0.0, range_policy="strict"
)
BREATHY = dataclasses.replace(PLAIN, voice_id="breathy", breathiness=0.25, pan=-0.3)
VERB = dataclasses.replace(PLAIN, voice_id="verb", breathiness=0.1, reverb_amount=0.4, pan=0.5)
SCALE = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
SYLLABLES = ["Do", "Re", "Mi", "Fa", "Sol", "La", "Ti", "Do"]
C4_HZ = 261.6256
G4_HZ = 391.9954


class Voices:
    """A stand-in voice source with get(voice_id)."""

    def __init__(self, *profiles):
        self._profiles = {profile.voice_id: profile for profile in profiles}

    def get(self, voice_id):
        if voice_id not in self._profiles:
            raise VoiceNotFoundError(f"Unknown voice {voice_id!r}")
        return self._profiles[voice_id]


def event(note="C4", start=0.0, duration=0.5, velocity=0.8):
    return MusicalEvent(NoteParser().parse(note), start, duration, velocity)


def track(track_id="t1", voice_id="plain", *events):
    return Track(track_id, voice_id, tuple(events))


def song(*tracks, title="Test", tempo=120.0):
    return Composition(title, tempo, tuple(tracks))


def one_note(voice_id="plain", note="C4", start=0.0, duration=0.5, velocity=0.8):
    return song(track("t1", voice_id, event(note, start, duration, velocity)))


def renderer(*profiles, **options):
    return OfflineRenderer(Voices(PLAIN, *profiles), RATE, **options)


def render(composition, *profiles, channels=1, clipping="normalize", seed=0, **options):
    return renderer(*profiles, **options).render(composition, channels, clipping, seed)


def fundamental(samples, rate=RATE):
    """Fundamental frequency from the autocorrelation of a harmonic segment."""
    x = samples - samples.mean()
    corr = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * len(x))) ** 2)[: len(x)]
    corr = corr / corr[0]
    low, high = int(rate / 1200), int(rate / 80)
    window = corr[low:high]
    peaks = [
        i
        for i in range(1, len(window) - 1)
        if window[i] >= window[i - 1] and window[i] > window[i + 1]
    ]
    top = max(window[i] for i in peaks)
    lag = low + min(i for i in peaks if window[i] >= 0.9 * top)
    a, b, c = corr[lag - 1], corr[lag], corr[lag + 1]
    return rate / (lag + 0.5 * (a - c) / (a - 2 * b + c))


def window(samples, start, begin=0.12, end=0.28):
    return samples[round((start + begin) * RATE) : round((start + end) * RATE)]


class Spy(AdditiveVocalSynthesisEngine):
    def __init__(self):
        self.calls = []

    def synthesize(self, event, voice_profile, sample_rate):
        self.calls.append((event, voice_profile, sample_rate))
        return super().synthesize(event, voice_profile, sample_rate)


def scale_composition(voice_id="plain"):
    return song(
        track("scale", voice_id, *[event(name, 0.5 * i, 0.5) for i, name in enumerate(SCALE)])
    )


def busy_composition():
    return song(
        track("a", "breathy", event("C4", 0.0, 0.5), event("E4", 0.4, 0.5), event("G4", 0.9, 0.5)),
        track("b", "verb", event("C4", 0.0, 1.0, 0.5)),
    )


def loud_tracks():
    return [track(f"t{i}", "plain", event("C4", 0.0, 0.5, 1.0)) for i in range(4)]


# --- models ------------------------------------------------------------------------------


def test_render_models_are_frozen_and_store_tuples():
    first = event()
    one = Track("t1", "plain", [first])
    comp = Composition("Song", 90, [one])

    assert one.events == (first,)
    assert comp.tracks == (one,)
    assert comp.tempo_bpm == 90.0
    with pytest.raises(AttributeError):
        one.track_id = "other"  # type: ignore[misc]
    with pytest.raises(AttributeError):
        comp.title = "other"  # type: ignore[misc]


def test_render_models_allow_empty_events_and_tracks():
    assert Track("t1", "plain", ()).events == ()
    assert Composition("Empty", 120, ()).tracks == ()


@pytest.mark.parametrize("bad", ["", "  ", None, 5, ["a"]])
def test_render_track_requires_a_track_id(bad):
    with pytest.raises(ValidationError):
        Track(bad, "plain", ())  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", ["", "  ", None, 5])
def test_render_track_requires_a_voice_id(bad):
    with pytest.raises(ValidationError):
        Track("t1", bad, ())  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, "C4", [1, 2], [event(), "C4"], event(), {"a": event()}])
def test_render_track_requires_musical_events(bad):
    with pytest.raises(ValidationError):
        Track("t1", "plain", bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, 5, ["Song"], b"Song"])
def test_render_composition_requires_a_title_string(bad):
    with pytest.raises(ValidationError):
        Composition(bad, 120, ())  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0, -1, -120.0, math.nan, math.inf, "120", None, True, False])
def test_render_composition_requires_a_positive_finite_tempo(bad):
    with pytest.raises(ValidationError):
        Composition("Song", bad, ())  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, "t1", track(), [track(), "t2"], {"a": track()}])
def test_render_composition_requires_tracks(bad):
    with pytest.raises(ValidationError):
        Composition("Song", 120, bad)  # type: ignore[arg-type]


def test_render_composition_track_ids_must_be_unique():
    with pytest.raises(ValidationError):
        Composition("Song", 120, (track("same"), track("same")))


# --- construction ------------------------------------------------------------------------


def test_render_default_options():
    result = OfflineRenderer(Voices(PLAIN)).render(one_note())

    assert result.sample_rate == 44100


@pytest.mark.parametrize("bad", [None, "voices", 5, object(), type("V", (), {"get": 5})()])
def test_render_voices_need_a_get_method(bad):
    with pytest.raises(ConfigurationError):
        OfflineRenderer(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0, -1, 44100.0, "44100", None, True, 192001, 10**30])
def test_render_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        OfflineRenderer(Voices(PLAIN), bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("decay", [0.1, 1.5, 10.0])
def test_render_reverb_decay_bounds_accepted(decay):
    assert OfflineRenderer(Voices(PLAIN), RATE, decay) is not None


@pytest.mark.parametrize("bad", [0.0, 0.0999, 10.001, -1.0, math.nan, math.inf, "1", None, True])
def test_render_invalid_reverb_decay_rejected(bad):
    with pytest.raises(ConfigurationError):
        OfflineRenderer(Voices(PLAIN), RATE, bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", ["engine", object(), 5, AdditiveVocalSynthesisEngine])
def test_render_invalid_engine_rejected(bad):
    with pytest.raises(ConfigurationError):
        OfflineRenderer(Voices(PLAIN), RATE, engine=bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [-1, 2**32, 1.5, "0", None, True, math.nan])
def test_render_invalid_seed_rejected(bad):
    with pytest.raises(ConfigurationError):
        renderer().render(one_note(), seed=bad)


@pytest.mark.parametrize("seed", [0, 1, 2**32 - 1])
def test_render_seed_bounds_accepted(seed):
    assert render(one_note(), seed=seed).frame_count > 0


@pytest.mark.parametrize("bad", [0, 3, True, "2", None])
def test_render_invalid_channels_rejected(bad):
    with pytest.raises(ConfigurationError):
        renderer().render(one_note(), channels=bad)


@pytest.mark.parametrize("bad", ["soft", "NORMALIZE", None, True])
def test_render_invalid_clipping_rejected(bad):
    with pytest.raises(ConfigurationError):
        renderer().render(one_note(), clipping=bad)


@pytest.mark.parametrize("bad", [None, "song", {"tracks": []}, track(), 5])
def test_render_non_composition_rejected(bad):
    with pytest.raises(SynthesisError):
        renderer().render(bad)  # type: ignore[arg-type]


# --- TC-RENDER-001: single track ---------------------------------------------------------


def test_render_001_single_note_returns_a_valid_buffer():
    result = render(one_note())

    assert isinstance(result, AudioBuffer)
    assert result.sample_rate == RATE
    assert result.channels == 1
    assert result.frame_count == round(0.5 * RATE)
    assert np.all(np.isfinite(result.samples))
    assert 0.0 < result.peak <= 1.0 + 1e-9


def test_render_001_output_duration_follows_the_last_event():
    comp = song(track("t1", "plain", event("C4", 0.0, 0.5), event("D4", 0.75, 0.5)))

    result = render(comp)

    assert result.frame_count == math.floor(1.25 * RATE + 0.5)
    assert result.duration_seconds == pytest.approx(1.25, abs=1.0 / RATE)


def test_render_001_events_appear_at_their_start_times_with_silence_between():
    comp = song(track("t1", "plain", event("C4", 0.0, 0.3), event("C4", 1.0, 0.3)))

    result = render(comp).samples

    assert np.abs(result[: round(0.3 * RATE)]).max() > 0.05
    assert np.abs(result[round(0.3 * RATE) : round(1.0 * RATE)]).max() == 0.0
    assert np.abs(result[round(1.0 * RATE) :]).max() > 0.05


def test_render_001_start_is_rounded_half_up_to_a_frame():
    comp = one_note(start=0.5 / RATE, duration=0.1)

    result = render(comp).samples

    assert result[0] == 0.0
    assert result.shape[0] == 1 + round(0.1 * RATE)


def test_render_001_the_event_has_an_adsr_envelope():
    result = render(one_note(duration=1.0)).samples

    edge = round(0.005 * RATE)
    middle = result[round(0.4 * RATE) : round(0.4 * RATE) + edge]
    level = np.sqrt(np.mean(middle**2))
    assert np.sqrt(np.mean(result[:edge] ** 2)) < 0.3 * level
    assert np.sqrt(np.mean(result[-edge:] ** 2)) < 0.3 * level


def test_render_001_velocity_scales_the_loudness():
    quiet = render(one_note(velocity=0.4)).samples
    loud = render(one_note(velocity=0.8)).samples

    assert np.allclose(loud, 2.0 * quiet, atol=1e-12)


def test_render_001_zero_velocity_is_silent():
    assert render(one_note(velocity=0.0)).peak == 0.0


def test_render_001_pitch_follows_the_note():
    for name, frequency in (("C4", C4_HZ), ("A3", 220.0), ("G4", G4_HZ), ("B4", 493.8833)):
        result = render(one_note(note=name))

        assert fundamental(window(result.samples, 0.0)) == pytest.approx(frequency, rel=0.01)


def test_render_001_formants_shape_the_vowel():
    do = render(one_note(note="C4")).samples
    other = render(one_note(note="D4")).samples

    assert do.shape == other.shape
    assert not np.allclose(do, other, atol=1e-3)


def test_render_001_breathiness_adds_high_band_noise_that_a_plain_voice_lacks():
    plain = render(one_note("plain"), BREATHY).samples
    noisy = render(one_note("breathy"), dataclasses.replace(BREATHY, breathiness=0.4)).samples

    def high_band(samples):
        spectrum = np.abs(np.fft.rfft(samples)) ** 2
        frequencies = np.fft.rfftfreq(len(samples), 1.0 / RATE)
        return spectrum[(frequencies >= 3000) & (frequencies <= 8000)].sum()

    assert high_band(noisy) > 10.0 * high_band(plain)


def test_render_001_overlapping_events_in_one_track_are_summed():
    twice = song(track("t1", "plain", event("C4", 0.0, 0.5, 0.3), event("C4", 0.0, 0.5, 0.3)))
    once = song(track("t1", "plain", event("C4", 0.0, 0.5, 0.3)))

    assert np.allclose(
        render(twice, clipping="none").samples,
        2.0 * render(once, clipping="none").samples,
        atol=1e-9,
    )


def test_render_001_identical_events_are_translations_of_each_other():
    comp = song(track("t1", "plain", event("C4", 0.0, 0.3), event("C4", 1.0, 0.3)))

    result = render(comp).samples

    size = round(0.3 * RATE)
    assert np.array_equal(result[:size], result[round(1.0 * RATE) : round(1.0 * RATE) + size])


def test_render_001_identical_events_get_different_breath_noise():
    comp = song(track("t1", "breathy", event("C4", 0.0, 0.3), event("C4", 1.0, 0.3)))

    result = render(comp, BREATHY).samples

    size = round(0.3 * RATE)
    assert not np.array_equal(result[:size], result[round(1.0 * RATE) : round(1.0 * RATE) + size])


def test_render_001_reverb_voice_is_longer_by_the_decay_and_has_a_tail():
    result = render(one_note("verb"), VERB, reverb_decay_seconds=1.0).samples

    assert len(result) == round(0.5 * RATE) + round(1.0 * RATE)
    assert np.sum(result[round(0.5 * RATE) :] ** 2) > 1e-6


def test_render_001_no_reverb_means_no_tail():
    assert render(one_note()).frame_count == round(0.5 * RATE)


def test_render_001_reverb_tail_length_is_configurable():
    short = render(one_note("verb"), VERB, reverb_decay_seconds=0.5)
    long = render(one_note("verb"), VERB, reverb_decay_seconds=2.0)

    assert long.frame_count - short.frame_count == round(1.5 * RATE)


def test_render_001_shipped_voices_render():
    shipped = OfflineRenderer(REGISTRY, RATE)
    for voice_id, note in {"soprano": "C5", "alto": "C4", "tenor": "C3", "bass": "C3"}.items():
        result = shipped.render(one_note(voice_id, note, duration=0.4))

        assert np.all(np.isfinite(result.samples))
        assert 0.0 < result.peak <= 1.0 + 1e-9


def test_render_001_a_note_outside_the_voice_range_follows_octave_shift():
    shifting = dataclasses.replace(PLAIN, voice_id="shift", range_policy="octave_shift")

    result = render(one_note("shift", "C6"), shifting)

    assert fundamental(window(result.samples, 0.0)) == pytest.approx(1046.5023 / 2, rel=0.01)


def test_render_001_a_note_outside_the_voice_range_follows_pitch_clamp():
    clamped = dataclasses.replace(PLAIN, voice_id="clamp", range_policy="pitch_clamp")

    result = render(one_note("clamp", "C6"), clamped)

    assert fundamental(window(result.samples, 0.0)) == pytest.approx(698.46, rel=0.01)


# --- engine observation ------------------------------------------------------------------


def test_render_engine_receives_each_singing_event_in_composition_order():
    spy = Spy()
    comp = song(
        track("a", "plain", event("C4", 0.5, 0.2), event("E4", 0.0, 0.3)),
        track("b", "plain", event("G4", 0.1, 0.4)),
    )

    renderer(engine=spy).render(comp)

    names = [call[0].musical_event.note.note_name for call in spy.calls]
    assert names == ["C4", "E4", "G4"]
    assert all(call[2] == RATE for call in spy.calls)
    assert all(call[1].voice_id == "plain" for call in spy.calls)


def test_render_engine_receives_the_event_timing_and_velocity():
    spy = Spy()

    renderer(engine=spy).render(one_note(note="D4", start=0.25, duration=0.6, velocity=0.35))

    musical = spy.calls[0][0].musical_event
    assert musical.start_time_seconds == 0.25
    assert musical.duration_seconds == 0.6
    assert musical.velocity == 0.35
    assert spy.calls[0][0].phonetics.duration_seconds == 0.6


def test_render_engine_receives_the_range_adjusted_frequency():
    spy = Spy()
    shifting = dataclasses.replace(PLAIN, voice_id="shift", range_policy="octave_shift")

    renderer(shifting, engine=spy).render(one_note("shift", "C6", duration=0.3))

    assert spy.calls[0][0].musical_event.note.frequency == pytest.approx(1046.5023 / 2, rel=1e-4)


# --- TC-RENDER-002: the scale ------------------------------------------------------------


def test_render_002_the_scale_is_sung_as_do_re_mi_fa_sol_la_ti_do():
    spy = Spy()

    renderer(engine=spy).render(scale_composition())

    assert [call[0].solfege.syllable for call in spy.calls] == SYLLABLES
    assert [call[0].phonetics.syllable for call in spy.calls] == SYLLABLES


def test_render_002_every_event_is_rendered_at_its_pitch():
    result = render(scale_composition()).samples

    expected = [C4_HZ, 293.6648, 329.6276, 349.2282, G4_HZ, 440.0, 493.8833, 523.2511]
    for index, frequency in enumerate(expected):
        assert fundamental(window(result, 0.5 * index)) == pytest.approx(frequency, rel=0.01)


def test_render_002_the_final_c5_is_an_octave_above_c4():
    result = render(scale_composition()).samples

    ratio = fundamental(window(result, 3.5)) / fundamental(window(result, 0.0))
    assert ratio == pytest.approx(2.0, rel=0.005)


def test_render_002_the_scale_has_the_expected_duration():
    assert render(scale_composition()).frame_count == round(4.0 * RATE)


def test_render_002_a_sharp_note_is_a_controlled_solfege_error():
    comp = song(track("t1", "plain", event("C4"), event("C#4", 1.0)))

    with pytest.raises(SolfegeMappingError, match="event 1"):
        render(comp)


# --- TC-RENDER-003: multiple tracks ------------------------------------------------------


def test_render_003_two_tracks_are_summed():
    first = track("a", "plain", event("C4", 0.0, 0.5, 0.2))
    second = track("b", "plain", event("G4", 0.25, 0.5, 0.2))

    a = render(song(first), clipping="none").samples
    b = render(song(second), clipping="none").samples
    both = render(song(first, second), clipping="none").samples

    expected = np.zeros(max(len(a), len(b)))
    expected[: len(a)] += a
    expected[: len(b)] += b
    assert np.allclose(both, expected, atol=1e-12)


def test_render_003_four_simultaneous_voices_are_all_present():
    voices = ["soprano", "alto", "tenor", "bass"]
    notes = ["C5", "C4", "C3", "C3"]
    comp = song(
        *[
            track(f"v{i}", voice, event(note, 0.0, 0.5, 0.2))
            for i, (voice, note) in enumerate(zip(voices, notes, strict=True))
        ]
    )

    result = OfflineRenderer(REGISTRY, RATE, 0.5).render(comp)

    assert result.frame_count >= round(0.5 * RATE)
    assert np.all(np.isfinite(result.samples))
    assert result.peak <= 1.0 + 1e-9


def test_render_003_each_track_uses_its_own_voice():
    sine = dataclasses.replace(PLAIN, voice_id="sine", harmonic_profile=(1.0,), pan=-1.0)
    rich = dataclasses.replace(
        PLAIN, voice_id="rich", harmonic_profile=(1.0, 1.0, 1.0, 1.0), pan=1.0
    )
    comp = song(
        track("left", "sine", event("C4", 0.0, 1.0, 0.5)),
        track("right", "rich", event("C4", 0.0, 1.0, 0.5)),
    )

    result = render(comp, sine, rich, channels=2).samples

    def harmonic_ratio(channel):
        spectrum = np.abs(np.fft.rfft(channel[:RATE]))
        return spectrum[round(2 * C4_HZ)] / spectrum[round(C4_HZ)]

    assert harmonic_ratio(result[:, 0]) < 0.05
    assert harmonic_ratio(result[:, 1]) > 0.3


def test_render_003_track_timing_is_preserved():
    comp = song(
        track("early", "plain", event("C4", 0.0, 0.4)),
        track("late", "plain", event("G4", 1.5, 0.4)),
    )

    result = render(comp).samples

    assert np.abs(result[round(0.4 * RATE) : round(1.5 * RATE)]).max() == 0.0
    assert np.abs(result[round(1.5 * RATE) :]).max() > 0.05
    assert len(result) == round(1.9 * RATE)


def test_render_003_the_voice_pan_places_a_track_in_stereo():
    left = dataclasses.replace(PLAIN, voice_id="left", pan=-1.0)

    result = render(one_note("left"), left, channels=2)

    assert result.channels == 2
    assert np.abs(result.samples[:, 0]).max() > 0.05
    assert np.abs(result.samples[:, 1]).max() == 0.0


def test_render_003_a_centred_voice_is_equal_in_both_channels():
    result = render(one_note(), channels=2).samples

    assert np.allclose(result[:, 0], result[:, 1], atol=1e-12)


def test_render_003_a_track_without_events_adds_nothing():
    with_empty = song(track("empty", "plain"), track("t1", "plain", event("C4", 0.0, 0.5)))
    alone = song(track("t1", "plain", event("C4", 0.0, 0.5)))

    assert np.array_equal(render(with_empty).samples, render(alone).samples)


def test_render_003_track_order_does_not_change_the_audio():
    a = track("a", "breathy", event("C4", 0.0, 0.5), event("E4", 0.6, 0.4))
    b = track("b", "plain", event("G4", 0.2, 0.5))

    forward = render(song(a, b), BREATHY).samples
    backward = render(song(b, a), BREATHY).samples

    assert np.allclose(forward, backward, atol=1e-12, rtol=0.0)


def test_render_003_loud_tracks_are_normalized_by_default():
    unprotected = render(song(*loud_tracks()), clipping="none")
    protected = render(song(*loud_tracks()))

    assert unprotected.peak > 1.0
    assert protected.peak == pytest.approx(1.0, abs=1e-9)
    assert np.allclose(protected.samples, unprotected.samples / unprotected.peak, atol=1e-12)


def test_render_003_hard_clip_clamps_the_master():
    assert render(song(*loud_tracks()), clipping="hard_clip").peak == 1.0


def test_render_003_stereo_mix_of_two_pans_has_both_sides():
    left = dataclasses.replace(PLAIN, voice_id="left", pan=-1.0)
    right = dataclasses.replace(PLAIN, voice_id="right", pan=1.0)
    comp = song(
        track("l", "left", event("C4", 0.0, 0.5, 0.4)),
        track("r", "right", event("G4", 0.0, 0.5, 0.4)),
    )

    result = render(comp, left, right, channels=2).samples

    assert fundamental(window(result[:, 0], 0.0)) == pytest.approx(C4_HZ, rel=0.01)
    assert fundamental(window(result[:, 1], 0.0)) == pytest.approx(G4_HZ, rel=0.01)


# --- TC-RENDER-004: empty composition ----------------------------------------------------


def test_render_004_a_composition_without_tracks_is_rejected():
    with pytest.raises(ValidationError):
        render(Composition("Empty", 120, ()))


def test_render_004_tracks_without_events_are_rejected():
    with pytest.raises(ValidationError):
        render(song(track("a", "plain"), track("b", "plain")))


def test_render_004_no_wav_file_is_created_for_an_empty_composition(tmp_path):
    with pytest.raises(ValidationError):
        renderer().render_to_wav(Composition("Empty", 120, ()), tmp_path / "empty.wav")

    assert list(tmp_path.iterdir()) == []


# --- TC-RENDER-005: repeated rendering ---------------------------------------------------


def test_render_005_rendering_twice_is_identical():
    first = render(busy_composition(), BREATHY, VERB, channels=2)
    second = render(busy_composition(), BREATHY, VERB, channels=2)

    assert np.array_equal(first.samples, second.samples)


def test_render_005_one_renderer_keeps_no_state_between_renders():
    shared = renderer(BREATHY, VERB)
    first = shared.render(busy_composition(), 2)
    shared.render(scale_composition(), 1, "hard_clip", 9)
    second = shared.render(busy_composition(), 2)

    assert np.array_equal(first.samples, second.samples)


def test_render_005_separate_renderers_agree():
    first = renderer(BREATHY, VERB).render(busy_composition())
    second = renderer(BREATHY, VERB).render(busy_composition())

    assert np.array_equal(first.samples, second.samples)


def test_render_005_a_different_seed_changes_the_noise():
    first = render(busy_composition(), BREATHY, VERB, seed=1).samples
    second = render(busy_composition(), BREATHY, VERB, seed=2).samples

    assert first.shape == second.shape
    assert not np.array_equal(first, second)


def test_render_005_the_seed_does_not_matter_without_noise():
    assert np.array_equal(render(one_note(), seed=1).samples, render(one_note(), seed=999).samples)


# --- TC-RENDER-006: error propagation ----------------------------------------------------


def test_render_006_an_unknown_voice_names_the_track_and_voice():
    with pytest.raises(VoiceNotFoundError, match="choir_1") as caught:
        render(song(track("choir_1", "ghost", event("C4"))))

    assert "ghost" in str(caught.value)


def test_render_006_voices_are_checked_before_any_synthesis():
    spy = Spy()
    comp = song(track("good", "plain", event("C4")), track("bad", "ghost", event("D4")))

    with pytest.raises(VoiceNotFoundError, match="bad"):
        renderer(engine=spy).render(comp)

    assert spy.calls == []


def test_render_006_an_unknown_voice_is_reported_even_for_an_empty_track():
    comp = song(track("good", "plain", event("C4")), track("bad", "ghost"))

    with pytest.raises(VoiceNotFoundError, match="bad"):
        render(comp)


def test_render_006_out_of_range_note_names_the_track_and_event():
    comp = song(track("t1", "plain", event("C4"), event("C6", 1.0)))

    with pytest.raises(VoiceRangeError, match="track 't1'") as caught:
        render(comp)

    assert "event 1" in str(caught.value)


def test_render_006_an_overlong_event_is_reported_with_its_track():
    with pytest.raises(InvalidDurationError, match="long"):
        render(song(track("long", "plain", event("C4", 0.0, 601.0))))


def test_render_006_a_failure_in_one_track_fails_the_render():
    comp = song(track("ok", "plain", event("C4")), track("bad", "plain", event("C#4")))

    with pytest.raises(SolfegeMappingError, match="bad"):
        render(comp)


def test_render_006_a_failing_render_to_wav_writes_nothing(tmp_path):
    comp = song(track("bad", "ghost", event("C4")))

    with pytest.raises(VoiceNotFoundError):
        renderer().render_to_wav(comp, tmp_path / "out.wav")

    assert list(tmp_path.iterdir()) == []


def test_render_006_an_unreasonably_long_composition_is_a_controlled_error():
    with pytest.raises(AudioError):
        render(one_note(start=10**6))


def test_render_006_the_timeline_is_checked_before_any_synthesis(monkeypatch):
    monkeypatch.setattr("svs.composition.renderer.MAX_FRAMES", 1000)
    spy = Spy()

    with pytest.raises(AudioError, match="track 't1'"):
        renderer(engine=spy).render(one_note())

    assert spy.calls == []


def test_render_006_the_timeline_check_includes_the_reverb_tail(monkeypatch):
    monkeypatch.setattr("svs.composition.renderer.MAX_FRAMES", 10_000)
    spy = Spy()

    assert renderer(engine=spy).render(one_note(duration=0.1)).frame_count == round(0.1 * RATE)
    spy.calls.clear()
    with pytest.raises(AudioError):
        renderer(VERB, engine=spy).render(one_note("verb", duration=0.1))

    assert spy.calls == []


@pytest.mark.parametrize(
    ("start", "duration"), [(1e308, 0.5), (0.0, 1e308), (1e300, 1e300), (0.0, 1e305)]
)
def test_render_006_extreme_finite_times_are_a_controlled_error(start, duration):
    spy = Spy()

    with pytest.raises(AudioError, match="track 't1'"):
        renderer(engine=spy).render(one_note(start=start, duration=duration))

    assert spy.calls == []


# --- render_to_wav -----------------------------------------------------------------------


def test_render_wav_writes_the_rendered_buffer(tmp_path):
    target = tmp_path / "scale.wav"

    result = renderer().render_to_wav(scale_composition(), target)

    assert isinstance(result, AudioBuffer)
    with wave.open(str(target), "rb") as reader:
        assert reader.getnchannels() == 1
        assert reader.getframerate() == RATE
        assert reader.getnframes() == result.frame_count
        assert reader.getsampwidth() == 2
    assert np.array_equal(result.samples, render(scale_composition()).samples)


@pytest.mark.parametrize(("depth", "width"), [(16, 2), (24, 3)])
def test_render_wav_bit_depth_and_stereo(tmp_path, depth, width):
    target = tmp_path / "stereo.wav"

    renderer().render_to_wav(scale_composition(), target, bit_depth=depth, channels=2)

    with wave.open(str(target), "rb") as reader:
        assert reader.getnchannels() == 2
        assert reader.getsampwidth() == width


def test_render_wav_output_is_deterministic(tmp_path):
    first, second = tmp_path / "a.wav", tmp_path / "b.wav"

    renderer(BREATHY, VERB).render_to_wav(busy_composition(), first, channels=2)
    renderer(BREATHY, VERB).render_to_wav(busy_composition(), second, channels=2)

    assert first.read_bytes() == second.read_bytes()


def test_render_wav_an_invalid_path_is_a_controlled_error(tmp_path):
    with pytest.raises(AudioError):
        renderer().render_to_wav(scale_composition(), tmp_path / "missing" / "scale.wav")
    with pytest.raises(AudioError):
        renderer().render_to_wav(scale_composition(), tmp_path / "scale.txt")


def test_render_wav_an_invalid_bit_depth_is_rejected_before_rendering(tmp_path):
    spy = Spy()

    with pytest.raises(ConfigurationError):
        renderer(engine=spy).render_to_wav(scale_composition(), tmp_path / "a.wav", bit_depth=12)

    assert spy.calls == []
    assert list(tmp_path.iterdir()) == []


def test_render_wav_a_master_above_full_scale_is_rejected(tmp_path):
    with pytest.raises(AudioError):
        renderer().render_to_wav(song(*loud_tracks()), tmp_path / "loud.wav", clipping="none")

    assert list(tmp_path.iterdir()) == []


def test_render_wav_overwrites_an_existing_file(tmp_path):
    target = tmp_path / "scale.wav"
    target.write_bytes(b"old")

    renderer().render_to_wav(scale_composition(), target)

    assert target.read_bytes()[:4] == b"RIFF"


# --- the mixer is the master stage -------------------------------------------------------


def test_render_master_is_the_mixer_output_of_the_track_buffers():
    first = track("a", "plain", event("C4", 0.0, 0.5, 0.2))
    second = track("b", "plain", event("E4", 0.1, 0.5, 0.2))
    a = render(song(first), clipping="none").samples
    b = render(song(second), clipping="none").samples

    expected = AudioMixer().mix(
        [MixerTrack(AudioBuffer(a, RATE)), MixerTrack(AudioBuffer(b, RATE))], clipping="none"
    )

    assert np.allclose(
        render(song(first, second), clipping="none").samples, expected.samples, atol=1e-12
    )
