"""Unit tests for the WAV exporter (QA_TEST_PLAN section 14.1, TC-WAV-001 to TC-WAV-007).

TDD status: GREEN. The exporter is implemented in src/svs/audio/wav.py and all tests
pass. (Contract approved 2026-12-10; see TDD section 32.3. Each `[DECISION n]` below
was a spec gap in TDD section 32 and is now approved.)

Scope: TC-WAV-001 (valid file), 002 (sample rate), 003 (channel count), 004 (duration),
005 (invalid output path), 006 (source buffer not changed), 007 (bit depth).
Requirements: SRS-AUDIO-002 (WAV generation; default 44.1 kHz, 16-bit PCM, mono or
stereo; 24-bit configurable), SRS-AUDIO-003 (sample rate), SRS-AUDIO-004 (channels),
SRS-REL-002 (isolation), SRS-REL-003 (deterministic output). Design: TDD section 32,
TSD section 35, SAD 22,
CD section 8 (internal samples normalized to [-1, 1]; clipping protection is applied
before WAV export).

Approved interface (TDD 32.1 gives WavOutputAdapter.write(buffer, path) -> None):

    svs.audio.wav.WavOutputAdapter(bit_depth=16)
        write(buffer, path) -> None

    bit_depth  16 (default) or 24
    buffer     an AudioBuffer (mono or stereo)
    path       str or os.PathLike; the file is created or replaced

  - [DECISION 1] Name and place: svs.audio.wav.WavOutputAdapter (the TDD 32.1 name;
    the RTM calls it "WAV Exporter", the QA plan "WAVExporter" and the SAD
    "WavFileOutputAdapter", so those labels need aligning). The adapter is stateless.
    bit_depth is a constructor argument, 16 or 24 only (bool and anything else:
    ConfigurationError).
  - [DECISION 2] Format and sample conversion: a plain PCM WAV file (format tag 1),
    little-endian, with only the `fmt ` and `data` chunks, so its size is exactly
    44 bytes plus the sample data. The sample rate and channel count come from the
    buffer; stereo is interleaved left, right. A value x becomes
    rint(x * full_scale) with full_scale = 2**(bit_depth - 1) - 1 (32767 or 8388607),
    rounding half to even, so 1.0 and -1.0 are +/-full_scale, 0.0 is 0, and the most
    negative code is never used. There is no dither: the same buffer always gives the
    same bytes (SRS-REL-003). The 24-bit samples are three bytes each. The file is written
    with the standard-library `wave` module.
  - [DECISION 3] Range: a buffer holding any value with magnitude above 1.0 (headroom
    that the mixer's "none" strategy can leave) raises AudioError and writes nothing;
    the exporter never clips or wraps silently. Clipping protection is the mixer's job
    (CD section 8), so a caller applies normalize or hard_clip first.
  - [DECISION 4] Path (TC-WAV-005): `path` is a str or os.PathLike whose name ends in
    .wav (case-insensitive), so an export cannot overwrite an arbitrary file type by
    mistake. The parent directory must already exist (nothing is created), and the path
    must not be a directory, empty, or contain a null character. Anything else, a
    non-path, a buffer that is not an AudioBuffer, or an operating system failure
    raises AudioError, and success is never reported when the file was not written.
  - [DECISION 5] Overwrite and failure behavior: an existing file at the path is
    replaced. The data is written to a temporary file in the same directory and moved
    into place with os.replace (the module imports `os`), so a failed export leaves
    any existing file unchanged and no temporary file behind, and a reader never sees
    a half-written file.
  - Validation: the buffer, then the path, then the sample range, all AudioError and
    all before the filesystem is touched.

Files are read back with Python's own `wave` module and, for the header, by parsing the
RIFF bytes directly, so the checks do not depend on the exporter's own reader.
Tolerance: round trip within half a code step (0.5 / full_scale) plus 1e-12.
"""

import math
import struct
import wave
from pathlib import Path

import numpy as np
import pytest

from svs.audio.buffer import AudioBuffer
from svs.audio.mixer import AudioMixer
from svs.audio.wav import WavOutputAdapter
from svs.domain.errors import AudioError, ConfigurationError

RATE = 44100
FULL_SCALE = {16: 32767, 24: 8388607}


def tone(frequency=440.0, duration=0.25, rate=RATE, amplitude=0.8):
    t = np.arange(round(duration * rate)) / rate
    return AudioBuffer(amplitude * np.sin(2.0 * math.pi * frequency * t), rate)


def stereo_tone(duration=0.1, rate=RATE):
    t = np.arange(round(duration * rate)) / rate
    left = 0.6 * np.sin(2.0 * math.pi * 330.0 * t)
    right = -0.3 * np.sin(2.0 * math.pi * 550.0 * t)
    return AudioBuffer(np.column_stack([left, right]), rate, channels=2)


def export(buffer, path, bit_depth=16):
    WavOutputAdapter(bit_depth).write(buffer, path)
    return Path(path)


def decode(data, width, channels):
    """Signed integer codes from raw PCM bytes, shaped (frames,) or (frames, channels)."""
    if width == 2:
        codes = np.frombuffer(data, dtype="<i2").astype(np.int64)
    else:
        raw = np.frombuffer(data, dtype=np.uint8).reshape(-1, 3).astype(np.int64)
        codes = raw[:, 0] | (raw[:, 1] << 8) | (raw[:, 2] << 16)
        codes = np.where(codes >= 1 << 23, codes - (1 << 24), codes)
    return codes if channels == 1 else codes.reshape(-1, channels)


def read_wav(path):
    """(channels, sample_rate, frames, width, codes) from the standard-library reader."""
    with wave.open(str(path), "rb") as reader:
        channels = reader.getnchannels()
        rate = reader.getframerate()
        frames = reader.getnframes()
        width = reader.getsampwidth()
        data = reader.readframes(frames)
    return channels, rate, frames, width, decode(data, width, channels)


def header(path):
    raw = Path(path).read_bytes()
    riff, size, wave_tag = struct.unpack("<4sI4s", raw[:12])
    fmt_tag, fmt_size = struct.unpack("<4sI", raw[12:20])
    fmt, channels, rate, byte_rate, align, bits = struct.unpack("<HHIIHH", raw[20:36])
    data_tag, data_size = struct.unpack("<4sI", raw[36:44])
    return {
        "length": len(raw), "riff": riff, "size": size, "wave": wave_tag, "fmt_tag": fmt_tag,
        "fmt_size": fmt_size, "format": fmt, "channels": channels, "rate": rate,
        "byte_rate": byte_rate, "align": align, "bits": bits, "data_tag": data_tag,
        "data_size": data_size,
    }  # fmt: skip


def decoded(path, bit_depth=16):
    channels, _, _, width, codes = read_wav(path)
    return codes / FULL_SCALE[bit_depth] if width else codes


# --- TC-WAV-007: bit depth (construction; the conversion cases follow below) -----------


def test_wav_007_default_bit_depth_is_16():
    assert WavOutputAdapter().bit_depth == 16


@pytest.mark.parametrize("depth", [16, 24])
def test_wav_007_supported_bit_depths(depth):
    assert WavOutputAdapter(depth).bit_depth == depth


@pytest.mark.parametrize("bad", [0, 8, 12, 20, 32, -16, 16.0, "16", None, True, False, [16]])
def test_wav_007_unsupported_bit_depth_rejected(bad):
    with pytest.raises(ConfigurationError):
        WavOutputAdapter(bad)  # type: ignore[arg-type]


def test_wav_007_bit_depth_is_read_only():
    with pytest.raises(AttributeError):
        WavOutputAdapter().bit_depth = 24  # type: ignore[misc]


# --- TC-WAV-001: valid file --------------------------------------------------------------


def test_wav_001_write_returns_none_and_creates_the_file(tmp_path):
    target = tmp_path / "note.wav"

    assert WavOutputAdapter().write(tone(), target) is None
    assert target.is_file()


@pytest.mark.parametrize("depth", [16, 24])
def test_wav_001_file_is_readable_and_matches_the_buffer(tmp_path, depth):
    source = tone()

    path = export(source, tmp_path / "note.wav", depth)

    channels, rate, frames, width, codes = read_wav(path)
    assert (channels, rate, frames, width) == (1, RATE, len(source), depth // 8)
    error = np.abs(codes / FULL_SCALE[depth] - source.samples).max()
    assert error <= 0.5 / FULL_SCALE[depth] + 1e-12


@pytest.mark.parametrize("depth", [16, 24])
def test_wav_001_header_is_a_plain_pcm_riff_file(tmp_path, depth):
    path = export(tone(), tmp_path / "note.wav", depth)

    info = header(path)
    data_bytes = len(tone()) * (depth // 8)
    assert (info["riff"], info["wave"], info["fmt_tag"], info["data_tag"]) == (
        b"RIFF", b"WAVE", b"fmt ", b"data",
    )  # fmt: skip
    assert info["fmt_size"] == 16 and info["format"] == 1
    assert info["data_size"] == data_bytes
    assert info["length"] == 44 + data_bytes
    assert info["size"] == info["length"] - 8
    assert info["bits"] == depth
    assert info["align"] == depth // 8
    assert info["byte_rate"] == RATE * depth // 8


def test_wav_007_default_output_is_16_bit_pcm(tmp_path):
    path = export(tone(), tmp_path / "default.wav")

    assert header(path)["bits"] == 16


@pytest.mark.parametrize(
    "value,code16,code24",
    [
        (1.0, 32767, 8388607),
        (-1.0, -32767, -8388607),
        (0.0, 0, 0),
        (-0.0, 0, 0),
        (0.5, 16384, 4194304),  # 16383.5 and 4194303.5 round half to even
        (-0.5, -16384, -4194304),
        (1.0 / 32767.0, 1, 256),
        (0.25, 8192, 2097152),  # 8191.75 and 2097151.75
        (1e-9, 0, 0),
    ],
)
def test_wav_007_sample_conversion(tmp_path, value, code16, code24):
    buffer = AudioBuffer(np.array([value, 0.0]), RATE)

    codes16 = read_wav(export(buffer, tmp_path / "a.wav", 16))[4]
    codes24 = read_wav(export(buffer, tmp_path / "b.wav", 24))[4]

    assert codes16[0] == code16
    assert codes24[0] == code24


def test_wav_007_16_bit_codes_round_trip_exactly(tmp_path):
    codes = np.arange(-32767, 32768, 97)
    buffer = AudioBuffer(codes / 32767.0, RATE)

    result = read_wav(export(buffer, tmp_path / "ramp.wav"))[4]

    assert np.array_equal(result, codes)


def test_wav_007_24_bit_codes_round_trip_exactly(tmp_path):
    codes = np.arange(-8388607, 8388608, 100003)
    buffer = AudioBuffer(codes / 8388607.0, RATE)

    result = read_wav(export(buffer, tmp_path / "ramp.wav", 24))[4]

    assert np.array_equal(result, codes)


def test_wav_007_most_negative_code_is_never_written(tmp_path):
    buffer = AudioBuffer(np.array([-1.0, -1.0]), RATE)

    assert read_wav(export(buffer, tmp_path / "low.wav"))[4].min() == -32767


def test_wav_007_16_bit_bytes_are_little_endian(tmp_path):
    path = export(AudioBuffer(np.array([1.0, -1.0, 0.5]), RATE), tmp_path / "bytes.wav")

    data = path.read_bytes()[44:]

    assert data == b"\xff\x7f" + b"\x01\x80" + b"\x00\x40"


def test_wav_007_24_bit_samples_are_three_little_endian_bytes(tmp_path):
    path = export(AudioBuffer(np.array([1.0, -1.0]), RATE), tmp_path / "bytes.wav", 24)

    data = path.read_bytes()[44:]

    assert data == b"\xff\xff\x7f" + b"\x01\x00\x80"


def test_wav_001_a_mixed_buffer_exports(tmp_path):
    mixed = AudioMixer().mix([tone(220.0, amplitude=0.9), tone(330.0, amplitude=0.9)], channels=2)

    path = export(mixed, tmp_path / "mix.wav")

    channels, rate, frames, _, codes = read_wav(path)
    assert (channels, rate, frames) == (2, RATE, len(mixed))
    assert np.abs(codes).max() <= 32767


def test_wav_001_output_is_deterministic(tmp_path):
    source = tone()

    first = export(source, tmp_path / "a.wav").read_bytes()
    second = export(source, tmp_path / "b.wav").read_bytes()

    assert first == second


def test_wav_001_a_long_stereo_buffer_exports(tmp_path):
    t = np.arange(10 * RATE) / RATE
    buffer = AudioBuffer(
        np.column_stack([0.5 * np.sin(2 * math.pi * 220 * t), 0.5 * np.sin(2 * math.pi * 330 * t)]),
        RATE,
        channels=2,
    )

    path = export(buffer, tmp_path / "long.wav", 24)

    assert header(path)["data_size"] == 10 * RATE * 2 * 3


def test_wav_001_accepts_a_string_or_a_path(tmp_path):
    as_text = export(tone(), str(tmp_path / "text.wav"))
    as_path = export(tone(), tmp_path / "path.wav")

    assert as_text.read_bytes() == as_path.read_bytes()


# --- TC-WAV-002: sample rate -------------------------------------------------------------


@pytest.mark.parametrize("rate", [100, 8000, 22050, 44100, 48000, 96000, 192000])
def test_wav_002_file_declares_the_buffer_sample_rate(tmp_path, rate):
    path = export(AudioBuffer(np.linspace(-0.5, 0.5, 64), rate), tmp_path / "rate.wav")

    assert read_wav(path)[1] == rate
    assert header(path)["rate"] == rate


# --- TC-WAV-003: channel count -----------------------------------------------------------


def test_wav_003_mono_file(tmp_path):
    path = export(tone(duration=0.05), tmp_path / "mono.wav")

    assert read_wav(path)[0] == 1
    assert header(path)["channels"] == 1
    assert header(path)["align"] == 2


def test_wav_003_stereo_file(tmp_path):
    path = export(stereo_tone(), tmp_path / "stereo.wav")

    assert read_wav(path)[0] == 2
    assert header(path)["channels"] == 2
    assert header(path)["align"] == 4
    assert header(path)["byte_rate"] == RATE * 4


@pytest.mark.parametrize("depth", [16, 24])
def test_wav_003_stereo_channels_are_interleaved_left_then_right(tmp_path, depth):
    source = stereo_tone()

    path = export(source, tmp_path / "stereo.wav", depth)

    codes = read_wav(path)[4]
    assert codes.shape == (len(source), 2)
    scale = FULL_SCALE[depth]
    assert np.abs(codes[:, 0] / scale - source.samples[:, 0]).max() <= 0.5 / scale + 1e-12
    assert np.abs(codes[:, 1] / scale - source.samples[:, 1]).max() <= 0.5 / scale + 1e-12


def test_wav_003_left_and_right_are_not_swapped(tmp_path):
    buffer = AudioBuffer(np.column_stack([np.full(8, 0.8), np.full(8, -0.2)]), RATE, channels=2)

    codes = read_wav(export(buffer, tmp_path / "lr.wav"))[4]

    assert np.all(codes[:, 0] > 0) and np.all(codes[:, 1] < 0)
    assert np.abs(codes[:, 0]).min() > np.abs(codes[:, 1]).max()


def test_wav_003_first_stereo_frame_bytes(tmp_path):
    buffer = AudioBuffer(np.array([[1.0, -1.0]]), RATE, channels=2)

    data = export(buffer, tmp_path / "frame.wav").read_bytes()[44:]

    assert data == b"\xff\x7f" + b"\x01\x80"


# --- TC-WAV-004: duration ----------------------------------------------------------------


@pytest.mark.parametrize("rate,frames", [(44100, 44100), (44100, 22050), (48000, 12345), (100, 7)])
def test_wav_004_file_duration_matches_the_buffer(tmp_path, rate, frames):
    source = AudioBuffer(np.linspace(-0.9, 0.9, frames), rate)

    _, file_rate, file_frames, _, _ = read_wav(export(source, tmp_path / "d.wav"))

    assert file_frames == source.frame_count
    assert file_frames / file_rate == pytest.approx(source.duration_seconds, abs=1e-12)


def test_wav_004_a_single_frame_file(tmp_path):
    path = export(AudioBuffer(np.array([0.25]), RATE), tmp_path / "one.wav")

    assert read_wav(path)[2] == 1
    assert header(path)["length"] == 46


# --- TC-WAV-005: invalid output path -----------------------------------------------------


def test_wav_005_missing_parent_directory_rejected_and_not_created(tmp_path):
    target = tmp_path / "missing" / "note.wav"

    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(), target)

    assert not (tmp_path / "missing").exists()


def test_wav_005_a_directory_is_not_a_valid_target(tmp_path):
    folder = tmp_path / "folder.wav"
    folder.mkdir()

    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(), folder)

    assert folder.is_dir()
    assert list(folder.iterdir()) == []


@pytest.mark.parametrize("name", ["note.txt", "note", "note.wav.bak", "note.mp3", ".wav.exe"])
def test_wav_005_only_wav_names_are_accepted(tmp_path, name):
    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(), tmp_path / name)

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("name", ["note.wav", "NOTE.WAV", "Note.Wav", "a.b.wav"])
def test_wav_005_wav_extension_is_case_insensitive(tmp_path, name):
    assert export(tone(duration=0.01), tmp_path / name).is_file()


@pytest.mark.parametrize("bad", ["", "   ", ".wav\0", "dir/\0.wav"])
def test_wav_005_empty_or_null_paths_rejected(bad):
    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(duration=0.01), bad)


@pytest.mark.parametrize("bad", [None, 5, 1.5, b"note.wav", ["note.wav"], object()])
def test_wav_005_non_path_rejected(bad):
    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(duration=0.01), bad)  # type: ignore[arg-type]


@pytest.mark.parametrize("bad", [None, "buffer", np.zeros(10), [0.1, 0.2], 1.0])
def test_wav_005_non_buffer_rejected_before_touching_the_filesystem(tmp_path, bad):
    with pytest.raises(AudioError):
        WavOutputAdapter().write(bad, tmp_path / "note.wav")  # type: ignore[arg-type]

    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("peak", [1.0000001, 1.5, -1.0000001, -4.0])
def test_wav_005_samples_beyond_full_scale_rejected_and_nothing_written(tmp_path, peak):
    loud = AudioBuffer(np.array([0.1, peak, 0.2]), RATE)

    with pytest.raises(AudioError):
        WavOutputAdapter().write(loud, tmp_path / "loud.wav")

    assert list(tmp_path.iterdir()) == []


def test_wav_005_full_scale_exactly_is_accepted(tmp_path):
    buffer = AudioBuffer(np.array([1.0, -1.0]), RATE)

    assert export(buffer, tmp_path / "full.wav").is_file()


def test_wav_005_protected_mix_can_always_be_exported(tmp_path):
    loud = [AudioBuffer(np.full(100, 0.9), RATE) for _ in range(4)]

    for strategy in ("normalize", "hard_clip"):
        mixed = AudioMixer().mix(loud, clipping=strategy)
        assert export(mixed, tmp_path / f"{strategy}.wav").is_file()

    with pytest.raises(AudioError):
        WavOutputAdapter().write(AudioMixer().mix(loud, clipping="none"), tmp_path / "none.wav")


def test_wav_005_an_existing_file_is_replaced(tmp_path):
    target = tmp_path / "note.wav"
    target.write_bytes(b"old content" * 1000)

    export(tone(duration=0.01), target)

    assert target.read_bytes()[:4] == b"RIFF"
    assert read_wav(target)[2] == len(tone(duration=0.01))


def test_wav_005_a_failed_export_leaves_an_existing_file_unchanged(tmp_path, monkeypatch):
    target = tmp_path / "note.wav"
    target.write_bytes(b"precious")

    def fail(*args, **kwargs):
        raise OSError("disk went away")

    monkeypatch.setattr("svs.audio.wav.os.replace", fail)

    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(duration=0.01), target)

    assert target.read_bytes() == b"precious"
    assert [entry.name for entry in tmp_path.iterdir()] == ["note.wav"]


@pytest.mark.parametrize("error", [OSError("disk full"), wave.Error("bad frames")])
def test_wav_005_a_write_stage_failure_leaves_an_existing_file_unchanged(
    tmp_path, monkeypatch, error
):
    target = tmp_path / "note.wav"
    target.write_bytes(b"precious")

    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(wave.Wave_write, "writeframes", fail)

    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(duration=0.01), target)

    assert target.read_bytes() == b"precious"
    assert [entry.name for entry in tmp_path.iterdir()] == ["note.wav"]


def test_wav_005_a_write_stage_failure_leaves_no_file_behind(tmp_path, monkeypatch):
    def fail(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(wave.Wave_write, "writeframes", fail)

    with pytest.raises(AudioError):
        WavOutputAdapter(24).write(stereo_tone(), tmp_path / "note.wav")

    assert list(tmp_path.iterdir()) == []


def test_wav_005_a_failed_export_leaves_no_file_behind(tmp_path, monkeypatch):
    def fail(*args, **kwargs):
        raise OSError("disk went away")

    monkeypatch.setattr("svs.audio.wav.os.replace", fail)

    with pytest.raises(AudioError):
        WavOutputAdapter().write(tone(duration=0.01), tmp_path / "note.wav")

    assert list(tmp_path.iterdir()) == []


def test_wav_005_a_successful_export_leaves_only_the_target(tmp_path):
    export(tone(duration=0.01), tmp_path / "note.wav")

    assert [entry.name for entry in tmp_path.iterdir()] == ["note.wav"]


# --- TC-WAV-006: source buffer not changed -----------------------------------------------


@pytest.mark.parametrize("depth", [16, 24])
def test_wav_006_export_does_not_change_the_source_buffer(tmp_path, depth):
    source = stereo_tone()
    before = source.samples.copy()
    rate, channels, frames, peak = (source.sample_rate, source.channels, len(source), source.peak)

    export(source, tmp_path / "note.wav", depth)

    assert np.array_equal(source.samples, before)
    assert (source.sample_rate, source.channels, len(source), source.peak) == (
        rate, channels, frames, peak,
    )  # fmt: skip
    assert not source.samples.flags.writeable


def test_wav_006_a_failed_export_does_not_change_the_source_buffer(tmp_path):
    source = tone()
    before = source.samples.copy()

    with pytest.raises(AudioError):
        WavOutputAdapter().write(source, tmp_path / "missing" / "note.wav")

    assert np.array_equal(source.samples, before)


def test_wav_006_exporting_twice_gives_identical_files(tmp_path):
    source = tone()
    adapter = WavOutputAdapter()

    adapter.write(source, tmp_path / "a.wav")
    adapter.write(source, tmp_path / "b.wav")

    assert (tmp_path / "a.wav").read_bytes() == (tmp_path / "b.wav").read_bytes()


def test_wav_006_one_adapter_keeps_no_state_between_exports(tmp_path):
    adapter = WavOutputAdapter(24)
    adapter.write(stereo_tone(), tmp_path / "first.wav")

    adapter.write(tone(duration=0.05), tmp_path / "second.wav")

    assert header(tmp_path / "second.wav")["channels"] == 1
    assert header(tmp_path / "second.wav")["bits"] == 24
