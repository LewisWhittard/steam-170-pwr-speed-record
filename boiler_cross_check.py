#!/usr/bin/env python3
"""
STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- boiler_cross_check.py
Preliminary open-source concept study.  Not a certified design.

A second opinion on the feed-water-stops runs of boiler_sim.py.  Those use ThermoPower's tube model, which loses track of some
of its water as the last of it boils off (BOILER_SIM.md).  This script runs the same boiler again with the water-and-steam
tube taken from the Modelica Standard Library's pipe instead (boiler_model_msl.mo): the same firing, gas side, metal wall,
flame, feed stop and steam outlet, and ThermoPower's boiling law written out again.  The two are then set side by side.

    python boiler_cross_check.py --thermopower <folder holding ThermoPower's package.mo> [--chart picture.png]
                                 [--full-boiling] [--work <folder to keep the files in>]
    python boiler_cross_check.py --work <the folder of an earlier run> --from-saved [--chart picture.png]
                                           # no solver: work it out and draw it again from that run's saved results
    python boiler_cross_check.py --from-saved --work results/boiler
                                           # the same from the outputs behind the published figures, kept here
                                           # packed (results/README.md)

It builds both models, finds the firing that gives 450 C in ThermoPower's (as boiler_sim.py --water-stops does), runs the cases
in both models a few at a time and compares them.  Run it on mains power.  With --full-boiling it took 35 minutes on an
eight-core laptop: about 4 to build and find the firing, 24 for the longest solve (the standard pipes, all four stopping, which
ended 28 minutes in), and 7 more until ThermoPower's version of the full-boiling case, which got stuck as boiler_sim.py explains,
reached its 30-minute limit.  Without --full-boiling it ends when the last of the other solves does; that was not timed on its
own.  The longest solve took 24 of the 30 minutes that boiler_sim.py allows each (SOLVER_LIMIT), so a slower laptop may need it
raised.
Needs what boiler_sim.py --water-stops needs: OpenModelica (run with 1.27.1) with the Modelica Standard Library 4.1.0,
ThermoPower 4.0.0 (github.com/casella/ThermoPower, commit f8c7b21) and the fluids and iapws packages; matplotlib for --chart.

What the second model does NOT change: the steam tables (both use the Modelica Standard Library's water), the gas side, the
wall, the flame and the boiling law's numbers.  So it checks the tube model, not those.  Nothing is measured.
"""
from __future__ import annotations

import argparse
import copy
import csv
import gzip
import json
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boiler_sim as BS  # noqa: E402

HERE = Path(__file__).resolve().parent
SECOND = "screen_msl_stops"         # the second model's case: its build folder sits beside boiler_sim.py's own
FEED_DIES = 0.2                     # s: how long the feed takes to die (failRamp, the same in both models)
GAP = 20.0                          # s between the starts of two runs: each rewrites its build folder's settings file as it starts
MODELS = (("first", "ThermoPower"), ("second", "Standard pipes"))
CASES = BS.RUNS + BS.EXTRA_RUNS     # (steam held, boiling uptake): one boiler, all four, one boiler with full-rate boiling
ALL_NAMES = dict(BS.PARTS)


# ------------------------------------------------------------------------------------------------- the second model
def second_case(case: BS.Boiler) -> str:
    """boiler_sim.py's own generated case (same sizes, start values and settings), pointed at the second model."""
    text = case.modelica()
    for old, new in ((f"model {case.name}", f"model {SECOND}"), (f"end {case.name};", f"end {SECOND};"),
                     ("Steam170Boiler.ScreenRow", "Steam170BoilerMSL.ScreenRow"),
                     (", water(wnm = 10)", "")):           # ThermoPower's own setting for reversing flow: the standard pipe has none
        if old not in text:
            raise SystemExit(f"boiler_sim.py's case no longer contains {old!r}: boiler_cross_check.py needs bringing up to date")
        text = text.replace(old, new)
    return text


def second_executable(work: Path) -> Path:
    return work / SECOND / (SECOND + (".exe" if os.name == "nt" else ""))


def build_second(case: BS.Boiler, thermopower: Path, work: Path, omc: Path) -> None:
    """Have OpenModelica turn the second model's case into a program."""
    (work / "cases_msl.mo").write_text(second_case(case), encoding="utf-8")
    folder = work / SECOND
    folder.mkdir(exist_ok=True)
    second_executable(work).unlink(missing_ok=True)
    script = ['loadModel(Modelica, {"4.1.0"}); print(getErrorString());']
    for path in (thermopower / "package.mo", HERE / "boiler_model.mo", HERE / "boiler_model_msl.mo", work / "cases_msl.mo"):
        script.append(f'loadFile("{path.as_posix()}"); print(getErrorString());')
    script.append(f'buildModel({SECOND}, stopTime=600, numberOfIntervals=80, tolerance=1e-6, method="dassl", '
                  f'outputFormat="csv", variableFilter="{BS.FILTER_STOPS}"); print(getErrorString());')
    (folder / "build.mos").write_text("\n".join(script) + "\n", encoding="utf-8")
    done = subprocess.run([str(omc), "build.mos"], cwd=folder, env=BS.environment(omc), capture_output=True, text=True,
                          errors="replace")
    (folder / "build.log").write_text(done.stdout + done.stderr, encoding="utf-8")
    if not second_executable(work).is_file():
        raise SystemExit(f"OpenModelica could not build {SECOND}; see build.log in {folder}")


def second_stops(second: BS.Boiler, work: Path, omc: Path, wgas: float, held: float, uptake: str) -> dict:
    """boiler_sim.water_stops, on the second model."""
    t_in, radiation = second.flame(wgas)
    overrides = (f"wGas={wgas:.6f},wGasStart={wgas:.6f},gasInlet={t_in:.3f},gasInletStart={t_in:.3f},"
                 f"radiation={radiation:.1f},radiationStart={radiation:.1f},steamHeld={held:.0f}")
    overrides += next(extra for key, _, extra in BS.UPTAKE if key == uptake)
    if not held:
        # all four stop: the steam outlet takes the form it has when the others hold the pressure until the feed stops (the
        # standard pipes' start-up cannot settle the pressure with the outlet taking steam in proportion to it).  Both forms
        # give the same flow at the settled state; see SteamOutlet in boiler_model_msl.mo.
        overrides += f",steam.stiffUntil={BS.STOP_AT:.1f}"
    done, rows = BS.simulate(second, work, omc, overrides, BS.STOP_AT + BS.FOLLOW, BS.STEP, f"{uptake}{held:.0f}.csv")
    if len(rows) < 3:
        raise SystemExit(f"{second.name} did not run: {done.stdout[-1500:]}{done.stderr[-500:]}")
    data = {n: [float(r[i]) for r in rows[1:]] for i, n in enumerate(rows[0])}
    data["_ended"] = done.stdout[-600:] if done.returncode else ""
    return data


# ------------------------------------------------------------------------------------------------- running and loading
def run_all(case: BS.Boiler, second: BS.Boiler, work: Path, omc: Path, wgas: float, cases: tuple) -> dict:
    """Every case in both models, several at a time, the ones that take longest first.  Two starts are GAP s apart at least."""
    lock, last = threading.Lock(), [-1e9]
    order = [("second", 0.0, "falls"), ("first", 1.0, "full"), ("second", 1.0, "full"),
             ("first", 1.0, "falls"), ("first", 0.0, "falls"), ("second", 1.0, "falls")]

    def job(model: str, held: float, uptake: str):
        with lock:
            wait = last[0] + GAP - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            last[0] = time.monotonic()
        label = f"{dict(MODELS)[model]}, {'one boiler' if held else 'all four'}{', full-rate boiling' if uptake == 'full' else ''}"
        print(f"  started:  {label}", flush=True)
        try:
            data = (BS.water_stops(case, work, omc, wgas, held, uptake) if model == "first"
                    else second_stops(second, work, omc, wgas, held, uptake))
        except SystemExit as failed:                   # one that did not run must not stop the others
            print(f"  FAILED:   {label}: {failed}", flush=True)
            return (model, held, uptake), None
        print(f"  finished: {label}" + ("  (stopped early)" if data["_ended"] else ""), flush=True)
        return (model, held, uptake), data

    wanted = [t for t in order if (t[1], t[2]) in cases]
    workers = max(2, min(len(wanted), (os.cpu_count() or 4) - 2))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        done = list(pool.map(lambda t: job(*t), wanted))
    return {key: data for key, data in done if data is not None}


def load_saved(work: Path, case: BS.Boiler, cases: tuple) -> dict:
    """The runs an earlier go left in its work folder, or packed copies of them (.csv.gz, as kept in results/boiler)."""
    runs = {}
    for model, folder in (("first", case.name), ("second", SECOND)):
        for held, uptake in cases:
            path = work / folder / f"{uptake}{held:.0f}.csv"
            packed = path.with_name(path.name + ".gz")
            if not path.is_file() and not packed.is_file():
                continue
            with (path.open(newline="") if path.is_file() else gzip.open(packed, "rt", newline="")) as f:
                rows = [r for r in csv.reader(f) if r]
            rows = [r for r in rows if len(r) == len(rows[0])]          # a run that was cut short can leave half a line
            if len(rows) < 3:
                continue
            data = {n: [float(r[i]) for r in rows[1:]] for i, n in enumerate(rows[0])}
            data["_ended"] = "" if data["time"][-1] >= BS.STOP_AT + BS.FOLLOW - 0.5 else "stopped early"
            runs[model, held, uptake] = data
    return runs


# ------------------------------------------------------------------------------------------------- working it out
def books(case: BS.Boiler, data: dict) -> tuple[list[float], list[float]]:
    """Time, and the water in the tubes less the feed that went in plus the steam that left, from the first row on (kg).
    Water is neither made nor lost, so this should stay at zero."""
    t = data["time"]
    mass = [sum(data[f"{n}.water.M"][i] for n in case.path) for i in range(len(t))]
    feed = [case.mw * (1.0 if x <= BS.STOP_AT else max(1.0 - (x - BS.STOP_AT) / FEED_DIES, 0.0)) for x in t]
    out = data["steam.flange.m_flow"]
    total, drift = 0.0, [0.0]
    for i in range(1, len(t)):
        total += 0.5 * (feed[i] + feed[i - 1] - out[i] - out[i - 1]) * (t[i] - t[i - 1])
        drift.append(mass[i] - mass[0] - total)
    return t, drift


def jumps(case: BS.Boiler, data: dict, floor_g: float = 5.0) -> list[tuple[float, str, float]]:
    """Sudden changes of water in one tube: (seconds after the stop, tube, grams) where one step changes it by this much more
    than its neighbours' steps would."""
    t, found = data["time"], []
    for bank in case.path:
        m = data[f"{bank}.water.M"]
        rate = [None] + [((m[i] - m[i - 1]) / (t[i] - t[i - 1]) if t[i] > t[i - 1] else 0.0) for i in range(1, len(t))]
        for i in range(4, len(t) - 3):
            near = [rate[k] for k in range(i - 3, i + 4) if k != i and rate[k] is not None]
            excess = (rate[i] - statistics.median(near)) * (t[i] - t[i - 1])
            if abs(excess) * 1e3 >= floor_g:
                found.append((t[i] - BS.STOP_AT, bank, excess * 1e3))
    return sorted(found)


def at_rest(case: BS.Boiler, data: dict) -> tuple[float, float, float]:
    """From the first row: water held in all the tubes (kg), in the row facing the flame (kg), steam temperature (C)."""
    n = sum(1 for k in data if k.startswith("sh.water.T["))
    return (sum(data[f"{b}.water.M"][0] for b in case.path), data["lit.water.M"][0], data[f"sh.water.T[{n}]"][0] - 273.15)


def work_out(case: BS.Boiler, runs: dict, wgas: float) -> dict:
    """The hottest metal over time for every run, with each assumption about the wall drying (boiler_sim.FILMS)."""
    found = {}
    for key, data in sorted(runs.items()):
        for film, _ in BS.FILMS:
            started = time.time()
            found[key + (film,)] = dict(time=data["time"], temps=BS.hot_spots(case, data, wgas, film))
            print(f"  worked out {dict(MODELS)[key[0]]}, {key[1]:.0f}, {key[2]}, {film} ({time.time() - started:.0f} s)", flush=True)
    return found


def say(v) -> str:
    return "-" if v is None else f"{v:.1f}"


def report(case: BS.Boiler, runs: dict, found: dict) -> None:
    print("\nAT REST (the first row of each run)")
    rest = {m: at_rest(case, runs[m, 1.0, "falls"]) for m, _ in MODELS if (m, 1.0, "falls") in runs}
    if len(rest) == 2:
        (a, b, c), (d, e, f) = rest["first"], rest["second"]
        print(f"   water held in all the tubes   {a:6.2f} kg   {d:6.2f} kg   (ThermoPower, standard pipes)")
        print(f"   water held in the water row   {b * 1e3:6.0f} g    {e * 1e3:6.0f} g")
        print(f"   steam leaves at               {c:6.1f} C    {f:6.1f} C")
    for held, uptake in CASES:
        have = [m for m, _ in MODELS if (m, held, uptake) in runs]
        if not have:
            continue
        title = dict(BS.SCENARIOS)[held].upper() + (f"; AGAIN, BUT {BS.UPTAKE_TEXT[uptake].upper()}" if BS.UPTAKE_TEXT[uptake] else "")
        print(f"\n{title}")
        for m in have:
            d = runs[m, held, uptake]
            t, drift = books(case, d)
            sudden = [f"{s:.2f} s {ALL_NAMES[b]} {g:+.0f} g" for s, b, g in jumps(case, d)[:4]]
            print(f"   {dict(MODELS)[m]:15s} followed {t[-1] - BS.STOP_AT:4.1f} s{'  (STOPPED EARLY)' if d['_ended'] else ''}; "
                  f"water not accounted for {drift[-1] * 1e3:+6.1f} g at the end, largest {max(drift, key=abs) * 1e3:+6.1f} g; "
                  f"sudden changes of 5 g or more: {', '.join(sudden) if sudden else 'none'}")
        print("   first past 580 C, seconds after the stop" + " " * 12 + "".join(f"{n:>16s}" for m, n in MODELS if m in have))
        for film, text in BS.FILMS:
            print(f"     {text}")
            for bank, part in BS.PARTS:
                cells = []
                for m in have:
                    d = runs[m, held, uptake]
                    over = BS.first_over(d["time"], found[m, held, uptake, film]["temps"][bank], BS.LIMIT_C)
                    cells.append(say(over) if over is not None else ("not reached" if d["_ended"] else "stays under"))
                print(f"       {part:14s}" + " " * 40 + "".join(f"{c:>16s}" for c in cells))


# ------------------------------------------------------------------------------------------------- the picture
def cross_chart(case: BS.Boiler, runs: dict, found: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#666666", "ytick.color": "#666666"})
    shown, top = 30.0, 800.0
    fig, axes = plt.subplots(2, 2, figsize=(10.0, 7.6), dpi=150, sharex=True)
    parts = (("lit", "Water row", "#257de0"), ("sh", "Superheater", "#f47230"), ("ev", "Evaporator", "#00b894"))
    titles = {1.0: "One boiler loses its water", 0.0: "All the water stops"}
    grey = {"first": "#4d4d4d", "second": "#191919"}
    line = {"first": dict(linewidth=1.5, linestyle=(0, (4, 2)), zorder=4),
            "second": dict(linewidth=2.4, linestyle="-", zorder=3)}
    low, high = 0.0, 0.0
    for col, (held, _) in enumerate(BS.SCENARIOS):
        above, below = axes[0][col], axes[1][col]
        crossed, worst = {}, {}
        for model, _ in reversed(MODELS):                          # the thick solid line first, the dashed one over it
            if (model, held, "falls") not in runs:
                continue
            data = runs[model, held, "falls"]
            case_found = found[model, held, "falls", "maps"]
            t = [v - BS.STOP_AT for v in case_found["time"]]
            for bank, label, colour in parts:
                above.plot(t, case_found["temps"][bank], color=colour, **line[model])
                over = BS.first_over(case_found["time"], case_found["temps"][bank], BS.LIMIT_C)
                if bank == "lit":
                    crossed[model] = over
                if over is not None and over < shown:
                    above.plot([over], [BS.LIMIT_C], marker="o", markersize=7, linestyle="none", zorder=6,
                               markerfacecolor=colour if model == "second" else "white",
                               markeredgecolor="white" if model == "second" else colour,
                               markeredgewidth=1.5 if model == "second" else 1.8)
            tt, drift = books(case, data)
            grams = [v * 1e3 for v in drift]
            low, high = min(low, min(grams)), max(high, max(grams))
            worst[model] = max(abs(g) for g in grams)
            below.plot([v - BS.STOP_AT for v in tt], grams, color=grey[model], **line[model])
            big = [j for j in jumps(case, data) if abs(j[2]) >= 20.0]
            if model == "first" and big:
                when = big[0][0]
                at_that = next(g for v, g in zip(tt, grams) if v - BS.STOP_AT >= when - 1e-9)
                below.annotate(f"{when:.1f} s: one step, and the model\nends {abs(grams[-1]):.0f} g short",
                               xy=(when, at_that), xytext=(when + 3.0, at_that * 0.55), fontsize=9, color="#191919",
                               arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.9), zorder=7)
        words = [f"{ {'first': 'ThermoPower', 'second': 'the standard pipes'}[m] } {crossed[m]:.1f} s" if crossed.get(m) is not None
                 else f"{ {'first': 'ThermoPower', 'second': 'the standard pipes'}[m] } not within the run" for m, _ in MODELS if m in crossed]
        above.text(0.02, 0.965, "Water row first passes 580 °C at\n" + ", ".join(words), transform=above.transAxes, ha="left",
                   va="top", fontsize=9, color="#191919", zorder=8, linespacing=1.4)
        if worst.get("second") is not None:
            quiet = worst["second"] if worst.get("first", 0.0) >= 5.0 else max(worst.values())
            below.text(shown - 0.4, 9, (f"Standard pipes: within {quiet:.1f} g" if worst.get("first", 0.0) >= 5.0
                                        else f"Both models: within {quiet:.1f} g"), ha="right", fontsize=9, zorder=8)
        above.set_title(titles[held], loc="left", fontsize=11)
        above.axhline(BS.LIMIT_C, color="#4d4d4d", linewidth=1.1, linestyle=(0, (4, 3)), zorder=2)
        above.set_ylim(200, top)
        below.axhline(0.0, color="#c2c2c2", linewidth=1.0, zorder=1)
        below.set_title("Water the model cannot account for" + (", one boiler" if held else ", all four"), loc="left", fontsize=11)
        below.set_xlabel("Seconds after the water stops, burner left on")
        for ax in (above, below):
            ax.set_xlim(-1, shown)
            ax.grid(color="#e7e7e7", linewidth=0.8)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color("#c2c2c2")
    margin = 0.12 * max(high - low, 20.0)
    for below in axes[1]:
        below.set_ylim(low - margin, high + margin)
    axes[0][0].set_ylabel("Hottest tube metal, middle of the wall (°C)")
    axes[1][0].set_ylabel("Grams: water in the tubes, less feed in,\nplus steam out")
    axes[0][0].text(-0.6, BS.LIMIT_C + 12, "limit about 580 °C", fontsize=8.5, color="#4d4d4d", zorder=6)
    fig.suptitle("Two tube models of one boiler: much the same times, except for one line", x=0.012, ha="left", fontsize=12.5)
    key = [Line2D([], [], color=c, linewidth=2.4, label=n) for _, n, c in parts]
    key += [Line2D([], [], color="#4d4d4d", linewidth=1.5, linestyle=(0, (4, 2)), label="ThermoPower (open dots)"),
            Line2D([], [], color="#191919", linewidth=2.4, label="Standard-library pipes (filled dots)")]
    fig.legend(handles=key, loc="upper left", bbox_to_anchor=(0.006, 0.945), ncol=5, frameon=False, fontsize=9.5,
               columnspacing=1.4, handlelength=2.2)
    fig.text(0.99, 0.01, "Top: the water row drawn with the flow-map assumption, dots where each line first passes about 580 °C. "
             "Each model is one boiler at full power.\nThe flame, the drying of the wall and the hot side are assumptions, and both models "
             "use the same steam tables. Nothing here is measured.", ha="right", fontsize=8.0, color="#666666")
    fig.subplots_adjust(left=0.085, right=0.985, top=0.865, bottom=0.115, wspace=0.09, hspace=0.30)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(description="Run the Steam 170-PWR feed-water-stops cases in a second tube model and compare.")
    ap.add_argument("--thermopower", default=os.environ.get("THERMOPOWER"), help="folder holding ThermoPower's package.mo")
    ap.add_argument("--work", help="folder for OpenModelica's build files and the results (default: a temporary one)")
    ap.add_argument("--chart", help="write the picture here")
    ap.add_argument("--full-boiling", action="store_true",
                    help="also the case with the boiling banks taking heat at the full rate however slowly the water moves "
                         "(ThermoPower's version of it can get stuck and is then stopped after 30 minutes)")
    ap.add_argument("--from-saved", action="store_true",
                    help="run no solver: work out and draw again from the results an earlier run left in --work")
    args = ap.parse_args()
    cases = CASES if args.full_boiling or args.from_saved else BS.RUNS
    case = BS.Boiler("screen", built=True, stops=True)
    second = copy.copy(case)
    second.name = SECOND
    if args.from_saved:
        if not args.work or not (Path(args.work) / "cross_check.json").is_file():
            raise SystemExit("--from-saved needs --work: the folder of an earlier run of this script (it holds cross_check.json)")
        work = Path(args.work).resolve()
        wgas = json.loads((work / "cross_check.json").read_text(encoding="utf-8"))["wgas"]
        runs = load_saved(work, case, cases)
    else:
        if not args.thermopower or not (Path(args.thermopower) / "package.mo").is_file():
            raise SystemExit("give --thermopower: the folder holding ThermoPower's package.mo")
        thermopower, omc = Path(args.thermopower).resolve(), BS.find_omc()
        work = Path(args.work).resolve() if args.work else Path(tempfile.mkdtemp(prefix="steam170_cross_check_"))
        work.mkdir(parents=True, exist_ok=True)
        boiler = BS.Boiler("screen", built=True)
        print("building the models with OpenModelica ...", flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            builds = [pool.submit(BS.build, [boiler, case], thermopower, work, omc),
                      pool.submit(build_second, case, thermopower, work, omc)]
            for b in builds:
                b.result()
        steady = BS.hold_steam_temperature(boiler, work, omc, 1.0)
        wgas = steady["wgas"]
        (work / "cross_check.json").write_text(json.dumps(dict(wgas=wgas, firing=steady["firing"], steam_c=steady["t_out"])),
                                               encoding="utf-8")
        print(f"full power first (ThermoPower): firing {steady['firing']:.1%}, steam {steady['t_out']:.0f} C.  "
              f"Both models are run at that firing.", flush=True)
        print("stopping the water, both models, a few runs at a time ...", flush=True)
        started = time.time()
        runs = run_all(case, second, work, omc, wgas, cases)
        print(f"the runs took {(time.time() - started) / 60:.1f} minutes", flush=True)
    if not runs:
        raise SystemExit("no run finished")
    print("working out the hottest metal ...", flush=True)
    found = work_out(case, runs, wgas)
    report(case, runs, found)
    if args.chart:
        if all((m, h, "falls") in runs for m, _ in MODELS for h, _ in BS.RUNS):
            cross_chart(case, runs, found, Path(args.chart))
            print("\npicture written")
        else:
            print("\nno picture: it needs both models' two main cases")
    print(f"\nwork folder: {work}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
