# Steam 170-PWR (Power-to-Weight Ratio): staged plan

**Status:** a paper study. Nothing has been built or tested. This is a planning outline for an open-source concept study. It is **not** a quote, a business case, or engineering advice, and it contains **no cost estimates**. Tags: **[Reported]** = read in a source (listed at the end), **[Model]** = output of `stoke_bank_sim.py`, **[Assumption]** = my judgment, **[Unverified]** = not found or not checked.

**Nothing here is checked against a real vehicle.** The simulator has no measured data behind it (see `DETAILS.md`, "Headline results"), so every speed, run-up length and clutch figure below is the model's, not a measurement.

---

## 1. The short version

1. **Do the cheap things first (Stage 0).** Ask Guinness the eligibility questions and validate the simulator. If a train is required, the model says this vehicle fails (it peaks at 103 mph with a 240 t load, see `engineering_challenges.md` risk 6) and nothing below matters.
2. **Build the plant on a test stand before any vehicle (Stage 1).** It is the point where measurements start to replace the model's assumptions.
3. **The starting clutch is a main risk.** The model has it slipping for about 35 s, up to 60 mph, and absorbing about 9.9 MJ on every start. [Model]
4. **Neither of the two high-speed test venues I checked is rated for 170 mph** (section 4). Run-up length and curves also matter. [Reported]
5. **The record is taken in three steps:** about 127 mph, then about 141, then a decision on 170. Each is run empty before anyone rides (Stage 4).

---

## 2. Stages at a glance

Times are for a team working without delays and assume each gate is passed the first time. [Assumption]

| Stage | What | Time | Gate: what must be true to continue |
|---|---|---|---|
| 0 | Eligibility ruling, simulator validation, target speed | 1–3 months | Guinness accepts a trainless turbine vehicle (or says what it needs); the simulator reproduces a documented vehicle |
| 1 | Plant on a test stand: flash generator, turbine, starting clutch, reduction gear; scale wind-tunnel test | 9–15 months | Measured shaft power, steam flow and clutch heat match the model within agreed limits; pressure-equipment approval route is clear |
| 2 | Vehicle build: bogies, chassis, streamlined casing, cab, tanks, ballast, controls, safety kit; bogies on a roller rig | 9–15 months | Weighed mass and balance match `mass_budget.md`; brake, stability and failure analyses accepted |
| 3 | Low-speed trials and rework | 3–6 months | Adhesion, clutch, brakes, stability, controls and automatic stop proven at the speeds the trial line allows |
| 4 | High-speed venue campaign and record attempts, in three steps | 6–12 months | Venue rated above the step's speed with margin; the step run empty before anyone rides; independent timing agreed with the record body |

Overall, roughly 28–48 months. Stages 1 and 2 can overlap in design work, but I would not commit to vehicle hardware before Gate 1. [Assumption]

---

## 3. What each stage does

### Stage 0: eligibility and validation (1–3 months)

- **Ask Guinness** the four questions listed in `DETAILS.md` (is a flash-steam turbine vehicle a "steam locomotive", must it haul a train, is a 21.4 t vehicle a locomotive, what timing method applies: peak or sustained, number of runs, direction). Get the answers in writing and record them in `RECORD_RULES_AND_CLASSIFICATION.md`. The 1938 run was timed over 402 m [Reported]; whether a new attempt needs the same, or runs in both directions, is **[Unverified]**.
- **Validate the simulator.** Do a hand power balance at the target speed, then replay a documented vehicle's acceleration and top speed with its own inputs and record the error. Until then every result is a model output.
- **The target.** The design stays built for 170 mph. The official figure to beat is 126 mph (ratified 125 mph, brief reading 126 mph). **[Reported]** The record is taken in three steps (Stage 4), so the first aims only to beat that.
- **Stop or redesign if:** a train is required, or the vehicle is ruled out.

### Stage 1: plant on a stand

Build the real plant and run it against a brake or dynamometer. Measure:
- shaft power against turbine speed (the model assumes P = P_rated x 4 nu (1 - nu)), steam flow and fuel use at each point;
- one boiler's heat output, pressure drop and weight, against `boiler_sizing.py` (the boiler mass in the budget rests on that estimate);
- the burner: whether 1.6 MW a boiler can be burned cleanly in its half of the redrawn casing (`BOILER_REDRAW.md`, `engineering_challenges.md` 7.9);
- gas safety: that losing one flame in a casing shuts its gas and leaves the other burner unaffected, and that the explosion relief works. The relief has to be sized first (`engineering_challenges.md` 7.10);
- the starting clutch: the model gives about 9.9 MJ per start, slipping for about 35 s up to 60 mph;
- coil metal temperature and creep margin. The study assumes a 2.6 mm wall on 25.4 mm tube, using stress figures from a supplier's article and not the design code: read the code values before ordering tube;
- safe shutdown and tube-failure behaviour;
- drag on a scale model of the streamlined casing in a wind tunnel, with its end caps on, to check the Cd target of 0.52. The coarse airflow model puts the casing at about 0.28 and the 170 mph claim fails above about 0.53 to 0.60 ([CASING.md](CASING.md)), but CFD alone is not a measurement. On a standard test shape the same set-up [read 22 to 28 % high](CASING.md#checked-against-a-standard-test-shape), which says how rough it is, not what this shape does.

Proposed pass criteria, to be agreed before testing [Proposal]: shaft power at the turbine's best speed within 15 % of the model, steam flow and fuel use within 15 % at the same power, repeated starts without clutch fade, pressure-equipment approval route agreed with an approved body. **Stop if** shaft power is 25 % or more below the model.

### Stage 2: vehicle build

Bogies, chassis, carbon casing (skin, skirts, belly pan and removable end caps), cab, tanks, ballast and controls, to the CAD in this repo. The CAD only blocks out space, so several things still have to be designed first: crew seats, controls, access, escape and crash structure (the cab check shows only that two adults fit under the canopy); remote driving, with an automatic stop if the radio link is lost; the casing's panels, end-cap fixings, access doors and bogie cooling ([CASING.md](CASING.md)); the oil cooler, plant-space ventilation, exhaust duct and heat protection ([COOLING.md](COOLING.md)); the water tank's mountings; the boiler coil, furnace and flue; the bogie springs and yaw dampers, from a full model of how the bogies behave at speed ([first estimate](BOGIE_HUNTING.md)); and everything the [safety research](SAFETY.md) adds, which the CAD carries only as space and weight (the Formula 1 cell and hoops, the second way out, the crush nose, the screen, the fire wall, the cab's air, the bogie sensors and automatic stop, the recorder and the derailment guides). Weigh the finished vehicle against `mass_budget.md`; the casing's skin is carried at 14 kg/m² (8 to 20 possible) and the growth allowance left under the 21.4 t ceiling is 7.6 %, so the skin is the first thing to weigh. Brake design must absorb about 7.1 MJ per disc from 175 mph, the case where the parachute fails. Hunting and stability analysis (see `engineering_challenges.md`) and rail-vehicle acceptance sit here. So do two checks from the safety research: spin the bogies on a [roller rig](SAFETY.md#going-further) before they touch a track, and have qualified people, crashworthiness and pressure engineers among them, work through every way the vehicle can fail.

### Stage 3: low-speed trials

Run on a test line at modest speed, empty and driven from the ground at first, to prove adhesion, clutch slip, brakes, stability, the remote driving and the throttle and traction controls. Expect rework.

### Stage 4: high-speed campaign and record attempt

The record is taken in three steps. Each is run empty first, driven from the ground with weighted dummies in the seats, and the two crew board only once the vehicle has done that speed empty. No step starts until the one before it has gone cleanly.

| Step | Speed | Why this speed | Level run-up | Course needed | Energy compared with 170 mph |
|---|---|---|---|---|---|
| 1 | 127 mph | passes the 1938 steam record, including its brief 126 mph reading | 3.1 km | 5.5 km | 56 % |
| 2 | 141 mph | passes an unofficial 140 mph claim for a steam locomotive, and the steam car record's 139.8 mph | 4.4 km | 7.4 km | 69 % |
| 3 | 170 mph | the design speed; whether to try it is decided after step 2 | 16.7 km | 20.6 km | 100 % |

[Model: `run_plan.py`. Level track, still air, dry rail, Cd 0.52. The course is the run-up, the 0.4 km timed length and the stop with the parachute failed from 3 mph above the step's speed.] The car record figure is the one on the [front page](README.md#a-different-approach-to-the-record). The 140 mph claim is for a locomotive hauling a train and was never officially timed. This vehicle would run alone, so the two are not like for like.

![Speed against distance from a standing start on level track, with the three steps marked: 127 mph after 3.1 km, 141 mph after 4.4 km and 170 mph after 16.7 km. A dashed line shows what the airflow model's drag figure, 0.28, would give: about 193 mph over the same 16.7 km](renders/plan/Steam170_PWR_steps.png)

The dashed line is not part of the plan. It is what the [casing](CASING.md#what-it-does-to-the-speed-figures) would do if the drag figure from the airflow model held, which is not counted.

- **Step 3 is a different kind of run.** At 141 mph the model has 74 % thrust to spare and still gets there into a 55 mph headwind. At 170 mph it has 3 % and needs an almost still day.
- **Venue.** Pueblo is rated above steps 1 and 2. Velim could take step 1 with special approval, but its 143 mph limit leaves almost no margin for step 2. Neither is rated for step 3 (section 4).
- **Several runs, not one.** All three steps mean at least six runs at record speeds (each empty, then crewed), each needing a refill, a clutch and brake cool-down, re-turned wheels and a repacked parachute. The time in section 2 has not been re-estimated for this.

**Stop rules,** to be written and agreed before the first run [Proposal; no limit is set yet]:

- No run on wet rail, or without the line walked and clear that day.
- A side-wind limit for each step. For step 3 the [wheel-load estimate](LIFT.md) suggests gusts of no more than 10 mph and only gentle bends on the fast stretch. An almost still day is needed in any case, to reach the speed at all.
- The bogie sensors shut off the steam and brake by themselves. The level they act at comes from the roller rig and the empty runs.
- A fault in the clutch cooling, the gas or flame detectors, the recorder or, on an empty run, the radio link ends the run.
- One named person on the ground watches the live data and can call the run off, and nobody overrules a call to stop.

For each step: a venue rated above that speed with margin (section 4), a progressive shakedown, then the timed runs with independent timing. Insurance for a high-pressure steam vehicle at record speed may not be obtainable. **[Unverified]**

---

## 4. Venue check

The vehicle must run up to speed over several kilometres. Sources, listed at the end, give:

| Venue | Rated speed | Notes |
|---|---|---|
| Velim large circuit, Czech Republic | 200 km/h (124 mph) standard; 230 km/h (143 mph) with special authorisation | About 13.3 km long. One source gives 210 km/h for conventional trains; the operator's own specification says 200 km/h, 230 km/h with prior approval. **[Reported]** |
| Pueblo Railroad Test Track, USA | 165 mph (266 km/h) | A 13.5-mile loop. An expansion beyond 165 mph is expected but not confirmed. **[Reported]** |
| UK main lines | 125 mph | From `DETAILS.md`; not independently verified here. **[Unverified]** |

Other high-speed test tracks exist; I have not researched them.

| Target | Velim, standard limit | Velim, special approval | Pueblo |
|---|---|---|---|
| 127 mph (204 km/h) | over by 4 km/h | within | within |
| 141 mph (227 km/h) | over | within, with 3 km/h to spare | within |
| 170 mph (274 km/h) | over | over | over (until any expansion is confirmed) |

Both are loops. The simulator assumes a straight run and has no curves, so cant limits and curve speeds still need checking. A test track is unlikely to give the model's downhill bank: on level track in still air the model needs about 3.0 km to reach 126 mph and 16.7 km to reach 170 mph (at the 0.52 drag target), then 0.4 km to be timed (402 m in 1938) and about 3.0 km to stop from 175 mph with the drag parachute, or 3.6 km if it fails. [Model]

---

## 5. Risks the design cannot remove by itself

- **Eligibility.** Guinness may rule against a trainless, turbine-driven vehicle.
- **A train may be required.** The model peaks at 103 mph with 240 t and never reaches 126 mph.
- **Endurance.** Water lasts 11.8 minutes and fuel 15.6 minutes at full flow. It is a single-run vehicle.
- **Venue and regulator.** Speed ratings, availability, and permission to run a steam pressure plant at speed.
- **The model.** It is unvalidated, and drag and resistance are assumed.
- **Safety.** A high-pressure steam vehicle is hazardous. This outline assumes approvals are obtained, not skipped.

---

## 6. First steps

1. Send Guinness the eligibility questions and keep the replies.
2. Run the simulator validation (hand check, then a documented vehicle).
3. Ask two or three test venues in writing for their speed rating, straight length, curve and cant limits, and whether a steam vehicle with a pressure plant may run.
4. Ask suppliers what exists off the shelf for the flash generator and for the turbine and driveline, and the lead times.
5. Look for partners who can give design time, test facilities or machining in kind.

---

## Sources

- Velim: [Wikipedia, Velim test centre](https://en.wikipedia.org/wiki/Velim_test_centre); [VUZ, test centre Velim](https://www.cdvuz.cz/?p=985).
- Pueblo: [FRA, Transportation Technology Center](https://railroads.fra.dot.gov/FRA-transportation-technology-center); [FreightWaves, Shake, rattle and roll](https://www.freightwaves.com/news/shake-rattle-and-roll).
- Simulator results: `python stoke_bank_sim.py`, and `python risk_numbers.py` for the level-track run-up (the same model with the gradient set to zero), run with Python 3.13, numpy and scipy; `python run_plan.py` for the three steps.
