"""
cooling_study.py  --  Steam 170-PWR: the heat to be dealt with on one run, what takes it, and what the casing must
let in and out

    python cooling_study.py                                              (numpy and scipy, nothing else)
    python cooling_study.py --chart renders/cooling/Steam170_PWR_heat.png        (also matplotlib)

The run is the flat-track one: from a standstill to 170 mph, 402 m timed at that speed, then an emergency-rate stop.
Speeds, clutch heat and brake energy come from stoke_bank_sim.py, the air and flue figures from boiler_sizing.py and
the sizes of ducts and openings from steam170_cad.py.  Everything marked ASSUMED is a round figure chosen here, not
designed or measured.  Warm-up and waiting with the boilers lit are not covered.  See COOLING.md.
"""
from __future__ import annotations

import argparse
import math
import os
from dataclasses import replace

import numpy as np

import boiler_sizing as B
import steam170_cad as C
import stoke_bank_sim as S

MPH170 = 170.0 * S.MPH
TIMED_M = 402.0                    # the timed section

# drive train and starting clutch
GEARBOX_SHARE = 0.5                # ASSUMED: part of the drive-train loss in the oil-cooled clutch box and reduction box
PLATES_KG, STEEL_CP = 80.0, 500.0  # clutch pack (engineering_challenges.md section 3)
OIL_CP = 2000.0                    # J/(kg K)
SUMP_KG = 50.0                     # ASSUMED: oil in the sump the clutch and gearbox share
PUMP_KG_S = 3.0                    # ASSUMED: oil pumped through the clutch pack
PUMP_PA, PUMP_EFF = 4.0e5, 0.55    # ASSUMED: pressure the oil pump works against, and its efficiency with motor
OIL_RHO = 870.0                    # kg/m3
PICKUP = 0.7                       # ASSUMED: how close the oil gets to the plate temperature on the way through
COOLER_UA = 3000.0                 # W/K, ASSUMED: oil-to-water cooler (120 kW at a 40 K difference)
OIL_START_C, WATER_C = 60.0, 20.0  # ASSUMED: warm oil, and the tank water the sim already uses
WATER_CP = 4186.0

# brakes
DISC_H_STILL, DISC_H_FAN = 15.0, 45.0   # W/(m2 K), ASSUMED: cooling when stopped, in still air and with a fan on it
DISC_FACE_M2 = 1.0                      # ASSUMED: area of one ventilated disc that the air reaches

# brake drums with the air split into separate streams, after McLaren's 2025 Formula 1 rear brakes
DUCT_M2 = 0.012                    # ASSUMED: air intake for each drum, about a 125 mm round duct
DUCT_SPEED_RATIO = 0.6             # ASSUMED: speed of the air entering it, as a share of the vehicle's
DISC_H_BARE = 40.0                 # W/(m2 K) at 175 mph, ASSUMED: an open disc spinning behind the skirts
DISC_H_DRUM = 120.0                # ASSUMED: in a drum with air led onto it
DISC_H_DRUM_RANGE = (80.0, 200.0)  # how far out that could be
DRUM_KG = 60                       # ASSUMED: eight drums, their ducts and four shutters

# keeping the brake heat off the floor above each bogie after a stop
DISC_EMISS = 0.8                       # ASSUMED: how well a used disc gives off radiant heat
PAINT_EMISS, BRIGHT_EMISS = 0.9, 0.3   # ASSUMED: painted floor; thin stainless that is no longer clean
PLATE_M = 0.006                        # ASSUMED: steel floor plate that has to be warmed, m
PLATE_TOP_H, PLATE_TOP_C = 5.0, 30.0   # ASSUMED: from the top of the floor, with equipment standing on it
BAY_H = 8.0                            # W/(m2 K), ASSUMED: between the air under the floor and what it touches
BAY_SHARES = (0.2, 0.5)                # ASSUMED: that air's rise as a share of the discs' rise, vented to trapped
FAN_SHARE, FAN_AFTER_S = 0.05, 180.0   # ASSUMED: with ground fans under the bogie, three minutes after the stop
GAP_H = 3.0                            # W/(m2 K), ASSUMED: air stirring across a 25 mm gap
WOOL_K, GEL_K = 0.06, 0.028            # W/(m K) at 200 C, makers' data: silicate wool and aerogel blankets
WOOL_RHO, GEL_RHO = 128.0, 200.0       # kg/m3, the same
SHEET_KG_M2, FOIL_KG_M2 = 3.9, 2.1     # 0.4 mm stainless with fixings; foil wrapping and fixings for a blanket
COVER_M2 = 8.0                         # ASSUMED: 2 m across by 1 m along over each of the four axles
PESSIMISTIC = (0.003, 0.8)             # floor plate m and share of the discs' rise, if the above has been too kind
WOOL, GEL = (0.025, WOOL_K, WOOL_RHO), (0.010, GEL_K, GEL_RHO)   # blankets: thickness m, W/(m K), kg/m3
FLOOR_OPTIONS = (                      # (name, metal sheet below an air gap, blanket, blanket on top of the floor)
    ("nothing added", False, None, False),
    ("10 mm aerogel blanket on the floor", False, GEL, True),
    ("under it: bright sheet, 25 mm gap", True, None, False),
    ("under it: 25 mm silicate wool", False, WOOL, False),
    ("under it: 10 mm aerogel", False, GEL, False),
    ("under it: sheet, gap and wool", True, WOOL, False),
)
SIGMA = 5.67e-8

# hot surfaces
CASING_W_M2 = 1500.0               # ASSUMED: heat through 50 mm of lagging to an outer skin near 190 C
OTHER_HOT_KW = 6.0                 # ASSUMED: turbine casing and steam pipes
PLANT_H = 8.0                      # W/(m2 K), ASSUMED: from the air in the plant space to its walls
PLANT_WALL_M2 = 30.0               # ASSUMED: area of those walls, floor and roof
PLANT_WALL_C = 40.0                # ASSUMED: their inner face, cooled by the airflow outside
PURGE_KG_S = 0.5                   # ASSUMED: outside air swept through the plant space all the time

# crew and ducts
AIR_C, AIR_CP, AIR_RHO = 20.0, 1005.0, 1.2
PROPANE_LEL, PROPANE_RHO = 0.021, 1.83     # least gas in air that can burn, by volume; gas density, kg/m3
CAB_AIR_KG_S = 0.2                 # ASSUMED: fresh air for the cab
EXHAUST_OLD_M2 = 0.04              # the 0.2 x 0.2 m turbine exhaust drawn before, to compare with the one drawn now

GROWTH_BEFORE = (1809.0, 0.097)    # growth allowance in mass_budget.md before the cooling kit: kg and share
GROWTH_AFTER = (1550.0, 0.082)     # and after it, before the safety kit


def added_items():
    """The kit added for cooling, ventilation, heat and the end caps, as entered in steam170_cad.py."""
    return [i for i in C.ITEMS if i.group == "cooling and ventilation"
            or i.name.startswith(("Heat insulation", "Metal liners", "Heat barrier", "Lagging", "End cap latches"))]


# --------------------------------------------------------------------------- the run
def the_run():
    p = S.finalise(S.Params(grade=0.0))
    r = S.run_accel(p, record=True, stop_at_mph=170.0)
    stop = S.run_brake(p)
    failed = S.run_brake(p, S.BrakeModel(chute_cda=0.0))
    hold_s = TIMED_M / MPH170
    hold_n = S.resist_mech(MPH170, p) + S.resist_aero(MPH170, p)
    hold_n += S.intake_drag(MPH170, p, hold_n / S.drive_full(MPH170, p)[0])
    return p, r, stop, failed, hold_s, hold_n


def drive_history(p, r, hold_s, hold_n, dt=0.1):
    """(slip power W, drive-train loss W, steam flow fraction) every dt while the boilers are firing."""
    rows = []
    for _, _, v, f, f_full, _, slip, _ in r["traj"]:
        slip_w = 0.0
        if slip:
            torque = f * p.r_w / (p.eta_tr * p.i_ratio)
            slip_w = torque * (p.w_lock - p.i_ratio * v / p.r_w)
        rows.append((slip_w, f * v * (1.0 / p.eta_tr - 1.0), f / f_full))
    phi = hold_n / S.drive_full(MPH170, p)[0]
    rows += [(0.0, hold_n * MPH170 * (1.0 / p.eta_tr - 1.0), phi)] * round(hold_s / dt)
    return rows


def clutch_and_oil(p, rows, dt=0.1, cooler=COOLER_UA, sump=SUMP_KG):
    """Clutch plates and sump oil as two lumps; the cooler passes heat to the feedwater on its way to the boilers."""
    plates = oil = peak_plates = peak_oil = OIL_START_C
    peak_water = WATER_C
    to_water = 0.0
    for slip_w, loss_w, phi in rows:
        picked = PICKUP * PUMP_KG_S * OIL_CP * (plates - oil)
        flow = phi * p.cycle.mdot_full
        cooled = 0.0
        if flow > 0.01 and cooler > 0.0:
            cw = flow * WATER_CP
            eff = 1.0 - math.exp(-cooler / cw)                  # water warming through the cooler, oil side mixed
            cooled = eff * cw * (oil - WATER_C)
            peak_water = max(peak_water, WATER_C + cooled / cw)
        plates += (slip_w - picked) * dt / (PLATES_KG * STEEL_CP)
        oil += (picked + GEARBOX_SHARE * loss_w - cooled) * dt / (sump * OIL_CP)
        to_water += cooled * dt
        peak_plates, peak_oil = max(peak_plates, plates), max(peak_oil, oil)
    return dict(plates=peak_plates, oil=peak_oil, oil_end=oil, water=peak_water, to_water=to_water)


def disc_cool_minutes(t_from_c, h, kg, cp, to_c=100.0, air_c=20.0):
    return kg * cp / (h * DISC_FACE_M2) * math.log((t_from_c - air_c) / (to_c - air_c)) / 60.0


# --------------------------------------------------------------------------- air and steam in and out
def exhaust(p):
    """Turbine exhaust state: the steam's heat after the shaft work is taken out of it."""
    c, props = p.cycle, S.cycle_properties(p.cycle)
    h2 = props["h1"] - c.p_shaft_w / c.mdot_full / 1000.0
    lo, hi = S.tsat_k(c.p2_mpa) + 0.01, 800.0
    if h2 <= S.region2_hs(c.p2_mpa, lo)[0]:                                  # wet steam
        x = (h2 - props["hf2"]) / (props["hg2"] - props["hf2"])
        t, v = lo, x * S.region2_hs(c.p2_mpa, lo)[2]
    else:
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if S.region2_hs(c.p2_mpa, mid)[0] < h2 else (lo, mid)
        t, v = lo, S.region2_hs(c.p2_mpa, lo)[2]
    return dict(t_c=t - 273.15, m3_s=c.mdot_full * v, rho=1.0 / v, kw=c.mdot_full * (h2 - props["h_fw"]),
                dh_s=props["dh_s"], v=v)


def openings(p):
    d = B.Design()
    r = B.size(d)
    f = B.furnace(d, r)
    ex = exhaust(p)
    drawn = (C.DUCT_X1 - C.DUCT_X0) * 2 * C.DUCT_HW
    intake = 2 * (C.AIRD_Y1 - C.AIRD_Y0) * (C.AIRD_Z1 - C.AIRD_Z0)
    grille = (C.GRILLE_X1 - C.GRILLE_X0) * (C.GRILLE_Z1 - C.GRILLE_Z0)          # one side
    return dict(f=f, ex=ex, t_stack=r["t_stack"] - 273.15, drawn_m2=drawn, intake_m2=intake, grille_m2=grille)


# --------------------------------------------------------------------------- the plant space
def plant_air_c(hot_kw, purge_kg_s):
    """Steady temperature of the air in the plant space: heat in from the hot surfaces, out to the walls and purge."""
    walls, flow = PLANT_H * PLANT_WALL_M2, purge_kg_s * AIR_CP
    return (hot_kw * 1000.0 + walls * PLANT_WALL_C + flow * AIR_C) / (walls + flow)


def leak_held_g_s(purge_kg_s):
    """Gas leak that the purge keeps down to a quarter of the least that can burn."""
    return 0.25 * PROPANE_LEL * purge_kg_s / AIR_RHO * PROPANE_RHO * 1000.0


def runs_with(extra_n):
    """Runs to 170 mph, flat and down the bank, with extra_n(v) newtons of drag on top of the published case."""
    plain = S.intake_drag
    S.intake_drag = lambda v, p, phi=1.0: plain(v, p, phi) + extra_n(v)
    try:
        return [S.run_accel(S.finalise(p), stop_at_mph=170.0) for p in (S.Params(grade=0.0), S.Params())]
    finally:
        S.intake_drag = plain


# --------------------------------------------------------------------------- brake drums
def duct_drag(v, discs=8):
    """Drag of the air the drums' intakes take in when open, N: all of its forward speed counted as lost."""
    return discs * AIR_RHO * DUCT_M2 * DUCT_SPEED_RATIO * v * v


def stop_with_cooling(p, bm, h175, intakes_open=False, v0_mph=175.0, dt=0.05):
    """The simulator's emergency stop, with each disc also losing heat to the air and any open intakes' drag."""
    v = v0_mph * S.MPH
    x = t = 0.0
    temp = peak = bm.t0_c
    body = replace(p, cd=min(p.cd, bm.cd_max))
    while v > 0.05 and t <= 600.0:
        brake = min(bm.f_cap_n, S.f_adh(v, p, bm.wsp_eff)) if t >= bm.delay_s else 0.0
        drag = S.resist_aero(v, body) + S.resist_mech(v, p)
        if t >= bm.chute_delay_s:
            drag += 0.5 * p.rho * bm.chute_cda * v * v
        if intakes_open and t >= bm.delay_s:
            drag += duct_drag(v, bm.n_discs)
        v_new = max(v - (brake + drag) / p.m_eff * dt, 0.0)
        v_mid = 0.5 * (v + v_new)
        h = h175 * (v_mid / (175.0 * S.MPH)) ** 0.8
        temp += (brake * v_mid / bm.n_discs - h * DISC_FACE_M2 * (temp - AIR_C)) * dt / (bm.disc_mass_kg * bm.cp)
        peak = max(peak, temp)
        x += v_mid * dt
        v, t = v_new, t + dt
    return dict(dist=x, time=t, peak=peak)


def drum_cases(p, stop, failed):
    """(label, open disc, in a drum, coolest and hottest drum figure over the range) for the two stops."""
    out = []
    for label, bm, published in (("parachute works", S.BrakeModel(), stop),
                                 ("parachute fails", S.BrakeModel(chute_cda=0.0), failed)):
        same = stop_with_cooling(p, bm, 0.0)               # with no cooling it must reproduce the simulator
        if abs(same["peak"] - published["t_peak_c"]) > 0.5 or abs(same["dist"] - published["dist"]) > 1.0:
            raise SystemExit("the brake drum loop no longer matches stoke_bank_sim.run_brake")
        bare = stop_with_cooling(p, bm, DISC_H_BARE)
        drum = stop_with_cooling(p, bm, DISC_H_DRUM, intakes_open=True)
        hottest, coolest = (stop_with_cooling(p, bm, h, intakes_open=True)["peak"] for h in DISC_H_DRUM_RANGE)
        out.append((label, bare, drum, coolest, hottest))
    return out


def drum_picture(path):
    """Side view of one disc to the 3D model's dimensions: open as drawn now, and inside a McLaren-style drum."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 11})
    cool, hot, steel, line = "#00a888", "#f47230", "#b9b9b9", "#333333"
    z = C.WHEEL_R                                                   # axle height

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.0), dpi=150)

    def arrow(ax, a, b, colour, bend=0.0, width=2.4):
        ax.add_patch(FancyArrowPatch(a, b, connectionstyle=f"arc3,rad={bend}", arrowstyle="-|>", mutation_scale=14,
                                     linewidth=width, color=colour, zorder=6))

    for ax, title in zip(axes, ("As drawn now", "In a drum, with the air split up")):
        ax.set_xlim(-0.78, 0.78)
        ax.set_ylim(-0.09, 1.19)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=13, pad=4)
        ax.add_patch(Rectangle((-0.78, -0.03), 1.56, 0.03, color="#777777"))                      # rail
        ax.add_patch(Rectangle((-0.78, C.KEEP_Z), 1.56, C.DECK_Z1 - C.KEEP_Z, color=line))        # floor
        ax.text(0.0, 1.08, "floor: crew above the front bogie,\nfuel tank and batteries above the rear",
                ha="center", va="center", fontsize=10)
        ax.add_patch(Circle((0, z), C.WHEEL_R, fill=False, linestyle=(0, (4, 4)), color="#aaaaaa", zorder=1))
        ax.add_patch(Circle((0, z), C.DISC_R, color=steel, zorder=3))                             # disc
        ax.add_patch(Circle((0, z), C.DISC_RING_R, color="#d4d4d4", zorder=3))
        ax.add_patch(Circle((0, z), C.AXLE_R, color="#777777", zorder=3))
        ax.add_patch(Rectangle((-C.CAL_HL, C.CAL_Z0), 2 * C.CAL_HL, C.CAL_Z1 - C.CAL_Z0, color="#555555",
                               zorder=4))
        ax.text(0.0, z - 0.14, "disc", ha="center", va="center", zorder=7)
        ax.text(-0.77, -0.075, "rail", fontsize=9, color="#666666", va="center")

    now, drum = axes
    for x, bend in ((-0.2, 0.15), (0.0, 0.0), (0.2, -0.15)):
        arrow(now, (x, 0.80 if x == 0.0 else 0.74), (x * 1.5, 0.965), hot, bend)
    now.text(0.34, 0.80, "heat rises\nto the floor", color="#191919", fontsize=10, va="center")
    now.text(0.34, 0.20, "dashed: the\nwheel behind", color="#666666", fontsize=9, va="center")

    inner, outer = C.DISC_R + 0.037, C.DISC_R + 0.062                # clears the caliper
    for r in (inner, outer):
        drum.add_patch(Circle((0, z), r, fill=False, linewidth=1.6, color=line, zorder=5))
    drum.add_patch(Circle((0, z), (inner + outer) / 2, fill=False, linewidth=6.0, color=cool, alpha=0.35, zorder=4))
    arrow(drum, (0.74, 0.74), (0.27, 0.70), cool, 0.1, 3.2)                                       # intake
    drum.plot([0.715, 0.685], [0.79, 0.68], color=line, linewidth=4, zorder=7)                    # shutter
    drum.text(0.77, 0.895, "air in, through a\nshutter that stays\nshut until braking", ha="right", fontsize=9.5,
              va="center")
    arrow(drum, (0.25, 0.69), (0.09, 0.75), cool, 0.25)                                           # to the caliper
    arrow(drum, (0.25, 0.68), (0.17, 0.40), cool, -0.25)                                          # to the faces
    arrow(drum, (-0.18, 0.37), (-0.30, 0.31), cool, 0.0)
    arrow(drum, (-0.30, 0.30), (-0.70, 0.16), hot, -0.1, 3.2)                                     # out
    drum.text(-0.77, 0.30, "hot air out,\nlow and back", fontsize=9.5, va="center")
    drum.text(0.40, 0.46, "to the disc\nfaces and\ncaliper", fontsize=9.5, va="center", color="#191919")
    drum.annotate("extra layer of\ncool air round\nthe outside", xy=(-0.20, 0.76), xytext=(-0.77, 0.84),
                  fontsize=9.5, va="center", arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.9))
    fig.text(0.5, 0.02, "Side view, travelling to the right. Disc, caliper, wheel and floor are to the 3D model's "
             "sizes; the drum and ducts are a sketch.", ha="center", fontsize=9.5, color="#666666")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.07, wspace=0.04)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


# --------------------------------------------------------------------------- the floor above a bogie
def floor_view(step=0.05):
    """Largest share of a floor spot's view that the bogie's four brake discs fill, from the model's dimensions.
    Nothing in the way (gearbox, wheel, caliper) is counted, so it errs on the high side."""
    R, wide = C.DISC_R, C.DISC_Y1 - C.DISC_Y0
    r, a = np.meshgrid((np.arange(24) + 0.5) * R / 24, (np.arange(72) + 0.5) * 2 * np.pi / 72)
    face_x, face_z, face_a = (r * np.cos(a)).ravel(), (r * np.sin(a)).ravel(), (r * R / 24 * 2 * np.pi / 72).ravel()
    rim_a, rim_y = (m.ravel() for m in np.meshgrid((np.arange(72) + 0.5) * 2 * np.pi / 72,
                                                    C.DISC_Y0 + (np.arange(4) + 0.5) * wide / 4))
    px, py = np.meshgrid(np.arange(-1.7, 1.7001, step), np.arange(-1.1, 1.1001, step))
    view = np.zeros_like(px)

    def add(qx, qy, qz, nx, ny, nz, area):
        dx, dy = qx[:, None, None] - px, qy[:, None, None] - py
        dz = (qz - C.KEEP_Z)[:, None, None]                            # the floor looks straight down
        r2 = dx * dx + dy * dy + dz * dz
        facing = np.clip(-(nx[:, None, None] * dx + ny[:, None, None] * dy + nz[:, None, None] * dz), 0, None)
        view[...] += (np.clip(-dz, 0, None) * facing / (np.pi * r2 * r2) * area[:, None, None]).sum(axis=0)

    zero = np.zeros_like(face_x)
    for axle in (-C.WB / 2, C.WB / 2):
        for side in (1, -1):
            for y, out in ((C.DISC_Y0, -1.0), (C.DISC_Y1, 1.0)):
                add(face_x + axle, zero + side * y, C.WHEEL_R + face_z, zero, zero + side * out, zero, face_a)
            add(R * np.cos(rim_a) + axle, side * rim_y, C.WHEEL_R + R * np.sin(rim_a), np.cos(rim_a),
                np.zeros_like(rim_a), np.sin(rim_a), np.full_like(rim_a, R * 2 * np.pi / 72 * wide / 4))
    return float(view.max())


def floor_peak_c(disc_c, view, share, sheet, blanket, on_top=False, plate_m=PLATE_M, fans=False, minutes=120.0, dt=1.0):
    """Hottest that the surface things stand over gets after a stop, C: the floor plate, or the top of a blanket
    laid on it.  At a spot where the discs fill `view` of what the floor looks at."""
    bm = S.BrakeModel()
    plate_j = 7850.0 * 470.0 * plate_m                                  # J/(m2 K)
    under = blanket is not None and not on_top                          # a blanket the discs shine on
    face_j = 1580.0 if sheet else 0.0                                   # the 0.4 mm sheet
    wool_j = 0.0
    if blanket:
        wool_j = blanket[0] * blanket[2] * 1000.0
        plate_j += wool_j / 2
    disc, plate, face, mid = float(disc_c), PLATE_TOP_C, PLATE_TOP_C, PLATE_TOP_C
    peak = plate
    for i in range(int(minutes * 60 / dt)):
        fanned = fans and i * dt >= FAN_AFTER_S
        gas = AIR_C + (FAN_SHARE if fanned else share) * (disc - AIR_C)
        looks = face if (sheet or under) else plate
        emiss = BRIGHT_EMISS if (sheet or under) else PAINT_EMISS
        into = (DISC_EMISS * emiss * SIGMA * view * ((disc + 273.15) ** 4 - (looks + 273.15) ** 4)
                + BAY_H * (gas - looks))
        out = PLATE_TOP_H * (plate - PLATE_TOP_C)
        if sheet:
            other = mid if blanket else plate
            facing = BRIGHT_EMISS if blanket else PAINT_EMISS
            across = (SIGMA * ((face + 273.15) ** 4 - (other + 273.15) ** 4) / (1 / BRIGHT_EMISS + 1 / facing - 1)
                      + GAP_H * (face - other))
            face += (into - across) * dt / face_j
            if blanket:
                through = blanket[1] / blanket[0] * (mid - plate)
                mid += (across - through) * dt / (wool_j / 2 + 400.0)
                plate += (through - out) * dt / plate_j
            else:
                plate += (across - out) * dt / plate_j
        elif on_top:                                                    # mid is the top of the blanket
            through = blanket[1] / blanket[0] * (plate - mid)
            mid += (through - PLATE_TOP_H * (mid - PLATE_TOP_C)) * dt / (wool_j / 2 + 400.0)
            plate += (into - through) * dt / plate_j
        elif blanket:
            through = blanket[1] / blanket[0] * (face - plate)
            face += (into - through) * dt / (wool_j / 2 + 400.0)
            plate += (through - out) * dt / plate_j
        else:
            plate += (into - out) * dt / plate_j
        h = DISC_H_FAN if fanned else DISC_H_STILL
        disc -= h * DISC_FACE_M2 * (disc - AIR_C) * dt / (bm.disc_mass_kg * bm.cp)
        peak = max(peak, mid if on_top else plate)
    return peak


def floor_kg(sheet, blanket):
    """Weight of an option over the area covered."""
    per_m2 = SHEET_KG_M2 if sheet else 0.0
    if blanket:
        per_m2 += blanket[0] * blanket[2] + FOIL_KG_M2
    return per_m2 * COVER_M2


def floor_cases(disc_c):
    """(name, vented, trapped, pessimistic, pessimistic with ground fans, kg) for each option, at the hottest spot."""
    view = floor_view()
    thin, share = PESSIMISTIC
    rows = []
    for name, sheet, blanket, on_top in FLOOR_OPTIONS:
        temps = [floor_peak_c(disc_c, view, s, sheet, blanket, on_top) for s in BAY_SHARES]
        temps += [floor_peak_c(disc_c, view, share, sheet, blanket, on_top, thin, fans) for fans in (False, True)]
        rows.append((name, *temps, floor_kg(sheet, blanket)))
    return view, rows


def floor_picture(path):
    """Side view of one disc to the 3D model's dimensions, with the two ways of protecting what is on the floor."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyArrowPatch, Rectangle
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 11})
    cool, hot, steel, line, wool = "#00a888", "#f47230", "#b9b9b9", "#333333", "#e0a800"
    z, floor_lo, floor_hi = C.WHEEL_R, C.KEEP_Z, C.DECK_Z1
    thick = 0.035                                                    # layers drawn thicker than they are

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.0), dpi=150)

    def arrow(ax, a, b, colour, bend=0.0, width=2.4):
        ax.add_patch(FancyArrowPatch(a, b, connectionstyle=f"arc3,rad={bend}", arrowstyle="-|>", mutation_scale=14,
                                     linewidth=width, color=colour, zorder=6))

    def label(ax, text, at, to, ha="left"):
        ax.annotate(text, xy=to, xytext=at, ha=ha, va="center", fontsize=9.5,
                    arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.9), zorder=8)

    for ax, title in zip(axes, ("Suggested: blanket on the floor", "Other way: bright sheet under it")):
        ax.set_xlim(-0.78, 0.78)
        ax.set_ylim(-0.09, 1.27)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=13, pad=4)
        ax.add_patch(Rectangle((-0.78, -0.03), 1.56, 0.03, color="#777777"))                      # rail
        ax.add_patch(Rectangle((-0.78, floor_lo), 1.56, floor_hi - floor_lo, color=line))         # floor
        ax.add_patch(Circle((0, z), C.WHEEL_R, fill=False, linestyle=(0, (4, 4)), color="#aaaaaa", zorder=1))
        ax.add_patch(Circle((0, z), C.DISC_R, color=steel, zorder=3))                             # disc
        ax.add_patch(Circle((0, z), C.DISC_RING_R, color="#d4d4d4", zorder=3))
        ax.add_patch(Circle((0, z), C.AXLE_R, color="#777777", zorder=3))
        ax.add_patch(Rectangle((-C.CAL_HL, C.CAL_Z0), 2 * C.CAL_HL, C.CAL_Z1 - C.CAL_Z0, color="#555555", zorder=4))
        ax.text(0.0, z - 0.14, "hot disc", ha="center", va="center", zorder=7)
        ax.add_patch(Rectangle((-0.40, floor_hi + 0.06), 0.80, 0.19, fill=False, linewidth=1.4, color=line))
        ax.text(0.0, floor_hi + 0.155, "fuel tank, batteries\nor crew floor", ha="center", va="center", fontsize=9.5)
        ax.text(-0.77, -0.075, "rail", fontsize=9, color="#666666", va="center")

    pick, other = axes
    pick.add_patch(Rectangle((-0.78, floor_hi), 1.56, thick, color=wool, zorder=2))               # blanket on top
    label(pick, "10 mm aerogel blanket,\nsealed in foil", (0.76, 0.86), (0.55, floor_hi + thick / 2), "right")
    label(pick, "steel floor:\nit can take the heat", (-0.77, 0.86), (-0.55, floor_lo + 0.005))
    for x in (-0.2, 0.2):
        arrow(pick, (x, 0.74), (x * 1.5, 0.965), hot, -x * 0.7)
    other.add_patch(Rectangle((-0.50, floor_lo - 0.048), 1.00, 0.014, color="#8f9aa6", zorder=5))  # sheet
    label(other, "thin stainless sheet\nwith a 25 mm gap", (0.76, 0.82), (0.46, floor_lo - 0.042), "right")
    for x in (-0.2, 0.2):
        arrow(other, (x, 0.74), (x * 1.35, 0.89), hot, -x * 0.7)
        arrow(other, (x * 1.45, 0.89), (x * 2.2, 0.66), hot, -x * 1.2, 1.4)
    label(other, "turns the radiant\nheat back", (-0.77, 0.83), (-0.45, 0.70))
    for ax in axes:
        ax.text(0.40, 0.14, "dashed: the\nwheel behind", color="#666666", fontsize=9, va="center")
        ax.add_patch(Rectangle((-0.77, 0.03), 0.13, 0.20, color=cool, zorder=5))                   # ground fan
        for dz in (0.07, 0.17):
            arrow(ax, (-0.62, dz), (-0.34, dz + 0.04), cool)
        ax.text(-0.77, 0.30, "fan on the\nground, once\nit has stopped", fontsize=9.5, va="center")
    fig.text(0.5, 0.02, "Side view. Disc, wheel and floor are to the 3D model's sizes; the layers are drawn thicker "
             "than they are. A study only: nothing is designed.", ha="center", fontsize=9.5, color="#666666")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.07, wspace=0.04)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def heat_on_one_run(p, r, stop, rows, hot_kw, seconds, dt=0.1):
    """The heat that has to be put somewhere, MJ: (name, into the water, stays in the metal, blown out by air)."""
    clutch = r["ev"]["170"]["heat"] / 1e6
    drive = sum(l for _, l, _ in rows) * dt / 1e6
    hot = hot_kw * seconds / 1000.0
    air = hot * PURGE_KG_S * AIR_CP * (plant_air_c(hot_kw, PURGE_KG_S) - AIR_C) / (hot_kw * 1000.0)
    return [("Brake discs, in the stop", 0.0, stop["e_disc"] / 1e6, 0.0),
            ("Drive-train losses", GEARBOX_SHARE * drive, (1 - GEARBOX_SHARE) * drive, 0.0),
            ("Starting clutch", clutch, 0.0, 0.0),
            ("Hot boiler, turbine and pipe surfaces", 0.0, hot - air, air)]


def chart(items, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 11})
    colours = ("#257de0", "#f47230", "#00b894")                 # water, metal, air
    rows = sorted(items, key=lambda i: sum(i[1:]))
    fig, ax = plt.subplots(figsize=(10.0, 3.6), dpi=160)
    for y, (name, *parts) in enumerate(rows):
        left, total = 0.0, sum(parts)
        for value, colour in zip(parts, colours):
            if value > 0:
                ax.barh(y, value, left=left, height=0.5, color=colour, edgecolor="white", linewidth=1.5)
                if value >= 5.0 and value < total:              # split bars: say what each part is worth
                    ax.text(left + value / 2, y, f"{value:.1f}", va="center", ha="center", fontsize=10)
                left += value
        ax.text(total + 0.5, y, f"{total:.0f} MJ" if total >= 20 else f"{total:.1f} MJ", va="center", ha="left")
    ax.set_yticks(range(len(rows)), [row[0] for row in rows])
    ax.set_xlim(0, max(sum(row[1:]) for row in rows) * 1.12)
    ax.set_xlabel("heat on one run (MJ)", color="#666666")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(length=0)
    ax.tick_params(axis="x", colors="#666666")
    ax.xaxis.grid(True, color="#e7e7e7", linewidth=0.8)
    ax.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colours]
    ax.legend(handles, ["into the water on its way to the boilers", "stays in the metal for now",
                        "blown out with the air"],
              ncols=3, loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False, fontsize=10, handlelength=1.0)
    fig.tight_layout()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


# --------------------------------------------------------------------------- report
def main(argv=None):
    ap = argparse.ArgumentParser(description="heat and openings on one run")
    ap.add_argument("--chart", metavar="PNG")
    ap.add_argument("--drum-picture", metavar="PNG")
    ap.add_argument("--floor-picture", metavar="PNG")
    a = ap.parse_args(argv)
    p, r, stop, failed, hold_s, hold_n = the_run()
    dt = 0.1
    rows = drive_history(p, r, hold_s, hold_n, dt)
    firing = len(rows) * dt
    o = openings(p)
    f, ex = o["f"], o["ex"]
    cycle = S.cycle_properties(p.cycle)

    print(f"The run: 170 mph at {r['ev']['170']['t']:.1f} s, {hold_s:.1f} s timed, stop in {stop['time']:.0f} s")

    print("\n1. Heat at full power")
    print(f"  fuel {cycle['q_fuel_w'] / 1e6:.2f} MW, into steam {cycle['q_steam_w'] / 1e6:.2f} MW")
    print(f"  up the flues {f['gas']:.2f} kg/s at {o['t_stack']:.0f} C; out of the turbine exhaust "
          f"{ex['kw'] / 1000:.2f} MW above feed temperature; turbine shaft {p.cycle.p_shaft_w / 1e3:.0f} kW")
    print(f"  drive train loses {p.cycle.p_shaft_w * (1 - p.eta_tr) / 1e3:.0f} kW of it as heat")

    hot_kw = B.N_BOILERS * f["casing_m2"] * CASING_W_M2 / 1000.0 + OTHER_HOT_KW
    items = heat_on_one_run(p, r, stop, rows, hot_kw, firing, dt)
    print("\n2. Heat to put somewhere on one run, MJ (to the water / stays in the metal / blown out with the air)")
    for name, w, m, a_ in items:
        print(f"  {name:<40}{w + m + a_:6.1f}   ({w:.1f} / {m:.1f} / {a_:.1f})")
    print(f"  hot surfaces taken as {hot_kw:.0f} kW over {firing:.0f} s of firing")
    print(f"  the LPG vaporiser needs about {f['lpg_kw']:.0f} kW, {f['lpg_kw'] * firing / 1000:.1f} MJ; taken from "
          f"the feed water at full flow that cools it by {f['lpg_kw'] * 1000 / (p.cycle.mdot_full * WATER_CP):.0f} K")

    print("\n3. Starting clutch and gearbox oil")
    clutch_j = r["ev"]["170"]["heat"]
    print(f"  clutch {clutch_j / 1e6:.2f} MJ over {r['lock_t']:.1f} s, peak {r['peak_slip_w'] / 1e3:.0f} kW")
    print(f"  plates alone, no oil: +{clutch_j / (PLATES_KG * STEEL_CP):.0f} K")
    for label, kw in (("with the cooler", {}), ("cooler failed", dict(cooler=0.0)),
                      ("half the oil", dict(sump=SUMP_KG / 2))):
        t = clutch_and_oil(p, rows, dt, **kw)
        print(f"  {label:<16} peak plates {t['plates']:.0f} C, peak oil {t['oil']:.0f} C, oil at end {t['oil_end']:.0f} C, "
              f"warmest water {t['water']:.0f} C, {t['to_water'] / 1e6:.1f} MJ to the water")
    water = r["ev"]["170"]["water"]
    base = clutch_and_oil(p, rows, dt)
    print(f"  average warming of the {water:.0f} kg of water used to 170 mph: "
          f"{base['to_water'] / (water * WATER_CP):.0f} K")
    print(f"  oil pump: about {PUMP_KG_S / OIL_RHO * PUMP_PA / PUMP_EFF / 1000:.1f} kW of electricity")

    print("\n4. Brake discs (no cooling counted during the stop)")
    bm = S.BrakeModel()
    for label, case in (("parachute works", stop), ("parachute fails", failed)):
        mins = [disc_cool_minutes(case["t_peak_c"], h, bm.disc_mass_kg, bm.cp) for h in (DISC_H_STILL, DISC_H_FAN)]
        print(f"  {label}: stop from 175 mph in {case['time']:.0f} s, {case['e_disc'] / 1e6:.1f} MJ, "
              f"{case['per_disc'] / 1e6:.2f} MJ a disc, {case['t_peak_c']:.0f} C; down to 100 C in {mins[0]:.0f} min "
              f"in still air, {mins[1]:.0f} min with a fan")

    spare = S.drive_full(MPH170, p)[0] - (S.resist_mech(MPH170, p) + S.resist_aero(MPH170, p)
                                          + S.intake_drag(MPH170, p))
    print("\n5. Plant space (steady air temperature, drag at 170 mph, spare thrust on level track "
          f"{spare:.0f} N)")
    for kg_s in (0.0, PURGE_KG_S, 2 * PURGE_KG_S):
        print(f"  purge {kg_s:.1f} kg/s: air about {plant_air_c(hot_kw, kg_s):.0f} C, {kg_s * MPH170:.0f} N, "
              f"holds a leak of {leak_held_g_s(kg_s):.0f} g/s to a quarter of what can burn "
              f"(full fuel flow {cycle['fuel_kg_s'] * 1000:.0f} g/s)")
    extra = PURGE_KG_S + CAB_AIR_KG_S
    if abs(extra - S.Params.air_extra_kg_s) > 1e-9:
        raise SystemExit("the plant-space and cab air differ from the air_extra_kg_s in stoke_bank_sim.py")
    print(f"  purge and cab air together: {extra:.1f} kg/s, {extra * MPH170:.0f} N, included in the published speeds")
    published = runs_with(lambda v: 0.0)
    left_out = runs_with(lambda v: -extra * v)

    def compare(first, changed):
        for label, before, after in zip(("flat track", "down the bank"), first, changed):
            old, new = before["ev"]["170"], after["ev"].get("170")
            said = (f"{new['t']:.1f} s, {new['x'] / 1000:.2f} km" if new
                    else f"not reached (peaks at {after['peak_v'] / S.MPH:.1f} mph)")
            print(f"  170 mph, {label}: {old['t']:.1f} s, {old['x'] / 1000:.2f} km  ->  {said}")

    print("  without that drag -> as published:")
    compare(left_out, published)

    print("\n5b. Brake drums with split air streams (an option, in none of the figures above)")
    print(f"  disc is {(C.DISC_Y0 - C.FD_HW) * 100:.0f} cm from the final drive, {(C.KEEP_Z - C.WHEEL_R - C.DISC_R) * 100:.0f} cm "
          f"under the floor and {(C.WHEEL_R - C.DISC_R) * 100:.0f} cm above the rail head")
    four_kw = 4 * DISC_H_STILL * DISC_FACE_M2 * (stop["t_peak_c"] - AIR_C) / 1000.0
    print(f"  just after the stop the four discs of a bogie give off about {four_kw:.0f} kW, "
          f"{4 * stop['per_disc'] / 1e6:.1f} MJ in all")
    for label, bare, drum, coolest, hottest in drum_cases(p, stop, failed):
        print(f"  {label}: hottest disc {bare['peak']:.0f} C open, {drum['peak']:.0f} C in a drum "
              f"({coolest:.0f} to {hottest:.0f}); stop {bare['dist']:.0f} m -> {drum['dist']:.0f} m")
    print(f"  intakes left open on the way up would add {duct_drag(MPH170):.0f} N at 170 mph:")
    compare(published, runs_with(duct_drag))
    print(f"  drums, ducts and shutters: about {DRUM_KG} kg")

    view, floor_rows = floor_cases(failed["t_peak_c"])
    print("\n5c. Floor above a bogie after a stop with the parachute failed (a study of options, none of them chosen)")
    print(f"  the discs fill at most {view:.2f} of what a spot on the floor looks at; hottest surface things stand over, C:")
    print(f"  {'':<38}{'vented':>8}{'trapped':>9}{'pessimistic':>13}{'with fans':>11}{'kg':>6}")
    for name, vented, trapped, worst, fanned, kg in floor_rows:
        print(f"  {name:<38}{vented:>8.0f}{trapped:>9.0f}{worst:>13.0f}{fanned:>11.0f}{kg:>6.0f}")

    print("\n6. Openings")
    print(f"  combustion air in {f['air']:.2f} kg/s ({f['air_m3']:.2f} m3/s) through two grilles of "
          f"{o['grille_m2']:.2f} m2 ({f['air_m3'] / (2 * o['grille_m2']):.0f} m/s) into {o['intake_m2']:.2f} m2 of duct "
          f"({f['air_m3'] / o['intake_m2']:.0f} m/s); drag {f['ram_n']:.0f} N, already in the speeds")
    print(f"  flues {f['flue_m3']:.1f} m3/s through {f['slot_m2']:.2f} m2 of roof slots: {f['flue_m3'] / f['slot_m2']:.0f} m/s")
    for label, area in (("0.2 x 0.2 m, as before", EXHAUST_OLD_M2), ("as drawn now", o["drawn_m2"])):
        speed = ex["m3_s"] / area
        back = 0.5 * ex["rho"] * speed ** 2
        print(f"  turbine exhaust {ex['m3_s']:.1f} m3/s at {ex['t_c']:.0f} C, {label} ({area:.2f} m2): {speed:.0f} m/s, "
              f"about {back / 1000:.1f} kPa of back pressure, {ex['v'] * back / 1000 / ex['dh_s'] * 100:.1f} % of the turbine's drop")
    print(f"  cab fresh air {CAB_AIR_KG_S} kg/s: {CAB_AIR_KG_S * MPH170:.0f} N at 170 mph")
    flue_n = f["gas"] * f["flue_m3"] / f["slot_m2"]
    jet_n = p.cycle.mdot_full * ex["m3_s"] / o["drawn_m2"]
    print(f"  not counted: outlets turned to point backwards would push by {flue_n + jet_n:.0f} N, before losses in "
          "the bends")

    added = added_items()
    mass = C.mass_report(verbose=False)
    print("\n7. Weight added (allowances, nothing designed; in steam170_cad.py and mass_budget.md)")
    for item in added:
        print(f"  {item.name:<48}{item.kg:>4.0f} kg")
    print(f"  total {sum(i.kg for i in added):.0f} kg.  When added it was taken from the growth allowance: "
          f"{GROWTH_BEFORE[0]:,.0f} kg ({GROWTH_BEFORE[1] * 100:.1f} %) became {GROWTH_AFTER[0]:,.0f} kg "
          f"({GROWTH_AFTER[1] * 100:.1f} %).  Since the safety kit and the {C.OPERATING_MASS / 1000:g} t ceiling the allowance "
          f"is {mass['cont']:,.0f} kg ({C.CONTINGENCY * 100:.1f} %), with {mass['ballast']:.0f} kg of ballast")

    if a.chart:
        chart(items, a.chart)
        print("\nchart written to", a.chart)
    if a.drum_picture:
        drum_picture(a.drum_picture)
        print("brake drum picture written to", a.drum_picture)
    if a.floor_picture:
        floor_picture(a.floor_picture)
        print("floor picture written to", a.floor_picture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
