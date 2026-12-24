"""
mini_rail_blender.py  --  Steam 170-PWR (Power-to-Weight Ratio): draws the ride-on scale model and renders it

Preliminary open-source concept study.  NOT a certified design.  The parts are simple solids that show where things
go; none of them is a designed or strength-checked component.

    blender --background --factory-startup --python mini_rail_blender.py -- --out renders/mini_rail

    --views hero,cutaway,hydroplane    which pictures to draw (default: all three)
    --samples N                        Cycles samples per pixel (default 48)
    --scale F                          picture size factor, e.g. 0.4 for a quick check
    --blend FILE                       also save the Blender scene

Sizes for the engine, coil and wheels come from mini_rail_sizing.py.  The first body is the Steam 170-PWR casing
from casing_geometry.py at model scale; the second is a hydroplane-boat shell on the same running gear.
Axes: x forward, y left, z up, metres, z = 0 on the rail head.
"""
import math
import os
import struct
import sys

import bmesh
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import casing_geometry as casing      # noqa: E402  (plain-Python tables; CadQuery is not needed)
import mini_rail_sizing as size       # noqa: E402

K = 1.0 / size.SCALE
WR = size.WHEEL_R
BOGIE = casing.cad.BOGIE_X * K
WB = casing.cad.WB * K
AXLES = [s * BOGIE + e * WB / 2 for s in (-1, 1) for e in (-1, 1)]     # rear outer .. front outer
RESULT = size.sizing()
MATS = {}


# ------------------------------------------------------------------------------------------------ helpers
def lin(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mat(name, rgb, metal=0.0, rough=0.5, glow=0.0):
    if name not in MATS:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*lin(rgb), 1.0)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if glow:
            b.inputs["Emission Color"].default_value = (*lin(rgb), 1.0)
            b.inputs["Emission Strength"].default_value = glow
            b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
        MATS[name] = m
    return MATS[name]


def collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def add(col, name, bm, m, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(35.0))
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def box(col, name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0),
                       (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect="EDGES", profile=0.5)
    return add(col, name, bm, m, smooth=bool(bevel))


def cyl(col, name, p0, p1, r, m, r1=None, seg=32):
    a, b = Vector(p0), Vector(p1)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r1 is None else r1, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (a + b) / 2
    return add(col, name, bm, m, smooth=True)


def ball(col, name, c, r, m, sz=1.0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x, v.co.y, v.co.z * sz)) + Vector(c)
    return add(col, name, bm, m, smooth=True)


def tube(col, name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, 3, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    return ob


def loft(col, name, rings, m):
    """Skin through equal-length rings of (x, y, z) points, ends closed."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    return add(col, name, bm, m, smooth=True)


def text(col, body, x, z, height, m, y=-0.2):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = body, height, "CENTER", "CENTER"
    cu.materials.append(m)
    ob = bpy.data.objects.new(body, cu)
    ob.location, ob.rotation_euler = (x, y, z), (math.radians(90), 0, 0)
    ob.visible_glossy = ob.visible_diffuse = False      # labels must not reflect in the parts behind them
    col.objects.link(ob)
    return ob


# ------------------------------------------------------------------------------------------------ track
def track():
    col = collection("track")
    rail = mat("rail", (0.55, 0.55, 0.57), metal=1.0, rough=0.35)
    g = size.GAUGE_MODEL / 2
    for s in (-1, 1):
        box(col, "rail", -2.6, 1.9, *sorted((s * g, s * (g + 0.0127))), -0.019, 0.0, rail)
    wood = mat("sleeper", (0.33, 0.24, 0.17), rough=0.8)
    x = -2.55
    while x < 1.9:
        box(col, "sleeper", x, x + 0.035, -0.15, 0.15, -0.038, -0.019, wood)
        x += 0.14
    ground = collection("ground")
    box(ground, "ballast", -6, 5, -0.24, 0.24, -0.060, -0.038, mat("ballast", (0.45, 0.43, 0.40), rough=0.95))
    box(ground, "grass", -900, 900, -900, 900, -0.080, -0.055, mat("grass", (0.47, 0.60, 0.32), rough=0.95))


def wheelset(col, x):
    steel = mat("wheel", (0.30, 0.30, 0.32), metal=1.0, rough=0.4)
    inner = 0.1730 / 2                                  # back to back 6 13/16 in
    for s in (-1, 1):
        cyl(col, "flange", (x, s * inner, WR), (x, s * (inner + 0.0036), WR), WR + 0.0048, steel)
        cyl(col, "tyre", (x, s * (inner + 0.0036), WR), (x, s * (inner + 0.0206), WR), WR, steel)
        cyl(col, "hub", (x, s * (inner + 0.0206), WR), (x, s * 0.126, WR), 0.018, steel)
    cyl(col, "axle", (x, -0.14, WR), (x, 0.14, WR), 0.0095, steel)


def sideframe(col, xc, half, s):
    dark = mat("bogie", (0.15, 0.15, 0.17), metal=0.8, rough=0.45)
    box(col, "sideframe", xc - half, xc + half, *sorted((s * 0.126, s * 0.134)), 0.045, 0.085, dark, bevel=0.002)


# ------------------------------------------------------------------------------------------------ locomotive
def locomotive():
    """Running gear and power plant.  The parts on the camera side go in "near_side" so the cutaway can hide them."""
    core = collection("loco")
    near = collection("near_side")                      # hidden in the cutaway
    steel = mat("chassis", (0.42, 0.42, 0.47), metal=0.8, rough=0.45)
    dark = mat("bogie", (0.15, 0.15, 0.17), metal=0.8, rough=0.45)
    brass = mat("brass", (0.80, 0.62, 0.25), metal=1.0, rough=0.35)
    drive = mat("drive", (0.60, 0.45, 0.15), metal=0.8, rough=0.4)
    cold = mat("water", (0.15, 0.42, 0.90), rough=0.35)
    hot = mat("steam", (0.85, 0.12, 0.08), rough=0.35)
    spent = mat("exhaust", (0.55, 0.55, 0.60), metal=0.6, rough=0.4)
    gas = mat("gas", (0.95, 0.80, 0.10), rough=0.35)

    for x in AXLES:
        wheelset(core, x)
    for xc in (-BOGIE, BOGIE):
        for s, col in ((1, core), (-1, near)):
            sideframe(col, xc, 0.19, s)
            for e in (-1, 1):
                cyl(col, "axlebox", (xc + e * WB / 2, s * 0.126, WR), (xc + e * WB / 2, s * 0.142, WR), 0.016, dark)
        box(core, "bolster", xc - 0.025, xc + 0.025, -0.130, 0.130, 0.080, 0.104, dark)
        cyl(core, "pivot", (xc, 0, 0.104), (xc, 0, 0.137), 0.022, dark)
    for s, col in ((1, core), (-1, near)):
        box(col, "frame", -0.66, 0.62, *sorted((s * 0.100, s * 0.112)), 0.135, 0.155, steel)
    for x in (-0.665, -BOGIE, -0.15, 0.15, BOGIE, 0.605):
        box(core, "cross", x, x + 0.015, -0.112, 0.112, 0.135, 0.150, steel)

    # --- drive: gearbox to the front inner axle, chains along each bogie, a shaft to the rear bogie
    front_in, rear_in = BOGIE - WB / 2, -BOGIE + WB / 2
    for xa, xb in ((front_in, front_in + WB), (rear_in - WB, rear_in)):
        for dz in (0.024, -0.024):
            tube(core, "chain", [(xa, -0.045, WR + dz), (xb, -0.045, WR + dz)], 0.0035, drive)
        for x in (xa, xb):
            cyl(core, "sprocket", (x, -0.05, WR), (x, -0.04, WR), 0.026, drive)
    for x in (front_in, rear_in):                       # the shaft passes under the boiler, beside the centre line
        box(core, "bevelbox", x - 0.022, x + 0.022, -0.082, -0.052, WR - 0.022, WR + 0.022, drive, bevel=0.004)
    cyl(core, "shaft", (rear_in + 0.022, -0.072, WR), (front_in - 0.022, -0.072, WR), 0.0055, drive)
    for x in (rear_in + 0.035, front_in - 0.035):
        ball(core, "joint", (x, -0.072, WR), 0.011, drive)
    box(core, "gearbox", 0.165, 0.228, -0.045, 0.045, 0.130, 0.208, mat("gearbox", (0.55, 0.55, 0.20), 0.6, 0.45),
        bevel=0.008)
    for dx in (-0.012, 0.012):
        tube(core, "chain", [(0.196 + dx, 0.012, 0.150), (front_in + dx, 0.012, WR)], 0.0035, drive)
    cyl(core, "clutch", (0.230, 0, 0.183), (0.262, 0, 0.183), 0.031, mat("clutch", (0.45, 0.45, 0.20), 0.7, 0.4))
    cyl(core, "flywheel", (0.266, 0, 0.183), (0.284, 0, 0.183), 0.044, dark)

    # --- engine: three single-acting cylinders lying flat over the front bogie
    case = mat("crankcase", (0.62, 0.64, 0.68), metal=0.9, rough=0.35)
    box(core, "crankcase", 0.288, 0.455, -0.028, 0.040, 0.157, 0.208, case, bevel=0.010)
    bores = (0.318, 0.372, 0.426)
    for x in bores:
        cyl(core, "barrel", (x, -0.028, 0.183), (x, -0.082, 0.183), size.BORE / 2 + 0.006, case)
        for k in range(5):
            y = -0.038 - 0.009 * k
            cyl(core, "fin", (x, y, 0.183), (x, y - 0.0025, 0.183), size.BORE / 2 + 0.011, case)
        cyl(core, "head", (x, -0.082, 0.183), (x, -0.098, 0.183), size.BORE / 2 + 0.010, brass)

    # --- flash boiler: two coils in an insulated case, burner behind, flue up through the roof at the front
    liner = mat("lagging", (0.62, 0.42, 0.34), rough=0.7)
    for half, col in ((1, core), (-1, near)):
        rings = []
        for x in (-0.125, 0.118):
            ring = [(x, half * 0.088 * math.sin(math.radians(a)), 0.125 + 0.088 * math.cos(math.radians(a)))
                    for a in range(0, 181, 10)]
            ring += [(x, half * 0.082 * math.sin(math.radians(a)), 0.125 + 0.082 * math.cos(math.radians(a)))
                     for a in range(180, -1, -10)]
            rings.append(ring)
        loft(col, "boiler_case", rings, liner)

    def helix(radius, x0, x1, turns):
        n = turns * 28
        return [(x0 + (x1 - x0) * i / n, radius * math.sin(2 * math.pi * turns * i / n),
                 0.125 + radius * math.cos(2 * math.pi * turns * i / n)) for i in range(n + 1)]

    outer = helix(0.070, 0.095, -0.098, 12)
    inner = helix(0.052, -0.098, 0.095, 12)
    tube(core, "coil_water", outer, size.TUBE_OD / 2, mat("coil_wet", (0.45, 0.62, 0.85), 0.9, 0.3))
    tube(core, "coil_steam", [outer[-1]] + inner, size.TUBE_OD / 2, mat("coil_hot", (0.90, 0.45, 0.20), 0.9, 0.3))
    cyl(core, "burner", (-0.192, 0, 0.125), (-0.122, 0, 0.125), 0.030, brass)
    cyl(core, "flame", (-0.122, 0, 0.125), (-0.020, 0, 0.125), 0.022, mat("flame", (1.0, 0.45, 0.05), glow=3.0),
        r1=0.002)
    cyl(core, "flue", (0.085, 0, 0.190), (0.085, 0, 0.250), 0.027, dark)
    cyl(core, "flue_rim", (0.085, 0, 0.246), (0.085, 0, 0.256), 0.032, brass)

    # --- tank, pump, valves and pipes
    box(core, "tank", -0.450, -0.140, -0.110, 0.110, 0.158, 0.228, mat("tank", (0.20, 0.45, 0.85), rough=0.35),
        bevel=0.012)
    cyl(core, "filler", (-0.40, 0, 0.228), (-0.40, 0, 0.236), 0.018, brass)
    box(core, "pump", 0.462, 0.494, -0.040, 0.000, 0.157, 0.188, brass, bevel=0.004)
    cyl(core, "plunger", (0.478, -0.040, 0.172), (0.478, -0.064, 0.172), 0.008, steel)
    cyl(core, "pump_shaft", (0.455, 0, 0.172), (0.462, 0, 0.172), 0.008, steel)
    cyl(core, "relief", (0.510, -0.060, 0.135), (0.510, -0.060, 0.170), 0.010, brass)
    ball(core, "relief_cap", (0.510, -0.060, 0.174), 0.011, mat("red", (0.80, 0.10, 0.08), rough=0.35))
    tube(core, "suction", [(-0.142, -0.085, 0.165), (0.150, -0.085, 0.165), (0.150, -0.112, 0.160),
                           (0.478, -0.112, 0.160), (0.478, -0.064, 0.172)], 0.0055, cold)
    tube(core, "delivery", [(0.488, -0.030, 0.188), (0.510, -0.060, 0.165), (0.470, -0.048, 0.197),
                            (0.140, -0.055, 0.215), (0.100, -0.030, 0.205), outer[0]], 0.0045, cold)
    tube(core, "bypass", [(0.510, -0.060, 0.155), (0.470, 0.070, 0.192), (-0.142, 0.070, 0.192)], 0.0035, cold)
    tube(core, "steam_pipe", [inner[-1], (0.140, -0.040, 0.200), (0.150, -0.112, 0.205),
                              (bores[-1], -0.112, 0.205)], 0.0055, hot)
    for x in bores:
        tube(core, "branch", [(x, -0.112, 0.205), (x, -0.094, 0.190)], 0.004, hot)
        tube(core, "port", [(x, -0.064, 0.172), (x, -0.064, 0.158)], 0.0055, spent)
    tube(core, "exhaust", [(bores[-1], -0.064, 0.156), (0.150, -0.064, 0.156), (0.112, -0.020, 0.170),
                           (0.085, 0.0, 0.196)], 0.0085, spent)
    ball(core, "outlet_probe", (0.140, -0.040, 0.202), 0.011, mat("sensor", (0.20, 0.65, 0.35), rough=0.35))
    tube(core, "gas_pipe", [(-0.192, 0, 0.125), (-0.230, -0.030, 0.118), (-0.700, -0.030, 0.120),
                            (-0.900, -0.030, 0.150)], 0.005, gas)


# ------------------------------------------------------------------------------------------------ bodies
def casing_shell():
    """The Steam 170-PWR casing with its end caps, at model scale."""
    col = collection("shell_casing")
    paint = mat("shell_paint", (0.80, 0.82, 0.85), rough=0.28)
    st = casing.STATIONS["casing_covered"]
    loft(col, "casing", [[(x * K, y * K, z * K) for y, z in casing.section_points(w, t, b, rt, 0.8 * rt)]
                         for x, w, t, b, rt in st], paint)
    loft(col, "canopy", [[(x * K, y * K, z * K) for y, z in casing.section_points(w, t, base, r, 0.005)]
                         for x, w, t, base, r in casing.CANOPY], mat("glass", (0.05, 0.07, 0.11), rough=0.08))
    return col


def hydroplane_shell():
    """An original three-point hydroplane shape on the same running gear: hull, two sponsons, canopy, tail fin."""
    col = collection("shell_hydroplane")
    blue = mat("hydro_blue", (0.06, 0.22, 0.55), rough=0.22)
    white = mat("hydro_white", (0.92, 0.92, 0.90), rough=0.3)

    def rings(stations, centre=0.0, under=0.8):          # under: bottom corner radius as a share of the top one
        return [[(x, centre + y, z) for y, z in casing.section_points(w, t, b, rt, under * rt)]
                for x, w, t, b, rt in stations]

    hull = [(-0.845, 0.085, 0.175, 0.085, 0.030), (-0.720, 0.132, 0.212, 0.048, 0.045),
            (-0.450, 0.148, 0.238, 0.040, 0.060), (0.000, 0.148, 0.248, 0.038, 0.065),
            (0.350, 0.147, 0.246, 0.040, 0.065), (0.550, 0.136, 0.228, 0.048, 0.060),
            (0.720, 0.100, 0.194, 0.070, 0.045), (0.850, 0.052, 0.158, 0.095, 0.025),
            (0.930, 0.008, 0.130, 0.112, 0.006)]
    loft(col, "hull", rings(hull, under=0.2), blue)
    for s in (-1, 1):
        pod = [(0.160, 0.018, 0.095, 0.045, 0.012), (0.300, 0.026, 0.112, 0.032, 0.018),
               (0.560, 0.026, 0.108, 0.030, 0.018), (0.720, 0.018, 0.092, 0.042, 0.012),
               (0.830, 0.004, 0.072, 0.060, 0.003)]
        loft(col, "sponson", rings(pod, s * 0.170), blue)
        tube(col, "stripe", [(x, s * (w + 0.001), 0.150) for x, w, *_ in hull[1:-2]], 0.008, white)
        tube(col, "sponson_stripe", [(x, s * (0.170 + w), (t + b) / 2) for x, w, t, b, _ in pod[:-1]], 0.006, white)
    bubble = [(0.250, 0.015, 0.250, 0.225, 0.010), (0.340, 0.060, 0.292, 0.225, 0.040),
              (0.460, 0.062, 0.290, 0.215, 0.040), (0.560, 0.030, 0.240, 0.200, 0.018)]
    loft(col, "bubble", rings(bubble), mat("glass", (0.05, 0.07, 0.11), rough=0.08))
    fin = [(-0.835, 0.150), (-0.780, 0.390), (-0.690, 0.390), (-0.540, 0.225)]
    loft(col, "fin", [[(x, y, z) for x, z in fin] for y in (-0.006, 0.006)], white)
    return col


# ------------------------------------------------------------------------------------------------ driving truck
def driving_truck():
    col = collection("truck")
    steel = mat("chassis", (0.42, 0.42, 0.47), metal=0.8, rough=0.45)
    wood = mat("deck", (0.45, 0.30, 0.18), rough=0.6)
    pad = mat("seat", (0.10, 0.10, 0.11), rough=0.8)
    red = mat("red", (0.80, 0.10, 0.08), rough=0.35)
    brass = mat("brass", (0.80, 0.62, 0.25), metal=1.0, rough=0.35)
    for x in (-1.530, -1.030):
        wheelset(col, x)
        for s in (-1, 1):
            sideframe(col, x, 0.055, s)
        cyl(col, "brake_disc", (x, -0.046, WR), (x, -0.038, WR), 0.038, steel)
        box(col, "caliper", x - 0.012, x + 0.012, -0.056, -0.030, WR + 0.028, WR + 0.052, red, bevel=0.003)
    for s in (-1, 1):
        box(col, "solebar", -1.66, -0.92, *sorted((s * 0.112, s * 0.130)), 0.085, 0.125, steel)
        box(col, "footboard", -1.16, -0.90, *sorted((s * 0.150, s * 0.245)), 0.030, 0.044, wood)
        for x in (-1.14, -0.93):
            box(col, "hanger", x, x + 0.014, *sorted((s * 0.130, s * 0.155)), 0.034, 0.100, steel)
    box(col, "deck", -1.675, -0.910, -0.130, 0.130, 0.125, 0.150, wood, bevel=0.004)
    box(col, "drawbar", -0.915, -0.655, -0.014, 0.014, 0.120, 0.134, steel)
    box(col, "seat", -1.420, -1.220, -0.105, 0.105, 0.150, 0.232, pad, bevel=0.018)
    box(col, "backrest", -1.452, -1.420, -0.095, 0.095, 0.200, 0.370, pad, bevel=0.012)
    cyl(col, "bottle", (-1.565, 0, 0.150), (-1.565, 0, 0.430), 0.103, red)
    ball(col, "bottle_top", (-1.565, 0, 0.430), 0.103, red, sz=0.45)
    cyl(col, "bottle_valve", (-1.565, 0, 0.465), (-1.565, 0, 0.510), 0.017, brass)
    tube(col, "gas_hose", [(-1.565, 0, 0.505), (-1.470, -0.090, 0.380), (-1.440, -0.118, 0.165),
                           (-0.980, -0.118, 0.165), (-0.900, -0.030, 0.150)], 0.006,
         mat("gas", (0.95, 0.80, 0.10), rough=0.35))
    cyl(col, "stand", (-0.950, 0, 0.150), (-0.975, 0, 0.385), 0.014, steel)
    box(col, "panel", -0.992, -0.962, -0.095, 0.095, 0.355, 0.430, steel, bevel=0.006)
    dial = mat("dial", (0.93, 0.93, 0.90), rough=0.3)
    for y in (-0.045, 0.045):
        cyl(col, "gauge", (-0.992, y, 0.393), (-1.002, y, 0.393), 0.028, dial)
    tube(col, "brake_lever", [(-0.970, 0.105, 0.155), (-1.030, 0.105, 0.470)], 0.008, steel)
    ball(col, "brake_knob", (-1.031, 0.105, 0.478), 0.022, red)


def driver():
    col = collection("driver")
    top = mat("jacket", (0.23, 0.33, 0.45), rough=0.8)
    legs = mat("trousers", (0.20, 0.21, 0.24), rough=0.85)
    skin = mat("skin", (0.78, 0.60, 0.48), rough=0.7)
    helmet = mat("helmet", (0.92, 0.92, 0.90), rough=0.25)

    def limb(a, b, r, m):
        cyl(col, "limb", a, b, r, m)
        ball(col, "joint", a, r, m)
        ball(col, "joint", b, r, m)

    limb((-1.335, 0, 0.300), (-1.300, 0, 0.660), 0.105, top)
    ball(col, "head", (-1.285, 0, 0.850), 0.082, skin, sz=1.15)
    ball(col, "helmet", (-1.292, 0, 0.885), 0.102, helmet, sz=0.85)
    cyl(col, "neck", (-1.296, 0, 0.730), (-1.288, 0, 0.800), 0.038, skin)
    for s in (-1, 1):
        limb((-1.310, s * 0.070, 0.280), (-1.095, s * 0.170, 0.330), 0.062, legs)
        limb((-1.095, s * 0.170, 0.330), (-1.000, s * 0.195, 0.085), 0.046, legs)
        box(col, "boot", -1.035, -0.930, *sorted((s * 0.160, s * 0.232)), 0.044, 0.090, legs, bevel=0.016)
        limb((-1.300, s * 0.125, 0.640), (-1.170, s * 0.170, 0.480), 0.042, top)
        limb((-1.170, s * 0.170, 0.480), (-1.030, s * 0.100, 0.445), 0.035, top)
        ball(col, "hand", (-1.020, s * 0.095, 0.445), 0.030, skin)


# ------------------------------------------------------------------------------------------------ cutaway notes
def notes():
    col = collection("notes")
    ink = mat("ink", (0.05, 0.06, 0.09), glow=1.0)
    line = mat("outline", (0.30, 0.33, 0.40), glow=1.0)
    st = casing.STATIONS["casing_covered"]
    top = [(x * K, -0.16, t * K) for x, w, t, b, rt in st]
    bottom = [(x * K, -0.16, b * K) for x, w, t, b, rt in st]
    tube(col, "body_line", top + bottom[::-1] + top[:1], 0.0012, line)
    tube(col, "canopy_line", [(x * K, -0.16, t * K) for x, w, t, base, r in casing.CANOPY], 0.0012, line)
    r = RESULT
    for label, x, z, sx, tx, tz in (          # text centre (x, z), where its leader starts, what it points at
            (f"water tank, {size.TANK_L:.0f} L", -0.46, 0.335, -0.42, -0.320, 0.215),
            (f"flash boiler: {size.COIL_M:.0f} m of coil", -0.135, 0.335, -0.10, -0.040, 0.200),
            (f"engine: {size.CYL} cylinders, {r['swept_cc']:.1f} cc", 0.44, 0.335, 0.42, 0.400, 0.200),
            ("flue and blast pipe", -0.02, 0.415, 0.02, 0.070, 0.258),
            (f"outlet probe: shuts the gas at {size.TRIP_C:.0f} C", 0.28, 0.470, 0.22, 0.143, 0.212),
            ("water pump and relief valve", 0.70, 0.415, 0.71, 0.515, 0.180),
            ("gas from the truck", -0.74, 0.255, -0.74, -0.740, 0.125),
            ("burner", -0.215, -0.092, -0.200, -0.135, 0.097),
            ("centrifugal clutch, forward / reverse", 0.315, -0.092, 0.350, 0.262, 0.160),
            ("drive shaft to the rear axles", -0.02, -0.155, -0.02, -0.060, WR - 0.004),
            ("all four axles driven", 0.730, -0.092, 0.680, 0.515, 0.030)):
        text(col, label, x, z, 0.029, ink)
        tube(col, "leader", [(sx, -0.18, z - 0.022 if z > tz else z + 0.022), (tx, -0.18, tz)], 0.0010, line)
    text(col, "body line shown for reference (170 casing with end caps)", -0.40, -0.222, 0.022, line)
    for ob in col.objects:                              # labels and leader lines must not shade the parts behind them
        ob.visible_shadow = False


# ------------------------------------------------------------------------------------------------ render
def camera(name, loc, target, lens=45.0, ortho=None):
    cam = bpy.data.cameras.new(name)
    if ortho:
        cam.type, cam.ortho_scale = "ORTHO", ortho
    else:
        cam.lens = lens
    ob = bpy.data.objects.new(name, cam)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def setup(samples):
    scn = bpy.context.scene
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*lin((0.84, 0.88, 0.93)), 1.0)
    bg.inputs["Strength"].default_value = 0.85
    scn.world = world
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle = 2.6, math.radians(3.0)
    ob = bpy.data.objects.new("sun", sun)
    ob.rotation_euler = (math.radians(42), math.radians(12), math.radians(32))
    scn.collection.objects.link(ob)
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = samples
    scn.cycles.use_denoising = True
    scn.render.image_settings.file_format = "PNG"
    scn.render.use_stamp_filename = False
    scn.view_settings.view_transform = "Standard"


def strip_png_text(path):
    """Drop PNG text chunks so no local path or date travels with a picture."""
    data = open(path, "rb").read()
    out, i = [data[:8]], 8
    while i < len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        if data[i + 4:i + 8] not in (b"tEXt", b"zTXt", b"iTXt"):
            out.append(data[i:i + 12 + n])
        i += 12 + n
    open(path, "wb").write(b"".join(out))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {"--out": os.path.join(HERE, "renders", "mini_rail"), "--views": "hero,cutaway,hydroplane",
         "--samples": "48", "--scale": "1.0", "--blend": ""}
    o.update(dict(zip(args[::2], args[1::2])))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    setup(int(o["--samples"]))
    track()
    locomotive()
    casing_shell()
    hydroplane_shell()
    driving_truck()
    driver()
    notes()

    three_quarter = camera("cam_three_quarter", (1.62, -2.50, 1.00), (-0.43, 0.0, 0.37), lens=47)
    side = camera("cam_side", (0.0, -6.0, 0.115), (0.0, 0.0, 0.115), ortho=1.86)
    scn = bpy.context.scene
    layers = {c.name: c for c in bpy.context.view_layer.layer_collection.children}
    hidden_in = {"hero": ["shell_hydroplane", "notes"],
                 "hydroplane": ["shell_casing", "notes"],
                 "cutaway": ["shell_casing", "shell_hydroplane", "truck", "driver", "near_side", "ground"]}
    os.makedirs(o["--out"], exist_ok=True)
    for view in o["--views"].split(","):
        for name, layer in layers.items():
            layer.exclude = name in hidden_in[view]
        scn.camera = side if view == "cutaway" else three_quarter
        wide, high = (1800, 760) if view == "cutaway" else (1600, 900)
        scn.render.resolution_x, scn.render.resolution_y = int(wide * float(o["--scale"])), int(high * float(o["--scale"]))
        path = os.path.abspath(os.path.join(o["--out"], f"Steam170_PWR_model_{view}.png"))
        scn.render.filepath = path
        bpy.ops.render.render(write_still=True)
        strip_png_text(path)
        print(f"mini_rail: wrote {os.path.basename(path)}")
    for layer in layers.values():
        layer.exclude = False
    for name in ("shell_hydroplane", "notes"):            # a saved scene opens on the casing body
        layers[name].hide_viewport = True
    if o["--blend"]:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o["--blend"]))


if __name__ == "__main__":
    main()
