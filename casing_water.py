"""Water and weight for the streamlined casing (see CASING.md).

How much feedwater a run needs at the casing's drag and at worse drags, what carrying less of it would free,
how wrong the drag could be before the 126 mph and 170 mph claims fail, how much faster it would be if the
casing's airflow figure held, and where the casing's weight went when the water was kept (the ceiling grew from 20 t to 20.5 t,
and later to 21.4 t for the safety kit).  It runs stoke_bank_sim.py unchanged (numpy and
scipy only) and writes nothing.

    python casing_water.py
"""
from __future__ import annotations

from dataclasses import replace

import stoke_bank_sim as s

MPH = s.MPH
AREA = 4.45                 # m2, the simulator's reference area; Cd in CASING.md is quoted on it
CASING_CDA = 1.244          # m2, covered casing, main airflow mesh (CASING.md)
CURRENT_CDA = 2.861         # m2, the body as drawn, main airflow mesh (CASING.md)
OLD_FLOOR_CD = 0.52         # the project's least acceptable drag, and the drag the published figures assume
ADDED_SKIN_M2 = 35.9        # 78.3 m2 of skin against 42.4 m2 on the earlier body (casing_geometry.py)
SKIN_KG_M2 = (8.0, 20.0)    # range of the weight estimate: a judgement, not a calculation
WATER_NOW = 1200.0          # kg carried by the published design
FUEL_NOW = 130.0            # kg of Bio-LPG carried by the published design
GOV_MPH = 175.0             # speed governor, as in the published figures
TIMED_M = 402.0             # timed section after 170 mph, as in the published figures
MASS = 21400.0              # kg, the ceiling (20,000 kg until the casing's skin took 503 kg of the room under it)
CEILING_CASING = 20500.0    # kg, the ceiling from the casing until the safety kit
CEILING_BEFORE = 20000.0    # kg, the ceiling in mass_budget.md before the casing
CALC_KG = 18149.0           # calculated mass without contingency (mass_budget.md before the casing)
CONTINGENCY_BEFORE = 0.10   # growth allowance in mass_budget.md before the casing
CONTINGENCY_CASING = 0.097  # growth allowance with the casing, before the cooling kit
KIT_KG = 253.0              # kg of cooling kit, heat protection and end cap fixings added since (mass_budget.md)
CONTINGENCY_COOLING = 0.082 # growth allowance after the cooling kit
SAFETY_KG = 760.0           # kg of safety kit added after that (mass_budget.md)
CONTINGENCY_NOW = 0.086     # growth allowance now (steam170_cad.py)
BALLAST_BEFORE = 36.0       # kg of lead ballast in mass_budget.md before the casing
SKIN_PICK_KG_M2 = 14.0      # kg/m2 carried in the budget: the middle of the 8 to 20 range

# (label, Cd on 4.45 m2).  The casing's measured Cd, then two worse cases for the model's own uncertainty.
DRAGS = (("casing as measured", CASING_CDA / AREA),
         ("30 % worse", 1.3 * CASING_CDA / AREA),     # the top of the airflow model's own 10 to 30 % uncertainty
         ("old floor", OLD_FLOOR_CD))
WATER_LOADS = (1200.0, 1000.0, 900.0, 800.0, 700.0, 600.0, 500.0)


def params(cd: float, flat: bool, mass: float = MASS):
    p = s.finalise(s.Params(cd=cd, area=AREA, m=mass))
    return replace(p, grade=0.0) if flat else p


def legs(cd: float, flat: bool, mass: float = MASS) -> dict:
    """Water, fuel, time and distance at the points of a run, from a standing start."""
    p = params(cd, flat, mass)
    free = s.run_accel(p)                                  # no governor, as the published 'to 170 mph' figures
    out = {"e126": free["ev"].get("126"), "e170": free["ev"].get("170"), "peak": free["peak_v"] / MPH}
    if out["e170"]:
        stop_at = out["e170"]["x"] + TIMED_M               # end of the timed section
        t = s.run_accel(replace(p, v_cap=GOV_MPH * MPH, bank_m=stop_at - p.lead_m))
        out["timed"] = {"t": t["t_end"], "x": t["x_end"], "water": t["water"], "fuel": t["fuel"], "status": t["status"]}
    w = s.run_accel(replace(p, v_cap=GOV_MPH * MPH))       # on to the end of the 13 mile bank, governor holding 175
    out["whole"] = {"t": w["t_end"], "x": w["x_end"], "water": w["water"], "fuel": w["fuel"], "status": w["status"]}
    return out


def speed_line(cda: float, mass: float) -> str:
    """Times and distances from a standing start, spare thrust at 170 mph on the level, and the stop from 175 mph."""
    p = s.finalise(s.Params(cd=cda / AREA, area=AREA, m=mass))
    down, flat = s.run_accel(p), s.run_accel(replace(p, grade=0.0))
    v = 170.0 * MPH
    force = min(s.drive_full(v, p)[0], s.f_adh(v, p))
    resist = s.resist_mech(v, p) + s.resist_aero(v, p) + s.intake_drag(v, p)
    stop = s.run_brake(p)

    def leg(run: dict, key: str) -> str:
        e = run["ev"].get(key)
        return f"{e['t']:5.1f} s {e['x'] / 1000:5.2f} km" if e else f"not reached (peak {run['peak_v'] / MPH:5.1f} mph)"

    return (f"down 126 {leg(down, '126')} | down 170 {leg(down, '170')} | flat 170 {leg(flat, '170')} | "
            f"spare {100 * (force - resist) / resist:4.0f} % | stop {stop['dist'] / 1000:.2f} km")


def reaches(cd: float, mph: float, flat: bool, water: float) -> bool:
    p = s.finalise(s.Params(cd=cd, area=AREA, m=MASS, water_kg=water))
    if flat:
        p = replace(p, grade=0.0)
    return f"{mph:g}" in s.run_accel(p)["ev"]


def largest_cd(mph: float, flat: bool, water: float, lo: float = 0.2, hi: float = 3.0, n: int = 16) -> float:
    """Largest Cd (on 4.45 m2) at which the run still reaches mph before the end of the model bank, by bisection."""
    if not reaches(lo, mph, flat, water):
        return float("nan")
    if reaches(hi, mph, flat, water):
        return hi
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if reaches(mid, mph, flat, water) else (lo, mid)
    return lo


def balancing_mph(p) -> float:
    """Speed on level track at which full-steam thrust only just meets everything holding the vehicle back (no governor)."""
    lo, hi = 100.0, 290.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        v = mid * MPH
        push = min(s.drive_full(v, p)[0], s.f_adh(v, p))
        holds = s.resist_mech(v, p) + s.resist_aero(v, p) + s.intake_drag(v, p)
        lo, hi = (mid, hi) if push > holds else (lo, mid)
    return lo


def speed_after(p, distance_m: float) -> float:
    """Speed in mph after distance_m from a standing start, no governor.  p is a level-track case."""
    return s.run_accel(replace(p, bank_m=distance_m - p.lead_m))["peak_v"] / MPH


def main() -> int:
    print("WATER AND WEIGHT FOR THE STREAMLINED CASING -- casing_water.py")
    print(f"Model outputs for the stated assumptions, not measurements.  {MASS / 1000:g} t, HEAVY resistance, "
          "175 mph governor, 2 km level lead-in\nthen 13 miles at 1 in 200 down ('bank') or level throughout ('flat'), "
          "standing start.\n")

    res = {}
    print("1. WHAT A RUN USES  (kg of feedwater, from a standing start)")
    print("   drag                    Cd   track   to 126 mph          to 170 mph               "
          "+402 m timed section   whole 13 mile run")
    for label, cd in DRAGS:
        for flat in (False, True):
            r = legs(cd, flat)
            res[(label, flat)] = r
            e126, e170, tm, wh = r["e126"], r["e170"], r.get("timed"), r["whole"]
            a = f"{e126['water']:4.0f} kg {e126['t']:5.1f} s" if e126 else "      not reached"
            b = f"{e170['water']:4.0f} kg {e170['t']:5.1f} s {e170['x'] / 1000:5.2f} km" if e170 else (
                f"not reached (peak {r['peak']:.0f} mph)")
            c = f"{tm['water']:4.0f} kg" if tm else "        --"
            d = f"{wh['water']:4.0f} kg ({wh['status']})"
            print(f"   {label:<22} {cd:5.3f}  {'flat' if flat else 'bank':<5}  {a:<18}  {b:<24}  {c:<20}  {d}")
    print()

    pub = res[("old floor", True)]
    print(f"   Check against the published figures (Cd 0.52, {MASS / 1000:g} t): to 170 mph "
          f"{res[('old floor', False)]['e170']['water']:.0f} kg down the bank and {pub['e170']['water']:.0f} kg flat "
          f"(published 346 and 486); whole run down the bank "
          f"{res[('old floor', False)]['whole']['water']:.0f} kg (published 598).\n")

    exp_flat = res[("casing as measured", True)]["timed"]["water"]
    pub_flat = pub["timed"]["water"]
    ratio = WATER_NOW / pub_flat
    print("2. HOW MUCH WATER TO CARRY")
    print(f"   The run that matters is 170 mph plus the timed section, on flat track (the harder case).")
    print(f"   Published design: {WATER_NOW:.0f} kg against {pub_flat:.0f} kg for that run at its Cd 0.52 = "
          f"{ratio:.2f} times.")
    print(f"   Casing, as measured: that run uses {exp_flat:.0f} kg, {100 * (1 - exp_flat / pub_flat):.0f} % less; "
          f"the same {ratio:.2f} times is {ratio * exp_flat:.0f} kg of water.")
    print(f"   If the engine needed 25 % more steam for the same power, that run would use {1.25 * exp_flat:.0f} kg "
          f"as measured and {1.25 * pub_flat:.0f} kg at Cd 0.52; 700 kg would be "
          f"{700.0 / (1.25 * exp_flat):.1f} and {700.0 / (1.25 * pub_flat):.1f} times those.\n")
    print("   carried   frees    pays for skin   margin on the 170 mph run + timed section (flat track)        "
          "whole 13 mile run, down the bank")
    print("   water     weight   of this weight  casing as measured | 30 % worse | old floor Cd 0.52           "
          "casing as measured | old floor")
    for w in WATER_LOADS:
        freed = WATER_NOW - w
        m = [w / res[(lab, True)]["timed"]["water"] for lab, _ in DRAGS]
        wb = [w / res[(lab, False)]["whole"]["water"] for lab in ("casing as measured", "old floor")]
        print(f"   {w:5.0f} kg {freed:5.0f} kg  {freed / ADDED_SKIN_M2:5.1f} kg/m2     "
              f"{m[0]:4.1f}x              | {m[1]:4.1f}x       | {m[2]:4.1f}x                          "
              f"{wb[0]:4.1f}x               | {wb[1]:4.1f}x")
    print(f"\n   The added skin is {ADDED_SKIN_M2} m2: {SKIN_KG_M2[0] * ADDED_SKIN_M2:.0f} kg at {SKIN_KG_M2[0]:.0f} "
          f"kg/m2 to {SKIN_KG_M2[1] * ADDED_SKIN_M2:.0f} kg at {SKIN_KG_M2[1]:.0f} kg/m2 (a judgement).")
    print(f"   Water to carry for the whole skin weight, if nothing else gives: "
          f"{WATER_NOW - SKIN_KG_M2[0] * ADDED_SKIN_M2:.0f} kg at {SKIN_KG_M2[0]:.0f} kg/m2, "
          f"{WATER_NOW - SKIN_KG_M2[1] * ADDED_SKIN_M2:.0f} kg at {SKIN_KG_M2[1]:.0f} kg/m2.\n")

    fuel_exp = res[("casing as measured", True)]["timed"]["fuel"]
    fuel_pub = pub["timed"]["fuel"]
    print("3. FUEL FOLLOWS THE WATER")
    print(f"   Bio-LPG for the 170 mph run + timed section on flat track: {fuel_exp:.1f} kg as measured, "
          f"{fuel_pub:.1f} kg at Cd 0.52, of {FUEL_NOW:.0f} kg carried "
          f"({FUEL_NOW / fuel_exp:.1f} times and {FUEL_NOW / fuel_pub:.1f} times).")
    w_pick = round(ratio * exp_flat, -2)                   # the water load that keeps the published margin, to 100 kg
    fuel_pick = FUEL_NOW * w_pick / WATER_NOW
    print(f"   Fuel carried in step with the water ({w_pick:.0f} / {WATER_NOW:.0f} of {FUEL_NOW:.0f} kg = "
          f"{fuel_pick:.0f} kg) would free a further {FUEL_NOW - fuel_pick:.0f} kg and still be "
          f"{fuel_pick / fuel_exp:.1f} times the run as measured and {fuel_pick / fuel_pub:.1f} times at Cd 0.52 "
          f"(not counted above).\n")

    print("4. SPEED FIGURES (the table in CASING.md; no governor, 1,200 kg of water)")
    heavy_kg = MASS + (SKIN_KG_M2[1] - SKIN_PICK_KG_M2) * ADDED_SKIN_M2     # the skin at the top of its range, not at 14
    for label, cda, mass in (("Published, Cd 0.52", OLD_FLOOR_CD * AREA, MASS),
                             ("Earlier body as measured", CURRENT_CDA, MASS),
                             (f"Casing, {MASS / 1000:g} t", CASING_CDA, MASS),
                             (f"Casing, {heavy_kg / 1000:.1f} t", CASING_CDA, heavy_kg)):
        print(f"   {label:<24} CdA {cda:4.2f} (Cd {cda / AREA:.2f}) {mass:6.0f} kg | {speed_line(cda, mass)}")
    print(f"   The ceiling is {MASS / 1000:g} t, carrying the skin at {SKIN_PICK_KG_M2:.0f} kg/m2 (section 6); the "
          f"{heavy_kg / 1000:.1f} t row has it at {SKIN_KG_M2[1]:.0f} kg/m2.  The water is not cut.\n")

    cd_cfd = CASING_CDA / AREA
    print(f"5. HOW WRONG CAN THE DRAG BE  (largest Cd at which each claim still holds; {MASS / 1000:g} t, "
          f"{WATER_NOW:.0f} kg of water, 175 mph not capped)")
    print(f"   claim                                       largest Cd   times the casing's {cd_cfd:.2f}")
    for mph, flat in ((126, False), (126, True), (170, False), (170, True)):
        cd = largest_cd(mph, flat, WATER_NOW)
        print(f"   reach {mph} mph, {'flat' if flat else 'down the bank':<13}{'':<22} {cd:6.2f}       {cd / cd_cfd:5.1f}x")
    p = s.finalise(s.Params(cd=0.3, area=AREA, m=MASS))
    v = 170.0 * MPH
    force = min(s.drive_full(v, p)[0], s.f_adh(v, p))
    other = s.resist_mech(v, p) + s.intake_drag(v, p)
    cd_hold = (force - other) / (0.5 * p.rho * p.area * v * v)
    print(f"   hold 170 mph on level track (no spare)                {cd_hold:6.2f}       {cd_hold / cd_cfd:5.1f}x\n")

    skin_pick = round(SKIN_PICK_KG_M2 * ADDED_SKIN_M2)                      # 503 kg, as carried in steam170_cad.py
    print(f"6. WHERE THE CASING'S WEIGHT WENT  (water kept at {WATER_NOW:.0f} kg)")
    room_before = CEILING_BEFORE - CALC_KG
    print(f"   Before: calculated {CALC_KG:.0f} kg + {CONTINGENCY_BEFORE:.0%} contingency "
          f"{CONTINGENCY_BEFORE * CALC_KG:.0f} kg + ballast {BALLAST_BEFORE:.0f} kg = {CEILING_BEFORE:.0f} kg; room under "
          f"the ceiling {room_before:.0f} kg ({room_before / CALC_KG:.1%} of the calculated mass).")
    print(f"   skin        added    calculated   room under {CEILING_BEFORE / 1000:g} t          "
          f"room under {CEILING_CASING / 1000:g} t          vehicle mass at a {CONTINGENCY_BEFORE:.0%} allowance")
    for k in (SKIN_KG_M2[0], SKIN_PICK_KG_M2, SKIN_KG_M2[1]):
        add = k * ADDED_SKIN_M2
        calc = CALC_KG + add
        r0, r1 = CEILING_BEFORE - calc, CEILING_CASING - calc
        print(f"   {k:4.0f} kg/m2  {add:5.0f} kg  {calc:7.0f} kg   {r0:6.0f} kg ({r0 / calc:4.1%})        "
              f"{r1:6.0f} kg ({r1 / calc:4.1%})        {calc * (1 + CONTINGENCY_BEFORE):7.0f} kg")
    calc_now = CALC_KG + skin_pick
    cont_now, cont_held = CONTINGENCY_CASING * calc_now, 0.07 * calc_now
    print(f"   Carried in the budget: {SKIN_PICK_KG_M2:.0f} kg/m2 = {skin_pick:.0f} kg (calculated {calc_now:.0f} kg).  "
          f"Held at {CEILING_BEFORE / 1000:g} t, the contingency would have been 7 % ({cont_held:.0f} kg) with "
          f"{CEILING_BEFORE - calc_now - cont_held:.0f} kg of ballast; at {CEILING_CASING / 1000:g} t it was "
          f"{CONTINGENCY_CASING:.1%} ({cont_now:.0f} kg) with {CEILING_CASING - calc_now - cont_now:.0f} kg of ballast.")
    calc_kit = calc_now + KIT_KG
    print(f"   Since then the cooling kit and end cap fixings added {KIT_KG:.0f} kg (calculated {calc_kit:.0f} kg): the "
          f"allowance was then {CONTINGENCY_COOLING:.1%} ({CONTINGENCY_COOLING * calc_kit:.0f} kg) with "
          f"{CEILING_CASING - calc_kit * (1 + CONTINGENCY_COOLING):.0f} kg of ballast.")
    calc_safe = calc_kit + SAFETY_KG
    print(f"   Then the safety kit added {SAFETY_KG:.0f} kg (calculated {calc_safe:.0f} kg) and the ceiling went to "
          f"{MASS / 1000:g} t: the allowance is now {CONTINGENCY_NOW:.1%} ({CONTINGENCY_NOW * calc_safe:.0f} kg) with "
          f"{MASS - calc_safe * (1 + CONTINGENCY_NOW):.0f} kg of ballast.")
    print(f"   What the extra {MASS - CEILING_BEFORE:.0f} kg costs (Cd 0.52, the design basis):")
    for label, mass in (("before", CEILING_BEFORE), ("now", MASS)):
        print(f"   {mass / 1000:4.1f} t, {label:<6} CdA {OLD_FLOOR_CD * AREA:4.2f} (Cd {OLD_FLOOR_CD:.2f}) {mass:6.0f} kg | "
              f"{speed_line(OLD_FLOOR_CD * AREA, mass)}")

    run_up = s.run_accel(params(OLD_FLOOR_CD, True))["ev"]["170"]["x"]     # what 170 mph takes on the published drag
    print(f"\n7. IF THE AIRFLOW FIGURE HOLDS  (level track, still air, today's gearing, governor off; upside, not counted)\n"
          f"   170 mph takes {run_up / 1000:.2f} km at Cd {OLD_FLOOR_CD:.2f}.  Below: the speed over that same run-up, and the "
          f"speed with no limit on track.")
    print("   drag                    Cd   water     after the run-up   no limit   turbine after run-up   "
          "stop from that speed, with parachute")
    for label, cd in DRAGS:
        for water in (WATER_NOW, 500.0):
            p = replace(params(cd, True, MASS - (WATER_NOW - water)), water_kg=water)
            reached = speed_after(p, run_up)
            print(f"   {label:<22} {cd:5.3f}  {water:4.0f} kg   {reached:6.1f} mph         {balancing_mph(p):6.1f} mph   "
                  f"{p.n_opt_rpm * reached / p.v_design_mph:6.0f} rpm             "
                  f"{s.run_brake(p, v0_mph=reached)['dist'] / 1000:4.2f} km")
    print(f"   From the governed 175 mph the stop is {s.run_brake(params(OLD_FLOOR_CD, True), v0_mph=GOV_MPH)['dist'] / 1000:.2f} "
          f"km.  Carrying 700 kg less water changes the speeds by under 1 mph: the drag decides them.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
