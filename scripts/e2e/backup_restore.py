# -*- coding: utf-8 -*-
"""Run a fixed browser harness against an independently checked-out source."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import psutil

HARNESS = Path(__file__).resolve().parents[2]
TEST = "tests/test_backups.py::TestCreateFullBackup::test_create_full_backup"


def stop_tree(process):
    """Terminate only the test process tree and wait for Windows handles."""
    try:
        owner = psutil.Process(process.pid)
        children = owner.children(recursive=True)
        for child in reversed(children):
            try:
                child.terminate()
            except psutil.NoSuchProcess:
                pass
        owner.terminate()
        _, alive = psutil.wait_procs([owner, *children], timeout=10)
        for child in alive:
            try:
                child.kill()
            except psutil.NoSuchProcess:
                pass
        psutil.wait_procs(alive, timeout=10)
    except psutil.NoSuchProcess:
        pass
    process.wait(timeout=15)


def ready(url, processes, timeout=180):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if any(process.poll() is not None for process in processes):
            raise RuntimeError("Test server exited before readiness")
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(0.2)
    raise TimeoutError(f"Server did not become ready: {url}")


def seed(root, agent_count=1):
    working = root / "working"
    profiles = {}
    for index in range(agent_count):
        agent_id = "default" if index == 0 else f"agent-{index}"
        directory = "恢复 agent" if index == 0 else agent_id
        workspace = working / "workspaces" / directory
        workspace.mkdir(parents=True)
        profiles[agent_id] = {
            "id": agent_id,
            "workspace_dir": str(workspace),
        }
        (workspace / "agent.json").write_text(
            json.dumps(
                {
                    "id": agent_id,
                    "name": agent_id,
                    "workspace_dir": str(workspace),
                    "language": "en",
                },
            ),
            encoding="utf-8",
        )
    (root / ".backup-restore-e2e").touch()
    (working / "config.json").write_text(
        json.dumps(
            {
                "user_timezone": "UTC",
                "agents": {"active_agent": "default", "profiles": profiles},
            },
        ),
        encoding="utf-8",
    )
    for name in ("secrets", "backups", "probe"):
        (root / name).mkdir()
    return working


def run_once(args, number):
    output = args.output / f"{args.scenario}-{number}"
    output.mkdir(parents=True, exist_ok=False)
    root = (
        args.output.parent / "shared-sandbox"
        if args.reuse_sandbox
        else output / "sandbox"
    )
    if root.exists():
        if not (root / ".backup-restore-e2e").is_file():
            raise RuntimeError("Refusing to reset an unmarked sandbox")
        shutil.rmtree(root)
    root.mkdir()
    working = seed(root, args.agents)
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith(("QWENPAW_", "COVERAGE_"))
    }
    env.update(
        {
            "QWENPAW_WORKING_DIR": str(working),
            "QWENPAW_SECRET_DIR": str(root / "secrets"),
            "QWENPAW_BACKUP_DIR": str(root / "backups"),
            "QWENPAW_AUTH_ENABLED": "false",
            "QWENPAW_HEADLESS": "true",
            "QWENPAW_BASE_URL": f"http://127.0.0.1:{args.frontend_port}",
            "QWENPAW_BACKUP_E2E_ROOT": str(root),
            "QWENPAW_BACKUP_E2E_PROBE": str(root / "probe"),
            "QWENPAW_BACKUP_E2E_ARTIFACTS": str(output),
            "QWENPAW_BACKUP_E2E_SCENARIO": args.scenario,
            "PYTHONPATH": str(args.source / "src"),
            "PYTHONUNBUFFERED": "1",
            "PYTHONUTF8": "1",
            "VITE_API_BASE_URL": "",
            "PYTEST_ADDOPTS": "",
        },
    )
    processes = []
    if args.import_backup:
        env["QWENPAW_BACKUP_E2E_IMPORT"] = str(args.import_backup.resolve())
    if args.export_backup:
        env["QWENPAW_BACKUP_E2E_EXPORT"] = str(args.export_backup.resolve())
    if args.poll_delay is not None:
        env["QWENPAW_BACKUP_E2E_POLL_DELAY"] = str(args.poll_delay)
    streams = []
    result = {"scenario": args.scenario, "iteration": number}
    try:
        for filename, command, cwd in (
            (
                "backend.log",
                [
                    sys.executable,
                    str(HARNESS / "scripts/e2e/backup_restore_server.py"),
                    str(args.backend_port),
                ],
                args.source,
            ),
            (
                "frontend.log",
                [
                    shutil.which("node") or "node",
                    str(HARNESS / "scripts/e2e/backup_restore_vite.mjs"),
                    str(args.source / "console"),
                    str(args.backend_port),
                    str(args.frontend_port),
                ],
                args.source / "console",
            ),
        ):
            stream = (output / filename).open("w", encoding="utf-8")
            streams.append(stream)
            processes.append(
                subprocess.Popen(
                    command,
                    cwd=cwd,
                    env=env,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                ),
            )
        ready(
            f"http://127.0.0.1:{args.backend_port}/api/version",
            processes,
        )
        ready(env["QWENPAW_BASE_URL"], processes)
        result["phase"] = "browser"
        with (output / "pytest.log").open("w", encoding="utf-8") as stream:
            child = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    TEST,
                    "-q",
                    "-p",
                    "no:cacheprovider",
                    "-p",
                    "no:rerunfailures",
                    "--junitxml",
                    str(output / "junit.xml"),
                    "--override-ini",
                    "addopts=",
                ],
                cwd=HARNESS / "e2e",
                env=env,
                stdout=stream,
                stderr=subprocess.STDOUT,
            )
            processes.append(child)
            try:
                result["exit_code"] = child.wait(timeout=480)
            except subprocess.TimeoutExpired:
                result["error"] = "Browser test exceeded 480 seconds"
                result["exit_code"] = 124
                stop_tree(child)
    except Exception as exc:
        result.setdefault("phase", "startup")
        result["error"] = repr(exc)
        result["exit_code"] = 2
    finally:
        for process in reversed(processes):
            try:
                stop_tree(process)
            except (psutil.Error, OSError, subprocess.TimeoutExpired) as exc:
                result.setdefault("cleanup_errors", []).append(str(exc))
                result["exit_code"] = result.get("exit_code") or 2
        for stream in streams:
            stream.close()
        if (root / "probe/timeline.jsonl").exists():
            shutil.copy2(
                root / "probe/timeline.jsonl",
                output / "timeline.jsonl",
            )
        (output / "result.json").write_text(
            json.dumps(result, indent=2),
            encoding="utf-8",
        )
    print(json.dumps(result), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--scenario",
        choices=("natural", "control", "reload"),
        default="natural",
    )
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--agents", type=int, default=1)
    parser.add_argument("--reuse-sandbox", action="store_true")
    parser.add_argument("--poll-delay", type=float)
    archives = parser.add_mutually_exclusive_group()
    archives.add_argument("--import-backup", type=Path)
    archives.add_argument("--export-backup", type=Path)
    parser.add_argument("--frontend-port", type=int, default=5178)
    parser.add_argument("--backend-port", type=int, default=18088)
    args = parser.parse_args()
    if not 1 <= args.repeat <= 20:
        parser.error("--repeat must be between 1 and 20")
    if not 1 <= args.agents <= 10:
        parser.error("--agents must be between 1 and 10")
    if args.export_backup and args.repeat != 1:
        parser.error("--export-backup requires --repeat 1")
    if args.poll_delay is not None and (
        args.scenario != "natural" or not 0 <= args.poll_delay <= 8
    ):
        parser.error("--poll-delay requires natural and a value from 0 to 8")
    args.source = args.source.resolve()
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=True)
    for port in (args.frontend_port, args.backend_port):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", port))
    metadata = {
        "source_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=args.source,
            text=True,
        ).strip(),
        "harness_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=HARNESS,
            text=True,
        ).strip(),
        "platform": platform.platform(),
        "seed_agents": args.agents,
        "reuse_sandbox": args.reuse_sandbox,
        "poll_delay": args.poll_delay,
        "python": sys.version,
        "node": subprocess.check_output(["node", "--version"], text=True),
    }
    (args.output / "environment.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )
    with (args.output / "pip-freeze.txt").open("w") as stream:
        subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            stdout=stream,
            check=True,
        )
    results = [run_once(args, number) for number in range(args.repeat)]
    (args.output / "summary.json").write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )
    return int(any(result["exit_code"] for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
