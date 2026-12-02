# -*- coding: utf-8 -*-
"""Execute CI test segments within one matrix's wall-time budget."""

import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time

from coverage import Coverage, CoverageData
import psutil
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


def load_policy(path, root, *, allow_unverified=False):
    """Accept only the current explicit, evidenced execution policy."""
    policy = json.loads(path.read_text(encoding="utf-8"))
    if policy.get("schema_version") != 1:
        raise ValueError("Unsupported execution policy schema")
    if policy.get("budget_seconds") != 1200:
        raise ValueError("The matrix budget must remain 1200 seconds")
    if policy.get("representative") != {
        "os": "ubuntu-latest",
        "python": "3.13",
    }:
        raise ValueError("Unexpected general coverage representative")
    if not allow_unverified and not policy.get("native_reference_validated"):
        raise ValueError("Native coverage reference is not validated")
    identities = set()
    for profile in policy["matrix_profiles"]:
        identity = (profile["tier"], profile["os"], profile["python"])
        if identity in identities:
            raise ValueError("Duplicate matrix profile")
        identities.add(identity)
        if identity[0] not in ("unit", "contract", "integration") or (
            identity[1:]
            not in (
                ("ubuntu-latest", "3.11"),
                ("ubuntu-latest", "3.13"),
                ("macos-latest", "3.11"),
                ("windows-latest", "3.11"),
            )
        ):
            raise ValueError(f"Unsupported matrix profile: {identity}")
        budget = profile.get("budget_seconds", policy["budget_seconds"])
        if budget not in (1200, 1800):
            raise ValueError("Unsupported matrix budget")
        if budget == 1800 and not profile.get("budget_evidence"):
            raise ValueError("Missing slow matrix budget evidence")
        if profile["workers"] not in (1, 2, 4, "auto"):
            raise ValueError("Unsupported worker setting")
        if (
            not allow_unverified
            and profile["coverage_files"]
            and not profile.get("required_native_lines")
        ):
            raise ValueError("Missing required native line evidence")
        for key in ("coverage_files", "serial_files"):
            files = profile[key]
            if len(files) != len(set(files)):
                raise ValueError("Duplicate policy file")
            for name in files:
                file = Path(name)
                if (
                    file.is_absolute()
                    or ".." in file.parts
                    or not (root / file).is_file()
                ):
                    raise ValueError(f"Missing or nonrelative file: {name}")
                if key == "coverage_files":
                    evidence = profile.get("coverage_evidence", {}).get(name)
                    if not evidence or not all(
                        evidence.get(field) for field in ("reason", "evidence")
                    ):
                        raise ValueError(f"Missing native evidence: {name}")
    return policy


def validate_coverage_metadata(directory, expected_sources, expected_sha):
    """Require successful producer identities before accepting CI artifacts."""
    for source in expected_sources:
        identity = re.fullmatch(
            r"coverage-data-(unit|contract|integration|e2e)-"
            r"(ubuntu-latest|macos-latest|windows-latest)-"
            r"py(\d+\.\d+)-(general|native|p0|p1|p2|releasegate|releasewatch)",
            source,
        )
        if identity is None:
            raise ValueError(f"Invalid coverage source identity: {source}")
        tier, os_name, version, suffix = identity.groups()
        try:
            summary = json.loads(
                (directory / source / "summary.json").read_text(
                    encoding="utf-8",
                ),
            )
            expected = {
                "schema_version": 1,
                "sha": expected_sha,
                "tier": tier,
                "os": os_name,
                "test_outcome": "success",
                "budget_outcome": "success",
            }
            if tier == "e2e":
                expected["selection"] = suffix
            if any(summary.get(k) != v for k, v in expected.items()):
                raise ValueError("Producer identity or outcome mismatch")
            if summary.get("enforce_budget") is not True or (
                re.fullmatch(
                    re.escape(version) + r"(?:\.\d+)?",
                    summary.get("python", ""),
                )
                is None
            ):
                raise ValueError("Diagnostic or wrong Python producer")
            if tier != "e2e":
                integrity = json.loads(
                    (directory / source / "integrity.json").read_text(
                        encoding="utf-8",
                    ),
                )
                sources = integrity["sources"]
                if (
                    type(integrity["nodes"]) is not int
                    or integrity["nodes"] <= 0
                    or not isinstance(sources, list)
                    or not sources
                    or any(
                        not isinstance(name, str)
                        or re.fullmatch(r"segment-\d+", name) is None
                        for name in sources
                    )
                    or len(sources) != len(set(sources))
                ):
                    raise ValueError("Invalid partition integrity")
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
        ) as exc:
            raise ValueError(
                f"Invalid coverage metadata for {source}: {exc}",
            ) from exc


def validate_coverage_sources(directory, expected_sources):
    """Read every required source separately before combining coverage."""
    if len(expected_sources) != len(set(expected_sources)):
        raise ValueError("Duplicate expected coverage source")
    if not expected_sources:
        raise ValueError("Empty expected coverage source list")
    sources = {}
    for source in expected_sources:
        path = directory / source / ".coverage"
        if not path.is_file():
            raise ValueError(f"Missing coverage source: {source}")
        data = CoverageData(basename=str(path))
        data.read()
        lines = {}
        for filename in data.measured_files():
            normalized = filename.replace("\\", "/")
            marker = "src/qwenpaw/"
            if marker not in normalized:
                raise ValueError(f"Unexpected covered source: {filename}")
            relative = marker + normalized.split(marker, 1)[1]
            lines.setdefault(relative, set()).update(
                data.lines(filename) or [],
            )
        if not any(lines.values()):
            raise ValueError(f"Empty coverage source: {source}")
        sources[source] = lines
    return sources


def write_report_coverage(path, lines, root):
    """Resolve portable artifact paths before coverage analyzes local files."""
    data = CoverageData(basename=str(path))
    data.erase()
    data.add_lines(
        {str((root / name).resolve()): value for name, value in lines.items()},
    )
    data.write()


def expected_coverage_sources(policy, form):
    """Keep scheduled, manual and release coverage ownership explicit."""
    if form not in ("nightly", "release"):
        raise ValueError(f"Unknown test form: {form}")
    sources = []
    for profile in policy["matrix_profiles"]:
        representative = policy["representative"] == {
            "os": profile["os"],
            "python": profile["python"],
        }
        if representative or profile["coverage_files"]:
            suffix = "general" if representative else "native"
            sources.append(
                f"coverage-data-{profile['tier']}-{profile['os']}-"
                f"py{profile['python']}-{suffix}",
            )
    suffixes = (
        ["p0", "p1", "p2"]
        if form == "nightly"
        else ["releasegate", "releasewatch"]
    )
    sources.extend(
        f"coverage-data-e2e-ubuntu-latest-py3.13-{suffix}"
        for suffix in suffixes
    )
    return sources


def write_source_map(root, output):
    """Record each interpreter's executable-line denominator and source hash."""
    analyzer = Coverage(data_file=None)
    lines, hashes = {}, {}
    for path in sorted((root / "src/qwenpaw").rglob("*.py")):
        name = path.relative_to(root).as_posix()
        _file, statements, excluded, _missing, _formatted = analyzer.analysis2(
            str(path),
        )
        lines[name] = sorted(set(statements) - set(excluded))
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.mkdir(parents=True, exist_ok=True)
    (output / "source-map.json").write_text(
        json.dumps(
            {
                "python": platform.python_version(),
                "executable_lines": lines,
                "source_hashes": hashes,
            },
        ),
        encoding="utf-8",
    )


def validate_native_lines(actual, required):
    """Do not let combined Linux coverage conceal a native coverage loss."""
    missing = {
        name: sorted(set(lines) - actual.get(name, set()))
        for name, lines in required.items()
    }
    missing = {name: lines for name, lines in missing.items() if lines}
    if missing:
        raise ValueError(f"Missing native coverage lines: {missing}")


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


def verify_partition_output(directory, coverage_sources):
    """Require the original nodes and complete, uniquely owned coverage."""
    expected = json.loads(
        (directory / "collection/nodes.json").read_text(encoding="utf-8"),
    )
    groups = []
    for segment in sorted(directory.glob("segment-*")):
        if not segment.is_dir():
            continue
        collections = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(segment.glob("nodes*.json"))
        ]
        if not collections or any(
            nodes != collections[0] for nodes in collections
        ):
            raise ValueError(
                f"Missing or inconsistent worker nodes: {segment}",
            )
        groups.append(collections[0])
    validate_nodes(expected, groups)
    if coverage_sources:
        sources = validate_coverage_sources(directory, coverage_sources)
        merged = {}
        for files in sources.values():
            for name, lines in files.items():
                merged.setdefault(name, set()).update(lines)
        combined = CoverageData(basename=str(directory / ".coverage"))
        combined.erase()
        combined.add_lines(merged)
        combined.write()
    (directory / "integrity.json").write_text(
        json.dumps({"nodes": len(expected), "sources": coverage_sources}),
        encoding="utf-8",
    )


def integration_coverage_segment(artifact_dir, name):
    """Export each already-flushed subprocess database before the next run."""
    return Segment(
        [
            sys.executable,
            "-c",
            "import shutil,sys; shutil.copyfile(sys.argv[1], sys.argv[2])",
            str(artifact_dir / "subprocess/integration_subproc"),
            str(artifact_dir / ".coverage"),
        ],
        {},
        name,
    )


def build_segments(partitions, tier, artifact_dir, core):
    """Assign unique logs and coverage data to each disjoint file group."""
    segments = []
    for index, partition in enumerate(partitions):
        name = f"segment-{index}"
        directory = artifact_dir.resolve() / name
        selected_core = core if partition["collect_coverage"] else "none"
        segment = make_pytest_segment(
            partition["files"],
            tier,
            directory,
            core=selected_core,
            workers=partition["workers"],
        )
        segment.name = name
        segments.append(segment)
        if tier == "integration" and selected_core != "none":
            segments.append(
                integration_coverage_segment(
                    directory,
                    f"{name}-coverage-copy",
                ),
            )
    return segments


def policy_segments(policy, tier, os_name, files, output, core):
    """Collect the unchanged suite, execute partitions, then verify evidence."""
    version = ".".join(platform.python_version().split(".")[:2])
    profiles = [
        profile
        for profile in policy["matrix_profiles"]
        if (profile["tier"], profile["os"], profile["python"])
        == (tier, os_name, version)
    ]
    if len(profiles) != 1:
        raise ValueError("Exactly one policy profile is required")
    profile = profiles[0]
    all_files = []
    for name in files:
        path = Path(name)
        if path.is_dir():
            all_files.extend(
                file.as_posix() for file in sorted(path.rglob("test_*.py"))
            )
        else:
            all_files.append(name)
    representative = policy["representative"] == {
        "os": os_name,
        "python": version,
    }
    partitions = partition_files(
        all_files,
        all_files if representative else profile["coverage_files"],
        profile["serial_files"],
        workers=profile["workers"],
    )
    collection = make_pytest_segment(
        files,
        tier,
        output / "collection",
        core="none",
        workers=1,
    )
    collection.name = "collection"
    collection.argv.append("--collect-only")
    segments = [collection, *build_segments(partitions, tier, output, core)]
    sources = [
        f"segment-{index}"
        for index, part in enumerate(partitions)
        if part["collect_coverage"]
    ]
    segments.append(
        Segment(
            [
                sys.executable,
                "-c",
                "from pathlib import Path; import json,sys; "
                "from scripts.ci_test_matrix import verify_partition_output; "
                "verify_partition_output(Path(sys.argv[1]), "
                "json.loads(sys.argv[2]))",
                str(output.resolve()),
                json.dumps(sources),
            ],
            {},
            "verify-partitions",
        ),
    )
    return segments


def make_pytest_segment(files, tier, artifact_dir, *, core, workers):
    """Build a measured pytest invocation without shell argument quoting."""
    artifact_dir = artifact_dir.resolve()
    artifact_dir.mkdir(parents=True, exist_ok=True)
    arguments = [
        *files,
        "-v",
        "--durations=0",
        "--durations-min=0",
        f"--junitxml={artifact_dir / 'junit.xml'}",
    ]
    environment = {
        "PYTHONUTF8": "1",
        "QWENPAW_TEST_ARTIFACT_DIR": str(artifact_dir),
        "COVERAGE_PROCESS_START": None,
        "COVERAGE_PROCESS_CONFIG": None,
        "COVERAGE_FILE": None,
        "COVERAGE_CORE": None,
        "QWENPAW_INTEGRATION_COVERAGE": None,
        "QWENPAW_INTEGRATION_COVERAGE_DIR": None,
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
            environment["QWENPAW_INTEGRATION_COVERAGE_DIR"] = str(
                artifact_dir / "subprocess",
            )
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


@pytest.hookimpl(tryfirst=True)
def pytest_load_initial_conftests(early_config, parser, args):
    """Assign private defaults before application constants are imported."""
    directory = os.environ.get("QWENPAW_TEST_ARTIFACT_DIR")
    if not directory:
        return
    worker = os.environ.get("PYTEST_XDIST_WORKER", "controller")
    root = Path(directory) / "runtime-state" / worker
    for variable, name in (
        ("QWENPAW_WORKING_DIR", "working"),
        ("QWENPAW_SECRET_DIR", "secret"),
        ("QWENPAW_BACKUP_DIR", "backups"),
    ):
        os.environ[variable] = str(root / name)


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
    configured = os.environ.get("QWENPAW_TEST_ARTIFACT_DIR")
    if not configured:
        return
    directory = Path(configured)
    worker = getattr(session.config, "workerinput", {}).get("workerid")
    filename = f"runtime-{worker}.json" if worker else "runtime.json"
    core = "none"
    plugin = session.config.pluginmanager.getplugin("_cov")
    if plugin is not None and plugin.cov_controller is not None:
        collector = plugin.cov_controller.cov._collector
        if collector is not None:
            core = collector.tracer_name()
    (directory / filename).write_text(
        json.dumps(
            {
                "python": sys.version,
                "platform": platform.platform(),
                "cpu_count": os.cpu_count(),
                "cpu": platform.processor(),
                "memory_bytes": psutil.virtual_memory().total,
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


def start_timer(artifact_dir, metadata):
    """Start one wall-time interval before service preparation."""
    record = {
        **metadata,
        "clock_start": time.perf_counter(),
        "started": datetime.now(timezone.utc).isoformat(),
    }
    artifact_dir.mkdir(parents=True, exist_ok=True)
    (artifact_dir / "summary.json").unlink(missing_ok=True)
    (artifact_dir / "timer.json").write_text(
        json.dumps(record),
        encoding="utf-8",
    )


def finish_timer(artifact_dir, test_outcome, budget_seconds=1200.0):
    """Finish after service teardown, preserving skipped or failed stages."""
    artifact_dir.mkdir(parents=True, exist_ok=True)
    try:
        record = json.loads(
            (artifact_dir / "timer.json").read_text(
                encoding="utf-8",
            ),
        )
        elapsed = time.perf_counter() - record.pop("clock_start")
    except (OSError, ValueError, KeyError):
        record, elapsed, test_outcome = {}, None, "failure"
    passed = test_outcome == "success"
    within_budget = elapsed is not None and 0 <= elapsed <= budget_seconds
    summary = {
        **record,
        "schema_version": 1,
        "finished": datetime.now(timezone.utc).isoformat(),
        "wall_seconds": elapsed,
        "budget_seconds": budget_seconds,
        "test_outcome": "success" if passed else "failure",
        "budget_outcome": "success" if within_budget else "failure",
        "enforce_budget": True,
    }
    (artifact_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary), flush=True)
    return 0 if passed and within_budget else 1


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
        results_dir = segment.env.get("QWENPAW_TEST_ARTIFACT_DIR")
        if results_dir:
            directory = Path(results_dir)
            state = directory / "runtime-state"
            if state.exists():
                shutil.rmtree(state)
            for pattern in ("junit.xml", "nodes*.json", "runtime*.json"):
                for path in directory.glob(pattern):
                    path.unlink()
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
                results_dir = segment.env.get("QWENPAW_TEST_ARTIFACT_DIR")
                if returncode == 0 and results_dir:
                    directory = Path(results_dir)
                    required = [
                        directory / "junit.xml",
                        directory / "runtime.json",
                    ]
                    if not all(path.is_file() for path in required) or not (
                        list(directory.glob("nodes*.json"))
                    ):
                        log.write("Required pytest evidence is missing\n")
                        returncode = 1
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
        choices=["unit", "contract", "integration", "e2e", "frontend"],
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
    parser.add_argument("--phase", choices=["start", "finish", "source-map"])
    parser.add_argument("--test-outcome", default="failure")
    parser.add_argument(
        "--budget-seconds",
        type=int,
        choices=[1200, 1800],
        default=1200,
    )
    parser.add_argument("--selection", default="")
    parser.add_argument("--policy", type=Path)
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    if args.phase == "source-map":
        write_source_map(Path.cwd(), args.output)
        return 0
    if args.phase == "start":
        start_timer(
            args.output,
            {
                "sha": os.environ.get("GITHUB_SHA", "local"),
                "tier": args.tier,
                "os": args.os,
                "python": platform.python_version(),
                "selection": args.selection,
                "requested_core": args.core,
            },
        )
        return 0
    if args.phase == "finish":
        return finish_timer(
            args.output,
            args.test_outcome,
            args.budget_seconds,
        )
    if not args.files:
        parser.error("At least one test path is required")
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
            integration_coverage_segment(
                args.output.resolve(),
                "coverage-copy",
            ),
        )
    if args.policy:
        if args.benchmark or args.core == "none":
            parser.error("Policy execution requires a coverage core")
        policy = load_policy(
            args.policy,
            Path.cwd(),
            allow_unverified=args.diagnostic,
        )
        segments = policy_segments(
            policy,
            args.tier,
            args.os,
            args.files,
            args.output,
            args.core,
        )
        selected_profile = next(
            profile
            for profile in policy["matrix_profiles"]
            if (profile["tier"], profile["os"], profile["python"])
            == (
                args.tier,
                args.os,
                ".".join(platform.python_version().split(".")[:2]),
            )
        )
        workers = selected_profile["workers"]
        args.budget_seconds = selected_profile.get(
            "budget_seconds",
            policy["budget_seconds"],
        )
    return run_segments(
        segments,
        args.output,
        budget_seconds=args.budget_seconds,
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
