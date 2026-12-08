# Steam 170-PWR (Power-to-Weight Ratio)

**A British concept study for a 170 mph flash-steam turbine rail vehicle, aiming to beat the 1938 steam locomotive speed record.**

![Steam 170-PWR flash-steam turbine rail vehicle concept, three-quarter view](renders/boiler_redraw/Steam170_PWR_hero.png)

> **A concept on paper, not a certified design.** Nothing has been built or tested, and every number is a model output for stated assumptions, not a measurement. Nothing here is an engineering approval, a safety case or regulatory advice. No affiliation with, or endorsement by, any railway operator, manufacturer or heritage body is claimed.

More detail: [record eligibility](DETAILS.md#gating-risk-record-eligibility) · [results](DETAILS.md#headline-results) · [what was run](DETAILS.md#status-what-was-and-was-not-executed) · [how to run](DETAILS.md#how-to-run) · [risks](engineering_challenges.md) · [licence](#licence-notice)

**This page shows the current layout:** a [roomier cockpit](CAB_VARIANT.md) with space set aside for safety systems, and [boilers redrawn](BOILER_REDRAW.md) to make room for burners and keep them apart. The first layout was smaller and, on paper, quicker. A [steam catapult](CATAPULT.md) was looked at and advised against.

## At a glance

| | |
|---|---|
| **Target** | 170+ mph. The 1938 record is 125 mph ratified, with a brief 126 mph reading |
| **Layout** | Bo-Bo, four driven axles, standard gauge, two crew |
| **Power** | Four flash boilers (68.9 bar, 450 °C) and a turbine, giving 788 kW at the rail |
| **Mass** | 20 t ready to run |
| **Fuel and water** | 130 kg of Bio-LPG and 1,200 kg of water: one run, then refill |
| **Size** | 10.70 m over buffers, 2.28 m wide, 2.10 m high at the cockpit |

## What the model says

Time and distance from a standing start, with a drag coefficient of 0.52 plus the drag of the air the burners take in. The 0.52 is a **target** for the shape, not a measurement.

| | Down the bank | Flat track |
|---|---|---|
| **126 mph** | 84.9 s, 2.69 km | 86.4 s, 2.77 km |
| **170 mph** | 188.7 s, 9.85 km | 250.6 s, 14.33 km |
| **Water used by 170 mph** | 321 kg | 426 kg |

"Down the bank" means 2 km of flat track and then a steady 1 in 200 descent. The two barely differ up to 126 mph, because most of that distance is on the flat part anyway. `python stoke_bank_sim.py` prints these figures.

- There is **little to spare**: at 170 mph on flat track the thrust is only 4 % more than what is holding it back.
- An emergency stop from 175 mph on dry rail takes about 3.0 km with the drag parachute, or 3.6 km if it fails.
- It **cannot haul a train** at record speed. With 240 t behind it the model peaks at 103 mph, so if the record rules require a train, this design is not a candidate.

## A closer look

![Side view with the body shell see-through, showing the equipment layout](renders/boiler_redraw/Steam170_PWR_xray_side.png)

*Side view with the shell see-through, cab end on the right: fuel (green) towards the back, a boiler casing cut open in the middle (blue burners, red to yellow coils, a dark red wall splitting it in two, and the yellow gas pipe running past), then the turbine (yellow) and the crew under the cockpit. The water tanks and ballast sit between the bogies, behind the grey skirt.*

![Plan view with the body shell removed](renders/boiler_redraw/Steam170_PWR_plan.png)

*From above with the shell removed: two boiler casings side by side, each holding two boilers kept apart by a wall (dark red), with air ducts (pale blue) down both sides and fans (teal) beside the turbine. The blow-out panels are left off so the burners show. The two crew sit side by side at the front, on the right.*

![Close-up of the nose, cockpit, buffers and leading bogie](renders/boiler_redraw/Steam170_PWR_cab.png)

*The nose and cockpit, with the escape hatch (red) on top, an air intake on the side and the orange blow-out hatches on the roof behind.*

The equipment is drawn as plain blocks. These renders show how the space and weight are laid out, not a detailed design.

## A different approach to the record

This idea is inspired by the steam car record. In 2009 a British team broke that record, which had stood since 1906, averaging 139.8 mph with twelve boilers and a steam turbine ([National Motor Museum](https://nationalmotormuseum.org.uk/vehicle-collection/british-steam-car-inspiration/)). This project has no connection with that team.

The aim here is to carry that approach over to rails: rather than a big conventional locomotive, a small, light vehicle with flash boilers and a turbine. If it gets someone looking at the 1938 steam record differently, it has done its job. You are free to use any of it under the [licence](#licence-notice).

The author is not a rail engineer. The study was worked up with AI help, and **none of it has been independently checked**.

The big questions still open:

1. **Eligibility:** would the record body accept a 20 t flash-steam turbine vehicle with no train?
2. **Boilers:** the sizing is first-order and unvalidated, and no burner is designed. The [layout](BOILER_REDRAW.md) leaves room for one, but nothing shows it will burn cleanly. The two burners in each casing are now walled apart, each with its own flue and blow-out panel, but the panels are not sized and the gas controls are not designed.
3. **Coil wall:** the stress figures behind it are second-hand and need checking against the design code.
4. **Behaviour at speed:** stability, aerodynamic lift and crosswind are not simulated.
5. **Safety:** space and weight are set aside for crash absorbers, a fire wall, fire suppression and a drag parachute, but none of it is designed, and there is no heat protection or tested way out. No structure this small would protect the crew in a crash at 170 mph, so safety depends on not having one.

## About the name

170 is the design speed in mph. PWR is power-to-weight ratio: keeping the vehicle light gets it up to speed within the track and water available.

## Licence notice

The code in this repository is released under the **MIT License**, Copyright (c) 2026 LewisWhittard (see `LICENSE`). Documents, renders and generated models are CC BY 4.0. The split by file and the disclaimer are in `LICENSING.md`.

The software and documents are provided "as is", without warranty of any kind. They are a concept study and must not be used as the basis for building, certifying, operating or insuring a steam, pressure or rail vehicle. The use of the Guinness World Records name refers only to the record category named in rev E; there is no relationship with that organisation.
