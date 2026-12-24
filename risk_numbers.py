#!/usr/bin/env python3
"""
STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- risk_numbers.py (rev E)
Preliminary open-source concept study.  Not a certified design.

Supporting script: reproduces every derived number quoted in engineering_challenges.md
that is not already printed by stoke_bank_sim.py, steam170_cad.py or mass_budget_calc.py,
plus the level-track run-up quoted in PHASED_PLAN.md.  Figures are for the current design (the simulator's
defaults).  It imports stoke_bank_sim.py, boiler_sizing.py and steam170_cad.py from the same folder (numpy and
scipy only, no network) and changes nothing on disk.

    python risk_numbers.py

All results are model or textbook-formula outputs for the stated assumptions.  The inputs
marked ASSUMED are judgement values, not measurements and not code-table values.
"""
from __future__ import annotations

import math
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boiler_sizing as B  # noqa: E402
import steam170_cad as C  # noqa: E402
import stoke_bank_sim as S  # noqa: E402

MPH, MILE, G = S.MPH, S.MILE, S.G


def hdr(t: str) -> None:
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


def main() -> int:
    p = S.finalise(S.Params())
    S.selftest_iapws()

    # ------------------------------------------------------------------ R1
    hdr("R1  BOGIE HUNTING: Klingel kinematic wavelength (textbook formula; ASSUMED conicities)")
    print("  wheelset  L = 2 pi sqrt(r0 b / lambda);   bogie  L = L_wheelset sqrt(1 + (a/b)^2)")
    r0, b, a = 0.457, 0.75, 1.10   # wheel radius; half contact spacing (~1.5 m); half wheelbase
    print(f"  r0 = {r0} m, b = {b} m (half contact spacing, ASSUMED), a = {a} m (half of 2.2 m wheelbase)")
    print("  conicity   L_wheelset  L_bogie   f_bogie@125mph  f_bogie@170mph  f_wheelset@170mph")
    for lam in (0.05, 0.10, 0.20, 0.40):
        lw = 2 * math.pi * math.sqrt(r0 * b / lam)
        lb = lw * math.sqrt(1 + (a / b) ** 2)
        print(f"   {lam:5.2f}     {lw:6.1f} m   {lb:6.1f} m    {125*MPH/lb:5.1f} Hz        "
              f"{170*MPH/lb:5.1f} Hz        {170*MPH/lw:5.1f} Hz")
    print("  Flange play (ASSUMED, textbook): back-to-back 1,360 mm, flange 30 mm thick, gauge 1,435 mm "
          f"-> {1435 - 1360 - 60:.0f} mm total, +/-{(1435 - 1360 - 60) / 2:.1f} mm each side.")

    # ------------------------------------------------------------------ R2
    hdr("R2  AERODYNAMIC LIFT: q * A_plan * C_L  (C_L and A_plan are ASSUMED; no CFD, no tunnel data)")
    w_n = C.OPERATING_MASS * G
    a_hi = C.BODY_L * 2 * C.HW_FULL                      # plan rectangle of the body
    a_lo = a_hi * 17.0 / 19.5                            # allowance for the tapered ends (ASSUMED)
    print(f"  Weight = {w_n/1e3:.1f} kN.  Plan area {a_lo:.1f} to {a_hi:.1f} m2 ({C.BODY_L:.2f} m x {2*C.HW_FULL:.2f} m "
          "rectangle; tapered ends)")
    print(f"  speed       q [Pa]   C_L    lift ({a_lo:.1f} | {a_hi:.1f} m2) [kN]      as % of weight")
    for vm in (125, 170, 175):
        v = vm * MPH
        q = 0.5 * 1.225 * v * v
        for cl in (0.05, 0.10, 0.20):
            l1, l2 = q * a_lo * cl, q * a_hi * cl
            print(f"  {vm:3d} mph  {q:7.0f}   {cl:4.2f}   {l1/1e3:5.2f} | {l2/1e3:5.2f}  "
                  f"({l1/9.81:5.0f} | {l2/9.81:5.0f} kgf)      {100*l1/w_n:4.1f} - {100*l2/w_n:4.1f} %")
    q170 = 0.5 * 1.225 * (170 * MPH) ** 2
    lift = q170 * a_hi * 0.20
    dn = p.mu0 * p.m * p.h_cog / p.wb_l                  # kg, static load transfer at the adhesion limit
    for e in (0.5, 1.0):
        print(f"  Pitch effect at 170 mph, C_L 0.20, centre of pressure {e:.1f} m ahead of CoG: "
              f"{lift*e/5.6/G:5.0f} kg moved off the leading bogie (static load transfer at the adhesion limit is {dn:.0f} kg).")

    # ------------------------------------------------------------------ R3 / aero share
    hdr(f"AERO SHARE OF RESISTANCE AND COST OF Cd (baseline Cd {p.cd:.2f}, HEAVY set)")
    for vm in (125, 170, 175):
        v = vm * MPH
        ra, rm = S.resist_aero(v, p), S.resist_mech(v, p)
        print(f"  {vm} mph: aero {ra:6.0f} N, mechanical {rm:6.0f} N, aero share {100*ra/(ra+rm):4.1f} %, "
              f"road power {(ra+rm)*v/1e3:5.0f} kW, +0.01 Cd = +{0.5*1.225*0.01*p.area*v**3/1e3:4.1f} kW")
    v = 170 * MPH
    cd_flat = ((S.drive_full(v, p)[0] - S.resist_mech(v, p) - S.intake_drag(v, p)) / (0.5 * p.rho * p.area * v * v))
    print(f"  Level track: no thrust is left at 170 mph if Cd reaches {cd_flat:.2f} (intake drag included)")
    print("  Cd step cost (uncapped, to end of bank):")
    for cd in (0.24, 0.30, 0.40, 0.50, 0.52, 0.60):
        pp = S.finalise(replace(S.Params(), cd=cd))
        r = S.run_accel(pp)
        e = r["ev"].get("170")
        print(f"     Cd {cd:4.2f}: t170 = {e['t'] if e else float('nan'):6.1f} s, peak {r['peak_v']/MPH:6.1f} mph")

    # ------------------------------------------------------------------ gear
    hdr("GEAR: THE EARLIER 135 mph DESIGN SPEED AGAINST THE SELECTED 150 mph")
    for vd in (135.0, 150.0):
        pp = replace(p, v_design_mph=vd)
        v = 170 * MPH
        f_av = min(S.drive_full(v, pp)[0], S.f_adh(v, pp))
        rr = S.resist_mech(v, pp) + S.resist_aero(v, pp) + S.intake_drag(v, pp)
        ev = S.run_accel(pp)["ev"]
        print(f"  {vd:.0f} mph (ratio {pp.i_ratio:.2f}): spare thrust at 170 on the level {100*(f_av-rr)/rr:3.0f} %;  down the "
              f"bank 126 mph at {ev['126']['t']:.1f} s, 170 mph at {ev['170']['t']:.1f} s")

    # ------------------------------------------------------------------ buffers
    hdr("BUFFER-APERTURE / EXPOSED-BUFFER DRAG (frontal areas from the CAD solids; Cd_plate ASSUMED)")
    head_w, head_h = 2 * 0.185, 2 * 0.140
    a_buf = 2 * math.pi / 4 * head_w * head_h        # elliptical heads (rev E CAD: oval), two at the leading end
    print(f"  Buffer head oval {head_w:.3f} x {head_h:.3f} m, two at the leading end: frontal area {a_buf:.3f} m2")
    for cdp in (0.8, 1.2):
        dcda = cdp * a_buf
        dcd = dcda / p.area
        v = 170 * MPH
        print(f"  flat-plate Cd {cdp}: dCdA = {dcda:.3f} m2 -> dCd = +{dcd:.3f} on A = {p.area} m2 "
              f"(baseline CdA = {p.cd*p.area:.3f}); +{0.5*1.225*dcda*v**3/1e3:5.1f} kW at 170 mph")

    # ------------------------------------------------------------------ R4
    hdr("R4  STORED ENERGY OF THE BOILER INVENTORY (exergy relative to water at 20 C, 1 atm; upper bound on work)")
    t0, p0 = 293.15, 0.101325
    h0, s0, _ = S.region1_hs(p0, t0)
    ts = S.tsat_k(6.89)
    states = {
        "saturated liquid, 68.9 bar": S.region1_hs(6.89, ts),
        "saturated vapour, 68.9 bar": S.region2_hs(6.89, ts),
        "steam 68.9 bar, 450 C": S.region2_hs(6.89, 450 + 273.15),
    }
    for name, (h, s, v) in states.items():
        ex = (h - h0) - t0 * (s - s0)
        print(f"  {name:28s} v = {v*1000:7.3f} L/kg   exergy {ex:7.1f} kJ/kg   170 kg -> {170*ex/1000:6.1f} MJ  "
              f"({170*ex/4184:5.1f} kg TNT-eq)   volume for 170 kg: {170*v:6.3f} m3")
    print("  Vehicle kinetic energy at 175 mph incl. rotating inertia: "
          f"{0.5*p.m_eff*(175*MPH)**2/1e6:5.1f} MJ")
    coil = B.size(B.Design())["total"]            # first-order sizing of one boiler's coil
    q_boiler = 5.44e6 / 4
    print(f"  ILLUSTRATIVE dry-out: the sized coil (boiler_sizing.py) is about {coil['length']:.0f} m and "
          f"{coil['mass']:.0f} kg a boiler;")
    print(f"     with {q_boiler/1e6:.2f} MW firing and no feed, metal heats at about {q_boiler/(coil['mass']*500):4.1f} K/s "
          "on average (cp 500 J/kgK, no steam cooling).  Order of magnitude only.")

    # ------------------------------------------------------------------ R5
    led = C.ledger()
    hdr(f"R5  TRACK-CIRCUIT SHUNTING: built light, with no contingency or ballast (m = {led['sub_kg']:,.0f} kg), dry rail")
    print(f"  The {C.OPERATING_MASS:,.0f} kg holds {led['cont']:,.0f} kg of contingency and {led['ballast']:,.0f} kg of ballast.")
    for m in (C.OPERATING_MASS, led["sub_kg"]):
        pp = S.finalise(replace(S.Params(), m=m))
        r = S.run_accel(pp)
        e = r["ev"]
        print(f"  m = {m:7.0f} kg  axle load {m/4:6.0f} kg  usable adhesion at launch {S.f_adh(0.0, pp)/1e3:5.2f} kN  "
              f"t125 {e['125']['t']:5.1f} s  t170 {e['170']['t']:6.1f} s  d170 {e['170']['x']/MILE:4.2f} mi")
    print("  (A heavier vehicle is slower on dry rail: weight is wanted for adhesion margin and shunting, not speed.)")

    # ------------------------------------------------------------------ R3 launch
    hdr("R3  LAUNCH TORQUE AND WET-RAIL ADHESION")
    f_lock = S.drive_full(0.0, p)[0]
    t_axle_total = f_lock * p.r_w
    print(f"  Launch force {f_lock/1e3:.2f} kN (power-limited, turbine held at {p.w_lock*60/2/math.pi:,.0f} rpm): "
          f"{t_axle_total/1e3:5.2f} kN m total at the axles, {t_axle_total/4/1e3:4.2f} kN m per axle")
    print(f"  Clutch torque at N_lock: {573e3/p.w_lock:5.0f} N m (rated shaft torque at N_opt {895e3/p.w_opt:4.0f} N m)")
    for mu0 in (0.15, 0.10, 0.075):
        pp = replace(p, mu0=mu0)
        print(f"  mu0 {mu0:5.3f}: usable adhesion at launch {S.f_adh(0.0, pp)/1e3:5.2f} kN "
              f"({f'LIMITS the {f_lock/1e3:.2f} kN launch' if S.f_adh(0.0, pp) < f_lock else 'does not limit the launch'})")

    # ------------------------------------------------------------------ R6 / braking
    hdr("BRAKING FROM 175 mph, DRY AND REDUCED ADHESION (sim brake model, level track)")
    for chute in (S.BrakeModel.chute_cda, 0.0):
        bm = replace(S.BrakeModel(), chute_cda=chute)
        print(f"  {'With the drag parachute' if chute else 'Parachute failed or left off'}:")
        for tag, mu0 in (("dry, mu0 0.15", 0.15), ("damp, mu0 0.10", 0.10), ("wet, mu0 0.075", 0.075)):
            pp = S.finalise(replace(S.Params(), mu0=mu0))
            br = S.run_brake(pp, bm)
            print(f"    {tag:15s} distance {br['dist']/1000:5.2f} km ({br['dist']/MILE:4.2f} mi)  time {br['time']:6.1f} s  "
                  f"per disc {br['per_disc']/1e6:5.2f} MJ  adiabatic peak {br['t_peak_c']:4.0f} C  "
                  f"mean decel {175*MPH/br['time']/G:5.3f} g")

    # ------------------------------------------------------------------ level-track run-up
    hdr("LEVEL-TRACK RUN-UP FROM REST, NO GRADE ASSIST (quoted in PHASED_PLAN.md)")
    ev = S.run_accel(S.finalise(replace(S.Params(), grade=0.0)))["ev"]
    for key in ("126", "170"):
        e = ev.get(key)
        print(f"  {key} mph: " + (f"t = {e['t']:5.1f} s, d = {e['x']/1000:4.2f} km, water {e['water']:3.0f} kg"
                                 if e else "not reached"))

    # ------------------------------------------------------------------ eligibility (b)
    hdr("ELIGIBILITY (b): 240 t TRAILING LOAD, rated power and steam flow scaled together (INDICATIVE)")
    print("  k = multiple of the 895 kW / 1.70 kg/s plant (same turbine efficiency); 175 mph governor not applied.")
    print("  Coach resistance is ASSUMED (1.5 N/kN + 0.03 N/kN per m/s, extra CdA 2.4 m2); adhesion is that of the vehicle alone.")
    print("  Part 1: the 1,200 kg water and 130 kg fuel limits kept (as built).")
    for k in (1.0, 2.0, 3.0):
        cyc = replace(p.cycle, p_shaft_w=p.cycle.p_shaft_w * k, mdot_full=p.cycle.mdot_full * k)
        pp = S.finalise(replace(S.Params(), cycle=cyc, m_train=240000.0))
        r = S.run_accel(pp, t_max=900.0)
        e126 = r["ev"].get("126")
        s126 = (f"126 mph at t = {e126['t']:5.1f} s, d = {e126['x']/MILE:4.2f} mi, water {e126['water']:5.0f} kg"
                if e126 else "126 mph not reached")
        print(f"  k = {k:3.1f}: peak {r['peak_v']/MPH:6.1f} mph, status {r['status']:<16s} t = {r['t_end']:5.0f} s, "
              f"water {r['water']:5.0f} kg   {s126}")
    print("  Part 2: unlimited water and fuel, t_max 3,600 s, to find what 126 mph with 240 t would cost.")
    for k in (1.0, 2.0, 3.0):
        cyc = replace(p.cycle, p_shaft_w=p.cycle.p_shaft_w * k, mdot_full=p.cycle.mdot_full * k)
        pp = S.finalise(replace(S.Params(), cycle=cyc, m_train=240000.0, water_kg=1e6, fuel_kg=1e6))
        r = S.run_accel(pp, t_max=3600.0)
        e126 = r["ev"].get("126")
        s126 = (f"126 mph at t = {e126['t']:6.1f} s, d = {e126['x']/MILE:5.2f} mi, water {e126['water']:6.0f} kg, "
                f"fuel {e126['fuel']:5.1f} kg" if e126 else "126 mph not reached")
        print(f"  k = {k:3.1f}: peak {r['peak_v']/MPH:6.1f} mph, status {r['status']:<14s} {s126}")
    ke = 0.5 * (1.08 * C.OPERATING_MASS + 1.05 * 240000.0) * (126 * MPH) ** 2
    e_water = 1200.0 / 6.84 * 3.6 * 0.88      # MJ at the rail from 1,200 kg at 6.84 kg/kWh, 88 % transmission
    print(f"  Energy check: kinetic energy at 126 mph = {ke/1e6:5.0f} MJ; 1,200 kg of water at 6.84 kg/kWh delivers "
          f"{e_water:5.0f} MJ at the rail before any resistance or clutch loss.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
