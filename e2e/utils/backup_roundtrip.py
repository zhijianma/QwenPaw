# -*- coding: utf-8 -*-
"""Strict backup roundtrip shared by normal and diagnostic browser runs."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import zipfile
from pathlib import Path
from time import monotonic, time_ns
from uuid import uuid4
from urllib.parse import urlsplit

from config.settings import config


def _json(response):
    assert response.ok, f"{response.status}: {response.text()}"
    return response.json()


def _wait(page, predicate, description, timeout=60):
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        if predicate():
            return
        page.wait_for_timeout(50)
    raise AssertionError(f"Timed out waiting for {description}")


def _paths():
    isolated = os.getenv("QWENPAW_BACKUP_E2E_ROOT")
    if isolated:
        root = Path(isolated).resolve()
        assert (root / ".backup-restore-e2e").is_file()
        working = Path(os.environ["QWENPAW_WORKING_DIR"]).resolve()
        assert working.is_relative_to(root)
    else:
        working = config.working_dir
    raw = json.loads((working / "config.json").read_text("utf-8"))
    workspace = Path(
        raw["agents"]["profiles"]["default"]["workspace_dir"],
    ).resolve()
    assert workspace.is_relative_to(working)
    return working, workspace


def run_backup_roundtrip(backups):
    """Fail on HTTP errors, incorrect restored data, or unusable runtime."""
    page = backups.page
    working, workspace = _paths()
    artifacts = Path(os.getenv(
        "QWENPAW_BACKUP_E2E_ARTIFACTS",
        str(config.paths.reports_dir / "backup-roundtrip"),
    ))
    artifacts.mkdir(parents=True, exist_ok=True)
    scenario = os.getenv("QWENPAW_BACKUP_E2E_SCENARIO", "natural")
    probe = Path(os.environ["QWENPAW_BACKUP_E2E_PROBE"]) if (
        scenario != "natural"
    ) else None
    imported = os.getenv("QWENPAW_BACKUP_E2E_IMPORT")
    exported = os.getenv("QWENPAW_BACKUP_E2E_EXPORT")
    name = f"e2e-roundtrip-{uuid4().hex[:12]}"
    if imported:
        with zipfile.ZipFile(imported) as archive:
            name = json.loads(archive.read("meta.json"))["name"]
    marker = workspace / (name + ".txt")
    original = "backup payload: 恢复验证\n"
    timezone_url = f"{config.api_url}/config/user-timezone"
    initial_timezone = _json(page.request.get(timezone_url))["timezone"]
    evidence = {"scenario": scenario, "backup_name": name}
    evidence["phases"] = []

    def mark(phase):
        evidence["phases"].append({"phase": phase, "time_ns": time_ns()})

    mark("setup:enter")
    if imported:
        evidence["input_archive_sha256"] = hashlib.sha256(
            Path(imported).read_bytes(),
        ).hexdigest()
    backup_ids = []
    browser_events = []
    cdp = None
    if os.getenv("QWENPAW_BACKUP_E2E_ARTIFACTS"):
        page.add_init_script("""(() => {
            const original = window.fetch.bind(window);
            window.fetch = (input, init) => {
                const url = new URL(
                    input instanceof Request ? input.url : input,
                    location.href
                );
                if (url.origin !== location.origin ||
                    !(url.pathname === '/api/chats' ||
                      url.pathname.startsWith('/api/backups'))) {
                    return original(input, init);
                }
                const headers = new Headers(init?.headers ??
                    (input instanceof Request ? input.headers : undefined));
                headers.set('X-Restore-Trace', crypto.randomUUID());
                return original(input, {...init, headers});
            };
        })();""")
        cdp = page.context.new_cdp_session(page)
        cdp.send("Network.enable")

        def record_request(event):
            request = event["request"]
            path = urlsplit(request["url"]).path
            if path == "/api/chats" or path.startswith("/api/backups"):
                headers = {
                    key.lower(): value
                    for key, value in request["headers"].items()
                }
                browser_events.append({
                    "event": "request",
                    "request_id": event["requestId"],
                    "wall_time": event["wallTime"],
                    "timestamp": event["timestamp"],
                    "url": request["url"],
                    "method": request["method"],
                    "agent_id": headers.get("x-agent-id"),
                    "setup": headers.get("x-restore-setup"),
                    "client_id": headers.get("x-restore-trace"),
                    "initiator": event.get("initiator"),
                })

        cdp.on("Network.requestWillBeSent", record_request)

        def record_response(event):
            response = event["response"]
            path = urlsplit(response["url"]).path
            if path == "/api/chats" or path.startswith("/api/backups"):
                browser_events.append({
                    "event": "response",
                    "request_id": event["requestId"],
                    "timestamp": event["timestamp"],
                    "status": response["status"],
                    "url": response["url"],
                })

        cdp.on("Network.responseReceived", record_response)
    page.context.tracing.start(
        screenshots=True, snapshots=True, sources=True,
    )
    try:
        marker.write_text(original, encoding="utf-8")
        _json(page.request.put(timezone_url, data={"timezone": "UTC"}))
        mark("navigation:enter")
        page.goto(f"{config.base_url}/backups", wait_until="domcontentloaded")
        mark("navigation:exit")
        # Load a real workspace without making a model/provider request.
        profiles = json.loads(
            (working / "config.json").read_text("utf-8"),
        )["agents"]["profiles"]
        evidence["preloaded_agents"] = list(profiles)
        mark("warmup:enter")
        for agent_id in profiles:
            status = page.evaluate("""async (agentId) => {
                const r = await fetch('/api/chats', {
                    headers: {
                        'X-Agent-Id': agentId, 'X-Restore-Setup': '1'
                    }
                });
                return {status: r.status, body: await r.text()};
            }""", agent_id)
            assert status["status"] == 200, status
        mark("warmup:exit")
        mark("archive:enter")
        meta = (
            backups.import_archive(imported) if imported
            else backups.create_completed_backup(name)
        )
        backup_ids.append(meta["id"])
        mark("archive:exit")
        if exported:
            source = Path(os.environ["QWENPAW_BACKUP_DIR"]) / (
                meta["id"] + ".zip"
            )
            destination = Path(exported)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
            evidence["outcome"] = "passed"
            evidence["fixture_exported"] = True
            return
        detail = _json(page.request.get(
            f"{config.api_url}/backups/{meta['id']}",
        ))
        assert "default" in detail["workspace_stats"], detail
        marker.write_text("changed after backup\n", encoding="utf-8")
        _json(page.request.put(
            timezone_url, data={"timezone": "Asia/Tokyo"},
        ))
        assert marker.read_text("utf-8") != original
        assert _json(page.request.get(timezone_url))["timezone"] != "UTC"
        mark("prepare_restore:enter")
        confirm = backups.prepare_restore(name)
        mark("prepare_restore:exit")
        poll_delay = os.getenv("QWENPAW_BACKUP_E2E_POLL_DELAY")
        if poll_delay is not None:
            assert scenario == "natural" and cdp is not None
            waiting_since = time_ns() / 1e9

            def next_poll():
                return next((
                    event for event in browser_events
                    if event["event"] == "request"
                    and event["method"] == "GET"
                    and not event.get("setup")
                    and urlsplit(event["url"]).path == "/api/chats"
                    and event["wall_time"] >= waiting_since
                ), None)

            _wait(page, next_poll, "natural chat-list poll", timeout=45)
            poll = next_poll()
            evidence["poll_anchor"] = poll["client_id"]
            evidence["poll_delay"] = float(poll_delay)
            target = poll["wall_time"] + float(poll_delay)
            _wait(
                page, lambda: time_ns() / 1e9 >= target,
                "restore click phase", timeout=15,
            )
        if probe is not None:
            # Prevent the normal poller from contaminating the control.
            # The explicit reload uses a header to pass this routing gate.
            def gate(route):
                if (
                    route.request.method == "GET"
                    and "x-restore-probe" not in route.request.headers
                ):
                    route.abort()
                else:
                    route.continue_()

            page.route(re.compile(r"/api/chats(?:\?.*)?$"), gate)
            for filename in ("ready", "release", "armed"):
                (probe / filename).unlink(missing_ok=True)
            (probe / "armed").touch()
        restore_path = f"/api/backups/{meta['id']}/restore"
        with page.expect_response(
            lambda response: (
                response.url.endswith(restore_path)
                and response.request.method == "POST"
            ),
            timeout=120000,
        ) as restored:
            mark("restore_click:enter")
            confirm.click()
            mark("restore_click:exit")
            if probe is not None:
                _wait(page, (probe / "ready").exists, "post-probe barrier")
                if scenario == "reload":
                    evidence["reload"] = page.evaluate("""async () => {
                        const r = await fetch('/api/chats', {
                            headers: {
                                'X-Agent-Id': 'default',
                                'X-Restore-Probe': '1'
                            },
                            signal: AbortSignal.timeout(45000)
                        });
                        return {status: r.status, body: await r.text()};
                    }""")
                    assert evidence["reload"]["status"] == 200, evidence
                (probe / "release").touch()
        response = restored.value
        mark("restore_response")
        if poll_delay is not None:
            submitted = next(
                event for event in browser_events
                if event["event"] == "request"
                and event["method"] == "POST"
                and urlsplit(event["url"]).path == restore_path
            )
            actual_delay = submitted["wall_time"] - poll["wall_time"]
            evidence["actual_poll_delay"] = actual_delay
            evidence["phase_qualified"] = abs(
                actual_delay - float(poll_delay),
            ) <= 0.5
        evidence["restore_status"] = response.status
        evidence["restore_body"] = response.text()
        assert response.ok, evidence
        assert response.json()["ok"] is True, evidence
        if probe is not None:
            page.unroute(re.compile(r"/api/chats(?:\?.*)?$"), gate)
        _wait(
            page,
            lambda: marker.is_file() and marker.read_text("utf-8") == original,
            "restored marker",
        )
        disk = json.loads((working / "config.json").read_text("utf-8"))
        assert disk["user_timezone"] == "UTC", disk.get("user_timezone")
        assert _json(page.request.get(timezone_url))["timezone"] == "UTC"
        evidence["restored_sha256"] = hashlib.sha256(
            marker.read_bytes(),
        ).hexdigest()
        assert _json(page.request.get(
            f"{config.api_url}/chats", headers={"X-Agent-Id": "default"},
        )) is not None
        marker.write_text("writable after restore\n", encoding="utf-8")
        assert marker.read_text("utf-8") == "writable after restore\n"
        # A second real backup verifies that the reopened runtime is usable.
        page.reload(wait_until="domcontentloaded")
        second = backups.create_completed_backup(name + "-after")
        backup_ids.append(second["id"])
        evidence["second_backup_id"] = second["id"]
        evidence["outcome"] = "passed"
    except BaseException as exc:
        evidence["outcome"] = "failed"
        evidence["error"] = repr(exc)
        try:
            page.screenshot(
                path=str(artifacts / "failure.png"), full_page=True,
            )
        except Exception as screenshot_error:
            evidence["screenshot_error"] = repr(screenshot_error)
        raise
    finally:
        if cdp is not None:
            (artifacts / "browser-requests.json").write_text(
                json.dumps(browser_events, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            cdp.detach()
        if probe is not None:
            (probe / "release").touch()
        (artifacts / "roundtrip.json").write_text(
            json.dumps(evidence, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        page.context.tracing.stop(path=str(artifacts / "trace.zip"))
        # Keep failed data intact for diagnosis; the runner owns its lifetime.
        if evidence.get("outcome") == "passed":
            marker.unlink(missing_ok=True)
            _json(page.request.put(
                timezone_url, data={"timezone": initial_timezone},
            ))
            _json(page.request.post(
                f"{config.api_url}/backups/delete",
                data={"ids": backup_ids},
            ))
