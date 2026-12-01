# -*- coding: utf-8 -*-
"""Keep the browser runner's home-directory exception narrowly scoped."""

import importlib.util
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("marked,in_reports", [(False, True), (True, False)])
def test_home_sandbox_requires_marker_and_report_directory(
    tmp_path,
    monkeypatch,
    marked,
    in_reports,
):
    config = _config(tmp_path, monkeypatch)
    root = tmp_path / ("reports" if in_reports else "real-data") / "sandbox"
    root.mkdir(parents=True)
    if marked:
        (root / ".backup-restore-e2e").touch()
    monkeypatch.setenv("QWENPAW_BACKUP_E2E_ROOT", str(root))
    monkeypatch.setenv("QWENPAW_WORKING_DIR", str(root / "working"))
    with pytest.raises(RuntimeError, match="inside the user"):
        _ = config.working_dir


def test_explicit_marked_report_sandbox_is_allowed(tmp_path, monkeypatch):
    config = _config(tmp_path, monkeypatch)
    root = tmp_path / "reports" / "sandbox"
    root.mkdir(parents=True)
    (root / ".backup-restore-e2e").touch()
    monkeypatch.setenv("QWENPAW_BACKUP_E2E_ROOT", str(root))
    monkeypatch.setenv("QWENPAW_WORKING_DIR", str(root / "working"))
    assert config.working_dir == root / "working"
    monkeypatch.setenv("QWENPAW_WORKING_DIR", str(tmp_path / ".qwenpaw"))
    with pytest.raises(RuntimeError, match="inside the user"):
        _ = config.working_dir


def _config(tmp_path, monkeypatch):
    path = Path(__file__).resolve().parents[2] / "e2e/config/settings.py"
    spec = importlib.util.spec_from_file_location("backup_e2e_settings", path)
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(
        module.config.paths,
        "reports_dir",
        tmp_path / "reports",
    )
    return module.config
