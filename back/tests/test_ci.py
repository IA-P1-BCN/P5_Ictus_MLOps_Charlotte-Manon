"""T04: the CI workflow and the pre-commit config keep the promises of issue #19 (static check)."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
PRE_COMMIT = ROOT / ".pre-commit-config.yaml"


def _workflow():
    return yaml.safe_load(WORKFLOW.read_text())


def _commands(job):
    return "\n".join(step.get("run", "") for step in job["steps"])


def test_workflow_runs_on_pull_requests_to_dev():
    wf = _workflow()
    triggers = wf.get("on") or wf[True]  # PyYAML reads the bare key `on` as the boolean True
    assert "dev" in triggers["pull_request"]["branches"]


def test_three_jobs_named_like_the_required_checks():
    # Branch protection refers to these names: renaming a job silently un-requires it.
    assert set(_workflow()["jobs"]) == {"lint", "tests", "docker"}


def test_lint_runs_ruff_check_and_format_check():
    cmds = _commands(_workflow()["jobs"]["lint"])
    assert "ruff check" in cmds
    assert "ruff format --check" in cmds


def test_lint_fails_when_a_notebook_is_not_stripped():
    # The pre-commit hook only protects whoever installed it; CI protects everyone.
    cmds = _commands(_workflow()["jobs"]["lint"])
    assert "nbstripout --verify" in cmds


def test_tests_job_runs_pytest_with_the_locked_dependencies():
    cmds = _commands(_workflow()["jobs"]["tests"])
    assert "uv sync --locked" in cmds
    assert "pytest" in cmds


def test_docker_job_builds_and_starts_the_stack():
    cmds = _commands(_workflow()["jobs"]["docker"])
    assert "cp .env.example .env" in cmds
    assert "docker compose build" in cmds
    assert "docker compose up -d --wait" in cmds


def test_pre_commit_has_nbstripout_and_ruff_hooks():
    config = yaml.safe_load(PRE_COMMIT.read_text())
    hooks = {hook["id"] for repo in config["repos"] for hook in repo["hooks"]}
    assert {"nbstripout", "ruff-check", "ruff-format"} <= hooks


def test_pre_commit_runs_pytest_before_push_not_before_commit():
    # Tests can take minutes later on: they block a push, never a (possibly red TDD) commit.
    config = yaml.safe_load(PRE_COMMIT.read_text())
    hook = next(h for r in config["repos"] for h in r["hooks"] if h["id"] == "pytest")
    assert hook["stages"] == ["pre-push"]


def test_pre_commit_ruff_version_matches_the_lockfile():
    # Same ruff in the hook and in CI, otherwise the two disagree on formatting.
    lock = (ROOT / "back" / "uv.lock").read_text()
    locked = re.search(r'name = "ruff"\nversion = "([^"]+)"', lock).group(1)
    config = yaml.safe_load(PRE_COMMIT.read_text())
    rev = next(r["rev"] for r in config["repos"] if "ruff-pre-commit" in r["repo"])
    assert rev == f"v{locked}"
