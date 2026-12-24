"""Independent arithmetic checks for the 24 December Steam 30-PWR study.

Run with plain Python. To also screen the saved scene for selected intersections,
run blender -b Steam30_PWR.blend --python-exit-code 1 -P steam30_cross_check.py
No files are written. Agreement checks the calculation, not the vehicle.
"""
import json
import math
from pathlib import Path
import statistics
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
import steam30_sizing as model


def check(label, observed, expected, tolerance):
    if not math.isclose(observed, expected, abs_tol=tolerance, rel_tol=0):
        raise ValueError(f"{label}: {observed} differs from {expected} by more than {tolerance}")


def airflow():
    folder = ROOT / "results" / "airflow" / "steam30"
    summary = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    data = folder / "postProcessing" / "forces_total" / "0" / "coefficient.dat"
    rows = []
    for line in data.read_text(encoding="utf-8").splitlines():
        if line.startswith("# Time"):
            columns = line[1:].split()
        elif line.strip() and not line.startswith("#"):
            rows.append(dict(zip(columns, map(float, line.split()))))
    if [r["Time"] for r in rows] != list(range(1, summary["iterations"] + 1)):
        raise ValueError("Missing or repeated force samples")
    tail = rows[-summary["averaged_over"]:]
    # Aref = 1 m2. Double the half-car force areas before averaging.
    drag = [2 * r["Cd"] for r in tail]
    lift = statistics.mean(2 * r["Cl"] for r in tail)
    mid = len(drag) // 2
    mean = statistics.mean(drag)
    spread = statistics.pstdev(drag)
    drift = statistics.mean(drag[mid:]) - statistics.mean(drag[:mid])
    for key, value in (("cda", mean), ("lift_area", lift), ("spread", spread), ("drift", drift)):
        check(key, value, summary["total"][key], 0.000005)
    v = summary["speed_mph"] * 0.44704
    q = 0.5 * 1.225 * v**2
    cd = mean / (0.240 * 0.207)
    check("drag N", q * mean, summary["drag_n"], 0.005)
    check("Cd", cd, summary["cd_on_body_frontal"], 0.0005)
    check("sizing Cd", cd, model.CD, 0.005)
    print(f"Last {len(tail)} samples: CdA {mean:.7f} m2, Cd {cd:.5f}, drag {q*mean:.3f} N, lift {q*lift:.3f} N")
    print(f"Relative standard deviation {spread/mean:.2%}, change between half-window means {drift/mean:.2%}")


def integrate(power, v_end, mass, spin, cd=0.57, rho=model.RHO_AIR):
    """Composite Simpson quadrature split where power replaces adhesion as the limit."""
    limit = 0.15 * mass * 9.81
    rolling = 0.012 * mass * 9.81
    k = 0.5 * rho * cd * 0.240 * 0.207
    if power <= v_end * (rolling + k * v_end**2):
        return None
    split = min(power / limit, v_end)
    seconds = distance = 0.0
    n = 8192
    for lo, hi in ((0, split), (split, v_end)):
        if hi <= lo:
            continue
        step = (hi - lo) / n
        for i in range(n + 1):
            speed = lo + step * i
            force = limit if lo == 0 else power / speed
            weight = 1 if i in (0, n) else 4 if i % 2 else 2
            dt = step * weight / 3 * (mass + spin) / (force - rolling - k * speed**2)
            seconds += dt
            distance += speed * dt
    return distance, seconds


def performance():
    r = model.sizing()
    mass, spin = r["mass_kg"], r["spin_kg"]
    for mph, runs in ((30, r["name_runs"]), (35, r["runs"])):
        v = mph * 1609.344 / 3600
        hold = v * (mass * 9.81 * 0.012 + 0.5 * model.RHO_AIR * 0.57 * 0.240 * 0.207 * v**2)
        print(f"{mph} mph: {hold:.2f} W, {(mass+spin)*v**2/2:.0f} J with rotation, "
              f"ideal stop {v**2/(2*0.15*9.81):.2f} m, delayed 0.10 g stop {v+v**2/(2*0.10*9.81):.2f} m")
        for power in (100, 200, 400):
            result = integrate(power, v, mass, spin)
            if result is None:  # added after the review: the power cannot hold this speed
                if runs[power] is not None:
                    raise ValueError(f"{power} W to {mph} mph should be out of reach")
                print(f"  {power} W: never")
                continue
            metres, seconds = result
            print(f"  {power} W: {metres:.3f} m in {seconds:.3f} s")
            check("run-up m", runs[power][0], metres, 0.1)
            check("run-up s", runs[power][1], seconds, 0.01)
        print(f"  200 W with Cd 0.8: {integrate(200, v, mass, spin, cd=0.8)[0]:.2f} m")
        print(f"  100 W with CFD air density: {integrate(100, v, mass, spin, rho=1.225)}")
    # Added after the review: the study's "even pull" run-ups, against the closed form for a constant force.
    rolling, k = 0.012 * mass * 9.81, 0.5 * model.RHO_AIR * 0.57 * 0.240 * 0.207
    for mph, runs in ((30, r["name_runs_even"]), (35, r["runs_even"])):
        v = mph * 1609.344 / 3600
        for power in (100, 200, 400):
            force = min(0.15 * mass * 9.81, power / (35 * 1609.344 / 3600))
            if force <= rolling + k * v**2:
                if runs[power] is not None:
                    raise ValueError(f"even pull, {power} W to {mph} mph should be out of reach")
                continue
            metres = (mass + spin) / (2 * k) * math.log((force - rolling) / (force - rolling - k * v**2))
            print(f"  even pull, {power} W to {mph} mph: {metres:.1f} m")
            check("even-pull run-up m", runs[power][0], metres, 0.1)
    check("hold W", r["hold_w"], hold, 0.001)
    check("water g/s", r["water_g_s"], 200 / (0.85 * 0.044 * (3024.2 - 63)), 0.001)
    check("burner kW", r["burner_kw"], 0.2 / (0.85 * 0.044 * 0.60), 0.001)
    print("At equilibrium, run_up should return None. Actual result:",
          model.run_up(r["hold_w"], mass, spin, r["cda"]))


def scene():
    import bpy
    from mathutils.bvhtree import BVHTree

    graph = bpy.context.evaluated_depsgraph_get()
    objects = bpy.context.scene.objects
    # The generated meshes have their coordinates baked in. Transform to world
    # space as well so that moving a part in the saved scene is respected.
    trees = {}

    def tree(name):
        if name not in trees:
            obj = objects[name].evaluated_get(graph)
            mesh = obj.to_mesh()
            try:
                trees[name] = BVHTree.FromPolygons([obj.matrix_world @ v.co for v in mesh.vertices],
                                                   [p.vertices[:] for p in mesh.polygons])
            finally:
                obj.to_mesh_clear()
        return trees[name]

    for part, others in (("disc", ["plate.001", "cradle", "rubber_block", "tank_floor", "controller"]),
                         ("disc.001", ["plate"]), ("brake_cable", ["tank_floor", "controller", "receiver"]),
                         ("brake_cable.001", ["bypass_servo"]), ("pivot", ["plate.001"])):
        print(part, "touches or crosses", [other for other in others if tree(part).overlap(tree(other))])


if __name__ == "__main__":
    airflow()
    performance()
    if "bpy" in sys.modules:
        scene()
