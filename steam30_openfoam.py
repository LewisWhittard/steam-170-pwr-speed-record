"""The OpenFOAM routines the Steam 30-PWR airflow run needs: finding the program, writing its files and reading
what it says back.  Used by steam30_cfd.py.
"""
from __future__ import annotations

import glob
import os
import re
import shutil

RHO = 1.225
NU = 1.5e-5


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


def foam(cls, obj, body):
    return f"FoamFile\n{{\n    version 2.0;\n    format ascii;\n    class {cls};\n    object {obj};\n}}\n{body}\n"


def write(case, rel, text):
    path = os.path.join(case, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)


def vec(*v):
    return "(" + " ".join(f"{x:g}" for x in v) + ")"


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


def mesh_summary(case):
    text = open(os.path.join(case, "logs", "checkMesh.log"), encoding="utf-8", errors="replace").read()
    cells = re.search(r"^\s+cells:\s+(\d+)", text, re.M)
    failed = re.search(r"Failed (\d+) mesh checks", text)
    return dict(cells=int(cells.group(1)) if cells else None, failed_checks=int(failed.group(1)) if failed else 0)
