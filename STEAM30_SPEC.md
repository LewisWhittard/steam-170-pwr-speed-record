# Steam 30-PWR: specification for a second AI

As of 24 December 2026. Self-contained. If you also have the repository and it differs from this page, the scripts win.

## Your task

Review this design independently. Check the arithmetic and the assumptions, find unsafe or over-confident wording, and
find anything that would not fit or would not work. List what you find, most serious first. Say what you checked and
what you could not. Propose changes rather than making them.

## Rules

- This is a paper study. Nothing is built, tested or certified. Call nothing proven, and give no firing or running
  procedure.
- Safety comes first. It has a flash boiler. A test pressure is not a working pressure.
- Do not invent figures. Mark guesses as guesses and give sources for outside facts.
- Ask before changing the goal, the speeds, the gauge, the layout or the kind of boiler and engine.
- Write in plain English. The owner is British and not an engineer.
- Leave costs out unless asked. Use no real locomotive, class or operator names.
- In the repository, do not commit or push. Leave changes for the owner to check.

## Goal

- A radio-controlled car for 7¼ in gauge (184.15 mm) miniature railway track, with nobody on board.
- To try for the Guinness
  [fastest railway model](https://www.guinnessworldrecords.com/world-records/470009-fastest-railway-model):
  44.82 km/h (27.84 mph), Japan, 2018. The record's rules have not been obtained, so eligibility is unknown.
- Named for 30 mph, the modest claim. Sized for a top speed of 35 mph.
- Cheap to make. The flash boiler, engine and feed pump are of the kind used in radio-control model boats. None is
  chosen: do not assume they are second-hand.
- The windscreen and cab windows are painted on, as a joke and so that it looks like a model engine.

## Design

Distances along the car are from the tail; heights are above the rail head; all in mm unless shown.

| Item | Specification |
|---|---|
| Size | 760 long, 240 wide, 255 high; wheelbase 420 (axles at 150 and 570 from the tail) |
| Mass (estimate) | 18.5 kg; centre of gravity 98 up; 48% on the front axle |
| Body | 1 mm aluminium, open underneath, lifts off. Two sides with outline (0, 48), (0, 255), (570, 175), (760, 70), (760, 48). Panels between them 238 wide: nose face 22, front slope 217, top 576, tail 207 |
| Body holes | 55 flue hole in the tail, centre 122 above its bottom edge; 8 aerial hole in the top, 20 back from its front edge, 84 right of centre; vents are only painted |
| Wheels | four 117.5 (4 5/8 in) plain disc wheels, 20.6 wide with flange, flange 4.8 deep, back-to-back 173; 1.4 kg each, unverified |
| Axles | two of 15.9 (5/8 in), 236 long |
| Chassis | 4 aluminium plate, 640 by 156, top 90 above the rail |
| Ride | front axle in a cradle that rocks on a 6 pin lying along the car, against two rubber blocks; no other springing |
| Drive | all four wheels; engine to countershaft 24:60 teeth (2.5 to 1), then 36:36 to each axle; 3 mm pitch belts 15 wide, lengths 300, 408, 648; centrifugal clutch; no reverse |
| Brakes | one 44 by 3 disc on each axle under the deck; cable calipers, not chosen; spring on, servo off, one servo for both; 52 N clamp each at friction 0.35; about 78 C rise in one stop |
| Guards | rail guards at all four corners |

Mass in kg: wheels 5.6, boiler and case 2.5, engine and clutch 1.8, body 1.3, chassis plate 1.1, filled water tank
0.95, axles 0.73, countershaft and belts 0.7, radio, controller, battery and servo 0.7, pump, pipes and relief valve
0.6, bearings 0.6, guards and fixings 0.5, filled gas tank 0.47, burner and gas valve 0.35, brakes 0.35, cradle 0.25.

## Steam plant: what is needed (nothing chosen)

| Item | Requirement |
|---|---|
| Power | 200 W at the wheels, 235 W at the engine shaft, from an engine that pulls well when slow |
| Boiler | flash coil, about 5.5 m of 8 by 1 mm 316 stainless in one length, joined only at its ends (metal seal at the hot end); case within 240 long by 112 across, lagging included. The length is a hand figure from an assumed 40 kW/m² into the tube, and is not in the Steam 30 scripts |
| Steam | about 20 bar and 300 C, proposed |
| Heat and fuel | 5.3 kW into the water; 9 kW butane or propane burner; 35 g of gas for 180 s of fire |
| Water | 1.8 g/s; 325 g for 180 s; open tank about 130 by 140 by 70, with the gas tank lying in it |
| Engine | within 110 by 100 by 86 with flywheel and clutch (a target), driving the feed pump; 3,000 to 12,000 rpm at full power |
| Gearing | overall ratio = engine rpm / 2,543 (wheel rpm at 35 mph); drawn at 2.5, for 6,358 rpm |

## Protection (proposed, none tried)

- Gas shuts if the coil outlet gets too hot (350 C is drawn, not proven), if the engine stops, or if the radio signal
  is lost. The gas valve closes when it loses power.
- Lost radio signal also bypasses the water and puts the brakes on.
- Relief valve on the water feed, set no higher than the working pressure given by whoever tests the boiler.
- Arrester at the end of the track.
- **Not designed:** sensing that water is actually flowing (a turning engine does not prove it), and how to start the
  plant with these cuts in place.

## Assumptions

| Quantity | Value |
|---|---|
| Air density | 1.225 kg/m³ |
| Drag coefficient | 0.57 on a face of 240 by 207 (from the airflow run) |
| Rolling and curve resistance | 0.012 of weight |
| Adhesion | 0.15 |
| Braking | 1.0 s at full speed, then 0.10 g |
| Spinning parts | 3.1 kg extra to accelerate |
| Efficiency: drive, engine, boiler | 0.85, 0.044 (shaft over heat into water), 0.60 |
| Enthalpy: steam, feed | 3,024.2 and 63 kJ/kg |
| Gas heating value | 46 MJ/kg |

## Calculated results

At 35 mph the resistance is 6.4 N and takes 100 W to hold (60 W at 27.84 mph). Adhesion allows 27 N of pull.

Run-up from rest, level track, still air. "Best" is full power at every speed, limited by adhesion. "Even" is a pull
never more than the power divided by 35 mph.

| Power at wheels | To 30, best | To 30, even | To 35, best | To 35, even |
|---|---|---|---|---|
| 100 W | 337 m, 35 s | 836 m, 103 s | never | never |
| 200 W | 120 m, 15 s | 216 m, 31 s | 210 m, 21 s | 318 m, 37 s |
| 400 W | 83 m, 12 s | 89 m, 13 s | 116 m, 14 s | 124 m, 15 s |

- Stopping: 140 m from 35 mph, 105 m from 30 mph.
- Energy at 35 mph: 2.3 kJ (2.6 kJ with spinning parts), like dropping the car 12 m.
- Tipping, as a standing-still sum only: inner wheels lift on bends under 27 m radius at 35 mph, 20 m at 30.
- Aluminium wheels (3.4 kg lighter): 35 mph in 160 m at 200 W, best case.
- Drag coefficient 0.8 instead of 0.57: 240 m instead of 210 m at 200 W.

## Airflow: one run only

OpenFOAM v2606, steady RANS, k-omega SST with wall functions, half the car against a symmetry plane, 35 mph, ground
and rails moving, wheels turning, 536,436 cells, 800 iterations with the last 300 averaged.

- Drag area 0.0283 m² (coefficient 0.569), drag 4.24 N, downforce 1.44 N.
- Share of drag: body 88%, wheels and axles 8%, frame 4%.
- Force spread 1.15%, drift 0.4%. One mesh check failed: four faces over the skew limit, worst 4.66.
- Left out: belts, brake discs, aerial, flue stub, paint, sleepers, exhaust and burner air. No finer mesh, no side wind.

## Checked so far

- The sizing script's own checks, and a separate arithmetic script that agrees with its run-up figures.
- A 3D fit check: brakes, cables, drive, the front axle rocked 2° each way and the body lifting off. It does not cover
  the plant's pipework.
- One written review, whose points were acted on. It was on paper only.

## Open, or not checked

1. The record's rules, and whether this car is eligible.
2. The plant: its power, pull when slow, speed, size, pressure and fuel.
3. Boiler approval. The club
   [Boiler Test Code, Volume 1](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-1.pdf)
   (clause 4.4) excludes flash boilers and sends their owners to professional or commercial testers;
   [Volume 2](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-2.pdf) (clause 2.5) excludes
   them too. It also needs an insurer and a host track.
4. Water-flow sensing, and the start-up with the cuts in place.
5. Where to run it: 210 to 320 m to reach 35 mph, then 140 m to stop, plus the timed stretch and arrester.
6. Brakes: calipers, springs, balance between axles, wheel lock and real delay.
7. How a short four-wheeler rides at 35 mph.
8. The strength of any part, and the true weight of the wheels.

## In the repository

| File | What it is |
|---|---|
| `STEAM30.md` | the design page |
| `STEAM30_REVIEW.md` | the review, and what was changed after it |
| `steam30_sizing.py` | the sizes, weights and results above, apart from the coil length and the airflow (`python steam30_sizing.py`) |
| `steam30_blender.py` | the 3D model and pictures; `blender --background --factory-startup --python steam30_blender.py -- --check` runs the fit check |
| `steam30_cross_check.py` | the separate arithmetic check (`python steam30_cross_check.py`) |
| `steam30_cfd.py` | the airflow run (needs OpenFOAM, about 35 minutes) |
| `renders/steam30/`, `results/airflow/steam30/` | pictures, and the kept airflow results |
