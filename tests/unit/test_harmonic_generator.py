"""Unit tests for HarmonicGenerator (QA_TEST_PLAN section 11.2, TC-OSC-003 to TC-OSC-005).

TDD status: GREEN. HarmonicGenerator is implemented in
src/svs/synthesis/harmonics.py and all tests pass.

Scope: TC-OSC-003 (fundamental and harmonics at the expected multiples),
TC-OSC-004 (harmonic amplitudes follow the profile), TC-OSC-005 (high-frequency
harmonic safety). Requirements: SRS-SYN-001, SRS-SYN-002, SRS-SYN-005 (determinism),
TDD section 17.3, TSD section 20, VPC_Spec harmonic profiles, CD sections 5 to 6.

Interface (approved by the Product Owner on 2026-12-09; TDD section 17.3):

    svs.synthesis.harmonics.HarmonicGenerator()
        generate(frequency, duration_seconds, sample_rate, harmonic_profile) -> AudioBuffer

    harmonic_profile[n - 1] is the weight w_n of harmonic n (n = 1 is the fundamental),
    as in VoiceProfile.harmonic_profile. Harmonic n is retained only when
    n * frequency < sample_rate / 2. Sample i is:

        sum over retained n of  w_n * sin(2 * pi * n * frequency * i / sample_rate)
        -------------------------------------------------------------------------
                          sum of ALL weights in the profile

Approved decisions:
  - Signature as TDD 17.1 (sample_rate per call); mono AudioBuffer; all partials
    start at phase 0.
  - Normalization divides by the sum of the whole profile, so |sample| <= 1 (CD
    section 8), a partial's amplitude is w_n / sum(w), scaling the profile changes
    nothing, and the level of the retained partials does not change when higher
    partials are omitted near Nyquist.
  - Nyquist: partials at or above Nyquist are omitted, not aliased. A fundamental at
    or above Nyquist raises AudioError. If every retained weight is zero the output
    is silence.
  - Profile: a list or tuple of one or more finite numbers (no bool), each >= 0, with
    at least one > 0, else ConfigurationError. A zero weight is legal. (VoiceRegistry
    applies the same at-least-one-positive rule; see test_voice_profile_validation.)
  - Frequency, duration and sample-rate validation match SineOscillator:
    InvalidNoteError, InvalidDurationError (including above 600 s or zero frames),
    AudioError. Frame count is floor(duration * sample_rate + 0.5).

Tolerances: absolute 1e-9 for sample-formula comparisons (QA section 7.3). Spectrum
checks use whole-cycle events (frequency in whole Hz, duration 1 s) so each harmonic
falls exactly on an FFT bin; amplitudes are read as 2 * |X[k]| / frames with an
absolute tolerance of 1e-9.
"""

import math
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
)
from svs.synthesis.harmonics import HarmonicGenerator
from svs.synthesis.oscillator import SineOscillator
from svs.voices.registry import VoiceRegistry

RATE = 44100
PROFILE = [1.0, 0.6, 0.4, 0.25, 0.15]
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"

# CD section 6 (also the shipped config/voices/*.json files).
CD_PROFILES = {
    "soprano": [1.0, 0.75, 0.50, 0.30, 0.15],
    "alto": [1.0, 0.70, 0.45, 0.25, 0.10],
    "tenor": [1.0, 0.65, 0.40, 0.22, 0.08],
    "bass": [1.0, 0.60, 0.35, 0.15, 0.05],
}


def _expected(frequency, duration, rate, profile):
    frames = math.floor(duration * rate + 0.5)
    i = np.arange(frames, dtype=np.float64)
    total = np.zeros(frames)
    for n, weight in enumerate(profile, start=1):
        if n * frequency < rate / 2:
            total = total + weight * np.sin(2.0 * math.pi * n * frequency * i / rate)
    return total / sum(profile)


def _amplitudes(buffer, frequencies):
    """Amplitude of the sinusoid at each whole-Hz frequency (1 s whole-cycle buffer)."""
    spectrum = np.abs(np.fft.rfft(buffer.samples)) * 2.0 / len(buffer)
    return [float(spectrum[int(f)]) for f in frequencies]


# --- output shape ------------------------------------------------------------------------


def test_osc_003_returns_mono_audio_buffer_at_requested_rate():
    buffer = HarmonicGenerator().generate(440.0, 0.25, 48000, PROFILE)

    assert isinstance(buffer, AudioBuffer)
    assert buffer.channels == 1
    assert buffer.sample_rate == 48000
    assert buffer.samples.ndim == 1


@pytest.mark.parametrize(
    "rate,duration,frames",
    [
        (44100, 1.0, 44100),
        (44100, 0.5, 22050),
        (44100, 0.01, 441),
        (44100, 0.3, 13230),
        (48000, 1.0, 48000),
        (8000, 0.25, 2000),
    ],
)
def test_osc_003_frame_count_follows_duration_and_rate(rate, duration, frames):
    buffer = HarmonicGenerator().generate(200.0, duration, rate, PROFILE)

    assert buffer.frame_count == frames


@pytest.mark.parametrize("duration,frames", [(0.125, 1), (0.375, 2), (0.625, 3), (0.875, 4)])
def test_osc_003_half_frame_durations_round_up(duration, frames):
    buffer = HarmonicGenerator().generate(1.0, duration, 4, [1.0])

    assert buffer.frame_count == frames


@pytest.mark.parametrize("frequency", [20.0, 130.81, 261.63, 440.0, 880.0, 5000.0])
def test_osc_003_output_is_non_empty_and_finite(frequency):
    buffer = HarmonicGenerator().generate(frequency, 0.1, RATE, PROFILE)

    assert len(buffer) > 0
    assert np.all(np.isfinite(buffer.samples))


# --- TC-OSC-003: fundamental and harmonics at the expected multiples ----------------------


@pytest.mark.parametrize("frequency", [110, 261, 440])
def test_osc_003_fundamental_and_each_harmonic_are_present(frequency):
    buffer = HarmonicGenerator().generate(float(frequency), 1.0, RATE, PROFILE)

    amplitudes = _amplitudes(buffer, [frequency * n for n in range(1, len(PROFILE) + 1)])

    assert all(amplitude > 0.01 for amplitude in amplitudes)


def test_osc_003_fundamental_is_the_dominant_component():
    buffer = HarmonicGenerator().generate(440.0, 1.0, RATE, PROFILE)
    spectrum = np.abs(np.fft.rfft(buffer.samples))

    assert int(spectrum.argmax()) == 440


@pytest.mark.parametrize("frequency", [110, 261, 440])
def test_osc_003_no_energy_away_from_the_harmonics(frequency):
    buffer = HarmonicGenerator().generate(float(frequency), 1.0, RATE, PROFILE)
    power = np.abs(np.fft.rfft(buffer.samples)) ** 2
    harmonic_bins = [frequency * n for n in range(1, len(PROFILE) + 1)]

    stray = power.sum() - sum(power[k] for k in harmonic_bins)

    assert stray / power.sum() < 1e-12


@pytest.mark.parametrize(
    "frequency,duration,rate,profile",
    [
        (440.0, 0.5, 44100, PROFILE),
        (261.625565, 0.25, 44100, PROFILE),
        (110.0, 0.1, 48000, [1.0, 0.0, 0.5]),
        (440.0, 10.0, 44100, PROFILE),  # long event: no accumulated phase error
        (200.0, 0.1, 8000, [1.0, 0.8, 0.6, 0.4, 0.2]),
    ],
)
def test_osc_003_samples_follow_the_harmonic_formula(frequency, duration, rate, profile):
    buffer = HarmonicGenerator().generate(frequency, duration, rate, profile)

    expected = _expected(frequency, duration, rate, profile)
    assert np.allclose(buffer.samples, expected, rtol=0.0, atol=1e-9)


def test_osc_003_first_sample_is_zero():
    assert HarmonicGenerator().generate(440.0, 0.1, RATE, PROFILE).samples[0] == 0.0


# --- TC-OSC-004: amplitudes follow the configured profile --------------------------------


@pytest.mark.parametrize("profile", [PROFILE, *CD_PROFILES.values()])
def test_osc_004_harmonic_amplitudes_follow_profile(profile):
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, profile)

    measured = _amplitudes(buffer, [200 * n for n in range(1, len(profile) + 1)])

    total = sum(profile)
    for weight, amplitude in zip(profile, measured, strict=True):
        assert amplitude == pytest.approx(weight / total, abs=1e-9)


@pytest.mark.parametrize("profile", [PROFILE, *CD_PROFILES.values()])
def test_osc_004_harmonic_ratios_match_profile(profile):
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, profile)

    measured = _amplitudes(buffer, [200 * n for n in range(1, len(profile) + 1)])

    for weight, amplitude in zip(profile, measured, strict=True):
        assert amplitude / measured[0] == pytest.approx(weight / profile[0], abs=1e-9)


def test_osc_004_fundamental_need_not_be_the_largest_weight():
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, [0.5, 2.0, 1.0])

    first, second, third = _amplitudes(buffer, [200, 400, 600])

    assert second > third > first


def test_osc_004_zero_weight_removes_that_harmonic():
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, [1.0, 0.0, 0.5])

    first, second, third = _amplitudes(buffer, [200, 400, 600])

    assert second == pytest.approx(0.0, abs=1e-9)
    assert first == pytest.approx(1.0 / 1.5, abs=1e-9)
    assert third == pytest.approx(0.5 / 1.5, abs=1e-9)


def test_osc_004_single_weight_profile_is_a_full_scale_sine():
    harmonic = HarmonicGenerator().generate(440.0, 0.2, RATE, [0.5])
    sine = SineOscillator().generate(440.0, 0.2)

    assert np.allclose(harmonic.samples, sine.samples, rtol=0.0, atol=1e-9)


@pytest.mark.parametrize("scale", [0.001, 0.5, 3.0, 1000.0])
def test_osc_004_profile_scale_does_not_change_output(scale):
    generator = HarmonicGenerator()

    base = generator.generate(300.0, 0.1, RATE, PROFILE).samples
    scaled = generator.generate(300.0, 0.1, RATE, [w * scale for w in PROFILE]).samples

    assert np.allclose(base, scaled, rtol=0.0, atol=1e-9)


@pytest.mark.parametrize("profile", [PROFILE, *CD_PROFILES.values(), [1.0] * 12, [5.0, 5.0]])
@pytest.mark.parametrize("frequency", [100.0, 261.63, 440.0, 2000.0])
def test_osc_004_peak_never_exceeds_full_scale(profile, frequency):
    buffer = HarmonicGenerator().generate(frequency, 0.25, RATE, profile)

    assert buffer.peak <= 1.0 + 1e-12


@pytest.mark.parametrize("big", [1e100, 1e200, 1e308])
def test_osc_004_huge_finite_weights_match_their_ratios(big):
    generator = HarmonicGenerator()

    reference = generator.generate(300.0, 0.1, RATE, [1.0, 0.5, 0.25])
    huge = generator.generate(300.0, 0.1, RATE, [big, big * 0.5, big * 0.25])

    assert np.all(np.isfinite(huge.samples))
    assert np.allclose(huge.samples, reference.samples, rtol=0.0, atol=1e-9)


def test_osc_004_equal_maximum_weights_do_not_overflow():
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, [1e308, 1e308])

    first, second = _amplitudes(buffer, [200, 400])

    assert first == pytest.approx(0.5, abs=1e-9)
    assert second == pytest.approx(0.5, abs=1e-9)


def test_osc_004_tiny_and_huge_weights_together_keep_their_ratio():
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, [1e308, 1e-300])

    first, second = _amplitudes(buffer, [200, 400])

    assert first == pytest.approx(1.0, abs=1e-9)
    assert second == pytest.approx(0.0, abs=1e-9)


def test_osc_004_profile_accepts_list_and_tuple_equally():
    generator = HarmonicGenerator()

    from_list = generator.generate(440.0, 0.1, RATE, [1.0, 0.5, 0.25])
    from_tuple = generator.generate(440.0, 0.1, RATE, (1.0, 0.5, 0.25))

    assert np.array_equal(from_list.samples, from_tuple.samples)


def test_osc_004_integer_weights_accepted():
    buffer = HarmonicGenerator().generate(200.0, 1.0, RATE, [2, 1])

    first, second = _amplitudes(buffer, [200, 400])

    assert first == pytest.approx(2 / 3, abs=1e-9)
    assert second == pytest.approx(1 / 3, abs=1e-9)


def test_osc_004_profile_is_not_modified():
    profile = [1.0, 0.5, 0.25]

    HarmonicGenerator().generate(440.0, 0.1, RATE, profile)

    assert profile == [1.0, 0.5, 0.25]


@pytest.mark.parametrize("voice_id", sorted(CD_PROFILES))
def test_osc_004_shipped_voice_profiles_generate_valid_audio(voice_id):
    profile = VoiceRegistry(SHIPPED_VOICES).get(voice_id)

    buffer = HarmonicGenerator().generate(
        profile.minimum_frequency, 0.25, RATE, profile.harmonic_profile
    )

    assert np.all(np.isfinite(buffer.samples))
    assert buffer.peak <= 1.0 + 1e-12
    assert buffer.peak > 0.5


# --- TC-OSC-005: high-frequency harmonic safety ------------------------------------------


@pytest.mark.parametrize(
    "frequency,rate,kept",
    [
        (8000, 44100, 2),  # 3 * 8000 = 24000 is above Nyquist 22050
        (5000, 44100, 4),  # 5 * 5000 = 25000 is above Nyquist
        (11000, 44100, 2),  # 2 * 11000 = 22000 is just below 22050: kept
        (8000, 48000, 2),  # 3 * 8000 = 24000 is exactly Nyquist: omitted
        (3000, 8000, 1),  # 2 * 3000 = 6000 is above Nyquist 4000
    ],
)
def test_osc_005_harmonics_at_or_above_nyquist_are_omitted(frequency, rate, kept):
    profile = [1.0, 0.6, 0.4, 0.25, 0.15]
    buffer = HarmonicGenerator().generate(float(frequency), 1.0, rate, profile)

    expected = _expected(float(frequency), 1.0, rate, profile)

    assert np.allclose(buffer.samples, expected, rtol=0.0, atol=1e-9)
    retained = [n for n in range(1, len(profile) + 1) if n * frequency < rate / 2]
    assert len(retained) == kept


def test_osc_005_omitted_harmonics_leave_no_aliased_energy():
    # 3 * 8000 = 24000 Hz would alias to 44100 - 24000 = 20100 Hz at 44100.
    buffer = HarmonicGenerator().generate(8000.0, 1.0, RATE, PROFILE)
    spectrum = np.abs(np.fft.rfft(buffer.samples)) * 2.0 / len(buffer)

    assert spectrum[20100] == pytest.approx(0.0, abs=1e-9)
    assert spectrum[8000] == pytest.approx(1.0 / sum(PROFILE), abs=1e-9)
    assert spectrum[16000] == pytest.approx(0.6 / sum(PROFILE), abs=1e-9)


def test_osc_005_only_fundamental_remains_when_all_partials_are_above_nyquist():
    harmonic = HarmonicGenerator().generate(15000.0, 0.1, RATE, PROFILE)
    sine = SineOscillator().generate(15000.0, 0.1, amplitude=1.0 / sum(PROFILE))

    assert np.allclose(harmonic.samples, sine.samples, rtol=0.0, atol=1e-9)


@pytest.mark.parametrize("frequency", [100, 5000, 8000, 11000, 15000])
def test_osc_005_fundamental_level_does_not_change_when_partials_are_omitted(frequency):
    buffer = HarmonicGenerator().generate(float(frequency), 1.0, RATE, PROFILE)

    (fundamental,) = _amplitudes(buffer, [frequency])

    assert fundamental == pytest.approx(PROFILE[0] / sum(PROFILE), abs=1e-9)


@pytest.mark.parametrize("rate", [8000, 44100, 48000, 96000])
def test_osc_005_fundamental_just_below_nyquist_is_valid(rate):
    buffer = HarmonicGenerator().generate(rate / 2 - 1.0, 0.05, rate, PROFILE)

    assert np.all(np.isfinite(buffer.samples))
    assert buffer.peak <= 1.0 + 1e-12


def test_osc_005_long_profile_is_truncated_safely():
    profile = [1.0 / n for n in range(1, 201)]  # 200 harmonics, most above Nyquist
    buffer = HarmonicGenerator().generate(1000.0, 0.1, RATE, profile)

    expected = _expected(1000.0, 0.1, RATE, profile)
    assert np.all(np.isfinite(buffer.samples))
    assert buffer.peak <= 1.0 + 1e-12
    assert np.allclose(buffer.samples, expected, rtol=0.0, atol=1e-9)


def test_osc_005_all_retained_weights_zero_gives_silence():
    # Only the fundamental survives at 15000 Hz and its weight is zero.
    buffer = HarmonicGenerator().generate(15000.0, 0.05, RATE, [0.0, 1.0])

    assert buffer.peak == 0.0
    assert len(buffer) == 2205


@pytest.mark.parametrize("rate", [8000, 44100, 48000])
@pytest.mark.parametrize("offset", [0.0, 1.0, 1000.0])
def test_osc_005_fundamental_at_or_above_nyquist_rejected(rate, offset):
    with pytest.raises(AudioError):
        HarmonicGenerator().generate(rate / 2 + offset, 0.1, rate, PROFILE)


# --- determinism (SRS-SYN-005) -----------------------------------------------------------


def test_osc_identical_calls_are_bit_identical():
    generator = HarmonicGenerator()

    first = generator.generate(261.625565, 0.3, RATE, PROFILE)
    second = generator.generate(261.625565, 0.3, RATE, PROFILE)

    assert np.array_equal(first.samples, second.samples)


def test_osc_generate_keeps_no_state_between_calls():
    used = HarmonicGenerator()
    used.generate(1000.0, 0.2, 8000, [1.0, 0.3])
    used.generate(523.25, 0.1, 48000, PROFILE)

    fresh = HarmonicGenerator()

    assert np.array_equal(
        used.generate(440.0, 0.2, RATE, PROFILE).samples,
        fresh.generate(440.0, 0.2, RATE, PROFILE).samples,
    )


# --- frequency, duration and sample-rate validation --------------------------------------


@pytest.mark.parametrize("bad", [0, 0.0, -440.0, math.nan, math.inf, -math.inf])
def test_osc_nonpositive_or_nonfinite_frequency_rejected(bad):
    with pytest.raises(InvalidNoteError):
        HarmonicGenerator().generate(bad, 0.1, RATE, PROFILE)


@pytest.mark.parametrize("bad", ["440", None, True, False, [440.0], 10**400])
def test_osc_non_numeric_frequency_rejected(bad):
    with pytest.raises(InvalidNoteError):
        HarmonicGenerator().generate(bad, 0.1, RATE, PROFILE)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0, -1.0, math.nan, math.inf, -math.inf])
def test_osc_nonpositive_or_nonfinite_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        HarmonicGenerator().generate(440.0, bad, RATE, PROFILE)


@pytest.mark.parametrize("bad", ["1", None, True, False, [1.0], 10**400])
def test_osc_non_numeric_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        HarmonicGenerator().generate(440.0, bad, RATE, PROFILE)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [600.001, 3600.0, 1e12, 1e300, 1e308, 10**6])
def test_osc_duration_above_maximum_rejected(bad):
    with pytest.raises(InvalidDurationError):
        HarmonicGenerator().generate(440.0, bad, RATE, PROFILE)


def test_osc_duration_at_maximum_accepted():
    buffer = HarmonicGenerator().generate(440.0, 600.0, 8000, [1.0, 0.5])

    assert buffer.frame_count == 4_800_000


@pytest.mark.parametrize("duration", [1e-6, 1e-5])
def test_osc_duration_rounding_to_zero_frames_rejected(duration):
    with pytest.raises(InvalidDurationError):
        HarmonicGenerator().generate(440.0, duration, RATE, PROFILE)


@pytest.mark.parametrize("bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan])
def test_osc_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        HarmonicGenerator().generate(440.0, 0.1, bad, PROFILE)  # type: ignore[arg-type]


# --- harmonic profile validation ---------------------------------------------------------


@pytest.mark.parametrize(
    "bad",
    [
        [],
        (),
        [0.0],
        [0.0, 0.0, 0.0],
        [-0.1],
        [1.0, -0.5],
        [math.nan],
        [1.0, math.inf],
        [-math.inf],
        ["1.0"],
        [None],
        [True],
        [1.0, False],
        [10**400],
        [[1.0]],
        "1.0",
        None,
        1.0,
        {1: 1.0},
    ],
)
def test_osc_invalid_harmonic_profile_rejected(bad):
    with pytest.raises(ConfigurationError):
        HarmonicGenerator().generate(440.0, 0.1, RATE, bad)  # type: ignore[arg-type]


def test_osc_invalid_input_does_not_corrupt_later_calls():
    generator = HarmonicGenerator()
    baseline = generator.generate(440.0, 0.1, RATE, PROFILE).samples

    with pytest.raises(ConfigurationError):
        generator.generate(440.0, 0.1, RATE, [])

    assert np.array_equal(generator.generate(440.0, 0.1, RATE, PROFILE).samples, baseline)


# --- maximum sample rate (approved 2026-12-09) -------------------------------------------


def test_osc_maximum_sample_rate_accepted():
    buffer = HarmonicGenerator().generate(440.0, 0.01, 192000, PROFILE)

    assert buffer.sample_rate == 192000
    assert buffer.frame_count == 1920


@pytest.mark.parametrize("rate", [192001, 384000, 10**9, 10**30])
def test_osc_sample_rate_above_maximum_rejected(rate):
    with pytest.raises(AudioError):
        HarmonicGenerator().generate(440.0, 0.01, rate, PROFILE)


# --- maximum frame count (approved 2026-12-09) -------------------------------------------


@pytest.mark.parametrize("rate,duration", [(192000, 600.0), (192000, 175.0), (96000, 350.0)])
def test_osc_event_above_the_maximum_frame_count_rejected(rate, duration):
    # 2**25 = 33,554,432 frames; each of these is just above it. Rejected before allocating.
    with pytest.raises(InvalidDurationError):
        HarmonicGenerator().generate(440.0, duration, rate, PROFILE)


def test_osc_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.synthesis.harmonics.MAX_FRAMES", 100)
    generator = HarmonicGenerator()

    assert generator.generate(100.0, 0.1, 1000, PROFILE).frame_count == 100
    with pytest.raises(InvalidDurationError):
        generator.generate(100.0, 0.101, 1000, PROFILE)
