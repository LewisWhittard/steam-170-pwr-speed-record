# Steam 170-PWR (Power-to-Weight Ratio)

**A British concept study for a 170 mph flash-steam turbine rail vehicle, aiming to beat the 1938 steam locomotive speed record.**

![Steam 170-PWR flash-steam turbine rail vehicle concept, three-quarter view](renders/streamlined_casing/Steam170_PWR_hero.png)

> **A concept on paper, not a certified design.** Nothing has been built or tested, and every number is a model output for stated assumptions, not a measurement. Nothing here is an engineering approval, a safety case or regulatory advice. No affiliation with, or endorsement by, any railway operator, manufacturer or heritage body is claimed.

More detail: [record eligibility](DETAILS.md#gating-risk-record-eligibility) · [results](DETAILS.md#headline-results) · [what was run](DETAILS.md#status-what-was-and-was-not-executed) · [how to run](DETAILS.md#how-to-run) · [risks](engineering_challenges.md) · [aerodynamics](#aerodynamics) · [the casing](CASING.md) · [mass budget](mass_budget.md) · [plan](PHASED_PLAN.md) · [short brief for AI tools](AI_BRIEF.md) · [licence](#licence-notice)

**This page shows the current layout:** a [roomier cockpit](CAB_VARIANT.md) with space set aside for safety systems, [boilers redrawn](BOILER_REDRAW.md) to make room for burners and keep them apart, and a [streamlined casing](CASING.md) that closes in the bogies and underframe, with removable end caps over the buffers and draw hooks. The first layout was smaller and, on paper, quicker. The casing is what the drag target is aimed at: the speeds below use the 0.52 target and take no credit for the casing doing better. A [steam catapult](CATAPULT.md) was looked at and advised against.

## At a glance

| | |
|---|---|
| **Target** | 170+ mph. The 1938 record is 125 mph ratified, with a brief 126 mph reading |
| **Layout** | Bo-Bo, four driven axles, standard gauge, two crew |
| **Power** | Four flash boilers (68.9 bar, 450 °C) and a turbine, giving 788 kW at the rail |
| **Mass** | 20.5 t ready to run |
| **Body** | Smooth carbon casing closing in the bogies, with removable end caps over the buffers and draw hooks |
| **Fuel and water** | 130 kg of Bio-LPG and 1,200 kg of water: one run, then refill |
| **Size** | 10.70 m over buffers (12.90 m long with the end caps on), 2.28 m wide, 2.10 m high at the cockpit |

## What the model says

Time and distance from a standing start, with a drag coefficient of 0.52 plus the drag of the air the burners take in. The 0.52 is a **target** for the shape, not a measurement. The casing is drawn to meet it. An airflow model puts the casing nearer 0.28, but that is a coarse estimate and this shape has never been measured, so none of it is counted here ([how wrong could it be?](CASING.md#how-wrong-could-the-drag-be)).

| | Down the bank | Flat track |
|---|---|---|
| **126 mph** | 86.9 s, 2.75 km | 88.5 s, 2.84 km |
| **170 mph** | 193.1 s, 10.09 km | 259.7 s, 14.90 km |
| **Water used by 170 mph** | 328 kg | 441 kg |

"Down the bank" means 2 km of flat track and then a steady 1 in 200 descent. The two barely differ up to 126 mph, because most of that distance is on the flat part anyway. `python stoke_bank_sim.py` prints these figures (it needs Python 3.10+ with numpy and scipy, nothing else).

- At the 0.52 target there is **little to spare**: at 170 mph on flat track the thrust is only 4 % more than what is holding it back. At the airflow model's 0.28 it would be about 70 %, and the 170 mph claim fails if the real drag is about twice that figure (Cd 0.54 to 0.61).
- The **1,200 kg of water** is sized for the 0.52 target: it is 2.7 times what the flat 170 mph run and the 402 m timed section use (451 kg). The casing's skin adds about 500 kg. That is paid for by raising the weight ceiling from 20 t to 20.5 t, which keeps the room left for growth at about 10 %, not by carrying less water.
- An emergency stop from 175 mph on dry rail takes about 3.0 km with the drag parachute, or 3.6 km if it fails.
- It **cannot haul a train** at record speed. With 240 t behind it the model peaks at 103 mph, so if the record rules require a train, this design is not a candidate.

## Aerodynamics

At speed, air drag is most of what the vehicle is fighting, so the body is a casing drawn to cut it. It runs the full width, hides the bogies and underframe behind side skirts and a belly pan, blends the cockpit into the roof, and covers the buffers with removable rounded caps that reach 1.0 m past them at the front and 1.2 m at the back.

![Airflow simulation: a slice through the wheels of the earlier body and two casing shapes, with the side covers outlined](renders/casing/Steam170_PWR_casing_flow_wheels.png)

*The airflow simulation, sliced lengthways through the wheels, with the vehicle travelling to the right. The side covers were part of the test: the dashed line shows where they sit, just in front of the slice, hiding each wheel except the bottom 20 cm. Blue is air being dragged along with the vehicle, red is air squeezed faster. The earlier body's short covers (top) reached none of the wheels. The design, with its caps on (bottom), shelters all of them and leaves a much smaller wake. Cd is the drag coefficient: lower is better.*

![Graph of the drag of each of the three shapes, split by the parts it comes from, with the two targets marked](renders/casing/Steam170_PWR_casing_drag.png)

*The same three shapes as a graph: how much drag each has and which parts it comes from, in the simulation. Closing in the underframe and wheels is most of the saving. The two upright lines are the targets: "minimum" is the Cd 0.52 that the speeds are worked out with, and "ideal" is 0.30.*

| Aerodynamic spec | |
|---|---|
| **Drag coefficient (Cd) behind the speeds** | 0.52, a target: a drag area of 2.31 m² on the simulator's 4.45 m² |
| **Cd from the airflow simulation** | 0.28 (drag area 1.24 m²), against 0.64 and 0.56 for the earlier body on two meshes. Not counted in the speeds |
| **Frontal area of the casing** | 4.27 m² |
| **Drag at 170 mph, at Cd 0.52** | 8.2 kN, 85 % of the road resistance, plus 0.19 kN from taking in the burners' air |
| **What drag costs** | each extra 0.01 of Cd needs another 12 kW at 170 mph |
| **Most drag that still reaches 170 mph** | Cd 0.54 on flat track, 0.61 down the bank |
| **Lift at 170 mph** | about 200 kg upward in the simulation, 1 % of the weight. The [risk register](engineering_challenges.md#2-aerodynamic-ground-effect-lift-on-a-light-low-vehicle) allows for 340 to 1,560 kg until it is tested |
| **Braking** | a drag parachute with a drag area of 2.5 m² (assumed). Stopping distances count no more than Cd 0.30 from the body |
| **Not studied** | crosswind, panel gaps and cap joints, cooling openings, the exhaust |

The simulation is OpenFOAM: half the vehicle at 76 m/s (170 mph), moving ground, turning wheels, about half a million cells. That is good enough to compare very different shapes and rough for exact figures. [The full airflow study](CASING.md#what-the-airflow-model-says).

### How good is the simulation?

It was tried on the Ahmed body, a standard test shape (a car-like block with a sloping tail) whose drag has been measured in a wind tunnel. The shape was scaled to the casing's frontal area and run with the casing's settings.

| Test shape | Wind tunnel Cd | This simulation | Difference |
|---|---:|---:|---:|
| Tail sloped 25° | 0.285 | 0.35 | 22 % high |
| Tail sloped 35° | 0.260 | 0.33 | 28 % high |

![Airflow simulation of the standard test shape with its tail sloped at 25 and 35 degrees, giving the wind-tunnel and simulated drag of each](renders/casing/Steam170_PWR_test_shape_flow.png)

*The same simulation run on the test shape, sliced down the middle and travelling to the right. The dark blue behind each tail is the wake. The four short legs the shape stands on are to the sides of this slice.*

So it read high, not low. That does **not** prove the casing is really below 0.28: it is a different sort of shape, and a real vehicle adds gaps, openings and crosswind. What matters is the room for error. No test run was out by more than about 1.5 times (the worst did not settle), while the 0.52 behind the speeds allows nearly 1.9 times the simulated figure. This casing has never been in a wind tunnel. [How the test was done, and its limits](CASING.md#checked-against-a-standard-test-shape).

## A closer look

![Side view with the body see-through, showing the equipment layout](renders/streamlined_casing/Steam170_PWR_xray_side.png)

*Side view with the body see-through, cab end on the right: the drag parachute canister (orange square) in the rear end cap, fuel (green) towards the back, a boiler casing cut open in the middle (blue burners, red to yellow coils, a dark red wall splitting it in two, and the yellow gas pipe running past), then the turbine (yellow) and the crew under the cockpit. The water tanks and ballast sit between the bogies, hidden behind the dark side girder. The body's skirts, faint in this view, hide the bogies and most of each wheel.*

![Plan view with the body removed](renders/streamlined_casing/Steam170_PWR_plan.png)

*From above with the body removed: two boiler casings side by side, each holding two boilers kept apart by a wall (dark red), with air ducts (pale blue) down both sides and fans (teal) beside the turbine. The blow-out panels are left off so the burners show. The two crew sit side by side at the front, on the right. The small orange block at the far left is the parachute canister, which sits in the rear end cap.*

![Close-up of the nose and cockpit](renders/streamlined_casing/Steam170_PWR_cab.png)

*The nose and cockpit, with the escape hatch (red) on top, an air intake on the side and the orange blow-out hatches on the roof behind. The rounded nose is the removable end cap over the buffers and draw hook; the long panel low on the side is the skirt that hides the bogie.*

The equipment is drawn as plain blocks and the casing as a bare skin, with no panels, fixings or doors. These renders show how the space and weight are laid out, not a detailed design.

## A different approach to the record

This idea is inspired by the steam car record. In 2009 a British team broke that record, which had stood since 1906, averaging 139.8 mph with twelve boilers and a steam turbine ([National Motor Museum](https://nationalmotormuseum.org.uk/vehicle-collection/british-steam-car-inspiration/)). This project has no connection with that team.

The aim here is to carry that approach over to rails: rather than a big conventional locomotive, a small, light vehicle with flash boilers and a turbine. If it gets someone looking at the 1938 steam record differently, it has done its job. You are free to use any of it under the [licence](#licence-notice).

The author is not a rail engineer. The study was worked up with AI help, and **none of it has been independently checked**.

The big questions still open:

1. **Eligibility:** would the record body accept a 20.5 t flash-steam turbine vehicle with no train?
2. **Boilers:** the sizing is first-order and unvalidated, and no burner is designed. The [layout](BOILER_REDRAW.md) leaves room for one, but nothing shows it will burn cleanly. The two burners in each casing are now walled apart, each with its own flue and blow-out panel, but the panels are not sized and the gas controls are not designed.
3. **Coil wall:** the stress figures behind it are second-hand and need checking against the design code.
4. **Behaviour at speed:** the casing's drag comes from a coarse airflow model, with no measurement of this shape behind it, and the 170 mph claim fails if the real drag is about twice its figure. Stability, crosswind and the fixings that hold the end caps on at 170 mph are not studied.
5. **Safety:** space and weight are set aside for crash absorbers, a fire wall, fire suppression and a drag parachute, but none of it is designed, and there is no heat protection or tested way out. No structure this small would protect the crew in a crash at 170 mph, so safety depends on not having one.
6. **The casing itself:** its weight is a judgement (about 500 kg of skin), paid for by raising the weight ceiling from 20 t to 20.5 t. If the skin proves heavier, the room left for growth shrinks from about 10 % to 8.7 % at the heavy end of the estimate. No panel, hinge, access door or cooling duct is designed, and the bogies and brake discs sit boxed in with no heat check.

## About the name

170 is the design speed in mph. PWR is power-to-weight ratio: keeping the vehicle light gets it up to speed within the track and water available.

## Licence notice

The code in this repository is released under the **MIT License**, Copyright (c) 2026 LewisWhittard (see `LICENSE`). Documents, renders and generated models are CC BY 4.0. The split by file and the disclaimer are in `LICENSING.md`.

The software and documents are provided "as is", without warranty of any kind. They are a concept study and must not be used as the basis for building, certifying, operating or insuring a steam, pressure or rail vehicle. The use of the Guinness World Records name refers only to the record category this study is aimed at; there is no relationship with that organisation.
