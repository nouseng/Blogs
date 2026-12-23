"""Render exact OpenModelica Diagram views of ChristmasTreeSeismic and OrnamentMTMDChristmasTree to SVG."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Ellipse, Polygon, Rectangle
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
OUT_SVG = ROOT / "blogs" / "christmas_tree" / "figures" / "diagram.svg"
OUT_PNG = ROOT / "build" / "christmas_tree" / "diagram_preview.png"

plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"]})


def _rgb(c: tuple[int, int, int]) -> str:
    return f"#{c[0]:02x}{c[1]:02x}{c[2]:02x}"


def _map_pt(pt: tuple[float, float], extent: tuple[float, float, float, float]) -> tuple[float, float]:
    x0, y0, x1, y1 = extent
    return (
        x0 + (pt[0] + 100.0) / 200.0 * (x1 - x0),
        y0 + (pt[1] + 100.0) / 200.0 * (y1 - y0),
    )


def _draw_icon(ax, extent: tuple[float, float, float, float], prims: list[dict], name: str, zbase: int = 10) -> None:
    for p in prims:
        kind = p["kind"]
        if kind == "rect":
            p0 = _map_pt(p["p0"], extent)
            p1 = _map_pt(p["p1"], extent)
            rx, ry = min(p0[0], p1[0]), min(p0[1], p1[1])
            rw, rh = abs(p1[0] - p0[0]), abs(p1[1] - p0[1])
            fc = _rgb(p["fill"]) if p.get("fill") is not None else "none"
            ec = _rgb(p["line"]) if p.get("line") is not None else "none"
            ax.add_patch(Rectangle((rx, ry), rw, rh, facecolor=fc, edgecolor=ec,
                                   linewidth=p.get("lw", 0.85), zorder=zbase))
        elif kind == "ellipse":
            p0 = _map_pt(p["p0"], extent)
            p1 = _map_pt(p["p1"], extent)
            cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            w, h = abs(p1[0] - p0[0]), abs(p1[1] - p0[1])
            fc = _rgb(p["fill"]) if p.get("fill") is not None else "none"
            ec = _rgb(p["line"]) if p.get("line") is not None else "none"
            ax.add_patch(Ellipse((cx, cy), w, h, facecolor=fc, edgecolor=ec,
                                 linewidth=p.get("lw", 0.7), zorder=zbase + 2))
        elif kind == "poly":
            pts = [_map_pt(pt, extent) for pt in p["pts"]]
            fc = _rgb(p["fill"]) if p.get("fill") is not None else "none"
            ec = _rgb(p["line"]) if p.get("line") is not None else "none"
            ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec,
                                 linewidth=p.get("lw", 0.75), zorder=zbase + 1))
        elif kind == "line":
            pts = [_map_pt(pt, extent) for pt in p["pts"]]
            ax.plot([q[0] for q in pts], [q[1] for q in pts],
                    color=_rgb(p["color"]), linewidth=p.get("lw", 0.9),
                    solid_capstyle="round", solid_joinstyle="round", zorder=zbase + 2)
        elif kind == "text":
            p0 = _map_pt(p["p0"], extent)
            p1 = _map_pt(p["p1"], extent)
            cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            ax.text(cx, cy, p["text"].replace("%name", name), ha="center", va="center",
                    fontsize=p.get("size", 8.0), color=_rgb(p["color"]), zorder=zbase + 3)


ICON_WORLD = [
    {"kind": "rect", "p0": (-100, -100), "p1": (100, 100), "line": (64, 64, 64), "fill": (255, 255, 255)},
    {"kind": "line", "pts": [(-42, -38), (54, -38)], "color": (64, 64, 64)},
    {"kind": "line", "pts": [(-42, -38), (-42, 55)], "color": (64, 64, 64)},
    {"kind": "line", "pts": [(28, 48), (28, -4)], "color": (74, 127, 181), "lw": 1.2},
    {"kind": "poly", "pts": [(19, 5), (28, -9), (37, 5)], "line": (64, 64, 64), "fill": (74, 127, 181)},
    {"kind": "text", "p0": (-100, 118), "p1": (100, 148), "text": "%name", "color": (64, 64, 64), "size": 8.0},
]

ICON_RECORD = [
    {"kind": "rect", "p0": (-100, -100), "p1": (100, 100), "line": (64, 64, 64), "fill": (255, 255, 255)},
    {"kind": "line", "pts": [(-80, 0), (-50, 0), (-35, 38), (-20, -60), (-5, 70), (10, -48), (25, 32), (45, -18), (80, 0)],
     "color": (180, 110, 40), "lw": 1.0},
    {"kind": "text", "p0": (-100, 118), "p1": (100, 148), "text": "%name", "color": (64, 64, 64), "size": 8.0},
]

ICON_CONST = [
    {"kind": "rect", "p0": (-100, -100), "p1": (100, 100), "line": (0, 0, 127), "fill": (255, 255, 255)},
    {"kind": "line", "pts": [(-75, 0), (75, 0)], "color": (64, 64, 64), "lw": 1.0},
    {"kind": "text", "p0": (-100, -148), "p1": (100, -118), "text": "k=0", "color": (64, 64, 64), "size": 7.5},
    {"kind": "text", "p0": (-100, 118), "p1": (100, 148), "text": "%name", "color": (64, 64, 64), "size": 8.0},
]

ICON_SHAKETABLE = [
    {"kind": "rect", "p0": (-85, -30), "p1": (85, -5), "line": (64, 64, 64), "fill": (210, 218, 224)},
    {"kind": "line", "pts": [(0, -5), (0, 100)], "color": (95, 95, 95), "lw": 1.2},
    {"kind": "line", "pts": [(-60, -55), (60, -55)], "color": (74, 127, 181), "lw": 1.1},
    {"kind": "text", "p0": (-120, -145), "p1": (120, -105), "text": "%name", "color": (64, 64, 64), "size": 7.8},
]

ICON_BARE_TREE = [
    {"kind": "rect", "p0": (-14, -92), "p1": (14, -64), "line": (101, 67, 33), "fill": (101, 67, 33)},
    {"kind": "poly", "pts": [(-72, -64), (72, -64), (0, 4)], "line": (20, 96, 48), "fill": (24, 110, 56)},
    {"kind": "poly", "pts": [(-56, -24), (56, -24), (0, 42)], "line": (20, 96, 48), "fill": (30, 124, 64)},
    {"kind": "poly", "pts": [(-38, 16), (38, 16), (0, 78)], "line": (20, 96, 48), "fill": (36, 138, 72)},
    {"kind": "ellipse", "p0": (-10, 74), "p1": (10, 94), "line": (215, 165, 20), "fill": (255, 215, 45)},
    {"kind": "text", "p0": (-130, 110), "p1": (130, 136), "text": "%name", "color": (64, 64, 64), "size": 8.0},
]

ICON_MTMD_TREE = ICON_BARE_TREE + [
    {"kind": "ellipse", "p0": (-66, -68), "p1": (-52, -54), "line": (180, 30, 40), "fill": (215, 42, 52)},
    {"kind": "ellipse", "p0": (52, -68), "p1": (66, -54), "line": (215, 165, 20), "fill": (255, 205, 40)},
    {"kind": "ellipse", "p0": (-50, -28), "p1": (-36, -14), "line": (215, 165, 20), "fill": (255, 205, 40)},
    {"kind": "ellipse", "p0": (36, -28), "p1": (50, -14), "line": (180, 30, 40), "fill": (215, 42, 52)},
    {"kind": "ellipse", "p0": (-32, 12), "p1": (-18, 26), "line": (180, 30, 40), "fill": (215, 42, 52)},
    {"kind": "ellipse", "p0": (18, 12), "p1": (32, 26), "line": (215, 165, 20), "fill": (255, 205, 40)},
]

ICON_SHEARFRAME = [
    {"kind": "line", "pts": [(-55, -80), (-55, -50), (-45, 0), (-35, 50)], "color": (64, 64, 64), "lw": 1.4},
    {"kind": "line", "pts": [(55, -80), (55, -50), (65, 0), (75, 50)], "color": (64, 64, 64), "lw": 1.4},
    {"kind": "rect", "p0": (-65, -58), "p1": (65, -42), "line": (64, 64, 64), "fill": (210, 218, 224)},
    {"kind": "rect", "p0": (-55, -8), "p1": (75, 8), "line": (64, 64, 64), "fill": (210, 218, 224)},
    {"kind": "rect", "p0": (-45, 42), "p1": (85, 58), "line": (64, 64, 64), "fill": (210, 218, 224)},
    {"kind": "line", "pts": [(-70, 80), (65, 80)], "color": (74, 127, 181), "lw": 1.0},
    {"kind": "text", "p0": (-120, 108), "p1": (120, 134), "text": "%name", "color": (64, 64, 64), "size": 8.0},
]

ICON_TMD = [
    {"kind": "line", "pts": [(-90, 25), (-55, 25), (-45, 45), (-30, 5), (-15, 45), (0, 25), (20, 25)], "color": (64, 64, 64), "lw": 0.9},
    {"kind": "rect", "p0": (-55, -45), "p1": (-10, -15), "line": (64, 64, 64), "fill": (230, 236, 240)},
    {"kind": "line", "pts": [(-90, -30), (-55, -30)], "color": (64, 64, 64), "lw": 0.9},
    {"kind": "line", "pts": [(-10, -30), (20, -30)], "color": (64, 64, 64), "lw": 0.9},
    {"kind": "rect", "p0": (20, -55), "p1": (85, 55), "line": (64, 64, 64), "fill": (74, 127, 181)},
    {"kind": "text", "p0": (-120, 108), "p1": (120, 136), "text": "%name", "color": (64, 64, 64), "size": 8.0},
]

ICON_REVOLUTE = [
    {"kind": "rect", "p0": (-55, -90), "p1": (55, 90), "line": (64, 64, 64), "fill": (225, 230, 235)},
    {"kind": "line", "pts": [(0, -100), (0, 100)], "color": (95, 95, 95), "lw": 1.1},
    {"kind": "ellipse", "p0": (-28, -28), "p1": (28, 28), "line": (64, 64, 64), "fill": (255, 255, 255)},
    {"kind": "text", "p0": (70, -25), "p1": (230, 25), "text": "%name", "color": (64, 64, 64), "size": 7.6},
]

ICON_TORQUE = [
    {"kind": "rect", "p0": (-85, -75), "p1": (85, 75), "line": (64, 64, 64), "fill": (246, 244, 240)},
    {"kind": "text", "p0": (-70, -35), "p1": (70, 35), "text": "M(φ,ω)", "color": (180, 83, 9), "size": 7.4},
    {"kind": "text", "p0": (-120, 105), "p1": (120, 135), "text": "%name", "color": (64, 64, 64), "size": 7.6},
]


def draw_wire(ax, pts, color, lw=1.0):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, linewidth=lw,
            solid_capstyle="round", solid_joinstyle="round", zorder=5)


def main() -> None:
    fig, (ax_top, ax_sub) = plt.subplots(
        1, 2, figsize=(11.8, 5.2), dpi=160, facecolor="#ffffff",
        gridspec_kw={"width_ratios": [1.32, 1.0], "wspace": 0.12},
    )

    # Panel A: Top-level ChristmasTreeSeismic diagram
    ax_top.set_facecolor("#ffffff")
    ax_top.set_xlim(-110, 86)
    ax_top.set_ylim(-84, 86)
    ax_top.set_aspect("equal")
    ax_top.set_title("Top-level model: ChristmasTreeSeismic", fontsize=10.5, fontweight="bold", color="#1a1a1a", pad=8)

    _draw_icon(ax_top, (-100, 56, -80, 76), ICON_WORLD, "world")
    _draw_icon(ax_top, (-100, -28, -76, -4), ICON_RECORD, "groundMotion")
    _draw_icon(ax_top, (-100, -64, -80, -44), ICON_CONST, "zeroMotion")
    _draw_icon(ax_top, (-30, -56, -10, -36), ICON_SHAKETABLE, "groundWithoutTMD")
    _draw_icon(ax_top, (40, -56, 60, -36), ICON_SHAKETABLE, "groundWithTMD")
    _draw_icon(ax_top, (-40, -12, 0, 28), ICON_BARE_TREE, "treeWithoutTMD")
    _draw_icon(ax_top, (30, -12, 70, 28), ICON_MTMD_TREE, "treeWithTMD")

    draw_wire(ax_top, [(-76, -23), (-62, -23), (-62, -46), (-30, -46)], "#00007f")
    draw_wire(ax_top, [(-80, -54), (-56, -54), (-56, -46), (-30, -46)], "#00007f")
    draw_wire(ax_top, [(-62, -46), (-62, -68), (32, -68), (32, -46), (40, -46)], "#00007f")
    draw_wire(ax_top, [(-56, -54), (-56, -73), (35, -73), (35, -46), (40, -46)], "#00007f")
    draw_wire(ax_top, [(-20, -36), (-20, -12)], "#5f5f5f", lw=1.3)
    draw_wire(ax_top, [(50, -36), (50, -12)], "#5f5f5f", lw=1.3)

    # Panel B: Inside OrnamentMTMDChristmasTree
    ax_sub.set_facecolor("#ffffff")
    ax_sub.set_xlim(-62, 78)
    ax_sub.set_ylim(-94, 52)
    ax_sub.set_aspect("equal")
    ax_sub.set_title("Inside OrnamentMTMDChristmasTree", fontsize=10.5, fontweight="bold", color="#1a1a1a", pad=8)

    # Ground connector icon at bottom
    ax_sub.add_patch(Rectangle((-5, -83), 10, 6, facecolor="#d8d2c8", edgecolor="#5f5f5f", linewidth=0.9, zorder=10))
    ax_sub.text(0, -86, "frame_ground", ha="center", va="top", fontsize=7.6, color="#5a5a5a")

    _draw_icon(ax_sub, (-10, -50, 10, -30), ICON_REVOLUTE, "standJoint")
    _draw_icon(ax_sub, (-50, -50, -30, -30), ICON_TORQUE, "standTorque")
    _draw_icon(ax_sub, (-20, -10, 20, 30), ICON_SHEARFRAME, "frame (12-tier ShearFrame)")
    _draw_icon(ax_sub, (42, 0, 62, 20), ICON_TMD, "ornamentTMD[12]")

    draw_wire(ax_sub, [(0, -77), (0, -50)], "#5f5f5f", lw=1.3)
    draw_wire(ax_sub, [(0, -30), (0, -10)], "#5f5f5f", lw=1.3)
    draw_wire(ax_sub, [(-30, -40), (-10, -40)], "#1a1a1a", lw=1.0)
    draw_wire(ax_sub, [(-40, -50), (-40, -58), (-16, -58), (-16, -46), (-10, -46)], "#1a1a1a", lw=0.9)
    draw_wire(ax_sub, [(20, 10), (42, 10)], "#5f5f5f", lw=1.3)

    for ax in (ax_top, ax_sub):
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor("#d8d2c8")
            sp.set_linewidth(0.9)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.04)
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_SVG, format="svg", facecolor="#ffffff")
    fig.savefig(OUT_PNG, dpi=150, facecolor="#ffffff")
    plt.close(fig)
    print(f"Wrote {OUT_SVG} and {OUT_PNG}")


if __name__ == "__main__":
    main()
