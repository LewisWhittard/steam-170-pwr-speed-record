# Streamlined casing: the body of the design

The earlier body left the bogies, the underframe and the buffers in the airstream. The casing wraps them in a smooth shell and puts removable end caps over the buffers and draw hooks. **It is now the body of the design**: [steam170_cad.py](steam170_cad.py) builds it, the front page shows it, and the earlier wedge-nose shell is kept only for comparison. The drag target is a coefficient (Cd) of **0.52**, the project's existing one. The casing was drawn to reach it, with **0.30** as the stretch.

**It is a shape, not a finished design.** No panel, fixing, cooling duct or inspection door has been designed or strength-checked. The airflow figures come from a coarse computer model, run for comparing shapes, not a wind-tunnel measurement, and **the speeds on the front page take no credit for the casing doing better than 0.52.**

![The casing with its end caps on, from the front quarter](renders/casing/Steam170_PWR_casing_covered_hero.png)

## The short version

- **The airflow model puts the casing at Cd 0.28** on both of its meshes (drag area 1.24 m²), against **0.64 and 0.56** for the earlier body. That clears the 0.52 target on paper with room to spare, and meets the 0.30 stretch too, but by less than the model's own uncertainty, so read it as "about 0.3".
- **Nearly all of the saving comes from shutting in the underside.** Bogies and underframe account for 1.6 to 1.7 m² of the earlier body's 2.5 to 2.9 m² of drag; under the casing they come to about 0.25 m². The body above is barely changed.
- **Covers beat leaving the buffers showing by about 15 %, but only when the caps are long enough.** A first pair of caps stopping 0.4 m past the buffers gained nothing (1.47 m² against 1.46, and worse on the second mesh): their blunt ends cost as much as the buffers they hid. Caps reaching 1.0 m past at the front and 1.2 m at the back did the job.
- **The rules do not appear to forbid covers.** More below, and it needs a real approver's view.
- **The weight is not free.** The extra skin is about 290 to 720 kg (503 kg is carried). The water is sized for Cd 0.52, so the full 1,200 kg stays and the casing's lower drag is upside, not counted. The weight is paid for by raising the weight ceiling from 20 t to 20.5 t, which kept the growth allowance at 9.7 % of the calculated mass (holding 20 t would have cut it to 7 %); the [cooling kit](COOLING.md) added since took it to 8.2 %. The [safety kit](SAFETY.md) then raised the ceiling again, to 21.4 t, with an 8.6 % allowance; the [yaw dampers](BOGIE_HUNTING.md) added since leave 7.6 % and a 47 kg ballast plug. The pumps moved 0.91 m forward to rebalance the tail's extra weight (and later back again, for the cooling and safety kits), and the parachute canister went into the rear cap. See [Weight and water](#weight-and-water).

## The three shapes

| | Earlier body | Casing, buffers showing | Casing, buffers covered (**the design**) |
|---|---|---|---|
| What it is | The body before the casing, with its short skirts | Smooth casing to the buffer faces, notched so each buffer can still push in | The same casing with a removable cap over each end |
| Length | 10.70 m over buffers | 10.70 m over buffers | 12.90 m with caps on, 10.70 m over buffers with them off |
| Frontal area | 4.19 m² | 4.27 m² | 4.27 m² |
| Skin area | 42 m² | 68 m² | 78 m² |
| Weight added (8 to 20 kg/m², a judgement) | none | 210 to 520 kg | 290 to 720 kg |
| Rail first seen ahead of the nose | 6.7 m | 6.1 m | 5.1 m (from the cap's tip) |

The casing runs the full width (2.28 m), closes the underside beyond the bogies, and has a skirt down each side and a belly pan between the bogies. The cockpit canopy is blended into the roof as a smooth fairing; its roof openings are the same as before, and the turbine exhaust comes out through the canopy ramp. Small vents on the sides take air to and from the plant space, cab and battery ([COOLING.md](COOLING.md#what-goes-in-and-out)).

![Side view of the earlier body, with the bogies, wheels and underframe in the open](renders/casing/Steam170_PWR_current_side.png)

*The earlier body from the side, for comparison: the bogies, wheels and underframe stand clear of the body.*

![Side view of the casing with the end caps on](renders/casing/Steam170_PWR_casing_covered_side.png)

*Side view with the end caps on (the grey ends). The skirts hide the bogies and the upper part of each wheel.*

### What is under the caps

There is a cap at each end, front and rear, and they fit alike. Each stays at full width until it is past the buffer heads, then closes gently over the extra length. With a cap off, that end is an ordinary buffer beam with its two buffers, the draw hook and a clear approach for a person coupling up. The rear cap also holds the drag parachute (see the open items).

| Caps on | Caps off |
|---|---|
| ![Nose with its cap on](renders/casing/Steam170_PWR_casing_covered_nose.png) | ![Nose with its cap off: the buffer beam, two buffers and the draw hook](renders/casing/Steam170_PWR_casing_covered_nose_open.png) |

For comparison, on the left below, is the alternative of leaving the buffers showing, with the casing notched around them. On the right is the rear cap.

| Casing, buffers showing | Rear, caps on |
|---|---|
| ![Casing with the buffers showing in notches](renders/casing/Steam170_PWR_casing_nose.png) | ![Rear of the casing with its cap on](renders/casing/Steam170_PWR_casing_covered_rear.png) |

## What the airflow model says

![Drag area by group of parts, against the two targets](renders/casing/Steam170_PWR_casing_drag.png)

Whole-vehicle drag area (Cd × area, m²) at 170 mph in still air. Cd is that divided by 4.45 m², the reference area the simulator uses.

| | Main mesh | | Second mesh | |
|---|---:|---:|---:|---:|
| | Drag area | Cd | Drag area | Cd |
| Earlier body | 2.86 m² | 0.64 | 2.50 m² | 0.56 |
| Casing, buffers showing | 1.46 m² | 0.33 | 1.45 m² | 0.32 |
| Casing, buffers covered | 1.24 m² | 0.28 | 1.24 m² | 0.28 |
| *Target: minimum* | *2.31 m²* | *0.52* | | |
| *Target: ideal* | *1.34 m²* | *0.30* | | |

The two casings agree between meshes to within 1 %. The earlier body moved by 13 % (and the first, short covers by 10 %, the other way), so not every figure here is equally firm. Two meshes agreeing is not a mesh-convergence study, and it says nothing about the model's own assumptions (see the end of this page).

By group of parts, whole vehicle, main mesh:

| m² | Body and canopy | Skirts and pans | Underframe | Bogies and wheels | Buffers | Total |
|---|---:|---:|---:|---:|---:|---:|
| Earlier body | 0.95 | 0.03 | 0.69 | 1.04 | 0.16 | 2.86 |
| Casing, buffers showing | 0.99 | 0.05 | 0.05 | 0.15 | 0.22 | 1.46 |
| Casing, buffers covered | 0.94 | 0.07 | 0.08 | 0.17 | none | 1.24 |

Three things stand out:

1. **The underside is the big win.** The exposed wheels, bogies and underframe cost 1.6 to 1.7 m². Skirts and a belly pan cut that to about 0.25 m². This is most of the saving, and it does not depend on any clever nose shape. The cost is that the bogies are now boxed in: see the open items.
2. **The buffers cost 0.22 m² when they stand out of the casing**, about Cd 0.05 (0.04 on the earlier body). That is at the top of, or just above, the +0.03 to +0.04 estimated in [engineering_challenges.md](engineering_challenges.md) 7.1, and it is why covering them is worth the trouble.
3. **The ends matter more than they look.** A cap that only just covers the buffers is blunt, and the air cannot follow it round. The body's drag rose from 0.99 to 1.19 m² with the short caps, cancelling the buffer saving. A split of the final iteration's surface pressure put the extra drag at the tips of the caps. The long caps brought the body back to 0.94 m².

![Air speed in a slice down the middle of the vehicle](renders/casing/Steam170_PWR_casing_flow.png)

*Slice down the middle, vehicle travelling to the right. Blue is air being dragged along with the vehicle; red is air squeezed faster than the vehicle. The earlier body leaves a long, deep wake. The casing's is much shorter. The dashed line marks the side covers, which stand at the sides, in front of this slice; the small squares under the body are the axles.*

A matching slice through the wheels is in `renders/casing/Steam170_PWR_casing_flow_wheels.png`.

The biggest single patch of drag left is the sloping front of the roof and the windscreen, ahead of the buffer beam, and the air separates behind the canopy's front edge (the dark patch above the roof in the slice). A rounder brow might gain more, but it would change the view out and the cockpit, so it is noted as a future improvement.

The model also reports lift as a by-product, with the same caveats: about 190 to 220 kgf upward on the covered casing at 170 mph (about 1 % of its weight), against about 730 to 740 kgf on the earlier body. That is in still air: with a 46 mph [side wind](WIND_AND_OPENINGS.md#crosswind) it rose to about 2.2 t, 10 % of the weight.

## What it does to the speed figures

The drag areas above go into the simulator unchanged. The published column is the design basis (Cd 0.52). The casing columns are what the airflow model's figure would give if it holds up, which is upside and is not counted. The vehicle is at its 21.4 t ceiling, which carries the weight of the casing and the safety kit (see [Weight and water](#weight-and-water)); the last column adds the heavy end of the weight estimate (20 kg/m² in place of the 14 carried) on top of that instead.

| From a standing start | Published (Cd 0.52, 21.4 t) | Earlier body as measured (Cd 0.64) | Casing, buffers covered (Cd 0.28, 21.4 t) | Casing, buffers covered (Cd 0.28, 21.6 t) |
|---|---|---|---|---|
| 126 mph, down the bank | 90.8 s, 2.87 km | 94.3 s, 3.04 km | 85.1 s, 2.62 km | 86.0 s, 2.64 km |
| 170 mph, down the bank | 203.3 s, 10.64 km | not reached (peaks at 167 mph) | 144.4 s, 6.61 km | 145.8 s, 6.67 km |
| 170 mph, flat track | 286.1 s, 16.66 km | not reached (peaks at 162 mph) | 155.5 s, 7.36 km | 157.2 s, 7.44 km |
| Spare thrust at 170 mph on the level | 3 % | none (short by 14 %) | 67 % | 67 % |
| Stop from 175 mph, dry rail, with parachute | 3.04 km | 3.04 km | 3.06 km | 3.07 km |

Two cautions on the middle column. On the second mesh the earlier body measured 0.56 and just reached 170 mph down the bank (235 s, 13.0 km) but not on the flat, so call it borderline. And both figures are worse than the 0.52 the published numbers assume.

**If the airflow figure holds, how fast?** If the casing really is as slippery as the airflow model says (0.28), the level run-up that reaches 170 mph would reach about 193 mph (184 if that figure is 30 % too kind). With no limit on track it would settle at about 199 mph (188). That is upside, not a claim: the design is governed at 175 mph, and the turbine, brakes and bogies would all need looking at again to go faster. At 193 mph the turbine would turn at about 31,000 rpm, where the planned stress check is at 28,000. The stop with the parachute would take 3.55 km, against 3.04 km from 175 mph. And the margin in the [weaving estimate](BOGIE_HUNTING.md), which kept clear of weaving up to 193 mph in 98 % of trials, would be used up. Carrying less water would change these speeds by under 1 mph between 1,200 kg and 500 kg: the drag decides them. From `casing_water.py` section 7.

## Weight and water

**Decision:** the water is sized for the old target of Cd 0.52, as the published design's was, so the full 1,200 kg stays. Whatever the casing gains on 0.52 is upside and is not counted. The casing's weight is paid for by raising the weight ceiling from 20 t to 20.5 t instead (it is 21.4 t now, with the safety kit).

The casing adds 35.9 m² of skin. At 8 to 20 kg/m² (a judgement, not a calculation) that is **290 to 720 kg**. The mass budget carries the middle of the range, 14 kg/m² or about 500 kg. For comparison, the earlier shell is carried at about 21 kg/m² (900 kg over 42 m², canopy included).

**Why the water is not cut.** The casing does cut the steam a run needs, so on its measured drag it could carry less water (the tables below). But that drag is an unchecked estimate and [could be well out](#how-wrong-could-the-drag-be), and water sized on it would be the first thing to run short if it is wrong. Sized for 0.52, the margin is the published design's and does not depend on the airflow model being right.

Feedwater used from a standing start (21.4 t, 175 mph governor). The timed section is the 402 m after reaching 170 mph, as in the published figures:

| Drag | Track | To 170 mph | Plus the 402 m timed section | Whole 13 mile run, steam never shut off |
|---|---|---:|---:|---:|
| Casing as measured (Cd 0.28) | down the bank | 245 kg | 254 kg | 439 kg |
| | flat | 264 kg | 273 kg | 485 kg |
| 30 % worse (Cd 0.36) | down the bank | 266 kg | 275 kg | 498 kg |
| | flat | 294 kg | 303 kg | 542 kg |
| Old target (Cd 0.52) | down the bank | 346 kg | 355 kg | 598 kg |
| | flat | 486 kg | 496 kg | 626 kg |

The run that has to be covered is 170 mph plus the timed section on flat track, the harder case. At the old target it uses 496 kg, so **1,200 kg is a margin of 2.4 times.** As measured it uses 273 kg, 45 % less, which is why the casing could carry less. [casing_water.py](casing_water.py) reproduces the published 346, 486 and 598 kg at Cd 0.52 and 21.4 t.

For reference, what less water would give. Margin is the water carried divided by what that run would use on flat track:

| Water carried | Weight freed | Margin, casing as measured | Margin, 30 % worse | Margin, old target (Cd 0.52) |
|---:|---:|---:|---:|---:|
| **1,200 kg (kept)** | none | 4.4 times | 4.0 times | **2.4 times** |
| 900 kg | 300 kg | 3.3 times | 3.0 times | 1.8 times |
| 700 kg | 500 kg | 2.6 times | 2.3 times | 1.4 times |
| 500 kg | 700 kg | 1.8 times | 1.6 times | 1.0 times |

The margin is for the record run, not the whole bank. After the timed section the driver would shut off steam and brake, and the stop uses the discs and the parachute, not steam. A run that kept steam on to the end of the 13 mile bank would use 600 to 630 kg at the old target, which 1,200 kg covers 1.9 to 2.0 times.

**Where the weight went.** With the water kept, the skin adds to the calculated mass and takes room from under the ceiling. Before the casing, the ceiling was 20 t and the mass budget had 1,851 kg of room under it (10.2 % of the calculated mass: 1,815 kg of growth allowance and 36 kg of ballast):

| Skin | Added weight | Room left under 20 t | Room left under 20.5 t | Or, keeping the 10 % allowance, vehicle mass |
|---|---:|---:|---:|---:|
| 8 kg/m² | 287 kg | 1,564 kg (8.5 %) | 2,064 kg (11.2 %) | 20,280 kg |
| **14 kg/m² (carried)** | **503 kg** | 1,348 kg (7.2 %) | **1,848 kg (9.9 %)** | **20,517 kg** |
| 20 kg/m² | 718 kg | 1,133 kg (6.0 %) | 1,633 kg (8.7 %) | 20,754 kg |

Taken here: **the ceiling is raised to 20.5 t.** That kept the growth allowance at 9.7 % (1,809 kg, with a 39 kg ballast plug) and the room under the ceiling at 1,848 kg, close to the 1,851 kg it was before the casing. The cooling kit and end cap fixings added since ([COOLING.md](COOLING.md)) then took 253 kg of that room. The [safety kit](SAFETY.md) added 760 kg after that, and the ceiling was raised again, to 21.4 t: the room was then 1,735 kg (8.8 %). The [yaw dampers](BOGIE_HUNTING.md) have since taken 180 kg of it, leaving 1,555 kg (7.8 %): a 7.6 % allowance and a 47 kg plug. Holding 20 t at the casing would have cut the allowance to 7 % (1,306 kg, with 42 kg of ballast), so that about 1,350 kg of further growth would have broken the ceiling where 1,850 kg would have before. The price of the extra 1.4 t is speed, at Cd 0.52: 170 mph on flat track in 286.1 s instead of 257.7 s, and 203.3 s instead of 190.6 s down the bank, with 3 % spare thrust where it would be 4 %, and 486 kg of water where it would be 438. Every speed and water figure in this repository is for 21.4 t, with the simulator's rolling resistance scaled up with the weight.

**How the mass budget absorbs it.** [mass_budget.md](mass_budget.md) now carries the casing as one item of 1,403 kg (the earlier shell's 900 kg plus 14 kg/m² on the 35.9 m² added) at the skin's own centroid, x -0.112 m and z 1.101 m, which assumes an even weight per m². The earlier shell was carried at x +0.100 m, z 1.300 m, a judgement. With the skin's centre 212 mm further aft and the parachute canister (20 kg) moved into the rear cap, the longitudinal centre of gravity was about 14.8 mm aft of zero, against a limit of 1.5 mm. Moving the boilers forward would have fixed it, but their casings would touch the clutch box, so the pumps (300 kg, one allowance with no pipework drawn) moved 0.91 m forward instead. That put the centre of gravity at -0.24 mm. The cooling kit was later balanced by moving the pumps 0.34 m back, and the [safety kit](SAFETY.md) by moving them another 1.04 m back along with other equipment; it is now -0.52 mm, with about 10,700 kg on each bogie. A heavy canopy, nose or end-cap structure would move it again.

What would give more room: a lighter skin (each 1 kg/m² is 36 kg), or less fuel (130 kg of Bio-LPG is 3.2 times what the run uses at Cd 0.52; 90 kg would still be 2.2 times and frees 40 kg).

Not covered by these figures:

- The simulator's steam flow (1.70 kg/s at full power, 895 kW at the turbine shaft) is a specification figure. No turbine test or independent steam calculation backs it.
- Warm-up venting, unusable water left in the tank and water lost through the relief valves are not modelled.
- A flash boiler can overheat if its feed stops with the burners lit, so the boiler trips in the safety allowances ([CAB_VARIANT.md](CAB_VARIANT.md)) would need a low-feedwater trip that shuts the gas.
- The skin weight is a judgement. At the heavy end (20 kg/m²) the room under 21.4 t falls from 8.8 % to 7.6 %.
- Nothing here has been checked by a rail or boiler engineer.

## Buffers and covers: what the rules say

[SPECIFICATION.md](SPECIFICATION.md) asks for UK oval buffers, a screw coupling and brake pipes at both ends, so every shape here keeps them. These are the rules as read from the GB technical notice for locomotives and passenger rolling stock, Issue 2, May 2025 ([source](https://assets.publishing.service.gov.uk/media/681488175966d01801999ec5/ntsn-rolling-stock-locomotive-and-passenger-issue-2-May-2025.pdf)). **The author is not a rail engineer and this reading has not been checked by one.**

- Side buffers are not compulsory as such. A unit with no coupling at an end must have a device that allows a rescue coupling (clause 4.2.2.2.3).
- A broken-down unit must be able to be hauled or pushed by an ordinary recovery locomotive with buffers and a screw coupling, either directly or through a rescue adaptor that the vehicle carries (clause 4.2.2.2.4). Fitting that adaptor needs 395 mm of free space above the centre line of the hook.
- Fixed formations designed for 250 km/h or more (170 mph is 274 km/h) are to have a central automatic coupler. Whether that reaches a one-off record vehicle is unknown.
- The notice says nothing about covers, fairings or removable buffers.

So the covers are the option closest to our own specification: the buffers and hooks stay fitted, the caps come off for coupling or rescue, and the 395 mm space is there once the cap is off. Detaching the buffers instead is not clearly forbidden if a rescue coupling stays possible, but it moves further from the specification and makes a rescue harder. Detaching the draw hooks would gain nothing, as they sit behind the nose in any case.

## Fit checks

Geometric only, on the covered casing. All pass, and `python steam170_cad.py` runs them with its other checks.

| Check | Result |
|---|---|
| Equipment that the main CAD keeps inside the body | all inside, tightest side gap to the wall 20 mm |
| Buffers and draw hooks inside the end caps | 0.0 litres left outside |
| Drag parachute canister | inside the rear cap (x -6.55 to -6.31 m, z 0.67 to 0.93 m; the cap's tail face is only 0.45 m high), with its door drawn |
| Bogie swing against the skirts | 22.7 mm to spare on an 80 m curve (4 cm of side play assumed) |
| Bogie to the closed ends | 65 mm |
| Yaw dampers and their brackets, each bogie turned for the same curve | brackets 27 mm clear of the bogie, dampers 23 mm clear of what is round them, both at least 20 mm inside the skirts ([the dampers](BOGIE_HUNTING.md#the-dampers-in-the-3d-model)) |
| Roof openings under the canopy fairing | none covered; the turbine exhaust comes out through it, its mouth within 29 mm of the skin |
| Mass item against the geometry | 1,403 kg = 900 kg + 14 kg/m² on 35.9 m²; its centre of gravity within 5 mm of the skin's centroid |

## Open items

- **End caps:** latches and locating pins are only a weight allowance (24 kg), with a first estimate of the load on them ([wind and openings](WIND_AND_OPENINGS.md#end-cap-fixings)); no latch, hinge or release has been designed. A cap that comes loose at 170 mph is a hazard, so the fixings need large margins. The caps are light fairings, not crash structure. The front one now also covers the [crush nose](REAR_CAB.md#the-crush-nose-instead), which is meant to bolt to the frame by its own mounting. The caps must not ride up or block the anti-climbers and crush zones behind them.
- **Parachute:** the canister (20 kg) sits low in the rear cap, behind a flush door on the tail face, so taking that cap off takes the parachute with it. Its strop has to be anchored to the frame, not the cap, and the canister may need to be its own pod. The release, the strop's path out of the cap and the door are not designed.
- **Coupling kit:** air pipes, lamps and buffer handrails are not drawn on any version. The 395 mm hook space is respected only with the cap off.
- **Bogies and discs:** boxed in by the skirts. The heat of one stop and rough cool-down times are in [COOLING.md](COOLING.md#brakes), but there is no thermal model of the discs and no study of the air behind the skirts.
- **Access:** no inspection doors for the skirts, belly pan or bogies.
- **Gas:** LPG can pool on the belly pan, so it needs drains and a gas-tightness view. A steady flow of air through the plant space is drawn as fans and vents ([COOLING.md](COOLING.md#plant-space-gas-and-the-cab)); the drains are not drawn.
- **Exhaust:** the turbine exhaust is drawn leaving through the canopy ramp, as a bare 0.3 m square duct. Where its steam and the flue gas go is in [wind and openings](WIND_AND_OPENINGS.md#the-roof-outlets-and-intakes).
- **Gauge and strength:** no gauge, end-throw or structural checks. The caps lengthen the vehicle by 2.2 m.
- **Weight:** the skin weight is a judgement (14 kg/m² carried, 8 to 20 possible). It is in the mass budget, at the skin's centroid on an even-weight assumption. The ceiling was raised from 20 t to 20.5 t to carry it, as worked out in [Weight and water](#weight-and-water), and is 21.4 t now with the safety kit; a heavier skin shrinks the room under it.
- **Balance:** the pumps moved 0.91 m forward to cancel the tail-heavy skin, later 0.34 m back to balance the cooling kit, and 1.04 m further back for the safety kit. That is a balance choice, with no pipework drawn. If the real pump and pipe layout cannot go there, something else has to move.
- **Standards:** only part of the main-line rules has been read.
- **Airflow:** the figures on this page are for zero crosswind and closed openings, at one speed, on a coarse mesh, with no measurement of this shape. The openings and one crosswind angle were run later ([wind and openings](WIND_AND_OPENINGS.md)). The set-up has been tried on [one test shape](#checked-against-a-standard-test-shape) only.

## How far to trust the airflow figures

**Executed:** the geometry build and its fit checks; the airflow runs of all three shapes on two meshes (plus both meshes for the short covers); four runs of a standard test shape through the same set-up; the charts and pictures; the speed and water figures through [stoke_bank_sim.py](stoke_bank_sim.py), run by [casing_water.py](casing_water.py). **Not done:** any wind-tunnel or track test of this vehicle, a finer mesh, or a check by a rail or aerodynamics engineer. The open outlets and one crosswind angle are a separate, later set of runs ([wind and openings](WIND_AND_OPENINGS.md)). The surfaces the airflow runs used are byte-identical to what `casing_geometry.py` writes now, after the casing became the body of the design (checked by comparing the files), so the figures are for the shape in the CAD.

The model is OpenFOAM: half the vehicle against a symmetry plane, 76 m/s in still air, moving ground with moving rails, turning wheelsets, a steady k-omega SST solution with wall functions, about 0.4 to 0.7 million cells. The main mesh adds five thin cell layers on the body, skirts and pans; the second has none. A model like this is better at ranking very different shapes than at giving exact values, and it has two weak spots of its own:

- **The cells next to the surface are large.** The usual measure, y+, averages about 500 to 650 on the body on the main mesh and over 2,000 on the second, where the usual guide for this kind of wall treatment is 30 to 300.
- **Not every mesh passed its checks.** All three main-mesh runs, and one on the second mesh, failed one of OpenFOAM's checks because of a few badly skewed cell faces (1 to 40 of them).

A first set of runs was thrown away: the incoming air was given far too much turbulence (a setting taken from an example case), which held the flow on to the body and made every shape look better. Everything above is from the corrected set-up.

### Checked against a standard test shape

The same set-up was run on the Ahmed body, a car-like block with a sloping tail, often used to test airflow software because its drag has been measured in a wind tunnel. It was scaled up to the casing's frontal area and given the casing's speed, cell sizes, surface layers, turbulence model and moving ground ([casing_validation.py](casing_validation.py)).

| Slope of the tail | Measured Cd | Set-up, body alone | Set-up, body and its four legs |
|---|---:|---:|---:|
| 25° | 0.285 | 0.31 (8 % high) | 0.35 (22 % high) |
| 35° | 0.260 | 0.29 (12 % high) | 0.33 (28 % high) |

**The set-up read high.** The measured figures are listed as including the legs the model stood on, so the last column is the like-for-like one: 22 to 28 % high.

Both were then repeated with the air thickened, so that the flow behaved as it did in the wind tunnel (the same Reynolds number) and the cells next to the surface came inside the usual range (y+ about 140, against 880 above). At 25° the answer hardly moved (0.35). At 35° it did not settle: the figure swung between 0.34 and 0.45 and averaged 0.40, which is 53 % high.

What it means for the casing:

- Nothing here suggests the set-up makes drag look lower than it is.
- It can only be trusted with big differences between shapes. At the casing's settings it put the two tails in the right order but saw only about half the gap between them (5 % against 9 %), and the thickened-air runs put them the wrong way round. The gap between the casing and the earlier body, more than two to one, is far bigger than that.
- It does **not** show that the casing's real figure is below 0.28. The casing is a long, smooth shape where drag along the sides counts for more, and this test says little about that. What it gives is a feel for the size of error: no run here was out by more than a factor of about 1.5, even the one that did not settle, while the design figure, 0.52, allows a factor of nearly 1.9 on 0.28.

Differences from the wind tunnel: its floor did not move; the positions of the legs (202 mm back from the nose and a further 470 mm, 163.5 mm either side of the centre line, on the 1,044 mm model) were found in one place only and not confirmed; and the 25° tail is [known to be hard](https://www.kbwiki.ercoftac.org/w/index.php/Evaluation_AC1-05) for steady models of this kind.

Sources: the experiment is Ahmed, Ramm and Faltin, SAE paper 840300 (1984), which was not read directly. The drag figures are as tabulated by [Patel and others](https://par.nsf.gov/servlets/purl/10316647) and, for 25°, in [COMSOL's example model](https://doc.comsol.com/5.6/doc/com.comsol.help.models.cfd.ahmed_body/models.cfd.ahmed_body.pdf). The dimensions and the tunnel's Reynolds number are from the ERCOFTAC knowledge base ([shape](https://www.kbwiki.ercoftac.org/w/index.php/Description_AC1-05), [tests](https://www.kbwiki.ercoftac.org/w/index.php/Test_Data_AC1-05)).

### How wrong could the drag be?

Nothing about this shape has been measured, so which way the figure is wrong is not known. The test shape above read high, which would put the real figure below 0.28. The casing is a different kind of shape, though, and several things point the other way: it is modelled clean, with none of the gaps, seams, cap joints, cooling openings, exhaust or crosswind of a real vehicle, which mostly add drag ([wind and openings](WIND_AND_OPENINGS.md) looks at most of these); the earlier body moved 13 % between the two meshes; and a wrong inflow setting once flattered every shape. The model is also coarse (about half a million cells, where published car and train studies commonly use tens of millions).

How far off could it be before the claims fail? The simulator (21.4 t, 1,200 kg of water, [casing_water.py](casing_water.py) section 5) says:

| Claim | Largest Cd that still works | Times the airflow figure |
|---|---:|---:|
| Beat 126 mph, down the bank | 1.53 | 5.5 |
| Beat 126 mph, flat track | 1.41 | 5.0 |
| Reach 170 mph, down the bank | 0.60 | 2.2 |
| Reach 170 mph, flat track | 0.53 | 1.9 |
| Hold 170 mph on level track | 0.54 | 1.9 |

So on paper, beating the 1938 record survives a drag five times worse than the airflow figure, but the 170 mph claim fails if the real drag is about twice it. The old target of 0.52 sits just under that limit (3 % spare thrust). That is why the design is sized for 0.52 and treats the casing's lower drag as upside. Everything else in the simulator (turbine power, rolling resistance, grip) is just as unchecked.

What would shrink the uncertainty further: a finer mesh of the casing, and a scale model in a wind tunnel, which is the only thing that settles it. Neither has been done.

## Where everything is

- `casing_geometry.py` builds the three shapes, their fit checks, and the simplified surfaces for the airflow model.
- `casing_cfd.py` sets up and runs one shape in OpenFOAM and writes `results.json`.
- `casing_validation.py` runs the standard test shape through `casing_cfd.py` and prints the comparison with the measured drag (about 50 minutes on a four-core laptop); `--picture` also draws the air round it.
- `casing_charts.py` and `casing_renders.py` draw the charts and pictures in `renders/casing/`.
- `results/airflow/` keeps the outputs of the runs behind this page, cut down to what the scripts read, so the tables, charts and slices can be rebuilt without OpenFOAM ([how](results/README.md)).
- `casing_water.py` runs the speed simulator to print the speed table above, the water a run needs, how wrong the drag could be before the claims fail, and where the casing's weight goes. It needs only numpy and scipy and takes about a minute (`python casing_water.py`).
- `steam170_cad.py` builds the casing as the body, through `casing_geometry.py`, and runs the fit checks above with its other checks. `--body legacy` builds the earlier wedge-nose shell instead. The OpenSCAD file, `steam170.scad`, still draws the earlier shell round the same equipment, not the casing. [mass_budget.md](mass_budget.md) has the casing's weight and balance.

To reproduce (OpenFOAM v2312 or later and, for more than one core, MS-MPI; the run folder's path must have no spaces; a layered run takes about 35 minutes on a four-core laptop):

```
python casing_geometry.py --out OUT
python casing_cfd.py --stl OUT/stl/current --work RUN_current --layers 5
python casing_cfd.py --stl OUT/stl/casing --work RUN_casing --layers 5
python casing_cfd.py --stl OUT/stl/casing_covered --work RUN_covered --layers 5
python casing_validation.py --work RUN_test
python casing_charts.py --current RUN_current --casing RUN_casing --casing_covered RUN_covered --out renders/casing
blender -b --factory-startup --python casing_renders.py -- --geometry OUT --out renders/casing
```

Leave out `--layers 5` for the second mesh.
