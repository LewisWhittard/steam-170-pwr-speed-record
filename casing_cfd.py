"""
casing_cfd.py  --  Steam 170-PWR (Power-to-Weight Ratio): airflow runs of the casing study (OpenFOAM)

Preliminary open-source concept study.  Rough, coarse-mesh results for comparing shapes.

    python casing_geometry.py --out GEOMETRY
    python casing_cfd.py --stl GEOMETRY/stl/casing --work RUN_FOLDER

RUN_FOLDER must not exist yet and its path must have no spaces (OpenFOAM on Windows).
Set-up: half the vehicle against a symmetry plane, 76 m/s (170 mph) in still air, moving ground at
ballast level (0.17 m below rail head) with short moving rails, turning wheelsets, steady RANS with the
k-omega SST model and wall functions, with or without thin layers of cells on the body (--layers).
Openings (flues, air intakes, exhaust) are closed unless --openings: the simulator adds the drag of the
air taken in separately.  Needs OpenFOAM (v2312 or later; developed on the native Windows build of v2606)
and, for more than one core, an MPI launcher.

Two further kinds of run, which also report the loads on the end caps and the whole vehicle:
    --openings     blows the flue gas and turbine exhaust out of the roof, draws the burners' air in at the side
                   grilles, and follows where the two jets go
    --yaw DEG --full
                   a crosswind: the whole vehicle (surfaces from casing_geometry.py --full), with the air arriving
                   at DEG degrees to the track and the ground still moving along it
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
import time

U_INF = 76.0            # m/s
RHO = 1.225
NU = 1.5e-5
GROUND_Z = -0.17
SIM_AREA = 4.45         # reference area used by stoke_bank_sim.py, m2

# surface refinement levels (min, max) and feature-edge level, on a base cell of --base metres
LEVELS = {"body": (3, 4, 4), "skirts": (4, 5, 4), "pans": (4, 5, 4), "underframe": (3, 4, 4),
          "bogie_frames": (4, 5, 5), "buffers": (4, 5, 5), "rails": (4, 4, 4), "wheelset": (4, 5, 5)}


# --------------------------------------------------------------------------- finding OpenFOAM
def find_openfoam():
    """(bin folder or None if already on PATH, environment)."""
    if os.environ.get("WM_PROJECT_DIR") and shutil.which("simpleFoam"):
        return None, os.environ.copy()
    roots = []
    for base in (os.environ.get("APPDATA", ""), os.environ.get("PROGRAMFILES", "")):
        roots += glob.glob(os.path.join(base, "*", "OpenFOAM", "v*", "msys64", "home", "ofuser", "OpenFOAM",
                                        "OpenFOAM-v*"))
    if not roots:
        raise SystemExit("OpenFOAM not found: run from an OpenFOAM shell or install the Windows build")
    of = sorted(roots)[-1]
    bindir = glob.glob(os.path.join(of, "platforms", "*", "bin"))[0]
    env = os.environ.copy()
    env["PATH"] = bindir + os.pathsep + env.get("PATH", "")
    env.update(WM_PROJECT_DIR=of, WM_PROJECT="OpenFOAM", WM_PROJECT_VERSION=os.path.basename(of).split("-")[-1])
    return bindir, env


def find_mpiexec():
    for p in (shutil.which("mpiexec"), os.path.join(os.environ.get("PROGRAMFILES", ""), "Microsoft MPI", "Bin",
                                                    "mpiexec.exe"), shutil.which("mpirun")):
        if p and os.path.isfile(p):
            return p
    raise SystemExit("no mpiexec found; use --procs 1")


# --------------------------------------------------------------------------- case files
def foam(cls, obj, body):
    return f"FoamFile\n{{\n    version 2.0;\n    format ascii;\n    class {cls};\n    object {obj};\n}}\n{body}\n"


def write(case, rel, text):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)


def vec(*v):
    return "(" + " ".join(f"{x:g}" for x in v) + ")"


def level_of(name):
    return LEVELS["wheelset" if name.startswith("wheelset") else name]


def jet_inflows(flows, share):
    """Boundary values for the two hot jets.  The model has one density, so each hole blows outside air with the
    jet's own momentum, which is what decides where a jet goes.  share: 0.5 in a half model."""
    out = {}
    for name in ("flue", "exhaust"):
        kg_s, m3_s, m2 = (flows[f"{name}_{k}"] for k in ("kg_s", "m3_s", "m2"))
        push = kg_s * m3_s / m2                                    # N
        speed = math.sqrt(push / (RHO * m2))
        k = 1.5 * (0.1 * speed) ** 2                               # 10 % turbulence, 7 mm mixing length
        out[name] = dict(q=share * speed * m2, speed=speed, k=k, omega=k ** 0.5 / (0.09 ** 0.25 * 0.007))
    return out


def make_case(case, stl_dir, info, base, iters, procs, layers=0, yaw=0.0, full=False, openings=False):
    names = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(stl_dir, "*.stl")))
    vehicle = [n for n in names if n != "rails"]
    tail, nose = info["x_tail"], info["x_nose"]
    extended = bool(yaw or full or openings)                       # these also report loads, with the caps apart
    if yaw and not full:
        raise SystemExit("a crosswind has no plane of symmetry: use --full with --yaw")
    if full and not info.get("full_width"):
        raise SystemExit("--full needs surfaces written by casing_geometry.py --full")
    if extended and "cap_x" not in info:
        raise SystemExit("--full and --openings are for the covered casing")
    cross = U_INF * math.tan(math.radians(yaw))                    # wind across the track, blowing towards +y
    caps = ["capFront", "capRear"] if extended else []
    holes = [n for n in info["openings"] if full or n != "intakeN"] if openings else []
    tracers = ("sFlue", "sExh") if openings else ()
    # Where the background grid starts decides how it falls across the small bogie parts.  Rounding up here keeps
    # it clear of a position that left inside-out cells beside the bogies on the longest shape.
    x0, x1, y1, z0, z1 = math.ceil(tail - 38.0), round(nose + 16.0), 11.2, GROUND_Z, 11.03
    y0 = -y1 if full else 0.0
    cells = (round((x1 - x0) / base), round((y1 - y0) / base), round((z1 - z0) / base))
    os.makedirs(os.path.join(case, "constant", "triSurface"))
    os.makedirs(os.path.join(case, "logs"))
    for n in names:
        shutil.copy(os.path.join(stl_dir, f"{n}.stl"), os.path.join(case, "constant", "triSurface", f"{n}.stl"))

    verts = [vec(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    low_y = ("side2    { type patch;         faces ((0 1 5 4)); }" if full
             else "centre   { type symmetryPlane; faces ((0 1 5 4)); }")
    write(case, "system/blockMeshDict", foam("dictionary", "blockMeshDict", f"""
vertices ( {' '.join(verts)} );
blocks ( hex (0 1 2 3 4 5 6 7) {vec(*cells)} simpleGrading (1 1 1) );
boundary
(
    inlet    {{ type patch;         faces ((1 2 6 5)); }}
    outlet   {{ type patch;         faces ((0 4 7 3)); }}
    {low_y}
    side     {{ type patch;         faces ((3 7 6 2)); }}
    ground   {{ type wall;          faces ((0 3 2 1)); }}
    top      {{ type patch;         faces ((4 5 6 7)); }}
);
"""))

    boxes = {"nearbox": ((tail - 0.9, -0.1, -0.2), (nose + 1.4, 1.8, 2.8), 3),
             "underbox": ((tail - 0.4, -0.1, -0.2), (nose + 0.4, 1.3, 1.05), 4),
             "wake1": ((tail - 10.0, -0.1, -0.2), (tail - 0.9, 2.2, 3.0), 3),
             "wake2": ((tail - 22.0, -0.1, -0.2), (tail - 10.0, 3.0, 3.6), 2)}
    if full:                                                       # both sides, leaning downwind
        lean = {"nearbox": 6.0, "wake1": 10.0, "wake2": 22.0}
        boxes = {n: ((lo[0], -hi[1], lo[2]), (hi[0], hi[1] + lean.get(n, 0.0) * cross / U_INF, hi[2]), lv)
                 for n, (lo, hi, lv) in boxes.items()}
    if openings:                                                   # finer cells round the narrow roof outlets
        for name in ("flue", "exhaust"):
            group = info["openings"][name]
            reach = max(b[4] for b in group) + 0.1
            boxes[name + "box"] = ((min(b[0] for b in group) - 0.1, -reach if full else -0.1, min(b[2] for b in group)),
                                   (max(b[3] for b in group) + 0.1, reach, max(b[5] for b in group)), 5)
    geometry = "".join(f"    {n}.stl {{ type triSurfaceMesh; name {n}; }}\n" for n in names)
    geometry += "".join(f"    {n} {{ type box; min {vec(*lo)}; max {vec(*hi)}; }}\n"
                        for n, (lo, hi, _) in boxes.items())
    features = "".join(f'        {{ file "{n}.eMesh"; level {level_of(n)[2]}; }}\n' for n in names)
    surfaces = "".join(f"        {n} {{ level ({level_of(n)[0]} {level_of(n)[1]}); "
                       f"patchInfo {{ type wall; }} }}\n" for n in names)
    regions = "".join(f"        {n} {{ mode inside; levels ((1E15 {lv})); }}\n" for n, (_, _, lv) in boxes.items())
    layered = "".join(f"        {n} {{ nSurfaceLayers {layers}; }}\n"
                      for n in ("body", "skirts", "pans") if layers and n in vehicle)
    write(case, "system/snappyHexMeshDict", foam("dictionary", "snappyHexMeshDict", f"""
castellatedMesh true;
snap            true;
addLayers       {"true" if layers else "false"};
geometry
{{
{geometry}}}
castellatedMeshControls
{{
    maxLocalCells 1500000;
    maxGlobalCells 4000000;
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
    locationInMesh ({nose + 9.017:.3f} 6.013 5.021);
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
    layers
    {{
{layered}    }}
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
    write(case, "system/meshQualityDict", foam("dictionary", "meshQualityDict",
                                               '#includeEtc "caseDicts/meshQualityDict"\nminFaceWeight 0.02;'))
    write(case, "system/surfaceFeatureExtractDict", foam("dictionary", "surfaceFeatureExtractDict", "".join(
        f"{n}.stl {{ extractionMethod extractFromSurface; includedAngle 150; "
        f"subsetFeatures {{ nonManifoldEdges no; openEdges yes; }} writeObj no; }}\n" for n in names)))
    write(case, "system/decomposeParDict", foam("dictionary", "decomposeParDict", f"""
numberOfSubdomains {procs};
method hierarchical;
coeffs {{ n ({procs} 1 1); }}
"""))

    groups = {"total": vehicle + caps + holes, "body": ["body"] + caps + holes,
              "skirts_pans": [n for n in ("skirts", "pans") if n in vehicle],
              "underframe": ["underframe"], "bogies": [n for n in vehicle if n.startswith(("bogie", "wheelset"))],
              "buffers": [n for n in ("buffers",) if n in vehicle]}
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
        rhoInf {RHO};
        magUInf {U_INF};
        liftDir (0 0 1);
        dragDir (-1 0 0);
        CofR (0 0 0);
        pitchAxis (0 1 0);
        lRef 1;
        Aref 1;
    }}
""" for g, p in groups.items() if p)
    for s in tracers:                                              # must come before the cuts that sample them
        functions += f"""
    {s}
    {{
        type scalarTransport;
        libs (solverFunctionObjects);
        field {s};
        schemesField {s};
        alphaD 1;
        alphaDt 1.43;
        resetOnStartUp false;
        nCorr 0;
        writeControl writeTime;
    }}
"""
    if extended:
        for name, patches in (("total", groups["total"]), ("capFront", ["capFront"]), ("capRear", ["capRear"])):
            functions += f"""
    loads_{name}
    {{
        type forces;
        libs (forces);
        writeControl timeStep;
        writeInterval 1;
        log false;
        patches ({' '.join(patches)});
        rho rhoInf;
        rhoInf {RHO};
        CofR (0 0 0);
    }}
"""
    for hole in holes:
        for tag, operation, fields in (("flow", "areaNormalIntegrate", "U"), ("mix", "areaAverage", "sFlue sExh")):
            functions += f"""
    {tag}_{hole}
    {{
        type surfaceFieldValue;
        libs (fieldFunctionObjects);
        writeControl onEnd;
        log true;
        writeFields false;
        regionType patch;
        name {hole};
        operation {operation};
        fields ({fields});
    }}
"""
    planes = [("centre", (0, 0.01, 0), (0, 1, 0)), ("wheels", (0, 0.75, 0), (0, 1, 0))]
    if extended:
        planes += [("level", (0, 0, 1.34), (0, 0, 1)), ("cross", (-3.5, 0, 0), (1, 0, 0))]
    cuts = "".join(f"            {n} {{ type cuttingPlane; planeType pointAndNormal; pointAndNormalDict "
                   f"{{ point {vec(*at)}; normal {vec(*normal)}; }} interpolate true; }}\n" for n, at, normal in planes)
    if extended:
        cuts += f"            skin {{ type patch; patches ({' '.join(['body', 'skirts'] + caps)}); }}\n"
    functions += f"""
    cuts
    {{
        type surfaces;
        libs (sampling);
        writeControl onEnd;
        surfaceFormat raw;
        fields ({' '.join(("U", "p") + tracers)});
        interpolationScheme cellPoint;
        surfaces
        {{
{cuts}        }}
    }}
"""
    functions += """    yPlus
    {
        type yPlus;
        libs (fieldFunctionObjects);
        writeControl onEnd;
    }
"""
    write(case, "system/controlDict", foam("dictionary", "controlDict", f"""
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
    schemes = """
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
"""
    solution = """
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
"""
    if openings:
        schemes = schemes.replace("    div(phi,omega) $turbulence;\n", "    div(phi,omega) $turbulence;\n"
                                  + "".join(f"    div(phi,{s}) bounded Gauss limitedLinear 1;\n" for s in tracers))
        solution = solution.replace('"(U|k|omega)"', '"(sFlue|sExh)" { solver smoothSolver; smoother symGaussSeidel; '
                                    'tolerance 1e-8; relTol 0.01; }\n    "(U|k|omega)"')
        solution = solution.replace("omega 0.7; }", 'omega 0.7; "(sFlue|sExh)" 0.9; }')
    write(case, "system/fvSchemes", foam("dictionary", "fvSchemes", schemes))
    write(case, "system/fvSolution", foam("dictionary", "fvSolution", solution))
    write(case, "constant/transportProperties", foam("dictionary", "transportProperties",
                                                     f"transportModel Newtonian;\nnu {NU};"))
    write(case, "constant/turbulenceProperties", foam("dictionary", "turbulenceProperties",
                                                      "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; "
                                                      "printCoeffs off; }"))

    # Low free-stream turbulence (Spalart and Rumsey, 2007): eddy viscosity about 10 times the air's own.
    # The much higher values in OpenFOAM's motorbike example hold the flow onto a streamlined body.
    k_in = 1.0e-6 * U_INF ** 2
    omega_in = 5.0 * U_INF / info["length_m"]
    moving = f"type fixedValue; value uniform ({-U_INF} 0 0);"
    wheels = info["wheelsets"]
    omega_w = U_INF / info["wheel_radius"]

    def field(obj, cls, dims, internal, entries):
        body = f"dimensions {dims};\ninternalField uniform {internal};\nboundaryField\n{{\n"
        body += '    #includeEtc "caseDicts/setConstraintTypes"\n'
        body += "".join(f"    {n} {{ {e} }}\n" for n, e in entries)
        write(case, f"0.orig/{obj}", foam(cls, obj, body + "}\n"))

    walls = [n for n in vehicle if n not in wheels] + caps
    u_in = f"({-U_INF} {cross:.4f} 0)" if yaw else f"({-U_INF} 0 0)"
    jets = jet_inflows(info["flows"], 1.0 if full else 0.5) if openings else {}
    grille_q = info["flows"]["intake_m3_s"] / 2.0 if openings else 0.0      # each of the two side grilles

    def sides(downwind, upwind):
        """The +y boundary and, in a full model, the -y one: open to the wind in a crosswind, else slip."""
        if yaw:
            return [("side", downwind), ("side2", upwind)]
        return [("side", "type slip;")] + ([("side2", "type slip;")] if full else [])

    field("U", "volVectorField", "[0 1 -1 0 0 0 0]", u_in,
          [("inlet", f"type fixedValue; value uniform {u_in};"),
           ("outlet", f"type inletOutlet; inletValue uniform (0 0 0); value uniform {u_in};"),
           ("ground", moving), ("rails", moving)]
          + sides(f"type inletOutlet; inletValue uniform {u_in}; value uniform {u_in};",
                  f"type fixedValue; value uniform {u_in};") + [("top", "type slip;")]
          + [(n, "type noSlip;") for n in walls]
          + [(n, f"type rotatingWallVelocity; origin {vec(*c)}; axis (0 1 0); omega {omega_w:.4f}; "
                 f"value uniform (0 0 0);") for n, c in wheels.items()]
          + [(n, f"type {'flowRateInletVelocity' if n in jets else 'flowRateOutletVelocity'}; volumetricFlowRate "
                 f"constant {jets[n]['q'] if n in jets else grille_q:.5g}; value uniform (0 0 0);") for n in holes])
    solid = walls + list(wheels) + ["ground", "rails"]
    field("p", "volScalarField", "[0 2 -2 0 0 0 0]", "0",
          [("inlet", "type zeroGradient;"), ("outlet", "type fixedValue; value uniform 0;")]
          + sides("type fixedValue; value uniform 0;", "type zeroGradient;") + [("top", "type slip;")]
          + [(n, "type zeroGradient;") for n in solid + holes])
    for obj, dims, value, wall in (("k", "[0 2 -2 0 0 0 0]", k_in, "kqRWallFunction"),
                                   ("omega", "[0 0 -1 0 0 0 0]", omega_in, "omegaWallFunction")):
        fixed = f"type fixedValue; value uniform {value:.5g};"
        free = f"type inletOutlet; inletValue uniform {value:.5g}; value uniform {value:.5g};"
        field(obj, "volScalarField", dims, f"{value:.5g}",
              [("inlet", fixed), ("outlet", free)] + sides(free, fixed) + [("top", "type slip;")]
              + [(n, f"type {wall}; value uniform {value:.5g};") for n in solid]
              + [(n, f"type fixedValue; value uniform {jets[n][obj]:.5g};" if n in jets else free) for n in holes])
    open_edges = ["inlet", "outlet", "side", "top"] + (["side2"] if full else []) + holes
    field("nut", "volScalarField", "[0 2 -1 0 0 0 0]", "0",
          [(n, "type calculated; value uniform 0;") for n in open_edges]
          + [(n, "type nutUSpaldingWallFunction; value uniform 0;") for n in solid])
    for s, source in zip(tracers, ("flue", "exhaust")):            # 1 in its own jet, 0 in clean air
        clean = "type inletOutlet; inletValue uniform 0; value uniform 0;"
        none = "type fixedValue; value uniform 0;"
        field(s, "volScalarField", "[0 0 0 0 0 0 0]", "0",
              [("inlet", none), ("outlet", clean)] + sides(clean, none) + [("top", "type slip;")]
              + [(n, "type zeroGradient;") for n in solid]
              + [(n, "type fixedValue; value uniform 1;" if n == source else none if n in jets else clean)
                 for n in holes])

    if extended:                                                   # cut the caps and openings out of the skin
        def pick(name, regions):
            lines = [f"    {{ name {name}Set; type faceSet; action {'new' if i == 0 else 'add'}; source boxToFace; "
                     f"box {vec(*b[:3])} {vec(*b[3:])}; }}\n" for i, b in enumerate(regions)]
            return "".join(lines) + (f"    {{ name {name}Set; type faceSet; action subset; source patchToFace; "
                                     f"patch body; }}\n")

        cap_x = info["cap_x"]
        regions = {"capFront": [(cap_x, -3, -1, 9, 3, 3)], "capRear": [(-9, -3, -1, -cap_x, 3, 3)]}
        regions.update({h: info["openings"][h] for h in holes})
        write(case, "system/topoSetDict", foam("dictionary", "topoSetDict", "actions\n(\n"
                                               + "".join(pick(n, r) for n, r in regions.items()) + ");"))
        write(case, "system/createPatchDict", foam(
            "dictionary", "createPatchDict", "pointSync false;\npatches\n(\n" + "".join(
                f"    {{ name {n}; patchInfo {{ type {'wall' if n in caps else 'patch'}; }} constructFrom set; "
                f"set {n}Set; }}\n" for n in regions) + ");"))
    return groups


# --------------------------------------------------------------------------- running and reading
def run(case, step, exe, args, bindir, env, procs=1, mpiexec=None):
    prog = os.path.join(bindir, exe + (".exe" if os.name == "nt" else "")) if bindir else exe
    cmd = [mpiexec, "-n", str(procs), prog, "-parallel", *args] if procs > 1 else [prog, *args]
    start = time.time()
    log = os.path.join(case, "logs", step + ".log")
    with open(log, "w", encoding="utf-8") as f:
        code = subprocess.run(cmd, cwd=case, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
    took = time.time() - start
    print(f"{step:<22} exit {code}  {took:7.0f} s", flush=True)
    if code:
        with open(log, encoding="utf-8", errors="replace") as f:
            print("".join(f.readlines()[-40:]))
        raise SystemExit(f"{step} failed")
    return round(took)


def read_coefficients(case, group):
    files = glob.glob(os.path.join(case, "postProcessing", f"forces_{group}", "*", "coefficient*.dat"))
    names, rows = None, []
    for path in sorted(files):
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#"):
                    words = line[1:].split()
                    if words[:1] == ["Time"]:
                        names = words
                elif line.strip():
                    rows.append([float(v) for v in line.split()])
    return {n: [r[i] for r in rows] for i, n in enumerate(names)} if names else None


def read_loads(case, name, window):
    """Mean force (N) and moment about the rail head under the vehicle's middle (Nm) over the last iterations:
    x forwards, y downwind, z up.  The spread is the standard deviation over the same iterations."""
    out = {}
    for kind in ("force", "moment"):
        path = glob.glob(os.path.join(case, "postProcessing", f"loads_{name}", "*", f"{kind}.dat"))[0]
        header, rows = [], []
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("#"):
                    header = line[1:].replace("(", " ").replace(")", " ").split() or header
                elif line.strip():
                    rows.append([float(v) for v in line.replace("(", " ").replace(")", " ").split()])
        first = header.index("total_x")
        for i, axis in enumerate("xyz"):
            values = [r[first + i] for r in rows[-window:]]
            out[f"{kind}_{axis}"] = round(statistics.fmean(values), 1)
            out[f"{kind}_{axis}_spread"] = round(statistics.pstdev(values), 1)
    return out


def read_patch_value(case, name):
    """(area m2, last row of values) of one of the patch reports."""
    path = glob.glob(os.path.join(case, "postProcessing", name, "*", "surfaceFieldValue.dat"))[0]
    area, row = None, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                if "Area" in line:
                    area = float(line.split()[-1])
            elif line.strip():
                row = [float(v) for v in line.replace("(", " ").replace(")", " ").split()][1:]
    return area, row


def results(case, info, groups, window, yaw=0.0, full=False, openings=False):
    out = dict(variant=info["variant"], frontal_area_m2=info["frontal_area_m2"], length_m=info["length_m"])
    sides = 1.0 if full else 2.0                                   # a half model is doubled
    if yaw or full or openings:
        out.update(yaw_deg=yaw, crosswind_m_s=round(U_INF * math.tan(math.radians(yaw)), 2), full=full,
                   openings=openings)
        loads = {n: read_loads(case, n, window) for n in ("total", "capFront", "capRear")}
        if not full:                                               # by symmetry no side force, roll or yaw
            for load in loads.values():
                for key in list(load):
                    gone = key.startswith(("force_y", "moment_x", "moment_z"))
                    load[key] = 0.0 if gone else round(2.0 * load[key], 1)
        out["loads"] = loads
    if openings:
        out["holes"] = {}
        for name in info["openings"]:
            if full or name != "intakeN":
                area, flow = read_patch_value(case, f"flow_{name}")
                _, mix = read_patch_value(case, f"mix_{name}")
                out["holes"][name] = dict(area_m2=area, out_of_body_m3_s=round(-flow[0], 3), flue_share=round(mix[0], 4),
                                          exhaust_share=round(mix[1], 4))
    for g, patches in groups.items():
        if not patches:
            continue
        c = read_coefficients(case, g)
        cda = [sides * v for v in c["Cd"][-window:]]        # Aref = 1, so Cd is Cd x area
        lift = [sides * v for v in c["Cl"][-window:]]
        half = len(cda) // 2
        out[g] = dict(cda=round(statistics.fmean(cda), 3), spread=round(statistics.pstdev(cda), 3),
                      drift=round(statistics.fmean(cda[half:]) - statistics.fmean(cda[:half]), 3),
                      lift_area=round(statistics.fmean(lift), 3))
    total = out["total"]["cda"]
    out["cd_on_simulator_area"] = round(total / SIM_AREA, 3)
    out["cd_on_own_frontal_area"] = round(total / info["frontal_area_m2"], 3)
    return out


def mesh_summary(case):
    text = open(os.path.join(case, "logs", "checkMesh.log"), encoding="utf-8", errors="replace").read()
    cells = re.search(r"^\s+cells:\s+(\d+)", text, re.M)
    failed = re.search(r"Failed (\d+) mesh checks", text)
    return dict(cells=int(cells.group(1)) if cells else None, failed_checks=int(failed.group(1)) if failed else 0)


def main(argv=None):
    ap = argparse.ArgumentParser(description="OpenFOAM airflow run for one shape of the casing study")
    ap.add_argument("--stl", required=True, help="folder written by casing_geometry.py for one shape")
    ap.add_argument("--work", required=True, help="new run folder, no spaces in the path")
    ap.add_argument("--base", type=float, default=0.8, help="background cell size, m (0.8 coarse, 0.62 finer)")
    ap.add_argument("--iters", type=int, default=800)
    ap.add_argument("--window", type=int, default=300, help="iterations averaged at the end")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--layers", type=int, default=0,
                    help="layers of thin cells on the body, skirts and pans (0 = none; 5 for the near-surface check)")
    ap.add_argument("--openings", action="store_true", help="blow the roof jets and draw in the burners' air")
    ap.add_argument("--full", action="store_true", help="whole vehicle, no symmetry plane")
    ap.add_argument("--yaw", type=float, default=0.0, help="crosswind: angle of the air to the track, degrees")
    ap.add_argument("--mesh-only", action="store_true")
    a = ap.parse_args(argv)
    case = os.path.abspath(a.work)
    if " " in case:
        raise SystemExit("the run folder path must not contain spaces")
    if os.path.exists(case):
        raise SystemExit(f"{case} exists already")
    with open(os.path.join(a.stl, "case_info.json"), encoding="utf-8") as f:
        info = json.load(f)
    bindir, env = find_openfoam()
    mpiexec = find_mpiexec() if a.procs > 1 else None
    os.makedirs(case)
    groups = make_case(case, a.stl, info, a.base, a.iters, a.procs, a.layers, a.yaw, a.full, a.openings)

    def step(name, exe, args, parallel=False):
        return run(case, name, exe, args, bindir, env, a.procs if parallel else 1, mpiexec)

    times = {}
    times["features"] = step("surfaceFeatureExtract", "surfaceFeatureExtract", [])
    times["blockMesh"] = step("blockMesh", "blockMesh", [])
    if a.procs > 1:
        times["decompose"] = step("decomposePar", "decomposePar", [])
    times["mesh"] = step("snappyHexMesh", "snappyHexMesh", ["-overwrite"], True)
    if a.yaw or a.full or a.openings:
        times["select"] = step("topoSet", "topoSet", [], True)
        times["patches"] = step("createPatch", "createPatch", ["-overwrite"], True)
    if a.procs > 1:
        for proc in glob.glob(os.path.join(case, "processor*")):
            shutil.rmtree(os.path.join(proc, "0"), ignore_errors=True)
            shutil.copytree(os.path.join(case, "0.orig"), os.path.join(proc, "0"))
    else:
        shutil.copytree(os.path.join(case, "0.orig"), os.path.join(case, "0"))
    times["check"] = step("checkMesh", "checkMesh", ["-constant"], True)
    mesh = mesh_summary(case)
    print("mesh:", mesh, flush=True)
    if a.mesh_only:
        return 0
    times["potential"] = step("potentialFoam", "potentialFoam", ["-writephi"], True)
    times["solve"] = step("simpleFoam", "simpleFoam", [], True)
    out = results(case, info, groups, a.window, a.yaw, a.full, a.openings)
    out.update(mesh=mesh, base_cell_m=a.base, layers=a.layers, iterations=a.iters, averaged_over=a.window,
               seconds=times)
    with open(os.path.join(case, "results.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
