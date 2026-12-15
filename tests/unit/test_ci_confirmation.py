"""Tests for hosted CI confirmation: a verifier for the evidence of a real GitHub Actions run.

Status: GREEN. Proposed by Colin on 2026-12-14; approved by the Product Owner on 2026-12-14 with the
additions after Grace's review (repository and workflow binding, a scope line).
Requirements: SRS-PORT-001 (Linux, Python 3.10 and 3.14), SRS-MAINT-004 (a built, versioned
package), SRS-CLI-001 (the installed command on Linux); the "hosted CI unconfirmed" item in the
RTM and the log.
QA cases: TC-CIHOST-001 to TC-CIHOST-006 (new). QA 14.4 (TC-CI-001 to 009), TDD 44, TSD 51.

No test can prove that GitHub ran the workflow; only a real run can, and that needs a person
with access to the repository. These tests do not pretend otherwise. They verify the *checker*
that a person feeds with the run's evidence: given the three JSON documents the GitHub REST API
returns for a run (the run, its jobs and its artifacts) and the commit being confirmed, it says
whether the run really covers what the RTM claims and lists every reason it does not. It works
offline on saved files, so it needs no network access and no credentials.

[DECISION 1] Where. A new module ``svs.ci_confirmation`` (like ``svs.evaluation``: not in
    ``svs.__all__``, not part of the ``svs`` command): ``verify_run(run, jobs, artifacts,
    expected_sha, expected_repository, expected_workflow_id) -> CIConfirmation`` and
    ``main(argv=None) -> int`` for ``python -m svs.ci_confirmation verify --run F --jobs F
    --artifacts F --commit SHA --repository OWNER/NAME --workflow-id N``.
    The module imports no network library and reads no token. Alternative: fetch the run itself
    (``gh`` is not installed here, and a token must never reach a tool the team has not
    reviewed). Rejected for now; a person saves the three documents.
[DECISION 2] Input shape. The REST documents ``GET /repos/{owner}/{repo}/actions/runs/{id}``,
    ``.../runs/{id}/jobs`` and ``.../runs/{id}/artifacts``, as JSON. Only a small set of fields
    is read (below); anything else is ignored. The fixtures here follow the published shape and
    were not captured from a live run, so the first real run is also the check that the shape
    is right: if GitHub's fields differ, the verifier must fail clearly, never confirm.
[DECISION 3] What "confirmed" means. Every check below holds; otherwise the result is
    "not confirmed" and *all* failed checks are listed, not only the first.
    Run: ``name == "CI"``, ``path`` starts with ``.github/workflows/ci.yml``, ``head_sha`` equals
    the expected commit, ``repository.full_name`` equals the expected repository (case-insensitive)
    and ``workflow_id`` the expected workflow id (see decision 7),
    ``event`` is ``push`` or ``pull_request``, ``status`` is ``completed``
    and ``conclusion`` is ``success``.
    Jobs: exactly ``Lint, type check, test (Python 3.10)`` and ``... (Python 3.14)``; each
    completed with success, for the same run id and commit, on a runner labelled
    ``ubuntu-latest``; each has, in order, a checkout step, a setup-python step and the named
    steps ``Create virtual environment and install tools``, ``Ruff lint``, ``Ruff format
    check``, ``Pyright``, ``Tests``, ``Build sdist and wheel`` and ``Smoke test the built
    wheel``, all successful; ``Upload distribution`` succeeded on 3.14 and was skipped on 3.10.
    Artifacts: exactly one, named ``dist``, not expired, with a size above zero, whose
    ``workflow_run.id`` is the run's id.
    The expectations live in the module as constants, and a test keeps them equal to
    ``.github/workflows/ci.yml``.
[DECISION 4] Malformed input is not "not confirmed". A document that is not the expected shape
    (not an object, a missing field, a wrong type, a commit that is not 40 lowercase hex
    digits) raises ``ValidationError`` naming the field, so a wrong file cannot look like a
    failed run. A re-run (``run_attempt`` above 1) is confirmed but flagged in the facts.
[DECISION 5] The command. ``verify`` prints ``confirmed: yes`` or ``confirmed: no`` first, then
    the facts (commit, run id and attempt, event, branch, one line per job, the artifact) or one
    ``finding:`` line per failed check. Exit code 0 only when confirmed, 1 when not confirmed or
    for an ``SVSError``, 2 for usage errors. A file over 5 MiB is rejected.
[DECISION 7] Identity (added after Grace's review). Evidence is bound to the intended repository
    and workflow, which the caller supplies from *outside* the evidence (the repository's Actions
    page or their own knowledge; values copied from the run JSON would prove nothing). Both are
    validated (``owner/name`` with letters, digits, ``.``, ``_`` and ``-``; a positive integer id)
    and a missing or mismatched field is a finding or a ``ValidationError`` as above. Only the
    base ``repository`` is bound: a pull request from a fork has a different ``head_repository``
    and still passes.
[DECISION 8] Scope line (added after Grace's review). Every result, confirmed or not, ends with
    the same ``scope:`` line: the artifact is existence evidence only (name, size, not expired),
    one commit, Linux and Python 3.10 and 3.14 only; macOS, Windows, sdist installation and
    release are not covered. Before anything is recorded, the first live run's three documents are
    checked against the verifier (QA procedure), because the fixtures here are synthetic.
[DECISION 6] Scope. The verifier reports evidence only. It never edits the RTM, and one
    confirmed run covers one commit: SRS-PORT-001 stays Partial (macOS and Windows are not in
    the workflow) and the RTM wording changes only with a recorded confirmation. Out of scope:
    fetching runs, authentication, other workflows, other platforms, release or publishing
    checks, and the sdist install.
"""

from __future__ import annotations

import ast
import copy
import importlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, cast

import pytest

import svs.ci_confirmation as ci_module
from svs.ci_confirmation import (
    ARTIFACT_NAME,
    JOB_NAMES,
    NAMED_STEPS,
    CIConfirmation,
    main,
    verify_run,
)
from svs.domain.errors import ValidationError

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
REPO = "example-org/example-repo"
WORKFLOW_ID = 123456
SCOPE_LINE = (
    "scope: Linux, Python 3.10 and 3.14, one commit; the artifact is existence evidence only "
    "(name, size, not expired); macOS, Windows, sdist install and release are not covered"
)
SHA = "0123456789abcdef0123456789abcdef01234567"
OTHER_SHA = "fedcba9876543210fedcba9876543210fedcba98"
VERSIONS = ("3.10", "3.14")
_yaml: Any = importlib.import_module("yaml")


# ---------------------------------------------------------------------------- fixtures


def make_steps(version: str) -> list[dict[str, Any]]:
    names = [
        ("Set up job", "success"),
        ("Run actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1", "success"),
        ("Run actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", "success"),
        ("Create virtual environment and install tools", "success"),
        ("Ruff lint", "success"),
        ("Ruff format check", "success"),
        ("Pyright", "success"),
        ("Tests", "success"),
        ("Build sdist and wheel", "success"),
        ("Smoke test the built wheel", "success"),
        ("Upload distribution", "success" if version == "3.14" else "skipped"),
        ("Post Run actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", "success"),
        ("Post Run actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1", "success"),
        ("Complete job", "success"),
    ]
    return [
        {"name": name, "status": "completed", "conclusion": conclusion, "number": index + 1}
        for index, (name, conclusion) in enumerate(names)
    ]


def make_bundle() -> dict[str, Any]:
    run = {
        "id": 424242,
        "name": "CI",
        "path": ".github/workflows/ci.yml",
        "head_branch": "development",
        "workflow_id": WORKFLOW_ID,
        "repository": {"full_name": REPO},
        "head_sha": SHA,
        "run_number": 57,
        "run_attempt": 1,
        "event": "push",
        "status": "completed",
        "conclusion": "success",
    }
    jobs = {
        "total_count": 2,
        "jobs": [
            {
                "id": 9000 + index,
                "run_id": 424242,
                "name": f"Lint, type check, test (Python {version})",
                "head_sha": SHA,
                "status": "completed",
                "conclusion": "success",
                "labels": ["ubuntu-latest"],
                "steps": make_steps(version),
            }
            for index, version in enumerate(VERSIONS)
        ],
    }
    artifacts = {
        "total_count": 1,
        "artifacts": [
            {
                "id": 77,
                "name": "dist",
                "size_in_bytes": 20480,
                "expired": False,
                "workflow_run": {"id": 424242},
            }
        ],
    }
    return {"run": run, "jobs": jobs, "artifacts": artifacts}


def check(
    bundle: dict[str, Any],
    sha: str = SHA,
    repository: Any = REPO,
    workflow_id: Any = WORKFLOW_ID,
) -> CIConfirmation:
    return verify_run(
        bundle["run"], bundle["jobs"], bundle["artifacts"], sha, repository, workflow_id
    )


def job_of(bundle: dict[str, Any], version: str) -> dict[str, Any]:
    return next(j for j in bundle["jobs"]["jobs"] if j["name"].endswith(f"{version})"))


def step_of(bundle: dict[str, Any], version: str, name: str) -> dict[str, Any]:
    return next(s for s in job_of(bundle, version)["steps"] if s["name"] == name)


# ------------------------------------------- TC-CIHOST-001: expectations match the workflow


def workflow() -> dict[Any, Any]:
    return _yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def test_cihost_001_the_expected_job_names_are_the_workflow_matrix_names():
    job = workflow()["jobs"]["checks"]
    template = job["name"]
    versions = job["strategy"]["matrix"]["python-version"]
    assert tuple(JOB_NAMES) == tuple(
        template.replace("${{ matrix.python-version }}", v) for v in versions
    )
    assert tuple(JOB_NAMES) == tuple(f"Lint, type check, test (Python {v})" for v in VERSIONS)


def test_cihost_001_the_named_steps_are_the_workflow_named_steps_in_order():
    steps = workflow()["jobs"]["checks"]["steps"]
    named = [s["name"] for s in steps if "name" in s]
    assert tuple(NAMED_STEPS) == tuple(named)


def test_cihost_001_the_artifact_name_is_the_one_the_workflow_uploads():
    steps = workflow()["jobs"]["checks"]["steps"]
    upload = next(s for s in steps if s.get("name") == "Upload distribution")
    assert upload["with"]["name"] == ARTIFACT_NAME == "dist"


def test_cihost_001_the_module_is_not_part_of_the_public_api():
    import svs

    assert "ci_confirmation" not in svs.__all__


def test_cihost_001_the_module_uses_no_network_library():
    tree = ast.parse(Path(ci_module.__file__).read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    forbidden = {"socket", "ssl", "http", "urllib", "requests", "httpx", "subprocess", "smtplib"}
    assert not imported & forbidden
    attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not attributes & {"environ", "getenv"}


# ------------------------------------------------------- TC-CIHOST-002: good evidence


def test_cihost_002_a_complete_successful_run_is_confirmed():
    result = check(make_bundle())
    assert isinstance(result, CIConfirmation)
    assert result.confirmed is True
    assert tuple(result.findings) == ()


def test_cihost_002_the_facts_describe_the_run():
    result = check(make_bundle())
    facts = result.facts
    assert facts["commit"] == SHA
    assert facts["repository"] == REPO
    assert facts["workflow_id"] == WORKFLOW_ID
    assert facts["run_id"] == 424242
    assert facts["run_attempt"] == 1
    assert facts["event"] == "push"
    assert facts["branch"] == "development"
    assert dict(cast("dict[str, str]", facts["jobs"])) == dict.fromkeys(JOB_NAMES, "success")
    assert facts["artifact"] == {"name": "dist", "size_in_bytes": 20480}


@pytest.mark.parametrize("event", ["push", "pull_request"])
def test_cihost_002_both_trigger_events_are_accepted(event):
    bundle = make_bundle()
    bundle["run"]["event"] = event
    assert check(bundle).confirmed is True


def test_cihost_002_a_workflow_path_with_a_ref_suffix_is_accepted():
    bundle = make_bundle()
    bundle["run"]["path"] = ".github/workflows/ci.yml@refs/heads/development"
    assert check(bundle).confirmed is True


def test_cihost_002_extra_steps_extra_fields_and_job_order_do_not_matter():
    bundle = make_bundle()
    bundle["jobs"]["jobs"].reverse()
    bundle["run"]["unrelated"] = {"x": 1}
    job_of(bundle, "3.10")["steps"].append(
        {"name": "Extra", "status": "completed", "conclusion": "success", "number": 99}
    )
    assert check(bundle).confirmed is True


def test_cihost_002_the_repository_name_is_compared_without_regard_to_case():
    bundle = make_bundle()
    bundle["run"]["repository"]["full_name"] = REPO.upper()
    assert check(bundle).confirmed is True
    assert check(make_bundle(), repository=REPO.upper()).confirmed is True


def test_cihost_002_a_pull_request_from_a_fork_is_bound_by_the_base_repository():
    bundle = make_bundle()
    bundle["run"]["event"] = "pull_request"
    bundle["run"]["head_repository"] = {"full_name": "someone/fork"}
    assert check(bundle).confirmed is True


def test_cihost_002_a_rerun_is_confirmed_but_flagged():
    bundle = make_bundle()
    bundle["run"]["run_attempt"] = 2
    result = check(bundle)
    assert result.confirmed is True
    assert result.facts["run_attempt"] == 2
    assert any("re-run" in note for note in result.notes)


def test_cihost_002_every_result_carries_the_same_scope_line():
    good = check(make_bundle())
    bundle = make_bundle()
    bundle["run"]["conclusion"] = "failure"
    bad = check(bundle)
    assert good.scope == bad.scope == SCOPE_LINE


def test_cihost_002_the_inputs_are_not_modified():
    bundle = make_bundle()
    before = copy.deepcopy(bundle)
    check(bundle)
    assert bundle == before


def test_cihost_002_the_result_is_immutable():
    result = check(make_bundle())
    with pytest.raises(AttributeError):
        result.confirmed = False  # type: ignore[misc]
    with pytest.raises(TypeError):
        result.facts["commit"] = "x"  # type: ignore[index]


# ------------------------------------------------------ TC-CIHOST-003: bad evidence


def _set(path: tuple[Any, ...], value: Any):
    def apply(bundle: dict[str, Any]) -> None:
        target = bundle
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value

    return apply


def _drop_job(version: str):
    def apply(bundle: dict[str, Any]) -> None:
        bundle["jobs"]["jobs"] = [
            j for j in bundle["jobs"]["jobs"] if f"{version})" not in j["name"]
        ]
        bundle["jobs"]["total_count"] = 1

    return apply


def _add_job(bundle: dict[str, Any]) -> None:
    extra = copy.deepcopy(job_of(bundle, "3.10"))
    extra["name"] = "Lint, type check, test (Python 3.9)"
    bundle["jobs"]["jobs"].append(extra)


def _step_state(version: str, name: str, conclusion: str):
    def apply(bundle: dict[str, Any]) -> None:
        step_of(bundle, version, name)["conclusion"] = conclusion

    return apply


def _drop_step(version: str, name: str):
    def apply(bundle: dict[str, Any]) -> None:
        job = job_of(bundle, version)
        job["steps"] = [s for s in job["steps"] if s["name"] != name]

    return apply


def _swap_steps(bundle: dict[str, Any]) -> None:
    steps = job_of(bundle, "3.14")["steps"]
    names = [s["name"] for s in steps]
    a, b = names.index("Ruff lint"), names.index("Pyright")
    steps[a], steps[b] = steps[b], steps[a]


def _job_field(version: str, key: str, value: Any):
    def apply(bundle: dict[str, Any]) -> None:
        job_of(bundle, version)[key] = value

    return apply


BAD_EVIDENCE = [
    ("run-name", _set(("run", "name"), "Other"), "run name"),
    ("run-path", _set(("run", "path"), ".github/workflows/other.yml"), "workflow path"),
    ("run-sha", _set(("run", "head_sha"), OTHER_SHA), "commit"),
    ("run-path-near-prefix", _set(("run", "path"), ".github/workflows/ci.yml-malicious"), "path"),
    ("run-path-longer-name", _set(("run", "path"), ".github/workflows/ci.yml2"), "path"),
    ("run-path-subpath", _set(("run", "path"), ".github/workflows/ci.yml/x"), "path"),
    ("run-path-empty-ref", _set(("run", "path"), ".github/workflows/ci.yml@"), "path"),
    (
        "run-other-repository",
        _set(("run", "repository", "full_name"), "other-org/example-repo"),
        "repository",
    ),
    ("run-other-workflow", _set(("run", "workflow_id"), 654321), "workflow"),
    ("artifact-other-run", _set(("artifacts", "artifacts", 0, "workflow_run", "id"), 1), "run id"),
    ("run-event-schedule", _set(("run", "event"), "schedule"), "event"),
    ("run-in-progress", _set(("run", "status"), "in_progress"), "status"),
    ("run-failed", _set(("run", "conclusion"), "failure"), "conclusion"),
    ("run-cancelled", _set(("run", "conclusion"), "cancelled"), "conclusion"),
    ("run-no-conclusion", _set(("run", "conclusion"), None), "conclusion"),
    ("job-missing-310", _drop_job("3.10"), "Python 3.10"),
    ("job-missing-314", _drop_job("3.14"), "Python 3.14"),
    ("job-unexpected", _add_job, "Python 3.9"),
    ("job-failed", _job_field("3.10", "conclusion", "failure"), "Python 3.10"),
    ("job-cancelled", _job_field("3.14", "conclusion", "cancelled"), "Python 3.14"),
    ("job-not-completed", _job_field("3.14", "status", "in_progress"), "Python 3.14"),
    ("job-other-run", _job_field("3.10", "run_id", 1), "run id"),
    ("job-other-sha", _job_field("3.14", "head_sha", OTHER_SHA), "commit"),
    ("job-windows", _job_field("3.10", "labels", ["windows-latest"]), "ubuntu-latest"),
    ("job-no-labels", _job_field("3.14", "labels", []), "ubuntu-latest"),
    ("step-failed", _step_state("3.10", "Tests", "failure"), "Tests"),
    ("step-skipped", _step_state("3.14", "Pyright", "skipped"), "Pyright"),
    ("step-missing", _drop_step("3.14", "Build sdist and wheel"), "Build sdist and wheel"),
    ("step-smoke-failed", _step_state("3.10", "Smoke test the built wheel", "failure"), "Smoke"),
    (
        "step-checkout-missing",
        _drop_step("3.10", "Run actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"),
        "checkout",
    ),
    ("step-order", _swap_steps, "order"),
    ("upload-skipped-on-314", _step_state("3.14", "Upload distribution", "skipped"), "Upload"),
    ("upload-failed-on-314", _step_state("3.14", "Upload distribution", "failure"), "Upload"),
    ("upload-ran-on-310", _step_state("3.10", "Upload distribution", "success"), "Upload"),
    ("artifact-missing", _set(("artifacts", "artifacts"), []), "artifact"),
    ("artifact-wrong-name", _set(("artifacts", "artifacts", 0, "name"), "build"), "artifact"),
    ("artifact-expired", _set(("artifacts", "artifacts", 0, "expired"), True), "expired"),
    ("artifact-empty", _set(("artifacts", "artifacts", 0, "size_in_bytes"), 0), "size"),
]


@pytest.mark.parametrize(
    ("mutate", "keyword"),
    [(m, k) for _, m, k in BAD_EVIDENCE],
    ids=[name for name, _, _ in BAD_EVIDENCE],
)
def test_cihost_003_evidence_that_does_not_cover_the_claim_is_not_confirmed(mutate, keyword):
    bundle = make_bundle()
    mutate(bundle)
    result = check(bundle)
    assert result.confirmed is False
    assert any(keyword.lower() in finding.lower() for finding in result.findings), result.findings


def test_cihost_003_a_second_artifact_is_not_confirmed():
    bundle = make_bundle()
    bundle["artifacts"]["artifacts"].append(
        {
            "id": 78,
            "name": "extra",
            "size_in_bytes": 5,
            "expired": False,
            "workflow_run": {"id": 424242},
        }
    )
    result = check(bundle)
    assert result.confirmed is False
    assert any("artifact" in f for f in result.findings)


def test_cihost_003_every_failed_check_is_listed_not_only_the_first():
    bundle = make_bundle()
    bundle["run"]["conclusion"] = "failure"
    step_of(bundle, "3.10", "Tests")["conclusion"] = "failure"
    bundle["artifacts"]["artifacts"] = []
    result = check(bundle)
    assert result.confirmed is False
    assert len(result.findings) >= 3


def test_cihost_003_a_different_expected_commit_is_not_confirmed():
    result = check(make_bundle(), OTHER_SHA)
    assert result.confirmed is False
    assert any("commit" in f for f in result.findings)


def test_cihost_003_findings_contain_no_secrets_or_urls():
    bundle = make_bundle()
    bundle["run"]["conclusion"] = "failure"
    bundle["run"]["html_url"] = "https://example.invalid/run"
    result = check(bundle)
    assert not any("http" in f for f in result.findings)


# ---------------------------------------------------- TC-CIHOST-004: malformed evidence


def _bad(path: tuple[Any, ...], value: Any):
    return _set(path, value)


def _pop(path: tuple[Any, ...]):
    def apply(bundle: dict[str, Any]) -> None:
        target = bundle
        for key in path[:-1]:
            target = target[key]
        del target[path[-1]]

    return apply


MALFORMED = [
    ("run-not-object", lambda b: b.update(run=[b["run"]]), "run"),
    ("jobs-not-object", lambda b: b.update(jobs=[]), "jobs"),
    ("artifacts-not-object", lambda b: b.update(artifacts="x"), "artifacts"),
    ("run-id-missing", _pop(("run", "id")), "id"),
    ("run-id-string", _bad(("run", "id"), "424242"), "id"),
    ("run-id-bool", _bad(("run", "id"), True), "id"),
    ("run-name-number", _bad(("run", "name"), 7), "name"),
    ("run-repository-missing", _pop(("run", "repository")), "repository"),
    ("run-repository-not-object", _bad(("run", "repository"), "x/y"), "repository"),
    ("run-full-name-missing", _pop(("run", "repository", "full_name")), "full_name"),
    ("run-full-name-number", _bad(("run", "repository", "full_name"), 5), "full_name"),
    ("run-workflow-id-missing", _pop(("run", "workflow_id")), "workflow_id"),
    ("run-workflow-id-string", _bad(("run", "workflow_id"), "123456"), "workflow_id"),
    ("run-workflow-id-bool", _bad(("run", "workflow_id"), True), "workflow_id"),
    ("artifact-run-missing", _pop(("artifacts", "artifacts", 0, "workflow_run")), "workflow_run"),
    (
        "artifact-run-id-string",
        _bad(("artifacts", "artifacts", 0, "workflow_run", "id"), "9"),
        "workflow_run",
    ),
    ("run-sha-missing", _pop(("run", "head_sha")), "head_sha"),
    ("run-attempt-zero", _bad(("run", "run_attempt"), 0), "run_attempt"),
    ("run-attempt-string", _bad(("run", "run_attempt"), "1"), "run_attempt"),
    ("jobs-list-missing", _pop(("jobs", "jobs")), "jobs"),
    ("jobs-list-not-list", _bad(("jobs", "jobs"), {}), "jobs"),
    ("job-not-object", _bad(("jobs", "jobs", 0), 5), "jobs[0]"),
    ("job-name-missing", _pop(("jobs", "jobs", 0, "name")), "name"),
    ("job-steps-not-list", _bad(("jobs", "jobs", 1, "steps"), "x"), "steps"),
    ("job-step-not-object", _bad(("jobs", "jobs", 0, "steps", 2), "x"), "steps"),
    ("job-labels-not-list", _bad(("jobs", "jobs", 0, "labels"), "ubuntu-latest"), "labels"),
    ("artifacts-list-missing", _pop(("artifacts", "artifacts")), "artifacts"),
    ("artifact-not-object", _bad(("artifacts", "artifacts", 0), []), "artifacts[0]"),
    ("artifact-size-string", _bad(("artifacts", "artifacts", 0, "size_in_bytes"), "9"), "size"),
    ("artifact-expired-string", _bad(("artifacts", "artifacts", 0, "expired"), "no"), "expired"),
]


@pytest.mark.parametrize(
    ("mutate", "message"),
    [(m, msg) for _, m, msg in MALFORMED],
    ids=[name for name, _, _ in MALFORMED],
)
def test_cihost_004_a_document_of_the_wrong_shape_is_a_validation_error(mutate, message):
    bundle = make_bundle()
    mutate(bundle)
    with pytest.raises(ValidationError, match=re.escape(message)):
        check(bundle)


@pytest.mark.parametrize(
    "sha",
    ["", "abc123", SHA.upper(), SHA[:-1], SHA + "0", "g" * 40, None, 7],
)
def test_cihost_004_the_expected_commit_must_be_forty_lowercase_hex_digits(sha):
    with pytest.raises(ValidationError, match="commit"):
        check(make_bundle(), sha=sha)


@pytest.mark.parametrize("repository", ["", "noslash", "a/b/c", "a b/c", "/x", "x/", None, 7])
def test_cihost_004_the_expected_repository_must_be_owner_slash_name(repository):
    with pytest.raises(ValidationError, match="repository"):
        check(make_bundle(), repository=repository)


@pytest.mark.parametrize("workflow_id", [0, -1, "1", True, None, 1.5])
def test_cihost_004_the_expected_workflow_id_must_be_a_positive_integer(workflow_id):
    with pytest.raises(ValidationError, match="workflow"):
        check(make_bundle(), workflow_id=workflow_id)


# ----------------------------------------------------------- TC-CIHOST-005: the command


def write_bundle(directory: Path, bundle: dict[str, Any]) -> dict[str, Path]:
    paths = {key: directory / f"{key}.json" for key in ("run", "jobs", "artifacts")}
    for key, path in paths.items():
        path.write_text(json.dumps(bundle[key]), encoding="utf-8")
    return paths


def argv_for(paths: dict[str, Path], sha: str = SHA) -> list[str]:
    return [
        "verify",
        "--run",
        str(paths["run"]),
        "--jobs",
        str(paths["jobs"]),
        "--artifacts",
        str(paths["artifacts"]),
        "--commit",
        sha,
        "--repository",
        REPO,
        "--workflow-id",
        str(WORKFLOW_ID),
    ]


def test_cihost_005_a_confirmed_run_prints_the_facts_and_exits_zero(tmp_path, capsys):
    paths = write_bundle(tmp_path, make_bundle())
    assert main(argv_for(paths)) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "confirmed: yes"
    assert f"commit: {SHA}" in lines
    assert f"repository: {REPO} (workflow {WORKFLOW_ID})" in lines
    assert lines[-1] == SCOPE_LINE
    assert "run: 424242 (attempt 1, push, branch development)" in lines
    assert "job: Lint, type check, test (Python 3.10): success" in lines
    assert "job: Lint, type check, test (Python 3.14): success" in lines
    assert "artifact: dist (20480 bytes)" in lines
    assert not any(line.startswith("finding:") for line in lines)


def test_cihost_005_a_run_that_is_not_confirmed_prints_findings_and_exits_one(tmp_path, capsys):
    bundle = make_bundle()
    step_of(bundle, "3.10", "Tests")["conclusion"] = "failure"
    bundle["artifacts"]["artifacts"] = []
    paths = write_bundle(tmp_path, bundle)
    assert main(argv_for(paths)) == 1
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert lines[0] == "confirmed: no"
    assert sum(line.startswith("finding: ") for line in lines) >= 2
    assert lines[-1] == SCOPE_LINE
    assert captured.err == ""


def test_cihost_005_a_rerun_note_is_printed(tmp_path, capsys):
    bundle = make_bundle()
    bundle["run"]["run_attempt"] = 3
    assert main(argv_for(write_bundle(tmp_path, bundle))) == 0
    assert any(line.startswith("note: ") for line in capsys.readouterr().out.splitlines())


def test_cihost_005_a_malformed_document_exits_one_with_one_error_line(tmp_path, capsys):
    bundle = make_bundle()
    bundle["run"]["id"] = "x"
    assert main(argv_for(write_bundle(tmp_path, bundle))) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error: ")
    assert captured.err.count("\n") == 1
    assert "Traceback" not in captured.err


@pytest.mark.parametrize("content", ["not json", "", "[1, 2]", "﻿"])
def test_cihost_005_a_file_that_is_not_a_json_object_exits_one(tmp_path, capsys, content):
    paths = write_bundle(tmp_path, make_bundle())
    paths["jobs"].write_text(content, encoding="utf-8")
    assert main(argv_for(paths)) == 1
    assert capsys.readouterr().err.startswith("error: ")


def test_cihost_005_a_missing_file_exits_one(tmp_path, capsys):
    paths = write_bundle(tmp_path, make_bundle())
    paths["run"].unlink()
    assert main(argv_for(paths)) == 1
    assert capsys.readouterr().err.startswith("error: ")


def test_cihost_005_a_file_over_five_mebibytes_is_rejected(tmp_path, capsys):
    paths = write_bundle(tmp_path, make_bundle())
    paths["artifacts"].write_text('{"pad": "' + "x" * (5 * 1024 * 1024) + '"}', encoding="utf-8")
    assert main(argv_for(paths)) == 1
    assert "error: " in capsys.readouterr().err


def test_cihost_005_another_repository_is_not_confirmed(tmp_path, capsys):
    paths = write_bundle(tmp_path, make_bundle())
    argv = argv_for(paths)
    argv[argv.index("--repository") + 1] = "other-org/example-repo"
    assert main(argv) == 1
    assert capsys.readouterr().out.startswith("confirmed: no")


@pytest.mark.parametrize(("option", "value"), [("--repository", "bad"), ("--workflow-id", "x")])
def test_cihost_005_an_invalid_identity_option_exits_one_or_two(tmp_path, capsys, option, value):
    argv = argv_for(write_bundle(tmp_path, make_bundle()))
    argv[argv.index(option) + 1] = value
    try:
        code = main(argv)
    except SystemExit as raised:
        code = raised.code
    assert code in (1, 2)
    assert capsys.readouterr().out == ""


def test_cihost_005_an_invalid_commit_exits_one(tmp_path, capsys):
    paths = write_bundle(tmp_path, make_bundle())
    assert main(argv_for(paths, "abc")) == 1
    assert "commit" in capsys.readouterr().err


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["unknown"],
        ["verify"],
        ["verify", "--run", "r", "--jobs", "j", "--artifacts", "a"],
        ["verify", "--run", "r", "--jobs", "j", "--commit", SHA],
        [
            "verify",
            "--run",
            "r",
            "--jobs",
            "j",
            "--artifacts",
            "a",
            "--commit",
            SHA,
            "--workflow-id",
            "1",
        ],
        [
            "verify",
            "--run",
            "r",
            "--jobs",
            "j",
            "--artifacts",
            "a",
            "--commit",
            SHA,
            "--repository",
            "a/b",
        ],
        ["verify", "--ru", "r", "--jobs", "j", "--artifacts", "a", "--commit", SHA],
    ],
)
def test_cihost_005_usage_errors_exit_two(argv, capsys):
    with pytest.raises(SystemExit) as raised:
        main(argv)
    assert raised.value.code == 2
    assert capsys.readouterr().out == ""


def test_cihost_005_the_files_are_not_modified(tmp_path):
    paths = write_bundle(tmp_path, make_bundle())
    before = {key: path.read_bytes() for key, path in paths.items()}
    main(argv_for(paths))
    assert {key: path.read_bytes() for key, path in paths.items()} == before


# ------------------------------------------------------------ TC-CIHOST-006: as a module


def test_cihost_006_the_module_runs_with_python_dash_m(tmp_path):
    paths = write_bundle(tmp_path, make_bundle())
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(SRC), env.get("PYTHONPATH", "")])
    done = subprocess.run(
        [sys.executable, "-m", "svs.ci_confirmation", *argv_for(paths)],
        capture_output=True,
        text=True,
        cwd=tmp_path,
        env=env,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0
    assert done.stdout.splitlines()[0] == "confirmed: yes"
    assert done.stderr == ""
