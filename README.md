# Steam 170-PWR (Power-to-Weight Ratio)

**A British concept study for a 170 mph flash-steam turbine rail vehicle, aiming to beat the 1938 steam locomotive speed record.**

![Steam 170-PWR flash-steam turbine rail vehicle concept, three-quarter view](renders/streamlined_casing/Steam170_PWR_hero.png)

> **A concept on paper, not a certified design.** Nothing has been built or tested, and every number is a model output for stated assumptions, not a measurement. Nothing here is an engineering approval, a safety case or regulatory advice. No affiliation with, or endorsement by, any railway operator, manufacturer or heritage body is claimed.

More detail: [record eligibility](DETAILS.md#gating-risk-record-eligibility) · [results](DETAILS.md#headline-results) · [what was run](DETAILS.md#status-what-was-and-was-not-executed) · [how to run](DETAILS.md#how-to-run) · [risks](engineering_challenges.md) · [safety](#safety) · [aerodynamics](#aerodynamics) · [the casing](CASING.md) · [mass budget](mass_budget.md) · [plan](PHASED_PLAN.md) · [short brief for AI tools](AI_BRIEF.md) · [licence](#licence-notice)

**This page shows the current layout:** a [roomier cockpit](CAB_VARIANT.md), a [safety kit](#safety) in and around it, [boilers redrawn](BOILER_REDRAW.md) to make room for burners and keep them apart, and a [streamlined casing](CASING.md) that closes in the bogies and underframe, with removable end caps over the buffers and draw hooks. The first layout was smaller and, on paper, quicker. The casing is what the drag target is aimed at: the speeds below use the 0.52 target and take no credit for the casing doing better. A [steam catapult](CATAPULT.md) was looked at and advised against.

## At a glance

| | |
|---|---|
| **Target** | 170+ mph. The 1938 record is 125 mph ratified, with a brief 126 mph reading |
| **Layout** | Bo-Bo, four driven axles, standard gauge, two crew |
| **Power** | Four flash boilers (68.9 bar, 450 °C) and a turbine, giving 788 kW at the rail |
| **Mass** | 21.4 t ready to run |
| **Body** | Smooth carbon casing closing in the bogies, with removable end caps over the buffers and draw hooks |
| **Fuel and water** | 130 kg of Bio-LPG and 1,200 kg of water: one run, then refill |
| **Size** | 10.70 m over buffers (12.90 m long with the end caps on), 2.28 m wide, 2.10 m high at the cockpit |

## What the model says

Time and distance from a standing start, with a drag coefficient of 0.52 plus the drag of the air the burners take in. The 0.52 is a **target** for the shape, not a measurement. The casing is drawn to meet it. An airflow model puts the casing nearer 0.28, but that is a coarse estimate and this shape has never been measured, so none of it is counted here ([how wrong could it be?](CASING.md#how-wrong-could-the-drag-be)).

| | Down the bank | Flat track |
|---|---|---|
| **126 mph** | 90.8 s, 2.87 km | 92.7 s, 2.98 km |
| **170 mph** | 203.3 s, 10.64 km | 286.1 s, 16.66 km |
| **Water used by 170 mph** | 346 kg | 486 kg |

"Down the bank" means 2 km of flat track and then a steady 1 in 200 descent. The two barely differ up to 126 mph, because most of that distance is on the flat part anyway. `python stoke_bank_sim.py` prints these figures (it needs Python 3.10+ with numpy and scipy, nothing else).

- At the 0.52 target there is **little to spare**: at 170 mph on flat track the thrust is only 3 % more than what is holding it back, so a headwind of just 3 mph would stop it getting there (13 mph down the bank). At the airflow model's 0.28 it would be about two thirds more, and the 170 mph claim fails if the real drag is about twice that figure (Cd 0.53 to 0.60). A [side wind](WIND_AND_OPENINGS.md#crosswind) adds drag too.
- If the casing really is as slippery as the airflow model says (0.28), the level run-up that reaches 170 mph would reach about 193 mph (184 if that figure is 30 % too kind). That is upside, not a claim: the design is governed at 175 mph, and the turbine, brakes and bogies would all need looking at again to go faster.
- The **1,200 kg of water** is sized for the 0.52 target: it is 2.4 times what the flat 170 mph run and the 402 m timed section use (496 kg). The casing's skin (about 500 kg) and the safety kit (760 kg) were paid for by raising the weight ceiling, from 20 t to 21.4 t, rather than by carrying less water. About 9 % of the calculated weight is left as room for growth.
- An emergency stop from 175 mph on dry rail takes about 3.0 km with the drag parachute, or 3.6 km if it fails.
- It **cannot haul a train** at record speed. With 240 t behind it the model peaks at 103 mph, so if the record rules require a train, this design is not a candidate.

### The plan: three steps

The record would be taken in steps, each run empty before anyone rides. The vehicle stays built for 170 mph.

| Step | Speed | Why this speed | Level run-up |
|---|---|---|---|
| 1 | 127 mph | passes the 1938 steam record | 3.1 km |
| 2 | 141 mph | passes an unofficial 140 mph steam claim, and the 139.8 mph of the steam car that inspired this | 4.4 km |
| 3 | 170 mph | the design speed, tried only if decided after step 2 | 16.7 km |

![Speed against distance from a standing start on level track, with the three steps marked: 127 mph after 3.1 km, 141 mph after 4.4 km and 170 mph after 16.7 km. A dashed line shows what the airflow model's drag figure, 0.28, would give: about 193 mph over the same 16.7 km, which is not counted](renders/plan/Steam170_PWR_steps.png)

The last step is much the hardest: it has about 3 % thrust to spare where step 2 has 74 %, and neither test track checked is rated for it. The 140 mph claim was never officially timed, and was for a locomotive hauling a train, which this vehicle cannot do. [More in the plan](PHASED_PLAN.md#stage-4-high-speed-campaign-and-record-attempt).

## Safety

No structure this small would protect the crew in a head-on hit at 170 mph. So the first aim is not to crash, and the second is to live through leaving the rails. The ideas are borrowed from Formula 1 cockpits and from aircraft.

- **Empty first:** each speed is run with nobody aboard, driven from the ground, before anyone rides at it.
- **Stopping by itself:** sensors on the bogies are to shut off the steam and brake if the wheels start to shake from side to side.
- **Staying with the track:** guides under the axleboxes, meant to hold a derailed vehicle to the rail.
- **Round the crew:** a stiff cell with roll hoops, a halo and head restraints, their own air, a second way out in each side, and a fire wall to the aircraft standard.
- **In front of them:** a crush nose inside the front end cap.

![Side view of the vehicle with thirteen safety measures numbered: five from Formula 1, seven from aircraft and guides on the bogies, and a drawing of why there is no ejection seat under the overhead wire](renders/cockpit/Steam170_PWR_safety.png)

*The measures and where they sit, drawn to the 3D model's sizes. There is no ejection seat: the overhead wire is too close.*

The 3D model and the weights carry all of this as 760 kg of allowances. With some extra room for growth, that is why the vehicle grew from 20.5 t to 21.4 t, which makes the flat run to 170 mph about 19 s and 1.2 km longer. **None of it is sized, designed or tested, and nobody qualified has looked at it.**

More: [the whole list](SAFETY.md), [the Formula 1 cockpit](F1_COCKPIT.md) and [why the crew stayed at the front](REAR_CAB.md).

### Will the wheels weave?

Past a certain speed a bogie can start weaving from side to side until it leaves the rails. A first model says that speed turns on the springs. With stiff axle springs and no yaw dampers it is 135 to 150 mph, inside the speed range; with soft axle springs and yaw dampers there is none below 215 mph on dry rail. The dampers are now in the 3D model, one under each side frame, and fit on paper. The springs and dampers are assumed, nothing is tested, and a model this simple tends to be hopeful. [The estimate](BOGIE_HUNTING.md).

![Speed at which weaving starts against wheel wear: soft axle springs with yaw dampers stay above the 175 mph top speed, stiff springs without dampers weave below it](renders/bogie/Steam170_PWR_hunting.png)

![One bogie from the side, without the body or skirts: the yaw damper, in purple, lies under the side frame between the wheels](renders/bogie/Steam170_PWR_bogie.png)

*One bogie with the body and skirts taken away. The yaw damper is the purple rod under the frame.*

### Will a wheel lift?

Air flowing over the body pulls it upwards. With other things on top, that could take enough weight off a wheel for it to leave the rail. In the model the air lift on its own is small: about 200 kg at 170 mph in still air, 1 % of the weight. On good, straight track the lightest wheel keeps 42 % of its weight even in a 46 mph side wind. With everything against it at once (more lift than modelled, a bend and rough track) it keeps 24 % in a 10 mph gust, and one would leave the rail in a side wind of about 40 mph. Bends are the thing to watch. The suggestion is gusts of no more than 10 mph, only gentle bends on the fast stretch and track in good order, with no spoilers or changes of shape. [The estimate](LIFT.md).

![Weight left on the most lightly loaded wheel at 170 mph against side wind: on good straight track it stays well above the approval limit; with everything against it at once it reaches nothing at about 40 mph](renders/lift/Steam170_PWR_wheel_load.png)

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
| **Drag at 170 mph, at Cd 0.52** | 8.2 kN, 85 % of the road resistance, plus 0.24 kN from the air taken aboard (burners, plant space and cab) |
| **What drag costs** | each extra 0.01 of Cd needs another 12 kW at 170 mph |
| **Most drag that still reaches 170 mph** | Cd 0.53 on flat track, 0.60 down the bank |
| **Lift at 170 mph** | about 200 kg upward in the simulation in still air, 1 % of the weight; about 2,200 kg with a 46 mph side wind. The [risk register](engineering_challenges.md#2-aerodynamic-ground-effect-lift-on-a-light-low-vehicle) allows for 340 to 1,560 kg in still air until it is tested. [What lift does to the wheels](LIFT.md) |
| **Braking** | a drag parachute with a drag area of 2.5 m² (assumed). Stopping distances count no more than Cd 0.30 from the body |
| **Side wind of 46 mph** | the front bogie's upwind wheels lose 34 % of their load (usual approval limit 90 %), and drag along the track rises by 1.6 kN |
| **Joints, end caps, roof outlets** | [first estimates](WIND_AND_OPENINGS.md) only |

The simulation is OpenFOAM: half the vehicle at 76 m/s (170 mph), moving ground, turning wheels, about half a million cells. That is good enough to compare very different shapes and rough for exact figures. [The full airflow study](CASING.md#what-the-airflow-model-says).

### Side wind and the roof outlets

Two more airflow runs had the roof outlets working, one of them in a side wind.

- **Side wind:** it does not look like tipping the vehicle over, but it adds drag that the design has no thrust to spare for. So a record run needs a calm day.
- **Roof outlets:** no extra drag showed, and at speed the burners' air intakes took in no exhaust. The roof behind the outlets does get too hot for ordinary carbon fibre, so it needs [heat protection](COOLING.md#the-roof-behind-the-flues).

![Where the hot gas goes: close over the roof in still air, and off to one side in a side wind](renders/wind/Steam170_PWR_hot_air.png)

*The hot gas at 170 mph. Top: from the side in still air. Bottom: a slice across the vehicle in a 46 mph side wind blowing from left to right. The temperatures are upper estimates.*

![Chart of the load lost from the upwind wheels against side wind speed, well under the 90 % limit at the speed that was run](renders/wind/Steam170_PWR_crosswind.png)

*How much load the upwind wheels of the front bogie lose in a side wind at 170 mph. The marked point is from a run; the dashed part carries the line further than anything run. [Wind, joints, end caps and outlets](WIND_AND_OPENINGS.md).*

### How good is the simulation?

It was tried on the Ahmed body, a standard test shape (a car-like block with a sloping tail) whose drag has been measured in a wind tunnel. The shape was scaled to the casing's frontal area and run with the casing's settings.

| Test shape | Wind tunnel Cd | This simulation | Difference |
|---|---:|---:|---:|
| Tail sloped 25° | 0.285 | 0.35 | 22 % high |
| Tail sloped 35° | 0.260 | 0.33 | 28 % high |

![Airflow simulation of the standard test shape with its tail sloped at 25 and 35 degrees, giving the wind-tunnel and simulated drag of each](renders/casing/Steam170_PWR_test_shape_flow.png)

*The same simulation run on the test shape, sliced down the middle and travelling to the right. The dark blue behind each tail is the wake. The four short legs the shape stands on are to the sides of this slice.*

So it read high, not low. That does **not** prove the casing is really below 0.28: it is a different sort of shape, and a real vehicle adds gaps and gets side winds. What matters is the room for error. No test run was out by more than about 1.5 times (the worst did not settle), while the 0.52 behind the speeds allows nearly 1.9 times the simulated figure. This casing has never been in a wind tunnel. [How the test was done, and its limits](CASING.md#checked-against-a-standard-test-shape).

The outputs of the airflow runs, and of the boiler runs below, are kept in [results](results/README.md), so these figures can be checked without the simulation software.

## Cooling

The burners are lit for only about five minutes, so there are no radiators. The heat goes into the water on its way to the boilers, is blown out with a little air, or waits in the metal until the vehicle has stopped.

![Heat on one run by source: brake discs 48 MJ, drive-train losses 28 MJ, starting clutch 9.9 MJ, hot surfaces 9.0 MJ](renders/cooling/Steam170_PWR_heat.png)

*The heat that has to be dealt with on one run. The turbine exhaust and flue gas carry far more away by themselves and are not shown.*

- **Starting clutch:** an oil cooler, cooled by the boilers' water, which also heats the fuel vaporiser. If the cooler failed, the oil would pass 200 °C, a fire risk.
- **Brakes:** on paper the discs soak up one stop, reaching about 290 °C, then need about half an hour to cool.
- **Plant space and cab:** fresh air through small vents on the sides, all the time, against heat and leaked gas.
- **Exhaust:** the turbine's steam leaves through the canopy just behind the cab, and the flue gas through slots in the roof. The roof behind them needs [heat protection](COOLING.md#the-roof-behind-the-flues), covered below.
- **What it costs:** 253 kg for this equipment, heat protection and the end cap fixings, from the room left for growth, and about 9 s to 170 mph on flat track. Both are in the weights and speeds above, as allowances with nothing yet designed.

- **The hot roof:** only about 4 m² of it gets too hot for ordinary carbon fibre. Heat-proof carbon there, with a small metal plate behind the flues, would add about 4 kg of the 15 kg already set aside. A heat blanket over ordinary carbon would be about 21 kg. [The sums](COOLING.md#the-roof-behind-the-flues).

![The roof seen from above, coloured by how hot the air next to it gets, with the metal plate marked behind the flue slots, and below it the added weight of the two ways of protecting it against the 15 kg set aside](renders/cooling/Steam170_PWR_roof.png)

*A paper suggestion, not designed or tested. Above: how hot the air next to the roof gets. Below: what each way of dealing with it weighs.*

- **An option: brake drums like McLaren's 2025 Formula 1 car**, with the air split into separate streams. A single run does not need them, and they would lower the disc temperature only a little, but they could steer brake heat away from the crew and fuel above. [How it works out](COOLING.md#brake-drums-after-mclarens-2025-formula-1-car).

![Side view of one brake disc as drawn now, with heat rising to the floor above, and inside a drum with split streams of cooling air](renders/cooling/Steam170_PWR_brake_drum.png)

*An option, not yet part of the design. Left: the discs as drawn, with their heat rising to the floor. Right: a drum that takes cool air in only while braking and sends the hot air out low.*

- **An alternative to the drums: an insulated floor.** With nothing added, the floor above the brakes would reach about 60 to 80 °C after a stop. A 10 mm aerogel blanket laid on it (a modern alternative to asbestos), with fans put under the bogies once stopped, would keep what stands on it below about 50 °C, in about the weight already allowed. [The options compared](COOLING.md#keeping-the-heat-off-the-floor).

![Side view of one brake disc under the floor: a thin blanket on top of the floor, or a bright sheet under it, with a fan on the ground](renders/cooling/Steam170_PWR_floor.png)

*A suggestion, not yet part of the design. Left: the blanket on top of the floor. Right: the other way, a bright sheet under it.*

This is a first paper estimate with assumed round numbers, not a design. [The cooling study](COOLING.md).

## Will the boilers cope?

The hard spot is the row of tube facing the flame. The superheater used to be there, with its metal at or near its limit: the sizing put it right on it, and a simulation of one boiler in a free power-station library 30 °C under at full power and just over at a quarter. So the design now has one row of water-filled tube in front of it, which leaves about 65 to 80 °C to spare at full power, for the same weight.

![Chart of the hottest tube wall for three layouts: superheater facing the flame with steam leaving there 601 °C, turned round 548 °C, a water row in front 501 °C, against a limit of about 580 °C](renders/boiler_sim/Steam170_PWR_boiler_walls.png)

*How hot the tube wall gets at full power with three layouts. The third is the design. The flame is assumed and nothing is measured. [The boiler simulation](BOILER_SIM.md).*

![Cut through one boiler casing: a thin row of water tube on the flame side of each of the two tube banks](renders/streamlined_casing/Steam170_PWR_boiler_section.png)

*One boiler casing cut open, cab end to the right. Blue: the two flame spaces, lined with burner. In each tube bank, from the flame side: the water row (the thin orange strip), the superheater (red), the rest of the evaporator (orange) and the economiser (yellow). The dark red line in the middle is the wall between the two boilers.*

If the feed water stops while the burners are lit, the metal passes its limit within seconds: after about 3 seconds at the water row in the worst case, and after about 9 at the superheater. So the burners would have to be out within about 3 seconds.

![Chart of the hottest tube metal in the seconds after the feed water stops with the burner left on. For one boiler losing its water, the water row's worst case passes about 580 °C after 3.4 seconds and the superheater after 9.0](renders/boiler_sim/Steam170_PWR_water_stops.png)

*The seconds after the feed water stops, burner left on, full power. Left: one boiler of four loses its water. Right: all of it stops. The dots are when each line passes about 580 °C. The flame and the drying of the wall are assumed and nothing is measured. [The boiler simulation](BOILER_SIM.md#what-if-the-feed-water-stops).*

The same runs in a second tube model, built from the free Modelica Standard Library's pipes with the first model's boiling rule written out again, give the same times to within about a second, except for one line: the water row's middle assumption when one boiler loses its water moves from 15 to 20.5 seconds. The first model loses track of some water as the last of it boils off, and the second does not. The worst case does not move: the water row passes its limit after 3.4 to 3.7 seconds in every run, so the burners still have to be out within about 3 seconds.

![Chart of two tube models of one boiler after the feed water stops with the burner left on. Top: the hottest tube metal. The two models pass about 580 °C at nearly the same times, except for the water row when one boiler loses its water: 15.3 seconds in ThermoPower and 20.5 in the standard pipes. Bottom: the water each model cannot account for. ThermoPower ends 90 g short after one step when one boiler loses its water; the standard pipes stay within 0.3 g](renders/boiler_sim/Steam170_PWR_second_model.png)

*Two tube models of one boiler, after the feed water stops with the burner left on, full power. Top: the hottest tube metal, with dots where each line passes about 580 °C. Bottom: the water each model cannot account for; the first model loses about 90 g in one step when one boiler loses its water. Both models use the same steam tables, the flame and the drying of the wall are assumed, and nothing is measured. [The second model](BOILER_SIM.md#checked-with-a-second-tube-model).*

## A closer look

![Side view with the body see-through, showing the equipment layout](renders/streamlined_casing/Steam170_PWR_xray_side.png)

*Side view with the body see-through, cab end on the right: the drag parachute canister (orange square) in the rear end cap, fuel (green) towards the back, a boiler casing cut open in the middle (blue burners, red to yellow coils, a dark red wall splitting it in two, and the yellow gas pipe running past), then the turbine (yellow), with its exhaust duct (orange) rising through the roof, and the crew under the cockpit inside the red hoops of their safety cell. The gold blocks past the front buffer are the crush nose, and the red blocks at the foot of each wheel are the derailment guides. The purple rods under the bogie frames are the yaw dampers. The water tanks and ballast sit between the bogies, hidden behind the dark side girder. The body's skirts, faint in this view, hide the bogies and most of each wheel.*

![Plan view with the body removed](renders/streamlined_casing/Steam170_PWR_plan.png)

*From above with the body removed: two boiler casings side by side, each holding two boilers kept apart by a wall (dark red), with air ducts (pale blue) down both sides and fans (teal) beside the turbine. The blow-out panels are left off so the burners show. The two crew sit side by side at the front, on the right, inside the red frame of their safety cell, with the crush nose (gold blocks) beyond the buffers. The small orange block at the far left is the parachute canister, which sits in the rear end cap.*

![Close-up of the nose and cockpit](renders/streamlined_casing/Steam170_PWR_cab.png)

*The nose and cockpit, with the escape hatch (red) on top and the second way out (the red frame round the side window; there is one each side), an air intake and small cooling vents on the side, and the orange blow-out hatches on the roof behind. The rounded nose is the removable end cap over the buffers, draw hook and crush nose; the long panel low on the side is the skirt that hides the bogie.*

The equipment is drawn as plain blocks and the casing as a bare skin, with no panels, fixings or doors. These renders show how the space and weight are laid out, not a detailed design.

## A different approach to the record

This idea is inspired by the steam car record. In 2009 a British team broke that record, which had stood since 1906, averaging 139.8 mph with twelve boilers and a steam turbine ([National Motor Museum](https://nationalmotormuseum.org.uk/vehicle-collection/british-steam-car-inspiration/)). This project has no connection with that team.

The aim here is to carry that approach over to rails: rather than a big conventional locomotive, a small, light vehicle with flash boilers and a turbine. If it gets someone looking at the 1938 steam record differently, it has done its job. You are free to use any of it under the [licence](#licence-notice).

The author is not a rail engineer. The study was worked up with AI help. An [AI peer review](#peer-review) checked the headline calculations. **The design still needs independent review by qualified engineers.**

The big questions still open:

1. **Eligibility:** would the record body accept a 21.4 t flash-steam turbine vehicle with no train?
2. **Boilers:** the sizing is first-order and unvalidated, and no burner is designed. The [layout](BOILER_REDRAW.md) leaves room for one, but nothing shows it will burn cleanly. The two burners in each casing are now walled apart, each with its own flue and blow-out panel, but the panels are not sized and the gas controls are not designed. On paper a row of water tube facing the flame keeps the metal within its [temperature limit](BOILER_SIM.md), as long as that row stays wet inside. If the water stops with the burners lit, they [would have to be out within about 3 seconds](BOILER_SIM.md#what-if-the-feed-water-stops).
3. **Coil wall:** the stress figures behind it are second-hand and need checking against the design code.
4. **Behaviour at speed:** the casing's drag comes from a coarse airflow model, with no measurement of this shape behind it, and the 170 mph claim fails if the real drag is about twice its figure. Bogie hunting (sideways instability) has only a [first estimate](BOGIE_HUNTING.md), which turns on springs and dampers not yet designed, and side wind and the fixings that hold the end caps on have only [first estimates](WIND_AND_OPENINGS.md). So do the [loads on the wheels](LIFT.md), which say the bends on a course would need checking.
5. **Safety:** space and weight are set aside for the [safety kit](#safety), crash absorbers, fire suppression and a drag parachute, but none of it is designed or tested; the heat protection is only a weight allowance, and no way out has been tried. No structure this small would protect the crew in a head-on crash at 170 mph, so safety still depends on not having one.
6. **The casing itself:** its weight is a judgement (about 500 kg of skin). If the skin proves heavier, the room left for growth shrinks from about 9 % to under 8 % at the heavy end of the estimate. No panel, hinge, access door or cooling duct is designed, and the bogies and brake discs sit boxed in, with only a [first estimate](COOLING.md) of their heat.

## About the name

170 is the design speed in mph. PWR is power-to-weight ratio: keeping the vehicle light gets it up to speed within the track and water available.

## Licence notice

The code in this repository is released under the **MIT License**, Copyright (c) 2026 LewisWhittard (see `LICENSE`). Documents, renders, generated models and saved results are CC BY 4.0. The split by file and the disclaimer are in `LICENSING.md`.

The software and documents are provided "as is", without warranty of any kind. They are a concept study and must not be used as the basis for building, certifying, operating or insuring a steam, pressure or rail vehicle. The use of the Guinness World Records name refers only to the record category this study is aimed at; there is no relationship with that organisation.

## Peer review

*OpenAI Codex · AI technical review of revision `d5329bf` · 12 December 2026*

**The published acceleration times hold up under the stated assumptions.** I reran the simulator and separately calculated time and distance from the forces acting on the vehicle. The separate calculation put 170 mph at 203.26 seconds down the model bank and 286.13 seconds on level track. Both agree with the published times to the tenth of a second.

**The drag assumption is conservative relative to the airflow simulation.** At the same speed and reference area, Cd 0.52 allows for about 86% more body drag than the casing simulation predicts at Cd 0.28. That distinction matters when judging how little thrust is left at 170 mph.

| Level track, still air | Spare thrust at 170 mph | Speed after 16.66 km with the governor off |
|---|---:|---:|
| Design assumption, Cd 0.52 | 3% | 170 mph |
| 30% more body drag than the simulation predicts, Cd 0.36 | 37% | About 184 mph |
| Casing simulation, Cd 0.28 | 67% | About 193 mph |

The table uses the [casing study's drag areas](CASING.md), with Cd rounded for display. The higher speeds are model comparisons. The design governor is set at 175 mph. I did not rerun the airflow simulation, and the casing has yet to be measured in a wind tunnel.

**My recommendation is to continue the paper study with major revisions.** At Cd 0.52, just 2% less shaft power adds 5.1 km to the level run-up. Measuring drag and available power would tell us how much margin the vehicle really has. The review also found a mismatch between the boiler pressures used in two calculations and gaps in how the plan connects acceleration, timing and braking.

The [full peer review](PEER_REVIEW.md) gives all eight findings, the checks performed and how to reproduce them. This review provides no engineering approval or safety certification.
