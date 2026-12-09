"""
casing_charts.py  --  Steam 170-PWR: charts of the casing study's airflow results

    python casing_charts.py --current RUN --casing RUN --casing_covered RUN --out renders/casing

RUN is a run folder written by casing_cfd.py.  Draws the drag area by group of parts against the two
targets, and a slice of the air speed beside each shape.  Needs matplotlib and scipy.
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.tri import Triangulation  # noqa: E402
from scipy.spatial import Delaunay, cKDTree  # noqa: E402

SIM_AREA = 4.45
IDEAL, MINIMUM = 0.30, 0.52
NAMES = {"current": "Current body", "casing": "Casing, buffers showing",
         "casing_covered": "Casing, buffers covered"}
GROUPS = [("body", "Body and canopy", "#257de0"), ("skirts_pans", "Skirts and belly pans", "#f47230"),
          ("underframe", "Underframe", "#00b894"), ("bogies", "Bogies and wheels", "#f2a600"),
          ("buffers", "Buffers", "#ee7fac")]
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK, "font.size": 11})


def load(run):
    with open(os.path.join(run, "results.json"), encoding="utf-8") as f:
        return json.load(f)


def drag_chart(runs, path):
    data = {v: load(r) for v, r in runs.items()}
    fig, ax = plt.subplots(figsize=(10.0, 1.4 + 0.8 * len(data)), dpi=160)
    rows = list(data)[::-1]
    for y, variant in enumerate(rows):
        r = data[variant]
        right, left = 0.0, 0.0
        for key, _, colour in GROUPS:
            value = r.get(key, {}).get("cda", 0.0)
            if not value:
                continue
            start = right if value > 0 else left + value
            ax.barh(y, abs(value), left=start, height=0.42, color=colour, edgecolor="white", linewidth=1.5)
            right, left = (right + value, left) if value > 0 else (right, left + value)
        total = r["total"]["cda"]
        ax.text(right + 0.06, y, f"{total:.2f} m²  (Cd {total / SIM_AREA:.2f})", va="center", ha="left", color=INK,
                bbox=dict(facecolor="white", edgecolor="none", pad=2.0), zorder=3)   # clear of the target lines
    for cd, label, side, nudge in ((IDEAL, "ideal", "right", -0.05), (MINIMUM, "minimum", "left", 0.05)):
        x = cd * SIM_AREA
        ax.axvline(x, color=MUTED, linewidth=1.0, zorder=0)
        ax.text(x + nudge, len(rows) - 0.42, f"{label}: Cd {cd:.2f}", ha=side, va="bottom", color=MUTED, fontsize=10)
    ax.set_yticks(range(len(rows)), [NAMES[v] for v in rows])
    top = max(r["total"]["cda"] for r in data.values())
    ax.set_xlim(min(0.0, ax.get_xlim()[0]), max(top, MINIMUM * SIM_AREA) + 1.25)
    ax.set_ylim(-0.5, len(rows) - 0.1)
    ax.set_xlabel("drag area, Cd × area (m², whole vehicle); lower is better")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in GROUPS]
    ax.legend(handles, [n for _, n, _ in GROUPS], ncols=5, loc="upper left", bbox_to_anchor=(-0.22, 1.2),
              frameon=False, fontsize=9.5, handlelength=1.0, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def read_cut(run, plane):
    files = sorted(glob.glob(os.path.join(run, "postProcessing", "cuts", "*", f"U_{plane}.raw")),
                   key=lambda p: float(os.path.basename(os.path.dirname(p))))
    d = np.loadtxt(files[-1], comments="#")
    return d[:, 0], d[:, 2], np.linalg.norm(d[:, 3:6], axis=1) / 76.0


def triangulate(x, z):
    """Delaunay triangles of the slice points, dropping those that bridge across a solid."""
    pts = np.column_stack([x, z])
    spacing = cKDTree(pts).query(pts, k=5)[0][:, -1]
    tri = Delaunay(pts).simplices
    edges = np.stack([np.linalg.norm(pts[tri[:, i]] - pts[tri[:, (i + 1) % 3]], axis=1) for i in range(3)], axis=1)
    keep = edges.max(axis=1) <= 2.2 * np.median(spacing[tri], axis=1)
    return Triangulation(x, z, tri[keep])


def flow_chart(runs, path, plane):
    cmap = LinearSegmentedColormap.from_list(
        "slow_fast", [(0.0, "#0e3d7e"), (0.27, "#338ced"), (0.5, "#efefef"), (1.0, "#dc3c3d")], N=256)
    cmap.set_under("#0e3d7e")   # 0.5 is the undisturbed air speed, kept neutral grey
    norm = TwoSlopeNorm(vmin=0.2, vcenter=1.0, vmax=1.3)
    fig, axes = plt.subplots(len(runs), 1, figsize=(10.0, 2.25 * len(runs) + 0.7), dpi=160, sharex=True)
    for ax, (variant, run) in zip(np.atleast_1d(axes), runs.items()):
        x, z, speed = read_cut(run, plane)
        near = (x > -17) & (x < 10) & (z < 4.5)
        x, z, speed = x[near], z[near], speed[near]
        ax.set_facecolor("#3a3a3a")                     # whatever the air does not reach shows as the solid
        m = ax.tripcolor(triangulate(x, z), speed, shading="gouraud", cmap=cmap, norm=norm, rasterized=True)
        ax.set_xlim(-14.0, 8.0)
        ax.set_ylim(-0.17, 3.0)
        ax.set_aspect("equal")
        ax.set_title(NAMES[variant], loc="left", fontsize=11)
        ax.set_yticks([])
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    np.atleast_1d(axes)[-1].set_xlabel("distance from the middle of the vehicle (m); it is travelling to the right")
    bar = fig.colorbar(m, ax=axes, orientation="horizontal", fraction=0.045, pad=0.1, ticks=[0.2, 0.5, 1.0, 1.3])
    bar.set_label("air speed past the vehicle ÷ vehicle speed  (1.0 = undisturbed; blue = air dragged along)")
    bar.outline.set_visible(False)
    fig.savefig(path, facecolor="white", bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="charts for the casing study")
    for v in NAMES:
        ap.add_argument(f"--{v}", required=True, help=f"run folder for the {v} shape")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    runs = {v: getattr(a, v) for v in NAMES}
    os.makedirs(a.out, exist_ok=True)
    drag_chart(runs, os.path.join(a.out, "Steam170_PWR_casing_drag.png"))
    flow_chart(runs, os.path.join(a.out, "Steam170_PWR_casing_flow.png"), "centre")
    flow_chart(runs, os.path.join(a.out, "Steam170_PWR_casing_flow_wheels.png"), "wheels")
    print("charts written to", a.out)


if __name__ == "__main__":
    main()
