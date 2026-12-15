"""Child process for the peak-memory tests (``test_memory_peak.py``).

Run as ``python memory_probe.py reverb FRAMES [DECAY_SECONDS]`` or
``python memory_probe.py render SECONDS TRACKS REVERB_AMOUNT CHANNELS`` with ``svs`` importable.
It builds its input first, reads the process's peak memory (the operating system's high-water
mark, not ``tracemalloc``, which does not see the FFT library's scratch space), runs the
operation once, reads the peak again and prints one JSON object with the difference. A fresh
process is needed because a high-water mark cannot be reset.

Supported: Windows (peak working set) and Linux (``VmHWM``). Anything else exits with code 3.
"""

from __future__ import annotations

import ctypes
import dataclasses
import json
import sys
from pathlib import Path

import numpy as np

SAMPLE_RATE = 44100
REVERB_DECAY = 1.5
EVENT_SECONDS = 10.0
VOICES = Path(__file__).resolve().parents[2] / "config" / "voices"


def peak_bytes() -> int:
    if sys.platform == "win32":
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        windll = ctypes.WinDLL("kernel32")
        psapi = ctypes.WinDLL("psapi")
        windll.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(Counters),
            wintypes.DWORD,
        ]
        counters = Counters()
        counters.cb = ctypes.sizeof(Counters)
        if not psapi.GetProcessMemoryInfo(
            windll.GetCurrentProcess(), ctypes.byref(counters), counters.cb
        ):
            raise OSError("GetProcessMemoryInfo failed")
        return int(counters.PeakWorkingSetSize)
    if sys.platform.startswith("linux"):
        for line in Path("/proc/self/status").read_text(encoding="ascii").splitlines():
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) * 1024
    raise SystemExit(3)


def measure_reverb(frames: int, decay: float = REVERB_DECAY) -> dict[str, object]:
    from svs.dsp.reverb import ReverbEffect

    samples = np.random.default_rng(0).standard_normal(frames) * 0.1
    before = peak_bytes()
    ReverbEffect(0.3, decay, 0).process(samples, SAMPLE_RATE)
    after = peak_bytes()
    return {"unit_bytes": int(samples.nbytes), "delta": after - before}


def measure_render(seconds: int, tracks: int, reverb: float, channels: int) -> dict[str, object]:
    from svs.composition.models import Composition, Track
    from svs.composition.renderer import OfflineRenderer
    from svs.domain.musical_event import MusicalEvent
    from svs.domain.note_parser import NoteParser
    from svs.voices.registry import VoiceRegistry

    alto = VoiceRegistry(VOICES).get("alto")
    profiles = {f"t{i}": dataclasses.replace(alto, reverb_amount=reverb) for i in range(tracks)}

    class Voices:
        def get(self, voice_id: str) -> object:
            return profiles[voice_id]

    events = tuple(
        MusicalEvent(NoteParser().parse("C4"), EVENT_SECONDS * k, EVENT_SECONDS - 0.1, 0.8)
        for k in range(int(seconds // EVENT_SECONDS))
    )
    composition = Composition(
        "memory", 120.0, tuple(Track(f"t{i}", f"t{i}", events) for i in range(tracks))
    )
    renderer = OfflineRenderer(Voices(), SAMPLE_RATE, REVERB_DECAY)  # type: ignore[arg-type]
    before = peak_bytes()
    audio = renderer.render(composition, channels=channels)
    after = peak_bytes()
    return {"unit_bytes": int(audio.samples.nbytes), "delta": after - before}


def main(argv: list[str]) -> int:
    kind = argv[0]
    if kind == "reverb":
        result = measure_reverb(int(argv[1]), float(argv[2]) if len(argv) > 2 else REVERB_DECAY)
    else:
        result = measure_render(int(argv[1]), int(argv[2]), float(argv[3]), int(argv[4]))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
