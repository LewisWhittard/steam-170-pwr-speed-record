#!/usr/bin/env python3
"""
hunting_study.py  --  Steam 170-PWR: a first estimate of bogie hunting (the wheels weaving from side to side)

A linear model of both bogies and the body: moving sideways and turning, with the body also rolling on its springs
(15 degrees of freedom).  It finds the lowest speed at which some sideways motion grows by itself instead of dying
away.  The weights and wheel sizes are
the design's.  The springs, dampers, inertias and wheel-to-rail figures are ASSUMED, because no bogie has been
designed.  A linear model like this is a first screen: a real bogie can start weaving below the speed it gives.

    python hunting_study.py                                                          (numpy and scipy)
    python hunting_study.py --picture renders/bogie/Steam170_PWR_hunting.png         (also matplotlib)

See BOGIE_HUNTING.md.
"""
from __future__ import annotations

import argparse
import math
import os
from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import brentq
from scipy.special import ellipe, ellipk

import steam170_cad as C
import stoke_bank_sim as S

GRAVITY = 9.81
R0 = C.WHEEL_R                      # wheel radius, m
AXLE_HALF_GAP = C.WB / 2            # half the bogie wheelbase, m
CONTACT_HALF = 0.75                 # ASSUMED: half the distance between the two wheel-to-rail contact points, m
RAIL_HEAD_R = 0.300                 # ASSUMED: radius of the top of the rail, m
STEEL_G, STEEL_E_STAR = 80.8e9, 115.4e9   # shear modulus, and contact modulus of steel on steel, Pa
# Kalker's linear creep coefficients C11 and C22 against b/a (a along the rail), Poisson's ratio 0.25, textbook table
KALKER = {0.5: (5.10, 4.90), 0.6: (4.78, 4.50), 0.7: (4.54, 4.21), 0.8: (4.36, 3.99), 0.9: (4.22, 3.81),
          1.0: (4.12, 3.67)}

Z_BODY_SPRINGS = (C.SSPR_Z0 + C.SSPR_Z1) / 2     # height of the springs the body sits on, m
BODY_ROLL_I = 8000.0                # ASSUMED: the body's rolling inertia about its centre of gravity, kg m2

TOP_MPH = 175.0                     # the governor: the fastest the vehicle is meant to go
WANTED_MPH = TOP_MPH * 1.1          # the onset wanted from a first estimate: a tenth above that
SPEEDS = np.arange(1.0, 160.0, 0.5)       # m/s, searched for the onset
PASS_SPEEDS = np.arange(2.0, WANTED_MPH * S.MPH + 1.0, 2.0)      # m/s, searched when only pass or fail is wanted
SEARCH_TOP_MPH = SPEEDS[-1] / S.MPH
CONICITIES = (0.05, 0.10, 0.20, 0.30, 0.40)
DRY_RANGE = (0.05, 0.10, 0.20, 0.30)          # the range a set of values is judged over
# The springs must still let the bogie swivel on a curve. ASSUMED rule: bogie turning torque no more than a tenth of
# (wheelbase x axle load), on a curve of 150 m radius (the usual "X factor" limit, from secondary sources)
X_LIMIT, CURVE_R = 0.1, 150.0
KTURN_MAX = X_LIMIT * C.WB * (C.OPERATING_MASS * GRAVITY / 4.0) / math.asin(C.BOGIE_X / CURVE_R)


@dataclass(frozen=True)
class Bogie:
    """One bogie.  Stiffness in N/m, damping in N s/m.  Everything here except the weights is ASSUMED."""

    kpx: float = 4e6           # primary spring along the track, at each axlebox (holds the axle square)
    kpy: float = 2e6           # primary spring across the track, at each axlebox
    ksy: float = 0.35e6        # secondary suspension across the track, per bogie
    csy: float = 80e3          # secondary damping across the track, per bogie
    kturn: float = 0.40e6      # secondary resistance to the bogie turning under the body, N m/rad
    kroll: float = 0.32e6      # secondary resistance to the body rolling, per bogie, N m/rad
    croll: float = 18e3        # damping of that roll, per bogie, N m s/rad
    cyaw: float = 340e3        # each yaw damper (a damper along each side between bogie and body); two per bogie
    kyaw: float = 9e6          # give of each yaw damper's mountings, as a stiffness in line with it
    m_axle: float = 805.0      # one wheelset with its axleboxes, final drive, brake discs and guides, kg
    i_axle: float = 400.0      # its turning inertia, kg m2
    m_frame: float = 1570.0    # the bogie frame with its springs, brake callipers and yaw dampers, kg
    i_frame: float = 1800.0    # its turning inertia, kg m2
    d_axlebox: float = (C.AXLEBOX_Y0 + C.AXLEBOX_Y1) / 2      # axlebox springs either side of the centre line, m
    d_yaw: float = C.YDAMP_Y   # yaw dampers either side of the centre line, as the 3D model draws them, m


def body():
    """Mass, turning inertia and height above its springs of everything the bogies carry, from the design's items."""
    carried = [i for i in C.ITEMS if i.load == "lever"]
    mass = C.OPERATING_MASS - sum(i.kg for i in C.ITEMS if i.load != "lever")
    inertia = sum(i.kg * i.x ** 2 for i in carried)
    for item in carried:                                   # the two long items have inertia of their own
        length = C.BODY_L if item.name.startswith("Chassis") else 11.0 if item.name.startswith("Streamlined") else 0.0
        if length:
            inertia += item.kg * (length ** 2 + 2.2 ** 2) / 12.0
    listed = sum(i.kg for i in carried)                            # the growth allowance is spread like the rest
    height = sum(i.kg * i.z for i in carried) / listed - Z_BODY_SPRINGS
    return mass, inertia * mass / listed, height


def contact(load_n):
    """Hertz contact patch of a wheel on the rail: half-lengths along (a) and across (b) the rail, m."""
    along, across = 1.0 / (2.0 * R0), 1.0 / (2.0 * RAIL_HEAD_R)          # relative curvatures
    assert across > along

    def mismatch(k):
        m = 1.0 - k * k
        return (ellipe(m) / k ** 2 - ellipk(m)) / (ellipk(m) - ellipe(m)) - across / along

    k = brentq(mismatch, 0.2, 0.99999)
    m = 1.0 - k * k
    a = (3.0 * load_n * (ellipk(m) - ellipe(m)) / (2.0 * math.pi * along * STEEL_E_STAR * m)) ** (1.0 / 3.0)
    return a, k * a


def creep(factor=1.0, load_n=None):
    """Creep coefficients along (f11) and across (f22) for one wheel, N."""
    a, b = contact(load_n or C.OPERATING_MASS * GRAVITY / 8.0)
    ratios = sorted(KALKER)
    c11, c22 = (np.interp(b / a, ratios, [KALKER[r][i] for r in ratios]) for i in (0, 1))
    return factor * STEEL_G * a * b * c11, factor * STEEL_G * a * b * c22


def add_creep(cmat, kmat, iy, ip, conicity, f11, f22):
    """The rail's grip on one wheelset (sideways at iy, turning at ip).  cmat is divided by the speed later."""
    cmat[iy, iy] += 2.0 * f22
    kmat[iy, ip] -= 2.0 * f22
    cmat[ip, ip] += 2.0 * f11 * CONTACT_HALF ** 2
    kmat[ip, iy] += 2.0 * f11 * CONTACT_HALF * conicity / R0


def system(conicity, bogie=Bogie(), creep_factor=1.0, with_body=True, positions=(C.BOGIE_X, -C.BOGIE_X)):
    """State matrix A0 + A1 / speed.  Without the body, the secondary suspension is held to the ground."""
    f11, f22 = creep(creep_factor)
    m_body, i_body, h_body = body()
    nb = len(positions)
    n = 6 * nb + (3 if with_body else 0)
    by, bp, br = n - 3, n - 2, n - 1                       # the body: sideways, turning, rolling
    nz = nb if bogie.cyaw > 0.0 else 0
    mass, k, c, c_rail = np.zeros(n), np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    damper_k, damper_in = np.zeros((n, nz)), np.zeros((nz, n))

    def unit(*terms):
        row = np.zeros(n)
        for index, value in terms:
            row[index] += value
        return row

    for number, x in enumerate(positions):
        base = 6 * number
        yf, pf = base + 4, base + 5
        mass[[yf, pf]] = bogie.m_frame, bogie.i_frame
        for axle, offset in enumerate((AXLE_HALF_GAP, -AXLE_HALF_GAP)):
            iy, ip = base + 2 * axle, base + 2 * axle + 1
            mass[[iy, ip]] = bogie.m_axle, bogie.i_axle
            across = unit((iy, 1.0), (yf, -1.0), (pf, -offset))
            turn = unit((ip, 1.0), (pf, -1.0))
            k += 2.0 * bogie.kpy * np.outer(across, across)
            k += 2.0 * bogie.kpx * bogie.d_axlebox ** 2 * np.outer(turn, turn)
            add_creep(c_rail, k, iy, ip, conicity, f11, f22)
        sway = unit((yf, 1.0), (by, -1.0), (bp, -x), (br, h_body)) if with_body else unit((yf, 1.0))
        swivel = unit((pf, 1.0), (bp, -1.0)) if with_body else unit((pf, 1.0))
        if with_body:
            k[br, br] += bogie.kroll
            c[br, br] += bogie.croll
        k += bogie.ksy * np.outer(sway, sway)
        c += bogie.csy * np.outer(sway, sway)
        k += bogie.kturn * np.outer(swivel, swivel)
        if nz:                                    # each pair of yaw dampers, with the give in their mountings
            k += 2.0 * bogie.kyaw * bogie.d_yaw ** 2 * np.outer(swivel, swivel)
            damper_k[:, number] = -2.0 * bogie.kyaw * bogie.d_yaw * swivel
            damper_in[number, :] = bogie.kyaw / bogie.cyaw * bogie.d_yaw * swivel
    if with_body:
        mass[[by, bp, br]] = m_body, i_body, BODY_ROLL_I
        k[br, br] -= m_body * GRAVITY * h_body              # the weight, above the springs, helps it roll

    inv = 1.0 / mass[:, None]
    a0, a1 = np.zeros((2 * n + nz, 2 * n + nz)), np.zeros((2 * n + nz, 2 * n + nz))
    a0[:n, n:2 * n] = np.eye(n)
    a0[n:2 * n, :n] = -inv * k
    a0[n:2 * n, n:2 * n] = -inv * c
    a1[n:2 * n, n:2 * n] = -inv * c_rail
    if nz:
        a0[n:2 * n, 2 * n:] = -inv * damper_k
        a0[2 * n:, :n] = damper_in
        a0[2 * n:, 2 * n:] = -np.eye(nz) * bogie.kyaw / bogie.cyaw
    return a0, a1


def growth(a0, a1, speeds):
    """For each speed, the fastest growth rate (1/s) of any motion: above nought means it grows by itself."""
    speeds = np.atleast_1d(speeds)
    return np.linalg.eigvals(a0[None, :, :] + a1[None, :, :] / speeds[:, None, None]).real.max(axis=1)


def onset(conicity, bogie=Bogie(), **kw):
    """Lowest speed (m/s) at which the vehicle hunts; inf if it does not below the top of the search."""
    a0, a1 = system(conicity, bogie, **kw)
    for start in range(0, len(SPEEDS), 40):
        chunk = SPEEDS[start:start + 40]
        bad = np.nonzero(growth(a0, a1, chunk) > 1e-6)[0]
        if len(bad):
            high = chunk[bad[0]]
            low = max(high - 0.5, 0.5)
            for _ in range(12):
                mid = (low + high) / 2.0
                low, high = (low, mid) if growth(a0, a1, mid)[0] > 1e-6 else (mid, high)
            return float(high)
    return math.inf


def self_test():
    """Two textbook results the model must reproduce.  Returns the lines to print."""
    f11, f22 = creep()
    lam = 0.2
    # 1. one wheelset on springs to the ground: the exact critical speed of the linear equations
    m, i, ky, kp = 805.0, 400.0, 3.0e6, 4.0e6
    w2 = (f11 * CONTACT_HALF ** 2 * ky + f22 * kp) / (f11 * CONTACT_HALF ** 2 * m + f22 * i)
    exact = math.sqrt(w2 / (lam / (R0 * CONTACT_HALF) - (kp - i * w2) ** 2 / (4.0 * f11 ** 2 * CONTACT_HALF ** 4)))
    k, c = np.diag([ky, kp]), np.zeros((2, 2))
    add_creep(c, k, 0, 1, lam, f11, f22)
    inv = 1.0 / np.array([m, i])[:, None]
    a0, a1 = np.zeros((4, 4)), np.zeros((4, 4))
    a0[:2, 2:], a0[2:, :2], a1[2:, 2:] = np.eye(2), -inv * k, -inv * c
    found = brentq(lambda v: growth(a0, a1, v)[0], 0.5 * exact, 1.5 * exact)
    assert abs(found / exact - 1.0) < 1e-6, (found, exact)
    first = f"one wheelset on springs: model {found:.3f} m/s, exact formula {exact:.3f} m/s"
    # 2. a very stiff bogie, slowly: it must weave at the kinematic wavelength
    wave = 2.0 * math.pi * math.sqrt(R0 * CONTACT_HALF / lam) * math.sqrt(1.0 + f22 / f11 * (AXLE_HALF_GAP / CONTACT_HALF) ** 2)
    stiff = Bogie(kpx=1e10, kpy=1e10, ksy=0.0, csy=0.0, kturn=0.0, cyaw=0.0)
    a0, a1 = system(lam, stiff, with_body=False, positions=(0.0,))
    v = 3.0
    roots = np.linalg.eigvals(a0 + a1 / v)
    slow = roots[(roots.imag > 0.2) & (roots.imag < 50.0)]
    found = 2.0 * math.pi * v / slow[np.argmax(slow.real)].imag
    assert abs(found / wave - 1.0) < 0.01, (found, wave)
    return [first, f"rigid bogie, conicity {lam}: model wavelength {found:.2f} m, kinematic formula {wave:.2f} m"]


SOFT = Bogie()                                       # the example set: soft axle springs, with yaw dampers
STIFF = replace(SOFT, kpx=15e6, kpy=8e6)             # the same with stiff axle springs
EXAMPLES = (("Soft axle springs, yaw dampers", SOFT), ("Stiff axle springs, yaw dampers", STIFF),
            ("Stiff axle springs, no yaw dampers", replace(STIFF, cyaw=0.0)))
# What the example set is tried against, one change at a time
CHANGES = (
    ("as set, on dry rail", {}, 1.0),
    ("rail grip halved (damp or dirty rail)", {}, 0.5),
    ("wheelsets a quarter heavier", dict(m_axle=SOFT.m_axle * 1.25, i_axle=SOFT.i_axle * 1.25), 1.0),
    ("bogie frame a quarter heavier", dict(m_frame=SOFT.m_frame * 1.25, i_frame=SOFT.i_frame * 1.25), 1.0),
    ("yaw damper mountings half as stiff", dict(kyaw=SOFT.kyaw / 2), 1.0),
    ("one yaw damper failed on each bogie", dict(cyaw=SOFT.cyaw / 2, kyaw=SOFT.kyaw / 2), 1.0),
)
# ASSUMED ranges that springs and dampers are picked from at random (evenly on a ratio scale)
PICK = dict(kpx=(2e6, 60e6), kpy=(1e6, 30e6), csy=(8e3, 200e3), ksy=(0.08e6, 1.2e6), kturn=(0.03e6, KTURN_MAX),
            cyaw=(20e3, 900e3), kyaw=(1e6, 30e6))
VARIED = tuple(PICK) + ("m_axle", "i_axle", "m_frame", "i_frame")


def clears(bogie, conicities=DRY_RANGE, creep_factor=1.0):
    """True if nothing grows at any speed up to the wanted one, for every conicity given."""
    for conicity in conicities:
        a0, a1 = system(conicity, bogie, creep_factor)
        if growth(a0, a1, PASS_SPEEDS).max() > 1e-6:
            return False
    return True


def wrong_by_a_quarter(trials=200, seed=170):
    """Share of trials, every value of the example set wrong by up to 25 % at once, that still clear the wanted speed."""
    rng = np.random.default_rng(seed)
    good = 0
    for _ in range(trials):
        factors = rng.uniform(0.75, 1.25, len(VARIED))
        good += clears(replace(SOFT, **{k: getattr(SOFT, k) * f for k, f in zip(VARIED, factors)}))
    return good / trials


def picked_at_random(yaw_dampers, sets=2000, seed=1938):
    """How many sets of springs and dampers picked at random clear the wanted speed on dry rail."""
    rng = np.random.default_rng(seed + yaw_dampers)
    good = 0
    for _ in range(sets):
        values = {k: float(math.exp(rng.uniform(math.log(low), math.log(high)))) for k, (low, high) in PICK.items()}
        if not yaw_dampers:
            values["cyaw"] = 0.0
        good += clears(Bogie(**values))
    return good


def mph(value):
    return f">{SEARCH_TOP_MPH:.0f}" if math.isinf(value) else f"{value / S.MPH:.0f}"


def report():
    print("CHECKS AGAINST TEXTBOOK RESULTS")
    for line in self_test():
        print("  " + line)
    a, b = contact(C.OPERATING_MASS * GRAVITY / 8.0)
    f11, f22 = creep()
    m_body, i_body, h_body = body()
    print("\nWHAT GOES IN")
    print(f"  contact patch {2e3 * a:.1f} x {2e3 * b:.1f} mm; creep coefficients {f11 / 1e6:.1f} and {f22 / 1e6:.1f} MN per wheel")
    print(f"  each wheelset {SOFT.m_axle:.0f} kg, each bogie frame {SOFT.m_frame:.0f} kg, the body {m_body:,.0f} kg "
          f"({h_body:.2f} m above its springs)")
    print(f"  turning resistance limit for curves: {KTURN_MAX / 1e6:.2f} MN m/rad")
    head = "  " + "conicity".ljust(38) + "".join(f"{c:>7.2f}" for c in CONICITIES)
    print(f"\nSPEED AT WHICH WEAVING STARTS, MPH (top speed {TOP_MPH:.0f}; wanted from this estimate: {WANTED_MPH:.0f} or more)")
    print(head)
    for name, bogie in EXAMPLES:
        print("  " + name.ljust(38) + "".join(f"{mph(onset(c, bogie)):>7}" for c in CONICITIES))
    print("\nTHE FIRST SET WHEN THINGS ARE DIFFERENT, MPH")
    print(head)
    for name, change, grip in CHANGES:
        bogie = replace(SOFT, **change)
        print("  " + name.ljust(38) + "".join(f"{mph(onset(c, bogie, creep_factor=grip)):>7}" for c in CONICITIES))
    share = wrong_by_a_quarter()
    print(f"\n  every spring, damper and bogie weight wrong by up to a quarter at once, 200 trials: {100 * share:.0f} % still "
          f"clear {WANTED_MPH:.0f} mph (dry rail, conicity {DRY_RANGE[0]} to {DRY_RANGE[-1]})")
    print("\nHOW EASY IS IT TO GET RIGHT: springs and dampers picked at random, 2,000 sets each (dry rail, conicity "
          f"{DRY_RANGE[0]} to {DRY_RANGE[-1]})")
    for yaw in (True, False):
        good = picked_at_random(yaw)
        print(f"  {'with' if yaw else 'without'} yaw dampers: {good} of 2000 clear {WANTED_MPH:.0f} mph ({good / 20.0:.1f} %)")


def picture(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#666666", "ytick.color": "#666666"})
    xs = np.arange(0.05, 0.4001, 0.0125)
    fig, ax = plt.subplots(figsize=(10.0, 5.0), dpi=150)
    ax.set_xlim(0.05, 0.40)
    ax.set_ylim(0, 385)
    ax.grid(axis="y", color="#e7e7e7", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#c2c2c2")
    ax.axhspan(0, TOP_MPH, color="#f4f4f4", zorder=0)
    ax.axhline(TOP_MPH, color="#8a8a8a", linewidth=0.9, linestyle=(0, (4, 3)), zorder=1)
    ax.text(0.399, TOP_MPH + 6, f"top speed, {TOP_MPH:.0f} mph", ha="right", va="bottom", fontsize=9, color="#666666")
    ax.text(0.399, 62, "grey: weaving would start inside the vehicle's own speed range", ha="right", va="center",
            fontsize=9, color="#666666")
    ax.axhline(SEARCH_TOP_MPH, color="#c2c2c2", linewidth=0.8, linestyle=(0, (1, 2)), zorder=1)
    ax.text(0.399, SEARCH_TOP_MPH + 6, f"none found up to {SEARCH_TOP_MPH:.0f} mph", ha="right", va="bottom", fontsize=9,
            color="#666666")
    colours = ("#257de0", "#f47230", "#00b894")
    lines = []
    for (name, bogie), colour, order in zip(EXAMPLES, colours, (5, 4, 3)):
        ys = [min(onset(float(x), bogie) / S.MPH, SEARCH_TOP_MPH) for x in xs]
        lines.append(ax.plot(xs, ys, color=colour, linewidth=2.2, label=name, zorder=order)[0])
    places = ((0.30, 0.30, -10, "right", "top"), (0.335, 0.398, 8, "right", "bottom"), (0.25, 0.25, -10, "center", "top"))
    for (name, bogie), (beside, x, dy, ha, va) in zip(EXAMPLES, places):  # a name beside each line as well as the key
        ax.text(x, onset(beside, bogie) / S.MPH + dy, name, ha=ha, va=va, fontsize=10, color="#191919", zorder=6)
    ax.legend(handles=lines, loc="lower left", frameon=False, fontsize=9)
    ax.set_title("In the model, soft axle springs with yaw dampers keep the weaving above the top speed",
                 loc="left", fontsize=12, pad=10)
    ax.set_xlabel("Wheel conicity: 0.05 is a new, nearly flat tread; 0.40 is badly worn")
    ax.set_ylabel("Speed at which weaving starts (mph)")
    fig.text(0.99, 0.012, "A simple linear model with assumed springs and dampers, dry rail. A real bogie can start "
             "weaving lower. Nothing here is measured.", ha="right", fontsize=8.5, color="#666666")
    fig.subplots_adjust(left=0.065, right=0.985, top=0.91, bottom=0.14)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="A first estimate of bogie hunting")
    ap.add_argument("--picture", metavar="PNG")
    a = ap.parse_args(argv)
    report()
    if a.picture:
        picture(a.picture)
        print(f"picture written to {a.picture}")


if __name__ == "__main__":
    main()
