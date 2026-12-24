"""
steam30_blender.py  --  Steam 30-PWR (Power-to-Weight Ratio): draws the small wedge record car and renders it

Preliminary open-source concept study.  NOT a certified design.  The parts are simple solids that show where things
go; none of them is a designed or strength-checked component, and the boiler, engine and pump stand in for a
plant that has not been chosen.

    blender --background --factory-startup --python steam30_blender.py -- --out renders/steam30

    --views hero,chassis,cutaway       which pictures to draw (default: all three)
    --samples N                        Cycles samples per pixel (default 48)
    --scale F                          picture size factor, e.g. 0.4 for a quick check
    --blend FILE                       also save the Blender scene
    --check                            draw nothing: list parts that cross (brakes, cables, drive, rocking axle, body)

Sizes come from steam30_sizing.py.  Lengths below are in millimetres.
Axes: x forward, y left, z up, z = 0 on the rail head.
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

import steam30_sizing as size         # noqa: E402

S = 0.001                              # mm to m
INNER = size.BACK_TO_BACK / 2
ZA = size.AXLE_Z
RW = size.WHEEL_D / 2
XF, XR = size.X_FRONT, size.X_REAR
MATS = {}
size.sizing()                          # stops here if something no longer fits


# ------------------------------------------------------------------------------------------------ helpers
def lin(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mat(name, rgb, metal=0.0, rough=0.5, glow=0.0, alpha=1.0):
    if name not in MATS:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*lin(rgb), 1.0)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        b.inputs["Alpha"].default_value = alpha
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


def v3(p):
    return Vector(p) * S


def box(col, name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = v3(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0),
                   (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel * S, segments=3, affect="EDGES", profile=0.5)
    return add(col, name, bm, m, smooth=bool(bevel))


def cyl(col, name, p0, p1, r, m, r1=None, seg=40):
    a, b = v3(p0), v3(p1)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r * S,
                          radius2=(r if r1 is None else r1) * S, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    for v in bm.verts:
        v.co = rot @ v.co + (a + b) / 2
    return add(col, name, bm, m, smooth=True)


def ball(col, name, c, r, m):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r * S)
    for v in bm.verts:
        v.co = v.co + v3(c)
    return add(col, name, bm, m, smooth=True)


def tube(col, name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r * S, 3, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*v3(co), 1.0)
    cu.materials.append(m)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    return ob


def prism(col, name, outline, y0, y1, m):
    """An (x, z) outline pushed through from y0 to y1."""
    bm = bmesh.new()
    a = [bm.verts.new(v3((x, y0, z))) for x, z in outline]
    b = [bm.verts.new(v3((x, y1, z))) for x, z in outline]
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(a)
    bm.faces.new(b)
    return add(col, name, bm, m)


def hole(col, ob, p0, p1, r):
    """Cuts a round hole of radius r (mm) through ob, along the line from p0 to p1."""
    cutter = cyl(col, "cutter", p0, p1, r, ob.data.materials[0])
    mod = ob.modifiers.new("hole", "BOOLEAN")
    mod.operation, mod.object = "DIFFERENCE", cutter
    cut = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    ob.data = cut
    bpy.data.objects.remove(cutter)


def text(col, body, x, z, height, m, y=-200):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = body, height * S, "CENTER", "CENTER"
    cu.materials.append(m)
    ob = bpy.data.objects.new(body, cu)
    ob.location, ob.rotation_euler = v3((x, y, z)), (math.radians(90), 0, 0)
    ob.visible_glossy = ob.visible_diffuse = ob.visible_shadow = False
    col.objects.link(ob)
    return ob


def belt(col, c1, r1, c2, r2, y, m):
    """A closed belt round two pulleys on shafts that run along y; c = (x, z)."""
    d = Vector((c2[0] - c1[0], c2[1] - c1[1]))
    base, beta = math.atan2(d.y, d.x), math.acos((r1 - r2) / d.length)
    arcs = [(c1, r1, base + beta, 2 * math.pi - 2 * beta), (c2, r2, base - beta, 2 * beta)]
    pts = [(c[0] + r * math.cos(a0 + sweep * i / 24), y, c[1] + r * math.sin(a0 + sweep * i / 24))
           for c, r, a0, sweep in arcs for i in range(25)]
    tube(col, "belt", pts + pts[:1], 2.2, m)


# ------------------------------------------------------------------------------------------------ track
def track():
    col = collection("track")
    rail = mat("rail", (0.55, 0.55, 0.57), metal=1.0, rough=0.35)
    g = size.GAUGE / 2
    for s in (-1, 1):
        box(col, "rail", -1500, 1300, *sorted((s * g, s * (g + 12.7))), -19, 0, rail)
    wood = mat("sleeper", (0.33, 0.24, 0.17), rough=0.8)
    x = -1470
    while x < 1280:
        box(col, "sleeper", x, x + 35, -150, 150, -38, -19, wood)
        x += 140
    ground = collection("ground")
    box(ground, "ballast", -4000, 3000, -240, 240, -60, -38, mat("ballast", (0.45, 0.43, 0.40), rough=0.95))
    box(ground, "grass", -600000, 600000, -600000, 600000, -80, -55, mat("grass", (0.47, 0.60, 0.32), rough=0.95))


# ------------------------------------------------------------------------------------------------ chassis and drive
def chassis():
    car, near, outline = collection("car"), collection("near_wheels"), collection("outlines")
    steel = mat("wheel", (0.55, 0.55, 0.58), metal=0.9, rough=0.45)
    plate = mat("chassis", (0.55, 0.56, 0.60), metal=0.9, rough=0.4)
    dark = mat("dark", (0.15, 0.15, 0.17), metal=0.8, rough=0.45)
    drive = mat("drive", (0.60, 0.45, 0.15), metal=0.8, rough=0.4)
    rubber = mat("rubber", (0.06, 0.06, 0.06), rough=0.9)
    red = mat("red", (0.80, 0.10, 0.08), rough=0.35)
    ghost = mat("ghost", (0.30, 0.33, 0.40), glow=1.0)

    for x in (XF, XR):
        cyl(car, "axle", (x, -118, ZA), (x, 118, ZA), size.AXLE_D / 2, steel)
        for s, col in ((1, car), (-1, near)):
            back = s * INNER
            flange, face = s * (INNER + size.FLANGE_W), s * (INNER + size.TREAD_W)
            cyl(col, "flange", (x, back, ZA), (x, flange, ZA), RW + size.FLANGE_H, steel)
            cyl(col, "tread", (x, flange, ZA), (x, face, ZA), RW, steel)
            cyl(col, "boss", (x, face, ZA), (x, s * 114, ZA), 16, dark)
        for r in (RW, RW + size.FLANGE_H):               # the near wheels, as lines only, for the cutaway
            tube(outline, "wheel_line", [(x + r * math.cos(a / 30 * math.pi), -150, ZA + r * math.sin(a / 30 * math.pi))
                                         for a in range(61)], 0.9, ghost)
        for s in (-1, 1):
            box(car, "bearing", x - 16, x + 16, *sorted((s * 63, s * 77)), 42, 78, dark, bevel=3)
    for s in (-1, 1):
        box(car, "spacer", XR - 16, XR + 16, *sorted((s * 63, s * 77)), 78, 86, plate)

    # chassis plate with a slot for the first belt and a hole for the brake cables, and the cradle that lets the
    # front axle rock, slotted for its brake disc
    for x0, x1, y0, y1 in ((-340, -30, -78, 78), (70, 238, -78, 78), (246, 300, -78, 78), (238, 246, -78, -64),
                           (238, 246, -56, 78), (-30, 70, -78, 38), (-30, 70, 61, 78)):
        box(car, "plate", x0, x1, y0, y1, 86, 90, plate)
    for x0, x1, y0, y1 in ((XF - 28, XF + 28, -78, -56), (XF - 28, XF + 28, -48, 78), (XF - 28, XF - 14, -56, -48),
                           (XF + 14, XF + 28, -56, -48)):
        box(car, "cradle", x0, x1, y0, y1, 78, 82.5, dark)
    cyl(car, "pivot", (XF - 34, 0, 82), (XF + 34, 0, 82), 3, plate)
    for x in (XF - 33, XF + 29):
        box(car, "lug", x, x + 4, -9, 9, 78, 86, dark)
    for s in (-1, 1):
        box(car, "rubber_block", XF - 7, XF + 7, *sorted((s * 58, s * 72)), 82.5, 86, rubber)

    # countershaft, pulleys and the three toothed belts
    cx, cz = size.COUNTERSHAFT
    cyl(car, "countershaft", (cx, -32, cz), (cx, 57, cz), 6, steel)
    for y0 in (-32, 27):
        box(car, "shaft_block", cx - 9, cx + 9, y0, y0 + 9, cz - 11, 86, dark, bevel=2)
    cyl(car, "pulley", (cx, 40, cz), (cx, 56, cz), size.R_COUNTER_IN, drive)       # 16 mm wide, for 15 mm belts
    belt(car, size.CRANK, size.R_CRANK, size.COUNTERSHAFT, size.R_COUNTER_IN, 48, rubber)
    for x, y in ((XF, 9), (XR, -14)):
        cyl(car, "pulley", (cx, y - 8, cz), (cx, y + 8, cz), size.R_COUNTER_OUT, drive)
        cyl(car, "pulley", (x, y - 8, ZA), (x, y + 8, ZA), size.R_AXLE, drive)
        belt(car, size.COUNTERSHAFT, size.R_COUNTER_OUT, (x, ZA), size.R_AXLE, y, rubber)

    # brakes: a small disc on each axle under the deck, both calipers pulled by one servo.  Each caliper is two pads
    # and a bridge round the rim; the front one hangs from the rocking cradle, the rear one from the deck.
    y0, y1 = -52 - size.DISC_T / 2, -52 + size.DISC_T / 2
    disc_steel = mat("brake_disc", (0.45, 0.07, 0.05), metal=0.5, rough=0.4)     # darker red, so it shows
    for x, hung_from in ((XF, 78), (XR, 86)):
        cyl(car, "disc", (x, y0, ZA), (x, y1, ZA), size.DISC_R, disc_steel)
        rim = x + size.DISC_R
        for a, b in ((y0 - 4.5, y0 - 0.6), (y1 + 0.6, y1 + 4.5)):
            box(car, "pad", rim - 10, rim + 1, a, b, ZA - 8, ZA + 8, red)
        box(car, "caliper", rim + 1, rim + 6, y0 - 4.5, y1 + 4.5, ZA - 8, ZA + 8, red)
        box(car, "caliper_hanger", rim + 1, rim + 6, y0 - 4.5, y1 + 4.5, ZA + 8, hung_from, dark)
    cable = mat("cable", (0.08, 0.08, 0.09), rough=0.6)
    tube(car, "brake_cable", [(259, -22, 124), (246, -48, 122), (240, -60, 104), (240, -60, 76), (230, -56, 64),
                              (XF + size.DISC_R + 6, -52, ZA)], 1.6, cable)
    tube(car, "brake_cable", [(262, -24, 121), (250, -54, 112), (244, -60, 96), (244, -62, 80), (232, -82, 80),
                              (-180, -82, 80), (-190, -62, 70), (XR + size.DISC_R + 6, -52, ZA)], 1.6, cable)

    # rail guards: they stop the car dropping far if it leaves the rails
    for x in (262, -302):
        for s in (-1, 1):
            tube(car, "guard_arm", [(x, s * 74, 87), (x, s * 98, 15)], 3.5, dark)
            box(car, "guard", x - 6, x + 6, *sorted((s * 86, s * 111)), 7, 15, red, bevel=2)


# ------------------------------------------------------------------------------------------------ plant
def plant():
    """Boiler, engine, pump, tanks and electronics.  Camera-side walls go in "near_side" so they can be hidden."""
    col, near = collection("plant"), collection("near_side")
    plate = mat("chassis", (0.55, 0.56, 0.60), metal=0.9, rough=0.4)
    dark = mat("dark", (0.15, 0.15, 0.17), metal=0.8, rough=0.45)
    brass = mat("brass", (0.80, 0.62, 0.25), metal=1.0, rough=0.35)
    case = mat("crankcase", (0.62, 0.64, 0.68), metal=0.9, rough=0.35)
    liner = mat("lagging", (0.62, 0.42, 0.34), rough=0.7)
    cold = mat("water_pipe", (0.15, 0.42, 0.90), rough=0.35)
    hot = mat("steam_pipe", (0.85, 0.12, 0.08), rough=0.35)
    spent = mat("exhaust", (0.55, 0.55, 0.60), metal=0.6, rough=0.4)
    gas = mat("gas_pipe", (0.95, 0.80, 0.10), rough=0.35)
    red = mat("red", (0.80, 0.10, 0.08), rough=0.35)
    green = mat("sensor", (0.20, 0.65, 0.35), rough=0.35)
    board = mat("board", (0.10, 0.40, 0.25), rough=0.45)
    black = mat("battery", (0.07, 0.07, 0.09), rough=0.5)

    # flash boiler: a coil in a lagged case, burner at the front firing back, flue out of the tail
    zb, x0, x1 = 152, -345, -105
    for half, c in ((1, col), (-1, near)):
        rows = []
        for x in (x0, x1):
            ring = [(x, half * 56 * math.sin(math.radians(a)), zb + 56 * math.cos(math.radians(a)))
                    for a in range(0, 181, 10)]
            ring += [(x, half * 51 * math.sin(math.radians(a)), zb + 51 * math.cos(math.radians(a)))
                     for a in range(180, -1, -10)]
            rows.append(ring)
        bm = bmesh.new()
        a, b = ([bm.verts.new(v3(p)) for p in ring] for ring in rows)
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(a)
        bm.faces.new(b)
        add(c, "boiler_case", bm, liner, smooth=True)
    turns, n = 11.5, 320
    coil = [(-330 + 210 * i / n, 38 * math.sin(math.pi + 2 * math.pi * turns * i / n),
             zb + 38 * math.cos(math.pi + 2 * math.pi * turns * i / n)) for i in range(n + 1)]
    tube(col, "coil_water", coil[:n // 2 + 1], 4, mat("coil_wet", (0.45, 0.62, 0.85), 0.9, 0.3))
    tube(col, "coil_steam", coil[n // 2:], 4, mat("coil_hot", (0.90, 0.45, 0.20), 0.9, 0.3))
    cyl(col, "burner", (-105, 0, zb), (-76, 0, zb), 24, brass)
    cyl(col, "flame", (-105, 0, zb), (-185, 0, zb), 17, mat("flame", (1.0, 0.45, 0.05), glow=3.0), r1=2)
    cyl(col, "flue", (-343, 0, 170), (-377, 0, 170), 21, dark)          # stops inside the tail, so the body lifts off
    cyl(col, "flue_rim", (-373, 0, 170), (-378.5, 0, 170), 25, brass)

    # engine: one upright cylinder, crankshaft across the car, clutch and first pulley on the far end
    ex, ez = size.CRANK
    box(col, "crankcase", -35, 15, -28, 28, 92, 142, case, bevel=9)
    cyl(col, "barrel", (ex, 0, 140), (ex, 0, 168), 15, case)
    for k in range(5):
        cyl(col, "fin", (ex, 0, 144 + 5 * k), (ex, 0, 146 + 5 * k), 20, case)
    cyl(col, "head", (ex, 0, 168), (ex, 0, 176), 19, brass)
    cyl(col, "crankshaft", (ex, -44, ez), (ex, 56, ez), 4, plate)
    cyl(col, "flywheel", (ex, -40, ez), (ex, -30, ez), 27, plate)
    cyl(col, "clutch", (ex, 28, ez), (ex, 39, ez), 20, mat("clutch", (0.45, 0.45, 0.20), 0.7, 0.4))
    cyl(col, "crank_pulley", (ex, 40, ez), (ex, 56, ez), size.R_CRANK, mat("drive", (0.60, 0.45, 0.15), 0.8, 0.4))
    box(col, "speed_sensor", -17, -3, -44, -36, 154, 165, green, bevel=2)

    # feed pump, relief valve and pipes
    box(col, "pump", 0, 30, -74, -50, 98, 124, brass, bevel=4)
    tube(col, "pump_rod", [(ex, -44, ez), (12, -52, 114)], 2.5, plate)
    cyl(col, "relief", (-55, -66, 128), (-55, -66, 158), 9, brass)
    ball(col, "relief_cap", (-55, -66, 160), 10, red)
    tube(col, "suction", [(58, -56, 97), (44, -62, 104), (30, -62, 108)], 4, cold)
    tube(col, "delivery", [(2, -62, 122), (-55, -66, 130), (-86, -68, 106), (-348, -64, 106), (-352, -20, 108),
                           (-330, 0, 114)], 3.5, cold)
    tube(col, "bypass", [(-50, -68, 146), (-30, -76, 166), (30, -76, 172), (56, -76, 172), (70, -60, 166),
                         (72, -54, 140)], 3, cold)
    tube(col, "steam_pipe", [coil[-1], (-100, -10, 201), (-45, -14, 195), (ex, -6, 176)], 4.5, hot)
    ball(col, "outlet_probe", (-92, -12, 201), 8, green)
    tube(col, "exhaust", [(ex, 16, 162), (-45, 45, 172), (-95, 66, 172), (-358, 66, 170), (-366, 30, 170),
                          (-370, 0, 170)], 7, spent)

    # one box does two jobs: the feed water, with the gas tank lying in it so that the gas does not freeze
    wall = mat("tank", (0.20, 0.45, 0.85), rough=0.35)
    box(col, "tank_floor", 55, 185, -70, 70, 90, 93, wall)
    box(col, "tank_back", 55, 185, 67, 70, 93, 160, wall)
    for x in (55, 182):
        box(col, "tank_end", x, x + 3, -70, 67, 93, 160, wall)
    box(near, "tank_front", 55, 185, -70, -67, 93, 160, wall)
    box(col, "water", 58.5, 181.5, -66, 66, 93.5, 130, mat("water", (0.30, 0.60, 0.95), rough=0.1, alpha=0.22))
    cyl(col, "gas_tank", (120, -56, 128), (120, 56, 128), 30, red)
    for y in (-56, 56):
        cyl(col, "gas_end", (120, y, 128), (120, y * 1.09, 128), 30, red, r1=18)
    cyl(col, "gas_valve", (120, -42, 156), (120, -42, 170), 7, brass)
    box(col, "solenoid", 28, 52, -70, -52, 164, 184, dark, bevel=3)
    cyl(col, "solenoid_coil", (40, -61, 184), (40, -61, 192), 8, gas)
    tube(col, "gas", [(120, -42, 170), (96, -61, 178), (52, -61, 174), (-20, -60, 182), (-66, -40, 180),
                      (-82, -8, 160), (-80, 0, zb)], 3.5, gas)

    # radio, cut-off controller, battery and brake servo in the nose
    box(col, "controller", 196, 238, -62, -6, 90, 106, board, bevel=2)
    box(col, "receiver", 202, 228, -52, -18, 106, 116, black, bevel=2)
    box(col, "battery", 200, 262, 10, 62, 90, 116, black, bevel=4)
    box(col, "battery_label", 210, 252, 9, 10, 96, 110, gas)
    box(col, "brake_servo", 246, 272, -30, 8, 90, 116, black, bevel=3)
    cyl(col, "servo_horn", (259, -16, 116), (259, -16, 124), 9, plate)
    box(col, "bypass_servo", 32, 52, -78, -67, 92, 116, black, bevel=2)
    tube(col, "aerial", [(216, -36, 114), (188, -84, 130), (170, -84, 150), (170, -84, 234)], 1.4, black)


# ------------------------------------------------------------------------------------------------ body
def body():
    """Two side panels and four flat panels of 1 mm sheet, open underneath; lifts off in one piece."""
    far, skin = collection("body_far"), collection("body_skin")
    paint = mat("paint", (0.80, 0.82, 0.85), rough=0.28)
    blue = mat("stripe", (0.06, 0.22, 0.55), rough=0.25)
    slot = mat("slot", (0.05, 0.05, 0.06), rough=0.8)
    w, t = size.BODY_HALF_W, size.SHEET_MM
    prism(far, "side", size.BODY, w - t, w, paint)
    prism(skin, "side", size.BODY, -w, -w + t, paint)
    panels = []
    for (ax, az), (bx, bz) in zip(size.BODY[:-1], size.BODY[1:]):
        n = Vector((-(bz - az), bx - ax)).normalized() * t         # thickness, towards the inside
        if n.dot(Vector((-(ax + bx) / 2, 110 - (az + bz) / 2))) < 0:
            n = -n
        panels.append(prism(skin, "panel", [(ax, az), (bx, bz), (bx + n.x, bz + n.y), (ax + n.x, az + n.y)], -w + t,
                            w - t, paint))
    hole(skin, panels[3], (-390, 0, 170), (-370, 0, 170), 27.5)     # the flue, in the tail
    hole(skin, panels[2], (170, -84, 150), (170, -84, 200), 4)      # the aerial, in the top
    painted_windows(far, skin)
    box(skin, "stripe", -379, 379, -w - 0.6, -w, 57, 67, blue)
    for k in range(5):                                             # air for the burner
        box(skin, "louvre", -106 + 11 * k, -101 + 11 * k, -w - 0.6, -w, 128, 176, slot)
    for k in range(6):                                             # heat out above the boiler
        x = -310 + 30 * k
        prism(skin, "vent", [(x, size.roof(x) + 0.6), (x + 12, size.roof(x + 12) + 0.6),
                             (x + 12, size.roof(x + 12) - 0.5), (x, size.roof(x) - 0.5)], -62, 62, slot)
    text(skin, "STEAM 30-PWR", -80, 104, 46, blue, y=-w - 1.0)


def painted_windows(far, skin):
    """A windscreen and two cab windows, all paint: nobody is in there.  They are what makes it look like an engine."""
    frame = mat("window_frame", (0.06, 0.22, 0.55), rough=0.25)
    glass = mat("window_paint", (0.10, 0.14, 0.22), rough=0.12)
    shine = mat("window_shine", (0.78, 0.86, 0.95), rough=0.3)
    w = size.BODY_HALF_W
    for col, s in ((skin, -1), (far, 1)):                          # a cab window on each side
        for name, out, grow, m in (("frame", 0.5, 6, frame), ("pane", 0.8, 0, glass)):
            prism(col, name, [(108 - grow, 116 - grow), (178 + grow, 116 - grow), (178 + grow, 150 + grow),
                              (162, 160 + grow), (108 - grow, 164 + grow)], s * w, s * (w + out), m)
        prism(col, "shine", [(120, 122), (132, 122), (158, 152), (146, 154)], s * (w + 0.8), s * (w + 1.0), shine)

    def on_slope(x, lift):                                         # a point on the front slope, raised off the sheet
        (x0, z0), (x1, z1) = size.BODY[1], size.BODY[2]
        n = Vector((z1 - z0, x0 - x1)).normalized()
        return x + n.x * lift, z0 + (z1 - z0) * (x - x0) / (x1 - x0) + n.y * lift

    def patch(name, xa, xb, y0, y1, lift, m, skew=0.0):            # a flat shape lying on the front slope
        bm = bmesh.new()
        corners = [(xa, y0), (xa, y1), (xb, y1 + skew), (xb, y0 + skew)]
        vs = [bm.verts.new(v3((px, y, pz))) for x, y in corners for px, pz in [on_slope(x, lift)]]
        bm.faces.new(vs)
        add(skin, name, bm, m)

    patch("frame", 198, 306, -96, 96, 0.5, frame)
    for y0, y1 in ((-90, -4), (4, 90)):
        patch("pane", 204, 300, y0, y1, 0.9, glass)
    for y0 in (-70, 24):
        patch("shine", 212, 292, y0, y0 + 14, 1.2, shine, skew=30)


# ------------------------------------------------------------------------------------------------ cutaway notes
def notes():
    col = collection("notes")
    ink = mat("ink", (0.05, 0.06, 0.09), glow=1.0)
    line = mat("outline", (0.30, 0.33, 0.40), glow=1.0)
    tube(col, "body_line", [(x, -160, z) for x, z in size.BODY + size.BODY[:1]], 1.1, line)
    for label, x, z, sx, tx, tz in (          # text centre (x, z), where its leader starts, what it points at
            ("lagged flash boiler", -300, 372, -360, -325, 207),
            ("engine, clutch and feed pump", -20, 372, 0, -10, 174),
            ("gas shut-off valve", 170, 372, 120, 48, 188),
            ("radio, cut-off controller, battery", 430, 372, 430, 236, 114),
            ("flue out through the tail", -472, 318, -430, -378, 180),
            ("burner", -310, 318, -295, -88, 160),
            ("overheat probe: cuts the gas", -135, 318, -100, -92, 202),
            ("gas tank lying in the water tank", 245, 318, 200, 118, 156),
            ("brake disc on each axle", -385, -62, -330, -232, 40),
            ("toothed belts to both axles", -110, -62, -110, -120, 40),
            ("rocking front axle", 205, -62, 200, 190, 76),
            ("rail guard", 405, -62, 380, 268, 9),
            ("relief valve on the water feed", 80, -112, 55, -55, 140)):
        text(col, label, x, z, 19, ink)
        tube(col, "leader", [(sx, -180, z - 15 if z > tz else z + 15), (tx, -180, tz)], 0.7, line)
    for ob in col.objects:
        ob.visible_shadow = False


# ------------------------------------------------------------------------------------------------ fit check
def mesh_of(ob, depsgraph, turn=0.0, lift=0.0, shrink=0.0003):
    """A part as (corners, tree, closed).  turn: rock it (radians) about the front pivot.  lift: raise it (m).
    It is shrunk by 0.3 mm towards its middle, so that parts which only touch do not count."""
    from mathutils.bvhtree import BVHTree
    ev = ob.evaluated_get(depsgraph)
    me = ev.to_mesh()
    pts = [ev.matrix_world @ v.co for v in me.vertices]
    faces = [list(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    mid = sum(pts, Vector()) / len(pts)
    pts = [p - (p - mid).normalized() * min(shrink, (p - mid).length / 2) for p in pts]
    if turn:
        c, s, z0 = math.cos(turn), math.sin(turn), 82 * S
        pts = [Vector((p.x, p.y * c - (p.z - z0) * s, z0 + p.y * s + (p.z - z0) * c)) for p in pts]
    pts = [p + Vector((0, 0, lift)) for p in pts]
    edges = {}
    for f in faces:
        for i, a in enumerate(f):
            key = frozenset((a, f[(i + 1) % len(f)]))
            edges[key] = edges.get(key, 0) + 1
    return pts, BVHTree.FromPolygons(pts, faces), all(n == 2 for n in edges.values())


def crosses(a, b):
    """True if two parts from mesh_of cross, or one lies wholly inside the other."""
    def inside(p, tree):
        way, n = Vector((0.5774, 0.5773, 0.5775)).normalized(), 0
        hit = tree.ray_cast(p, way)[0]
        while hit is not None and n < 200:
            n, hit = n + 1, tree.ray_cast(hit + way * 1e-7, way)[0]
        return n % 2 == 1

    for k in range(3):
        if max(p[k] for p in a[0]) < min(p[k] for p in b[0]) or max(p[k] for p in b[0]) < min(p[k] for p in a[0]):
            return False
    return (bool(a[1].overlap(b[1])) or (b[2] and inside(a[0][0], b[1])) or (a[2] and inside(b[0][0], a[1])))


# parts meant to run into one another: shafts in bearings and pulleys, belts on pulleys, pipes into what they feed
JOINED = [set(pair.split()) for pair in (
    "axle bearing", "axle boss", "axle flange", "axle tread", "axle disc", "axle pulley", "flange tread",
    "tread boss", "flange boss", "countershaft pulley", "countershaft shaft_block", "belt pulley", "belt crank_pulley",
    "crankshaft crankcase", "crankshaft flywheel", "crankshaft clutch", "crankshaft crank_pulley",
    "crankshaft pump_rod", "caliper pad", "caliper caliper_hanger", "brake_cable caliper", "brake_cable servo_horn",
    "pivot lug", "pivot cradle", "rubber_block cradle", "rubber_block plate")]


def base(name):
    return name.split(".")[0]


def parts(*collections):
    return [o for c in collections for o in bpy.data.collections[c].objects if o.type in {"MESH", "CURVE"}]


def check_fit(rock=2.0, lifts=range(10, 231, 20)):
    """Looks for parts that cross: the brakes, cables and drive against everything, the front axle rocked either way,
    and the body as it lifts off.  Returns the pairs found.  Plant pipework is indicative and is not checked."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    car, plant, body_parts = parts("car", "near_wheels"), parts("plant", "near_side"), parts("body_far", "body_skin")
    working = {"disc", "pad", "caliper", "caliper_hanger", "brake_cable", "belt", "pulley", "countershaft", "axle",
               "flange", "tread", "boss", "flywheel", "clutch", "crank_pulley", "crankshaft", "pivot"}
    solid = {o.name: mesh_of(o, depsgraph) for o in car + plant}
    found = set()

    def look(a, b, shape_a, shape_b, when):
        if base(a) != base(b) and {base(a), base(b)} not in JOINED and crosses(shape_a, shape_b):
            found.add(f"{when}: {min(a, b)} and {max(a, b)}")

    names = list(solid)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if base(a) in working or base(b) in working:
                look(a, b, solid[a], solid[b], "as drawn")

    front = [o for o in car if base(o.name) in {"cradle", "axle", "flange", "tread", "boss", "bearing", "disc", "pad",
                                                "caliper", "caliper_hanger", "pulley"}
             and abs(sum(v[0] for v in o.bound_box) / 8 / S - XF) < 40]
    moving = {o.name for o in front}
    for turn in (-rock, rock):
        for o in front:
            tipped = mesh_of(o, depsgraph, turn=math.radians(turn))
            for b in names:
                if b not in moving and base(b) not in {"pivot", "lug", "rubber_block", "belt", "brake_cable"}:
                    look(o.name, b, tipped, solid[b], f"rocked {turn:+.0f} degrees")

    for lift in lifts:
        for o in body_parts:
            raised = mesh_of(o, depsgraph, lift=lift * S)
            for b in names:
                if crosses(raised, solid[b]):
                    found.add(f"body raised {lift} mm: {o.name} and {b}")
    return sorted(found)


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
    check_only = "--check" in args
    args = [a for a in args if a != "--check"]
    o = {"--out": os.path.join(HERE, "renders", "steam30"), "--views": "hero,chassis,cutaway",
         "--samples": "48", "--scale": "1.0", "--blend": ""}
    o.update(dict(zip(args[::2], args[1::2])))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    setup(int(o["--samples"]))
    track()
    chassis()
    plant()
    body()
    notes()
    if check_only:
        found = check_fit()
        print("\n".join(found) if found else "steam30: nothing crosses that should not")
        sys.exit(1 if found else 0)

    views = {   # camera, picture size, collections left out
        "hero": (camera("cam_hero", (1.02, -1.13, 0.47), (0.0, 0.0, 0.085), lens=58), (1600, 900),
                 ["notes", "outlines"]),
        "chassis": (camera("cam_chassis", (0.80, -0.98, 0.80), (-0.02, 0.0, 0.075), lens=58), (1600, 900),
                    ["body_far", "body_skin", "near_side", "notes", "outlines"]),
        "cutaway": (camera("cam_side", (0.0, -6.0, 0.135), (0.0, 0.0, 0.135), ortho=1.16), (1800, 940),
                    ["body_skin", "near_side", "near_wheels", "ground"]),
    }
    scn = bpy.context.scene
    layers = {c.name: c for c in bpy.context.view_layer.layer_collection.children}
    os.makedirs(o["--out"], exist_ok=True)
    for view in o["--views"].split(","):
        cam, (wide, high), hidden = views[view]
        for name, layer in layers.items():
            layer.exclude = name in hidden
        scn.camera = cam
        scn.render.resolution_x, scn.render.resolution_y = int(wide * float(o["--scale"])), int(high * float(o["--scale"]))
        path = os.path.abspath(os.path.join(o["--out"], f"Steam30_PWR_{view}.png"))
        scn.render.filepath = path
        bpy.ops.render.render(write_still=True)
        strip_png_text(path)
        print(f"steam30: wrote {os.path.basename(path)}")
    for layer in layers.values():
        layer.exclude = False
    for name in ("notes", "outlines"):                     # a saved scene opens as the finished car
        layers[name].hide_viewport = True
    scn.camera = views["hero"][0]
    if o["--blend"]:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o["--blend"]))


if __name__ == "__main__":
    main()
