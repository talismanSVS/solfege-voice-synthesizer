"""Unit tests for the audio mixer (QA_TEST_PLAN section 12.2, TC-MIX-001 to TC-MIX-006).

TDD status: GREEN. The mixer is implemented in src/svs/audio/mixer.py and all tests
pass. (Contract approved 2026-12-10; see TDD section 31.1. Each `[DECISION n]` below
was a spec gap in TDD sections 26.1 and 31 and is now approved.)

Scope: TC-MIX-001 (sequential notes), 002 (simultaneous notes), 003 (timing
preservation), 004 (clipping detection), 005 (stereo output), 006 (empty tracks),
007 (track gain).
Requirements: SRS-CHOIR-001 (four or more simultaneous voices), SRS-CHOIR-003 (mixing),
SRS-CHOIR-004 (stereo placement), SRS-AUDIO-004 (channels), SRS-AUDIO-005 (clipping
protection), SRS-AUDIO-006 (gain). Design: TDD sections 26.1 and 31, TSD section 28, SAD
22.2 (gain, stereo pan, summation, clipping mitigation), CD section 8 (internal samples
in [-1, 1]; an AudioBuffer may hold more as mixing headroom; clipping protection is
applied at the output stage).

Approved interface (TDD 26.1 gives mix(buffers: list[AudioBuffer]) -> AudioBuffer):

    svs.audio.mixer.MixerTrack(buffer, start_seconds=0.0, gain=1.0, pan=0.0)
    svs.audio.mixer.AudioMixer()
        mix(tracks, channels=1, clipping="normalize") -> AudioBuffer
        mix_detailed(tracks, channels=1, clipping="normalize") -> MixResult
    svs.audio.mixer.MixResult(buffer, peak_before_protection, clipped, gain_applied,
                              clipped_samples)

  - [DECISION 1] Tracks and the TDD signature. Timeline alignment, gain and pan (TDD
    26.1) need per-track data, so `tracks` is a list or tuple of MixerTrack; a bare
    AudioBuffer is accepted as MixerTrack(buffer). MixerTrack is immutable and
    validated at construction: buffer must be an AudioBuffer (AudioError);
    start_seconds a finite number >= 0, gain a finite number from 0 to 16, and pan a
    finite number from -1 (left) to 1 (right), none of them a bool (ConfigurationError;
    never clamped). A track is placed at frame floor(start_seconds * sample_rate + 0.5)
    (round half up, as for every other duration in SVS).
  - [DECISION 2] Timeline. All tracks must share one sample rate (AudioError if not),
    which is the output's. The output has max(start_frame + frames) frames, so it is as
    long as the last-ending track (a gain-0 track still counts), with silence where no
    track plays. The sum is in track order, in float64. An output longer than 2^25
    frames raises AudioError before anything is allocated.
  - [DECISION 3] Channels and pan. `channels` is the output channel count, 1 (default)
    or 2 (ConfigurationError otherwise). Gain is applied first, then:
      stereo output, mono track: constant-power pan, theta = (pan + 1) * pi / 4,
        left = cos(theta) * x, right = sin(theta) * x (centre is 1 / sqrt(2) each);
      stereo output, stereo track: balance, left gain 1 - max(0, pan) and right gain
        1 + min(0, pan), so centre leaves it unchanged;
      mono output, mono track: unchanged (pan is ignored);
      mono output, stereo track: the average of the two channels (pan is ignored).
    Ignoring pan in a mono mix lets one composition render mono or stereo.
  - [DECISION 4] Clipping protection (SRS-AUDIO-005; TDD 31 asks for one deterministic
    strategy exposed through configuration). `clipping` is "normalize" (default),
    "hard_clip" or "none" (case-sensitive; ConfigurationError otherwise).
      normalize: if the mixed peak exceeds 1.0 the whole mix is scaled by 1 / peak, so
        the output peak is exactly 1.0 and the waveform shape is kept; a mix at or
        below 1.0 is never scaled (no boost);
      hard_clip: samples are clamped to [-1, 1];
      none: no protection (headroom for a later stage; the buffer may exceed 1.0).
    The default keeps every output within [-1, 1].
  - [DECISION 5] Detection and empty input. mix_detailed returns a frozen MixResult:
    `buffer`, `peak_before_protection` (the mixed peak before any protection),
    `clipped` (that peak is above 1.0), `gain_applied` (1.0 unless normalize scaled;
    otherwise 1 / peak), and `clipped_samples` (how many values had magnitude above 1.0
    before protection). mix() returns just the buffer. An empty tracks list or tuple
    (there is no sample rate to give a result), an argument that is not a list or
    tuple, or a member that is neither MixerTrack nor AudioBuffer raises AudioError. An
    all-silent mix is valid.
  - Validation order: channels, clipping (ConfigurationError), then the tracks
    (AudioError).

Tolerance: absolute 1e-12 for exact sums and gains, 1e-9 for peaks (QA section 7.3).
Small sample rates (100 Hz and below) keep the exact-position tests readable.
"""

import math
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.audio.mixer import AudioMixer, MixerTrack, MixResult
from svs.domain.errors import AudioError, ConfigurationError
from svs.synthesis.harmonics import HarmonicGenerator
from svs.voices.registry import VoiceRegistry

RATE = 44100
LOW = 100  # a small sample rate for exact-position tests
EXACT = 1e-12
SHIPPED_VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"


def mono(values, rate=LOW):
    return AudioBuffer(np.asarray(values, dtype=np.float64), rate)


def stereo(left, right, rate=LOW):
    return AudioBuffer(np.column_stack([left, right]), rate, channels=2)


def tone(frequency=220.0, duration=0.5, rate=RATE, amplitude=0.2):
    t = np.arange(round(duration * rate)) / rate
    return AudioBuffer(amplitude * np.sin(2.0 * math.pi * frequency * t), rate)


def mix(tracks, channels=1, clipping="normalize"):
    return AudioMixer().mix(tracks, channels=channels, clipping=clipping)


# --- MixerTrack --------------------------------------------------------------------------


def test_mix_track_defaults():
    track = MixerTrack(mono([0.1]))

    assert (track.start_seconds, track.gain, track.pan) == (0.0, 1.0, 0.0)


def test_mix_track_is_immutable():
    track = MixerTrack(mono([0.1]), 0.5, 2.0, -0.5)

    for name in ("buffer", "start_seconds", "gain", "pan"):
        with pytest.raises(AttributeError):
            setattr(track, name, 0.0)


@pytest.mark.parametrize("bad", [None, [0.1], np.zeros(3), "buffer", 1.0])
def test_mix_track_non_buffer_rejected(bad):
    with pytest.raises(AudioError):
        MixerTrack(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("start", [0.0, 1e-12, 1.0, 3600.0])
def test_mix_track_start_accepted(start):
    assert MixerTrack(mono([0.1]), start_seconds=start).start_seconds == start


@pytest.mark.parametrize(
    "bad", [-1e-12, -1.0, math.nan, math.inf, -math.inf, "0", None, True, False]
)
def test_mix_track_invalid_start_rejected(bad):
    with pytest.raises(ConfigurationError):
        MixerTrack(mono([0.1]), start_seconds=bad)


@pytest.mark.parametrize("gain", [0.0, 0.5, 1.0, 16.0])
def test_mix_007_track_gain_accepted(gain):
    assert MixerTrack(mono([0.1]), gain=gain).gain == gain


@pytest.mark.parametrize(
    "bad", [-1e-12, -1.0, 16.0000001, 100.0, math.nan, math.inf, "1", None, True, False]
)
def test_mix_007_track_invalid_gain_rejected(bad):
    with pytest.raises(ConfigurationError):
        MixerTrack(mono([0.1]), gain=bad)


@pytest.mark.parametrize("pan", [-1.0, -0.5, 0.0, 0.5, 1.0])
def test_mix_track_pan_accepted(pan):
    assert MixerTrack(mono([0.1]), pan=pan).pan == pan


@pytest.mark.parametrize(
    "bad", [-1.0000001, 1.0000001, 2.0, math.nan, math.inf, -math.inf, "0", None, True, False]
)
def test_mix_track_invalid_pan_rejected(bad):
    with pytest.raises(ConfigurationError):
        MixerTrack(mono([0.1]), pan=bad)


# --- result type -------------------------------------------------------------------------


def test_mix_returns_an_audio_buffer_with_the_common_sample_rate():
    result = mix([mono([0.1, 0.2, 0.3])])

    assert isinstance(result, AudioBuffer)
    assert result.sample_rate == LOW
    assert result.channels == 1
    assert result.samples.shape == (3,)


def test_mix_detailed_returns_a_frozen_result():
    result = AudioMixer().mix_detailed([mono([0.1, 0.2])])

    assert isinstance(result, MixResult)
    assert isinstance(result.buffer, AudioBuffer)
    with pytest.raises(AttributeError):
        result.clipped = True  # type: ignore[misc]


def test_mix_equals_the_buffer_of_mix_detailed():
    tracks = [mono([0.9, 0.9]), mono([0.9, -0.9])]

    assert np.array_equal(mix(tracks).samples, AudioMixer().mix_detailed(tracks).buffer.samples)


def test_mix_accepts_a_tuple_and_bare_buffers():
    result = mix((mono([0.1, 0.2]), MixerTrack(mono([0.3, 0.4]))))

    assert np.allclose(result.samples, [0.4, 0.6], atol=EXACT)


def test_mix_output_is_read_only():
    assert not mix([mono([0.1])]).samples.flags.writeable


def test_mix_single_track_passes_through():
    source = mono([0.1, -0.4, 0.8, 0.0, 0.3])

    assert np.array_equal(mix([source]).samples, source.samples)


def test_mix_is_stateless_and_deterministic():
    mixer = AudioMixer()
    tracks = [tone(220.0), MixerTrack(tone(330.0), 0.1, 0.8, 0.3)]
    first = mixer.mix(tracks, channels=2).samples

    mixer.mix([mono([0.9, 0.9]), mono([0.9, 0.9])])
    second = mixer.mix(tracks, channels=2).samples

    assert np.array_equal(first, second)
    assert np.array_equal(first, AudioMixer().mix(tracks, channels=2).samples)


def test_mix_does_not_modify_the_input_buffers():
    first, second = mono([0.5, 0.5, 0.5]), mono([0.5, 0.5, 0.5])

    mix([first, second])

    assert np.array_equal(first.samples, [0.5, 0.5, 0.5])
    assert np.array_equal(second.samples, [0.5, 0.5, 0.5])


# --- TC-MIX-001: sequential notes --------------------------------------------------------


def test_mix_001_two_sequential_notes_appear_at_their_positions():
    first = mono([0.5] * 50)  # 0.5 s at 100 Hz
    second = mono([-0.25] * 30)

    result = mix([MixerTrack(first), MixerTrack(second, start_seconds=0.5)])

    assert result.frame_count == 80
    assert np.array_equal(result.samples[:50], first.samples)
    assert np.array_equal(result.samples[50:], second.samples)


def test_mix_001_a_gap_between_notes_is_silent():
    result = mix([MixerTrack(mono([0.5] * 10)), MixerTrack(mono([0.5] * 10), start_seconds=0.3)])

    assert result.frame_count == 40
    assert np.array_equal(result.samples[10:30], np.zeros(20))
    assert np.array_equal(result.samples[30:], [0.5] * 10)


def test_mix_001_sequential_notes_do_not_overlap_or_shift():
    first, second = tone(220.0, 0.3), tone(330.0, 0.3)

    result = mix([first, MixerTrack(second, start_seconds=0.3)])

    boundary = round(0.3 * RATE)
    assert result.frame_count == len(first) + len(second)
    assert np.array_equal(result.samples[:boundary], first.samples)
    assert np.array_equal(result.samples[boundary:], second.samples)


def test_mix_001_a_note_is_shifted_by_exactly_its_start():
    note = tone(440.0, 0.1)

    result = mix([MixerTrack(note, start_seconds=0.25)])

    offset = round(0.25 * RATE)
    assert np.all(result.samples[:offset] == 0.0)
    assert np.array_equal(result.samples[offset:], note.samples)


# --- TC-MIX-002: simultaneous notes ------------------------------------------------------


def test_mix_002_simultaneous_notes_are_summed():
    first, second = tone(220.0), tone(330.0)

    result = mix([first, second])

    assert result.frame_count == len(first)
    assert np.allclose(result.samples, first.samples + second.samples, atol=EXACT, rtol=0.0)


def test_mix_002_both_signals_are_represented_in_the_spectrum():
    result = mix([tone(220.0, 1.0), tone(330.0, 1.0)])
    spectrum = np.abs(np.fft.rfft(result.samples))

    assert spectrum[220] > 0.9 * spectrum.max()
    assert spectrum[330] > 0.9 * spectrum.max()


@pytest.mark.parametrize("voices", [4, 8, 32])
def test_mix_002_four_or_more_simultaneous_voices(voices):
    buffers = [tone(110.0 * (index + 1), 0.2, amplitude=0.01) for index in range(voices)]

    result = mix(buffers)

    assert result.frame_count == len(buffers[0])
    expected = sum(buffer.samples for buffer in buffers)
    assert np.allclose(result.samples, expected, atol=EXACT, rtol=0.0)


def test_mix_002_overlapping_notes_of_different_length():
    result = mix([MixerTrack(mono([0.1] * 20)), MixerTrack(mono([0.2] * 20), start_seconds=0.1)])

    assert result.frame_count == 30
    assert np.allclose(result.samples[:10], 0.1, atol=EXACT)
    assert np.allclose(result.samples[10:20], 0.3, atol=EXACT)
    assert np.allclose(result.samples[20:], 0.2, atol=EXACT)


def test_mix_002_sum_follows_the_track_order_and_is_commutative_within_tolerance():
    buffers = [tone(220.0), tone(330.0), tone(440.0)]

    forward = mix(buffers).samples
    backward = mix(list(reversed(buffers))).samples

    assert np.allclose(forward, backward, atol=EXACT, rtol=0.0)


def test_mix_002_output_is_finite_and_in_range_for_a_choir():
    registry = VoiceRegistry(SHIPPED_VOICES)
    buffers = []
    for profile, frequency in zip(registry.list(), (440.0, 330.0, 220.0, 110.0), strict=False):
        buffers.append(HarmonicGenerator().generate(frequency, 0.3, RATE, profile.harmonic_profile))

    result = mix(buffers)

    assert len(buffers) >= 4
    assert np.all(np.isfinite(result.samples))
    assert result.peak <= 1.0 + EXACT


# --- TC-MIX-003: timing preservation -----------------------------------------------------


@pytest.mark.parametrize(
    "start,rate,frame",
    [
        (0.0, 4, 0),
        (0.125, 4, 1),  # 0.5 frames rounds up
        (0.1249, 4, 0),
        (0.375, 4, 2),  # 1.5 frames rounds up
        (0.25, 4, 1),
        (1.0, 4, 4),
        (0.5, 100, 50),
        (0.0049, 100, 0),
        (0.005, 100, 1),
        (1.0, RATE, RATE),
    ],
)
def test_mix_003_start_is_placed_at_the_half_up_rounded_frame(start, rate, frame):
    impulse = AudioBuffer(np.array([0.5]), rate)

    result = mix([MixerTrack(impulse, start_seconds=start)])

    assert result.frame_count == frame + 1
    assert result.samples[frame] == 0.5
    assert np.all(result.samples[:frame] == 0.0)


def test_mix_003_each_buffer_begins_at_its_configured_position():
    starts = [0.0, 0.2, 0.7, 1.1]
    tracks = [
        MixerTrack(mono([0.1 * (index + 1)] * 5), start_seconds=s) for index, s in enumerate(starts)
    ]

    result = mix(tracks)

    for index, start in enumerate(starts):
        frame = round(start * LOW)
        assert np.allclose(result.samples[frame : frame + 5], 0.1 * (index + 1), atol=EXACT)
    assert result.frame_count == round(1.1 * LOW) + 5


def test_mix_003_track_order_does_not_move_events():
    first = MixerTrack(mono([0.2] * 5), start_seconds=0.5)
    second = MixerTrack(mono([0.3] * 5), start_seconds=0.1)

    forward = mix([first, second]).samples
    backward = mix([second, first]).samples

    assert np.allclose(forward, backward, atol=EXACT, rtol=0.0)


def test_mix_003_output_length_follows_the_last_ending_track_even_at_gain_zero():
    result = mix([MixerTrack(mono([0.5] * 10)), MixerTrack(mono([0.5] * 10), 1.0, gain=0.0)])

    assert result.frame_count == 110
    assert np.array_equal(result.samples[10:], np.zeros(100))


def test_mix_003_start_beyond_the_frame_limit_rejected_before_allocating():
    for start in (1e6, 1e300, 1.7e308):
        with pytest.raises(AudioError):
            mix([MixerTrack(mono([0.1]), start_seconds=start)])


def test_mix_003_frame_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.audio.mixer.MAX_FRAMES", 100)

    assert mix([MixerTrack(mono([0.1] * 10), start_seconds=0.9)]).frame_count == 100
    with pytest.raises(AudioError):
        mix([MixerTrack(mono([0.1] * 10), start_seconds=0.91)])


# --- TC-MIX-007: track gain ---------------------------------------------------------------


@pytest.mark.parametrize("gain", [0.0, 0.25, 0.5, 1.0, 1.5])
def test_mix_007_gain_scales_the_track(gain):
    result = mix([MixerTrack(mono([0.2, -0.4]), gain=gain)], clipping="none")

    assert np.allclose(result.samples, gain * np.array([0.2, -0.4]), atol=EXACT, rtol=0.0)


def test_mix_007_gain_is_per_track():
    result = mix([MixerTrack(mono([0.2] * 4), gain=0.5), MixerTrack(mono([0.2] * 4), gain=2.0)])

    assert np.allclose(result.samples, 0.5, atol=EXACT)


def test_mix_007_maximum_gain_is_accepted_and_protected():
    result = mix([MixerTrack(mono([0.5, -0.5]), gain=16.0)])

    assert result.peak == pytest.approx(1.0, abs=1e-9)


# --- TC-MIX-004: clipping detection and protection ---------------------------------------


def test_mix_004_normalize_scales_the_whole_mix_to_a_unit_peak():
    tracks = [mono([0.8, -0.4, 0.2]), mono([0.8, -0.4, 0.2])]

    detail = AudioMixer().mix_detailed(tracks)

    assert detail.peak_before_protection == pytest.approx(1.6, abs=1e-9)
    assert detail.clipped is True
    assert detail.gain_applied == pytest.approx(1.0 / 1.6, abs=1e-12)
    assert detail.buffer.peak == pytest.approx(1.0, abs=1e-9)
    assert np.allclose(detail.buffer.samples, np.array([1.6, -0.8, 0.4]) / 1.6, atol=EXACT)


def test_mix_004_normalize_keeps_the_waveform_shape():
    detail = AudioMixer().mix_detailed([tone(220.0, amplitude=0.9), tone(330.0, amplitude=0.9)])
    raw = tone(220.0, amplitude=0.9).samples + tone(330.0, amplitude=0.9).samples

    scaled = detail.buffer.samples

    assert np.allclose(scaled * np.abs(raw).max(), raw, atol=1e-9)


def test_mix_004_a_mix_within_range_is_not_scaled():
    detail = AudioMixer().mix_detailed([mono([0.3, 0.3]), mono([0.3, -0.3])])

    assert detail.clipped is False
    assert detail.gain_applied == 1.0
    assert detail.clipped_samples == 0
    assert np.allclose(detail.buffer.samples, [0.6, 0.0], atol=EXACT)


def test_mix_004_a_peak_of_exactly_one_is_not_clipping():
    detail = AudioMixer().mix_detailed([mono([0.5, 0.25]), mono([0.5, 0.0])])

    assert detail.peak_before_protection == pytest.approx(1.0, abs=EXACT)
    assert detail.clipped is False
    assert detail.gain_applied == 1.0


def test_mix_004_negative_peaks_are_detected():
    detail = AudioMixer().mix_detailed([mono([-0.9, 0.1]), mono([-0.6, 0.1])])

    assert detail.clipped is True
    assert detail.peak_before_protection == pytest.approx(1.5, abs=1e-9)
    assert detail.buffer.samples[0] == pytest.approx(-1.0, abs=1e-9)


def test_mix_004_clipped_samples_counts_values_above_one_before_protection():
    detail = AudioMixer().mix_detailed([mono([0.9, 0.9, 0.2, -0.9]), mono([0.9, 0.2, 0.2, -0.9])])

    assert detail.clipped_samples == 3  # 1.8, 1.1 and -1.8; 0.4 is within range


def test_mix_004_hard_clip_clamps_and_leaves_other_samples_alone():
    detail = AudioMixer().mix_detailed(
        [mono([0.9, 0.3, -0.9]), mono([0.9, 0.3, -0.9])], clipping="hard_clip"
    )

    assert np.allclose(detail.buffer.samples, [1.0, 0.6, -1.0], atol=EXACT)
    assert detail.clipped is True
    assert detail.clipped_samples == 2
    assert detail.peak_before_protection == pytest.approx(1.8, abs=1e-9)
    assert detail.gain_applied == 1.0


def test_mix_004_none_leaves_headroom_and_still_reports_clipping():
    detail = AudioMixer().mix_detailed([mono([0.8, 0.8]), mono([0.8, 0.8])], clipping="none")

    assert np.allclose(detail.buffer.samples, [1.6, 1.6], atol=EXACT)
    assert detail.clipped is True
    assert detail.gain_applied == 1.0
    assert detail.clipped_samples == 2


@pytest.mark.parametrize("clipping", ["normalize", "hard_clip"])
def test_mix_004_protected_output_never_exceeds_one(clipping):
    generator = np.random.default_rng(1)
    buffers = [mono(generator.uniform(-1.0, 1.0, 500)) for _ in range(16)]

    result = mix([MixerTrack(b, gain=3.0) for b in buffers], clipping=clipping)

    assert np.all(np.isfinite(result.samples))
    assert result.peak <= 1.0 + 1e-9


def test_mix_004_cancelling_tracks_give_silence_without_dividing_by_zero():
    detail = AudioMixer().mix_detailed([mono([0.5, -0.5]), mono([-0.5, 0.5])])

    assert np.array_equal(detail.buffer.samples, [0.0, 0.0])
    assert detail.peak_before_protection == 0.0
    assert detail.clipped is False
    assert detail.gain_applied == 1.0


def test_mix_004_silent_tracks_are_valid():
    detail = AudioMixer().mix_detailed([mono([0.0] * 5), mono([0.0] * 3)])

    assert detail.buffer.frame_count == 5
    assert detail.buffer.peak == 0.0
    assert detail.clipped is False


def test_mix_004_headroom_buffers_are_summed_as_they_are():
    loud = AudioBuffer(np.array([2.0, -2.0]), LOW)  # an AudioBuffer may exceed 1.0

    detail = AudioMixer().mix_detailed([loud], clipping="none")

    assert np.array_equal(detail.buffer.samples, [2.0, -2.0])
    assert detail.clipped_samples == 2


@pytest.mark.parametrize(
    "bad", ["soft", "NORMALIZE", "Normalize", "", None, True, 1, ["normalize"]]
)
def test_mix_004_unknown_clipping_strategy_rejected(bad):
    with pytest.raises(ConfigurationError):
        mix([mono([0.1])], clipping=bad)  # type: ignore[arg-type]


# --- TC-MIX-005: stereo output -----------------------------------------------------------


def test_mix_005_stereo_output_has_the_configured_channels():
    result = mix([mono([0.1, 0.2, 0.3])], channels=2)

    assert result.channels == 2
    assert result.samples.shape == (3, 2)
    assert np.all(np.isfinite(result.samples))


def test_mix_005_mono_track_centre_is_constant_power():
    result = mix([mono([0.4, -0.4, 0.8])], channels=2)

    expected = np.array([0.4, -0.4, 0.8]) / math.sqrt(2.0)
    assert np.allclose(result.samples[:, 0], expected, atol=EXACT)
    assert np.allclose(result.samples[:, 1], expected, atol=EXACT)


@pytest.mark.parametrize("pan,left,right", [(-1.0, 1.0, 0.0), (1.0, 0.0, 1.0)])
def test_mix_005_mono_track_hard_pan(pan, left, right):
    result = mix([MixerTrack(mono([0.5, -0.25]), pan=pan)], channels=2)

    assert np.allclose(result.samples[:, 0], left * np.array([0.5, -0.25]), atol=EXACT)
    assert np.allclose(result.samples[:, 1], right * np.array([0.5, -0.25]), atol=EXACT)


@pytest.mark.parametrize("pan", [-1.0, -0.7, -0.25, 0.0, 0.3, 0.9, 1.0])
def test_mix_005_pan_law_keeps_constant_power(pan):
    result = mix([MixerTrack(mono([0.6]), pan=pan)], channels=2)
    left, right = result.samples[0]

    assert left**2 + right**2 == pytest.approx(0.36, abs=1e-12)
    theta = (pan + 1.0) * math.pi / 4.0
    assert left == pytest.approx(0.6 * math.cos(theta), abs=1e-12)
    assert right == pytest.approx(0.6 * math.sin(theta), abs=1e-12)


def test_mix_005_pan_moves_energy_toward_the_side():
    left_side = mix([MixerTrack(mono([0.5] * 10), pan=-0.5)], channels=2).samples
    right_side = mix([MixerTrack(mono([0.5] * 10), pan=0.5)], channels=2).samples

    assert left_side[0, 0] > left_side[0, 1]
    assert right_side[0, 1] > right_side[0, 0]


def test_mix_005_stereo_track_keeps_its_channels_at_centre():
    result = mix([stereo([0.1, 0.2, 0.3], [-0.1, -0.2, -0.3])], channels=2)

    assert np.array_equal(result.samples[:, 0], [0.1, 0.2, 0.3])
    assert np.array_equal(result.samples[:, 1], [-0.1, -0.2, -0.3])


@pytest.mark.parametrize(
    "pan,left_gain,right_gain",
    [(-1.0, 1.0, 0.0), (-0.5, 1.0, 0.5), (0.0, 1.0, 1.0), (0.5, 0.5, 1.0), (1.0, 0.0, 1.0)],
)
def test_mix_005_stereo_track_pan_is_a_balance(pan, left_gain, right_gain):
    result = mix([MixerTrack(stereo([0.4, 0.4], [0.2, 0.2]), pan=pan)], channels=2)

    assert np.allclose(result.samples[:, 0], 0.4 * left_gain, atol=EXACT)
    assert np.allclose(result.samples[:, 1], 0.2 * right_gain, atol=EXACT)


def test_mix_005_mono_and_stereo_tracks_mix_together():
    result = mix([mono([0.2, 0.2]), stereo([0.1, 0.1], [0.3, 0.3])], channels=2)

    centre = 0.2 / math.sqrt(2.0)
    assert np.allclose(result.samples[:, 0], centre + 0.1, atol=EXACT)
    assert np.allclose(result.samples[:, 1], centre + 0.3, atol=EXACT)


def test_mix_005_stereo_track_into_a_mono_mix_is_averaged():
    result = mix([stereo([0.4, 0.0], [0.2, 0.2])], channels=1)

    assert result.channels == 1
    assert np.allclose(result.samples, [0.3, 0.1], atol=EXACT)


@pytest.mark.parametrize("pan", [-1.0, -0.3, 0.7, 1.0])
def test_mix_005_pan_is_ignored_in_a_mono_mix(pan):
    centred = mix([MixerTrack(mono([0.2, -0.3]), pan=0.0)], channels=1).samples
    panned = mix([MixerTrack(mono([0.2, -0.3]), pan=pan)], channels=1).samples

    assert np.array_equal(centred, panned)
    assert np.array_equal(panned, [0.2, -0.3])


def test_mix_005_stereo_normalization_scales_both_channels_equally():
    detail = AudioMixer().mix_detailed(
        [MixerTrack(mono([0.9, 0.9]), pan=-1.0), MixerTrack(mono([0.9, 0.9]), pan=-1.0)],
        channels=2,
    )

    assert detail.peak_before_protection == pytest.approx(1.8, abs=1e-9)
    assert detail.buffer.peak == pytest.approx(1.0, abs=1e-9)
    assert np.allclose(detail.buffer.samples[:, 1], 0.0, atol=EXACT)


def test_mix_005_stereo_timing_is_preserved():
    result = mix([MixerTrack(stereo([0.5], [0.25]), start_seconds=0.03)], channels=2)

    assert result.frame_count == 4
    assert np.array_equal(result.samples[3], [0.5, 0.25])
    assert np.all(result.samples[:3] == 0.0)


@pytest.mark.parametrize("bad", [0, 3, -1, 1.0, 2.0, "2", None, True, False, [2]])
def test_mix_005_invalid_channel_count_rejected(bad):
    with pytest.raises(ConfigurationError):
        mix([mono([0.1])], channels=bad)  # type: ignore[arg-type]


# --- TC-MIX-006: empty and invalid tracks ------------------------------------------------


@pytest.mark.parametrize("empty", [[], ()])
def test_mix_006_no_tracks_rejected(empty):
    with pytest.raises(AudioError):
        mix(empty)


@pytest.mark.parametrize("bad", [None, "abc", 5, {"a": mono([0.1])}, mono([0.1]), np.zeros(3)])
def test_mix_006_tracks_that_are_not_a_list_or_tuple_rejected(bad):
    with pytest.raises(AudioError):
        mix(bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, [0.1, 0.2], np.zeros(3), "track", 1.0, MixerTrack])
def test_mix_006_members_that_are_not_tracks_rejected(bad):
    with pytest.raises(AudioError):
        mix([mono([0.1]), bad])


def test_mix_006_sample_rate_mismatch_rejected():
    with pytest.raises(AudioError):
        mix([mono([0.1], 100), mono([0.1], 200)])


def test_mix_006_invalid_parameters_are_reported_before_invalid_tracks():
    with pytest.raises(ConfigurationError):
        mix([], channels=3)
    with pytest.raises(ConfigurationError):
        mix([], clipping="soft")  # type: ignore[arg-type]


def test_mix_006_one_frame_tracks_work():
    result = mix([mono([0.2]), mono([0.3])])

    assert result.frame_count == 1
    assert result.samples[0] == pytest.approx(0.5, abs=EXACT)


def test_mix_006_maximum_sample_rate_accepted():
    quiet = AudioBuffer(np.full(100, 0.1), 192000)

    assert mix([quiet, quiet]).sample_rate == 192000


def test_mix_006_a_realistic_multi_track_mix_is_valid():
    buffers = [tone(110.0 * (index + 1), 10.0, amplitude=0.1) for index in range(8)]

    result = mix(
        [MixerTrack(b, start_seconds=0.1 * i, pan=-1 + i / 3.5) for i, b in enumerate(buffers)],
        channels=2,
    )

    assert result.channels == 2
    assert np.all(np.isfinite(result.samples))
    assert result.peak <= 1.0 + 1e-9
