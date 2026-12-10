"""Unit tests for SineOscillator (QA_TEST_PLAN section 11.2, TC-OSC-001 and TC-OSC-002).

TDD status: GREEN. SineOscillator is implemented in
src/svs/synthesis/oscillator.py and all tests pass.

Scope: TC-OSC-001 (fundamental frequency, phase, determinism, validation) and
TC-OSC-002 (amplitude). Harmonics (TC-OSC-003 to 005) belong to HarmonicGenerator
and are not covered here. Requirements: SRS-SYN-001, SRS-SYN-002 (fundamental
only), SRS-SYN-005 (determinism), TSD section 21, SAD 17.3.

Interface (approved by the Product Owner on 2026-12-09; TDD section 45.4.1):

    svs.synthesis.oscillator.SineOscillator(sample_rate=44100)
        sample_rate    read-only property; int from 1 to 192000 Hz (as AudioBuffer)
        generate(frequency, duration_seconds, amplitude=1.0, phase=0.0) -> AudioBuffer

    Sample n (n = 0 .. frames-1) is:
        amplitude * sin(2 * pi * frequency * n / sample_rate + phase)

Approved decisions:
  - generate() returns a mono AudioBuffer at the oscillator's sample rate.
  - frames = floor(duration_seconds * sample_rate + 0.5) (round half up). A duration
    that yields zero frames raises InvalidDurationError.
  - Each generate() call is one event with no state between calls; phase (radians,
    any finite value) is the phase of the first sample. Identical inputs give
    bit-identical output (SRS-SYN-005), and no phase error accumulates.
  - amplitude is in [0.0, 1.0]; zero is silence; values outside raise AudioError.
  - Errors: invalid frequency -> InvalidNoteError; frequency >= sample_rate / 2
    (Nyquist) -> AudioError; invalid duration -> InvalidDurationError; invalid
    amplitude or phase -> AudioError; invalid sample_rate -> AudioError.
    "Invalid" means non-numeric, bool or non-finite (and, for frequency and
    duration, not above zero).
  - Maximum duration is 600 seconds; a longer duration raises InvalidDurationError
    before any allocation (so 1e308, 1e300 and 1e12 raise it, not OverflowError,
    ValueError or MemoryError).
  - Tolerance for sample-formula comparisons is absolute 1e-9 (QA section 7.3).
    Dominant-frequency checks use the FFT bin width, 1 / duration_seconds.
"""

import math

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import AudioError, InvalidDurationError, InvalidNoteError
from svs.synthesis.oscillator import SineOscillator

RATE = 44100


def _expected(frequency, duration, rate=RATE, amplitude=1.0, phase=0.0):
    frames = math.floor(duration * rate + 0.5)
    n = np.arange(frames, dtype=np.float64)
    return amplitude * np.sin(2.0 * math.pi * frequency * n / rate + phase)


def _dominant_frequency(buffer):
    spectrum = np.abs(np.fft.rfft(buffer.samples))
    bin_index = int(spectrum.argmax())
    return bin_index * buffer.sample_rate / len(buffer)


# --- construction ------------------------------------------------------------------------


def test_osc_default_sample_rate_is_44100():
    assert SineOscillator().sample_rate == 44100


@pytest.mark.parametrize("rate", [8000, 22050, 44100, 48000, 96000])
def test_osc_sample_rate_is_stored(rate):
    assert SineOscillator(sample_rate=rate).sample_rate == rate


@pytest.mark.parametrize("bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan])
def test_osc_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        SineOscillator(sample_rate=bad)  # type: ignore[arg-type]


def test_osc_sample_rate_is_read_only():
    oscillator = SineOscillator()

    with pytest.raises(AttributeError):
        oscillator.sample_rate = 48000  # type: ignore[misc]


# --- output shape (TC-OSC-001: output is non-empty and finite) ---------------------------


def test_osc_001_returns_mono_audio_buffer_at_oscillator_rate():
    buffer = SineOscillator(sample_rate=48000).generate(440.0, 0.25)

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
        (44100, 0.0001, 4),
        (48000, 1.0, 48000),
        (8000, 0.25, 2000),
    ],
)
def test_osc_001_frame_count_follows_duration_and_rate(rate, duration, frames):
    buffer = SineOscillator(sample_rate=rate).generate(440.0, duration)

    assert buffer.frame_count == frames
    assert buffer.duration_seconds == pytest.approx(frames / rate)


@pytest.mark.parametrize(
    "duration,frames",
    [(0.125, 1), (0.375, 2), (0.625, 3), (0.875, 4)],
)
def test_osc_001_half_frame_durations_round_up(duration, frames):
    # At 4 Hz these are exactly 0.5, 1.5, 2.5 and 3.5 frames (exact in binary), so the
    # tie rule is deliberate: half up, not Python's ties-to-even (which gives 0, 2, 2, 4).
    buffer = SineOscillator(sample_rate=4).generate(1.0, duration)

    assert buffer.frame_count == frames


@pytest.mark.parametrize("frequency", [20.0, 261.625565, 440.0, 1000.0, 5000.0, 20000.0])
def test_osc_001_output_is_non_empty_and_finite(frequency):
    buffer = SineOscillator().generate(frequency, 0.1)

    assert len(buffer) > 0
    assert np.all(np.isfinite(buffer.samples))


# --- TC-OSC-001: dominant frequency ------------------------------------------------------


@pytest.mark.parametrize("frequency", [110.0, 261.625565, 440.0, 523.251131, 1000.0, 3000.0])
@pytest.mark.parametrize("duration", [1.0, 2.0])
def test_osc_001_dominant_frequency_matches_request(frequency, duration):
    buffer = SineOscillator().generate(frequency, duration)

    assert abs(_dominant_frequency(buffer) - frequency) <= 1.0 / duration


@pytest.mark.parametrize("rate", [8000, 22050, 48000, 96000])
def test_osc_001_dominant_frequency_at_other_sample_rates(rate):
    buffer = SineOscillator(sample_rate=rate).generate(440.0, 1.0)

    assert abs(_dominant_frequency(buffer) - 440.0) <= 1.0


def test_osc_001_signal_is_a_pure_sinusoid():
    buffer = SineOscillator().generate(440.0, 1.0)  # a whole number of cycles
    power = np.abs(np.fft.rfft(buffer.samples)) ** 2

    assert power[440] / power.sum() > 0.9999


def test_osc_001_integer_frequency_accepted():
    oscillator = SineOscillator()

    assert np.array_equal(
        oscillator.generate(440, 0.1).samples, oscillator.generate(440.0, 0.1).samples
    )


@pytest.mark.parametrize(
    "frequency,duration,amplitude,phase",
    [
        (440.0, 0.5, 1.0, 0.0),
        (261.625565, 0.25, 0.5, 0.0),
        (1000.0, 0.1, 0.8, 1.234),
        (440.0, 0.1, 1.0, -2.5),
        (440.0, 0.1, 1.0, 7.0),
        (440.0, 10.0, 1.0, 0.0),  # long event: no accumulated phase error
    ],
)
def test_osc_001_samples_follow_the_sine_formula(frequency, duration, amplitude, phase):
    buffer = SineOscillator().generate(frequency, duration, amplitude=amplitude, phase=phase)

    expected = _expected(frequency, duration, amplitude=amplitude, phase=phase)
    assert np.allclose(buffer.samples, expected, rtol=0.0, atol=1e-9)


# --- phase -------------------------------------------------------------------------------


def test_osc_default_phase_starts_at_zero():
    assert SineOscillator().generate(440.0, 0.1).samples[0] == 0.0


def test_osc_quarter_cycle_phase_starts_at_amplitude():
    buffer = SineOscillator().generate(440.0, 0.1, amplitude=0.6, phase=math.pi / 2)

    assert buffer.samples[0] == pytest.approx(0.6, abs=1e-9)


def test_osc_phase_offset_by_whole_cycle_is_equivalent():
    oscillator = SineOscillator()

    base = oscillator.generate(440.0, 0.1, phase=0.3).samples
    shifted = oscillator.generate(440.0, 0.1, phase=0.3 + 2 * math.pi).samples

    assert np.allclose(base, shifted, rtol=0.0, atol=1e-9)


@pytest.mark.parametrize("frequency", [100.0, 440.0, 3000.0, 15000.0])
def test_osc_001_no_discontinuities_within_an_event(frequency):
    amplitude = 0.9
    buffer = SineOscillator().generate(frequency, 0.5, amplitude=amplitude, phase=0.7)

    steps = np.abs(np.diff(buffer.samples))
    max_step = amplitude * 2.0 * math.pi * frequency / RATE

    assert steps.max() <= max_step + 1e-9


# --- TC-OSC-002: amplitude ---------------------------------------------------------------


@pytest.mark.parametrize("amplitude", [0.1, 0.25, 0.5, 0.9, 1.0])
def test_osc_002_peak_matches_configured_amplitude(amplitude):
    buffer = SineOscillator().generate(440.0, 1.0, amplitude=amplitude)

    assert buffer.peak == pytest.approx(amplitude, abs=1e-3)


@pytest.mark.parametrize("amplitude", [0.1, 0.5, 1.0])
def test_osc_002_rms_matches_sine_rms(amplitude):
    buffer = SineOscillator().generate(440.0, 1.0, amplitude=amplitude)

    assert buffer.rms == pytest.approx(amplitude / math.sqrt(2.0), abs=1e-3)


@pytest.mark.parametrize("amplitude", [0.0, 0.1, 0.5, 1.0])
@pytest.mark.parametrize("frequency", [100.0, 440.0, 20000.0])
def test_osc_002_output_never_exceeds_amplitude(amplitude, frequency):
    buffer = SineOscillator().generate(frequency, 0.25, amplitude=amplitude, phase=0.4)

    assert buffer.peak <= amplitude + 1e-12


def test_osc_002_default_amplitude_is_full_scale_without_overshoot():
    buffer = SineOscillator().generate(440.0, 1.0)

    assert buffer.peak <= 1.0
    assert buffer.peak == pytest.approx(1.0, abs=1e-3)


def test_osc_002_zero_amplitude_is_silence():
    buffer = SineOscillator().generate(440.0, 0.1, amplitude=0.0)

    assert buffer.peak == 0.0
    assert len(buffer) == 4410


def test_osc_002_amplitude_scales_linearly():
    oscillator = SineOscillator()

    full = oscillator.generate(440.0, 0.1).samples
    half = oscillator.generate(440.0, 0.1, amplitude=0.5).samples

    assert np.allclose(half, full * 0.5, rtol=0.0, atol=1e-12)


# --- determinism (SRS-SYN-005) -----------------------------------------------------------


def test_osc_identical_calls_are_bit_identical():
    oscillator = SineOscillator()

    first = oscillator.generate(261.625565, 0.3, amplitude=0.7, phase=0.2)
    second = oscillator.generate(261.625565, 0.3, amplitude=0.7, phase=0.2)

    assert np.array_equal(first.samples, second.samples)


def test_osc_separate_instances_agree():
    first = SineOscillator().generate(440.0, 0.2)
    second = SineOscillator().generate(440.0, 0.2)

    assert np.array_equal(first.samples, second.samples)


def test_osc_generate_keeps_no_state_between_calls():
    used = SineOscillator()
    used.generate(1000.0, 0.2, amplitude=0.3, phase=1.0)
    used.generate(523.25, 0.1)

    fresh = SineOscillator()

    assert np.array_equal(
        used.generate(440.0, 0.2).samples,
        fresh.generate(440.0, 0.2).samples,
    )


# --- frequency validation ----------------------------------------------------------------


@pytest.mark.parametrize("bad", [0, 0.0, -440.0, -1, math.nan, math.inf, -math.inf])
def test_osc_nonpositive_or_nonfinite_frequency_rejected(bad):
    with pytest.raises(InvalidNoteError):
        SineOscillator().generate(bad, 0.1)


@pytest.mark.parametrize("bad", ["440", None, True, False, [440.0], 10**400])
def test_osc_non_numeric_frequency_rejected(bad):
    with pytest.raises(InvalidNoteError):
        SineOscillator().generate(bad, 0.1)  # type: ignore[arg-type]


@pytest.mark.parametrize("rate", [8000, 44100, 48000])
@pytest.mark.parametrize("offset", [0.0, 1.0, 1000.0])
def test_osc_frequency_at_or_above_nyquist_rejected(rate, offset):
    with pytest.raises(AudioError):
        SineOscillator(sample_rate=rate).generate(rate / 2 + offset, 0.1)


@pytest.mark.parametrize("rate", [8000, 44100, 48000])
def test_osc_frequency_just_below_nyquist_accepted(rate):
    buffer = SineOscillator(sample_rate=rate).generate(rate / 2 - 1.0, 0.05)

    assert np.all(np.isfinite(buffer.samples))


def test_osc_very_low_frequency_accepted():
    buffer = SineOscillator().generate(0.5, 1.0)

    assert np.allclose(buffer.samples, _expected(0.5, 1.0), rtol=0.0, atol=1e-9)


# --- duration validation -----------------------------------------------------------------


@pytest.mark.parametrize("bad", [0, 0.0, -1.0, -0.001, math.nan, math.inf, -math.inf])
def test_osc_nonpositive_or_nonfinite_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        SineOscillator().generate(440.0, bad)


@pytest.mark.parametrize("bad", ["1", None, True, False, [1.0], 10**400])
def test_osc_non_numeric_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        SineOscillator().generate(440.0, bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("duration", [1e-6, 1e-5, 1e-5 + 1e-6])
def test_osc_duration_rounding_to_zero_frames_rejected(duration):
    # At 44100 Hz these are 0.0441, 0.441 and 0.4851 frames, all below half a frame.
    with pytest.raises(InvalidDurationError):
        SineOscillator().generate(440.0, duration)


@pytest.mark.parametrize("bad", [600.001, 601.0, 3600.0, 1e12, 1e300, 1e308, 10**6])
def test_osc_duration_above_maximum_rejected(bad):
    with pytest.raises(InvalidDurationError):
        SineOscillator().generate(440.0, bad)


def test_osc_duration_at_maximum_accepted():
    buffer = SineOscillator(sample_rate=8000).generate(440.0, 600.0)

    assert buffer.frame_count == 4_800_000


def test_osc_shortest_representable_duration_is_one_frame():
    buffer = SineOscillator().generate(440.0, 0.6 / RATE)

    assert buffer.frame_count == 1


# --- amplitude and phase validation ------------------------------------------------------


@pytest.mark.parametrize("bad", [-0.1, -1.0, 1.0001, 2.0, math.nan, math.inf, -math.inf])
def test_osc_out_of_range_amplitude_rejected(bad):
    with pytest.raises(AudioError):
        SineOscillator().generate(440.0, 0.1, amplitude=bad)


@pytest.mark.parametrize("bad", ["1", None, True, False, [0.5], 10**400])
def test_osc_non_numeric_amplitude_rejected(bad):
    with pytest.raises(AudioError):
        SineOscillator().generate(440.0, 0.1, amplitude=bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, "0", None, True, False, 10**400])
def test_osc_invalid_phase_rejected(bad):
    with pytest.raises(AudioError):
        SineOscillator().generate(440.0, 0.1, phase=bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("phase", [-100.0, -math.pi, 0, 1, 2 * math.pi, 1000.0])
def test_osc_any_finite_phase_accepted(phase):
    buffer = SineOscillator().generate(440.0, 0.05, phase=phase)

    assert np.all(np.isfinite(buffer.samples))


def test_osc_invalid_input_does_not_corrupt_later_calls():
    oscillator = SineOscillator()
    baseline = oscillator.generate(440.0, 0.1).samples

    with pytest.raises(InvalidNoteError):
        oscillator.generate(-1.0, 0.1)

    assert np.array_equal(oscillator.generate(440.0, 0.1).samples, baseline)


# --- maximum sample rate (approved 2026-12-09) -------------------------------------------


def test_osc_maximum_sample_rate_accepted():
    buffer = SineOscillator(sample_rate=192000).generate(440.0, 0.01)

    assert buffer.sample_rate == 192000
    assert buffer.frame_count == 1920


@pytest.mark.parametrize("rate", [192001, 384000, 10**9, 10**30])
def test_osc_sample_rate_above_maximum_rejected(rate):
    with pytest.raises(AudioError):
        SineOscillator(sample_rate=rate)


# --- maximum frame count (approved 2026-12-09) -------------------------------------------


@pytest.mark.parametrize("rate,duration", [(192000, 600.0), (192000, 175.0), (96000, 350.0)])
def test_osc_event_above_the_maximum_frame_count_rejected(rate, duration):
    # 2**25 = 33,554,432 frames; each of these is just above it. Rejected before allocating.
    with pytest.raises(InvalidDurationError):
        SineOscillator(sample_rate=rate).generate(440.0, duration)


def test_osc_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.synthesis.oscillator.MAX_FRAMES", 100)
    oscillator = SineOscillator(sample_rate=1000)

    assert oscillator.generate(100.0, 0.1).frame_count == 100
    with pytest.raises(InvalidDurationError):
        oscillator.generate(100.0, 0.101)
