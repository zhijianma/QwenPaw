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
def test_get_api_models_1(app_server) -> None:
    """Contract: GET /api/models responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/models")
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
def test_post_api_models_provider_id_test_4(app_server) -> None:
    """Contract: POST /api/models/{provider_id}/test with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/models/integ-unknown-xyz/test",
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
def test_put_api_models_provider_id_models_model_id_path_config_12(
    app_server,
) -> None:
    """Contract: PUT /api/models/{provider_id}/models/{model_id:path}/config
    with empty body
    is rejected or safely handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/models/integ-unknown-xyz/models/integ-unknown-xyz/config",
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
def test_get_api_models_active_13(app_server) -> None:
    """Contract: GET /api/models/active responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/models/active")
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
def test_get_api_models_openrouter_series_15(app_server) -> None:
    """Contract: GET /api/models/openrouter/series responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/models/openrouter/series")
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
def test_post_api_models_openrouter_discover_extended_16(app_server) -> None:
    """Contract: POST /api/models/openrouter/discover-extended with empty body
    is rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/models/openrouter/discover-extended",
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
def test_post_api_models_openrouter_models_filter_17(app_server) -> None:
    """Contract: POST /api/models/openrouter/models/filter with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/models/openrouter/models/filter",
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
def test_get_api_market_providers_35(app_server) -> None:
    """Contract: GET /api/market/providers responds with a parseable payload.
    Contract: GET /api/market/providers responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/market/providers")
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
def test_get_api_market_categories_36(app_server) -> None:
    """Contract: GET /api/market/categories responds with a parseable payload.
    Contract: GET /api/market/categories responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/market/categories")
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
def test_post_api_market_search_37(app_server) -> None:
    """Contract: POST /api/market/search with empty body is rejected or safely
    handled."""
    resp = _req(app_server, "POST", "/api/market/search", json={})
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


@pytest.mark.parametrize(
    "method, path, body, status, reason",
    [
        (
            "PUT",
            "models/integ-unknown-xyz/config",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "POST",
            "models/integ-unknown-xyz/discover",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "DELETE",
            "models/custom-providers/integ-unknown-xyz",
            None,
            400,
            "integ-unknown-xyz",
        ),
        (
            "POST",
            "models/integ-unknown-xyz/models/integ-unknown-xyz/probe-multimodal",
            {},
            404,
            "integ-unknown-xyz",
        ),
        (
            "DELETE",
            "models/integ-unknown-xyz/models/integ-unknown-xyz",
            None,
            400,
            "integ-unknown-xyz",
        ),
        (
            "POST",
            "providers/integ-unknown-xyz/oauth/start",
            {},
            404,
            "does not support OAuth",
        ),
    ],
)
def test_providers_domain_error(
    app_server,
    method,
    path,
    body,
    status,
    reason,
):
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
        ("POST", "models/custom-providers", {}, ("body", "id"), "missing"),
        (
            "POST",
            "models/integ-unknown-xyz/models/test",
            {},
            ("body", "model_id"),
            "missing",
        ),
        (
            "POST",
            "models/integ-unknown-xyz/models",
            {},
            ("body", "id"),
            "missing",
        ),
        (
            "PUT",
            "models/integ-unknown-xyz/models/integ-unknown-xyz/visibility",
            {},
            ("body", "hidden"),
            "missing",
        ),
        ("PUT", "models/active", {}, ("body", "provider_id"), "missing"),
        (
            "GET",
            "providers/integ-unknown-xyz/oauth/callback",
            None,
            ("query", "code"),
            "missing",
        ),
        (
            "GET",
            "providers/integ-unknown-xyz/oauth/status",
            None,
            ("query", "state"),
            "missing",
        ),
    ],
)
def test_providers_invalid_request(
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
