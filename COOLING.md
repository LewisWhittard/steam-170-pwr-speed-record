# Cooling, and what goes in and out of the casing

A first paper estimate of the heat on one run and the air the [casing](CASING.md) has to let in and out. The run is on flat track: a standing start to 170 mph, the short timed section, then the stop. Numbers come from `python cooling_study.py`. The round figures it marks **assumed** were chosen for this estimate. The main items are drawn in the 3D model, all of them are in the weights, and the air taken aboard is in the published speeds, but only as allowances: none of it is designed or measured.

## The short version

- **No radiators and no large cooling openings.** The burners are lit for only about five minutes, so the waste heat can go into the water on its way to the boilers, or sit in the metal until the vehicle has stopped.
- **What has been added:** an oil cooler for the starting clutch and gearbox, cooled by that water; warm water to heat the LPG vaporiser; a steady stream of fresh air through the plant space and the cab; the turbine exhaust, out through the canopy; and heat shields, liners and lagging.
- **On paper the brake discs soak up one stop** by themselves, then need about half an hour to cool.
- **The floor above the discs** would reach about 60 to 80 °C with nothing added. Suggested: a thin aerogel blanket on it and fans once stopped ([options compared](#keeping-the-heat-off-the-floor)).
- **The roof behind the flues** gets too hot for ordinary carbon fibre. Heat-proof carbon and a small metal plate would fit well within the 15 kg set aside for protecting it ([the sums](#the-roof-behind-the-flues)).
- **It costs 253 kg**, end cap fixings included, which came out of the room left for growth (9.7 % down to 8.2 %; after the [safety kit](SAFETY.md), the 21.4 t ceiling and the [yaw dampers](BOGIE_HUNTING.md) since, 7.6 % is left), **and about 9 seconds**: 170 mph on flat track after 286 s instead of 277 s. Both are in the published figures.

## Where the heat goes

![Heat on one run by source: brake discs 48 MJ, drive-train losses 28 MJ, starting clutch 9.9 MJ, hot surfaces 9.0 MJ](renders/cooling/Steam170_PWR_heat.png)

*The heat that has to be dealt with on one run. Half of the drive-train losses are assumed to be in the oil-cooled boxes and half in the axle drives.*

Far more heat leaves by itself and is not in the picture: about 4.5 MW in the turbine exhaust at full power, and 2.6 kg/s of flue gas at 306 °C. The steam is not condensed, so there is no condenser to cool.

## Starting clutch and gearbox

The clutch turns 9.9 MJ into heat in the first 35 seconds, at up to 550 kW. Its 80 kg of plates alone would rise by about 250 °C ([risk register](engineering_challenges.md#3-gear-ratio-selection-and-start-up-clutch)).

The proposal is a **wet clutch**, with oil pumped through the plates, sharing its oil with the reduction gearbox. The oil passes the heat to the feed water in a small cooler between the tank and the feed pumps, where the pressure is low. Assumed: 50 kg of oil, 3 kg/s through the clutch, and a cooler that passes 120 kW across a 40 °C difference.

| One run | Hottest clutch plates | Hottest oil |
|---|---:|---:|
| Cooler working | 147 °C | 92 °C |
| Half as much oil | 154 °C | 103 °C |
| **Cooler failed** | **228 °C** | **231 °C** |

These are averages through the plates and the oil; the rubbing faces run hotter.

- The water used on the run warms by about 13 °C on average, and stays below about 50 °C.
- **That water also heats the LPG vaporiser**, through a double-walled exchanger so that a leak cannot mix gas and water. At full flow, giving it the 51 kW it needs cools the water by only about 7 °C. Water from a cold tank could then come close to freezing, so it has to start warm enough, and the gas must shut off if the water stops flowing.
- **A failed cooler is dangerous**: oil that hot near burners is a fire risk. It needs a temperature warning that ends the run.
- The oil pump needs about 2.5 kW of electricity, on top of about 10 kW for the burner fans, and the new air fans need some more. No supply is designed.

## Brakes

Eight discs take 48 MJ in a stop from 175 mph, which would raise them to about 290 °C if none of the heat escaped, or about 340 °C if the parachute failed ([risk register](engineering_challenges.md#73-brake-energy-at-175-mph)). The stop lasts a minute and a half at most, so air would carry little away during it. The skirts that box in the bogies matter more **afterwards**: with an assumed cooling rate, a disc takes about 30 minutes to fall to 100 °C in still air, or about 10 with a fan on it. These are averages through the disc. The rubbing faces run hotter, and a proper thermal model is still needed.

The weights allow 30 kg for heat protection at the floor over the bogies. What could fill it is compared below.

### Keeping the heat off the floor

Above each bogie the steel floor carries the crew at the front, and the fuel tank, vaporiser and batteries at the rear, 22 cm above the discs. With nothing added, a first estimate puts the floor above an axle at **about 60 to 80 °C** after a stop with the parachute failed. Batteries and gas tanks are better kept below about 50 °C (general knowledge), so something is worth fitting.

Real asbestos [has been banned](https://www.gov.uk/chemical-risks-to-human-health/asbestos) in Great Britain since 1999, but an insulated floor is practical with modern materials:

- **Silicate wool** (alkaline earth silicate) is the nearest thing to an asbestos blanket. A maker states that it is [not classed as a cause of cancer](https://www.alkegen.com/wp-content/uploads/2025/10/Insulfrax-RTW250-Blanket_A-5633_081125_FINAL.pdf).
- **Aerogel blanket** conducts about half as much heat ([0.028](https://www.aerogel.com/wp-content/uploads/2021/06/Pyrogel_XTF_Datasheet_English_v5.1.pdf) against [0.06 W/(m·K)](https://alkegen.com/wp-content/uploads/product_Info_north%20america/Insulfrax/Insulfrax%20T%20Blanket_A-5256_0723.pdf) at 200 °C), so it can be much thinner.
- **Refractory ceramic fibre** would also work, but is left out: [HSE guidance](https://www.hse.gov.uk/foi/internalops/ocs/200-299/267_3v2.htm) treats most of it as a cancer risk.
- A **bright metal sheet** with an air gap uses no fibre at all, and throws the radiant heat back. A train builder's [patent](https://patents.google.com/patent/CA3027770A1/en) puts a screen of metal and insulation above a bogie, against fire.

The hottest that the surface under the equipment gets, above an axle:

| Option | Warm air escapes | Warm air trapped | Worse than assumed | The same, with fans | kg |
|---|---:|---:|---:|---:|---:|
| Nothing added | 61 °C | 80 °C | 126 °C | 75 °C | 0 |
| **10 mm aerogel on top of the floor** | 42 °C | 49 °C | 67 °C | 44 °C | 33 |
| Bright sheet under the floor, 25 mm gap | 38 °C | 48 °C | 72 °C | 43 °C | 31 |
| 25 mm silicate wool under the floor | 35 °C | 40 °C | 52 °C | 36 °C | 42 |
| 10 mm aerogel under the floor | 35 °C | 41 °C | 56 °C | 37 °C | 33 |
| Sheet, gap and wool under the floor | 33 °C | 37 °C | 46 °C | 34 °C | 74 |

*Weights are for 8 m², over the four axles. The air under the floor is assumed to start near 85 °C if it escapes and 180 °C if it is trapped. "Worse than assumed" takes a floor half as thick and the air under it nearly as hot as the discs. The fans stand on the ground and go under each bogie three minutes after the stop.*

![Side view of one brake disc under the floor: a thin blanket on top of the floor, or a bright sheet under it, with a fan on the ground](renders/cooling/Steam170_PWR_floor.png)

**Suggested: the thin aerogel blanket on top of the floor, and fans once the vehicle has stopped.**

- Layers under the floor come out a few degrees cooler. But anything hung there is in the space the bogie moves in, and meets water, flying stones and gearbox oil, and an oil-soaked blanket near brakes is a fire risk.
- Everything on that part of the floor stands at least 2 cm above it, so 10 mm fits. It needs gaps round the mountings, which will carry some heat.
- At about 33 kg it is close to the 30 kg already in the weights, so no published figure changes.
- The steel floor itself then runs warmer, about 60 to 85 °C, so nothing that minds heat should be fixed under it.
- The fans also bring the discs down to 100 °C in about 10 minutes instead of 30.

This is an estimate for one spot, with several assumed figures (the script lists them), nothing counted as being in the way of the discs' heat, and no test behind it. Heating a mock-up of one axle would settle it. Nothing here is designed.

### Brake drums, after McLaren's 2025 Formula 1 car

McLaren boxed the rear brakes of its 2025 car into drums, split the incoming air into separate streams for the two sides of the disc and the caliper, and ran an extra layer of cool air round the outside to keep the heat off the wheel and tyre. That is [The Race's reading of photographs](https://the-race.com/formula-1/clues-emerging-from-clever-mclaren-brake-design), so the exact layout is not confirmed. The design was ruled legal.

![Side view of one brake disc as drawn now, with heat rising to the floor above, and inside a drum with split streams of cooling air](renders/cooling/Steam170_PWR_brake_drum.png)

**Why it suits this vehicle.** There are no tyres to protect, but the discs have worse neighbours. Each is 5 cm from an axle gearbox, and 22 cm under a floor that carries the crew at the front, and the fuel tank, vaporiser and batteries at the rear. Just after a stop the four discs of one bogie give off about 16 kW, and nothing steers it away.

| Hottest disc, stop from 175 mph | Open disc | In a drum |
|---|---:|---:|
| Parachute works | 276 °C | 257 °C (241 to 266) |
| Parachute fails | 324 °C | 296 °C (274 to 308) |

Both columns count some assumed cooling during the stop, so they are below the 286 and 338 °C used elsewhere. The figures in brackets are for drum cooling stronger or weaker than assumed.

- **The cooling gain is small**, about 20 °C, because a stop is too short for air to do much. The reason to do it is to steer the heat away from the floor.
- **One change from McLaren's design is needed.** Their intake is always open. Eight like it would add 400 N at 170 mph, more than all the thrust to spare, and flat track would top out at 169.1 mph. So ours has a shutter that opens when the brakes go on.
- **At a standstill a drum holds the heat in**, so a blower has to be plugged in once it stops. That can be equipment on the ground.
- **Catches:** the drums hide the discs and pads from inspection, reach to within about 10 cm of the rail so they must not be able to come loose, and add about 60 kg (assumed), partly on the axles.

This is an idea on the list, not part of the design. For protecting the floor alone, the blanket above is simpler. A single run does not need the drums: the discs take the stop without cooling, and half an hour to cool afterwards is acceptable. It is not designed, and is in none of the figures elsewhere in this study.

## Plant space, gas and the cab

Boilers, turbine and steam pipes give off about 31 kW (assumed lagging, with the boiler skins near 190 °C).

- **The space round them needs fresh air all the time.** Shut, the air in it could pass 100 °C, and leaked gas would collect, because LPG is heavier than air. A steady 0.5 kg/s holds the air near 70 °C and keeps a small leak, up to about 4 g/s, well short of what can burn. It would not cope with a broken pipe (the burners use 139 g/s): that needs the gas shut off.
- **In at the front and out low at the back**, past the gas equipment, so that leaked gas is carried away from the boilers and the cab. A fan behind a vent on each side blows it in, above the air brake equipment, and it leaves through louvres low down behind the LPG tanks. The fans must be safe to run near leaked gas, and drain holes in the belly pan (not drawn) would help.
- **Drawing the burners' air through the space** would cost no extra drag, but would carry leaked gas into their fans, so it is not proposed.
- **The batteries** sit at the back of the space, where the air is at its warmest on the way out, so a small fan on each side brings them outside air.
- **The carbon casing** must be kept off hot things. Common carbon-fibre resins soften somewhere around 120 to 180 °C (general knowledge; no material is chosen) and the flue gas is at 306 °C, so the flue outlets have metal liners, and the roof behind them [needs protection](#the-roof-behind-the-flues). The airflow model shows [how far back the heat reaches](WIND_AND_OPENINGS.md#the-roof-outlets-and-intakes): about 3 m behind the middle.
- **The cab** has a fire bulkhead behind it, now lagged, and its own fresh air from a fan on each side of the nose. Where that air leaves is not drawn.

## The roof behind the flues

Only part of the roof gets too hot for ordinary carbon fibre. With the [airflow model's temperatures](WIND_AND_OPENINGS.md#the-roof-outlets-and-intakes) mapped on to the skin, in still air and with the side wind from either side, the air next to it passes 120 °C over **about 3.7 m²**: two patches behind the flue slots, streaks running back to about 3.2 m behind the middle, and a spot behind the turbine exhaust. Only close behind the slots does it pass about 170 °C.

![The roof seen from above, coloured by how hot the air next to it gets, with the metal plate marked behind the flue slots, and below it the added weight of the two ways of protecting it against the 15 kg set aside](renders/cooling/Steam170_PWR_roof.png)

| Two ways to deal with it | Added weight (15 kg set aside) | Carbon behind the flues | Carbon elsewhere | Its limit |
|---|---:|---:|---:|---:|
| Blanket over ordinary carbon | 21 kg | 111 °C | 102 °C | 120 °C |
| **Heat-proof carbon, small plate** | **4 kg** | 139 °C | 169 °C at most | 204 °C |

- **Suggested: make that stretch of roof from heat-proof carbon,** with a bismaleimide resin that its maker rates for [long-term use to 204 °C](https://hexcel.com/wp-content/uploads/2025/12/HexPly_M65_us_DataSheet.pdf). It weighs about the same as ordinary carbon, but is harder to make, as it has to be cured hotter.
- **Close behind the flue slots, add a titanium plate on a 5 mm [aerogel](https://www.aerogel.com/wp-content/uploads/2021/06/Pyrogel-XTE-Datasheet-English-v4.2.pdf) pad,** about 1.1 m² running half a metre back from the slots.
- **A blanket over ordinary carbon also works on paper, but is too heavy.** It needs 10 mm behind the flues and 5 mm elsewhere, under a thin titanium sheet, over about 5.8 m². It also has less in hand: with the burners at full power for twice as long it would pass its limit (129 °C), while the heat-proof roof would not (159 °C).
- **If the temperature rises were a fifth bigger** than the model's, the heat-proof roof would reach about 198 °C, still within its rating.

These are rough sums. The air temperatures are the airflow model's upper estimates, how readily heat passes into and out of the roof is assumed, and standing still with the burners lit is not covered. No plate, panel or joint is designed; titanium and carbon grow differently with heat, so the plate must be able to slide.

## What goes in and out

| Opening | What passes | Size in the 3D model | Drag at 170 mph |
|---|---|---|---|
| Burner air, a grille each side | 2.5 kg/s | 0.46 × 0.38 m each, 6 m/s | 190 N, in the speeds |
| Flues, slots in the roof | 2.6 kg/s at 306 °C | 0.13 m² in all, 33 m/s | none counted |
| Turbine exhaust, through the canopy | 1.7 kg/s of steam at 143 °C | 0.3 × 0.3 m, 36 m/s | none counted |
| Plant-space air: in at the front, out at the back | 0.5 kg/s (assumed) | in 0.26 × 0.18 m, out 0.15 × 0.16 m, each side | 38 N, in the speeds |
| Cab fresh air, on the nose | 0.2 kg/s (assumed) | 0.24 × 0.14 m each side | 15 N, in the speeds |
| Battery air | not sized | 0.12 × 0.14 m each side | not counted |

The flues, exhaust and burner grilles have been run in the airflow model ([wind and openings](WIND_AND_OPENINGS.md)); the smaller side vents have not.

**The turbine exhaust** rises through the canopy just behind the cab. It was first drawn as a 0.2 × 0.2 m duct stopping short of the skin. At that size the steam would leave at 80 m/s and cost about 0.4 % of the turbine's power. At 0.3 × 0.3 m, as drawn now, it leaves at 36 m/s and costs about 0.1 %.

## What it adds

| Allowance (assumed weights) | kg |
|---|---:|
| Oil-to-water cooler | 25 |
| Oil pump and motor | 20 |
| Extra oil | 40 |
| Cooling pipes, valves and thermostat | 20 |
| Warm water pipes to the LPG vaporiser | 8 |
| Turbine exhaust duct | 25 |
| Plant-space air fans, inlets and outlets | 16 |
| Cab fresh air fans and ducts | 10 |
| Battery cooling fans | 4 |
| *Cooling and ventilation* | *168* |
| Heat insulation on the floor over the bogies | 30 |
| Metal liners round the flue outlets | 6 |
| Heat barrier on the roof behind the outlets | 15 |
| Lagging on the cab bulkhead | 10 |
| End cap latches and locating pins | 24 |
| **Total** | **253** |

The weight came out of the room left for growth, with the ceiling, then 20.5 t, unchanged: the allowance went from 1,809 kg (9.7 %) to 1,550 kg (8.2 %), and the ballast plug from 39 to 45 kg. The pumps moved 0.34 m back to keep the balance. The [safety kit](SAFETY.md) has since moved them again and raised the ceiling to 21.4 t ([mass budget](mass_budget.md)).

The plant-space and cab air make 53 N of drag together, which takes the thrust to spare at 170 mph on flat track from 349 N to 296 N.

| Time and distance to 170 mph | Without that air | As published |
|---|---|---|
| Flat track | 277.0 s, 15.98 km | 286.1 s, 16.66 km |
| Down the bank | 201.3 s, 10.50 km | 203.3 s, 10.64 km |

## Future improvement, not counted

If the flues and the turbine exhaust pointed backwards instead of up, their jets would push the vehicle along, by about 150 N before losses in the bends. That is most of what taking in the burners' air costs. More hot gas would then reach the tail, where the parachute is.

## Not done

- Everything added is an allowance. No cooler, pump, fan, duct, liner, shield or latch is chosen or designed, and the water pipes to the vaporiser, the wiring and the drain holes are not drawn.
- At speed the airflow model found no flue gas or steam getting into the burners' intakes. Standing still they could draw it back in; that has not been studied. The jets also rise towards any overhead wires.
- The plant-space temperature is one rough figure for the whole space.
- The floor above each bogie has only a one-spot estimate, with assumed air temperatures under it. Nothing is tested, and no blanket is chosen.
- The cooler adds resistance on the feed pumps' inlet, and whether the pumps can take that is not checked.
- Warm-up, waiting with the boilers lit, hot weather, a quick second run, and heat soaking into the casing after shutdown are not covered.
- The roof sums rest on assumed figures for how heat passes in and out. No plate, panel or joint is designed.

## To reproduce

```
python cooling_study.py --chart renders/cooling/Steam170_PWR_heat.png --drum-picture renders/cooling/Steam170_PWR_brake_drum.png --floor-picture renders/cooling/Steam170_PWR_floor.png
python roof_study.py --still RUN_still --yaw RUN_yaw --picture renders/cooling/Steam170_PWR_roof.png
```

The roof figures need the two airflow runs made as in [wind and openings](WIND_AND_OPENINGS.md#to-reproduce).

It needs Python 3.10 or later with numpy and scipy, and matplotlib for the pictures.
