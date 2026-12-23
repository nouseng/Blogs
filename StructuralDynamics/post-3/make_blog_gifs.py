"""Generate two clean GIFs for the blog:
1. figures/eureka_2024_m70_record.gif: Real Dec 5, 2024 M 7.0 Eureka NP.1581 seismogram animation.
2. figures/fallen_tree_animation.gif: Clean cropped OMEdit 3D overturning vs. survival animation.
"""

from pathlib import Path
import subprocess
import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
from matplotlib import animation
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BLOG_DIR = ROOT / "blogs" / "christmas_tree"
FIG_DIR = BLOG_DIR / "figures"
BUILD_DIR = ROOT / "build" / "christmas_tree"
CSV_PATH = BLOG_DIR / "data" / "eureka_2024_m70_np1581.csv"
OMEDIT_MP4 = BLOG_DIR / "animation.mp4"

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
matplotlib.rcParams["animation.ffmpeg_path"] = FFMPEG

# Canonical blog figure palette
GROUND = "#ffffff"
INK = "#1a1a1a"
CAPTION = "#5a5a5a"
BORDER = "#d8d2c8"
GRID_COL = "#e5e7eb"
HERO = "#4a7fb5"
BASELINE = "#64748b"
AMBER_DARK = "#b45309"

plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"]})


def encode_palette_gif(tmp_mp4: Path, out_gif: Path, width: int, fps: int) -> None:
    palette = BUILD_DIR / f"{out_gif.stem}_palette.png"
    vf = f"fps={fps},scale={width}:-1:flags=lanczos"
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", str(tmp_mp4),
         "-vf", f"{vf},palettegen=stats_mode=diff", str(palette)],
        check=True,
    )
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", str(tmp_mp4), "-i", str(palette),
         "-lavfi", f"{vf} [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=3",
         str(out_gif)],
        check=True,
    )


def build_eureka_seismogram_gif() -> Path:
    data = np.loadtxt(CSV_PATH, delimiter=",", skiprows=1)
    t = data[:, 0]
    hne = data[:, 1]  # East, PGA 4.784 m/s^2 (0.488 g)
    hnn = data[:, 2]  # North, PGA 1.345 m/s^2 (0.137 g)

    # Decimate 200 Hz -> 50 Hz for fast, clean plotting while keeping exact peaks
    step = 4
    t_d, hne_d, hnn_d = t[::step], hne[::step], hnn[::step]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, sharex=True, figsize=(10.4, 5.2), dpi=100, facecolor=GROUND,
        gridspec_kw={"hspace": 0.28},
    )
    fig.subplots_adjust(left=0.09, right=0.97, top=0.83, bottom=0.12)

    fig.text(
        0.09, 0.945,
        "December 5, 2024 M 7.0 Offshore Cape Mendocino Earthquake (nc75095651)",
        fontsize=12.5, fontweight="bold", color=INK, va="top",
    )
    fig.text(
        0.09, 0.895,
        "Station NP.1581 (South Bay School, Eureka, CA — 7.3 km from Sequoia Park Zoo)  |  NCEDC 200 Hz",
        fontsize=9.3, color=CAPTION, va="top",
    )

    for ax, sig, col, label, ylim in [
        (ax1, hne_d, HERO, "HNE (East) — peak 4.78 m/s² (0.49 g)", (-5.6, 5.6)),
        (ax2, hnn_d, BASELINE, "HNN (North) — peak 1.35 m/s² (0.14 g)", (-2.2, 2.2)),
    ]:
        ax.set_facecolor(GROUND)
        ax.plot(t_d, sig, color="#e2e8f0", lw=0.9)
        ax.set_xlim(0.0, 30.0)
        ax.set_ylim(*ylim)
        ax.set_ylabel("Acc. [m/s²]", fontsize=9.5, color=INK)
        ax.grid(color=GRID_COL, lw=0.65)
        ax.tick_params(colors=INK, labelsize=8.8)
        for sp in ax.spines.values():
            sp.set_edgecolor("#333333")
            sp.set_linewidth(0.8)

    line_e, = ax1.plot([], [], color=HERO, lw=1.25, label="HNE (East) — peak 4.78 m/s² (0.49 g)")
    line_n, = ax2.plot([], [], color=BASELINE, lw=1.25, label="HNN (North) — peak 1.35 m/s² (0.14 g)")
    cur1 = ax1.axvline(0.0, color=AMBER_DARK, lw=1.1, ls="--")
    cur2 = ax2.axvline(0.0, color=AMBER_DARK, lw=1.1, ls="--")
    ax1.legend(frameon=False, loc="upper right", fontsize=9.0)
    ax2.legend(frameon=False, loc="upper right", fontsize=9.0)
    ax2.set_xlabel("Time [s] (from 2024-12-05 18:44:25 UTC)", fontsize=9.5, color=INK)

    n_sweep = 96
    n_hold = 14
    times = np.linspace(0.0, 30.0, n_sweep)

    def update(k: int):
        ti = times[min(k, n_sweep - 1)]
        sub = t_d <= ti
        line_e.set_data(t_d[sub], hne_d[sub])
        line_n.set_data(t_d[sub], hnn_d[sub])
        cur1.set_xdata([ti, ti])
        cur2.set_xdata([ti, ti])
        return line_e, line_n, cur1, cur2

    update(n_sweep - 1)
    fig.savefig(BUILD_DIR / "preview_eureka.png", dpi=100, facecolor=GROUND)

    tmp_mp4 = BUILD_DIR / "eureka_tmp.mp4"
    anim = animation.FuncAnimation(fig, update, frames=n_sweep + n_hold, interval=83, blit=False)
    anim.save(str(tmp_mp4), writer=animation.FFMpegWriter(fps=12, codec="libx264", bitrate=2200))
    plt.close(fig)

    out_gif = FIG_DIR / "eureka_2024_m70_record.gif"
    encode_palette_gif(tmp_mp4, out_gif, width=960, fps=12)
    return out_gif


def build_fallen_tree_gif() -> Path:
    W, H = 900, 666
    duration = 12.23
    n_vid = 132
    n_hold = 18
    src_fps = n_vid / duration
    cmd = [
        FFMPEG, "-v", "error", "-i", str(OMEDIT_MP4),
        "-vf", f"fps={src_fps:.4f},crop={W}:{H}:270:104",
        "-frames:v", str(n_vid),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, dtype=np.uint8)
    actual = len(arr) // (H * W * 3)
    frames = arr[: actual * H * W * 3].reshape((actual, H, W, 3))

    fig, ax = plt.subplots(figsize=(9.6, 7.1), dpi=100, facecolor=GROUND)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.97, bottom=0.03)
    im = ax.imshow(frames[0])
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_edgecolor(BORDER)
        sp.set_linewidth(1.0)
    ax.text(0.24, 0.03, "Without ornament TMDs", transform=ax.transAxes,
            ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=BASELINE)
    ax.text(0.75, 0.03, "With ornament TMDs", transform=ax.transAxes,
            ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=HERO)
    t_txt = ax.text(0.97, 0.96, "t = 0.0 s", transform=ax.transAxes,
                    ha="right", va="top", fontsize=11.0, color=CAPTION)

    def update(k: int):
        vk = min(k, actual - 1)
        ti = (vk / max(1, actual - 1)) * duration
        im.set_data(frames[vk])
        t_txt.set_text(f"t = {ti:4.1f} s")
        return im, t_txt

    tmp_mp4 = BUILD_DIR / "fallen_tree_tmp.mp4"
    anim = animation.FuncAnimation(fig, update, frames=actual + n_hold, interval=83, blit=False)
    anim.save(str(tmp_mp4), writer=animation.FFMpegWriter(fps=12, codec="libx264", bitrate=2800))
    plt.close(fig)

    out_gif = FIG_DIR / "fallen_tree_animation.gif"
    encode_palette_gif(tmp_mp4, out_gif, width=900, fps=12)
    return out_gif


if __name__ == "__main__":
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    g1 = build_eureka_seismogram_gif()
    g2 = build_fallen_tree_gif()
    print(f"Wrote {g1} ({g1.stat().st_size/1024:.1f} KB) and {g2} ({g2.stat().st_size/1024:.1f} KB)")
