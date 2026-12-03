# -*- coding: utf-8 -*-
"""Measure native worker-thread boundaries without changing their results."""

import functools
import json
import os
import threading
import time
from pathlib import Path


_originals = {}
_captures = []
_witnesses = {}
_lock = threading.Lock()


def pytest_sessionstart(session):
    """Install temporary observation around the actual production helpers."""
    del session
    from qwenpaw.plugins import python_backend

    for name in ("_capture_host_module_facts", "_host_file_witness"):
        original = getattr(python_backend, name)
        _originals[name] = original
        setattr(python_backend, name, _observe(name, original))


def _observe(name, original):
    @functools.wraps(original)
    def measured(*args, **kwargs):
        node = os.environ.get("PYTEST_CURRENT_TEST", "collection")
        started = time.perf_counter()
        try:
            return original(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - started
            with _lock:
                if name == "_capture_host_module_facts":
                    _captures.append(
                        {
                            "node": node,
                            "thread": threading.get_ident(),
                            "loaded_modules": len(args[1]),
                            "wall_seconds": elapsed,
                        },
                    )
                else:
                    row = _witnesses.setdefault(
                        node,
                        {"calls": 0, "wall_seconds": 0.0},
                    )
                    row["calls"] += 1
                    row["wall_seconds"] += elapsed

    return measured


def pytest_sessionfinish(session, exitstatus):
    """Restore helpers and retain evidence even after a failed test."""
    del session, exitstatus
    from qwenpaw.plugins import python_backend

    for name, original in _originals.items():
        setattr(python_backend, name, original)
    output = Path(os.environ["QWENPAW_TEST_ARTIFACT_DIR"])
    (output / "host-observation.json").write_text(
        json.dumps(
            {
                "captures": _captures,
                "witnesses": _witnesses,
                "note": "Nested boundary durations must not be summed.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
