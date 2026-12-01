# -*- coding: utf-8 -*-
"""Keep the browser runner's home-directory exception narrowly scoped."""

import asyncio
import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest


def _probe_module():
    path = (
        Path(__file__).resolve().parents[2]
        / "scripts/e2e/backup_restore_server.py"
    )
    spec = importlib.util.spec_from_file_location("restore_probe", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_lifecycle_observer_does_not_enumerate_handles(tmp_path, monkeypatch):
    module = _probe_module()
    probe = module.RestoreProbe(tmp_path)
    monkeypatch.setattr(
        probe,
        "handles",
        lambda: pytest.fail("Blocking scan in event loop"),
    )

    class Manager:
        agents = {"default": object()}

        async def stop_agent(self, agent_id):
            self.agents.pop(agent_id)
            return True

    probe.observe_async(Manager, "stop_agent")
    assert asyncio.run(Manager().stop_agent("default")) is True
    events = [
        json.loads(line)
        for line in (tmp_path / "timeline.jsonl").read_text().splitlines()
    ]
    assert events[-1]["event"] == "stop_agent:exit"
    assert events[-1]["loaded"] is False
    assert events[0]["state"]["workspace_id"] is not None
    assert events[-1]["state"]["workspace_id"] is None


def test_service_observer_preserves_result_and_failure(tmp_path):
    module = _probe_module()
    probe = module.RestoreProbe(tmp_path)
    descriptor = SimpleNamespace(
        name="history",
        require_clean_stop=True,
        reusable=False,
    )

    class Services:
        workspace = SimpleNamespace(agent_id="default")
        services = {"history": object()}
        reused_services = set()

        async def stop(self, descriptor, *, fail=False):
            if fail:
                raise RuntimeError("close failed")
            return False

    probe.observe_service(Services, "stop")
    services = Services()
    assert asyncio.run(services.stop(descriptor)) is False
    with pytest.raises(RuntimeError, match="close failed"):
        asyncio.run(services.stop(descriptor, fail=True))
    events = [
        json.loads(line)
        for line in (tmp_path / "timeline.jsonl").read_text().splitlines()
    ]
    assert [event["event"] for event in events] == [
        "stop:enter",
        "stop:exit",
        "stop:enter",
        "stop:error",
    ]
    assert len({event["workspace_id"] for event in events}) == 1
    assert events[-1]["options"] == {"fail": True}


def test_audit_marks_only_sandbox_resource_attempts(tmp_path, monkeypatch):
    module = _probe_module()
    probe = module.RestoreProbe(tmp_path)
    sandbox = tmp_path / "sandbox"
    monkeypatch.setenv("QWENPAW_BACKUP_E2E_ROOT", str(sandbox))
    probe.audit("open", (sandbox / "config.json",))
    probe.audit("sqlite3.connect", (str(tmp_path / "outside.db"),))
    probe.audit("sqlite3.connect", (str(sandbox / "history.db"),))
    uri_path = sandbox / "恢复 agent" / "history.db"
    probe.audit("sqlite3.connect", (uri_path.as_uri() + "?mode=rwc",))
    probe.audit("os.rename", (sandbox / "old", sandbox / "new", -1, -1))
    events = [
        json.loads(line)
        for line in (tmp_path / "timeline.jsonl").read_text().splitlines()
    ]
    assert [event["event"] for event in events] == [
        "sqlite3.connect:attempt",
        "sqlite3.connect:attempt",
        "os.rename:attempt",
    ]
    assert events[1]["paths"] == [str(uri_path)]


def test_request_attribution_is_task_local_and_reset(tmp_path):
    module = _probe_module()
    probe = module.RestoreProbe(tmp_path)
    captured = []

    class App:
        async def __call__(self, scope, receive, send):
            await asyncio.sleep(0)
            captured.append(module.REQUEST.get())
            with probe.chain("child"):
                await asyncio.to_thread(probe.record, "io")
            if scope["path"] == "/error":
                raise RuntimeError("request failure")
            await send({"type": "http.response.start", "status": 200})

    async def send(_message):
        pass

    async def run():
        results = await asyncio.gather(
            *[
                App()(
                    {
                        "type": "http",
                        "method": "GET",
                        "path": path,
                        "headers": [(b"x-agent-id", path.encode())],
                    },
                    None,
                    send,
                )
                for path in ("/api/chats", "/error")
            ],
            return_exceptions=True,
        )
        assert isinstance(results[1], RuntimeError)
        assert module.REQUEST.get() is None
        assert module.CHAIN.get() == ()

    probe.observe_requests(App)
    # Uvicorn probes app() to distinguish an instance from an app factory.
    with pytest.raises(TypeError):
        App()()
    asyncio.run(run())
    assert {item["path"] for item in captured} == {"/api/chats", "/error"}
    assert all(item["path"] == item["agent_id"] for item in captured)
    assert len({item["id"] for item in captured}) == 2
    events = [
        json.loads(line)
        for line in (tmp_path / "timeline.jsonl").read_text().splitlines()
    ]
    for event in (item for item in events if item["event"] == "io"):
        parent, child = event["chain"]
        assert parent["operation"] == "http_request"
        assert child["operation"] == "child"
        assert child["parent_id"] == parent["id"]
        origin = next(
            item
            for item in events
            if item["event"] == "request:enter"
            and item["request"]["id"] == event["request"]["id"]
        )
        assert origin["chain"] == [parent]


@pytest.mark.parametrize("marked,in_reports", [(False, True), (True, False)])
def test_home_sandbox_requires_marker_and_report_directory(
    tmp_path,
    monkeypatch,
    marked,
    in_reports,
):
    config = _config(tmp_path, monkeypatch)
    root = tmp_path / ("reports" if in_reports else "real-data") / "sandbox"
    root.mkdir(parents=True)
    if marked:
        (root / ".backup-restore-e2e").touch()
    monkeypatch.setenv("QWENPAW_BACKUP_E2E_ROOT", str(root))
    monkeypatch.setenv("QWENPAW_WORKING_DIR", str(root / "working"))
    with pytest.raises(RuntimeError, match="inside the user"):
        _ = config.working_dir


def test_explicit_marked_report_sandbox_is_allowed(tmp_path, monkeypatch):
    config = _config(tmp_path, monkeypatch)
    root = tmp_path / "reports" / "sandbox"
    root.mkdir(parents=True)
    (root / ".backup-restore-e2e").touch()
    monkeypatch.setenv("QWENPAW_BACKUP_E2E_ROOT", str(root))
    monkeypatch.setenv("QWENPAW_WORKING_DIR", str(root / "working"))
    assert config.working_dir == root / "working"
    monkeypatch.setenv("QWENPAW_WORKING_DIR", str(tmp_path / ".qwenpaw"))
    with pytest.raises(RuntimeError, match="inside the user"):
        _ = config.working_dir


def _config(tmp_path, monkeypatch):
    path = Path(__file__).resolve().parents[2] / "e2e/config/settings.py"
    spec = importlib.util.spec_from_file_location("backup_e2e_settings", path)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(
        module.config.paths,
        "reports_dir",
        tmp_path / "reports",
    )
    return module.config
