# -*- coding: utf-8 -*-
"""
Deep session management flows for coverage boost (Plan B).

Targets: Chat Console & Session (7,977 uncovered lines) — sessions page
filter/sort/edit/archive flows.

Run: pytest tests/test_cov_sessions_deep.py -v
"""

from __future__ import annotations

from uuid import uuid4

import pytest
from playwright.sync_api import expect

from pages.sessions_page import SessionsPage
from utils.helpers import log_test_step


@pytest.mark.ui_smoke
def test_session_controls_wait_for_delayed_rows(mock_api):
    """Exercise actual controls with isolated, delayed API responses."""
    mock_api.route(
        "**/api/auth/status",
        lambda route: route.fulfill(
            json={"enabled": False}, content_type="application/json"
        ),
    )
    mock_api.route(
        "**/api/chats/groups*",
        lambda route: route.fulfill(json=[], content_type="application/json"),
    )
    mock_api.add_init_script("""
        const originalFetch = window.fetch;
        window.fetch = async (...args) => {
            if (String(args[0]).endsWith('/api/chats')) {
                await new Promise(resolve => setTimeout(resolve, 300));
            }
            return originalFetch(...args);
        };
    """)
    sessions = SessionsPage(mock_api)
    sessions.open()
    rows = mock_api.locator(sessions.SESSION_ROW)
    expect(rows).to_have_count(2)
    sessions.filter_by_channel("console")
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text("Test Session 1")
    sessions.reset_filter()
    expect(rows).to_have_count(2)
    sessions.sort_by_column("CreatedAt")
    expect(
        mock_api.get_by_role("columnheader", name="CreatedAt")
    ).to_have_attribute("aria-sort", "ascending")
    sessions.click_edit("session-1")
    expect(mock_api.get_by_role("dialog")).to_be_visible()


@pytest.mark.integration
@pytest.mark.p1
@pytest.mark.sessions
class TestSessionsDeep:
    """
    COV-SS-001: Sessions list filter/sort/edit flows.

    Coverage: session list API, drawer edit, filter/sort logic.
    """

    @pytest.mark.test_id("COV-SS-001")
    def test_sessions_filter_sort_edit(
        self, sessions_page: SessionsPage, api_context
    ):
        user_id = f"e2e_cov_sessions_{uuid4().hex}"
        created = []
        try:
            log_test_step("1. Create three owned sessions")
            for index, channel in enumerate(
                ("console", "dingtalk", "console")
            ):
                response = api_context.post(
                    "/api/chats",
                    data={
                        "name": f"{user_id}_{index}",
                        "session_id": f"{user_id}_{index}",
                        "user_id": user_id,
                        "channel": channel,
                        "meta": {},
                    },
                )
                assert response.ok, response.text()
                created.append(response.json())
            sessions_page.open()
            sessions_page.filter_by_user_id(user_id)
            rows = sessions_page.page.locator(sessions_page.SESSION_ROW)
            expect(rows).to_have_count(3)

            log_test_step("2. Filter by channel console")
            sessions_page.filter_by_channel("console")
            expect(rows).to_have_count(2)
            assert set(sessions_page.get_page_row_ids()) == {
                chat["id"] for chat in created if chat["channel"] == "console"
            }

            log_test_step("3. Reset filters and retain owned rows")
            sessions_page.reset_filter()
            expect(
                sessions_page.page.locator(sessions_page.FILTER_USER_ID_INPUT)
            ).to_have_value("")
            sessions_page.filter_by_user_id(user_id)
            expect(rows).to_have_count(3)

            log_test_step("4. Verify creation-time sorting")
            sessions_page.sort_by_column("CreatedAt")
            expect(
                sessions_page.page.get_by_role(
                    "columnheader", name="CreatedAt", exact=True
                )
            ).to_have_attribute("aria-sort", "ascending")
            assert sessions_page.get_page_row_ids() == [
                chat["id"]
                for chat in sorted(
                    created, key=lambda chat: chat["created_at"]
                )
            ]

            log_test_step("5. Open and close the owned session's editor")
            sessions_page.click_edit(created[0]["id"])
            expect(sessions_page.page.get_by_role("dialog")).to_be_visible()
            sessions_page.page.keyboard.press("Escape")
            sessions_page.wait_for_drawer_close()
        finally:
            for chat in created:
                response = api_context.delete(f"/api/chats/{chat['id']}")
                assert response.ok or response.status == 404, response.text()
