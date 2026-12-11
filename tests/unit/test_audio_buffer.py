"""Unit tests for AudioBuffer (QA_TEST_PLAN section 11.1, TC-AUDIO-001 .. 005).

TDD status: GREEN. AudioBuffer is implemented in src/svs/audio/buffer.py and all
tests pass.

Interface (TDD section 30, SAD AudioBuffer, CD section 8, SRS-AUDIO-001):

    svs.audio.buffer.AudioBuffer(samples, sample_rate, channels=1)
        samples            float64 NumPy array, normalized floats (CD section 8)
                           mono: shape (frames,); stereo: shape (frames, 2)
        sample_rate        int from 1 to 192000 Hz (CD section 8)
        channels           1 (mono) or 2 (stereo)  (CD section 8)
        frame_count        number of frames (sample instants)
        len(buffer)        frame_count   (TDD 30.2 "Length")
        duration_seconds   frame_count / sample_rate
        peak               largest absolute sample over all channels
        rms                root mean square over all samples and channels
    svs.domain.errors.AudioError < SVSError   (CD section 3)

Decisions approved by the Product Owner on 2026-12-08 (TDD section 30.1.1, CD
section 8, QA_TEST_PLAN TC-AUDIO-002 and TC-AUDIO-005):
  - NumPy is the array library (pinned in requirements-dev.txt).
  - Module path svs.audio.buffer.
  - Sample layout: 1-D for mono, (frames, 2) for stereo. Duration uses frames,
    not total samples, so a stereo buffer of N frames lasts N / sample_rate.
  - Inputs convertible to a float array (lists, integer arrays) are accepted
    and stored as float64. The buffer copies its input and exposes a read-only
    array, so later changes to the caller's array cannot alter the buffer.
  - Values outside [-1.0, 1.0] are legal in a buffer (mixing headroom);
    clipping protection is applied at the output stage (SRS-AUDIO-005).
  - NaN and infinities are rejected at construction with AudioError.
  - An empty buffer (zero frames) is rejected at construction with AudioError.
  - Invalid sample_rate (non-positive, non-integer, bool), invalid channels
    (not 1 or 2), and a samples shape that does not match `channels` raise
    AudioError.
"""

import math

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import AudioError, SVSError

REL = 1e-12


def sine(frames: int = 100, cycles: int = 1, amplitude: float = 1.0) -> np.ndarray:
    k = np.arange(frames)
    return amplitude * np.sin(2 * math.pi * cycles * k / frames)


# --------------------------------------------------------------------------
# TC-AUDIO-001 - Create Valid Audio Buffer
# --------------------------------------------------------------------------
def test_audio_001_create_mono_buffer():
    samples = sine(44100)

    buffer = AudioBuffer(samples, sample_rate=44100, channels=1)

    assert buffer.sample_rate == 44100
    assert buffer.channels == 1
    assert buffer.frame_count == 44100
    assert len(buffer) == 44100
    np.testing.assert_array_equal(buffer.samples, samples)


def test_audio_001_create_stereo_buffer():
    samples = np.column_stack([sine(1000), sine(1000, cycles=2)])

    buffer = AudioBuffer(samples, sample_rate=48000, channels=2)

    assert buffer.channels == 2
    assert buffer.frame_count == 1000
    assert buffer.samples.shape == (1000, 2)
    np.testing.assert_array_equal(buffer.samples, samples)


def test_audio_001_channels_default_to_mono():
    assert AudioBuffer(sine(10), sample_rate=44100).channels == 1


def test_audio_001_samples_are_float64():
    buffer = AudioBuffer(np.array([0, 1, 0], dtype=np.int16), sample_rate=44100)

    assert buffer.samples.dtype == np.float64
    assert buffer.samples.tolist() == [0.0, 1.0, 0.0]


def test_audio_001_accepts_a_plain_list():
    buffer = AudioBuffer([0.0, 0.5, -0.5], sample_rate=44100)

    assert buffer.samples.tolist() == [0.0, 0.5, -0.5]
    assert buffer.frame_count == 3


def test_audio_001_metadata_and_data_are_consistent():
    buffer = AudioBuffer(np.zeros(8), sample_rate=8000)

    assert buffer.samples.shape[0] == buffer.frame_count == len(buffer)


def test_audio_001_buffer_does_not_alias_the_callers_array():
    source = np.array([0.1, 0.2, 0.3])
    buffer = AudioBuffer(source, sample_rate=44100)

    source[0] = 0.9

    assert buffer.samples[0] == 0.1


def test_audio_001_buffer_samples_are_read_only():
    buffer = AudioBuffer(np.array([0.1, 0.2]), sample_rate=44100)

    with pytest.raises(ValueError):
        buffer.samples[0] = 0.5


@pytest.mark.parametrize("channels,shape", [(1, (4,)), (2, (4, 2))])
def test_audio_001_samples_cannot_be_made_writable_again(channels, shape):
    buffer = AudioBuffer(np.full(shape, 0.1), sample_rate=44100, channels=channels)

    with pytest.raises(ValueError):
        buffer.samples.setflags(write=True)

    assert not buffer.samples.flags.writeable
    assert float(buffer.samples.flat[0]) == 0.1


@pytest.mark.parametrize("rate", [8000, 22050, 44100, 48000, 96000])
def test_audio_001_common_sample_rates_accepted(rate):
    assert AudioBuffer(np.zeros(4), sample_rate=rate).sample_rate == rate


@pytest.mark.parametrize("bad", [0, -44100, 44100.0, 44100.5, "44100", None, True, math.nan])
def test_audio_001_invalid_sample_rate_rejected(bad):
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros(4), sample_rate=bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [0, 3, -1, 1.0, "1", None, True])
def test_audio_001_invalid_channel_count_rejected(bad):
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros(4), sample_rate=44100, channels=bad)  # type: ignore[arg-type]


def test_audio_001_stereo_requires_two_columns():
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros(8), sample_rate=44100, channels=2)  # 1-D for stereo
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros((4, 3)), sample_rate=44100, channels=2)  # wrong width


def test_audio_001_mono_requires_one_dimension():
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros((4, 2)), sample_rate=44100, channels=1)
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros((2, 2, 2)), sample_rate=44100, channels=2)


@pytest.mark.parametrize("bad", [None, "abc", [["a", "b"]], object(), [1.0, "x"]])
def test_audio_001_non_numeric_samples_rejected(bad):
    with pytest.raises(AudioError):
        AudioBuffer(bad, sample_rate=44100)  # type: ignore[arg-type]


def test_audio_001_error_belongs_to_documented_tree():
    assert issubclass(AudioError, SVSError)


# --------------------------------------------------------------------------
# TC-AUDIO-002 - Verify Audio Buffer Duration
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "frames, rate, seconds",
    [
        (44100, 44100, 1.0),
        (22050, 44100, 0.5),
        (88200, 44100, 2.0),
        (48000, 48000, 1.0),
        (1, 44100, 1 / 44100),
        (100, 8000, 0.0125),
        (44100 * 3 + 7, 44100, (44100 * 3 + 7) / 44100),
    ],
)
def test_audio_002_duration_is_frames_over_sample_rate(frames, rate, seconds):
    buffer = AudioBuffer(np.zeros(frames), sample_rate=rate)

    assert buffer.duration_seconds == pytest.approx(seconds, rel=REL)
    assert isinstance(buffer.duration_seconds, float)


def test_audio_002_stereo_duration_counts_frames_not_samples():
    buffer = AudioBuffer(np.zeros((44100, 2)), sample_rate=44100, channels=2)

    assert buffer.duration_seconds == pytest.approx(1.0, rel=REL)
    assert buffer.frame_count == 44100
    assert buffer.samples.size == 88200


def test_audio_002_mono_and_stereo_of_equal_frames_have_equal_duration():
    mono = AudioBuffer(np.zeros(1234), sample_rate=44100)
    stereo = AudioBuffer(np.zeros((1234, 2)), sample_rate=44100, channels=2)

    assert mono.duration_seconds == stereo.duration_seconds


# --------------------------------------------------------------------------
# TC-AUDIO-003 - Reject Invalid Audio Sample Data
# --------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf], ids=["nan", "inf", "-inf"])
@pytest.mark.parametrize("position", [0, 50, 99], ids=["first", "middle", "last"])
def test_audio_003_non_finite_mono_sample_rejected(bad, position):
    samples = sine(100)
    samples[position] = bad

    with pytest.raises(AudioError):
        AudioBuffer(samples, sample_rate=44100)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf], ids=["nan", "inf", "-inf"])
@pytest.mark.parametrize("channel", [0, 1], ids=["left", "right"])
def test_audio_003_non_finite_stereo_sample_rejected(bad, channel):
    samples = np.zeros((100, 2))
    samples[10, channel] = bad

    with pytest.raises(AudioError):
        AudioBuffer(samples, sample_rate=44100, channels=2)


def test_audio_003_list_input_with_non_finite_value_rejected():
    with pytest.raises(AudioError):
        AudioBuffer([0.0, float("nan"), 0.1], sample_rate=44100)


def test_audio_003_error_message_identifies_the_problem():
    samples = np.zeros(10)
    samples[3] = math.nan

    with pytest.raises(AudioError) as excinfo:
        AudioBuffer(samples, sample_rate=44100)

    message = str(excinfo.value).lower()
    assert "finite" in message or "nan" in message
    assert len(message) < 300  # does not dump the sample array


def test_audio_003_failed_construction_leaves_no_partial_state():
    with pytest.raises(AudioError):
        AudioBuffer([math.inf], sample_rate=44100)

    assert AudioBuffer([0.5], sample_rate=44100).peak == 0.5


# --------------------------------------------------------------------------
# TC-AUDIO-004 - Verify Peak and RMS Calculations
# --------------------------------------------------------------------------
def test_audio_004_peak_and_rms_of_known_samples():
    buffer = AudioBuffer([0.5, -1.0, 0.25], sample_rate=44100)

    assert buffer.peak == pytest.approx(1.0, rel=REL)
    assert buffer.rms == pytest.approx(math.sqrt((0.25 + 1.0 + 0.0625) / 3), rel=REL)


def test_audio_004_peak_is_the_largest_absolute_value():
    assert AudioBuffer([-0.8, 0.3], sample_rate=44100).peak == pytest.approx(0.8, rel=REL)
    assert AudioBuffer([0.8, -0.3], sample_rate=44100).peak == pytest.approx(0.8, rel=REL)


def test_audio_004_constant_signal_rms_equals_its_level():
    buffer = AudioBuffer(np.full(1000, 0.5), sample_rate=44100)

    assert buffer.peak == pytest.approx(0.5, rel=REL)
    assert buffer.rms == pytest.approx(0.5, rel=REL)


@pytest.mark.parametrize("amplitude", [1.0, 0.5, 0.1])
def test_audio_004_sine_peak_and_rms(amplitude):
    # Whole number of cycles: RMS of a sine is amplitude / sqrt(2).
    buffer = AudioBuffer(sine(400, cycles=4, amplitude=amplitude), sample_rate=44100)

    assert buffer.peak == pytest.approx(amplitude, rel=1e-3)
    assert buffer.rms == pytest.approx(amplitude / math.sqrt(2), rel=1e-9)


def test_audio_004_silence_has_zero_peak_and_rms():
    buffer = AudioBuffer(np.zeros(100), sample_rate=44100)

    assert buffer.peak == 0.0
    assert buffer.rms == 0.0


def test_audio_004_stereo_values_cover_all_channels():
    samples = np.array([[0.0, 0.5], [0.0, -1.0], [0.0, 0.5]])
    buffer = AudioBuffer(samples, sample_rate=44100, channels=2)

    assert buffer.peak == pytest.approx(1.0, rel=REL)
    # Mean of squares over all six samples: (0.25 + 1.0 + 0.25) / 6.
    assert buffer.rms == pytest.approx(math.sqrt(1.5 / 6), rel=REL)


def test_audio_004_peak_reports_values_beyond_full_scale():
    # A buffer may exceed [-1, 1]; clipping detection reads this value.
    buffer = AudioBuffer([0.2, -1.5, 0.9], sample_rate=44100)

    assert buffer.peak == pytest.approx(1.5, rel=REL)


def test_audio_004_results_are_plain_floats():
    buffer = AudioBuffer([0.5, -0.5], sample_rate=44100)

    assert isinstance(buffer.peak, float)
    assert isinstance(buffer.rms, float)


def test_audio_004_rms_never_exceeds_peak():
    buffer = AudioBuffer(sine(997, cycles=3, amplitude=0.7), sample_rate=44100)

    assert 0 <= buffer.rms <= buffer.peak


# --------------------------------------------------------------------------
# TC-AUDIO-005 - Verify Empty Buffer Handling
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "empty",
    [np.array([]), [], np.zeros(0), np.zeros((0, 2))],
    ids=["empty-array", "empty-list", "zeros-0", "stereo-0-frames"],
)
def test_audio_005_empty_buffer_rejected(empty):
    channels = 2 if np.asarray(empty).ndim == 2 else 1

    with pytest.raises(AudioError) as excinfo:
        AudioBuffer(empty, sample_rate=44100, channels=channels)

    assert "empty" in str(excinfo.value).lower()


def test_audio_005_single_frame_buffer_is_valid():
    buffer = AudioBuffer([0.25], sample_rate=44100)

    assert buffer.frame_count == 1
    assert buffer.peak == 0.25
    assert buffer.rms == 0.25


def test_audio_005_failed_empty_construction_leaves_later_use_unaffected():
    with pytest.raises(AudioError):
        AudioBuffer([], sample_rate=44100)

    assert AudioBuffer([0.5], sample_rate=44100).frame_count == 1


# --- maximum sample rate (approved 2026-12-09) -------------------------------------------


def test_audio_001_maximum_sample_rate_accepted():
    assert AudioBuffer(np.zeros(4), sample_rate=192000).sample_rate == 192000


@pytest.mark.parametrize("rate", [192001, 384000, 10**9, 10**30])
def test_audio_001_sample_rate_above_maximum_rejected(rate):
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros(4), sample_rate=rate)


# --- maximum frame count (approved 2026-12-09) -------------------------------------------


def test_audio_001_frame_count_above_the_maximum_rejected_before_copying():
    # A broadcast view holds no memory, so this checks the size is tested before any copy.
    too_long = np.broadcast_to(np.float64(0.0), (2**25 + 1,))

    with pytest.raises(AudioError):
        AudioBuffer(too_long, sample_rate=44100)


def test_audio_001_frame_count_limit_is_inclusive(monkeypatch):
    monkeypatch.setattr("svs.audio.buffer.MAX_FRAMES", 100)

    assert AudioBuffer(np.zeros(100), sample_rate=44100).frame_count == 100
    with pytest.raises(AudioError):
        AudioBuffer(np.zeros(101), sample_rate=44100)
