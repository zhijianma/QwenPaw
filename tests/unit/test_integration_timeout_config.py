# -*- coding: utf-8 -*-
"""Tests for integration test timeout configuration."""

import io
import json
import os
import signal
import subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from coverage import CoverageData

from tests.integration import conftest

from tests.integration.helpers import app_startup_wait_timeout
from tests.integration import helpers

_TIMEOUT_ENV = f"QWENPAW_INTEGRATION_HTTP_{'TIMEOUT'}"


def test_app_startup_wait_timeout_uses_integration_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The Windows CI timeout must also extend application readiness."""
    monkeypatch.setenv(_TIMEOUT_ENV, f"{120}")

    assert app_startup_wait_timeout() == 120.0


def test_app_startup_wait_timeout_ignores_invalid_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Invalid timeout configuration must retain the safe default."""
    monkeypatch.setenv(_TIMEOUT_ENV, f"{'invalid'}")

    assert app_startup_wait_timeout() == 60.0


def test_coverage_directory_isolated_by_execution_segment(
    tmp_path,
    monkeypatch,
):
    monkeypatch.delenv("QWENPAW_INTEGRATION_COVERAGE_DIR", raising=False)
    assert helpers.integration_coverage_directory(tmp_path) == (
        tmp_path / ".integration_coverage"
    )
    segment = tmp_path / "segment one" / "coverage"
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE_DIR", str(segment))
    assert helpers.integration_coverage_directory(tmp_path) == segment
    segment.mkdir(parents=True)
    owned = segment / "app-identity-integration_subproc.previous.json"
    unrelated = segment / "app-identity-unrelated.json"
    owned.write_text("{}")
    unrelated.write_text("{}")
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", "1")
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    monkeypatch.setattr(conftest, "_INTEGRATION_COVERAGE_DIR", None)
    conftest.pytest_sessionstart(
        SimpleNamespace(config=SimpleNamespace(rootpath=tmp_path)),
    )
    assert not owned.exists()
    assert unrelated.exists()


def _coverage_file(base, *, lines=True, suffix=True):
    data = CoverageData(basename=str(base), suffix=suffix)
    data.add_lines({str(base.parent / "app.py"): {1} if lines else set()})
    data.write()
    (base.parent / f"app-identity-{base.name}.json").write_text(
        json.dumps({"attempt": base.name, "pid": os.getpid()}),
        encoding="utf-8",
    )
    return data.data_filename()


@pytest.mark.parametrize("forced_waits", [1, 2])
def test_coverage_shutdown_rejects_forced_exit(
    tmp_path,
    monkeypatch,
    forced_waits,
):
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", "1")
    base = tmp_path / "integration_subproc.attempt"
    _coverage_file(base)
    process = Mock(pid=os.getpid())
    process.poll.return_value = None
    process.wait.side_effect = [
        *[subprocess.TimeoutExpired("app", 15)] * forced_waits,
        0,
    ]
    thread = Mock()
    with pytest.raises(AssertionError, match="forced"):
        conftest._shutdown_app(process, thread, base)
    assert [c.kwargs["timeout"] for c in process.wait.call_args_list] == (
        [15, 5] if forced_waits == 1 else [15, 5, 5]
    )
    thread.join.assert_called_once_with(timeout=2)


@pytest.mark.parametrize(
    "evidence",
    [
        "other_attempt",
        "child",
        "empty",
        "missing_identity",
        "wrong_attempt",
        "wrong_pid",
    ],
)
def test_coverage_shutdown_requires_parent_attempt_lines(
    tmp_path,
    monkeypatch,
    evidence,
):
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", "1")
    base = tmp_path / "integration_subproc.attempt"
    if evidence == "other_attempt":
        _coverage_file(tmp_path / "integration_subproc.previous")
    elif evidence == "child":
        _coverage_file(base, suffix="host.pid999999.Xchildx")
    elif evidence == "empty":
        _coverage_file(base, lines=False)
    else:
        _coverage_file(base)
        marker = base.parent / f"app-identity-{base.name}.json"
        if evidence == "missing_identity":
            marker.unlink()
        else:
            marker.write_text(
                json.dumps(
                    {
                        "attempt": (
                            "previous"
                            if evidence == "wrong_attempt"
                            else base.name
                        ),
                        "pid": (
                            999999 if evidence == "wrong_pid" else os.getpid()
                        ),
                    },
                ),
            )
    process = Mock(pid=os.getpid())
    process.poll.return_value = 0
    with pytest.raises(AssertionError, match="coverage"):
        conftest._shutdown_app(process, Mock(), base)


@pytest.mark.parametrize("pid_prefix", [None, "", "pid"])
@pytest.mark.parametrize("launcher_offset", [0, 100])
def test_coverage_shutdown_accepts_real_parent_data(
    tmp_path,
    monkeypatch,
    pid_prefix,
    launcher_offset,
):
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", "1")
    base = tmp_path / "integration_subproc.attempt"
    suffix = (
        True
        if pid_prefix is None
        else f"host.{pid_prefix}{os.getpid()}.Xparentx"
    )
    _coverage_file(base, suffix=suffix)
    process = Mock(pid=os.getpid() + launcher_offset)
    process.poll.return_value = 0
    conftest._shutdown_app(process, Mock(), base)


@pytest.mark.parametrize("matrix_owned", [False, True])
@pytest.mark.parametrize("combine_status", [0, 1])
def test_coverage_sessionfinish_report_owner_and_combine_failure(
    tmp_path,
    monkeypatch,
    matrix_owned,
    combine_status,
):
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", "1")
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    monkeypatch.delenv("QWENPAW_TEST_ARTIFACT_DIR", raising=False)
    if matrix_owned:
        monkeypatch.setenv("QWENPAW_TEST_ARTIFACT_DIR", str(tmp_path))
    monkeypatch.setattr(conftest, "_INTEGRATION_COVERAGE_DIR", tmp_path)
    _coverage_file(tmp_path / "integration_subproc.attempt")
    run = Mock(
        side_effect=[
            SimpleNamespace(returncode=combine_status, stdout="", stderr=""),
            SimpleNamespace(returncode=0, stdout="", stderr=""),
        ],
    )
    monkeypatch.setattr(conftest.subprocess, "run", run)
    session = SimpleNamespace(
        config=SimpleNamespace(rootpath=tmp_path),
        exitstatus=0,
    )
    conftest.pytest_sessionfinish(session, 0)
    commands = [call.args[0][3] for call in run.call_args_list]
    assert commands == (
        ["combine", "html"]
        if not matrix_owned and not combine_status
        else ["combine"]
    )
    assert session.exitstatus == (1 if combine_status else 0)


def test_app_retry_uses_distinct_coverage_identity(tmp_path, monkeypatch):
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", "1")
    monkeypatch.setattr(conftest, "_INTEGRATION_COVERAGE_DIR", tmp_path)
    monkeypatch.setattr(conftest, "_find_free_port", lambda host: 12345)
    identities = []

    def launch(*args, **kwargs):
        base = Path(kwargs["env"]["COVERAGE_FILE"])
        assert args[0][1:3] == ["-c", conftest._APP_COVERAGE_BOOTSTRAP]
        assert Path(args[0][3]) == (
            base.parent / f"app-identity-{base.name}.json"
        )
        assert args[0][4:6] == [base.name, "app"]
        identities.append(base)
        _coverage_file(base)
        process = Mock(
            pid=os.getpid() + 100,
            stdout=io.StringIO(),
            returncode=0,
        )
        process.poll.return_value = 0 if len(identities) == 1 else None
        return process

    monkeypatch.setattr(conftest.subprocess, "Popen", launch)
    response = Mock(status_code=200)
    response.json.return_value = {"status": "ok"}
    client = Mock()
    client.get.return_value = response
    monkeypatch.setattr(conftest.httpx, "Client", lambda **kwargs: client)
    request = SimpleNamespace(module=SimpleNamespace())
    factory = SimpleNamespace(mktemp=lambda name: tmp_path / name)
    fixture = conftest.app_server.__wrapped__(request, factory)
    next(fixture)
    fixture.close()
    assert len(identities) == len(set(identities)) == 2


@pytest.mark.parametrize("platform", ["win32", "linux"])
@pytest.mark.parametrize("enabled", [False, True])
def test_app_shutdown_signal_and_noncoverage_fallback(
    tmp_path,
    monkeypatch,
    platform,
    enabled,
):
    monkeypatch.setenv("QWENPAW_INTEGRATION_COVERAGE", str(int(enabled)))
    monkeypatch.setattr(conftest.sys, "platform", platform)
    monkeypatch.setattr(signal, "CTRL_BREAK_EVENT", 999, raising=False)
    base = tmp_path / "integration_subproc.attempt"
    _coverage_file(base)
    process = Mock(pid=os.getpid())
    process.poll.return_value = None
    if not enabled:
        process.wait.side_effect = [
            subprocess.TimeoutExpired("app", 15),
            0,
        ]
    conftest._shutdown_app(process, Mock(), base if enabled else None)
    if platform == "win32" and not enabled:
        process.send_signal.assert_not_called()
    else:
        process.send_signal.assert_called_once_with(
            999 if platform == "win32" else signal.SIGINT,
        )
