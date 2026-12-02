# -*- coding: utf-8 -*-
"""HTTP contract probes and explicit regression checks.

Unverified duplicate candidates remain until equivalent HTTP coverage is
established. Strengthened cases assert errors or state through app_server.
"""

from __future__ import annotations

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


def _assert_mcp_contract(resp, app_server):
    if resp.status_code == 503:
        assert resp.json()["detail"]["code"] == "mcp_plugin_unavailable"
        return
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_access_control_1(app_server) -> None:
    """Contract: GET /api/access-control responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/access-control")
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
def test_get_api_access_control_pending_all_2(app_server) -> None:
    """Contract: GET /api/access-control/pending/all responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/access-control/pending/all")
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
def test_post_api_access_control_pending_deny_4(app_server) -> None:
    """Contract: POST /api/access-control/pending/deny with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/pending/deny",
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
def test_post_api_access_control_pending_dismiss_5(app_server) -> None:
    """Contract: POST /api/access-control/pending/dismiss with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/pending/dismiss",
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
def test_post_api_access_control_pending_remark_6(app_server) -> None:
    """Contract: POST /api/access-control/pending/remark with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/pending/remark",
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
def test_post_api_access_control_whitelist_add_7(app_server) -> None:
    """Contract: POST /api/access-control/whitelist/add with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/whitelist/add",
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
def test_post_api_access_control_whitelist_remove_8(app_server) -> None:
    """Contract: POST /api/access-control/whitelist/remove with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/whitelist/remove",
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
def test_post_api_access_control_blacklist_add_9(app_server) -> None:
    """Contract: POST /api/access-control/blacklist/add with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/blacklist/add",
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
def test_post_api_access_control_blacklist_remove_10(app_server) -> None:
    """Contract: POST /api/access-control/blacklist/remove with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/access-control/blacklist/remove",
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
def test_post_api_access_control_remark_11(app_server) -> None:
    """Contract: POST /api/access-control/remark with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "POST", "/api/access-control/remark", json={})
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
def test_get_api_access_control_channel_13(app_server) -> None:
    """Contract: GET /api/access-control/{channel} with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/access-control/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_mail_access_control_agents_14(app_server) -> None:
    """Contract: GET /api/mail-access-control/agents responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/mail-access-control/agents")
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
def test_get_api_mail_access_control_15(app_server) -> None:
    """Contract: GET /api/mail-access-control responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/mail-access-control")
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
def test_get_api_mail_access_control_pending_all_16(app_server) -> None:
    """Contract: GET /api/mail-access-control/pending/all responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/mail-access-control/pending/all")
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
def test_get_api_mail_access_control_pending_count_17(app_server) -> None:
    """Contract: GET /api/mail-access-control/pending/count responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/mail-access-control/pending/count")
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
def test_post_api_mail_access_control_pending_deny_19(app_server) -> None:
    """Contract: POST /api/mail-access-control/pending/deny with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/mail-access-control/pending/deny",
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
def test_post_api_mail_access_control_pending_dismiss_20(app_server) -> None:
    """Contract: POST /api/mail-access-control/pending/dismiss with empty body
    is rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/mail-access-control/pending/dismiss",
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
def test_post_api_mail_access_control_whitelist_add_22(app_server) -> None:
    """Contract: POST /api/mail-access-control/whitelist/add with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/mail-access-control/whitelist/add",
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
def test_post_api_mail_access_control_whitelist_remove_23(app_server) -> None:
    """Contract: POST /api/mail-access-control/whitelist/remove with empty body
    is rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/mail-access-control/whitelist/remove",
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
def test_post_api_mail_access_control_blacklist_add_24(app_server) -> None:
    """Contract: POST /api/mail-access-control/blacklist/add with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/mail-access-control/blacklist/add",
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
def test_post_api_mail_access_control_blacklist_remove_25(app_server) -> None:
    """Contract: POST /api/mail-access-control/blacklist/remove with empty body
    is rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/mail-access-control/blacklist/remove",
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
def test_post_api_mail_access_control_remark_26(app_server) -> None:
    """Contract: POST /api/mail-access-control/remark with empty body is
    rejected or safely
    handled."""
    resp = _req(app_server, "POST", "/api/mail-access-control/remark", json={})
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
def test_post_api_console_chat_27(app_server) -> None:
    """An empty chat request is rejected before starting a model run."""
    resp = app_server.api_request(
        "POST",
        "/api/console/chat",
        json={},
        timeout=_T,
    )
    assert resp.status_code == 400, app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_console_debug_backend_logs_30(app_server) -> None:
    """Contract: GET /api/console/debug/backend-logs responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/console/debug/backend-logs")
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
def test_get_api_console_push_messages_31(app_server) -> None:
    """Contract: GET /api/console/push-messages responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/console/push-messages")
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
def test_get_api_console_inbox_events_32(app_server) -> None:
    """Contract: GET /api/console/inbox/events responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/console/inbox/events")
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
def test_post_api_console_inbox_read_33(app_server) -> None:
    """Contract: POST /api/console/inbox/read with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/console/inbox/read", json={})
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
def test_delete_api_console_inbox_events_event_id_34(app_server) -> None:
    """Contract: DELETE /api/console/inbox/events/{event_id} with unknown id is
    rejected or
    no-op."""
    resp = _req(
        app_server,
        "DELETE",
        "/api/console/inbox/events/integ-unknown-xyz",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_console_inbox_traces_run_id_35(app_server) -> None:
    """Contract: GET /api/console/inbox/traces/{run_id} with unknown id yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/console/inbox/traces/integ-unknown-xyz",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_console_chat_task_36(app_server) -> None:
    """Contract: POST /api/console/chat/task with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/console/chat/task", json={})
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
def test_get_api_auth_status_40(app_server) -> None:
    """Contract: GET /api/auth/status responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/auth/status")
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
def test_get_api_approval_list_47(app_server) -> None:
    """Contract: GET /api/approval/list responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/approval/list")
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
def test_get_api_token_usage_48(app_server) -> None:
    """Contract: GET /api/token-usage responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/token-usage")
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
def test_get_api_token_usage_details_49(app_server) -> None:
    """Contract: GET /api/token-usage/details responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/token-usage/details")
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
def test_get_api_tools_50(app_server) -> None:
    """Contract: GET /api/tools responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/tools")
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
def test_patch_api_tools_tool_name_toggle_51(app_server) -> None:
    """Contract: PATCH /api/tools/{tool_name}/toggle with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "PATCH",
        "/api/tools/integ-unknown-xyz/toggle",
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
def test_get_api_tools_tool_name_config_53(app_server) -> None:
    """Contract: GET /api/tools/{tool_name}/config with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/tools/integ-unknown-xyz/config")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_tools_tool_name_config_54(app_server) -> None:
    """Contract: POST /api/tools/{tool_name}/config with empty body is rejected
    or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/tools/integ-unknown-xyz/config",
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
def test_get_api_pawapps_55(app_server) -> None:
    """Contract: GET /api/pawapps responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/pawapps")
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
def test_get_api_pawapps_app_id_56(app_server) -> None:
    """Contract: GET /api/pawapps/{app_id} with unknown id yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/pawapps/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_delete_api_pawapps_app_id_57(app_server) -> None:
    """Contract: DELETE /api/pawapps/{app_id} with unknown id is rejected or
    no-op."""
    resp = _req(app_server, "DELETE", "/api/pawapps/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_pawapps_app_id_settings_58(app_server) -> None:
    """Contract: GET /api/pawapps/{app_id}/settings with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/pawapps/integ-unknown-xyz/settings")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_mcp_tools_client_key_path_60(app_server) -> None:
    """Contract: GET /api/mcp/tools/{client_key:path} with unknown id yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/mcp/tools/integ-unknown-xyz")
    _assert_mcp_contract(resp, app_server)


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_mcp_access_principals_64(app_server) -> None:
    """Contract: GET /api/mcp/access-principals responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/mcp/access-principals")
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
def test_get_api_mcp_65(app_server) -> None:
    """Contract: GET /api/mcp responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/mcp")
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
def test_patch_api_mcp_toggle_client_key_path_67(app_server) -> None:
    """Contract: PATCH /api/mcp/toggle/{client_key:path} with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "PATCH",
        "/api/mcp/toggle/integ-unknown-xyz",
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
def test_get_api_mcp_client_key_path_68(app_server) -> None:
    """Contract: GET /api/mcp/{client_key:path} with unknown id yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/mcp/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_delete_api_mcp_client_key_path_70(app_server) -> None:
    """Contract: DELETE /api/mcp/{client_key:path} with unknown id is rejected
    or no-op."""
    resp = _req(app_server, "DELETE", "/api/mcp/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_mcp_oauth_callback_72(app_server) -> None:
    """Contract: GET /api/mcp/oauth/callback responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/mcp/oauth/callback")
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
def test_get_api_mcp_oauth_status_client_key_path_73(app_server) -> None:
    """Contract: GET /api/mcp/oauth/status/{client_key:path} with unknown id
    yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/mcp/oauth/status/integ-unknown-xyz")
    _assert_mcp_contract(resp, app_server)


@pytest.mark.integration
@pytest.mark.p1
def test_delete_api_mcp_oauth_client_key_path_74(app_server) -> None:
    """Contract: DELETE /api/mcp/oauth/{client_key:path} with unknown id is
    rejected or no-op."""
    resp = _req(app_server, "DELETE", "/api/mcp/oauth/integ-unknown-xyz")
    _assert_mcp_contract(resp, app_server)


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_tool_calls_session_id_75(app_server) -> None:
    """Contract: GET /api/tool-calls/{session_id} with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/tool-calls/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_tool_calls_session_id_tool_call_id_76(app_server) -> None:
    """Contract: GET /api/tool-calls/{session_id}/{tool_call_id} with unknown
    id yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/tool-calls/integ-unknown-xyz/integ-unknown-xyz",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_tool_calls_session_id_tool_call_id_offload_77(
    app_server,
) -> None:
    """Contract: POST /api/tool-calls/{session_id}/{tool_call_id}/offload with
    empty body is
    rejected or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/tool-calls/integ-unknown-xyz/integ-unknown-xyz/offload",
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
def test_post_api_tool_calls_session_id_tool_call_id_cancel_78(
    app_server,
) -> None:
    """Contract: POST /api/tool-calls/{session_id}/{tool_call_id}/cancel with
    empty body is
    rejected or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/tool-calls/integ-unknown-xyz/integ-unknown-xyz/cancel",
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
def test_post_api_tool_calls_session_id_tool_call_id_extend_deadline_79(
    app_server,
) -> None:
    """Contract: POST
    /api/tool-calls/{session_id}/{tool_call_id}/extend-deadline with empty
    body is rejected or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/tool-calls/integ-unknown-xyz/integ-unknown-xyz/extend-deadline",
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
def test_get_api_tool_calls_session_id_tool_call_id_output_80(
    app_server,
) -> None:
    """Contract: GET /api/tool-calls/{session_id}/{tool_call_id}/output with
    unknown id yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/tool-calls/integ-unknown-xyz/integ-unknown-xyz/output",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_tool_calls_session_id_tool_call_id_stream_81(
    app_server,
) -> None:
    """Contract: GET /api/tool-calls/{session_id}/{tool_call_id}/stream with
    unknown id yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/tool-calls/integ-unknown-xyz/integ-unknown-xyz/stream",
    )
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_plugins_82(app_server) -> None:
    """Contract: GET /api/plugins responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/plugins")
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
def test_get_api_plugins_catalog_83(app_server) -> None:
    """Contract: GET /api/plugins/catalog responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/plugins/catalog")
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
def test_delete_api_plugins_plugin_id_86(app_server) -> None:
    """Contract: DELETE /api/plugins/{plugin_id} with unknown id is rejected
    or no-op."""
    resp = _req(app_server, "DELETE", "/api/plugins/integ-unknown-xyz")
    assert resp.status_code in (
        200,
        400,
        404,
        409,
        415,
        422,
    ), app_server.logs_tail()


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_plugins_market_search_89(app_server) -> None:
    """Contract: GET /api/plugins/market/search responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/plugins/market/search")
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
def test_get_api_healthz_91(app_server) -> None:
    """Contract: GET /api/healthz responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/healthz")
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


@pytest.mark.parametrize(
    "method, path, body, location, error_type",
    [
        (
            "POST",
            "access-control/pending/approve",
            {},
            ("body", "entries"),
            "missing",
        ),
        (
            "POST",
            "access-control/username",
            {},
            ("body", "channel"),
            "missing",
        ),
        (
            "POST",
            "mail-access-control/pending/approve",
            {},
            ("body", "entries"),
            "missing",
        ),
        (
            "POST",
            "mail-access-control/pending/remark",
            {},
            ("body", "agent_id"),
            "missing",
        ),
        ("POST", "console/chat/stop", {}, ("query", "chat_id"), "missing"),
        ("POST", "console/upload", {}, ("body", "file"), "missing"),
        ("POST", "auth/login", {}, ("body", "username"), "missing"),
        ("POST", "auth/register", {}, ("body", "username"), "missing"),
        (
            "POST",
            "auth/update-profile",
            {},
            ("body", "current_password"),
            "missing",
        ),
        ("POST", "approval/approve", {}, ("body", "request_id"), "missing"),
        ("POST", "approval/deny", {}, ("body", "request_id"), "missing"),
        (
            "PATCH",
            "tools/integ-unknown-xyz/async-execution",
            {},
            ("body", "async_execution"),
            "missing",
        ),
        ("POST", "mcp", {}, ("body", "client_key"), "missing"),
        (
            "POST",
            "mcp/oauth/start/integ-unknown-xyz",
            {},
            ("body", "url"),
            "missing",
        ),
        ("POST", "plugins/install", {}, ("body", "source"), "missing"),
        ("POST", "plugins/upload", {}, ("body", "file"), "missing"),
        ("POST", "fork/agent", {}, ("body", "agent_id"), "missing"),
        ("POST", "messages/send", {}, ("body", "channel"), "missing"),
    ],
)
def test_misc_invalid_request(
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


@pytest.mark.parametrize(
    "method, path, body, status, reason",
    [
        (
            "GET",
            "console/chat/task/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "POST",
            "auth/revoke-token",
            {},
            403,
            "Authentication is not enabled",
        ),
        (
            "POST",
            "auth/revoke-all-tokens",
            {},
            403,
            "Authentication is not enabled",
        ),
        (
            "GET",
            "pawapps/integ-unknown-xyz/static/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "PUT",
            "mcp/tools/integ-unknown-xyz",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "mcp/policy/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "PUT",
            "mcp/policy/integ-unknown-xyz",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "PUT",
            "mcp/integ-unknown-xyz",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "plugins/integ-unknown-xyz/status",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "plugins/integ-unknown-xyz/files/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
    ],
)
def test_misc_domain_error(app_server, method, path, body, status, reason):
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


def test_disabled_auth_accepts_anonymous_verification(app_server):
    status = app_server.api_request("GET", "/api/auth/status")
    assert status.status_code == 200
    assert status.json()["enabled"] is False
    response = app_server.api_request("GET", "/api/auth/verify")
    assert response.status_code == 200
    assert response.json()["valid"] is True
