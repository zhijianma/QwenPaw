# -*- coding: utf-8 -*-
"""Execute CI test segments within one matrix's wall-time budget."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

import pytest


def benchmark_rounds(version):
    """Rotate core order to expose warm-up and runner-load effects."""
    cores = ["none", "ctrace"]
    if version >= (3, 13):
        cores.append("sysmon")
    return [
        cores[index % len(cores) :] + cores[: index % len(cores)]
        for index in range(3)
    ]


def partition_files(all_files, coverage_files, serial_files, *, workers=1):
    """Partition whole files without changing their fixture lifetime."""
    for files in (all_files, coverage_files, serial_files):
        if len(files) != len(set(files)):
            raise ValueError("Duplicate test files")
    known = set(all_files)
    if not known:
        raise ValueError("Empty test file collection")
    covered, serial = set(coverage_files), set(serial_files)
    if (covered | serial) - known:
        raise ValueError("Policy contains unknown test files")
    partitions = []
    for collect_coverage in (True, False):
        for sequential in (True, False):
            files = [
                name
                for name in all_files
                if (name in covered) == collect_coverage
                and (name in serial) == sequential
            ]
            if files:
                partitions.append(
                    {
                        "files": files,
                        "collect_coverage": collect_coverage,
                        "workers": 1 if sequential else workers,
                    },
                )
    return partitions


def validate_nodes(expected, groups):
    """Reject missing, unexpected and duplicate execution identities."""
    actual = [node for group in groups for node in group]
    if not expected or len(expected) != len(set(expected)):
        raise ValueError("Invalid original node collection")
    if len(actual) != len(set(actual)):
        raise ValueError("Duplicate nodes across execution partitions")
    missing = set(expected) - set(actual)
    extra = set(actual) - set(expected)
    if missing or extra:
        raise ValueError(f"Node mismatch: missing={missing}, extra={extra}")


def make_pytest_segment(files, tier, artifact_dir, *, core, workers):
    """Build a measured pytest invocation without shell argument quoting."""
    artifact_dir = artifact_dir.resolve()
    artifact_dir.mkdir(parents=True, exist_ok=True)
    arguments = [
        *files,
        "-v",
        "--durations=0",
        f"--junitxml={artifact_dir / 'junit.xml'}",
    ]
    environment = {
        "QWENPAW_TEST_ARTIFACT_DIR": str(artifact_dir),
        "COVERAGE_PROCESS_START": None,
        "COVERAGE_FILE": None,
        "COVERAGE_CORE": None,
        "QWENPAW_INTEGRATION_COVERAGE": None,
        "COV_CORE_SOURCE": None,
        "COV_CORE_CONFIG": None,
        "COV_CORE_DATAFILE": None,
        "COV_CORE_BRANCH": None,
        "COV_CORE_CONTEXT": None,
    }
    if workers != 1:
        arguments += ["-n", str(workers), "--dist=loadscope"]
    if core == "none" or tier == "integration":
        arguments += ["--no-cov"]
    else:
        arguments += [
            "--cov=src/qwenpaw",
            "--cov-report=",
            "--cov-fail-under=0",
        ]
    if core != "none":
        environment["COVERAGE_CORE"] = core
        environment["COVERAGE_FILE"] = str(artifact_dir / ".coverage")
        if tier == "integration":
            environment["QWENPAW_INTEGRATION_COVERAGE"] = "1"
    if tier == "integration":
        arguments += ["--timeout=300", "-m", "integration"]
    # Pytest 8.2+ reads one literal argument per line, including spaces.
    argument_file = artifact_dir / "pytest-args.txt"
    argument_file.write_text("\n".join(arguments) + "\n", encoding="utf-8")
    return Segment(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "scripts.ci_test_matrix",
            f"@{argument_file}",
        ],
        environment,
        "pytest",
    )


def _artifact_path(config):
    directory = os.environ.get("QWENPAW_TEST_ARTIFACT_DIR")
    if not directory or hasattr(config, "workerinput"):
        return None
    return Path(directory)


def pytest_collection_finish(session):
    """Persist exact parametrized node identities without another collection."""
    directory = _artifact_path(session.config)
    if directory is not None and session.items:
        (directory / "nodes.json").write_text(
            json.dumps([item.nodeid for item in session.items]),
            encoding="utf-8",
        )


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_node_collection_finished(node, ids):
    directory = _artifact_path(node.config)
    if directory is not None:
        (directory / f"nodes-{node.gateway.id}.json").write_text(
            json.dumps(ids),
            encoding="utf-8",
        )


@pytest.hookimpl(trylast=True)
def pytest_sessionstart(session):
    directory = _artifact_path(session.config)
    if directory is None:
        return
    core = "none"
    plugin = session.config.pluginmanager.getplugin("_cov")
    if plugin is not None and plugin.cov_controller is not None:
        collector = plugin.cov_controller.cov._collector
        if collector is not None:
            core = collector.tracer_name()
    (directory / "runtime.json").write_text(
        json.dumps(
            {
                "python": sys.version,
                "platform": platform.platform(),
                "cpu_count": os.cpu_count(),
                "coverage_core": core,
            },
            indent=2,
        ),
        encoding="utf-8",
    )


@dataclass
class Segment:
    """One command and its isolated environment overrides."""

    argv: list[str]
    env: dict[str, str | None]
    name: str


def run_segments(
    segments: list[Segment],
    artifact_dir: Path,
    budget_seconds: float = 1200.0,
    *,
    enforce_budget: bool = True,
    metadata: dict | None = None,
) -> int:
    """Run all segments, retaining failures and cumulative elapsed time."""
    started = datetime.now(timezone.utc).isoformat()
    start = time.perf_counter()
    artifact_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for segment in segments:
        environment = os.environ.copy()
        for key, value in segment.env.items():
            if value is None:
                environment.pop(key, None)
            else:
                environment[key] = value
        segment_start = time.perf_counter()
        print(f"Starting test segment: {segment.name}", flush=True)
        with (artifact_dir / f"{segment.name}.log").open(
            "w",
            encoding="utf-8",
        ) as log:
            try:
                completed = subprocess.run(
                    segment.argv,
                    env=environment,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=False,
                )
                returncode = completed.returncode
            except OSError as error:
                log.write(f"Cannot start test command: {error}\n")
                returncode = 1
            except KeyboardInterrupt:
                log.write("Test execution interrupted\n")
                returncode = 130
        results.append(
            {
                "name": segment.name,
                "argv": segment.argv,
                "returncode": returncode,
                "wall_seconds": time.perf_counter() - segment_start,
            },
        )
        if returncode == 130:
            break
    elapsed = time.perf_counter() - start
    passed = bool(results) and len(results) == len(segments)
    passed = passed and all(r["returncode"] == 0 for r in results)
    within_budget = elapsed <= budget_seconds
    summary = {
        **(metadata or {}),
        "schema_version": 1,
        "started": started,
        "finished": datetime.now(timezone.utc).isoformat(),
        "wall_seconds": elapsed,
        "budget_seconds": budget_seconds,
        "enforce_budget": enforce_budget,
        "segment_results": results,
        "test_outcome": "success" if passed else "failure",
        "budget_outcome": "success" if within_budget else "failure",
    }
    (artifact_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Tests: {summary['test_outcome']}; "
        f"matrix wall time: {elapsed:.3f}s / {budget_seconds:.0f}s",
        flush=True,
    )
    return 0 if passed and (within_budget or not enforce_budget) else 1


def main(argv=None):
    """Run a diagnostic or budget-enforced matrix on the current runner."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tier",
        required=True,
        choices=["unit", "contract", "integration"],
    )
    parser.add_argument("--os", required=True)
    parser.add_argument(
        "--core",
        choices=["none", "ctrace", "sysmon"],
        default="ctrace",
    )
    parser.add_argument("--workers", default="1")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--diagnostic", action="store_true")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args(argv)
    if args.benchmark:
        if not args.diagnostic or args.tier != "unit":
            parser.error("--benchmark requires diagnostic unit samples")
        results = []
        for repeat, cores in enumerate(benchmark_rounds(sys.version_info[:2])):
            for core in cores:
                results.append(
                    main(
                        [
                            "--tier",
                            args.tier,
                            "--os",
                            args.os,
                            "--core",
                            core,
                            "--workers",
                            args.workers,
                            "--diagnostic",
                            "--output",
                            str(args.output / f"repeat-{repeat}-{core}"),
                            *args.files,
                        ],
                    ),
                )
        return int(any(results))
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "pip-freeze.txt").open("w", encoding="utf-8") as out:
        subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            stdout=out,
            check=True,
        )
    workers = int(args.workers) if args.workers.isdigit() else args.workers
    segment = make_pytest_segment(
        args.files,
        args.tier,
        args.output,
        core=args.core,
        workers=workers,
    )
    segments = [segment]
    if args.tier == "integration" and args.core != "none":
        segments.append(
            Segment(
                [
                    sys.executable,
                    "-c",
                    "import shutil,sys; shutil.copyfile("
                    "'.integration_coverage/integration_subproc', sys.argv[1])",
                    str(args.output.resolve() / ".coverage"),
                ],
                {},
                "coverage-copy",
            ),
        )
    return run_segments(
        segments,
        args.output,
        enforce_budget=not args.diagnostic,
        metadata={
            "sha": os.environ.get("GITHUB_SHA", "local"),
            "tier": args.tier,
            "os": args.os,
            "python": platform.python_version(),
            "requested_core": args.core,
            "workers": workers,
            "image": {
                key: os.environ.get(key)
                for key in ("ImageOS", "ImageVersion", "RUNNER_ARCH")
            },
        },
    )


if __name__ == "__main__":
    raise SystemExit(main())
