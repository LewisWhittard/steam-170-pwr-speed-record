# Steam 170-PWR: technical detail

The summary is in [README.md](README.md).

**The figures in this file are for the current design:** the [cockpit variant](CAB_VARIANT.md) with the [redrawn and divided boilers](BOILER_REDRAW.md). Where a figure is for the original, smaller body, it says so.

This is rev E of the master spec, with the deviations listed in `mass_budget.md` section 6. The name is another deliberate change: all files and outputs use **Steam 170-PWR**.

---

## Gating risk: record eligibility

**Whether any of this can count as a record attempt is not an engineering question, and no design change reduces the risk.** Four questions are open. They are **[Unverified]** and must be put to the record body (Guinness World Records, per rev E section 2) in writing before any money is spent on hardware:

| | Question |
|---|---|
| **(a)** | Does a flash-steam turbine vehicle count as a "steam locomotive"? The record page gives no definition. |
| **(b)** | Must it haul a train? The 1938 run hauled about 240 t (reported). |
| **(c)** | Is a 20 t vehicle a "locomotive"? |
| **(d)** | What timing method is accepted: peak or sustained, GPS plus trackside, number of runs, direction? |

**What the model says about (b).** In a first screen with a 240 t trailing load (assumed coach resistance, the adhesion of a 20 t vehicle), Steam 170-PWR as specified peaks at **103 mph (166 km/h)** when its 1,200 kg of water runs out at 707 s, and never reaches 126 mph. Tripling rated power and steam flow does not fix it, and even with unlimited water the peak over the 13 mile model bank is 121.1 mph. **If the record body requires a train, Steam 170-PWR as specified is not a candidate.** See `engineering_challenges.md`, risk 6.

Running 170 mph also needs a test track or overseas site (UK main lines are limited to 125 mph), regulator approval and pressure-equipment certification. All of that is unverified detail.

---

## Status: what was and was not executed

| Item | Status |
|---|---|
| `stoke_bank_sim.py` | **Executed**, exit code 0, about 10 s. Run on Python 3.13.14 with numpy 2.5.x and scipy 1.18.1 only. It is written for Python 3.10+ but has **not been run on any version other than 3.13**. |
| `steam170_cad.py` checks (placement, clearance, keep-out, hull, CoG, crew space, tank and ballast capacity) | **Executed**, exit code 0. Needs no CadQuery. Sixteen deliberately broken copies (water tank, ballast pocket, gas pipes, crew space, canopy, crush zones and clearances) were each rejected. |
| `steam170_cad.py` CadQuery build and STEP/STL/GLB export | **Executed** in a virtual environment with CadQuery 2.8.0 on Python 3.13. All placement checks pass (165 checked envelopes, 9,589 pairs, no overlap, keep-out or hull violation), all 210 detail shapes are checked to lie inside their envelopes, and every built detail solid is valid with the analytic bounding box (within 0.5 mm). The STEP (6.7 MB) re-imports with 273 solids, 0 invalid. The STL (16.9 MB, 337,668 triangles) is an assembly of separate solids with an open-bottomed shell, so it is **not** a single watertight mesh: use it for viewing, not for printing or meshing. Both are in millimetres and include the reference rails (bounding box 12.0 × 2.28 × 2.25 m). |
| `steam170.scad` | **Generated, cross-checked, and partly executed.** `--check-scad` reports 320 parameters and both tables (165 envelope rows, 210 detail rows) matching the script with 0 mismatches. The real OpenSCAD engine (a WebAssembly build, npm package openscad-wasm-prebuilt 1.2.0) was run on the file's `assert()` section: it passes with no errors, and five deliberately broken copies (thermal shield into a boiler casing; relief vent touching a casing; tube bank taller than its casing; fan into a casing; air duct down onto a gas pipe) trip the right asserts. Each of the 210 detail shapes was also rendered on its own and its bounding box compared with the CadQuery one: all agree to within 0.01 mm. **The full assembly CSG render has not been run** (it is expected to be very slow in this engine), so the assembled `.scad` geometry as a whole is untested. The crew-posture, tank and ballast checks exist only in the Python script. |
| `steam170_blender.py`, `Steam170_PWR_assembly.glb`, `Steam170_PWR_scene.blend`, `renders/` | **Executed** in headless Blender 4.1.1. The live Blender MCP connection was not used; the scene was built by running Blender in the background. The renders are presentation views; colours, lighting and ground are cosmetic and not engineering evidence. |
| `mass_budget_calc.py` | **Executed**; it writes `mass_budget.md`. |
| `risk_numbers.py` | **Executed**; its output is quoted in `engineering_challenges.md` and `PHASED_PLAN.md`. |
| `boiler_sizing.py` | **Executed**. A first-order heat-transfer estimate using textbook correlations typed from memory; **not validated** against any boiler, test or independent calculation. |
| Allowable stress of the coil alloys | **Not verified against the design code.** The coil wall (2.6 mm on the 25.4 mm tube) is sized on figures from a [supplier's article](https://www.vicsteelpipe.com/info/austenitic-stainless-steel-tubes-in-asme-sa-103445581.html) that quotes ASME Section II Part D: lowest of TP316H, 321H and 347H, 83 MPa at 450 °C, 76 at 500 °C, 64 at 550 °C, 42 at 600 °C. The wall needs 51 MPa. The code tables themselves were not obtained. |
| Any independent review, wind-tunnel, CFD, multibody or thermal-disc analysis | **None done.** |

The CadQuery build refuses to run if the placement checks fail, so the STEP and STL files cannot come from a layout that fails them.

---

## Headline results

Baseline: Cd 0.52, A = 4.45 m², HEAVY resistance set, the drag of the burners' air intake, 175 mph governor, 2.0 km level lead-in then 13 miles (20.9 km) at a model gradient of 1 in 200. **The gradient is a model assumption. The real bank is not uniform.** From `python stoke_bank_sim.py`.

**Cd 0.52 is the design target, not a measurement.** Rev E assumed 0.30. Stopping distances still credit no more than 0.30 of drag, because less drag means a longer stop.

| Quantity | Result |
|---|---|
| 125 mph (201.2 km/h) | 83.8 s, 1.63 mi (2.63 km) |
| 126 mph (202.8 km/h) | 84.9 s, 1.67 mi (2.69 km) |
| 170 mph (273.6 km/h) | 188.7 s, 6.12 mi (9.85 km); with the 402 m timed section, 6.37 mi (10.26 km) used |
| 170 mph on level track | 250.6 s, 8.90 mi (14.33 km) |
| Peak speed | 173.0 mph (278.4 km/h) with the 175 mph governor; 177.3 mph (285.4 km/h) uncapped over the model bank |
| Water / Bio-LPG to 170 mph | 321 kg (707 lb) / 26.2 kg (58 lb) |
| Margin at 170 mph, level track | tractive 4 % (10.18 kN against 9.77 kN), adhesion 64 % |
| Emergency stop from 175 mph, dry | 2.99 km (1.86 mi) in 78 s with the drag parachute, 3.58 km (2.23 mi) if it fails; per disc 5.49 MJ and about 264 °C (adiabatic), or 6.61 MJ and 314 °C |
| Starting clutch | slips 32.9 s to 60 mph, 9.28 MJ, peak 551 kW; ratio 17.13 : 1 |
| Cd sensitivity, time to 170 mph (HEAVY / LIGHT) | 0.24: 130.4 / 123.7 s; 0.30: 137.2 / 129.4 s; 0.40: 152.6 / 141.8 s; 0.52: 188.7 / 167.2 s; 0.60: 297.7 / 205.5 s |

Against the rev E plausibility bands (not targets), checked on rev E's own body at its Cd of 0.30: 125 mph time is 26 % over the upper edge (78.3 s against 55-62 s) and 170 mph time is just over its upper edge (132.7 s against 100-130 s). Only the 125 mph time is more than 25 % outside a band. The current design at the 0.52 target is 25 to 53 % beyond the bands, which assume much less drag. A decomposition shows the bands match a constant-rail-power, flat-adhesion model, and that falling adhesion with speed plus the load-transfer penalty accounts for most of the gap. The full table is in `engineering_challenges.md` section 8.

Mass and balance: 18,149 kg calculated, 1,815 kg contingency, 36 kg ballast, **20,000 kg (44,092 lb)** operating mass. CoG x = +0.28 mm, z = 0.866 m (34.1 in). Bogie loads 10,001 / 9,999 kg, axle loads 5,000 / 5,000 kg. Load transfer at the adhesion limit is ±464 kg per bogie (±232 kg per axle). Note that this unloads the **leading** bogie under traction; the spec's 10,416 / 9,584 kg figures are the braking case.

### Endurance (single-run vehicle)

At full steam flow, **1,200 kg of feedwater lasts about 12 minutes (11.8 min)** and **130 kg of Bio-LPG about 15 minutes (15.6 min)**. Steam 170-PWR is a **single-run vehicle that is refilled between runs.** The modelled run to the end of the bank uses 587 kg of water (49 %) and 48.0 kg of fuel (37 %). A two-way timing requirement would need a refill and a clutch and brake cool-down between runs.

---

## Files

Deliverables:

| File | What it is |
|---|---|
| `README.md` | Front page: summary, pictures and headline figures for the cockpit variant with redrawn boilers. |
| `DETAILS.md` | This file. |
| `engineering_challenges.md` | Risk register: the five top risks plus record eligibility, each with cause, quantified effect, mitigation and residual risk. Also buffer-aperture drag, crew layout, brake energy, coil material, tank and ballast capacity, endurance, boiler sizing, the furnace and gas safety. |
| `mass_budget.md` | Itemised mass, CoG, bogie and axle loads, load transfer, placement against the packaging rules, tank, ballast and crew-space checks, imperial conversions. Generated by `mass_budget_calc.py`. |
| `stoke_bank_sim.py` | Standalone performance simulator (numpy and scipy only). Its defaults are the current design, and its summary prints the figures on the front page. |
| `PHASED_PLAN.md` | Stage-gated plan (paper study, no cost estimates) and venue speed check. |
| `CAB_VARIANT.md` | The cockpit variant: before and after, safety allowances, braking and performance. Its renders are in `renders/cab_variant/`. |
| `BOILER_REDRAW.md` | The boilers redrawn to make room for a burner, then divided so the two burners in a casing are kept apart, and what both cost. Its renders are in `renders/boiler_redraw/`. |
| `CATAPULT.md`, `catapult_study.py` | Whether a steam catapult could launch it: physics, record rules and an outline of the law. |
| `steam170_cad.py` | CadQuery model with placement checks, CoG report, STEP/STL export, and the generator for the `.scad` file. |
| `steam170.scad` | OpenSCAD model with its own `assert()` checks. Generated from `steam170_cad.py`. Asserts and per-detail shapes executed; full assembly render not run. |
| `Steam170_PWR_assembly.step`, `Steam170_PWR_assembly.stl` | Assembly exports from the CadQuery run. |

Blender (visualisation only; the geometry is still generated by `steam170_cad.py`):

| File | What it is |
|---|---|
| `Steam170_PWR_assembly.glb` | Optional third export from `steam170_cad.py`: one named, coloured object per CAD solid, in millimetres. It is what Blender imports. |
| `steam170_blender.py` | Blender script: imports the GLB, scales it to metres, applies materials, adds sleepers under the reference rails, a sky and cameras, and renders six views (the last two are cuts through the cab and through a boiler casing). Tested on Blender 4.1.1. |
| `Steam170_PWR_scene.blend` | The finished scene, saved from Blender 4.1.1 (opens in 4.1 and later). |
| `renders/` | Pictures of the original body (the front page uses `renders/boiler_redraw/`): `Steam170_PWR_hero.png` (3/4 view), `Steam170_PWR_cab.png` (nose and cab), `Steam170_PWR_xray_side.png` (side elevation, shell ghosted) and `Steam170_PWR_plan.png` (plan, shell removed). |

Supporting scripts (added to make the numbers reproducible):

| File | What it is |
|---|---|
| `mass_budget_calc.py` | Imports the item table from `steam170_cad.py`, runs the checks and writes `mass_budget.md`. No CadQuery needed. |
| `boiler_sizing.py` | First-order heat-transfer sizing of one boiler: coil length and mass, metal temperature, pressure drop, the room for a burner, what its air intake costs and a sensitivity table. The 1,514 kg boiler mass in `steam170_cad.py` comes from it. |
| `risk_numbers.py` | Reproduces the derived numbers in `engineering_challenges.md` (hunting wavelengths, lift, stored energy, buffer drag, gear comparison, light-build case, wet braking, trailing-load power sweep) and the level-track run-up quoted in `PHASED_PLAN.md`. Imports `stoke_bank_sim.py`, `boiler_sizing.py` and `steam170_cad.py`. |

**Files that were in this folder before this work (not part of the rev E deliverables):**

| File | Status |
|---|---|
| `SPECIFICATION.md` | A **rev B** spec, now stale. It carries a "SUPERSEDED" banner at the top, and the real locomotive, class and operator names that appeared in its rev A column have been removed. Rev E supersedes it on: ballast in front and rear pockets (now one front pocket), "cab floor lowered between the inner axles" (now a raised floor at 1.00 m), load transfer of ±0.2 t per bogie (that was the per-axle figure), thermal input "about 5 MW" (now 5.45 MW into steam), 316L as a coil option (now 316H, 321H or 347H first), contingency 1,650 kg and ballast 1,810 kg (rev E: 1,654 and 1,806), CoG 0.77 m (rev E: 0.78 m), and no Cd 0.50 case or interference check. Kept for history only. Do not use it. |
| `RECORD_RULES_AND_CLASSIFICATION.md` | Working notes on the record and its rules. They originally named real locomotives, a class and operators, which broke the rev E naming rule (only "Steam 170-PWR" and "the 1938 steam record"). Those names have been removed and the record facts are unchanged. The file's tags (verified, reported, unverified) are as the author wrote them and were not re-checked here. |

Both files were edited only to remove the names, add the superseded banner, and mark one finished next step. They were added to this repository only after that edit, so no real names are in its git history.

---

## How to run

All commands run from this folder. Python 3.10+ is required. Everything except the CadQuery build needs only numpy and scipy.

```sh
python stoke_bank_sim.py                       # full report, about 10 s
python stoke_bank_sim.py --no-sweep            # skip the gear-ratio sweep
python stoke_bank_sim.py --cd 0.40 --set light # other drag and resistance set
python stoke_bank_sim.py --v-design 140 --lock-frac 0.45 --trailing-t 240
python stoke_bank_sim.py --area 4.1 --h-cog 0.794 --chute-cda 0 --no-intake-drag   # the original, smaller body

python steam170_cad.py --skip-build          # checks, CoG, loads (no CadQuery)
python steam170_cad.py                       # checks, then CadQuery build and STEP/STL export
python steam170_cad.py --emit-scad steam170.scad   # regenerate the OpenSCAD file
python steam170_cad.py --check-scad steam170.scad  # compare the .scad parameter block

python mass_budget_calc.py                     # rewrites mass_budget.md
python risk_numbers.py                         # numbers used in engineering_challenges.md and PHASED_PLAN.md
python boiler_sizing.py                        # boiler heat-transfer sizing and mass
```

`steam170_cad.py` exit codes: 0 success, 2 a placement or clearance check failed (nothing is built), 3 CadQuery not installed (checks still pass), 4 an export failed (the other export is still attempted).

To build the geometry, install CadQuery in a virtual environment (tested with CadQuery 2.8.0 on Python 3.13.14):

```sh
python -m venv cq-venv
cq-venv/bin/python -m pip install cadquery        # Windows: cq-venv\Scripts\python.exe -m pip install cadquery
cq-venv/bin/python steam170_cad.py              # Windows: cq-venv\Scripts\python.exe steam170_cad.py
```

To make the Blender scene and renders, build the geometry first (that writes `Steam170_PWR_assembly.glb`), then run Blender in the background. Blender 4.1 or later is needed and no add-ons. The renders take a few minutes on a CPU.

```sh
blender -b --factory-startup --python steam170_blender.py -- --glb Steam170_PWR_assembly.glb --out renders/boiler_redraw --blend Steam170_PWR_scene.blend
```

Options after the `--`: `--samples N` (default 48), `--scale F` (resolution scale), `--exposure F`, `--views hero,xray_side,plan,cab,cab_section,boiler_section`, `--no-render`. On Windows the executable is typically `C:\Program Files\Blender Foundation\Blender 4.1\blender.exe`. In a background run the scene is reset first, so do not point it at a file you want to keep. Run in a live Blender session it deletes nothing, but it does change that scene's render settings.

To render the OpenSCAD model (the full assembly has not been rendered in this work), install OpenSCAD and run `openscad -o Steam170_PWR_scad.stl steam170.scad`. The file contains `assert()` checks for interference, keep-out and hull containment, so a failing layout stops the render.

To change a dimension, edit the parameter block in `steam170_cad.py` (between `PARAM BLOCK BEGIN` and `PARAM BLOCK END`), then rerun the script with `--emit-scad steam170.scad`. The `.scad` file is generated, so edit the Python, not the `.scad`.

---

## Assumptions

Each assumption is a named parameter in the code. The ones that matter most:

- **Vehicle.** Bo-Bo, 4 driven axles, 1,435 mm gauge, 914 mm wheels, bogie centres ±2.8 m, wheelbase 2.2 m, length 10.70 m over buffers (body 9.50 m), 2.28 m wide, 2.10 m high at the cockpit canopy (the roof is 1.88 m), 20,000 kg ceiling. The cab is over the leading bogie with a raised floor at z = 1.00 m, and holds two adults under a raised canopy (a space check only).
- **Plant.** Four monotube flash boilers, 68.9 bar, 450 °C, 1.70 kg/s at full flow, 895 kW at the turbine shaft, 88 % transmission (788 kW at the rail), 85 % boiler efficiency, feedwater at 20 °C, Bio-LPG at 46 MJ/kg. Steam properties are IAPWS-IF97 regions 1, 2 and 4, implemented in the script and checked against the IAPWS verification values (maximum relative error 2.1e-9) and the independent `iapws` package. A conventional fire-tube boiler was considered and rejected (decision record 4.1), and must not be substituted.
- **Turbine and clutch.** Impulse turbine, P = P_rated · 4ν(1-ν) with ν = N/N₀ and N₀ = 2 N_opt. Controlled-slip starting clutch holds the turbine at 40 % of N_opt until lock-up. Ratio 17.13 : 1 (N_opt at 150 mph), chosen from the sweep the simulator prints. It was 19.03 : 1 (135 mph) until the drag target rose to 0.52.
- **Resistance.** Davis form. HEAVY (baseline): A = 643 N, B = 9.87 N per m/s, from Davis (1926) plain-bearing coefficients for 20 t. LIGHT: A = 250 N, B = 5.5 N per m/s, a **judgement value** and the optimistic bound. Aerodynamics through Cd · A · ρ with Cd 0.52 as the target (0.24, 0.30, 0.40 and 0.60 as sensitivities; rev E assumed 0.30), A = 4.45 m², ρ = 1.225 kg/m³. While firing, the combustion air is taken aboard at road speed (2.5 kg/s at full flow, about 190 N at 170 mph). +8 % effective mass for rotating inertia.
- **Adhesion.** μ₀ = 0.15 dry, with the Curtius-Kniffler dry-rail shape for speed dependence, and a load-transfer penalty because all axles get equal torque.
- **Track.** 2.0 km level lead-in (assumed), then 13 miles at a constant 1 in 200. Integration is RK4 at 0.1 s, cross-checked against scipy RK45 (agreement to 0.00 s at 170 mph).
- **Braking.** 2.0 s application delay, adhesion-limited disc braking at 0.90 × μ(v), 30 kN cap, aerodynamic drag (credited at no more than Cd 0.30) and rolling drag, a drag parachute (drag area 2.5 m², assumed) after 3 s, no dynamic brake. Eight discs of 45 kg friction ring, adiabatic estimate only.
- **Not modelled.** Aerodynamic lift, crosswind, curves, bogie hunting, boiler warm-up, turbine and clutch dynamics, wet rail in the traction run, and track-circuit shunting. The turbine's two stages are not modelled separately (one generic impulse speed-power curve is used), and the four boilers are treated as one steam flow, so independent control of each is not modelled.
- **CAD.** Two layers. The *checked envelopes* are boxes and cylinders with a minimum clearance of 20 mm (touching counts as a failure), the bogie keep-out below z = 0.98 m and a 30 mm shell. The *detail shapes* drawn inside them are real geometry: oval buffers (round casing and ram, oval head), flanged wheels with hub and web, axles, axleboxes, coil springs, primary dampers, kinked bogie side frames, bolsters, final-drive drums, brake discs and callipers, couplers, the deck outline, a chamfered nose and tail, the boiler casings with their dividing walls, burners, relief panels, tube bank zones and flue passages, and the fans. Still **boxes**: the other equipment (tanks, turbine, ballast, crew, gas valve unit and so on), chassis girders, rungs, headstocks, steps and skirts. Springs and dampers are illustrative, not sized. Not modelled: the brake-pipe and main-reservoir-pipe interfaces at both ends (the spec calls for them), screw-coupling links (the couplers are hooks only), individual boiler tubes (each tube bank is a block), yaw and lateral dampers, horn guides, pedestals, the wheel-profile standard (the profile is a simplified flange and 1:20-style taper, not a verified one), and the buffer shroud/retract mechanism. Fitting the real buffers forced the casing radius to 70 mm (keep-out) and the shaft radius to 53 mm (clutch clearance); both are CAD consequences, not design decisions. **Flange relief:** with the real flange shape, the tank sides cleared the tread but not the flange (-5 mm), so each tank is drawn with a 30 mm deep, 70 mm wide relief pocket in its wheel-side face; the build confirms 20 mm to the flange. Mass is 20,000 kg with the CoG at x +0.3 mm, z 0.866 m. Deviations from the section 5.1 boxes are listed in `mass_budget.md` section 6. No underbody diffuser is modelled (nothing fits above the 0.98 m keep-out).

### Open items and known limits

The full list is in `engineering_challenges.md`. In brief:

- **Closed:** the water tank was about 45 L short and the ballast pocket 116 kg short. Each tank unit is now 0.80 m wide (spec 0.75 m) and the ballast pocket 2.0 m wide (spec 1.8 m), with 38 L to spare. The ballast has since fallen to 36 kg, taken by the heavier boilers, the cockpit variant and the safety kit.
- **Cab:** two 1.88 m adults fit under a raised canopy, with 1.07 m of clear height over the seats and 101 mm above the helmet. This is a **space check only**: no seats, controls, access, escape route, heat protection or crash structure has been designed. The forward view is about 12° down to 14° up.
- **Coil wall:** 2.6 mm on the 25.4 mm tube. The stress figures behind it are second-hand, so the design-code values for the chosen grade and tube-metal temperature must still be read.
- **Boiler mass:** a first-order sizing (`boiler_sizing.py`) puts the four boilers at about **1,510 kg**, not the spec's 1,160 kg, and the budget carries 1,514 kg. The true figure could well be anywhere from 1.4 to 1.75 t. The casings were redrawn to make room for a burner (`BOILER_REDRAW.md`), but no burner is designed (`engineering_challenges.md` 7.9).
- **Gas safety:** the two burners in a casing are now walled apart, each with its own flue and explosion relief panel. The panels are not sized and the gas valves and controls are not designed (`engineering_challenges.md` 7.10).
- **Wheel flange relief:** the tank faces are 5 mm inside the flange tip. The CAD draws a 30 mm deep, 70 mm wide relief pocket in each tank's wheel-side face and the check confirms 20 mm to the flange. The OpenSCAD asserts still test the tread radius only.

### Future improvements

Seen in the model and set aside for now. None of it is in the figures above.

- **Earlier clutch lock-up.** Locking at 45 mph (30 % of N_opt) instead of 60 mph (40 %) cuts the clutch heat from 9.3 to 5.2 MJ a start and reaches 126 and 170 mph about 1.5 s sooner (down the bank). The price is about 6 % more launch force (20.0 against 18.8 kN), enough for adhesion to limit the start on damp rail as well as wet. The clutch's real behaviour is not modelled. The setting is `lock_frac` in `stoke_bank_sim.py`, and section 3 of its output shows the sweep.

---

## Generated files not in git

`Steam170_PWR_assembly.stl`, `Steam170_PWR_assembly.glb` and `Steam170_PWR_scene.blend` (about 33 MB together) are git-ignored. `python steam170_cad.py` regenerates the STL and GLB, and the Blender command above regenerates the scene. The STEP file and the renders are committed.
