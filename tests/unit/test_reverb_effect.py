"""Unit tests for the reverb effect (QA_TEST_PLAN section 12.1, TC-FX-001 to TC-FX-004).

TDD status: GREEN. The effects are implemented in src/svs/dsp/effects.py and
src/svs/dsp/reverb.py and all tests pass. (Contract approved 2026-12-10; see TDD section
22.2. Each `[DECISION n]` below was a spec gap in TDD section 22 and is now approved.)

Scope: TC-FX-001 (reverb processing), 002 (reverb disabled), 003 (effect parameter
validation), 004 (effect processing order). Requirement: SRS-EXP-003 ("configurable
reverb", at minimum a reverb amount). Design: TDD section 22, TSD section 26, SAD 18.4,
QMP section 32 (effects are configurable, testable, chainable, bypassable and stable at
boundary values), VPC_Spec section 3.1 (reverb_amount is the "wet/dry send level"),
CD section 1 (reverb_amount 0..1).

Approved interface (TDD 22.1 gives AudioEffect.process(samples, sample_rate)):

    svs.dsp.effects.AudioEffect          abstract base: process(samples, sample_rate)
    svs.dsp.effects.EffectChain(effects) an AudioEffect that applies effects in order
    svs.dsp.reverb.ReverbEffect(amount, decay_seconds=1.5, seed=0)
        process(samples, sample_rate) -> AudioBuffer

    amount         finite number, 0.0 <= amount <= 1.0 (bool rejected)
    decay_seconds  finite number, 0.1 <= decay_seconds <= 10.0 (the RT60 decay time)
    seed           int, 0 <= seed < 2**32 (bool rejected)
    samples        1-D array-like of finite numbers (a mono signal)
    sample_rate    int from 1 to 192000

  - [DECISION 1] Parameters live in the constructor, because TDD 22.1 fixes
    process(samples, sample_rate) for every effect. An effect is immutable (its
    amount, decay_seconds and seed are read-only) and stateless: processing keeps no
    state between calls. Bad parameters raise ConfigurationError at construction
    (TC-FX-003). A bad sample_rate or bad samples raise AudioError from process.
  - [DECISION 2] Output length: process returns a mono AudioBuffer with exactly as many
    frames as the input, so the reverb tail is cut at the end of the input. A caller who
    wants the tail pads the input with silence (the composition layer owns event
    length, as for the envelope release). This keeps effects chainable and inside the
    2^25 frame limit.
  - [DECISION 3] Algorithm (NumPy only): convolution with a synthetic impulse response
    of seeded Gaussian noise under an exponential envelope that falls 60 dB over
    decay_seconds, max(1, round(decay_seconds * sample_rate)) frames long, computed by
    FFT (direct convolution is not acceptable at long inputs; one bounded performance
    test guards this). The tests pin the measured decay time, not the method.
  - [DECISION 4] Blend (the same law as breathiness): the wet signal is the convolution
    scaled so its peak equals the input's peak, and
        output = (1 - amount) * samples + amount * wet
    so output never exceeds the input peak. amount 0 returns the samples exactly
    (bypass; QMP "bypassable"); a silent input stays silent. The impulse response
    depends only on (seed, decay_seconds, sample_rate), never on the input or amount,
    so output(amount) = (1 - amount) * samples + amount * output(1.0) exactly, the
    reverb is time-invariant (a delayed input gives the same output delayed), and
    scaling the input scales the output. Default seed 0; always deterministic.
  - [DECISION 5] EffectChain(effects): a sequence of AudioEffect objects (an empty
    sequence is allowed and is a pass-through). process applies them in the given
    order, each receiving the previous output's samples; the chain is itself an
    AudioEffect, so chains nest. The chain keeps its own copy of the sequence. A member
    that is not an AudioEffect, or a non-sequence, raises ConfigurationError at
    construction. Other effects (delay, chorus, ...) are later milestones.
  - Validation in process: sample_rate first (AudioError), then samples (AudioError,
    also above 2^25 frames, checked before any conversion or copy). Samples are
    validated even when amount is 0.

Tolerance: absolute 1e-12 for exact blend relations, 1e-9 for peak and time-shift
equality (QA section 7.3). Decay time is the T30 estimate (Schroeder backward
integration, the time between -5 dB and -35 dB doubled) of the impulse response, within
15 percent of decay_seconds (a test-analysis tolerance, not a reverb-accuracy
requirement). TC-FX-001's listening evaluation of the sound is a separate manual
step.
"""

import array
import math
import time
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import AudioError, ConfigurationError
from svs.dsp.effects import AudioEffect, EffectChain
from svs.dsp.reverb import ReverbEffect
from svs.synthesis.harmonics import HarmonicGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"
EXACT = 1e-12
DECAY_TOLERANCE = 0.15


def impulse(frames, position=0):
    samples = np.zeros(frames)
    samples[position] = 1.0
    return samples


def tone(frequency=220.0, duration=0.5, rate=RATE, amplitude=0.8):
    t = np.arange(round(duration * rate)) / rate
    return amplitude * np.sin(2.0 * math.pi * frequency * t)


def burst(rate=RATE, burst_seconds=0.1, total_seconds=3.0):
    """A short tone followed by silence, so any sound after the burst is reverb tail."""
    samples = np.zeros(round(total_seconds * rate))
    samples[: round(burst_seconds * rate)] = tone(duration=burst_seconds, rate=rate)
    return samples


def run(samples, amount=0.5, decay=1.0, seed=0, rate=RATE):
    return ReverbEffect(amount, decay, seed).process(samples, rate).samples


def impulse_response(decay=1.0, seed=0, rate=RATE):
    """The wet impulse response, observed as the output at amount 1.0 for a unit impulse."""
    return run(impulse(round(2.5 * decay * rate)), 1.0, decay, seed, rate)


def t60_estimate(ir, rate):
    """T60 from the T30 slope of the Schroeder backward-integrated decay curve."""
    energy = np.cumsum((ir**2)[::-1])[::-1]
    decay_db = 10.0 * np.log10(energy / energy[0])
    t5 = np.flatnonzero(decay_db <= -5.0)[0] / rate
    t35 = np.flatnonzero(decay_db <= -35.0)[0] / rate
    return 2.0 * (t35 - t5)


def window_energy(samples, start, stop, rate=RATE):
    return float(np.sum(samples[round(start * rate) : round(stop * rate)] ** 2))


# --- ABC and chain test doubles ----------------------------------------------------------


class Scale(AudioEffect):
    def __init__(self, factor):
        self.factor = factor

    def process(self, samples, sample_rate):
        return AudioBuffer(np.asarray(samples, dtype=np.float64) * self.factor, sample_rate)


class Clip(AudioEffect):
    def __init__(self, limit):
        self.limit = limit

    def process(self, samples, sample_rate):
        data = np.asarray(samples, dtype=np.float64)
        return AudioBuffer(np.clip(data, -self.limit, self.limit), sample_rate)


class Recorder(AudioEffect):
    def __init__(self, name, log):
        self.name = name
        self.log = log

    def process(self, samples, sample_rate):
        self.log.append((self.name, sample_rate, np.asarray(samples).tolist()))
        return AudioBuffer(np.asarray(samples, dtype=np.float64) + 1.0, sample_rate)


# --- AudioEffect and construction --------------------------------------------------------


def test_fx_audio_effect_is_abstract():
    with pytest.raises(TypeError):
        AudioEffect()  # type: ignore[abstract]


def test_fx_reverb_is_an_audio_effect():
    assert issubclass(ReverbEffect, AudioEffect)
    assert isinstance(ReverbEffect(0.3), AudioEffect)


def test_fx_reverb_exposes_its_read_only_parameters():
    effect = ReverbEffect(0.3, 2.0, 7)

    assert (effect.amount, effect.decay_seconds, effect.seed) == (0.3, 2.0, 7)
    for name in ("amount", "decay_seconds", "seed"):
        with pytest.raises(AttributeError):
            setattr(effect, name, 0.5)


def test_fx_reverb_defaults():
    effect = ReverbEffect(0.3)

    assert effect.decay_seconds == 1.5
    assert effect.seed == 0


def test_fx_reverb_integer_amounts_accepted():
    assert ReverbEffect(0).amount == 0.0
    assert ReverbEffect(1).amount == 1.0


# --- result type and shape ---------------------------------------------------------------


def test_fx_returns_a_mono_audio_buffer_of_the_same_length():
    source = tone()

    result = ReverbEffect(0.4).process(source, RATE)

    assert isinstance(result, AudioBuffer)
    assert result.channels == 1
    assert result.sample_rate == RATE
    assert result.frame_count == len(source)


@pytest.mark.parametrize("make", [list, tuple, np.array])
def test_fx_accepts_array_likes(make):
    source = tone(duration=0.05)

    assert ReverbEffect(0.4).process(make(source), RATE).frame_count == len(source)


def test_fx_does_not_modify_its_input():
    source = tone()
    before = source.copy()

    run(source, 0.7)

    assert np.array_equal(source, before)


def test_fx_output_is_read_only():
    assert not ReverbEffect(0.5).process(tone(), RATE).samples.flags.writeable


# --- TC-FX-001: reverb processing --------------------------------------------------------


def test_fx_001_reverb_changes_the_signal():
    source = tone()

    assert not np.allclose(run(source, 0.5), source, atol=1e-3)


def test_fx_001_tail_follows_the_burst_and_dry_is_silent_there():
    source = burst()

    wet = run(source, 1.0, decay=1.0)
    dry = run(source, 0.0, decay=1.0)

    assert window_energy(wet, 0.2, 0.7) > 1e-6
    assert window_energy(dry, 0.2, 3.0) == 0.0


def test_fx_001_tail_energy_decays_over_time():
    # The reverb lasts decay_seconds after the 0.1 s burst (to 1.1 s), so every window
    # here lies inside the tail; later windows hold only floating-point rounding noise.
    wet = run(burst(), 1.0, decay=1.0)

    windows = [window_energy(wet, start, start + 0.2) for start in (0.15, 0.35, 0.55, 0.75)]

    assert all(later < earlier for earlier, later in zip(windows, windows[1:], strict=False))
    assert windows[-1] > 1e-12


@pytest.mark.parametrize("decay", [0.5, 1.0, 2.0])
def test_fx_001_measured_decay_time_matches_the_configured_decay(decay):
    estimate = t60_estimate(impulse_response(decay), RATE)

    assert estimate == pytest.approx(decay, rel=DECAY_TOLERANCE)


def test_fx_001_longer_decay_gives_a_longer_tail():
    short = t60_estimate(impulse_response(0.5), RATE)
    long = t60_estimate(impulse_response(2.0), RATE)

    assert long > 2.0 * short


@pytest.mark.parametrize("amount", [0.1, 0.5, 1.0])
def test_fx_001_output_is_finite(amount):
    assert np.all(np.isfinite(run(burst(), amount)))


@pytest.mark.parametrize("amount", [0.0, 0.1, 0.5, 0.9, 1.0])
def test_fx_001_output_never_exceeds_the_input_peak(amount):
    source = burst()

    assert np.abs(run(source, amount)).max() <= np.abs(source).max() + EXACT


def test_fx_001_wet_peak_equals_the_input_peak():
    source = burst()

    assert np.abs(run(source, 1.0)).max() == pytest.approx(np.abs(source).max(), abs=1e-9)


@pytest.mark.parametrize("amount", [0.1, 0.3, 0.7])
def test_fx_001_output_is_the_documented_blend(amount):
    source = burst(total_seconds=1.5)
    wet = run(source, 1.0)

    expected = (1.0 - amount) * source + amount * wet

    assert np.allclose(run(source, amount), expected, atol=EXACT, rtol=0.0)


def test_fx_001_reverb_is_time_invariant():
    shift = 5000
    frames = 3 * RATE

    early = run(impulse(frames, 0), 1.0)
    late = run(impulse(frames, shift), 1.0)

    assert np.allclose(late[shift:], early[: frames - shift], atol=1e-9)
    assert np.abs(late[:shift]).max() < EXACT  # causal: nothing before the impulse


def test_fx_001_scaling_the_input_scales_the_output():
    source = burst(total_seconds=1.5)

    assert np.allclose(run(0.25 * source, 0.6), 0.25 * run(source, 0.6), atol=EXACT, rtol=0.0)


def test_fx_001_silent_input_stays_silent():
    assert np.array_equal(run(np.zeros(1000), 1.0), np.zeros(1000))


def test_fx_001_an_impulse_is_spread_out_in_time():
    ir = impulse_response(1.0)

    assert np.sum(ir[: RATE // 1000] ** 2) < 0.05 * np.sum(ir**2)


@pytest.mark.parametrize("frames", [1, 2, 3, 10])
def test_fx_001_inputs_shorter_than_the_reverb_still_work(frames):
    result = ReverbEffect(1.0, 1.0).process(np.full(frames, 0.5), RATE).samples

    assert len(result) == frames
    assert np.all(np.isfinite(result))
    assert np.abs(result).max() <= 0.5 + EXACT


@pytest.mark.parametrize("rate", [1, 100, 8000, 22050, 192000])
def test_fx_001_works_across_sample_rates(rate):
    frames = max(1, min(rate // 20, 2000))
    source = np.full(frames, 0.4)

    result = ReverbEffect(0.5, 0.1).process(source, rate).samples

    assert len(result) == frames
    assert np.all(np.isfinite(result))
    assert np.abs(result).max() <= 0.4 + EXACT


def test_fx_001_voice_profile_amounts_work_on_harmonic_output():
    registry = VoiceRegistry(SHIPPED_VOICES)
    for profile in registry.list():
        source = HarmonicGenerator().generate(220.0, 0.3, RATE, profile.harmonic_profile).samples

        result = ReverbEffect(profile.reverb_amount).process(source, RATE).samples

        assert np.all(np.isfinite(result))
        assert np.abs(result).max() <= np.abs(source).max() + EXACT


def test_fx_001_long_input_with_long_decay_is_practical():
    # 30 s at 44.1 kHz with a 10 s decay: direct convolution would need about 6e11
    # multiply-adds. The limit is generous so it only catches a non-FFT implementation.
    source = np.zeros(30 * RATE)
    source[:RATE] = tone(duration=1.0)

    started = time.perf_counter()
    result = ReverbEffect(0.5, 10.0).process(source, RATE)
    elapsed = time.perf_counter() - started

    assert result.frame_count == len(source)
    assert np.all(np.isfinite(result.samples))
    assert elapsed < 30.0


# --- determinism -------------------------------------------------------------------------


def test_fx_same_seed_gives_identical_output():
    source = burst(total_seconds=1.5)

    assert np.array_equal(run(source, 0.5, seed=4), run(source, 0.5, seed=4))


def test_fx_default_seed_is_zero():
    source = burst(total_seconds=1.5)

    default = ReverbEffect(0.5).process(source, RATE).samples

    assert np.array_equal(default, run(source, 0.5, decay=1.5, seed=0))


def test_fx_different_seeds_give_different_reverb():
    first = impulse_response(1.0, seed=1)
    second = impulse_response(1.0, seed=2)

    assert not np.array_equal(first, second)
    assert abs(np.corrcoef(first, second)[0, 1]) < 0.1


def test_fx_processor_keeps_no_state_between_calls():
    effect = ReverbEffect(0.5, 1.0, 3)
    source = burst(total_seconds=1.5)
    first = effect.process(source, RATE).samples

    effect.process(tone(440.0), RATE)
    second = effect.process(source, RATE).samples

    assert np.array_equal(first, second)


# --- TC-FX-002: reverb disabled ----------------------------------------------------------


@pytest.mark.parametrize("seed", [0, 1, 12345])
def test_fx_002_amount_zero_returns_the_samples_exactly(seed):
    source = burst(total_seconds=1.0)

    assert np.array_equal(run(source, 0.0, seed=seed), source)


def test_fx_002_amount_zero_adds_no_tail():
    result = run(burst(), 0.0)

    assert window_energy(result, 0.2, 3.0) == 0.0


def test_fx_002_amount_zero_still_validates_samples():
    effect = ReverbEffect(0.0)

    with pytest.raises(AudioError):
        effect.process([], RATE)
    with pytest.raises(AudioError):
        effect.process([0.1, math.nan], RATE)
    with pytest.raises(AudioError):
        effect.process([0.1], 0)  # type: ignore[arg-type]


# --- TC-FX-003: effect parameter validation ----------------------------------------------

BAD_NUMBERS = [math.nan, math.inf, -math.inf, "0.5", None, True, False, [0.5], 10**400]


@pytest.mark.parametrize("amount", [0.0, 1e-12, 0.5, 1.0 - 1e-12, 1.0])
def test_fx_003_amounts_inside_the_range_accepted(amount):
    assert ReverbEffect(amount).amount == amount


@pytest.mark.parametrize("bad", [-1e-12, -0.1, -1.0, 1.0 + 1e-12, 1.1, 2.0, 100.0, *BAD_NUMBERS])
def test_fx_003_invalid_amount_rejected_at_construction(bad):
    with pytest.raises(ConfigurationError):
        ReverbEffect(bad)


@pytest.mark.parametrize("decay", [0.1, 0.5, 1.5, 10.0])
def test_fx_003_decay_inside_the_range_accepted(decay):
    assert ReverbEffect(0.5, decay).decay_seconds == decay


@pytest.mark.parametrize(
    "bad", [0.0, 0.0999999, -1.0, 10.0000001, 11.0, 1e9, 0.1 - 1e-12, *BAD_NUMBERS]
)
def test_fx_003_invalid_decay_rejected_at_construction(bad):
    with pytest.raises(ConfigurationError):
        ReverbEffect(0.5, bad)


def test_fx_003_extreme_decay_gives_finite_output_at_both_bounds():
    source = burst(rate=8000, total_seconds=1.0)

    for decay in (0.1, 10.0):
        result = ReverbEffect(1.0, decay).process(source, 8000).samples
        assert np.all(np.isfinite(result))
        assert np.abs(result).max() == pytest.approx(np.abs(source).max(), abs=1e-9)


@pytest.mark.parametrize("seed", [0, 1, 2**32 - 1])
def test_fx_003_seed_bounds_accepted(seed):
    assert ReverbEffect(0.5, 1.0, seed).seed == seed


@pytest.mark.parametrize("bad", [-1, 2**32, 10**30, 1.5, 3.0, "1", None, True, False, math.nan])
def test_fx_003_invalid_seed_rejected_at_construction(bad):
    with pytest.raises(ConfigurationError):
        ReverbEffect(0.5, 1.0, bad)


@pytest.mark.parametrize(
    "bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan, 192001, 10**30]
)
def test_fx_003_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        ReverbEffect(0.5).process(tone(duration=0.05), bad)  # type: ignore[arg-type]


def test_fx_003_maximum_sample_rate_accepted():
    source = tone(duration=0.01, rate=192000)

    assert ReverbEffect(0.5, 0.1).process(source, 192000).frame_count == len(source)


@pytest.mark.parametrize(
    "bad",
    [
        [],
        np.array([]),
        [[0.1, 0.2], [0.3, 0.4]],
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
def test_fx_003_invalid_samples_rejected(bad):
    with pytest.raises(AudioError):
        ReverbEffect(0.5).process(bad, RATE)


def test_fx_003_sample_rate_is_validated_before_samples():
    with pytest.raises(AudioError):
        ReverbEffect(0.5).process([], 0)  # type: ignore[arg-type]


def test_fx_003_input_above_the_maximum_frame_count_rejected_before_copying():
    # A broadcast view holds no memory, so this checks the size is tested before any copy.
    too_long = np.broadcast_to(np.float64(0.0), (2**25 + 1,))

    with pytest.raises(AudioError):
        ReverbEffect(0.5).process(too_long, RATE)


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
def test_fx_003_oversized_sized_input_rejected_before_conversion(monkeypatch, make):
    monkeypatch.setattr("svs.dsp.reverb.MAX_FRAMES", 100)

    def fail(*args, **kwargs):
        raise AssertionError("samples were converted before the frame-limit check")

    monkeypatch.setattr(np, "asarray", fail)

    with pytest.raises(AudioError):
        ReverbEffect(0.5).process(make([0.1] * 101), RATE)


def test_fx_003_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.dsp.reverb.MAX_FRAMES", 100)
    effect = ReverbEffect(0.5, 0.1)

    assert effect.process(np.full(100, 0.1), RATE).frame_count == 100
    assert effect.process(_SizedWrapper([0.1] * 100), RATE).frame_count == 100
    with pytest.raises(AudioError):
        effect.process(np.full(101, 0.1), RATE)


# --- TC-FX-004: effect processing order --------------------------------------------------


def test_fx_004_effects_are_applied_in_the_configured_order():
    source = np.array([0.2, 0.9, -0.9, 0.1])

    clip_then_scale = EffectChain([Clip(0.5), Scale(2.0)]).process(source, RATE).samples
    scale_then_clip = EffectChain([Scale(2.0), Clip(0.5)]).process(source, RATE).samples

    assert np.allclose(clip_then_scale, [0.4, 1.0, -1.0, 0.2])
    assert np.allclose(scale_then_clip, [0.4, 0.5, -0.5, 0.2])


def test_fx_004_each_effect_receives_the_previous_output():
    log = []
    chain = EffectChain([Recorder("first", log), Recorder("second", log), Recorder("third", log)])

    result = chain.process([0.0, 1.0], RATE)

    assert [entry[0] for entry in log] == ["first", "second", "third"]
    assert log[0][2] == [0.0, 1.0]
    assert log[1][2] == [1.0, 2.0]
    assert log[2][2] == [2.0, 3.0]
    assert all(entry[1] == RATE for entry in log)
    assert np.allclose(result.samples, [3.0, 4.0])


def test_fx_004_configuration_changes_are_reflected_in_processing():
    source = burst(total_seconds=1.0)
    plain = EffectChain([Scale(0.5)]).process(source, RATE).samples
    with_reverb = EffectChain([Scale(0.5), ReverbEffect(0.6)]).process(source, RATE).samples
    reverb_first = EffectChain([ReverbEffect(0.6), Scale(0.5)]).process(source, RATE).samples

    assert not np.allclose(plain, with_reverb)
    assert np.allclose(with_reverb, 0.5 * ReverbEffect(0.6).process(source, RATE).samples)
    assert np.allclose(reverb_first, with_reverb, atol=EXACT)  # reverb is level-invariant


def test_fx_004_chain_with_reverb_matches_the_manual_sequence():
    source = burst(total_seconds=1.0)
    first = ReverbEffect(0.5, 0.5, seed=1)
    second = ReverbEffect(0.4, 1.0, seed=2)

    chained = EffectChain([first, second]).process(source, RATE).samples
    manual = second.process(first.process(source, RATE).samples, RATE).samples

    assert np.array_equal(chained, manual)


def test_fx_004_empty_chain_passes_the_samples_through():
    source = tone(duration=0.05)

    result = EffectChain([]).process(source, RATE)

    assert isinstance(result, AudioBuffer)
    assert np.array_equal(result.samples, source)


def test_fx_004_empty_chain_still_validates():
    with pytest.raises(AudioError):
        EffectChain([]).process([], RATE)
    with pytest.raises(AudioError):
        EffectChain([]).process([0.1], 0)  # type: ignore[arg-type]


@pytest.mark.parametrize("make", [list, tuple, _SizedWrapper, lambda v: array.array("d", v)])
def test_fx_004_empty_chain_rejects_oversized_sized_input_before_conversion(monkeypatch, make):
    monkeypatch.setattr("svs.dsp.effects.MAX_FRAMES", 100)

    def fail(*args, **kwargs):
        raise AssertionError("samples were converted before the frame-limit check")

    monkeypatch.setattr(np, "asarray", fail)

    with pytest.raises(AudioError):
        EffectChain([]).process(make([0.1] * 101), RATE)


def test_fx_004_empty_chain_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.dsp.effects.MAX_FRAMES", 100)

    assert EffectChain([]).process(np.full(100, 0.1), RATE).frame_count == 100
    assert EffectChain([]).process(_SizedWrapper([0.1] * 100), RATE).frame_count == 100


def test_fx_004_chain_is_an_audio_effect_and_chains_nest():
    inner = EffectChain([Scale(2.0), Clip(1.0)])
    outer = EffectChain([inner, Scale(0.5)])

    assert isinstance(inner, AudioEffect)
    assert np.allclose(outer.process([0.2, 0.8], RATE).samples, [0.2, 0.5])


def test_fx_004_chain_keeps_its_own_copy_of_the_effects():
    effects = [Scale(2.0)]
    chain = EffectChain(effects)

    effects.append(Scale(10.0))

    assert np.allclose(chain.process([0.1], RATE).samples, [0.2])
    assert len(chain.effects) == 1


def test_fx_004_the_same_effect_can_appear_twice():
    effect = Scale(2.0)

    assert np.allclose(EffectChain([effect, effect]).process([0.1], RATE).samples, [0.4])


@pytest.mark.parametrize("bad", [[Scale(2.0), "reverb"], [None], [ReverbEffect], [1.0]])
def test_fx_004_non_effect_member_rejected_at_construction(bad):
    with pytest.raises(ConfigurationError):
        EffectChain(bad)


@pytest.mark.parametrize("bad", [None, "abc", 5, Scale(2.0), {"a": Scale(2.0)}])
def test_fx_004_non_sequence_rejected_at_construction(bad):
    with pytest.raises(ConfigurationError):
        EffectChain(bad)  # type: ignore[arg-type]


def test_fx_004_chain_accepts_a_tuple():
    assert np.allclose(EffectChain((Scale(2.0), Scale(3.0))).process([0.1], RATE).samples, [0.6])
