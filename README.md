# Steam 170-PWR (Power-to-Weight Ratio)

**A British concept study for a 170 mph flash-steam turbine rail vehicle, aiming to beat the 1938 steam locomotive speed record.**

![Steam 170-PWR flash-steam turbine rail vehicle concept, three-quarter view](renders/Steam170_PWR_hero.png)

> **A concept on paper, not a certified design.** Nothing has been built or tested, and every number is a model output for stated assumptions, not a measurement. Nothing here is an engineering approval, a safety case or regulatory advice. No affiliation with, or endorsement by, any railway operator, manufacturer or heritage body is claimed.

Jump to: [record eligibility](#gating-risk-record-eligibility) · [results](#headline-results) · [what was run](#status-what-was-and-was-not-executed) · [how to run](#how-to-run) · [licence](#licence-notice)

## At a glance

| | |
|---|---|
| **Target** | 170+ mph. The 1938 record is 125 mph ratified, with a brief 126 mph reading |
| **Layout** | Bo-Bo, four driven axles, standard gauge, two crew |
| **Power** | Four flash boilers (68.9 bar, 450 °C) and a turbine, giving 788 kW at the rail |
| **Mass** | 20 t ready to run |
| **Fuel and water** | 130 kg of Bio-LPG and 1,200 kg of water: one run, then refill |
| **Size** | 9.75 m over buffers, 2.28 m wide, 1.88 m high |

## What the model says

Time and distance from a standing start:

| | Down the bank | Flat track |
|---|---|---|
| **126 mph** | 75.2 s, 2.34 km | 75.8 s, 2.37 km |
| **170 mph** | 130.3 s, 6.06 km | 139.5 s, 6.69 km |
| **Water used by 170 mph** | 218 kg | 234 kg |

"Down the bank" means 2 km of flat track and then a steady 1 in 200 descent. The two barely differ up to 126 mph, because most of that distance is on the flat part anyway.

- An emergency stop from 175 mph on dry rail takes about 3.6 km.
- It **cannot haul a train** at record speed. With 240 t behind it the model peaks at 112 mph, so if the record rules require a train, this design is not a candidate.

## A closer look

![Side view with the body shell see-through, showing the equipment layout](renders/Steam170_PWR_xray_side.png)

*Side view with the shell see-through: fuel (green) at the back, boilers (red) in the middle, then the turbine (yellow) and the cab (pale blue) at the front. The water tanks and ballast sit between the bogies, behind the grey skirt.*

![Plan view with the body shell removed](renders/Steam170_PWR_plan.png)

*From above with the shell removed: four boilers in a 2 × 2 block, water tanks (blue) beneath them, and the two crew side by side.*

![Close-up of the nose, cab, buffers and leading bogie](renders/Steam170_PWR_cab.png)

*The nose, cab and leading bogie.*

The equipment is drawn as plain blocks. These renders show how the space and weight are laid out, not a detailed design.

## A different approach to the record

This idea is inspired by the steam car record. In 2009 a British team broke that record, which had stood since 1906, averaging 139.8 mph with twelve boilers and a steam turbine ([National Motor Museum](https://nationalmotormuseum.org.uk/vehicle-collection/british-steam-car-inspiration/)). This project has no connection with that team.

The aim here is to carry that approach over to rails: rather than a big conventional locomotive, a small, light vehicle with flash boilers and a turbine. If it gets someone looking at the 1938 steam record differently, it has done its job. You are free to use any of it under the [licence](#licence-notice).

The author is not a rail engineer. The study was worked up with AI help, and **none of it has been independently checked**.

The big questions still open:

1. **Eligibility:** would the record body accept a 20 t flash-steam turbine vehicle with no train?
2. **Boilers:** the sizing is first-order and unvalidated, and the furnace is not designed.
3. **Coil wall:** the stress figures behind it are second-hand and need checking against the design code.
4. **Behaviour at speed:** stability, aerodynamic lift and crosswind are not simulated.
5. **Cab:** only the space has been checked. There is no escape, crash or heat protection design.

## About the name

170 is the design speed in mph. PWR is power-to-weight ratio: the idea is to keep the vehicle light, so that it gets up to speed within the track and water available. At the top end, what matters most is power against air drag.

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

**What the model says about (b).** In a first screen with a 240 t trailing load (assumed coach resistance, the adhesion of a 20 t vehicle), Steam 170-PWR as specified peaks at **112 mph (181 km/h)** when its 1,200 kg of water runs out at 724 s, and never reaches 126 mph. Tripling rated power and steam flow does not fix it, and even with unlimited water the peak over the 13 mile model bank is 124.5 mph. **If the record body requires a train, Steam 170-PWR as specified is not a candidate.** See `engineering_challenges.md`, risk 6.

Running 170 mph also needs a test track or overseas site (UK main lines are limited to 125 mph), regulator approval and pressure-equipment certification. All of that is unverified detail.

---

## Status: what was and was not executed

| Item | Status |
|---|---|
| `stoke_bank_sim.py` | **Executed**, exit code 0, about 10 s. Run on Python 3.13.14 with numpy 2.5.x and scipy 1.18.1 only. It is written for Python 3.10+ but has **not been run on any version other than 3.13**. |
| `steam170_cad.py` checks (placement, clearance, keep-out, hull, CoG, crew space, tank and ballast capacity) | **Executed**, exit code 0. Needs no CadQuery. Eight deliberately broken copies were each rejected by the tank, ballast and crew checks. |
| `steam170_cad.py` CadQuery build and STEP/STL/GLB export | **Executed** in a virtual environment with CadQuery 2.8.0 on Python 3.13. All placement checks pass (142 checked envelopes, 6,159 pairs, no overlap, keep-out or hull violation), all 132 detail shapes are checked to lie inside their envelopes, and every built detail solid is valid with the analytic bounding box (within 0.5 mm). The STEP (4.8 MB) re-imports with 177 solids, 0 invalid. The STL (16.8 MB, 335,580 triangles) is an assembly of separate solids with an open-bottomed shell, so it is **not** a single watertight mesh: use it for viewing, not for printing or meshing. Both are in millimetres and include the reference rails (bounding box 11.0 × 2.28 × 2.03 m). |
| `steam170.scad` | **Generated, cross-checked, and partly executed.** `--check-scad` reports 238 parameters and both tables (142 envelope rows, 132 detail rows) matching the script with 0 mismatches. The real OpenSCAD engine (a WebAssembly build, npm package openscad-wasm-prebuilt 1.2.0) was run on the file's `assert()` section: it passes with no errors, and three deliberately broken copies (crew box through the roof; instrument rack too close to the crew; tank too close to the girder) trip the right asserts. Each of the 132 detail shapes was also rendered on its own and its bounding box compared with the CadQuery one: all agree to within 0.01 mm. **The full assembly CSG render has not been run** (it is expected to be very slow in this engine), so the assembled `.scad` geometry as a whole is untested. The crew-posture, tank and ballast checks exist only in the Python script. |
| `steam170_blender.py`, `Steam170_PWR_assembly.glb`, `Steam170_PWR_scene.blend`, `renders/` | **Executed** in headless Blender 4.1.1. The live Blender MCP connection was not used; the scene was built by running Blender in the background. The renders are presentation views; colours, lighting and ground are cosmetic and not engineering evidence. |
| `mass_budget_calc.py` | **Executed**; it writes `mass_budget.md`. |
| `risk_numbers.py` | **Executed**; its output is quoted in `engineering_challenges.md` and `PHASED_PLAN.md`. |
| `boiler_sizing.py` | **Executed**. A first-order heat-transfer estimate using textbook correlations typed from memory; **not validated** against any boiler, test or independent calculation. |
| Allowable stress of the coil alloys | **Not verified against the design code.** The coil wall (2.6 mm on the 25.4 mm tube) is sized on figures from a [supplier's article](https://www.vicsteelpipe.com/info/austenitic-stainless-steel-tubes-in-asme-sa-103445581.html) that quotes ASME Section II Part D: lowest of TP316H, 321H and 347H, 83 MPa at 450 °C, 76 at 500 °C, 64 at 550 °C, 42 at 600 °C. The wall needs 51 MPa. The code tables themselves were not obtained. |
| Any independent review, wind-tunnel, CFD, multibody or thermal-disc analysis | **None done.** |

The CadQuery build refuses to run if the placement checks fail, so the STEP and STL files cannot come from a layout that fails them.

---

## Headline results

Baseline: Cd 0.30, A = 4.1 m², HEAVY resistance set, 175 mph governor, 2.0 km level lead-in then 13 miles (20.9 km) at a model gradient of 1 in 200. **The gradient is a model assumption. The real bank is not uniform.** From `python stoke_bank_sim.py`.

| Quantity | Result |
|---|---|
| 125 mph (201.2 km/h) | 74.4 s, 1.42 mi (2.29 km) |
| 126 mph (202.8 km/h) | 75.2 s, 1.45 mi (2.34 km) |
| 170 mph (273.6 km/h) | 130.3 s, 3.76 mi (6.06 km); with the 402 m timed section, 4.01 mi (6.46 km) used |
| Peak speed | 173.8 mph (279.7 km/h) with the 175 mph governor; 200.0 mph (321.9 km/h) uncapped over the model bank |
| Water / Bio-LPG to 170 mph | 218 kg (481 lb) / 17.9 kg (39 lb) |
| Margin at 170 mph, level track | tractive 68 % (9.67 kN against 5.74 kN), adhesion 179 % |
| Emergency stop from 175 mph, dry | 3.61 km (2.25 mi) in 90 s; 6.68 MJ and about 317 °C (adiabatic) per disc |
| Starting clutch | slips 26.9 s to 54 mph, 7.43 MJ, peak 548 kW; ratio 19.03 : 1 |
| Cd sensitivity, time to 170 mph (HEAVY / LIGHT) | 0.24: 124.4 / 118.2 s; 0.30: 130.3 / 123.1 s; 0.40: 143.2 / 133.6 s; 0.50: 164.4 / 149.4 s |

Against the rev E plausibility bands (not targets): 125 mph time is 20 % over the upper edge (74.4 s against 55-62 s) and 170 mph time sits at the upper edge (130.3 s against 100-130 s). No result is more than 25 % outside a band. A decomposition shows the bands match a constant-rail-power, flat-adhesion model, and that falling adhesion with speed plus the load-transfer penalty accounts for most of the gap. The full table is in `engineering_challenges.md` section 8.

Mass and balance (`mass_budget.md`): 16,830 kg calculated, 1,683 kg contingency, 1,487 kg ballast, **20,000 kg (44,092 lb)** operating mass. CoG x = -0.18 mm, z = 0.794 m (31.3 in). Bogie loads 9,999.4 / 10,000.6 kg, axle loads 5,000 / 5,000 kg. Load transfer at the adhesion limit is ±425 kg per bogie (±213 kg per axle). Note that this unloads the **leading** bogie under traction; the spec's 10,416 / 9,584 kg figures are the braking case.

### Endurance (single-run vehicle)

At full steam flow, **1,200 kg of feedwater lasts about 12 minutes (11.8 min)** and **130 kg of Bio-LPG about 15 minutes (15.6 min)**. Steam 170-PWR is a **single-run vehicle that is refilled between runs.** The modelled run to the end of the bank uses 422 kg of water (35 %) and 34.6 kg of fuel (27 %). A two-way timing requirement would need a refill and a clutch and brake cool-down between runs.

---

## Files

Deliverables:

| File | What it is |
|---|---|
| `README.md` | This file. |
| `engineering_challenges.md` | Risk register: the five top risks plus record eligibility, each with cause, quantified effect, mitigation and residual risk. Also buffer-aperture drag, crew layout and clear height, brake energy, coil material, tank and ballast capacity and endurance. |
| `mass_budget.md` | Itemised mass, CoG, bogie and axle loads, load transfer, placement against the packaging rules, tank, ballast and crew-space checks, imperial conversions. Generated by `mass_budget_calc.py`. |
| `stoke_bank_sim.py` | Standalone performance simulator (numpy and scipy only). |
| `PHASED_PLAN.md` | Stage-gated plan (paper study, no cost estimates) and venue speed check. |
| `steam170_cad.py` | CadQuery model with placement checks, CoG report, STEP/STL export, and the generator for the `.scad` file. |
| `steam170.scad` | OpenSCAD model with its own `assert()` checks. Generated from `steam170_cad.py`. Asserts and per-detail shapes executed; full assembly render not run. |
| `Steam170_PWR_assembly.step`, `Steam170_PWR_assembly.stl` | Assembly exports from the CadQuery run. |

Blender (visualisation only; the geometry is still generated by `steam170_cad.py`):

| File | What it is |
|---|---|
| `Steam170_PWR_assembly.glb` | Optional third export from `steam170_cad.py`: one named, coloured object per CAD solid, in millimetres. It is what Blender imports. |
| `steam170_blender.py` | Blender script: imports the GLB, scales it to metres, applies materials, adds sleepers under the reference rails, a sky and cameras, and renders four views. Tested on Blender 4.1.1. |
| `Steam170_PWR_scene.blend` | The finished scene, saved from Blender 4.1.1 (opens in 4.1 and later). |
| `renders/` | `Steam170_PWR_hero.png` (3/4 view), `Steam170_PWR_cab.png` (nose and cab), `Steam170_PWR_xray_side.png` (side elevation, shell ghosted) and `Steam170_PWR_plan.png` (plan, shell removed). |

Supporting scripts (added to make the numbers reproducible):

| File | What it is |
|---|---|
| `mass_budget_calc.py` | Imports the item table from `steam170_cad.py`, runs the checks and writes `mass_budget.md`. No CadQuery needed. |
| `boiler_sizing.py` | First-order heat-transfer sizing of one boiler: coil length and mass, metal temperature, pressure drop and a sensitivity table. The 1,450 kg boiler mass in `steam170_cad.py` comes from it. |
| `risk_numbers.py` | Reproduces the derived numbers in `engineering_challenges.md` (hunting wavelengths, lift, stored energy, buffer drag, ballast-off case, wet braking, trailing-load power sweep) and the level-track run-up quoted here and in `PHASED_PLAN.md`. Imports `stoke_bank_sim.py`. |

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
blender -b --factory-startup --python steam170_blender.py -- --glb Steam170_PWR_assembly.glb --out renders --blend Steam170_PWR_scene.blend
```

Options after the `--`: `--samples N` (default 48), `--scale F` (resolution scale), `--exposure F`, `--views hero,xray_side,plan,cab`, `--no-render`. On Windows the executable is typically `C:\Program Files\Blender Foundation\Blender 4.1\blender.exe`. In a background run the scene is reset first, so do not point it at a file you want to keep. Run in a live Blender session it deletes nothing, but it does change that scene's render settings.

To render the OpenSCAD model (the full assembly has not been rendered in this work), install OpenSCAD and run `openscad -o Steam170_PWR_scad.stl steam170.scad`. The file contains `assert()` checks for interference, keep-out and hull containment, so a failing layout stops the render.

To change a dimension, edit the parameter block in `steam170_cad.py` (between `PARAM BLOCK BEGIN` and `PARAM BLOCK END`), then rerun the script with `--emit-scad steam170.scad`. The `.scad` file is generated, so edit the Python, not the `.scad`.

---

## Assumptions

Each assumption is a named parameter in the code. The ones that matter most:

- **Vehicle.** Bo-Bo, 4 driven axles, 1,435 mm gauge, 914 mm wheels, bogie centres ±2.8 m, wheelbase 2.2 m, length 9.75 m over buffers (body 8.55 m), 2.28 m wide, 1.88 m high, 20,000 kg ceiling. The cab is over the leading bogie with a raised floor at z = 1.00 m, and holds two semi-reclined adults with their legs forward under the nose (a space check only).
- **Plant.** Four monotube flash boilers, 68.9 bar, 450 °C, 1.70 kg/s at full flow, 895 kW at the turbine shaft, 88 % transmission (788 kW at the rail), 85 % boiler efficiency, feedwater at 20 °C, Bio-LPG at 46 MJ/kg. Steam properties are IAPWS-IF97 regions 1, 2 and 4, implemented in the script and checked against the IAPWS verification values (maximum relative error 2.1e-9) and the independent `iapws` package. A conventional fire-tube boiler was considered and rejected (decision record 4.1), and must not be substituted.
- **Turbine and clutch.** Impulse turbine, P = P_rated · 4ν(1-ν) with ν = N/N₀ and N₀ = 2 N_opt. Controlled-slip starting clutch holds the turbine at 40 % of N_opt until lock-up. Ratio 19.03 : 1 (N_opt at 135 mph), chosen by a stated sweep, and the optimum is flat.
- **Resistance.** Davis form. HEAVY (baseline): A = 643 N, B = 9.87 N per m/s, from Davis (1926) plain-bearing coefficients for 20 t. LIGHT: A = 250 N, B = 5.5 N per m/s, a **judgement value** and the optimistic bound. Aerodynamics through Cd · A · ρ with Cd 0.30 baseline (0.24, 0.40 and 0.50 as sensitivities), A = 4.1 m², ρ = 1.225 kg/m³. +8 % effective mass for rotating inertia.
- **Adhesion.** μ₀ = 0.15 dry, with the Curtius-Kniffler dry-rail shape for speed dependence, and a load-transfer penalty because all axles get equal torque.
- **Track.** 2.0 km level lead-in (assumed), then 13 miles at a constant 1 in 200. Integration is RK4 at 0.1 s, cross-checked against scipy RK45 (agreement to 0.00 s at 170 mph).
- **Braking.** 2.0 s application delay, adhesion-limited disc braking at 0.90 × μ(v), 30 kN cap, aerodynamic and rolling drag, no dynamic brake. Eight discs of 45 kg friction ring, adiabatic estimate only.
- **Not modelled.** Aerodynamic lift, crosswind, curves, bogie hunting, boiler warm-up, turbine and clutch dynamics, wet rail in the traction run, and track-circuit shunting. The turbine's two stages are not modelled separately (one generic impulse speed-power curve is used), and the four boilers are treated as one steam flow, so independent control of each is not modelled.
- **CAD.** Two layers. The *checked envelopes* are boxes and cylinders with a minimum clearance of 20 mm (touching counts as a failure), the bogie keep-out below z = 0.98 m and a 30 mm shell. The *detail shapes* drawn inside them are real geometry: oval buffers (round casing and ram, oval head), flanged wheels with hub and web, axles, axleboxes, coil springs, primary dampers, kinked bogie side frames, bolsters, final-drive drums, brake discs and callipers, couplers, the deck outline, and a chamfered nose and tail. Still **boxes**: the equipment items (boiler, tanks, turbine, ballast, crew and so on), chassis girders, rungs, headstocks, steps and skirts. Springs and dampers are illustrative, not sized. Not modelled: the brake-pipe and main-reservoir-pipe interfaces at both ends (the spec calls for them), screw-coupling links (the couplers are hooks only), helical boiler coils (the boilers are boxes), yaw and lateral dampers, horn guides, pedestals, the wheel-profile standard (the profile is a simplified flange and 1:20-style taper, not a verified one), and the buffer shroud/retract mechanism. Fitting the real buffers forced the casing radius to 70 mm (keep-out) and the shaft radius to 53 mm (clutch clearance); both are CAD consequences, not design decisions. **Flange relief:** with the real flange shape, the tank sides cleared the tread but not the flange (-5 mm), so each tank is drawn with a 30 mm deep, 70 mm wide relief pocket in its wheel-side face; the build confirms 20 mm to the flange. Mass is 20,000 kg with the CoG at x -0.2 mm, z 0.794 m. Deviations from the section 5.1 boxes are listed in `mass_budget.md` section 6. No underbody diffuser is modelled (nothing fits above the 0.98 m keep-out).

### Open items and known limits

The full list is in `engineering_challenges.md`. In brief:

- **Closed:** the water tank was about 45 L short and the ballast pocket 116 kg short. Each tank unit is now 0.80 m wide (spec 0.75 m) and the ballast pocket 2.0 m wide (spec 1.8 m), with 38 L to spare; the pocket now has 391 kg to spare, because the heavier boilers take ballast out.
- **Cab:** two 1.88 m adults now fit, semi-reclined with their feet forward under the nose, in a cab lengthened 0.42 m toward the middle. This is a **space check only**: no seats, controls, access, escape, heat protection or crash structure has been designed. The tightest gap is 22.5 mm (feet to roof), the feet fit only with the ankles pointed, and the forward view is about 6° down to 8° up.
- **Coil wall:** 2.6 mm on the 25.4 mm tube. The stress figures behind it are second-hand, so the design-code values for the chosen grade and tube-metal temperature must still be read.
- **Boiler mass:** a first-order sizing (`boiler_sizing.py`) puts the four boilers at about **1,450 kg**, not the spec's 1,160 kg. The budget now carries that, with the boilers 0.25 m further forward and the ballast down to 1,487 kg. The true figure could well be anywhere from 1.3 to 1.7 t, and the sizing leaves little room for the furnace (about 12 MW/m³), which is not designed.
- **Wheel flange relief:** the tank faces are 5 mm inside the flange tip. The CAD draws a 30 mm deep, 70 mm wide relief pocket in each tank's wheel-side face and the check confirms 20 mm to the flange. The OpenSCAD asserts still test the tread radius only.

---

## Licence notice

The code in this repository is released under the **MIT License**, Copyright (c) 2026 LewisWhittard (see `LICENSE`). Documents, renders and generated models are CC BY 4.0. The split by file and the disclaimer are in `LICENSING.md`.

The software and documents are provided "as is", without warranty of any kind. They are a concept study and must not be used as the basis for building, certifying, operating or insuring a steam, pressure or rail vehicle. The use of the Guinness World Records name refers only to the record category named in rev E; there is no relationship with that organisation.

## Generated files not in git

`Steam170_PWR_assembly.stl`, `Steam170_PWR_assembly.glb` and `Steam170_PWR_scene.blend` (about 33 MB together) are git-ignored. `python steam170_cad.py` regenerates the STL and GLB, and the Blender command above regenerates the scene. The STEP file and the renders are committed.
