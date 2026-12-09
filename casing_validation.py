"""
casing_validation.py  --  Steam 170-PWR: the casing study's airflow set-up tried on a shape with a measured drag

    python casing_validation.py --work RUNS                  (needs OpenFOAM, as casing_cfd.py)
    python casing_validation.py --work RUNS --report-only --picture renders/casing/Steam170_PWR_test_shape_flow.png

RUNS must have no spaces in its path.  The Ahmed body is a standard car-like test shape (Ahmed, Ramm and
Faltin, SAE 840300, 1984).  Here it is scaled up to the casing's frontal area and run through casing_cfd.py
with the same speed, cell sizes, layers, turbulence model, wall treatment and moving ground as the casing.
Each rear slant angle is run twice:
  same     with ordinary air, so the cells next to the surface are as coarse as they were on the casing;
  matched  with the air made thicker, so that the flow has the wind tunnel's Reynolds number.
Differences from the wind tunnel that remain: its ground did not move, and the cells here are the casing's.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os

import casing_cfd as cfd

L, W, H, CLEAR = 1.044, 0.389, 0.288, 0.050        # m, the wind-tunnel model: length, width, height, ground gap
RADIUS, SLANT = 0.100, 0.222                        # front edge radius; length of the sloping rear face
STILT_D, STILT_X, STILT_Y = 0.030, (0.202, 0.672), 0.1635       # the four legs, from the front and centre line
AREA = W * H                                        # reference area of the measured drag coefficients
RE_TUNNEL = 4.29e6                                  # Ahmed's test: 60 m/s, on the body length
MEASURED = {25: 0.285, 35: 0.260}                   # Ahmed's figures, legs included (sources in CASING.md)
CASING_AREA = 4.265                                 # frontal area of the covered casing, m2
SCALE = math.sqrt(CASING_AREA / AREA)
AIR_NU = cfd.NU
MODES = ("same", "matched")


# --------------------------------------------------------------------------- the shape
def body_triangles(angle):
    """The body in wind-tunnel metres, x measured back from the front, z up from the ground."""
    a = math.radians(angle)
    x_slant = L - SLANT * math.cos(a)
    xs = sorted({RADIUS * (1.0 - math.cos(0.5 * math.pi * i / 12)) for i in range(13)} | {x_slant, L})
    loops = []
    for x in xs:
        inset = RADIUS - math.sqrt(max(RADIUS ** 2 - (RADIUS - x) ** 2, 0.0)) if x < RADIUS else 0.0
        top = CLEAR + H - inset - max(0.0, x - x_slant) * math.tan(a)
        half = 0.5 * W - inset
        loops.append([(x, -half, CLEAR + inset), (x, half, CLEAR + inset), (x, half, top), (x, -half, top)])
    tris = []

    def quad(p, q, r, s):
        tris.extend([(p, q, r), (p, r, s)])

    for near, far in zip(loops, loops[1:]):
        for i in range(4):
            quad(near[i], near[(i + 1) % 4], far[(i + 1) % 4], far[i])
    quad(*loops[0])
    quad(*loops[-1])
    return tris


def cylinder(cx, cy, z0, z1, d, n=32):
    ring = [(cx + 0.5 * d * math.cos(2 * math.pi * i / n), cy + 0.5 * d * math.sin(2 * math.pi * i / n))
            for i in range(n)]
    tris = []
    for i in range(n):
        (x0, y0), (x1, y1) = ring[i], ring[(i + 1) % n]
        tris += [((x0, y0, z0), (x1, y1, z0), (x1, y1, z1)), ((x0, y0, z0), (x1, y1, z1), (x0, y0, z1)),
                 ((cx, cy, z0), (x1, y1, z0), (x0, y0, z0)), ((cx, cy, z1), (x0, y0, z1), (x1, y1, z1))]
    return tris


def to_run(p):
    """Wind-tunnel point to the casing runs' frame: scaled up, nose towards +x, ground at cfd.GROUND_Z."""
    return (SCALE * (0.5 * L - p[0]), SCALE * p[1], cfd.GROUND_Z + SCALE * p[2])


def facing_out(piece):
    """Scale one convex piece into the run's frame and wind every triangle outwards."""
    tris = [tuple(to_run(p) for p in t) for t in piece]
    centre = [sum(p[i] for t in tris for p in t) / (3 * len(tris)) for i in range(3)]
    out = []
    for a, b, c in tris:
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if sum(n[i] * ((a[i] + b[i] + c[i]) / 3 - centre[i]) for i in range(3)) < 0:
            b, c, n = c, b, tuple(-k for k in n)
        size = math.sqrt(sum(k * k for k in n))
        if size > 1e-12:
            out.append((tuple(k / size for k in n), a, b, c))
    return out


def write_stl(path, name, facets):
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(f"solid {name}\n")
        for n, *pts in facets:
            f.write("facet normal %.6e %.6e %.6e\nouter loop\n" % n)
            f.write("".join("vertex %.6e %.6e %.6e\n" % p for p in pts))
            f.write("endloop\nendfacet\n")
        f.write(f"endsolid {name}\n")


def write_shape(folder, angle):
    """The STL files and case_info.json that casing_cfd.py reads.  The legs go in as 'underframe'."""
    os.makedirs(folder, exist_ok=True)
    write_stl(os.path.join(folder, "body.stl"), "body", facing_out(body_triangles(angle)))
    legs = []
    for x in STILT_X:
        for y in (-STILT_Y, STILT_Y):
            legs += facing_out(cylinder(x, y, -0.004, CLEAR + 0.005, STILT_D))
    write_stl(os.path.join(folder, "underframe.stl"), "underframe", legs)
    info = dict(variant=f"ahmed{angle}", x_tail=-0.5 * L * SCALE, x_nose=0.5 * L * SCALE, length_m=L * SCALE,
                frontal_area_m2=round(AREA * SCALE ** 2, 3), wheelsets={}, wheel_radius=0.46)
    with open(os.path.join(folder, "case_info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=1)


# --------------------------------------------------------------------------- running and reporting
def y_plus(case):
    """Average y+ on the body at the last step, or None."""
    for path in sorted(glob.glob(os.path.join(case, "postProcessing", "yPlus", "*", "yPlus.dat"))):
        with open(path, encoding="utf-8") as f:
            rows = [line.split() for line in f if not line.startswith("#")]
        values = [float(r[4]) for r in rows if len(r) > 4 and r[1] == "body"]
        if values:
            return values[-1]
    return None


def report(work):
    area = AREA * SCALE ** 2
    print(f"\nAhmed body scaled x{SCALE:.2f} to {area:.2f} m2; casing_cfd.py settings.  Cd on the body's frontal area.")
    print(f"{'run':<22}{'cells':>9}{'y+':>7}{'Cd body':>9}{'with legs':>11}{'measured':>10}{'error':>8}"
          "   (error: with legs against measured)")
    for angle, measured in MEASURED.items():
        for mode in MODES:
            case = os.path.join(work, f"ahmed{angle}_{mode}")
            path = os.path.join(case, "results.json")
            if not os.path.exists(path):
                print(f"{angle} deg, {mode:<14} not run")
                continue
            with open(path, encoding="utf-8") as f:
                r = json.load(f)
            body, total = r["body"]["cda"] / area, r["total"]["cda"] / area
            print(f"{f'{angle} deg, {mode}':<22}{r['mesh']['cells']:>9,}{y_plus(case) or 0:>7.0f}{body:>9.3f}"
                  f"{total:>11.3f}{measured:>10.3f}{(total / measured - 1) * 100:>+7.0f}%")


def picture(work, path):
    """The air down the middle of the test shape, drawn like the casing's slices.  Needs matplotlib and scipy."""
    import casing_charts as charts
    plt = charts.plt
    cmap, norm = charts.speed_colours()
    fig, axes = plt.subplots(len(MEASURED), 1, figsize=(10.0, 2.25 * len(MEASURED) + 0.7), dpi=160, sharex=True)
    for ax, (angle, measured) in zip(axes, MEASURED.items()):
        run = os.path.join(work, f"ahmed{angle}_same")
        x, z, speed = charts.read_cut(run, "centre")
        near = (x > -13) & (x < 8) & (z < 4.5)
        x, z, speed = x[near], z[near], speed[near]
        ax.set_facecolor("#3a3a3a")
        mesh = ax.tripcolor(charts.triangulate(x, z, reach=3.5), speed, shading="gouraud", cmap=cmap, norm=norm, rasterized=True)
        simulated = charts.load(run)["total"]["cda"] / (AREA * SCALE ** 2)
        ax.set_title(f"Test shape, tail sloped {angle}°  ·  wind tunnel Cd {measured:.3f}, simulated {simulated:.2f}",
                     loc="left", fontsize=11)
        ax.set_xlim(-10.0, 6.0)
        ax.set_ylim(-0.17, 3.0)
        ax.set_aspect("equal")
        ax.set_yticks([])
        ax.tick_params(length=0)
        for spine in ax.spines.values():
            spine.set_visible(False)
    axes[-1].set_xlabel("distance from the middle of the shape (m, scaled up); it is travelling to the right")
    bar = fig.colorbar(mesh, ax=axes, orientation="horizontal", fraction=0.06, pad=0.14, ticks=[0.2, 0.5, 1.0, 1.3])
    bar.set_label("air speed past the shape ÷ its speed  (1.0 = undisturbed; blue = air dragged along)")
    bar.outline.set_visible(False)
    fig.savefig(path, facecolor="white", bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)
    print("picture written to", path)


def main(argv=None):
    ap = argparse.ArgumentParser(description="airflow set-up tried on the Ahmed body")
    ap.add_argument("--work", required=True, help="folder for the runs, no spaces in the path")
    ap.add_argument("--layers", type=int, default=5)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--picture", metavar="PNG", help="also draw the airflow down the middle of the shape")
    a = ap.parse_args(argv)
    work = os.path.abspath(a.work)
    if not a.report_only:
        for angle in MEASURED:
            shape = os.path.join(work, f"stl_{angle}")
            write_shape(shape, angle)
            for mode in MODES:
                case = os.path.join(work, f"ahmed{angle}_{mode}")
                if os.path.exists(os.path.join(case, "results.json")):
                    continue
                cfd.NU = AIR_NU if mode == "same" else cfd.U_INF * L * SCALE / RE_TUNNEL
                print(f"\n=== {angle} deg, {mode} (nu {cfd.NU:.3g} m2/s)", flush=True)
                cfd.main(["--stl", shape, "--work", case, "--layers", str(a.layers), "--procs", str(a.procs)])
    report(work)
    if a.picture:
        picture(work, a.picture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
