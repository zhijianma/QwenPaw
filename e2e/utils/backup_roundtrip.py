# -*- coding: utf-8 -*-
"""Strict backup roundtrip shared by normal and diagnostic browser runs."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from time import monotonic
from uuid import uuid4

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
    name = f"e2e-roundtrip-{uuid4().hex[:12]}"
    marker = workspace / (name + ".txt")
    original = "backup payload: 恢复验证\n"
    timezone_url = f"{config.api_url}/config/user-timezone"
    initial_timezone = _json(page.request.get(timezone_url))["timezone"]
    evidence = {"scenario": scenario, "backup_name": name}
    backup_ids = []
    page.context.tracing.start(
        screenshots=True, snapshots=True, sources=True,
    )
    try:
        marker.write_text(original, encoding="utf-8")
        _json(page.request.put(timezone_url, data={"timezone": "UTC"}))
        page.goto(f"{config.base_url}/backups", wait_until="domcontentloaded")
        # Load a real workspace without making a model/provider request.
        status = page.evaluate("""async () => {
            const r = await fetch('/api/chats', {
                headers: {'X-Agent-Id': 'default'}
            });
            return {status: r.status, body: await r.text()};
        }""")
        assert status["status"] == 200, status
        meta = backups.create_completed_backup(name)
        backup_ids.append(meta["id"])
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
        confirm = backups.prepare_restore(name)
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
            confirm.click()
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
