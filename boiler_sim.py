#!/usr/bin/env python3
"""
STEAM 170-PWR (POWER-TO-WEIGHT RATIO) -- boiler_sim.py
Preliminary open-source concept study.  Not a certified design.

Runs ONE of the four boilers in a published power-station simulation library, ThermoPower (Politecnico di Milano), under
OpenModelica.  The library follows the water along the tube in pieces, boiling and superheating it as it goes, with the
gas heating it from outside.  boiler_model.mo is the boiler; this script puts in the tube sizes, lengths and gas-side
figures from boiler_sizing.py, runs three layouts of the row facing the flame, and finds the firing that gives 450 C.

    python boiler_sim.py --thermopower <folder holding ThermoPower's package.mo> [--chart picture.png]
    python boiler_sim.py --water-stops --thermopower <the same> [--chart picture.png] [--full-boiling]
                                           # the design with its feed water stopping while the burner stays lit
    python boiler_sim.py --formulas        # only the checks that need no OpenModelica (pip install ht iapws): the
                                           # sizing's formulas against the ht library, and the front water row

Needs OpenModelica (run with 1.27.1) with the Modelica Standard Library 4.1.0, and ThermoPower 4.0.0
(github.com/casella/ThermoPower, commit f8c7b21).  matplotlib is needed only for --chart, and --water-stops needs the
fluids and iapws packages.

What the library does NOT supply, and is therefore still assumption: the flame (its radiation and gas temperature),
the gas-side heat transfer (textbook correlations in boiler_sizing.py), the boiling coefficient, and how much hotter
the side of a tube facing the flame runs than the average round it, and, when the water stops, when the inside of the
wall dries.  Steady running and the water stopping; no warming up, no surging.  Nothing is measured.
"""
from __future__ import annotations

import argparse
import csv
import glob
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boiler_sizing as B  # noqa: E402
import stoke_bank_sim as S  # noqa: E402

HERE = Path(__file__).resolve().parent
LIMIT_C = 580.0                     # what the 2.6 mm wall is good for (engineering_challenges.md 7.4, second-hand)
SOLVER_LIMIT = 1800                 # s one solve may take: the longest here takes about 8 minutes, so one still going has stuck
TARGET_K = 450.0 + 273.15           # steam temperature the firing is set to give
NODES = dict(eco=11, ev=16, sh=9, lit=11)
LAYOUTS = {                          # key: (Modelica class, sizing options, banks in the order the water meets them)
    "drawn": ("AsDrawn", dict(screen_row=False, sh_turned=False), ("eco", "ev", "sh", "lit")),
    "turned": ("TurnedRound", dict(screen_row=False), ("eco", "ev", "lit", "sh")),
    "screen": ("ScreenRow", dict(screen_row=True), ("eco", "lit", "ev", "sh")),
}
NAMES = {"drawn": "Superheater faces the flame,\nsteam leaves there",
         "turned": "Superheater faces the flame,\nturned round",
         "screen": "A row of boiling-water tube\nfaces the flame (the design)"}
FILTER = ".*water[.][Th][[].*|.*tube[.]ext[.][TQ][[].*|eco[.]gas[.]T[[].*|feed[.]flange[.]p"
FILTER_STOPS = (".*water[.](T|x|wbar)[[].*|.*water[.](p|M)|.*tube[.]ext[.][TQ][[].*|"
                "steam[.]flange[.]m_flow")


# ------------------------------------------------------------------------------------------------- numbers from sizing
class Boiler:
    """One layout: the sizing's figures turned into the model's settings."""

    def __init__(self, key: str, built: bool, finer: int = 1, stops: bool = False):
        self.key, self.built, self.finer, self.stops = key, built, finer, stops
        self.cls, options, self.path = LAYOUTS[key]
        self.d = replace(B.Design(), **options)
        self.c = S.Cycle()
        self.r = B.size(self.d, self.c)
        self.props = S.cycle_properties(self.c)
        self.mw = self.c.mdot_full / B.N_BOILERS
        self.mg = self.r["mg"]
        self.face = self.d.face_w * self.d.face_h
        self.name = f"{key}_{'built' if built else 'check'}" + (f"_x{finer}" if finer > 1 else "")
        self.name += "_stops" if stops else ""
        self.banks = {bank: self.bank(bank) for bank in self.path}

    def zone_of(self, bank: str) -> str:
        if bank == "lit":
            return "scr" if self.d.screen_row else "sh"
        return bank

    def length(self, bank: str) -> float:
        margin = 1.0 if self.built else self.d.area_margin
        if bank == "lit":
            return self.r["row_m"]                       # one row of tubes, whatever the margin
        whole = self.r["zones"][bank]["length"] / margin
        return whole - self.r["row_m"] if bank == "sh" and not self.d.screen_row else whole

    def bank(self, bank: str) -> dict:
        d, z = self.d, self.r["zones"][self.zone_of(bank)]
        od, wall = z["od"] / 1000.0, z["t"] / 1000.0
        di = od - 2 * wall
        r_wall = od * math.log(od / di) / (2 * B.K_WALL)
        r_gas = 1.0 / z["u"] - r_wall - od / (di * z["h_in"])
        g = self.mw / (math.pi / 4 * di ** 2)

        def inside(mu, k, pr):                           # Dittus-Boelter, the sizing's own properties
            return 0.023 * (g * di / mu) ** 0.8 * pr ** 0.4 * k / di

        base = 0.681 if z["fins"] else 0.6
        bare = math.pi / 4 * (od ** 2 - di ** 2) * B.RHO_STEEL
        return dict(od=od, di=di, length=self.length(bank), hGas=1.0 / r_gas,
                    exponent=base / (1.0 + d.fouling * z["h_out"]),       # the fouling layer does not change with flow
                    mass_factor=z["mass"] / (z["length"] * d.bend_mass) / bare,
                    h_liquid=inside(1.6e-4, 0.66, 1.07), h_steam=inside(2.4e-5, 0.066, 1.05),
                    dp=z["dp_w"] * self.length(bank) / z["length"], depth=max(z["depth"], 0.03),
                    gas_area=self.face * (1.0 - od / (d.st * od)), tg=z["tg"], fins=z["fins"], n=NODES[bank])

    def start_gas(self) -> float:
        """Gas flow the runs start from: about what gives 450 C with this much tube."""
        return (0.95 if self.built else 1.0) * self.mg

    def flame(self, wgas: float) -> tuple[float, float]:
        """(gas temperature K after the flame's radiation, radiation W) at a gas flow, by the sizing's own sums."""
        h_flame, ts = B.gas_h(self.r["t_flame"]), S.tsat_k(self.c.p1_mpa)
        t = self.r["t_flame"]
        for _ in range(60):
            q = self.d.flame_emissivity * 5.67e-8 * self.face * (t ** 4 - (ts + 20.0) ** 4)
            t = 0.5 * (t + B.gas_t(h_flame - q / wgas / 1000.0))
        return t, q

    def starts(self) -> dict:
        """Starting guesses: water enthalpy (J/kg), pressure (Pa) and wall temperature (K) for each bank."""
        p, h_fw, h1 = self.c.p1_mpa, self.props["h_fw"] * 1000.0, self.props["h1"] * 1000.0
        ts = S.tsat_k(p)
        hf, hg = S.region1_hs(p, ts)[0] * 1000.0, S.region2_hs(p, ts)[0] * 1000.0
        mid = dict(drawn=hg + 0.25 * (h1 - hg), turned=hg + 0.75 * (h1 - hg), screen=hf + 0.27 * (hg - hf))[self.key]
        ends = dict(eco=(h_fw, hf))
        if self.key == "drawn":
            ends.update(ev=(hf, hg), sh=(hg, mid), lit=(mid, h1))
        elif self.key == "turned":
            ends.update(ev=(hf, hg), lit=(hg, mid), sh=(mid, h1))
        else:
            ends.update(lit=(hf, mid), ev=(mid, hg), sh=(hg, h1))
        out, pressure = {}, p * 1e6
        water_k = dict(eco=ts - 100.0, ev=ts, lit=ts if self.key == "screen" else ts + 90.0, sh=ts + 120.0)
        for bank in reversed(self.path):
            out[bank] = dict(h=ends[bank], p=pressure, wall=water_k[bank] + 60.0)
            pressure += self.banks[bank]["dp"]
        return out

    def modelica(self) -> str:
        wgas = self.start_gas()
        t_in, radiation = self.flame(wgas)
        starts = self.starts()
        parts = [f"wWater = {self.mw:.6f}", f"wGas = {wgas:.6f}", f"gasInlet = {t_in:.3f}",
                 f"radiation = {radiation:.1f}", f"wWaterStart = {self.mw:.6f}", f"wGasStart = {wgas:.6f}",
                 f"gasInletStart = {t_in:.3f}", f"radiationStart = {radiation:.1f}",
                 f"feedEnthalpy = {self.props['h_fw'] * 1000.0:.1f}", f"steamPressure = {self.c.p1_mpa * 1e6:.1f}"]
        for bank, b in self.banks.items():
            s = starts[bank]
            nodes = self.finer * (b["n"] - 1) + 1
            m = dict(N=nodes, tubeLength=f"{b['length']:.4f}", od=f"{b['od']:.5f}", di=f"{b['di']:.5f}",
                     massFactor=f"{b['mass_factor']:.4f}", hLiquid=f"{b['h_liquid']:.1f}",
                     hBoiling=f"{self.d.h_boil:.1f}", hSteam=f"{b['h_steam']:.1f}", wWaterFull=f"{self.mw:.6f}",
                     hStartIn=f"{s['h'][0]:.1f}", hStartOut=f"{s['h'][1]:.1f}", wallStart=f"{s['wall']:.1f}",
                     pStart=f"{s['p']:.1f}", dpFull=f"{max(b['dp'], 2e4):.0f}",
                     hGas=f"{b['hGas']:.3f}", gasExponent=f"{b['exponent']:.4f}",
                     wGasFull=f"{self.mg:.6f}")
            if bank != "lit":
                m.update(gasArea=f"{b['gas_area']:.4f}", depth=f"{b['depth']:.4f}",
                         gasStartIn=f"{b['tg'][0]:.1f}", gasStartOut=f"{b['tg'][1]:.1f}")
            extra = ["water(wnm = 10)"] if self.stops else []        # see below: flow may run backwards for a moment
            parts.append(f"{bank}(" + ", ".join([f"{k} = {v}" for k, v in m.items()] + extra) + ")")
        if self.stops:
            # as the last water goes, steam can run backwards for a moment, which the library otherwise refuses
            parts += [f"failTime = {STOP_AT}", "system(allowFlowReversal = true)"]
        body = ",\n    ".join(parts)
        return f"model {self.name}\n  extends Steam170Boiler.{self.cls}(\n    {body});\nend {self.name};\n"


# ------------------------------------------------------------------------------------------------- OpenModelica
def find_omc() -> Path:
    homes = [os.environ.get("OPENMODELICAHOME")] + sorted(glob.glob(r"C:\Program Files\OpenModelica*"), reverse=True)
    for home in homes:
        if home and (Path(home) / "bin" / "omc.exe").is_file():
            return Path(home) / "bin" / "omc.exe"
    found = shutil.which("omc")
    if found:
        return Path(found)
    raise SystemExit("OpenModelica's omc was not found: set OPENMODELICAHOME")


def environment(omc: Path) -> dict:
    home = omc.parent.parent
    extra = [home / "bin", home / "tools" / "msys" / "ucrt64" / "bin", home / "tools" / "msys" / "mingw64" / "bin"]
    env = dict(os.environ, OPENMODELICAHOME=str(home))
    env["PATH"] = os.pathsep.join([str(p) for p in extra if p.is_dir()] + [env.get("PATH", "")])
    return env


def build(boilers: list[Boiler], thermopower: Path, work: Path, omc: Path) -> None:
    """Have OpenModelica turn each case into a program, several at a time."""
    (work / "cases.mo").write_text("".join(b.modelica() for b in boilers), encoding="utf-8")

    def one(b: Boiler) -> None:
        folder = work / b.name
        folder.mkdir(exist_ok=True)
        executable(work, b).unlink(missing_ok=True)
        script = ['loadModel(Modelica, {"4.1.0"}); print(getErrorString());']
        for path in (thermopower / "package.mo", HERE / "boiler_model.mo", work / "cases.mo"):
            script.append(f'loadFile("{path.as_posix()}"); print(getErrorString());')
        script.append(f'buildModel({b.name}, stopTime=600, numberOfIntervals=80, tolerance=1e-6, method="dassl", '
                      f'outputFormat="csv", variableFilter="{FILTER_STOPS if b.stops else FILTER}"); '
                      f'print(getErrorString());')
        (folder / "build.mos").write_text("\n".join(script) + "\n", encoding="utf-8")
        done = subprocess.run([str(omc), "build.mos"], cwd=folder, env=environment(omc), capture_output=True,
                              text=True, errors="replace")
        (folder / "build.log").write_text(done.stdout + done.stderr, encoding="utf-8")

    with ThreadPoolExecutor(max_workers=workers()) as pool:
        list(pool.map(one, boilers))
    missing = [b.name for b in boilers if not executable(work, b).is_file()]
    if missing:
        raise SystemExit(f"OpenModelica could not build {', '.join(missing)}; see build.log in their folders")


def workers() -> int:
    return max(1, min(4, (os.cpu_count() or 2) // 2))


def executable(work: Path, b: Boiler) -> Path:
    exe = work / b.name / (b.name + (".exe" if os.name == "nt" else ""))
    return exe


def simulate(b: Boiler, work: Path, omc: Path, overrides: str, stop: float, step: float, name: str):
    """Run a built case; give back the process and the rows of its results."""
    folder = work / b.name
    settings = folder / f"{b.name}_init.xml"          # the run length can only be set in this file
    text = settings.read_text(encoding="utf-8")
    text = re.sub(r'(stopTime\s*=\s*)"[^"]*"', rf'\g<1>"{stop:.0f}"', text, count=1)
    text = re.sub(r'(stepSize\s*=\s*)"[^"]*"', rf'\g<1>"{step}"', text, count=1)
    settings.write_text(text, encoding="utf-8")
    result = folder / name
    result.unlink(missing_ok=True)
    try:
        done = subprocess.run([str(executable(work, b)), f"-override={overrides}", f"-r={name}"], cwd=folder,
                              env=environment(omc), capture_output=True, text=True, errors="replace",
                              timeout=SOLVER_LIMIT)
    except subprocess.TimeoutExpired as stuck:      # a solver can go round and round at one instant, as water runs out
        done = subprocess.CompletedProcess(stuck.args, 1, f"stopped by this script: {SOLVER_LIMIT} s and not finished", "")
    rows = []
    if result.is_file():
        with result.open(newline="") as f:
            rows = [r for r in csv.reader(f) if r]
        rows = [r for r in rows if len(r) == len(rows[0])]          # a run that was cut short can leave half a line
    return done, rows


def run(b: Boiler, work: Path, omc: Path, wgas: float, load: float = 1.0) -> dict:
    """One steady point: simulate until things stop changing, then read the boiler."""
    t_in, radiation = b.flame(wgas)
    ramp = round(60 / load ** 2, -1)                 # turn down gently, then wait for it to settle:
    stop = ramp + round(400 / load, -1)              # the water takes longer to pass through at part load
    overrides = (f"wWater={b.mw * load:.6f},wGas={wgas:.6f},gasInlet={t_in:.3f},radiation={radiation:.1f},"
                 f"rampTime={ramp:.0f}")
    done, rows = simulate(b, work, omc, overrides, stop, stop / 80, "res.csv")
    if done.returncode or not rows:
        raise SystemExit(f"{b.name} did not run: {done.stdout[-1500:]}{done.stderr[-500:]}")
    names = rows[0]
    last = {n: float(v) for n, v in zip(names, rows[-1])}
    earlier = {n: float(v) for n, v in zip(names, rows[-10])}
    if abs(last["time"] - stop) > 1.0:
        raise SystemExit(f"{b.name} stopped early, at {last['time']:.0f} s: {done.stdout[-1500:]}")
    return read(b, last, earlier, wgas, t_in, radiation, load)


def series(values: dict, stem: str) -> list[float]:
    out = []
    while f"{stem}[{len(out) + 1}]" in values:
        out.append(values[f"{stem}[{len(out) + 1}]"])
    return out


def read(b: Boiler, v: dict, earlier: dict, wgas: float, t_in: float, radiation: float, load: float) -> dict:
    d = b.d
    profile, walls, s = [], {}, 0.0
    for bank in b.path:
        k = b.banks[bank]
        t_water, wall, heat = series(v, f"{bank}.water.T"), series(v, f"{bank}.tube.ext.T"), series(v, f"{bank}.tube.ext.Q")
        piece = k["length"] / len(wall)
        area = math.pi * k["od"] * piece
        for i, (surface, q) in enumerate(zip(wall, heat)):
            water = 0.5 * (t_water[i] + t_water[i + 1])
            facing = mid = None
            if not k["fins"]:
                r_tube = (surface - water) * area / q                         # water to outside surface, m2K/W
                if bank == "lit":
                    h_gas = k["hGas"] * (wgas / b.mg) ** k["exponent"]
                    u = 1.0 / (1.0 / h_gas + r_tube)
                    flux = d.front_factor * u * (t_in - water) + radiation / b.face          # W/m2, facing side
                else:
                    flux = d.front_factor * q / area
                facing = water + r_tube * flux
                # the middle of the wall, as the library's own tube model places it
                mid = facing - flux * k["od"] * math.log(k["od"] / (0.5 * (k["od"] + k["di"]))) / (2 * B.K_WALL)
            profile.append(dict(s=s + (i + 0.5) * piece, bank=bank, water=water - 273.15, wall=surface - 273.15,
                                facing=None if facing is None else facing - 273.15,
                                mid=None if mid is None else mid - 273.15))
        s += k["length"]
        mine = [p for p in profile if p["bank"] == bank]
        walls[bank] = (max(p["wall"] for p in mine),
                       *(max((p[key] for p in mine if p[key] is not None), default=None) for key in ("facing", "mid")))
    last = b.path[-1]
    out_t = series(v, f"{last}.water.T")[-1]
    return dict(t_out=out_t - 273.15, drift=abs(out_t - series(earlier, f"{last}.water.T")[-1]),
                stack=series(v, "eco.gas.T")[-1] - 273.15, p_feed=v["feed.flange.p"] / 1e5, wgas=wgas, load=load,
                firing=wgas / b.mg, radiation=radiation / 1000.0, walls=walls, profile=profile,
                wall=max(w for w, _, _ in walls.values()), facing=max(f for _, f, _ in walls.values() if f is not None),
                mid=max(m for _, _, m in walls.values() if m is not None),
                length=s)


def hold_steam_temperature(b: Boiler, work: Path, omc: Path, load: float) -> dict:
    """Turn the burner up or down until the steam leaves at 450 C (secant method on the gas flow)."""
    x0 = 0.92 * load * b.mg
    r0 = run(b, work, omc, x0, load)
    x1 = 1.04 * x0
    r1 = run(b, work, omc, x1, load)
    for _ in range(10):
        f0, f1 = r0["t_out"] - (TARGET_K - 273.15), r1["t_out"] - (TARGET_K - 273.15)
        if abs(f1) < 0.5:
            return r1
        x2 = x1 - f1 * (x1 - x0) / (f1 - f0)
        x2 = min(max(x2, 0.7 * x1), 1.3 * x1)
        x0, r0, x1 = x1, r1, x2
        r1 = run(b, work, omc, x1, load)
    raise SystemExit(f"{b.name}: no firing found that gives 450 C at {load:.0%} load")


# ------------------------------------------------------------------------------------------------- report and picture
def chart(results: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#666666", "ytick.color": "#191919"})
    fig, ax = plt.subplots(figsize=(10.0, 4.4), dpi=150)
    keys = list(LAYOUTS)
    height = 0.34
    for i, key in enumerate(keys):
        r = results[key]
        for value, offset, colour, label in (
                (r["mid"], -height / 2 - 0.01, "#257de0", "Middle of the wall: hold this against the limit"),
                (r["facing"], height / 2 + 0.01, "#f47230", "Outside surface")):
            ax.barh(i + offset, value, height=height, color=colour, label=label if i == 0 else None, zorder=3)
            ax.text(value + 6, i + offset, f"{value:.0f} °C", va="center", ha="left", fontsize=10, zorder=6,
                    bbox=dict(boxstyle="square,pad=0.12", facecolor="white", edgecolor="none"))   # over the limit line
    ax.axvline(LIMIT_C, color="#4d4d4d", linewidth=1.1, linestyle=(0, (4, 3)), zorder=5)
    ax.text(LIMIT_C - 7, -0.6, "about what the tube wall is good for: 580 °C", ha="right", va="center", fontsize=9,
            color="#4d4d4d")
    ax.set_yticks(range(len(keys)), [NAMES[k] for k in keys])
    ax.set_ylim(len(keys) - 0.45, -0.8)
    ax.set_xlim(0, 740)
    ax.set_xlabel("Hottest tube metal on the side facing the flame or gas (°C): full power, steam held at 450 °C")
    ax.grid(axis="x", color="#e7e7e7", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    fig.suptitle("A row of boiling-water tube in front leaves the tube wall the most room", x=0.012, ha="left",
                 fontsize=12.5)
    fig.legend(loc="upper left", bbox_to_anchor=(0.006, 0.93), ncol=2, frameon=False, fontsize=9.5)
    fig.text(0.99, 0.012, "ThermoPower in OpenModelica, one boiler of four. The flame and gas side are assumptions. "
             "Nothing here is measured.", ha="right", fontsize=8.5, color="#666666")
    fig.subplots_adjust(left=0.235, right=0.975, top=0.80, bottom=0.17)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def formulas() -> None:
    """The sizing's heat-transfer formulas beside the same things from the ht library (W/m2K)."""
    import ht
    from iapws import IAPWS97

    d, c = B.Design(), S.Cycle()
    r = B.size(d, c)
    face, mg = d.face_w * d.face_h, r["mg"]
    print("THE SIZING'S FORMULAS AGAINST THE ht LIBRARY, W/m2K")
    for name, label in (("sh", "superheater"), ("ev", "evaporator")):
        z = r["zones"][name]
        od = z["od"] / 1000.0
        mu, k, pr, _ = B.gas_props(0.5 * sum(z["tg"]))
        st, sl = d.st * od, d.sl * od
        re = mg / (face * (1.0 - od / st)) * od / mu
        few, deep = ([nu * k / od for nu in (ht.Nu_ESDU_73031(re, pr, n, sl, st), ht.Nu_Zukauskas_Bejan(re, pr, n, sl, st),
                                             ht.Nu_Grimison_tube_bank(re, pr, od, min(n, 8), sl, st))]
                     for n in (max(1, round(z["rows"])), 30))
        print(f"  {'gas side, ' + label:26s} sizing {z['h_out']:6.0f}   ht {min(few):.0f} to {max(few):.0f} with its "
              f"{z['rows']:.1f} rows, {min(deep):.0f} to {max(deep):.0f} as a deep bank")
    z = r["zones"]["eco"]
    od, lf, tf, pf = z["od"] / 1000.0, d.fin_h / 1000.0, d.fin_t / 1000.0, d.fin_p / 1000.0
    of = od + 2 * lf
    mu, k, pr, rho = B.gas_props(0.5 * sum(z["tg"]))
    free = 1.0 - od / (1.15 * of) - 2 * lf * tf / (1.15 * of * pf)
    a_fin = (2 * math.pi / 4 * (of ** 2 - od ** 2) + math.pi * of * tf) / pf
    a_tube = math.pi * od * (pf - tf) / pf
    theirs = ht.h_Briggs_Young(m=mg, A=a_fin + a_tube, A_min=face * free, A_increase=(a_fin + a_tube) / (math.pi * od),
                               A_fin=a_fin, A_tube_showing=a_tube, tube_diameter=od, fin_diameter=of, fin_thickness=tf,
                               bare_length=pf - tf, rho=rho, Cp=pr * k / mu, mu=mu, k=k, k_fin=B.K_FIN)
    m_l = math.sqrt(2 * z["h_out"] / (B.K_FIN * tf)) * (lf + tf / 2)
    ours = z["h_out"] * (a_tube + math.tanh(m_l) / m_l * a_fin) / (math.pi * od)
    print(f"  {'gas side, economiser fins':26s} sizing {ours:6.0f}   ht {theirs:.0f} (both on the bare tube's area)")
    for name, label, state in (("eco", "economiser", IAPWS97(P=7.5, T=430.0)),
                               ("sh", "superheater", IAPWS97(P=7.0, T=660.0))):
        z = r["zones"][name]
        di = (z["od"] - 2 * z["t"]) / 1000.0
        re = z["g_in"] * di / state.mu
        theirs = ht.turbulent_Gnielinski(re, state.Prandt, (0.790 * math.log(re) - 1.64) ** -2) * state.k / di
        print(f"  {'inside, ' + label:26s} sizing {z['h_in']:6.0f}   ht {theirs:.0f}")
    z = r["zones"]["ev"]
    di = (z["od"] - 2 * z["t"]) / 1000.0
    liq, vap = IAPWS97(P=7.2, x=0), IAPWS97(P=7.2, x=1)
    found = []
    for q in (125e3, 245e3):                       # W/m2 on the inside, cool and hot end of the evaporator
        for x in (0.1, 0.5, 0.8):
            te = 5.0
            for _ in range(200):
                h = ht.Liu_Winterton(m=c.mdot_full / B.N_BOILERS, x=x, D=di, rhol=liq.rho, rhog=vap.rho, mul=liq.mu,
                                     kl=liq.k, Cpl=liq.cp * 1000.0, MW=18.015, P=7.2e6, Pc=22.064e6, Te=te)
                te = 0.5 * (te + q / h)
            found.append(q / te)
    print(f"  {'inside, boiling':26s} sizing {d.h_boil:6.0f}   ht {min(found):.0f} to {max(found):.0f} (Liu-Winterton)")


def front_row() -> None:
    """The one weak point of a water row facing the flame: it is only cool while the inside stays wet."""
    import fluids
    from iapws import IAPWS97

    d, c = B.Design(screen_row=True), S.Cycle()
    r = B.size(d, c)
    z = r["zones"]["scr"]
    od, wall = z["od"] / 1000.0, z["t"] / 1000.0
    di = od - 2 * wall
    liq, vap = IAPWS97(P=7.2, x=0), IAPWS97(P=7.2, x=1)
    print(f"\nTHE FRONT WATER ROW: {z['q'] / r['duty']['ev']:.0%} of its water has turned to steam by the end of it")
    print("  how water and steam flow in the level tube, by two flow maps in the fluids library (for unheated pipes)")
    for load in (1.0, 0.5, 0.25):
        m = load * c.mdot_full / B.N_BOILERS
        found = []
        for x in (0.02, 0.1, 0.2, 0.3):
            kw = dict(m=m, x=x, rhol=liq.rho, rhog=vap.rho, mul=liq.mu, mug=vap.mu, D=di)
            found.append(f"{x:.0%} steam: {fluids.Taitel_Dukler_regime(angle=0.0, **kw)[0]} / "
                         f"{fluids.Mandhane_Gregory_Aziz_regime(sigma=liq.sigma, **kw)[0]}")
        print(f"  {load:4.0%} power  " + ";  ".join(found))
    r_wall = od * math.log(od / di) / (2 * B.K_WALL)
    r_skin = od * math.log(od / (0.5 * (od + di))) / (2 * B.K_WALL)
    r_gas = 1.0 / z["u"] - r_wall - od / (di * z["h_in"])
    ts = S.tsat_k(c.p1_mpa)
    print("  if the water film inside were lost, at full power (hot side, middle of the wall):")
    for x in (None, 0.3, 0.1):
        if x is None:
            h_in = d.h_boil
        else:                                   # only the steam in the tube is left to cool the wall (Gnielinski)
            re = z["g_in"] * x * di / vap.mu
            f = (0.790 * math.log(re) - 1.64) ** -2
            h_in = ((f / 8) * (re - 1000) * vap.Prandt / (1 + 12.7 * math.sqrt(f / 8) * (vap.Prandt ** (2 / 3) - 1))
                    * vap.k / di)
        r_in = od / (di * h_in)
        flux = d.front_factor * (r["t_fe"] - ts) / (r_gas + r_wall + r_in) + r["q_rad"] * 1000.0 / (d.face_w * d.face_h)
        label = "wetted" if x is None else f"dry where it is {x:.0%} steam"
        print(f"    {label:28s} {ts + flux * (r_wall + r_in - r_skin) - 273.15:4.0f} C")


# ------------------------------------------------------------------------------------------- the water stops
STOP_AT, FOLLOW, STEP = 5.0, 40.0, 0.02       # s: the feed stops this far into the run, which then goes on this long
SCENARIOS = ((1.0, "one boiler loses its water; the other three hold the steam pressure"),
             (0.0, "every boiler loses its water at once; the pressure falls as the turbine takes steam"))
# The library lets the heat the boiling banks take up fall as the flow slows (its exponent is 0.8).  Boiling itself can
# depend much less on the flow than that, so --full-boiling adds the one-boiler case again with no dependence at all.  It
# finished once and twice got nowhere: the solver went round and round as the last of the water ran out, until
# SOLVER_LIMIT stopped it.  So it is only run when asked for.
UPTAKE = (("falls", "", ""),
          ("full", "the two boiling banks take heat at the full rate however slowly the water moves",
           ",lit.water.heatTransfer.alpha=0,ev.water.heatTransfer.alpha=0"))
UPTAKE_TEXT = {key: text for key, text, _ in UPTAKE}
RUNS = ((1.0, "falls"), (0.0, "falls"))
EXTRA_RUNS = ((1.0, "full"),)
FILMS = (("maps", "water leaves the wall when it settles (two flow maps) or the tube is 90 % steam"),
         ("wet", "best case: the wall stays wet until the tube is all but steam"),
         ("dry", "worst case: the side facing the fire is dry from the moment the water stops"))


def water_stops(b: Boiler, work: Path, omc: Path, wgas: float, held: float, uptake: str = "falls") -> dict:
    """Settle at the operating point, stop the feed with the burner left on and keep everything that happens."""
    t_in, radiation = b.flame(wgas)
    overrides = (f"wGas={wgas:.6f},wGasStart={wgas:.6f},gasInlet={t_in:.3f},gasInletStart={t_in:.3f},"
                 f"radiation={radiation:.1f},radiationStart={radiation:.1f},steamHeld={held:.0f}")
    overrides += next(extra for key, _, extra in UPTAKE if key == uptake)
    done, rows = simulate(b, work, omc, overrides, STOP_AT + FOLLOW, STEP, f"{uptake}{held:.0f}.csv")
    if len(rows) < 3:
        raise SystemExit(f"{b.name} did not run: {done.stdout[-1500:]}{done.stderr[-500:]}")
    data = {n: [float(r[i]) for r in rows[1:]] for i, n in enumerate(rows[0])}
    data["_ended"] = done.stdout[-600:] if done.returncode else ""
    return data


def hot_spots(b: Boiler, data: dict, wgas: float, film: str) -> dict:
    """The hottest point of each bank over time: the middle of the wall on the side facing the flame or gas.

    The library follows the water, steam and the average temperature of the wall.  The hot side is added here with the
    sizing's own assumptions (1.3 times the average heat from the gas, plus the flame's radiation on the first row), now
    with the heat the metal itself stores, and with the inside of the wall allowed to dry (``film``, see FILMS).  The
    finned economiser has no hot side worked out: its figure is the average temperature of its wall."""
    import fluids
    from iapws import IAPWS97

    d, mw = b.d, b.mw
    t_in, radiation = b.flame(wgas)
    time = data["time"]
    sat, regimes = {}, {}

    def settled(w: float, x: float, p: float, di: float) -> bool:
        """Do the flow maps say the water has dropped to the bottom of a level tube?"""
        bar = max(round(p / 1e5 / 2) * 2, 2)
        key = (round(w, 3), round(x, 2), bar, di)
        if key not in regimes:
            if bar not in sat:
                sat[bar] = (IAPWS97(P=bar / 10.0, x=0), IAPWS97(P=bar / 10.0, x=1))
            liq, vap = sat[bar]
            kw = dict(m=max(key[0], 1e-3), x=min(max(key[1], 0.01), 0.99), rhol=liq.rho, rhog=vap.rho,
                      mul=liq.mu, mug=vap.mu, D=di)
            first = fluids.Taitel_Dukler_regime(angle=0.0, **kw)[0]
            second = fluids.Mandhane_Gregory_Aziz_regime(sigma=liq.sigma, **kw)[0]
            regimes[key] = first.startswith("stratified") or second in ("stratified", "wave")
        return regimes[key]

    out = {}
    for bank in b.path:
        k = b.banks[bank]
        cells = len(series({n: 0.0 for n in data}, f"{bank}.tube.ext.T"))
        if k["fins"]:
            out[bank] = [max(data[f"{bank}.tube.ext.T[{i + 1}]"][n] for i in range(cells)) - 273.15
                         for n in range(len(time))]
            continue
        od, di = k["od"], k["di"]
        area = math.pi * od * k["length"] / cells
        r_wall = od * math.log(od / di) / (2 * B.K_WALL)
        r_skin = od * math.log(od / (0.5 * (od + di))) / (2 * B.K_WALL)
        stored = B.RHO_STEEL * 500.0 * (od ** 2 - di ** 2) / (4 * od)          # J/K per m2 of outside
        h_gas = k["hGas"] * (wgas / b.mg) ** k["exponent"]
        hottest = [-273.15] * len(time)
        for i in range(cells):
            ends = lambda name, n: 0.5 * (data[f"{bank}.water.{name}[{i + 1}]"][n]  # noqa: E731
                                          + data[f"{bank}.water.{name}[{i + 2}]"][n])
            surface = data[f"{bank}.tube.ext.T[{i + 1}]"]
            heat = data[f"{bank}.tube.ext.Q[{i + 1}]"]
            water = ends("T", 0)
            r_tube = (surface[0] - water) * area / heat[0]
            if bank == "lit":
                flux0 = d.front_factor * (t_in - water) / (1.0 / h_gas + r_tube) + radiation / b.face
            else:
                flux0 = d.front_factor * heat[0] / area
            facing0 = water + r_tube * flux0
            mid = facing0 - flux0 * r_skin
            for n in range(len(time)):
                dt = time[n] - time[n - 1] if n else 0.0
                if dt > 0:                          # a run keeps two points at the same instant when the feed stops
                    water, x = ends("T", n), ends("x", n)
                    share = max(data[f"{bank}.water.wbar[{i + 1}]"][n], 0.0) / mw
                    stopped = time[n] > STOP_AT
                    if film == "dry" and stopped:                            # only the steam is left to cool it
                        dry = True
                    elif film == "maps" and stopped and 0.001 <= x <= 0.999:
                        dry = x >= 0.9 or settled(share * mw, x, data[f"{bank}.water.p"][n], di)
                    elif film == "wet" and stopped:
                        dry = x >= 0.99
                    else:                                                    # steady running, as the steady runs take it
                        dry = x > 0.999
                    if dry:
                        h_in = k["h_steam"] * max(min(x, 1.0) * share, 0.01) ** 0.8
                    elif x < 0.001:            # water: nearly boiling already, so it boils on a wall this hot however slow
                        h_in = max(k["h_liquid"] * share ** 0.8, d.h_boil)
                    else:
                        h_in = d.h_boil
                    r_in = r_wall - r_skin + od / (di * h_in)
                    # heat from outside as a straight line in the outside temperature of this hot strip: a - slope * T
                    if bank == "lit":
                        a = flux0 + d.front_factor * h_gas * facing0
                    else:
                        a = d.front_factor * (heat[n] / area + h_gas * (facing0 + surface[n] - surface[0]))
                    slope = d.front_factor * h_gas
                    a, slope = a / (1 + slope * r_skin), slope / (1 + slope * r_skin)          # now against mid-wall
                    mid = ((stored / dt * mid + a + water / r_in) / (stored / dt + slope + 1.0 / r_in))
                hottest[n] = max(hottest[n], mid - 273.15)
        out[bank] = hottest
    return out


def first_over(time: list[float], temps: list[float], level: float) -> float | None:
    """Seconds after the water stops at which a temperature first passes a level, or None if it never does."""
    for t, value in zip(time, temps):
        if t >= STOP_AT and value > level:
            return t - STOP_AT
    return None


def at(time: list[float], values: list[float], seconds: float) -> float | None:
    for t, value in zip(time, values):
        if t >= STOP_AT + seconds - 1e-9:
            return value
    return None


PARTS = (("lit", "water row"), ("ev", "evaporator"), ("sh", "superheater"), ("eco", "economiser"))


def report_stops(b: Boiler, steady: dict, runs: dict) -> dict:
    """Print what happens, and give back the series for the picture."""
    print("\n4. THE FEED WATER STOPS, burner left on, full power.  Times are counted from the stop.")
    found = {}
    for held, uptake in RUNS + EXTRA_RUNS:
        if (held, uptake) not in runs:
            continue
        data = runs[held, uptake]
        label = dict(SCENARIOS)[held]
        time = data["time"]
        mass = [sum(data[f"{n}.water.M"][i] for n in b.path) for i in range(len(time))]
        out_flow = [abs(v) for v in data["steam.flange.m_flow"]]
        print(f"\n   {label.upper()}")
        if UPTAKE_TEXT[uptake]:
            print(f"   again, but {UPTAKE_TEXT[uptake]}")
        print(f"   run followed for {time[-1] - STOP_AT:.0f} s" + ("  (it stopped early there)" if data["_ended"] else ""))
        print("   time s          " + "".join(f"{s:>8.0f}" for s in (0, 1, 2, 3, 5, 8, 12, 20)))
        for name, values, fmt in (("water in coil kg", mass, "8.1f"), ("steam out kg/s", out_flow, "8.2f"),
                                  ("pressure bar", [p / 1e5 for p in data["sh.water.p"]], "8.0f")):
            row = [at(time, values, s) for s in (0, 1, 2, 3, 5, 8, 12, 20)]
            print(f"   {name:16s}" + "".join(f"{v:{fmt}}" if v is not None else f"{'-':>8s}" for v in row))
        for film, text in FILMS:
            temps = hot_spots(b, data, steady["wgas"], film)
            found[held, uptake, film] = dict(time=time, temps=temps)
            print(f"\n     {text}")
            for bank, part in PARTS:
                row = [at(time, temps[bank], s) for s in (0, 1, 2, 3, 5, 8, 12, 20)]
                over = first_over(time, temps[bank], LIMIT_C)
                verdict = (f"   past 580 C after {over:.1f} s" if over is not None
                           else f"   not past 580 C in the {time[-1] - STOP_AT:.0f} s followed" if data["_ended"]
                           else "   stays under 580 C")
                print(f"     {part:14s}" + "".join(f"{v:8.0f}" if v is not None else f"{'-':>8s}" for v in row) + verdict)
    return found


def stops_chart(found: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": "#191919", "font.size": 10,
                         "axes.labelcolor": "#4d4d4d", "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.6), dpi=150, sharey=True)
    shown, top = 15.0, 950.0
    colours = (("lit", "Water row", "#257de0"), ("sh", "Superheater", "#f47230"), ("ev", "Evaporator", "#00b894"))
    titles = {1.0: "One boiler loses its water", 0.0: "All the water stops"}
    for ax, (held, _) in zip(axes, SCENARIOS):
        case = found[held, "falls", "maps"]
        t = [v - STOP_AT for v in case["time"]]
        for bank, label, colour in colours:
            ax.plot(t, case["temps"][bank], color=colour, linewidth=2.0, label=label if held == 1.0 else None, zorder=3)
        worst = found[held, "falls", "dry"]["temps"]["lit"]
        ax.plot(t, worst, color="#257de0", linewidth=1.4, linestyle=(0, (2, 2)), zorder=3,
                label="Water row, worst case" if held == 1.0 else None)
        ax.axhline(LIMIT_C, color="#4d4d4d", linewidth=1.1, linestyle=(0, (4, 3)), zorder=2)
        for temps, colour in ((worst, "#257de0"), (case["temps"]["sh"], "#f47230")):        # when each first passes it
            over = first_over(case["time"], temps, LIMIT_C)
            if over is not None and over < shown:
                ax.plot([over], [LIMIT_C], marker="o", markersize=7, markerfacecolor=colour, markeredgecolor="white",
                        markeredgewidth=1.5, linestyle="none", zorder=5)
                ax.text(over - 0.25, LIMIT_C + 24, f"{over:.1f} s", ha="right", fontsize=9, color="#191919", zorder=6)
        ax.set_title(titles[held], loc="left", fontsize=11)
        ax.set_xlim(-1, shown)
        ax.set_ylim(200, top)
        ax.set_xlabel("Seconds after the water stops, burner left on")
        ax.grid(color="#e7e7e7", linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#c2c2c2")
    axes[0].set_ylabel("Hottest tube metal, middle of the wall (°C)")
    axes[0].text(-0.6, LIMIT_C - 30, "limit about 580 °C", fontsize=8.5, color="#4d4d4d", zorder=6)
    fig.suptitle("With the burner left on, the tubes pass their limit within seconds", x=0.012, ha="left", fontsize=12.5)
    fig.legend(loc="upper left", bbox_to_anchor=(0.006, 0.935), ncol=4, frameon=False, fontsize=9.5)
    fig.text(0.99, 0.012, "ThermoPower in OpenModelica, one boiler of four, full power. The flame, the drying of the wall "
             "and the hot side are assumptions. Nothing here is measured.", ha="right", fontsize=8.0, color="#666666")
    fig.subplots_adjust(left=0.075, right=0.985, top=0.775, bottom=0.17, wspace=0.07)
    fig.savefig(path, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run one Steam 170-PWR boiler in ThermoPower / OpenModelica.")
    ap.add_argument("--thermopower", default=os.environ.get("THERMOPOWER"), help="folder holding ThermoPower's package.mo")
    ap.add_argument("--work", help="folder for OpenModelica's build files (default: a temporary one)")
    ap.add_argument("--chart", help="write the picture of hottest wall temperatures here")
    ap.add_argument("--formulas", action="store_true", help="only the checks that need ht and fluids, not OpenModelica")
    ap.add_argument("--water-stops", action="store_true",
                    help="only the design with its feed water stopping while the burner stays lit (needs fluids and iapws)")
    ap.add_argument("--full-boiling", action="store_true",
                    help="with --water-stops, also run one boiler with the boiling banks taking heat at the full rate "
                         "however slowly the water moves (about 7 minutes if it finishes; it can get stuck and is then "
                         "stopped after 30)")
    args = ap.parse_args()
    if args.full_boiling and not args.water_stops:
        ap.error("--full-boiling goes with --water-stops")
    if args.formulas:
        formulas()
        front_row()
        return 0
    if not args.thermopower or not (Path(args.thermopower) / "package.mo").is_file():
        raise SystemExit("give --thermopower: the folder holding ThermoPower's package.mo")
    thermopower, omc = Path(args.thermopower).resolve(), find_omc()
    work = Path(args.work).resolve() if args.work else Path(tempfile.mkdtemp(prefix="steam170_boiler_"))
    work.mkdir(parents=True, exist_ok=True)

    if args.water_stops:
        boiler, case = Boiler("screen", built=True), Boiler("screen", built=True, stops=True)
        print("building the models with OpenModelica ...", flush=True)
        build([boiler, case], thermopower, work, omc)
        steady = hold_steam_temperature(boiler, work, omc, 1.0)
        hot = ", ".join(f"{part} {steady['walls'][bank][2]:.0f}" for bank, part in PARTS if steady["walls"][bank][2])
        print(f"full power first: firing {steady['firing']:.1%}, steam {steady['t_out']:.0f} C; middle of the wall: "
              f"{hot} C", flush=True)
        runs = {}
        for held, uptake in RUNS + (EXTRA_RUNS if args.full_boiling else ()):
            print(f"stopping the water of {'one boiler' if held else 'every boiler'}"
                  f"{', boiling at its full rate' if uptake != 'falls' else ''} ...", flush=True)
            runs[held, uptake] = water_stops(case, work, omc, steady["wgas"], held, uptake)
        found = report_stops(case, steady, runs)
        if args.chart:
            stops_chart(found, Path(args.chart))
            print("\npicture written")
        print(f"\nwork folder: {work}")
        return 0

    checks = [Boiler(k, built=False) for k in LAYOUTS]
    built = [Boiler(k, built=True) for k in LAYOUTS]
    finer = Boiler("screen", built=True, finer=2)
    print(f"building the models with OpenModelica, {workers()} at a time ...", flush=True)
    build(checks + built + [finer], thermopower, work, omc)

    print("\n1. DOES THE LIBRARY AGREE WITH THE SIZING?  Sizing's tube lengths without its 15 % margin, its own gas flow")
    print("   (the sizing expects 450 C steam and its stack temperature)")
    with ThreadPoolExecutor(max_workers=workers()) as pool:
        as_sized = list(pool.map(lambda b: run(b, work, omc, b.mg), checks))
    for b, r in zip(checks, as_sized):
        print(f"   {b.key:7s} tube {r['length']:4.0f} m: steam leaves at {r['t_out']:4.0f} C, stack {r['stack']:4.0f} C "
              f"(sizing {b.r['t_stack'] - 273.15:.0f}), feed {r['p_feed']:.1f} bar; still moving {r['drift']:.2f} K")

    loads = (1.0, 0.5, 0.25)
    with ThreadPoolExecutor(max_workers=workers()) as pool:
        # one worker per layout, since the loads of a layout share its folder
        later = pool.submit(hold_steam_temperature, finer, work, omc, 1.0)
        points = list(pool.map(lambda b: [hold_steam_temperature(b, work, omc, x) for x in loads], built))
        fine = later.result()
    print("\n2. THE BOILER AS SIZED (margin included), burner set so that the steam leaves at 450 C")
    print("   load   layout   firing %   stack C   feed bar   hottest wall facing the flame or gas, C: middle of the "
          "wall / outside  (where); average round the tube")
    full = {}
    for i, load in enumerate(loads):
        for b, rows in zip(built, points):
            r = rows[i]
            if load == 1.0:
                full[b.key] = r
            where = max(r["walls"], key=lambda n: r["walls"][n][2] or 0.0)
            print(f"   {load:4.0%}   {b.key:7s} {r['firing']:7.0%}   {r['stack']:7.0f}   {r['p_feed']:8.1f}   "
                  f"{r['mid']:5.0f} / {r['facing']:5.0f}   ({where}); {r['wall']:4.0f}   drift {r['drift']:.2f} K")
    print(f"   twice as many pieces (front row layout, full load): {fine['mid']:.0f} / {fine['facing']:.0f} C, "
          f"firing {fine['firing']:.1%} against {full['screen']['firing']:.1%}")

    print("\n3. WALL BY BANK at full load, facing side (middle of the wall / outside, C; finned bank: round the tube)")
    for key, r in full.items():
        text = ", ".join(f"{n} {w:.0f}" if f is None else f"{n} {m:.0f}/{f:.0f}" for n, (w, f, m) in r["walls"].items())
        print(f"   {key:7s} {text}")
    if args.chart:
        chart(full, Path(args.chart))
        print("\npicture written")
    print(f"\nwork folder: {work}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
