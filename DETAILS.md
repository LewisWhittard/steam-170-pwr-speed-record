# Steam 170-PWR: technical detail

The summary is in [README.md](README.md).

**The figures in this file are for the current design:** the [cockpit variant](CAB_VARIANT.md) with the [redrawn and divided boilers](BOILER_REDRAW.md), under the [streamlined casing](CASING.md), with the [safety kit](SAFETY.md) as space and weight. The speeds are for the 0.52 drag target and take no credit for the casing doing better. Where a figure is for the original, smaller body, it says so.

This is rev E of the project's working specification, with the deviations listed in `mass_budget.md` section 6. That specification is not published in this repository: `SPECIFICATION.md` is its superseded rev B, and "rev E" in the other files means the specification this design follows. The name is another deliberate change: all files and outputs use **Steam 170-PWR**.

---

## Gating risk: record eligibility

**Whether any of this can count as a record attempt is not an engineering question, and no design change reduces the risk.** Four questions are open. They are **[Unverified]** and must be put to the record body (Guinness World Records, per rev E section 2) in writing before any money is spent on hardware:

| | Question |
|---|---|
| **(a)** | Does a flash-steam turbine vehicle count as a "steam locomotive"? The record page gives no definition. |
| **(b)** | Must it haul a train? The 1938 run hauled about 240 t (reported). |
| **(c)** | Is a 21.4 t vehicle a "locomotive"? |
| **(d)** | What timing method is accepted: peak or sustained, GPS plus trackside, number of runs, direction? |

**What the model says about (b).** In a first screen with a 240 t trailing load (assumed coach resistance, the adhesion of a 21.4 t vehicle), Steam 170-PWR as specified peaks at **103 mph (165 km/h)** when its 1,200 kg of water runs out at 706 s, and never reaches 126 mph. Tripling rated power and steam flow does not fix it, and even with unlimited water the peak over the 13 mile model bank is 123.8 mph. **If the record body requires a train, Steam 170-PWR as specified is not a candidate.** See `engineering_challenges.md`, risk 6.

Running 170 mph also needs a test track or overseas site (UK main lines are limited to 125 mph), regulator approval and pressure-equipment certification. All of that is unverified detail.

---

## Status: what was and was not executed

| Item | Status |
|---|---|
| `stoke_bank_sim.py` | **Executed**, exit code 0, about 10 s. Run on Python 3.13.14 with numpy 2.5.x and scipy 1.18.1 only. It is written for Python 3.10+ but has **not been run on any version other than 3.13**. |
| `steam170_cad.py` checks (placement, clearance, keep-out, hull, CoG, crew space, tank and ballast capacity, the casing's fit, weight and balance, and the yaw dampers against the turned bogie) | **Executed**, exit code 0. Needs no CadQuery. Seven copies with a yaw damper or bracket size deliberately made wrong were each rejected. On earlier versions of the layout, and not repeated since: sixteen deliberately broken copies (water tank, ballast pocket, gas pipes, crew space, canopy, crush zones and clearances) were each rejected, and five more for the casing checks (its weight, its centre of gravity, the parachute canister outside the rear cap, a tank through the casing's skin, and a turbine exhaust stopping short of the canopy). |
| `steam170_cad.py` CadQuery build and STEP/STL/GLB export | **Executed** (about 30 s) in a virtual environment with CadQuery 2.8.0 on Python 3.13, with the streamlined casing as the body. All placement checks pass (227 checked envelopes, 19,337 pairs, no overlap, keep-out or hull violation; the yaw damper brackets are let into the bogie space and have a check of their own). The casing's own checks pass: all equipment inside it, the buffers and hooks inside the end caps, the parachute canister inside the rear cap, the bogies clear of its skirts on an 80 m curve. All 238 detail shapes are checked to lie inside their envelopes, and every built detail solid is valid with the analytic bounding box (within 0.5 mm). The STEP (11.2 MB) re-imports with 377 solids, 0 invalid. The STL (17.9 MB, 358,840 triangles) is an assembly of separate solids, so it is **not** a single watertight mesh: use it for viewing, not for printing or meshing. Both are in millimetres and include the reference rails (bounding box 18.0 × 2.29 × 2.25 m; the vehicle alone is 12.91 × 2.29 × 2.13 m with the end caps on). |
| `steam170.scad` | **Generated, cross-checked, and partly executed. It draws the earlier wedge-nose shell round the same equipment, not the casing.** `--check-scad` reports 419 parameters and both tables (227 envelope rows, 238 detail rows) matching the script with 0 mismatches. The real OpenSCAD engine (a WebAssembly build, npm package openscad-wasm-prebuilt 1.2.0) was run on this file's `assert()` section: it passes with no errors, and three copies broken at the yaw damper brackets (without their exemption from the keep-out, no longer joined to the damper, or pushed through the shell) each trip the right assert. Each of the 238 detail shapes was also rendered on its own and its bounding box compared with the CadQuery one: all agree, with no difference at the 0.001 mm printed. On earlier versions of the file thirteen other broken copies were rejected too: the main roll hoop pushed back through the fire wall; the oil cooler pushed into the gearbox; the parachute canister stretched into the rear bogie's final drive; an instrument rack into the crew; a crew box through the canopy; a tank 30 mm too wide; the ballast pocket into the wheels; the pump lane into a fan; the thermal shield into a boiler casing; the relief vent touching a casing; a tube bank taller than its casing; a fan into a casing; and an air duct down onto a gas pipe. **The full assembly CSG render has not been run** (it is expected to be very slow in this engine), so the assembled `.scad` geometry as a whole is untested. The crew-posture, tank, ballast and casing checks exist only in the Python script. |
| `steam170_blender.py`, `Steam170_PWR_assembly.glb`, `Steam170_PWR_scene.blend`, `renders/` | **Executed** in headless Blender 4.1.1. The live Blender MCP connection was not used; the scene was built by running Blender in the background. The renders are presentation views; colours, lighting and ground are cosmetic and not engineering evidence. |
| `mass_budget_calc.py` | **Executed**; it writes `mass_budget.md`. |
| `risk_numbers.py` | **Executed**; its output is quoted in `engineering_challenges.md` and `PHASED_PLAN.md`. |
| `run_plan.py`, `cockpit_study.py`, `safety_study.py` | **Executed**, with numpy, scipy and matplotlib. Round sums for the three steps and the safety pages, and their pictures; **nothing validated** and no crash or structural analysis. |
| `hunting_study.py` | **Executed**, about a minute, with numpy, scipy and matplotlib. A linear sideways model of both bogies and the body; it reproduces two textbook results. Springs, dampers and inertias are **assumed** and **nothing is validated**; there is no non-linear or multibody analysis. See [BOGIE_HUNTING.md](BOGIE_HUNTING.md). |
| `lift_study.py` | **Executed**, with numpy, scipy and matplotlib. A sum of what takes weight off each wheel at 170 mph, from the two airflow runs; the track roughness model is checked against its closed form. Springs, heights, bend and track are **assumed** and **nothing is validated**. See [LIFT.md](LIFT.md). |
| `boiler_sizing.py` | **Executed**. A first-order heat-transfer estimate using textbook correlations typed from memory; **not validated** against any boiler or test. Its formulas were compared with the `ht` library and its layouts re-run in ThermoPower (next row). |
| `boiler_sim.py`, `boiler_model.mo` (OpenModelica 1.27.1, ThermoPower 4.0.0) | **Executed**, about 18 minutes: one boiler, steady running, three layouts at full, half and quarter power; then, in a second command of about 12 minutes, the design with its feed water stopping and the burner left on, at full power only. The library follows the water and steam along the tube; the flame, the gas-side and boiling heat transfer and the extra on the hot side of a tube are the sizing's own assumptions, so it **does not check those**. When the water stops, whether the wall dries is assumed too, and three cases are shown. Nothing measured. See [BOILER_SIM.md](BOILER_SIM.md). |
| `boiler_cross_check.py`, `boiler_model_msl.mo` (OpenModelica 1.27.1, ThermoPower 4.0.0) | **Executed**, 35 minutes with its optional full-boiling case (the rest was done by minute 28): the feed-water-stops runs again with the water tube rebuilt from the Modelica Standard Library's pipe and ThermoPower's boiling rule written out again, at the same firing. The times agree to within about a second except one line of the water row, which the first model's own tube fault (it loses track of about 90 g of water as the last of it boils off) probably moved. Both models share the steam tables, the flame, the gas side and the wall, so it **does not check those**. ThermoPower's full-boiling case stuck again and was stopped at its 30-minute limit, so that column of the page is from the one earlier run that finished. Nothing measured. See [BOILER_SIM.md](BOILER_SIM.md#checked-with-a-second-tube-model). |
| Allowable stress of the coil alloys | **Not verified against the design code.** The coil wall (2.6 mm on the 25.4 mm tube) is sized on figures from a [supplier's article](https://www.vicsteelpipe.com/info/austenitic-stainless-steel-tubes-in-asme-sa-103445581.html) that quotes ASME Section II Part D: lowest of TP316H, 321H and 347H, 83 MPa at 450 °C, 76 at 500 °C, 64 at 550 °C, 42 at 600 °C. The wall needs 51 MPa. The code tables themselves were not obtained. |
| `casing_cfd.py` (OpenFOAM v2606) | **Executed** for the earlier body and two casing shapes, on two meshes (about 0.4 to 0.7 million cells; steady k-omega SST at 76 m/s, half the vehicle against a symmetry plane). A first set of runs with a wrong turbulence setting was discarded. **No measurement of these shapes and no finer mesh.** Two later runs added the roof openings, one of them with a side wind (see `wind_study.py`). See [CASING.md](CASING.md). |
| `casing_validation.py` (OpenFOAM v2606) | **Executed**: four runs of a standard test shape with a published wind-tunnel drag (the Ahmed body), scaled to the casing's size and run through `casing_cfd.py`. At the casing's settings the set-up read 22 to 28 % high; one repeat at the tunnel's Reynolds number did not settle. See [the comparison](CASING.md#checked-against-a-standard-test-shape). |
| `casing_water.py` | **Executed**, about a minute. It runs `stoke_bank_sim.py` unchanged and prints the water a run needs, how wrong the drag could be before the claims fail, and where the casing's weight goes. |
| `cooling_study.py` | **Executed**, about 10 s, with numpy and scipy only. Arithmetic on figures from the simulator, the boiler sizing and the 3D model, plus round assumed ones; **not validated** against any test or thermal analysis. The floor options are an estimate for one spot above an axle. See [COOLING.md](COOLING.md). |
| `roof_study.py` | **Executed**, with numpy and scipy, on the two airflow runs with the roof outlets working. A one-dimensional heat estimate with assumed figures; **nothing measured**. See [COOLING.md](COOLING.md#the-roof-behind-the-flues). |
| `wind_study.py` | **Executed**, with numpy and scipy, on three `casing_cfd.py` runs: openings shut, openings working, and the whole vehicle with a 46 mph side wind (800 iterations each; each mesh failed one minor check). One wind angle, steady flow, **nothing measured**; the joint, latch and knock figures are assumptions. See [WIND_AND_OPENINGS.md](WIND_AND_OPENINGS.md). |
| Any independent review, wind-tunnel, multibody or thermal-disc analysis | **None done.** The only CFD is the coarse airflow study of the casing and the check of its set-up on a test shape, above. |

The CadQuery build refuses to run if the placement checks fail, so the STEP and STL files cannot come from a layout that fails them.

---

## Headline results

Baseline: Cd 0.52, A = 4.45 m², HEAVY resistance set, the drag of the air taken aboard (burners, plant space and cab), still air, 175 mph governor, 2.0 km level lead-in then 13 miles (20.9 km) at a model gradient of 1 in 200. **The gradient is a model assumption. The real bank is not uniform.** From `python stoke_bank_sim.py`.

**Cd 0.52 is the design target, not a measurement.** Rev E assumed 0.30. Stopping distances still credit no more than 0.30 of drag, because less drag means a longer stop. The streamlined casing is drawn to meet the target. Its airflow-model figure is about 0.28, but that is a coarse, unchecked estimate and none of it is counted here ([CASING.md](CASING.md)).

| Quantity | Result |
|---|---|
| 125 mph (201.2 km/h) | 89.6 s, 1.75 mi (2.81 km) |
| 126 mph (202.8 km/h) | 90.8 s, 1.79 mi (2.87 km) |
| 170 mph (273.6 km/h) | 203.3 s, 6.61 mi (10.64 km); with the 402 m timed section, 6.86 mi (11.04 km) used |
| 170 mph on level track | 286.1 s, 10.35 mi (16.66 km) |
| Peak speed | 172.9 mph (278.3 km/h) with the 175 mph governor; 176.9 mph (284.7 km/h) uncapped over the model bank |
| Water / Bio-LPG to 170 mph | 346 kg (762 lb) / 28.3 kg (62 lb) |
| Margin at 170 mph, level track | tractive 3 % (10.18 kN against 9.88 kN), adhesion 73 % |
| Emergency stop from 175 mph, dry | 3.04 km (1.89 mi) in 79 s with the drag parachute, 3.62 km (2.25 mi) if it fails; per disc 5.99 MJ and about 286 °C (adiabatic), or 7.14 MJ and 338 °C |
| Starting clutch | slips 35.2 s to 60 mph, 9.94 MJ, peak 551 kW; ratio 17.13 : 1 |
| Cd sensitivity, time to 170 mph (HEAVY / LIGHT) | 0.24: 139.7 / 132.3 s; 0.30: 147.0 / 138.4 s; 0.40: 163.7 / 151.7 s; 0.52: 203.3 / 178.9 s; 0.60: 340.2 / 220.5 s |

Against the rev E plausibility bands (not targets), checked on rev E's own body at its Cd of 0.30 and its own 20 t: 125 mph time is 26 % over the upper edge (78.3 s against 55-62 s) and 170 mph time is just over its upper edge (132.7 s against 100-130 s). Only the 125 mph time is more than 25 % outside a band. The current design at the 0.52 target is 35 to 65 % beyond the bands, which assume much less drag. A decomposition shows the bands match a constant-rail-power, flat-adhesion model, and that falling adhesion with speed plus the load-transfer penalty accounts for most of the gap. The full table is in `engineering_challenges.md` section 8.

Mass and balance: 19,845 kg calculated (the casing's skin is 1,403 kg of it, the cooling kit and end cap fixings 253 kg, the safety kit 760 kg, the yaw dampers 180 kg), 1,508 kg contingency (7.6 %), 47 kg ballast, **21,400 kg (47,179 lb)** operating mass. CoG x = -0.34 mm, z = 0.8805 m (34.7 in). Bogie loads 10,699 / 10,701 kg, axle loads 5,349 / 5,351 kg. Load transfer at the adhesion limit is ±505 kg per bogie (±252 kg per axle). Note that this unloads the **leading** bogie under traction; the spec's 10,416 / 9,584 kg figures (at its 20,000 kg) are the braking case. The skin's weight took 503 kg of the room under the old 20,000 kg ceiling, so the ceiling was raised to 20,500 kg; the cooling kit then took some of that room, and the safety kit raised the ceiling again, to 21,400 kg. The yaw dampers then took 180 kg. That leaves 7.8 % of the calculated mass as room for growth (8.8 % before the yaw dampers, 8.4 % before the safety kit, 9.9 % before the cooling kit, 10.2 % before the casing); the water is not cut (see [mass_budget.md](mass_budget.md) and [CASING.md](CASING.md)).

### Endurance (single-run vehicle)

At full steam flow, **1,200 kg of feedwater lasts about 12 minutes (11.8 min)** and **130 kg of Bio-LPG about 15 minutes (15.6 min)**. Steam 170-PWR is a **single-run vehicle that is refilled between runs.** The modelled run to the end of the bank uses 598 kg of water (50 %) and 48.9 kg of fuel (38 %). A two-way timing requirement would need a refill and a clutch and brake cool-down between runs.

---

## Files

Deliverables:

| File | What it is |
|---|---|
| `README.md` | Front page: summary, pictures and headline figures for the cockpit variant with redrawn boilers, under the streamlined casing. |
| `DETAILS.md` | This file. |
| `engineering_challenges.md` | Risk register: the five top risks plus record eligibility, each with cause, quantified effect, mitigation and residual risk. Also buffer-aperture drag, crew layout, brake energy, coil material, tank and ballast capacity, endurance, boiler sizing, the furnace and gas safety. |
| `mass_budget.md` | Itemised mass, CoG, bogie and axle loads, load transfer, placement against the packaging rules, tank, ballast and crew-space checks, imperial conversions. Generated by `mass_budget_calc.py`. |
| `stoke_bank_sim.py` | Standalone performance simulator (numpy and scipy only). Its defaults are the current design, and its summary prints the figures on the front page. |
| `PHASED_PLAN.md` | Stage-gated plan (paper study, no cost estimates) and venue speed check. |
| `CAB_VARIANT.md` | The cockpit variant: before and after, safety allowances, braking and performance. Its renders are in `renders/cab_variant/`. |
| `SAFETY.md`, `F1_COCKPIT.md`, `REAR_CAB.md` | The safety kit: what Formula 1 and aircraft practice give, the cell and hoops round the crew, and the crush nose chosen instead of a cab at the back. Their pictures are in `renders/cockpit/`. |
| `BOILER_REDRAW.md` | The boilers redrawn to make room for a burner, then divided so the two burners in a casing are kept apart, and what both cost. Its renders are in `renders/boiler_redraw/`. |
| `CASING.md` | The streamlined casing, now the body: its shape, the airflow study, the weight and water, the fit checks, what the rules say about buffers and covers, and how far to trust the airflow figures. Its study renders are in `renders/casing/`. |
| `COOLING.md` | The heat on one run and what takes it, the air in and out, hot surfaces and the brake drum idea. Its pictures are in `renders/cooling/`. |
| `WIND_AND_OPENINGS.md` | Wind along and across the track, panel joints, end cap fixings and where the hot gas goes. Its pictures are in `renders/wind/`. |
| `CATAPULT.md`, `catapult_study.py` | Whether a steam catapult could launch it: physics, record rules and an outline of the law. |
| `steam170_cad.py` | CadQuery model with placement checks (the casing's included), CoG report, STEP/STL/GLB export, and the generator for the `.scad` file. `--body legacy` builds the earlier wedge-nose shell instead of the casing. |
| `steam170.scad` | OpenSCAD model with its own `assert()` checks, drawing the earlier shell round the same equipment (not the casing). Generated from `steam170_cad.py`. Asserts executed; full assembly render not run. |
| `Steam170_PWR_assembly.step`, `Steam170_PWR_assembly.stl` | Assembly exports from the CadQuery run. |

Blender (visualisation only; the geometry is still generated by `steam170_cad.py`):

| File | What it is |
|---|---|
| `Steam170_PWR_assembly.glb` | Optional third export from `steam170_cad.py`: one named, coloured object per CAD solid, in millimetres. It is what Blender imports. |
| `steam170_blender.py` | Blender script: imports the GLB, scales it to metres, applies materials, adds sleepers under the reference rails, a sky and cameras, and renders six views (the last two are cuts through the cab and through a boiler casing), with a close-up of one bogie on request. Tested on Blender 4.1.1. |
| `Steam170_PWR_scene.blend` | The finished scene, saved from Blender 4.1.1 (opens in 4.1 and later). |
| `renders/` | Pictures. The front page uses `renders/streamlined_casing/`, the current design: `Steam170_PWR_hero.png` (3/4 view), `Steam170_PWR_cab.png` (nose and cab), `Steam170_PWR_xray_side.png` (side elevation, body ghosted), `Steam170_PWR_plan.png` (plan, body removed), and a section through the cab and one through a boiler casing. `renders/boiler_redraw/` and `renders/cab_variant/` show the two earlier layouts, `renders/casing/` the airflow study, `renders/cooling/` and `renders/wind/` those two studies, `renders/boiler_sim/` the boiler simulation, and the four files in `renders/` itself the original body. |
| `results/` | The outputs of the airflow and boiler runs behind the published figures, cut down and packed, with the commands that rebuild the tables and pictures from them ([results/README.md](results/README.md)). |

Supporting scripts (added to make the numbers reproducible):

| File | What it is |
|---|---|
| `mass_budget_calc.py` | Imports the item table from `steam170_cad.py`, runs the checks and writes `mass_budget.md`. No CadQuery needed. |
| `boiler_sizing.py` | First-order heat-transfer sizing of one boiler: coil length and mass, metal temperature, pressure drop, the room for a burner, what its air intake costs and a sensitivity table. The 1,514 kg boiler mass in `steam170_cad.py` comes from it. |
| `boiler_sim.py`, `boiler_model.mo`, `BOILER_SIM.md` | The same boiler in a published simulation library: tube wall temperatures for three layouts of the row facing the flame, and how fast the tubes overheat if the feed water stops with the burner left on, with their charts in `renders/boiler_sim/`. |
| `boiler_cross_check.py`, `boiler_model_msl.mo` | The feed-water-stops runs again in a second tube model, set beside the first: the times, the water each model cannot account for, and the picture `renders/boiler_sim/Steam170_PWR_second_model.png`. |
| `casing_geometry.py`, `casing_cfd.py`, `casing_validation.py`, `casing_charts.py`, `casing_renders.py`, `casing_water.py` | The casing: its shape (which `steam170_cad.py` builds and checks), the OpenFOAM runs and the check of their set-up, the charts and pictures, and the water and speed figures. See [CASING.md](CASING.md). |
| `cooling_study.py` | A first estimate of the heat on one run, what takes it, and the air in and out of the casing, with the heat chart, the brake drum picture and the floor options. See [COOLING.md](COOLING.md). |
| `roof_study.py` | Where the roof gets too hot for ordinary carbon fibre and what two ways of protecting it weigh, with its picture. See [COOLING.md](COOLING.md#the-roof-behind-the-flues). |
| `wind_study.py` | Wind, joints, end cap loads and the roof outlets, with its two pictures. See [WIND_AND_OPENINGS.md](WIND_AND_OPENINGS.md). |
| `run_plan.py`, `cockpit_study.py`, `safety_study.py` | The three steps to the record, and the sums and pictures for the safety pages. |
| `hunting_study.py`, `BOGIE_HUNTING.md` | A first estimate of the speed at which the bogies would start weaving, with its chart and a close-up of the yaw dampers in `renders/bogie/`. |
| `lift_study.py`, `LIFT.md` | A first estimate of air lift and the weight left on each wheel at 170 mph, with its chart in `renders/lift/`. |
| `risk_numbers.py` | Reproduces the derived numbers in `engineering_challenges.md` (hunting wavelengths, lift, stored energy, buffer drag, gear comparison, light-build case, wet braking, trailing-load power sweep) and the level-track run-up quoted in `PHASED_PLAN.md`. Imports `stoke_bank_sim.py`, `boiler_sizing.py` and `steam170_cad.py`. |

**Files that were in this folder before this work (not part of the rev E deliverables):**

| File | Status |
|---|---|
| `SPECIFICATION.md` | A **rev B** spec, now stale. It carries a "SUPERSEDED" banner at the top, and the real locomotive, class and operator names that appeared in its rev A column have been removed. Rev E supersedes it on: ballast in front and rear pockets (now one front pocket), "cab floor lowered between the inner axles" (now a raised floor at 1.00 m), load transfer of ±0.2 t per bogie (that was the per-axle figure), thermal input "about 5 MW" (now 5.45 MW into steam), 316L as a coil option (now 316H, 321H or 347H first), contingency 1,650 kg and ballast 1,810 kg (rev E: 1,654 and 1,806), CoG 0.77 m (rev E: 0.78 m), and no Cd 0.50 case or interference check. Kept for history only. Do not use it. |
| `RECORD_RULES_AND_CLASSIFICATION.md` | Working notes on the record and its rules. They originally named real locomotives, a class and operators, which broke the rev E naming rule (only "Steam 170-PWR" and "the 1938 steam record"). Those names have been removed and the record facts are unchanged. The file's tags (verified, reported, unverified) are as the author wrote them and were not re-checked here. |

Both files were edited only to remove the names, add the superseded banner, and mark one finished next step. They were added to this repository only after that edit, so no real names are in its git history.

---

## How to run

All commands run from this folder. Python 3.10+ is required. Everything except the CadQuery build needs only numpy and scipy (the boiler simulation also needs OpenModelica and ThermoPower).

```sh
python stoke_bank_sim.py                       # full report, about 10 s
python stoke_bank_sim.py --no-sweep            # skip the gear-ratio sweep
python stoke_bank_sim.py --cd 0.40 --set light # other drag and resistance set
python stoke_bank_sim.py --v-design 140 --lock-frac 0.45 --trailing-t 240
python stoke_bank_sim.py --area 4.1 --h-cog 0.794 --chute-cda 0 --no-intake-drag   # the original, smaller body

python steam170_cad.py --skip-build          # checks, CoG, loads (no CadQuery)
python steam170_cad.py                       # checks, then CadQuery build and STEP/STL/GLB export (about 30 s)
python steam170_cad.py --body legacy         # the same, with the earlier wedge-nose shell instead of the casing
python steam170_cad.py --emit-scad steam170.scad   # regenerate the OpenSCAD file
python steam170_cad.py --check-scad steam170.scad  # compare the .scad parameter block

python mass_budget_calc.py                     # rewrites mass_budget.md
python risk_numbers.py                         # numbers used in engineering_challenges.md and PHASED_PLAN.md
python casing_water.py                         # water a run needs, how wrong the drag can be, where the casing's weight goes (about a minute)
python boiler_sizing.py                        # boiler heat-transfer sizing and mass
python boiler_sim.py --thermopower THERMOPOWER_FOLDER   # one boiler in OpenModelica, about 18 minutes (BOILER_SIM.md)
python boiler_sim.py --formulas                # the sizing's formulas against the ht library (needs ht and iapws)
python boiler_sim.py --water-stops --thermopower THERMOPOWER_FOLDER   # that boiler with its feed water stopping, about 12 minutes (BOILER_SIM.md; needs fluids and iapws)
python boiler_cross_check.py --thermopower THERMOPOWER_FOLDER   # those runs again in a second tube model, up to about 35 minutes (BOILER_SIM.md; needs fluids and iapws)
python cooling_study.py                        # heat on one run, the air in and out, the floor (about 10 s)
python wind_study.py                           # wind, joints and end caps; airflow runs: WIND_AND_OPENINGS.md
python roof_study.py --still RUN_still --yaw RUN_yaw   # the hot roof, from two of those airflow runs
python run_plan.py                             # the three steps to the record (--picture needs matplotlib)
python cockpit_study.py                        # the cab as a Formula 1 cockpit, and the crew at the back
python safety_study.py                         # the sums on the safety page
python hunting_study.py                        # when the bogies would start weaving, about a minute
python lift_study.py                           # what is left on each wheel at 170 mph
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
blender -b --factory-startup --python steam170_blender.py -- --glb Steam170_PWR_assembly.glb --out renders/streamlined_casing --blend Steam170_PWR_scene.blend
blender -b --factory-startup --python steam170_blender.py -- --glb Steam170_PWR_assembly.glb --out renders/bogie --views bogie
```

Options after the `--`: `--samples N` (default 48), `--scale F` (resolution scale), `--exposure F`, `--views hero,xray_side,plan,cab,cab_section,boiler_section` (those six are the default; `bogie` is the close-up), `--no-render`. On Windows the executable is typically `C:\Program Files\Blender Foundation\Blender 4.1\blender.exe`. In a background run the scene is reset first, so do not point it at a file you want to keep. Run in a live Blender session it deletes nothing, but it does change that scene's render settings.

To render the OpenSCAD model (the full assembly has not been rendered in this work), install OpenSCAD and run `openscad -o Steam170_PWR_scad.stl steam170.scad`. The file contains `assert()` checks for interference, keep-out and hull containment, so a failing layout stops the render.

To change a dimension, edit the parameter block in `steam170_cad.py` (between `PARAM BLOCK BEGIN` and `PARAM BLOCK END`), then rerun the script with `--emit-scad steam170.scad`. The `.scad` file is generated, so edit the Python, not the `.scad`.

---

## Assumptions

Each assumption is a named parameter in the code. The ones that matter most:

- **Vehicle.** Bo-Bo, 4 driven axles, 1,435 mm gauge, 914 mm wheels, bogie centres ±2.8 m, wheelbase 2.2 m, length 10.70 m over buffers (12.90 m with the end caps on; the earlier shell was 9.50 m long), 2.28 m wide, 2.10 m high at the cockpit canopy (the roof is 1.88 m), 21,400 kg ceiling (20,000 kg before the casing, 20,500 kg before the safety kit). The cab is over the leading bogie with a raised floor at z = 1.00 m, and holds two adults under a raised canopy, in a cell with roll hoops, with a crush nose in the front end cap (a space check only). The body is the streamlined casing: smooth sides, skirts down to 0.20 m, a belly pan, and removable end caps over the buffers and draw hooks ([CASING.md](CASING.md)).
- **Plant.** Four monotube flash boilers, 68.9 bar, 450 °C, 1.70 kg/s at full flow, 895 kW at the turbine shaft, 88 % transmission (788 kW at the rail), 85 % boiler efficiency, feedwater at 20 °C, Bio-LPG at 46 MJ/kg. Steam properties are IAPWS-IF97 regions 1, 2 and 4, implemented in the script and checked against the IAPWS verification values (maximum relative error 2.1e-9) and the independent `iapws` package. A conventional fire-tube boiler was considered and rejected (decision record 4.1), and must not be substituted.
- **Turbine and clutch.** Impulse turbine, P = P_rated · 4ν(1-ν) with ν = N/N₀ and N₀ = 2 N_opt. Controlled-slip starting clutch holds the turbine at 40 % of N_opt until lock-up. Ratio 17.13 : 1 (N_opt at 150 mph), chosen from the sweep the simulator prints. It was 19.03 : 1 (135 mph) until the drag target rose to 0.52.
- **Resistance.** Davis form. HEAVY (baseline): A = 643 N, B = 9.87 N per m/s, from Davis (1926) plain-bearing coefficients quoted for 20 t and scaled with the vehicle's mass: all of B, and 127.5 N of A (the 1.3 lb/ton rolling term; the other 515.5 N is per axle). At 21,400 kg that adds about 61 N at 170 mph (0.6 % of the total drag). LIGHT: A = 250 N, B = 5.5 N per m/s, a **judgement value** and the optimistic bound, scaled the same way. Aerodynamics through Cd · A · ρ with Cd 0.52 as the target (0.24, 0.30, 0.40 and 0.60 as sensitivities; rev E assumed 0.30), A = 4.45 m² (the casing's own frontal area is 4.27 m², and its airflow-model drag area of 1.24 m² would be Cd 0.28 on the 4.45 m²; neither is used), ρ = 1.225 kg/m³. While firing, the combustion air is taken aboard at road speed (2.5 kg/s at full flow, about 190 N at 170 mph), and 0.7 kg/s of outside air for the plant space and cab all the time (53 N). Wind along the track is zero unless set with `--headwind`. +8 % effective mass for rotating inertia.
- **Adhesion.** μ₀ = 0.15 dry, with the Curtius-Kniffler dry-rail shape for speed dependence, and a load-transfer penalty because all axles get equal torque.
- **Track.** 2.0 km level lead-in (assumed), then 13 miles at a constant 1 in 200. Integration is RK4 at 0.1 s, cross-checked against scipy RK45 (agreement to 0.00 s at 170 mph).
- **Braking.** 2.0 s application delay, adhesion-limited disc braking at 0.90 × μ(v), 30 kN cap, aerodynamic drag (credited at no more than Cd 0.30) and rolling drag, a drag parachute (drag area 2.5 m², assumed) after 3 s, no dynamic brake. Eight discs of 45 kg friction ring, adiabatic estimate only.
- **Not modelled** in the simulator: aerodynamic lift, crosswind, curves, bogie hunting, boiler warm-up, turbine and clutch dynamics, wet rail in the traction run, and track-circuit shunting. Crosswind has a separate first estimate ([WIND_AND_OPENINGS.md](WIND_AND_OPENINGS.md)), and so does bogie hunting ([BOGIE_HUNTING.md](BOGIE_HUNTING.md)) and lift with the loads on the wheels ([LIFT.md](LIFT.md)). The turbine's two stages are not modelled separately (one generic impulse speed-power curve is used), and the four boilers are treated as one steam flow, so independent control of each is not modelled.
- **CAD.** Two layers. The *checked envelopes* are boxes and cylinders with a minimum clearance of 20 mm (touching counts as a failure), the bogie keep-out below z = 0.98 m (only the yaw damper brackets are let into it, with a check of their own), and the earlier 30 mm shell kept as an envelope that the equipment must stay inside (the casing contains it and has its own checks). The *detail shapes* drawn inside them are real geometry: oval buffers (round casing and ram, oval head), flanged wheels with hub and web, axles, axleboxes, coil springs, primary dampers, kinked bogie side frames, bolsters, final-drive drums, brake discs and callipers, couplers, the deck outline, a chamfered nose and tail, the boiler casings with their dividing walls, burners, relief panels, tube bank zones and flue passages, the fans, and the yaw dampers. Still **boxes**: the other equipment (tanks, turbine, ballast, crew, gas valve unit and so on, and the safety kit's hoops, crush nose, guides and the rest), chassis girders, rungs, headstocks and steps, and the yaw dampers' brackets and lugs. The **casing** is a skin lofted from stations (skirts, belly pan, canopy fairing and end caps, with no frames, fixings or doors), built from `casing_geometry.py`. Springs and dampers are illustrative, not sized. Not modelled: the brake-pipe and main-reservoir-pipe interfaces at both ends (the spec calls for them), screw-coupling links (the couplers are hooks only), individual boiler tubes (each tube bank is a block), lateral dampers, horn guides, pedestals, the wheel-profile standard (the profile is a simplified flange and 1:20-style taper, not a verified one), and the buffer shroud/retract mechanism. Fitting the real buffers forced the casing radius to 70 mm (keep-out) and the shaft radius to 53 mm (clutch clearance); both are CAD consequences, not design decisions. **Flange relief:** with the real flange shape, the tank sides cleared the tread but not the flange (-5 mm), so each tank is drawn with a 30 mm deep, 70 mm wide relief pocket in its wheel-side face; the build confirms 20 mm to the flange. Mass is 21,400 kg with the CoG at x -0.34 mm, z 0.8805 m. Deviations from the section 5.1 boxes are listed in `mass_budget.md` section 6. No underbody diffuser is modelled (nothing fits above the 0.98 m keep-out).

### Open items and known limits

The full list is in `engineering_challenges.md`. In brief:

- **Closed:** the water tank was about 45 L short and the ballast pocket 116 kg short. Each tank unit is now 0.80 m wide (spec 0.75 m) and the ballast pocket 2.0 m wide (spec 1.8 m), with 38 L to spare. The ballast then fell to 36 kg, taken by the heavier boilers, the cockpit variant and the gas safety kit, and then a 39 kg plug: the casing's skin took 503 kg of the room under the ceiling, so the ceiling was raised from 20,000 kg to 20,500 kg, which kept the growth allowance at 9.7 %. The cooling kit and end cap fixings then took 253 kg of that room (8.2 % and a 45 kg plug). The safety kit added 760 kg and the ceiling went to 21,400 kg: an 8.6 % allowance and a 44 kg plug. The yaw dampers then took 180 kg: the allowance is now 7.6 % and the plug 47 kg.
- **Cab:** two 1.88 m adults fit under a raised canopy, with 1.07 m of clear height over the seats and 101 mm above the helmet. This is a **space check only**: no seats, controls, access, escape route, heat protection or crash structure has been designed. The forward view is about 12° down to 16° up.
- **Casing:** a shape, not a design. The skin's weight (14 kg/m² carried, 8 to 20 possible) is a judgement. The airflow figure (Cd about 0.28) is a coarse, unchecked estimate that the front-page speeds do not use. The panels, fixings, access doors, bogie cooling and parachute strop are not designed, and the turbine exhaust is only a bare duct. The pumps were moved 0.91 m forward to balance the skin (and later 0.34 m back for the cooling kit, then 1.04 m further back for the safety kit), with no pipework drawn. The full list is in [CASING.md](CASING.md).
- **Cooling and air:** only allowances, from a first estimate ([COOLING.md](COOLING.md)): an oil cooler for the clutch and gearbox, warm water for the LPG vaporiser, air through the plant space and cab all the time, the exhaust duct and some heat protection. With the end cap fixings they are 253 kg of the mass budget, the main items are drawn in the 3D model, and the air taken aboard is in the headline results (about 9 s to 170 mph on flat track). None of it is designed. The brake discs also sit 22 cm under the crew and the fuel tank: a first estimate puts that floor at about 60 to 80 °C after a stop with nothing added. The [options](COOLING.md#keeping-the-heat-off-the-floor) are compared, and none is chosen.
- **Safety kit:** in the model and the weights as space and mass only ([SAFETY.md](SAFETY.md)). Nothing in it is sized or designed, and nobody qualified has looked at it. The derailment guides hang below the casing's skirts, are not in the airflow model and have not been checked against points and crossings. To keep the balance, some electrical equipment moved to the back, near the gas, so it would have to be of types that cannot spark.
- **Coil wall:** 2.6 mm on the 25.4 mm tube. The stress figures behind it are second-hand, so the design-code values for the chosen grade and tube-metal temperature must still be read.
- **Boiler mass:** a first-order sizing (`boiler_sizing.py`) puts the four boilers at about **1,510 kg**, not the spec's 1,160 kg, and the budget carries 1,514 kg. The true figure could well be anywhere from 1.4 to 1.75 t. The casings were redrawn to make room for a burner (`BOILER_REDRAW.md`), but no burner is designed (`engineering_challenges.md` 7.9).
- **Gas safety:** the two burners in a casing are now walled apart, each with its own flue and explosion relief panel. The panels are not sized and the gas valves and controls are not designed (`engineering_challenges.md` 7.10).
- **Wheel flange relief:** the tank faces are 5 mm inside the flange tip. The CAD draws a 30 mm deep, 70 mm wide relief pocket in each tank's wheel-side face and the check confirms 20 mm to the flange. The OpenSCAD asserts still test the tread radius only.

### Future improvements

Seen in the model and set aside for now. None of it is in the figures above.

- **Earlier clutch lock-up.** Locking at 45 mph (30 % of N_opt) instead of 60 mph (40 %) cuts the clutch heat from 9.9 to 5.5 MJ a start and reaches 126 and 170 mph about 1.9 s sooner (down the bank). The price is about 6 % more launch force (20.0 against 18.8 kN), which is only just within what damp rail can take (20.4 kN). The clutch's real behaviour is not modelled. The setting is `lock_frac` in `stoke_bank_sim.py`, and section 3 of its output shows the sweep.
- **Rear-facing flue and exhaust outlets.** Pointing them backwards would use their jets to push, by about 150 N at full power before losses in the bends. More hot gas would then reach the tail, where the parachute is. See [COOLING.md](COOLING.md#future-improvement-not-counted).
- **Brake drums with split air streams,** after McLaren's 2025 Formula 1 car. About 20 °C off the hottest disc and, more usefully, a way to steer brake heat away from the floor. The intakes need shutters. Not needed for a single run: half an hour for the discs to cool afterwards is acceptable. Not designed. See [COOLING.md](COOLING.md#brake-drums-after-mclarens-2025-formula-1-car).
  - **The alternative for the floor: an insulating blanket.** 10 mm of aerogel on top of the floor above each bogie, with fans put under the bogies once stopped, protects what stands on the floor more simply than drums, and about fits the 30 kg already allowed. See [COOLING.md](COOLING.md#keeping-the-heat-off-the-floor).

---

## Generated files not in git

`Steam170_PWR_assembly.stl`, `Steam170_PWR_assembly.glb` and `Steam170_PWR_scene.blend` (about 35 MB together) are git-ignored. `python steam170_cad.py` regenerates the STL and GLB, and the Blender command above regenerates the scene. The STEP file and the renders are committed.
