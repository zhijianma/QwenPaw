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
