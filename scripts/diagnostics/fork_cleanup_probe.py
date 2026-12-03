# -*- coding: utf-8 -*-
"""Inject a failure while the existing fork child is active."""
# pylint: disable=protected-access

import json
import time

import pytest


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    if item.name != "test_spawn_subagent_with_fork_worktree":
        yield
        return
    app = item.funcargs["app_server"]
    original = app.api_request
    injected = False

    def request(method, path, *args, **kwargs):
        nonlocal injected
        response = original(method, path, *args, **kwargs)
        if method == "GET" and "/console/chat/task/" in path and not injected:
            injected = True
            registry = (
                item.funcargs["git_repo"] / ".qwenpaw/fork_registry.json"
            )
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                if (
                    registry.exists()
                    and json.loads(registry.read_text())["forks"]
                ):
                    break
                time.sleep(0.01)
            assert registry.exists(), "fork never started before injection"
            raise AssertionError("round3 injected failure after submission")
        return response

    app.api_request = request
    module = item.module
    original_stream = module.MockLLMHandler._stream_text

    def delayed_stream(handler, text):
        time.sleep(2)
        return original_stream(handler, text)

    module.MockLLMHandler._stream_text = delayed_stream
    try:
        yield
    finally:
        app.api_request = original
        module.MockLLMHandler._stream_text = original_stream
