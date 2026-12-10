"""Unit tests for BreathinessProcessor (QA_TEST_PLAN section 11.7, TC-BREATH-001 to 004).

TDD status: GREEN. BreathinessProcessor is implemented in src/svs/dsp/breathiness.py and
all tests pass. (Contract approved 2026-12-10; see TDD section 21.2. Each `[DECISION n]`
below was a spec gap in TDD section 21.1 and is now approved.)

Scope: TC-BREATH-001 (disabled), 002 (blending), 003 (boundary values), 004
(deterministic noise). Requirement: SRS-EXP-005 (and SRS-SYN-005 / SRS-REL-003 for
determinism). Design: TDD section 21, TSD section 25, SAD 18.3, VPC_Spec section 3.1
(breathiness is the "mix ratio of filtered aspiration noise blended with the harmonic
vocal source", 0.0 to 1.0), CD section 1 (breathiness 0..1).

Approved interface (TDD 21.1 gives process(vocal_samples, amount, sample_rate)):

    svs.dsp.breathiness.BreathinessProcessor()
        process(samples, amount, sample_rate, seed=0) -> AudioBuffer

    samples      1-D array-like of finite numbers (a mono vocal signal)
    amount       finite number, 0.0 <= amount <= 1.0 (bool rejected)
    sample_rate  int from 1 to 192000
    seed         int, 0 <= seed < 2**32 (bool rejected)

  - [DECISION 1] Module svs.dsp.breathiness; the result is a mono AudioBuffer with
    exactly as many frames as the input, as FormantProcessor does. The `seed` keyword
    is an addition to the TDD 21.1 signature, needed by TC-BREATH-004. The processor is
    stateless and does not modify its input. There is no on/off flag: amount 0 is
    "disabled" (SAD 18.3 per-voice enabling is the caller's choice of amount).
  - [DECISION 2] Blend law (a cross-fade, matching the "mix ratio" wording of the VPC):
        output = (1 - amount) * samples + amount * noise
    where `noise` is unit noise scaled so that max|noise| equals max|samples| (the
    input's own peak). So output never exceeds the input's peak, whatever the amount;
    amount 1.0 replaces the signal with noise. Amount 0 returns the samples exactly.
    A silent input (peak 0) gives silence.
  - [DECISION 3] Noise: seeded white Gaussian noise shaped to a fixed aspiration band,
    low edge min(1000, high / 2) Hz and high edge min(8000, sample_rate / 2) Hz, so the
    band is never empty. If the input is so short that no frequency bin falls inside
    the band (for example a single frame), the noise is unshaped white noise instead,
    so the output is always finite. The tests pin band-limiting (at least 99.9 percent
    of the noise energy inside the band) for realistic lengths and that the noise is
    uncorrelated with the vocal, not the shaping method or the Gaussian distribution.
  - [DECISION 4] Determinism (SRS-SYN-005): always deterministic. The unit noise
    depends only on (seed, number of frames, sample_rate): not on the amount or the
    samples. So output(amount) = (1 - amount) * samples + amount * output(1.0) exactly
    (to 1e-12). Different seeds give different noise. Default seed 0. No promise that a
    shorter render is a prefix of a longer one.
  - [DECISION 5] Validation order: sample_rate, amount, seed, samples. Errors: an
    invalid sample_rate (non-int, bool, outside 1 to 192000) -> AudioError; an amount
    that is not a finite number in [0, 1] or is a bool (no clamping), or a seed that
    is not an int in range or is a bool -> ConfigurationError (the voice-profile
    rule, as for vibrato); samples that are not a non-empty 1-D array-like of finite
    numbers, or more than 2^25 frames (checked before any copy) -> AudioError.
    Validation happens even when amount is 0.

Tolerance: absolute 1e-12 for exact blend relations, 1e-9 for peak equality (QA
section 7.3). Spectral checks use an FFT of the whole output.
"""

import array
import math
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import AudioError, ConfigurationError
from svs.dsp.breathiness import BreathinessProcessor
from svs.synthesis.harmonics import HarmonicGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
EXACT = 1e-12


def tone(frequency=220.0, duration=0.5, rate=RATE, amplitude=0.8):
    t = np.arange(round(duration * rate)) / rate
    return amplitude * np.sin(2.0 * math.pi * frequency * t)


def vocal(rate=RATE, duration=0.5):
    return HarmonicGenerator().generate(220.0, duration, rate, [1.0, 0.7, 0.5, 0.3]).samples


def breathe(samples=None, amount=0.5, rate=RATE, seed=0):
    source = tone(rate=rate) if samples is None else samples
    return BreathinessProcessor().process(source, amount, rate, seed=seed)


def noise_of(samples, rate=RATE, seed=0):
    """The noise component, observed as the output at amount 1.0."""
    return breathe(samples, 1.0, rate, seed).samples


def band_edges(rate):
    high = min(8000.0, rate / 2)
    return min(1000.0, high / 2), high


def band_fraction(samples, rate):
    spectrum = np.abs(np.fft.rfft(samples)) ** 2
    frequencies = np.fft.rfftfreq(len(samples), 1.0 / rate)
    low, high = band_edges(rate)
    inside = spectrum[(frequencies >= low) & (frequencies <= high)].sum()
    return float(inside / spectrum.sum())


def band_power(samples, rate, low=1000.0, high=8000.0):
    spectrum = np.abs(np.fft.rfft(samples)) ** 2 / len(samples)
    frequencies = np.fft.rfftfreq(len(samples), 1.0 / rate)
    return float(spectrum[(frequencies >= low) & (frequencies <= high)].sum())


# --- result type and shape ---------------------------------------------------------------


def test_breath_returns_a_mono_audio_buffer_of_the_same_length():
    source = tone()

    result = breathe(source, 0.3)

    assert isinstance(result, AudioBuffer)
    assert result.channels == 1
    assert result.sample_rate == RATE
    assert result.frame_count == len(source)


@pytest.mark.parametrize("make", [list, tuple, np.array])
def test_breath_accepts_array_likes(make):
    source = tone(duration=0.05)

    result = BreathinessProcessor().process(make(source), 0.4, RATE)

    assert result.frame_count == len(source)


def test_breath_does_not_modify_its_input():
    source = tone()
    before = source.copy()

    breathe(source, 0.7)

    assert np.array_equal(source, before)


def test_breath_output_is_read_only():
    assert not breathe().samples.flags.writeable


# --- TC-BREATH-001: disabled -------------------------------------------------------------


@pytest.mark.parametrize("seed", [0, 1, 12345])
def test_breath_001_amount_zero_returns_the_samples_exactly(seed):
    source = vocal()

    result = breathe(source, 0.0, seed=seed)

    assert np.array_equal(result.samples, source)


def test_breath_001_amount_zero_adds_no_high_band_energy():
    source = tone(220.0)

    result = breathe(source, 0.0)

    assert band_power(result.samples, RATE) == pytest.approx(band_power(source, RATE), abs=1e-18)


def test_breath_001_amount_zero_still_validates_samples():
    with pytest.raises(AudioError):
        BreathinessProcessor().process([], 0.0, RATE)
    with pytest.raises(AudioError):
        BreathinessProcessor().process([0.1, math.nan], 0.0, RATE)


# --- TC-BREATH-002: blending -------------------------------------------------------------


@pytest.mark.parametrize("amount", [0.1, 0.25, 0.5, 0.75, 1.0])
def test_breath_002_output_is_finite(amount):
    assert np.all(np.isfinite(breathe(vocal(), amount).samples))


@pytest.mark.parametrize("amount", [0.0, 0.1, 0.5, 0.9, 1.0])
def test_breath_002_output_never_exceeds_the_input_peak(amount):
    source = vocal()

    result = breathe(source, amount)

    assert np.abs(result.samples).max() <= np.abs(source).max() + EXACT


def test_breath_002_amount_one_noise_peak_equals_the_input_peak():
    source = vocal()

    noise = noise_of(source)

    assert np.abs(noise).max() == pytest.approx(np.abs(source).max(), abs=1e-9)


@pytest.mark.parametrize("amount", [0.1, 0.3, 0.5, 0.8])
def test_breath_002_output_is_the_documented_blend(amount):
    source = vocal()
    noise = noise_of(source)

    result = breathe(source, amount)

    expected = (1.0 - amount) * source + amount * noise
    assert np.allclose(result.samples, expected, atol=EXACT, rtol=0.0)


def test_breath_002_noise_does_not_depend_on_the_amount():
    source = tone()
    noise = noise_of(source)

    for amount in (0.2, 0.6):
        blended = breathe(source, amount).samples
        assert np.allclose(blended - (1.0 - amount) * source, amount * noise, atol=EXACT, rtol=0.0)


def test_breath_002_noise_shape_does_not_depend_on_the_signal_level():
    quiet = noise_of(0.5 * tone())
    loud = noise_of(tone())

    assert np.allclose(quiet / np.abs(quiet).max(), loud / np.abs(loud).max(), atol=1e-9)


def test_breath_002_noise_scales_with_the_input_level():
    quiet = tone(amplitude=0.2)
    loud = tone(amplitude=0.8)

    assert np.abs(noise_of(loud)).max() == pytest.approx(
        4.0 * np.abs(noise_of(quiet)).max(), rel=1e-9
    )


def test_breath_002_high_band_energy_rises_with_the_amount():
    source = tone(220.0)
    powers = [band_power(breathe(source, a).samples, RATE) for a in (0.0, 0.1, 0.25, 0.5, 1.0)]

    assert powers[0] < 1e-12
    assert all(later > earlier for earlier, later in zip(powers, powers[1:], strict=False))


def test_breath_002_amount_one_replaces_the_signal_with_noise():
    source = tone(220.0)

    noise = noise_of(source)

    assert abs(np.corrcoef(source, noise)[0, 1]) < 0.1


def test_breath_002_fundamental_is_attenuated_by_one_minus_amount():
    source = tone(220.0, duration=1.0)
    bin_220 = 220  # 1 s of audio: one FFT bin per hertz

    clean = np.abs(np.fft.rfft(source))[bin_220]
    half = np.abs(np.fft.rfft(breathe(source, 0.5).samples))[bin_220]

    assert half == pytest.approx(0.5 * clean, rel=0.02)


def test_breath_002_silent_input_stays_silent():
    result = breathe(np.zeros(1000), 1.0)

    assert np.array_equal(result.samples, np.zeros(1000))


def test_breath_002_negative_valued_signal_is_scaled_by_its_absolute_peak():
    source = -np.abs(tone())

    result = breathe(source, 1.0)

    assert np.abs(result.samples).max() == pytest.approx(np.abs(source).max(), abs=1e-9)


@pytest.mark.parametrize("rate", [8000, 22050, 44100, 192000])
def test_breath_002_noise_lies_in_the_aspiration_band(rate):
    source = tone(220.0, duration=0.5, rate=rate)

    noise = noise_of(source, rate)

    assert band_fraction(noise, rate) >= 0.999


def test_breath_002_band_is_never_empty_at_a_low_sample_rate():
    rate = 1500  # Nyquist 750 Hz is below the nominal 1000 Hz low edge
    source = tone(100.0, duration=1.0, rate=rate)

    noise = noise_of(source, rate)

    assert np.all(np.isfinite(noise))
    assert np.abs(noise).max() == pytest.approx(np.abs(source).max(), abs=1e-9)
    assert band_fraction(noise, rate) >= 0.999


def test_breath_002_noise_is_not_tonal():
    noise = noise_of(tone(duration=1.0))
    spectrum = np.abs(np.fft.rfft(noise))
    frequencies = np.fft.rfftfreq(len(noise), 1.0 / RATE)
    inside = spectrum[(frequencies >= 1000.0) & (frequencies <= 8000.0)]

    assert inside.max() < 6.0 * inside.mean()


def test_breath_002_input_too_short_for_the_band_still_gives_finite_noise():
    for frames in (1, 2, 3, 8):
        result = BreathinessProcessor().process(np.full(frames, 0.5), 1.0, RATE)

        assert result.frame_count == frames
        assert np.all(np.isfinite(result.samples))
        assert np.abs(result.samples).max() == pytest.approx(0.5, abs=1e-9)


def test_breath_002_voice_profile_amounts_work_on_harmonic_output():
    registry = VoiceRegistry(SHIPPED_VOICES)
    for profile in registry.list():
        source = HarmonicGenerator().generate(220.0, 0.3, RATE, profile.harmonic_profile).samples

        result = BreathinessProcessor().process(source, profile.breathiness, RATE)

        assert np.all(np.isfinite(result.samples))
        assert np.abs(result.samples).max() <= np.abs(source).max() + EXACT


# --- TC-BREATH-003: boundary values ------------------------------------------------------


def test_breath_003_amounts_zero_and_one_accepted():
    assert breathe(amount=0.0).frame_count > 0
    assert breathe(amount=1.0).frame_count > 0


@pytest.mark.parametrize("amount", [1e-12, 0.5, 1.0 - 1e-12])
def test_breath_003_amounts_inside_the_range_accepted(amount):
    assert np.all(np.isfinite(breathe(amount=amount).samples))


@pytest.mark.parametrize(
    "bad",
    [-1e-12, -0.1, -1.0, 1.0 + 1e-12, 1.1, 2.0, 100.0, math.nan, math.inf, -math.inf]
    + ["0.5", None, True, False, [0.5], 10**400],
)
def test_breath_003_amount_outside_the_range_rejected_not_clamped(bad):
    with pytest.raises(ConfigurationError):
        breathe(amount=bad)


def test_breath_003_integer_amounts_zero_and_one_accepted():
    source = tone(duration=0.05)

    assert np.array_equal(BreathinessProcessor().process(source, 0, RATE).samples, source)
    assert BreathinessProcessor().process(source, 1, RATE).frame_count == len(source)


# --- TC-BREATH-004: deterministic noise --------------------------------------------------


def test_breath_004_same_seed_gives_identical_output():
    source = vocal()

    first = breathe(source, 0.4, seed=7).samples
    second = breathe(source, 0.4, seed=7).samples

    assert np.array_equal(first, second)


def test_breath_004_default_seed_is_zero_and_deterministic():
    source = vocal()

    default = BreathinessProcessor().process(source, 0.4, RATE).samples

    assert np.array_equal(default, breathe(source, 0.4, seed=0).samples)
    assert np.array_equal(default, BreathinessProcessor().process(source, 0.4, RATE).samples)


def test_breath_004_different_seeds_give_different_noise():
    source = vocal()

    first = noise_of(source, seed=1)
    second = noise_of(source, seed=2)

    assert not np.array_equal(first, second)
    assert abs(np.corrcoef(first, second)[0, 1]) < 0.1


def test_breath_004_separate_instances_agree():
    source = vocal()

    first = BreathinessProcessor().process(source, 0.6, RATE, seed=3).samples
    second = BreathinessProcessor().process(source, 0.6, RATE, seed=3).samples

    assert np.array_equal(first, second)


def test_breath_004_processor_keeps_no_state_between_calls():
    processor = BreathinessProcessor()
    source = vocal()
    first = processor.process(source, 0.5, RATE, seed=5).samples

    processor.process(tone(440.0), 1.0, RATE, seed=9)
    second = processor.process(source, 0.5, RATE, seed=5).samples

    assert np.array_equal(first, second)


def test_breath_004_noise_depends_only_on_seed_and_length():
    noise_a = noise_of(tone(220.0, amplitude=0.5))
    noise_b = noise_of(tone(330.0, amplitude=0.5))

    # Same peak, same length, same seed: the noise is the same whatever the signal.
    assert np.allclose(noise_a, noise_b, atol=1e-9)


@pytest.mark.parametrize("seed", [0, 1, 2**32 - 1])
def test_breath_004_seed_bounds_accepted(seed):
    assert breathe(seed=seed).frame_count > 0


@pytest.mark.parametrize("bad", [-1, 2**32, 10**30, 1.5, 3.0, "1", None, True, False, math.nan])
def test_breath_004_invalid_seed_rejected(bad):
    with pytest.raises(ConfigurationError):
        breathe(seed=bad)


# --- invalid sample rate and samples -----------------------------------------------------


@pytest.mark.parametrize(
    "bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan, 192001, 10**30]
)
def test_breath_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        BreathinessProcessor().process(tone(duration=0.05), 0.5, bad)  # type: ignore[arg-type]


def test_breath_maximum_sample_rate_accepted():
    source = tone(duration=0.01, rate=192000)

    assert BreathinessProcessor().process(source, 0.5, 192000).frame_count == len(source)


@pytest.mark.parametrize(
    "bad",
    [
        [],
        np.array([]),
        [[0.1, 0.2], [0.3, 0.4]],  # 2-D
        np.zeros((10, 2)),
        [0.1, math.nan],
        [0.1, math.inf],
        [0.1, -math.inf],
        ["a", "b"],
        [0.1, None],
        None,
        "abc",
        5.0,
    ],
)
def test_breath_invalid_samples_rejected(bad):
    with pytest.raises(AudioError):
        BreathinessProcessor().process(bad, 0.5, RATE)


def test_breath_validation_order_sample_rate_first():
    with pytest.raises(AudioError):
        BreathinessProcessor().process([], 2.0, 0)  # type: ignore[arg-type]


def test_breath_validation_order_amount_before_samples():
    with pytest.raises(ConfigurationError):
        BreathinessProcessor().process([], 2.0, RATE)


def test_breath_validation_order_seed_before_samples():
    with pytest.raises(ConfigurationError):
        BreathinessProcessor().process([], 0.5, RATE, seed=-1)


def test_breath_input_above_the_maximum_frame_count_rejected_before_copying():
    # A broadcast view holds no memory, so this checks the size is tested before any copy.
    too_long = np.broadcast_to(np.float64(0.0), (2**25 + 1,))

    with pytest.raises(AudioError):
        BreathinessProcessor().process(too_long, 0.5, RATE)


class _SizedWrapper:
    """A sized array-like that is neither a list, a tuple nor an ndarray."""

    def __init__(self, values):
        self._values = list(values)

    def __len__(self):
        return len(self._values)

    def __iter__(self):
        return iter(self._values)

    def __getitem__(self, index):
        return self._values[index]


@pytest.mark.parametrize("make", [list, tuple, _SizedWrapper, lambda v: array.array("d", v)])
def test_breath_oversized_sized_input_rejected_before_conversion(monkeypatch, make):
    monkeypatch.setattr("svs.dsp.breathiness.MAX_FRAMES", 100)

    def fail(*args, **kwargs):
        raise AssertionError("samples were converted before the frame-limit check")

    monkeypatch.setattr(np, "asarray", fail)

    with pytest.raises(AudioError):
        BreathinessProcessor().process(make([0.1] * 101), 0.5, RATE)


def test_breath_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.dsp.breathiness.MAX_FRAMES", 100)
    processor = BreathinessProcessor()

    assert processor.process(np.full(100, 0.1), 0.5, RATE).frame_count == 100
    assert processor.process(_SizedWrapper([0.1] * 100), 0.5, RATE).frame_count == 100
    with pytest.raises(AudioError):
        processor.process(np.full(101, 0.1), 0.5, RATE)
