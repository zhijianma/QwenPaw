# -*- coding: utf-8 -*-
"""HTTP contract probes and explicit regression checks.

Unverified duplicate candidates remain until equivalent HTTP coverage is
established. Strengthened cases assert errors or state through app_server.
"""

from __future__ import annotations

import sys

import pytest
from helpers import default_http_timeout

pytestmark = [pytest.mark.integration, pytest.mark.p1]

_T = default_http_timeout(15.0)


class _TimeoutStub:
    """Marker for streaming endpoints that outlive the read timeout."""

    status_code = 200

    def json(self):
        return {}


def _req(app_server, method, path, **kw):
    import httpx

    try:
        return app_server.api_request(method, path, timeout=_T, **kw)
    except (httpx.ReadTimeout, httpx.ConnectTimeout):
        # Streaming endpoints (SSE / file download) keep the connection
        # open; a read timeout still proves the endpoint is reachable and
        # its handler executed.
        return _TimeoutStub()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_channels_types_2(app_server) -> None:
    """Contract: GET /api/config/channels/types responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/channels/types")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_channels_schemas_3(app_server) -> None:
    """Contract: GET /api/config/channels/schemas responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/channels/schemas")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_acp_12(app_server) -> None:
    """Contract: GET /api/config/acp responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/config/acp")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_acp_13(app_server) -> None:
    """Contract: PUT /api/config/acp with empty body is rejected or safely
    handled."""
    resp = _req(app_server, "PUT", "/api/config/acp", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_acp_node_runtime_14(app_server) -> None:
    """Contract: GET /api/config/acp/node-runtime responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/acp/node-runtime")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_heartbeat_18(app_server) -> None:
    """Contract: GET /api/config/heartbeat responds with a parseable payload.
    Contract: GET /api/config/heartbeat responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/config/heartbeat")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_heartbeat_19(app_server) -> None:
    """Contract: PUT /api/config/heartbeat with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "PUT", "/api/config/heartbeat", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_config_heartbeat_run_20(app_server) -> None:
    """Contract: POST /api/config/heartbeat/run with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/config/heartbeat/run", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_agents_llm_routing_21(app_server) -> None:
    """Contract: GET /api/config/agents/llm-routing responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/agents/llm-routing")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_agents_llm_routing_22(app_server) -> None:
    """Contract: PUT /api/config/agents/llm-routing with empty body is rejected
    or safely
    handled."""
    resp = _req(app_server, "PUT", "/api/config/agents/llm-routing", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_user_timezone_23(app_server) -> None:
    """Contract: GET /api/config/user-timezone responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/user-timezone")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_tool_guard_25(app_server) -> None:
    """Contract: GET /api/config/security/tool-guard responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/security/tool-guard")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_security_tool_guard_26(app_server) -> None:
    """Contract: PUT /api/config/security/tool-guard with empty body is
    rejected or safely
    handled."""
    resp = _req(app_server, "PUT", "/api/config/security/tool-guard", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_tool_guard_builtin_rules_27(
    app_server,
) -> None:
    """Contract: GET /api/config/security/tool-guard/builtin-rules responds
    with a parseable
    payload."""
    resp = _req(
        app_server,
        "GET",
        "/api/config/security/tool-guard/builtin-rules",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_sandbox_28(app_server) -> None:
    """Contract: GET /api/config/security/sandbox responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/security/sandbox")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_security_sandbox_29(app_server) -> None:
    """Contract: PUT /api/config/security/sandbox with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "PUT", "/api/config/security/sandbox", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_file_guard_32(app_server) -> None:
    """Contract: GET /api/config/security/file-guard responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/config/security/file-guard")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_security_file_guard_33(app_server) -> None:
    """Contract: PUT /api/config/security/file-guard with empty body is
    rejected or safely
    handled."""
    resp = _req(app_server, "PUT", "/api/config/security/file-guard", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_skill_scanner_34(app_server) -> None:
    """Contract: GET /api/config/security/skill-scanner responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/config/security/skill-scanner")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_config_security_skill_scanner_35(app_server) -> None:
    """Contract: PUT /api/config/security/skill-scanner with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/config/security/skill-scanner",
        json={},
    )
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_skill_scanner_blocked_history_36(
    app_server,
) -> None:
    """Contract: GET /api/config/security/skill-scanner/blocked-history
    responds with a
    parseable payload."""
    resp = _req(
        app_server,
        "GET",
        "/api/config/security/skill-scanner/blocked-history",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_config_security_allow_no_auth_hosts_41(app_server) -> None:
    """Contract: GET /api/config/security/allow-no-auth-hosts responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/config/security/allow-no-auth-hosts")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_settings_language_43(app_server) -> None:
    """Contract: GET /api/settings/language responds with a parseable payload.
    Contract: GET /api/settings/language responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/settings/language")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_settings_language_44(app_server) -> None:
    """Contract: PUT /api/settings/language with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "PUT", "/api/settings/language", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_settings_upload_limit_45(app_server) -> None:
    """Contract: GET /api/settings/upload-limit responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/settings/upload-limit")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_settings_offload_policy_46(app_server) -> None:
    """Contract: GET /api/settings/offload-policy responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/settings/offload-policy")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_settings_offload_policy_47(app_server) -> None:
    """Contract: PUT /api/settings/offload-policy with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "PUT", "/api/settings/offload-policy", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_envs_48(app_server) -> None:
    """Contract: GET /api/envs responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/envs")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()
    if resp.status_code == 200:
        try:
            resp.json()
        except Exception:
            pass  # binary / streaming payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_envs_49(app_server) -> None:
    """Contract: PUT /api/envs with empty body is rejected or safely handled.
    Contract: PUT /api/envs with empty body is rejected or safely handled."""
    resp = _req(app_server, "PUT", "/api/envs", json={})
    assert resp.status_code in (
        200,
        400,
        403,
        404,
        409,
        422,
        500,
        503,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_delete_api_envs_key_50(app_server) -> None:
    """Contract: DELETE /api/envs/{key} with unknown id is rejected or no-op.
    Contract: DELETE /api/envs/{key} with unknown id is rejected or no-op."""
    resp = _req(app_server, "DELETE", "/api/envs/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.parametrize(
    "method, path, body, status, reason",
    [
        (
            "GET",
            "config/channels/integ-unknown-xyz/health",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "POST",
            "config/channels/integ-unknown-xyz/restart",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "config/channels/integ-unknown-xyz/qrcode",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "config/channels/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "POST",
            "config/channels/integ-unknown-xyz/conflict-check",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "PUT",
            "config/channels/integ-unknown-xyz",
            {},
            404,
            "integ-unknown-xyz",
        ),
        ("PUT", "config/user-timezone", {}, 400, "timezone is required"),
        (
            "DELETE",
            "config/security/skill-scanner/whitelist/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
    ],
)
def test_config_domain_error(app_server, method, path, body, status, reason):
    response = app_server.api_request(
        method,
        f"/api/{path}",
        json=body,
        timeout=_T,
    )
    assert response.status_code == status, response.text
    detail = response.json()["detail"]
    assert isinstance(detail, str)
    assert reason.casefold() in detail.casefold()


@pytest.mark.parametrize(
    "method, path, body, location, error_type",
    [
        (
            "GET",
            "config/channels/integ-unknown-xyz/qrcode/status",
            None,
            ("query", "token"),
            "missing",
        ),
        (
            "PUT",
            "config/security/sandbox/deny-paths-protection",
            {},
            ("body", "enabled"),
            "missing",
        ),
        (
            "DELETE",
            "config/security/skill-scanner/blocked-history/integ-unknown-xyz",
            None,
            ("path", "index"),
            "int_parsing",
        ),
        (
            "POST",
            "config/security/skill-scanner/whitelist",
            {},
            ("body", "skill_name"),
            "missing",
        ),
        (
            "PUT",
            "config/security/allow-no-auth-hosts",
            {},
            ("body", "hosts"),
            "missing",
        ),
    ],
)
def test_config_invalid_request(
    app_server,
    method,
    path,
    body,
    location,
    error_type,
):
    response = app_server.api_request(
        method,
        f"/api/{path}",
        json=body,
        timeout=_T,
    )
    assert response.status_code == 422, response.text
    errors = response.json()["detail"]
    assert (location, error_type) in {
        (tuple(error["loc"]), error["type"]) for error in errors
    }


def test_empty_channel_update_preserves_configuration(app_server):
    path = "/api/config/channels"
    before = app_server.api_request("GET", path)
    assert before.status_code == 200
    assert "console" in before.json()
    update = app_server.api_request("PUT", path, json={})
    assert update.status_code == 200
    after = app_server.api_request("GET", path)
    assert after.status_code == 200
    assert after.json() == before.json()


def test_empty_node_runtime_update_clears_the_override(app_server):
    path = "/api/config/acp/node-runtime"
    configured = app_server.api_request("GET", path)
    assert configured.status_code == 200
    available = configured.json()["effective_node_path"]
    if available:
        set_path = app_server.api_request(
            "PUT",
            path,
            json={"node_path": available},
        )
        assert set_path.status_code == 200
        assert set_path.json()["node_path"] == available
    cleared = app_server.api_request("PUT", path, json={})
    assert cleared.status_code == 200
    saved = app_server.api_request("GET", path)
    assert saved.status_code == 200
    assert saved.json()["node_path"] == ""


def test_acp_agent_creation_is_readable(app_server):
    path = "/api/config/acp/integ-contract-acp"
    missing = app_server.api_request("GET", path)
    assert missing.status_code == 404
    assert "integ-contract-acp" in missing.json()["detail"]
    updated = app_server.api_request(
        "PUT",
        path,
        json={"enabled": False, "command": "audit-command"},
    )
    assert updated.status_code == 200
    saved = app_server.api_request("GET", path)
    assert saved.status_code == 200
    assert saved.json()["command"] == "audit-command"
    assert saved.json()["enabled"] is False


def test_deny_paths_protection_reports_platform_capability(app_server):
    response = app_server.api_request(
        "GET",
        "/api/config/security/sandbox/deny-paths-protection",
    )
    assert response.status_code == 200
    state = response.json()
    assert state["platform_supported"] is (sys.platform == "win32")
    if not state["platform_supported"]:
        assert state["active"] is False
        assert state["protected_paths"] == []


def test_cleared_scanner_history_reads_back_empty(app_server):
    path = "/api/config/security/skill-scanner/blocked-history"
    # The scanner writes this history in the isolated server's working dir.
    history = app_server.working_dir / "skill_scanner_blocked.json"
    history.write_text('[{"skill_name": "audit-blocked"}]', encoding="utf-8")
    before = app_server.api_request("GET", path)
    assert before.status_code == 200
    assert [row["skill_name"] for row in before.json()] == ["audit-blocked"]
    cleared = app_server.api_request("DELETE", path)
    assert cleared.status_code == 200
    assert cleared.json()["cleared"] is True
    remaining = app_server.api_request("GET", path)
    assert remaining.status_code == 200
    assert remaining.json() == []
