#!/usr/bin/env python3
"""Can the roof heat barrier work within the 15 kg set aside for it?  Figures and picture for COOLING.md.

The temperature of the air next to the skin comes from two airflow runs (casing_cfd.py with --openings, one in still
air and one with --full --yaw 15), so the heated area is the airflow model's and not a guess.  What the roof under it
reaches is a one-dimensional estimate.  Nothing here is measured.

    python roof_study.py --still <run> --yaw <run> --picture renders/cooling/Steam170_PWR_roof.png
"""

from __future__ import annotations

import argparse
import math
import os
import re

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import casing_geometry as G
import cooling_study as K
import steam170_cad as C
import stoke_bank_sim as S
import wind_study as W

PLAIN_C = 120.0               # common carbon-fibre resins may start to soften here (general knowledge)
BMI_C = 204.0                 # bismaleimide carbon (HexPly M65): "long-term service life" to 204 C, maker's sheet
GEL_K, GEL_KG_M3 = 0.028, 200.0   # aerogel blanket (Pyrogel XTE): W/(m K) at 200 C and kg/m3, maker's sheet
TI_KG_M3 = 4430.0             # titanium
FACE_M = 0.4e-3               # ASSUMED: thickness of the titanium sheet that protects a blanket
FIXINGS = 1.25                # ASSUMED: fixings and edge trim add a quarter
H_OUT = 120.0                 # ASSUMED: W/(m2 K) from the air to the skin at speed
H_IN, INSIDE_C = 10.0, 90.0   # ASSUMED: W/(m2 K) and C, the boiler space under the roof
SKIN_J_M2_K = 3100.0          # ASSUMED: heat held by about 2 mm of carbon laminate
START_C = 50.0                # ASSUMED: the roof when the run starts
RUN_S = 300.0                 # the longest run: 267 s to 170 mph on the level, then the timed length
MARGIN_M = 0.10               # ASSUMED: a panel reaches this far beyond the hot patch
PLATE_BACK_M = 0.50           # the metal plate runs this far behind the rear flue slot
PLATE_HW = 0.90               # and this far each side of the middle
HOTTER = 1.2                  # a check: every temperature rise a fifth bigger than the model's
CELL = 0.05
ITEM = "Heat barrier on the roof behind the outlets"


def roof_points(run, n=400_000, seed=1):
    """Points spread evenly over the upward-facing skin behind the exhaust, and the area each stands for."""
    with open(os.path.join(run, "constant", "triSurface", "body.stl"), encoding="utf-8") as f:
        text = f.read()
    v = np.array([[float(s) for s in line.split()] for line in re.findall(r"vertex\s+(.+)", text)]).reshape(-1, 3, 3)
    normal = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    size = 0.5 * np.linalg.norm(normal, axis=1)
    up = (np.abs(normal[:, 2]) > size) & (v[:, :, 2].mean(axis=1) > 1.4)
    v, size = v[up], size[up]
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(size), n, p=size / size.sum())
    a, b = np.sqrt(rng.random(n)), rng.random(n)
    pts = (1 - a)[:, None] * v[pick, 0] + (a * (1 - b))[:, None] * v[pick, 1] + (a * b)[:, None] * v[pick, 2]
    return pts[pts[:, 0] < C.DUCT_X0 - 0.05], size.sum() / n


def hottest_air(still, yaw, pts, flows):
    """The hottest air next to each point: in still air, or with the side wind from either side."""
    def at(run, q):
        x, y, z, t = W.temperature(run, "skin", flows)
        return t[cKDTree(np.c_[x, y, z]).query(q)[1]]

    half = np.c_[pts[:, 0], np.abs(pts[:, 1]), pts[:, 2]]            # the still-air run is one half of the vehicle
    return np.maximum.reduce([at(still, half), at(yaw, pts), at(yaw, pts * np.array([1.0, -1.0, 1.0]))])


def skin_after(air_c, gel_m, seconds=RUN_S):
    """Carbon temperature at the end of a run, with gel_m of blanket between it and the air."""
    outer = 1.0 / (1.0 / H_OUT + gel_m / GEL_K)
    settles = (outer * air_c + H_IN * INSIDE_C) / (outer + H_IN)
    return settles + (START_C - settles) * math.exp(-seconds * (outer + H_IN) / SKIN_J_M2_K)


def study(still, yaw):
    info = K.openings(S.finalise(S.Params(grade=0.0)))
    flows = dict(flue_c=info["t_stack"], exhaust_c=info["ex"]["t_c"])
    pts, each = roof_points(still)
    air = hottest_air(still, yaw, pts, flows)

    x0 = pts[:, 0].min()
    ix = ((pts[:, 0] - x0) / CELL).astype(int)
    iy = ((pts[:, 1] + 1.2) / CELL).astype(int)
    shape = (ix.max() + 1, iy.max() + 1)
    temp = np.full(shape, -np.inf)
    area = np.zeros(shape)
    np.maximum.at(temp, (ix, iy), air)
    np.add.at(area, (ix, iy), each)
    xs = x0 + (np.arange(shape[0]) + 0.5) * CELL
    ys = -1.2 + (np.arange(shape[1]) + 0.5) * CELL
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    roof = area > 0

    flue = G.opening_boxes()["flue"]
    plate_x = (min(b[0] for b in flue) - PLATE_BACK_M, max(b[3] for b in flue))
    plate = roof & (gx >= plate_x[0]) & (gx <= plate_x[1]) & (np.abs(gy) <= PLATE_HW)
    patch = ndimage.binary_dilation(temp >= PLAIN_C, iterations=round(MARGIN_M / CELL)) & roof

    def kg_m2(gel_m):
        return (GEL_KG_M3 * gel_m + TI_KG_M3 * FACE_M) * FIXINGS

    plate_m2, rest_m2 = area[plate].sum(), area[patch & ~plate].sum()
    beyond = temp[roof & ~plate].max()
    return dict(
        flue_c=flows["flue_c"], plain_m2=area[temp >= PLAIN_C].sum(), patch_m2=area[patch].sum(), plate_m2=plate_m2,
        rest_m2=rest_m2, beyond_c=beyond, reach_x=gx[temp >= PLAIN_C].min(), front_x=gx[temp >= PLAIN_C].max(),
        blanket_kg=plate_m2 * kg_m2(0.010) + rest_m2 * kg_m2(0.005), proof_kg=plate_m2 * kg_m2(0.005),
        set_aside_kg=next(i.kg for i in C.ITEMS if i.name == ITEM),
        blanket_plate_c=skin_after(flows["flue_c"], 0.010), blanket_rest_c=skin_after(beyond, 0.005),
        proof_plate_c=skin_after(flows["flue_c"], 0.005),
        hotter_beyond_c=W.AMBIENT_C + HOTTER * (beyond - W.AMBIENT_C),
        long_blanket_plate_c=skin_after(flows["flue_c"], 0.010, 2 * RUN_S),
        long_proof_plate_c=skin_after(flows["flue_c"], 0.005, 2 * RUN_S),
        plate_x=plate_x, grid=(xs, ys, np.where(roof, temp, np.nan)), flue=flue)


def picture(path, r):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#4d4d4d", "ytick.color": "#4d4d4d"})
    fig = plt.figure(figsize=(10.0, 6.4), dpi=150)
    top = fig.add_axes([0.07, 0.40, 0.80, 0.50])
    xs, ys, temp = r["grid"]
    mesh = top.pcolormesh(xs, ys, temp.T, cmap="Oranges", vmin=20, vmax=200, shading="nearest", rasterized=True)
    top.contour(xs, ys, np.nan_to_num(temp, nan=20.0).T, levels=[PLAIN_C], colors="#333333", linewidths=0.9)
    for b in r["flue"]:
        top.add_patch(Rectangle((b[0], b[1]), b[3] - b[0], b[4] - b[1], facecolor="#191919", edgecolor="none"))
    top.add_patch(Rectangle((C.DUCT_X0, -C.DUCT_HW), C.DUCT_X1 - C.DUCT_X0, 2 * C.DUCT_HW, facecolor="#191919"))
    x0, x1 = r["plate_x"]
    top.add_patch(Rectangle((x0, -PLATE_HW), x1 - x0, 2 * PLATE_HW, fill=False, edgecolor="#2a78d6", linewidth=2.2))
    note = dict(fontsize=9.5, arrowprops=dict(arrowstyle="-", color="#555555", linewidth=0.8), ha="center")
    top.annotate("metal plate on a thin pad", xy=(x0 + 0.1, PLATE_HW), xytext=(-0.35, 1.36), **note)
    top.annotate("inside this line: too hot\nfor ordinary carbon", xy=(-2.45, -0.99), xytext=(-3.5, -1.45), **note)
    top.annotate("flue slots", xy=(-0.48, -0.5), xytext=(0.15, -1.40), **note)
    top.annotate("turbine\nexhaust", xy=(1.45, -0.1), xytext=(1.30, -1.45), **note)
    top.set_xlim(-4.2, 1.8)
    top.set_ylim(-1.7, 1.55)
    top.set_aspect("auto")
    top.set_xlabel("metres behind (-) or ahead of the middle of the vehicle; it travels to the right", fontsize=9)
    top.set_yticks([-1, 0, 1])
    top.set_ylabel("metres across")
    for side in ("top", "right"):
        top.spines[side].set_visible(False)
    bar_ax = fig.add_axes([0.885, 0.46, 0.016, 0.40])
    bar = fig.colorbar(mesh, cax=bar_ax, ticks=[20, 60, 120, 180])
    bar.set_label("hottest air by the roof, °C", fontsize=9)

    low = fig.add_axes([0.30, 0.07, 0.62, 0.17])
    names = ["Blanket over\nordinary carbon", "Heat-proof carbon,\nsmall plate"]
    kg = [r["blanket_kg"], r["proof_kg"]]
    low.barh([1, 0], kg, height=0.56, color="#2a78d6")
    for y, value in zip([1, 0], kg):
        low.text(value + 0.4, y, f"{value:.0f} kg", va="center", fontsize=10)
    low.axvline(r["set_aside_kg"], color="#191919", linewidth=1.2, linestyle=(0, (4, 3)))
    low.text(r["set_aside_kg"], 1.55, f"{r['set_aside_kg']:.0f} kg set aside", ha="center", va="bottom", fontsize=9)
    low.set_yticks([1, 0], names)
    low.set_xlim(0, max(kg + [r["set_aside_kg"]]) * 1.18)
    low.set_ylim(-0.5, 1.5)
    low.set_xticks([])
    for side in ("top", "right", "bottom"):
        low.spines[side].set_visible(False)
    low.tick_params(axis="y", length=0)

    fig.text(0.02, 0.965, f"Only about {r['plain_m2']:.0f} m² of roof gets too hot for ordinary carbon", fontsize=13)
    fig.text(0.02, 0.31, "What it weighs to deal with it", fontsize=11)
    fig.text(0.98, 0.012, "Seen from above. Airflow model and a rough heat estimate: nothing is measured.", ha="right",
             fontsize=8.5, color="#666666")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--still", required=True, help="airflow run with --openings")
    ap.add_argument("--yaw", required=True, help="airflow run with --openings --full --yaw 15")
    ap.add_argument("--picture", metavar="PNG")
    a = ap.parse_args(argv)
    r = study(a.still, a.yaw)
    print(f"air too hot for ordinary carbon (>= {PLAIN_C:.0f} C): {r['plain_m2']:.1f} m2, from x {r['front_x']:.2f} "
          f"back to {r['reach_x']:.2f}; with a {MARGIN_M * 100:.0f} cm margin {r['patch_m2']:.1f} m2")
    print(f"metal plate zone x {r['plate_x'][0]:.2f} to {r['plate_x'][1]:.2f}: {r['plate_m2']:.2f} m2; hottest air "
          f"anywhere else on the roof {r['beyond_c']:.0f} C (flue gas {r['flue_c']:.0f} C)")
    print(f"A. blanket over ordinary carbon: {r['blanket_kg']:.0f} kg of {r['set_aside_kg']:.0f} kg set aside; carbon "
          f"reaches {r['blanket_plate_c']:.0f} C behind the flues (10 mm) and {r['blanket_rest_c']:.0f} C elsewhere (5 mm)")
    print(f"B. heat-proof carbon and a small plate: {r['proof_kg']:.0f} kg; carbon reaches {r['proof_plate_c']:.0f} C "
          f"under the plate and {r['beyond_c']:.0f} C elsewhere, rated {BMI_C:.0f} C")
    print(f"checks: air rises a fifth bigger -> {r['hotter_beyond_c']:.0f} C beyond the plate; twice as long -> "
          f"A {r['long_blanket_plate_c']:.0f} C and B {r['long_proof_plate_c']:.0f} C behind the flues")
    if a.picture:
        picture(a.picture, r)
        print(f"picture written to {a.picture}")


if __name__ == "__main__":
    main()
