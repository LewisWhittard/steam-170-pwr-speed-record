# Will the boilers cope? One boiler in a simulation library

**On paper, yes, now that one thing has changed.** The hard spot is the row of tube facing the flame. The superheater used to be there, with its metal at or near its temperature limit. The design now has one row of water-filled tube in front of it, as a fire screen, which leaves about 65 to 80 °C to spare at full power for the same weight.

**Nothing here has been built, fired or measured.**

**One thing has to happen fast.** If the feed water stops while the burners are lit, the tubes pass their limit within seconds, so the burners have to be out within about 3 seconds. [The figures are further down.](#what-if-the-feed-water-stops)

![Chart of the hottest tube wall for three layouts: superheater facing the flame with steam leaving there 601 °C, turned round 548 °C, a water row in front 501 °C, against a limit of about 580 °C](renders/boiler_sim/Steam170_PWR_boiler_walls.png)

*One boiler of four at full power. The wall is good for about 580 °C, judged at the middle of its thickness. The outside surface runs hotter.*

## The three layouts

Each boiler is one long tube. Cold water goes in, boils, and leaves as steam made hotter still in the last stretch, the superheater.

| Layout | What faces the flame |
|---|---|
| Steam leaves from the flame side | The superheater, where its steam is hottest. The first layout. |
| Superheater turned round | The superheater, with the steam entering there and leaving from behind. The second. |
| Water row in front | One row of boiling-water tube, with the superheater behind it. **The design now.** |

![Cut through one boiler casing: a thin row of water tube on the flame side of each of the two tube banks](renders/streamlined_casing/Steam170_PWR_boiler_section.png)

*One boiler casing cut open, cab end to the right. Blue: the two flame spaces, lined with burner. In each tube bank, from the flame side: the water row (the thin orange strip), the superheater (red), the rest of the evaporator (orange) and the economiser (yellow). The dark red line in the middle is the wall between the two boilers.*

## How hot the metal gets

The hottest spot anywhere in the boiler: the middle of the wall, on the side facing the flame or gas. From ThermoPower, with the sizing's own figure in brackets for full power.

| Layout | Full power | Half power | Quarter power |
|---|---|---|---|
| Steam leaves from the flame side | 601 °C (611) | 625 °C | 657 °C |
| Superheater turned round | 548 °C (578) | 561 °C | 584 °C |
| Water row in front | 501 °C (516) | 491 °C | 481 °C |

- **Turned round is on the limit.** At full power ThermoPower gives it about 30 °C to spare and the sizing none. At a quarter power ThermoPower has it just over.
- **It has nothing in hand against a worse flame.** By the sizing at full power it reaches 619 °C if the gas gives up its heat 25 % harder than the textbook figure, and 623 °C if the flame radiates half as much again. With the water row in front the figures are 527 and 514 °C.
- **The water row stays within the limit in every case run.** On paper it costs nothing: the same 129 m of tube a boiler, the same 1.5 t for four and the same casing. That is why it is now in the design.

## Does the library agree with the sizing?

On the water and steam, closely. These are the figures for the design, with the tube at the sizing's length before its 15 % spare.

| | Sizing | ThermoPower |
|---|---|---|
| Tube needed to make steam at 450 °C | 113 m | 113 m makes it at 453 °C |
| Gas leaving the boiler | 306 °C | 312 °C |
| Water pressure lost along the tube | 10.7 bar | 9.7 bar |

- The other two layouts agreed as well on temperature. Their water lost about 2 bar less than the sizing's figure.
- A separate step-by-step calculation of a layout without the water row, not kept here, also came to within 1 m of the sizing's tube.
- ThermoPower's metal temperatures are 10 to 30 °C lower than the sizing's. For the turned-round row the reason is that the last of the water boils away just inside it, so the steam leaves that row at 387 °C and not 415 °C.
- Cutting the tube into twice as many pieces moved the hottest figure by 5 °C.

## What the library does not check

ThermoPower follows the water and steam along the tube. It does not know what the fire does. These are still assumptions, and the answer rests on them:

- **The flame:** gas at about 1,800 °C reaching the first row, after shining 55 kW onto it (42 kW at a quarter power).
- **The hot side of a tube:** 1.3 times the average heat from the gas, plus all the flame's radiation. Heat spreading round the metal is ignored.
- **Heat from the gas to the tube and from the tube to the water:** textbook formulas. They were compared with the [`ht` library](https://github.com/CalebBell/ht):

| Heat transfer, W/m²K | Sizing | `ht` |
|---|---|---|
| Gas to the superheater, only two or three rows deep | 188 | 159 to 182 |
| Gas to the evaporator | 168 | 162 to 181 |
| Gas to the finned economiser | 447 | 441 |
| Tube to water | 19,800 | 19,100 |
| Tube to steam | 5,280 | 5,120 |
| Tube to boiling water | 10,000 | 41,000 to 65,000 |

They agree closely except in two places. For the shallow superheater `ht` reads lower, which would mean cooler metal but a little more tube. For boiling, the sizing is far on the cautious side.

## The water row's own weak point

It stays cool only while it stays wet inside. By the end of it 29 % of its water has turned to steam.

| Hot side, middle of the wall, full power | |
|---|---|
| Wet inside | 398 °C |
| Water film lost where the flow is 30 % steam | 546 °C |
| Water film lost where the flow is 10 % steam | 838 °C |

Two flow maps in the [`fluids` library](https://github.com/CalebBell/fluids) say water and steam would not settle into separate layers in these level tubes, even at a quarter power. The maps are for unheated pipes, so that is reassurance and not proof. The burner cut-off on low water flow that the study already asks for ([engineering_challenges.md](engineering_challenges.md) section 4) matters all the more with this row. How fast it has to act is worked out next.

## What if the feed water stops?

The failure that matters most: the feed pump or a valve fails and the water stops while the burners are still lit at full power. The simulation runs the design at full power, stops the feed after 5 seconds and follows it for 40 more. There are two cases. One boiler of the four loses its water while the other three hold the steam pressure. Or all four lose it at once, so the pressure falls as the turbine goes on taking steam.

![Chart of the hottest tube metal in the seconds after the feed water stops, burner left on. The worst case for the water row passes about 580 °C after 3.4 seconds when one boiler loses its water and 3.5 when all do. The superheater passes it after 9.0 and 11.4 seconds](renders/boiler_sim/Steam170_PWR_water_stops.png)

*The hottest metal, middle of the wall, on the side facing the flame or gas. One boiler of four at full power. The dotted line is the worst case for the water row: its inside dry on the flame side from the moment the water stops. The dots mark when each line passes about 580 °C. The small kinks in the solid blue line are where the flow maps change their mind about whether the wall is still wet.*

**The burners have to be out within about 3 seconds.** The trip that does it has to fit inside that time as well: noticing that the water has stopped, closing the gas valves and the flame going out. None of that is designed or timed.

Seconds after the water stops until the hottest metal first passes about 580 °C, to the nearest second except the first row:

| | One boiler loses its water | All the water stops |
|---|---|---|
| Water row, wall dry on the flame side from the start (worst case) | 3.4 | 3.5 |
| Water row, wall dries when the flow maps say it would | 15 | 26 |
| Water row, wall stays wet until the tube is nearly all steam (best case) | 22 | 26 |
| Superheater | 9 | 11 |
| Evaporator | 20 | 22 |
| Economiser | stays under | stays under |

A second tube model, described [below](#checked-with-a-second-tube-model), gives the same table to within about a second, except for the water row's flow-map line for one boiler, which it puts at 21 and not 15.

- **The water row can go first.** If its wall dries on the flame side as soon as the water stops, it heats at about 55 °C a second (404 to 459 °C in the first second), which a hand sum from the sizing's heat flux agrees with. Whether it dries that fast is not known. Its water falls from 0.9 kg to between 0.2 and 0.3 kg in 5 seconds, but the library treats the water and steam as one mixed stream and cannot say where the last of the water sits. So the worst case is the one to design to.
- **The superheater is next, whatever the row does.** It carries only steam, so once the flow falls nothing carries the heat away. Its time does not depend on the wet or dry question.
- **All the water stopping is no safer.** The pressure falls from 69 bar to 56 in 5 seconds and 29 in 20, so the water that is left stays cooler for longer. The worst case is the same, and the superheater gains only 2 seconds.
- **Read the 15 seconds as 14 to 21.** The library lets the heat taken up by the boiling tubes fall as the flow slows, and real boiling can fall off much less. A run with the boiling tubes taking heat at the full rate however slowly the water moves (`--full-boiling`) gave 8 seconds for the row in the one-boiler case, and times for the worst case, the superheater and the evaporator within half a second of the table. That run gave trouble: it finished once. Tried again, for all four boilers and then for one, it got stuck as the last of the water ran out, so the script stops it after 30 minutes and only runs it when asked. Why is set out next. The 8 seconds is the figure that was not reproduced: a second tube model puts the one-boiler line at 21 seconds and the `--full-boiling` run at 20, and a third library put it at 14 ([below](#checked-with-a-second-tube-model)).
- **Why the third run got stuck.** The fault is in the library, not in the boiler. Where the last water in a tube boils off, the library's tube model divides a small difference in steam density by a small difference in energy. The steam tables that come with OpenModelica disagree with themselves at that point by about 1 part in 10,000 (steam at 71 bar is 37.224 kg per cubic metre by one function and 37.220 by another). As the last wet pieces of the evaporator dry out, neighbouring pieces hold nearly the same energy, so the division blows that gap up to about 40 % of the steam in a piece: the model makes about 16 g of steam from nothing in a stretch of tube that holds 40 g. Flows of up to 1 kg a second then swing through the tube, the pressure falls, and the solver is forced down to steps of about a millionth of a second. Every one-boiler try that stuck, stuck at the same moment, 3.8 seconds after the water stopped. The size of the jump matches the disagreement, but the library was not changed to prove it, and this study uses it as it comes. A second tube model that uses the same steam tables, but not that division, showed no jump ([below](#checked-with-a-second-tube-model)), which fits.
- **The same jump is in the other runs.** The run that finished went through it 3.8 to 3.9 seconds after the water stopped, so its 8 seconds is not a clean number. The one-boiler run behind the table has it too, 6.7 seconds after the water stops. The solver gets through both, and afterwards about 0.09 to 0.10 kg of water (0.8 to 0.9 % of what the boiler holds) is unaccounted for. The run where all four stop has no such jump. The table's 15 seconds for the water row comes after the jump as well.

What this leaves out:

- **The heat still in the burner and casing** when the gas is cut. It keeps heating the tubes for a while, so these are the latest times the flame can be out, and the real limit is earlier.
- **Part power.** Only full power was run, and one boiler of four.
- **What 580 °C means.** It is the limit this study allows the wall in working. It is not the point at which a tube would burst, and how long the metal lasts above it is not looked at.
- **The same assumptions as before** for the flame, the hot side of the tube and the heat transfer, plus the drying of the wall. The three water-row lines of the table show how far the last one matters.

## Checked with a second tube model

Every figure above comes from one tube model, ThermoPower's, and the jump described above is a fault in it. So the three runs were repeated with the water side rebuilt from other parts: the pipes of the free Modelica Standard Library (version 4.1.0, `Modelica.Fluid.Pipes.DynamicPipe`, called the standard pipes here), with ThermoPower's boiling rule for the heat from the metal to the water written out again beside them, from the same numbers. Everything else is the same: the design, the firing, the flame, the gas side, the metal wall and the steam outlet. The model is `boiler_model_msl.mo`, and `boiler_cross_check.py` builds it and runs it beside the first one in OpenModelica, as before.

![Chart of two tube models of one boiler after the feed water stops with the burner left on. Top: the hottest tube metal of the water row, superheater and evaporator. The two models pass about 580 °C at nearly the same times, except for the water row when one boiler loses its water: 15.3 seconds in ThermoPower and 20.5 in the standard pipes. Bottom: the water each model cannot account for. ThermoPower ends 90 g short after one step 6.7 seconds after the stop when one boiler loses its water; the standard pipes stay within 0.3 g, and both models stay within 0.1 g when all four stop](renders/boiler_sim/Steam170_PWR_second_model.png)

Seconds after the water stops until the hottest metal first passes about 580 °C, to one decimal place. The ThermoPower columns are the table above.

| | One boiler: ThermoPower | One boiler: standard pipes | All four: ThermoPower | All four: standard pipes |
|---|---|---|---|---|
| Water row, wall dry on the flame side from the start (worst case) | 3.4 | 3.4 | 3.5 | 3.6 |
| Water row, wall dries when the flow maps say it would | 15.3 | 20.5 | 25.6 | 25.8 |
| Water row, wall stays wet until the tube is nearly all steam (best case) | 21.6 | 22.1 | 26.3 | 26.1 |
| Superheater | 9.0 | 9.9 | 11.4 | 12.0 |
| Evaporator | 20.3 | 20.8 | 21.5 | 22.0 |
| Economiser | stays under | stays under | stays under | stays under |

The `--full-boiling` run, one boiler:

| | ThermoPower | Standard pipes |
|---|---|---|
| Water row, wall dry on the flame side from the start (worst case) | 3.7 | 3.7 |
| Water row, wall dries when the flow maps say it would | 8.1 | 20.0 |
| Water row, wall stays wet until the tube is nearly all steam (best case) | 21.9 | 21.9 |
| Superheater | 9.4 | 10.3 |
| Evaporator | 19.9 | 20.2 |

ThermoPower's column here is from the one run of that case that finished. When the check was repeated it stuck again, 3.8 seconds after the water stopped, as it has in most tries, and was stopped at the 30-minute limit. The standard pipes' column was run again in the same check, and came out the same.

- **The main result stands.** The worst case for the water row is 3.4 to 3.7 seconds in the three runs, so the burners still have to be out within about 3 seconds. The evaporator is within half a second of ThermoPower's, and the superheater comes half a second to a second later, so ThermoPower's is the earlier time.
- **No jump.** In ThermoPower's one-boiler and `--full-boiling` runs the water in the evaporator changes by about 100 g in a single step. Afterwards 0.09 kg (one boiler) and 0.10 kg (`--full-boiling`) are unaccounted for: the water in the tubes, less the feed that went in, plus the steam that left, with the steam that briefly flows back in at the jump counted the other way. The lower left panel of the picture shows the one-boiler run. The standard pipes show no sudden change of 5 g or more in any of the three runs, and the water books close to within 0.3 g of the 11.1 kg in the tubes. The `--full-boiling` run does show a few changes of 1 to 3 g about 3.7 seconds after the water stops, which were not looked into. The standard pipes sit on the same steam tables but do not divide by that small difference, which fits the explanation above.
- **One line moves.** The water row's flow-map line is 20.5 seconds for one boiler, not 15, and 20.0 for the `--full-boiling` run, not 8. Both of the old figures come after the jump. The run where all four stop had no jump, and there the two agree to 0.2 seconds. That fits the jump having pulled the line early, but it is not proved.
- **The standard pipes' water row dries out unevenly.** The steam fraction at its outlet swings between about 0.8 and 1.0 from 8 to 14 seconds after the stop when one boiler loses its water, and between about 0.65 and 1.0 from 10 to 18 seconds when all four do. ThermoPower's reaches 1.0 at 8 seconds in the first case and climbs steadily to 1.0 at about 18 seconds in the second. The bumps in the picture's water-row lines fall in the same seconds. Why was not looked into.
- **A third library, part way.** ThermoSysPro 4.2 was tried first, for the first two cases. It is slow on this model: in the 30 minutes allowed it followed only 18 seconds after the water stopped for one boiler and 14 for all four. In that time its worst case was 3.8 seconds in both, its superheater 11.7 and 13.2 seconds, and its water row for one boiler 14 seconds. It showed no sudden change of 5 g or more. Its flow just after the water stops differs from the other two, and why was not worked out. It has no setting for the `--full-boiling` case, which is why the standard pipes were used for all three.
- **So read the water row's flow-map line as 14 to 21 seconds.** That is the spread of the three libraries, and it is the loosest line in the table. The worst case, the one to design to, is 3.4 to 3.8 seconds in all of them.
- **What this does not check.** Only the tube model changed. The steam tables, the gas side, the wall and the flame are the same, so they were not tested again, and the boiling rule is the same numbers written out again, not a second opinion on boiling. The firing was not retuned: steam leaves at 449.8 °C against 449.9 °C. The standard pipes hold 1.5 % less water at rest (11.15 kg against 11.32 kg), and the water row 9 % less (823 g against 900 g). Nothing here is measured.
- **A start-up change for the all-four case.** With the steam draw proportional to the pressure, the solver could not settle the pressure when the run began. So in that case the steam outlet takes its other form (the one used when the other three boilers hold the pressure) until the water stops, and then its own. Both forms give the same flow at the settled state, and nothing moved in the first 5 seconds.
- **Where it is.** `boiler_model_msl.mo` is the second model, and `boiler_cross_check.py` runs both and draws the picture (the command is under "To reproduce"). The third library's model is not kept here: its runs did not finish.

## Also seen

At a quarter power the gas leaves at only about 55 °C, and the feed water goes in at 20 °C, so water from the flue gas would settle on the coldest tubes. Draining it is not designed.

## Not looked at

- Other changes over time: warming up and the burner being turned up or down. The feed water stopping is covered above.
- Flow that surges or pulses along the tube. The standard pipes' water row showed some, above, and it was not looked into.
- An uneven flame, the bends, and the burning itself.

Only a boiler fired on a test stand will settle these.

## To reproduce

```
python boiler_sizing.py
python boiler_sim.py --formulas
python boiler_sim.py --thermopower THERMOPOWER_FOLDER --chart renders/boiler_sim/Steam170_PWR_boiler_walls.png
python boiler_sim.py --water-stops --thermopower THERMOPOWER_FOLDER --chart renders/boiler_sim/Steam170_PWR_water_stops.png
python boiler_cross_check.py --thermopower THERMOPOWER_FOLDER --chart renders/boiler_sim/Steam170_PWR_second_model.png
```

`THERMOPOWER_FOLDER` is the folder holding ThermoPower's `package.mo`. The last three commands need [OpenModelica](https://openmodelica.org/) (run with 1.27.1) and ThermoPower 4.0.0 from [github.com/casella/ThermoPower](https://github.com/casella/ThermoPower) (commit f8c7b21, Modelica License 2, not included here). The first of them takes about 18 minutes on a four-core laptop. `--water-stops` runs the design on its own and takes about 12 minutes. `--full-boiling` adds the optional run described above: about 7 more minutes if it finishes, and 30 if it does not. `--formulas` needs the `ht` and `iapws` Python packages, `--water-stops` needs `fluids` and `iapws`, and `--chart` needs matplotlib. The boiler model is `boiler_model.mo`. `boiler_cross_check.py` builds `boiler_model_msl.mo` as well, runs both models side by side and draws the picture in the section above; it needs the same packages as `--water-stops`, and matplotlib for `--chart`. With `--full-boiling` it took 35 minutes on an eight-core laptop: about 4 to build, the other solves ended by minute 28, and ThermoPower's version of the full-boiling case, stuck again as described above, reached its limit at minute 35. The longest of the others took 24 of the 30 minutes that `SOLVER_LIMIT` in `boiler_sim.py` allows each, so a slower laptop may need it raised. Without `--full-boiling` it ends when the last of the other solves does; that was not timed on its own.

The outputs of the feed-water-stops runs behind the tables above are kept in [results/boiler](results/README.md). `python boiler_cross_check.py --from-saved --work results/boiler` works the times out again from them, with no solver.
