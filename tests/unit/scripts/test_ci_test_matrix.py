# -*- coding: utf-8 -*-
"""Behavioral checks for matrix timing and failure propagation."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest


@pytest.fixture(scope="module")
def runner():
    path = Path(__file__).resolve().parents[3] / "scripts/ci_test_matrix.py"
    assert path.is_file(), "The matrix execution runner is not implemented"
    spec = importlib.util.spec_from_file_location("ci_test_matrix", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "elapsed, expected",
    [(1199.9, 0), (1200.0, 0), (1200.1, 1), (1300.0, 1)],
)
def test_budget_sums_segments_and_overhead(
    runner,
    tmp_path,
    monkeypatch,
    elapsed,
    expected,
):
    now = [0.0]

    def execute(argv, **kwargs):
        now[0] += elapsed / 2
        return subprocess.CompletedProcess(argv, 0)

    monkeypatch.setattr(runner.time, "perf_counter", lambda: now[0])
    monkeypatch.setattr(runner.subprocess, "run", execute)
    segments = [
        runner.Segment(["test-command"], {}, "first"),
        runner.Segment(["test-command"], {}, "second"),
    ]
    assert runner.run_segments(segments, tmp_path) == expected
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["wall_seconds"] == elapsed
    assert summary["test_outcome"] == "success"
    assert summary["budget_outcome"] == (
        "success" if expected == 0 else "failure"
    )


def test_failure_is_not_overwritten_by_later_success(runner, tmp_path):
    marker = tmp_path / "later.txt"
    segments = [
        runner.Segment(
            [sys.executable, "-c", "raise SystemExit(7)"],
            {},
            "bad",
        ),
        runner.Segment(
            [
                sys.executable,
                "-c",
                "from pathlib import Path; import sys; "
                "Path(sys.argv[1]).write_text('done')",
                str(marker),
            ],
            {},
            "good",
        ),
    ]
    assert runner.run_segments(segments, tmp_path / "results") != 0
    assert marker.read_text() == "done"
    summary = json.loads((tmp_path / "results/summary.json").read_text())
    assert summary["test_outcome"] == "failure"
    assert [s["returncode"] for s in summary["segment_results"]] == [7, 0]


def test_launch_failure_and_empty_run_never_pass(runner, tmp_path):
    assert runner.run_segments([], tmp_path / "empty") != 0
    assert (
        runner.run_segments(
            [
                runner.Segment(
                    [str(tmp_path / "missing-executable")],
                    {},
                    "bad",
                ),
            ],
            tmp_path / "missing",
        )
        != 0
    )
    for name in ("empty", "missing"):
        summary = json.loads((tmp_path / name / "summary.json").read_text())
        assert summary["test_outcome"] == "failure"


def test_interruption_records_failure_and_stops(runner, tmp_path, monkeypatch):
    def interrupted(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(runner.subprocess, "run", interrupted)
    segments = [
        runner.Segment(["test-command"], {}, name) for name in ("a", "b")
    ]
    assert runner.run_segments(segments, tmp_path) != 0
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["test_outcome"] == "failure"
    assert len(summary["segment_results"]) == 1
    assert summary["segment_results"][0]["returncode"] == 130


def test_segment_removes_inherited_environment(runner, tmp_path, monkeypatch):
    monkeypatch.setenv("QWENPAW_TEST_MATRIX_VALUE", "inherited")
    segment = runner.Segment(
        [
            sys.executable,
            "-c",
            "import os; assert 'QWENPAW_TEST_MATRIX_VALUE' not in os.environ",
        ],
        {"QWENPAW_TEST_MATRIX_VALUE": None},
        "isolated",
    )
    assert runner.run_segments([segment], tmp_path) == 0
    assert os.environ["QWENPAW_TEST_MATRIX_VALUE"] == "inherited"


def test_diagnostic_budget_never_masks_failure(runner, tmp_path):
    segment = runner.Segment(
        [sys.executable, "-c", "raise SystemExit(2)"],
        {},
        "failure",
    )
    assert (
        runner.run_segments(
            [segment],
            tmp_path,
            budget_seconds=0,
            enforce_budget=False,
        )
        != 0
    )


def test_pytest_segment_records_real_nodes_and_junit(runner, tmp_path):
    sample = tmp_path / "test_sample.py"
    sample.write_text(
        "import pytest\n"
        "@pytest.mark.parametrize('value', ['with space', '中文'])\n"
        "def test_value(value):\n"
        "    assert value\n",
        encoding="utf-8",
    )
    output = tmp_path / "artifacts"
    segment = runner.make_pytest_segment(
        [str(sample)],
        "unit",
        output,
        core="none",
        workers=1,
    )
    assert runner.run_segments([segment], output) == 0
    assert len(ET.parse(output / "junit.xml").findall(".//testcase")) == 2
    nodes = json.loads((output / "nodes.json").read_text())
    assert len(nodes) == 2
    assert all("test_value[" in node for node in nodes)
    assert (output / "runtime.json").is_file()


def test_cli_preserves_matrix_identity(runner, tmp_path):
    sample = tmp_path / "test_example.py"
    sample.write_text("def test_example():\n    assert True\n")
    output = tmp_path / "output"
    assert (
        runner.main(
            [
                "--tier",
                "unit",
                "--os",
                "test-platform",
                "--core",
                "none",
                "--output",
                str(output),
                "--diagnostic",
                str(sample),
            ],
        )
        == 0
    )
    summary = json.loads((output / "summary.json").read_text())
    assert summary["os"] == "test-platform"
    assert summary["tier"] == "unit"
    assert summary["enforce_budget"] is False
    assert (output / "pip-freeze.txt").is_file()


def test_partitions_are_disjoint_and_exhaustive(runner):
    files = ["a.py", "b.py", "c.py", "d.py"]
    parts = runner.partition_files(
        files,
        ["a.py", "b.py"],
        ["a.py", "c.py"],
        workers=2,
    )
    observed = [name for part in parts for name in part["files"]]
    assert sorted(observed) == files
    assert len(set(observed)) == len(observed)
    for part in parts:
        for name in part["files"]:
            assert part["collect_coverage"] == (name in ("a.py", "b.py"))
            assert part["workers"] == (1 if name in ("a.py", "c.py") else 2)


@pytest.mark.parametrize(
    "files, coverage, serial",
    [
        ([], [], []),
        (["a.py", "a.py"], [], []),
        (["a.py"], ["unknown.py"], []),
        (["a.py"], [], ["unknown.py"]),
        (["a.py"], ["a.py", "a.py"], []),
    ],
)
def test_invalid_partitions_fail(runner, files, coverage, serial):
    with pytest.raises(ValueError):
        runner.partition_files(files, coverage, serial)


def test_partitioned_nodes_must_match_original_exactly(runner):
    expected = ["a.py::test_x[space value]", "b.py::test_y[中文]"]
    runner.validate_nodes(expected, [[expected[0]], [expected[1]]])
    for groups in (
        [[expected[0]]],
        [expected, [expected[0]]],
        [expected + ["other.py::test_extra"]],
        [],
    ):
        with pytest.raises(ValueError):
            runner.validate_nodes(expected, groups)


def test_noncoverage_segment_clears_subprocess_tracing(runner, tmp_path):
    segment = runner.make_pytest_segment(
        ["a.py"],
        "unit",
        tmp_path,
        core="none",
        workers=1,
    )
    for key in (
        "COV_CORE_SOURCE",
        "COV_CORE_CONFIG",
        "COV_CORE_DATAFILE",
        "COV_CORE_BRANCH",
        "COVERAGE_PROCESS_START",
    ):
        assert key in segment.env and segment.env[key] is None


def test_benchmark_interleaves_three_repeats_per_supported_core(runner):
    for version, expected in (
        ((3, 11), {"none", "ctrace"}),
        ((3, 13), {"none", "ctrace", "sysmon"}),
    ):
        rounds = runner.benchmark_rounds(version)
        assert len(rounds) == 3
        assert all(set(cores) == expected for cores in rounds)
        assert rounds[0] != rounds[1]
