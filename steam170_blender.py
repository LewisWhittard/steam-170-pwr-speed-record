"""
steam170_blender.py  --  Steam 170-PWR (Power-to-Weight Ratio) Blender scene and renders (rev E)

Preliminary open-source concept study.  NOT a certified design.  No affiliation with,
or endorsement by, any railway operator, manufacturer or heritage body.  The body is an
original streamlined casing (CASING.md) with a neutral paint; it carries no livery, logo or real name.

Builds a presentation scene from Steam170_PWR_assembly.glb (written by steam170_cad.py) and
renders six views of the vehicle, with a close-up of one bogie on request.  It does NOT re-model anything: the geometry is the CadQuery
assembly, one Blender object per CAD solid, so every part keeps its CAD name
(burner_R_end_N, tank_P, wheel_R_in_P, ...).

Run headless (Blender 4.1 or later, tested on 4.1.1; no add-ons needed):

    blender -b --factory-startup --python steam170_blender.py -- ^
        --glb Steam170_PWR_assembly.glb --out renders/streamlined_casing

(Renders of the streamlined casing go in renders/streamlined_casing; renders/boiler_redraw keeps the redrawn boilers
under the earlier wedge-nose shell, renders/cab_variant the cockpit variant as first drawn, and renders/ the original
body.  renders/casing has the pictures of the casing study.)

Options after the "--":
    --glb PATH        input (default Steam170_PWR_assembly.glb next to this script)
    --out DIR         where the PNG renders go (default ./renders)
    --blend PATH      save the finished scene as a .blend (default: do not save)
    --samples N       Cycles samples per pixel (default 48)
    --scale F         resolution scale, 1.0 = 1600 px wide (default 1.0)
    --exposure F      colour-management exposure in stops (default -4.0; the Nishita sun is very bright)
    --views LIST      comma list of: hero,xray_side,plan,cab,cab_section,boiler_section (the default, all six) and
                      bogie (the front bogie from the side without the body or skirts, for renders/bogie)
    --no-render       build and save the scene only

In a background run the scene is reset first.  In a live Blender session (not
background) nothing is deleted: the scene is built in a new collection "Steam170_PWR_scene"
and the render settings of the current scene are changed, so run it in a new file.

Units: the CAD is in millimetres and the glTF importer reads them as metres, so the
imported root is scaled by 0.001.  After that 1 Blender unit = 1 m.  +x is toward the
cab end, z is up, railhead is z = 0.
"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------------------- args
def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = dict(glb=os.path.join(HERE, "Steam170_PWR_assembly.glb"), out=os.path.join(os.getcwd(), "renders"),
             blend=None, samples=48, scale=1.0, exposure=-4.0, views="hero,xray_side,plan,cab,cab_section,boiler_section",
             render=True)
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--no-render":
            o["render"] = False
        elif a in ("--glb", "--out", "--blend", "--samples", "--scale", "--exposure", "--views"):
            o[a[2:]] = argv[i + 1]
            i += 1
        else:
            raise SystemExit(f"unknown option {a}")
        i += 1
    o["samples"], o["scale"], o["exposure"] = int(o["samples"]), float(o["scale"]), float(o["exposure"])
    o["views"] = [v.strip() for v in o["views"].split(",") if v.strip()]
    return o


# --------------------------------------------------------------------------- materials
def principled(name, rgb, metallic=0.0, rough=0.5, alpha=1.0, coat=0.0, transmission=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Alpha"].default_value = alpha
    for key, val in (("Coat Weight", coat), ("Transmission Weight", transmission)):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = val
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    m.diffuse_color = (*rgb, alpha)
    if alpha < 1.0 and hasattr(m, "blend_method"):
        m.blend_method = "BLEND"
    return m, bsdf


def srgb_to_linear(c):
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# CAD colours (sRGB, same table as steam170_cad.py) -> linear for Blender
PALETTE = {
    "chassis": (0.35, 0.35, 0.40), "buffers": (0.75, 0.75, 0.78), "bogie": (0.15, 0.15, 0.17),
    "driveline": (0.60, 0.45, 0.15), "skirt": (0.55, 0.60, 0.65), "ref": (0.45, 0.45, 0.45),
    "boiler": (0.85, 0.25, 0.10), "tank": (0.20, 0.45, 0.85), "ballast": (0.30, 0.30, 0.34),
    "turbine": (0.90, 0.70, 0.15), "gearbox": (0.55, 0.55, 0.20), "clutch": (0.55, 0.55, 0.20),
    "lpg": (0.25, 0.65, 0.25), "cab": (0.60, 0.80, 0.90), "crew": (0.95, 0.80, 0.65),
    "equip": (0.80, 0.35, 0.10),
    "spring": (0.85, 0.30, 0.08), "damper": (0.85, 0.70, 0.10), "calliper": (0.75, 0.12, 0.12),
    "crush": (0.95, 0.75, 0.05), "bulkhead": (0.55, 0.12, 0.10), "firesys": (0.85, 0.10, 0.10),
    "chute": (0.95, 0.45, 0.05), "vent": (0.45, 0.45, 0.48), "hatch": (0.85, 0.20, 0.15),
    "casing": (0.62, 0.42, 0.34), "burner": (0.15, 0.40, 0.95), "coilsh": (0.85, 0.12, 0.08),
    "coilev": (0.95, 0.45, 0.08), "coileco": (0.95, 0.78, 0.15), "fan": (0.10, 0.55, 0.60),
    "airduct": (0.55, 0.75, 0.85), "flue": (0.40, 0.32, 0.30), "vaporiser": (0.45, 0.75, 0.30),
    "grille": (0.12, 0.12, 0.13), "divider": (0.45, 0.08, 0.08), "relpanel": (0.95, 0.50, 0.05),
    "relhatch": (0.95, 0.50, 0.05), "gas": (0.95, 0.85, 0.10),
    "hoop": (0.82, 0.18, 0.18), "headrest": (0.82, 0.18, 0.18), "breathair": (0.85, 0.10, 0.10),
    "guide": (0.82, 0.18, 0.18), "sensor": (0.20, 0.65, 0.35), "autostop": (0.20, 0.65, 0.35),
    "protect": (0.40, 0.50, 0.65), "recorder": (0.95, 0.45, 0.05), "burst": (0.55, 0.12, 0.10),
    "yawdamp": (0.60, 0.20, 0.75),
}
# metallic factor per class (everything else is non-metallic)
METALLIC = {"buffers": 0.9, "bogie": 0.9, "chassis": 0.9, "driveline": 0.9, "gearbox": 0.9, "clutch": 0.9,
            "spring": 0.5, "damper": 0.7, "calliper": 0.3}


def classify(name: str) -> str:
    n = name.lower()
    if n.startswith("shell"):
        return "shell"
    if n.startswith("glazing"):
        return "glass"
    if n.startswith("rail"):
        return "rail"
    if n.startswith("buf"):
        return "buffers"
    if n.startswith(("pspring", "sec_")):
        return "spring"
    if n.startswith(("pdamp", "damper")):
        return "damper"
    if n.startswith(("yawdamp", "yawrod", "yaweye")):
        return "yawdamp"
    if n.startswith("yawbrk"):
        return "chassis"
    if n.startswith("yawlug"):
        return "bogie"
    if n.startswith("calliper"):
        return "calliper"
    if n.startswith("coupler"):
        return "bogie"                                  # dark steel draw hook
    for key in ("boiler", "tank", "ballast", "turbine", "gearbox", "clutch", "lpg", "cab", "crew", "crush",
                "bulkhead", "firesys", "chute", "vent", "hatch", "casing", "burner", "coilsh", "coilev", "coileco",
                "fan", "airduct", "flue", "vaporiser", "grille", "divider", "relpanel", "relhatch", "gas",
                "hoop", "headrest", "breathair", "guide", "sensor", "autostop", "protect", "recorder", "burst"):
        if n.startswith(key):
            return key
    if n.startswith(("headstock", "step", "deck", "girder", "rung")):
        return "chassis"
    if n.startswith(("shaft", "fd", "cardan")):
        return "driveline"
    if n.startswith("skirt"):
        return "skirt"
    if n.startswith("wheel") or "disc" in n:
        return "wheel"
    return "bogie" if any(k in n for k in ("bogie", "axle", "sec", "pri", "frame", "bolster", "link")) else "equip"


def build_materials(mode_alpha: float):
    mats = {}
    mats["shell"], _ = principled("Steam170_shell_paint", srgb_to_linear((0.80, 0.82, 0.85)), metallic=0.0,
                                  rough=0.28, coat=1.0)
    # Dark and faint on purpose: a bright ghost shell veils the interior (4 surface layers in the line of sight).
    mats["shell_x"], _ = principled("Steam170_shell_xray", srgb_to_linear((0.10, 0.12, 0.16)), rough=0.2,
                                    alpha=mode_alpha)
    mats["glass"], _ = principled("Steam170_glass", srgb_to_linear((0.04, 0.06, 0.10)), rough=0.05, alpha=0.85)
    mats["rail"], _ = principled("Steam170_rail_steel", srgb_to_linear((0.55, 0.55, 0.57)), metallic=1.0, rough=0.35)
    mats["wheel"], _ = principled("Steam170_wheel_steel", srgb_to_linear((0.30, 0.30, 0.32)), metallic=1.0, rough=0.4)
    for key, rgb in PALETTE.items():
        metal = METALLIC.get(key, 0.0)
        rough = 0.35 if metal else 0.55
        mats[key], _ = principled(f"Steam170_{key}", srgb_to_linear(rgb), metallic=metal, rough=rough)
    return mats


# --------------------------------------------------------------------------- scene
def reset_if_background():
    if bpy.app.background:
        bpy.ops.wm.read_factory_settings(use_empty=True)


def new_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def import_assembly(glb, col):
    before = {o.name for o in bpy.data.objects}
    bpy.ops.import_scene.gltf(filepath=glb)
    imported = [o for o in bpy.data.objects if o.name not in before]
    roots = [o for o in imported if o.parent is None]
    for o in imported:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    for r in roots:
        r.scale = (0.001, 0.001, 0.001)
    bpy.context.view_layer.update()
    return [o for o in imported if o.type == "MESH"]


def smooth_by_angle(obj, angle_deg):
    """Smooth shading with sharp edges wherever the two faces differ by more than angle_deg."""
    import bmesh
    lim = math.radians(angle_deg)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) >= lim)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(obj.data)
    bm.free()


def world_bounds(objs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return lo, hi


def add_ground(col):
    """Sleepers and ballast bed under the reference rails (railhead z = 0, rail foot z = -0.15)."""
    ground_mat, _ = principled("Steam170_ballast_bed", srgb_to_linear((0.30, 0.29, 0.28)), rough=0.95)
    sleeper_mat, _ = principled("Steam170_sleeper", srgb_to_linear((0.42, 0.40, 0.38)), rough=0.8)
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, -0.30))
    g = bpy.context.active_object
    g.name = "ground_bed"
    g.scale = (60.0, 14.0, 1.0)
    g.data.materials.append(ground_mat)
    sleepers = []
    for i in range(-22, 23):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(i * 0.6, 0, -0.225))
        s = bpy.context.active_object
        s.name = f"sleeper_{i:+03d}"
        s.scale = (0.26, 2.6, 0.15)
        s.data.materials.append(sleeper_mat)
        sleepers.append(s)
    for o in [g] + sleepers:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)


def setup_world_and_light():
    scn = bpy.context.scene
    w = bpy.data.worlds.new("Steam170_sky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = math.radians(38)
    sky.sun_rotation = math.radians(215)
    sky.sun_size = math.radians(1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scn.world = w
    # The Nishita sky carries its own calibrated sun disc; a separate sun lamp would double the light.


def setup_render(o):
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = o["samples"]
    scn.cycles.use_denoising = True
    scn.cycles.max_bounces = 6
    scn.render.resolution_x = int(1600 * o["scale"])
    scn.render.resolution_y = int(900 * o["scale"])
    scn.render.resolution_percentage = 100
    scn.render.film_transparent = False
    scn.render.image_settings.file_format = "PNG"
    scn.render.use_stamp_filename = False             # keep the local .blend path out of the PNG metadata
    for t in ("AgX", "Filmic", "Standard"):          # newest tone mapper the build offers
        try:
            scn.view_settings.view_transform = t
            break
        except TypeError:
            continue
    scn.view_settings.look = "None"
    scn.view_settings.exposure = o["exposure"]
    print("Steam170 view transform:", scn.view_settings.view_transform)


def make_camera(name, loc, target, lens=40.0, ortho=None):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.clip_start, cam.clip_end = 0.05, 200.0
    if ortho:
        cam.type = "ORTHO"
        cam.ortho_scale = ortho
    co = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return co


# --------------------------------------------------------------------------- main
def main():
    o = parse_args()
    if not os.path.isfile(o["glb"]):
        raise SystemExit(f"missing {o['glb']} (run steam170_cad.py in a CadQuery environment first)")
    reset_if_background()
    col = new_collection("Steam170_PWR_scene")
    parts = import_assembly(o["glb"], col)
    lo, hi = world_bounds(parts)
    dims = hi - lo
    vlo, vhi = world_bounds([p for p in parts if not p.name.startswith("rail")])
    veh = vhi - vlo
    print(f"Steam170 imported {len(parts)} parts; bounds x {lo.x:.3f}..{hi.x:.3f} y {lo.y:.3f}..{hi.y:.3f} "
          f"z {lo.z:.3f}..{hi.z:.3f} m (incl. reference rails); extents {dims.x:.2f} x {dims.y:.2f} x {dims.z:.2f} m; "
          f"vehicle alone {veh.x:.2f} x {veh.y:.2f} x {veh.z:.2f} m")
    if not (12.0 < veh.x < 13.8 and 2.1 < veh.y < 2.5 and 1.9 < veh.z < 2.4):    # 12.9 m with the end caps on
        raise SystemExit("unexpected extents: check the units/axes of the glTF import")

    mats = build_materials(mode_alpha=0.12)
    counts = {}
    for p in parts:
        kind = classify(p.name)
        counts[kind] = counts.get(kind, 0) + 1
        mat = mats.get(kind, mats["equip"])
        p.data.materials.clear()
        p.data.materials.append(mat)
        p["steam170_kind"] = kind
    print("Steam170 material groups:", dict(sorted(counts.items())))
    skin = [p for p in parts if p["steam170_kind"] in ("shell", "glass", "hatch", "grille")
            or p.name.startswith(("skirt_casing", "skirt_endcap"))]       # the casing's skirts and end caps are skin too
    cab_box = [p for p in parts if p["steam170_kind"] == "cab"]       # survival-cell envelope round the crew's legs
    casing = [p for p in parts if p["steam170_kind"] == "casing"]     # boiler casing walls
    # parts wholly on the near side of the centreline: hidden in the section views so the far side shows
    # (-0.005, not -0.01: the near boiler casing ends exactly 10 mm from the centreline)
    near_side = {p.name for p in parts if world_bounds([p])[1].y < -0.005}
    for p in parts:                                   # smooth shading, creases kept above 40 degrees
        if p["steam170_kind"] not in ("shell", "glass", "hatch", "rail"):
            smooth_by_angle(p, 40.0)

    add_ground(col)
    setup_world_and_light()
    setup_render(o)

    cams = {
        "hero":        make_camera("cam_hero", (11.8, -12.9, 3.8), (0.0, 0.0, 1.0), lens=36),
        "xray_side":   make_camera("cam_xray_side", (0.0, -20.0, 1.05), (0.0, 0.0, 1.05), ortho=14.0),
        "plan":        make_camera("cam_plan", (0.0, 0.0, 20.0), (0.0, 0.0, 0.0), ortho=14.0),
        "cab":         make_camera("cam_cab", (9.6, -5.8, 2.6), (3.7, 0.0, 1.2), lens=50),
        "cab_section": make_camera("cam_cab_section", (3.0, -20.0, 1.45), (3.0, 0.0, 1.45), ortho=3.8),
        "boiler_section": make_camera("cam_boiler_section", (-0.35, -20.0, 1.30), (-0.35, 0.0, 1.30), ortho=4.4),
        "bogie":       make_camera("cam_bogie", (2.8, -20.0, 0.52), (2.8, 0.0, 0.52), ortho=3.8),
    }

    if o["blend"]:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o["blend"]), compress=True)
        print("Steam170 saved", os.path.abspath(o["blend"]))
    if not o["render"]:
        return

    o["out"] = os.path.abspath(o["out"])             # Blender resolves bare relative render paths against the drive root
    os.makedirs(o["out"], exist_ok=True)
    scn = bpy.context.scene
    for view in o["views"]:
        if view not in cams:
            raise SystemExit(f"unknown view {view}")
        scn.camera = cams[view]
        xray = view in ("xray_side", "cab_section", "boiler_section")
        hide_shell = view in ("plan", "boiler_section")
        for p in parts:                               # sections cut away the near side (and the far casing's near wall)
            p.hide_render = ((view in ("cab_section", "boiler_section") and p.name in near_side)
                             # with the burner lining on that wall, and the roof strips beside the blow-out panels,
                             # so that the flame spaces are open and the panels show
                             or (view == "boiler_section" and p.name.startswith(
                                 ("casing_side_in_P", "burner_R_in_P", "burner_F_in_P",
                                  "casing_roof_R_edge_in_P", "casing_roof_F_edge_in_P")))
                             # the side view cuts away the near casing's outer wall, its burner lining and the air
                             # duct to show inside
                             or (view == "xray_side" and p.name.startswith(
                                 ("casing_side_out_N", "burner_R_out_N", "burner_F_out_N", "airduct_N")))
                             # from above, the blow-out panels and their hatches would cover the burners
                             or (view == "plan" and p.name.startswith(("relpanel", "relhatch")))
                             # the bogie close-up has no body, no skirts, nothing above the floor and nothing that stops
                             # short of this bogie's wheels (they start at x = 1.24 m)
                             or (view == "bogie" and (p in skin or p["steam170_kind"] in ("skirt", "cab")
                                                      or world_bounds([p])[1].x < 1.24
                                                      or (world_bounds([p])[0].z > 0.97
                                                          and not p.name.startswith("deck")))))
        for p in skin + cab_box:                      # shell, glazing, escape hatch, grilles and cab envelope
            kind = p["steam170_kind"]
            p.data.materials.clear()
            p.data.materials.append(mats["shell_x"] if xray else mats[kind])
            if kind != "cab":
                p.hide_render = p.hide_render or hide_shell
        for p in casing:                              # see-through from above, where the burners and banks should show
            p.data.materials.clear()
            p.data.materials.append(mats["shell_x"] if view == "plan" else mats["casing"])
        scn.render.resolution_x = int((1920 if view in ("xray_side", "plan") else 1600) * o["scale"])
        scn.render.resolution_y = int((720 if view in ("xray_side", "plan") else 900) * o["scale"])
        if view == "plan":
            scn.render.resolution_y = int(520 * o["scale"])
        if view == "bogie":
            scn.render.resolution_y = int(720 * o["scale"])
        path = os.path.join(o["out"], f"Steam170_PWR_{view}.png")
        scn.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("Steam170 rendered", path)


if __name__ == "__main__":
    main()
