"""Unit tests for VibratoProcessor (QA_TEST_PLAN section 11.6, TC-VIB-001 to TC-VIB-005).

TDD status: GREEN. VibratoProcessor is implemented in src/svs/dsp/vibrato.py and all
tests pass. (Contract approved 2026-12-09; see TDD section 20.4.)

Scope: TC-VIB-001 (disabled), 002 (rate), 003 (depth), 004 (delay), 005 (invalid
parameters). Requirement: SRS-EXP-002. Design: TDD section 20, TSD section 24, SAD
18.2, VPC_Spec section 3.1, CD section 1 (vibrato.rate_hz > 0, vibrato.depth a
dimensionless fraction of f0, 0.01 = 1 percent; Hz deviation is not allowed) and
CD formula f(t) = f0 * (1 + depth * sin(2 * pi * rate_hz * t)). QMP section 30
(rate, depth, delay, enable/disable, stable nominal pitch, smooth modulation).

Interface and decisions approved by the Product Owner on 2026-12-09 (TDD section 20.4):

    svs.dsp.vibrato.VibratoProcessor()
        generate_frequency_curve(base_frequency, duration_seconds, rate_hz, depth,
                                 sample_rate, delay_seconds=0.0, enabled=True)
            -> numpy.ndarray

    The result is a 1-D float64 array of the instantaneous frequency in Hz, one value
    per frame (frames = floor(duration_seconds * sample_rate + 0.5)), read-only.
    Sample i is at t = i / sample_rate and has the frequency:

        base_frequency * (1 + depth * sin(2 * pi * rate_hz * (t - delay_seconds)))
            for t >= delay_seconds, and base_frequency before that

  - Module svs.dsp.vibrato. The five TDD arguments keep their order; delay_seconds and
    enabled follow them. Stateless and deterministic (SRS-SYN-005). The result is a
    frequency curve only; making an oscillator consume it (a phase-accumulating
    oscillator) is a later step and is not tested here. These tests do not establish
    audible vibrato.
  - Delay: modulation is absent (exactly base_frequency) until delay_seconds and then
    starts at phase zero, so the curve is continuous, with no fade-in. A delay longer
    than the event gives a constant curve.
  - Disabled (enabled=False) gives a constant base_frequency curve, as does depth 0. A
    disabled vibrato still has its parameters validated (VPC section 8).
  - Depth is at least 0 and below 1.0 (a depth of 1 or more would drive the frequency
    to zero or below); the curve's highest frequency, base_frequency * (1 + depth),
    must be below Nyquist (reaching it exactly is rejected). The depth bound also
    applies to voice-profile loading (CD section 1, VPC section 8).
  - Errors: base_frequency non-numeric, bool, non-finite or not above zero ->
    InvalidNoteError; duration invalid, above 600 seconds, more than 2^25 frames, or
    rounding to zero frames -> InvalidDurationError; sample_rate invalid or above
    192000 -> AudioError, as is a curve reaching Nyquist; rate_hz not a finite number
    above zero or at or above sample_rate / 2, depth outside [0, 1), delay_seconds not a
    finite number >= 0, or enabled not a bool -> ConfigurationError.

Tolerance: absolute 1e-9 Hz for formula comparisons (QA section 7.3). Rate and depth
are measured from whole-cycle events (rate * duration an integer) with a spectrum at
bin resolution 1 / duration.
"""

import math
from pathlib import Path

import numpy as np
import pytest

from svs.domain.errors import (
    AudioError,
    ConfigurationError,
    InvalidDurationError,
    InvalidNoteError,
)
from svs.dsp.vibrato import VibratoProcessor
from svs.voices.registry import VoiceRegistry

RATE = 44100
F0 = 440.0
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"


def curve(
    base=F0, duration=4.0, rate_hz=5.0, depth=0.02, sample_rate=RATE, delay=0.0, enabled=True
):
    return VibratoProcessor().generate_frequency_curve(
        base, duration, rate_hz, depth, sample_rate, delay_seconds=delay, enabled=enabled
    )


def reference(base, duration, rate_hz, depth, sample_rate, delay=0.0):
    frames = math.floor(duration * sample_rate + 0.5)
    t = np.arange(frames) / sample_rate
    modulation = np.where(t >= delay, np.sin(2.0 * math.pi * rate_hz * (t - delay)), 0.0)
    return base * (1.0 + depth * modulation)


# --- output shape ------------------------------------------------------------------------


def test_vib_returns_a_read_only_float_array():
    result = curve()

    assert isinstance(result, np.ndarray)
    assert result.dtype == np.float64
    assert result.ndim == 1
    assert not result.flags.writeable
    with pytest.raises(ValueError):
        result[0] = 1.0


@pytest.mark.parametrize(
    "duration,sample_rate,frames",
    [(1.0, 44100, 44100), (0.5, 44100, 22050), (0.3, 44100, 13230), (2.0, 8000, 16000)],
)
def test_vib_length_follows_duration_and_rate(duration, sample_rate, frames):
    assert len(curve(duration=duration, sample_rate=sample_rate)) == frames


@pytest.mark.parametrize("duration,frames", [(0.125, 1), (0.375, 2), (0.625, 3), (0.875, 4)])
def test_vib_half_frame_durations_round_up(duration, frames):
    assert len(curve(base=1.0, duration=duration, sample_rate=4, depth=0.0, rate_hz=1.0)) == frames


def test_vib_curve_is_finite_and_positive():
    result = curve(depth=0.5)

    assert np.all(np.isfinite(result))
    assert result.min() > 0.0


# --- the curve itself --------------------------------------------------------------------


@pytest.mark.parametrize(
    "base,duration,rate_hz,depth,sample_rate,delay",
    [
        (440.0, 4.0, 5.0, 0.02, 44100, 0.0),
        (261.625565, 1.0, 5.8, 0.008, 44100, 0.0),
        (110.0, 2.0, 4.6, 0.015, 48000, 0.0),
        (440.0, 2.0, 5.0, 0.02, 44100, 0.5),  # delayed
        (440.0, 2.0, 5.0, 0.02, 44100, 0.5013),  # delay off the sample grid
        (440.0, 0.5, 5.0, 0.02, 44100, 3.0),  # delay longer than the event
        (200.0, 1.0, 7.3, 0.5, 8000, 0.1),
        (440.0, 60.0, 5.0, 0.02, 8000, 0.0),  # long event: no accumulated error
    ],
)
def test_vib_curve_follows_the_formula(base, duration, rate_hz, depth, sample_rate, delay):
    result = curve(base, duration, rate_hz, depth, sample_rate, delay)

    expected = reference(base, duration, rate_hz, depth, sample_rate, delay)
    assert np.allclose(result, expected, rtol=0.0, atol=1e-9)


def test_vib_curve_starts_at_the_base_frequency():
    assert curve()[0] == F0


def test_vib_mean_frequency_is_the_base_frequency():
    # Whole cycles (5 Hz for 4 s): the nominal pitch does not drift (QMP section 30).
    assert curve().mean() == pytest.approx(F0, abs=1e-6)


@pytest.mark.parametrize("base", [82.41, 261.625565, 440.0, 1000.0])
def test_vib_curve_is_proportional_to_the_base_frequency(base):
    assert np.allclose(curve(base) / base, curve(1.0), rtol=0.0, atol=1e-12)


def test_vib_modulation_is_smooth():
    result = curve(rate_hz=6.0, depth=0.05)
    largest_step = F0 * 0.05 * 2.0 * math.pi * 6.0 / RATE

    assert np.abs(np.diff(result)).max() <= largest_step + 1e-9


# --- TC-VIB-001: disabled ----------------------------------------------------------------


def test_vib_001_disabled_vibrato_is_a_constant_curve():
    result = curve(enabled=False)

    assert np.array_equal(result, np.full(4 * RATE, F0))


def test_vib_001_disabled_vibrato_matches_zero_depth():
    assert np.array_equal(curve(enabled=False), curve(depth=0.0))


def test_vib_001_disabled_vibrato_ignores_delay():
    assert np.array_equal(curve(enabled=False, delay=1.0), curve(enabled=False))


@pytest.mark.parametrize("bad", [-1.0, 0.0, math.nan, "5", None])
def test_vib_001_disabled_vibrato_still_validates_its_parameters(bad):
    with pytest.raises(ConfigurationError):
        curve(rate_hz=bad, enabled=False)


# --- TC-VIB-002: rate --------------------------------------------------------------------


@pytest.mark.parametrize("rate_hz", [4.5, 5.0, 5.5, 6.5])
def test_vib_002_modulation_rate_matches_the_configured_rate(rate_hz):
    result = curve(rate_hz=rate_hz, duration=4.0, depth=0.02)  # whole cycles at 0.5 Hz steps
    spectrum = np.abs(np.fft.rfft(result - result.mean()))
    measured = int(spectrum.argmax()) / 4.0  # bin spacing is 1 / duration

    assert measured == pytest.approx(rate_hz, abs=1.0 / 4.0)


def test_vib_002_modulation_amplitude_at_the_configured_rate_is_the_depth_in_hertz():
    result = curve(rate_hz=5.0, duration=4.0, depth=0.02)
    spectrum = np.abs(np.fft.rfft(result)) * 2.0 / len(result)

    assert spectrum[int(5.0 * 4.0)] == pytest.approx(F0 * 0.02, abs=1e-6)


def test_vib_002_cycle_count_matches_the_rate():
    result = curve(rate_hz=5.0, duration=2.0, depth=0.02)
    rising = np.flatnonzero((result[:-1] < F0) & (result[1:] >= F0))

    assert len(rising) in (9, 10)  # about 10 cycles, depending on the end of the last cycle


# --- TC-VIB-003: depth -------------------------------------------------------------------


@pytest.mark.parametrize("depth", [0.005, 0.01, 0.02, 0.05, 0.1])
def test_vib_003_peak_deviation_matches_the_depth(depth):
    result = curve(depth=depth, duration=4.0)

    assert result.max() == pytest.approx(F0 * (1.0 + depth), rel=1e-3)
    assert result.min() == pytest.approx(F0 * (1.0 - depth), rel=1e-3)


def test_vib_003_larger_depth_gives_larger_modulation():
    small = curve(depth=0.01)
    large = curve(depth=0.03)

    assert np.ptp(large) > np.ptp(small) > 0.0


def test_vib_003_zero_depth_gives_no_deviation():
    assert np.array_equal(curve(depth=0.0), np.full(4 * RATE, F0))


def test_vib_003_depth_is_a_fraction_of_the_base_frequency_not_hertz():
    low = curve(base=110.0, depth=0.02)
    high = curve(base=880.0, depth=0.02)

    assert np.ptp(high) / np.ptp(low) == pytest.approx(8.0, rel=1e-6)


@pytest.mark.parametrize("depth", [0, 1e-9, 0.5, 0.9, 0.999])
def test_vib_003_depth_bounds_accepted(depth):
    result = curve(depth=depth, base=100.0)

    assert np.all(np.isfinite(result))
    assert result.min() > 0.0


# --- TC-VIB-004: delay -------------------------------------------------------------------


def test_vib_004_no_modulation_during_the_delay():
    result = curve(duration=2.0, delay=0.5013)
    delay_frames = int(0.5013 * RATE)

    assert np.all(result[: delay_frames + 1] == F0)


def test_vib_004_modulation_begins_after_the_delay():
    result = curve(duration=2.0, delay=0.5013)
    after = result[int(0.5013 * RATE) + 1 :]

    assert np.ptp(after) > 0.0
    assert np.ptp(after) == pytest.approx(2.0 * F0 * 0.02, rel=1e-2)


def test_vib_004_modulation_starts_from_the_base_frequency_without_a_jump():
    result = curve(duration=2.0, delay=0.5013)
    start = int(0.5013 * RATE)

    assert abs(result[start + 1] - result[start]) <= F0 * 0.02 * 2.0 * math.pi * 5.0 / RATE + 1e-9


def test_vib_004_delay_shifts_the_modulation_in_time():
    delayed = curve(duration=2.0, delay=0.5)
    shifted = np.concatenate([np.full(int(0.5 * RATE), F0), curve(duration=1.5)])

    assert np.allclose(delayed, shifted, rtol=0.0, atol=1e-9)


def test_vib_004_delay_longer_than_the_event_gives_a_constant_curve():
    assert np.array_equal(curve(duration=0.5, delay=3.0), np.full(22050, F0))


def test_vib_004_zero_delay_modulates_from_the_start():
    result = curve(delay=0.0)

    assert result[1] != F0


# --- TC-VIB-005: invalid parameters ------------------------------------------------------


@pytest.mark.parametrize("bad", [0, 0.0, -5.0, math.nan, math.inf, -math.inf, "5", None, True])
def test_vib_005_invalid_rate_rejected(bad):
    with pytest.raises(ConfigurationError):
        curve(rate_hz=bad)


@pytest.mark.parametrize("sample_rate", [8000, 44100, 192000])
def test_vib_005_rate_at_or_above_modulation_nyquist_rejected(sample_rate):
    nyquist = sample_rate / 2
    for bad in (nyquist, nyquist + 1.0, nyquist * 2, 1e300, 1.7e308):
        with pytest.raises(ConfigurationError):
            curve(rate_hz=bad, sample_rate=sample_rate, duration=0.01)
        with pytest.raises(ConfigurationError):
            curve(rate_hz=bad, sample_rate=sample_rate, duration=0.01, enabled=False)


@pytest.mark.parametrize("sample_rate", [8000, 44100, 192000])
def test_vib_005_largest_accepted_rate_gives_finite_curve(sample_rate):
    rate = math.nextafter(sample_rate / 2, 0.0)

    result = curve(rate_hz=rate, sample_rate=sample_rate, duration=0.01, base=200.0)

    assert np.all(np.isfinite(result))
    assert np.all(result > 0.0)


def test_vib_005_rate_bound_scales_with_sample_rate():
    assert len(curve(rate_hz=3000.0, sample_rate=8000, duration=0.01)) == 80
    with pytest.raises(ConfigurationError):
        curve(rate_hz=5000.0, sample_rate=8000, duration=0.01)
    assert len(curve(rate_hz=5000.0, sample_rate=44100, duration=0.01)) == 441


@pytest.mark.parametrize(
    "bad", [-0.001, -1.0, 1.0, 1.5, 100.0, math.nan, math.inf, "0.01", None, True, 10**400]
)
def test_vib_005_invalid_depth_rejected(bad):
    with pytest.raises(ConfigurationError):
        curve(depth=bad)


@pytest.mark.parametrize("bad", [-0.001, -1.0, math.nan, math.inf, "0.5", None, True, 10**400])
def test_vib_005_invalid_delay_rejected(bad):
    with pytest.raises(ConfigurationError):
        curve(delay=bad)


@pytest.mark.parametrize("bad", [1, 0, "yes", None, 1.0])
def test_vib_005_enabled_must_be_a_bool(bad):
    with pytest.raises(ConfigurationError):
        curve(enabled=bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0, 0.0, -440.0, math.nan, math.inf, "440", None, True, 10**400])
def test_vib_005_invalid_base_frequency_rejected(bad):
    with pytest.raises(InvalidNoteError):
        curve(base=bad)


@pytest.mark.parametrize("bad", [0, -1.0, math.nan, math.inf, "1", None, True, 10**400])
def test_vib_005_invalid_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        curve(duration=bad)


@pytest.mark.parametrize("bad", [600.001, 3600.0, 1e12, 1e300, 1e308])
def test_vib_005_duration_above_maximum_rejected(bad):
    with pytest.raises(InvalidDurationError):
        curve(duration=bad)


def test_vib_005_duration_rounding_to_zero_frames_rejected():
    with pytest.raises(InvalidDurationError):
        curve(duration=1e-6)


@pytest.mark.parametrize("rate", [(192000, 600.0), (192000, 175.0), (96000, 350.0)])
def test_vib_005_event_above_the_maximum_frame_count_rejected(rate):
    sample_rate, duration = rate

    with pytest.raises(InvalidDurationError):
        curve(duration=duration, sample_rate=sample_rate)


def test_vib_005_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.dsp.vibrato.MAX_FRAMES", 100)

    assert len(curve(duration=0.1, sample_rate=1000, rate_hz=5.0, depth=0.0)) == 100
    with pytest.raises(InvalidDurationError):
        curve(duration=0.101, sample_rate=1000, rate_hz=5.0, depth=0.0)


@pytest.mark.parametrize(
    "bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan, 192001, 10**30]
)
def test_vib_005_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        curve(sample_rate=bad)  # type: ignore[arg-type]


def test_vib_005_maximum_sample_rate_accepted():
    assert len(curve(duration=0.01, sample_rate=192000)) == 1920


@pytest.mark.parametrize("sample_rate", [8000, 44100])
def test_vib_005_curve_reaching_nyquist_rejected(sample_rate):
    # The top of the curve is base * (1 + depth); at 1.0 + depth it must stay below Nyquist.
    with pytest.raises(AudioError):
        curve(base=sample_rate / 2 - 1.0, depth=0.01, sample_rate=sample_rate)


def test_vib_005_curve_exactly_at_nyquist_rejected():
    # base * (1 + depth) = 2000 * 1.5 = 3000.0 exactly, which is Nyquist at 6000 Hz.
    with pytest.raises(AudioError):
        curve(base=2000.0, depth=0.5, sample_rate=6000)


def test_vib_005_duration_at_the_maximum_accepted():
    # 600 s at 8000 Hz is 4.8 million frames, within the frame limit.
    result = curve(duration=600.0, sample_rate=8000, rate_hz=5.0, depth=0.02)

    assert len(result) == 4_800_000
    assert np.all(np.isfinite(result))


def test_vib_005_curve_just_below_nyquist_accepted():
    result = curve(base=1000.0, depth=0.01, sample_rate=2400)

    assert result.max() < 1200.0


def test_vib_005_invalid_input_does_not_corrupt_later_calls():
    processor = VibratoProcessor()
    baseline = processor.generate_frequency_curve(F0, 1.0, 5.0, 0.02, RATE)

    with pytest.raises(ConfigurationError):
        processor.generate_frequency_curve(F0, 1.0, -5.0, 0.02, RATE)

    assert np.array_equal(processor.generate_frequency_curve(F0, 1.0, 5.0, 0.02, RATE), baseline)


# --- determinism, statelessness, shipped profiles ----------------------------------------


def test_vib_identical_calls_are_bit_identical():
    processor = VibratoProcessor()

    first = processor.generate_frequency_curve(261.63, 2.0, 5.8, 0.008, RATE, delay_seconds=0.3)
    second = processor.generate_frequency_curve(261.63, 2.0, 5.8, 0.008, RATE, delay_seconds=0.3)

    assert np.array_equal(first, second)


def test_vib_processor_keeps_no_state_between_calls():
    used = VibratoProcessor()
    used.generate_frequency_curve(100.0, 0.3, 7.0, 0.4, 8000, delay_seconds=0.1)

    assert np.array_equal(
        used.generate_frequency_curve(F0, 1.0, 5.0, 0.02, RATE),
        VibratoProcessor().generate_frequency_curve(F0, 1.0, 5.0, 0.02, RATE),
    )


@pytest.mark.parametrize("voice_id", ["soprano", "alto", "tenor", "bass"])
def test_vib_shipped_voice_profiles_give_valid_curves(voice_id):
    profile = VoiceRegistry(SHIPPED_VOICES).get(voice_id)

    result = curve(
        base=261.625565,
        duration=2.0,
        rate_hz=profile.vibrato_rate_hz,
        depth=profile.vibrato_depth,
        enabled=profile.vibrato_enabled,
    )

    assert np.all(np.isfinite(result))
    assert np.ptp(result) == pytest.approx(2.0 * 261.625565 * profile.vibrato_depth, rel=1e-2)
