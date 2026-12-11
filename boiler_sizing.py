#!/usr/bin/env python3
"""
STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- boiler_sizing.py (rev E)
Preliminary open-source concept study.  Not a certified design.

First-order heat-transfer sizing of ONE of the four once-through boilers: how much tube it takes to make the steam,
what that weighs, and whether the tube metal stays within the temperature the coil wall was chosen for.

    python boiler_sizing.py

Method: three zones (economiser, evaporator, superheater) in one tube path, gas passing superheater, evaporator,
economiser; log-mean temperature difference per zone; textbook correlations (Zukauskas for bare tube banks, Briggs and
Young for finned banks, Dittus-Boelter inside the tube).  One row of evaporator tube, the water row, faces the flame
and takes its radiation.  The superheater stands behind it, its steam entering on the flame side.  Without that row
the superheater's metal sat on its limit: Design(screen_row=False) gives that earlier layout, and the layouts are
compared below.  The correlations and gas and water properties are textbook values typed from memory; boiler_sim.py
re-runs the layouts in a published simulation library.  No combustion model, no two-phase instability, no transient,
no CFD, no test data.  Treat the masses as good to perhaps +/-30 %.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stoke_bank_sim as S  # noqa: E402

N_BOILERS = 4
RHO_STEEL = 7900.0                 # kg/m3, austenitic stainless
K_WALL, K_FIN = 19.0, 22.0         # W/mK, tube wall and (ferritic stainless) fin at temperature
# furnace and burner space: assumptions unless said.  A casing holds two boilers, a burner at each end firing toward
# the middle, kept apart by a gas-tight dividing wall, each with its own gas outlet (steam170_cad.py draws this).
CASING_W, CASING_H = 0.89, 0.64    # m, one casing outside: along the tubes, and height
WALL = 0.05                        # m, casing and insulation
BURNER_BOX = 0.06                  # m, air-and-gas box behind a burner face
FLAME_L = 0.40                     # m, flame space between the end burner and the first tube row
OUTLET_L = 0.12                    # m, the two gas outlets of a casing and the dividing wall between them
DIV_T = 0.02                       # m, the dividing wall
FIRST_OUTSIDE = (0.79, 0.89, 0.64)  # m, the first drawing: one casing per boiler, gas along the 0.89 m side
BURNER_DUCT_DP = 2000.0            # Pa, burner, air intake and flue ducts together
FLUE_V = 40.0                      # m/s, the flue speed the roof outlet is checked against
LPG_BOIL_KJ = 370.0                # kJ/kg to turn the liquid fuel into gas (textbook value from memory)
CAR_MW, CAR_BOILERS = 3.0, 12      # the 2009 steam car: heat input and number of boilers (reported)


@dataclass(frozen=True)
class Design:
    # tube: outside diameter, wall (mm).  Each wall needs about 51 to 52 MPa at the 7.58 MPa design pressure.
    eco_od: float = 19.05
    eco_t: float = 2.0
    ev_od: float = S.COIL_OD_MM
    ev_t: float = S.COIL_WALL_MM
    sh_od: float = S.COIL_OD_MM
    sh_t: float = S.COIL_WALL_MM
    # True: steam enters the superheater on the flame side.  False: it leaves from the row facing the flame.
    sh_turned: bool = True
    # True: one row of evaporator tube, the water row, stands between the flame and the superheater.  False: it is left
    # out and the superheater faces the flame.
    screen_row: bool = True
    front_factor: float = 1.3      # gas-side heat at the front of a tube over the average round it (judgement)
    # economiser fins (mm): height, thickness, pitch.  fins=False gives a bare economiser.
    fins: bool = True
    fin_h: float = 6.0
    fin_t: float = 0.8
    fin_p: float = 4.0
    # gas lane through the tube banks (m): tube length per pass, face height.  Pitches as multiples of the diameter.
    face_w: float = 0.65
    face_h: float = 0.40
    st: float = 1.5
    sl: float = 1.25
    # judgement values
    excess_air: float = 1.15
    flame_emissivity: float = 0.20
    casing_loss: float = 0.02
    h_boil: float = 10000.0        # W/m2K inside the evaporator
    fouling: float = 0.0005        # m2K/W, gas side
    gas_h_factor: float = 1.0      # sensitivity multiplier on the gas-side coefficient
    area_margin: float = 1.15      # surface added on top of the calculated area
    bend_mass: float = 1.08        # return bends: mass with no surface counted
    # everything in a boiler that is not coil (kg, one boiler): judgement values.  Burners are a separate ledger item.
    # Casing and insulation were judged at 70 and 25 kg for the first drawing's casing (3.56 m2); the redrawn casing is
    # 4.15 m2 a boiler (two boilers share it), so both are scaled by that ratio.
    casing_kg: float = 82.0
    insulation_kg: float = 29.0
    supports_kg: float = 25.0
    fittings_kg: float = 30.0


# ---------------------------------------------------------------- gas side
def gas_h(t_k: float) -> float:
    """Combustion-gas enthalpy above 20 C, kJ/kg (cp = 1.00 + 2.4e-4 T kJ/kgK)."""
    return (t_k - 293.15) + 1.2e-4 * (t_k ** 2 - 293.15 ** 2)


def gas_t(h: float) -> float:
    a, b, c = 1.2e-4, 1.0, -(293.15 + 1.2e-4 * 293.15 ** 2 + h)
    return (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)


def gas_props(t_k: float) -> tuple[float, float, float, float]:
    """(viscosity Pa s, conductivity W/mK, Prandtl, density kg/m3), taken as air."""
    mu = 1.716e-5 * (t_k / 273.15) ** 1.5 * (273.15 + 110.4) / (t_k + 110.4)
    return mu, 0.0241 * (t_k / 273.15) ** 0.82, 0.72, 101325.0 / (287.0 * t_k)


def lmtd(a: float, b: float) -> float:
    return a if abs(a - b) < 1e-6 else (a - b) / math.log(a / b)


def friction(re: float) -> float:
    return 1.2 * (0.79 * math.log(re) - 1.64) ** -2          # smooth-tube value + 20 % for coiling and roughness


def bank_h(d: Design, od: float, mg: float, face: float, t_mean: float) -> float:
    """Gas-side coefficient of a bare tube bank (Zukauskas), W/m2K."""
    st, sl = d.st * od, d.sl * od
    gm = mg / (face * (1.0 - od / st))
    mu, k, pr, _ = gas_props(t_mean)
    return d.gas_h_factor * 0.35 * (st / sl) ** 0.2 * (gm * od / mu) ** 0.6 * pr ** 0.36 * k / od


def steam_after(p: float, h_start: float, heat_kw: float, mw: float, lo: float, hi: float) -> float:
    """Temperature (K, no higher than hi) of steam at p MPa after it takes heat_kw from enthalpy h_start (kJ/kg)."""
    target = h_start + heat_kw / mw
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if S.region2_hs(p, mid)[0] < target else (lo, mid)
    return 0.5 * (lo + hi)


def size(d: Design, c: S.Cycle = S.Cycle()) -> dict:
    props = S.cycle_properties(c)
    mw = c.mdot_full / N_BOILERS
    p = c.p1_mpa
    ts = S.tsat_k(p)
    hf, _, vf = S.region1_hs(p, ts)
    hg, _, vg = S.region2_hs(p, ts)
    duty = dict(eco=mw * (hf - props["h_fw"]), ev=mw * (hg - hf), sh=mw * (props["h1"] - hg))        # kW
    q_fuel = props["q_fuel_w"] / N_BOILERS / 1000.0                                                 # kW
    m_fuel = props["fuel_kg_s"] / N_BOILERS
    mg = m_fuel * (1.0 + 15.6 * d.excess_air)                                                       # LPG, kg/s
    h_flame = q_fuel * (1.0 - d.casing_loss) / mg
    # furnace: the first tube row facing the flame takes radiation: the superheater's, or the screen row's if fitted
    face = d.face_w * d.face_h
    t_fe = gas_t(h_flame)
    for _ in range(40):
        q_rad = d.flame_emissivity * 5.67e-8 * face * (t_fe ** 4 - (ts + 20.0) ** 4) / 1000.0
        t_fe = 0.5 * (t_fe + gas_t(h_flame - q_rad / mg))
    # the first row facing the flame: its length of tube, and the screen row's share of the boiling if fitted
    front_od = (d.ev_od if d.screen_row else d.sh_od) / 1000.0
    row_m = int(d.face_h / (d.st * front_od)) * d.face_w
    q_scr, t_scr = 0.0, t_fe
    if d.screen_row:
        di = front_od - 2 * d.ev_t / 1000.0
        r_tube = front_od * math.log(front_od / di) / (2 * K_WALL) + front_od / (di * d.h_boil)
        for _ in range(20):
            t_mean = 0.5 * (t_fe + t_scr)
            u = 1.0 / (1.0 / bank_h(d, front_od, mg, face, t_mean) + d.fouling + r_tube)
            cp = 1000.0 * (1.0 + 2.4e-4 * t_mean)
            t_scr = ts + (t_fe - ts) * math.exp(-u * math.pi * front_od * row_m / (mg * cp))
        q_scr = q_rad + mg * (gas_h(t_fe) - gas_h(t_scr))
    # gas path: (screen row,) superheater, evaporator, economiser
    q_sh_gas = duty["sh"] - (0.0 if d.screen_row else q_rad)       # what the superheater takes from the gas stream
    h0 = h_flame - q_rad / mg if not d.screen_row else gas_h(t_scr)
    h1 = h0 - q_sh_gas / mg
    h2 = h1 - (duty["ev"] - q_scr) / mg
    h3 = h2 - duty["eco"] / mg
    tg = [gas_t(h) for h in (h0, h1, h2, h3)]
    t_fw = c.t_fw_k
    zones = {
        "sh": dict(q=q_sh_gas, tg=(tg[0], tg[1]), tw=(ts, c.t1_k) if d.sh_turned else (c.t1_k, ts),
                   od=d.sh_od, t=d.sh_t, fins=False,
                   v=0.5 * (vg + props["v1"]), mu=2.4e-5, k=0.066, pr=1.05),
        "ev": dict(q=duty["ev"] - q_scr, tg=(tg[1], tg[2]), tw=(ts, ts), od=d.ev_od, t=d.ev_t, fins=False,
                   v=0.5 * (vf + vg), mu=9.5e-5, k=0.57, pr=0.9),
        "eco": dict(q=duty["eco"], tg=(tg[2], tg[3]), tw=(ts, t_fw), od=d.eco_od, t=d.eco_t, fins=d.fins,
                    v=0.00116, mu=1.6e-4, k=0.66, pr=1.07),
    }
    if d.screen_row:
        zones["scr"] = dict(q=q_scr, tg=(t_fe, t_scr), tw=(ts, ts), od=d.ev_od, t=d.ev_t, fins=False,
                            v=vf + 0.15 * (vg - vf), mu=9.5e-5, k=0.57, pr=0.9)
    total = dict(length=0.0, mass=0.0, dp_w=0.0, dp_g=0.0, holdup=0.0, depth=0.0, volume=0.0)
    for name, z in zones.items():
        od, wall = z["od"] / 1000.0, z["t"] / 1000.0
        di = od - 2 * wall
        g_in = mw / (math.pi / 4 * di ** 2)                 # kg/m2s inside the tube
        re_in = g_in * di / z["mu"]
        h_in = d.h_boil if name in ("ev", "scr") else 0.023 * re_in ** 0.8 * z["pr"] ** 0.4 * z["k"] / di
        tm = 0.5 * sum(z["tg"])
        mu, k, pr, rho = gas_props(tm)
        a_tube = math.pi * od                               # bare outside area per metre
        m_tube = RHO_STEEL * math.pi / 4 * (od ** 2 - di ** 2)
        if z["fins"]:
            lf, tf, pf = d.fin_h / 1000.0, d.fin_t / 1000.0, d.fin_p / 1000.0
            of = od + 2 * lf
            st = 1.15 * of
            sl = 0.87 * st
            free = 1.0 - od / st - 2 * lf * tf / (st * pf)
            gm = mg / (face * free)
            h_out = d.gas_h_factor * (0.134 * (gm * od / mu) ** 0.681 * pr ** (1 / 3)
                                      * ((pf - tf) / lf) ** 0.2 * ((pf - tf) / tf) ** 0.1134) * k / od
            a_fin = (2 * math.pi / 4 * (of ** 2 - od ** 2) + math.pi * of * tf) / pf
            a_root = math.pi * od * (pf - tf) / pf
            m_l = math.sqrt(2 * h_out / (K_FIN * tf)) * (lf + tf / 2)
            eff = math.tanh(m_l) / m_l
            a_eff = a_root + eff * a_fin
            m_per_m = m_tube + RHO_STEEL * math.pi / 4 * (of ** 2 - od ** 2) * tf / pf
            k_row = 0.8
        else:
            st, sl = d.st * od, d.sl * od
            free = 1.0 - od / st
            gm = mg / (face * free)
            h_out = bank_h(d, od, mg, face, tm)
            a_eff, a_root, m_per_m, k_row = a_tube, a_tube, m_tube, 0.4
        r_wall = od * math.log(od / di) / (2 * K_WALL)
        r_in = od / (di * h_in)
        # resistances referred to the bare outside area; fins only change the gas-side term
        r_gas = (1.0 / h_out + d.fouling) * a_tube / a_eff
        u = 1.0 / (r_gas + r_wall + r_in)
        dt = lmtd(z["tg"][0] - z["tw"][0], z["tg"][1] - z["tw"][1])
        length = row_m if name == "scr" else d.area_margin * z["q"] * 1000.0 / (u * dt * a_tube)
        mass = length * m_per_m * d.bend_mass
        # water side pressure drop (homogeneous in the evaporator, plus acceleration)
        dp_w = friction(re_in) * length / di * g_in ** 2 * z["v"] / 2.0
        if name == "ev":
            dp_w += g_in ** 2 * (vg - vf)
        # metal temperature where it is hottest, averaged round the tube and on the side facing the gas.  Spots tried:
        # (water K, gas-side flux W/m2, flame radiation round the tube, flame radiation on the facing side)
        spots = [(tw, u * (tgas - tw), 0.0, 0.0) for tw, tgas in zip(z["tw"], z["tg"])]
        if name == ("scr" if d.screen_row else "sh"):       # the row facing the flame
            round_tube, facing = q_rad * 1000.0 / (row_m * a_tube), q_rad * 1000.0 / face
            if name == "scr":
                lit_water = [ts]
            elif d.sh_turned:                               # the row's two ends: the steam warms as it goes along
                heat = q_rad
                for _ in range(4):
                    end = steam_after(p, hg, heat, mw, ts, c.t1_k)
                    heat = q_rad + u * (t_fe - 0.5 * (ts + end)) * a_tube * row_m / 1000.0
                lit_water = [ts, end]
            else:
                lit_water = [c.t1_k]
            spots += [(tw, u * (t_fe - tw), round_tube, facing) for tw in lit_water]
        r_tube = r_wall + r_in
        r_skin = od * math.log(od / (0.5 * (od + di))) / (2 * K_WALL)      # outside surface to middle of the wall
        t_metal = max(tw + (conv + lit) * r_tube for tw, conv, lit, _ in spots) - 273.15
        t_face, t_mid = (None if z["fins"] else max(tw + (d.front_factor * conv + lit) * r
                                                    for tw, conv, _, lit in spots) - 273.15
                         for r in (r_tube, r_tube - r_skin))
        t_tip = None
        if z["fins"]:                                       # fin tip, hot end
            t_tip = t_metal + (z["tg"][0] - 273.15 - t_metal) * (1.0 - 1.0 / math.cosh(m_l))
        n_row = int(d.face_h / st)
        rows = length / (d.face_w * n_row)
        dp_g = rows * k_row * gm ** 2 / (2.0 * rho)
        if name == "ev":
            holdup = math.pi / 4 * di ** 2 * length / (0.5 * (vf + vg))
        else:
            holdup = math.pi / 4 * di ** 2 * length / z["v"]
        z.update(u=u, h_out=h_out, h_in=h_in, dt=dt, length=length, mass=mass, dp_w=dp_w, dp_g=dp_g,
                 t_metal=t_metal, t_face=t_face, t_mid=t_mid, rows=rows, holdup=holdup, g_in=g_in, depth=rows * sl,
                 volume=rows * sl * face, t_tip=t_tip)
        for key in total:
            total[key] += z[key]
    other = d.casing_kg + d.insulation_kg + d.supports_kg + d.fittings_kg
    return dict(zones=zones, total=total, q_rad=q_rad, t_fe=t_fe, t_flame=gas_t(h_flame), t_stack=tg[3], row_m=row_m,
                q_fuel=q_fuel, mg=mg, duty=duty, other=other, boiler_kg=total["mass"] + other,
                all_kg=N_BOILERS * (total["mass"] + other))


def surface(l: float, w: float, h: float) -> float:
    return 2.0 * (l * w + l * h + w * h)


def casing_length(depth: float) -> float:
    """Outside length of one casing: two boilers back to back, either side of the dividing wall."""
    return 2.0 * (WALL + BURNER_BOX + FLAME_L + depth) + OUTLET_L


def furnace(d: Design, r: dict, c: S.Cycle = S.Cycle()) -> dict:
    """Room and services for the burners: the casing as redrawn and, for comparison, as first drawn."""
    depth = r["total"]["depth"]
    q = r["q_fuel"] / 1000.0                                           # MW, one boiler
    # first drawing: gas along the 0.89 m side, so the banks used most of it
    fw, fl, fh = (s - 2 * WALL for s in FIRST_OUTSIDE)
    left = fl - depth
    # redrawn
    flame_h = CASING_H - 2 * WALL - BURNER_BOX                         # burner below; relief panel above
    lined = d.face_w * flame_h + d.face_w * FLAME_L + 2 * flame_h * FLAME_L     # end, floor and both sides
    volume = d.face_w * flame_h * FLAME_L
    relief = d.face_w * FLAME_L                                        # panel in the flame space roof
    fuel = S.cycle_properties(c)["fuel_kg_s"]                          # kg/s, all four
    air = fuel * 15.6 * d.excess_air
    gas = N_BOILERS * r["mg"]
    air_m3 = air / gas_props(293.15)[3]
    flue_m3 = gas / gas_props(r["t_stack"])[3]
    p, v = S.Params(), 170.0 * S.MPH
    ram = air * v                                                      # N: momentum of the air taken aboard
    return dict(left=left, first_mw_m3=q / (fw * fh * left), first_end=q / (fw * fh),
                first_bank=q / (d.face_w * d.face_h), length=casing_length(depth), flame_h=flame_h, lined_m2=lined,
                load=q / lined, mw_m3=q / volume, relief_m2=relief,
                stay_ms=1000.0 * volume / (r["mg"] / gas_props(r["t_flame"])[3]),
                casing_m2=surface(casing_length(depth), CASING_W, CASING_H) / 2,
                first_casing_m2=surface(*FIRST_OUTSIDE), mw=q, air=air, air_m3=air_m3, gas=gas, flue_m3=flue_m3,
                flue_m2=flue_m3 / FLUE_V, slot_m2=4 * (OUTLET_L - DIV_T) / 2 * d.face_w,
                fan_kw=air_m3 * (r["total"]["dp_g"] + BURNER_DUCT_DP) / 0.6 / 1000.0, ram_n=ram,
                dcd=ram / (0.5 * p.rho * v * v * p.area), lpg_kw=fuel * LPG_BOIL_KJ)


def report_furnace(d: Design, r: dict) -> None:
    f, t = furnace(d, r), r["total"]
    w, l, h = FIRST_OUTSIDE
    print("\nFURNACE AND BURNER SPACE (one boiler unless said)")
    print(f"  AS FIRST DRAWN, a {w} x {l} x {h} m casing per boiler: tube banks {t['depth']:.2f} m deep along the "
          f"{l - 2 * WALL:.2f} m inside,")
    print(f"    leaving {f['left']:.2f} m for burner, flame and flue: {f['first_mw_m3']:.0f} MW/m3; a flat burner would "
          f"need {f['first_end']:.1f} MW/m2 over the whole end,")
    print(f"    {f['first_bank']:.1f} MW/m2 over the face of the banks.  No burner fits.")
    print(f"  AS REDRAWN, two boilers to a {f['length']:.2f} x {CASING_W} x {CASING_H} m casing, a burner at each end, "
          f"a dividing wall and a gas outlet each:")
    print(f"    flame space {FLAME_L:.2f} m long and {f['flame_h']:.2f} m high; burner on its end, floor and both sides "
          f"{f['lined_m2']:.2f} m2 = {f['load']:.1f} MW/m2;")
    print(f"    roof of the flame space: explosion relief panel {f['relief_m2']:.2f} m2 (NOT sized against any standard); "
          f"heat release in the flame space {f['mw_m3']:.0f} MW/m3;")
    print(f"    gas spends about {f['stay_ms']:.0f} ms there before the first tubes")
    print(f"    casing {f['casing_m2']:.2f} m2 a boiler ({f['first_casing_m2']:.2f} as first drawn): casing and "
          f"insulation {d.casing_kg + d.insulation_kg:.0f} kg (95)")
    print(f"  heat input {f['mw']:.2f} MW: {f['mw'] / (CAR_MW / CAR_BOILERS):.1f} times one boiler of the 2009 steam car "
          f"({CAR_MW:g} MW over {CAR_BOILERS}, reported)")
    print(f"  combustion air, four boilers: {f['air']:.2f} kg/s ({f['air_m3']:.2f} m3/s)")
    print(f"  fans: {t['dp_g'] / 1000:.1f} kPa across the tubes + {BURNER_DUCT_DP / 1000:.1f} kPa burner and ducts "
          f"(assumed) = about {f['fan_kw']:.0f} kW for four")
    print(f"  flue, four boilers: {f['gas']:.2f} kg/s at {r['t_stack'] - 273.15:.0f} C = {f['flue_m3']:.1f} m3/s; needs "
          f"{f['flue_m2']:.2f} m2 at {FLUE_V:g} m/s, the four roof passages give {f['slot_m2']:.2f} m2")
    print(f"  drag of taking that air aboard at 170 mph: {f['ram_n']:.0f} N, +{f['dcd']:.3f} on Cd")
    print(f"  heat to turn the LPG into gas: about {f['lpg_kw']:.0f} kW")
    report_intake()


def report_layouts(d: Design) -> None:
    """The row facing the flame: three layouts, the hottest wall anywhere in the boiler for each."""
    print("\nTHE ROW FACING THE FLAME: hottest wall in the boiler, on the side facing the flame or gas")
    print("  (the wall is good for about 580 C at the middle of its thickness, engineering_challenges.md 7.4)")
    print("  layout                                       middle of the wall    outside surface       coil m")
    # in brackets: gas-side coefficient +25 %, then flame radiation +50 % (emissivity 0.30)
    for label, change in (("superheater in front, steam leaves there", dict(screen_row=False, sh_turned=False)),
                          ("superheater in front, turned round", dict(screen_row=False)),
                          ("a water row in front of it (the design)", dict(screen_row=True))):
        runs = [size(replace(d, **change, **extra)) for extra in ({}, dict(gas_h_factor=1.25),
                                                                  dict(flame_emissivity=1.5 * d.flame_emissivity))]
        a, b, c = (max(z["t_mid"] or 0.0 for z in r["zones"].values()) for r in runs)
        e, f, g = (max(z["t_face"] or 0.0 for z in r["zones"].values()) for r in runs)
        print(f"  {label:44s} {a:4.0f} C ({b:3.0f}, {c:3.0f})    {e:4.0f} C ({f:3.0f}, {g:3.0f})    "
              f"{runs[0]['total']['length']:5.0f}")
    print("  in brackets: gas gives its heat 25 % harder than the textbook figure; flame radiates half as much again")


def report_intake() -> None:
    """What the intake drag costs: the simulator includes it, so compare with it switched off."""
    p = S.finalise(S.Params())
    q = replace(p, air_per_fuel=0.0)
    v = 170.0 * S.MPH
    print("  the simulator (stoke_bank_sim.py) includes that drag.  The current design with it left out:")
    for course, extra in (("down the bank", {}), ("on level track", dict(grade=0.0))):
        a, b = (S.run_accel(replace(pp, **extra))["ev"]["170"] for pp in (q, p))
        print(f"    170 mph {course:14s}: {a['t']:.1f} s, {a['x'] / 1000:.2f} km without it; "
              f"{b['t']:.1f} s, {b['x'] / 1000:.2f} km with it")
    spare = []
    for pp in (q, p):
        f_av = min(S.drive_full(v, pp)[0], S.f_adh(v, pp))
        rr = S.resist_mech(v, pp) + S.resist_aero(v, pp) + S.intake_drag(v, pp)
        spare.append((f_av - rr) / rr * 100.0)
    print(f"    spare thrust at 170 mph on the level: {spare[0]:.0f} % without it, {spare[1]:.0f} % with it")


def lightest(base: Design) -> tuple[float, Design]:
    """Lightest of a grid of gas-lane heights and tube sizes, within 30 bar water-side and 2.5 kPa gas-side drop."""
    best = None
    for face_h in (0.25, 0.30, 0.35, 0.40, 0.50):
        for ev_od, ev_t in ((19.05, 2.0), (22.0, 2.3), (25.4, 2.6)):
            for sh_od, sh_t in ((22.0, 2.3), (25.4, 2.6)):
                d = replace(base, face_h=face_h, ev_od=ev_od, ev_t=ev_t, sh_od=sh_od, sh_t=sh_t)
                r = size(d)
                if (r["total"]["dp_w"] <= 30e5 and r["total"]["dp_g"] <= 2500.0
                        and (best is None or r["all_kg"] < best[0])):
                    best = (r["all_kg"], d)
    return best


def main() -> int:
    d = Design()
    r = size(d)
    print("ONE BOILER OF FOUR (first-order estimate; see the file header for what is assumed)")
    print(f"  duty {sum(r['duty'].values()):.0f} kW into steam, fuel {r['q_fuel']:.0f} kW, gas {r['mg']:.2f} kg/s: "
          f"flame {r['t_flame']-273.15:.0f} C, after furnace radiation ({r['q_rad']:.0f} kW) {r['t_fe']-273.15:.0f} C, "
          f"stack {r['t_stack']-273.15:.0f} C")
    print("  zone         tube mm      kW    U W/m2K   length m   mass kg   water dp bar   metal C   facing C   mid C")
    for name, label in (("eco", "economiser"), ("scr", "water row"), ("ev", "evaporator"), ("sh", "superheater")):
        if name not in r["zones"]:
            continue
        z = r["zones"][name]
        q = z["q"] if name in ("scr", "ev") else r["duty"][name]       # the water row does part of the boiling
        tube = f"{z['od']:.2f}x{z['t']:.1f}" + (" fin" if z["fins"] else "")
        print(f"  {label:11s} {tube:12s} {q:5.0f}   {z['u']:7.0f}   {z['length']:8.0f}   {z['mass']:7.0f}   "
              f"{z['dp_w']/1e5:12.1f}   {z['t_metal']:7.0f}   "
              + (f"{z['t_face']:8.0f}   {z['t_mid']:5.0f}" if z["t_face"] else "       -       -"))
    print("  metal: outside of the tube, averaged round it.  facing: outside, on the side facing the flame or gas.")
    print("  mid: the middle of the wall on that side, the figure to hold against the wall's limit.")
    t = r["total"]
    print(f"  coil total: {t['length']:.0f} m, {t['mass']:.0f} kg; water-side drop {t['dp_w']/1e5:.0f} bar; "
          f"water held in the tube about {t['holdup']:.0f} kg")
    print(f"  feed end of the coil is at about {S.Cycle().p1_mpa*10 + t['dp_w']/1e5:.0f} bar; economiser fin tips "
          f"about {r['zones']['eco']['t_tip']:.0f} C")
    print(f"  gas-side drop across the tube banks {t['dp_g']/1000:.1f} kPa")
    print(f"  casing, insulation, supports, fittings: {r['other']:.0f} kg (judgement)")
    print(f"  ONE BOILER {r['boiler_kg']:.0f} kg; FOUR {r['all_kg']:,.0f} kg  (spec allowance was 1,160 kg)")
    report_layouts(d)
    report_furnace(d, r)
    print("\nSENSITIVITY (four boilers, kg)")
    cases = (("as above", d), ("gas-side coefficient -25 %", replace(d, gas_h_factor=0.75)),
             ("gas-side coefficient +25 %", replace(d, gas_h_factor=1.25)),
             ("no fins on the economiser", replace(d, fins=False)),
             ("no surface margin", replace(d, area_margin=1.0)),
             ("casing etc. +50 kg a boiler", replace(d, casing_kg=d.casing_kg + 50.0)),
             ("25.4 x 2.6 tube throughout, bare", replace(d, fins=False, eco_od=25.4, eco_t=2.6)),
             ("narrower gas lane (0.65 x 0.30 m)", replace(d, face_h=0.30)),
             ("wider gas lane (0.65 x 0.50 m)", replace(d, face_h=0.50)),
             ("22 x 2.3 evaporator and superheater", replace(d, ev_od=22.0, ev_t=2.3, sh_od=22.0, sh_t=2.3)))
    for label, dd in cases:
        rr = size(dd)
        print(f"  {label:36s} {rr['all_kg']:6,.0f}   coil {rr['total']['mass']:4.0f} kg a boiler, "
              f"water dp {rr['total']['dp_w']/1e5:3.0f} bar, gas dp {rr['total']['dp_g']/1000:3.1f} kPa")
    kg, b = lightest(d)
    print(f"  lightest of the grid searched: {kg:,.0f} kg (lane 0.65 x {b.face_h:.2f} m, evaporator {b.ev_od:g} mm, "
          f"superheater {b.sh_od:g} mm)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
