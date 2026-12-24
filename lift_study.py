"""
lift_study.py  --  Steam 170-PWR: can a wheel lift off the rail at 170 mph?

    python lift_study.py [--picture renders/lift/Steam170_PWR_wheel_load.png]    (numpy, scipy; matplotlib to draw)

Adds up what can take weight off one wheel at the record speed: the air, in still weather and in a side wind (from the
two airflow runs in WIND_AND_OPENINGS.md), the drive and the brakes, a curve, the body shifting on its springs, and
rough track.  A first estimate on paper.  Everything marked ASSUMED is a round figure chosen here, not designed or
measured.  See LIFT.md.
"""
from __future__ import annotations

import argparse
import math
import os
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

import casing_geometry as G
import hunting_study as H
import steam170_cad as C
import stoke_bank_sim as S
import wind_study as W

MPH170 = 170.0 * S.MPH

# Loads on the covered casing with its roof outlets working, at 76 m/s (170 mph): N, and N m about the rail head under
# the vehicle's middle; x forwards, y downwind, z up.  Copied from the results of the two airflow runs described in
# WIND_AND_OPENINGS.md; wind_study.py reads the same figures from the run folders.
STILL = {"force_x": -4245.8, "force_y": 0.0, "force_z": 1949.8, "moment_x": 0.0, "moment_y": 9571.8, "moment_z": 0.0}
SIDE = {"force_x": -5834.3, "force_y": 14724.7, "force_z": 21948.4, "moment_x": -14627.1, "moment_y": -5362.4,
        "moment_z": 61431.9}
SIDE_DEG = 15.0                         # angle of the air to the track in the second run: a 46 mph side wind
AIR = W.Crosswind({"loads": {"total": STILL}}, {"yaw_deg": SIDE_DEG, "loads": {"total": SIDE}})
RUN_MPH = AIR.w_test / S.MPH            # the strongest side wind actually run

# the risk register's worst case for lift in still air (engineering_challenges.md, section 2)
REGISTER_CL, REGISTER_AHEAD = 0.20, 1.0          # lift coefficient on the plan area; how far ahead of the middle, m

H_LINK = 0.50               # m, ASSUMED: height at which each bogie pushes and holds back the body
H_CHUTE = 1.2               # m, ASSUMED: height of the brake parachute's line at the rear
CURVE_MM = 150.0            # ASSUMED: how much too little the track is tilted on the curve (cant deficiency)
RAIL_SPACING = 2.0 * W.HALF_TRACK                # m, between the two rails' contact points
FLANGE_LIMIT = 0.8          # sideways force over weight on one wheel above which it is held able to climb the rail
GUST_LIMIT_MPH = 10.0       # the side-wind limit suggested in LIFT.md
CURVE_LIMIT_MM = 100.0      # and the curve limit: tilt short by no more than this at 170 mph

# up-and-down suspension, per wheel.  ASSUMED: none of it is designed
K1, C1 = 1.0e6, 12e3                    # axle spring and damper, N/m and N s/m
K2, C2 = 80e3, 5e3                      # body spring and damper (K2 agrees with the roll stiffness in hunting_study.py)
K_TRACK, C_TRACK = 90e6, 100e3          # rail, sleepers and the wheel-rail contact
FILTER_HZ = 20.0            # forces changing faster than this are left out: too brief for a wheel to climb

# German high-speed track spectrum, up-and-down unevenness: roughness (m rad) and the two corner wave numbers (rad/m)
AV_GOOD, AV_ROUGH = 4.032e-7, 1.08e-6
OMEGA_C, OMEGA_R = 0.8246, 0.0206
ROUGH_ALLOWANCE = 1.4       # ASSUMED: more on rough track, for one rail being worse than the other, welds and the like
PEAKS = 3.0                 # the worst moment is taken as this many standard deviations

_trapz = getattr(np, "trapezoid", None) or np.trapz


@dataclass(frozen=True)
class Day:
    """What the run meets."""

    name: str
    register: bool          # lift in still air as bad as the risk register allows
    curve_mm: float         # a curve, with the side wind blowing from its inside
    av: float               # track roughness
    allowance: float        # factor on the rough-track force


FAIR = Day("As modelled: good, straight track", False, 0.0, AV_GOOD, 1.0)
FOUL = Day("Everything against it at once", True, CURVE_MM, AV_ROUGH, ROUGH_ALLOWANCE)


@lru_cache(maxsize=None)
def used_kg():
    """Water and fuel gone by the time it reaches 170 mph, from the simulator (level track: the thirstier case)."""
    p = replace(S.finalise(S.Params()), grade=0.0)
    e = S.run_accel(p, stop_at_mph=170.0)["ev"]["170"]
    return e["water"] + e["fuel"]


@lru_cache(maxsize=None)
def masses():
    return C.mass_report(verbose=False)


def standing():
    """Weight on one wheel of each bogie at the record, N."""
    return {end: (masses()[end] - used_kg() / 2.0) * S.G / 4.0 for end in ("front", "rear")}


def air(wind, end):
    """(lift N, side force N, rolling moment about the rail head N m) on one bogie in a side wind of `wind` m/s.
    end is +1 for the front bogie and -1 for the rear.  A negative rolling moment tips it downwind."""
    f = AIR.loads(wind)
    lift = 0.5 * (f["force_z"] - end * f["moment_y"] / C.BOGIE_X)
    side = 0.5 * (f["force_y"] + end * f["moment_z"] / C.BOGIE_X)
    roll = f["moment_x"] * (side / f["force_y"] if abs(f["force_y"]) > 1.0 else 0.5)
    return lift, side, roll


@lru_cache(maxsize=None)
def plan_area():
    """Area of the casing seen from above, end caps on, m2."""
    stations = G.STATIONS["casing_covered"]
    tail, nose = min(s[0] for s in stations), max(s[0] for s in stations)
    step = (nose - tail) / 2000
    return sum(2.0 * G.at(stations, tail + (i + 0.5) * step)[1] * step for i in range(2000))


def register_lift(end):
    """Lift on one bogie if still-air lift is as bad as the risk register allows, over the whole casing, N."""
    total = 0.5 * S.Params.rho * MPH170 ** 2 * plan_area() * REGISTER_CL
    return total * (0.5 + end * REGISTER_AHEAD / (2.0 * C.BOGIE_X))


def body_shift(side, roll, a_curve):
    """How far the weight on one bogie moves downwind on its springs, m, and how far it would slide with no stops."""
    m_body, _, h_body = H.body()
    m, bogie = m_body / 2.0, H.Bogie()
    free = (side + m * a_curve) / bogie.ksy
    slide = min(max(free, -G.SIDE_PLAY), G.SIDE_PLAY)                  # side stops at the play the casing allows for
    moment = -roll - side * H.Z_BODY_SPRINGS + m * a_curve * h_body    # about the level of the body springs
    lean = (moment + m * S.G * slide) / (bogie.kroll - m * S.G * h_body)
    return slide + h_body * lean, free


def drive_shift():
    """Weight the drive takes off each wheel of a leading wheelset (and adds behind) at 170 mph, N."""
    thrust = S.drive_full(MPH170, S.finalise(S.Params()))[0]
    return thrust / 2.0 * H_LINK / (2.0 * C.WB)


def braking():
    """An emergency stop from 170 mph with the parachute out: (N moved from the rear bogie to the front one,
    N moved from the trailing to the leading wheelset in each bogie, slowing in m/s2)."""
    p, bm, v = S.finalise(S.Params()), S.BrakeModel(), MPH170
    brake = min(bm.f_cap_n, S.f_adh(v, p, bm.wsp_eff))
    chute = 0.5 * p.rho * bm.chute_cda * v * v
    drag = S.resist_aero(v, replace(p, cd=min(p.cd, bm.cd_max))) + S.resist_mech(v, p)
    slowing = (brake + chute + drag) / p.m_eff
    between = (C.OPERATING_MASS * slowing * masses()["z_cg"] - chute * H_CHUTE) / (2.0 * C.BOGIE_X)
    m_bogie = 2.0 * H.Bogie().m_axle + H.Bogie().m_frame
    within = (H_LINK * (brake / 2.0 - m_bogie * slowing) + C.WHEEL_R * m_bogie * slowing) / C.WB
    return between, within, slowing


def spectrum(wave, av):
    """Up-and-down unevenness of the track, m2 per rad/m, at wave number `wave` rad/m."""
    return av * OMEGA_C ** 2 / ((wave ** 2 + OMEGA_R ** 2) * (wave ** 2 + OMEGA_C ** 2))


@lru_cache(maxsize=None)
def track_force(av, filter_hz=FILTER_HZ, k1=K1, c1=C1, speed=MPH170):
    """Standard deviation of the up-and-down force between one wheel and the rail, N: the wheel with its share of the
    wheelset, its share of the bogie frame and its share of the body, on their springs, over uneven track."""
    bogie = H.Bogie()
    mass = np.diag([bogie.m_axle / 2.0, bogie.m_frame / 4.0, H.body()[0] / 8.0])
    stiff = np.array([[K_TRACK + k1, -k1, 0.0], [-k1, k1 + K2, -K2], [0.0, -K2, K2]])
    damp = np.array([[C_TRACK + c1, -c1, 0.0], [-c1, c1 + C2, -C2], [0.0, -C2, C2]])
    wave = np.linspace(1e-3, 2.0 * math.pi * filter_hz / speed, 8000)
    omega = wave * speed
    matrix = stiff[None] + 1j * omega[:, None, None] * damp[None] - omega[:, None, None] ** 2 * mass[None]
    ground = K_TRACK + 1j * omega * C_TRACK
    push = np.zeros((len(wave), 3, 1), complex)
    push[:, 0, 0] = ground
    wheel = np.linalg.solve(matrix, push)[:, 0, 0]                     # wheel movement per metre of unevenness
    force = ground * (1.0 - wheel)
    return math.sqrt(_trapz(np.abs(force) ** 2 * spectrum(wave, av), wave))


def wheels(wind_mph, day, braked=False):
    """Load on each of the eight wheels at 170 mph, N, as what goes into it.  Keys: (bogie, wheelset, side)."""
    wind = wind_mph * S.MPH
    a_curve = S.G * day.curve_mm / 1000.0 / RAIL_SPACING
    stand, height = standing(), masses()["z_cg"]
    rough = PEAKS * day.allowance * track_force(day.av)
    between, within, _ = braking() if braked else (0.0, 0.0, 0.0)
    out = {}
    for bogie, end in (("front", 1.0), ("rear", -1.0)):
        lift, side, roll = air(wind, end)
        extra = register_lift(end) - air(0.0, end)[0] if day.register else 0.0
        sway = H.body()[0] / 2.0 * S.G * body_shift(side, roll, a_curve)[0] / (2.0 * RAIL_SPACING)
        for wheelset, lead in (("leading", 1.0), ("trailing", -1.0)):
            for where, upwind in (("upwind", 1.0), ("downwind", -1.0)):
                drive = end * between / 4.0 + lead * within / 2.0 if braked else -lead * drive_shift()
                out[bogie, wheelset, where] = {
                    "standing weight": stand[bogie],
                    "air": -lift / 4.0 + upwind * roll / (2.0 * RAIL_SPACING),
                    "more lift than modelled": -extra / 4.0,
                    "brakes" if braked else "drive": drive,
                    "body moved on its springs": -upwind * sway,
                    "curve": -upwind * stand[bogie] * (a_curve / S.G) * height / W.HALF_TRACK,
                    "rough track": -rough,
                }
    return out


def lightest(wind_mph, day, braked=False):
    """(share of its standing weight left, load N, which wheel, its parts) for the most lightly loaded wheel."""
    stand = standing()
    return min((sum(parts.values()) / stand[key[0]], sum(parts.values()), key, parts)
               for key, parts in wheels(wind_mph, day, braked).items())


def flange_ratio(wind_mph, day):
    """Sideways force over load on the front bogie's downwind leading wheel, if that one flange takes all of it."""
    side = air(wind_mph * S.MPH, 1.0)[1]
    push = side + masses()["front"] * S.G * day.curve_mm / 1000.0 / RAIL_SPACING
    return push / sum(wheels(wind_mph, day)["front", "leading", "downwind"].values())


def wind_for(day, share):
    """Side wind, mph, at which the most lightly loaded wheel is down to this share of its standing weight."""
    low, high = 0.0, 200.0
    for _ in range(50):
        mid = 0.5 * (low + high)
        low, high = (mid, high) if lightest(mid, day)[0] > share else (low, mid)
    return low


def curve_allowed(wind_mph, day):
    """The sharpest curve, as mm of tilt short, that keeps the worst flange and the lightest wheel inside limits."""
    low, high = 0.0, 800.0
    for _ in range(40):
        mid = 0.5 * (low + high)
        there = replace(day, curve_mm=mid)
        fine = flange_ratio(wind_mph, there) <= FLANGE_LIMIT and lightest(wind_mph, there)[0] >= 0.1
        low, high = (mid, high) if fine else (low, mid)
    return low


def stops_reached_mph(day):
    """Side wind, mph, at which the body reaches its side stops over the front bogie."""
    a_curve = S.G * day.curve_mm / 1000.0 / RAIL_SPACING
    for tenth in range(0, 2000):
        _, side, roll = air(tenth / 10.0 * S.MPH, 1.0)
        if body_shift(side, roll, a_curve)[1] >= G.SIDE_PLAY:
            return tenth / 10.0
    return math.inf


def weaving_mph(share):
    """Lowest speed, mph, at which weaving starts with this share of the weight left on the wheels (any tread)."""
    return min(H.onset(c, H.SOFT, creep_factor=share ** (2.0 / 3.0)) for c in H.CONICITIES) / S.MPH


def self_test():
    """The track spectrum must add up to its closed form, and an unsprung wheel must feel mass times acceleration."""
    wave = np.logspace(-5, 3, 20000)
    found = _trapz(spectrum(wave, AV_GOOD), wave) + AV_GOOD * OMEGA_C ** 2 * 1e-5 / (OMEGA_R ** 2 * OMEGA_C ** 2)
    exact = math.pi * AV_GOOD * OMEGA_C / (2.0 * OMEGA_R * (OMEGA_R + OMEGA_C))
    assert abs(found / exact - 1.0) < 0.002, (found, exact)
    m, omega = H.Bogie().m_axle / 2.0, 2.0 * math.pi * 5.0
    ground = K_TRACK + 1j * omega * C_TRACK
    ratio = abs(ground * (1.0 - ground / (ground - m * omega ** 2))) / (m * omega ** 2)
    assert abs(ratio - 1.0) < 0.01, ratio
    return [f"track unevenness {1e3 * math.sqrt(found):.2f} mm rms, closed form {1e3 * math.sqrt(exact):.2f} mm",
            f"bare wheel at 5 Hz: force {ratio:.3f} times mass x acceleration"]


def report():
    print("CHECKS")
    for line in self_test():
        print("  " + line)
    stand = standing()
    print("\nWHAT GOES IN")
    print(f"  at 170 mph, {used_kg():.0f} kg of water and fuel already used; standing weight per wheel: front "
          f"{stand['front'] / 1000:.1f} kN ({stand['front'] / S.G:,.0f} kg), rear {stand['rear'] / 1000:.1f} kN "
          f"({stand['rear'] / S.G:,.0f} kg)")
    for label, wind in (("still air", 0.0), (f"{RUN_MPH:.0f} mph side wind", AIR.w_test)):
        for name, end in (("front", 1.0), ("rear", -1.0)):
            lift, side, roll = air(wind, end)
            print(f"  {label:<18} {name:<5} bogie: lift {lift / 1000:+5.1f} kN, side force {side / 1000:+5.1f} kN, "
                  f"rolling moment {roll / 1000:+6.1f} kNm")
    print(f"  risk register's worst still-air lift ({plan_area():.1f} m2 casing, "
          f"{(register_lift(1.0) + register_lift(-1.0)) / S.G:,.0f} kg): front bogie {register_lift(1.0) / 1000:.1f} kN, rear "
          f"{register_lift(-1.0) / 1000:.1f} kN")
    between, within, slowing = braking()
    print(f"  drive at 170 mph moves {drive_shift() / 1000:.2f} kN per wheel; an emergency stop ({slowing:.2f} m/s2) moves "
          f"{between / 1000:.1f} kN from the rear bogie to the front and {within / 1000:.1f} kN between the wheelsets")
    for name, av in (("good", AV_GOOD), ("rough", AV_ROUGH)):
        print(f"  {name} track: wheel force varies by {track_force(av) / 1000:.2f} kN (standard deviation, under "
              f"{FILTER_HZ:.0f} Hz); with everything up to 100 Hz left in, {track_force(av, 100.0) / 1000:.2f} kN")
    spread = [track_force(AV_GOOD, k1=k, c1=c) / 1000 for k in (0.6e6, 2.0e6) for c in (6e3, 24e3)]
    print(f"  axle spring 0.6 to 2.0 MN/m and damper 6 to 24 kNs/m: {min(spread):.2f} to {max(spread):.2f} kN on good track")

    print("\nTHE MOST LIGHTLY LOADED WHEEL AT 170 MPH")
    print("  side wind   " + f"{FAIR.name:<44}{FOUL.name}")
    for wind in (0.0, 10.0, 20.0, 30.0, RUN_MPH):
        row = f"  {wind:4.0f} mph    "
        for day in (FAIR, FOUL):
            share, load, key, _ = lightest(wind, day)
            row += f"{load / 1000:5.1f} kN {load / S.G:6,.0f} kg {100 * share:3.0f} %  {key[0]} {key[2]:<9}    "
        print(row.rstrip())
    for day in (FAIR, FOUL):
        print(f"\nWHERE THE WEIGHT GOES, {GUST_LIMIT_MPH:.0f} MPH SIDE WIND: {day.name.upper()}")
        share, load, key, parts = lightest(GUST_LIMIT_MPH, day)
        print(f"  the {key[0]} bogie's {key[1]} {key[2]} wheel")
        for part, value in parts.items():
            print(f"    {part:<28}{value / 1000:+7.2f} kN {value / S.G:+7,.0f} kg")
        print(f"    {'left on the rail':<28}{load / 1000:+7.2f} kN {load / S.G:+7,.0f} kg  ({100 * share:.0f} %)")

    print(f"\nEMERGENCY STOP FROM 170 MPH, {GUST_LIMIT_MPH:.0f} MPH SIDE WIND")
    for day in (FAIR, FOUL):
        share, load, key, _ = lightest(GUST_LIMIT_MPH, day, braked=True)
        print(f"  {day.name:<44}{load / 1000:5.1f} kN {100 * share:3.0f} %  {key[0]} {key[1]} {key[2]}")

    print("\nHOW MUCH SIDE WIND IT TAKES (past 46 mph this carries the line beyond anything run)")
    for day in (FAIR, FOUL):
        print(f"  {day.name:<44}down to 10 % at {wind_for(day, 0.1):.0f} mph, wheel off the rail at "
              f"{wind_for(day, 0.0):.0f} mph; side stops reached at {stops_reached_mph(day):.0f} mph")
    print("\nPUSHED SIDEWAYS: SIDEWAYS FORCE OVER WEIGHT ON THE WORST FLANGE (limit "
          f"{FLANGE_LIMIT})")
    for day in (FAIR, FOUL):
        print(f"  {day.name:<44}" + "  ".join(f"{w:.0f} mph {flange_ratio(w, day):.2f}"
                                              for w in (0.0, GUST_LIMIT_MPH, RUN_MPH)))
    print(f"\nCURVES, IN A {GUST_LIMIT_MPH:.0f} MPH GUST")
    for day in (FAIR, FOUL):
        print(f"  {day.name:<44}sharpest allowed {curve_allowed(GUST_LIMIT_MPH, day):.0f} mm short")
    kept = replace(FOUL, curve_mm=CURVE_LIMIT_MM)
    print(f"  everything against it, but the curve held to {CURVE_LIMIT_MM:.0f} mm: lightest wheel "
          f"{100 * lightest(GUST_LIMIT_MPH, kept)[0]:.0f} % of its weight, flange {flange_ratio(GUST_LIMIT_MPH, kept):.2f}")
    print(f"  example: a bend tilted 150 mm that is 110 mm short at 125 mph is "
          f"{(150 + 110) * (170 / 125) ** 2 - 150:.0f} mm short at 170 mph")
    print("\nWEAVING WITH LESS WEIGHT ON THE WHEELS (lowest start speed over all treads)")
    for share in (1.0, 0.9, 0.8, 0.7):
        print(f"  {100 * share:3.0f} % of the weight: {weaving_mph(share):.0f} mph")


def picture(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#666666", "ytick.color": "#666666"})
    top = 60.0
    fig, ax = plt.subplots(figsize=(10.0, 5.0), dpi=150)
    ax.set_xlim(0.0, top)
    ax.set_ylim(-14, 100)
    ax.grid(axis="y", color="#e7e7e7", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#c2c2c2")
    ax.axhspan(-14, 0, color="#f4f4f4", zorder=0)
    ax.axhline(0, color="#8a8a8a", linewidth=0.9, zorder=1)
    ax.text(0.6, -8, "grey: the wheel is off the rail", ha="left", va="center", fontsize=9, color="#666666")
    ax.axhline(10, color="#8a8a8a", linewidth=0.9, linestyle=(0, (4, 3)), zorder=1)
    ax.text(0.6, 12, "usual approval limit: 10 % left", ha="left", va="bottom", fontsize=9, color="#666666")
    ax.axvline(GUST_LIMIT_MPH, color="#c2c2c2", linewidth=1.0, linestyle=(0, (1, 2)), zorder=1)
    ax.text(GUST_LIMIT_MPH + 0.6, 96, f"suggested limit: gusts to {GUST_LIMIT_MPH:.0f} mph", ha="left", va="top",
            fontsize=9, color="#666666")
    lines = []
    for day, colour in ((FAIR, "#257de0"), (FOUL, "#f47230")):
        run = np.linspace(0.0, RUN_MPH, 80)
        past = np.linspace(RUN_MPH, top, 30)
        lines.append(ax.plot(run, [100 * lightest(float(x), day)[0] for x in run], color=colour, linewidth=2.2,
                             label=day.name, zorder=4)[0])
        ax.plot(past, [100 * lightest(float(x), day)[0] for x in past], color=colour, linewidth=2.2,
                linestyle=(0, (3, 2)), zorder=4)
        ax.plot([RUN_MPH], [100 * lightest(RUN_MPH, day)[0]], marker="o", markersize=7, color=colour,
                markeredgecolor="white", markeredgewidth=1.5, zorder=5)
        for x in (0.0, GUST_LIMIT_MPH, RUN_MPH):
            share = 100 * lightest(x, day)[0]
            under = share < 0.0                                      # keep a figure clear of the zero line
            ax.annotate(f"{share:.0f} %", (x, share), xytext=(4 if x == 0.0 else 0, -9 if under else 8),
                        textcoords="offset points", ha="left" if x == 0.0 else "center",
                        va="top" if under else "bottom", fontsize=9.5, color="#191919", zorder=6)
    for day, where, dy in ((FAIR, 33.0, 9), (FOUL, 23.0, 7)):            # a name beside each line as well as the key
        ax.annotate(day.name, (where, 100 * lightest(where, day)[0]), xytext=(0, dy), textcoords="offset points",
                    ha="left", va="bottom" if dy > 0 else "top", fontsize=10, color="#191919", zorder=6)
    ax.legend(handles=lines, loc="upper right", frameon=False, fontsize=9)
    ax.set_title("At 170 mph a wheel lifts only in a strong side wind, sooner on a curve and rough track",
                 loc="left", fontsize=12, pad=10)
    ax.set_xlabel("Side wind (mph)")
    ax.set_ylabel("Weight left on the lightest wheel (% of standing)")
    fig.text(0.99, 0.012, "Two coarse airflow runs; assumed springs, curve and track roughness. Dashed: beyond the "
             f"{RUN_MPH:.0f} mph that was run. Nothing here is measured.", ha="right", fontsize=8.5, color="#666666")
    fig.subplots_adjust(left=0.07, right=0.985, top=0.91, bottom=0.14)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A first estimate of wheel lift at 170 mph")
    ap.add_argument("--picture", metavar="PNG")
    a = ap.parse_args(argv)
    report()
    if a.picture:
        picture(a.picture)
        print(f"picture written to {a.picture}")


if __name__ == "__main__":
    main()
