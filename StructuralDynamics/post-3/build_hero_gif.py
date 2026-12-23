"""Composite OMEdit animation.mp4, brasov_tree.jpg, and live tilt trace into a LinkedIn GIF."""

from pathlib import Path
import subprocess
import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
from matplotlib import animation
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import scipy.io

ROOT = Path(__file__).resolve().parents[2]
BLOG_DIR = ROOT / "blogs" / "christmas_tree"
BUILD_DIR = ROOT / "build" / "christmas_tree"
OMEDIT_MP4 = BLOG_DIR / "animation.mp4"
REAL_PHOTO = BLOG_DIR / "brasov_tree.jpg"
MAT_PATH = BUILD_DIR / "ChristmasTreeSeismic_res.mat"
TEMP_MP4 = BUILD_DIR / "hero_tmp.mp4"
OUT_GIF = BLOG_DIR / "christmas_tree_mtmd.gif"
OUT_PREVIEW = BUILD_DIR / "preview_hero.png"

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
matplotlib.rcParams["animation.ffmpeg_path"] = FFMPEG

# Canonical editorial palette
BG_WHITE = "#ffffff"
INK = "#1a1a1a"
INK_MUTED = "#5a5a5a"
BORDER = "#d8d2c8"
GRID_COL = "#e5e7eb"
COL_BASE = "#64748b"
COL_TMD = "#4a7fb5"
COL_CURSOR = "#b45309"

# Tight even-dimension crop around both trees in animation.mp4 (1458x868)
CROP_X, CROP_Y, CROP_W, CROP_H = 270, 104, 900, 666
VIDEO_DURATION = 12.23


def load_tilt_traces(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mat = scipy.io.loadmat(path, chars_as_strings=False)
    names = ["".join(c).rstrip("\x00 ") for c in mat["name"].T]
    idx = {n: i for i, n in enumerate(names)}
    dinfo, d1, d2 = mat["dataInfo"], mat["data_1"], mat["data_2"]

    def get(var: str) -> np.ndarray:
        i = idx[var]
        t, r = int(dinfo[0, i]), int(dinfo[1, i])
        arr = d1[abs(r) - 1] if t == 1 else d2[abs(r) - 1]
        return -arr if r < 0 else arr

    return (
        get("time"),
        np.degrees(get("baseRotationWithoutTMD")),
        np.degrees(get("baseRotationWithTMD")),
    )


def extract_omedit_frames(n_frames: int = 148) -> np.ndarray:
    src_fps = n_frames / VIDEO_DURATION
    vf = f"fps={src_fps:.4f},crop={CROP_W}:{CROP_H}:{CROP_X}:{CROP_Y}"
    cmd = [
        FFMPEG, "-v", "error",
        "-i", str(OMEDIT_MP4),
        "-vf", vf,
        "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, dtype=np.uint8)
    actual = len(arr) // (CROP_H * CROP_W * 3)
    return arr[: actual * CROP_H * CROP_W * 3].reshape((actual, CROP_H, CROP_W, 3))


def load_cropped_photo(path: Path) -> np.ndarray:
    """Crop brasov_tree.jpg cleanly centered on the illuminated Christmas tree."""
    img = Image.open(path).convert("RGB")
    w, h = img.size
    # Tree sits slightly right of center; crop a balanced portrait rectangle matching panel height
    crop_w = int(h * 0.90)
    cx = int(w * 0.56)
    x0 = max(0, min(w - crop_w, cx - crop_w // 2))
    cropped = img.crop((x0, 0, x0 + crop_w, h))
    cropped = cropped.resize((580, int(580 * h / crop_w)), Image.Resampling.LANCZOS)
    return np.asarray(cropped)


def main() -> None:
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    frames = extract_omedit_frames(n_frames=148)
    n_vid = len(frames)
    n_hold = 18  # ~1.5 s pause on final fallen frame before looping
    total_frames = n_vid + n_hold

    t_sim, phi_no, phi_tmd = load_tilt_traces(MAT_PATH)
    mask = t_sim <= VIDEO_DURATION
    t_w, phi_no_w, phi_tmd_w = t_sim[mask], phi_no[mask], phi_tmd[mask]

    photo = load_cropped_photo(REAL_PHOTO)

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"]})
    fig = plt.figure(figsize=(14.4, 8.1), dpi=100, facecolor=BG_WHITE)  # 1440x810

    gs = gridspec.GridSpec(
        2, 2, figure=fig,
        width_ratios=[0.50, 1.0],
        height_ratios=[2.25, 1.0],
        wspace=0.04, hspace=0.22,
        left=0.055, right=0.965, top=0.84, bottom=0.095,
    )

    ax_photo = fig.add_subplot(gs[0, 0])
    ax_anim = fig.add_subplot(gs[0, 1])
    ax_trace = fig.add_subplot(gs[1, :])

    # Editorial header
    fig.text(
        0.055, 0.955,
        "Can Christmas ornaments keep a giant tree from overturning?",
        fontsize=18.0, fontweight="bold", color=INK, va="top",
    )
    fig.text(
        0.055, 0.905,
        "18 m, 18 t tapered 12-tier ShearFrame on an uplift-limited rocking stand  |  El Centro 1940  |  OpenModelica + StructuralDynamics",
        fontsize=10.5, color=INK_MUTED, va="top",
    )

    # Static real tree photo panel
    ax_photo.imshow(photo)
    ax_photo.set_xticks([])
    ax_photo.set_yticks([])
    for sp in ax_photo.spines.values():
        sp.set_edgecolor(BORDER)
        sp.set_linewidth(1.0)
    ax_photo.set_xlabel("Piața Sfatului, Brașov (Wikimedia Commons, CC BY 3.0)", fontsize=8.8, color=INK_MUTED, labelpad=6)

    # 3D OMEdit animation panel
    im_anim = ax_anim.imshow(frames[0])
    ax_anim.set_xticks([])
    ax_anim.set_yticks([])
    for sp in ax_anim.spines.values():
        sp.set_edgecolor(BORDER)
        sp.set_linewidth(1.0)
    ax_anim.text(0.24, 0.04, "Without ornament TMDs", transform=ax_anim.transAxes,
                 ha="center", va="bottom", fontsize=10.2, fontweight="bold", color=COL_BASE)
    ax_anim.text(0.75, 0.04, "With ornament TMDs", transform=ax_anim.transAxes,
                 ha="center", va="bottom", fontsize=10.2, fontweight="bold", color=COL_TMD)
    time_text = ax_anim.text(0.98, 0.95, "t = 0.0 s", transform=ax_anim.transAxes,
                             ha="right", va="top", fontsize=10.2, color=INK_MUTED)

    # Bottom synchronized tilt trace
    ax_trace.set_facecolor(BG_WHITE)
    ax_trace.plot(t_w, phi_no_w, color="#cbd5e1", lw=1.0, ls="--")
    ax_trace.plot(t_w, phi_tmd_w, color="#c5d9ec", lw=1.0)
    line_no, = ax_trace.plot([], [], color=COL_BASE, lw=1.6, ls="--", label="Base tilt without ornament TMDs (overturns to 83°)")
    line_tmd, = ax_trace.plot([], [], color=COL_TMD, lw=2.0, label="Base tilt with ornament TMDs (peak 0.20°)")
    cursor = ax_trace.axvline(0.0, color=COL_CURSOR, lw=1.2, ls=":")
    ax_trace.set_xlim(0.0, VIDEO_DURATION)
    ax_trace.set_ylim(-8.0, 98.0)
    ax_trace.set_yticks([0, 30, 60, 90])
    ax_trace.set_ylabel("Base tilt [deg]", fontsize=10.2, color=INK)
    ax_trace.set_xlabel("Time [s] (El Centro 1940)", fontsize=10.2, color=INK)
    ax_trace.grid(color=GRID_COL, lw=0.7)
    ax_trace.tick_params(colors=INK, labelsize=9.5)
    for sp in ax_trace.spines.values():
        sp.set_edgecolor("#333333")
        sp.set_linewidth(0.85)
    ax_trace.legend(frameon=False, loc="upper left", ncol=2, fontsize=9.8)

    def update(k: int):
        vid_k = min(k, n_vid - 1)
        ti = (vid_k / max(1, n_vid - 1)) * VIDEO_DURATION
        im_anim.set_data(frames[vid_k])
        time_text.set_text(f"t = {ti:4.1f} s")
        sub = t_w <= ti
        line_no.set_data(t_w[sub], phi_no_w[sub])
        line_tmd.set_data(t_w[sub], phi_tmd_w[sub])
        cursor.set_xdata([ti, ti])
        return im_anim, time_text, line_no, line_tmd, cursor

    # Save a still preview at the fallen state (~t = 10.6 s)
    update(int(0.87 * (n_vid - 1)))
    fig.savefig(OUT_PREVIEW, dpi=100, facecolor=BG_WHITE)

    anim = animation.FuncAnimation(fig, update, frames=total_frames, interval=80, blit=False)
    writer = animation.FFMpegWriter(fps=12, codec="libx264", bitrate=3500)
    anim.save(str(TEMP_MP4), writer=writer)
    plt.close(fig)

    # Convert to crisp two-pass palette GIF (1080 px wide)
    palette = BUILD_DIR / "palette.png"
    vf_scale = "fps=12,scale=1080:-1:flags=lanczos"
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", str(TEMP_MP4),
         "-vf", f"{vf_scale},palettegen=stats_mode=diff", str(palette)],
        check=True,
    )
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", str(TEMP_MP4), "-i", str(palette),
         "-lavfi", f"{vf_scale} [x]; [x][1:v] paletteuse=dither=bayer:bayer_scale=3",
         str(OUT_GIF)],
        check=True,
    )
    size_mb = OUT_GIF.stat().st_size / (1024 * 1024)
    print(f"Wrote {OUT_GIF} ({size_mb:.2f} MB) and preview {OUT_PREVIEW}")


if __name__ == "__main__":
    main()
