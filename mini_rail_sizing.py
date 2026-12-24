"""
mini_rail_sizing.py  --  Steam 170-PWR (Power-to-Weight Ratio): sizing a ride-on scale model

Preliminary open-source concept study.  NOT a certified design, and not drawings to build from.

A 7 1/4 inch gauge ride-on model for outdoor miniature railways: a flash boiler and a single-acting uniflow piston
engine, the kind of plant used in model steam hydroplanes, driving all four axles.  Plain Python, no extra
libraries.  mini_rail_blender.py draws the model from the numbers here.

    python mini_rail_sizing.py
"""
import math

G = 9.81
MPH = 0.44704                       # m/s

# ---------------------------------------------------------------- scale
GAUGE_MODEL = 0.18415               # 7 1/4 in, m
GAUGE_FULL = 1.435                  # standard gauge, m
SCALE = GAUGE_FULL / GAUGE_MODEL    # 7.79 to 1
FULL_WHEEL_R = 0.457                # steam170_cad.WHEEL_R
FULL_MASS_KG = 21400.0
WHEEL_R = FULL_WHEEL_R / SCALE

# ---------------------------------------------------------------- what it has to do (all assumptions)
LOCO_KG, TRUCK_KG, DRIVER_KG = 60.0, 45.0, 90.0     # truck includes the gas bottle
MASS_KG = LOCO_KG + TRUCK_KG + DRIVER_KG
CLUB_MPH = 6.0                      # the limit two UK clubs publish for their 7 1/4 in track
GRADIENT = 1 / 80                   # steepest climb; check the host track
ROLLING = 0.01                      # rolling and curve resistance, fraction of weight
START_ACCEL = 0.20                  # m/s2
MU_POOR, MU_DRY = 0.15, 0.25        # wheel on rail
BRAKE_G, REACTION_S = 0.10, 1.0     # braking on a poor rail, driver's reaction time
MIN_CURVE_M = 10.0                  # tightest bend on the host track
CG_HEIGHT_M = 0.45                  # loco-side guess for truck plus seated driver, above the rail

# ---------------------------------------------------------------- engine
CYL, BORE, STROKE = 3, 0.022, 0.020
CUTOFF = 0.35                       # steam admitted for this fraction of the stroke
CLEARANCE = 0.08                    # space left at top dead centre, fraction of swept volume
PORT = 0.85                         # exhaust ports uncover at this fraction of the stroke
N_EXP, N_COMP = 1.30, 1.13          # expansion and compression exponents
DIAGRAM, MECH = 0.75, 0.70          # indicator diagram factor, mechanical efficiency
LEAK = 1.4                          # extra steam lost to leaks and condensation in a small engine
RATIO, DRIVE_EFF = 4.5, 0.85        # engine turns per wheel turn, drive efficiency

# ---------------------------------------------------------------- steam (IAPWS-IF97 table values, typed in)
P_IN, T_IN = 20.0e5, 300.0          # Pa absolute, deg C
V_IN, H_IN = 0.12551, 3024.2e3      # m3/kg, J/kg at 20 bar and 300 C
H_ISEN = 2483.0e3                   # J/kg after an ideal expansion to 1.2 bar
H_FEED = 63.0e3                     # J/kg, feed water at 15 C
P_EX, V_EX = 1.2e5, 1.428           # Pa absolute, m3/kg saturated steam
RELIEF_BARG = 25.0                  # relief valve on the cold feed end
TRIP_C = 350.0                      # coil outlet temperature that shuts the gas

# ---------------------------------------------------------------- boiler, pump, fuel
TUBE_OD, TUBE_ID = 0.008, 0.006     # stainless coil tube, m
TUBE_RHO, TUBE_CP = 7990.0, 500.0
HEAT_FLUX = 40.0e3                  # W/m2 average into the coil
BOILER_EFF = 0.60
LHV_PROPANE = 46.4e6                # J/kg
COIL_M = 9.0                        # tube fitted
PUMP_BORE, PUMP_STROKE, PUMP_EFF = 0.008, 0.005, 0.70
TANK_L, BOTTLE_KG = 5.0, 3.9

SWEPT = CYL * math.pi / 4 * BORE ** 2 * STROKE      # m3 per revolution, single acting
CDA = 0.45                          # drag area of loco, truck and driver, m2 (guess)

# ---------------------------------------------------------------- the model speed record: the loco alone, no rider
RECORD_MPH = 27.84                  # Guinness "fastest railway model", 44.82 km/h, 17 August 2018
RUN_MPH = 30.0                      # aim a little above it
CDA_ALONE = 0.52 * 0.075            # the 170's design drag coefficient x frontal area of the model casing, m2
CG_ALONE_M = 0.12                   # guess: centre of gravity of the loco on its own, above the rail
RUN_BRAKE_G = 0.15                  # its own brakes, on a poor rail


def indicator():
    """Ideal indicator diagram of one single-acting cylinder, per unit swept volume.

    Returns mean effective pressure (Pa) and the pressure the trapped steam is squeezed to (Pa).
    Volumes are fractions of the swept volume, clearance included."""
    v_tdc, v_cut, v_port, v_bdc = CLEARANCE, CLEARANCE + CUTOFF, CLEARANCE + PORT, CLEARANCE + 1.0
    admit = P_IN * (v_cut - v_tdc)
    expand = P_IN * v_cut / (N_EXP - 1) * (1 - (v_cut / v_port) ** (N_EXP - 1))
    open_to_bdc = P_EX * (v_bdc - v_port)                     # ports open, pressure already down
    bdc_to_shut = P_EX * (v_bdc - v_port)
    squeeze = P_EX * v_port / (N_COMP - 1) * ((v_port / v_tdc) ** (N_COMP - 1) - 1)
    return admit + expand + open_to_bdc - bdc_to_shut - squeeze, P_EX * (v_port / v_tdc) ** N_COMP


def resistance(v, mass, cda):
    """Force (N) to hold v (m/s) on level track."""
    return mass * G * ROLLING + 0.5 * 1.2 * cda * v * v


def top_speed(power_w, mass, cda):
    """Level speed (m/s) at which the resistance uses up all the power at the rail."""
    lo, hi = 0.0, 60.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if resistance(mid, mass, cda) * mid < power_w else (lo, mid)
    return lo


def record_run(r):
    """Same engine and boiler, loco alone, geared so the engine is at its working speed at RUN_MPH."""
    v_run, v_rec, steps = RUN_MPH * MPH, RECORD_MPH * MPH, 2000
    out = {"ratio": RATIO * CLUB_MPH / RUN_MPH}
    out["pull_n"] = r["torque_nm"] * out["ratio"] * DRIVE_EFF / WHEEL_R
    assert out["pull_n"] > resistance(v_run, LOCO_KG, CDA_ALONE), "not enough pull to reach the run speed"
    dist = seconds = 0.0
    for i in range(steps):                              # from rest to the run speed
        v = (i + 0.5) * v_run / steps
        dt = v_run / steps * LOCO_KG / (out["pull_n"] - resistance(v, LOCO_KG, CDA_ALONE))
        seconds += dt
        dist += v * dt
    out["run_up_m"], out["run_up_s"] = dist, seconds
    out["brake_m"] = v_run ** 2 / (2 * RUN_BRAKE_G * G)
    out["curve_m"] = v_run ** 2 / (GAUGE_MODEL / 2 / CG_ALONE_M * G)
    out["alone_w_record"] = resistance(v_rec, LOCO_KG, CDA_ALONE) * v_rec
    out["alone_w_45"] = resistance(45 * MPH, LOCO_KG, CDA_ALONE) * 45 * MPH
    out["alone_top_mph"] = top_speed(r["rail_w"], LOCO_KG, CDA_ALONE) / MPH
    out["ridden_top_mph"] = top_speed(r["rail_w"], MASS_KG, CDA) / MPH
    out["ridden_w_record"] = resistance(v_rec, MASS_KG, CDA) * v_rec
    return out


def sizing():
    r = {}
    r["mass_kg"] = MASS_KG
    r["scale_mass_kg"] = FULL_MASS_KG / SCALE ** 3
    # pull needed
    r["te_run_n"] = MASS_KG * G * (ROLLING + GRADIENT)
    r["te_start_n"] = r["te_run_n"] + MASS_KG * START_ACCEL
    r["adhesion_poor_n"] = MU_POOR * LOCO_KG * G
    r["adhesion_dry_n"] = MU_DRY * LOCO_KG * G
    # engine
    mep, p_squeeze = indicator()
    r["imep_bar"] = mep / 1e5
    r["bmep_bar"] = mep * DIAGRAM * MECH / 1e5
    r["squeeze_bar"] = p_squeeze / 1e5
    r["swept_cc"] = SWEPT * 1e6
    r["torque_nm"] = r["bmep_bar"] * 1e5 * SWEPT / (2 * math.pi)
    r["te_engine_n"] = r["torque_nm"] * RATIO * DRIVE_EFF / WHEEL_R
    wheel_rps = CLUB_MPH * MPH / (2 * math.pi * WHEEL_R)
    r["engine_rpm"] = wheel_rps * RATIO * 60
    r["shaft_w"] = r["torque_nm"] * 2 * math.pi * wheel_rps * RATIO
    r["rail_w"] = r["shaft_w"] * DRIVE_EFF
    # steam, heat and fuel at full pull and the club speed
    per_rev = SWEPT * ((CLEARANCE + CUTOFF) / V_IN - (CLEARANCE + PORT) / V_EX)
    r["steam_g_s"] = per_rev * wheel_rps * RATIO * LEAK * 1000
    r["efficiency_of_ideal"] = r["shaft_w"] / (r["steam_g_s"] / 1000 * (H_IN - H_ISEN))
    r["heat_kw"] = r["steam_g_s"] / 1000 * (H_IN - H_FEED) / 1000
    r["burner_kw"] = r["heat_kw"] / BOILER_EFF
    r["gas_kg_h"] = r["burner_kw"] * 1000 / LHV_PROPANE * 3600
    r["gas_hours"] = BOTTLE_KG / r["gas_kg_h"]
    r["water_l_h"] = r["steam_g_s"] * 3.6
    r["water_min"] = TANK_L / r["water_l_h"] * 60
    # coil
    r["coil_needed_m"] = r["heat_kw"] * 1000 / HEAT_FLUX / (math.pi * TUBE_OD)
    r["coil_water_l"] = math.pi / 4 * TUBE_ID ** 2 * COIL_M * 1000
    r["bar_litres"] = RELIEF_BARG * r["coil_water_l"]
    r["hoop_mpa"] = RELIEF_BARG * 0.1 * TUBE_ID / (TUBE_OD - TUBE_ID)
    metal_kg = TUBE_RHO * math.pi / 4 * (TUBE_OD ** 2 - TUBE_ID ** 2) * COIL_M
    heat_j = metal_kg * TUBE_CP * (600 - T_IN)
    r["dry_s"] = heat_j / (r["heat_kw"] * 1000)         # whole coil, at the average heat input
    r["dry_hot_s"] = r["dry_s"] / 3                     # the part facing the burner, at 3 x the average
    # feed pump, one plunger driven at engine speed
    r["pump_cc"] = math.pi / 4 * PUMP_BORE ** 2 * PUMP_STROKE * 1e6
    need_cc = r["steam_g_s"] / (wheel_rps * RATIO) / PUMP_EFF
    r["pump_need_cc"] = need_cc
    # stopping and tipping
    v = CLUB_MPH * MPH
    r["stop_m"] = v * REACTION_S + v ** 2 / (2 * BRAKE_G * G)
    lean = GAUGE_MODEL / 2 / CG_HEIGHT_M                # sideways g that lifts the inner wheels
    r["tip_mph"] = math.sqrt(lean * G * MIN_CURVE_M) / MPH
    # scale speeds, on the level
    r["club_scale_mph"] = CLUB_MPH * SCALE
    for key, full in (("record", 126.0), ("target", 170.0)):
        mph = full / SCALE
        force = MASS_KG * G * ROLLING + 0.5 * 1.2 * CDA * (mph * MPH) ** 2
        r[f"{key}_model_mph"] = mph
        r[f"{key}_rail_w"] = force * mph * MPH
        r[f"{key}_curve_m"] = (mph * MPH) ** 2 / (lean * G)

    assert r["te_engine_n"] >= r["te_start_n"], "engine cannot start the train on the steepest climb"
    assert r["adhesion_poor_n"] >= r["te_start_n"], "wheels would slip when starting on a poor rail"
    assert p_squeeze <= P_IN * 1.02, "too little clearance: the engine would squeeze past boiler pressure"
    assert COIL_M >= r["coil_needed_m"], "coil too short"
    assert r["pump_cc"] >= 1.5 * need_cc, "pump too small"
    return r


def report(r):
    print(f"Scale 1:{SCALE:.2f}  (7 1/4 in gauge).  True scale weight of the loco would be {r['scale_mass_kg']:.0f} kg; "
          f"{LOCO_KG:.0f} kg allowed.\n")
    print(f"Pull: {r['te_run_n']:.0f} N to climb 1 in {1 / GRADIENT:.0f}, {r['te_start_n']:.0f} N to start on it "
          f"({MASS_KG:.0f} kg all up).  Engine gives {r['te_engine_n']:.0f} N.")
    print(f"Grip (all four axles driven): {r['adhesion_poor_n']:.0f} N on a poor rail, "
          f"{r['adhesion_dry_n']:.0f} N dry.\n")
    print(f"Engine: {CYL} x {BORE * 1000:.0f} mm bore x {STROKE * 1000:.0f} mm stroke = {r['swept_cc']:.1f} cc, "
          f"cut-off {CUTOFF:.0%}, {P_IN / 1e5:.0f} bar abs, {T_IN:.0f} C")
    print(f"  mean effective pressure {r['imep_bar']:.1f} bar ideal, {r['bmep_bar']:.1f} bar at the shaft; "
          f"squeeze at top dead centre {r['squeeze_bar']:.1f} bar")
    print(f"  {r['torque_nm']:.2f} N m, {r['engine_rpm']:.0f} rpm at {CLUB_MPH:.0f} mph through {RATIO}:1, "
          f"{r['shaft_w']:.0f} W at the shaft, {r['rail_w']:.0f} W at the rail "
          f"({r['efficiency_of_ideal']:.0%} of an ideal engine)\n")
    print(f"At full pull and {CLUB_MPH:.0f} mph: steam {r['steam_g_s']:.1f} g/s, {r['heat_kw']:.1f} kW into the water, "
          f"burner {r['burner_kw']:.0f} kW")
    print(f"  propane {r['gas_kg_h']:.2f} kg/h ({r['gas_hours']:.1f} h from {BOTTLE_KG} kg); water "
          f"{r['water_l_h']:.0f} L/h ({r['water_min']:.0f} min from {TANK_L:.0f} L)")
    print(f"Coil: {COIL_M:.0f} m of {TUBE_OD * 1000:.0f} x {(TUBE_OD - TUBE_ID) * 500:.0f} mm stainless tube "
          f"({r['coil_needed_m']:.1f} m needed), holds {r['coil_water_l']:.2f} L, {r['bar_litres']:.1f} bar-litres, "
          f"wall stress {r['hoop_mpa']:.1f} MPa at the {RELIEF_BARG:.0f} bar relief")
    print(f"  water stops with the burner full on: tube averages 600 C after about {r['dry_s']:.0f} s, "
          f"the part facing the burner after about {r['dry_hot_s']:.0f} s")
    print(f"Pump: {PUMP_BORE * 1000:.0f} x {PUMP_STROKE * 1000:.0f} mm plunger = {r['pump_cc']:.2f} cc a turn, "
          f"{r['pump_need_cc']:.2f} cc needed; the rest returns to the tank\n")
    print(f"Stopping from {CLUB_MPH:.0f} mph: {r['stop_m']:.1f} m including {REACTION_S:.0f} s to react")
    print(f"Tipping on a {MIN_CURVE_M:.0f} m bend: about {r['tip_mph']:.0f} mph with the driver sitting still\n")
    print(f"Scale speed: {CLUB_MPH:.0f} mph on the model reads as {r['club_scale_mph']:.0f} mph full size.")
    for key, name in (("record", "126 mph"), ("target", "170 mph")):
        print(f"  {name} at scale is {r[key + '_model_mph']:.0f} mph on the model: {r[key + '_rail_w']:.0f} W at the "
              f"rail, and no bend tighter than {r[key + '_curve_m']:.0f} m.  Not designed for this.")
    s = record_run(r)
    print(f"\nModel speed record, {RECORD_MPH} mph (Guinness, 2018).  The engine gives {r['rail_w']:.0f} W at the rail.")
    print(f"  with the driver aboard: level top speed {s['ridden_top_mph']:.0f} mph; the record would need "
          f"{s['ridden_w_record']:.0f} W")
    print(f"  loco alone: the record needs {s['alone_w_record']:.0f} W and 45 mph needs {s['alone_w_45']:.0f} W; "
          f"level top speed on paper {s['alone_top_mph']:.0f} mph")
    print(f"  to reach {RUN_MPH:.0f} mph alone, geared {s['ratio']:.2f}:1 ({s['pull_n']:.0f} N pull): "
          f"{s['run_up_m']:.0f} m and {s['run_up_s']:.0f} s from rest, {s['brake_m']:.0f} m to stop, "
          f"no bend tighter than {s['curve_m']:.0f} m")


if __name__ == "__main__":
    report(sizing())
