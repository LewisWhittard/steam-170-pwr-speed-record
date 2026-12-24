# Steam 170-PWR: design brief for an AI assistant

Give an assistant this whole file. It describes what has been designed. **It is a paper study: nothing has been built or tested, and nothing has been independently checked.**

This brief describes the **current** design: a streamlined casing over a roomier cockpit, a safety kit carried as space and weight, and boilers redrawn to take burners and keep them apart. The casing replaced an earlier wedge-nose body. A short comparison with the original body is near the end.

## The idea

A British, open-source concept for a light, 170 mph, flash-steam turbine rail vehicle intended to beat the 1938 steam locomotive speed record (125 mph ratified, brief 126 mph reading, so the target is over 126 mph). PWR means power-to-weight ratio. It takes its approach from the 2009 British steam car record (no connection with that team): small flash boilers and a turbine in a light vehicle, not a big conventional locomotive.

The record would be taken in three steps: about 127 mph, then 141, then a decision on 170, each run empty before anyone rides ([plan](PHASED_PLAN.md)).

## Rules the author works to

- One vehicle only: the full 170 mph design, two crew, 21.4 t ceiling.
- Do not name real locomotives, classes or operators.
- No cost estimates.
- The author is not a rail engineer. Say what is verified and what is assumed.

## Configuration

| | |
|---|---|
| Wheels | Bo-Bo, 4 driven axles, 1,435 mm gauge, 914 mm wheels |
| Bogies | centres at x = ±2.8 m, wheelbase 2.2 m |
| Size | 10.70 m over buffers (12.90 m with the end caps on), 2.28 m wide, 2.10 m high at a raised canopy |
| Body | Smooth carbon casing: skirts down to 0.20 m hide the bogies, a belly pan closes the underside, a teardrop canopy over the crew, and removable end caps over the buffers and draw hooks. A shape only: no panel, fixing or door is designed |
| Mass | 21,400 kg ready to run, 5,350 kg per axle |
| Aerodynamics (a target, not measured) | Cd 0.52, frontal area 4.45 m². The casing is drawn to meet it. A coarse airflow model puts the casing nearer Cd 0.28 (about 0.64 for the earlier body), but that is unchecked and is not used for any figure here |
| Boilers | 4 monotube flash boilers, two to a casing, 68.9 bar, 450 °C, 1.70 kg/s in total |
| Turbine | impulse type, 895 kW at the shaft, 788 kW at the rail, 24,000 rpm at 150 mph |
| Drive | slipping start clutch, forward/reverse box, reduction gear (17.13:1 overall), cardan shafts, axle final drives |
| Consumables | 130 kg Bio-LPG and 1,200 kg water (11.8 min at full steam): one run, then refill |
| Brakes | air-operated disc brakes (8 discs) and a drag parachute. No dynamic or track brake |

## Layout

Position x in metres from mid-length, positive toward the cab. Height z above rail.

| Item | x | z |
|---|---|---|
| Drag parachute (in the rear end cap) | -6.55 to -6.31 | 0.67 to 0.93 |
| Data recorder and remote driving kit | -4.02 to -3.88 | 1.40 to 1.55 |
| Fuel tanks (LPG) | -3.85 to -2.95 | 1.03 to 1.37 |
| Train protection equipment | -3.05 to -2.45 | 1.02 to 1.70 |
| Fire suppression bottles | -2.88 to -2.34 | 1.02 to 1.30 |
| Air brake equipment, over the fire bottles | -2.84 to -2.44 | 1.33 to 1.73 |
| LPG vaporiser, gas valve unit above it | -2.22 to -1.94 | 1.05 to 1.62 |
| Thermal shield | -1.90 to -1.70 | |
| Two boiler casings side by side | -1.68 to +0.66 | 1.02 to 1.66 |
| Water tanks (split, drive shaft between) | -1.22 to -0.02 | 0.30 to 1.00 |
| Reduction gearbox | +0.03 to +0.71 | 0.40 to 1.00 |
| Clutch box | +0.73 to +1.21 | 0.53 to 1.03 |
| Ballast (lead, 47 kg) | +1.04 to +1.20 | 0.23 to 0.38 |
| Turbine | +1.05 to +1.85 | 1.05 to 1.55 |
| Oil cooler and oil pump, beside the gearbox | +0.08 to +0.65 | 0.45 to 0.85 |
| Turbine exhaust duct, out through the canopy | +1.30 to +1.60 | 1.57 to 1.98 |
| Plant-space and cab air fans | +1.95 to +2.27 and +3.40 to +3.70 | 1.05 to 1.77 |
| Combustion air fans, one each side | +1.15 to +1.65 | 1.10 to 1.55 |
| Automatic stop and its battery | +1.95 to +2.25 | 1.05 to 1.30 |
| Fire and blast bulkhead | +2.32 to +2.34 | 1.02 to 2.03 |
| Cab, two crew side by side, in a cell with roll hoops | +2.36 to +4.05 | floor 1.00 |
| Crew breathing air, in the cab | +2.46 to +2.96 | 1.04 to 1.16 |
| End crush zones | beyond 4.05 at each end | |
| Crush nose, in the front end cap | +4.77 to +6.00 | 0.60 to 1.18 |
| Derailment guides, under the eight axleboxes | -4.00 to +4.00 | 0.08 to 0.33 |
| Casing ends, caps on | -6.55 and +6.35 | |

## Mass (kg)

Structure and couplings 3,830; bogies, wheelsets, axleboxes 6,320 (yaw dampers 180 of it); drive 1,190; steam plant 2,149 (boilers 1,514); body, shielding and cab 2,038 (the casing's skin is 1,403 of it); fluids 1,840; brakes and systems 760; safety systems 1,360; cooling and ventilation 168; crew 190. Subtotal **19,845**, contingency 1,508 (7.6 %), ballast 47, total **21,400**. Centre of gravity: mid-length, 0.880 m high. Load moved between bogies at full pull: 505 kg.

The room under the 21.4 t ceiling is 1,555 kg (7.8 % of the calculated mass): 1,508 kg of growth allowance and a 47 kg ballast plug. The cooling and ventilation equipment, heat protection and end cap fixings take 253 kg of the calculated mass, and the yaw dampers, added last, 180 kg. The casing's skin took 503 kg of the room under the earlier 20 t ceiling (1,851 kg, 10.2 %), and rather than cut any water the ceiling was raised by 500 kg: the skin weight (14 kg/m², 8 to 20 possible) is a judgement, and at the heavy end the room would be 7.6 %. The safety kit (760 kg) then raised the ceiling by another 900 kg, to 21.4 t. More than about 47 kg of further additions would use up the ballast and eat into the allowance. The pumps were moved 0.91 m forward to balance the casing's tail-heavy skin, 0.34 m back to balance the cooling kit, and 1.04 m further back, with the air brake and protection equipment, to balance the safety kit.

## Simulated performance

Standing start, still air, 175 mph governor, including the drag of the air taken aboard (burners, plant space and cab). "Bank" is 2 km level then 13 miles at 1 in 200 down (a model of the real bank, which is not uniform).

| | Bank | Level |
|---|---|---|
| 126 mph | 90.8 s, 2.87 km | 92.7 s, 2.98 km |
| 170 mph | 203.3 s, 10.64 km | 286.1 s, 16.66 km |
| Water used by 170 mph | 346 kg | 486 kg |

- Spare thrust at 170 mph on the level is 3 %. At a drag coefficient of 0.54 there would be none, and a headwind of 3 mph would take it all (13 mph down the bank).
- The casing's own airflow figure (Cd about 0.28, unchecked) would reach 170 mph in about 144 s down the bank (6.6 km) and 156 s on the level (7.4 km), with 67 % spare thrust. None of that is counted above. The 170 mph claim fails if the real drag is more than about twice that figure (Cd 0.53 on the level, 0.60 down the bank).
- The 1,200 kg of water is 2.4 times what the level run to 170 mph plus the 402 m timed section uses at Cd 0.52 (496 kg).
- Peak speed down the model bank: 173 mph with the governor, 177 mph without.
- Emergency stop from 175 mph with the drag parachute (drag area 2.5 m², assumed): 3.0 km dry, 3.9 km damp, 4.6 km wet. If it fails: 3.6, 4.9 and 6.0 km.
- With a 240 t train behind it: peaks at 103 mph and never reaches 126 mph.
- Start clutch: slips for 35 s up to 60 mph and absorbs 9.9 MJ.

## Boilers and burners: a space study

- Two casings, each 2.34 × 0.89 × 0.64 m, holding two boilers fired from the two ends toward the middle.
- A gas-tight wall divides each casing, so each boiler has its own flame space and its own flue to the roof.
- Burner on the end, floor and sides of a 0.40 m long flame space: 1.7 MW per square metre.
- Each tube bank, from the flame side: one row of water-filled tube as a fire screen, then superheater, evaporator and economiser.
- A relief panel in the roof of each flame space vents up to a hatch in the body roof. **It is not sized.**
- A gas valve unit behind the thermal shield, and sleeved gas pipes to the four burners.
- Fans beside the turbine, side intakes and an LPG vaporiser are blocked out.
- **Intended but not designed:** flame detection that shuts that burner's gas, double shut-off valves, a purge before lighting, all gas shut at an emergency stop, gas detectors and ventilation, a shut-off at the tanks.

## Safety allowances: 1,360 kg of mass and space, nothing designed

In kg: roll hoops, halo bars and cell stiffening 250; crush nose in the front end cap 220; crash absorbers at both ends 200; turbine and clutch burst shields 120; derailment guides 100; fire and blast bulkhead 50, plus 20 to bring it to the aircraft standard; impact-tested screen, extra over plain glass, 50; fire suppression 40; data recorder and remote driving kit 40; seats and harnesses 40; boiler dividing walls, relief panels and ducts 38; gas valves and detectors 32; boiler relief valves, vent and trips 30; bogie shake sensors, automatic stop and battery 30; crew breathing air 20; head restraints and lift-out seat fittings 20; a hatch in each cab side 20; drag parachute 20; sleeved gas pipes 10; cab sealing 10. Also the survival cell itself, train protection and a roof escape hatch (usable only with the overhead power isolated).

The intentions ([SAFETY.md](SAFETY.md), [F1_COCKPIT.md](F1_COCKPIT.md), [REAR_CAB.md](REAR_CAB.md)): run each speed empty first, driven from the ground; sensors on the bogies stop the run by themselves; guides hold a derailed vehicle to the rail. Crash structure only helps at low speed: on paper, with the crush nose, the crew might come through a head-on hit at about 75 mph, and at 170 mph the vehicle carries about 62 MJ, so safety there means preventing the accident.

## Original body, for comparison

| | Original | Current |
|---|---|---|
| Size | 9.75 m over buffers, 1.88 m high | 10.70 m (12.90 m with end caps), 2.10 m at the canopy |
| Frontal area (Cd 0.52 for both) | 4.10 m² | 4.45 m² |
| Cab clear height | 0.85 m falling to 0.52 m | 1.07 m over the seats |
| Crush zones | none | 0.62 m at both ends, and a 1.25 m crush nose in the front cap |
| Boilers | four units in a 1.6 m block, 1,450 kg, no room for a burner | two divided casings, 1,514 kg |
| Ballast; centre of gravity height | 1,487 kg; 0.794 m | 47 kg; 0.880 m |
| 170 mph, bank | 168.1 s, 8.42 km | 203.3 s, 10.64 km |
| 170 mph, level | 196.7 s, 10.43 km | 286.1 s, 16.66 km |
| Spare thrust at 170 mph, level | 14 % | 3 % |
| Emergency stop from 175 mph, dry / wet | 3.6 / 6.0 km | 3.0 / 4.6 km with the parachute |

The original's figures, as first published, leave out the drag of the air taken aboard and are for 20 t (the current design is 21.4 t). Both columns are at Cd 0.52.

## Steam catapult: looked at, advised against

- Possible on paper: 323 m at 0.5 g reaches 126 mph, 589 m reaches 170 mph; about 120 kN; about 380 kg of steam per 170 mph shot.
- Not needed: the model reaches 126 mph by itself in about 3 km, or 3.3 km climbing 1 in 200.
- Very unlikely to count (a judgement): released at 128 mph with the engine off, it would still "set" the record. No rail rule either way was found; car record rules require propulsion controlled by the driver on board.
- UK law: it would be a steam pressure system and new railway equipment, each needing approval.

## Open problems

1. **Eligibility (can end the record aim).** Does a flash-steam turbine vehicle count as a "steam locomotive"? Must it haul a train? Is 21.4 t a locomotive? What timing method is accepted? The record page gives no definition.
2. **Boilers and burners.** First-order sizing only (about 1.4 to 1.75 t for four). No burner is designed; whether one burns cleanly, stays lit and spares the tubes is untested. Not designed: the fans' electricity (about 10 kW). The vaporiser's heat (about 51 kW) is to come from the warmed feed water: allowed for in the weights, not designed. One row of water-filled tube faces the flame, in front of the superheater. On the sizing the hottest tube wall is then 516 °C at the middle of its thickness against about 580 (without that row it sat on the limit, at 578). It holds only while the row stays wet inside (`BOILER_SIM.md`). If the feed water stops with the burners lit, the simulation has the metal passing about 580 °C after about 3.4 s (the worst case for that row) and the superheater after about 9 s, so the burners have to be out within about 3 s.
3. **Gas safety.** The two burners in a casing are walled apart, but the relief panels are not sized, no control system is designed, the two flues of a casing are side by side on the roof, and one failed casing can still take out two boilers.
4. **Coil wall.** 2.6 mm on 25.4 mm tube rests on second-hand stress figures.
5. **At speed.** The 0.52 drag figure is a target, not a measurement, and there is little thrust to spare at 170 mph. The casing is drawn to meet it and a coarse airflow model says it does (Cd about 0.28), but no measurement of this shape backs that (on a standard test shape the same set-up read 22 to 28 % high) and the 170 mph claim fails if the real drag is about twice it. A 3 mph headwind uses all the thrust to spare on level track. One airflow run with a 46 mph side wind showed no sign of tipping (the front bogie's upwind wheels lose 34 % of their load, against a usual limit of 90 %) but 1.6 kN of extra drag and about 22 kN of lift. A first estimate of the wheel loads ([LIFT.md](LIFT.md)) leaves the lightest wheel 73 % of its weight in a 10 mph gust on good straight track and 24 % with everything against it at once, and suggests gusts of no more than 10 mph and bends of no more than 100 mm cant deficiency; no course has been checked for that. Bogie hunting (sideways instability) has only a first linear estimate on assumed springs ([BOGIE_HUNTING.md](BOGIE_HUNTING.md)): weaving at 135 to 150 mph with stiff axle springs and no yaw dampers, none below 215 mph on dry rail with soft ones and dampers. The 3D model draws the dampers, one under each side frame, and they fit on paper; none is designed.
6. **Pressure and fire safety.** About 60 MJ is stored in the boiler water; LPG on board; certification not started.
7. **Cab and crew, and the safety kit.** Space and weight are allowed, but no seat, escape route, heat protection or crash structure is sized or designed, and nobody qualified has looked at it. The derailment guides hang below the skirts, are not in the airflow model and have not been checked against points and crossings. Some electrical equipment moved nearer the gas to balance the vehicle and would have to be of types that cannot spark.
8. **The casing.** A shape, not a design: no panel, fixing, hinge, access door or bogie cooling is designed. The turbine exhaust is drawn as a bare duct. The roof behind it and the flues needs heat protection: heat-proof (bismaleimide) carbon with a small titanium plate is suggested, about 4 kg of the 15 kg set aside. The end cap latches are only a weight allowance (a first estimate wants six of about 10 kN on each), and a loose end cap at 170 mph would be a hazard. The buffers and draw hooks stay fitted under the caps, which come off for coupling or rescue; whether that satisfies the main-line rules has not been checked by anyone qualified.
9. **Cooling and air.** Only allowances, from a first estimate ([COOLING.md](COOLING.md)). The starting clutch needs an oil cooler (without it the oil passes 200 °C), and the plant space needs air all the time against heat and leaked gas. The cooling equipment is in the 3D model; it, the heat protection and the end cap fixings (253 kg) are in the weights; and the air taken aboard is in the speeds (about 9 s to 170 mph on flat track). None of it is designed. Brake heat under the crew and the fuel tank has only a one-spot estimate (the floor about 60 to 80 °C after a stop with nothing added). A thin aerogel blanket on the floor with ground fans is suggested; brake drums with split air streams are another option.
10. **Site.** UK main lines are limited to 125 mph, so it needs a test track or an overseas site. Stoke Bank today has overhead power lines, which the roof openings and parachute would have to be assessed against.

## Files in the repository

`README.md` (summary), `DETAILS.md` (results, assumptions, how to run), `CASING.md` (the streamlined casing: shape, airflow study, weight and water), `COOLING.md` (the heat on one run and the air in and out), `CAB_VARIANT.md`, `SAFETY.md`, `F1_COCKPIT.md`, `REAR_CAB.md`, `PHASED_PLAN.md`, `BOILER_REDRAW.md`, `CATAPULT.md`, `engineering_challenges.md` (risks), `mass_budget.md` (weights and positions), `RECORD_RULES_AND_CLASSIFICATION.md`, `stoke_bank_sim.py` (performance), `catapult_study.py`, `steam170_cad.py` (3D model and layout checks), `casing_geometry.py` (the casing's shape and checks), `casing_water.py` (water and weight figures), `casing_cfd.py` (the airflow runs), `casing_validation.py` (the airflow set-up tried on a test shape), `boiler_sizing.py`, `BOILER_SIM.md`, `boiler_sim.py` and `boiler_model.mo` (the boiler in a simulation library), `cooling_study.py`, `roof_study.py` (the hot roof), `WIND_AND_OPENINGS.md` and `wind_study.py` (wind, joints, end caps and where the hot gas goes), `risk_numbers.py`, `run_plan.py` (the three steps), `cockpit_study.py` and `safety_study.py` (the safety pages' sums and pictures), `BOGIE_HUNTING.md` and `hunting_study.py` (the first estimate of bogie weaving), `LIFT.md` and `lift_study.py` (air lift and the loads on the wheels).
