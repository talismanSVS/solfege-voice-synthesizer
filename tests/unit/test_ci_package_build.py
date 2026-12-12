"""Tests for the CI package build: the workflow steps and the build they run.

Status: GREEN. The decisions below were approved by the Product Owner on 2026-12-12,
including the artifact upload.
Requirements: SRS-CLI-001, SRS-MAINT-004, SRS-PORT-001 (an installable, versioned package
verified on Linux). QA cases: TC-CI-001 to TC-CI-009 (new QA group TC-CI). TSD 51 and
TDD 44 list "Package Build" as the last CI stage before artifact publication.

[DECISION 1] Where. Add the steps to the existing ``checks`` job, after ``Tests``, so the
    build runs on Ubuntu with Python 3.10 and 3.14 and no new required-check name must be
    added to branch protection. Alternative: a separate ``package`` job (a new check name and a
    repository-settings change).
[DECISION 2] How. ``.venv/bin/python -m build --no-isolation --outdir dist`` builds the sdist
    and then the wheel from it, with the pinned ``build==1.6.1`` and ``setuptools==84.2.1``
    from ``requirements-dev.txt``. Pinned tools make the build reproducible and need no
    network for build backends. Alternative: build isolation, which fetches a floating
    ``setuptools>=77``.
[DECISION 3] Smoke test. A step creates a fresh virtual environment outside the checkout,
    installs the built wheel (dependencies resolved from PyPI, so NumPy is the real one for
    each Python), then runs ``svs --version``, ``svs voices`` and ``svs sing`` from a
    directory that is not the repository and checks that the WAV starts with ``RIFF``. This is
    the first Linux and Python 3.10 verification of the installed launcher.
[DECISION 4] Artifact. The 3.14 leg uploads ``dist/`` as the workflow artifact ``dist`` (kept
    7 days) with ``actions/upload-artifact`` pinned to a full commit SHA (v7.0.2). Nothing is
    published: no PyPI, no release, no write permission, no secrets.
[DECISION 5] Test infrastructure. These tests read ``.github/workflows/ci.yml`` with PyYAML,
    pinned in ``requirements-dev.txt`` (``pyyaml==6.0.3``), and add ``build==1.6.1``. The
    behavioral case (TC-CI-009) runs the same build offline in a temporary copy and skips,
    with a reason, when ``build`` or ``setuptools`` 77+ is missing. Limit: the tests check
    that the workflow says the right things; only a hosted run proves GitHub executes it.
[DECISION 6] The job timeout stays 15 minutes (the build and smoke test add well under a
    minute locally); revisit after the first hosted run.
"""

from __future__ import annotations

import importlib
import importlib.util
import re
import shutil
import subprocess
import sys
import tarfile
import zipfile
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
REQUIREMENTS = ROOT / "requirements-dev.txt"
VOICE_IDS = ("alto", "bass", "soprano", "tenor")
BUILD_COMMAND = ".venv/bin/python -m build --no-isolation --outdir dist"
STEP_NAMES = [
    None,  # actions/checkout
    None,  # actions/setup-python
    "Create virtual environment and install tools",
    "Ruff lint",
    "Ruff format check",
    "Pyright",
    "Tests",
    "Build sdist and wheel",
    "Smoke test the built wheel",
    "Upload distribution",
]

_yaml: Any = importlib.import_module("yaml")


def _workflow() -> dict[Any, Any]:
    return _yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _job() -> dict[str, Any]:
    return _workflow()["jobs"]["checks"]


def _steps() -> list[dict[str, Any]]:
    return _job()["steps"]


def _step(name: str) -> dict[str, Any]:
    matches = [s for s in _steps() if s.get("name") == name]
    assert len(matches) == 1, f"expected exactly one step named {name!r}"
    return matches[0]


# --- TC-CI-001 the existing pipeline is preserved ----------------------------------------


def test_ci_001_the_triggers_matrix_runner_and_permissions_are_unchanged():
    workflow = _workflow()
    triggers = workflow[True]  # PyYAML reads the key `on` as the boolean True
    assert triggers["push"]["branches"] == ["main", "development"]
    assert triggers["pull_request"]["branches"] == ["main", "development"]
    assert workflow["permissions"] == {"contents": "read"}
    job = _job()
    assert job["runs-on"] == "ubuntu-latest"
    assert job["strategy"]["matrix"]["python-version"] == ["3.10", "3.14"]
    assert job["strategy"]["fail-fast"] is False
    assert job["timeout-minutes"] == 15


def test_ci_001_the_quality_steps_still_run_the_same_commands():
    assert _step("Ruff lint")["run"] == ".venv/bin/python -m ruff check ."
    assert _step("Ruff format check")["run"] == ".venv/bin/python -m ruff format --check ."
    assert _step("Pyright")["run"] == ".venv/bin/python -m pyright"
    assert _step("Tests")["run"] == ".venv/bin/python -m pytest tests"


# --- TC-CI-002 order ----------------------------------------------------------------------


def test_ci_002_the_package_steps_follow_the_tests_in_a_fixed_order():
    assert [s.get("name") for s in _steps()] == STEP_NAMES


def test_ci_002_no_package_step_continues_on_error_or_is_skipped_by_default():
    for name in ("Build sdist and wheel", "Smoke test the built wheel"):
        step = _step(name)
        assert "continue-on-error" not in step
        assert "if" not in step


# --- TC-CI-003 build ---------------------------------------------------------------------


def test_ci_003_the_build_step_uses_the_pinned_environment_without_isolation():
    assert _step("Build sdist and wheel")["run"].strip() == BUILD_COMMAND


# --- TC-CI-004 smoke test ----------------------------------------------------------------


def _smoke_lines() -> list[str]:
    return [line.strip() for line in _step("Smoke test the built wheel")["run"].splitlines()]


def test_ci_004_the_smoke_test_installs_the_wheel_in_a_fresh_environment_outside_the_repo():
    script = "\n".join(_smoke_lines())
    assert 'python -m venv "$RUNNER_TEMP/smoke"' in script
    assert re.search(r'"\$RUNNER_TEMP/smoke/bin/python" -m pip install .*dist/\*\.whl', script)
    for forbidden in ("-e ", "--editable", "requirements-dev", "PYTHONPATH", "--no-deps"):
        assert forbidden not in script


def test_ci_004_the_smoke_test_runs_the_installed_commands_away_from_the_checkout():
    lines = _smoke_lines()
    change = [i for i, line in enumerate(lines) if line == 'cd "$RUNNER_TEMP"']
    assert len(change) == 1
    after = "\n".join(lines[change[0] + 1 :])
    assert "smoke/bin/svs --version" in after
    assert "smoke/bin/svs voices" in after
    assert "smoke/bin/svs sing --note C4 --duration 0.5 --voice alto --output do.wav" in after
    assert "RIFF" in after
    before = "\n".join(lines[: change[0]])
    assert "bin/svs" not in before


def test_ci_004_the_smoke_test_checks_the_version_and_every_voice():
    script = "\n".join(_smoke_lines())
    assert 'version="$(smoke/bin/svs --version)"' in script
    assert """echo "$version" | grep -q '^svs [0-9]'""" in script
    for voice in VOICE_IDS:
        assert voice in script


# --- TC-CI-005 artifact ------------------------------------------------------------------


def test_ci_005_the_distribution_is_uploaded_once_from_the_newest_python():
    step = _step("Upload distribution")
    assert step["if"] == "matrix.python-version == '3.14'"
    assert step["with"] == {
        "name": "dist",
        "path": "dist/",
        "retention-days": 7,
        "if-no-files-found": "error",
    }
    assert step["uses"].startswith("actions/upload-artifact@")


# --- TC-CI-006 pinned actions ------------------------------------------------------------


def test_ci_006_every_action_is_pinned_to_a_full_commit_sha_with_a_version_comment():
    text = WORKFLOW.read_text(encoding="utf-8")
    uses = [line for line in text.splitlines() if re.match(r"\s*(- )?uses:", line)]
    assert len(uses) == 3
    for line in uses:
        assert re.search(r"uses: [\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$", line), line


# --- TC-CI-007 nothing is published ------------------------------------------------------


def test_ci_007_the_workflow_publishes_nothing_and_holds_no_secrets():
    text = WORKFLOW.read_text(encoding="utf-8").lower()
    for forbidden in (
        "twine",
        "pypi",
        "gh release",
        "id-token",
        "secrets.",
        "contents: write",
        "pull_request_target",
        "gh-action-pypi-publish",
    ):
        assert forbidden not in text, forbidden


# --- TC-CI-008 pinned tools --------------------------------------------------------------


def test_ci_008_the_build_tools_are_pinned_exactly_in_the_development_requirements():
    lines = [
        line.split("#")[0].strip() for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()
    ]
    pins = {line.split("==")[0]: line for line in lines if "==" in line}
    assert pins["build"] == "build==1.6.1"
    assert pins["setuptools"] == "setuptools==84.2.1"
    assert pins["pyyaml"] == "pyyaml==6.0.3"


# --- TC-CI-009 the build the workflow runs works -----------------------------------------


def _build_problem() -> str | None:
    if importlib.util.find_spec("build") is None or importlib.util.find_spec("setuptools") is None:
        return "build and setuptools are not installed (pinned development requirements)"
    try:
        if int(version("setuptools").split(".")[0]) < 77:
            return "setuptools is older than the required 77"
    except PackageNotFoundError:  # pragma: no cover
        return "setuptools metadata is missing"
    return None


_PROBLEM = _build_problem()


@pytest.fixture(scope="module")
def dist(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Run the workflow's build command offline in a temporary copy of the sources."""
    work = tmp_path_factory.mktemp("ci_source")
    shutil.copytree(
        ROOT / "src",
        work / "src",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"),
    )
    shutil.copytree(ROOT / "config" / "voices", work / "config" / "voices")
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy2(ROOT / name, work / name)
    command = BUILD_COMMAND.replace(".venv/bin/python", sys.executable).split()
    result = subprocess.run(
        command, cwd=work, capture_output=True, text=True, timeout=300, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return work / "dist"


@pytest.mark.skipif(_PROBLEM is not None, reason=_PROBLEM or "")
def test_ci_009_the_build_command_produces_one_sdist_and_one_wheel(dist: Path):
    assert sorted(p.name for p in dist.iterdir()) == [
        "solfege_voice_synthesizer-0.1.0-py3-none-any.whl",
        "solfege_voice_synthesizer-0.1.0.tar.gz",
    ]


@pytest.mark.skipif(_PROBLEM is not None, reason=_PROBLEM or "")
def test_ci_009_the_sdist_carries_the_sources_voices_license_and_metadata(dist: Path):
    prefix = "solfege_voice_synthesizer-0.1.0/"
    with tarfile.open(next(dist.glob("*.tar.gz"))) as archive:
        names = set(archive.getnames())
    expected = {
        prefix + "src/" + p.relative_to(ROOT / "src").as_posix()
        for p in (ROOT / "src").rglob("*.py")
    }
    assert expected <= names
    for member in ("LICENSE", "README.md", "pyproject.toml", "src/svs/py.typed"):
        assert prefix + member in names
    for voice in VOICE_IDS:
        assert f"{prefix}config/voices/{voice}.json" in names


@pytest.mark.skipif(_PROBLEM is not None, reason=_PROBLEM or "")
def test_ci_009_the_wheel_built_from_the_sdist_ships_the_voices_and_the_launcher(dist: Path):
    with zipfile.ZipFile(next(dist.glob("*.whl"))) as archive:
        names = set(archive.namelist())
        entry_points = next(n for n in names if n.endswith(".dist-info/entry_points.txt"))
        assert "svs = svs.cli:main" in archive.read(entry_points).decode("utf-8")
    for voice in VOICE_IDS:
        assert f"svs/voices/profiles/{voice}.json" in names
    assert "svs/py.typed" in names
