#!/usr/bin/env python3
"""
STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- boiler_sizing.py (rev E)
Preliminary open-source concept study.  Not a certified design.

First-order heat-transfer sizing of ONE of the four once-through boilers: how much tube it takes to make the steam,
what that weighs, and whether the tube metal stays within the temperature the coil wall was chosen for.

    python boiler_sizing.py

Method: three zones (economiser, evaporator, superheater) in one tube path, gas passing superheater, evaporator,
economiser; log-mean temperature difference per zone; textbook correlations (Zukauskas for bare tube banks, Briggs and
Young for finned banks, Dittus-Boelter inside the tube).  The correlations and gas and water properties are textbook
values typed from memory and NOT checked against a source here.  No combustion model, no two-phase instability, no
transient, no CFD, no test data.  Treat the masses as good to perhaps +/-30 %.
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


@dataclass(frozen=True)
class Design:
    # tube: outside diameter, wall (mm).  Each wall needs about 51 to 52 MPa at the 7.58 MPa design pressure.
    eco_od: float = 19.05
    eco_t: float = 2.0
    ev_od: float = S.COIL_OD_MM
    ev_t: float = S.COIL_WALL_MM
    sh_od: float = S.COIL_OD_MM
    sh_t: float = S.COIL_WALL_MM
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
    casing_kg: float = 70.0
    insulation_kg: float = 25.0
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
    # furnace: the first tube row facing the flame takes radiation (counted to the evaporator)
    face = d.face_w * d.face_h
    t_fe = gas_t(h_flame)
    for _ in range(40):
        q_rad = d.flame_emissivity * 5.67e-8 * face * (t_fe ** 4 - (ts + 20.0) ** 4) / 1000.0
        t_fe = 0.5 * (t_fe + gas_t(h_flame - q_rad / mg))
    # gas path: superheater, evaporator, economiser
    h0 = h_flame - q_rad / mg
    h1 = h0 - duty["sh"] / mg
    h2 = h1 - (duty["ev"] - q_rad) / mg
    h3 = h2 - duty["eco"] / mg
    tg = [gas_t(h) for h in (h0, h1, h2, h3)]
    t_fw = c.t_fw_k
    zones = {
        "sh": dict(q=duty["sh"], tg=(tg[0], tg[1]), tw=(c.t1_k, ts), od=d.sh_od, t=d.sh_t, fins=False,
                   v=0.5 * (vg + props["v1"]), mu=2.4e-5, k=0.066, pr=1.05),
        "ev": dict(q=duty["ev"] - q_rad, tg=(tg[1], tg[2]), tw=(ts, ts), od=d.ev_od, t=d.ev_t, fins=False,
                   v=0.5 * (vf + vg), mu=9.5e-5, k=0.57, pr=0.9),
        "eco": dict(q=duty["eco"], tg=(tg[2], tg[3]), tw=(ts, t_fw), od=d.eco_od, t=d.eco_t, fins=d.fins,
                    v=0.00116, mu=1.6e-4, k=0.66, pr=1.07),
    }
    total = dict(length=0.0, mass=0.0, dp_w=0.0, dp_g=0.0, holdup=0.0, depth=0.0, volume=0.0)
    for name, z in zones.items():
        od, wall = z["od"] / 1000.0, z["t"] / 1000.0
        di = od - 2 * wall
        g_in = mw / (math.pi / 4 * di ** 2)                 # kg/m2s inside the tube
        re_in = g_in * di / z["mu"]
        h_in = d.h_boil if name == "ev" else 0.023 * re_in ** 0.8 * z["pr"] ** 0.4 * z["k"] / di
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
            re = gm * od / mu
            h_out = d.gas_h_factor * 0.35 * (st / sl) ** 0.2 * re ** 0.6 * pr ** 0.36 * k / od
            a_eff, a_root, m_per_m, k_row = a_tube, a_tube, m_tube, 0.4
        r_wall = od * math.log(od / di) / (2 * K_WALL)
        r_in = od / (di * h_in)
        # resistances referred to the bare outside area; fins only change the gas-side term
        r_gas = (1.0 / h_out + d.fouling) * a_tube / a_eff
        u = 1.0 / (r_gas + r_wall + r_in)
        dt = lmtd(z["tg"][0] - z["tw"][0], z["tg"][1] - z["tw"][1])
        length = d.area_margin * z["q"] * 1000.0 / (u * dt * a_tube)
        mass = length * m_per_m * d.bend_mass
        # water side pressure drop (homogeneous in the evaporator, plus acceleration)
        dp_w = friction(re_in) * length / di * g_in ** 2 * z["v"] / 2.0
        if name == "ev":
            dp_w += g_in ** 2 * (vg - vf)
        # metal temperature at the hot end of the zone (counterflow: hottest gas meets hottest water)
        q_hot = u * (z["tg"][0] - z["tw"][0])
        if name == "ev":                                    # the first row also takes the flame's radiation
            first_row_area = int(d.face_h / st) * d.face_w * a_tube
            q_hot = u * (t_fe - ts) + q_rad * 1000.0 / first_row_area
        t_metal = z["tw"][0] + q_hot * (r_wall + r_in) - 273.15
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
                 t_metal=t_metal, rows=rows, holdup=holdup, g_in=g_in, depth=rows * sl,
                 volume=rows * sl * face, t_tip=t_tip)
        for key in total:
            total[key] += z[key]
    other = d.casing_kg + d.insulation_kg + d.supports_kg + d.fittings_kg
    return dict(zones=zones, total=total, q_rad=q_rad, t_fe=t_fe, t_flame=gas_t(h_flame), t_stack=tg[3],
                q_fuel=q_fuel, mg=mg, duty=duty, other=other, boiler_kg=total["mass"] + other,
                all_kg=N_BOILERS * (total["mass"] + other),
                fan_kw=mg / gas_props(600.0)[3] * total["dp_g"] / 0.6 / 1000.0)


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
    print("  zone         tube mm      kW    U W/m2K   length m   mass kg   water dp bar   metal C")
    for name, label in (("eco", "economiser"), ("ev", "evaporator"), ("sh", "superheater")):
        z = r["zones"][name]
        q = r["duty"][name]
        tube = f"{z['od']:.2f}x{z['t']:.1f}" + (" fin" if z["fins"] else "")
        print(f"  {label:11s} {tube:12s} {q:5.0f}   {z['u']:7.0f}   {z['length']:8.0f}   {z['mass']:7.0f}   "
              f"{z['dp_w']/1e5:12.1f}   {z['t_metal']:7.0f}")
    t = r["total"]
    print(f"  coil total: {t['length']:.0f} m, {t['mass']:.0f} kg; water-side drop {t['dp_w']/1e5:.0f} bar; "
          f"water held in the tube about {t['holdup']:.0f} kg")
    print(f"  feed end of the coil is at about {S.Cycle().p1_mpa*10 + t['dp_w']/1e5:.0f} bar; economiser fin tips "
          f"about {r['zones']['eco']['t_tip']:.0f} C")
    print(f"  gas-side drop {t['dp_g']/1000:.1f} kPa, fan about {r['fan_kw']:.1f} kW per boiler")
    print(f"  casing, insulation, supports, fittings: {r['other']:.0f} kg (judgement)")
    print(f"  ONE BOILER {r['boiler_kg']:.0f} kg; FOUR {r['all_kg']:,.0f} kg  (spec allowance was 1,160 kg)")
    inside = (0.69, 0.79, 0.54)            # 0.79 x 0.89 x 0.64 m unit less 50 mm insulation all round
    v_in = inside[0] * inside[1] * inside[2]
    v_furn = v_in - t["volume"]
    print(f"  space: tube banks {t['depth']:.2f} m deep, {t['volume']:.3f} m3 of {v_in:.3f} m3 inside the casing; "
          f"left for the furnace {v_furn:.3f} m3 = {r['q_fuel']/1000/v_furn:.0f} MW/m3 of heat release")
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
