"""Tests for ChristmasTreeSeismic figure generation."""

from __future__ import annotations

from pathlib import Path

import pytest

import make_figures as mf

REPO_ROOT = Path(__file__).resolve().parents[3]
MAT_PATH = REPO_ROOT / "build" / "christmas_tree" / "ChristmasTreeSeismic_res.mat"


def test_make_response_figure_writes_valid_png(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """make_response_figure writes a non-empty PNG from OpenModelica simulation results."""
    if not MAT_PATH.exists():
        pytest.skip(f"Simulation result not found at {MAT_PATH}")

    monkeypatch.setattr(mf, "OUT_DIR", tmp_path)
    data = mf.load_mat_results(MAT_PATH)
    out_png = mf.make_response_figure(data)

    assert out_png.exists(), f"Expected output figure at {out_png}"
    raw = out_png.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", "Generated file does not have a valid PNG header"
    assert len(raw) > 20_000, f"Expected non-trivial PNG (>20 KB), got {len(raw)} bytes"


def test_make_parameters_figure_writes_valid_png(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """make_parameters_figure writes a non-empty PNG from exact tree parameters."""
    monkeypatch.setattr(mf, "OUT_DIR", tmp_path)
    monkeypatch.setattr(mf, "FIG_DIR", tmp_path / "figures")
    (tmp_path / "figures").mkdir()
    out_png = mf.make_parameters_figure()

    assert out_png.exists(), f"Expected output figure at {out_png}"
    raw = out_png.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", "Generated file does not have a valid PNG header"
    assert len(raw) > 20_000, f"Expected non-trivial PNG (>20 KB), got {len(raw)} bytes"
