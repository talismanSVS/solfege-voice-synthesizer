"""Tests for the editable install (``pip install -e``): a developer's working checkout.

Status: GREEN. These are characterization tests: the packaging work already ships a setuptools
build, so they passed without source changes. The decisions below were approved by the Product
Owner on 2026-12-12, with decision 1 amended after Grace's review (see below).
Requirements: SRS-CLI-001 (an installed ``svs`` command), SRS-API-004 (default voices),
SRS-MAINT-004 (versioning), SRS-PORT-001 (installable). QA cases: TC-EDIT-001 to TC-EDIT-006
(QA group TC-EDIT, section 14.5); TDD 43.1 documents the approved editable-install behavior.

[DECISION 1] Offline, isolated environment. Each test environment is a new virtual environment
    created with the standard library (``venv``, which bundles ``pip``). Its only view of the
    running interpreter's packages is a private directory, built once per run, that holds
    copies of the files of the ``numpy`` and ``setuptools`` distributions (listed from their
    installed metadata) and is named on ``PYTHONPATH``. Nothing else from the host's
    ``site-packages`` is visible, so a host-installed ``svs`` cannot shadow the editable
    install; each new environment must also fail ``import svs`` before the install. The
    install is ``pip install --no-deps --no-build-isolation -e <copy>`` (no network). The
    environment's pip must support PEP 660 (21.3 or later); otherwise the tests skip with a
    message. Alternative: build isolation and a real dependency download, which needs a
    network.
[DECISION 2] Source copy. The package is installed from a temporary copy of ``src``,
    ``config``, ``pyproject.toml``, ``README.md`` and ``LICENSE``, so the repository stays
    clean (no ``egg-info`` or build directories) and the edit tests never touch real files.
[DECISION 3] Scope. Setuptools' default (non-strict) PEP 660 editable mode on the host
    platform. Strict mode, sdist installation and macOS are out of scope. The tests need
    ``setuptools`` 77 or later and skip with a reason otherwise (CI installs the pin).
[DECISION 4] Voices in an editable install. ``src/svs/voices/profiles`` exists only in a
    built wheel, so an editable install uses the existing fallback to the checkout's
    ``config/voices``. The tests pin that behavior (``config/voices`` of the installed
    checkout, edits visible at once) and do not require the packaged mapping to be importable.
[DECISION 5] Cost. Two virtual environments (about ten seconds each) are created per run, one
    shared by the read-only and edit tests and one used to uninstall.
"""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from importlib import import_module
from importlib.metadata import PackageNotFoundError, distribution, version
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
VOICE_IDS = ("alto", "bass", "soprano", "tenor")
DISTRIBUTION = "solfege-voice-synthesizer"
_toml = import_module("tomllib" if sys.version_info >= (3, 11) else "tomli")


def _setuptools_problem() -> str | None:
    if importlib.util.find_spec("setuptools") is None:
        return "setuptools is not installed (it is a pinned development requirement)"
    try:
        if int(version("setuptools").split(".")[0]) < 77:
            return f"setuptools {version('setuptools')} is older than the required 77"
    except PackageNotFoundError:  # pragma: no cover
        return "setuptools metadata is missing"
    return None


_PROBLEM = _setuptools_problem()
pytestmark = pytest.mark.skipif(_PROBLEM is not None, reason=_PROBLEM or "")


MINIMUM_PIP = (21, 3)  # the first pip with PEP 660 editable installs


def _copy_distribution(name: str, target: Path) -> None:
    """Copy the files that the installed distribution ``name`` lists into ``target``."""
    dist = distribution(name)
    assert dist.files, f"{name} lists no files"
    for entry in dist.files:
        parts = entry.parts
        if ".." in parts or "__pycache__" in parts or entry.suffix in (".pyc", ".pth"):
            continue
        source = Path(str(dist.locate_file(entry)))
        if source.is_file():
            destination = target / Path(*parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)


def _private_dependencies(factory: pytest.TempPathFactory) -> Path:
    """One directory holding only NumPy and setuptools, shared by every environment."""
    target = factory.getbasetemp() / "svs_editable_dependencies"
    if not target.exists():
        staging = factory.getbasetemp() / "svs_editable_dependencies.partial"
        for name in ("numpy", "setuptools"):
            _copy_distribution(name, staging)
        staging.rename(target)
    return target


@dataclass(frozen=True)
class Env:
    work: Path
    scripts: Path
    python: Path
    env: dict[str, str]

    def run(self, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            list(args), cwd=cwd, env=self.env, capture_output=True, text=True, timeout=300,
            check=False,
        )  # fmt: skip

    def py(self, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
        return self.run(str(self.python), *args, cwd=cwd)

    def svs(self, *args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
        launcher = next(p for p in self.scripts.glob("svs*") if p.suffix in ("", ".exe"))
        return self.run(str(launcher), *args, cwd=cwd)


def _make_env(base: Path, dependencies: Path) -> Env:
    work = base / "checkout"
    shutil.copytree(
        ROOT / "src", work / "src",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"),
    )  # fmt: skip
    shutil.copytree(ROOT / "config" / "voices", work / "config" / "voices")
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy2(ROOT / name, work / name)

    venv = base / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True, timeout=300)
    scripts = venv / ("Scripts" if os.name == "nt" else "bin")
    python = scripts / ("python.exe" if os.name == "nt" else "python")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(dependencies)
    env.pop("PYTHONHOME", None)
    pip = subprocess.run(
        [str(python), "-m", "pip", "--version"],
        cwd=base, env=env, capture_output=True, text=True, timeout=300, check=False,
    )  # fmt: skip
    match = re.match(r"pip (\d+)\.(\d+)", pip.stdout)
    assert match, pip.stdout + pip.stderr
    if (int(match[1]), int(match[2])) < MINIMUM_PIP:
        pytest.skip(f"the bundled pip {match[1]}.{match[2]} lacks PEP 660 (needs 21.3 or later)")
    leak = subprocess.run(
        [str(python), "-c", "import svs"],
        cwd=base, env=env, capture_output=True, text=True, timeout=300, check=False,
    )  # fmt: skip
    assert leak.returncode != 0, "a host svs is visible to the new environment"
    install = subprocess.run(
        [str(python), "-m", "pip", "install", "--no-deps", "--no-build-isolation",
         "--disable-pip-version-check", "-q", "-e", str(work)],
        cwd=base, env=env, capture_output=True, text=True, timeout=600, check=False,
    )  # fmt: skip
    assert install.returncode == 0, install.stdout + install.stderr
    return Env(work, scripts, python, env)


@pytest.fixture(scope="module")
def editable(tmp_path_factory: pytest.TempPathFactory) -> Env:
    dependencies = _private_dependencies(tmp_path_factory)
    return _make_env(tmp_path_factory.mktemp("editable"), dependencies)


def _project_version() -> str:
    with (ROOT / "pyproject.toml").open("rb") as handle:
        return str(_toml.load(handle)["project"]["version"])


# --- TC-EDIT-001 installation ------------------------------------------------------------


def test_edit_001_pip_reports_an_editable_install_of_the_checkout_copy(
    editable: Env, tmp_path: Path
):
    result = editable.py("-m", "pip", "show", "-f", DISTRIBUTION, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert f"Version: {_project_version()}" in result.stdout
    location = next(
        line.split(": ", 1)[1].strip()
        for line in result.stdout.splitlines()
        if line.startswith("Editable project location:")
    )
    assert Path(location).resolve() == editable.work.resolve()


def test_edit_001_the_install_leaves_the_checkout_copy_without_a_built_package_directory(
    editable: Env,
):
    assert not (editable.work / "build").exists()
    assert not (editable.work / "src" / "svs" / "voices" / "profiles").exists()


# --- TC-EDIT-002 import location ---------------------------------------------------------


def test_edit_002_svs_imports_from_the_checkout_sources_not_a_copy(editable: Env, tmp_path: Path):
    result = editable.py(
        "-c", "import svs; print(svs.__file__); print(svs.__version__)", cwd=tmp_path
    )
    assert result.returncode == 0, result.stderr
    location, installed_version = result.stdout.split()
    assert Path(location).resolve().is_relative_to((editable.work / "src").resolve())
    assert installed_version == _project_version()


# --- TC-EDIT-003 default voices ----------------------------------------------------------


def test_edit_003_the_default_voices_are_the_checkouts_config_voices(editable: Env, tmp_path: Path):
    code = (
        "import svs.api as a; from pathlib import Path; "
        "print(Path(a.DEFAULT_VOICES_DIRECTORY).resolve()); "
        "print(','.join(a.SolfegeVoiceSynthesizer().list_voices()))"
    )
    result = editable.py("-c", code, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    directory, voices = result.stdout.split()
    assert Path(directory) == (editable.work / "config" / "voices").resolve()
    assert voices.split(",") == sorted(VOICE_IDS)


# --- TC-EDIT-004 the commands ------------------------------------------------------------


def test_edit_004_the_installed_launcher_and_python_dash_m_both_run(editable: Env, tmp_path: Path):
    for result in (
        editable.svs("--version", cwd=tmp_path),
        editable.py("-m", "svs", "--version", cwd=tmp_path),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == f"svs {_project_version()}"
    voices = editable.svs("voices", cwd=tmp_path)
    assert voices.returncode == 0, voices.stderr
    assert voices.stdout.split() == sorted(VOICE_IDS)


def test_edit_004_sing_writes_a_wav_file_from_outside_the_checkout(editable: Env, tmp_path: Path):
    output = tmp_path / "do.wav"
    result = editable.svs(
        "sing", "--note", "C4", "--duration", "0.5", "--voice", "alto", "--output", str(output),
        cwd=tmp_path,
    )  # fmt: skip
    assert result.returncode == 0, result.stderr
    assert output.read_bytes()[:4] == b"RIFF"


# --- TC-EDIT-005 edits are live ----------------------------------------------------------


def test_edit_005_a_source_edit_is_seen_without_reinstalling(editable: Env, tmp_path: Path):
    # The edited value has a different length from the original: Python reuses a cached
    # bytecode file when the source has the same size and the same whole-second timestamp.
    init = editable.work / "src" / "svs" / "__init__.py"
    original = init.read_text(encoding="utf-8")
    assert f'__version__ = "{_project_version()}"' in original
    try:
        init.write_text(
            original.replace(f'"{_project_version()}"', '"98.76.54"', 1), encoding="utf-8"
        )
        for result in (
            editable.py("-m", "svs", "--version", cwd=tmp_path),
            editable.svs("--version", cwd=tmp_path),
        ):
            assert result.stdout.strip() == "svs 98.76.54"
    finally:
        init.write_text(original, encoding="utf-8")
    assert editable.svs("--version", cwd=tmp_path).stdout.strip() == f"svs {_project_version()}"


def test_edit_005_a_new_module_in_an_existing_package_is_importable(editable: Env, tmp_path: Path):
    probe = editable.work / "src" / "svs" / "_edit_probe.py"
    try:
        probe.write_text("VALUE = 41 + 1\n", encoding="utf-8")
        result = editable.py("-c", "import svs._edit_probe as p; print(p.VALUE)", cwd=tmp_path)
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == "42"
    finally:
        probe.unlink(missing_ok=True)


def test_edit_005_a_new_voice_profile_in_config_is_listed_at_once(editable: Env, tmp_path: Path):
    source = (editable.work / "config" / "voices" / "alto.json").read_text(encoding="utf-8")
    extra = editable.work / "config" / "voices" / "choir.json"
    try:
        extra.write_text(
            source.replace('"voice_id": "alto"', '"voice_id": "choir"'), encoding="utf-8"
        )
        assert editable.svs("voices", cwd=tmp_path).stdout.split() == sorted((*VOICE_IDS, "choir"))
    finally:
        extra.unlink(missing_ok=True)
    assert editable.svs("voices", cwd=tmp_path).stdout.split() == sorted(VOICE_IDS)


# --- TC-EDIT-006 uninstall ---------------------------------------------------------------


def test_edit_006_uninstalling_removes_the_package_and_the_launcher(
    tmp_path_factory: pytest.TempPathFactory, tmp_path: Path
):
    env = _make_env(tmp_path_factory.mktemp("uninstall"), _private_dependencies(tmp_path_factory))
    assert env.py("-c", "import svs", cwd=tmp_path).returncode == 0
    removed = env.py("-m", "pip", "uninstall", "-y", DISTRIBUTION, cwd=tmp_path)
    assert removed.returncode == 0, removed.stdout + removed.stderr
    assert env.py("-c", "import svs", cwd=tmp_path).returncode != 0
    assert not [p for p in env.scripts.glob("svs*") if p.suffix in ("", ".exe")]
    assert (env.work / "src" / "svs" / "__init__.py").is_file()  # the sources stay
