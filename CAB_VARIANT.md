# Cockpit variant: room for the crew, and space for safety systems

The original cab was a bare space check: two crew lying back under a low roof, feet almost at the nose, with no crash structure, fire system or escape hatch. This variant changes the body to fix the room and reserves space and mass for safety systems.

**It is still a space and mass study.** No seat, hatch, crash absorber, fire system or parachute has been designed or analysed. The safety masses are judgement allowances.

The boilers have since been redrawn to make room for a burner, and divided so that the two burners in a casing are kept apart ([BOILER_REDRAW.md](BOILER_REDRAW.md)). The figures here include both; the pictures on this page were made before them. The body has since been replaced by a [streamlined casing](CASING.md) that closes in the bogies and underframe. This page describes the wedge-nose body it replaced, and its mass, ballast, centre-of-gravity and speed figures have since moved (the weight ceiling is now 21.4 t, with a [safety kit](SAFETY.md) added since; see [mass_budget.md](mass_budget.md)).

![The cockpit variant from the front quarter, with the raised canopy and red escape hatch](renders/cab_variant/Steam170_PWR_cab.png)

## Before and after

Cross-section through the cab, shell see-through. The crew are drawn as the boxes the CAD checks, not as figures.

| Original | Cockpit variant |
|---|---|
| ![Original cab cross-section](renders/cab_variant/Steam170_PWR_cab_section_original.png) | ![Variant cab cross-section](renders/cab_variant/Steam170_PWR_cab_section.png) |

| | Original | Cockpit variant |
|---|---|---|
| Length over buffers | 9.75 m | 10.70 m |
| Height | 1.88 m | 2.10 m at the canopy |
| Clear height in the cab | 0.85 m, falling to 0.52 m | 1.07 m over the seats |
| Closest crew box to the roof | 22 mm | 50 mm (101 mm above the helmet) |
| Back angle above horizontal | 40° | 55° |
| Forward view, down / up | 6° / 8° | 12° / 14° |
| Crush zone beyond the crew and the fuel | none | 0.62 m at both ends |
| Mass ready to run | 20 t | 20 t |
| Ballast | 1,487 kg | 36 kg |
| Centre of gravity height | 0.794 m | 0.866 m |
| Load moved between bogies at full pull | 425 kg | 464 kg |

The extra body is paid for out of the ballast, so the vehicle stays at 20 t and keeps its 1,200 kg of water. Both bogies still carry 10 t, and no part overlaps or breaks the 20 mm clearance rule.

One rule from the original specification is dropped on purpose: that cab clear height stays under 0.9 m.

## Safety systems

| System | Mass allowed | What it is for |
|---|---:|---|
| Crash absorbers and anti-climbers, both ends | 200 kg | Low-speed collisions, buffer-stop overruns |
| Fire and blast bulkhead behind the seats | 50 kg | Keeps steam, flame and fragments out of the cab |
| Fire detection, suppression and breathing air | 60 kg | Fuel or oil fire |
| Seats and harnesses | 40 kg | Holding the crew in place |
| Turbine and clutch burst shields (mass only, no space modelled) | 120 kg | Containing a rotor or clutch failure |
| Boiler relief valves, roof vent and trips | 30 kg | Over-pressure |
| Drag parachute and release | 20 kg | A shorter stop, independent of the rail |
| Boiler dividing walls, relief panels, gas valves, detectors and pipes | 80 kg | Keeping the two burners of a casing apart |
| **Total** | **600 kg** | |

Also allowed for: a survival cell (150 kg more cab structure), train protection equipment (80 kg more) and an escape hatch in the canopy roof. With the longer chassis and shell, the redrawn boilers (186 kg) and the 10 % contingency, the variant uses 1,451 kg of what was ballast. A further 760 kg of [safety kit](SAFETY.md) has been added since, and is not in the table above.

### What the crash structure cannot do

At 170 mph the vehicle carries about 62 MJ at today's weight. No structure 0.6 m long absorbs that. Rail crashworthiness standards design for far slower impacts, such as 36 km/h into another vehicle and 110 km/h into a lorry on a level crossing ([EN 15227](https://en.wikipedia.org/wiki/EN_15227)). At record speed, safety has to come from preventing the collision or derailment: a closed and inspected route, no other trains, no open crossings, proven stability, and the ability to stop. How much further Formula 1 and aircraft practice could go is in [SAFETY.md](SAFETY.md).

### Stopping from 175 mph

| Rail | Original | Variant with parachute | Variant if the parachute fails |
|---|---|---|---|
| Dry | 3.61 km | 3.04 km | 3.62 km |
| Damp | 4.90 km | 3.91 km | 4.90 km |
| Wet | 6.00 km | 4.60 km | 6.01 km |

These stops credit no more than Cd 0.30 of body drag, because less drag means a longer stop. The parachute (drag area 2.5 m², assumed) is worth most on wet rail. The course still has to be long enough for the case where it fails. Magnetic track brakes were considered and left out: at a judged 300 kg or more they would cost water.

### Open safety items

- Escape: the hatches are drawn panels, one in the roof and, since this page was first written, one in each side of the cab. No opening mechanism and no escape test.
- Escape under the wires: the overhead wire is nominally 4.7 m above the rail and the roof hatch is 2.1 m up, so climbing out through the roof is only safe with the power isolated. The side hatches avoid that, but they are space and weight only.
- Heat: between a 450 °C plant and the cab there are only weight allowances for lagging on the bulkhead and fans for fresh air ([COOLING.md](COOLING.md#plant-space-gas-and-the-cab)); neither is designed.
- Parachute, roof vent, flues and relief hatches: Stoke Bank today has overhead power lines. All would need assessing near them, and so would the parachute in a crosswind.
- Burners: the two in each casing are now walled apart, each with its own flue and relief panel, but the panels are not sized and the gas controls are not designed ([engineering_challenges.md](engineering_challenges.md) 7.10).
- Strength: no crash, fire or structural analysis of any of it.
- Sightlines: the view angles are reported, not checked against a standard.

## Performance

The canopy adds 0.35 m² of frontal area. The drag coefficient is the project's target of 0.52, not a measurement.

| From a standing start | Original | Cockpit variant |
|---|---|---|
| 126 mph, down the bank | 83.4 s, 2.62 km | 90.8 s, 2.87 km |
| 170 mph, down the bank | 168.1 s, 8.42 km | 203.3 s, 10.64 km |
| 170 mph, flat track | 196.7 s, 10.43 km | 286.1 s, 16.66 km |
| Peak down the 13 mile model bank | 182 mph | 177 mph |
| Spare thrust at 170 mph on the level | 14 % | 3 % |

**At this drag the variant has little to spare at 170 mph.** On level track it needs 16.7 km to get there. 126 mph is still comfortable.

The two columns are not quite like for like: the variant's are the current design, at 21.4 t with the drag of the air taken aboard, and the original's, as first published, are for 20 t and leave that drag out. Without that drag the variant has 6 % to spare and needs 14.3 km on the level ([BOILER_REDRAW.md](BOILER_REDRAW.md)).

## Where everything is

- `steam170_cad.py`, `steam170.scad`, `Steam170_PWR_assembly.step` and [mass_budget.md](mass_budget.md) describe this variant.
- [README.md](README.md), [DETAILS.md](DETAILS.md), [engineering_challenges.md](engineering_challenges.md) and the performance, boiler, catapult and risk scripts do too.
- The images at the top level of `renders/` still show the original body. The variant's first images are in `renders/cab_variant/`, and the current ones in `renders/streamlined_casing/`.
- The simulator's defaults are this variant.

To reproduce:

```
python steam170_cad.py
python mass_budget_calc.py
python stoke_bank_sim.py
python stoke_bank_sim.py --area 4.1 --h-cog 0.794 --chute-cda 0 --no-intake-drag
python catapult_study.py
blender -b --factory-startup --python steam170_blender.py -- --glb Steam170_PWR_assembly.glb --out renders/streamlined_casing
```

The second simulator run is the original body, but at today's 21.4 t, so a little slower than its column above. Flat-track times are in the summary at the end of the simulator's output. For the question of launching it, see [CATAPULT.md](CATAPULT.md).
