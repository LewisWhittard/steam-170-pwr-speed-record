"""
catapult_study.py  --  Steam 170-PWR (Power-to-Weight Ratio): could a steam catapult launch it?

Preliminary open-source concept study.  NOT a design.  Reproduces the numbers in CATAPULT.md,
using the vehicle model in stoke_bank_sim.py, whose defaults are the current design (CAB_VARIANT.md).

    python catapult_study.py

Idealised point-mass estimates: no catapult efficiency, seal leakage, launch fitting, vehicle
structure or dynamics.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

import stoke_bank_sim as S

G, MPH = S.G, S.MPH
RECORD_MPH = 126.0
TIMED_M = 402.0                              # timed section used elsewhere in the project
STEAM_BAR_G = 15.0                           # mean pressure on the catapult piston (assumed)
MU_DRY, MU_WET = 0.15, 0.075                 # the project's dry and wet adhesion values
H_RAIL_PUSH, H_BUFFER_PUSH = 0.10, 1.05      # height of the pushing force above the rail, m


def resist(v: float, p: S.Params) -> float:
    return S.resist_aero(v, p) + S.resist_mech(v, p)


def launch(p: S.Params, v_mph: float, a_g: float) -> dict:
    """Constant-acceleration launch from rest on level track."""
    v, a = v_mph * MPH, a_g * G
    s, n = v * v / (2 * a), 2000
    work_res = sum(resist(math.sqrt(2 * a * s * (i + 0.5) / n), p) for i in range(n)) * s / n
    ke = 0.5 * p.m_eff * v * v
    return dict(v=v, a=a, s=s, t=v / a, ke=ke, work=ke + work_res, force=p.m_eff * a + resist(v, p))


def spin_limit_g(p: S.Params, v: float, mu0: float) -> float:
    """Highest launch acceleration the rail can spin the wheels and drive up at without skidding."""
    return S.mu_wr(v, replace(p, mu0=mu0)) / (p.rot - 1.0)


def transfer_kg(p: S.Params, a_g: float, h_push: float) -> float:
    """Load moved from the front bogie to the rear (negative: onto the front) by the launch push."""
    return p.m * a_g * (p.h_cog - h_push) / p.wb_l


def steam_per_shot(work_j: float) -> dict:
    """Saturated steam filling the swept volume at constant pressure: no expansion, no losses."""
    p_abs = (STEAM_BAR_G + 1.01325) / 10.0                       # MPa
    h_steam, _, v_steam = S.region2_hs(p_abs, S.tsat_k(p_abs))
    h_feed = S.region1_hs(p_abs, 293.15)[0]
    volume = work_j / (STEAM_BAR_G * 1e5)
    mass = volume / v_steam
    return dict(volume=volume, mass=mass, heat=mass * (h_steam - h_feed) * 1000.0)


def own_power(p: S.Params, v0: float, a_g: float, targets=(RECORD_MPH, 170.0)) -> dict:
    """Times and distances (from the start of the launch) after a launch to v0, then full steam."""
    a = a_g * G
    out = {mph: dict(t=mph * MPH / a, x=(mph * MPH) ** 2 / (2 * a), water=0.0)
           for mph in targets if mph * MPH <= v0}
    y, t, dt = np.array([v0 * v0 / (2 * a), v0, 0.0, 0.0, 0.0]), v0 / a, 0.05
    while len(out) < len(targets) and t < 900.0:
        y1 = S.rk4_step(S.rhs, t, y, dt, p)
        for mph in targets:
            if mph not in out and y[1] < mph * MPH <= y1[1]:
                f = (mph * MPH - y[1]) / (y1[1] - y[1])
                out[mph] = dict(t=t + f * dt, x=y[0] + f * (y1[0] - y[0]), water=y[2] + f * (y1[2] - y[2]))
        y, t = y1, t + dt
    return out


def coast(p: S.Params, v0: float, grade: float = 0.0, until_v: float = 0.0, until_x: float = 1e9) -> tuple:
    """Engine off, clutch open.  Returns (time, distance, speed) when either limit is reached."""
    v, x, t, dt = v0, 0.0, 0.0, 0.01
    while v > until_v and x < until_x and t < 900.0:
        a = (p.m * G * grade - resist(v, p)) / p.m_eff
        v_new = v + a * dt
        x += 0.5 * (v + v_new) * dt
        v, t = v_new, t + dt
    return t, x, v


def slowest_coasting_launch_mph(p: S.Params) -> float:
    """Slowest release speed that still averages the record speed through the timed section, engine off."""
    lo, hi = RECORD_MPH, 150.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        t, x, _ = coast(p, mid * MPH, until_x=TIMED_M)
        lo, hi = (lo, mid) if x / t >= RECORD_MPH * MPH else (mid, hi)
    return hi


def slope_only_mph(p: S.Params) -> float:
    """Speed at which the slope alone just balances the resistances (engine off)."""
    lo, hi = 1.0, 120.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if resist(mid, p) < p.m * G * p.grade else (lo, mid)
    return hi / MPH


def reached(ev: dict, key: str) -> str:
    e = ev.get(key)
    if not e:
        return f"{key} mph not reached"
    return f"{key} mph after {e['t']:.1f} s and {e['x']/1000:.2f} km, {e['water']:.0f} kg of water"


def main() -> None:
    p = S.finalise(S.Params())
    v_lock = p.w_lock * p.r_w / p.i_ratio
    base = S.run_accel(p)
    e126, e170 = base["ev"]["126"], base["ev"]["170"]
    flat = S.run_accel(replace(p, grade=0.0))["ev"]
    up = S.run_accel(replace(p, grade=-p.grade, lead_m=0.0))["ev"]     # climbing from the start, no level lead-in
    brake = S.run_brake(p)

    print("STEAM 170-PWR: steam catapult study (cockpit variant; idealised estimates, not a design)\n")
    print("1. WHAT THE VEHICLE DOES ON ITS OWN (from standstill)")
    for name, ev in (("down the bank:", base["ev"]), ("flat track:", flat), ("up the bank:", up)):
        print(f"   {name:14s} {reached(ev, '126')}; {reached(ev, '170')}")
    print(f"   Start clutch slips up to {v_lock/MPH:.0f} mph and absorbs {base['heat_lock']/1e6:.1f} MJ")

    print("\n2. LAUNCH SIZE (constant acceleration, level track)")
    print("   speed   accel   length   time    energy   peak force")
    for v_mph in (v_lock / MPH, RECORD_MPH, 170.0):
        for a_g in ((0.1,) if v_mph < 100 else (0.3, 0.5, 1.0)):
            r = launch(p, v_mph, a_g)
            print(f"   {v_mph:3.0f} mph  {a_g:.1f} g  {r['s']:5.0f} m  {r['t']:4.1f} s  {r['work']/1e6:5.1f} MJ  "
                  f"{r['force']/1e3:5.0f} kN")

    print("\n3. WHEEL SPIN-UP LIMIT (the rail has to spin the wheels up; harder than this skids them)")
    for v_mph in (RECORD_MPH, 170.0):
        print(f"   at {v_mph:3.0f} mph: {spin_limit_g(p, v_mph * MPH, MU_DRY):.2f} g dry, "
              f"{spin_limit_g(p, v_mph * MPH, MU_WET):.2f} g wet")

    print(f"\n4. LOAD MOVED BETWEEN BOGIES BY THE PUSH (each bogie carries {p.m / 2:,.0f} kg at rest)")
    for h, name in ((H_RAIL_PUSH, "shuttle at rail level"), (H_BUFFER_PUSH, "pushed on the buffers")):
        for a_g in (0.5, 1.0):
            kg = transfer_kg(p, a_g, h)
            end = "front to rear" if kg > 0 else "rear to front"
            print(f"   {name:22s} {a_g:.1f} g: {abs(kg):5,.0f} kg, {end}")

    print(f"\n5. STEAM PER SHOT at 0.5 g (piston at {STEAM_BAR_G:.0f} bar gauge, no expansion, no losses or leaks)")
    for v_mph, own in ((RECORD_MPH, e126["water"]), (170.0, e170["water"])):
        r = launch(p, v_mph, 0.5)
        st = steam_per_shot(r["work"])
        bore = math.sqrt(4 * r["force"] / (STEAM_BAR_G * 1e5) / math.pi)
        print(f"   to {v_mph:3.0f} mph: bore {bore*1000:.0f} mm, swept volume {st['volume']:.0f} m3, "
              f"{st['mass']:.0f} kg of steam ({st['heat']/1e6:.0f} MJ of heat, {r['ke']/st['heat']*100:.0f} % "
              f"reaches the vehicle).  The vehicle uses {own:.0f} kg of water to get there by itself.")

    print("\n6. LAUNCH, THEN FULL STEAM (times and distances from the start of the launch)")
    print(f"   {'case':34s} {RECORD_MPH:.0f} mph              170 mph")
    print(f"   {'no launch':34s} {e126['t']:5.1f} s {e126['x']/1000:5.2f} km   {e170['t']:5.1f} s "
          f"{e170['x']/1000:5.2f} km")
    for name, v_mph, a_g in ((f"push to {v_lock/MPH:.0f} mph (0.1 g)", v_lock / MPH, 0.1),
                             (f"catapult to {RECORD_MPH:.0f} mph (0.5 g)", RECORD_MPH, 0.5),
                             ("catapult to 170 mph (0.5 g)", 170.0, 0.5)):
        r = own_power(p, v_mph * MPH, a_g)
        print(f"   {name:34s} {r[RECORD_MPH]['t']:5.1f} s {r[RECORD_MPH]['x']/1000:5.2f} km   "
              f"{r[170.0]['t']:5.1f} s {r[170.0]['x']/1000:5.2f} km")

    print("\n7. WITH THE ENGINE OFF: THE SLOPE AGAINST A CATAPULT")
    print(f"   The 1 in 200 slope alone would take the vehicle to about {slope_only_mph(p):.0f} mph")
    v_min = slowest_coasting_launch_mph(p)
    print(f"   Release at {v_min:.1f} mph and switch the engine off: the {TIMED_M:.0f} m timed section still "
          f"averages {RECORD_MPH:.0f} mph (level track)")
    for grade, name in ((0.0, "level"), (p.grade, "1 in 200 down")):
        t, x, _ = coast(p, 170.0 * MPH, grade=grade, until_v=RECORD_MPH * MPH)
        print(f"   Released at 170 mph, engine off, {name:13s}: stays above {RECORD_MPH:.0f} mph for {t:.0f} s "
              f"and {x/1000:.1f} km")

    print("\n8. TRACK NEEDED (run-up + timed section + emergency stop from 175 mph with the parachute)")
    stop = brake["dist"]
    for name, run_up in (("no launch, to 170 mph", e170["x"]),
                         ("catapult to 170 mph (0.5 g)", launch(p, 170.0, 0.5)["s"])):
        print(f"   {name:30s} {run_up/1000:4.2f} + {TIMED_M/1000:4.2f} + {stop/1000:4.2f} = "
              f"{(run_up + TIMED_M + stop)/1000:5.2f} km")


if __name__ == "__main__":
    main()
