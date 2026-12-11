"""Unit tests for EnvelopeGenerator (QA_TEST_PLAN section 11.5, TC-ADSR-001 to TC-ADSR-006).

TDD status: GREEN. EnvelopeGenerator is implemented in src/svs/dsp/envelope.py and all
tests pass. (Contract approved 2026-12-09; see TDD section 19.4.)

Scope: TC-ADSR-001 (attack), 002 (decay), 003 (sustain), 004 (release), 005
(boundary values), 006 (lifecycle). Requirement: SRS-EXP-001; also SRS-SYN-004
(sustained vowels, "subject to ADSR"). Design: TDD section 19, TSD section 23, SAD 18.1,
VPC_Spec section 3.1 and CD section 1 (attack_seconds >= 0, decay_seconds >= 0,
0 <= sustain_level <= 1, release_seconds >= 0).

Interface and decisions approved by the Product Owner on 2026-12-09 (TDD section 19.4):

    svs.dsp.envelope.EnvelopeGenerator()
        generate(duration_seconds, sample_rate, attack_seconds, decay_seconds,
                 sustain_level, release_seconds) -> numpy.ndarray

    The result is a 1-D float64 array of gains (not an AudioBuffer; it is a control
    curve, not audio) with frames = floor(duration_seconds * sample_rate + 0.5)
    values, every value in [0.0, 1.0], and read-only.

  - Stateless and deterministic (SRS-SYN-005). duration_seconds is the TOTAL envelope
    length including the release, so a note's buffer does not grow by a release tail.
  - Shape: linear segments. Sample i is at t = i / sample_rate and the envelope ends
    at t_end = (frames - 1) / sample_rate, the time of its last sample.
        attack   0 <= t < A:           t / A                      (0 at the first sample)
        decay    A <= t < A + D:       1 - (1 - S) * (t - A) / D  (down to S)
        sustain  until t_end - R:      S
        release  t >= t_end - R (R>0): S * (1 - (t - (t_end - R)) / R)  (exactly 0 at the
                                                                last sample)
    A = 0 starts at full level (or at S when D = 0 too); D = 0 steps from the attack
    peak to S; R = 0 ends at S with no release (an abrupt end, as configured).
  - Overlong segments are adjusted, never rejected: when A + D + R is greater than
    t_end, all three are scaled by t_end / (A + D + R), so the sustain segment
    disappears and the envelope still runs attack, decay, release in order, from 0 to 0.
  - An envelope must have at least 2 frames.
  - Errors: invalid duration (non-numeric, bool, non-finite, <= 0, above 600 seconds, or
    under 2 frames) -> InvalidDurationError; invalid sample_rate (an integer from 1 to 192000
    is valid) -> AudioError; an attack, decay or release that is non-numeric, bool,
    non-finite or negative, or a sustain level that is such or outside [0, 1] ->
    ConfigurationError (the VPC rule for invalid ADSR values).
  - These tests verify the standalone control curve only. Applying an envelope to audio
    and integrating it into the synthesis engine are later steps, and SRS-SYN-004 stays
    partial until then.

Tolerance: absolute 1e-9 (QA section 7.3). Segment boundaries in the formula tests are
chosen off the sample grid so a one-ulp difference in "t >= A" cannot change which
branch a boundary sample takes.
"""

import math
from pathlib import Path

import numpy as np
import pytest

from svs.domain.errors import AudioError, ConfigurationError, InvalidDurationError
from svs.dsp.envelope import EnvelopeGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"


def reference(duration, rate, attack, decay, sustain, release):
    """The approved curve, written out sample by sample as a formula."""
    frames = math.floor(duration * rate + 0.5)
    t_end = (frames - 1) / rate
    total = attack + decay + release
    if total > t_end:
        scale = t_end / total
        attack, decay, release = attack * scale, decay * scale, release * scale
    t = np.arange(frames) / rate
    level = np.full(frames, sustain)
    if decay > 0:
        in_decay = (t >= attack) & (t < attack + decay)
        level[in_decay] = 1.0 - (1.0 - sustain) * (t[in_decay] - attack) / decay
    if attack > 0:
        in_attack = t < attack
        level[in_attack] = t[in_attack] / attack
    if release > 0:
        start = t_end - release
        in_release = t >= start
        level[in_release] = np.maximum(0.0, sustain * (1.0 - (t[in_release] - start) / release))
    return level


def make(duration=1.0, rate=RATE, attack=0.1, decay=0.1, sustain=0.5, release=0.1):
    return EnvelopeGenerator().generate(duration, rate, attack, decay, sustain, release)


# --- output shape ------------------------------------------------------------------------


def test_adsr_returns_a_read_only_float_array():
    envelope = make()

    assert isinstance(envelope, np.ndarray)
    assert envelope.dtype == np.float64
    assert envelope.ndim == 1
    assert not envelope.flags.writeable
    with pytest.raises(ValueError):
        envelope[0] = 0.5


@pytest.mark.parametrize(
    "duration,rate,frames",
    [(1.0, 44100, 44100), (0.5, 44100, 22050), (0.3, 44100, 13230), (2.0, 8000, 16000)],
)
def test_adsr_length_follows_duration_and_rate(duration, rate, frames):
    assert len(make(duration, rate)) == frames


@pytest.mark.parametrize("duration,frames", [(0.375, 2), (0.5, 2), (0.625, 3), (0.875, 4)])
def test_adsr_half_frame_durations_round_up(duration, frames):
    # At 4 Hz these are exactly 1.5, 2, 2.5 and 3.5 frames; ties round up.
    assert len(make(duration, 4, 0.0, 0.0, 1.0, 0.0)) == frames


@pytest.mark.parametrize("duration", [0.125, 0.1, 1e-6])
def test_adsr_fewer_than_two_frames_rejected(duration):
    with pytest.raises(InvalidDurationError):
        make(duration, 4, 0.0, 0.0, 1.0, 0.0)


@pytest.mark.parametrize(
    "params",
    [
        (0.1, 0.1, 0.5, 0.1),
        (0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, 0.0, 0.0),
        (0.05, 0.1, 0.8, 0.2),
        (3.0, 3.0, 0.4, 3.0),  # segments far longer than the note
    ],
)
def test_adsr_values_are_finite_and_within_zero_and_one(params):
    envelope = make(1.0, RATE, *params)

    assert np.all(np.isfinite(envelope))
    assert envelope.min() >= 0.0
    assert envelope.max() <= 1.0


# --- the curve itself --------------------------------------------------------------------


@pytest.mark.parametrize(
    "duration,rate,attack,decay,sustain,release",
    [
        (1.0, 44100, 0.1013, 0.1021, 0.5, 0.1007),
        (2.0, 44100, 0.05, 0.1, 0.8, 0.2),
        (0.5, 22050, 0.0203, 0.0407, 0.3, 0.0611),
        (1.0, 8000, 0.2503, 0.2507, 0.7, 0.2509),
        (1.0, 44100, 0.0, 0.1021, 0.6, 0.1007),  # zero attack
        (1.0, 44100, 0.1013, 0.0, 0.6, 0.1007),  # zero decay: steps from the peak to S
        (1.0, 44100, 0.1013, 0.1021, 0.6, 0.0),  # zero release: abrupt end at S
        (1.0, 44100, 0.1013, 0.1021, 1.0, 0.1007),  # sustain 1: decay changes nothing
        (1.0, 44100, 0.1013, 0.1021, 0.0, 0.1007),  # sustain 0
        (0.2, 44100, 0.05, 0.1, 0.8, 0.2),  # segments exceed the note: adjusted
        (0.05, 44100, 1.0, 1.0, 0.5, 1.0),  # all segments far too long
    ],
)
def test_adsr_curve_follows_the_formula(duration, rate, attack, decay, sustain, release):
    envelope = make(duration, rate, attack, decay, sustain, release)

    expected = reference(duration, rate, attack, decay, sustain, release)
    assert np.allclose(envelope, expected, rtol=0.0, atol=1e-9)


# --- TC-ADSR-001: attack -----------------------------------------------------------------


def test_adsr_001_attack_starts_at_silence_and_rises_to_full_level():
    envelope = make(1.0, RATE, 0.1013, 0.1, 0.5, 0.1)
    attack_frames = int(0.1013 * RATE)

    assert envelope[0] == 0.0
    assert np.all(np.diff(envelope[: attack_frames + 1]) > 0.0)
    assert envelope[attack_frames] == pytest.approx(1.0, abs=1.0 / (0.1013 * RATE) + 1e-9)


def test_adsr_001_attack_is_linear():
    envelope = make(1.0, RATE, 0.1013, 0.1, 0.5, 0.1)
    attack_frames = int(0.1013 * RATE)
    steps = np.diff(envelope[: attack_frames + 1])

    assert np.allclose(steps, steps[0], rtol=0.0, atol=1e-9)


def test_adsr_001_zero_attack_starts_at_full_level():
    assert make(1.0, RATE, 0.0, 0.1, 0.5, 0.1)[0] == 1.0


# --- TC-ADSR-002: decay ------------------------------------------------------------------


def test_adsr_002_decay_falls_from_full_level_toward_sustain():
    envelope = make(1.0, RATE, 0.1013, 0.1021, 0.5, 0.1)
    start = int(0.1013 * RATE) + 1
    end = int((0.1013 + 0.1021) * RATE)

    decay = envelope[start:end]

    assert np.all(np.diff(decay) < 0.0)
    assert decay[0] == pytest.approx(1.0, abs=1e-3)
    assert envelope[end + 1] == pytest.approx(0.5, abs=1e-3)


def test_adsr_002_decay_is_linear():
    envelope = make(1.0, RATE, 0.1013, 0.1021, 0.5, 0.1)
    start = int(0.1013 * RATE) + 1
    end = int((0.1013 + 0.1021) * RATE)
    steps = np.diff(envelope[start:end])

    assert np.allclose(steps, steps[0], rtol=0.0, atol=1e-9)


def test_adsr_002_zero_decay_steps_from_the_peak_to_sustain():
    envelope = make(1.0, RATE, 0.1013, 0.0, 0.6, 0.1)
    attack_frames = int(0.1013 * RATE)

    assert envelope[attack_frames] < 1.0  # the last attack sample is below the peak
    assert envelope[attack_frames + 1] == pytest.approx(0.6, abs=1e-9)


# --- TC-ADSR-003: sustain ----------------------------------------------------------------


@pytest.mark.parametrize("sustain", [0.0, 0.25, 0.5, 0.9, 1.0])
def test_adsr_003_sustain_region_holds_the_configured_level(sustain):
    envelope = make(2.0, RATE, 0.05, 0.1, sustain, 0.2)
    start = int(0.2 * RATE)  # well after attack and decay
    end = int(1.7 * RATE)  # well before the release

    assert np.allclose(envelope[start:end], sustain, rtol=0.0, atol=1e-9)


# --- TC-ADSR-004: release ----------------------------------------------------------------


def test_adsr_004_release_falls_to_zero_at_the_last_sample():
    envelope = make(1.0, RATE, 0.05, 0.1, 0.5, 0.2)
    release_frames = int(0.2 * RATE)

    tail = envelope[-release_frames:]

    assert np.all(np.diff(tail) < 0.0)
    assert envelope[-1] == 0.0


def test_adsr_004_release_has_no_abrupt_step():
    envelope = make(1.0, RATE, 0.05, 0.1, 0.5, 0.2)
    largest_step = 0.5 / (0.2 * RATE)  # sustain / release samples

    release_steps = np.diff(envelope[-int(0.2 * RATE) :])
    assert np.abs(release_steps).max() <= largest_step + 1e-9


def test_adsr_004_release_starts_from_the_sustain_level():
    envelope = make(1.0, RATE, 0.05, 0.1, 0.5, 0.2)
    start = len(envelope) - int(0.2 * RATE) - 2

    assert envelope[start] == pytest.approx(0.5, abs=1e-3)


def test_adsr_004_release_is_part_of_the_total_duration():
    assert len(make(1.0, RATE, 0.05, 0.1, 0.5, 0.2)) == len(make(1.0, RATE, 0.05, 0.1, 0.5, 0.0))


# --- TC-ADSR-005: boundary values --------------------------------------------------------


def test_adsr_005_all_zero_segments_with_full_sustain_is_a_constant():
    assert np.array_equal(make(0.5, RATE, 0.0, 0.0, 1.0, 0.0), np.ones(22050))


def test_adsr_005_zero_sustain_holds_silence_between_decay_and_release():
    envelope = make(1.0, RATE, 0.05, 0.1, 0.0, 0.2)

    assert np.allclose(envelope[int(0.2 * RATE) : int(0.7 * RATE)], 0.0, atol=1e-9)
    assert envelope.max() == pytest.approx(1.0, abs=1e-3)


def test_adsr_005_zero_release_ends_at_the_sustain_level():
    envelope = make(1.0, RATE, 0.05, 0.1, 0.6, 0.0)

    assert envelope[-1] == pytest.approx(0.6, abs=1e-9)


@pytest.mark.parametrize("name", ["attack", "decay", "release"])
@pytest.mark.parametrize("bad", [-0.001, -1.0, math.nan, math.inf, -math.inf, "0.1", None, True])
def test_adsr_005_invalid_segment_duration_rejected(name, bad):
    params = {"attack": 0.1, "decay": 0.1, "release": 0.1}
    params[name] = bad

    with pytest.raises(ConfigurationError):
        make(1.0, RATE, params["attack"], params["decay"], 0.5, params["release"])


@pytest.mark.parametrize("bad", [-0.01, 1.01, 2.0, math.nan, math.inf, "0.5", None, True, 10**400])
def test_adsr_005_invalid_sustain_level_rejected(bad):
    with pytest.raises(ConfigurationError):
        make(1.0, RATE, 0.1, 0.1, bad, 0.1)


@pytest.mark.parametrize("sustain", [0, 1, 0.0, 1.0])
def test_adsr_005_sustain_bounds_accepted(sustain):
    assert np.all(np.isfinite(make(1.0, RATE, 0.1, 0.1, sustain, 0.1)))


def test_adsr_005_integer_arguments_accepted():
    assert np.array_equal(EnvelopeGenerator().generate(1, RATE, 0, 0, 1, 0), np.ones(RATE))


# --- TC-ADSR-006: lifecycle --------------------------------------------------------------


def lifecycle(envelope):
    """Collapse the sign of each step into its run order, e.g. ['up', 'down', 'flat', 'down']."""
    runs = []
    for step in np.diff(envelope):
        kind = "up" if step > 1e-12 else "down" if step < -1e-12 else "flat"
        if not runs or runs[-1] != kind:
            runs.append(kind)
    return runs


def test_adsr_006_full_lifecycle_runs_in_order():
    # ATTACK -> DECAY -> SUSTAIN -> RELEASE: rising, falling, flat, falling.
    assert lifecycle(make(2.0, RATE, 0.1, 0.2, 0.5, 0.3)) == ["up", "down", "flat", "down"]


def test_adsr_006_envelope_returns_to_silence_when_complete():
    envelope = make(2.0, RATE, 0.1, 0.2, 0.5, 0.3)

    assert envelope[0] == 0.0
    assert envelope[-1] == 0.0


def test_adsr_006_without_sustain_room_the_flat_phase_disappears():
    # 0.1 + 0.2 + 0.3 seconds of segments in a 0.3 second note: adjusted proportionally.
    assert lifecycle(make(0.3, RATE, 0.1, 0.2, 0.5, 0.3)) == ["up", "down"]


def test_adsr_006_each_phase_occurs_once_and_in_order_for_every_shipped_voice():
    registry = VoiceRegistry(SHIPPED_VOICES)

    for profile in registry.list():
        envelope = make(
            2.0,
            RATE,
            profile.attack_seconds,
            profile.decay_seconds,
            profile.sustain_level,
            profile.release_seconds,
        )
        assert lifecycle(envelope) == ["up", "down", "flat", "down"]
        assert envelope[0] == 0.0
        assert envelope[-1] == 0.0


# --- overlong segments (TDD 19.3) --------------------------------------------------------


def test_adsr_segments_longer_than_the_note_are_scaled_proportionally():
    attack, decay, release = 0.05, 0.1, 0.2  # 0.35 s of segments
    envelope = make(0.2, RATE, attack, decay, 0.5, release)
    t_end = (len(envelope) - 1) / RATE
    scale = t_end / (attack + decay + release)

    peak_index = int(np.argmax(envelope))

    assert envelope[0] == 0.0
    assert envelope[-1] == 0.0
    assert peak_index / RATE == pytest.approx(attack * scale, abs=2.0 / RATE)
    assert envelope.max() == pytest.approx(1.0, abs=1e-3)


def test_adsr_segments_longer_than_the_note_do_not_raise():
    envelope = make(0.05, RATE, 5.0, 5.0, 0.5, 5.0)

    assert np.all(np.isfinite(envelope))
    assert envelope[0] == 0.0
    assert envelope[-1] == 0.0


# --- shipped voice profiles --------------------------------------------------------------


@pytest.mark.parametrize("voice_id", ["soprano", "alto", "tenor", "bass"])
def test_adsr_shipped_voice_envelopes_follow_the_formula(voice_id):
    profile = VoiceRegistry(SHIPPED_VOICES).get(voice_id)
    params = (
        profile.attack_seconds,
        profile.decay_seconds,
        profile.sustain_level,
        profile.release_seconds,
    )

    envelope = make(1.0, RATE, *params)

    assert np.allclose(envelope, reference(1.0, RATE, *params), rtol=0.0, atol=1e-9)


# --- determinism and statelessness -------------------------------------------------------


def test_adsr_identical_calls_are_bit_identical():
    generator = EnvelopeGenerator()

    first = generator.generate(1.0, RATE, 0.05, 0.1, 0.8, 0.2)
    second = generator.generate(1.0, RATE, 0.05, 0.1, 0.8, 0.2)

    assert np.array_equal(first, second)


def test_adsr_generator_keeps_no_state_between_calls():
    used = EnvelopeGenerator()
    used.generate(0.3, 8000, 0.01, 0.02, 0.1, 0.03)
    used.generate(2.0, RATE, 0.5, 0.5, 0.9, 0.5)

    assert np.array_equal(
        used.generate(1.0, RATE, 0.05, 0.1, 0.8, 0.2),
        EnvelopeGenerator().generate(1.0, RATE, 0.05, 0.1, 0.8, 0.2),
    )


# --- duration and sample-rate validation -------------------------------------------------


@pytest.mark.parametrize("bad", [0, 0.0, -1.0, math.nan, math.inf, -math.inf])
def test_adsr_nonpositive_or_nonfinite_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        make(bad)


@pytest.mark.parametrize("bad", ["1", None, True, False, [1.0], 10**400])
def test_adsr_non_numeric_duration_rejected(bad):
    with pytest.raises(InvalidDurationError):
        make(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [600.001, 3600.0, 1e12, 1e300, 1e308, 10**6])
def test_adsr_duration_above_maximum_rejected(bad):
    with pytest.raises(InvalidDurationError):
        make(bad)


def test_adsr_duration_at_maximum_accepted():
    assert len(make(600.0, 8000)) == 4_800_000


@pytest.mark.parametrize("bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan])
def test_adsr_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        make(1.0, bad)  # type: ignore[arg-type]


def test_adsr_invalid_input_does_not_corrupt_later_calls():
    generator = EnvelopeGenerator()
    baseline = generator.generate(1.0, RATE, 0.05, 0.1, 0.8, 0.2)

    with pytest.raises(ConfigurationError):
        generator.generate(1.0, RATE, -1.0, 0.1, 0.8, 0.2)

    assert np.array_equal(generator.generate(1.0, RATE, 0.05, 0.1, 0.8, 0.2), baseline)


# --- maximum sample rate (approved 2026-12-09) -------------------------------------------


def test_adsr_maximum_sample_rate_accepted():
    assert len(make(0.01, 192000)) == 1920


@pytest.mark.parametrize("rate", [192001, 384000, 10**9, 10**30])
def test_adsr_sample_rate_above_maximum_rejected(rate):
    with pytest.raises(AudioError):
        make(1.0, rate)


# --- maximum frame count (approved 2026-12-09) -------------------------------------------


@pytest.mark.parametrize("rate,duration", [(192000, 600.0), (192000, 175.0), (96000, 350.0)])
def test_adsr_event_above_the_maximum_frame_count_rejected(rate, duration):
    # 2**25 = 33,554,432 frames; each of these is just above it. Rejected before allocating.
    with pytest.raises(InvalidDurationError):
        make(duration, rate)


def test_adsr_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.dsp.envelope.MAX_FRAMES", 100)

    assert len(make(0.1, 1000, 0.0, 0.0, 1.0, 0.0)) == 100
    with pytest.raises(InvalidDurationError):
        make(0.101, 1000, 0.0, 0.0, 1.0, 0.0)
