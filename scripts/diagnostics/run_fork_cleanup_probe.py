# -*- coding: utf-8 -*-
"""Run one intentional failure without accepting teardown failures."""
# The scripts namespace package is executed with python -m.
# pylint: disable=relative-beyond-top-level

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from ..ci_test_matrix import (
    integration_coverage_segment,
    make_pytest_segment,
    run_segments,
)


output = Path("artifacts/test-performance/unit").resolve()
segment = make_pytest_segment(
    ["tests/integration/test_fork_project_paths.py"],
    "integration",
    output,
    core="ctrace",
    workers="auto",
)
segment.argv[3:3] = ["-p", "scripts.diagnostics.fork_cleanup_probe"]
result = run_segments(
    [segment, integration_coverage_segment(output, "coverage-copy")],
    output,
    enforce_budget=False,
    metadata={"diagnostic_cleanup_probe": True},
)
summary = json.loads((output / "summary.json").read_text())
cases = list(ET.parse(output / "junit.xml").iter("testcase"))
failures = [node for case in cases for node in case.findall("failure")]
assert result == 1
assert len(cases) == 6
assert len(failures) == 1
assert "round3 injected failure after submission" in failures[0].get(
    "message",
    "",
)
assert not any(case.findall("error") for case in cases)
assert not any(case.findall("skipped") for case in cases)
assert summary["segment_results"][1]["returncode"] == 0
assert (output / ".coverage").stat().st_size > 0
(output / "cleanup-probe-result.json").write_text(
    json.dumps({"expected_failure": 1, "teardown_errors": 0}),
    encoding="utf-8",
)
print("Expected failure preserved; native cleanup and coverage flush passed")
