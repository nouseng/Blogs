"""Generate clean engineering figures for ChristmasTreeSeismic under El Centro 1940."""

from pathlib import Path
import numpy as np
import scipy.io
import scipy.linalg
import matplotlib.pyplot as plt

MAT_PATH = Path("build/christmas_tree/ChristmasTreeSeismic_res.mat")
OUT_DIR = Path("blogs/christmas_tree")
FIG_DIR = OUT_DIR / "figures"

# Canonical blog figure palette
GROUND = "#ffffff"
INK = "#1a1a1a"
CAPTION = "#5a5a5a"
GRID_COLOR = "#d8d2c8"
HERO = "#4a7fb5"
BASELINE = "#64748b"
AMBER_DARK = "#b45309"
AMBER_MID = "#d97706"

plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.85


def load_mat_results(path: Path) -> dict[str, np.ndarray]:
    mat = scipy.io.loadmat(path, chars_as_strings=False)
    names = ["".join(c).rstrip("\x00 ") for c in mat["name"].T]
    name_to_idx = {n: i for i, n in enumerate(names)}
    dinfo = mat["dataInfo"]
    d1, d2 = mat["data_1"], mat["data_2"]

    def get(var: str) -> np.ndarray:
        idx = name_to_idx[var]
        table, row = int(dinfo[0, idx]), int(dinfo[1, idx])
        arr = d1[abs(row) - 1] if table == 1 else d2[abs(row) - 1]
        return -arr if row < 0 else arr

    return {
        "time": get("time"),
        "phi_no": np.degrees(get("baseRotationWithoutTMD")),
        "phi_tmd": np.degrees(get("baseRotationWithTMD")),
        "top_no": get("topSwayWithoutTMD"),
        "top_tmd": get("topSwayWithTMD"),
        "moment_tmd": get("overturningMomentWithTMD"),
        "stroke": get("maxOrnamentStroke"),
    }


def make_response_figure(data: dict[str, np.ndarray]) -> Path:
    t = data["time"]
    mask = t <= 20.0
    t_p = t[mask]
    phi_no = data["phi_no"][mask]
    phi_tmd = data["phi_tmd"][mask]
    moment_tmd = data["moment_tmd"][mask] / 1000.0
    stroke = data["stroke"][mask] * 1000.0

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, sharex=True, figsize=(9.6, 7.6), dpi=180, facecolor=GROUND,
        gridspec_kw={"hspace": 0.34},
    )

    # Panel 1: Base tilt angle (overturning vs upright)
    ax1.plot(
        t_p, phi_no, color=BASELINE, lw=1.2, ls="--",
        label=f"Base tilt without ornament TMDs (overturns to {abs(phi_no[-1]):.1f}°)",
    )
    ax1.plot(
        t_p, phi_tmd, color=HERO, lw=1.5,
        label=f"Base tilt with ornament TMDs (peak {np.max(np.abs(phi_tmd)):.2f}°)",
    )
    ax1.set_ylabel("Base tilt [deg]", fontsize=10, color=INK)
    ax1.set_ylim(-10, 100)
    ax1.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2, fontsize=9.2)

    # Panel 2: Overturning moment of the surviving MTMD tree vs stand uplift limit
    ax2.axhline(185.0, color=AMBER_MID, lw=1.0, ls=":", label="Stand uplift limit (±185 kN·m)")
    ax2.axhline(-185.0, color=AMBER_MID, lw=1.0, ls=":")
    ax2.plot(
        t_p, moment_tmd, color=HERO, lw=1.35,
        label=f"Base moment with ornament TMDs (peak {np.max(np.abs(moment_tmd)):.1f} kN·m)",
    )
    ax2.set_ylabel("Base moment [kN·m]", fontsize=10, color=INK)
    ax2.set_ylim(-230, 230)
    ax2.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2, fontsize=9.2)

    # Panel 3: Peak ornament TMD stroke
    ax3.plot(t_p, stroke, color=AMBER_DARK, lw=1.25, label="Maximum ornament TMD relative stroke (tiers 1-12)")
    ax3.set_ylabel("Ornament stroke [mm]", fontsize=10, color=INK)
    ax3.set_xlabel("Time [s] (El Centro 1940, 12-tier tapered ShearFrame on rocking stand)", fontsize=9.8, color=INK)
    ax3.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=1, fontsize=9.2)

    for ax in (ax1, ax2, ax3):
        ax.set_facecolor(GROUND)
        ax.set_xlim(0, 20)
        ax.grid(color=GRID_COLOR, lw=0.6, alpha=0.65)
        ax.tick_params(colors=INK, labelsize=9.2)

    fig.subplots_adjust(left=0.10, right=0.97, top=0.94, bottom=0.08)
    out_png = OUT_DIR / "response.png"
    fig.savefig(out_png, dpi=180, facecolor=GROUND)
    if FIG_DIR.exists():
        fig.savefig(FIG_DIR / "response.png", dpi=180, facecolor=GROUND)
    plt.close(fig)
    return out_png


def compute_tree_parameters() -> dict[str, np.ndarray | float]:
    """Compute exact ShearFrame and TunedMassDamper parameter arrays from ChristmasTreeSeismic.mo."""
    n = 12
    tree_height = 18.0
    total_mass = 7500.0
    ga0 = 2.687877e6
    diameter_taper = 0.25
    stiffness_exp = 2.0
    tip_mass_ratio = 0.08
    k_theta = 4.2e7
    g = 9.80665

    dh = tree_height / n
    tiers = np.arange(1, n + 1)
    z_floor = tiers * dh
    z_mid = (tiers - 0.5) * dh
    mid_ratio = (tiers - 0.5) / n

    mass_weight = (1.0 - (1.0 - tip_mass_ratio) * mid_ratio) ** 2
    floor_mass = total_mass * mass_weight / np.sum(mass_weight)
    storey_stiffness = (ga0 / dh) * (1.0 - (1.0 - diameter_taper) * mid_ratio) ** stiffness_exp

    # Fixed-base shear matrix
    k_mat = np.zeros((n, n))
    for i in range(n):
        k_mat[i, i] += storey_stiffness[i]
        if i + 1 < n:
            k_mat[i, i] += storey_stiffness[i + 1]
            k_mat[i, i + 1] -= storey_stiffness[i + 1]
            k_mat[i + 1, i] -= storey_stiffness[i + 1]
    m_mat = np.diag(floor_mass)

    evals_fb, _ = scipy.linalg.eigh(k_mat, m_mat)
    t1_fixed = 2.0 * np.pi / np.sqrt(evals_fb[0])

    # Coupled rocking + shear eigenproblem including floor slab inertia I_22 and gravity P-Delta
    i_22 = floor_mass * (4.0**2 + 0.2**2) / 12.0
    m_c = np.zeros((n + 1, n + 1))
    m_c[:n, :n] = m_mat
    m_c[:n, n] = floor_mass * z_floor
    m_c[n, :n] = floor_mass * z_floor
    m_c[n, n] = float(np.sum(floor_mass * z_floor**2 + i_22))

    k_grav = float(np.sum(floor_mass * g * z_floor))
    k_c = np.zeros((n + 1, n + 1))
    k_c[:n, :n] = k_mat
    k_c[n, n] = k_theta - k_grav

    evals_c, evecs_c = scipy.linalg.eigh(k_c, m_c)
    f1_coupled = float(np.sqrt(evals_c[0]) / (2.0 * np.pi))
    t1_coupled = 1.0 / f1_coupled
    v1 = evecs_c[:, 0]
    phi_total = v1[:n] + z_floor * v1[n]
    if phi_total[-1] < 0:
        v1 = -v1
        phi_total = -phi_total
    scale = float(phi_total[-1])
    phi_norm = phi_total / scale
    v1_norm = v1 / scale
    rocking_share = float((z_floor[-1] * v1[n]) / scale)
    m1_modal = float(v1_norm @ m_c @ v1_norm)
    upper_half_share = float(np.sum(phi_norm[n // 2 :] ** 2) / np.sum(phi_norm**2))

    # Ornament MTMD parameters (distributed by branch circumference: more near base)
    tier_diameter = np.array([7.8 - 6.6 * (i - 1) / (n - 1) for i in range(1, n + 1)])
    tier_ornament_mass = (192.0 * 0.75) * tier_diameter / np.sum(tier_diameter)
    tuning_ratios = np.linspace(0.86, 1.04, n)
    f_tmd = tuning_ratios * 0.9946
    pendulum_length_cm = 100.0 * g / (2.0 * np.pi * f_tmd) ** 2

    return {
        "tiers": tiers,
        "z_floor": z_floor,
        "z_mid": z_mid,
        "floor_mass_t": floor_mass / 1000.0,
        "storey_stiffness_mn": storey_stiffness / 1e6,
        "tier_ornament_mass": tier_ornament_mass,
        "phi": phi_norm,
        "phi_sq_pct": 100.0 * (phi_norm**2) / np.sum(phi_norm**2),
        "tuning_ratios": tuning_ratios,
        "f_tmd": f_tmd,
        "pendulum_length_cm": pendulum_length_cm,
        "t1_fixed": float(t1_fixed),
        "t1_coupled": float(t1_coupled),
        "f1_coupled": f1_coupled,
        "m1_modal": m1_modal,
        "rocking_share": rocking_share,
        "upper_half_share": upper_half_share,
    }


def make_parameters_figure() -> Path:
    """Create a clean 2-panel engineering plot of ShearFrame and TunedMassDamper parameters."""
    p = compute_tree_parameters()
    z = p["z_floor"]
    mass_t = p["floor_mass_t"]
    stiff_mn = p["storey_stiffness_mn"]
    orn_mass = p["tier_ornament_mass"]
    ratios = p["tuning_ratios"]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, sharey=True, figsize=(9.6, 4.7), dpi=180, facecolor=GROUND,
        gridspec_kw={"wspace": 0.16},
    )

    # Panel 1: ShearFrame tapered storeyStiffness [MN/m] & floorMass [t] (shared 0-2.0 scale)
    ax1.plot(
        stiff_mn, z, color=HERO, lw=1.5, marker="o", ms=4.0,
        label="storeyStiffness [MN/m]",
    )
    ax1.plot(
        mass_t, z, color=BASELINE, lw=1.35, ls="--", marker="s", ms=3.6,
        label="floorMass [t] (sum 7.5 t)",
    )
    ax1.set_xlabel("Stiffness [MN/m]  /  Tier mass [t]", fontsize=9.4, color=INK)
    ax1.set_xlim(0.0, 2.0)
    ax1.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.15), ncol=1, fontsize=8.9)
    ax1.text(
        1.92, 16.9,
        "ShearFrame (12 tiers, Δh = 1.5 m)\n2% modal damping\nT₁ = 0.825 s (fixed), 1.01 s (rocking)",
        ha="right", va="top", fontsize=8.2, color=CAPTION, linespacing=1.4,
    )

    # Panel 2: TunedMassDamper[12] circumference-tapered ornament mass & staggered tuning ratio
    l1, = ax2.plot(
        orn_mass, z, color=HERO, lw=1.5, marker="o", ms=4.0,
        label="tierOrnamentMass [kg] (sum 144 kg)",
    )
    ax2.set_xlabel("Ornament ring mass per tier [kg]", fontsize=9.4, color=INK)
    ax2.set_xlim(0.0, 24.0)

    ax2_top = ax2.twiny()
    l2, = ax2_top.plot(
        ratios, z, color=AMBER_DARK, lw=1.4, ls="--", marker="s", ms=3.6,
        label="tuningRatio f_TMD / f₁ (0.86 to 1.04)",
    )
    ax2_top.axvline(1.00, color=AMBER_MID, lw=1.0, ls=":")
    ax2_top.set_xlabel("TMD tuning ratio f_TMD / f₁ [-]", fontsize=9.4, color=INK, labelpad=6)
    ax2_top.set_xlim(0.82, 1.08)
    ax2_top.tick_params(colors=INK, labelsize=8.9)

    ax2.legend(
        handles=[l1, l2], frameon=False, loc="lower center",
        bbox_to_anchor=(0.5, 1.15), ncol=1, fontsize=8.9,
    )
    ax2.text(
        0.8, 9.6,
        "192 × 0.75 kg baubles\nScaled by circumference\n6% damping, L = 34–23 cm",
        ha="left", va="center", fontsize=8.2, color=CAPTION, linespacing=1.4,
    )

    ax1.set_ylabel("Tree elevation z [m]", fontsize=9.6, color=INK)
    ax1.set_ylim(0.0, 19.0)
    ax1.set_yticks([0, 3, 6, 9, 12, 15, 18])

    for ax in (ax1, ax2):
        ax.set_facecolor(GROUND)
        ax.grid(color=GRID_COLOR, lw=0.6, alpha=0.65)
        ax.tick_params(colors=INK, labelsize=8.9)

    fig.subplots_adjust(left=0.075, right=0.98, top=0.77, bottom=0.13)
    out_png = OUT_DIR / "parameters.png"
    fig.savefig(out_png, dpi=180, facecolor=GROUND)
    if FIG_DIR.exists():
        fig.savefig(FIG_DIR / "parameters.png", dpi=180, facecolor=GROUND)
    plt.close(fig)
    return out_png


if __name__ == "__main__":
    params_png = make_parameters_figure()
    print(f"Wrote {params_png}")
    if MAT_PATH.exists():
        results = load_mat_results(MAT_PATH)
        png_path = make_response_figure(results)
        print(f"Wrote {png_path}")
