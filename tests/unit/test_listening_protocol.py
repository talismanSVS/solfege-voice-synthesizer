"""Tests for the listening evaluation protocol: a stimulus package, a form and a scorer.

Status: GREEN. Proposed by Colin on 2026-12-14; approved by the Product Owner on 2026-12-14 with
the threshold of 3 and the additions after Grace's review (package integrity, the non-blind flag).
Requirements: SRS-SYN-003, SRS-SYN-004, SRS-EXP-002, SRS-EXP-003, SRS-EXP-005, SRS-CHOIR-004
(the acceptance halves that signal tests cannot establish) and SRS-CORE-003.
QA cases: TC-LISTEN-001 to TC-LISTEN-008 (new). QA 6.6 and 17.7, QMP 47 to 49, TC-FORM-002.
TDD: section 42.5.

The automated suite measures signals; whether the output sounds right needs people. These tests
do not replace that. They verify the *instrument*: a repeatable stimulus package a reviewer can
play, a blank form bound to that exact package, and a scorer that turns a completed form into
the QMP's Pass / Fail / Needs Review plus per-requirement evidence. Nothing here judges sound.

[DECISION 1] Where. A new module ``svs.evaluation`` (not exported from ``svs.__all__``, not part
    of the ``svs`` command): ``build_listening_package(directory, voices_directory=None,
    sample_rate=44100, seed=0) -> Path`` (returns the manifest path), ``evaluate_record(record,
    package_directory) -> EvaluationSummary`` and ``main(argv=None) -> int`` for
    ``python -m svs.evaluation prepare DIR`` and ``summarize --record FILE --package DIR``.
    Alternative: new ``svs`` subcommands. Rejected: they would widen the approved CLI contract
    (TC-CLI) for a developer tool.
[DECISION 2] The package. 22 fixed stimuli, each rendered by the real offline renderer from the
    shipped voices: seven Fixed-Do syllables (alto, C4 to B4), an ascending scale, one Do per
    voice, a sustained note, vibrato off and on, breathiness none, default and high (0.5),
    reverb off and on, and a four-voice chord in mono and in stereo. The A/B pairs differ in one
    voice-profile field only (recorded in the manifest as ``overrides``). WAV files are 16-bit,
    rendered at the real output levels (no loudness matching, so the reviewer hears what the
    product produces; the manifest records peak and RMS). The manifest has no timestamps and no
    paths, so the same inputs give byte-identical files.
[DECISION 3] Eleven categories: the ten in QA 17.7 plus ``Stereo Placement``. QA 17.7 has no
    stereo row, yet SRS-CHOIR-004 needs one, and the shipped voices all have pan 0, so the
    stereo stimulus sets its own pans (soprano -0.6, alto -0.2, tenor 0.2, bass 0.6) and records
    them. QA 17.7 would gain the row on approval.
[DECISION 4] The form and the scoring rule. Scores are integers 1 to 5 (QMP 49); every
    (stimulus, category) row in the manifest must be scored; a score of 2 or lower needs a
    comment. Result: any 1 gives ``Fail``; otherwise any 2 gives ``Needs Review``; otherwise
    ``Pass`` (3, "Acceptable", is the QMP's agreed minimum). Per-requirement results use the same
    rule over the rows of the categories mapped to it (``REQUIREMENTS``). The scorer reports
    evidence only: it never edits the RTM, and one reviewer's Pass does not by itself move a
    requirement to Covered.
[DECISION 5] Binding and privacy. The form carries the SHA-256 of the manifest, and the scorer
    rejects a record made for another package. The reviewer is an opaque ``reviewer_id`` (1 to 64
    of letters, digits, ``_``, ``-``; no name or email), plus date, playback equipment and volume
    setting (QA 17.7 asks for both). Unknown keys are rejected. Errors are ``ValidationError``.
[DECISION 6] Safety. ``prepare`` refuses a directory that exists and is not empty, renders
    everything before writing anything (a failure leaves no directory), and never overwrites.
    ``summarize`` exits 0 whenever it computes a result (the outcome is data on stdout), 1 for an
    ``SVSError`` and 2 for usage errors, like the main CLI.
[DECISION 7] Integrity (added after Grace's review). ``evaluate_record`` first checks every WAV
    in the manifest against its recorded SHA-256, so a score cannot be accepted for a changed or
    missing stimulus; a manifest ``file`` must be a plain ``.wav`` name. Extra files in the
    directory are ignored. ``summarize`` fails with exit 1 for the same reasons.
[DECISION 8] The protocol is not blind (added after Grace's review). The manifest says
    ``"blind": false``, the summary has ``blind`` and ``summarize`` prints ``blind: no`` on its
    second line, so a comparative A/B score is never read as a blind result.
[DECISION 9] Out of scope: recording the listening session itself, multiple reviewers, a
    statistical aggregate across reviewers, an ABX or blind test, a GUI, and the numeric
    baselines of QA 17.8. The first real listening evaluation stays a manual step by the Product
    Owner or a reviewer they name; these tests only make it repeatable.
"""

from __future__ import annotations

import copy
import dataclasses
import hashlib
import json
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path
from typing import Any

import numpy as np
import pytest

import svs
from svs.domain.errors import (
    AudioError,
    ValidationError,
    VoiceNotFoundError,
)
from svs.domain.note_parser import NoteParser
from svs.evaluation import (
    CATEGORIES,
    MIN_PASSING_SCORE,
    REQUIREMENTS,
    EvaluationSummary,
    build_listening_package,
    evaluate_record,
    main,
)
from svs.solfege.mapper import FixedDoMapper
from svs.voices.registry import VoiceRegistry

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
SHIPPED_VOICES = ROOT / "config" / "voices"
REGISTRY = VoiceRegistry(SHIPPED_VOICES)
SYLLABLES = ("do", "re", "mi", "fa", "sol", "la", "ti")
STIMULUS_IDS = (
    *(f"syllable-{s}" for s in SYLLABLES),
    "scale-ascending",
    "voice-soprano",
    "voice-alto",
    "voice-tenor",
    "voice-bass",
    "sustained-note",
    "vibrato-off",
    "vibrato-on",
    "breathiness-none",
    "breathiness-default",
    "breathiness-high",
    "reverb-off",
    "reverb-on",
    "choir-mono",
    "choir-stereo",
)
EXPECTED_CATEGORIES = (
    "Pitch",
    "Solfège Identity",
    "Vowel Quality",
    "Consonant Articulation",
    "Envelope",
    "Vibrato",
    "Breathiness",
    "Effects",
    "Artifacts",
    "Stereo Placement",
    "Overall Quality",
)


# ---------------------------------------------------------------------------- helpers


@pytest.fixture(scope="module")
def package(tmp_path_factory: pytest.TempPathFactory) -> Path:
    directory = tmp_path_factory.mktemp("listening") / "package"
    build_listening_package(directory)
    return directory


def manifest_of(package: Path) -> dict[str, Any]:
    return json.loads((package / "manifest.json").read_text(encoding="utf-8"))


def entry(package: Path, stimulus_id: str) -> dict[str, Any]:
    return next(e for e in manifest_of(package)["stimuli"] if e["id"] == stimulus_id)


def read_wav(path: Path) -> tuple[int, int, np.ndarray]:
    """Returns (sample rate, channels, samples shaped (frames, channels)) as float."""
    with wave.open(str(path), "rb") as handle:
        assert handle.getsampwidth() == 2
        channels, rate, frames = handle.getnchannels(), handle.getframerate(), handle.getnframes()
        raw = handle.readframes(frames)
    data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    return rate, channels, data.reshape(-1, channels)


def mono(package: Path, stimulus_id: str) -> tuple[int, np.ndarray]:
    rate, channels, data = read_wav(package / f"{stimulus_id}.wav")
    assert channels == 1
    return rate, data[:, 0]


def fundamental_swing(signal: np.ndarray, rate: int, f0: float) -> float:
    """Standard deviation (Hz) of the instantaneous frequency near ``f0`` over 0.5 s to 2.5 s."""
    segment = signal[int(0.5 * rate) : int(2.5 * rate)]
    spectrum = np.fft.fft(segment)
    freqs = np.fft.fftfreq(len(segment), 1.0 / rate)
    keep = (freqs > 0.7 * f0) & (freqs < 1.4 * f0)
    analytic = np.fft.ifft(np.where(keep, 2.0 * spectrum, 0.0))
    phase = np.unwrap(np.angle(analytic))
    inst = np.diff(phase) * rate / (2.0 * np.pi)
    trim = len(inst) // 20
    return float(np.std(inst[trim:-trim]))


def high_band_ratio(signal: np.ndarray, rate: int) -> float:
    """Share of the energy between 4 kHz and 8 kHz over 0.3 s to 1.7 s."""
    segment = signal[int(0.3 * rate) : int(1.7 * rate)]
    power = np.abs(np.fft.rfft(segment)) ** 2
    freqs = np.fft.rfftfreq(len(segment), 1.0 / rate)
    return float(power[(freqs >= 4000) & (freqs <= 8000)].sum() / power.sum())


def centroid(signal: np.ndarray, rate: int) -> float:
    segment = signal[int(0.5 * rate) : int(1.5 * rate)]
    magnitude = np.abs(np.fft.rfft(segment))
    freqs = np.fft.rfftfreq(len(segment), 1.0 / rate)
    return float((freqs * magnitude).sum() / magnitude.sum())


def blank_form(package: Path) -> dict[str, Any]:
    return json.loads((package / "evaluation_form.json").read_text(encoding="utf-8"))


def filled(package: Path, score: int = 4) -> dict[str, Any]:
    record = blank_form(package)
    record["reviewer"] = {
        "reviewer_id": "reviewer-01",
        "date": "2026-12-14",
        "playback_equipment": "Closed-back headphones, model unspecified",
        "volume_setting": "40 percent system volume",
    }
    for row in record["scores"]:
        row["score"] = score
    return record


def set_score(record: dict[str, Any], stimulus: str, category: str, score: int, comment: str = "x"):
    for row in record["scores"]:
        if row["stimulus"] == stimulus and row["category"] == category:
            row["score"], row["comment"] = score, comment
            return
    raise AssertionError((stimulus, category))


# ----------------------------------------------------- TC-LISTEN-001: the public contract


def test_listen_001_the_categories_are_the_eleven_in_order():
    assert tuple(CATEGORIES) == EXPECTED_CATEGORIES


def test_listen_001_the_minimum_passing_score_is_acceptable():
    assert MIN_PASSING_SCORE == 3


def test_listen_001_requirements_map_categories_to_srs_ids():
    assert {k: tuple(v) for k, v in REQUIREMENTS.items()} == {
        "Vowel Quality": ("SRS-SYN-003",),
        "Envelope": ("SRS-SYN-004",),
        "Vibrato": ("SRS-EXP-002",),
        "Breathiness": ("SRS-EXP-005",),
        "Effects": ("SRS-EXP-003",),
        "Stereo Placement": ("SRS-CHOIR-004",),
        "Overall Quality": ("SRS-CORE-003",),
    }


def test_listen_001_the_module_is_not_part_of_the_public_api():
    assert "evaluation" not in svs.__all__
    assert not hasattr(svs, "build_listening_package")


# ------------------------------------------------------ TC-LISTEN-002: the stimulus package


def test_listen_002_building_returns_the_manifest_path_and_writes_exactly_the_files(package):
    names = {p.name for p in package.iterdir()}
    assert names == {f"{i}.wav" for i in STIMULUS_IDS} | {"manifest.json", "evaluation_form.json"}


def test_listen_002_the_manifest_lists_the_fixed_stimulus_set_in_order(package):
    assert [e["id"] for e in manifest_of(package)["stimuli"]] == list(STIMULUS_IDS)


def test_listen_002_the_manifest_records_how_the_package_was_made(package):
    manifest = manifest_of(package)
    assert manifest["format"] == 1
    assert manifest["software_version"] == svs.__version__
    assert (manifest["sample_rate"], manifest["bit_depth"], manifest["seed"]) == (44100, 16, 0)
    assert manifest["categories"] == list(EXPECTED_CATEGORIES)
    assert manifest["blind"] is False


def test_listen_002_every_category_is_covered_by_a_stimulus(package):
    covered = {c for e in manifest_of(package)["stimuli"] for c in e["categories"]}
    assert covered == set(EXPECTED_CATEGORIES)


@pytest.mark.parametrize("category", ["Vowel Quality", "Consonant Articulation", "Pitch"])
def test_listen_002_all_seven_syllables_are_scored_for(package, category):
    scored = {e["id"] for e in manifest_of(package)["stimuli"] if category in e["categories"]}
    assert {f"syllable-{s}" for s in SYLLABLES} <= scored


@pytest.mark.parametrize("stimulus_id", STIMULUS_IDS)
def test_listen_002_each_wav_matches_its_manifest_entry(package, stimulus_id):
    item = entry(package, stimulus_id)
    path = package / item["file"]
    rate, channels, data = read_wav(path)
    assert item["file"] == f"{stimulus_id}.wav"
    assert item["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert (rate, channels, data.shape[0]) == (44100, item["channels"], item["frames"])
    assert item["duration_seconds"] == pytest.approx(data.shape[0] / rate)
    assert item["peak"] == pytest.approx(float(np.max(np.abs(data))), abs=1e-3)
    assert item["rms"] == pytest.approx(float(np.sqrt(np.mean(data * data))), abs=1e-3)
    assert item["peak"] <= 1.0
    assert item["rms"] > 0.001
    assert item["description"]


def test_listen_002_syllable_stimuli_really_sing_the_syllable_they_are_named_for(package):
    for syllable in SYLLABLES:
        item = entry(package, f"syllable-{syllable}")
        (voice,) = item["voices"]
        (note,) = voice["notes"]
        assert voice["voice_id"] == "alto"
        assert FixedDoMapper().map(NoteParser().parse(note)).syllable.lower() == syllable


def test_listen_002_every_note_is_inside_its_voice_range(package):
    for item in manifest_of(package)["stimuli"]:
        for voice in item["voices"]:
            profile = REGISTRY.get(voice["voice_id"])
            for note in voice["notes"]:
                frequency = NoteParser().parse(note).frequency
                assert profile.minimum_frequency <= frequency <= profile.maximum_frequency


def test_listen_002_the_scale_is_an_ascending_octave_and_each_voice_gets_its_own_stimulus(package):
    (voice,) = entry(package, "scale-ascending")["voices"]
    assert voice["notes"] == ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
    for name in ("soprano", "alto", "tenor", "bass"):
        (only,) = entry(package, f"voice-{name}")["voices"]
        assert only["voice_id"] == name


def test_listen_002_ab_pairs_differ_in_one_recorded_profile_field(package):
    expected = {
        "vibrato-off": {"vibrato_enabled": False},
        "vibrato-on": {},
        "breathiness-none": {"breathiness": 0.0},
        "breathiness-default": {},
        "breathiness-high": {"breathiness": 0.5},
        "reverb-off": {"reverb_amount": 0.0},
        "reverb-on": {},
    }
    for stimulus_id, overrides in expected.items():
        (voice,) = entry(package, stimulus_id)["voices"]
        assert voice["voice_id"] == "alto"
        assert voice["overrides"] == overrides
    for pair in (("vibrato-off", "vibrato-on"), ("reverb-off", "reverb-on")):
        a, b = (entry(package, i)["voices"][0]["notes"] for i in pair)
        assert a == b


def test_listen_002_the_manifest_and_form_contain_no_paths_or_personal_data(package):
    for name in ("manifest.json", "evaluation_form.json"):
        text = (package / name).read_text(encoding="utf-8")
        assert str(package.parent) not in text
        assert str(Path.home()) not in text
        assert "@" not in text
        assert "\\" not in text


def test_listen_002_building_twice_gives_identical_bytes_and_the_cli_matches(
    package, tmp_path, capsys
):
    target = tmp_path / "again"
    assert main(["prepare", str(target)]) == 0
    assert capsys.readouterr().out.strip() == str(target / "manifest.json")
    first = sorted(p.name for p in package.iterdir())
    assert sorted(p.name for p in target.iterdir()) == first
    for name in first:
        assert (target / name).read_bytes() == (package / name).read_bytes()


def test_listen_002_the_sample_rate_and_seed_are_options_and_the_seed_changes_the_noise(
    package, tmp_path
):
    other = tmp_path / "low"
    build_listening_package(other, sample_rate=22050, seed=3)
    manifest = manifest_of(other)
    assert (manifest["sample_rate"], manifest["seed"]) == (22050, 3)
    rate, _, _ = read_wav(other / "syllable-do.wav")
    assert rate == 22050
    again = tmp_path / "seeded"
    build_listening_package(again, seed=1)
    assert manifest_of(again)["seed"] == 1
    assert (again / "breathiness-default.wav").read_bytes() != (
        package / "breathiness-default.wav"
    ).read_bytes()


def test_listen_002_the_given_voices_directory_is_used(package, tmp_path):
    voices = tmp_path / "voices"
    voices.mkdir()
    for source in SHIPPED_VOICES.glob("*.json"):
        document = json.loads(source.read_text(encoding="utf-8"))
        if document["voice_id"] == "alto":
            document["harmonics"] = [1.0, 0.0, 0.0, 0.0, 0.5]
        (voices / source.name).write_text(json.dumps(document), encoding="utf-8")
    target = tmp_path / "custom"
    build_listening_package(target, voices_directory=voices)
    assert (target / "syllable-do.wav").read_bytes() != (package / "syllable-do.wav").read_bytes()
    assert (target / "voice-bass.wav").read_bytes() == (package / "voice-bass.wav").read_bytes()


def test_listen_002_a_non_empty_directory_is_refused_and_left_alone(tmp_path):
    (tmp_path / "keep.txt").write_text("mine", encoding="utf-8")
    with pytest.raises(ValidationError, match="empty"):
        build_listening_package(tmp_path)
    assert [p.name for p in tmp_path.iterdir()] == ["keep.txt"]
    assert (tmp_path / "keep.txt").read_text(encoding="utf-8") == "mine"


def test_listen_002_a_file_where_the_directory_should_be_is_refused(tmp_path):
    target = tmp_path / "file.txt"
    target.write_text("x", encoding="utf-8")
    with pytest.raises(ValidationError):
        build_listening_package(target)
    assert target.read_text(encoding="utf-8") == "x"


def test_listen_002_an_existing_empty_directory_is_accepted(tmp_path):
    target = tmp_path / "empty"
    target.mkdir()
    build_listening_package(target, sample_rate=8000)
    assert (target / "manifest.json").is_file()


def test_listen_002_a_failure_before_any_write_leaves_no_directory(tmp_path):
    voices = tmp_path / "voices"
    voices.mkdir()
    for source in SHIPPED_VOICES.glob("*.json"):
        if source.stem != "bass":
            (voices / source.name).write_bytes(source.read_bytes())
    target = tmp_path / "never"
    with pytest.raises(VoiceNotFoundError):
        build_listening_package(target, voices_directory=voices)
    assert not target.exists()


def test_listen_002_an_invalid_sample_rate_leaves_no_directory(tmp_path):
    target = tmp_path / "never"
    with pytest.raises(AudioError):
        build_listening_package(target, sample_rate=0)
    assert not target.exists()


# ------------------------------------------- TC-LISTEN-003: the stimuli really differ as named


def test_listen_003_vibrato_on_moves_the_pitch_and_vibrato_off_does_not(package):
    rate, off = mono(package, "vibrato-off")
    _, on = mono(package, "vibrato-on")
    assert len(on) == len(off)
    assert not np.array_equal(on, off)
    f0 = NoteParser().parse("A4").frequency
    assert fundamental_swing(on, rate, f0) > 3.0 * fundamental_swing(off, rate, f0)


def test_listen_003_breathiness_rises_from_none_to_default_to_high(package):
    ratios = []
    for name in ("none", "default", "high"):
        rate, signal = mono(package, f"breathiness-{name}")
        ratios.append(high_band_ratio(signal, rate))
    assert ratios[0] < ratios[1] < ratios[2]


def test_listen_003_reverb_on_keeps_a_tail_that_reverb_off_does_not(package):
    off, on = entry(package, "reverb-off"), entry(package, "reverb-on")
    assert off["frames"] == round(1.5 * 44100)
    assert on["frames"] - off["frames"] >= 44100
    rate, signal = mono(package, "reverb-on")
    tail = signal[int(1.6 * rate) : int(2.2 * rate)]
    assert float(np.sqrt(np.mean(tail * tail))) > 1e-4


def test_listen_003_the_stereo_chord_is_stereo_with_the_recorded_pans_and_the_mono_one_is_not(
    package,
):
    stereo, flat = entry(package, "choir-stereo"), entry(package, "choir-mono")
    assert (stereo["channels"], flat["channels"]) == (2, 1)
    voices = {v["voice_id"]: v["pan"] for v in stereo["voices"]}
    assert voices == {"soprano": -0.6, "alto": -0.2, "tenor": 0.2, "bass": 0.6}
    assert [v["voice_id"] for v in stereo["voices"]] == ["soprano", "alto", "tenor", "bass"]
    assert {v["pan"] for v in flat["voices"]} == {0.0}


def test_listen_003_the_stereo_chord_places_the_high_voice_left_and_the_low_voice_right(package):
    rate, _, data = read_wav(package / "choir-stereo.wav")
    left, right = data[:, 0], data[:, 1]
    assert float(np.sqrt(np.mean(left * left))) > 0.001
    assert float(np.sqrt(np.mean(right * right))) > 0.001
    assert not np.array_equal(left, right)
    assert centroid(left, rate) > centroid(right, rate)


# ------------------------------------------------------------ TC-LISTEN-004: the blank form


def test_listen_004_the_blank_form_is_bound_to_the_manifest(package):
    form = blank_form(package)
    digest = hashlib.sha256((package / "manifest.json").read_bytes()).hexdigest()
    assert form["format"] == 1
    assert form["package_digest"] == digest
    assert form["reviewer"] == {
        "reviewer_id": None,
        "date": None,
        "playback_equipment": None,
        "volume_setting": None,
    }
    assert form["scale"] == {
        "1": "Unacceptable",
        "2": "Poor",
        "3": "Acceptable",
        "4": "Good",
        "5": "Excellent",
    }
    assert form["defect_reference"] == ""


def test_listen_004_the_form_has_one_unscored_row_per_stimulus_and_category(package):
    rows = blank_form(package)["scores"]
    wanted = [(e["id"], c) for e in manifest_of(package)["stimuli"] for c in e["categories"]]
    assert [(r["stimulus"], r["category"]) for r in rows] == wanted
    assert len(rows) == 48
    assert all(r["score"] is None and r["comment"] == "" for r in rows)
    assert all(set(r) == {"stimulus", "category", "score", "comment"} for r in rows)


# ---------------------------------------------------- TC-LISTEN-005: validating a record


def test_listen_005_a_complete_record_is_accepted(package):
    summary = evaluate_record(filled(package), package)
    assert isinstance(summary, EvaluationSummary)
    assert summary.result == "Pass"
    assert summary.reviewer_id == "reviewer-01"
    assert summary.package_digest == blank_form(package)["package_digest"]
    assert dict(summary.category_minimums) == dict.fromkeys(EXPECTED_CATEGORIES, 4)
    assert set(summary.requirement_results) == {r for ids in REQUIREMENTS.values() for r in ids}
    assert set(summary.requirement_results.values()) == {"Pass"}


def test_listen_005_a_record_file_is_accepted_as_a_path(package, tmp_path):
    path = tmp_path / "record.json"
    path.write_text(json.dumps(filled(package)), encoding="utf-8")
    assert evaluate_record(path, package).result == "Pass"
    assert evaluate_record(str(path), package).result == "Pass"


def test_listen_005_the_record_is_not_modified(package):
    record = filled(package)
    before = copy.deepcopy(record)
    evaluate_record(record, package)
    assert record == before


def test_listen_005_the_package_is_not_modified(package):
    snapshot = {p.name: p.read_bytes() for p in package.iterdir()}
    evaluate_record(filled(package), package)
    assert {p.name: p.read_bytes() for p in package.iterdir()} == snapshot


def _drop_row(record):
    record["scores"].pop(5)


def _duplicate_row(record):
    record["scores"].append(dict(record["scores"][0]))


def _unknown_stimulus(record):
    record["scores"][0]["stimulus"] = "syllable-xx"


def _wrong_category(record):
    record["scores"][0]["category"] = "Effects"


def _row_key(record):
    record["scores"][0]["notes"] = "extra"


def _top_key(record):
    record["extra"] = 1


def _reviewer_key(record):
    record["reviewer"]["name"] = "A. Person"


INVALID_RECORDS = [
    ("score-zero", lambda r: r["scores"][0].update(score=0), "scores\\[0\\]"),
    ("score-six", lambda r: r["scores"][0].update(score=6), "scores\\[0\\]"),
    ("score-float", lambda r: r["scores"][0].update(score=3.5), "scores\\[0\\]"),
    ("score-string", lambda r: r["scores"][0].update(score="4"), "scores\\[0\\]"),
    ("score-bool", lambda r: r["scores"][0].update(score=True), "scores\\[0\\]"),
    ("score-unscored", lambda r: r["scores"][3].update(score=None), "scores\\[3\\]"),
    ("row-missing", _drop_row, "missing"),
    ("row-duplicate", _duplicate_row, "duplicate"),
    ("row-unknown-stimulus", _unknown_stimulus, "unknown"),
    ("row-wrong-category", _wrong_category, "unknown"),
    ("row-extra-key", _row_key, "scores\\[0\\]"),
    ("row-not-object", lambda r: r["scores"].__setitem__(0, 4), "scores\\[0\\]"),
    ("scores-not-list", lambda r: r.update(scores={}), "scores"),
    ("top-extra-key", _top_key, "extra"),
    ("wrong-digest", lambda r: r.update(package_digest="0" * 64), "package_digest"),
    ("missing-digest", lambda r: r.pop("package_digest"), "package_digest"),
    ("wrong-format", lambda r: r.update(format=2), "format"),
    ("missing-scale", lambda r: r.pop("scale"), "scale"),
    ("wrong-scale", lambda r: r["scale"].update({"1": "Excellent"}), "scale"),
    ("reviewer-key", _reviewer_key, "reviewer"),
    ("reviewer-missing", lambda r: r.pop("reviewer"), "reviewer"),
    ("id-missing", lambda r: r["reviewer"].update(reviewer_id=None), "reviewer_id"),
    ("id-email", lambda r: r["reviewer"].update(reviewer_id="a@b.co"), "reviewer_id"),
    ("id-space", lambda r: r["reviewer"].update(reviewer_id="two words"), "reviewer_id"),
    ("id-too-long", lambda r: r["reviewer"].update(reviewer_id="a" * 65), "reviewer_id"),
    ("date-month", lambda r: r["reviewer"].update(date="2026-13-01"), "date"),
    ("date-format", lambda r: r["reviewer"].update(date="12/01/2026"), "date"),
    ("date-missing", lambda r: r["reviewer"].update(date=None), "date"),
    ("equipment-blank", lambda r: r["reviewer"].update(playback_equipment=" "), "equipment"),
    ("equipment-long", lambda r: r["reviewer"].update(playback_equipment="x" * 201), "equipment"),
    ("volume-missing", lambda r: r["reviewer"].update(volume_setting=None), "volume"),
    ("comment-too-long", lambda r: r["scores"][0].update(comment="x" * 1001), "comment"),
    ("comment-not-text", lambda r: r["scores"][0].update(comment=7), "comment"),
    ("low-score-needs-comment", lambda r: r["scores"][0].update(score=2, comment=""), "comment"),
    ("blank-comment-is-none", lambda r: r["scores"][0].update(score=1, comment="  "), "comment"),
    ("record-not-object", None, "record"),
]


@pytest.mark.parametrize(
    ("mutate", "message"),
    [(m, msg) for _, m, msg in INVALID_RECORDS],
    ids=[name for name, _, _ in INVALID_RECORDS],
)
def test_listen_005_invalid_records_are_rejected_with_a_located_message(package, mutate, message):
    record: Any = filled(package)
    if mutate is None:
        record = [record]
    else:
        mutate(record)
    with pytest.raises(ValidationError, match=message):
        evaluate_record(record, package)


def test_listen_005_a_missing_manifest_is_a_validation_error(package, tmp_path):
    with pytest.raises(ValidationError, match="manifest"):
        evaluate_record(filled(package), tmp_path)


@pytest.mark.parametrize("content", ["not json", "[1, 2]", ""])
def test_listen_005_an_unreadable_record_file_is_a_validation_error(package, tmp_path, content):
    path = tmp_path / "bad.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValidationError):
        evaluate_record(path, package)


def test_listen_005_a_missing_record_file_is_a_validation_error(package, tmp_path):
    with pytest.raises(ValidationError):
        evaluate_record(tmp_path / "absent.json", package)


def copied(package: Path, tmp_path: Path) -> Path:
    target = tmp_path / "copy"
    shutil.copytree(package, target)
    return target


def test_listen_005_a_modified_wav_is_rejected_before_any_score_is_accepted(package, tmp_path):
    target = copied(package, tmp_path)
    wav = target / "vibrato-on.wav"
    data = bytearray(wav.read_bytes())
    data[-3] ^= 0x7F
    wav.write_bytes(bytes(data))
    with pytest.raises(ValidationError, match=r"vibrato-on.*modified"):
        evaluate_record(filled(package), target)


def test_listen_005_a_missing_wav_is_rejected(package, tmp_path):
    target = copied(package, tmp_path)
    (target / "reverb-off.wav").unlink()
    with pytest.raises(ValidationError, match=r"reverb-off.*missing"):
        evaluate_record(filled(package), target)


@pytest.mark.parametrize("name", ["../outside.wav", "sub/x.wav", "C:\\x.wav", "x.mp3", ""])
def test_listen_005_a_manifest_file_name_must_be_a_plain_wav_name(package, tmp_path, name):
    target = copied(package, tmp_path)
    manifest = manifest_of(target)
    manifest["stimuli"][0]["file"] = name
    text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    (target / "manifest.json").write_text(text, encoding="utf-8")
    record = filled(package)
    record["package_digest"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    with pytest.raises(ValidationError, match="plain .wav"):
        evaluate_record(record, target)


def test_listen_005_extra_files_in_the_package_are_ignored(package, tmp_path):
    target = copied(package, tmp_path)
    (target / "notes.txt").write_text("mine", encoding="utf-8")
    assert evaluate_record(filled(package), target).result == "Pass"


def test_listen_005_the_summary_says_the_protocol_is_not_blind(package):
    assert evaluate_record(filled(package), package).blind is False


# --------------------------------------------------------- TC-LISTEN-006: the scoring rule


def test_listen_006_a_three_is_acceptable_and_passes(package):
    assert evaluate_record(filled(package, 3), package).result == "Pass"


def test_listen_006_a_two_needs_review(package):
    record = filled(package)
    set_score(record, "scale-ascending", "Pitch", 2, "flat on the fifth note")
    assert evaluate_record(record, package).result == "Needs Review"


def test_listen_006_a_one_fails_and_beats_a_two(package):
    record = filled(package)
    set_score(record, "scale-ascending", "Pitch", 2, "a")
    set_score(record, "sustained-note", "Envelope", 1, "click at the onset")
    assert evaluate_record(record, package).result == "Fail"


def test_listen_006_category_minimums_report_the_lowest_score_in_each_category(package):
    record = filled(package, 5)
    set_score(record, "syllable-re", "Vowel Quality", 3)
    set_score(record, "syllable-ti", "Vowel Quality", 4)
    summary = evaluate_record(record, package)
    assert summary.category_minimums["Vowel Quality"] == 3
    assert summary.category_minimums["Pitch"] == 5
    assert tuple(summary.category_minimums) == EXPECTED_CATEGORIES


@pytest.mark.parametrize(
    ("stimulus", "category", "score", "requirement", "outcome"),
    [
        ("syllable-mi", "Vowel Quality", 2, "SRS-SYN-003", "Needs Review"),
        ("sustained-note", "Envelope", 1, "SRS-SYN-004", "Fail"),
        ("vibrato-on", "Vibrato", 2, "SRS-EXP-002", "Needs Review"),
        ("breathiness-high", "Breathiness", 1, "SRS-EXP-005", "Fail"),
        ("reverb-on", "Effects", 2, "SRS-EXP-003", "Needs Review"),
        ("choir-stereo", "Stereo Placement", 1, "SRS-CHOIR-004", "Fail"),
        ("choir-mono", "Overall Quality", 2, "SRS-CORE-003", "Needs Review"),
    ],
)
def test_listen_006_a_low_score_marks_only_its_own_requirement(
    package, stimulus, category, score, requirement, outcome
):
    record = filled(package)
    set_score(record, stimulus, category, score)
    summary = evaluate_record(record, package)
    assert summary.requirement_results[requirement] == outcome
    others = {k: v for k, v in summary.requirement_results.items() if k != requirement}
    assert set(others.values()) == {"Pass"}
    assert summary.result == outcome


def test_listen_006_an_unmapped_category_affects_only_the_overall_result(package):
    record = filled(package)
    set_score(record, "scale-ascending", "Artifacts", 1, "a pop between notes")
    summary = evaluate_record(record, package)
    assert summary.result == "Fail"
    assert set(summary.requirement_results.values()) == {"Pass"}


def test_listen_006_the_summary_is_immutable(package):
    summary = evaluate_record(filled(package), package)
    with pytest.raises(dataclasses.FrozenInstanceError):
        summary.result = "Fail"  # type: ignore[misc]
    with pytest.raises(TypeError):
        summary.category_minimums["Pitch"] = 1  # type: ignore[index]
    with pytest.raises(TypeError):
        summary.requirement_results["SRS-EXP-002"] = "Fail"  # type: ignore[index]


# ---------------------------------------------------------- TC-LISTEN-007: the command line


def write_record(package: Path, path: Path, **low: tuple[str, str, int]) -> Path:
    record = filled(package)
    for stimulus, category, score in low.values():
        set_score(record, stimulus, category, score)
    path.write_text(json.dumps(record), encoding="utf-8")
    return path


def test_listen_007_summarize_prints_the_result_and_the_requirements(package, tmp_path, capsys):
    record = write_record(package, tmp_path / "r.json")
    assert main(["summarize", "--record", str(record), "--package", str(package)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "result: Pass"
    assert "SRS-EXP-002: Pass" in lines
    assert lines[1] == "blind: no"
    assert len(lines) == 2 + 7


def test_listen_007_a_failing_result_is_data_and_still_exits_zero(package, tmp_path, capsys):
    record = write_record(package, tmp_path / "r.json", a=("vibrato-on", "Vibrato", 1))
    assert main(["summarize", "--record", str(record), "--package", str(package)]) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0] == "result: Fail"
    assert "SRS-EXP-002: Fail" in out


def test_listen_007_an_invalid_record_exits_one_with_a_single_error_line(package, tmp_path, capsys):
    record = filled(package)
    record["scores"][0]["score"] = 9
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    assert main(["summarize", "--record", str(path), "--package", str(package)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error: ")
    assert captured.err.count("\n") == 1
    assert "Traceback" not in captured.err


def test_listen_007_a_modified_stimulus_exits_one_and_names_it(package, tmp_path, capsys):
    target = copied(package, tmp_path)
    wav = target / "choir-stereo.wav"
    wav.write_bytes(wav.read_bytes()[:-2] + b"\x01\x01")
    record = write_record(package, tmp_path / "r.json")
    assert main(["summarize", "--record", str(record), "--package", str(target)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "choir-stereo" in captured.err


def test_listen_007_preparing_into_a_non_empty_directory_exits_one(tmp_path, capsys):
    (tmp_path / "x.txt").write_text("x", encoding="utf-8")
    assert main(["prepare", str(tmp_path)]) == 1
    assert capsys.readouterr().err.startswith("error: ")


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["unknown"],
        ["prepare"],
        ["summarize", "--record", "r.json"],
        ["summarize", "--rec", "r.json", "--package", "p"],
        ["prepare", "d", "--seed", "x"],
    ],
)
def test_listen_007_usage_errors_exit_two(argv, capsys):
    with pytest.raises(SystemExit) as raised:
        main(argv)
    assert raised.value.code == 2
    assert capsys.readouterr().out == ""


def test_listen_007_the_module_runs_with_python_dash_m(package, tmp_path):
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(SRC), env.get("PYTHONPATH", "")])
    record = write_record(package, tmp_path / "r.json")
    done = subprocess.run(
        [
            sys.executable,
            "-m",
            "svs.evaluation",
            "summarize",
            "--record",
            str(record),
            "--package",
            str(package),
        ],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env=env,
        check=False,
    )
    assert done.returncode == 0
    assert done.stdout.splitlines()[0] == "result: Pass"
    assert done.stderr == ""


# ----------------------------------------------- TC-LISTEN-008: the shipped voices are used


def test_listen_008_the_default_package_uses_the_four_shipped_voices(package):
    used = {v["voice_id"] for e in manifest_of(package)["stimuli"] for v in e["voices"]}
    assert used == {p.voice_id for p in REGISTRY.list()} == {"soprano", "alto", "tenor", "bass"}
