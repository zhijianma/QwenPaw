# -*- coding: utf-8 -*-
"""Test-only observation and scheduling around the real restore code."""

from __future__ import annotations

import functools
import importlib
import json
import os
import runpy
import subprocess
import sys
import threading
import time
import traceback
from contextvars import ContextVar
from pathlib import Path
from uuid import uuid4

import psutil

REQUEST = ContextVar("restore_probe_request", default=None)


def collect_handles(pid):
    root = os.environ["QWENPAW_BACKUP_E2E_ROOT"]
    owner = psutil.Process(pid)
    result = []
    for process in [owner, *owner.children(recursive=True)]:
        try:
            result.append(
                {
                    "pid": process.pid,
                    "name": process.name(),
                    "files": [
                        entry.path
                        for entry in process.open_files()
                        if os.path.normcase(entry.path).startswith(
                            os.path.normcase(root),
                        )
                    ],
                },
            )
        except (psutil.Error, OSError) as exc:
            result.append({"pid": process.pid, "error": str(exc)})
    return result


class RestoreProbe:
    """Record lifecycle evidence without changing filesystem operations."""

    def __init__(self, directory: Path):
        self.directory = directory
        self.lock = threading.Lock()

    def record(self, event, **fields):
        record = {"event": event, "time_ns": time.time_ns(), **fields}
        with self.lock:
            with (self.directory / "timeline.jsonl").open(
                "a",
                encoding="utf-8",
            ) as stream:
                stream.write(json.dumps(record, default=str) + "\n")

    def observe_requests(self, cls):
        original = cls.__call__

        async def observed(app, scope, receive, send):
            if scope["type"] != "http":
                return await original(app, scope, receive, send)
            headers = dict(scope.get("headers", []))
            request = {
                "id": uuid4().hex,
                "path": scope["path"],
                "method": scope["method"],
                "agent_id": headers.get(b"x-agent-id", b"").decode(),
            }
            token = REQUEST.set(request)
            self.record("request:enter", request=request)

            async def observed_send(message):
                if message["type"] == "http.response.start":
                    self.record(
                        "request:response",
                        request=request,
                        status=message["status"],
                    )
                await send(message)

            try:
                return await original(app, scope, receive, observed_send)
            finally:
                self.record("request:exit", request=request)
                REQUEST.reset(token)

        cls.__call__ = observed

    def handles(self):
        """Bound Windows enumeration without blocking the event loop."""
        try:
            sampled = subprocess.run(
                [sys.executable, __file__, "--handles", str(os.getpid())],
                capture_output=True,
                text=True,
                timeout=3,
                check=True,
            )
            return json.loads(sampled.stdout)
        except (subprocess.SubprocessError, ValueError, OSError) as exc:
            return [{"error": type(exc).__name__, "complete": False}]

    def after_probe(self):
        """Pause only when the browser test explicitly arms the barrier."""
        armed = self.directory / "armed"
        if not armed.exists():
            return
        armed.unlink()
        self.record("barrier_ready", handles=self.handles())
        (self.directory / "ready").touch()
        release = self.directory / "release"
        deadline = time.monotonic() + 90
        while not release.exists():
            if time.monotonic() >= deadline:
                raise TimeoutError("Browser did not release restore barrier")
            threading.Event().wait(0.05)
        self.record("barrier_released", handles=self.handles())

    def observe_sync(self, module, name, *, barrier=False):
        original = getattr(module, name)

        @functools.wraps(original)
        def observed(*args, **kwargs):
            self.record(name + ":enter")
            try:
                value = original(*args, **kwargs)
                self.record(name + ":exit")
                if barrier:
                    self.after_probe()
                return value
            except BaseException:
                self.record(
                    name + ":error",
                    traceback=traceback.format_exc(),
                    handles=self.handles(),
                )
                raise

        setattr(module, name, observed)

    def observe_async(self, cls, name):
        original = getattr(cls, name)

        @functools.wraps(original)
        async def observed(instance, agent_id, *args, **kwargs):
            self.record(
                name + ":enter",
                agent_id=agent_id,
                request=REQUEST.get(),
            )
            try:
                value = await original(instance, agent_id, *args, **kwargs)
                self.record(
                    name + ":exit",
                    agent_id=agent_id,
                    loaded=agent_id in instance.agents,
                    request=REQUEST.get(),
                )
                return value
            except BaseException:
                self.record(
                    name + ":error",
                    agent_id=agent_id,
                    traceback=traceback.format_exc(),
                )
                raise

        setattr(cls, name, observed)


def main():
    """Instrument the isolated process and run the application CLI."""
    directory = Path(os.environ["QWENPAW_BACKUP_E2E_PROBE"])
    probe = RestoreProbe(directory)
    fastapi = importlib.import_module("fastapi")
    probe.observe_requests(fastapi.FastAPI)
    restore = importlib.import_module("qwenpaw.backup._ops.restore")
    manager = importlib.import_module("qwenpaw.app.multi_agent_manager")
    for name in (
        "_stage_all",
        "_stage_global_config",
        "_commit_and_finalize",
        "_apply_workspace_paths_and_save",
    ):
        probe.observe_sync(restore, name)
    probe.observe_sync(
        restore,
        "_assert_restore_targets_available",
        barrier=True,
    )
    for name in ("_get_agent", "stop_agent"):
        probe.observe_async(manager.MultiAgentManager, name)
    probe.record("server_start", source=restore.__file__)
    sys.argv = [
        "qwenpaw",
        "app",
        "--host",
        "127.0.0.1",
        "--port",
        sys.argv[1],
        "--log-level",
        "debug",
    ]
    runpy.run_module("qwenpaw", run_name="__main__")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--handles":
        print(json.dumps(collect_handles(int(sys.argv[2]))))
    else:
        main()
