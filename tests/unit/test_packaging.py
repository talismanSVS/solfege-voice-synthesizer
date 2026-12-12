"""Tests for packaging: project metadata, the console script, shipped voices and the wheel.

Status: GREEN. The decisions below were approved by the Product Owner on 2026-12-11,
including the installed-launcher smoke test and the pinned setuptools and tomli additions.
Requirements: SRS-CLI-001 (an installed ``svs`` command), SRS-MAINT-004 (versioned releases),
SRS-PORT-001 (installable on the supported platforms), SRS-API-004 (default voices).
QA cases: TC-PKG-001 to TC-PKG-007 (new QA group TC-PKG). TDD: section 43
(Build and Packaging Design); TSD: section 50.

[DECISION 1] Build backend and layout. ``setuptools>=77`` with ``setuptools.build_meta``,
    the existing ``src/`` layout, and the distribution name ``solfege-voice-synthesizer``
    (import name ``svs``). Setuptools adds no runtime dependency and needs no plugin to read a
    ``src`` layout. Alternative: hatchling (a second build tool to pin and review).
[DECISION 2] Runtime dependencies. Exactly one: ``numpy>=2.2`` (the oldest NumPy the project
    pins and tests, on Python 3.10). Development tools stay in ``requirements-dev.txt``; there
    is no ``dev`` extra yet. ``requires-python = ">=3.10"`` (SRS section 6, TSD).
[DECISION 3] Version. One number, ``0.1.0``, written in ``pyproject.toml`` and mirrored by
    ``svs.__version__`` (a test keeps them equal). ``__version__`` is not added to ``__all__``,
    so the exact public export list is unchanged. ``python -m svs --version`` prints
    ``svs 0.1.0`` and exits 0.
[DECISION 4] Console script. ``svs = "svs.cli:main"`` under ``[project.scripts]``, the entry
    point TSD section 50 already names. ``main`` already returns an exit code and never raises
    ``SystemExit``. ``python -m svs`` keeps working.
[DECISION 5] Shipped voices. ``config/voices`` stays the single source of truth (no move, no
    duplicate). The wheel maps that directory to the package ``svs.voices.profiles``
    (setuptools ``package-dir`` plus ``package-data``), and ``DEFAULT_VOICES_DIRECTORY`` is
    the packaged directory when it exists, else the checkout's ``config/voices``. A
    ``ConfigurationError`` remains when neither exists. This replaces the interim
    "source checkout only" default (TDD 34.1).
[DECISION 6] Typing marker. Ship an empty ``svs/py.typed``, since ``src/`` is Pyright strict.
[DECISION 7] Test infrastructure. The wheel tests build offline
    (``pip wheel --no-deps --no-build-isolation``) from a copy of the sources in a temporary
    directory, so the repository stays clean. They need ``setuptools`` and skip with a reason
    when it is not importable. Add ``setuptools`` (pinned) to ``requirements-dev.txt`` so CI
    runs them; on Python 3.10 the metadata tests read TOML with ``tomli`` (added with a
    ``python_version < "3.11"`` marker). Both are pinned in ``requirements-dev.txt``.
    The skip is version aware (setuptools 77 or later). The installed ``svs`` launcher is
    also run (TC-PKG-006) from the ``bin`` or ``Scripts`` directory that ``pip`` creates.
"""

from __future__ import annotations

import importlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

import pytest

import svs
from svs import cli

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
VOICES = ROOT / "config" / "voices"
VOICE_IDS = ("alto", "bass", "soprano", "tenor")
PROJECT_NAME = "solfege-voice-synthesizer"
VERSION_PATTERN = re.compile(r"^\d+(\.\d+)*((a|b|rc)\d+)?(\.post\d+)?(\.dev\d+)?$")

_toml: Any = importlib.import_module("tomllib" if sys.version_info >= (3, 11) else "tomli")


def _setuptools_problem() -> str | None:
    if importlib.util.find_spec("setuptools") is None:
        return "setuptools is not installed (it is a pinned development requirement)"
    from importlib.metadata import version

    major = int(version("setuptools").split(".")[0])
    if major < 77:
        return f"setuptools {version('setuptools')} is older than the required 77"
    return None


_PROBLEM = _setuptools_problem()
needs_setuptools = pytest.mark.skipif(_PROBLEM is not None, reason=_PROBLEM or "")


def _pyproject() -> dict[str, Any]:
    with (ROOT / "pyproject.toml").open("rb") as handle:
        return _toml.load(handle)


def _run(
    args: list[str], cwd: Path, env_extra: dict[str, str] | None = None
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    env.update(env_extra or {})
    return subprocess.run(
        args, cwd=cwd, env=env, capture_output=True, text=True, timeout=300, check=False
    )


# --- TC-PKG-001 project metadata ---------------------------------------------------------


def test_pkg_001_project_identity_and_python_requirement():
    project = _pyproject()["project"]
    assert project["name"] == PROJECT_NAME
    assert project["requires-python"] == ">=3.10"
    assert project["description"].strip()
    assert project["readme"] == "README.md"
    assert project["license"] == "Apache-2.0"
    assert project["license-files"] == ["LICENSE"]


def test_pkg_001_the_only_runtime_dependency_is_numpy_with_a_lower_bound():
    dependencies = _pyproject()["project"]["dependencies"]
    assert len(dependencies) == 1
    assert re.fullmatch(r"numpy>=2\.2(\.\d+)?", dependencies[0].replace(" ", ""))


def test_pkg_001_development_tools_are_not_runtime_dependencies_or_extras():
    project = _pyproject()["project"]
    joined = " ".join(project["dependencies"]).lower()
    for tool in ("pytest", "ruff", "pyright", "setuptools", "tomli"):
        assert tool not in joined
    assert "optional-dependencies" not in project


def test_pkg_001_the_tool_configuration_is_preserved():
    tools = _pyproject()["tool"]
    assert tools["ruff"]["line-length"] == 100
    assert tools["ruff"]["target-version"] == "py310"
    assert tools["pyright"]["strict"] == ["src"]


# --- TC-PKG-002 build system -------------------------------------------------------------


def test_pkg_002_the_build_backend_is_setuptools():
    build = _pyproject()["build-system"]
    assert build["build-backend"] == "setuptools.build_meta"
    assert len(build["requires"]) == 1
    assert re.fullmatch(r"setuptools>=77(\.\d+)*", build["requires"][0].replace(" ", ""))


def test_pkg_002_the_shipped_voices_are_mapped_into_the_package_from_config():
    setuptools_config = _pyproject()["tool"]["setuptools"]
    assert setuptools_config["package-dir"]["svs.voices.profiles"] == "config/voices"
    assert setuptools_config["package-data"]["svs.voices.profiles"] == ["*.json"]


# --- TC-PKG-003 console script -----------------------------------------------------------


def test_pkg_003_the_console_script_points_at_the_cli_main():
    scripts = _pyproject()["project"]["scripts"]
    assert scripts == {"svs": "svs.cli:main"}


def test_pkg_003_the_entry_point_target_resolves_to_the_callable_that_returns_an_exit_code(
    tmp_path: Path,
):
    module_name, _, attribute = _pyproject()["project"]["scripts"]["svs"].partition(":")
    target = getattr(importlib.import_module(module_name), attribute)
    assert target is cli.main
    assert target(["voices", "--voices-directory", str(VOICES)]) == 0


# --- TC-PKG-004 version ------------------------------------------------------------------


def test_pkg_004_the_version_is_a_valid_number_and_matches_the_package_attribute():
    version = _pyproject()["project"]["version"]
    assert isinstance(version, str)
    assert VERSION_PATTERN.fullmatch(version)
    assert svs.__version__ == version


def test_pkg_004_the_version_is_not_added_to_the_public_export_list():
    assert "__version__" not in svs.__all__


def test_pkg_004_the_version_option_prints_the_version_and_succeeds(
    capsys: pytest.CaptureFixture[str],
):
    assert cli.main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == f"svs {svs.__version__}"


def test_pkg_004_the_typing_marker_is_shipped_in_the_source_package():
    assert (SRC / "svs" / "py.typed").is_file()


# --- TC-PKG-005 the wheel ----------------------------------------------------------------


@pytest.fixture(scope="module")
def built_wheel(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build the wheel offline from a copy of the sources, leaving the repository untouched."""
    work = tmp_path_factory.mktemp("build_source")
    shutil.copytree(
        SRC, work / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info")
    )
    shutil.copytree(VOICES, work / "config" / "voices")
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy2(ROOT / name, work / name)
    out = tmp_path_factory.mktemp("wheelhouse")
    result = _run(
        [sys.executable, "-m", "pip", "wheel", "--no-deps", "--no-build-isolation",
         "--disable-pip-version-check", "-q", "-w", str(out), str(work)],
        cwd=work,
    )  # fmt: skip
    assert result.returncode == 0, result.stdout + result.stderr
    wheels = list(out.glob("*.whl"))
    assert len(wheels) == 1
    return wheels[0]


def _names(wheel: Path) -> set[str]:
    with zipfile.ZipFile(wheel) as archive:
        return set(archive.namelist())


def _read(wheel: Path, suffix: str) -> str:
    with zipfile.ZipFile(wheel) as archive:
        (name,) = [n for n in archive.namelist() if n.endswith(suffix)]
        return archive.read(name).decode("utf-8")


@needs_setuptools
def test_pkg_005_the_wheel_is_a_pure_python_wheel_named_for_the_project_and_version(
    built_wheel: Path,
):
    version = _pyproject()["project"]["version"]
    assert built_wheel.name == f"solfege_voice_synthesizer-{version}-py3-none-any.whl"


@needs_setuptools
def test_pkg_005_the_wheel_contains_every_source_module_and_the_typing_marker(built_wheel: Path):
    names = _names(built_wheel)
    expected = {p.relative_to(SRC).as_posix() for p in SRC.rglob("*.py")}
    assert expected  # the source tree is not empty
    assert expected <= names
    assert "svs/py.typed" in names


@needs_setuptools
def test_pkg_005_the_wheel_ships_the_four_voice_profiles_unchanged(built_wheel: Path):
    names = _names(built_wheel)
    with zipfile.ZipFile(built_wheel) as archive:
        for voice in VOICE_IDS:
            member = f"svs/voices/profiles/{voice}.json"
            assert member in names
            assert archive.read(member) == (VOICES / f"{voice}.json").read_bytes()
    assert (
        len([n for n in names if n.startswith("svs/voices/profiles/") and n.endswith(".json")]) == 4
    )


@needs_setuptools
def test_pkg_005_the_wheel_leaves_out_tests_docs_and_the_repository_config_directory(
    built_wheel: Path,
):
    for name in _names(built_wheel):
        top = name.split("/", 1)[0]
        assert top in {"svs"} or top.endswith(".dist-info"), name


@needs_setuptools
def test_pkg_005_the_wheel_metadata_records_name_version_python_numpy_and_license(
    built_wheel: Path,
):
    metadata = _read(built_wheel, ".dist-info/METADATA")
    version = _pyproject()["project"]["version"]
    assert f"Name: {PROJECT_NAME}" in metadata
    assert f"Version: {version}" in metadata
    assert "Requires-Python: >=3.10" in metadata
    assert [
        line[len("Requires-Dist: ") :]
        for line in metadata.splitlines()
        if line.startswith("Requires-Dist: ")
    ] == [_pyproject()["project"]["dependencies"][0].replace(" ", "")]
    assert "License-Expression: Apache-2.0" in metadata
    assert any(n.endswith(".dist-info/licenses/LICENSE") for n in _names(built_wheel))


@needs_setuptools
def test_pkg_005_the_wheel_declares_the_svs_console_script(built_wheel: Path):
    entry_points = _read(built_wheel, ".dist-info/entry_points.txt")
    assert entry_points.strip().splitlines() == ["[console_scripts]", "svs = svs.cli:main"]


# --- TC-PKG-006 an installed copy works away from the checkout ---------------------------


@pytest.fixture(scope="module")
def installed(built_wheel: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Install the wheel into a bare target directory (no checkout on the import path)."""
    target = tmp_path_factory.mktemp("site")
    result = _run(
        [sys.executable, "-m", "pip", "install", "--no-deps", "--disable-pip-version-check",
         "-q", "--target", str(target), str(built_wheel)],
        cwd=target,
    )  # fmt: skip
    assert result.returncode == 0, result.stdout + result.stderr
    return target


def _python(installed: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return _run([sys.executable, *args], cwd=cwd, env_extra={"PYTHONPATH": str(installed)})


@needs_setuptools
def test_pkg_006_the_installed_package_imports_from_the_install_location(
    installed: Path, tmp_path: Path
):
    result = _python(installed, "-c", "import svs; print(svs.__file__); print(svs.__version__)",
                     cwd=tmp_path)  # fmt: skip
    assert result.returncode == 0, result.stderr
    location, version = result.stdout.split()
    assert Path(location).resolve().is_relative_to(installed.resolve())
    assert version == _pyproject()["project"]["version"]


@needs_setuptools
def test_pkg_006_the_installed_default_voices_are_the_packaged_profiles(
    installed: Path, tmp_path: Path
):
    code = (
        "import svs.api as a; from pathlib import Path; "
        "print(Path(a.DEFAULT_VOICES_DIRECTORY).resolve()); "
        "print(','.join(a.SolfegeVoiceSynthesizer().list_voices()))"
    )
    result = _python(installed, "-c", code, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    directory, voices = result.stdout.split()
    assert Path(directory).is_relative_to(installed.resolve())
    assert directory.replace("\\", "/").endswith("svs/voices/profiles")
    assert voices.split(",") == sorted(VOICE_IDS)


@needs_setuptools
def test_pkg_006_python_dash_m_svs_runs_from_an_installed_copy(installed: Path, tmp_path: Path):
    version = _python(installed, "-m", "svs", "--version", cwd=tmp_path)
    assert version.returncode == 0, version.stderr
    assert version.stdout.strip() == f"svs {_pyproject()['project']['version']}"

    voices = _python(installed, "-m", "svs", "voices", cwd=tmp_path)
    assert voices.returncode == 0, voices.stderr
    for voice in VOICE_IDS:
        assert voice in voices.stdout

    output = tmp_path / "do.wav"
    sing = _python(installed, "-m", "svs", "sing", "--note", "C4", "--duration", "0.5",
                   "--voice", "alto", "--output", str(output), cwd=tmp_path)  # fmt: skip
    assert sing.returncode == 0, sing.stderr
    assert output.read_bytes()[:4] == b"RIFF"


@needs_setuptools
def test_pkg_006_the_installed_svs_launcher_runs(installed: Path, tmp_path: Path):
    scripts = [
        p
        for folder in ("bin", "Scripts")
        for p in (installed / folder).glob("svs*")
        if p.suffix in ("", ".exe")
    ]
    assert len(scripts) == 1, scripts
    env = {"PYTHONPATH": str(installed)}
    version = _run([str(scripts[0]), "--version"], cwd=tmp_path, env_extra=env)
    assert version.returncode == 0, version.stderr
    assert version.stdout.strip() == f"svs {_pyproject()['project']['version']}"
    voices = _run([str(scripts[0]), "voices"], cwd=tmp_path, env_extra=env)
    assert voices.returncode == 0, voices.stderr
    assert all(voice in voices.stdout for voice in VOICE_IDS)
    failure = _run([str(scripts[0]), "sing"], cwd=tmp_path, env_extra=env)
    assert failure.returncode == 2


# --- TC-PKG-007 the checkout keeps working -----------------------------------------------


def test_pkg_007_a_checkout_still_defaults_to_the_config_voices_directory():
    from svs import api

    assert Path(api.DEFAULT_VOICES_DIRECTORY).resolve() == VOICES.resolve()
    assert svs.SolfegeVoiceSynthesizer().list_voices() == tuple(sorted(VOICE_IDS))
