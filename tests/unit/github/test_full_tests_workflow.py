# -*- coding: utf-8 -*-
"""Check the Full Tests matrix and diagnostic entrypoint contracts."""

from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[3]


def test_reference_diagnostics_are_opt_in_and_keep_functional_matrix():
    workflow = yaml.load(
        (ROOT / ".github/workflows/full-tests-nightly.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    dispatch = workflow["on"]["workflow_dispatch"]["inputs"]
    assert dispatch["diagnostic"]["default"] == "none"
    for tier in ("unit-tests", "integrated-tests"):
        job = workflow["jobs"][tier]
        matrix = job["strategy"]["matrix"]
        assert matrix["python-version"] == ["3.11", "3.13"]
        assert matrix["os"] == ["ubuntu-latest"]
        assert matrix["include"] == [
            {"os": "macos-latest", "python-version": "3.11"},
            {"os": "windows-latest", "python-version": "3.11"},
        ]
        commands = "\n".join(s.get("run", "") for s in job["steps"])
        assert "--diagnostic" in commands
        assert "--core ctrace" in commands
        assert any(
            "test-performance" in s.get("with", {}).get("name", "")
            for s in job["steps"]
        )
    for name, job in workflow["jobs"].items():
        if name not in ("unit-tests", "integrated-tests"):
            assert "inputs.diagnostic" in job["if"]


def test_e2e_timer_spans_backend_preparation_and_flush():
    workflow = yaml.load(
        (ROOT / ".github/workflows/_e2e-job.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    inputs = workflow["on"]["workflow_call"]["inputs"]
    assert inputs["python_version"]["default"] == "3.13"
    assert inputs["coverage_core"]["default"] == "ctrace"
    job = workflow["jobs"]["e2e"]
    assert job["env"]["COVERAGE_CORE"] == "${{ inputs.coverage_core }}"
    steps = job["steps"]
    names = [step.get("name", "") for step in steps]
    assert names.index("Start test execution timer") < names.index(
        "Prepare coverage config",
    )
    assert names.index("Stop backend and collect coverage") < names.index(
        "Enforce test execution budget",
    )
    finish = steps[names.index("Enforce test execution budget")]
    assert finish["if"] == "always()"
    assert "steps.e2e_tests.outcome" in finish["env"]["TEST_OUTCOME"]
    assert "steps.e2e_coverage.outcome" in finish["env"]["TEST_OUTCOME"]
    assert "--phase finish" in finish["run"]
    collect = steps[names.index("Stop backend and collect coverage")]["run"]
    assert "validate_coverage_sources" in collect
    assert "coverage html" not in collect
    assert "coverage xml" not in collect
    assert "coverage report" not in collect
    stage = names.index("Stage E2E coverage identity")
    assert names.index("Enforce test execution budget") < stage
    upload = steps[names.index("Upload E2E coverage data")]
    assert stage < names.index("Upload E2E coverage data")
    assert upload["with"]["path"].splitlines() == [
        "artifacts/coverage/e2e/.coverage",
        "artifacts/coverage/e2e/summary.json",
    ]


def test_frontend_budget_includes_coverage_processing():
    workflow = yaml.load(
        (ROOT / ".github/workflows/full-tests-nightly.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    steps = workflow["jobs"]["frontend-tests"]["steps"]
    names = [step.get("name", "") for step in steps]
    assert names.index("Start frontend execution timer") < names.index(
        "Run vitest with coverage (ratchet enforced)",
    )
    assert names.index("Enforce frontend execution budget") > names.index(
        "Stage frontend coverage xml for report",
    )
    finish = steps[names.index("Enforce frontend execution budget")]
    assert finish["if"] == "always()"
    assert "steps.vitest.outcome" in finish["env"]["TEST_OUTCOME"]
    assert "steps.frontend_coverage.outcome" in finish["env"]["TEST_OUTCOME"]


def test_schedule_dispatch_and_release_share_policy():
    path = ROOT / ".github/workflows/full-tests-nightly.yml"
    workflow = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
    assert "coverage_platforms" not in path.read_text()
    assert (
        "coverage_platforms"
        not in (ROOT / ".github/workflows/release.yml").read_text()
    )
    for tier in ("unit-tests", "contract-tests", "integrated-tests"):
        commands = "\n".join(
            step.get("run", "") for step in workflow["jobs"][tier]["steps"]
        )
        assert "--policy .github/ci/test-execution-policy.json" in commands
    for name in (
        "e2e-p0",
        "e2e-p1",
        "e2e-p2",
        "e2e-release-gate",
        "e2e-release-watch",
    ):
        job = workflow["jobs"][name]
        assert job["with"]["python_version"] == "3.13"
        assert job.get("continue-on-error", "false") == "false"
    summary = "\n".join(
        step.get("run", "")
        for step in workflow["jobs"]["test-summary"]["steps"]
    )
    assert "needs.e2e-release-gate.result" in summary
    assert "needs.e2e-release-watch.result" in summary
    assert "needs.coverage-report.result" in summary


def test_coverage_report_requires_each_form_source_before_merge():
    workflow = yaml.load(
        (ROOT / ".github/workflows/full-tests-nightly.yml").read_text(),
        Loader=yaml.BaseLoader,
    )
    report = workflow["jobs"]["coverage-report"]
    assert report.get("continue-on-error", "false") == "false"
    assert "e2e-release-gate" in report["needs"]
    assert "e2e-release-watch" in report["needs"]
    commands = "\n".join(step.get("run", "") for step in report["steps"])
    assert "expected_coverage_sources" in commands
    assert "validate_coverage_sources" in commands
    assert commands.index("validate_coverage_metadata(") < commands.index(
        "sources = validate_coverage_sources(",
    )
    assert "expected, os.environ['GITHUB_SHA']" in commands
    assert "validate_native_lines" in commands
    assert "No coverage data files found" not in commands
