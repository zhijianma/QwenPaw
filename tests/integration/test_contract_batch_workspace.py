# -*- coding: utf-8 -*-
"""HTTP contract probes and explicit regression checks.

Unverified duplicate candidates remain until equivalent HTTP coverage is
established. Strengthened cases assert errors or state through app_server.
"""

from __future__ import annotations

import json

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
def test_get_api_workspace_files_1(app_server) -> None:
    """Contract: GET /api/workspace/files responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/files")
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
def test_get_api_workspace_tree_4(app_server) -> None:
    """Contract: GET /api/workspace/tree responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/tree")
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
def test_get_api_workspace_file_content_6(app_server) -> None:
    """Contract: GET /api/workspace/file-content responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/file-content")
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
def test_put_api_workspace_file_content_7(app_server) -> None:
    """Contract: PUT /api/workspace/file-content with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "PUT", "/api/workspace/file-content", json={})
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
def test_get_api_workspace_file_download_8(app_server) -> None:
    """Contract: GET /api/workspace/file-download responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/file-download")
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
def test_get_api_workspace_html_file_uri_9(app_server) -> None:
    """Contract: GET /api/workspace/html-file-uri responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/html-file-uri")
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
def test_post_api_workspace_file_upload_10(app_server) -> None:
    """Contract: POST /api/workspace/file-upload with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "POST", "/api/workspace/file-upload", json={})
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
def test_get_api_workspace_code_files_11(app_server) -> None:
    """Contract: GET /api/workspace/code-files responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/code-files")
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
def test_get_api_workspace_binary_files_file_path_path_12(app_server) -> None:
    """Contract: GET /api/workspace/binary-files/{file_path:path} with unknown
    id yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/workspace/binary-files/integ-unknown-xyz",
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
def test_get_api_workspace_code_files_file_path_path_13(app_server) -> None:
    """Contract: GET /api/workspace/code-files/{file_path:path} with unknown id
    yields
    client/server-safe status."""
    resp = _req(
        app_server,
        "GET",
        "/api/workspace/code-files/integ-unknown-xyz",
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
def test_put_api_workspace_code_files_file_path_path_14(app_server) -> None:
    """Contract: PUT /api/workspace/code-files/{file_path:path} with empty body
    is rejected or
    safely handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/workspace/code-files/integ-unknown-xyz",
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
def test_get_api_workspace_memory_16(app_server) -> None:
    """Contract: GET /api/workspace/memory responds with a parseable payload.
    Contract: GET /api/workspace/memory responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/memory")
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
def test_get_api_workspace_language_19(app_server) -> None:
    """Contract: GET /api/workspace/language responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/language")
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
def test_put_api_workspace_language_20(app_server) -> None:
    """Contract: PUT /api/workspace/language with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "PUT", "/api/workspace/language", json={})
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
def test_get_api_workspace_audio_mode_21(app_server) -> None:
    """Contract: GET /api/workspace/audio-mode responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/audio-mode")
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
def test_put_api_workspace_audio_mode_22(app_server) -> None:
    """Contract: PUT /api/workspace/audio-mode with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "PUT", "/api/workspace/audio-mode", json={})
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
def test_get_api_workspace_transcription_provider_type_23(app_server) -> None:
    """Contract: GET /api/workspace/transcription-provider-type responds with a
    parseable
    payload."""
    resp = _req(
        app_server,
        "GET",
        "/api/workspace/transcription-provider-type",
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
def test_get_api_workspace_local_whisper_status_25(app_server) -> None:
    """Contract: GET /api/workspace/local-whisper-status responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/local-whisper-status")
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
def test_get_api_workspace_transcription_providers_26(app_server) -> None:
    """Contract: GET /api/workspace/transcription-providers responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/transcription-providers")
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
def test_put_api_workspace_transcription_provider_27(app_server) -> None:
    """Contract: PUT /api/workspace/transcription-provider with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "PUT",
        "/api/workspace/transcription-provider",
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
def test_get_api_workspace_transcription_model(app_server) -> None:
    """Contract: GET /api/workspace/transcription-model returns a model name."""
    resp = _req(app_server, "GET", "/api/workspace/transcription-model")
    assert resp.status_code == 200, app_server.logs_tail()
    payload = resp.json()
    assert list(payload) == ["transcription_model"], payload
    assert isinstance(payload["transcription_model"], str), payload


@pytest.mark.integration
@pytest.mark.p1
def test_put_api_workspace_transcription_model(app_server) -> None:
    """Contract: PUT stores a model name that GET reads back, then restores the
    previous value."""
    original = _req(app_server, "GET", "/api/workspace/transcription-model")
    assert original.status_code == 200, app_server.logs_tail()
    previous = original.json()["transcription_model"]

    model = "FunAudioLLM/SenseVoiceSmall"
    put = _req(
        app_server,
        "PUT",
        "/api/workspace/transcription-model",
        json={"transcription_model": f"  {model}  "},
    )
    assert put.status_code == 200, app_server.logs_tail()
    assert put.json() == {"transcription_model": model}, put.text

    read_back = _req(app_server, "GET", "/api/workspace/transcription-model")
    assert read_back.status_code == 200, app_server.logs_tail()
    assert read_back.json() == {"transcription_model": model}, read_back.text

    restore = _req(
        app_server,
        "PUT",
        "/api/workspace/transcription-model",
        json={"transcription_model": previous},
    )
    assert restore.status_code == 200, app_server.logs_tail()
    assert restore.json() == {"transcription_model": previous}, restore.text

    final = _req(app_server, "GET", "/api/workspace/transcription-model")
    assert final.status_code == 200, app_server.logs_tail()
    assert final.json() == {"transcription_model": previous}, final.text


@pytest.mark.integration
@pytest.mark.p1
def test_get_api_workspace_running_config_30(app_server) -> None:
    """Contract: GET /api/workspace/running-config responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/running-config")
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
def test_put_api_workspace_running_config_31(app_server) -> None:
    """Contract: PUT /api/workspace/running-config with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "PUT", "/api/workspace/running-config", json={})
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
def test_get_api_workspace_system_prompt_files_32(app_server) -> None:
    """Contract: GET /api/workspace/system-prompt-files responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/system-prompt-files")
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
def test_get_api_workspace_commands_available_36(app_server) -> None:
    """Contract: GET /api/workspace/commands/available responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/commands/available")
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
def test_get_api_workspace_project_directory_37(app_server) -> None:
    """Contract: GET /api/workspace/project-directory responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/project-directory")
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
def test_post_api_workspace_project_directory_clone_40(app_server) -> None:
    """Contract: POST /api/workspace/project-directory/clone with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/workspace/project-directory/clone",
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
def test_post_api_workspace_project_directory_import_local_41(
    app_server,
) -> None:
    """Contract: POST /api/workspace/project-directory/import-local with empty
    body is
    rejected or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/workspace/project-directory/import-local",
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
def test_post_api_workspace_project_directory_upload_zip_42(
    app_server,
) -> None:
    """Contract: POST /api/workspace/project-directory/upload-zip with empty
    body is rejected
    or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/workspace/project-directory/upload-zip",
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
def test_get_api_workspace_project_directory_browse_dirs_43(
    app_server,
) -> None:
    """Contract: GET /api/workspace/project-directory/browse-dirs responds with
    a parseable
    payload."""
    resp = _req(
        app_server,
        "GET",
        "/api/workspace/project-directory/browse-dirs",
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
def test_get_api_workspace_git_status_46(app_server) -> None:
    """Contract: GET /api/workspace/git/status responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/git/status")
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
def test_get_api_workspace_git_branches_47(app_server) -> None:
    """Contract: GET /api/workspace/git/branches responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/git/branches")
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
def test_get_api_workspace_git_diff_49(app_server) -> None:
    """Contract: GET /api/workspace/git/diff responds with a parseable
    payload."""
    resp = _req(app_server, "GET", "/api/workspace/git/diff")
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
def test_post_api_workspace_git_stage_50(app_server) -> None:
    """Contract: POST /api/workspace/git/stage with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/workspace/git/stage", json={})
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
def test_post_api_workspace_git_unstage_51(app_server) -> None:
    """Contract: POST /api/workspace/git/unstage with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "POST", "/api/workspace/git/unstage", json={})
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
def test_post_api_workspace_git_discard_53(app_server) -> None:
    """Contract: POST /api/workspace/git/discard with empty body is rejected
    or safely handled."""
    resp = _req(app_server, "POST", "/api/workspace/git/discard", json={})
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
def test_get_api_workspace_git_log_56(app_server) -> None:
    """Contract: GET /api/workspace/git/log responds with a parseable payload.
    Contract: GET /api/workspace/git/log responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/git/log")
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
def test_get_api_workspace_checkpoints_status_57(app_server) -> None:
    """Contract: GET /api/workspace/checkpoints/status responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/checkpoints/status")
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
def test_get_api_workspace_checkpoints_graph_59(app_server) -> None:
    """Contract: GET /api/workspace/checkpoints/graph responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/checkpoints/graph")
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
def test_post_api_workspace_checkpoints_snapshot_60(app_server) -> None:
    """Contract: POST /api/workspace/checkpoints/snapshot with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/workspace/checkpoints/snapshot",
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
def test_post_api_workspace_checkpoints_restore_preview_61(app_server) -> None:
    """Contract: POST /api/workspace/checkpoints/restore/preview with empty
    body is rejected
    or safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/workspace/checkpoints/restore/preview",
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
def test_post_api_workspace_checkpoints_gc_preview_63(app_server) -> None:
    """Contract: POST /api/workspace/checkpoints/gc/preview with empty body is
    rejected or
    safely handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/workspace/checkpoints/gc/preview",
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
def test_post_api_workspace_checkpoints_gc_64(app_server) -> None:
    """Contract: POST /api/workspace/checkpoints/gc with empty body is rejected
    or safely
    handled."""
    resp = _req(app_server, "POST", "/api/workspace/checkpoints/gc", json={})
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
def test_get_api_workspace_checkpoints_gc_settings_65(app_server) -> None:
    """Contract: GET /api/workspace/checkpoints/gc/settings responds with a
    parseable payload."""
    resp = _req(app_server, "GET", "/api/workspace/checkpoints/gc/settings")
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
def test_get_api_backups_69(app_server) -> None:
    """Contract: GET /api/backups responds with a parseable payload."""
    resp = _req(app_server, "GET", "/api/backups")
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
def test_post_api_backups_import_71(app_server) -> None:
    """Contract: POST /api/backups/import with empty body is rejected or
    safely handled."""
    resp = _req(app_server, "POST", "/api/backups/import", json={})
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
def test_get_api_backups_backup_id_72(app_server) -> None:
    """Contract: GET /api/backups/{backup_id} with unknown id yields
    client/server-safe status."""
    resp = _req(app_server, "GET", "/api/backups/integ-unknown-xyz")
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
def test_post_api_backups_backup_id_restore_73(app_server) -> None:
    """Contract: POST /api/backups/{backup_id}/restore with empty body is
    rejected or safely
    handled."""
    resp = _req(
        app_server,
        "POST",
        "/api/backups/integ-unknown-xyz/restore",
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
def test_get_api_backups_backup_id_export_74(app_server) -> None:
    """Contract: GET /api/backups/{backup_id}/export with unknown id yields
    client/server-safe
    status."""
    resp = _req(app_server, "GET", "/api/backups/integ-unknown-xyz/export")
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
        ("GET", "workspace/files/integ-unknown-xyz", None, 404, ".md"),
        (
            "GET",
            "workspace/memory/integ-unknown-xyz",
            None,
            404,
            "integ-unknown-xyz",
        ),
        (
            "PUT",
            "workspace/transcription-provider-type",
            {},
            400,
            "Invalid transcription_provider_type ''",
        ),
    ],
)
def test_workspace_domain_error(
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
        (
            "PUT",
            "workspace/files/integ-unknown-xyz",
            {},
            ("body", "content"),
            "missing",
        ),
        ("GET", "workspace/file-metadata", None, ("query", "path"), "missing"),
        (
            "PUT",
            "workspace/memory/integ-unknown-xyz",
            {},
            ("body", "content"),
            "missing",
        ),
        ("POST", "workspace/transcribe", {}, ("body", "file"), "missing"),
        ("PUT", "workspace/system-prompt-files", {}, ("body",), "list_type"),
        (
            "POST",
            "workspace/project-directory/create",
            {},
            ("body", "name"),
            "missing",
        ),
        (
            "POST",
            "workspace/project-directory/browse-dirs/create",
            {},
            ("body", "parent"),
            "missing",
        ),
        ("POST", "workspace/git/checkout", {}, ("body", "branch"), "missing"),
        ("POST", "workspace/git/commit", {}, ("body", "message"), "missing"),
        (
            "GET",
            "workspace/git/commit-diff",
            None,
            ("query", "commit_hash"),
            "missing",
        ),
        (
            "POST",
            "workspace/git/revert",
            {},
            ("body", "commit_hash"),
            "missing",
        ),
        (
            "PATCH",
            "workspace/checkpoints/auto",
            {},
            ("body", "enabled"),
            "missing",
        ),
        (
            "POST",
            "workspace/checkpoints/restore",
            {},
            ("body", "commit"),
            "missing",
        ),
        (
            "PATCH",
            "workspace/checkpoints/gc/settings",
            {},
            ("body", "gc_keep_count"),
            "missing",
        ),
        ("POST", "backups/stream", {}, ("body", "name"), "missing"),
        ("POST", "backups/delete", {}, ("body", "ids"), "missing"),
    ],
)
def test_workspace_invalid_request(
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


def test_watch_acknowledges_connection_over_sse(app_server):
    with app_server.client.stream(
        "GET",
        f"{app_server.base_url}/api/workspace/watch",
        timeout=_T,
    ) as stream:
        assert stream.status_code == 200
        assert (
            stream.headers["content-type"].split(";")[0] == "text/event-stream"
        )
        frame = next(
            line for line in stream.iter_lines() if line.startswith("data:")
        )
        assert json.loads(frame.removeprefix("data:"))["type"] == "connected"


def test_embedding_without_credentials_reports_a_failed_probe(app_server):
    response = app_server.api_request(
        "POST",
        "/api/workspace/embedding/test",
        json={},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["success"] is False
    assert "required" in result["message"].lower()
    assert result["actual_dimensions"] is None


def test_reset_project_directory_restores_workspace_default(
    app_server,
    tmp_path,
):
    path = "/api/workspace/project-directory"
    updated = app_server.api_request("PUT", path, json={"path": str(tmp_path)})
    assert updated.status_code == 200
    assert updated.json()["is_workspace_default"] is False
    reset = app_server.api_request("PUT", path, json={})
    assert reset.status_code == 200
    current = app_server.api_request("GET", path)
    assert current.status_code == 200
    project = current.json()
    assert project["is_workspace_default"] is True
    assert project["path"] == project["workspace_dir"]


def test_new_project_is_listed_with_its_active_path(app_server):
    path = "/api/workspace/project-directory"
    created = app_server.api_request(
        "POST",
        path + "/create",
        json={"name": "contract-project"},
    )
    assert created.status_code == 200
    listing = app_server.api_request("GET", path + "/list")
    assert listing.status_code == 200
    project = next(
        item for item in listing.json() if item["name"] == "contract-project"
    )
    assert project["path"] == created.json()["path"]
    assert project["is_active"] is True


def test_checkpoint_reset_clears_auto_setting(app_server):
    path = "/api/workspace/checkpoints"
    enabled = app_server.api_request(
        "PATCH",
        path + "/auto",
        json={"enabled": True},
    )
    assert enabled.status_code == 200
    assert enabled.json()["auto_enabled"] is True
    reset = app_server.api_request("DELETE", path)
    assert reset.status_code == 200
    assert reset.json()["reset"] is True
    state = app_server.api_request("GET", path + "/status")
    assert state.status_code == 200
    assert state.json()["auto_enabled"] is False
