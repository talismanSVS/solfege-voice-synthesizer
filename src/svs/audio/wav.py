"""WavOutputAdapter: writes an AudioBuffer as a PCM WAV file (TDD section 32.3).

Plain little-endian PCM (16 or 24 bit) with only the ``fmt `` and ``data`` chunks.
Samples convert as ``rint(x * (2**(bits - 1) - 1))`` (half to even, no dither), so
the same buffer always gives the same bytes. A buffer above full scale is rejected,
not clipped. The file is written to a temporary file in the target directory and moved
into place with ``os.replace``, so a failed export leaves an existing file unchanged.
"""

# Public methods validate untyped runtime input, so isinstance checks on
# annotated parameters are intentional.
# pyright: reportUnnecessaryIsInstance=false

import contextlib
import os
import tempfile
import wave
from pathlib import Path
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray

from svs.audio.buffer import AudioBuffer
from svs.domain.errors import AudioError, ConfigurationError
from svs.domain.numeric import short_repr

SUPPORTED_BIT_DEPTHS = (16, 24)
_SUFFIX = ".wav"


def _target(path: object) -> Path:
    if not isinstance(path, (str, os.PathLike)):
        raise AudioError(f"path must be a str or path-like object, got {short_repr(path)}")
    raw = cast(object, os.fspath(cast(Any, path)))
    if not isinstance(raw, str):
        raise AudioError(f"path must be text, got {short_repr(cast(object, path))}")
    text: str = raw
    if not text.strip() or "\0" in text:
        raise AudioError(f"path must not be empty or contain a null character: {short_repr(text)}")
    target = Path(text)
    if target.suffix.lower() != _SUFFIX:
        raise AudioError(f"The output file name must end in {_SUFFIX}, got {short_repr(text)}")
    if target.is_dir():
        raise AudioError(f"The output path is a directory: {short_repr(text)}")
    if not target.parent.is_dir():
        raise AudioError(f"The output directory does not exist: {short_repr(str(target.parent))}")
    return target


def _encode(samples: NDArray[np.float64], bit_depth: int) -> bytes:
    full_scale = float(2 ** (bit_depth - 1) - 1)
    codes: NDArray[np.int64] = np.rint(samples * full_scale).astype(np.int64).ravel()
    if bit_depth == 16:
        return codes.astype("<i2").tobytes()
    unsigned = (codes & 0xFFFFFF).astype(np.uint32)
    triples = np.empty((unsigned.size, 3), dtype=np.uint8)
    triples[:, 0] = unsigned & 0xFF
    triples[:, 1] = (unsigned >> 8) & 0xFF
    triples[:, 2] = (unsigned >> 16) & 0xFF
    return triples.tobytes()


class WavOutputAdapter:
    def __init__(self, bit_depth: int = 16) -> None:
        if (
            isinstance(bit_depth, bool)
            or not isinstance(bit_depth, int)
            or bit_depth not in SUPPORTED_BIT_DEPTHS
        ):
            raise ConfigurationError(f"bit_depth must be 16 or 24, got {short_repr(bit_depth)}")
        self._bit_depth = bit_depth

    @property
    def bit_depth(self) -> int:
        return self._bit_depth

    def write(self, buffer: AudioBuffer, path: object) -> None:
        if not isinstance(buffer, AudioBuffer):
            raise AudioError(f"buffer must be an AudioBuffer, got {short_repr(buffer)}")
        target = _target(path)
        if float(np.abs(buffer.samples).max()) > 1.0:
            raise AudioError(
                "Samples above full scale (magnitude over 1.0) cannot be written; "
                "apply clipping protection first"
            )
        data = _encode(buffer.samples, self._bit_depth)

        temporary: str | None = None
        try:
            descriptor, temporary = tempfile.mkstemp(
                prefix=".svs-", suffix=".tmp", dir=str(target.parent)
            )
            with os.fdopen(descriptor, "wb") as stream, wave.open(stream, "wb") as writer:
                writer.setnchannels(buffer.channels)
                writer.setsampwidth(self._bit_depth // 8)
                writer.setframerate(buffer.sample_rate)
                writer.writeframes(data)
            os.replace(temporary, target)
            temporary = None
        except (OSError, wave.Error) as error:
            raise AudioError(f"Could not write {short_repr(str(target))}: {error}") from error
        finally:
            if temporary is not None:
                with contextlib.suppress(OSError):
                    os.unlink(temporary)
