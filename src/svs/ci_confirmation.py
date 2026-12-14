"""Hosted CI confirmation (QA 14.7, TDD 44.2).

No test can prove that GitHub ran the workflow; only a real run can, and a person with access to
the repository has to look at it. This module checks the *evidence* of such a run offline: given
the three JSON documents the GitHub REST API returns for a run (the run, its jobs and its
artifacts), the commit, the repository and the workflow id the caller expects, it says whether
the run covers what ``.github/workflows/ci.yml`` promises and lists every reason it does not.

It imports no network library and reads no token. The expected repository and workflow id must
come from outside the evidence (the repository's Actions page or the caller's own knowledge);
values copied from the run JSON would prove nothing. The result is evidence only: it never
edits the RTM, and it covers one commit on Linux with Python 3.10 and 3.14. The artifact check is
existence evidence (name, size, not expired), not proof of its contents.

Run it with ``python -m svs.ci_confirmation verify --run F --jobs F --artifacts F --commit SHA
--repository OWNER/NAME --workflow-id N``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import TypeAlias, cast

from svs.domain.errors import SVSError, ValidationError
from svs.domain.numeric import short_repr

WORKFLOW_NAME = "CI"
WORKFLOW_PATH = ".github/workflows/ci.yml"
JOB_NAMES: tuple[str, ...] = (
    "Lint, type check, test (Python 3.10)",
    "Lint, type check, test (Python 3.14)",
)
NAMED_STEPS: tuple[str, ...] = (
    "Create virtual environment and install tools",
    "Ruff lint",
    "Ruff format check",
    "Pyright",
    "Tests",
    "Build sdist and wheel",
    "Smoke test the built wheel",
    "Upload distribution",
)
ARTIFACT_NAME = "dist"
SCOPE = (
    "scope: Linux, Python 3.10 and 3.14, one commit; the artifact is existence evidence only "
    "(name, size, not expired); macOS, Windows, sdist install and release are not covered"
)

_UPLOAD_STEP = "Upload distribution"
_UPLOAD_VERSION = "(Python 3.14)"
_FIRST_NAMED = NAMED_STEPS[0]
_CHECKOUT = "Run actions/checkout@"
_SETUP_PYTHON = "Run actions/setup-python@"
_RUNNER_LABEL = "ubuntu-latest"
_EVENTS = ("push", "pull_request")
_MAX_FILE_BYTES = 5 * 1024 * 1024
_SHA = re.compile(r"[0-9a-f]{40}")
_REPOSITORY = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")

_Doc: TypeAlias = dict[str, object]


@dataclass(frozen=True)
class CIConfirmation:
    """The outcome for one run. ``findings`` is empty exactly when ``confirmed`` is true."""

    confirmed: bool
    findings: tuple[str, ...]
    notes: tuple[str, ...]
    facts: Mapping[str, object]
    scope: str = SCOPE


def _object(value: object, label: str) -> _Doc:
    if not isinstance(value, Mapping):
        raise ValidationError(f"{label} must be a JSON object, got {short_repr(value)}")
    return {str(key): item for key, item in cast("Mapping[object, object]", value).items()}


def _integer(document: _Doc, key: str, label: str, minimum: int = 0) -> int:
    value = document.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValidationError(f"{label}.{key} must be an integer of at least {minimum}")
    return value


def _string(document: _Doc, key: str, label: str) -> str:
    value = document.get(key)
    if not isinstance(value, str):
        raise ValidationError(f"{label}.{key} must be a string")
    return value


def _optional_string(document: _Doc, key: str, label: str) -> str | None:
    value = document.get(key)
    if value is not None and not isinstance(value, str):
        raise ValidationError(f"{label}.{key} must be a string or null")
    return value


def _list(document: _Doc, key: str, label: str) -> list[object]:
    value = document.get(key)
    if not isinstance(value, list):
        raise ValidationError(f"{label}.{key} must be a list")
    return cast("list[object]", value)


def _expected(sha: object, repository: object, workflow_id: object) -> tuple[str, str, int]:
    if not isinstance(sha, str) or not _SHA.fullmatch(sha):
        raise ValidationError("commit must be 40 lowercase hexadecimal digits")
    if not isinstance(repository, str) or not _REPOSITORY.fullmatch(repository):
        raise ValidationError(f"repository must be OWNER/NAME, got {short_repr(repository)}")
    if isinstance(workflow_id, bool) or not isinstance(workflow_id, int) or workflow_id < 1:
        raise ValidationError(
            f"workflow id must be a positive integer, got {short_repr(workflow_id)}"
        )
    return sha, repository, workflow_id


@dataclass(frozen=True)
class _Job:
    name: str
    status: str
    conclusion: str | None
    run_id: int
    head_sha: str
    labels: tuple[str, ...]
    steps: tuple[tuple[str, str | None], ...]


def _job(raw: object, index: int) -> _Job:
    label = f"jobs.jobs[{index}]"
    document = _object(raw, label)
    labels = _list(document, "labels", label)
    if not all(isinstance(item, str) for item in labels):
        raise ValidationError(f"{label}.labels must be a list of strings")
    steps: list[tuple[str, str | None]] = []
    for step_index, step_raw in enumerate(_list(document, "steps", label)):
        step_label = f"{label}.steps[{step_index}]"
        step = _object(step_raw, step_label)
        steps.append(
            (_string(step, "name", step_label), _optional_string(step, "conclusion", step_label))
        )
    return _Job(
        name=_string(document, "name", label),
        status=_string(document, "status", label),
        conclusion=_optional_string(document, "conclusion", label),
        run_id=_integer(document, "run_id", label, 1),
        head_sha=_string(document, "head_sha", label),
        labels=tuple(cast("list[str]", labels)),
        steps=tuple(steps),
    )


def _check_job(job: _Job, run_id: int, sha: str, findings: list[str]) -> None:
    where = f"job {job.name!r}"
    if job.status != "completed" or job.conclusion != "success":
        findings.append(f"{where} is {job.status}/{job.conclusion}, expected completed/success")
    if job.run_id != run_id:
        findings.append(f"{where} has run id {job.run_id}, expected {run_id}")
    if job.head_sha != sha:
        findings.append(f"{where} was run for commit {job.head_sha}, not the expected commit")
    if _RUNNER_LABEL not in job.labels:
        findings.append(f"{where} did not run on {_RUNNER_LABEL}")
    names = [name for name, _ in job.steps]
    conclusions = dict(job.steps)
    positions: dict[str, int] = {}
    for prefix, what in ((_CHECKOUT, "checkout"), (_SETUP_PYTHON, "setup-python")):
        hits = [i for i, name in enumerate(names) if name.startswith(prefix)]
        if not hits:
            findings.append(f"{where}: {what} step is missing")
        else:
            positions[what] = hits[0]
            if job.steps[hits[0]][1] != "success":
                findings.append(f"{where}: {what} step is {job.steps[hits[0]][1]}")
    for needed in NAMED_STEPS:
        if needed not in conclusions:
            findings.append(f"{where}: step {needed!r} is missing")
    if [n for n in names if n in NAMED_STEPS] != [n for n in NAMED_STEPS if n in conclusions]:
        findings.append(f"{where}: steps are out of order")
    if (
        {"checkout", "setup-python"} <= positions.keys()
        and _FIRST_NAMED in names
        and not positions["checkout"] < positions["setup-python"] < names.index(_FIRST_NAMED)
    ):
        findings.append(f"{where}: checkout and setup-python are out of order")
    upload = "success" if job.name.endswith(_UPLOAD_VERSION) else "skipped"
    for needed in NAMED_STEPS:
        if needed in conclusions:
            expected = upload if needed == _UPLOAD_STEP else "success"
            if conclusions[needed] != expected:
                findings.append(
                    f"{where}: step {needed!r} is {conclusions[needed]}, expected {expected}"
                )


def _check_artifacts(artifacts: _Doc, run_id: int, findings: list[str]) -> dict[str, object] | None:
    found: list[tuple[str, int, bool, int]] = []
    for index, raw in enumerate(_list(artifacts, "artifacts", "artifacts")):
        label = f"artifacts.artifacts[{index}]"
        item = _object(raw, label)
        expired = item.get("expired")
        if not isinstance(expired, bool):
            raise ValidationError(f"{label}.expired must be true or false")
        owner = _object(item.get("workflow_run"), f"{label}.workflow_run")
        found.append(
            (
                _string(item, "name", label),
                _integer(item, "size_in_bytes", label),
                expired,
                _integer(owner, "id", f"{label}.workflow_run", 1),
            )
        )
    if len(found) != 1:
        findings.append(f"expected exactly one artifact, found {len(found)}")
        return None
    name, size, expired, owner_id = found[0]
    if name != ARTIFACT_NAME:
        findings.append(f"artifact is named {name!r}, expected {ARTIFACT_NAME!r}")
        return None
    if expired:
        findings.append(f"artifact {name} has expired")
    if size <= 0:
        findings.append(f"artifact {name} has size 0")
    if owner_id != run_id:
        findings.append(f"artifact {name} belongs to run id {owner_id}, expected {run_id}")
    return {"name": name, "size_in_bytes": size}


def verify_run(
    run: object,
    jobs: object,
    artifacts: object,
    expected_sha: object,
    expected_repository: object,
    expected_workflow_id: object,
) -> CIConfirmation:
    """Check the evidence of one run; raises ``ValidationError`` for malformed input."""
    sha, repository, workflow_id = _expected(
        expected_sha, expected_repository, expected_workflow_id
    )
    run_doc = _object(run, "run")
    jobs_doc = _object(jobs, "jobs")
    artifacts_doc = _object(artifacts, "artifacts")
    run_id = _integer(run_doc, "id", "run", 1)
    name = _string(run_doc, "name", "run")
    path = _string(run_doc, "path", "run")
    head_sha = _string(run_doc, "head_sha", "run")
    branch = _string(run_doc, "head_branch", "run")
    attempt = _integer(run_doc, "run_attempt", "run", 1)
    event = _string(run_doc, "event", "run")
    status = _string(run_doc, "status", "run")
    conclusion = _optional_string(run_doc, "conclusion", "run")
    actual_workflow = _integer(run_doc, "workflow_id", "run", 1)
    actual_repository = _string(
        _object(run_doc.get("repository"), "run.repository"), "full_name", "run.repository"
    )
    parsed = [_job(raw, index) for index, raw in enumerate(_list(jobs_doc, "jobs", "jobs"))]

    findings: list[str] = []
    notes: list[str] = []
    if name != WORKFLOW_NAME:
        findings.append(f"run name is {name!r}, expected {WORKFLOW_NAME!r}")
    if path != WORKFLOW_PATH and not (
        path.startswith(WORKFLOW_PATH + "@") and path[len(WORKFLOW_PATH) + 1 :]
    ):
        findings.append(f"workflow path is {path!r}, expected {WORKFLOW_PATH}")
    if actual_workflow != workflow_id:
        findings.append(f"workflow id is {actual_workflow}, expected {workflow_id}")
    if actual_repository.casefold() != repository.casefold():
        findings.append(f"repository is {actual_repository!r}, expected {repository!r}")
    if head_sha != sha:
        findings.append(f"run commit is {head_sha}, not the expected commit {sha}")
    if event not in _EVENTS:
        findings.append(f"event is {event!r}, expected push or pull_request")
    if status != "completed":
        findings.append(f"run status is {status!r}, expected completed")
    if conclusion != "success":
        findings.append(f"run conclusion is {conclusion!r}, expected success")
    if attempt > 1:
        notes.append(f"this is a re-run (attempt {attempt})")

    seen: dict[str, str | None] = {}
    for job in parsed:
        if job.name in seen:
            findings.append(f"duplicate job {job.name!r}")
        elif job.name not in JOB_NAMES:
            seen[job.name] = job.conclusion
            findings.append(f"unexpected job {job.name!r}")
        else:
            seen[job.name] = job.conclusion
            _check_job(job, run_id, sha, findings)
    findings.extend(f"job {needed!r} is missing" for needed in JOB_NAMES if needed not in seen)
    artifact = _check_artifacts(artifacts_doc, run_id, findings)

    facts: dict[str, object] = {
        "commit": sha,
        "repository": actual_repository,
        "workflow_id": actual_workflow,
        "run_id": run_id,
        "run_attempt": attempt,
        "event": event,
        "branch": branch,
        "jobs": MappingProxyType({n: seen[n] for n in JOB_NAMES if n in seen}),
        "artifact": artifact,
    }
    return CIConfirmation(not findings, tuple(findings), tuple(notes), MappingProxyType(facts))


def _load(path: str, label: str) -> object:
    target = Path(path)
    try:
        if target.stat().st_size > _MAX_FILE_BYTES:
            raise ValidationError(f"{label} file is over 5 MiB: {short_repr(target.name)}")
        return cast(object, json.loads(target.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        raise ValidationError(
            f"{label} file cannot be read as JSON: {short_repr(target.name)}"
        ) from error


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m svs.ci_confirmation", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify", help="check a run's evidence", allow_abbrev=False)
    for option in ("run", "jobs", "artifacts", "commit", "repository", "workflow-id"):
        verify.add_argument(f"--{option}", required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """0 when confirmed, 1 when not confirmed or for an SVS error, 2 for usage errors."""
    arguments = _parser().parse_args(None if argv is None else list(argv))
    try:
        raw_id = cast(str, arguments.workflow_id)
        workflow_id: object = int(raw_id) if re.fullmatch(r"[0-9]+", raw_id) else raw_id
        result = verify_run(
            _load(cast(str, arguments.run), "run"),
            _load(cast(str, arguments.jobs), "jobs"),
            _load(cast(str, arguments.artifacts), "artifacts"),
            cast(str, arguments.commit),
            cast(str, arguments.repository),
            workflow_id,
        )
    except SVSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"confirmed: {'yes' if result.confirmed else 'no'}")
    for note in result.notes:
        print(f"note: {note}")
    if result.confirmed:
        facts = result.facts
        artifact = cast("dict[str, object]", facts["artifact"])
        print(f"commit: {facts['commit']}")
        print(f"repository: {facts['repository']} (workflow {facts['workflow_id']})")
        print(
            f"run: {facts['run_id']} (attempt {facts['run_attempt']}, {facts['event']}, "
            f"branch {facts['branch']})"
        )
        for job_name, outcome in cast("Mapping[str, str | None]", facts["jobs"]).items():
            print(f"job: {job_name}: {outcome}")
        print(f"artifact: {artifact['name']} ({artifact['size_in_bytes']} bytes)")
    else:
        for finding in result.findings:
            print(f"finding: {finding}")
    print(result.scope)
    return 0 if result.confirmed else 1


if __name__ == "__main__":
    raise SystemExit(main())
