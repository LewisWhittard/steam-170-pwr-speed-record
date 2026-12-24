"""
steam30_cfd.py  --  Steam 30-PWR (Power-to-Weight Ratio): one airflow run round the small wedge car (OpenFOAM)

Preliminary open-source concept study.  A rough, coarse-mesh run, made to replace a guessed drag figure.

    python steam30_cfd.py --work RUN_FOLDER       run it (about half an hour; gives up after --limit minutes)
    python steam30_cfd.py --picture-only          redraw the picture from the saved slice, no OpenFOAM

RUN_FOLDER must not exist yet and its path must have no spaces (OpenFOAM on Windows).  Needs OpenFOAM, found as
steam30_openfoam.py finds it, and numpy and Pillow for the picture.

Set-up: half the car against a symmetry plane, the sizing script's top speed (35 mph) in still air, ground 38 mm
below the rail head and short rails moving with the air, turning wheels, steady RANS with the k-omega SST model and
wall functions.  The shape is the drawn wedge: side, nose and tail sheets with the underside open below the chassis
plate, wheels, axles, bearing blocks, countershaft and rail guards.  Left out: belts, brake discs, aerial, flue stub,
painted details, sleepers, the engine's exhaust and the burner's air.  The sheets are 8 mm thick for meshing (1 mm
on the car).
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import steam30_openfoam as F    # noqa: E402   finds OpenFOAM, writes case files, reads forces
import steam30_sizing as size   # noqa: E402

U = size.RUN_MPH * size.MPH     # m/s
MM = 0.001
GROUND_Z = -0.038               # m: the ground below the rail head
SKIN = 8.0                      # mm: thickness of the sheets as meshed
LENGTH = 0.76                   # m
DOMAIN = (-4.40, 2.00, 0.0, 1.28, GROUND_Z, GROUND_Z + 1.28)
# surface refinement levels (min, max) on a base cell of --base metres: level 4 is 5 mm on the default base
SURFACES = {"body": (4, 5), "wheelF": (5, 5), "wheelR": (5, 5), "axles": (4, 4), "frame": (4, 4), "rails": (3, 4)}
# boxes of finer cells, m: low corner, high corner, level
BOXES = {"near": ((-0.55, -0.05, -0.05), (0.50, 0.22, 0.34), 3),
         "under": ((-0.42, -0.05, -0.05), (0.42, 0.135, 0.10), 4),
         "wake1": ((-1.20, -0.05, -0.05), (-0.55, 0.22, 0.34), 3),
         "wake2": ((-2.60, -0.05, -0.05), (-1.20, 0.32, 0.46), 2)}
GROUPS = {"total": ["body", "wheelF", "wheelR", "axles", "frame"], "body": ["body"],
          "wheels_and_axles": ["wheelF", "wheelR", "axles"], "frame": ["frame"]}


# --------------------------------------------------------------------------- the shape, as closed triangle surfaces
def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(a):
    n = math.sqrt(dot(a, a))
    return (a[0] / n, a[1] / n, a[2] / n)


def fan(points):
    """Triangles of a flat convex polygon."""
    return [(points[0], points[i], points[i + 1]) for i in range(1, len(points) - 1)]


def prism(outline, y0, y1):
    """A convex (x, z) outline pushed from y0 to y1."""
    a = [(x, y0, z) for x, z in outline]
    b = [(x, y1, z) for x, z in outline]
    tris = fan(a) + fan(b)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        tris += fan([a[i], a[j], b[j], b[i]])
    return tris


def box(x0, x1, y0, y1, z0, z1):
    return prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1)


def revolve(profile, x, z, n=72):
    """A solid of revolution about an axle along y.  profile: (y, radius), starting and ending on the axis."""
    def at(y, r, i):
        a = 2.0 * math.pi * (i % n) / n
        return (x + r * math.cos(a), y, z + r * math.sin(a))

    tris = []
    for (y0, r0), (y1, r1) in zip(profile, profile[1:]):
        for i in range(n):
            a, b, c, d = at(y0, r0, i), at(y0, r0, i + 1), at(y1, r1, i + 1), at(y1, r1, i)
            if r0 == 0:
                tris.append((a, c, d))
            elif r1 == 0:
                tris.append((a, b, c))
            else:
                tris += [(a, b, c), (a, c, d)]
    return tris


def rod(p0, p1, r, n=24):
    """A capped round rod from p0 to p1."""
    u = unit(sub(p1, p0))
    e1 = unit(cross(u, (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (1.0, 0.0, 0.0)))
    e2 = cross(u, e1)

    def ring(p):
        return [tuple(p[k] + r * (math.cos(2 * math.pi * i / n) * e1[k] + math.sin(2 * math.pi * i / n) * e2[k])
                      for k in range(3)) for i in range(n)]

    a, b = ring(p0), ring(p1)
    tris = fan(a) + fan(b)
    for i in range(n):
        j = (i + 1) % n
        tris += fan([a[i], a[j], b[j], b[i]])
    return tris


def cavity_outline():
    """The open space under the chassis plate, inside the sheets, as an (x, z) outline."""
    nose, lip, slope = size.BODY[0], size.BODY[1], size.BODY[2]
    tail = size.BODY[4][0]
    x_in = nose[0] - SKIN
    x_top = x_in + (slope[0] - lip[0]) * (size.DECK_Z - lip[1]) / (slope[1] - lip[1])
    return [(x_in, nose[1]), (x_in, lip[1]), (x_top, size.DECK_Z), (tail + SKIN, size.DECK_Z), (tail + SKIN, nose[1])]


def shell():
    """The body: the side outline pushed across the car, open underneath below the chassis plate."""
    w, inside = size.BODY_HALF_W, size.BODY_HALF_W - SKIN
    outer, cavity = size.BODY, cavity_outline()
    tris = []
    for outline, half in ((outer, w), (cavity, inside)):
        for y in (-half, half):
            tris += fan([(x, y, z) for x, z in outline])
        for (x0, z0), (x1, z1) in zip(outline[:-1], outline[1:]):      # every edge but the bottom one
            tris += fan([(x0, -half, z0), (x1, -half, z1), (x1, half, z1), (x0, half, z0)])
    low = outer[0][1]
    out_c = [(outer[0][0], -w), (outer[0][0], w), (outer[-1][0], w), (outer[-1][0], -w)]
    in_c = [(cavity[0][0], -inside), (cavity[0][0], inside), (cavity[-1][0], inside), (cavity[-1][0], -inside)]
    for k in range(4):                                                 # the bottom rim of the sheets
        m = (k + 1) % 4
        tris += fan([(*out_c[k], low), (*out_c[m], low), (*in_c[m], low), (*in_c[k], low)])
    return tris


def shapes():
    """{patch name: closed surfaces}, mm.  Wheels and guards on the +y side only: the rest is the mirror image."""
    za, inner = size.AXLE_Z, size.BACK_TO_BACK / 2
    flange, face, r = inner + size.FLANGE_W, inner + size.TREAD_W, size.WHEEL_D / 2
    wheel = [(inner, 0), (inner, r + size.FLANGE_H), (flange, r + size.FLANGE_H), (flange, r), (face, r), (face, 0)]
    cx, cz = size.COUNTERSHAFT
    g = size.GAUGE / 2
    axles = (size.X_FRONT, size.X_REAR)
    frame = [box(x - 16, x + 16, 63, 77, 42, 78) for x in axles]                    # bearing blocks
    frame += [rod((cx, -20, cz), (cx, 57, cz), 6),                                  # countershaft
              rod((cx, 45, cz), (cx, 55, cz), size.R_COUNTER_IN)]                   # and its big pulley
    for x in (262, -302):                                                           # rail guards, as drawn
        frame += [rod((x, 74, 87), (x, 98, 15), 3.5), box(x - 6, x + 6, 86, 111, 7, 15)]
    return {"body": [shell()],
            "wheelF": [revolve(wheel, size.X_FRONT, za)],
            "wheelR": [revolve(wheel, size.X_REAR, za)],
            "axles": [rod((x, -20, za), (x, 100, za), size.AXLE_D / 2) for x in axles],
            "frame": frame,
            "rails": [box(DOMAIN[0] / MM - 100, DOMAIN[1] / MM + 100, g, g + 12.7, -19, 0.5)]}


def closed(tris):
    """The same triangles, all facing outwards.  Stops if the surface has a hole in it."""
    pts = [[tuple(round(v, 4) for v in p) for p in t] for t in tris]
    edges = {}
    for i, t in enumerate(pts):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edges.setdefault(frozenset((t[a], t[b])), []).append(i)
    assert all(len(v) == 2 for v in edges.values()), "a surface is not closed"
    keep = {0: True}                                                   # True: this triangle's order stays
    todo = [0]
    while todo:
        i = todo.pop()
        ti = pts[i] if keep[i] else pts[i][::-1]
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edge = (ti[a], ti[b])
            j = next(k for k in edges[frozenset(edge)] if k != i)
            if j not in keep:
                keep[j] = not any((pts[j][c], pts[j][d]) == edge for c, d in ((0, 1), (1, 2), (2, 0)))
                todo.append(j)
    assert len(keep) == len(tris), "a surface is in separate pieces"
    out = [t if keep[i] else t[::-1] for i, t in enumerate(tris)]
    if sum(dot(a, cross(b, c)) for a, b, c in out) < 0:
        out = [t[::-1] for t in out]
    return out


def write_stl(path, name, solids):
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(f"solid {name}\n")
        for tris in solids:
            for a, b, c in closed(tris):
                n = unit(cross(sub(b, a), sub(c, a)))
                f.write(f"facet normal {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}\n outer loop\n")
                for p in (a, b, c):
                    f.write(f"  vertex {p[0] * MM:.7f} {p[1] * MM:.7f} {p[2] * MM:.7f}\n")
                f.write(" endloop\nendfacet\n")
        f.write(f"endsolid {name}\n")


# --------------------------------------------------------------------------- case files
def make_case(case, iters, procs, base):
    x0, x1, y0, y1, z0, z1 = DOMAIN
    cells = (round((x1 - x0) / base), round((y1 - y0) / base), round((z1 - z0) / base))
    names = list(SURFACES)
    os.makedirs(os.path.join(case, "constant", "triSurface"))
    os.makedirs(os.path.join(case, "logs"))
    for name, solids in shapes().items():
        write_stl(os.path.join(case, "constant", "triSurface", f"{name}.stl"), name, solids)

    verts = [F.vec(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    F.write(case, "system/blockMeshDict", F.foam("dictionary", "blockMeshDict", f"""
vertices ( {' '.join(verts)} );
blocks ( hex (0 1 2 3 4 5 6 7) {F.vec(*cells)} simpleGrading (1 1 1) );
boundary
(
    inlet    {{ type patch;         faces ((1 2 6 5)); }}
    outlet   {{ type patch;         faces ((0 4 7 3)); }}
    centre   {{ type symmetryPlane; faces ((0 1 5 4)); }}
    side     {{ type patch;         faces ((3 7 6 2)); }}
    ground   {{ type wall;          faces ((0 3 2 1)); }}
    top      {{ type patch;         faces ((4 5 6 7)); }}
);
"""))

    geometry = "".join(f"    {n}.stl {{ type triSurfaceMesh; name {n}; }}\n" for n in names)
    geometry += "".join(f"    {n} {{ type box; min {F.vec(*lo)}; max {F.vec(*hi)}; }}\n"
                        for n, (lo, hi, _) in BOXES.items())
    features = "".join(f'        {{ file "{n}.eMesh"; level {SURFACES[n][1]}; }}\n' for n in names)
    surfaces = "".join(f"        {n} {{ level ({lo} {hi}); patchInfo {{ type wall; }} }}\n"
                       for n, (lo, hi) in SURFACES.items())
    regions = "".join(f"        {n} {{ mode inside; levels ((1E15 {lv})); }}\n" for n, (_, _, lv) in BOXES.items())
    F.write(case, "system/snappyHexMeshDict", F.foam("dictionary", "snappyHexMeshDict", f"""
castellatedMesh true;
snap            true;
addLayers       false;
geometry
{{
{geometry}}}
castellatedMeshControls
{{
    maxLocalCells 1000000;
    maxGlobalCells 2000000;
    minRefinementCells 10;
    maxLoadUnbalance 0.10;
    nCellsBetweenLevels 3;
    features
    (
{features}    );
    refinementSurfaces
    {{
{surfaces}    }}
    resolveFeatureAngle 30;
    refinementRegions
    {{
{regions}    }}
    locationInMesh ({x1 - 0.1234:.4f} 0.5678 0.6789);
    allowFreeStandingZoneFaces true;
}}
snapControls
{{
    nSmoothPatch 3;
    tolerance 2.0;
    nSolveIter 30;
    nRelaxIter 5;
    nFeatureSnapIter 10;
    implicitFeatureSnap false;
    explicitFeatureSnap true;
    multiRegionFeatureSnap false;
}}
addLayersControls
{{
    relativeSizes true;
    layers {{}}
    expansionRatio 1.3;
    finalLayerThickness 0.5;
    minThickness 0.05;
    nGrow 0;
    featureAngle 130;
    slipFeatureAngle 30;
    nRelaxIter 5;
    nSmoothSurfaceNormals 1;
    nSmoothNormals 3;
    nSmoothThickness 10;
    maxFaceThicknessRatio 0.5;
    maxThicknessToMedialRatio 0.3;
    minMedialAxisAngle 90;
    nBufferCellsNoExtrude 0;
    nLayerIter 50;
    nRelaxedIter 20;
}}
meshQualityControls
{{
    #include "meshQualityDict"
    relaxed {{ maxNonOrtho 75; }}
    nSmoothScale 4;
    errorReduction 0.75;
}}
mergeTolerance 1e-6;
"""))
    F.write(case, "system/meshQualityDict", F.foam("dictionary", "meshQualityDict",
                                                   '#includeEtc "caseDicts/meshQualityDict"\nminFaceWeight 0.02;'))
    F.write(case, "system/surfaceFeatureExtractDict", F.foam("dictionary", "surfaceFeatureExtractDict", "".join(
        f"{n}.stl {{ extractionMethod extractFromSurface; includedAngle 150; "
        f"subsetFeatures {{ nonManifoldEdges no; openEdges yes; }} writeObj no; }}\n" for n in names)))
    F.write(case, "system/decomposeParDict", F.foam("dictionary", "decomposeParDict", f"""
numberOfSubdomains {procs};
method hierarchical;
coeffs {{ n ({procs} 1 1); }}
"""))

    functions = "".join(f"""
    forces_{g}
    {{
        type forceCoeffs;
        libs (forces);
        writeControl timeStep;
        writeInterval 1;
        log false;
        patches ({' '.join(p)});
        rho rhoInf;
        rhoInf {F.RHO};
        magUInf {U:.6g};
        liftDir (0 0 1);
        dragDir (-1 0 0);
        CofR (0 0 0);
        pitchAxis (0 1 0);
        lRef 1;
        Aref 1;
    }}
""" for g, p in GROUPS.items())
    cuts = "".join(f"            {n} {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict "
                   f"{{ point (0 {y} 0); normal (0 1 0); }} interpolate true; }}\n"
                   for n, y in (("centre", 0.004), ("wheels", 0.098)))
    functions += f"""
    cuts
    {{
        type surfaces;
        libs (sampling);
        writeControl onEnd;
        surfaceFormat raw;
        fields (U p);
        interpolationScheme cellPoint;
        surfaces
        {{
{cuts}        }}
    }}
    yPlus
    {{
        type yPlus;
        libs (fieldFunctionObjects);
        writeControl onEnd;
    }}
"""
    F.write(case, "system/controlDict", F.foam("dictionary", "controlDict", f"""
application simpleFoam;
startFrom startTime;
startTime 0;
stopAt endTime;
endTime {iters};
deltaT 1;
writeControl timeStep;
writeInterval {iters};
purgeWrite 1;
writeFormat binary;
writePrecision 8;
writeCompression off;
timeFormat general;
timePrecision 6;
runTimeModifiable true;
functions
{{
{functions}}}
"""))
    F.write(case, "system/fvSchemes", F.foam("dictionary", "fvSchemes", """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes
{
    default none;
    div(phi,U) bounded Gauss linearUpwindV grad(U);
    turbulence bounded Gauss upwind;
    div(phi,k) $turbulence;
    div(phi,omega) $turbulence;
    div((nuEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
"""))
    F.write(case, "system/fvSolution", F.foam("dictionary", "fvSolution", """
solvers
{
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.01; }
    Phi { $p; }
    "(U|k|omega)" { solver smoothSolver; smoother GaussSeidel; tolerance 1e-8; relTol 0.1; nSweeps 1; }
}
SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; }
potentialFlow { nNonOrthogonalCorrectors 10; }
relaxationFactors { equations { U 0.9; k 0.7; omega 0.7; } }
cache { grad(U); }
"""))
    F.write(case, "constant/transportProperties", F.foam("dictionary", "transportProperties",
                                                         f"transportModel Newtonian;\nnu {F.NU};"))
    F.write(case, "constant/turbulenceProperties", F.foam(
        "dictionary", "turbulenceProperties",
        "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }"))

    k_in = 1.0e-6 * U ** 2                      # low free-stream turbulence, as in the casing runs
    omega_in = 5.0 * U / LENGTH
    u_in = f"({-U:.6g} 0 0)"
    moving = f"type fixedValue; value uniform {u_in};"
    walls = ["body", "axles", "frame"]
    wheels = {"wheelF": size.X_FRONT, "wheelR": size.X_REAR}
    solid = walls + list(wheels) + ["ground", "rails"]
    spin = U / (size.WHEEL_D / 2 * MM)

    def field(obj, cls, dims, internal, entries):
        body = f"dimensions {dims};\ninternalField uniform {internal};\nboundaryField\n{{\n"
        body += '    #includeEtc "caseDicts/setConstraintTypes"\n'
        body += "".join(f"    {n} {{ {e} }}\n" for n, e in entries)
        F.write(case, f"0.orig/{obj}", F.foam(cls, obj, body + "}\n"))

    field("U", "volVectorField", "[0 1 -1 0 0 0 0]", u_in,
          [("inlet", moving), ("outlet", f"type inletOutlet; inletValue uniform (0 0 0); value uniform {u_in};"),
           ("ground", moving), ("rails", moving), ("side", "type slip;"), ("top", "type slip;")]
          + [(n, "type noSlip;") for n in walls]
          + [(n, f"type rotatingWallVelocity; origin ({x * MM:g} 0 {size.AXLE_Z * MM:g}); axis (0 1 0); "
                 f"omega {spin:.5g}; value uniform (0 0 0);") for n, x in wheels.items()])
    field("p", "volScalarField", "[0 2 -2 0 0 0 0]", "0",
          [("inlet", "type zeroGradient;"), ("outlet", "type fixedValue; value uniform 0;"),
           ("side", "type slip;"), ("top", "type slip;")] + [(n, "type zeroGradient;") for n in solid])
    for obj, dims, value, wall in (("k", "[0 2 -2 0 0 0 0]", k_in, "kqRWallFunction"),
                                   ("omega", "[0 0 -1 0 0 0 0]", omega_in, "omegaWallFunction")):
        field(obj, "volScalarField", dims, f"{value:.5g}",
              [("inlet", f"type fixedValue; value uniform {value:.5g};"),
               ("outlet", f"type inletOutlet; inletValue uniform {value:.5g}; value uniform {value:.5g};"),
               ("side", "type slip;"), ("top", "type slip;")]
              + [(n, f"type {wall}; value uniform {value:.5g};") for n in solid])
    field("nut", "volScalarField", "[0 2 -1 0 0 0 0]", "0",
          [(n, "type calculated; value uniform 0;") for n in ("inlet", "outlet", "side", "top")]
          + [(n, "type nutUSpaldingWallFunction; value uniform 0;") for n in solid])


# --------------------------------------------------------------------------- running
def stop_tree(proc):
    """Ends a solver this script started, with its MPI ranks."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
    else:
        proc.kill()
    proc.wait()


def run(case, step, exe, args, bindir, env, deadline, procs=1, mpiexec=None):
    prog = os.path.join(bindir, exe + (".exe" if os.name == "nt" else "")) if bindir else exe
    cmd = [mpiexec, "-n", str(procs), prog, "-parallel", *args] if procs > 1 else [prog, *args]
    start = time.time()
    if start >= deadline:
        raise SystemExit(f"time limit reached before {step}")
    log = os.path.join(case, "logs", step + ".log")
    with open(log, "w", encoding="utf-8") as f:
        proc = subprocess.Popen(cmd, cwd=case, env=env, stdout=f, stderr=subprocess.STDOUT)
        try:
            code = proc.wait(timeout=deadline - start)
        except subprocess.TimeoutExpired:
            stop_tree(proc)
            raise SystemExit(f"{step} stopped: the time limit was reached")
        except BaseException:
            stop_tree(proc)
            raise
    took = time.time() - start
    print(f"{step:<22} exit {code}  {took:7.0f} s", flush=True)
    if code:
        with open(log, encoding="utf-8", errors="replace") as f:
            print("".join(f.readlines()[-40:]))
        raise SystemExit(f"{step} failed")
    return round(took)


def results(case, window):
    out = {"variant": "steam30", "speed_mph": size.RUN_MPH}
    for name in GROUPS:
        c = F.read_coefficients(case, name)
        cda = [2.0 * v for v in c["Cd"][-window:]]          # Aref = 1, so Cd is Cd x area; a half model, doubled
        lift = [2.0 * v for v in c["Cl"][-window:]]
        half = len(cda) // 2
        out[name] = dict(cda=round(statistics.fmean(cda), 5), spread=round(statistics.pstdev(cda), 5),
                         drift=round(statistics.fmean(cda[half:]) - statistics.fmean(cda[:half]), 5),
                         lift_area=round(statistics.fmean(lift), 5))
    frontal = size.sizing()["frontal_m2"]
    out["body_frontal_m2"] = round(frontal, 5)
    out["cd_on_body_frontal"] = round(out["total"]["cda"] / frontal, 3)
    out["drag_n"] = round(0.5 * F.RHO * out["total"]["cda"] * U ** 2, 2)
    return out


def skew(case):
    """The mesh check's worst skewness and how many faces failed on it (the log itself is not kept)."""
    with open(os.path.join(case, "logs", "checkMesh.log"), encoding="utf-8", errors="replace") as f:
        found = re.search(r"Max skewness = ([\d.]+), (\d+) highly skew faces", f.read())
    return dict(max_skewness=round(float(found[1]), 2), skew_faces=int(found[2])) if found else {}


def last(case, *parts):
    """The newest file of that name under a case's postProcessing."""
    files = glob.glob(os.path.join(case, "postProcessing", *parts))
    return max(files, key=lambda p: float(os.path.basename(os.path.dirname(p))))


def save(case, out_dir, out):
    """Keeps what the figures rest on, laid out as the casing runs are."""
    def place(source):
        target = os.path.join(out_dir, os.path.relpath(source, case))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        return target

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    for parts in (("forces_total", "*", "coefficient*.dat"), ("yPlus", "*", "yPlus*.dat")):
        source = last(case, *parts)
        shutil.copyfile(source, place(source))
    source = last(case, "cuts", "*", "U_centre.raw")              # trimmed to what the picture shows
    with open(source, encoding="utf-8") as f, open(place(source), "w", encoding="utf-8", newline="\n") as g:
        for line in f:
            if line.startswith("#"):
                g.write(line)
                continue
            v = [float(s) for s in line.split()]
            if -1.15 < v[0] < 0.75 and v[2] < 0.46:
                g.write(" ".join(f"{s:.4g}" for s in v) + "\n")


# --------------------------------------------------------------------------- the picture
def picture(data, path):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    d = np.loadtxt(data, comments="#")
    x, z = d[:, 0], d[:, 2]
    speed = np.sqrt((d[:, 3:6] ** 2).sum(axis=1)) / U
    left, right, bottom, top = -1.05, 0.65, -0.055, 0.40
    wide = 1600
    scale = 2 * wide / (right - left)                             # drawn at twice the size, then shrunk
    high = round((top - bottom) * scale)
    gx = np.linspace(left, right, 500)
    gz = np.linspace(top, bottom, round(500 * (top - bottom) / (right - left)))
    dx2 = (gx[:, None] - x[None, :]) ** 2
    field = np.array([speed[np.argmin(dx2 + (z - zz) ** 2, axis=1)] for zz in gz], np.float32)
    big = np.asarray(Image.fromarray(field, mode="F").resize((2 * wide, high), Image.BILINEAR))

    stops = [0.0, 0.5, 1.0, 1.15, 1.3]
    colours = [(12, 52, 110), (86, 146, 204), (238, 238, 234), (240, 166, 96), (184, 80, 16)]

    def shade(values):
        return np.stack([np.interp(values, stops, [c[k] for c in colours]) for k in range(3)], axis=-1).astype(np.uint8)

    img = Image.fromarray(shade(big), "RGB")
    air = img.copy()
    draw = ImageDraw.Draw(img)

    def px(xm, zm):
        return ((xm - left) * scale, (top - zm) * scale)

    body_fill, ink = (72, 76, 86), (20, 24, 32)
    draw.rectangle([px(left, GROUND_Z), px(right, bottom)], fill=(128, 116, 100))
    draw.polygon([px(a * MM, b * MM) for a, b in size.BODY], fill=body_fill)
    inside = Image.new("L", img.size, 0)
    ImageDraw.Draw(inside).polygon([px(a * MM, b * MM) for a, b in cavity_outline()], fill=255)
    img.paste(air, (0, 0), inside)
    draw = ImageDraw.Draw(img)
    for cx, cz, r in ((size.X_FRONT, size.AXLE_Z, size.AXLE_D / 2), (size.X_REAR, size.AXLE_Z, size.AXLE_D / 2),
                      (*size.COUNTERSHAFT, 6)):
        draw.ellipse([px((cx - r) * MM, (cz + r) * MM), px((cx + r) * MM, (cz - r) * MM)], fill=body_fill)
    for cx in (size.X_FRONT, size.X_REAR):                        # where the wheels are, behind the slice
        r = size.WHEEL_D / 2
        draw.ellipse([px((cx - r) * MM, (size.AXLE_Z + r) * MM), px((cx + r) * MM, (size.AXLE_Z - r) * MM)],
                     outline=(110, 110, 116), width=4)
    img = img.resize((wide, high // 2), Image.LANCZOS)

    def font(points):
        try:
            return ImageFont.truetype("arial.ttf", points)
        except OSError:
            return ImageFont.load_default()

    head, foot = 76, 150
    page = Image.new("RGB", (wide, head + img.height + foot), (255, 255, 255))
    page.paste(img, (0, head))
    draw = ImageDraw.Draw(page)
    draw.text((24, 22), f"Air round the car at {size.RUN_MPH:.0f} mph, sliced down the middle.  The car is "
                        "travelling to the right.", fill=ink, font=font(32))
    y = head + img.height + 24
    bar_x, bar_w = 24, 620
    ramp = shade(np.tile(np.linspace(0.0, 1.3, bar_w), (26, 1)))
    page.paste(Image.fromarray(ramp, "RGB"), (bar_x, y))
    draw.rectangle([bar_x, y, bar_x + bar_w, y + 26], outline=(150, 150, 150))
    for value, label in ((0.0, "0"), (0.5, "half"), (1.0, "same"), (1.3, "1.3")):
        at = bar_x + bar_w * value / 1.3
        draw.line([(at, y + 26), (at, y + 34)], fill=ink, width=2)
        draw.text((at, y + 40), label, fill=ink, font=font(24), anchor="ma")
    for i, words in enumerate(("How fast the air passes the car, compared with the car's own speed.",
                               "Blue: air dragged along behind.  Orange: air hurried round it.",
                               "A computer model, not a measurement.")):
        draw.text((bar_x + bar_w + 40, y + 34 * i - 4), words, fill=ink, font=font(26))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    page.save(path)
    print(f"steam30_cfd: wrote {os.path.basename(path)}")


# --------------------------------------------------------------------------- the run
def main(argv=None):
    ap = argparse.ArgumentParser(description="OpenFOAM airflow run round the Steam 30-PWR car")
    ap.add_argument("--work", help="new run folder, no spaces in the path")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "airflow", "steam30"), help="where results are kept")
    ap.add_argument("--picture", default=os.path.join(HERE, "renders", "steam30", "Steam30_PWR_airflow.png"))
    ap.add_argument("--picture-only", action="store_true", help="redraw the picture from the saved slice")
    ap.add_argument("--base", type=float, default=0.08, help="background cell size, m")
    ap.add_argument("--iters", type=int, default=800)
    ap.add_argument("--window", type=int, default=300, help="iterations averaged at the end")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--limit", type=float, default=40.0, help="give up after this many minutes")
    a = ap.parse_args(argv)
    if a.picture_only:
        picture(last(a.out, "cuts", "*", "U_centre.raw"), a.picture)
        return 0
    if not a.work:
        ap.error("--work is needed for a run")
    case = os.path.abspath(a.work)
    if " " in case:
        raise SystemExit("the run folder path must not contain spaces")
    if os.path.exists(case):
        raise SystemExit(f"{case} exists already")
    bindir, env = F.find_openfoam()
    mpiexec = F.find_mpiexec() if a.procs > 1 else None
    os.makedirs(case)
    make_case(case, a.iters, a.procs, a.base)
    deadline = time.time() + 60.0 * a.limit

    def step(name, exe, args, parallel=False):
        return run(case, name, exe, args, bindir, env, deadline, a.procs if parallel else 1, mpiexec)

    times = {}
    times["features"] = step("surfaceFeatureExtract", "surfaceFeatureExtract", [])
    times["blockMesh"] = step("blockMesh", "blockMesh", [])
    if a.procs > 1:
        times["decompose"] = step("decomposePar", "decomposePar", [])
    times["mesh"] = step("snappyHexMesh", "snappyHexMesh", ["-overwrite"], True)
    if a.procs > 1:
        for proc in glob.glob(os.path.join(case, "processor*")):
            shutil.rmtree(os.path.join(proc, "0"), ignore_errors=True)
            shutil.copytree(os.path.join(case, "0.orig"), os.path.join(proc, "0"))
    else:
        shutil.copytree(os.path.join(case, "0.orig"), os.path.join(case, "0"))
    times["check"] = step("checkMesh", "checkMesh", ["-constant"], True)
    mesh = F.mesh_summary(case) | skew(case)
    print("mesh:", mesh, flush=True)
    times["potential"] = step("potentialFoam", "potentialFoam", ["-writephi"], True)
    times["solve"] = step("simpleFoam", "simpleFoam", [], True)
    out = results(case, a.window)
    out.update(mesh=mesh, base_cell_m=a.base, iterations=a.iters, averaged_over=a.window, seconds=times)
    print(json.dumps(out, indent=1), flush=True)
    save(case, a.out, out)
    picture(last(a.out, "cuts", "*", "U_centre.raw"), a.picture)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
