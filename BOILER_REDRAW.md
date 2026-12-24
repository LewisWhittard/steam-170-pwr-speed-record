# Boiler redraw: room for a burner, and burners kept apart

The first drawing left 0.19 m of each boiler casing for the burner, the flame and the way out to the flue, so no burner fitted ([engineering_challenges.md](engineering_challenges.md) 7.9). The boilers were redrawn into the empty space around them. That redraw put two burners into one gas space with a shared outlet, so if one flame had gone out while the other burned, unburnt gas could have met the live flame and exploded. **The two are now walled apart** ([7.10](engineering_challenges.md)).

**It is still a space study.** Room and weight have been set aside for burners and for the safety equipment around them. No burner, tube layout, casing, relief panel or control system is designed.

The body over these boilers has since been replaced by a [streamlined casing](CASING.md). The boilers are unchanged, but the figures and pictures here are for the wedge-nose body it replaced, and the mass, ballast and centre-of-gravity figures have moved (see [mass_budget.md](mass_budget.md)). The two speed rows under Intake drag are re-run at the current 21.4 t.

![Cut through one boiler casing: blue burners at both ends, three coloured tube banks each side of a dividing wall](renders/boiler_redraw/Steam170_PWR_boiler_section.png)

*Cut through one casing, with the cab to the right. Blue: the flame spaces, lined with burner. Red, orange and yellow: the tube banks (superheater, evaporator, economiser), in the order the hot gas meets them. Dark red, in the middle: the wall that keeps the two boilers apart, carried up between their two flues. Orange above each flame space: the blow-out panel in the casing roof, and its hatch in the body roof. At the left, the vaporiser (green) with the gas valve unit above it.*

Since these pictures were drawn, the design has gained one row of water-filled tube in front of the superheater (the bank nearest the flame here), to keep its metal within its temperature limit. These pictures do not have that row; [BOILER_SIM.md](BOILER_SIM.md) shows the casing with it.

## What changed

- **Two long casings instead of four boxes.** Each casing holds two boilers, fired from its two ends toward the middle.
- **A gas-tight wall across the middle of each casing.** Each boiler is its own closed chamber with its own flue to the roof, so gas from a flame that has gone out cannot reach the other burner inside the casing.
- **Burners** on the end, floor and sides of a 0.40 m flame space.
- **Explosion relief:** a 0.26 m² panel in the roof of each flame space, venting up to a hatch in the body roof.
- **Gas:** a valve unit behind the thermal shield, and a sleeved pipe along each side of the body, below the air duct.
- **Air:** a fan each side, beside the turbine, draws through a grille in the body side and feeds a duct running back to both burners of that casing.
- **LPG vaporiser** behind the thermal shield. The shield moved back, the relief vent moved forward clear of the flues, and the pumps moved forward to keep the balance.

![Side view with the body see-through and the near casing wall cut away](renders/boiler_redraw/Steam170_PWR_xray_side.png)

## Before and after

| One boiler | First drawing | Now |
|---|---|---|
| Length for burner, flame and flue | 0.19 m for all three | 0.40 m of flame space, with the burner and flue extra |
| Firing rate the burner has to give | 4.3 MW/m² | 1.7 MW/m² |
| Heat release in the flame space | 23 MW/m³ | 13 MW/m³ |

| Cockpit variant | Before the redraw | Now |
|---|---|---|
| Four boilers | 1,450 kg | 1,514 kg |
| Fans, ducts, flues and vaporiser | not counted | 105 kg |
| Walls, relief panels, gas valves, detectors and pipes | not counted | 80 kg |
| Ballast | 310 kg | 36 kg |
| Centre of gravity height | 0.851 m | 0.866 m |
| Load moved between bogies at full pull | 456 kg | 464 kg |

The vehicle stays at 20 t, both bogies still carry 10 t, and no part overlaps or breaks the 20 mm clearance rule. The new masses are judgement allowances, as is the 230 kg for burners and controls, which has never been checked against a burner of this size. With 36 kg of ballast left, there is almost nothing more to trade for new equipment.

## Intake drag

Taking 2.5 kg/s of air aboard at 170 mph costs about 190 N, or about 0.012 on the drag coefficient. The simulator now includes it (both columns also count the cooling and cab air added later, [COOLING.md](COOLING.md)):

| To 170 mph from a standing start | Without it | With it |
|---|---|---|
| Down the bank | 196.6 s, 10.18 km | 203.3 s, 10.64 km |
| Flat track | 258.9 s, 14.66 km | 286.1 s, 16.66 km |
| Spare thrust at 170 mph on the level | 5 % | 3 % |

## Does a burner fit now?

There is room for one, and that is all this shows. 1.7 MW/m² is in the range one patent calls high, 1.6 MW/m² and above ([US 6,453,672](https://patents.google.com/patent/US6453672B1/en)). Each boiler still burns 6.4 times the heat of one boiler in the 2009 steam car. Only firing a casing on a test stand will show whether it burns cleanly, stays lit and spares the first tubes.

## Gas safety: what is still open

The walls, relief panels, valve unit and pipe sleeves are space and weight in the model. None of what follows is designed.

- **Controls.** Each burner needs a flame detector that shuts its gas, two shut-off valves in series with a vent between them, and a purge before lighting. All gas has to shut at an emergency stop, before the parachute is released. LPG is heavier than air, so the body needs gas detectors and ventilation low down, and the tanks a shut-off.
- **The relief panels are not sized.** BS EN 14994 ([gas explosion venting](https://knowledge.bsigroup.com/products/gas-explosion-venting-protective-systems)) and EN 12952-8 ([firing systems for water-tube boilers](https://standards.iteh.ai/catalog/standards/cen/800f0a3c-4b17-4050-b3ad-a32615c83b90/en-12952-8-2022)) are places to start. Neither was read for this study, and whether either applies to boilers this small on a vehicle is not known.
- **No strength check** of the wall or casings, and the hatches must stay attached when they open into a 170 mph airstream.
- **Above the roof** the two flues of a casing are still side by side, so unburnt gas could flash in the open air there.
- **Overhead wires.** Stoke Bank today has live overhead power lines. Flue gas, steam and a venting hatch all go upwards, so they need assessing near them, or the power off for the run.
- **Hot flue gas** at about 300 °C blows back over the tail, where the drag parachute is.
- **Air intakes** are on the sides, below the turbine exhaust. Standing still they could draw in exhaust steam or flue gas.
- **One casing failure can still take out two boilers.**

## Still not designed

Burner, ignition and controls; tubes, bends, headers and supports; casing strength; heat leaking to the batteries and pipework alongside; the fans and the roughly 10 kW of electricity they need; the vaporiser and the 51 kW of heat it needs; and the drag of the grilles and roof openings.

## To reproduce

```
python boiler_sizing.py
python steam170_cad.py
python mass_budget_calc.py
python stoke_bank_sim.py
blender -b --factory-startup --python steam170_blender.py -- --glb Steam170_PWR_assembly.glb --out renders/boiler_redraw
```

The intake drag figures are printed by `boiler_sizing.py`.
