"""
steam30_sizing.py  --  Steam 30-PWR (Power-to-Weight Ratio): sizing the small wedge-bodied record car

The smaller version of the Steam 170-PWR study, named the same way, for a speed in mph.  30 mph is the modest claim,
just past the record; the car is sized for a top speed of 35 mph so that it clears it with room to spare.

Preliminary open-source concept study.  NOT a certified design, and not drawings to build from.

A 7 1/4 inch gauge car with nobody on it, four wheels all driven, under radio control, to try for the "fastest
railway model" record.  The flash boiler, engine and pump are of the kind used in radio-control model boats.
They are not chosen yet, so this works out what they have to deliver and what room there is for them.
Plain Python, no extra libraries.  steam30_blender.py draws the car from the numbers here.

    python steam30_sizing.py
"""
import math

G = 9.81
MPH = 0.44704                       # m/s
RHO_AIR = 1.225                     # the same as the airflow run

# ---------------------------------------------------------------- the target
RECORD_MPH = 27.84                  # Guinness "fastest railway model", 44.82 km/h, 2018
NAME_MPH = 30.0                     # the name, and the modest claim: a little above the record
RUN_MPH = 35.0                      # the top speed aimed for: run-up, stopping, bends and gearing are sized for it

# ---------------------------------------------------------------- wheels and track (mm unless said)
GAUGE = 184.15                      # 7 1/4 in
WHEEL_D = 117.5                     # on the tread: 4 5/8 in plain disc wagon wheel
TREAD_W = 20.6                      # 13/16 in, flange included
FLANGE_W, FLANGE_H = 3.6, 4.8       # 3/16 in deep
BACK_TO_BACK = 173.0                # 6 13/16 in
AXLE_D = 15.9                       # 5/8 in
X_FRONT, X_REAR = 190.0, -230.0     # axle positions; x forward, z = 0 on the rail head
AXLE_Z = WHEEL_D / 2
WHEEL_KG = 1.4                      # each: the supplier gives no weight, so worked from the size

# ---------------------------------------------------------------- body: two side panels and four flat panels
# side outline (x, z): nose bottom, nose lip, break in the slope, top of the tail, tail bottom
BODY = [(380, 48), (380, 70), (190, 175), (-380, 255), (-380, 48)]
BODY_HALF_W = 120.0
SHEET_MM, SHEET_RHO = 1.0, 2700.0   # aluminium sheet
DECK_Z = 90.0                       # top of the chassis plate

# ---------------------------------------------------------------- what goes in it
# name: (kg, x0, x1, y0, y1, z0, z1).  Weights are estimates.  The plant's boxes are the room allowed for it.
PARTS = {
    "chassis plate": (1.10, -340, 300, -78, 78, 86, 90),
    "rocking cradle": (0.25, 162, 218, -78, 78, 78, 83),
    "countershaft, pulleys, belts": (0.70, -250, 210, -30, 58, 27, 85),
    "brakes": (0.35, -230, 190, -60, -40, 40, 100),
    "boiler and case": (2.50, -345, -105, -56, 56, 96, 208),
    "burner and gas valve": (0.35, -105, -72, -30, 30, 122, 182),
    "engine and clutch": (1.80, -55, 55, -44, 56, 90, 176),
    "pump, pipes, relief valve": (0.60, -65, 52, -76, -46, 96, 165),
    "water tank, filled": (0.95, 55, 185, -70, 70, 90, 160),
    "gas tank, filled": (0.47, 90, 150, -60, 60, 98, 158),
    "radio, controller, battery, servo": (0.70, 196, 275, -65, 65, 90, 120),
    "guards and fixings": (0.50, -310, 270, -108, 108, 8, 88),
}
BOILER_CASE_MM = (240, 112)         # length x diameter the boiler has to fit
ENGINE_ROOM_MM = (110, 100, 86)     # length x width x height above the deck for engine, clutch and flywheel

# ---------------------------------------------------------------- running (assumptions)
CD = 0.57                           # whole car, on the body's face: from one coarse airflow run (steam30_cfd.py)
ROLLING = 0.012                     # rolling and curve resistance, fraction of weight
MU_POOR = 0.15                      # assumed adhesion of a wheel on a poor rail
BRAKE_G = 0.10                      # braking planned for: under the adhesion, leaving room for weight shifting
BRAKE_DELAY = 1.0                   # s at full speed before the brakes bite: radio, servo and springs (allowance)

# ---------------------------------------------------------------- the plant (assumptions)
PLANT_RAIL_W = 200.0                # power at the wheels to look for
DRIVE_EFF = 0.85                    # two belt stages
ENGINE_EFF = 0.044                  # shaft power over heat into the water, for a small flash engine
BOILER_EFF = 0.60
H_STEAM, H_FEED = 3024.2e3, 63.0e3  # J/kg, 20 bar 300 C steam and 15 C feed
LHV_GAS = 46.0e6                    # J/kg, butane/propane
FIRE_SECONDS = 180.0                # warm-up and run, generous

# ---------------------------------------------------------------- drive as drawn (pulley radii, mm)
CRANK = (-10.0, 125.0)              # (x, z) of the engine crankshaft
COUNTERSHAFT = (40.0, 56.0)
TEETH = (24, 60, 36, 36)            # crank, countershaft in and out, axle; 3 mm pitch: 2.5 to 1, then 1 to 1
R_CRANK, R_COUNTER_IN, R_COUNTER_OUT, R_AXLE = (n * 3.0 / (2 * math.pi) for n in TEETH)
DISC_R, DISC_T = 22.0, 3.0          # brake discs, small enough to clear the chassis plate


def side_area():
    """Area (mm2) and centroid (x, z) of one side panel."""
    a = cx = cz = 0.0
    for (x1, z1), (x2, z2) in zip(BODY, BODY[1:] + BODY[:1]):
        c = x1 * z2 - x2 * z1
        a, cx, cz = a + c, cx + (x1 + x2) * c, cz + (z1 + z2) * c
    return abs(a) / 2, cx / (3 * a), cz / (3 * a)


def panels():
    """The four flat panels between the sides: name, length (mm), middle (x, z).  The underside is open."""
    names = ("nose face", "front slope", "top", "tail")
    return [(n, math.dist(p, q), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)) for n, p, q in zip(names, BODY, BODY[1:])]


def body():
    """Mass (kg) and centroid (x, z) of the sheet body."""
    side, sx, sz = side_area()
    w = 2 * BODY_HALF_W
    pieces = [(2 * side, sx, sz)] + [(length * w, x, z) for _, length, (x, z) in panels()]
    area = sum(a for a, _, _ in pieces)
    kg = area * 1e-6 * SHEET_MM * 1e-3 * SHEET_RHO
    return kg, sum(a * x for a, x, _ in pieces) / area, sum(a * z for a, _, z in pieces) / area


def weigh():
    """Total mass (kg), centre of gravity (x, z in mm) and the share of the weight on the front axle."""
    items = [(kg, (x0 + x1) / 2, (z0 + z1) / 2) for kg, x0, x1, y0, y1, z0, z1 in PARTS.values()]
    axle_kg = 7850 * math.pi / 4 * (AXLE_D / 1000) ** 2 * 0.235
    for x in (X_FRONT, X_REAR):
        items += [(2 * WHEEL_KG, x, AXLE_Z), (axle_kg, x, AXLE_Z), (0.30, x, AXLE_Z)]      # wheels, axle, bearings
    kg, bx, bz = body()
    items.append((kg, bx, bz))
    mass = sum(m for m, _, _ in items)
    x = sum(m * x for m, x, _ in items) / mass
    z = sum(m * z for m, _, z in items) / mass
    return mass, x, z, (x - X_REAR) / (X_FRONT - X_REAR)


def roof(x):
    """Height of the body (mm) above the rail at x."""
    for (x1, z1), (x0, z0) in zip(BODY[1:3], BODY[2:4]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return 0.0


def under_body(x0, x1, top, half_width, gap=3.0):
    xs = [x0, x1] + [x for x, _ in BODY[1:4] if x0 < x < x1]
    return min(roof(x) for x in xs) >= top + gap and half_width <= BODY_HALF_W - SHEET_MM - gap


def belt_length(c1, r1, c2, r2):
    """Length (mm) of a belt round two pulleys, centres (x, z)."""
    c, d = math.dist(c1, c2), r1 - r2
    return 2 * math.sqrt(c * c - d * d) + math.pi * (r1 + r2) + 2 * d * math.asin(d / c)


def belts():
    return [("engine to countershaft", belt_length(CRANK, R_CRANK, COUNTERSHAFT, R_COUNTER_IN)),
            ("countershaft to front axle", belt_length(COUNTERSHAFT, R_COUNTER_OUT, (X_FRONT, AXLE_Z), R_AXLE)),
            ("countershaft to rear axle", belt_length(COUNTERSHAFT, R_COUNTER_OUT, (X_REAR, AXLE_Z), R_AXLE))]


def resistance(v, mass, cda):
    """Force (N) to hold v (m/s) on level track."""
    return mass * G * ROLLING + 0.5 * RHO_AIR * cda * v * v


def run_up(power_w, mass, extra_kg, cda, mph=RUN_MPH, even_pull=False):
    """Distance (m) and time (s) from rest to mph.  extra_kg is the spinning parts.  None if it never gets there.

    Best case (the default): the full power at every speed, held back only by grip.  even_pull: the pull at any speed
    is no more than the full power gives at RUN_MPH, as with an engine of even torque on one gear.
    """
    v_end, steps = mph * MPH, 4000

    def pull(v):
        return min(MU_POOR * mass * G, power_w / (RUN_MPH * MPH if even_pull else v))     # all four wheels driven

    if pull(v_end) <= resistance(v_end, mass, cda):                  # it would take for ever
        return None
    dist = secs = 0.0
    for i in range(steps):
        v = (i + 0.5) * v_end / steps
        dt = v_end / steps * (mass + extra_kg) / (pull(v) - resistance(v, mass, cda))
        secs, dist = secs + dt, dist + v * dt
    return dist, secs


def stop_m(mph):
    """Distance (m) to stop from mph: BRAKE_DELAY at speed, then BRAKE_G."""
    v = mph * MPH
    return v * BRAKE_DELAY + v ** 2 / (2 * BRAKE_G * G)


def heat_kw(rail_w):
    return rail_w / DRIVE_EFF / ENGINE_EFF / 1000


def wheel_rpm(mph):
    return mph * MPH / (math.pi * WHEEL_D / 1000) * 60


def sizing():
    r = {}
    r["mass_kg"], r["cg_x"], r["cg_z"], r["front_share"] = weigh()
    r["body_kg"] = body()[0]
    r["spin_kg"] = 4 * WHEEL_KG / 2 + 0.3                           # solid discs add half their mass again
    r["frontal_m2"] = 2 * BODY_HALF_W * (BODY[3][1] - BODY[4][1]) * 1e-6
    r["cda"] = CD * r["frontal_m2"]
    m, v = r["mass_kg"], RUN_MPH * MPH
    r["drag_n"] = resistance(v, m, r["cda"])
    r["hold_w"] = r["drag_n"] * v
    r["record_w"] = resistance(RECORD_MPH * MPH, m, r["cda"]) * RECORD_MPH * MPH
    r["grip_n"] = MU_POOR * m * G
    r["runs"] = {p: run_up(p, m, r["spin_kg"], r["cda"]) for p in (100.0, PLANT_RAIL_W, 400.0)}
    r["name_runs"] = {p: run_up(p, m, r["spin_kg"], r["cda"], NAME_MPH) for p in r["runs"]}
    r["runs_even"] = {p: run_up(p, m, r["spin_kg"], r["cda"], even_pull=True) for p in r["runs"]}
    r["name_runs_even"] = {p: run_up(p, m, r["spin_kg"], r["cda"], NAME_MPH, True) for p in r["runs"]}
    r["light"] = run_up(PLANT_RAIL_W, m - 3.4, r["spin_kg"] - 1.7, r["cda"])     # aluminium wheels instead
    r["heat_kw"] = heat_kw(PLANT_RAIL_W)
    r["burner_kw"] = r["heat_kw"] / BOILER_EFF
    r["water_g_s"] = r["heat_kw"] * 1000 / (H_STEAM - H_FEED) * 1000
    r["water_g"] = r["water_g_s"] * FIRE_SECONDS
    r["gas_g"] = r["burner_kw"] * 1000 / LHV_GAS * 1000 * FIRE_SECONDS
    r["brake_m"], r["name_brake_m"] = stop_m(RUN_MPH), stop_m(NAME_MPH)
    spun = m + r["spin_kg"]                                         # what the brakes slow, spinning parts included
    r["clamp_n"] = spun * BRAKE_G * G / 2 * (WHEEL_D / 2) / (2 * 0.35 * (DISC_R - 5))     # per disc
    disc_kg = 7850 * math.pi * (DISC_R / 1000) ** 2 * DISC_T / 1000
    r["disc_rise_c"] = 0.5 * spun * v ** 2 / 2 / (disc_kg * 470)    # one stop, all the heat into the two discs
    r["energy_j"] = 0.5 * m * v ** 2
    r["drop_m"] = v ** 2 / (2 * G)
    r["curve_m"] = v ** 2 / (GAUGE / 2 / r["cg_z"] * G)
    r["rpm_wheel"] = wheel_rpm(RUN_MPH)
    r["drawn_ratio"] = (R_COUNTER_IN / R_CRANK) * (R_AXLE / R_COUNTER_OUT)

    shift = BRAKE_G * r["cg_z"] / (X_FRONT - X_REAR)                # share of the weight braking moves off the rear
    assert BRAKE_G / 2 <= MU_POOR * (1 - r["front_share"] - shift), "the rear wheels would slide under braking"
    assert 86 - (AXLE_Z + DISC_R) >= 4, "a brake disc is too close to the chassis plate"
    assert 0.35 <= r["front_share"] <= 0.65, "weight too far to one end"
    assert r["runs"][PLANT_RAIL_W], "the plant asked for cannot reach the run speed"
    for name, (kg, x0, x1, y0, y1, z0, z1) in PARTS.items():
        if z0 >= DECK_Z:
            assert under_body(x0, x1, z1, max(-y0, y1)), f"{name} pokes through the body"
    reach = WHEEL_D / 2 + FLANGE_H
    for x in (X_FRONT, X_REAR):
        assert under_body(x - reach, x + reach, AXLE_Z + reach, BACK_TO_BACK / 2 + TREAD_W), "a wheel pokes through"
    assert AXLE_Z - max(R_AXLE, DISC_R) >= 15, "something on an axle hangs too close to the rail head"
    length, dia = BOILER_CASE_MM
    b = PARTS["boiler and case"]
    assert b[2] - b[1] >= length and b[4] - b[3] >= dia and b[6] - b[5] >= dia, "boiler room smaller than stated"
    return r


def report(r):
    print(f"Steam {NAME_MPH:.0f}-PWR: wedge record car, 7 1/4 in gauge, four wheels all driven, nobody on board.  Weights are estimates.")
    print(f"Named for {NAME_MPH:.0f} mph, aiming for a top speed of {RUN_MPH:.0f} mph.\n")
    print(f"Size: {(BODY[0][0] - BODY[4][0]):.0f} mm long, {2 * BODY_HALF_W:.0f} mm wide, {BODY[3][1]:.0f} mm "
          f"above the rail; wheelbase {X_FRONT - X_REAR:.0f} mm")
    print(f"Weight: {r['mass_kg']:.1f} kg ({r['body_kg']:.1f} kg of it the body); centre of gravity "
          f"{r['cg_z']:.0f} mm up, {r['front_share']:.0%} on the front axle")
    print(f"Room for the plant: boiler {BOILER_CASE_MM[0]} x {BOILER_CASE_MM[1]} mm; engine "
          f"{ENGINE_ROOM_MM[0]} x {ENGINE_ROOM_MM[1]} x {ENGINE_ROOM_MM[2]} mm\n")
    print(f"At {RUN_MPH:.0f} mph: {r['drag_n']:.1f} N of resistance, {r['hold_w']:.0f} W to hold it "
          f"({r['record_w']:.0f} W at the record's {RECORD_MPH} mph).  Assumed adhesion gives {r['grip_n']:.0f} N.")
    print("Run-up from rest (best case, full power at every speed; then the pull held to what it is at full speed):")

    def far(run):
        return f"{run[0]:.0f} m in {run[1]:.0f} s" if run else "never"

    for p in r["runs"]:
        print(f"  {p:4.0f} W at the wheels ({heat_kw(p):4.1f} kW into the water)")
        for mph, best, even in ((NAME_MPH, r["name_runs"][p], r["name_runs_even"][p]),
                                (RUN_MPH, r["runs"][p], r["runs_even"][p])):
            print(f"       to {mph:.0f} mph: {far(best)}; {far(even)}")
    print(f"  {PLANT_RAIL_W:4.0f} W with aluminium wheels, 3.4 kg lighter: {RUN_MPH:.0f} mph after {r['light'][0]:.0f} m\n")
    print(f"Plant for {PLANT_RAIL_W:.0f} W at the wheels: {PLANT_RAIL_W / DRIVE_EFF:.0f} W at the engine shaft, "
          f"{r['heat_kw']:.1f} kW into the water, burner {r['burner_kw']:.0f} kW")
    print(f"  {r['water_g_s']:.1f} g/s of water; over {FIRE_SECONDS:.0f} s of fire {r['water_g']:.0f} g of water "
          f"and {r['gas_g']:.0f} g of gas\n")
    print(f"Gearing: wheels turn {r['rpm_wheel']:.0f} rpm at {RUN_MPH:.0f} mph.  Drawn {r['drawn_ratio']:.1f}:1, "
          f"for an engine at {r['rpm_wheel'] * r['drawn_ratio']:.0f} rpm.")
    for rpm in (3000, 5000, 8000, 12000):
        print(f"  engine {rpm:5d} rpm at full power: {rpm / r['rpm_wheel']:.1f}:1")
    for name, length in belts():
        print(f"  belt, {name}: {length:.0f} mm (3 mm pitch)")
    print(f"\nBody, 1 mm aluminium.  Side outline, mm from the tail and above the rail: "
          + ", ".join(f"({x - BODY[4][0]:.0f}, {z:.0f})" for x, z in BODY))
    for name, length, _ in panels():
        print(f"  {name}: {2 * (BODY_HALF_W - SHEET_MM):.0f} x {length:.0f} mm, between the sides")
    print(f"\nStopping: {r['brake_m']:.0f} m from {RUN_MPH:.0f} mph, {r['name_brake_m']:.0f} m from {NAME_MPH:.0f} mph "
          f"({BRAKE_DELAY:.0f} s before the brakes bite, then {BRAKE_G} g).")
    print(f"  {r['clamp_n']:.0f} N clamp on each {2 * DISC_R:.0f} mm disc, which warms by about "
          f"{r['disc_rise_c']:.0f} C in one stop.")
    print(f"  It carries {r['energy_j']:.0f} J, as if dropped from {r['drop_m']:.0f} m.")
    print(f"Tipping (a standing-still sum only): at {RUN_MPH:.0f} mph, bends tighter than {r['curve_m']:.0f} m radius "
          "lift the inner wheels.")


if __name__ == "__main__":
    report(sizing())
