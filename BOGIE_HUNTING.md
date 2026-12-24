# Will the wheels weave? A first estimate of bogie hunting

Past a certain speed a bogie can start weaving from side to side, each swing feeding the next, until the flanges hammer the rails. It is called hunting, and it is [the first risk on the register](engineering_challenges.md#1-high-speed-bogie-hunting-at-54-t-axle-load-and-22-m-wheelbase). This is a first look, on paper, at the speed where it would start on the current design (21.4 t). Numbers come from `python hunting_study.py`. It is not a design, and nobody qualified has looked at it.

## Short answer

- **It turns on springs and dampers nobody has chosen yet.** In the model the same vehicle can weave at 125 mph, or not at all below 215 mph.
- **Stiff axle springs and no yaw dampers:** weaving starts at 135 to 150 mph, inside the speed range, however worn the wheels are.
- **Soft axle springs and a yaw damper down each side of each bogie:** no weaving below 215 mph, from new wheels to badly worn ones, on dry rail. The top speed is 175 mph.
- **The dampers fit, on paper.** They are now [in the 3D model](#the-dampers-in-the-3d-model), one under each side frame, and stay clear with the bogie turned for a tight curve.
- **So it looks like something the design can deal with, not a dead end.** That is not shown. A model this simple tends to be hopeful, and the risk stays high until a full model and a roller rig agree.

![Speed at which weaving starts against wheel wear for three sets of springs and dampers: stiff springs with no yaw dampers weave below the 175 mph top speed at every wear, stiff springs with dampers do so on new wheels, and soft springs with dampers stay above it](renders/bogie/Steam170_PWR_hunting.png)

Speed at which weaving starts, in mph, on dry rail. Bold is inside the vehicle's speed range. The search stops at 357 mph.

| Wheel conicity | 0.05 | 0.10 | 0.20 | 0.30 | 0.40 |
|---|---|---|---|---|---|
| Soft axle springs, yaw dampers | over 357 | over 357 | 346 | 270 | 219 |
| Stiff axle springs, yaw dampers | **124** | **151** | over 357 | 328 | 275 |
| Stiff axle springs, no yaw dampers | **142** | **147** | **147** | **141** | **135** |

Conicity is how hard the tread steers a wheelset back towards the middle: low on a new, nearly flat tread, high on a worn one.

## How it was worked out

- Both bogies and the body, moving sideways and turning, with the body also rolling on its springs (15 degrees of freedom). Speed by speed, the model asks whether any sideways motion grows by itself.
- The rail's grip on the wheels comes from standard contact theory (Hertz's contact patch, about 9 by 7 mm, and Kalker's linear creep forces).
- The wheel size, wheelbase and weights are the design's: 805 kg for each wheelset with what rides on it, 1,570 kg for each bogie frame, 15,040 kg of body. How the listed bogie weight splits into those two is assumed.
- All the springs, dampers and turning inertias are **assumed**.
- The springs must also let a bogie swivel on a curve, or its wheel can climb the rail. Resistance to swivelling is kept under 0.62 MN m/rad: the usual "X factor" limit of 0.1, taken on a 150 m curve (an assumed radius). The formula and limit are from secondary sources; a [draft British standard](https://consultations.rssb.co.uk/_entity/sharepointdocumentlocation/4805ac87-97fd-ee11-a1fe-000d3a686242/2ab10dab-d681-4911-b881-cc99413f07b6?file=05.+GMRT2141.pdf) names the check but leaves the figures to a European one, which was not read.
- The model reproduces two textbook results: the exact critical speed of a single wheelset on springs, and the weaving wavelength of a very stiff bogie.

The values of the first set. The other two change only the axle springs, and then also take the yaw dampers off.

| | Used |
|---|---|
| Axle springs along the track, at each axlebox | 4 MN/m (stiff: 15) |
| Axle springs across the track, at each axlebox | 2 MN/m (stiff: 8) |
| Body springs across the track, per bogie | 0.35 MN/m |
| Damping across the track, per bogie | 80 kN s/m |
| Resistance to swivelling, per bogie | 0.40 MN m/rad |
| Yaw dampers, two per bogie | 340 kN s/m each, in mountings of 9 MN/m, 0.94 m either side of the centre line |

## How far to trust it

The soft set with one thing changed at a time (speed at which weaving starts, mph):

| Wheel conicity | 0.05 | 0.10 | 0.20 | 0.30 | 0.40 |
|---|---|---|---|---|---|
| As set, dry rail | over 357 | over 357 | 346 | 270 | 219 |
| Rail grip halved (damp or greasy) | **122** | **144** | over 357 | over 357 | 283 |
| Wheelsets a quarter heavier | over 357 | over 357 | 317 | 246 | 203 |
| Bogie frames a quarter heavier | over 357 | over 357 | 342 | 264 | 214 |
| Yaw damper mountings half as stiff | over 357 | over 357 | 308 | 226 | 185 |
| One yaw damper failed on each bogie | over 357 | over 357 | 319 | 231 | 187 |

- **Getting the values a bit wrong does not break it.** With every spring, damper and bogie weight out by up to a quarter at once, 98 % of 200 trials still had no weaving below 193 mph (a tenth above top speed) on dry rail up to conicity 0.3.
- **Getting them right by luck is unlikely.** Of sets of springs and dampers picked at random, 158 of 2,000 with yaw dampers cleared that mark, and none of 2,000 without.
- **One weak spot:** nearly flat treads on a damp rail bring on a slow sway of body and bogies from about 120 mph. Test rules treat dry rail as the harsh case for hunting (appendix A of the same draft standard), so this may be the simple model's own doing. A full model has to settle it.

## What it leaves out

- **Flange contact and the other non-linear effects.** A real bogie can start weaving below the speed a linear model gives, sometimes far below. This is the biggest gap.
- Rough track, curves, up and down motion, the body flexing, and drive and brake forces.
- The sideways push of a side wind. Side wind and lift also take weight off the wheels, and so some of their grip: taking up to 30 % off every wheel does not bring weaving any lower in this model ([LIFT.md](LIFT.md)).
- Real wheel and rail shapes: conicity here is a single number.

## The dampers in the 3D model

![One bogie from the side, without the body or skirts: the yaw damper, in purple, lies under the side frame between the wheels, from a bracket hanging from the floor to a lug on the frame](renders/bogie/Steam170_PWR_bogie.png)

*The front bogie from the side with the body and skirts taken away. The purple yaw damper runs from a grey bracket hanging from the floor to a lug on the black side frame. The red blocks are the derailment guides.*

- **Where:** one under each side frame, between the wheels, drawn 12 cm across, the fattest of [one maker's types](https://www.dellnerdampers.se/products/rail/dampers/bogie-dampers/) for the job. Its length, 75 cm between its ends, is assumed.
- **Not beside the frame,** where yaw dampers often sit: on the 80 m curve the [skirts are checked on](CASING.md#fit-checks), only about 7 cm is free there.
- **Checked** by `python steam170_cad.py --skip-build`, with each bogie turned for that curve, swayed 4 cm either way and the body 3.8 cm up or down (as far as the floor can drop before it meets a wheel flange). The sway is assumed.

| Gap | Least found | Needed |
|---|---|---|
| Bracket to the moving bogie | 27 mm | 20 mm |
| Damper to what is round it | 23 mm | 20 mm |
| Damper or bracket to the skirts | 20 mm | 20 mm |

- **The damper moves in and out** by 36 mm either way on that curve.
- **The tight part is the bracket.** It comes down between the side frame and the skirt, where there is room for a leg only 5.5 cm thick. Apart from the skirts, it is the only part of the body let into the space kept for the bogies.
- **Weight:** about 180 kg for the four with their brackets (a judgement), taken from the room left for growth, which goes from 8.6 % to 7.6 %. The vehicle stays at 21.4 t.
- **Not done:** no damper is chosen, and the bracket and lug are plain boxes. A bracket that gives under load would blunt the damper, so how stiff it can be made has to be worked out.

## What it asks of the design

1. **Soft axle springs,** about 4 MN/m along and 2 MN/m across at each axlebox.
2. **Two yaw dampers on each bogie,** about 340 kN s/m each, in mountings of at least 9 MN/m, under the side frames as [drawn](#the-dampers-in-the-3d-model).
3. **Wheels turned to a moderate conicity,** about 0.2, not a very flat tread, and re-turned before they wear far. Dry rail only.
4. **Keep the automatic stop** ([SAFETY.md](SAFETY.md)): it is the backstop if the model is wrong.
5. **Next:** a full model with real wheel and rail shapes and the non-linear parts, then the roller rig. The [rig at Huddersfield](https://research.hud.ac.uk/institutes-centres/irr/harold/) stops at 124 mph, so the top end needs a faster one.
