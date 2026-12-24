#!/usr/bin/env python3
"""Formula 1 safety and aircraft safety together: two sums and the picture for SAFETY.md.

Nothing here is a safety analysis. The sums are why an ejection seat and a give-way seat are left out.

    python safety_study.py --picture renders/cockpit/Steam170_PWR_safety.png
"""

from __future__ import annotations

import argparse
import math
import os

import cockpit_study as K
import steam170_cad as C

WIRE_M = 4.7            # nominal overhead wire height above the rail (CAB_VARIANT.md)
EJECT_G = 15.0          # ASSUMED: a round figure for how hard an ejection seat pushes
F1_BLUE, AIR_ORANGE, RAIL_GREEN = "#2a78d6", "#b4500f", "#0f7b5f"
COLOURS = {"f1": F1_BLUE, "air": AIR_ORANGE, "rail": RAIL_GREEN}

# number: (from, where the marker sits (x, z), key text).  All have weight allowances in the 3D model.
ITEMS = {
    1: ("f1", (2.55, 1.12), "Stiff cell round both seats"),
    2: ("f1", (2.75, 2.06), "Hoop behind the heads and a halo, to hold 21.4 t"),
    3: ("f1", (3.30, 1.30), "Six-point harness, head restraint, fire suits"),
    4: ("f1", (5.45, 1.38), "Crush nose in the front cap"),
    5: ("f1", (3.05, 2.38), "Two ways out; seats medics can lift out"),
    6: ("air", (-2.80, 0.70), "Sensors on both bogies: shut off and brake if the wheels hunt"),
    7: ("air", (-2.08, 1.55), "One fire handle, also automatic: gas off at the tank"),
    8: ("air", (2.20, 1.80), "Fireproof wall to the aircraft standard"),
    9: ("air", (3.55, 2.30), "Sealed cab, each person with their own air"),
    10: ("air", (1.45, 1.76), "Burst shield; turbine shaft along the vehicle"),
    11: ("air", (3.90, 1.74), "Tough one-piece screen, as a fighter's canopy"),
    12: ("air", (-3.95, 1.82), "Flight recorder, and live data to the ground"),
    13: ("rail", (2.20, 0.12), "Guides on the bogies that hold a derailed vehicle to the rail"),
}


def numbers():
    helmet = K.posture()["helmet"]
    gap = WIRE_M - helmet
    t = math.sqrt(2.0 * gap / (EJECT_G * K.GRAVITY))
    return dict(helmet=helmet, gap=gap, t=t, v=EJECT_G * K.GRAVITY * t,
                under=C.POSTURE["hip_z"] - C.POSTURE["r_trunk"] - C.DECK_Z1)


def picture(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle

    import casing_geometry as G
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10})
    stations = G.STATIONS["casing_covered"]
    x0, x1 = min(p[0] for p in stations), max(p[0] for p in stations)
    xs = [x0 + (x1 - x0) * i / 240 for i in range(241)]
    outline = [(x, G.at(stations, x)[2]) for x in xs] + [(x, G.at(stations, x)[3]) for x in reversed(xs)]
    figure = K.posture()["figure"]
    n = numbers()

    def span(*names):
        boxes = [p.aabb for p in C.SOLIDS if p.name.split("_")[0] in names]
        return (min(b[0] for b in boxes), max(b[1] for b in boxes), min(b[4] for b in boxes), max(b[5] for b in boxes))

    def vehicle(ax, names_on=True):
        ax.add_patch(Polygon(outline, closed=True, fill=False, color="#333333", linewidth=1.3, zorder=2))
        pts = [(x, z) for x, z in C.CAN_PTS if z >= G.at(stations, x)[2]]
        ax.plot(*zip(*pts), color="#333333", linewidth=1.6, zorder=2)
        for t in (-1, 1):
            for k in (-1, 1):
                ax.add_patch(Circle((t * C.BOGIE_X + k * 1.1, C.WHEEL_R), C.WHEEL_R, color="#dedede", zorder=1))
        for names, colour, text in ((("tank",), "#cfe0f0", "water"), (("boiler",), "#f7d3bb", "boilers"),
                                    (("gearbox", "clutch"), "#dcdee1", "gears"), (("turbine",), "#c4c8cd", "turbine"),
                                    (("lpg",), "#cfe8cf", "fuel")):
            a, b, lo, hi = span(*names)
            ax.add_patch(Rectangle((a, lo), b - a, hi - lo, color=colour, zorder=3))
            if names_on:
                ax.text((a + b) / 2, (lo + hi) / 2, text, ha="center", va="center", fontsize=9, zorder=4)
        for name, a, b, r in figure["capsules"]:
            colour = "#e0a800" if name == "head" else "#8a8f98"
            for q in (a, b):
                ax.add_patch(Circle(q, r, color=colour, zorder=5))
            if a != b:
                length = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, nz = -(b[1] - a[1]) / length * r, (b[0] - a[0]) / length * r
                ax.add_patch(Polygon([(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz),
                                      (a[0] - nx, a[1] - nz)], closed=True, color=colour, zorder=5))

    def marker(ax, number, at, source, size=0.145):
        ax.add_patch(Circle(at, size, facecolor=COLOURS[source], edgecolor="white",
                            linewidth=1.2, zorder=10))
        ax.text(at[0], at[1], str(number), ha="center", va="center", fontsize=8.5, color="white", weight="bold",
                zorder=11)

    fig = plt.figure(figsize=(11.0, 7.0), dpi=150)
    top = fig.add_axes([0.01, 0.62, 0.98, 0.33])
    top.set_xlim(x0 - 0.15, x1 + 0.15)
    top.set_ylim(-0.05, 2.65)
    top.set_aspect("equal")
    top.axis("off")
    fig.text(0.015, 0.975, "Formula 1 to live through a crash, aircraft practice against having one, rail guides to stay with "
             "the track  (travelling to the right)", fontsize=11.5, va="center")
    vehicle(top)

    # Formula 1: cell, hoops and halo, side exit, crush nose.  Aircraft: wall, burst shield, screen, air, sensors,
    # recorder.  Rail: guides.  The parts are the 3D model's own; the cell's outline is a sketch.
    def part(box, colour, **style):
        top.add_patch(Rectangle((box[0], box[4]), box[1] - box[0], box[5] - box[4], color=colour, **style))

    top.add_patch(Rectangle((C.CAB_X0 + 0.02, 1.01), C.CAB_X1 - C.CAB_X0 - 0.02, 0.50, fill=False, color=F1_BLUE,
                            linewidth=2.2, zorder=7))
    for x, top_z in ((C.HOOP_X0, C.HOOP_Z1), (C.HOOPF_X0, C.HOOPF_Z1)):
        part((x, x + C.HOOP_T, 0, 0, C.CAB_Z0, top_z), F1_BLUE, zorder=7)
    for d in C.DETAILS:
        if d.name.startswith("hoop_bar_") and d.name.endswith("_P"):
            top.add_patch(Polygon(d.v[2], closed=True, color=F1_BLUE, zorder=7))
    top.add_patch(Rectangle((C.EXIT_X0, C.EXIT_Z0), C.EXIT_X1 - C.EXIT_X0, C.EXIT_Z1 - C.EXIT_Z0, fill=False,
                            edgecolor=F1_BLUE, linewidth=1.2, linestyle="--", zorder=7))
    for solid in C.SOLIDS:
        if solid.name.startswith("crush_nose_") and solid.name.endswith("_P"):
            part(solid.aabb, F1_BLUE, fill=False, hatch="////", linewidth=1.2, zorder=6)
        elif solid.name.startswith(("sensor_", "recorder", "breathair")) and not solid.name.endswith("_N"):
            part(solid.aabb, AIR_ORANGE, linewidth=1.4, zorder=8)
        elif solid.name.startswith("guide_") and solid.name.endswith("_P"):
            part(solid.aabb, RAIL_GREEN, linewidth=1.4, zorder=8)
    top.add_patch(Rectangle((C.CAB_X0 - 0.04, 1.02), 0.04, 0.88, color=AIR_ORANGE, zorder=8))
    a, b, lo, hi = span("turbine")
    top.add_patch(Rectangle((a - 0.05, lo - 0.05), b - a + 0.10, hi - lo + 0.10, fill=False, color=AIR_ORANGE,
                            linewidth=2.0, linestyle="--", zorder=7))
    (xa, za), (xb, zb) = C.CAN_PTS[-2], C.CAN_PTS[-1]
    top.plot([xa, xa + (xb - xa) * 0.75], [za, za + (zb - za) * 0.75], color=AIR_ORANGE, linewidth=3.2, zorder=7)
    for number, (source, at, _) in ITEMS.items():
        marker(top, number, at, source)

    # key
    key = fig.add_axes([0.01, 0.01, 0.66, 0.55])
    key.set_xlim(0, 10)
    key.set_ylim(0, 10)
    key.axis("off")
    for source, title, y0 in (("f1", "From Formula 1", 9.75), ("air", "From aircraft", 6.45),
                              ("rail", "From high-speed railways", 2.1)):
        key.text(0.05, y0, title, fontsize=11, weight="bold", color=COLOURS[source], va="center")
        y = y0 - 0.57
        for number, (src, _, text) in ITEMS.items():
            if src != source:
                continue
            key.text(0.22, y, str(number), ha="center", va="center", fontsize=8.5, color="white", weight="bold",
                     bbox=dict(boxstyle="circle,pad=0.25", facecolor=COLOURS[source], edgecolor="none"))
            key.text(0.55, y, text, va="center", fontsize=9.8)
            y -= 0.52
    key.text(0.05, 0.78, "And at each speed, run it empty before anyone rides.", fontsize=10.2,
             weight="bold", va="center")
    key.text(0.05, 0.15, "All thirteen have weight allowances in the 3D model. None of them is designed.", fontsize=8.8,
             color="#666666", va="center")

    # why no ejection seat
    side = fig.add_axes([0.66, 0.02, 0.33, 0.52])
    side.set_xlim(1.7, 4.9)
    side.set_ylim(0.5, 5.35)
    side.set_aspect("equal")
    side.axis("off")
    side.set_title("Left out: an ejection seat", fontsize=11, loc="left", pad=2)
    vehicle(side, names_on=False)
    side.plot([1.7, 4.9], [WIRE_M, WIRE_M], color="#191919", linewidth=2.0, zorder=6)
    side.text(1.75, WIRE_M + 0.18, f"overhead wire, {WIRE_M} m above the rail", fontsize=9, va="center")
    head = figure["head"]
    side.add_patch(FancyArrowPatch((head[0], n["helmet"] + 0.04), (head[0], WIRE_M - 0.03), arrowstyle="-|>",
                                   mutation_scale=14, color="#d03b3b", linewidth=2.0, zorder=7))
    side.text(head[0] + 0.12, 3.35, f"{n['gap']:.1f} m of clear air.\nA seat pushing at {EJECT_G:.0f} g\n"
              f"is there in {n['t']:.1f} s.", fontsize=9.5, va="center")
    fig.text(0.5, 0.60, "Drawn to the 3D model's sizes. Space and weight allowances only: nothing here is designed.",
             ha="center", fontsize=9, color="#666666")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--picture", metavar="PNG")
    a = ap.parse_args(argv)
    n = numbers()
    print(f"helmet top {n['helmet']:.2f} m; wire {WIRE_M} m: {n['gap']:.2f} m of clear air")
    print(f"ejection seat at {EJECT_G:.0f} g (assumed): reaches the wire in {n['t']:.2f} s at {n['v']:.0f} m/s")
    print(f"room under the crew figure's hips to the floor: {n['under'] * 100:.0f} cm")
    if a.picture:
        picture(a.picture)
        print(f"picture written to {a.picture}")


if __name__ == "__main__":
    main()
