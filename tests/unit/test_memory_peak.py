"""Tests for the peak memory of reverb and rendering: measurement and regression budgets.

Status: GREEN (characterization: the tests pass against the current code). Proposed by Colin on
2026-12-14; approved by the Product Owner on 2026-12-14 with the changes after Grace's review (the
return code of the fresh-process check, and the reverb decay time as a parameter).
Requirements: SRS-EXP-003 (reverb) and SRS-CORE-003 (offline rendering). No SRS requirement states
a memory budget; the nearest text is TSD 44 ("long compositions shall be designed to avoid
unnecessary duplication of full intermediate buffers"). The "peak reverb memory unmeasured" item
in the RTM and the log (estimated at 1.5 to 2 GB for a maximum-size reverb).
QA cases: TC-MEM-001 to TC-MEM-005 (new). TDD: section 42.6.

There is no approved memory budget, so no test can say what is "acceptable". These tests do two
things: they measure the peak memory of the real code in a fresh child process (see
``memory_probe.py``), and they pin what was measured, with a margin, so that a change that makes
memory use clearly worse fails. They characterize today's behavior; no source change is needed,
and no source change is proposed. Whether the numbers are acceptable is a decision for the
Product Owner (see the findings below).

[DECISION 1] Method. The operating system's peak (Windows: peak working set; Linux: ``VmHWM``)
    is read in a child process before and after one operation; the difference is the extra
    memory the operation needed beyond its input. ``tracemalloc`` is not used: it missed about
    12 percent (7.0 against 8.0 times the input for the reverb) because the FFT library's
    scratch space is outside it. macOS and other systems are skipped with a reason.
[DECISION 2] What is measured: reverb inputs of 4 to 40 MB (2^19 to 5,000,000 frames) and renders
    whose output is 21 MB (mono, 60 seconds) or 42 MB (stereo), so that the whole module takes
    about 35 seconds and the largest measured peak is about 0.4 GB: ``ReverbEffect.process``
    alone, and ``OfflineRenderer.render`` of a 60-second composition (one voice with and without
    reverb, four voices, and four voices in stereo). The maximum size (2^25 frames) is never run;
    its cost is extrapolated from the measured linear factors and recorded in the documents.
[DECISION 3] Budgets (regression guards, about 25 percent above what was measured on Windows with
    Python 3.14 and NumPy 2.5.5, at 100 and 200 seconds; the 60 and 30 second runs used here
    measure a little lower because fixed costs weigh less, so the budgets still guard them).
    The first hosted Linux run (Ubuntu, VmHWM) measured higher in four places, so those budgets
    were raised with that evidence: reverb 10.34 (was 10), render without reverb 8.47 (was 8),
    four voices in stereo 10.48 (was 10), and 1.52 mono buffers per extra track (was 1.5).
    Reverb: at most 12 times the input's bytes (measured 4.3 to 8.7 on Windows, 10.3 on Linux;
    the worst case is when the input plus the impulse response just passes a power of two,
    because the FFT size doubles, which a longer decay time can also cause: 4.3 at 1.5 s and
    8.7 at 10 s for the same 1,990,000 frames). Render, as a multiple of the output's bytes:
    10 for one voice without reverb (measured 6.3 on Windows, 8.5 on Linux), 14 for one voice
    with reverb (11.8), 18 for four voices with reverb (14.8) and 12 for the same in stereo
    (7.7 on Windows, 10.5 on Linux). Memory grows linearly with length and by about one mono
    buffer per extra track, because every track's master stays in memory until the final mix.
    The Linux budgets above were adjusted with the evidence, not silently.
    A second Linux environment (Ubuntu on WSL2, Python 3.14.4, NumPy 2.5.5) measured renders up
    to 20 percent higher than the hosted run: four voices 18.17 (budget was 18), four voices in
    stereo 12.54 (was 12), stereo against mono 1.38 (was 1.3), one voice with reverb 12.67 and
    per extra track 1.83. The budgets became 22, 15, 1.7 (stereo against mono) and 2.2 (per
    extra track), about 20 percent above the highest value seen. Each value is one run, not a
    measured spread.
[DECISION 4] Out of scope: any change to the renderer or the reverb, an estimator, a limit or
    refusal for large renders, chunked or streaming processing, other effects, and time or CPU.
    Recommended follow-ups for the Product Owner: (a) an estimator and a configurable memory
    limit so that an oversized render fails with a clear error instead of exhausting memory;
    (b) reduce the copies (mix tracks incrementally, release event buffers, a lighter FFT
    plan). Neither is part of this proposal.
"""

from __future__ import annotations

import functools
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PROBE = Path(__file__).resolve().parent / "memory_probe.py"
SUPPORTED = sys.platform == "win32" or sys.platform.startswith("linux")
MONO_BYTES_PER_FRAME = 8

pytestmark = pytest.mark.skipif(
    not SUPPORTED, reason="peak memory is measured on Windows and Linux only"
)


@functools.cache
def probe(*arguments: object) -> tuple[int, int]:
    """Runs the probe once per distinct arguments; returns (extra peak bytes, unit bytes)."""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(SRC), env.get("PYTHONPATH", "")])
    done = subprocess.run(
        [sys.executable, str(PROBE), *map(str, arguments)],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    result = json.loads(done.stdout)
    return int(result["delta"]), int(result["unit_bytes"])


def factor(*arguments: object) -> float:
    delta, unit = probe(*arguments)
    return delta / unit


# ---------------------------------------------------------- TC-MEM-001: the measurement


def test_mem_001_the_probe_reports_a_positive_peak_and_the_input_size():
    delta, unit = probe("reverb", 2**20)
    assert unit == 2**20 * MONO_BYTES_PER_FRAME
    assert delta > unit


def test_mem_001_the_probe_measures_a_fresh_process_each_time():
    first = probe("reverb", 2**19)
    second = subprocess.run(
        [sys.executable, str(PROBE), "reverb", str(2**19)],
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": str(SRC)},
        timeout=300,
        check=False,
    )
    assert second.returncode == 0, second.stderr
    again = json.loads(second.stdout)
    assert again["unit_bytes"] == first[1]
    assert again["delta"] == pytest.approx(first[0], rel=0.15)


def test_mem_001_an_unsupported_platform_is_reported_not_guessed():
    text = PROBE.read_text(encoding="utf-8")
    assert "raise SystemExit(3)" in text


# ----------------------------------------------------------- TC-MEM-002: the reverb budget

REVERB_BUDGET = 12.0  # times the input's bytes; Windows 4.3 to 8.7, hosted Linux up to 10.3


@pytest.mark.parametrize("frames", [2**21, 3_000_000, 5_000_000])
def test_mem_002_reverb_stays_within_twelve_times_its_input(frames):
    assert 3.0 <= factor("reverb", frames) <= REVERB_BUDGET


def test_mem_002_the_cost_jumps_when_the_transform_size_doubles():
    # 2**21 frames plus the 1.5 s response pass 2**21, so the FFT is 2**22 long; 3,000,000 frames
    # fit in the same 2**22 transform, so the same transform serves more input per byte.
    assert factor("reverb", 2**21) > factor("reverb", 3_000_000)


def test_mem_002_the_longest_decay_stays_within_the_same_budget():
    assert factor("reverb", 2**21, 10.0) <= REVERB_BUDGET


def test_mem_002_a_longer_decay_can_double_the_cost_by_crossing_a_transform_size():
    # 1,990,000 frames plus a 1.5 s response fit in a 2**21 transform; with the 10 s response
    # (the maximum decay) they need 2**22, so the same input costs about twice as much.
    short, longest = factor("reverb", 1_990_000, 1.5), factor("reverb", 1_990_000, 10.0)
    assert 3.0 <= short <= 6.0
    assert longest <= REVERB_BUDGET
    assert longest > 1.6 * short


def test_mem_002_reverb_memory_grows_linearly_with_the_input():
    small, large = factor("reverb", 2**20), factor("reverb", 2**21)
    assert large == pytest.approx(small, rel=0.15)


# ------------------------------------------------------------ TC-MEM-003: the render budget

RENDERS = {
    "one voice, no reverb": ((60, 1, 0.0, 1), 10.0),
    "one voice, reverb": ((60, 1, 0.3, 1), 14.0),
    "four voices, reverb": ((60, 4, 0.3, 1), 22.0),
    "four voices, reverb, stereo": ((60, 4, 0.3, 2), 15.0),
}


@pytest.mark.parametrize(("arguments", "budget"), list(RENDERS.values()), ids=list(RENDERS))
def test_mem_003_a_render_stays_within_its_budget_of_the_output_size(arguments, budget):
    measured = factor("render", *arguments)
    assert 2.0 <= measured <= budget


# --------------------------------------------------- TC-MEM-004: what the cost depends on


def mono_bytes(arguments: tuple[float, ...]) -> int:
    return probe("render", *arguments)[1] // int(arguments[3])


def test_mem_004_reverb_adds_several_output_sized_buffers():
    plain = probe("render", 60, 1, 0.0, 1)[0]
    reverb = probe("render", 60, 1, 0.3, 1)[0]
    mono = mono_bytes((60, 1, 0.0, 1))
    assert 3.0 * mono <= reverb - plain <= 8.0 * mono


def test_mem_004_each_extra_track_adds_about_one_mono_buffer():
    one = probe("render", 60, 1, 0.3, 1)[0]
    four = probe("render", 60, 4, 0.3, 1)[0]
    mono = mono_bytes((60, 1, 0.3, 1))
    assert 0.5 * mono <= (four - one) / 3 <= 2.2 * mono


def test_mem_004_stereo_costs_little_more_than_mono():
    mono = probe("render", 60, 4, 0.3, 1)[0]
    stereo = probe("render", 60, 4, 0.3, 2)[0]
    assert mono <= stereo <= 1.7 * mono


# ------------------------------------------------------------- TC-MEM-005: linear scaling


def test_mem_005_render_memory_grows_linearly_with_length():
    short, long = factor("render", 50, 1, 0.3, 1), factor("render", 60, 1, 0.3, 1)
    assert short == pytest.approx(long, rel=0.2)
