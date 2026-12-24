"""
casing_renders.py  --  Steam 170-PWR: pictures of the casing study, with the same cameras for every shape.

    blender -b --factory-startup --python casing_renders.py -- --geometry GEOMETRY --out renders/casing

GEOMETRY is the folder written by casing_geometry.py.  The casing shapes and the earlier wedge-nose shell
("current") all come from there; Steam170_PWR_assembly.glb (steam170_cad.py) is the finished casing and is
rendered by steam170_blender.py.  Scene, materials and light are steam170_blender.py's.
"""
from __future__ import annotations

import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import steam170_blender as sb  # noqa: E402

VIEWS = {  # name: (location, target, lens, orthographic width, width px, height px)
    "hero": ((11.8, -12.9, 3.8), (0.0, 0.0, 1.0), 36, None, 1600, 900),
    "side": ((0.0, -20.0, 1.0), (0.0, 0.0, 1.0), 50, 14.0, 1920, 520),
    "nose": ((9.2, -5.4, 2.3), (4.4, 0.0, 0.9), 46, None, 1600, 900),
    "rear": ((-12.6, -8.8, 4.0), (-0.9, 0.0, 0.9), 40, None, 1600, 900),
}


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = dict(geometry=None, out=os.path.join(HERE, "renders", "casing"), samples="48", scale="1.0",
             shots="casing_covered:hero,casing_covered:side,casing_covered:rear,casing_covered:nose,"
                   "casing_covered:nose:open,casing:nose,current:side")
    for i in range(0, len(argv), 2):
        o[argv[i][2:]] = argv[i + 1]
    if not o["geometry"]:
        raise SystemExit("--geometry FOLDER is required")
    return o


def scene_for(variant, o):
    sb.reset_if_background()
    col = sb.new_collection("Steam170_PWR_casing")
    glb = os.path.join(o["geometry"], f"Steam170_PWR_{variant}.glb")
    parts = sb.import_assembly(glb, col)
    mats = sb.build_materials(mode_alpha=0.12)
    for p in parts:
        kind = sb.classify(p.name)
        p.data.materials.clear()
        p.data.materials.append(mats.get(kind, mats["equip"]))
        if p.name.startswith("shell_casing"):
            sb.smooth_by_angle(p, 30.0)
        elif kind not in ("shell", "glass", "hatch", "rail"):
            sb.smooth_by_angle(p, 40.0)
    sb.add_ground(col)
    sb.setup_world_and_light()
    sb.setup_render(dict(samples=int(o["samples"]), scale=float(o["scale"]), exposure=-4.0))


def main():
    o = args()
    out = os.path.abspath(o["out"])
    os.makedirs(out, exist_ok=True)
    loaded = None
    for shot in o["shots"].split(","):
        variant, view, *flag = shot.split(":")          # variant:view or variant:view:open (end caps off)
        if variant != loaded:
            scene_for(variant, o)
            loaded = variant
        for ob in bpy.data.objects:
            if ob.name.startswith("skirt_endcap") or ob.name == "chute_door":
                ob.hide_render = ob.hide_viewport = bool(flag)
        loc, target, lens, ortho, width, height = VIEWS[view]
        scn = bpy.context.scene
        scn.camera = sb.make_camera(f"cam_{view}", loc, target, lens=lens, ortho=ortho)
        scn.render.resolution_x = int(width * float(o["scale"]))
        scn.render.resolution_y = int(height * float(o["scale"]))
        scn.render.filepath = os.path.join(out, f"Steam170_PWR_{variant}_{view}{'_open' if flag else ''}.png")
        bpy.ops.render.render(write_still=True)
        print("Steam170 rendered", scn.render.filepath, flush=True)


if __name__ == "__main__":
    main()
