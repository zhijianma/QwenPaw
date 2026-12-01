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
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4
from urllib.parse import urlsplit
from urllib.request import url2pathname

import psutil

REQUEST = ContextVar("restore_probe_request", default=None)
CHAIN = ContextVar("restore_probe_chain", default=())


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
        record = {
            "event": event,
            "time_ns": time.time_ns(),
            "monotonic_ns": time.monotonic_ns(),
            "pid": os.getpid(),
            "thread": threading.get_ident(),
            "request": REQUEST.get(),
            "chain": CHAIN.get(),
            **fields,
        }
        with self.lock:
            with (self.directory / "timeline.jsonl").open(
                "a",
                encoding="utf-8",
            ) as stream:
                stream.write(json.dumps(record, default=str) + "\n")

    @contextmanager
    def chain(self, operation):
        """Keep causal ancestry across tasks and copied IO contexts."""
        parents = CHAIN.get()
        span = {
            "id": uuid4().hex,
            "parent_id": parents[-1]["id"] if parents else None,
            "operation": operation,
        }
        token = CHAIN.set((*parents, span))
        try:
            yield
        finally:
            CHAIN.reset(token)

    def link(self, operation):
        """Decorate async observations without retaining runtime objects."""

        def decorate(original):
            @functools.wraps(original)
            async def linked(*args, **kwargs):
                with self.chain(operation):
                    return await original(*args, **kwargs)

            return linked

        return decorate

    def audit(self, event, args):
        """Observe attempts only; an audit event does not prove success."""
        if event not in ("os.rename", "sqlite3.connect"):
            return
        root = Path(os.environ["QWENPAW_BACKUP_E2E_ROOT"]).resolve()
        raw_paths = args[:2] if event == "os.rename" else args[:1]
        paths = []
        for path in raw_paths:
            if not isinstance(path, (str, bytes, os.PathLike)):
                continue
            filename = os.fsdecode(path)
            if event == "sqlite3.connect" and filename.startswith("file:"):
                filename = url2pathname(urlsplit(filename).path)
            paths.append(filename)
        if any(Path(path).resolve().is_relative_to(root) for path in paths):
            self.record(
                event + ":attempt",
                paths=paths,
                callers=[
                    {
                        "file": frame.filename,
                        "line": frame.lineno,
                        "function": frame.name,
                    }
                    for frame in traceback.extract_stack(limit=8)[:-1]
                ],
            )

    @staticmethod
    def manager_state(instance, agent_id):
        workspace = instance.agents.get(agent_id)
        lock = getattr(instance, "_operation_locks", {}).get(agent_id)
        return {
            "loaded": workspace is not None,
            "workspace_id": id(workspace) if workspace is not None else None,
            "operation_locked": lock.locked() if lock else False,
            "closing": getattr(instance, "_closing", None),
        }

    def observe_service(self, cls, name):
        original = getattr(cls, name)

        @self.link("service." + name)
        @functools.wraps(original)
        async def observed(instance, descriptor, *args, **kwargs):
            workspace = instance.workspace
            fields = {
                "agent_id": workspace.agent_id,
                "workspace_id": id(workspace),
                "service": descriptor.name,
                "require_clean_stop": descriptor.require_clean_stop,
                "reusable": descriptor.reusable,
                "borrowed": descriptor.name in instance.reused_services,
                "options": kwargs,
                "source": original.__module__ + "." + original.__qualname__,
            }
            service = instance.services.get(descriptor.name)
            self.record(
                name + ":enter",
                service_id=id(service) if service is not None else None,
                **fields,
            )
            try:
                value = await original(instance, descriptor, *args, **kwargs)
            except BaseException:
                self.record(
                    name + ":error",
                    traceback=traceback.format_exc(),
                    **fields,
                )
                raise
            service = instance.services.get(descriptor.name)
            self.record(
                name + ":exit",
                service_id=id(service) if service is not None else None,
                **fields,
            )
            return value

        setattr(cls, name, observed)

    def observe_requests(self, cls):
        original = cls.__call__

        async def attributed(app, scope, receive, send):
            if scope["type"] != "http":
                return await original(app, scope, receive, send)
            headers = dict(scope.get("headers", []))
            request = {
                "id": uuid4().hex,
                "path": scope["path"],
                "method": scope["method"],
                "agent_id": headers.get(b"x-agent-id", b"").decode(),
                "client_id": headers.get(b"x-restore-trace", b"").decode(),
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

        async def observed(app, scope, receive, send):
            with self.chain("http_request"):
                return await attributed(app, scope, receive, send)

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

        @self.chain("restore." + name)
        @functools.wraps(original)
        def observed(*args, **kwargs):
            self.record(
                name + ":enter",
                source=original.__module__ + "." + original.__qualname__,
            )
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

        @self.link("manager." + name)
        @functools.wraps(original)
        async def observed(instance, agent_id, *args, **kwargs):
            self.record(
                name + ":enter",
                agent_id=agent_id,
                request=REQUEST.get(),
                state=self.manager_state(instance, agent_id),
                source=original.__module__ + "." + original.__qualname__,
            )
            try:
                value = await original(instance, agent_id, *args, **kwargs)
                self.record(
                    name + ":exit",
                    agent_id=agent_id,
                    loaded=agent_id in instance.agents,
                    request=REQUEST.get(),
                    state=self.manager_state(instance, agent_id),
                )
                return value
            except BaseException:
                self.record(
                    name + ":error",
                    agent_id=agent_id,
                    traceback=traceback.format_exc(),
                    state=self.manager_state(instance, agent_id),
                )
                raise

        setattr(cls, name, observed)


def main():
    """Instrument the isolated process and run the application CLI."""
    directory = Path(os.environ["QWENPAW_BACKUP_E2E_PROBE"])
    probe = RestoreProbe(directory)
    sys.addaudithook(probe.audit)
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
    for name in ("get_agent", "_get_agent", "stop_agent", "_reload_agent"):
        probe.observe_async(manager.MultiAgentManager, name)
    services = importlib.import_module(
        "qwenpaw.app.workspace.service_manager",
    )
    for name in ("_start_service", "_stop_service"):
        probe.observe_service(services.ServiceManager, name)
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
