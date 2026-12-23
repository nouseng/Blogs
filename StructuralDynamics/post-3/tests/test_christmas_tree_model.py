"""Tests for the ChristmasTree Modelica package, modal physics, and seismic results."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

import make_figures as mf

BLOG_DIR = Path(__file__).resolve().parents[1]
PKG_DIR = BLOG_DIR / "ChristmasTree"
REPO_ROOT = BLOG_DIR.parents[1]
MAT_PATH = REPO_ROOT / "build" / "christmas_tree" / "ChristmasTreeSeismic_res.mat"


def _tapered_shear_props(
    n_storeys: int,
    height: float = 18.0,
    total_mass: float = 7500.0,
    base_ga: float = 2.687877e6,
    diameter_taper: float = 0.25,
    exponent: float = 2.0,
    tip_mass_ratio: float = 0.08,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    dh = height / n_storeys
    z_mid = (np.arange(n_storeys) + 0.5) * dh
    weights = (1.0 - (1.0 - tip_mass_ratio) * (z_mid / height)) ** 2
    masses = total_mass * weights / np.sum(weights)
    stiffness = (base_ga / dh) * (1.0 - (1.0 - diameter_taper) * (z_mid / height)) ** exponent

    k_mat = np.zeros((n_storeys, n_storeys))
    for i in range(n_storeys):
        k_mat[i, i] = stiffness[i] + (stiffness[i + 1] if i + 1 < n_storeys else 0.0)
        if i + 1 < n_storeys:
            k_mat[i, i + 1] = -stiffness[i + 1]
            k_mat[i + 1, i] = -stiffness[i + 1]

    eigvals = np.linalg.eigvals(np.linalg.solve(np.diag(masses), k_mat)).real
    omega1 = float(np.sqrt(np.min(eigvals)))
    period1 = 2.0 * np.pi / omega1
    return masses, stiffness, k_mat, period1


def test_tapered_mass_and_stiffness_convergence() -> None:
    """12-tier tapered ShearFrame preserves 7.5 t mass, T1 = 0.825 s, and mesh convergence."""
    masses, stiffness, _, t1_12 = _tapered_shear_props(12)
    _, _, _, t1_24 = _tapered_shear_props(24)

    assert abs(float(np.sum(masses)) - 7500.0) < 1e-6, (
        f"Expected total mass 7500 kg, got {np.sum(masses):.2f} kg"
    )
    assert stiffness[0] > stiffness[-1] > 0.0, (
        f"Expected positive tapering stiffness, got base={stiffness[0]:.1f}, tip={stiffness[-1]:.1f}"
    )
    assert abs(stiffness[0] / 1e6 - 1.68) < 0.02, (
        f"Expected base stiffness near 1.68 MN/m, got {stiffness[0]/1e6:.3f} MN/m"
    )
    assert abs(stiffness[-1] / 1e6 - 0.14) < 0.02, (
        f"Expected tip stiffness near 0.14 MN/m, got {stiffness[-1]/1e6:.3f} MN/m"
    )
    assert abs(t1_12 - 0.825) < 1e-3, f"Expected 12-tier fixed-base T1 = 0.825 s, got {t1_12:.4f} s"
    assert abs(t1_24 - t1_12) / t1_12 < 0.05, (
        f"Expected <5% period shift from n=12 ({t1_12:.4f} s) to n=24 ({t1_24:.4f} s)"
    )


def test_coupled_rocking_period_and_modal_mass() -> None:
    """Compliant 42 MNm/rad plaza stand lengthens T1 to 1.005 s with 1,501 kg modal mass."""
    n_storeys = 12
    height = 18.0
    dh = height / n_storeys
    z_floor = (np.arange(n_storeys) + 1.0) * dh
    masses, _, k_ss, _ = _tapered_shear_props(n_storeys)

    i_22 = masses * (4.0**2 + 0.2**2) / 12.0
    m_c = np.zeros((n_storeys + 1, n_storeys + 1))
    m_c[:n_storeys, :n_storeys] = np.diag(masses)
    m_c[:n_storeys, n_storeys] = masses * z_floor
    m_c[n_storeys, :n_storeys] = masses * z_floor
    m_c[n_storeys, n_storeys] = float(np.sum(masses * z_floor**2 + i_22))

    k_grav = float(np.sum(masses * 9.81 * z_floor))
    k_c = np.zeros((n_storeys + 1, n_storeys + 1))
    k_c[:n_storeys, :n_storeys] = k_ss
    k_c[n_storeys, n_storeys] = 4.2e7 - k_grav

    eigvals, eigvecs = np.linalg.eig(np.linalg.solve(m_c, k_c))
    idx = int(np.argmin(eigvals.real))
    omega1 = float(np.sqrt(eigvals[idx].real))
    t1_coupled = 2.0 * np.pi / omega1

    phi = eigvecs[:, idx].real
    top_disp = phi[n_storeys - 1] + height * phi[n_storeys]
    phi_norm = phi / top_disp
    m1_eff = float(phi_norm @ m_c @ phi_norm)

    assert abs(t1_coupled - 1.0054) < 2e-3, (
        f"Expected coupled rocking-shear T1 = 1.0054 s, got {t1_coupled:.4f} s"
    )
    assert abs(m1_eff - 1501.3) < 5.0, (
        f"Expected coupled first-mode modal mass 1501.3 kg, got {m1_eff:.1f} kg"
    )


def test_modelica_package_structure_and_order_integrity() -> None:
    """ChristmasTree package.mo and package.order satisfy MLS section 13.4 rules."""
    pkg_mo = (PKG_DIR / "package.mo").read_text(encoding="utf-8")
    order_entries = [
        line.strip()
        for line in (PKG_DIR / "package.order").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    mo_files = sorted(p.stem for p in PKG_DIR.glob("*.mo") if p.stem != "package")

    assert 'Modelica(version = "4.1.0")' in pkg_mo, (
        "Expected Modelica 4.1.0 in ChristmasTree/package.mo uses annotation"
    )
    assert 'StructuralDynamics(version = "1.0.0")' in pkg_mo, (
        "Expected StructuralDynamics 1.0.0 in ChristmasTree/package.mo uses annotation"
    )
    assert sorted(order_entries) == mo_files, (
        f"package.order {order_entries} does not match .mo files {mo_files}"
    )

    model_src = (PKG_DIR / "ChristmasTreeSeismic.mo").read_text(encoding="utf-8")
    assert model_src.lstrip().startswith("within ChristmasTree;"), (
        "Expected 'within ChristmasTree;' header in ChristmasTree/ChristmasTreeSeismic.mo"
    )


def test_simulation_overturning_vs_ornament_mtmd_survival() -> None:
    """OpenModelica El Centro result shows bare tree overturning and MTMD tree surviving."""
    if not MAT_PATH.exists():
        pytest.skip(f"Simulation result not found at {MAT_PATH}")

    data = mf.load_mat_results(MAT_PATH)
    peak_tilt_bare = float(np.max(np.abs(data["phi_no"])))
    final_tilt_bare = float(abs(data["phi_no"][-1]))
    peak_tilt_mtmd = float(np.max(np.abs(data["phi_tmd"])))
    peak_moment_mtmd_knm = float(np.max(np.abs(data["moment_tmd"]))) / 1000.0

    assert final_tilt_bare > 75.0, (
        f"Expected bare tree to overturn past 75 deg, got final tilt {final_tilt_bare:.2f} deg"
    )
    assert peak_tilt_bare > 80.0, (
        f"Expected bare tree peak tilt > 80 deg, got {peak_tilt_bare:.2f} deg"
    )
    assert peak_tilt_mtmd < 0.30, (
        f"Expected ornament-MTMD tree to stay upright (<0.30 deg), got {peak_tilt_mtmd:.3f} deg"
    )
    assert peak_moment_mtmd_knm < 185.0, (
        f"Expected MTMD peak base moment below 185 kN·m uplift limit, got {peak_moment_mtmd_knm:.1f} kN·m"
    )
