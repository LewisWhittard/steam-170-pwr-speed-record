#!/usr/bin/env python3
"""The record in three steps: the figures and the picture for PHASED_PLAN.md and README.md.

Level track, still air, dry rail, the simulator's own defaults (Cd 0.52).  Model outputs, nothing measured.
The picture also shows, dashed and for comparison only, what the drag figure from the airflow model of the casing would give
over the same run-up as step 3, governor off.  It is not part of the plan (casing_water.py section 7 has the sum).

    python run_plan.py --picture renders/plan/Steam170_PWR_steps.png
"""

from __future__ import annotations

import argparse
import math
import os
from dataclasses import replace

from scipy.integrate import solve_ivp

import casing_water as CW
import stoke_bank_sim as S

STEPS_MPH = (127, 141, 170)       # passes 126 mph; passes 139.8 (steam car) and an unofficial 140; the design speed
TIMED_M = 402.0                   # the length the 1938 run was timed over
ABOVE_MPH = 3                     # each stop is worked out from this much above the step's speed


def level():
    return replace(S.finalise(S.Params()), grade=0.0)


def figures(mph, p=None):
    p = p or level()
    v = mph * S.MPH
    resist = S.resist_mech(v, p) + S.resist_aero(v, p) + S.intake_drag(v, p)
    push = S.drive_full(v, p)
    push = push[0] if isinstance(push, (tuple, list)) else push
    run = S.run_accel_scipy(p, v_stop_mph=mph)
    low, high = 0.0, 40.0                                   # the strongest headwind that still gets there, m/s
    for _ in range(18):
        mid = (low + high) / 2.0
        t = S.run_accel_scipy(replace(p, headwind=mid), v_stop_mph=mph)["t"]
        low, high = (mid, high) if not math.isnan(t) else (low, mid)
    brake = S.BrakeModel()
    stop = S.run_brake(p, brake, v0_mph=mph + ABOVE_MPH)["dist"]
    failed = S.run_brake(p, replace(brake, chute_cda=0.0), v0_mph=mph + ABOVE_MPH)["dist"]
    return dict(t=run["t"], run_km=run["x"] / 1000.0, spare=(push - resist) / resist * 100.0,
                headwind_mph=low / S.MPH, stop_km=stop / 1000.0, failed_km=failed / 1000.0,
                course_km=(run["x"] + TIMED_M + failed) / 1000.0, energy=(mph / STEPS_MPH[-1]) ** 2 * 100.0)


def picture(path, rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#4d4d4d", "ytick.color": "#4d4d4d"})
    p = level()

    def top_speed(_t, y, _p):
        return y[1] - STEPS_MPH[-1] * S.MPH

    top_speed.terminal, top_speed.direction = True, 1.0
    sol = solve_ivp(S.rhs, (0.0, 900.0), [0.0] * 5, args=(p,), method="RK45", max_step=0.5, events=top_speed)
    km, mph = sol.y[0] / 1000.0, sol.y[1] / S.MPH

    def same_run_up(_t, y, _p):
        return y[0] - rows[-1]["run_km"] * 1000.0

    same_run_up.terminal, same_run_up.direction = True, 1.0
    slick = replace(p, cd=CW.CASING_CDA / CW.AREA)          # the airflow model's figure for the casing: not counted
    sol = solve_ivp(S.rhs, (0.0, 900.0), [0.0] * 5, args=(slick,), method="RK45", max_step=0.5, events=same_run_up)
    slick_km, slick_mph = sol.y[0] / 1000.0, sol.y[1] / S.MPH

    fig, ax = plt.subplots(figsize=(10.0, 4.8), dpi=150)
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 218)
    ax.grid(axis="y", color="#e8e8e8", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#bbbbbb")
    for value, text in ((126.0, "1938 steam record, 126 mph"), (139.8, "steam car record, 139.8 mph")):
        ax.axhline(value, color="#8a8a8a", linewidth=0.9, linestyle=(0, (4, 3)), zorder=1)
        ax.text(16.9, value - 3.0, text, ha="right", va="top", fontsize=9, color="#666666")
    ax.plot(km, mph, color="#2a78d6", linewidth=2.2, zorder=3, label="Drag coefficient 0.52, the design figure")
    ax.plot(slick_km, slick_mph, color="#2a78d6", linewidth=1.8, linestyle=(0, (5, 3)), zorder=2,
            label=f"Drag coefficient {slick.cd:.2f}, the casing in the airflow model: not counted, governor off")
    ax.plot(slick_km[-1], slick_mph[-1], "o", markersize=8, color="white", markeredgecolor="#2a78d6", markeredgewidth=1.8,
            zorder=5)
    ax.annotate(f"If the drag were {slick.cd:.2f}: {slick_mph[-1]:.0f} mph\nover the same {slick_km[-1]:.1f} km",
                xy=(slick_km[-1], slick_mph[-1]), xytext=(13.3, 207.0), ha="center", va="center", fontsize=10,
                arrowprops=dict(arrowstyle="-", color="#777777", linewidth=0.8), zorder=4)
    ax.legend(loc="lower right", frameon=False, fontsize=9.5, handlelength=2.6)
    places = {127: (1.55, 152.0), 141: (4.3, 176.0), 170: (14.4, 153.0)}
    for number, (step, row) in enumerate(zip(STEPS_MPH, rows), start=1):
        at = (row["run_km"], step)
        ax.annotate(f"Step {number}: {step} mph\nafter {row['run_km']:.1f} km", xy=at, xytext=places[step], ha="center",
                    va="center", fontsize=10, arrowprops=dict(arrowstyle="-", color="#777777", linewidth=0.8),
                    zorder=4)
        ax.plot(*at, "o", markersize=9, color="#2a78d6", markeredgecolor="white", markeredgewidth=2, zorder=5)
    more = rows[2]["run_km"] - rows[1]["run_km"]
    ax.set_title(f"141 mph takes {rows[1]['run_km']:.0f} km of level track; the last 29 mph take {more:.0f} km more",
                 loc="left", fontsize=12, pad=10)
    ax.set_xlabel("Distance from a standing start (km)")
    ax.set_ylabel("Speed (mph)")
    fig.text(0.99, 0.012, "Model, level track, still air. The steps are at drag coefficient 0.52. Nothing here is measured.",
             ha="right",
             fontsize=8.5, color="#666666")
    fig.subplots_adjust(left=0.07, right=0.985, top=0.90, bottom=0.14)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--picture", metavar="PNG")
    a = ap.parse_args(argv)
    rows = []
    for step in STEPS_MPH:
        r = figures(step)
        rows.append(r)
        print(f"{step} mph: run-up {r['run_km']:5.2f} km in {r['t']:5.1f} s; spare thrust {r['spare']:5.1f} %; headwind "
              f"limit {r['headwind_mph']:4.0f} mph; stop from {step + ABOVE_MPH} mph {r['stop_km']:4.2f} km, parachute "
              f"failed {r['failed_km']:4.2f} km; course {r['course_km']:4.1f} km; energy {r['energy']:3.0f} %")
    if a.picture:
        picture(a.picture, rows)
        print(f"picture written to {a.picture}")


if __name__ == "__main__":
    main()
