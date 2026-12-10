"""
wind_study.py  --  Steam 170-PWR: wind along and across the track, the casing's joints and gaps, what holds the end
caps on, and where the flue gas and exhaust steam go

    python wind_study.py                                     (the estimates that need no airflow run: numpy, scipy)
    python wind_study.py --closed RUN --still RUN --yaw RUN [--out renders/wind]           (the airflow results too)

RUN is a run folder written by casing_cfd.py for the covered casing: --closed with its openings shut, --still with
--openings, and --yaw with --openings --full --yaw 15.  The pictures also need matplotlib.  Everything marked ASSUMED
is a round figure chosen here, not designed or measured.  See WIND_AND_OPENINGS.md.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
from dataclasses import replace

import casing_cfd as F
import casing_geometry as G
import cooling_study as K
import steam170_cad as C
import stoke_bank_sim as S

MPH170 = 170.0 * S.MPH
V_DESIGN = 175.0 * S.MPH                  # the governor speed, for the loads on the caps
RHO = F.RHO
CASING_CDA = 1.244                        # m2, covered casing, main airflow mesh (CASING.md)

# panel joints and gaps
PANEL_JOINTS = 8                          # ASSUMED: joints in the fixed casing, besides the two at the end caps
SHIELD = 1.0 / 3.0                        # ASSUMED: share of the full air pressure that a step of about a millimetre feels
JOINT_CDA = (0.02, 0.05, 0.15)            # m2, ASSUMED: low, carried and high allowance for steps and sealed gaps

# end cap fixings
INERTIA_G = 3.0                           # ASSUMED: shock on a cap, in any direction
SAFETY = 3.0                              # ASSUMED: factor on the sum of the loads
LATCHES = 6                               # ASSUMED: latches round each cap, sized to hold with one of them undone

# crosswind
HALF_TRACK = 0.75                         # m, half the distance between the two wheels' contact points
BOGIE_X = C.BOGIE_X                       # m, bogie centres at +/- this
UNLOAD_LIMIT = 0.9                        # share of a windward wheel load lost: the usual approval limit (see the document)

# heat
AMBIENT_C = 20.0
CP_AIR, CP_WATER, CP_VAPOUR, LATENT = 1.005, 4.19, 1.86, 2501.0          # kJ/(kg K), kJ/kg at 0 C
SOFTEN_C = (120.0, 180.0)                 # common carbon-fibre resins soften somewhere in this range (general knowledge)


def q(speed):
    return 0.5 * RHO * speed * speed


# --------------------------------------------------------------------------- 1. wind along the track
def spare_n(headwind, grade, cd=S.Params.cd):
    """Thrust to spare at 170 mph, N, with a headwind (negative: a following wind) on the given down gradient."""
    p = S.finalise(S.Params(cd=cd, headwind=headwind))
    force = min(S.drive_full(MPH170, p)[0], S.f_adh(MPH170, p))
    drag = S.resist_mech(MPH170, p) + S.resist_aero(MPH170, p) + S.intake_drag(MPH170, p)
    return force - drag + p.m_tot * S.G * grade


def headwind_limit(grade, cd=S.Params.cd):
    lo, hi = -20.0, 60.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if spare_n(mid, grade, cd) > 0.0 else (lo, mid)
    return lo


def run_to_170(headwind, flat, cd=S.Params.cd):
    p = S.finalise(S.Params(cd=cd, headwind=headwind))
    if flat:
        p = replace(p, grade=0.0)
    r = S.run_accel(p, stop_at_mph=170.0)
    e = r["ev"].get("170")
    if e:
        return f"{e['t']:6.1f} s {e['x'] / 1000:6.2f} km {e['water']:4.0f} kg of water"
    return f"not reached (peaks at {r['peak_v'] / S.MPH:.1f} mph)"


def along_the_track():
    print(f"\n1. Wind along the track ({C.OPERATING_MASS / 1000:g} t; + is a headwind, - a following wind)")
    print(f"   thrust to spare at 170 mph in still air: {spare_n(0.0, 0.0):.0f} N level, "
          f"{spare_n(0.0, S.Params.grade):.0f} N down the 1 in 200 bank")
    for label, cd in (("at the design drag, Cd 0.52", S.Params.cd), ("at the simulated drag, Cd 0.28", CASING_CDA / 4.45)):
        level, bank = headwind_limit(0.0, cd), headwind_limit(S.Params.grade, cd)
        print(f"   {label}: 170 mph is out of reach with a headwind over {level:.1f} m/s ({level / S.MPH:.0f} mph) on the "
              f"level, {bank:.1f} m/s ({bank / S.MPH:.0f} mph) down the bank")
    for w in (-3.0, 0.0, 1.0, 3.0, 5.0):
        print(f"   wind {w:+.0f} m/s:  level {run_to_170(w, True):<48}  bank {run_to_170(w, False)}")


# --------------------------------------------------------------------------- 2 and 3. joints, gaps and end caps
def section(x):
    """Outline area (m2) and length round it (m) of the casing's cross-section at x."""
    _, w, t, b, rt = G.at(G.STATIONS["casing_covered"], x)
    pts = G.section_points(w, t, b, rt, 0.8 * rt)
    pairs = list(zip(pts, pts[1:] + pts[:1]))
    area = 0.5 * abs(sum(a[0] * c[1] - c[0] * a[1] for a, c in pairs))
    return area, sum(math.dist(a, c) for a, c in pairs)


def joint_length():
    step = 2 * G.CAP_X / (PANEL_JOINTS + 1)
    inside = [-G.CAP_X + step * (i + 1) for i in range(PANEL_JOINTS)]
    return sum(section(x)[1] for x in [-G.CAP_X, *inside, G.CAP_X])


def joints_and_gaps():
    length = joint_length()
    print("\n2. Panel joints and gaps (a paper estimate; the airflow model's skin is smooth)")
    print(f"   {PANEL_JOINTS} panel joints and 2 cap joints: {length:.0f} m of joint across the airflow")
    full = length * 0.001
    print(f"   a step of 1 mm facing forwards round every one: at most {full:.3f} m2 of drag area, about "
          f"{full * SHIELD:.3f} m2 once the slowed air next to the skin is allowed for")
    spare = spare_n(0.0, 0.0)
    for label, cda in zip(("low", "carried", "high"), JOINT_CDA):
        n = q(MPH170) * cda
        print(f"   allowance, {label:<7} {cda:.2f} m2: {n:3.0f} N at 170 mph, {n / spare * 100:3.0f} % of the level-track "
              f"spare thrust; it would be {cda / (S.Params.cd * 4.45) * 100:.1f} % of the 2.31 m2 the speeds use")


def cap(end):
    """(joint area m2, skin area m2, mass kg) of the front or rear end cap."""
    x = G.CAP_X if end == "front" else -G.CAP_X
    skin = sum(a for a, px, _ in G.skin_panels("casing_covered") if (px > G.CAP_X if end == "front" else px < -G.CAP_X))
    mass = skin * G.SKIN_KG_M2_CARRIED
    if end == "rear":
        mass += next(i for i in C.ITEMS if i.name.startswith("Drag parachute")).kg
    return section(x)[0], skin, mass


def cap_fixings(still, yaw):
    print("\n3. End cap fixings (loads at the 175 mph governor speed, added as if they all pulled the same way)")
    scale = q(V_DESIGN) / q(F.U_INF)
    for end, key in (("front", "capFront"), ("rear", "capRear")):
        area, skin, mass = cap(end)
        pressure = q(V_DESIGN) * area
        shock = INERTIA_G * mass * S.G
        air, where = 0.0, "no airflow result"
        for run, label in ((still, "still air"), (yaw, "crosswind")):
            if run:
                load = run["loads"][key]
                f = scale * math.sqrt(sum(load[f"force_{a}"] ** 2 for a in "xyz"))
                if f > air:
                    air, where = f, label
        total = air + pressure + shock
        each = total * SAFETY / (LATCHES - 1)
        print(f"   {end} cap: joint {area:.2f} m2, skin {skin:.1f} m2, about {mass:.0f} kg")
        print(f"     airflow {air / 1000:.1f} kN ({where}) + full air pressure inside {pressure / 1000:.1f} kN + "
              f"{INERTIA_G:.0f} g shock {shock / 1000:.1f} kN = {total / 1000:.1f} kN")
        print(f"     times {SAFETY:.0f} for safety: {total * SAFETY / 1000:.0f} kN, {each / 1000:.1f} kN for each of "
              f"{LATCHES} latches with one undone")


# --------------------------------------------------------------------------- airflow results
def load_run(path):
    if not path:
        return None
    with open(os.path.join(path, "results.json"), encoding="utf-8") as f:
        out = json.load(f)
    out["path"] = path
    return out


def read_cut(path, field, plane):
    import numpy as np
    files = sorted(glob.glob(os.path.join(path, "postProcessing", "cuts", "*", f"{field}_{plane}.raw")),
                   key=lambda p: float(os.path.basename(os.path.dirname(p))))
    return np.loadtxt(files[-1], comments="#")


def temperature(path, plane, info):
    """(x, y, z, C) of the air on one slice of a run, from how much of the flue and exhaust tracers is in it."""
    flue = read_cut(path, "sFlue", plane)
    steam = read_cut(path, "sExh", plane)
    return flue[:, 0], flue[:, 1], flue[:, 2], mix_temperature(flue[:, 3], steam[:, 3], info)


def mix_temperature(flue_share, steam_share, flows):
    """Temperature of a mixture of outside air, flue gas and exhaust steam, C, allowing for the steam condensing.  The
    tracer shares are taken as mass shares, which overstates the heat: the model's jets carry more mass than the real
    ones, since they are outside air blown with the real jets' push."""
    import numpy as np
    sf = np.clip(flue_share, 0.0, 1.0)
    se = np.clip(steam_share, 0.0, 1.0 - sf)
    dry = 1.0 - se                                                       # air and flue gas, kg per kg
    heat = (dry - sf) * CP_AIR * AMBIENT_C + sf * CP_AIR * flows["flue_c"] + se * (LATENT + CP_VAPOUR * flows["exhaust_c"])
    lo = np.full(sf.shape, AMBIENT_C - 1.0)
    hi = np.full(sf.shape, flows["flue_c"] + 1.0)
    for _ in range(50):
        t = 0.5 * (lo + hi)
        p_sat = 0.61094 * np.exp(17.625 * t / (t + 243.04))              # kPa (Magnus form)
        room = np.where(p_sat < 100.0, 0.622 * p_sat / np.maximum(101.325 - p_sat, 1e-9) * dry, np.inf)
        vapour = np.minimum(se, room)
        h = dry * CP_AIR * t + vapour * (LATENT + CP_VAPOUR * t) + (se - vapour) * CP_WATER * t
        lo, hi = np.where(h < heat, t, lo), np.where(h < heat, hi, t)
    return 0.5 * (lo + hi)


def skin_heat(run, info):
    """Where the hot air touches the skin: [(part of the skin, hottest C there)], and how far aft each limit reaches."""
    import numpy as np
    x, _, z, t = temperature(run["path"], "skin", info)
    parts = [("canopy behind the exhaust", (x < C.DUCT_X0 - 0.05) & (x > 0.0) & (z > 1.75)),
             ("roof behind the flues", (x < -0.62) & (x > -3.0) & (z > 1.75)),
             ("roof further aft", (x <= -3.0) & (x > -G.CAP_X) & (z > 1.45)),
             ("rear cap (the parachute is in it)", x <= -G.CAP_X)]
    hottest = [(name, float(t[m].max()) if m.any() else AMBIENT_C) for name, m in parts]
    reach = [(limit, float(x[t >= limit].min()) if np.any(t >= limit) else None) for limit in SOFTEN_C]
    return hottest, reach


def outlets(closed, still, info):
    print("\n4. The roof outlets and burner intakes, in still air at 170 mph (airflow model)")
    if closed:
        change = still["total"]["cda"] - closed["total"]["cda"]
        print(f"   drag area {closed['total']['cda']:.3f} m2 shut, {still['total']['cda']:.3f} m2 open: "
              f"{change:+.3f} m2 ({q(MPH170) * change:+.0f} N at 170 mph); the swing over the last iterations is "
              f"{closed['total']['spread']:.3f} and {still['total']['spread']:.3f}")
    for name, hole in still["holes"].items():
        way = "out" if hole["out_of_body_m3_s"] > 0 else "in"
        both = 2 if name in ("flue", "exhaust") else 1
        extra = ""
        if name.startswith("intake"):
            extra = (f"; {hole['flue_share'] * 100:.2f} % of it is flue gas, "
                     f"{hole['exhaust_share'] * 100:.2f} % exhaust steam")
        print(f"   {name:<8} {abs(hole['out_of_body_m3_s']) * both:.2f} m3/s {way}{extra}")
    hottest, reach = skin_heat(still, info)
    for name, t in hottest:
        print(f"   hottest skin, {name:<36} {t:4.0f} C")
    for limit, x in reach:
        print(f"   skin over {limit:.0f} C: " + (f"as far aft as x = {x:.1f} m" if x is not None else "none"))


# --------------------------------------------------------------------------- 5. crosswind
class Crosswind:
    """Loads at 170 mph for any crosswind, from the still-air run and the one run at an angle: the load per unit of
    air pressure is taken to change in step with the angle of the air to the track."""

    def __init__(self, still, yaw):
        self.beta_test = math.radians(yaw["yaw_deg"])
        self.w_test = F.U_INF * math.tan(self.beta_test)
        q_test = q(math.hypot(F.U_INF, self.w_test))
        keys = [f"{k}_{a}" for k in ("force", "moment") for a in "xyz"]
        self.c0 = {k: still["loads"]["total"][k] / q(F.U_INF) for k in keys}
        self.c1 = {k: yaw["loads"]["total"][k] / q_test for k in keys}

    def loads(self, w):
        share = math.atan2(w, F.U_INF) / self.beta_test
        return {k: (self.c0[k] + (self.c1[k] - self.c0[k]) * share) * q(math.hypot(F.U_INF, w)) for k in self.c0}

    def unloading(self, w):
        """Share of the windward wheel load lost: (whole vehicle, front bogie, rear bogie)."""
        f = self.loads(w)
        weight = C.OPERATING_MASS * S.G
        total = (-f["moment_x"] + HALF_TRACK * f["force_z"]) / (HALF_TRACK * weight)
        out = [total]
        for end in (1.0, -1.0):                                             # front bogie at +x
            lift = 0.5 * (f["force_z"] - end * f["moment_y"] / BOGIE_X)
            side = 0.5 * (f["force_y"] + end * f["moment_z"] / BOGIE_X)
            roll = f["moment_x"] * (side / f["force_y"] if abs(f["force_y"]) > 1.0 else 0.5)
            out.append((-roll + HALF_TRACK * lift) / (HALF_TRACK * weight / 2))
        return out

    def limit_wind(self):
        lo, hi = 0.0, 90.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if max(self.unloading(mid)[1:]) < UNLOAD_LIMIT else (lo, mid)
        return lo


def crosswind(still, yaw, info):
    c = Crosswind(still, yaw)
    f = c.loads(c.w_test)
    print(f"\n5. Crosswind at 170 mph: the run at {yaw['yaw_deg']:.0f} degrees, a {c.w_test:.1f} m/s "
          f"({c.w_test / S.MPH:.0f} mph) wind straight across the track")
    t = yaw["loads"]["total"]
    print(f"   side force {f['force_y'] / 1000:.1f} kN, lift {f['force_z'] / 1000:.1f} kN "
          f"({still['loads']['total']['force_z'] / 1000:.1f} kN in still air), rolling moment about the rail head "
          f"{-f['moment_x'] / 1000:.1f} kNm; swings over the last iterations {t['force_y_spread'] / 1000:.1f} kN, "
          f"{t['force_z_spread'] / 1000:.1f} kN, {t['moment_x_spread'] / 1000:.1f} kNm")
    drag_still, drag_yaw = -still["loads"]["total"]["force_x"], -f["force_x"]
    print(f"   drag along the track {drag_yaw / 1000:.2f} kN against {drag_still / 1000:.2f} kN in still air "
          f"({(drag_yaw - drag_still) / q(MPH170):+.2f} m2 of drag area)")
    for w in (5.0, 10.0, c.w_test, 25.0, 30.0):
        total, front, rear = c.unloading(w)
        extra = -c.loads(w)["force_x"] - drag_still
        mark = "  (the run)" if abs(w - c.w_test) < 1e-6 else ""
        print(f"   {w:4.1f} m/s ({w / S.MPH:3.0f} mph): windward wheel load lost {total * 100:3.0f} % overall, "
              f"{front * 100:3.0f} % front bogie, {rear * 100:3.0f} % rear; {extra:+5.0f} N of drag{mark}")
    w = c.limit_wind()
    print(f"   the worst bogie reaches {UNLOAD_LIMIT * 100:.0f} % at about {w:.0f} m/s ({w / S.MPH:.0f} mph)"
          + ("; that is beyond the one angle run, so it is only a guide" if w > c.w_test * 1.001 else ""))
    holes = yaw["holes"]
    for name, label in (("intakeP", "downwind intake"), ("intakeN", "upwind intake")):
        h = holes[name]
        print(f"   {label}: {abs(h['out_of_body_m3_s']):.2f} m3/s in, {h['flue_share'] * 100:.2f} % flue gas, "
              f"{h['exhaust_share'] * 100:.2f} % exhaust steam")
    hottest, reach = skin_heat(yaw, info)
    print("   hottest skin: " + ", ".join(f"{name} {t_:.0f} C" for name, t_ in hottest))
    return c


# --------------------------------------------------------------------------- pictures
def hot_air_picture(still, yaw, info, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.colors import LinearSegmentedColormap, Normalize

    import casing_charts as H

    cmap = LinearSegmentedColormap.from_list("heat", ["#f4f4f4", "#fbd3b0", "#f47230", "#a8321e", "#4a1210"], N=256)
    norm = Normalize(AMBIENT_C, 200.0)
    fig = plt.figure(figsize=(10.0, 6.4), dpi=160)
    grid = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.35], hspace=0.32)

    x, _, z, t = temperature(still["path"], "centre", info)
    near = (x > -12.0) & (x < 7.5) & (z < 4.2)
    ax = fig.add_subplot(grid[0])
    ax.set_facecolor("#3a3a3a")
    m = ax.tripcolor(H.triangulate(x[near], z[near]), t[near], shading="gouraud", cmap=cmap, norm=norm, rasterized=True)
    ax.set_xlim(-11.0, 7.0)
    ax.set_ylim(-0.17, 3.3)
    ax.set_aspect("equal")
    ax.set_title("Still air, side view down the middle; travelling to the right", loc="left", fontsize=11)
    for px, label in (((C.DUCT_X0 + C.DUCT_X1) / 2, "turbine exhaust"), (C.BOIL_CX, "flue outlets")):
        ax.annotate(label, xy=(px, 2.08), xytext=(px + (0.9 if px > 0 else -0.5), 2.9), fontsize=10,
                    ha="left" if px > 0 else "right", arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.9))

    _, y, z, t = temperature(yaw["path"], "cross", info)
    near = (np.abs(y) < 6.0) & (z < 4.2)
    low = fig.add_subplot(grid[1])
    low.set_facecolor("#3a3a3a")
    low.tripcolor(H.triangulate(y[near], z[near]), t[near], shading="gouraud", cmap=cmap, norm=norm, rasterized=True)
    low.set_xlim(-2.4, 5.4)
    low.set_ylim(-0.17, 3.3)
    low.set_aspect("equal")
    wind = F.U_INF * math.tan(math.radians(yaw["yaw_deg"]))
    low.set_title(f"A {wind:.0f} m/s ({wind / S.MPH:.0f} mph) crosswind from the left: a slice across the roof "
                  "3.5 m behind the middle", loc="left", fontsize=11)

    for a in (ax, low):
        a.set_xticks([])
        a.set_yticks([])
        for s in a.spines.values():
            s.set_visible(False)
    bar = fig.colorbar(m, ax=[ax, low], orientation="horizontal", fraction=0.05, pad=0.06, extend="max",
                       ticks=[20, 60, 100, 120, 160, 200])
    bar.set_label("air temperature, °C (an upper estimate; carbon-fibre resins soften from about 120 °C)")
    bar.outline.set_visible(False)
    fig.savefig(path, facecolor="white", bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


def crosswind_chart(c, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 11})
    top = max(c.limit_wind() * 1.12, 25.0)
    winds = [top * i / 100 for i in range(101)]
    worst = [max(c.unloading(w)[1:]) * 100 for w in winds]
    fig, ax = plt.subplots(figsize=(10.0, 3.8), dpi=160)
    tested = [i for i, w in enumerate(winds) if w <= c.w_test]
    ax.plot([winds[i] for i in tested] + [c.w_test], [worst[i] for i in tested] + [max(c.unloading(c.w_test)[1:]) * 100],
            color="#257de0", linewidth=2.0)
    beyond = [(c.w_test, max(c.unloading(c.w_test)[1:]) * 100)] + [(w, v) for w, v in zip(winds, worst) if w > c.w_test]
    ax.plot([b[0] for b in beyond], [b[1] for b in beyond], color="#257de0", linewidth=2.0, linestyle=(0, (4, 3)))
    ax.plot([c.w_test], [beyond[0][1]], "o", color="#257de0", markersize=8, markeredgecolor="white", markeredgewidth=2)
    ax.annotate(f"the airflow run: {c.w_test:.0f} m/s, {beyond[0][1]:.0f} %", xy=(c.w_test, beyond[0][1]),
                xytext=(10, -14), textcoords="offset points", fontsize=10)
    ax.axhline(UNLOAD_LIMIT * 100, color="#666666", linewidth=1.0)
    ax.text(0.3, UNLOAD_LIMIT * 100 + 2, f"approval limit, {UNLOAD_LIMIT * 100:.0f} %", color="#666666", fontsize=10)
    ax.set_xlim(0, top)
    ax.set_ylim(0, 105)
    ax.set_xlabel("wind straight across the track, m/s (dashed: beyond the angle that was run)", color="#666666")
    ax.set_ylabel("load lost from the upwind wheels, %", color="#666666")
    ax.set_title("Crosswind at 170 mph: the worse of the two bogies", loc="left", fontsize=12)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#c2c2c2")
    ax.tick_params(length=0, colors="#666666")
    ax.yaxis.grid(True, color="#e7e7e7", linewidth=0.8)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="wind, joints, end caps and the roof outlets")
    ap.add_argument("--closed", help="airflow run of the covered casing with its openings shut")
    ap.add_argument("--still", help="airflow run with --openings")
    ap.add_argument("--yaw", help="airflow run with --openings --full --yaw 15")
    ap.add_argument("--out", help="folder for the two pictures")
    a = ap.parse_args(argv)
    closed, still, yaw = load_run(a.closed), load_run(a.still), load_run(a.yaw)
    info = K.openings(S.finalise(S.Params(grade=0.0)))
    flows = dict(flue_c=info["t_stack"], exhaust_c=info["ex"]["t_c"])

    along_the_track()
    joints_and_gaps()
    cap_fixings(still, yaw)
    if still:
        outlets(closed, still, flows)
    if still and yaw:
        c = crosswind(still, yaw, flows)
        for name, run in (("still", still), ("crosswind", yaw)):
            print(f"   mesh, {name}: {run['mesh']['cells']:,} cells, {run['mesh']['failed_checks']} failed check(s)")
        if a.out:
            os.makedirs(a.out, exist_ok=True)
            hot_air_picture(still, yaw, flows, os.path.join(a.out, "Steam170_PWR_hot_air.png"))
            crosswind_chart(c, os.path.join(a.out, "Steam170_PWR_crosswind.png"))
            print("\npictures written to", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
