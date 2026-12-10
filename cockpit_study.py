"""
cockpit_study.py  --  Steam 170-PWR: the sums and pictures for a Formula 1 cockpit for the crew

    python cockpit_study.py                                                              (numpy and scipy)
    python cockpit_study.py --picture renders/cockpit/Steam170_PWR_f1_cockpit.png        (also matplotlib)

It shows that Formula 1's safety design fits inside the raised roof, as the 3D model now carries it, works out the
few safety figures that sums can give, and, for the options not taken, what lying back with the canopy gone, or
seating the crew at the back, would do.  Whether the crew would survive a crash is not something a sum like this
can show.  See F1_COCKPIT.md and REAR_CAB.md.
"""
from __future__ import annotations

import argparse
import math
import os

import steam170_cad as C
import stoke_bank_sim as S

MPH170 = 170.0 * S.MPH
GRAVITY = 9.81
MASS_KG = S.Params.m
CANOPY_AREA_M2 = 0.35                  # frontal area the canopy adds (CAB_VARIANT.md)
CANOPY_SKIN_M2 = 4.5                   # canopy skin above the roof line, measured on the casing surface
LIGHTER_KG = 200.0                     # a generous guess at what an F1-style cab could save, to see what it buys
# ASSUMED. The hip joint is 18 cm above the floor's top: the body's 16 cm radius there, and a 2 cm seat shell
F1_POSTURE = dict(trunk_deg=40.0, thigh_deg=25.0, foot_deg=70.0, hip_x=3.08, hip_z=1.18, ankle_z=1.16)
SEAT_BEFORE = dict(hip_x=C.POSTURE["hip_x"] - 0.06)       # the seat before the safety kit: it moved 6 cm forward
F1_CAR_KG, F1_CAR_KMH = 800.0, 350.0   # general knowledge: a Formula 1 car with its driver, near top speed
SLIDE_G = 0.5                          # ASSUMED: how hard a vehicle sliding on ballast and earth slows
BIRD_KG = 1.0
HALO_KN = 116.0                        # the downward load a Formula 1 halo is tested to, as reported (F1_COCKPIT.md)
CREW_X = (C.CAB_X0, 4.07)              # from the fire bulkhead's cab face to the front crush zone
# the crew at the back, driving by screen (REAR_CAB.md)
G_LIMIT = 30.0                         # ASSUMED: average g a harnessed crew might come through
FUEL_FWD = (2.40, 3.30)                # ASSUMED: where the fuel tanks go if the crew take their place at the back
REAR_BULKHEAD_X = -2.30
CAP_CRUSH_M = C.NOSE_X2 - C.HALF_L     # the crush nose in the 1.6 m front cap, as modelled (its length is assumed)


def posture(change=None):
    """Where the CAD's crew figure reaches in a seating position: heights above rail and positions along the vehicle."""
    keep = dict(C.POSTURE)
    C.POSTURE.update(change or {})
    try:
        p = C.crew_posture()
        r = C.POSTURE
        hx, hz = p["head"]
        above = min(C.top_z(hx + d, C.CREW_Y1) for d in (-r["r_head"], 0.0, r["r_head"])) - C.SHELL_T - hz - r["r_head"]
        return dict(back=r["trunk_deg"], helmet=hz + r["r_head"], eye=p["eye"], head=p["head"], above=above,
                    head_back=hx - r["r_head"], toes=p["toe"][0] + r["r_foot"], figure=p)
    finally:
        C.POSTURE.clear()
        C.POSTURE.update(keep)


def run(**change):
    """170 mph on flat track and down the bank, as (seconds, km) or None, and the spare thrust on the flat, N."""
    flat = S.finalise(S.Params(grade=0.0, **change))
    out = []
    for p in (flat, S.finalise(S.Params(**change))):
        e = S.run_accel(p, stop_at_mph=170.0)["ev"].get("170")
        out.append((e["t"], e["x"] / 1000.0) if e else None)
    spare = S.drive_full(MPH170, flat)[0] - (S.resist_mech(MPH170, flat) + S.resist_aero(MPH170, flat)
                                             + S.intake_drag(MPH170, flat))
    return out[0], out[1], spare


def speed_cases():
    area = S.Params.area - CANOPY_AREA_M2
    return (("as published", run()),
            (f"{LIGHTER_KG:.0f} kg lighter", run(m=MASS_KG - LIGHTER_KG)),
            ("canopy gone, cockpit adds no drag", run(area=area)))


def picture(path, before, now):
    """Side view of the cab before the safety kit, and as modelled now with the Formula 1 design."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon, Rectangle
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 11})
    line, faint, crew, helmet, safe = "#333333", "#aaaaaa", "#8a8f98", "#e0a800", "#d03b3b"
    cell, hatch = "#00a888", "#f47230"
    nose_x, roof_z = C.X_NOSE_TAPER, C.ROOF_FULL_Z
    (x2, z2), (x3, z3) = C.CAN_PTS[-2], C.CAN_PTS[-1]          # the canopy stops where it meets the nose roof
    nose = (roof_z - C.ROOF_NOSE_Z) / (C.HALF_L - nose_x)
    fall = (z2 - z3) / (x3 - x2)
    meet = (z2 + fall * x2 - roof_z - nose * nose_x) / (fall - nose)
    canopy = list(C.CAN_PTS[:-1]) + [(meet, roof_z - nose * (meet - nose_x))]

    fig, (top, low) = plt.subplots(2, 1, figsize=(10.0, 9.0), dpi=150)

    def label(ax, text, at, to, ha="left"):
        ax.annotate(text, xy=to, xytext=at, ha=ha, va="center", fontsize=10,
                    arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.9), zorder=9)

    def figure(ax, post):
        for name, a, b, r in post["figure"]["capsules"]:
            colour = helmet if name == "head" else crew
            for q in (a, b):
                ax.add_patch(Circle(q, r, color=colour, zorder=4))
            if a != b:
                length = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, nz = -(b[1] - a[1]) / length * r, (b[0] - a[0]) / length * r
                ax.add_patch(Polygon([(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz),
                                      (a[0] - nx, a[1] - nz)], closed=True, color=colour, zorder=4))

    for ax, title, post in ((top, "Before the safety kit", before),
                            (low, "In the 3D model now: the Formula 1 design inside the same roof (seats 6 cm further "
                                  "forward)", now)):
        ax.set_xlim(1.78, 4.82)
        ax.set_ylim(0.88, 2.20)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=12.5, pad=2)
        ax.add_patch(Rectangle((1.78, C.KEEP_Z), C.HALF_L - 1.78, C.DECK_Z1 - C.KEEP_Z, color=line))     # floor
        ax.add_patch(Rectangle((CREW_X[1], 1.02), 0.58, 0.20, fill=False, hatch="////", color="#666666"))  # crush
        ax.add_patch(Rectangle((2.32, 1.02), 0.02, 0.84, color=line, zorder=5))                            # bulkhead
        ax.plot([1.78, 4.81], [roof_z, roof_z], color=faint, linewidth=0.8, linestyle=(0, (2, 4)), zorder=1)
        ax.text(1.80, roof_z - 0.045, f"roof height {roof_z:.2f} m", fontsize=9, color="#666666")
        ax.plot([1.78, nose_x, C.HALF_L, C.HALF_L], [roof_z, roof_z, C.ROOF_NOSE_Z, C.DECK_Z1], color=line,
                linewidth=1.4)
        ax.plot(*zip(*canopy), color=line, linewidth=2.4, zorder=5)
        ax.plot([C.HATCH_X0, C.HATCH_X1], [C.CAN_PTS[1][1]] * 2, color=hatch, linewidth=5, zorder=6)
        figure(ax, post)

    label(top, "fire bulkhead", (1.82, 1.45), (2.32, 1.45))
    label(top, "canopy with its escape hatch", (3.52, 2.13), (3.12, 2.10))
    label(top, "crush zone: for\nlow speeds only", (4.74, 1.55), (4.40, 1.22), "right")

    # the Formula 1 design as the model carries it: hoops, halo bar, head restraint, crew's air, side exit.  The cell
    # tint is a sketch: its stiffening has a weight and no shape.
    def part(name):
        a = next(s for s in C.SOLIDS if s.name == name).aabb
        return (a[0], a[4]), a[1] - a[0], a[5] - a[4]

    low.add_patch(Polygon([(2.36, 1.00), (2.36, 1.90), (2.50, 1.90), (C.HOOPF_X0, C.HOOPF_Z1), (CREW_X[1], 1.38),
                           (CREW_X[1], 1.00)], closed=True, color=cell, alpha=0.16, zorder=2))
    for x, top_z, z in ((C.HOOP_X0, C.HOOP_Z1, 5), (C.HOOPF_X0, C.HOOPF_Z1, 3)):
        low.add_patch(Rectangle((x, C.CAB_Z0), C.HOOP_T, top_z - C.CAB_Z0, color=safe, zorder=z))
    for d in C.DETAILS:
        if d.name.startswith("hoop_bar_") and d.name.endswith("_P"):
            low.add_patch(Polygon(d.v[2], closed=True, color=safe, zorder=6))
    xz, w, h = part("headrest_P")
    low.add_patch(Rectangle(xz, w, h, facecolor="#7a1f1f", edgecolor="white", linewidth=0.8, zorder=7))
    xz, w, h = part("breathair")
    low.add_patch(Rectangle(xz, w, h, color=hatch, zorder=6))
    low.add_patch(Rectangle((C.EXIT_X0, C.EXIT_Z0), C.EXIT_X1 - C.EXIT_X0, C.EXIT_Z1 - C.EXIT_Z0, fill=False,
                            edgecolor=safe, linewidth=1.4, linestyle="--", zorder=7))
    label(low, "roll hoop behind\nthe heads", (1.80, 1.58), (2.39, 1.55))
    label(low, "head restraint", (1.80, 2.07), (2.40, 1.91))
    label(low, "halo bar round\nthe helmets", (3.62, 2.04), (3.10, 1.94))
    label(low, "escape hatch, as before", (2.55, 2.17), (2.75, 2.11))
    label(low, "front hoop,\nover the knees", (4.80, 1.62), (3.57, 1.52), "right")
    label(low, "second way out:\na hatch in each side", (4.80, 1.89), (3.16, 1.70), "right")
    label(low, "crew's own air", (1.80, 1.07), (2.55, 1.09))
    label(low, "survival cell", (1.80, 1.26), (2.48, 1.22))
    label(low, "six-point harness\n(not drawn)", (1.80, 1.43), (2.75, 1.41))
    fig.text(0.5, 0.012, "Side view through one seat, cab end on the right, to the 3D model's sizes. The kit is in the "
             "model as space and weight allowances: nothing is designed.", ha="center", fontsize=9.5, color="#666666")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.97, bottom=0.04, hspace=0.08)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def impact_mph(crush_m):
    """The fastest head-on hit that stops within crush_m at G_LIMIT, if the structure crushed perfectly evenly."""
    return math.sqrt(2.0 * G_LIMIT * GRAVITY * crush_m) / S.MPH


def rear_cab_shift():
    """kg that moves from the front bogie to the rear when the crew's end and the fuel change places."""
    cab = ("Crew", "Cab structure", "Seats and", "Instrumentation", "Cab fresh", "Fire detection", "Roll hoops",
           "Head restraints", "Second way out", "Impact-tested screen", "Cab sealing")
    moves = {}
    for item in C.ITEMS:
        if item.name.startswith(cab):
            moves[item.name] = -item.x
        elif item.name.startswith(("Fire and blast bulkhead", "Fire wall brought", "Lagging on the cab")):
            moves[item.name] = REAR_BULKHEAD_X
        elif item.name.startswith("LPG tanks"):
            moves[item.name] = sum(FUEL_FWD) / 2
    assert len(moves) == 16, moves
    return -sum(i.kg * (moves[i.name] - i.x) for i in C.ITEMS if i.name in moves) / (2 * C.BOGIE_X)


def layout_picture(path):
    """Side view of the whole vehicle: crew at the front as modelled, and at the back watching a screen."""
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

    def span(*names):
        boxes = [p.aabb for p in C.SOLIDS if p.name.split("_")[0] in names]
        return (min(b[0] for b in boxes), max(b[1] for b in boxes),
                min(b[4] for b in boxes), max(b[5] for b in boxes))

    def canopy(sign):
        """The raised roof over the crew, to where it meets the casing; sign -1 puts it at the tail."""
        pts = [(sign * x, z) for x, z in C.CAN_PTS[:-1]]
        (xa, za), (xb, zb) = C.CAN_PTS[-2], C.CAN_PTS[-1]
        for i in range(101):
            x, z = xa + (xb - xa) * i / 100, za + (zb - za) * i / 100
            if z <= G.at(stations, sign * x)[2]:
                break
        return pts + [(sign * x, z)]

    def block(ax, box, colour, text, ink="#191919"):
        a, b, lo, hi = box
        ax.add_patch(Rectangle((a, lo), b - a, hi - lo, color=colour, zorder=3))
        ax.text((a + b) / 2, (lo + hi) / 2, text, ha="center", va="center", fontsize=9, color=ink, zorder=4)

    def label(ax, text, at, to, ha="center"):
        ax.annotate(text, xy=to, xytext=at, ha=ha, va="center", fontsize=9.5,
                    arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.8), zorder=9)

    fig, (top, low, third) = plt.subplots(3, 1, figsize=(11.0, 9.4), dpi=150)
    for ax, title, sign in ((top, "Before: crew at the front, fuel at the back", 1),
                            (low, "The idea, not taken: crew at the back, facing backwards and watching a screen", -1),
                            (third, "Chosen, now in the 3D model: crew stay at the front, a crush nose in the front cap",
                             1)):
        ax.set_xlim(x0 - 0.15, x1 + 0.15)
        ax.set_ylim(-0.05, 2.75)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title + "  (travelling to the right)", fontsize=11.5, loc="left", pad=0)
        ax.add_patch(Polygon(outline, closed=True, fill=False, color="#333333", linewidth=1.3, zorder=2))
        ax.plot(*zip(*canopy(sign)), color="#333333", linewidth=1.6, zorder=2)
        for t in (-1, 1):
            for k in (-1, 1):
                ax.add_patch(Circle((t * C.BOGIE_X + k * 1.1, C.WHEEL_R), C.WHEEL_R, color="#d9d9d9", zorder=1))
        block(ax, span("tank"), "#a9d0f2", "water")
        block(ax, span("boiler"), "#f4b183", "boilers")
        block(ax, span("gearbox", "clutch"), "#c3c7cc", "gears")
        block(ax, span("turbine"), "#8d949c", "turbine")
        for name, a, b, r in posture(SEAT_BEFORE if ax is top else None)["figure"]["capsules"]:
            colour = "#e0a800" if name == "head" else "#8a8f98"
            a, b = (sign * a[0], a[1]), (sign * b[0], b[1])
            for q in (a, b):
                ax.add_patch(Circle(q, r, color=colour, zorder=5))
            if a != b:
                length = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, nz = -(b[1] - a[1]) / length * r, (b[0] - a[0]) / length * r
                ax.add_patch(Polygon([(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz),
                                      (a[0] - nx, a[1] - nz)], closed=True, color=colour, zorder=5))
        wall = C.CAB_X0 - 0.04 if sign > 0 else REAR_BULKHEAD_X - 0.02
        ax.add_patch(Rectangle((wall, 1.02), 0.04, 0.84, color="#d03b3b", zorder=6))

    lpg = span("lpg")
    block(top, lpg, "#8fce8f", "fuel")
    block(third, lpg, "#8fce8f", "fuel")
    for solid in C.SOLIDS:
        if solid.name.startswith("crush_nose_") and solid.name.endswith("_P"):
            x0n, x1n, _, _, z0n, z1n = solid.aabb
            third.add_patch(Rectangle((x0n, z0n), x1n - x0n, z1n - z0n, fill=False, hatch="////", color="#d03b3b",
                                      linewidth=1.2, zorder=6))
    for a, b in ((4.07, 4.75), (-4.75, -4.07)):
        third.add_patch(Rectangle((a, 1.02), b - a, 0.30, fill=False, hatch="////", color="#555555", zorder=6))
    label(third, "crush nose in the cap, 1.25 m,\nbolted to the chassis", (5.0, 2.40), (5.4, 1.25))
    label(third, "windscreen and\nthe F1 cell", (2.2, 2.50), (3.6, 1.87))
    block(low, (FUEL_FWD[0], FUEL_FWD[1], lpg[2], lpg[3]), "#8fce8f", "fuel")
    for ax, crush in ((top, ((4.07, 4.75), (-4.75, -4.07))), (low, ((FUEL_FWD[1], C.HALF_L), (-4.75, -4.07)))):
        for a, b in crush:
            ax.add_patch(Rectangle((a, 1.02), b - a, 0.30, fill=False, hatch="////", color="#555555", zorder=6))
    label(top, "crush zone, 0.7 m", (5.2, 2.35), (4.42, 1.30))
    label(top, "windscreen", (3.4, 2.55), (3.65, 1.84))
    label(top, "fire wall", (1.7, 2.45), (2.34, 1.80))
    label(low, "crush structure, 1.45 m", (4.9, 2.35), (4.0, 1.30))
    cam = (4.95, G.at(stations, 4.95)[2] + 0.04)
    low.add_patch(Circle(cam, 0.07, color="#257de0", zorder=7))
    label(low, "cameras", (5.7, 1.95), cam)
    low.add_patch(Rectangle((-3.36, 1.62), 0.05, 0.34, color="#257de0", zorder=7))
    label(low, "screen", (-4.4, 2.35), (-3.34, 1.90))
    label(low, "solid hood,\nno glass", (-2.6, 2.55), (-2.9, 2.10))
    label(low, "fire wall", (-1.5, 2.45), (REAR_BULKHEAD_X, 1.80))
    low.add_patch(FancyArrowPatch((-0.5, 2.02), (-1.75, 2.12), arrowstyle="-|>", mutation_scale=11,
                                  color="#f47230", linewidth=1.6, zorder=7))
    low.text(0.05, 2.30, "hot roof gas blows back\ntowards the crew", fontsize=9.5, color="#b4500f", ha="center")
    fig.text(0.5, 0.012, "To the 3D model's sizes; in the middle view the fuel and crew are moved by hand. Nothing here "
             "is designed.", ha="center", fontsize=9, color="#666666")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.97, bottom=0.03, hspace=0.12)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="the cab as a Formula 1 cockpit")
    ap.add_argument("--picture", metavar="PNG")
    ap.add_argument("--layout-picture", metavar="PNG")
    a = ap.parse_args(argv)

    energy = 0.5 * MASS_KG * MPH170 ** 2 / 1e6
    f1_energy = 0.5 * F1_CAR_KG * (F1_CAR_KMH / 3.6) ** 2 / 1e6
    print("1. Safety figures")
    print(f"  moving energy at 170 mph {energy:.0f} MJ; a Formula 1 car at {F1_CAR_KMH:.0f} km/h {f1_energy:.1f} MJ; "
          f"ours is {energy / f1_energy:.0f} times that")
    print(f"  the vehicle's own weight {MASS_KG * GRAVITY / 1000:.0f} kN: the hoops must at least hold that upside down; "
          f"a Formula 1 halo is tested to {HALO_KN:.0f} kN downward")
    print(f"  sliding to a stop from 170 mph at {SLIDE_G} g (assumed): {MPH170 / (SLIDE_G * GRAVITY):.0f} s over "
          f"{MPH170 ** 2 / (2 * SLIDE_G * GRAVITY):.0f} m")
    print(f"  a {BIRD_KG:.0f} kg bird met at 170 mph carries {0.5 * BIRD_KG * MPH170 ** 2 / 1000:.1f} kJ")

    before, now, back = posture(SEAT_BEFORE), posture(), posture(F1_POSTURE)
    print("\n2. Room for the crew (CAD crew figure; the roof beside the canopy is "
          f"{C.ROOF_FULL_Z:.2f} m, bulkhead face x {C.CAB_X0:.2f}, front crush zone from x {CREW_X[1]:.2f})")
    for label, p in (("before the safety kit", before), ("F1 design, as modelled", now), ("lying back (not taken)", back)):
        print(f"  {label:<24} back {p['back']:.0f} deg; helmet top {p['helmet']:.2f} m, eyes {p['eye'][1]:.2f} m; "
              f"above helmet {p['above'] * 100:.0f} cm, behind it {(p['head_back'] - C.CAB_X0) * 100:.0f} cm, "
              f"toes short of the crush zone {(CREW_X[1] - p['toes']) * 100:.0f} cm")
    print(f"  between the two seats {2 * C.CREW_Y0 * 100:.0f} cm; outside each seat "
          f"{(C.CAN_HW - C.SHELL_T - C.CREW_Y1) * 100:.0f} cm")

    print("\n3. The option not taken, lying back with the canopy gone: weight and speed")
    print(f"  canopy skin {CANOPY_SKIN_M2} m2: about {CANOPY_SKIN_M2 * 14:.0f} kg at 14 kg/m2, before hoops are added")
    saved = S.Params.cd * CANOPY_AREA_M2
    print(f"  canopy frontal area {CANOPY_AREA_M2} m2: {saved:.2f} m2 of drag area, "
          f"{0.5 * S.Params.rho * saved * MPH170 ** 2:.0f} N at 170 mph, before the open cockpit adds any back")
    print(f"  {'':<36}{'170 mph flat':>18}{'down the bank':>18}{'spare':>9}")
    for label, (flat, bank, spare) in speed_cases():
        said = [f"{c[0]:.0f} s, {c[1]:.1f} km" if c else "not reached" for c in (flat, bank)]
        print(f"  {label:<36}{said[0]:>18}{said[1]:>18}{spare:>7.0f} N")

    print(f"\n4. The crew at the back (head-on speed they might come through at {G_LIMIT:.0f} g, assumed)")
    for label, crush in (("before: crew at the front, no crush nose", C.HALF_L - CREW_X[1]),
                         ("crew at the back, fuel moved forward", C.HALF_L - FUEL_FWD[1]),
                         ("crew at the back, fuel somewhere else", C.HALF_L - C.CAB_X0),
                         ("as modelled: crush nose in the cap", C.HALF_L - CREW_X[1] + CAP_CRUSH_M)):
        print(f"  {label:<40} {crush:4.2f} m to crush: {impact_mph(crush):3.0f} mph")
    print(f"  stopping from 170 mph at {G_LIMIT:.0f} g needs {MPH170 ** 2 / (2 * G_LIMIT * GRAVITY):.1f} m; the force on the "
          f"nose at {G_LIMIT:.0f} g is {MASS_KG * G_LIMIT * GRAVITY / 1e6:.0f} MN")
    print(f"  moving the crew's end and the fuel across puts {rear_cab_shift():.0f} kg more on the rear bogie")

    if a.picture:
        picture(a.picture, before, now)
        print("\npicture written to", a.picture)
    if a.layout_picture:
        layout_picture(a.layout_picture)
        print("layout picture written to", a.layout_picture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
