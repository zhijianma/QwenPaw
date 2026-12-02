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
