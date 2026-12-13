"""Tests for rendering vibrato: a phase-accumulating harmonic generator used by the engine.

Status: GREEN. The decisions below were approved by the Product Owner on 2026-12-13, with
two tests added after Grace's review (the 2^25-frame limit and the strict Nyquist boundary).
Requirements: SRS-EXP-002 (vibrato), SRS-SYN-005 (offline determinism), SRS-CORE-001.
QA cases: TC-VIB-006 to TC-VIB-015 (new; TC-VIB-001 to 005 cover the standalone curve).
TDD: sections 16.1.1, 17.3 and 20 (the curve "may be supplied to the oscillator").

``VibratoProcessor`` produces the frequency curve, and ``AdditiveVocalSynthesisEngine`` now
consumes it through ``HarmonicGenerator.generate_from_curve``. These tests verify the signal
integration; listening acceptance of the audible effect remains pending.

[DECISION 1] Where. ``AdditiveVocalSynthesisEngine`` builds the curve from the voice profile
    (``VibratoProcessor().generate_frequency_curve(note frequency, duration, vibrato_rate_hz,
    vibrato_depth, sample_rate, 0.0, vibrato_enabled)``) and renders it with a new
    ``HarmonicGenerator.generate_from_curve(frequency_curve, sample_rate, harmonic_profile)``.
    The renderer, the profile schema and the public API do not change. Alternative:
    modulate in the renderer (it would have to re-synthesize, so the engine is the right place).
[DECISION 2] Phase. Sample ``i`` uses the phase accumulated before its own increment:
    ``phase[i] = 2*pi*sum(curve[:i]) / sample_rate`` (so ``phase[0] = 0``) and partial ``n`` is
    ``sin(n * phase[i])``. For a constant curve this is the existing ``sin(2*pi*n*f*i/sr)``,
    so a voice without vibrato sounds the same as today. No delay and no fade-in (the profile
    has no delay field); modulation starts at phase zero, as in the Canonical Definitions.
[DECISION 3] Omitted partials. Partial ``n`` is kept only if ``n * max(curve) < sample_rate/2``
    (the highest instantaneous frequency, not the base), so no partial aliases during a sweep.
    The divisor stays the sum of every weight in the profile, so the peak is still at most 1.
[DECISION 4] Errors. ``generate_from_curve`` raises ``AudioError`` for a bad sample rate or a
    curve value at or above Nyquist; ``InvalidNoteError`` for a curve that is not a non-empty
    one-dimensional sequence of finite numbers above zero (booleans rejected);
    ``InvalidDurationError`` for an empty curve or one longer than 2^25 frames;
    ``ConfigurationError`` for a bad harmonic profile. A note whose vibrato peak reaches
    Nyquist therefore raises ``AudioError`` in the engine and, wrapped with the track and event
    prefix, in the renderer, although the same note without vibrato would render.
[DECISION 5] Existing tests. Five constant-pitch tests were adjusted to use copies of the
    shipped profiles with ``vibrato_enabled=False``: the TC-VOC-001 harmonic-source case and
    four TC-VOC-004 voice-profile cases in ``test_additive_engine.py``. They still verify
    harmonic weights with their original assertions; vibrato integration has dedicated cases
    below.
[DECISION 6] Everything else is out of scope: ``generate`` keeps its signature and behavior;
    there are no new voice parameters, no delay and no chirp. Listening acceptance of the
    effect stays pending, so SRS-EXP-002 stays Partial until it is done.
"""

from __future__ import annotations

import dataclasses
import math
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.composition.models import Composition, Track
from svs.composition.renderer import OfflineRenderer
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
    VoiceNotFoundError,
)
from svs.domain.musical_event import MusicalEvent
from svs.domain.note_parser import NoteParser
from svs.domain.singing_event import SingingEvent
from svs.dsp.vibrato import VibratoProcessor
from svs.phonetics.resolver import PhoneticResolver
from svs.solfege.mapper import FixedDoMapper
from svs.synthesis.additive import AdditiveVocalSynthesisEngine
from svs.synthesis.harmonics import HarmonicGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
ALTO = VoiceRegistry(SHIPPED_VOICES).get("alto")
WEIGHTS = (1.0, 0.7, 0.45, 0.25, 0.1)


def curve_for(base=440.0, seconds=1.0, rate_hz=5.0, depth=0.05, sample_rate=RATE, delay=0.0):
    return VibratoProcessor().generate_frequency_curve(
        base, seconds, rate_hz, depth, sample_rate, delay
    )


def reference(curve, weights, sample_rate):
    """Independent statement of decisions 2 and 3."""
    curve = np.asarray(curve, dtype=np.float64)
    phase = 2.0 * math.pi * (np.cumsum(curve) - curve) / sample_rate
    total = np.zeros(len(curve))
    for number, weight in enumerate(weights, start=1):
        if number * float(curve.max()) >= sample_rate / 2:
            break
        total += weight * np.sin(number * phase)
    return total / sum(weights)


def profile(**changes):
    return dataclasses.replace(ALTO, **changes)


def singing_event(note="A4", voice_id="alto", duration=1.0, velocity=1.0):
    parsed = NoteParser().parse(note)
    solfege = FixedDoMapper().map(parsed)
    phonetics = PhoneticResolver().resolve(solfege, duration)
    return SingingEvent(MusicalEvent(parsed, 0.0, duration, velocity), solfege, phonetics, voice_id)


def synthesize(voice, note="A4", duration=1.0, velocity=1.0, rate=RATE):
    event = singing_event(note, voice.voice_id, duration, velocity)
    return AdditiveVocalSynthesisEngine().synthesize(event, voice, rate)


def instantaneous_frequency(samples, sample_rate):
    """Instantaneous frequency of a single-partial signal (analytic signal via the FFT)."""
    spectrum = np.fft.fft(samples)
    gain = np.zeros(len(samples))
    gain[0] = 1.0
    gain[1 : (len(samples) + 1) // 2] = 2.0
    if len(samples) % 2 == 0:
        gain[len(samples) // 2] = 1.0
    analytic = np.fft.ifft(spectrum * gain)
    return np.diff(np.unwrap(np.angle(analytic))) * sample_rate / (2.0 * math.pi)


# --- TC-VIB-006 the phase-accumulating generator -----------------------------------------


@pytest.mark.parametrize("frequency", [110.0, 261.6256, 440.0, 1000.0])
def test_vib_006_a_constant_curve_matches_the_constant_frequency_generator(frequency):
    constant = np.full(RATE, frequency)
    from_curve = HarmonicGenerator().generate_from_curve(constant, RATE, WEIGHTS)
    legacy = HarmonicGenerator().generate(frequency, 1.0, RATE, WEIGHTS)
    assert isinstance(from_curve, AudioBuffer)
    assert from_curve.sample_rate == RATE
    np.testing.assert_allclose(from_curve.samples, legacy.samples, atol=1e-6)


def test_vib_006_the_output_is_mono_read_only_and_as_long_as_the_curve():
    curve = curve_for(seconds=0.5)
    buffer = HarmonicGenerator().generate_from_curve(curve, RATE, WEIGHTS)
    assert len(buffer) == len(curve) == 22050
    assert buffer.samples.ndim == 1
    assert not buffer.samples.flags.writeable


def test_vib_006_the_first_sample_is_zero_and_the_peak_never_exceeds_one():
    buffer = HarmonicGenerator().generate_from_curve(curve_for(depth=0.1), RATE, WEIGHTS)
    assert buffer.samples[0] == 0.0
    assert float(np.max(np.abs(buffer.samples))) <= 1.0 + 1e-12


def test_vib_006_a_plain_list_of_numbers_is_accepted():
    values = [440.0] * 4410
    buffer = HarmonicGenerator().generate_from_curve(values, RATE, WEIGHTS)
    assert len(buffer) == 4410


# --- TC-VIB-007 the phase rule ------------------------------------------------------------


@pytest.mark.parametrize(("base", "rate_hz", "depth"), [(440.0, 5.0, 0.05), (196.0, 6.5, 0.2),
                                                         (880.0, 4.5, 0.01)])  # fmt: skip
def test_vib_007_the_output_follows_the_accumulated_phase_of_the_curve(base, rate_hz, depth):
    curve = curve_for(base, 1.5, rate_hz, depth)
    buffer = HarmonicGenerator().generate_from_curve(curve, RATE, WEIGHTS)
    np.testing.assert_allclose(buffer.samples, reference(curve, WEIGHTS, RATE), atol=1e-9)


def test_vib_007_a_delayed_curve_is_constant_then_modulated():
    curve = curve_for(440.0, 1.0, 5.0, 0.1, delay=0.5)
    buffer = HarmonicGenerator().generate_from_curve(curve, RATE, WEIGHTS)
    np.testing.assert_allclose(buffer.samples, reference(curve, WEIGHTS, RATE), atol=1e-9)


# --- TC-VIB-008 aliasing during the sweep ------------------------------------------------


def test_vib_008_a_partial_is_dropped_when_the_sweep_would_push_it_past_nyquist():
    sample_rate = 8000
    weights = (1.0, 0.5, 0.3, 0.2)
    curve = curve_for(900.0, 1.0, 5.0, 0.2, sample_rate)  # peak 1080 Hz: 4 x 1080 = 4320 > 4000
    buffer = HarmonicGenerator().generate_from_curve(curve, sample_rate, weights)
    expected = reference(curve, weights, sample_rate)
    np.testing.assert_allclose(buffer.samples, expected, atol=1e-9)
    # The base frequency alone would keep the fourth partial (3600 < 4000): the rule is
    # decided by the peak, and the two answers differ.
    naive = np.zeros(len(curve))
    phase = 2.0 * math.pi * (np.cumsum(curve) - curve) / sample_rate
    for number, weight in enumerate(weights, start=1):
        naive += weight * np.sin(number * phase)
    assert not np.allclose(buffer.samples, naive / sum(weights), atol=1e-3)


# --- TC-VIB-009 input validation ---------------------------------------------------------


@pytest.mark.parametrize(
    "bad",
    [None, "440", 440.0, True, [[440.0] * 8], [440.0, float("nan")], [440.0, float("inf")],
     [440.0, 0.0], [440.0, -1.0], [440.0, True], [440.0, "x"], object()],
)  # fmt: skip
def test_vib_009_a_curve_that_is_not_finite_positive_numbers_raises_invalid_note(bad):
    with pytest.raises(InvalidNoteError):
        HarmonicGenerator().generate_from_curve(bad, RATE, WEIGHTS)


@pytest.mark.parametrize("empty", [[], np.array([], dtype=np.float64)])
def test_vib_009_an_empty_curve_raises_invalid_duration(empty):
    with pytest.raises(InvalidDurationError):
        HarmonicGenerator().generate_from_curve(empty, RATE, WEIGHTS)


def test_vib_009_a_curve_one_frame_over_the_limit_is_rejected_before_any_copy():
    # A broadcast view has 2^25 + 1 frames but holds one value, so no 268 MB array exists; the
    # frame limit must be checked before the curve is copied or converted.
    too_long = np.broadcast_to(np.float64(440.0), (2**25 + 1,))
    assert too_long.size == 2**25 + 1
    with pytest.raises(InvalidDurationError, match="33554433"):
        HarmonicGenerator().generate_from_curve(too_long, RATE, WEIGHTS)


def test_vib_009_the_frame_limit_is_two_to_the_25th_frames():
    from svs.audio.limits import MAX_FRAMES

    assert MAX_FRAMES == 2**25


def test_vib_009_the_highest_value_below_nyquist_is_accepted():
    sample_rate = 8000
    peak = float(np.nextafter(sample_rate / 2, 0.0))
    buffer = HarmonicGenerator().generate_from_curve([440.0, peak, 440.0], sample_rate, (1.0,))
    assert len(buffer) == 3
    assert np.all(np.isfinite(buffer.samples))
    assert float(np.max(np.abs(buffer.samples))) <= 1.0


@pytest.mark.parametrize("value", [RATE / 2, RATE / 2 + 1.0, 1e9])
def test_vib_009_a_curve_value_at_or_above_nyquist_raises_audio_error(value):
    with pytest.raises(AudioError):
        HarmonicGenerator().generate_from_curve([440.0, value], RATE, WEIGHTS)


@pytest.mark.parametrize("rate", [0, -1, 192001, 44100.0, True, None, "44100"])
def test_vib_009_a_bad_sample_rate_raises_audio_error(rate):
    with pytest.raises(AudioError):
        HarmonicGenerator().generate_from_curve([440.0] * 8, rate, WEIGHTS)


@pytest.mark.parametrize("weights", [(), (0.0, 0.0), (1.0, -0.5), (1.0, float("nan")), None, "1"])
def test_vib_009_a_bad_harmonic_profile_raises_configuration_error(weights):
    with pytest.raises(ConfigurationError):
        HarmonicGenerator().generate_from_curve([440.0] * 8, RATE, weights)


def test_vib_009_the_original_generate_method_is_unchanged():
    buffer = HarmonicGenerator().generate(440.0, 0.1, RATE, WEIGHTS)
    assert len(buffer) == 4410
    with pytest.raises(AudioError):
        HarmonicGenerator().generate(RATE / 2, 0.1, RATE, WEIGHTS)


# --- TC-VIB-010 the engine without vibrato -----------------------------------------------


@pytest.mark.parametrize("changes", [{"vibrato_enabled": False}, {"vibrato_depth": 0.0}])
def test_vib_010_without_vibrato_the_engine_output_is_the_constant_pitch_tone(changes):
    voice = profile(**changes)
    buffer = synthesize(voice, "A4", 1.0, 0.8)
    legacy = HarmonicGenerator().generate(440.0, 1.0, RATE, voice.harmonic_profile)
    np.testing.assert_allclose(buffer.samples, legacy.samples * 0.8, atol=1e-6)


# --- TC-VIB-011 the engine with vibrato --------------------------------------------------


def test_vib_011_enabled_vibrato_changes_the_signal_and_matches_the_curve_reference():
    voice = profile(vibrato_enabled=True, vibrato_rate_hz=5.0, vibrato_depth=0.05)
    modulated = synthesize(voice, "A4", 1.0, 1.0)
    steady = synthesize(profile(vibrato_enabled=False), "A4", 1.0, 1.0)
    assert float(np.max(np.abs(modulated.samples - steady.samples))) > 0.1
    curve = curve_for(440.0, 1.0, 5.0, 0.05)
    np.testing.assert_allclose(
        modulated.samples, reference(curve, voice.harmonic_profile, RATE), atol=1e-9
    )


def test_vib_011_the_engine_is_deterministic_with_vibrato():
    voice = profile(vibrato_depth=0.03)
    first, second = synthesize(voice, "E4", 0.75), synthesize(voice, "E4", 0.75)
    assert np.array_equal(first.samples, second.samples)


def test_vib_011_velocity_scales_the_modulated_signal():
    voice = profile(vibrato_depth=0.04)
    full, half = synthesize(voice, "G4", 0.5, 1.0), synthesize(voice, "G4", 0.5, 0.5)
    np.testing.assert_allclose(half.samples, full.samples * 0.5, atol=1e-12)


def test_vib_011_the_level_is_unchanged_by_vibrato():
    steady = synthesize(profile(vibrato_enabled=False), "A4", 2.0, 1.0)
    voice = profile(vibrato_enabled=True, vibrato_rate_hz=5.0, vibrato_depth=0.05)
    modulated = synthesize(voice, "A4", 2.0, 1.0)
    assert float(np.max(np.abs(modulated.samples))) <= 1.0 + 1e-12
    assert modulated.rms == pytest.approx(steady.rms, rel=0.02)


# --- TC-VIB-012 the pitch actually moves -------------------------------------------------


def test_vib_012_the_fundamental_swings_by_the_depth_at_the_vibrato_rate():
    f0, depth, rate_hz, seconds = 440.0, 0.05, 5.0, 3.0
    voice = profile(
        harmonic_profile=(1.0,),
        vibrato_enabled=True,
        vibrato_rate_hz=rate_hz,
        vibrato_depth=depth,
    )
    buffer = synthesize(voice, "A4", seconds)
    inst = instantaneous_frequency(buffer.samples, RATE)[2000:-2000]
    assert inst.max() == pytest.approx(f0 * (1 + depth), rel=0.01)
    assert inst.min() == pytest.approx(f0 * (1 - depth), rel=0.01)
    assert inst.mean() == pytest.approx(f0, rel=0.002)
    centered = inst - inst.mean()
    crossings = int(np.sum(np.diff(np.signbit(centered).astype(np.int8)) != 0))
    # Two zero crossings per cycle, over the trimmed span of the 3 s event.
    trimmed_seconds = len(inst) / RATE
    assert crossings == pytest.approx(2 * rate_hz * trimmed_seconds, abs=2)


def test_vib_012_without_vibrato_the_fundamental_is_steady():
    voice = profile(harmonic_profile=(1.0,), vibrato_enabled=False)
    inst = instantaneous_frequency(synthesize(voice, "A4", 1.0).samples, RATE)[2000:-2000]
    assert inst.max() - inst.min() < 0.5


# --- TC-VIB-013 limits of the engine -----------------------------------------------------


def test_vib_013_a_vibrato_peak_at_nyquist_raises_audio_error_though_the_note_alone_would_not():
    high = profile(minimum_frequency=100.0, maximum_frequency=3990.0)
    synthesize(dataclasses.replace(high, vibrato_enabled=False), "B7", 0.2, rate=8000)
    with pytest.raises(AudioError):
        synthesize(dataclasses.replace(high, vibrato_enabled=True, vibrato_depth=0.02),
                   "B7", 0.2, rate=8000)  # fmt: skip


# --- TC-VIB-014 the renderer -------------------------------------------------------------


class Voices:
    def __init__(self, *profiles):
        self._profiles = {p.voice_id: p for p in profiles}

    def get(self, voice_id):
        if voice_id not in self._profiles:
            raise VoiceNotFoundError(f"Unknown voice {voice_id!r}")
        return self._profiles[voice_id]


def plain(**changes):
    return dataclasses.replace(
        ALTO, voice_id="plain", breathiness=0.0, reverb_amount=0.0, pan=0.0, **changes
    )


def one_note(voice_id="plain", note="A4", duration=1.0):
    event = MusicalEvent(NoteParser().parse(note), 0.0, duration, 0.8)
    return Composition("Test", 120.0, (Track("t1", voice_id, (event,)),))


def test_vib_014_the_renderer_applies_the_voice_vibrato():
    steady = OfflineRenderer(Voices(plain(vibrato_enabled=False)), RATE)
    wobble = OfflineRenderer(Voices(plain(vibrato_enabled=True, vibrato_depth=0.05)), RATE)
    a, b = steady.render(one_note()), wobble.render(one_note())
    assert len(a) == len(b)
    assert float(np.max(np.abs(a.samples - b.samples))) > 0.01


def test_vib_014_a_rendered_voice_with_vibrato_is_deterministic():
    renderer = OfflineRenderer(Voices(plain(vibrato_depth=0.03)), RATE)
    first, second = renderer.render(one_note(), seed=7), renderer.render(one_note(), seed=7)
    assert np.array_equal(first.samples, second.samples)


def test_vib_014_the_nyquist_error_names_the_track_and_event():
    voice = plain(
        minimum_frequency=100.0, maximum_frequency=3990.0, vibrato_enabled=True,
        vibrato_depth=0.02,
    )  # fmt: skip
    renderer = OfflineRenderer(Voices(voice), 8000)
    with pytest.raises(AudioError, match=r"track 't1', event 0"):
        renderer.render(one_note("plain", "B7", 0.2))


# --- TC-VIB-015 the shipped voices -------------------------------------------------------


@pytest.mark.parametrize("voice_id", ["soprano", "alto", "tenor", "bass"])
def test_vib_015_every_shipped_voice_renders_its_own_vibrato_without_error(voice_id):
    registry = VoiceRegistry(SHIPPED_VOICES)
    voice = registry.get(voice_id)
    note = {"soprano": "A4", "alto": "A4", "tenor": "C4", "bass": "G3"}[voice_id]
    assert voice.minimum_frequency <= NoteParser().parse(note).frequency <= voice.maximum_frequency
    buffer = synthesize(voice, note, 0.5)
    steady = synthesize(dataclasses.replace(voice, vibrato_enabled=False), note, 0.5)
    assert float(np.max(np.abs(buffer.samples - steady.samples))) > 0.0
