# Steam 170-PWR: design brief for an AI assistant

Give an assistant this whole file. It describes what has been designed. **It is a paper study: nothing has been built or tested, and nothing has been independently checked.**

There have been two bodies. This brief describes the **current** one: a longer body with a roomier cockpit, space set aside for safety systems, and boilers redrawn to take burners and keep them apart. A short comparison with the original is near the end.

## The idea

A British, open-source concept for a light, 170 mph, flash-steam turbine rail vehicle intended to beat the 1938 steam locomotive speed record (125 mph ratified, brief 126 mph reading, so the target is over 126 mph). PWR means power-to-weight ratio. It takes its approach from the 2009 British steam car record (no connection with that team): small flash boilers and a turbine in a light vehicle, not a big conventional locomotive.

## Rules the author works to

- One vehicle only: the full 170 mph design, two crew, 20 t ceiling.
- Do not name real locomotives, classes or operators.
- No cost estimates.
- The author is not a rail engineer. Say what is verified and what is assumed.

## Configuration

| | |
|---|---|
| Wheels | Bo-Bo, 4 driven axles, 1,435 mm gauge, 914 mm wheels |
| Bogies | centres at x = ±2.8 m, wheelbase 2.2 m |
| Size | 10.70 m over buffers (body 9.50 m), 2.28 m wide, 2.10 m high at a raised canopy |
| Mass | 20,000 kg ready to run, 5,000 kg per axle |
| Aerodynamics (a target, not measured) | Cd 0.52, frontal area 4.45 m² |
| Boilers | 4 monotube flash boilers, two to a casing, 68.9 bar, 450 °C, 1.70 kg/s in total |
| Turbine | impulse type, 895 kW at the shaft, 788 kW at the rail, 24,000 rpm at 150 mph |
| Drive | slipping start clutch, forward/reverse box, reduction gear (17.13:1 overall), cardan shafts, axle final drives |
| Consumables | 130 kg Bio-LPG and 1,200 kg water (11.8 min at full steam): one run, then refill |
| Brakes | air-operated disc brakes (8 discs) and a drag parachute. No dynamic or track brake |

## Layout

Position x in metres from mid-length, positive toward the cab. Height z above rail.

| Item | x | z |
|---|---|---|
| Drag parachute | -4.64 to -4.40 | 1.12 to 1.38 |
| Fuel tanks (LPG) | -3.85 to -2.95 | 1.03 to 1.37 |
| Fire suppression and breathing air | -2.88 to -2.34 | 1.02 to 1.30 |
| LPG vaporiser, gas valve unit above it | -2.22 to -1.94 | 1.05 to 1.62 |
| Thermal shield | -1.90 to -1.70 | |
| Two boiler casings side by side | -1.68 to +0.66 | 1.02 to 1.66 |
| Water tanks (split, drive shaft between) | -1.22 to -0.02 | 0.30 to 1.00 |
| Reduction gearbox | +0.03 to +0.71 | 0.40 to 1.00 |
| Clutch box | +0.73 to +1.21 | 0.53 to 1.03 |
| Ballast (lead, 36 kg) | +1.04 to +1.20 | 0.23 to 0.38 |
| Turbine | +1.05 to +1.85 | 1.05 to 1.55 |
| Combustion air fans, one each side | +1.15 to +1.65 | 1.10 to 1.55 |
| Air brake equipment | +1.90 to +2.30 | 1.05 to 1.45 |
| Fire and blast bulkhead | +2.32 to +2.34 | 1.02 to 2.03 |
| Cab, two crew side by side | +2.36 to +4.00 | floor 1.00 |
| End crush zones | beyond 4.05 at each end | |
| Body ends | -4.75 and +4.75 | |

## Mass (kg)

Structure and couplings 3,830; bogies, wheelsets, axleboxes 6,140; drive 1,190; steam plant 2,149 (boilers 1,514); body, shielding and cab 1,450; fluids 1,840; brakes and systems 760; safety systems 600; crew 190. Subtotal **18,149**, contingency 1,815, ballast 36, total **20,000**. Centre of gravity: mid-length, 0.866 m high. Load moved between bogies at full pull: 464 kg.

The ballast is almost used up: more than about 30 kg of further additions would eat into the 10 % contingency.

## Simulated performance

Standing start, 175 mph governor, including the drag of taking the burners' air aboard. "Bank" is 2 km level then 13 miles at 1 in 200 down (a model of the real bank, which is not uniform).

| | Bank | Level |
|---|---|---|
| 126 mph | 84.9 s, 2.69 km | 86.4 s, 2.77 km |
| 170 mph | 188.7 s, 9.85 km | 250.6 s, 14.33 km |
| Water used by 170 mph | 321 kg | 426 kg |

- Spare thrust at 170 mph on the level is 4 %. At a drag coefficient of 0.55 there would be none.
- Peak speed down the model bank: 173 mph with the governor, 177 mph without.
- Emergency stop from 175 mph with the drag parachute (drag area 2.5 m², assumed): 3.0 km dry, 3.8 km damp, 4.5 km wet. If it fails: 3.6, 4.8 and 5.9 km.
- With a 240 t train behind it: peaks at 103 mph and never reaches 126 mph.
- Start clutch: slips for 33 s up to 60 mph and absorbs 9.3 MJ.

## Boilers and burners: a space study

- Two casings, each 2.34 × 0.89 × 0.64 m, holding two boilers fired from the two ends toward the middle.
- A gas-tight wall divides each casing, so each boiler has its own flame space and its own flue to the roof.
- Burner on the end, floor and sides of a 0.40 m long flame space: 1.7 MW per square metre.
- A relief panel in the roof of each flame space vents up to a hatch in the body roof. **It is not sized.**
- A gas valve unit behind the thermal shield, and sleeved gas pipes to the four burners.
- Fans beside the turbine, side intakes and an LPG vaporiser are blocked out.
- **Intended but not designed:** flame detection that shuts that burner's gas, double shut-off valves, a purge before lighting, all gas shut at an emergency stop, gas detectors and ventilation, a shut-off at the tanks.

## Safety allowances: 600 kg of mass and space, nothing designed

Crash absorbers 200; turbine and clutch burst shields 120; fire suppression and breathing air 60; fire and blast bulkhead 50; seats and harnesses 40; boiler dividing walls, relief panels and ducts 38; gas valves and detectors 32; boiler relief valves, vent and trips 30; drag parachute 20; sleeved gas pipes 10. Also a survival cell, train protection and a roof escape hatch (usable only with the overhead power isolated). Crash structure only helps at low speed: at 170 mph the vehicle carries about 58 MJ, so safety there means preventing the accident.

## Original body, for comparison

| | Original | Current |
|---|---|---|
| Size | 9.75 m over buffers, 1.88 m high | 10.70 m, 2.10 m at the canopy |
| Frontal area (Cd 0.52 for both) | 4.10 m² | 4.45 m² |
| Cab clear height | 0.85 m falling to 0.52 m | 1.07 m over the seats |
| Crush zones | none | 0.62 m at both ends |
| Boilers | four units in a 1.6 m block, 1,450 kg, no room for a burner | two divided casings, 1,514 kg |
| Ballast; centre of gravity height | 1,487 kg; 0.794 m | 36 kg; 0.866 m |
| 170 mph, bank | 168.1 s, 8.42 km | 188.7 s, 9.85 km |
| 170 mph, level | 196.7 s, 10.43 km | 250.6 s, 14.33 km |
| Spare thrust at 170 mph, level | 14 % | 4 % |
| Emergency stop from 175 mph, dry / wet | 3.6 / 6.0 km | 3.0 / 4.5 km with the parachute |

The original's figures, as first published, leave out the drag of the burners' air.

## Steam catapult: looked at, advised against

- Possible on paper: 323 m at 0.5 g reaches 126 mph, 589 m reaches 170 mph; about 115 kN; about 350 kg of steam per 170 mph shot.
- Not needed: the model reaches 126 mph by itself in about 3 km, even climbing 1 in 200.
- Very unlikely to count (a judgement): released at 128 mph with the engine off, it would still "set" the record. No rail rule either way was found; car record rules require propulsion controlled by the driver on board.
- UK law: it would be a steam pressure system and new railway equipment, each needing approval.

## Open problems

1. **Eligibility (can end the record aim).** Does a flash-steam turbine vehicle count as a "steam locomotive"? Must it haul a train? Is 20 t a locomotive? What timing method is accepted? The record page gives no definition.
2. **Boilers and burners.** First-order sizing only (about 1.4 to 1.75 t for four). No burner is designed; whether one burns cleanly, stays lit and spares the tubes is untested. Not designed: the fans' electricity (about 10 kW) and the vaporiser's heat source (about 51 kW).
3. **Gas safety.** The two burners in a casing are walled apart, but the relief panels are not sized, no control system is designed, the two flues of a casing are side by side on the roof, and one failed casing can still take out two boilers.
4. **Coil wall.** 2.6 mm on 25.4 mm tube rests on second-hand stress figures.
5. **At speed.** The 0.52 drag figure is a target, not a measurement, and there is little thrust to spare at 170 mph. Bogie hunting (sideways instability), aerodynamic lift and crosswind are not simulated.
6. **Pressure and fire safety.** About 60 MJ is stored in the boiler water; LPG on board; certification not started.
7. **Cab and crew.** There is room, and space allowed for safety systems, but no seat, escape route, heat protection or crash structure is designed.
8. **Site.** UK main lines are limited to 125 mph, so it needs a test track or an overseas site. Stoke Bank today has overhead power lines, which the roof openings and parachute would have to be assessed against.

## Files in the repository

`README.md` (summary), `DETAILS.md` (results, assumptions, how to run), `CAB_VARIANT.md`, `BOILER_REDRAW.md`, `CATAPULT.md`, `engineering_challenges.md` (risks), `mass_budget.md` (weights and positions), `RECORD_RULES_AND_CLASSIFICATION.md`, `stoke_bank_sim.py` (performance), `catapult_study.py`, `steam170_cad.py` (3D model and layout checks), `boiler_sizing.py`, `risk_numbers.py`.
