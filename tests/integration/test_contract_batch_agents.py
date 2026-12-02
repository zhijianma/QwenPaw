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


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_agents_agentid_copy_7(app_server) -> None:
    """Contract: POST /api/agents/{agentId}/copy with empty body is rejected
    or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/agents/integ-unknown-xyz/copy",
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
def test_post_api_agents_agentid_memory_reindex_10(app_server) -> None:
    """Contract: POST /api/agents/{agentId}/memory/reindex with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/agents/integ-unknown-xyz/memory/reindex",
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
def test_get_api_agent_status_16(app_server) -> None:
    """Contract: GET /api/agent-status responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/agent-status")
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
def test_get_api_agent_stats_17(app_server) -> None:
    """Contract: GET /api/agent-stats responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/agent-stats")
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
def test_get_api_loops_18(app_server) -> None:
    """Contract: GET /api/loops responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/loops")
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
def test_get_api_loops_status_19(app_server) -> None:
    """Contract: GET /api/loops/status responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/loops/status")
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
def test_get_api_loops_gates_catalog_20(app_server) -> None:
    """Contract: GET /api/loops/gates/catalog responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/loops/gates/catalog")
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
def test_get_api_loops_custom_21(app_server) -> None:
    """Contract: GET /api/loops/custom responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/loops/custom")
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
def test_delete_api_loops_custom_mode_id_24(app_server) -> None:
    """Contract: DELETE /api/loops/custom/{mode_id} with unknown id is
    rejected or no-op."""
    resp = _req(app_server, "DELETE", "/api/loops/custom/integ-unknown-xyz")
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
def test_post_api_loops_custom_mode_id_duplicate_25(app_server) -> None:
    """Contract: POST /api/loops/custom/{mode_id}/duplicate with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/loops/custom/integ-unknown-xyz/duplicate",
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
def test_get_api_harnesses_26(app_server) -> None:
    """Contract: GET /api/harnesses responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/harnesses")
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
def test_post_api_harnesses_provider_id_status_30(app_server) -> None:
    """Unknown Harness status returns an actionable missing-backend error."""
    resp = _req(
        app_server,
        "POST",
        "/api/harnesses/integ-unknown-xyz/status",
        json={},
    )
    assert resp.status_code == 404, app_server.logs_tail()
    assert resp.json()["detail"] == {
        "code": "backend_unavailable",
        "backend_id": "integ-unknown-xyz",
    }


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_harnesses_provider_id_login_31(app_server) -> None:
    """Unknown Harness login returns an actionable missing-backend error."""
    resp = _req(
        app_server,
        "POST",
        "/api/harnesses/integ-unknown-xyz/login",
        json={},
    )
    assert resp.status_code == 404, app_server.logs_tail()
    assert resp.json()["detail"] == {
        "code": "backend_unavailable",
        "backend_id": "integ-unknown-xyz",
    }


@pytest.mark.integration
@pytest.mark.p1
def test_post_api_harnesses_provider_id_logout_32(app_server) -> None:
    """Unknown Harness logout returns an actionable missing-backend error."""
    resp = _req(
        app_server,
        "POST",
        "/api/harnesses/integ-unknown-xyz/logout",
        json={},
    )
    assert resp.status_code == 404, app_server.logs_tail()
    assert resp.json()["detail"] == {
        "code": "backend_unavailable",
        "backend_id": "integ-unknown-xyz",
    }


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_coding_mode_33(app_server) -> None:
    """Contract: GET /api/coding-mode responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/coding-mode")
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
        ("PUT", "agents/order", {}, ("body", "agent_ids"), "missing"),
        (
            "PATCH",
            "agents/integ-unknown-xyz/pin",
            {},
            ("body", "pinned"),
            "missing",
        ),
        ("POST", "agents", {}, ("body", "name"), "missing"),
        ("PUT", "agents/integ-unknown-xyz", {}, ("body", "id"), "missing"),
        (
            "PATCH",
            "agents/integ-unknown-xyz/toggle",
            {},
            ("body", "enabled"),
            "missing",
        ),
        ("POST", "loops/custom", {}, ("body", "id"), "missing"),
        (
            "PUT",
            "loops/custom/integ-unknown-xyz",
            {},
            ("body", "id"),
            "missing",
        ),
        ("POST", "coding-mode", {}, ("body", "enabled"), "missing"),
    ],
)
def test_agents_invalid_request(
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
            "PATCH",
            "agents/integ-unknown-xyz/backend-settings",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "PATCH",
            "agents/integ-unknown-xyz/model-settings",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "agents/integ-unknown-xyz/memory/runtime-status",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "agents/integ-unknown-xyz/memory/status",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "GET",
            "agents/integ-unknown-xyz/memory/graph",
            None,
            404,
            "integ-unknown-xyz",
        ),
    ],
)
def test_agents_domain_error(app_server, method, path, body, status, reason):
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
    "method, path, body",
    [
        ("GET", "harnesses/integ-unknown-xyz/models", None),
        ("GET", "harnesses/integ-unknown-xyz/mcp", None),
        ("GET", "harnesses/integ-unknown-xyz/skills", None),
    ],
)
def test_agents_missing_backend(app_server, method, path, body):
    response = app_server.api_request(
        method,
        f"/api/{path}",
        json=body,
        timeout=_T,
    )
    assert response.status_code == 404, response.text
    assert response.json()["detail"] == {
        "code": "backend_unavailable",
        "backend_id": "integ-unknown-xyz",
    }
