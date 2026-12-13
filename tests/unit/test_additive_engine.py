"""Unit tests for AdditiveVocalSynthesisEngine (QA_TEST_PLAN section 11.3, TC-VOC-001 to 006).

TDD status: GREEN. The engine is implemented in src/svs/synthesis/base.py and
additive.py and all tests pass. The event models it uses are covered by
test_event_models.py.

INTERIM SCOPE (approved 2026-12-09, TDD section 16.1.1): these tests primarily cover the
engine's harmonic source: note frequency -> harmonic profile of the voice -> mono AudioBuffer.
The constant-pitch harmonic comparisons disable vibrato on copied profiles; vibrato rendering
is covered separately by TC-VIB-006 to 015. Formant processing, ADSR, breathiness and reverb
are applied by later pipeline stages. These tests therefore do NOT establish
SRS-SYN-003 (voice-like timbre) or SRS-SYN-004 (sustained vowels); the RTM marks them
Partial until the formant and envelope integration tests exist. When those stages
arrive this engine's output changes and these tests are revised with them (for
example TC-VOC-005's "no release tail").

Requirements covered now: SRS-SYN-001, SRS-SYN-002, SRS-SYN-005, SRS-VOICE-003,
SRS-MIDI-003, SRS-ERR-002. Design: TDD sections 16, 16.1.1 and 47.1.

Interface (approved by the Product Owner on 2026-12-09):

    svs.synthesis.base.VocalSynthesisEngine (ABC)
        synthesize(event: SingingEvent, voice_profile: VoiceProfile, sample_rate: int)
            -> AudioBuffer
    svs.synthesis.additive.AdditiveVocalSynthesisEngine(VocalSynthesisEngine)

    With vibrato disabled, the output is HarmonicGenerator().generate(note frequency,
    event duration, sample_rate, voice_profile.harmonic_profile) multiplied by the event
    velocity; otherwise the engine renders the vibrato frequency curve.

Approved decisions:
  - Modules per TDD 45.4 (base.py, additive.py). No constructor arguments, no state.
  - Pitch is musical_event.note.frequency; duration is musical_event.duration_seconds,
    so the buffer holds exactly that duration (frame count as HarmonicGenerator) and
    there is no release tail until ADSR exists (temporary). The phonetic event is not
    used for synthesis yet.
  - Velocity arrives normalized (0.0 to 1.0; the adapter converts MIDI velocity / 127)
    and is a linear gain on the output. Velocity 0 gives silence. TDD 48.2 shaping is
    deferred.
  - Range checking is the caller's job (SynthesisService, TDD 47.1, via
    VoiceRangeValidator): the engine synthesizes any note the sample rate can
    represent, whatever the voice's range.
  - Errors: a first argument that is not a SingingEvent, a second that is not a
    VoiceProfile, or event.voice_id differing from voice_profile.voice_id raises
    SynthesisError. An invalid sample_rate or a note at or above Nyquist raises
    AudioError; a duration above 600 s raises InvalidDurationError (as
    HarmonicGenerator). Negative durations and invalid velocities cannot reach the
    engine because MusicalEvent rejects them (TC-VOC-006); "unknown voice" is a
    VoiceRegistry lookup error (VoiceNotFoundError), not an engine error.

Tolerances: absolute 1e-9 for sample comparisons (QA section 7.3). Dominant-frequency
checks use the FFT bin width, 1 / duration_seconds. Harmonic-amplitude checks use
A3 (220 Hz, exactly on an FFT bin for a 1 s buffer).
"""

import dataclasses
import math
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import (
    AudioError,
    InvalidDurationError,
    SynthesisError,
    VoiceNotFoundError,
)
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.domain.singing_event import SingingEvent
from svs.phonetics.resolver import PhoneticResolver
from svs.solfege.mapper import FixedDoMapper
from svs.synthesis.additive import AdditiveVocalSynthesisEngine
from svs.synthesis.base import VocalSynthesisEngine
from svs.synthesis.harmonics import HarmonicGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
REGISTRY = VoiceRegistry(SHIPPED_VOICES)

NATURAL_SYLLABLES = [("C4", "Do"), ("D4", "Re"), ("E4", "Mi"), ("F4", "Fa"),
                     ("G4", "Sol"), ("A4", "La"), ("B4", "Ti")]  # fmt: skip


def make_event(note_name="C4", voice_id="alto", duration=1.0, velocity=1.0):
    note = NoteParser().parse(note_name)
    solfege = FixedDoMapper().map(note)
    phonetics = PhoneticResolver().resolve(solfege, duration)
    return SingingEvent(MusicalEvent(note, 0.0, duration, velocity), solfege, phonetics, voice_id)


def synthesize(note_name="C4", voice_id="alto", duration=1.0, velocity=1.0, rate=RATE):
    event = make_event(note_name, voice_id, duration, velocity)
    return AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get(voice_id), rate)


def dominant_frequency(buffer):
    # A Hann window limits scalloping loss, so a fundamental that falls between FFT bins
    # still outweighs a harmonic that falls exactly on one.
    spectrum = np.abs(np.fft.rfft(buffer.samples * np.hanning(len(buffer))))
    return int(spectrum.argmax()) * buffer.sample_rate / len(buffer)


def amplitudes(buffer, frequencies):
    spectrum = np.abs(np.fft.rfft(buffer.samples)) * 2.0 / len(buffer)
    return [float(spectrum[int(f)]) for f in frequencies]


# --- base class --------------------------------------------------------------------------


def test_base_class_cannot_be_instantiated():
    with pytest.raises(TypeError):
        VocalSynthesisEngine()  # type: ignore[abstract]


def test_subclass_without_synthesize_cannot_be_instantiated():
    class Incomplete(VocalSynthesisEngine):
        pass

    with pytest.raises(TypeError):
        Incomplete()  # type: ignore[abstract]


def test_additive_engine_is_a_vocal_synthesis_engine():
    assert isinstance(AdditiveVocalSynthesisEngine(), VocalSynthesisEngine)


# --- TC-VOC-001: single Solfege note -----------------------------------------------------


def test_voc_001_c4_alto_one_second_pipeline_produces_valid_audio():
    note = NoteParser().parse("C4")
    solfege = FixedDoMapper().map(note)
    phonetics = PhoneticResolver().resolve(solfege, 1.0)
    event = SingingEvent(MusicalEvent(note, 0.0, 1.0, 1.0), solfege, phonetics, "alto")

    buffer = AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("alto"), RATE)

    assert solfege.syllable == "Do"
    assert (phonetics.onset, phonetics.vowel) == ("d", "o")
    assert isinstance(buffer, AudioBuffer)
    assert buffer.channels == 1
    assert buffer.sample_rate == RATE
    assert buffer.frame_count == RATE
    assert buffer.duration_seconds == pytest.approx(1.0)
    assert np.all(np.isfinite(buffer.samples))
    assert buffer.peak > 0.0


def test_voc_001_output_pitch_is_the_note_frequency():
    buffer = synthesize("C4")

    assert abs(dominant_frequency(buffer) - 261.625565) <= 1.0


def test_voc_001_output_is_the_voices_harmonic_source():
    event = make_event("C4", "alto", 0.5, 1.0)
    # Vibrato is off: this case checks the harmonic source at a constant pitch (the vibrato
    # itself is covered by TC-VIB-010 to 015).
    profile = dataclasses.replace(REGISTRY.get("alto"), vibrato_enabled=False)

    buffer = AdditiveVocalSynthesisEngine().synthesize(event, profile, RATE)

    expected = HarmonicGenerator().generate(
        event.musical_event.note.frequency, 0.5, RATE, profile.harmonic_profile
    )
    assert np.allclose(buffer.samples, expected.samples, rtol=0.0, atol=1e-9)


# --- TC-VOC-002: all seven syllables -----------------------------------------------------


@pytest.mark.parametrize("note_name,syllable", NATURAL_SYLLABLES)
def test_voc_002_every_natural_note_synthesizes_with_its_syllable(note_name, syllable):
    event = make_event(note_name)
    buffer = AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("alto"), RATE)

    assert event.solfege.syllable == syllable
    assert event.phonetics.syllable == syllable
    assert np.all(np.isfinite(buffer.samples))
    assert buffer.peak > 0.0
    assert abs(dominant_frequency(buffer) - event.musical_event.note.frequency) <= 1.0


# --- TC-VOC-003: octave-dependent pitch --------------------------------------------------


def test_voc_003_c5_is_one_octave_above_c4():
    low = synthesize("C4", duration=2.0)
    high = synthesize("C5", duration=2.0)

    assert make_event("C4").solfege.syllable == make_event("C5").solfege.syllable == "Do"
    assert dominant_frequency(high) / dominant_frequency(low) == pytest.approx(2.0, abs=0.01)


# --- TC-VOC-004: voice profile application -----------------------------------------------


@pytest.mark.parametrize("voice_id", ["soprano", "alto", "tenor", "bass"])
def test_voc_004_harmonic_amplitudes_follow_the_selected_voice(voice_id):
    # Vibrato is off so each partial stays on one frequency bin (see TC-VIB-010 to 015).
    voice = dataclasses.replace(REGISTRY.get(voice_id), vibrato_enabled=False)
    buffer = AdditiveVocalSynthesisEngine().synthesize(make_event("A3", voice_id), voice, RATE)
    profile = voice.harmonic_profile

    measured = amplitudes(buffer, [220 * n for n in range(1, len(profile) + 1)])

    for weight, amplitude in zip(profile, measured, strict=True):
        assert amplitude == pytest.approx(weight / sum(profile), abs=1e-9)


def test_voc_004_different_voices_give_different_signals_for_the_same_note():
    alto = synthesize("A3", "alto")
    tenor = synthesize("A3", "tenor")

    assert not np.allclose(alto.samples, tenor.samples, rtol=0.0, atol=1e-6)


def test_voc_004_voice_selection_does_not_change_the_solfege_mapping():
    assert make_event("C4", "alto").solfege == make_event("C4", "tenor").solfege
    assert make_event("C4", "alto").phonetics == make_event("C4", "tenor").phonetics


# --- TC-VOC-005: duration control --------------------------------------------------------


@pytest.mark.parametrize("duration", [0.25, 1.0, 2.0, 3.5])
def test_voc_005_buffer_duration_matches_the_requested_duration(duration):
    buffer = synthesize("C4", duration=duration)

    assert buffer.frame_count == round(duration * RATE)
    assert buffer.duration_seconds == pytest.approx(duration, abs=1.0 / RATE)


def test_voc_005_two_seconds_is_twice_one_second():
    one = synthesize("C4", duration=1.0)
    two = synthesize("C4", duration=2.0)

    assert two.frame_count == 2 * one.frame_count


@pytest.mark.parametrize("rate", [8000, 22050, 44100, 48000, 96000])
def test_voc_005_sample_rate_is_honoured(rate):
    buffer = synthesize("C4", duration=0.5, rate=rate)

    assert buffer.sample_rate == rate
    assert buffer.frame_count == rate // 2


# --- velocity (SRS-MIDI-003) -------------------------------------------------------------


@pytest.mark.parametrize("velocity", [0.1, 0.5, 0.8, 1.0])
def test_velocity_scales_amplitude_linearly(velocity):
    full = synthesize("C4", duration=0.2, velocity=1.0)
    scaled = synthesize("C4", duration=0.2, velocity=velocity)

    assert np.allclose(scaled.samples, full.samples * velocity, rtol=0.0, atol=1e-9)
    assert scaled.peak == pytest.approx(full.peak * velocity, abs=1e-9)


def test_zero_velocity_gives_silence():
    buffer = synthesize("C4", duration=0.2, velocity=0.0)

    assert buffer.peak == 0.0
    assert len(buffer) == round(0.2 * RATE)


def test_output_never_exceeds_full_scale():
    for voice_id in ("soprano", "alto", "tenor", "bass"):
        assert synthesize("C4", voice_id).peak <= 1.0 + 1e-12


# --- range checking is not the engine's job ----------------------------------------------


def test_note_outside_the_voices_range_is_still_synthesized():
    # C6 is far above the bass range (E2-E4); range policy belongs to the caller.
    buffer = synthesize("C6", "bass", duration=0.2)

    assert np.all(np.isfinite(buffer.samples))
    assert buffer.peak > 0.0


# --- determinism and statelessness (SRS-SYN-005) -----------------------------------------


def test_identical_calls_are_bit_identical():
    engine = AdditiveVocalSynthesisEngine()
    event = make_event("G4", "soprano", 0.3, 0.7)
    profile = REGISTRY.get("soprano")

    first = engine.synthesize(event, profile, RATE)
    second = engine.synthesize(event, profile, RATE)

    assert np.array_equal(first.samples, second.samples)


def test_engine_keeps_no_state_between_calls():
    used = AdditiveVocalSynthesisEngine()
    used.synthesize(make_event("E4", "tenor", 0.3, 0.4), REGISTRY.get("tenor"), 8000)
    event = make_event("C4", "alto", 0.2, 1.0)
    profile = REGISTRY.get("alto")

    assert np.array_equal(
        used.synthesize(event, profile, RATE).samples,
        AdditiveVocalSynthesisEngine().synthesize(event, profile, RATE).samples,
    )


# --- TC-VOC-006: invalid synthesis parameters --------------------------------------------


@pytest.mark.parametrize("bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan])
def test_voc_006_invalid_sample_rate_rejected(bad):
    event = make_event()

    with pytest.raises(AudioError):
        AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("alto"), bad)  # type: ignore[arg-type]


def test_voc_006_note_at_or_above_nyquist_rejected():
    event = make_event("C4")  # 261.6 Hz

    with pytest.raises(AudioError):
        AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("alto"), 400)


def test_voc_006_duration_above_the_maximum_rejected():
    event = make_event("C4", duration=700.0)

    with pytest.raises(InvalidDurationError):
        AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("alto"), 8000)


@pytest.mark.parametrize("bad", ["C4", None, 60, {"note": "C4"}])
def test_voc_006_event_must_be_a_singing_event(bad):
    with pytest.raises(SynthesisError):
        AdditiveVocalSynthesisEngine().synthesize(bad, REGISTRY.get("alto"), RATE)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", ["alto", None, {"voice_id": "alto"}])
def test_voc_006_voice_profile_must_be_a_voice_profile(bad):
    with pytest.raises(SynthesisError):
        AdditiveVocalSynthesisEngine().synthesize(make_event(), bad, RATE)  # type: ignore[arg-type]


def test_voc_006_voice_profile_must_match_the_event_voice():
    event = make_event("C4", "alto")

    with pytest.raises(SynthesisError):
        AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("tenor"), RATE)


def test_voc_006_unknown_voice_is_a_registry_error_before_synthesis():
    with pytest.raises(VoiceNotFoundError):
        REGISTRY.get("castrato")


def test_voc_006_failed_call_does_not_corrupt_later_calls():
    engine = AdditiveVocalSynthesisEngine()
    event = make_event("C4", "alto", 0.1, 1.0)
    profile = REGISTRY.get("alto")
    baseline = engine.synthesize(event, profile, RATE).samples

    with pytest.raises(SynthesisError):
        engine.synthesize("C4", profile, RATE)  # type: ignore[arg-type]

    assert np.array_equal(engine.synthesize(event, profile, RATE).samples, baseline)


# --- maximum sample rate (approved 2026-12-09) -------------------------------------------


def test_maximum_sample_rate_accepted():
    buffer = synthesize("C4", duration=0.01, rate=192000)

    assert buffer.sample_rate == 192000


@pytest.mark.parametrize("rate", [192001, 10**9, 10**30])
def test_sample_rate_above_maximum_rejected(rate):
    with pytest.raises(AudioError):
        synthesize("C4", duration=0.01, rate=rate)


# --- maximum frame count (approved 2026-12-09) -------------------------------------------


def test_event_above_the_maximum_frame_count_rejected():
    event = make_event("C4", duration=600.0)

    with pytest.raises(InvalidDurationError):
        AdditiveVocalSynthesisEngine().synthesize(event, REGISTRY.get("alto"), 192000)
