"""
casing_geometry.py  --  Steam 170-PWR (Power-to-Weight Ratio): streamlined casing study

Preliminary open-source concept study.  NOT a certified design.  No affiliation with,
or endorsement by, any railway operator, manufacturer or heritage body.

Defines the body of the vehicle and builds its outer shapes on top of steam170_cad.py:

    current           the earlier wedge-nose shell with its short skirts (for comparison)
    casing            a streamlined casing at the same 10.70 m length, buffers standing out of its ends
    casing_covered    the design: removable end caps over the buffers and draw hooks (steam170_cad.BODY_VARIANT)

All three keep the UK oval buffers and draw hooks that the specification calls for, where the main
CAD has them.  casing is notched behind each buffer head so the buffer can push in.  In
casing_covered everything beyond each headstock comes off for coupling or rescue.

steam170_cad.py uses this module in two ways: body_checks() runs with its placement checks (plain Python, no
CadQuery needed), and body_model() swaps the casing in for the earlier shell when it builds the assembly.

Run as a script, for each shape it writes simplified closed STL surfaces (metres, one file per group of parts)
for the airflow runs in casing_cfd.py, and a summary with fit checks, frontal area and a weight estimate.  For the
casing it also writes a GLB for pictures and a STEP of the skin.
The checks are geometric only: the casing is not designed, strength-checked or gauge-checked.

    python casing_geometry.py --out OUTPUT_FOLDER

With --full the airflow surfaces cover both sides of the vehicle, for the crosswind runs.  The summary of each
shape also says where its openings are (vents, flues, exhaust, air intakes) and what passes through them.
"""
from __future__ import annotations

import argparse
import json
import math
import os

try:                                     # the tables, fit checks and skin weights are plain Python; the shapes,
    import cadquery as cq                # the airflow surfaces and the pictures also need these two
    import numpy as np
except ImportError:
    cq = np = None

import steam170_cad as cad

MM = 1000.0


def linspace(a, b, n):
    """n evenly spaced values from a to b (numpy's linspace without numpy)."""
    return [a + (b - a) * i / (n - 1) for i in range(n)]

# --------------------------------------------------------------------------- casing definitions (m)
# Body stations from tail to nose: x, half width, top, bottom, radius of the top corners.
STATIONS = {
    # The tail stays 1.10 m or more in half width until the rear bogie has ended, then closes at 15 degrees or less.
    "casing": [
        (-5.35, 0.86, 1.43, 0.45, 0.18), (-5.00, 0.95, 1.50, 0.35, 0.18), (-4.75, 1.02, 1.54, 0.28, 0.17),
        (-4.45, 1.10, 1.60, 0.20, 0.15), (-3.60, 1.14, 1.76, 0.20, 0.13), (-3.00, 1.14, 1.88, 0.20, 0.12),
        (3.00, 1.14, 1.88, 0.20, 0.12), (3.60, 1.14, 1.682, 0.20, 0.12), (4.15, 1.13, 1.50, 0.20, 0.14),
        (4.45, 1.11, 1.40, 0.20, 0.14), (4.75, 1.06, 1.33, 0.20, 0.12), (5.00, 0.97, 1.22, 0.22, 0.18),
        (5.20, 0.82, 1.15, 0.27, 0.22), (5.30, 0.68, 1.05, 0.33, 0.22), (5.35, 0.50, 0.90, 0.42, 0.18),
    ],
}
# Teardrop canopy: x, half width, top, base (inside the body), top corner radius.
CANOPY = [
    (0.70, 0.20, 1.885, 1.80, 0.02), (1.35, 0.55, 1.965, 1.80, 0.08), (1.75, 0.70, 2.035, 1.80, 0.12),
    (2.35, 0.80, 2.10, 1.80, 0.12), (3.30, 0.80, 2.10, 1.80, 0.12), (3.70, 0.74, 1.794, 1.30, 0.08),
    (4.15, 0.66, 1.45, 1.30, 0.08),
]
SKIRT_END = 4.45          # skirts run between these; beyond them the nose and tail are closed underneath
SKIRT_T = 0.035           # skirt panel as designed
CFD_SKIRT_T = 0.06        # thickened inward for the airflow model, so the mesh cannot leak through it
SPLIT_Z = 0.975           # body above this height, skirts and closed ends below it
# Belly pan under the equipment well, between the bogies: name, x0, x1, z0, z1
PANS = {"casing": [("well", -1.26, 1.26, 0.18, 0.20)]}
PAN_HW = 1.09

BUFFER_STROKE = cad.BUF_RAM_L   # how far each buffer can push in: the length of plunger showing
POCKET_CLEAR = 0.025            # air left around a buffer head in its notch

# "casing_covered" is the record-run set-up: everything beyond each headstock is a removable end cap that goes
# over the buffers and draw hook.  With a cap off, that end is an ordinary buffer beam again.  The caps have to
# stay at full width until they are past the buffer heads, so they need length beyond that to close gently:
# 1.0 m past the buffer faces in front and 1.2 m behind.  Caps that stopped 0.4 m past were blunt and gave
# no less drag than leaving the buffers showing.
CAP_X = cad.HALF_L              # joint between the fixed casing and a cap, m
STATIONS["casing_covered"] = (
    [(-6.55, 0.52, 1.05, 0.60, 0.12), (-6.30, 0.71, 1.13, 0.53, 0.20), (-6.00, 0.89, 1.23, 0.46, 0.28),
     (-5.70, 1.02, 1.32, 0.40, 0.26), (-5.36, 1.09, 1.41, 0.34, 0.18), (-5.00, 1.10, 1.50, 0.30, 0.17)]
    + [s for s in STATIONS["casing"] if abs(s[0]) <= CAP_X + 1e-9]
    + [(5.00, 1.11, 1.29, 0.21, 0.16), (5.36, 1.09, 1.23, 0.23, 0.20), (5.65, 1.01, 1.15, 0.26, 0.28),
       (5.90, 0.87, 1.05, 0.30, 0.30), (6.10, 0.68, 0.94, 0.36, 0.24), (6.25, 0.46, 0.83, 0.43, 0.16),
       (6.35, 0.20, 0.72, 0.52, 0.08)])
PANS["casing_covered"] = PANS["casing"]
COVERED = ("casing_covered",)

MIN_RADIUS = 80.0         # m, tightest curve the skirts must allow (assumption: depot curves)
SIDE_PLAY = 0.04          # m, bogie sideways movement under the body (assumption)
SKIN_KG_M2 = (8.0, 20.0)  # weight of added panel, low and high (judgement; the current shell works out near 20)
SKIN_KG_M2_CARRIED = 14.0  # carried in the mass budget: the middle of that range
SHELL_KG_BEFORE = 900.0    # the earlier shell's mass in the budget, over skin_area("current")

AXLES = (("F", "in"), ("F", "out"), ("R", "in"), ("R", "out"))


# --------------------------------------------------------------------------- section helpers
def at(table, x):
    """Linear interpolation in a station table; None outside it."""
    if x < table[0][0] - 1e-9 or x > table[-1][0] + 1e-9:
        return None
    for a, b in zip(table, table[1:]):
        if x <= b[0] + 1e-12:
            f = 0.0 if b[0] == a[0] else (x - a[0]) / (b[0] - a[0])
            return tuple(a[i] + f * (b[i] - a[i]) for i in range(len(a)))
    return table[-1]


def section_points(w, t, b, rt, rb, n=6):
    """Rounded rectangle in (y, z), anticlockwise, always the same number of points."""
    lim = min(0.9 * w, 0.45 * (t - b))
    rt, rb = max(0.005, min(rt, lim)), max(0.005, min(rb, lim))
    pts = []
    for cy, cz, r, a0 in ((w - rb, b + rb, rb, -90), (w - rt, t - rt, rt, 0),
                          (-(w - rt), t - rt, rt, 90), (-(w - rb), b + rb, rb, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def loft(sections):
    """Ruled loft through [(x, [(y, z), ...]), ...]."""
    wires = [cq.Wire.makePolygon([cq.Vector(MM * x, MM * y, MM * z) for y, z in pts], close=True)
             for x, pts in sections]
    return cq.Solid.makeLoft(wires, True)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(MM * (x1 - x0), MM * (y1 - y0), MM * (z1 - z0), cq.Vector(MM * x0, MM * y0, MM * z0))


def prism_xy(points, z0, z1):
    return (cq.Workplane("XY", origin=(0, 0, MM * z0)).polyline([(MM * x, MM * y) for x, y in points]).close()
            .extrude(MM * (z1 - z0))).val()


def prism_xz(points, half):
    return (cq.Workplane("XZ").polyline([(MM * x, MM * z) for x, z in points]).close()
            .extrude(MM * half, both=True)).val()


# --------------------------------------------------------------------------- shapes
def casing_parts(variant, skirt_t=SKIRT_T, pan_t=0.0):
    """{name: shape} for the skin of a casing variant.  pan_t: least pan thickness (for the airflow model)."""
    st = STATIONS[variant]
    full = loft([(x, section_points(w, t, b, rt, 0.8 * rt)) for x, w, t, b, rt in st])
    x_tail, x_nose = st[0][0], st[-1][0]
    skirt_bottom = at(st, 0.0)[3]
    parts = {
        "upper": full.intersect(box(x_tail - 0.1, x_nose + 0.1, -1.5, 1.5, SPLIT_Z, 2.5)),
        "nose": full.intersect(box(SKIRT_END, x_nose + 0.1, -1.5, 1.5, 0.0, 1.0)),
        "tail": full.intersect(box(x_tail - 0.1, -SKIRT_END, -1.5, 1.5, 0.0, 1.0)),
        "canopy": loft([(x, section_points(w, t, base, r, 0.005)) for x, w, t, base, r in CANOPY]),
    }
    xs = sorted({-SKIRT_END, SKIRT_END, *[s[0] for s in st if -SKIRT_END < s[0] < SKIRT_END]})
    for side, sign in (("P", 1.0), ("N", -1.0)):
        plan = ([(x, sign * at(st, x)[1]) for x in xs]
                + [(x, sign * (at(st, x)[1] - skirt_t)) for x in reversed(xs)])
        parts[f"skirt_{side}"] = prism_xy(plan, skirt_bottom, 1.0)
    for name, x0, x1, z0, z1 in PANS[variant]:
        parts[f"pan_{name}"] = box(x0, x1, -PAN_HW, PAN_HW, z0, max(z1, z0 + pan_t))
    for pocket in (() if variant in COVERED else buffer_pockets()):
        for key in ("upper", "nose", "tail"):
            parts[key] = parts[key].cut(pocket)
    return parts


def buffer_pockets():
    """The notch each buffer head needs behind it, so that it can push in without hitting the casing."""
    face = cad.LOA / 2
    inner = face - cad.BUF_HEAD_L - BUFFER_STROKE - POCKET_CLEAR
    half_y, half_z = cad.BUF_HEAD_HW + POCKET_CLEAR, cad.BUF_HEAD_HZ + POCKET_CLEAR
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            xa, xb = sorted((sx * inner, sx * (face + 0.1)))
            ya, yb = sorted((sy * (cad.BUF_Y - half_y), sy * (cad.BUF_Y + half_y)))
            yield box(xa, xb, ya, yb, cad.BUF_Z - half_z, cad.BUF_Z + half_z)


def current_hull():
    """Outer surface of the body as drawn (steam170_cad.build_geometry), as closed solids."""
    side = [(-cad.HALF_L, cad.KEEP_Z), (cad.HALF_L, cad.KEEP_Z), (cad.HALF_L, cad.ROOF_NOSE_Z),
            (cad.X_NOSE_TAPER, cad.ROOF_FULL_Z), (cad.X_TAIL_TAPER, cad.ROOF_FULL_Z), (-cad.HALF_L, cad.ROOF_TAIL_Z)]
    hull = prism_xz(side, cad.HW_FULL + 0.2).intersect(prism_xy(cad.plan_pts(0.0), 0.0, cad.ROOF_FULL_Z + 0.5))
    can = [(cad.CAN_X0, cad.KEEP_Z), (cad.CAN_X0, cad.ROOF_FULL_Z), (cad.CAN_X1, cad.CAN_Z), (cad.CAN_X2, cad.CAN_Z),
           (cad.CAN_X3, cad.CAN_Z3), (cad.CAN_X3, cad.KEEP_Z)]
    return [hull, prism_xz(can, cad.CAN_HW)]


def envelope(name):
    s = cad.BY_NAME[name]
    if s.kind == "box":
        return box(*s.aabb)
    xc, zc, r, y0, y1, _ = s.v
    return cq.Solid.makeCylinder(MM * r, MM * (y1 - y0), cq.Vector(MM * xc, MM * y0, MM * zc), cq.Vector(0, 1, 0))


def wheel_x(t, k):
    x = cad.AXLE_IN if k == "in" else cad.AXLE_OUT
    return x if t == "F" else -x


def running_gear(part, full=False):
    """{group: [shapes]} for everything below the body, common to the three shapes.  `part(name)` returns a
    detail shape from the main CAD assembly.  Coil springs and callipers are replaced by their envelopes.
    The half model needs the wheel and disc on one side only; full=True adds the other side's."""
    groups = {}
    for t, k in AXLES:
        n = f"{t}_{k}"
        groups[f"wheelset_{n}"] = [part(f"wheel_{n}_P"), part(f"axle_{n}"), part(f"disc_{n}_P")]
        if full:
            groups[f"wheelset_{n}"] += [part(f"wheel_{n}_N"), part(f"disc_{n}_N")]
    frames = []
    for t in ("F", "R"):
        frames += [part(f"bolster_{t}")]
        for sy in ("P", "N"):
            frames += [part(f"sframe_{t}_{sy}"), envelope(f"sec_{t}_1_{sy}"), envelope(f"sec_{t}_2_{sy}")]
    for t, k in AXLES:
        n = f"{t}_{k}"
        frames.append(envelope(f"fd_{n}"))
        for sy in ("P", "N"):
            frames += [envelope(f"axlebox_{n}_{sy}"), envelope(f"pspring_{n}_{sy}"), envelope(f"calliper_{n}_{sy}")]
    groups["bogie_frames"] = frames
    under = [envelope(n) for n in ("girder_P", "girder_N", "rung_1", "rung_2", "tank_P", "tank_N", "gearbox",
                                   "clutch", "ballast")]
    under += [envelope(s.name) for s in cad.SOLIDS if s.tag == "step"]
    under += [part(n) for n in ("shaft_F1", "shaft_R1", "shaft_F2", "shaft_R2")]
    groups["underframe"] = under
    return groups


def buffer_shapes(part):
    out = []
    for sx in ("F", "R"):
        for sy in ("P", "N"):
            out += [part(f"buf_{sx}_{sy}_{p}") for p in ("casing", "ram", "head", "face")]
        out.append(part(f"coupler_{sx}"))
    return out


def rail_shapes(x0, x1, full=False):
    rails = [box(x0, x1, cad.GAUGE / 2, cad.GAUGE / 2 + cad.RAIL_HEAD_W, -0.18, 0.005)]
    if full:
        rails.append(box(x0, x1, -cad.GAUGE / 2 - cad.RAIL_HEAD_W, -cad.GAUGE / 2, -0.18, 0.005))
    return rails


def opening_boxes():
    """Where the casing is open, as boxes (x0, y0, z0, x1, y1, z1) in m that pick out faces of the airflow model's
    skin: the two flue slots of each boiler casing, the turbine exhaust and the two combustion air grilles."""
    y_in = cad.CLR / 2 + (cad.BOIL_W / 2 - cad.CLR / 2 - cad.FACE_W) / 2
    y_out = y_in + cad.FACE_W
    slots = ((cad.BOIL_CX - cad.OUTLET_L / 2, cad.BOIL_CX - cad.DIV_T / 2),
             (cad.BOIL_CX + cad.DIV_T / 2, cad.BOIL_CX + cad.OUTLET_L / 2))
    roof = (cad.ROOF_FULL_Z - 0.05, cad.ROOF_FULL_Z + 0.05)
    flue = [(x0, ya, roof[0], x1, yb, roof[1]) for ya, yb in ((y_in, y_out), (-y_out, -y_in)) for x0, x1 in slots]
    grille = {name: (cad.GRILLE_X0, ya, cad.GRILLE_Z0, cad.GRILLE_X1, yb, cad.GRILLE_Z1)
              for name, ya, yb in (("intakeP", cad.HW_FULL - 0.06, cad.HW_FULL + 0.06),
                                   ("intakeN", -cad.HW_FULL - 0.06, -cad.HW_FULL + 0.06))}
    return dict(flue=flue, exhaust=[(cad.DUCT_X0, -cad.DUCT_HW, 1.90, cad.DUCT_X1, cad.DUCT_HW, 2.10)],
                intakeP=[grille["intakeP"]], intakeN=[grille["intakeN"]])


def opening_flows():
    """What passes through them at full power, from cooling_study.py (needs numpy and scipy)."""
    import cooling_study as cooling
    import stoke_bank_sim as sim
    p = sim.finalise(sim.Params(grade=0.0))
    o = cooling.openings(p)
    flue, steam = o["f"], o["ex"]
    return dict(flue_kg_s=flue["gas"], flue_m3_s=flue["flue_m3"], flue_m2=flue["slot_m2"], flue_c=o["t_stack"],
                exhaust_kg_s=p.cycle.mdot_full, exhaust_m3_s=steam["m3_s"], exhaust_m2=o["drawn_m2"],
                exhaust_c=steam["t_c"], intake_m3_s=flue["air_m3"])


def cfd_groups(variant, part, full=False):
    groups = running_gear(part, full)
    if variant not in COVERED:
        groups["buffers"] = buffer_shapes(part)          # buffers and draw hooks (hidden inside the end caps)
    if variant == "current":
        groups["body"] = current_hull()
        groups["skirts"] = [envelope("skirt_P"), envelope("skirt_N")]
        x0, x1 = -cad.LOA / 2, cad.LOA / 2
    else:
        p = casing_parts(variant, CFD_SKIRT_T, 0.04)
        groups["body"] = [p["upper"], p["nose"], p["tail"], p["canopy"]]
        groups["skirts"] = [p["skirt_P"], p["skirt_N"]]
        groups["pans"] = [v for k, v in p.items() if k.startswith("pan_")]
        x0, x1 = STATIONS[variant][0][0], STATIONS[variant][-1][0]
    groups["rails"] = rail_shapes(x0 - 3.0, x1 + 3.0, full)
    return groups, (x0, x1)


# --------------------------------------------------------------------------- STL and frontal area
def triangles(shapes, tol_mm=1.0, ang=0.25):
    out = []
    for sh in shapes:
        verts, tris = sh.tessellate(tol_mm, ang)
        v = np.array([[p.x, p.y, p.z] for p in verts]) / MM
        out.extend(v[list(t)] for t in tris)
    return out


def write_stl(path, name, tris):
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(f"solid {name}\n")
        for a, b, c in tris:
            n = np.cross(b - a, c - a)
            ln = float(np.linalg.norm(n))
            if ln < 1e-12:
                continue
            n = n / ln
            f.write(f"facet normal {n[0]:.6e} {n[1]:.6e} {n[2]:.6e}\nouter loop\n")
            for p in (a, b, c):
                f.write(f"vertex {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
            f.write("endloop\nendfacet\n")
        f.write(f"endsolid {name}\n")


def frontal_area(tris, res=0.004):
    """Area of the silhouette seen from the front: the y >= 0 half rastered on a grid and doubled."""
    z0 = -0.20
    ny, nz = int(1.40 / res), int((2.40 - z0) / res)
    grid = np.zeros((nz, ny), dtype=bool)
    for t in tris:
        y, z = t[:, 1], t[:, 2]
        if y.max() <= 0:
            continue
        d = (y[1] - y[0]) * (z[2] - z[0]) - (y[2] - y[0]) * (z[1] - z[0])
        if abs(d) < 1e-12:
            continue
        i0, i1 = max(0, int(y.min() / res)), min(ny - 1, int(y.max() / res))
        j0, j1 = max(0, int((z.min() - z0) / res)), min(nz - 1, int((z.max() - z0) / res))
        if i1 < i0 or j1 < j0:
            continue
        yy, zz = np.meshgrid((np.arange(i0, i1 + 1) + 0.5) * res, z0 + (np.arange(j0, j1 + 1) + 0.5) * res)
        l1 = ((yy - y[0]) * (z[2] - z[0]) - (y[2] - y[0]) * (zz - z[0])) / d
        l2 = ((y[1] - y[0]) * (zz - z[0]) - (yy - y[0]) * (z[1] - z[0])) / d
        grid[j0:j1 + 1, i0:i1 + 1] |= (l1 >= -1e-9) & (l2 >= -1e-9) & (l1 + l2 <= 1 + 1e-9)
    return float(grid.sum()) * res * res * 2.0


# --------------------------------------------------------------------------- fit checks
def _under_roof(y, z, w, t, r):
    if y > w + 1e-9 or z > t + 1e-9:
        return False
    r = max(r, 0.0)
    dy, dz = y - (w - r), z - (t - r)
    return not (dy > 0 and dz > 0 and dy * dy + dz * dz > r * r + 1e-12)


def check_equipment(variant):
    """Every part that the main CAD keeps inside the body must also be inside the casing."""
    st = STATIONS[variant]
    fails, tight = [], 1e9
    for s in cad.SOLIDS:
        if not s.inside:
            continue
        x0, x1, y0, y1, z0, z1 = s.aabb
        ym = max(abs(y0), abs(y1))
        margin = cad.SHELL_T + (cad.CLR if s.tag == "crew" else 0.0)
        bad = []
        for x in linspace(x0, x1, 25):
            b = at(st, x)
            c = at(CANOPY, x)
            if b is None:
                bad.append(f"beyond the casing at x={x:.2f}")
                continue
            _, w, t, bottom, rt = b
            ok = _under_roof(ym, z1, w - margin, t - margin, rt - margin)
            if not ok and c is not None:
                ok = _under_roof(ym, z1, c[1] - margin, c[2] - margin, c[4] - margin)
            if not ok:
                bad.append(f"through the roof or side at x={x:.2f}")
            if z0 < SPLIT_Z and (ym > w - SKIRT_T + 1e-9 or z0 < bottom - 1e-9):
                bad.append(f"outside the skirt at x={x:.2f}")
            if abs(z1 - min(z1, t)) < 1e-9:
                tight = min(tight, w - margin - ym)
        if bad:
            fails.append(f"{s.name}: {bad[0]}")
    return fails, tight


def chute_position(variant):
    """The parachute canister, as the main CAD places it in the rear end cap: is it inside the tail, with 20 mm to
    spare above and below and clear of the rounded corners?"""
    st = STATIONS[variant]
    x0, x1, _, y1, z0, z1 = cad.BY_NAME["chute"].aabb
    fits = x0 >= st[0][0] - 1e-9
    for x in linspace(x0, x1, 9):
        b = at(st, x)
        if b is None:
            fits = False
            continue
        _, w, t, bottom, rt = b
        fits = fits and y1 <= w - rt and z0 >= bottom + 0.02 and z1 <= t - 0.02
    return dict(fits=bool(fits), centre_x=round((x0 + x1) / 2, 3), centre_z=round((z0 + z1) / 2, 3))


def check_crush_nose(variant):
    """The crush nose, as the main CAD places it ahead of the headstock: is it inside the front end cap, with 20 mm
    to spare above and below and clear of the rounded corners?"""
    st = STATIONS[variant]
    fits = True
    for s in cad.SOLIDS:
        if not s.name.startswith("crush_nose"):
            continue
        x0, x1, y0, y1, z0, z1 = s.aabb
        ym = max(abs(y0), abs(y1))
        for x in linspace(x0, x1, 25):
            b = at(st, x)
            if b is None:
                fits = False
                continue
            _, w, t, bottom, rt = b
            fits = fits and z0 >= bottom + cad.CLR and _under_roof(ym, z1, w - cad.CLR, t - cad.CLR, rt - cad.CLR)
    return bool(fits)


def check_caps(parts, part):
    """Volume of buffer and draw hook left sticking out of the end caps, litres (0 = fully covered)."""
    skin = parts["upper"].fuse(parts["nose"]).fuse(parts["tail"])
    return round(sum(shape.cut(skin).Volume() for shape in buffer_shapes(part)) / 1e6, 3)


def check_bogie_room(variant):
    """Clearance between the swinging bogies and the inside face of the skirts."""
    st = STATIONS[variant]
    theta = math.asin(cad.BOGIE_X / MIN_RADIUS)
    worst = (1e9, "", 1e9)
    for s in cad.SOLIDS:
        if s.grp != "bogie":
            continue
        x0, x1, y0, y1, _, _ = s.aabb
        xb = cad.BOGIE_X if x0 + x1 > 0 else -cad.BOGIE_X
        arm = max(abs(x0 - xb), abs(x1 - xb))
        ym = max(abs(y0), abs(y1))
        reach = ym * math.cos(theta) + arm * math.sin(theta) + SIDE_PLAY
        inner = min(at(st, x)[1] for x in linspace(max(x0, -SKIRT_END), min(x1, SKIRT_END), 9)) - SKIRT_T
        gap = inner - reach
        # tightest curve this part allows with the required 20 mm left over
        spare = inner - cad.CLR - SIDE_PLAY - ym
        radius = cad.BOGIE_X * arm / spare if spare > 0 else float("inf")
        if gap < worst[0]:
            worst = (gap, s.name, radius)
    reach_end = max(s.aabb[1] for s in cad.SOLIDS if s.grp == "bogie")
    return dict(min_gap_mm=round(worst[0] * 1000, 1), part=worst[1], tightest_radius_m=round(worst[2], 0),
                gap_to_closed_end_mm=round((SKIRT_END - reach_end) * 1000, 1))


def _plan_gap(p, q):
    """Distance in plan between two rectangles, each a list of four (x, y) corners in order; 0 if they overlap."""
    def apart(a, b):
        for i in range(4):
            nx, ny = a[i][1] - a[(i + 1) % 4][1], a[(i + 1) % 4][0] - a[i][0]
            on_a, on_b = [nx * x + ny * y for x, y in a], [nx * x + ny * y for x, y in b]
            if min(on_a) > max(on_b) or min(on_b) > max(on_a):
                return True
        return False

    def to_side(point, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy)))
        return math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy)

    if not (apart(p, q) or apart(q, p)):
        return 0.0
    return min(to_side(c, b[i], b[(i + 1) % 4]) for a, b in ((p, q), (q, p)) for c in a for i in range(4))


def check_yaw_dampers(variant="casing_covered"):
    """The yaw dampers and their brackets with each bogie turned for the tightest curve, swayed, and the body raised or
    lowered by as much as the floor can drop before it meets a wheel flange.  The least gaps from a bracket to the bogie,
    from a damper to anything but its own two ends, and from either to the skirts, with the damper's travel.  Boxes stand
    in for the bogie's parts, wheels included, which can only make a gap look smaller."""
    st = STATIONS[variant]
    turn = math.asin(cad.BOGIE_X / MIN_RADIUS)
    travel = cad.KEEP_Z - cad.WHEEL_R - cad.FLANGE_R
    least = dict(bracket=(1e9, ""), damper=(1e9, ""), skirt=(1e9, ""))
    stretch = []

    def keep(what, gap, name):
        if gap < least[what][0]:
            least[what] = (gap, name)

    for end, sign in (("F", 1), ("R", -1)):
        xb = sign * cad.BOGIE_X
        bogie = [s for s in cad.SOLIDS if s.grp == "bogie" and s.tag != "yawdamp" and sign * (s.aabb[0] + s.aabb[1]) > 0]
        for side, ys in (("P", 1), ("N", -1)):
            near = (xb, ys * cad.YDAMP_Y, cad.YDAMP_Z)                             # the eye on the body's bracket
            far = (xb - sign * cad.YDAMP_EYE, ys * cad.YDAMP_Y, cad.YDAMP_Z)       # the eye on the bogie
            leg, foot = (cad.BY_NAME[f"yawbrk_{end}_{part}_{side}"] for part in ("leg", "foot"))
            for part in (leg, foot):
                x0, x1, y0, y1, _, _ = part.aabb
                inner = min(at(st, x)[1] for x in (x0, x1)) - SKIRT_T
                keep("skirt", inner - max(abs(y0), abs(y1)), part.name)
            for angle in (-turn, 0.0, turn):
                c, s_ = math.cos(angle), math.sin(angle)
                for sway in (-SIDE_PLAY, 0.0, SIDE_PLAY):
                    for lift in (-travel, 0.0, travel):             # the bogie's movement, as the body sees it
                        def moved(x, y):
                            return (xb + (x - xb) * c - y * s_, (x - xb) * s_ + y * c + sway)

                        for part in (leg, foot):
                            x0, x1, y0, y1, z0, z1 = part.aabb
                            own = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
                            for other in bogie:
                                a0, a1, b0, b1, h0, h1 = other.aabb
                                plan = _plan_gap(own, [moved(a0, b0), moved(a1, b0), moved(a1, b1), moved(a0, b1)])
                                rise = max(0.0, h0 + lift - z1, z0 - h1 - lift)
                                keep("bracket", math.hypot(plan, rise), f"{part.name} / {other.name}")
                        end_xy = moved(far[0], far[1])
                        tip = (end_xy[0], end_xy[1], far[2] + lift)
                        stretch.append(math.dist(near, tip) - cad.YDAMP_EYE)
                        for i in range(61):                         # points along the damper's axis
                            x, y, z = (near[k] + (tip[k] - near[k]) * i / 60.0 for k in range(3))
                            keep("skirt", at(st, x)[1] - SKIRT_T - abs(y) - cad.YDAMP_R, f"yawdamp_{end}_{side}")
                            xr, yr = x - xb, y - sway                # the same point as the bogie sees it
                            seen = (xb + xr * c + yr * s_, -xr * s_ + yr * c, z - lift)
                            for other in bogie + [leg]:
                                if other.name == f"yawlug_{end}_{side}":
                                    continue
                                a = other.aabb
                                p = (x, y, z) if other is leg else seen
                                gap = math.hypot(*(max(a[2 * k] - p[k], 0.0, p[k] - a[2 * k + 1]) for k in range(3)))
                                keep("damper", gap - cad.YDAMP_R, f"yawdamp_{end}_{side} / {other.name}")
    out = {f"{k}_mm": round(v[0] * 1000, 1) for k, v in least.items()}
    out.update({f"{k}_to": v[1] for k, v in least.items()})
    out.update(travel_mm=round(max(abs(v) for v in stretch) * 1000, 1), body_move_mm=round(travel * 1000, 1))
    return out


def exhaust_mouth_gap():
    """The turbine exhaust leaves through the canopy fairing: how far its mouth is from that skin at worst, m."""
    return max(abs(at(CANOPY, x)[2] - cad.DUCT_Z1) for x in linspace(cad.DUCT_X0, cad.DUCT_X1, 9))


def check_roof_openings(variant):
    """The canopy fairing must not cover relief hatches, flues or the safety vent."""
    openings = [(d.name, d.aabb) for d in cad.DETAILS if d.tag == "relhatch"]
    openings += [(s.name, s.aabb) for s in cad.SOLIDS if s.name.startswith("flue_") or s.name == "vent"]
    covered = []
    for name, (x0, x1, y0, y1, _, _) in openings:
        ymin = 0.0 if y0 < 0 < y1 else min(abs(y0), abs(y1))
        for x in linspace(x0, x1, 9):
            c = at(CANOPY, x)
            if c is not None and c[2] > cad.ROOF_FULL_Z + 1e-3 and ymin < c[1]:
                covered.append(name)
                break
    return covered


def sight_line(variant):
    """How far ahead of the nose the driver first sees rail level, looking straight over the nose."""
    ex, ez = cad.crew_posture()["eye"]
    if variant == "current":
        top, tip = cad.roof_z, cad.HALF_L
    else:
        st = STATIONS[variant]
        top, tip = (lambda x: at(st, x)[2]), st[-1][0]
    angles = [math.atan2(ez - cad.canopy_z(cad.WS_X1), cad.WS_X1 - ex)]
    angles += [math.atan2(ez - top(x), x - ex) for x in linspace(cad.WS_X1, tip, 400)]
    a = min(angles)
    return round(ez / math.tan(a) - (tip - ex), 1)


def skin_panels(variant):
    """The outer panels of a shape as (area m2, x m, z m) pieces, each at its own centre.  Approximate: the curved
    top corners are treated as quarter circles and the open underside of the body is not counted."""
    out = []
    if variant == "current":
        xs = linspace(-cad.HALF_L, cad.HALF_L, 600)
        dx = xs[1] - xs[0]
        for x in xs:
            w, t = cad.half_w(x), cad.roof_z(x)
            out.append((2 * w * dx, x, t))                                        # roof
            out.append((2 * (t - cad.KEEP_Z) * dx, x, (t + cad.KEEP_Z) / 2))      # sides
            hump = max(0.0, cad.canopy_z(x) - t)
            out.append((2 * hump * dx, x, t + hump / 2))                          # canopy sides
        for x in (-cad.HALF_L, cad.HALF_L):                                       # end faces
            t = cad.roof_z(x)
            out.append((2 * cad.half_w(x) * (t - cad.KEEP_Z), x, (t + cad.KEEP_Z) / 2))
        out.append((2 * (cad.KEEP_Z - cad.SKIRT_Z0) * 2 * cad.GIRD_X, 0.0, (cad.KEEP_Z + cad.SKIRT_Z0) / 2))   # skirts
        return out
    st = STATIONS[variant]
    xs = linspace(st[0][0], st[-1][0], 800)
    dx = xs[1] - xs[0]
    for x in xs:
        _, w, t, b, rt = at(st, x)
        side = max(0.0, t - rt - SPLIT_Z)
        out.append((2 * (w - rt) * dx, x, t))                                     # roof
        out.append((math.pi * rt * dx, x, t - rt + 2 * rt / math.pi))              # the two top corners
        out.append((2 * side * dx, x, SPLIT_Z + side / 2))                        # sides above the skirt line
        if abs(x) > SKIRT_END:                                                    # closed nose and tail
            top = min(t, 1.0)
            out.append((2 * w * dx, x, b))                                        # underside
            out.append((2 * max(0.0, top - b) * dx, x, (b + top) / 2))            # sides below the skirt line
        c = at(CANOPY, x)
        if c is not None:
            hump = max(0.0, c[2] - t)
            out.append((2 * hump * dx, x, t + hump / 2))                          # canopy sides
    skirt_bottom = at(st, 0.0)[3]
    out.append((2 * (1.0 - skirt_bottom) * 2 * SKIRT_END, 0.0, (1.0 + skirt_bottom) / 2))   # skirts
    for x in (st[0][0], st[-1][0]):                                               # end faces
        _, w, t, b, _ = at(st, x)
        out.append((2 * w * (t - b), x, (t + b) / 2))
    for _, x0, x1, z0, z1 in PANS[variant]:                                       # belly pan
        out.append(((x1 - x0) * 2 * PAN_HW, (x0 + x1) / 2, (z0 + z1) / 2))
    return out


def skin_area(variant):
    """Approximate outer panel area, m2."""
    return round(sum(a for a, _, _ in skin_panels(variant)), 1)


def skin_centroid(variant):
    """Area-weighted centre (x, z) of the outer panels, m: where a skin of even weight per m2 has its centre of
    gravity."""
    panels = skin_panels(variant)
    total = sum(a for a, _, _ in panels)
    return (sum(a * x for a, x, _ in panels) / total, sum(a * z for a, _, z in panels) / total)


def body_checks(variant="casing_covered"):
    """The casing against the main CAD's placed equipment, as (failures, info).  Plain Python, so steam170_cad.py
    runs it with its other checks (and without CadQuery).  Geometric only: not a strength, gauge or aerodynamic check."""
    fails = []
    outside, tight = check_equipment(variant)
    fails += [f"CASING: {f}" for f in outside]
    chute = chute_position(variant)
    if not chute["fits"]:
        fails.append("CASING: the parachute canister does not fit inside the rear cap")
    if variant in COVERED and not check_crush_nose(variant):
        fails.append("CASING: the crush nose does not fit inside the front cap")
    room = check_bogie_room(variant)
    if room["min_gap_mm"] < cad.CLR * 1000.0:
        fails.append(f"CASING: {room['part']} swings to {room['min_gap_mm']:.1f} mm from the skirts on a "
                     f"{MIN_RADIUS:.0f} m curve (< {cad.CLR * 1000:.0f} mm)")
    yaw = check_yaw_dampers(variant)
    for key, what in (("bracket", "a yaw damper bracket and the moving bogie"), ("damper", "a yaw damper and the parts round it"),
                      ("skirt", "a yaw damper or its bracket and the skirts")):
        if yaw[f"{key}_mm"] < cad.CLR * 1000.0:
            fails.append(f"CASING: only {yaw[f'{key}_mm']:.1f} mm between {what} ({yaw[f'{key}_to']}; "
                         f"< {cad.CLR * 1000:.0f} mm)")
    covered = check_roof_openings(variant)
    if covered:
        fails.append("CASING: the canopy fairing covers " + ", ".join(covered))
    mouth = exhaust_mouth_gap()
    if mouth > 0.04:
        fails.append(f"CASING: the turbine exhaust stops {mouth * 1000:.0f} mm from the canopy skin")
    # the mass budget's casing item must agree with this geometry
    item = next(i for i in cad.ITEMS if i.name.startswith("Streamlined carbon casing"))
    area, area_before = skin_area(variant), skin_area("current")
    kg = round(SHELL_KG_BEFORE + SKIN_KG_M2_CARRIED * (area - area_before))
    cx, cz = skin_centroid(variant)
    if abs(item.kg - kg) > 1.0:
        fails.append(f"CASING: the mass item is {item.kg:,.0f} kg but {SHELL_KG_BEFORE:.0f} kg plus "
                     f"{SKIN_KG_M2_CARRIED:.0f} kg/m2 on the {area - area_before:.1f} m2 added is {kg:,.0f} kg")
    if math.hypot(item.x - cx, item.z - cz) > 0.005:
        fails.append(f"CASING: the mass item's centre of gravity ({item.x:+.3f}, {item.z:.3f}) is not the skin's "
                     f"centroid ({cx:+.3f}, {cz:.3f})")
    info = dict(variant=variant, skin_m2=area, added_m2=round(area - area_before, 1), skin_kg=kg,
                centroid=(round(cx, 3), round(cz, 3)), tightest_inside_mm=round(tight * 1000, 1), parachute=chute,
                bogie_room=room, yaw_dampers=yaw, covered_by_canopy=covered, exhaust_mouth_mm=mouth * 1000.0)
    return fails, info


# --------------------------------------------------------------------------- body model
def body_model(variant, assy_main, parts, lin=None, ang=None):
    """The main assembly with the earlier shell left out and the casing put in, as a CadQuery assembly (mm).
    assy_main comes from steam170_cad.build_geometry(body="none").  lin, ang: mesh tolerances (mm, rad) to attach to
    each new shape so that the GLB and STL exports reuse them."""
    if lin:
        from OCP.BRepMesh import BRepMesh_IncrementalMesh

    drop = ("shell_carbon", "glazing_", "grille_", "hatch_canopy", "skirt_")           # buffers and hooks stay
    assy = cq.Assembly(name=f"Steam170_PWR_{variant}" if variant != "casing_covered" else "Steam170_PWR")
    for name, node in assy_main.objects.items():   # (in casing_covered they sit inside the end caps)
        if node.obj is None or name.startswith(drop) or name == assy_main.name:
            continue
        if name == "chute" and variant not in COVERED:
            continue                                  # the canister lives in the rear end cap, which this shape lacks
        assy.add(node.obj, name=name, color=node.color)

    def put(shape, **kw):
        if lin:
            BRepMesh_IncrementalMesh(shape.wrapped, lin, False, ang, True)
        assy.add(shape, **kw)

    paint, dark = cq.Color(0.85, 0.87, 0.90), cq.Color(0.08, 0.10, 0.16)
    st = STATIONS[variant]
    skin = parts["upper"].fuse(parts["canopy"]).fuse(parts["nose"]).fuse(parts["tail"])
    if variant in COVERED:
        reveal = 0.004                                   # the buffer beam stands 4 mm proud when a cap is off
        for end, x0, x1 in (("F", CAP_X - reveal, 7.0), ("R", -7.0, -CAP_X + reveal)):
            beyond = box(x0, x1, -1.5, 1.5, 0.0, 2.5)
            # named as a skirt so that the pictures show the removable caps in grey
            put(skin.intersect(beyond), name=f"skirt_endcap_{end}", color=cq.Color(0.55, 0.60, 0.65))
            skin = skin.cut(beyond)
    put(skin, name="shell_casing", color=paint)
    for side in ("P", "N"):
        put(parts[f"skirt_{side}"], name=f"skirt_casing_{side}", color=cq.Color(0.55, 0.60, 0.65))
    for key, shape in parts.items():
        if key.startswith("pan_"):
            put(shape, name=f"deck_{key}", color=cq.Color(0.35, 0.35, 0.40))
    e = 0.004
    for side, s in (("P", 1.0), ("N", -1.0)):
        for nm, x0, x1, w, z0, z1 in (("glazing_side", cad.SW_X0, cad.SW_X1, cad.HW_FULL, cad.SW_Z0, cad.SW_Z1),
                                      ("glazing_canopy", cad.CSW_X0, cad.CSW_X1, cad.CAN_HW, cad.CSW_Z0, cad.CSW_Z1),
                                      ("grille", cad.GRILLE_X0, cad.GRILLE_X1, cad.HW_FULL, cad.GRILLE_Z0,
                                       cad.GRILLE_Z1)):
            ya, yb = sorted((s * (w - 0.002), s * (w + e)))
            put(box(x0, x1, ya, yb, z0, z1), name=f"{nm}_{side}",
                color=dark if nm.startswith("glazing") else cq.Color(0.12, 0.12, 0.13))
    front = [(cad.WS_X0, cad.canopy_z(cad.WS_X0) + e), (cad.WS_X1, cad.canopy_z(cad.WS_X1) + e),
             (cad.WS_X1, cad.canopy_z(cad.WS_X1) - 0.004), (cad.WS_X0, cad.canopy_z(cad.WS_X0) - 0.004)]
    put(prism_xz(front, 0.56), name="glazing_windscreen", color=dark)
    put(box(cad.HATCH_X0, cad.HATCH_X1, -0.66, 0.66, cad.CAN_Z - 0.004, cad.CAN_Z + e), name="hatch_canopy",
        color=cq.Color(0.85, 0.20, 0.15))
    for side, s in ("P", 1.0), ("N", -1.0):             # the side exits, drawn as red frames round the side windows
        ya, yb = sorted((s * (cad.HW_FULL - 0.002), s * (cad.HW_FULL + e)))
        t = 0.03
        for edge, x0, x1, z0, z1 in (("top", cad.EXIT_X0, cad.EXIT_X1, cad.EXIT_Z1 - t, cad.EXIT_Z1),
                                     ("sill", cad.EXIT_X0, cad.EXIT_X1, cad.EXIT_Z0, cad.EXIT_Z0 + t),
                                     ("aft", cad.EXIT_X0, cad.EXIT_X0 + t, cad.EXIT_Z0 + t, cad.EXIT_Z1 - t),
                                     ("fore", cad.EXIT_X1 - t, cad.EXIT_X1, cad.EXIT_Z0 + t, cad.EXIT_Z1 - t)):
            put(box(x0, x1, ya, yb, z0, z1), name=f"hatch_side_{edge}_{side}", color=cq.Color(0.85, 0.20, 0.15))
    for d in cad.DETAILS:
        if d.tag == "relhatch":
            x0, x1, y0, y1, _, _ = d.aabb
            put(box(x0, x1, y0, y1, cad.ROOF_FULL_Z - 0.004, cad.ROOF_FULL_Z + e), name=f"relhatch_top_{d.name}",
                color=cq.Color(0.95, 0.50, 0.05))
    for s in cad.SOLIDS:
        if s.name.startswith("flue_") or s.name == "vent":
            x0, x1, y0, y1, _, _ = s.aabb
            put(box(x0, x1, y0, y1, cad.ROOF_FULL_Z - 0.004, cad.ROOF_FULL_Z + e), name=f"vent_top_{s.name}",
                color=cq.Color(0.25, 0.22, 0.22))
    mouth = [(x, at(CANOPY, x)[2]) for x in (cad.DUCT_X0, cad.DUCT_X1)]     # turbine exhaust, in the canopy fairing
    put(prism_xz([(mouth[0][0], mouth[0][1] + e), (mouth[1][0], mouth[1][1] + e),
                  (mouth[1][0], mouth[1][1] - 0.004), (mouth[0][0], mouth[0][1] - 0.004)], cad.DUCT_HW),
        name="vent_top_exhaust", color=cq.Color(0.25, 0.22, 0.22))
    for side, s in (("P", 1.0), ("N", -1.0)):             # cooling and ventilation vents, flush in the sides
        for nm, x0, x1, z0, z1 in (
                ("vent_plant_in", cad.PFAN_X0 + 0.03, cad.PFAN_X1 - 0.03, cad.PFAN_Z0 + 0.06, cad.PFAN_Z1 - 0.04),
                ("vent_plant_out", cad.POUT_X0, cad.POUT_X1, cad.POUT_Z0, cad.POUT_Z1),
                ("vent_cab", cad.CFAN_X0 + 0.03, cad.CFAN_X1 - 0.03, cad.CFAN_Z0 + 0.03, cad.CFAN_Z1 - 0.03),
                ("vent_batt", cad.BFAN_X0, cad.BFAN_X1, cad.BFAN_Z0, cad.BFAN_Z1)):
            w = at(st, (x0 + x1) / 2)[1]
            ya, yb = sorted((s * (w - 0.004), s * (w + e)))
            put(box(x0, x1, ya, yb, z0, z1), name=f"{nm}_{side}", color=cq.Color(0.12, 0.12, 0.13))
    if variant in COVERED:                                # the canister's door, flush in the rear cap's tail face
        put(box(st[0][0] - 0.012, st[0][0] + 0.002, -cad.CHUTE_HW, cad.CHUTE_HW, cad.CHUTE_Z0, cad.CHUTE_Z1),
            name="chute_door", color=cq.Color(0.95, 0.45, 0.05))
    return assy


# --------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", required=True, help="output folder (STL, GLB, STEP, summary)")
    ap.add_argument("--variants", default="current,casing,casing_covered")
    ap.add_argument("--no-pictures", action="store_true", help="skip the GLB and STEP files")
    ap.add_argument("--full", action="store_true", help="airflow surfaces for both sides (crosswind runs)")
    args = ap.parse_args(argv)
    if cq is None or np is None:
        raise SystemExit("casing_geometry.py needs CadQuery and numpy to build shapes")
    assy_main, _, _, problems = cad.build_geometry(body="none")
    if problems:
        raise SystemExit("main CAD reports problems: " + "; ".join(problems))

    def part(name):
        return assy_main.objects[name].obj

    summary = {}
    for variant in args.variants.split(","):
        groups, (x0, x1) = cfd_groups(variant, part, args.full)
        stl_dir = os.path.join(args.out, "stl", variant)
        os.makedirs(stl_dir, exist_ok=True)
        vehicle = []
        counts = {}
        for name, shapes in groups.items():
            tris = triangles(shapes, 2.0 if name == "rails" else 1.0)
            write_stl(os.path.join(stl_dir, f"{name}.stl"), name, tris)
            counts[name] = len(tris)
            if name != "rails":
                vehicle.extend(tris)
        area = frontal_area(vehicle)
        pts = np.concatenate(vehicle)
        info = dict(variant=variant, x_tail=x0, x_nose=x1, length_m=round(x1 - x0, 2),
                    frontal_area_m2=round(area, 3), z_top=round(float(pts[:, 2].max()), 3),
                    wheel_radius=cad.WHEEL_R,
                    wheelsets={f"wheelset_{t}_{k}": [wheel_x(t, k), 0.0, cad.WHEEL_R] for t, k in AXLES},
                    groups=counts, skin_area_m2=skin_area(variant), rail_visible_ahead_m=sight_line(variant))
        if variant in COVERED:
            info.update(full_width=args.full, cap_x=CAP_X, openings=opening_boxes(), flows=opening_flows())
        if variant != "current":
            fails, tight = check_equipment(variant)
            added = info["skin_area_m2"] - skin_area("current")
            info.update(
                equipment_outside=fails, parachute=chute_position(variant), bogie_room=check_bogie_room(variant),
                roof_openings_under_canopy=check_roof_openings(variant), added_skin_m2=round(added, 1),
                exhaust_mouth_mm=round(exhaust_mouth_gap() * 1000.0, 1),
                weight_change_kg=[round(added * SKIN_KG_M2[0]), round(added * SKIN_KG_M2[1])])
            if variant in COVERED:
                info["buffers_outside_caps_litres"] = check_caps(casing_parts(variant), part)
            if not args.no_pictures:
                parts = casing_parts(variant)
                model = body_model(variant, assy_main, parts)
                model.save(os.path.join(args.out, f"Steam170_PWR_{variant}.glb"), exportType="GLTF",
                           tolerance=1.0, angularTolerance=0.3)
                skin = cq.Assembly(name=f"Steam170_PWR_{variant}_skin")
                for k, v in parts.items():
                    skin.add(v, name=k)
                skin.save(os.path.join(args.out, f"Steam170_PWR_{variant}_skin.step"), exportType="STEP")
        elif not args.no_pictures:                      # the earlier shell round the same equipment, for comparison pictures
            cad.build_geometry(body="legacy")[0].save(os.path.join(args.out, "Steam170_PWR_current.glb"),
                                                      exportType="GLTF", tolerance=1.0, angularTolerance=0.3)
        with open(os.path.join(stl_dir, "case_info.json"), "w", encoding="utf-8") as f:
            json.dump(info, f, indent=1)
        summary[variant] = info
        brief = {k: v for k, v in info.items() if k not in ("groups", "wheelsets")}
        print(json.dumps(brief))
    with open(os.path.join(args.out, "geometry_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
