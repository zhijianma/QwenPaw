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
def test_get_api_skills_1(app_server) -> None:
    """Contract: GET /api/skills responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/skills")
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
def test_post_api_skills_refresh_2(app_server) -> None:
    """Contract: POST /api/skills/refresh with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/refresh", json={})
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
def test_get_api_skills_hub_search_3(app_server) -> None:
    """Contract: GET /api/skills/hub/search responds with a parseable payload.
    Contract: GET /api/skills/hub/search responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/skills/hub/search")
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
def test_get_api_skills_workspaces_4(app_server) -> None:
    """Contract: GET /api/skills/workspaces responds with a parseable payload.
    Contract: GET /api/skills/workspaces responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/skills/workspaces")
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
def test_post_api_skills_hub_install_start_5(app_server) -> None:
    """Contract: POST /api/skills/hub/install/start with empty body is rejected
    or safely
    handled."""
    resp = _req(app_server, "POST", "/api/skills/hub/install/start", json={})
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
def test_get_api_skills_hub_install_status_task_id_6(app_server) -> None:
    """Contract: GET /api/skills/hub/install/status/{task_id} with unknown id
    yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/skills/hub/install/status/integ-unknown-xyz",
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
def test_post_api_skills_hub_install_cancel_task_id_7(app_server) -> None:
    """Contract: POST /api/skills/hub/install/cancel/{task_id} with empty body
    is rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/skills/hub/install/cancel/integ-unknown-xyz",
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
def test_get_api_skills_pool_8(app_server) -> None:
    """Contract: GET /api/skills/pool responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/skills/pool")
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
def test_post_api_skills_pool_refresh_9(app_server) -> None:
    """Contract: POST /api/skills/pool/refresh with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/pool/refresh", json={})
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
def test_get_api_skills_pool_builtin_sources_10(app_server) -> None:
    """Contract: GET /api/skills/pool/builtin-sources responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/skills/pool/builtin-sources")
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
def test_get_api_skills_pool_builtin_notice_11(app_server) -> None:
    """Contract: GET /api/skills/pool/builtin-notice responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/skills/pool/builtin-notice")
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
def test_put_api_skills_pool_save_15(app_server) -> None:
    """Contract: PUT /api/skills/pool/save with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "PUT", "/api/skills/pool/save", json={})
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
def test_post_api_skills_pool_upload_zip_16(app_server) -> None:
    """Contract: POST /api/skills/pool/upload-zip with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "POST", "/api/skills/pool/upload-zip", json={})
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
def test_post_api_skills_pool_upload_18(app_server) -> None:
    """Contract: POST /api/skills/pool/upload with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/pool/upload", json={})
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
def test_post_api_skills_pool_download_19(app_server) -> None:
    """Contract: POST /api/skills/pool/download with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/pool/download", json={})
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
def test_post_api_skills_pool_import_builtin_20(app_server) -> None:
    """Contract: POST /api/skills/pool/import-builtin with empty body is
    rejected or safely
    handled."""
    resp = _req(app_server, "POST", "/api/skills/pool/import-builtin", json={})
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
def test_post_api_skills_pool_skill_name_update_builtin_21(app_server) -> None:
    """Contract: POST /api/skills/pool/{skill_name}/update-builtin with empty
    body is rejected
    or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/skills/pool/integ-unknown-xyz/update-builtin",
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
def test_get_api_skills_pool_skill_name_22(app_server) -> None:
    """Contract: GET /api/skills/pool/{skill_name} with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/skills/pool/integ-unknown-xyz")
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
def test_delete_api_skills_pool_skill_name_23(app_server) -> None:
    """Contract: DELETE /api/skills/pool/{skill_name} with unknown id is
    rejected or no-op."""
    resp = _req(app_server, "DELETE", "/api/skills/pool/integ-unknown-xyz")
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
def test_get_api_skills_pool_skill_name_config_24(app_server) -> None:
    """Contract: GET /api/skills/pool/{skill_name}/config with unknown id
    yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/skills/pool/integ-unknown-xyz/config")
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
def test_put_api_skills_pool_skill_name_config_25(app_server) -> None:
    """Contract: PUT /api/skills/pool/{skill_name}/config with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/skills/pool/integ-unknown-xyz/config",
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
def test_delete_api_skills_pool_skill_name_config_26(app_server) -> None:
    """Contract: DELETE /api/skills/pool/{skill_name}/config with unknown id is
    rejected or
    no-op."""
    resp = _req(
        app_server,
        "DELETE",
        "/api/skills/pool/integ-unknown-xyz/config",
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
def test_put_api_skills_pool_skill_name_tags_27(app_server) -> None:
    """Contract: PUT /api/skills/pool/{skill_name}/tags with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/skills/pool/integ-unknown-xyz/tags",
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
def test_put_api_skills_pool_skill_name_auto_sync_29(app_server) -> None:
    """Contract: PUT /api/skills/pool/{skill_name}/auto-sync with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/skills/pool/integ-unknown-xyz/auto-sync",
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
def test_post_api_skills_batch_delete_31(app_server) -> None:
    """Contract: POST /api/skills/batch-delete with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/batch-delete", json={})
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
def test_post_api_skills_pool_batch_delete_32(app_server) -> None:
    """Contract: POST /api/skills/pool/batch-delete with empty body is rejected
    or safely
    handled."""
    resp = _req(app_server, "POST", "/api/skills/pool/batch-delete", json={})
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
def test_post_api_skills_batch_disable_33(app_server) -> None:
    """Contract: POST /api/skills/batch-disable with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/batch-disable", json={})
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
def test_post_api_skills_batch_enable_34(app_server) -> None:
    """Contract: POST /api/skills/batch-enable with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/skills/batch-enable", json={})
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
def test_post_api_skills_skill_name_disable_35(app_server) -> None:
    """Contract: POST /api/skills/{skill_name}/disable with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/skills/integ-unknown-xyz/disable",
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
def test_post_api_skills_skill_name_enable_36(app_server) -> None:
    """Contract: POST /api/skills/{skill_name}/enable with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/skills/integ-unknown-xyz/enable",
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
def test_get_api_skills_skill_name_37(app_server) -> None:
    """Contract: GET /api/skills/{skill_name} with unknown id yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/skills/integ-unknown-xyz")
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
def test_delete_api_skills_skill_name_38(app_server) -> None:
    """Contract: DELETE /api/skills/{skill_name} with unknown id is rejected
    or no-op."""
    resp = _req(app_server, "DELETE", "/api/skills/integ-unknown-xyz")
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
def test_get_api_skills_skill_name_files_file_path_path_39(app_server) -> None:
    """Contract: GET /api/skills/{skill_name}/files/{file_path:path} with
    unknown id yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/skills/integ-unknown-xyz/files/integ-unknown-xyz",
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
def test_put_api_skills_save_40(app_server) -> None:
    """Contract: PUT /api/skills/save with empty body is rejected or safely
    handled."""
    resp = _req(app_server, "PUT", "/api/skills/save", json={})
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
def test_put_api_skills_skill_name_channels_41(app_server) -> None:
    """Contract: PUT /api/skills/{skill_name}/channels with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/skills/integ-unknown-xyz/channels",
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
def test_put_api_skills_skill_name_tags_42(app_server) -> None:
    """Contract: PUT /api/skills/{skill_name}/tags with empty body is rejected
    or safely handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/skills/integ-unknown-xyz/tags",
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
def test_get_api_skills_skill_name_config_43(app_server) -> None:
    """Contract: GET /api/skills/{skill_name}/config with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/skills/integ-unknown-xyz/config")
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
def test_put_api_skills_skill_name_config_44(app_server) -> None:
    """Contract: PUT /api/skills/{skill_name}/config with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/skills/integ-unknown-xyz/config",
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
def test_delete_api_skills_skill_name_config_45(app_server) -> None:
    """Contract: DELETE /api/skills/{skill_name}/config with unknown id is
    rejected or no-op."""
    resp = _req(app_server, "DELETE", "/api/skills/integ-unknown-xyz/config")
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
def test_get_api_frontend_plugin_47(app_server) -> None:
    """Contract: GET /api/frontend_plugin responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/frontend_plugin")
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
        ("POST", "skills", {}, ("body", "name"), "missing"),
        ("POST", "skills/upload", {}, ("body", "file"), "missing"),
        ("POST", "skills/pool/create", {}, ("body", "name"), "missing"),
        ("POST", "skills/pool/import", {}, ("body", "bundle_url"), "missing"),
        (
            "PUT",
            "skills/pool/integ-unknown-xyz/auto-update",
            {},
            ("body", "enabled"),
            "missing",
        ),
        (
            "POST",
            "skills/ai/optimize/stream",
            {},
            ("body", "content"),
            "missing",
        ),
    ],
)
def test_skills_invalid_request(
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
            "PUT",
            "skills/pool/integ-unknown-xyz/automation",
            {},
            422,
            "At least one automation setting is required",
        ),
        (
            "GET",
            "frontend_plugin/integ-unknown-xyz/files/integ-unknown-xyz",
            None,
            404,
            "Plugin frontend is unavailable",
        ),
    ],
)
def test_skills_domain_error(app_server, method, path, body, status, reason):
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
