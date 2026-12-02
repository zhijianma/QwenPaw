# -*- coding: utf-8 -*-
"""Behavioral checks for matrix timing and failure propagation."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

from coverage import Coverage, CoverageData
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
    sample = tmp_path / "space 中文" / "test_用例.py"
    sample.parent.mkdir()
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
        "COVERAGE_PROCESS_CONFIG",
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


def test_segments_keep_coverage_and_service_outputs_separate(runner, tmp_path):
    partitions = runner.partition_files(
        ["a.py", "b.py", "c.py"],
        ["a.py", "b.py"],
        ["a.py"],
        workers=2,
    )
    segments = runner.build_segments(
        partitions,
        "integration",
        tmp_path,
        "ctrace",
    )
    tests = [segment for segment in segments if "pytest" in segment.argv]
    assert len(tests) == 3
    traced = [s for s in tests if s.env["COVERAGE_CORE"] == "ctrace"]
    assert len(traced) == 2
    assert (
        len({s.env["QWENPAW_INTEGRATION_COVERAGE_DIR"] for s in traced}) == 2
    )
    assert len({s.env["COVERAGE_FILE"] for s in traced}) == 2
    assert len({s.name for s in segments}) == len(segments)


def test_partitioned_real_execution_matches_full_collection(runner, tmp_path):
    files = []
    for name in ("one", "two"):
        path = tmp_path / f"test_{name}.py"
        path.write_text("def test_pass():\n    assert True\n")
        files.append(str(path))
    original = tmp_path / "original"
    segment = runner.make_pytest_segment(
        files,
        "unit",
        original,
        core="none",
        workers=1,
    )
    segment.argv.extend(["--rootdir", str(tmp_path)])
    assert runner.run_segments([segment], original) == 0
    output = tmp_path / "partitioned"
    segments = runner.build_segments(
        runner.partition_files(files, [], [files[0]]),
        "unit",
        output,
        "ctrace",
    )
    for segment in segments:
        segment.argv.extend(["--rootdir", str(tmp_path)])
    assert runner.run_segments(segments, output) == 0
    runner.validate_nodes(
        json.loads((original / "nodes.json").read_text()),
        [json.loads(path.read_text()) for path in output.glob("*/nodes.json")],
    )


def test_success_without_required_test_results_fails(runner, tmp_path):
    segment = runner.Segment(
        [sys.executable, "-c", "pass"],
        {"QWENPAW_TEST_ARTIFACT_DIR": str(tmp_path)},
        "missing-results",
    )
    assert runner.run_segments([segment], tmp_path) != 0
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["test_outcome"] == "failure"


def test_budget_includes_work_between_commands(runner, tmp_path, monkeypatch):
    ticks = iter([0, 100, 600, 700, 1200, 1250])
    monkeypatch.setattr(runner.time, "perf_counter", lambda: next(ticks))
    monkeypatch.setattr(
        runner.subprocess,
        "run",
        lambda argv, **kwargs: subprocess.CompletedProcess(argv, 0),
    )
    segments = [
        runner.Segment(["test-command"], {}, name) for name in ("one", "two")
    ]
    assert runner.run_segments(segments, tmp_path) != 0
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert sum(s["wall_seconds"] for s in summary["segment_results"]) == 1000
    assert summary["wall_seconds"] == 1250


@pytest.fixture
def policy_document(tmp_path):
    path = tmp_path / "tests/unit/test_native.py"
    path.parent.mkdir(parents=True)
    path.write_text("def test_native(): pass\n")
    return {
        "schema_version": 1,
        "native_reference_validated": True,
        "representative": {"os": "ubuntu-latest", "python": "3.13"},
        "budget_seconds": 1200,
        "matrix_profiles": [
            {
                "tier": "unit",
                "os": "windows-latest",
                "python": "3.11",
                "coverage_files": ["tests/unit/test_native.py"],
                "serial_files": [],
                "required_native_lines": {"src/qwenpaw/native.py": [1]},
                "workers": 1,
                "coverage_evidence": {
                    "tests/unit/test_native.py": {
                        "reason": "Native process cleanup",
                        "evidence": "reference/run/native-process",
                    },
                },
            },
        ],
    }


@pytest.mark.parametrize("change", ["schema", "file", "evidence", "python"])
def test_policy_rejects_unverified_entries(
    runner,
    tmp_path,
    policy_document,
    change,
):
    profile = policy_document["matrix_profiles"][0]
    if change == "schema":
        policy_document["schema_version"] = 2
    elif change == "file":
        profile["serial_files"] = ["tests/unit/missing.py"]
    elif change == "evidence":
        profile["coverage_evidence"] = {}
    else:
        profile["python"] = "3.99"
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(policy_document))
    with pytest.raises(ValueError):
        runner.load_policy(path, tmp_path)


def test_policy_accepts_evidenced_native_files(
    runner,
    tmp_path,
    policy_document,
):
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(policy_document))
    assert runner.load_policy(path, tmp_path) == policy_document


def test_coverage_sources_require_every_native_artifact(runner, tmp_path):
    expected = ["coverage-data-unit-linux", "coverage-data-unit-windows"]
    path = tmp_path / expected[0] / ".coverage"
    path.parent.mkdir()
    data = CoverageData(basename=str(path))
    data.add_lines({"/home/runner/repo/src/qwenpaw/main.py": {1, 2}})
    data.write()
    with pytest.raises(ValueError, match="windows"):
        runner.validate_coverage_sources(tmp_path, expected)
    windows = tmp_path / expected[1] / ".coverage"
    windows.parent.mkdir()
    windows_data = CoverageData(basename=str(windows))
    windows_data.add_lines({r"D:\repo\src\qwenpaw\main.py": {2, 3}})
    windows_data.write()
    sources = runner.validate_coverage_sources(tmp_path, expected)
    assert sources[expected[1]] == {"src/qwenpaw/main.py": {2, 3}}
    runner.validate_native_lines(
        sources[expected[1]],
        {"src/qwenpaw/main.py": [3]},
    )
    with pytest.raises(ValueError, match="main.py"):
        runner.validate_native_lines(
            sources[expected[1]],
            {"src/qwenpaw/main.py": [4]},
        )
    with pytest.raises(ValueError, match="Duplicate"):
        runner.validate_coverage_sources(tmp_path, expected * 2)


def test_empty_coverage_never_passes(runner, tmp_path):
    folder = tmp_path / "coverage-data-empty"
    folder.mkdir()
    data = CoverageData(basename=str(folder / ".coverage"))
    data.add_lines({"/repo/src/qwenpaw/main.py": set()})
    data.write()
    with pytest.raises(ValueError, match="Empty"):
        runner.validate_coverage_sources(tmp_path, [folder.name])


@pytest.mark.parametrize("tier, suffix", [("unit", "native"), ("e2e", "p1")])
@pytest.mark.parametrize(
    "change",
    [
        None,
        "missing",
        "sha",
        "tier",
        "os",
        "python",
        "test_outcome",
        "budget_outcome",
        "enforce_budget",
        "selection",
        "integrity",
        "boolean_nodes",
    ],
)
def test_coverage_identity_requires_matching_successful_producer(
    runner,
    tmp_path,
    tier,
    suffix,
    change,
):
    os_name = "windows-latest" if tier == "unit" else "ubuntu-latest"
    source = f"coverage-data-{tier}-{os_name}-py3.11-{suffix}"
    directory = tmp_path / source
    directory.mkdir()
    summary = {
        "schema_version": 1,
        "sha": "expected-sha",
        "tier": tier,
        "os": os_name,
        "python": "3.11.9",
        "selection": suffix,
        "enforce_budget": True,
        "test_outcome": "success",
        "budget_outcome": "success",
    }
    integrity = {"nodes": 1, "sources": ["segment-0"]}
    if change == "boolean_nodes":
        integrity["nodes"] = True
    elif change == "enforce_budget":
        summary[change] = False
    elif change not in (None, "missing", "integrity"):
        summary[change] = "wrong"
    if change != "missing":
        (directory / "summary.json").write_text(json.dumps(summary))
    if change != "integrity":
        (directory / "integrity.json").write_text(json.dumps(integrity))
    should_pass = (
        change is None
        or (tier == "unit" and change == "selection")
        or (tier == "e2e" and change in ("integrity", "boolean_nodes"))
    )
    if should_pass:
        runner.validate_coverage_metadata(
            tmp_path,
            [source],
            "expected-sha",
        )
    else:
        with pytest.raises(ValueError):
            runner.validate_coverage_metadata(
                tmp_path,
                [source],
                "expected-sha",
            )


@pytest.mark.parametrize(
    "elapsed, outcome, expected",
    [
        (1199.9, "success", 0),
        (1200, "success", 0),
        (1200.1, "success", 1),
        (1, "failure", 1),
        (1, "skipped", 1),
    ],
)
def test_multi_step_timer_includes_service_and_flush(
    runner,
    tmp_path,
    monkeypatch,
    elapsed,
    outcome,
    expected,
):
    now = [100.0]
    monkeypatch.setattr(runner.time, "perf_counter", lambda: now[0])
    runner.start_timer(tmp_path, {"tier": "e2e", "selection": "p1"})
    now[0] += elapsed
    assert runner.finish_timer(tmp_path, outcome) == expected
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["wall_seconds"] == pytest.approx(elapsed)
    assert summary["selection"] == "p1"


def test_missing_timer_cannot_pass(runner, tmp_path):
    assert runner.finish_timer(tmp_path, "success") != 0
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["test_outcome"] == "failure"


def test_partition_verification_checks_worker_agreement_and_union(
    runner,
    tmp_path,
):
    baseline = tmp_path / "collection"
    baseline.mkdir()
    (baseline / "nodes.json").write_text(json.dumps(["a::one", "b::two"]))
    segment = tmp_path / "segment-0"
    segment.mkdir()
    for worker in ("gw0", "gw1"):
        (segment / f"nodes-{worker}.json").write_text(
            json.dumps(["a::one", "b::two"]),
        )
    runner.verify_partition_output(tmp_path, [])
    (segment / "nodes-gw1.json").write_text(json.dumps(["a::one"]))
    with pytest.raises(ValueError, match="worker"):
        runner.verify_partition_output(tmp_path, [])
    (segment / "nodes-gw0.json").write_text(json.dumps(["a::one"]))
    with pytest.raises(ValueError, match="Node mismatch"):
        runner.verify_partition_output(tmp_path, [])


def test_partition_verification_combines_every_required_source(
    runner,
    tmp_path,
):
    for name, nodes in (
        ("collection", ["a::one", "b::two"]),
        ("segment-0", ["a::one"]),
        ("segment-1", ["b::two"]),
    ):
        directory = tmp_path / name
        directory.mkdir()
        (directory / "nodes.json").write_text(json.dumps(nodes))
    sources = ["segment-0", "segment-1"]
    for index, source in enumerate(sources):
        data = CoverageData(basename=str(tmp_path / source / ".coverage"))
        data.add_lines({"/checkout/src/qwenpaw/example.py": {index + 1}})
        data.write()
    runner.verify_partition_output(tmp_path, sources)
    combined = CoverageData(basename=str(tmp_path / ".coverage"))
    combined.read()
    assert set(combined.lines("src/qwenpaw/example.py")) == {1, 2}
    (tmp_path / "segment-1/.coverage").unlink()
    with pytest.raises(ValueError, match="Missing coverage source"):
        runner.verify_partition_output(tmp_path, sources)


def test_policy_execution_collects_once_and_runs_all_nodes(
    runner,
    tmp_path,
    monkeypatch,
    policy_document,
):
    root = Path(__file__).resolve().parents[3]
    monkeypatch.setenv("PYTHONPATH", str(root))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(runner.platform, "python_version", lambda: "3.11.18")
    profile = policy_document["matrix_profiles"][0]
    profile["coverage_files"] = []
    profile["coverage_evidence"] = {}
    profile["workers"] = 2
    policy = tmp_path / "policy.json"
    policy.write_text(json.dumps(policy_document))
    output = tmp_path / "results"
    assert (
        runner.main(
            [
                "--tier",
                "unit",
                "--os",
                "windows-latest",
                "--policy",
                str(policy),
                "--output",
                str(output),
                "tests/unit",
            ],
        )
        == 0
    )
    integrity = json.loads((output / "integrity.json").read_text())
    assert integrity["nodes"] == 1
    summary = json.loads((output / "summary.json").read_text())
    assert summary["workers"] == 2
    assert [s["name"] for s in summary["segment_results"]] == [
        "collection",
        "segment-0",
        "verify-partitions",
    ]
    assert (
        len(
            ET.parse(
                output / "segment-0/junit.xml",
            ).findall(".//testcase"),
        )
        == 1
    )


def test_stale_evidence_cannot_make_an_empty_command_pass(runner, tmp_path):
    (tmp_path / "junit.xml").write_text("<testsuite/>")
    (tmp_path / "nodes.json").write_text('["old::test"]')
    (tmp_path / "runtime.json").write_text("{}")
    segment = runner.Segment(
        [sys.executable, "-c", "pass"],
        {"QWENPAW_TEST_ARTIFACT_DIR": str(tmp_path)},
        "empty",
    )
    assert runner.run_segments([segment], tmp_path) == 1


@pytest.mark.parametrize(
    "form, suffixes",
    [
        ("nightly", ["p0", "p1", "p2"]),
        ("release", ["releasegate", "releasewatch"]),
    ],
)
def test_expected_sources_follow_form_and_native_policy(
    runner,
    policy_document,
    form,
    suffixes,
):
    sources = runner.expected_coverage_sources(policy_document, form)
    assert sources == [
        "coverage-data-unit-windows-latest-py3.11-native",
        *[f"coverage-data-e2e-ubuntu-latest-py3.13-{s}" for s in suffixes],
    ]
    policy_document["matrix_profiles"][0]["coverage_files"] = []
    assert len(runner.expected_coverage_sources(policy_document, form)) == len(
        suffixes,
    )
    with pytest.raises(ValueError, match="form"):
        runner.expected_coverage_sources(policy_document, "typo")


def test_parallel_segments_isolate_default_runtime_state(runner, tmp_path):
    output = tmp_path / "artifacts"
    files = []
    for index in range(2):
        path = tmp_path / f"test_state_{index}.py"
        path.write_text(
            "import os\nfrom pathlib import Path\n"
            "def test_owned_state():\n"
            "    root = Path(os.environ['QWENPAW_WORKING_DIR'])\n"
            f"    assert root.is_relative_to(Path({str(output)!r}))\n"
            "    assert os.environ['PYTEST_XDIST_WORKER'] in root.parts\n"
            "    root.mkdir(parents=True, exist_ok=True)\n"
            "    with (root / 'owner.txt').open('x') as stream:\n"
            "        stream.write(os.environ['PYTEST_XDIST_WORKER'])\n",
        )
        files.append(str(path))
    segment = runner.make_pytest_segment(
        files,
        "unit",
        output,
        core="none",
        workers=2,
    )
    segment.argv.extend(["--rootdir", str(tmp_path)])
    assert runner.run_segments([segment], output) == 0
    owners = list(output.glob("runtime-state/*/working/owner.txt"))
    assert len(owners) == 2
    assert {p.read_text() for p in owners} == {"gw0", "gw1"}
    assert runner.run_segments([segment], output) == 0


def test_source_map_records_executable_lines_without_running_code(
    runner,
    tmp_path,
):
    root = tmp_path / "source"
    path = root / "src/qwenpaw/example.py"
    path.parent.mkdir(parents=True)
    path.write_text(
        'if (\n    True\n):\n    raise RuntimeError("no execute")\n',
    )
    output = tmp_path / "results"
    runner.write_source_map(root, output)
    result = json.loads((output / "source-map.json").read_text())
    assert 4 in result["executable_lines"]["src/qwenpaw/example.py"]
    assert result["python"] == runner.platform.python_version()
    assert len(result["source_hashes"]["src/qwenpaw/example.py"]) == 64


def test_candidate_policy_requires_explicit_diagnostic_mode(
    runner,
    tmp_path,
    policy_document,
):
    policy_document["native_reference_validated"] = False
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(policy_document))
    with pytest.raises(ValueError, match="not validated"):
        runner.load_policy(path, tmp_path)
    assert (
        runner.load_policy(
            path,
            tmp_path,
            allow_unverified=True,
        )
        == policy_document
    )
    policy_document["native_reference_validated"] = True
    policy_document["matrix_profiles"][0]["required_native_lines"] = {}
    path.write_text(json.dumps(policy_document))
    with pytest.raises(ValueError, match="native line"):
        runner.load_policy(path, tmp_path)


def test_slow_matrix_budget_requires_explicit_evidence(
    runner,
    tmp_path,
    policy_document,
):
    profile = policy_document["matrix_profiles"][0]
    profile["budget_seconds"] = 1800
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(policy_document))
    with pytest.raises(ValueError, match="budget evidence"):
        runner.load_policy(path, tmp_path)
    profile["budget_evidence"] = "Measured full reference: 3332 seconds"
    path.write_text(json.dumps(policy_document))
    assert runner.load_policy(path, tmp_path) == policy_document
    profile["budget_seconds"] = 1801
    path.write_text(json.dumps(policy_document))
    with pytest.raises(ValueError, match="budget"):
        runner.load_policy(path, tmp_path)


@pytest.mark.parametrize("elapsed, expected", [(1799.9, 0), (1800.1, 1)])
def test_slow_e2e_timer_enforces_thirty_minutes(
    runner,
    tmp_path,
    monkeypatch,
    elapsed,
    expected,
):
    now = [0.0]
    monkeypatch.setattr(runner.time, "perf_counter", lambda: now[0])
    runner.start_timer(tmp_path, {})
    now[0] = elapsed
    assert (
        runner.main(
            [
                "--tier",
                "e2e",
                "--os",
                "ubuntu-latest",
                "--phase",
                "finish",
                "--output",
                str(tmp_path),
                "--test-outcome",
                "success",
                "--budget-seconds",
                "1800",
            ],
        )
        == expected
    )


def test_normalized_coverage_is_reported_against_checkout_sources(
    runner,
    tmp_path,
):
    source = tmp_path / "src/qwenpaw/example.py"
    source.parent.mkdir(parents=True)
    source.write_text("answer = 41\nanswer += 1\n")
    datafile = tmp_path / ".coverage"
    runner.write_report_coverage(
        datafile,
        {"src/qwenpaw/example.py": {1}},
        tmp_path,
    )
    reporter = Coverage(data_file=str(datafile), config_file=False)
    reporter.load()
    _file, statements, _excluded, missing, _formatted = reporter.analysis2(
        str(source),
    )
    assert statements == [1, 2]
    assert missing == [2]
