# Steam 170-PWR (Power-to-Weight Ratio): risk register (rev E)

Preliminary open-source concept study. **Not a certified design.** No claim of affiliation with, or endorsement by, any railway operator, manufacturer or heritage body. The benchmark is referred to only as "the 1938 steam record".

**The figures here are for the current design:** the [cockpit variant](CAB_VARIANT.md) with the [redrawn and divided boilers](BOILER_REDRAW.md), at a weight ceiling of 21.4 t (raised from 20 t to 20.5 t to carry the streamlined casing's skin: see [CASING.md](CASING.md#weight-and-water); and again for the [safety kit](SAFETY.md), which is in the model as space and weight allowances). Where a figure is for the original, smaller body, it says so.

**Drag is taken as the design target, Cd 0.52, unless a figure says otherwise.** It has not been measured. Braking figures credit no more than Cd 0.30, because less drag means a longer stop.

**Read this first.** The gating risk is **record eligibility** (risk 6). It is not an engineering risk and no design change reduces it. If the record body answers questions (a) or (b) in section 6 unfavourably, the other five risks stop mattering for the record and the project becomes a technology demonstrator.

## 0. How to read this register

Tags on claims:

- **[Verified]** The number is reproduced by a script in this folder, given its stated inputs, or was checked against an independent source in this work (the IAPWS-IF97 routines were checked against the verification values and the independent `iapws` package). "Verified" means the arithmetic is reproducible. It does not mean the *inputs* are true.
- **[Reported]** Taken from the rev E spec, or from the spec's record context, and not independently checked here.
- **[Unverified]** Textbook value, engineering judgement or assumption. It needs confirmation by the named competent party before any reliance.

Where each number comes from (all run from this folder, Python 3.10+, numpy and scipy only):

| Source | Command |
|---|---|
| Performance, braking, clutch duty, coil wall, trailing load | `python stoke_bank_sim.py` |
| Placement checks, CoG, bogie loads, water tank, ballast pocket, cab clear height and crew space | `python steam170_cad.py --skip-build` |
| Mass table, load transfer, deviations | `python mass_budget_calc.py` (writes `mass_budget.md`) |
| Hunting wavelengths, lift, stored energy, buffer drag, gear comparison, light-build case, wet braking, trailing-load power sweep | `python risk_numbers.py` |
| Boiler heat transfer, coil mass, metal temperature, furnace and burner space | `python boiler_sizing.py` |
| One boiler in a published simulation library: the row facing the flame, wall temperatures, part power | `python boiler_sim.py` (needs OpenModelica and ThermoPower, see [BOILER_SIM.md](BOILER_SIM.md)) |
| The same boiler with its feed water stopping and the burner left on: how fast the metal overheats | `python boiler_sim.py --water-stops` (needs OpenModelica, ThermoPower and the `fluids` and `iapws` packages, see [BOILER_SIM.md](BOILER_SIM.md)) |
| The same runs in a second tube model: do the times hold? | `python boiler_cross_check.py` (needs OpenModelica, ThermoPower and the `fluids` and `iapws` packages, see [BOILER_SIM.md](BOILER_SIM.md#checked-with-a-second-tube-model)) |

Units are SI with imperial in brackets for the main figures. Speeds use 1 mph = 0.44704 m/s.

### Summary

| # | Risk | Headline number | Residual risk after the listed mitigation |
|---|---|---|---|
| 6 | **Record eligibility (gating)** | Four questions (a)-(d) unanswered. With a 240 t train the model peaks at 103 mph (165 km/h) as built, and still does not reach 126 mph with 3 times the power and unlimited water (peak 123.8 mph). | **High. Cannot be reduced by engineering.** |
| 1 | High-speed bogie hunting | Bogie kinematic frequency 2.6-7.4 Hz at 170 mph depending on wheel wear. A [first linear estimate](BOGIE_HUNTING.md) has weaving start anywhere from 125 mph to above 215 mph, depending on springs and dampers not yet designed. | High until tested |
| 2 | Aerodynamic lift | 3.3-15.3 kN (1.6-7.3 % of weight) at 170 mph for an assumed C_L of 0.05-0.20. A [first estimate](LIFT.md) keeps every wheel loaded within suggested limits on gusts and bends. | Medium to high until wind-tunnel data |
| 3 | Gear ratio and start-up clutch | 17.13 : 1. Clutch slips 35.2 s and dissipates 9.94 MJ per launch. Locking it earlier would cut that heat (a future improvement). | Medium |
| 4 | PSSR 2000 and pressure equipment | About 60 MJ stored in the 170 kg boiler inventory, comparable with the vehicle's 71 MJ of kinetic energy at 175 mph. Coil stress figures are second-hand, not read from the design code. | High (programme), medium (technical) |
| 5 | Track-circuit shunting | 5,350 kg per axle on paper; about 4,961 kg if the contingency and ballast are never added. | Low on a private test track, high on a signalled line |
| 7.9 | Furnace and burner | As first drawn, no burner fitted. Redrawn with room for one at 1.7 MW/m², not proven to burn. | High until fired |
| 7.10 | Gas explosion in a boiler casing | Two burners to a casing, now walled apart, each with its own flue and relief panel. Nothing sized or designed. | High until designed and tested |

Additional items (section 7): buffer-aperture drag, crew layout, brake energy at 175 mph, coil material, water tank (P1), endurance, items found while building (ballast pocket and others), boiler sizing (7.8), the furnace (7.9) and gas safety (7.10).

---

## 1. High-speed bogie hunting at 5.4 t axle load and 2.2 m wheelbase

**Cause.** Coned wheel treads steer a wheelset by creep forces. The wheelset therefore oscillates sideways at a kinematic (Klingel) wavelength set by the conicity. Above a critical speed that oscillation becomes self-excited, grows until the flanges hit the rail, and settles into a limit cycle that loads the track and the vehicle. Wear raises conicity, so a vehicle that is stable when new can hunt after a few thousand kilometres. Steam 170-PWR combines a light axle load (5,350 kg), a short bogie wheelbase (2.2 m), a design maximum of 175 mph (78.2 m/s) and no bogie design or multibody model. A [first linear estimate](BOGIE_HUNTING.md) finds that stiff axle springs with no yaw dampers would weave at 135 to 150 mph, inside the speed range, while soft ones with yaw dampers show no weaving below 215 mph on dry rail. [Unverified: model output on assumed springs and dampers]

**Quantified effect.** Klingel wavelength for a wheelset, L = 2π√(r₀ b / λ), and for a bogie with a rigid frame, L_bogie = L √(1 + (a/b)²). Inputs: r₀ = 0.457 m, b = 0.75 m (half the contact spacing, assumed), a = 1.10 m (half of 2.2 m). [Verified: arithmetic, `risk_numbers.py`; inputs and the conicities are [Unverified]]

| Equivalent conicity | Bogie wavelength | Bogie frequency at 125 mph | at 170 mph | Wheelset frequency at 170 mph |
|---|---|---|---|---|
| 0.05 (new) | 29.2 m (96 ft) | 1.9 Hz | 2.6 Hz | 4.6 Hz |
| 0.10 | 20.6 m (68 ft) | 2.7 Hz | 3.7 Hz | 6.5 Hz |
| 0.20 | 14.6 m (48 ft) | 3.8 Hz | 5.2 Hz | 9.2 Hz |
| 0.40 (worn) | 10.3 m (34 ft) | 5.4 Hz | 7.4 Hz | 13.1 Hz |

- The frequency at top speed moves by a factor of nearly 3 between a new and a worn profile. The design has to be stable across that whole range, or the wheels have to be re-profiled before each run.
- Free lateral play in the track is about 15 mm in total (about ±7.5 mm each side) for a 1,435 mm gauge, 1,360 mm back-to-back and 30 mm flanges. A limit cycle larger than that means flange contact. [Unverified: textbook values]
- These are kinematic numbers only. They say where the excitation sits, not whether the bogie is stable. The critical speed needs creep coefficients, primary and secondary stiffness, yaw damper rates and the bogie inertia; the [first estimate](BOGIE_HUNTING.md) assumes them, as none has been designed.

**Mitigation.**
1. A full multibody model, non-linear and on measured wheel and rail profiles, before any metal is cut. The [linear estimate](BOGIE_HUNTING.md) is only the first step towards it.
2. Soft axle springs and two yaw dampers on every bogie (dampers are already in the spec section 3), sized by that model. The linear estimate used 4 MN/m along and 2 MN/m across at each axlebox and 340 kN s/m a damper. The 3D model now draws them, one under each side frame, and they [fit on paper](BOGIE_HUNTING.md#the-dampers-in-the-3d-model); none is chosen or designed.
3. Controlled wheel and rail profile: new or re-turned wheels before each run, turned to a moderate conicity (about 0.2, not a very flat tread) and measured, a rail profile survey of the test track, and dry rail only.
4. Work up in steps, each run empty before anyone rides ([three steps](PHASED_PLAN.md#stage-4-high-speed-campaign-and-record-attempt)), with a pre-agreed abort criterion. Sensors on both bogies are to shut off the steam and brake by themselves at the first sign of hunting ([safety research](SAFETY.md); the 3D model carries them as an allowance, with nothing designed).
5. Spin the bogies on a roller rig before they touch a track.
6. Guides under the axleboxes that would hold a derailed vehicle to the rail (an allowance in the model; whether they clear the points and crossings on a course is not checked).
7. Test track chosen for rail condition and straightness (also relevant to risk 6).

**Residual risk: high until tested.** The consequence is derailment at about 76 m/s. A desk study narrows the design space but cannot retire the risk. Only instrumented running, built up in steps, can.

---

## 2. Aerodynamic ground-effect lift on a light, low vehicle

**Cause.** A flat-floored body close to the ground, with fast underbody flow, can generate net lift. Steam 170-PWR weighs only 209.9 kN (21.4 t), so the lift-to-weight ratio is much worse than for a heavy locomotive at the same speed. The casing's skirts reach z = 0.20 m, a belly pan closes the underside between the bogies, and the nose and tail are closed underneath; over the bogies, the body-mounted solids are at or above z = 0.98 m, all but the yaw damper brackets (the bogie frames and wheels are lower, inside the skirts). No diffuser fits above the 0.98 m keep-out, so the CAD omits it. The only airflow data are a coarse CFD study of the casing ([CASING.md](CASING.md)), which reports about 190 to 220 kgf of lift on it at 170 mph (about 1 % of its weight, against 730 to 740 kgf on the earlier body) in still air. With a 46 mph side wind it reports about 22 kN (10 % of the weight), more than the largest still-air case assumed below ([crosswind](WIND_AND_OPENINGS.md#crosswind)). No lift figure is checked against a measurement. No wind-tunnel data exist for this shape. [Verified from the CAD; the airflow figures are model output]

**Quantified effect.** Lift = q · A_plan · C_L, with q = 3,538 Pa at 170 mph (3,749 Pa at 175 mph) and ρ = 1.225 kg/m³. C_L and A_plan are **assumed** (A_plan 18.9-21.7 m², the 9.50 m × 2.28 m rectangle of the earlier body being the upper bound; the casing is up to 12.90 m long with its end caps on, so up to 29.4 m², and the same C_L would give up to 35 % more lift). [Verified: arithmetic; C_L [Unverified]]

| Speed | C_L | Lift | Share of weight |
|---|---|---|---|
| 170 mph | 0.05 | 3.3-3.8 kN (340-391 kgf) | 1.6-1.8 % |
| 170 mph | 0.10 | 6.7-7.7 kN (681-781 kgf) | 3.2-3.6 % |
| 170 mph | 0.20 | 13.4-15.3 kN (1,362-1,562 kgf) | 6.4-7.3 % |
| 175 mph | 0.20 | 14.2-16.2 kN (1,443-1,655 kgf) | 6.7-7.7 % |
| 125 mph | 0.20 | 7.2-8.3 kN (736-845 kgf) | 3.4-3.9 % |

- Lift scales with v², so the penalty at 170 mph is 1.85 times that at 125 mph.
- Wheel load falls by the same share, so braking force (adhesion-limited, see section 7.3) and lateral guidance margin fall by up to about 8 % at top speed for C_L 0.20. Traction is not the concern: the simulator shows 73 % adhesion margin at 170 mph.
- If the centre of pressure lies ahead of the CoG (assumed), lift also unloads the leading bogie. For C_L 0.20 at 170 mph and a centre of pressure 1.0 m ahead of the CoG, about 279 kg moves off the leading bogie (139 kg at 0.5 m). The static load transfer at the adhesion limit is 505 kg, so the two add. [Verified: arithmetic]
- The simulator does not include lift, crosswind or pitch.
- A [first estimate of the wheel loads](LIFT.md) adds lift to everything else that takes weight off a wheel. Lift takes less off a wheel than rough track does, and bends matter most for the sideways force on a flange. With gusts of no more than 10 mph and bends of no more than 100 mm cant deficiency, the lightest wheel keeps 29 % of its weight even with the rest against it. [Model output on assumed values]

**Mitigation.**
1. Moving-belt wind-tunnel test with ground simulation of the underbody, skirts and well, before freezing the casing. The coarse CFD of the casing ([CASING.md](CASING.md)) is a first look only.
2. Underbody shaping: the well is the only low volume, so the diffuser and skirt design must be done there. The casing's skirts and belly pan are a first step; the omission of a diffuser is a CAD limitation, not a design decision.
3. Trim: nose-down centre-of-pressure placement, small downforce devices (each costs drag). The wheel-load estimate does not call for either.
4. Weight is not a lever here: the vehicle is at its 21.4 t ceiling, with a 47 kg ballast plug and a 7.6 % growth allowance left.
5. Speed build-up with wheel-load or suspension-deflection instrumentation.
6. Limits for the day: gusts of no more than 10 mph, only gentle bends on the fast stretch, and the track measured beforehand ([LIFT.md](LIFT.md#what-to-do-about-it)).

**Residual risk: medium to high** until measured C_L is available. The still-air estimate spans a factor of 4 in lift, and a side wind can add more than the top of it.

---

## 3. Gear ratio selection and start-up clutch

**Cause.** An impulse turbine develops its maximum torque at standstill and falls linearly with speed (torque ∝ 1 − ν, power ∝ 4ν(1 − ν), where ν = N/N₀ and N₀ is twice the speed N_opt of best efficiency). With a fixed gear ratio and no clutch, turbine speed is locked to road speed: at 30 mph the turbine would turn at only 4,800 rpm (ν = 0.10). So a starting clutch is mandatory. [Verified: `stoke_bank_sim.py` section 2]

**Quantified effect (baseline: Cd 0.52, HEAVY resistance).** [Verified: `stoke_bank_sim.py` sections 2-4]

- **Selected ratio 17.13 : 1.** N_opt = 24,000 rpm is reached at 150 mph (241 km/h). Axle speed at 170 mph is 1,588 rpm.
- **Turbine speed range** over the run: 9,600 rpm (clutch-held, 0.40 N_opt) to 27,672 rpm (1.15 N_opt). At 170 mph the turbine turns at 27,200 rpm (ν = 0.57) and delivers 879 kW (98 % of rated).
- **Why this ratio.** Time to 170 mph: 228.3 s at 130 mph design speed, 213.2 s at 135 (the earlier 19.03 : 1), 206.4 s at 140, 203.3 s at 150 (selected), 206.4 s at 160. At 120 mph design speed or lower it never reaches 170. Against the earlier gear, 150 takes the spare thrust at 170 mph on level track from none (-2 %) to 3 %, at the price of 6 s more to 126 mph and more clutch heat. [Verified: `stoke_bank_sim.py` section 3, `risk_numbers.py`]
- **Clutch heat is the sensitive variable.** Lock-up at 0.30 N_opt: 5.5 MJ, 201.4 s to 170 mph. At 0.40 (selected): 9.94 MJ, 203.3 s. At 0.65: 27.2 MJ, 212.8 s. In the model, locking at 0.30 is cooler and quicker, for about 6 % more launch force and torque. It is set aside as a future improvement (`DETAILS.md`).
- **Duty at the selected lock-up:** the clutch slips for 35.2 s up to 60 mph (97 km/h). Heat 9.94 MJ, peak slip power 551 kW, mean 282 kW. For an 80 kg steel pack (cp 500 J/kgK) the adiabatic rise is 249 K per launch. That needs forced oil cooling and a cool-down interval.
- **Launch torque.** The clutch carries 570 N·m at 9,600 rpm, 1.6 times the 356 N·m rated shaft torque at N_opt. At the axles the launch is 8.59 kN·m in total, 2.15 kN·m per axle. The gearbox, cardans and final drives are sized by this launch torque, not by the cruise torque. [Verified: `risk_numbers.py`]
- **At a standstill the launch is power-limited on dry rail** (18.8 kN against 30.1 kN usable adhesion) and on damp rail (20.4 kN at μ₀ 0.10). On wet rail (15.4 kN at μ₀ 0.075) adhesion limits it. Adhesion falls with speed, so wheel-slip protection is needed in the launch path anyway.
- **Turbine rotor.** The full isentropic drop of 879 kJ/kg gives a spouting velocity of 1,326 m/s. With textbook blade-speed ratios the wheel diameter comes out at about 0.26 m (velocity-compounded) to 0.37 m (two pressure stages), with tip speeds of about 330-470 m/s at 24,000 rpm and up to about 540 m/s at 1.15 N_opt. The 0.8 × 0.5 × 0.5 m turbine box leaves little room for casing, nozzle ring and exhaust around a 0.37 m wheel. [Unverified: blade-speed ratios; no rotor-stress or critical-speed analysis]

**Mitigation.**
1. Wet multi-plate clutch with forced oil cooling and a thermal model built from the 9.94 MJ launch duty, plus a defined cool-down time between runs. A first estimate, with the feed water taking the heat, is in [COOLING.md](COOLING.md#starting-clutch-and-gearbox). A fluid coupling is the alternative in the spec. Its slip heat and torque curve are not modelled here.
2. Wheel-slip protection and torque limiting in the launch.
3. Freeze the ratio late, once the drag has been measured. On the bank, a 10 mph change in design speed either way moves the 170 mph time by up to about 3 s at the target drag.
4. Rotor-dynamic and stress analysis at 28,000 rpm, with an overspeed trip and a throttle governor. The simulator already caps the run at 175 mph.
5. Torsional vibration analysis of the whole drive line, including the clutch lock-up transient.

**Residual risk: medium.** The ratio matters little on the bank and more on level track, where thrust to spare is short. The larger risk sits in clutch cooling (only a first estimate), lock-up transient loads and rotor mechanics (neither modelled).

---

## 4. PSSR 2000 and pressure-equipment certification of the 69 bar, 450 °C boilers

**Cause.** Four monotube flash boilers raise steam at 68.9 bar (1,000 psi) and 450 °C (842 °F), firing Bio-LPG, on a rail vehicle. In Great Britain this falls under the Pressure Systems Safety Regulations 2000 (safe operation, written scheme of examination, competent person) and the pressure-equipment supply regulations (design and conformity assessment). Rail-vehicle acceptance and the regulator's authorisation sit on top. [Unverified in detail: not read in this work]

**Quantified effect.**
- **Stored energy.** Exergy of the 170 kg boiler inventory against water at 20 °C and 1 atm (an upper bound on work, not a code calculation) [Verified: arithmetic, `risk_numbers.py`; the 170 kg inventory is [Reported] from the spec]:

  | State assumed for the 170 kg | Exergy | Volume needed |
  |---|---|---|
  | Saturated liquid, 68.9 bar | 59.9 MJ (about 14 kg TNT-equivalent) | 0.229 m³ |
  | Saturated vapour, 68.9 bar | 181.9 MJ | 4.74 m³ |
  | Steam, 68.9 bar, 450 °C | 228.6 MJ | 7.64 m³ |

  A flooded coil is the only case that fits in a boiler of this size, so about **60 MJ** is the figure to use. For comparison, the vehicle's kinetic energy at 175 mph is 70.7 MJ.
- **Dry-out.** Each boiler is fired at about 1.36 MW (5.44 MW into steam in total [Verified: sim section 1]). *Illustrative only:* on the sizing in section 7.8 each coil is about 129 m (423 ft) long and 212 kg, and with no feed and no steam cooling it would heat at about 12.8 K/s (23 °F/s) on average, faster where the flux is highest. The conclusion that matters is that feed-loss protection must act within seconds. Simulated in ThermoPower with the feed stopped and the burner left on ([BOILER_SIM.md](BOILER_SIM.md#what-if-the-feed-water-stops)), the metal facing the flame passes its 580 °C limit after about 3.4 s in the worst case for that row, and the superheater after about 9 s, so the burners have to be out within about 3 seconds. [Verified: `boiler_sim.py --water-stops`; the flame and the drying of the wall are [Unverified]]
- **Coil wall.** Tube 25.4 × 2.6 mm in the evaporator and superheater (economiser 19.05 × 2.0 mm, finned), design pressure 7.58 MPa (1.1 × working) at the outlet. With 12.5 % mill tolerance, 12 % bend thinning and 0.3 mm wastage, the 2.6 mm wall needs an allowable stress of at least 51 MPa at the design metal temperature. By the second-hand figures in section 7.4 that holds to about 580 °C. Steam velocity at the outlet is 60 m/s. [Verified: arithmetic; the stresses [Unverified]]

**Mitigation.**
1. Engage a conformity-assessment body and the regulator at concept stage, and agree the design code and the approach to a short-life, low-duty design basis before detailed design.
2. Feed-loss, over-temperature and over-pressure protection with independent trips (burner cut-off on low feed flow and on coil-metal temperature, with the flame out within about 3 seconds of the water stopping), plus safety valves sized for the full 1.7 kg/s.
3. Burner-management system for the LPG firing, and the gas safety measures of section 7.10. The LPG tanks sit in the rear overhang at x = -3.40 m.
4. Water quality control (demineralised feedwater) for the austenitic coils; see section 7.4.
5. Hydrostatic and burst testing of a coil sample.

**Residual risk: high for the programme, medium technically.** Certification is a long, costly process and the vehicle has no precedent to follow. It is also the item most likely to fix the schedule.

---

## 5. Track-circuit shunting of a light vehicle

**Cause.** Track circuits detect a vehicle through the low-resistance path its wheelsets form across the rails. A light vehicle, with few axles and contaminated or oxidised rail heads, can fail to shut the circuit reliably, leaving the signalling system showing the line as clear while the vehicle occupies it. Disc-only braking (the case here) provides no tread cleaning. [Unverified: general knowledge; no network standard was read]

**Quantified effect.**
- Axle load is 5,350 kg on 4 axles (21,400 kg). The 21.4 t is a budget, not a weighing: it holds 1,508 kg of contingency and 47 kg of ballast. A vehicle built to the calculated 19,845 kg with nothing added would load each axle with 4,961 kg (-7.3 %). [Verified: `mass_budget.md`, `risk_numbers.py`]
- The simulator's dry-rail run is *faster* when light: 189.2 s to 170 mph against 203.3 s, and 83.4 s to 125 mph against 89.6 s. Weight is wanted for shunting and adhesion margin, not for performance. Usable launch adhesion falls from 30.07 kN to 27.89 kN. [Verified: `risk_numbers.py`]
- Any minimum axle load or wheel-rail contact requirement that the infrastructure manager applies is **[Unverified]**. No value is quoted here.

**Mitigation.**
1. Run on a test track without track-circuit detection, or with axle counters or temporary protection (also needed for risk 1 and risk 6).
2. For any run on a signalled line, bring a light vehicle up to 21.4 t. The ballast pocket holds only about 500 kg of lead, so a large shortfall would need another place for it (`mass_budget.md` section 5).
3. Tread-cleaning devices or abrasive-cleaning blocks on at least some wheels, and sanding.
4. A procedural fix as well as a technical one: the line is blocked for the run and protected independently of the track circuits.

**Residual risk: low** on a private or closed test track, **high** on a signalled network.

---

## 6. Record eligibility (the gating risk)

**Cause.** The record category's rules are not engineering rules, and the record page gives no definition of "steam locomotive". Four questions must be put to the record body in writing before money is spent. All four are **[Unverified]** and open:

| | Question | Why it matters |
|---|---|---|
| (a) | Does a flash-steam turbine vehicle count as a steam locomotive? | No boiler-type or drive-type definition is given. Fire-tube boilers and reciprocating engines were the historical norm. |
| (b) | Must it haul a train? | The 1938 run hauled about 240 t [Reported]. |
| (c) | Is a 21.4 t vehicle a "locomotive"? | It may be classed as a steam-powered vehicle. |
| (d) | What timing method is accepted? Peak or sustained, GPS plus trackside, number of runs, direction. | Decides the test site, the instrumentation and whether a second run in the opposite direction, with a refill, is needed. |

The 1938 benchmark and its figures, as given in rev E section 2: 125 mph (201.16 km/h) ratified, a brief 126 mph (202.77 km/h) reading, a later re-examination suggesting about 124 mph (199.55 km/h), timed over 402 m. These are carried over with the tags in the spec and were not re-read from the source in this work. The target is to exceed 126 mph.

**Quantified effect.**
- **Question (b), 240 t trailing load, first screen.** With coach resistance assumed (1.5 N/kN plus 0.03 N/kN per m/s, plus an extra CdA of 2.4 m²) and the adhesion of the 21.4 t vehicle alone:
  - As built (1,200 kg water): **peak 102.5 mph (165.0 km/h), water exhausted at 706 s, 126 mph never reached.**
  - Scaling rated power and steam flow together by 2 or 3 does not help: peak 102.3 mph, water exhausted at 600 s. The run is limited by water and, once power is raised, by adhesion (2 times and 3 times the power give the same result), not by power.
  - With unlimited water and fuel and 1 to 3 times the power, the peak over the 13 mile model bank is 117.6 to 123.8 mph. 126 mph is still not reached.
  - Energy check: 436 MJ of kinetic energy at 126 mph against 556 MJ at the rail from all 1,200 kg of water (6.84 kg/kWh, 88 % transmission), before any resistance or clutch loss. [Verified: `risk_numbers.py`; the coach resistance is [Unverified]]
  - **If the record body requires a train, Steam 170-PWR as specified is not a candidate.** It would need more adhesion weight and more water, which is a different vehicle.
- **Question (d), timing.** The 402 m timed section takes 7.1 s at 126 mph (56.3 m/s) and 5.3 s at 170 mph (76.0 m/s). The modelled vehicle reaches 126 mph at 90.8 s and 2.87 km (1.79 mi) and 170 mph at 203.3 s and 10.64 km (6.61 mi) on the model bank. [Verified: `stoke_bank_sim.py`; the bank gradient is a model assumption]
- **UK network.** The main line is limited to 125 mph, so a test track or overseas site is needed [Reported, rev E section 2], plus regulator approval and certification (risk 4).

**Mitigation.** There is no engineering mitigation. The only action is administrative:
1. Send the four questions to the record body in writing, quote the 'what makes a record' and 'how are records measured' guidance in the answer, and publish the reply in the repository.
2. Do not commit hardware spend before the reply.
3. Decide in advance what the project is if the answer is no: a technology demonstrator with an independent speed measurement.

**Residual risk: high.** It is outside the project's control and it can end the record purpose of the project in one letter.

---

## 7. Additional items

### 7.1 Buffer-aperture drag

**Cause.** UK oval buffers (4 in total, centre 1.05 m above rail) and screw couplings have to be present for rail-running, rescue and towing. Rev E calls for them to be shrouded or retractable in the nose and tail fairings. **The CAD shows them extended.** The shroud and retract mechanism is not modelled. **With the streamlined casing** ([CASING.md](CASING.md)) the buffers and draw hooks sit under removable end caps, and are still drawn extended inside them. [Verified: `steam170_cad.py` notes]

**Quantified effect.** Each head is an oval 0.370 × 0.280 m (CAD solids, elliptical), so two heads at the leading end present 0.163 m² of frontal area (the earlier box placeholder gave 0.207 m²). With an assumed flat-plate Cd of 0.8-1.2, that adds CdA 0.13-0.20 m², which is **ΔCd +0.029 to +0.044** on A = 4.45 m². That is 6-8 % of the baseline CdA (2.31 m²). It would add 35-53 kW at 170 mph, against 733 kW total road power. [Verified: arithmetic; plate Cd [Unverified]]

**What the airflow model says about it.** In the casing study the buffers standing out of the casing cost 0.22 m² of drag area (about Cd 0.05), a little above the estimate here. Covering them with long end caps removed it and saved about 15 % of the casing's drag; a first pair of short caps gained nothing. Model output, coarse and unvalidated ([CASING.md](CASING.md)).

Simulator cost of drag (uncapped, to the end of the bank, HEAVY set): [Verified]

| Cd | Time to 170 mph | Peak speed |
|---|---|---|
| 0.24 | 139.7 s | 209.3 mph |
| 0.30 | 147.0 s | 200.9 mph |
| 0.40 | 163.7 s | 188.8 mph |
| 0.50 | 193.5 s | 178.7 mph |
| **0.52 (target)** | **203.3 s** | **176.9 mph** |
| 0.60 | 340.2 s | 170.2 mph |

Each +0.01 of Cd costs 12 kW at 170 mph. In time to 170 mph it costs about 1 s between 0.24 and 0.30, about 5 s around the target and about 17 s between 0.52 and 0.60. At the target, aerodynamic drag is 85 % of the road resistance at 170 mph and only 3 % of the thrust is spare on level track; at a Cd of 0.54 none is. A headwind of 1.3 m/s (3 mph) on level track, or 5.9 m/s (13 mph) down the bank, also leaves none. [Verified: `stoke_bank_sim.py`, `risk_numbers.py`, `wind_study.py`]

**Mitigation.** Shroud or retract the buffers for the record run (the casing's removable end caps do this; rescue and towing need the buffers for non-record running), close the aperture gaps (the casing's skirts fair the bogies), and measure Cd in a tunnel. **Residual: medium to high** until measured. The 0.52 target asks less of the shape than rev E's 0.30, but it is undemonstrated, and a true figure only a little above it costs the 170 on level track.

### 7.2 Crew layout and clear height

**Cause.** The cab is over the leading bogie with a raised floor (top at z = 1.00 m). Under the original 1.88 m roof the clear height was under 0.9 m, as the spec says, and the crew had to lie back. The cockpit variant raises a canopy to 2.10 m above the rail ([CAB_VARIANT.md](CAB_VARIANT.md)).

**Layout.** [Verified from the CAD, `steam170_cad.py --skip-build`, for the assumed figure]
- Clear height over the seats is **1.07 m (42 in)**, with **101 mm** above the helmet.
- Two 1.88 m adults sit side by side (trunk 55°, thighs 18° and feet 55° above horizontal), from x = 2.47 m to 4.02 m. The cab's back wall is at x = 2.36 m, and the instrumentation sits in two low racks beside the crew.
- The CAD fails the build if the figure leaves its boxes, a box comes within 20 mm of the floor, roof, side wall or back wall, or the helmet has less than 75 mm above it. The tightest crew box is 50 mm from the roof.
- The forward view from the eye point through the windscreen is about 12° down to 16° up.
- An escape hatch panel in the canopy roof, a second way out through a hatch in each side of the cab, and a 0.62 m crush zone at each end.
- The [Formula 1 design](F1_COCKPIT.md): a roll hoop and head restraints behind the heads, a halo bar and a front hoop, and the crew's own air. A 1.25 m [crush nose](REAR_CAB.md#the-crush-nose-instead) sits in the front end cap.

**What this does not show.** It is a space check, not a cab design. Thigh and foot lengths follow a published stature table ([Healthcare 10(10):2054](https://pmc.ncbi.nlm.nih.gov/articles/PMC9602786/)); the other body dimensions and all angles are assumptions [Unverified]. There are no designed seats, controls, access or escape route (the hatch is a drawn panel), no heat or noise protection beside a 69 bar plant, and the crash absorbers, hoops and crush nose are space and mass only: none is sized. Sightlines have not been compared with any driving-cab standard.

**Mitigation.** A full-scale mock-up with crew before the cab shape is frozen, including getting out. **Residual: high** for a crewed run until a mock-up, a tested way out and heat protection exist.

### 7.3 Brake energy at 175 mph

**Cause.** The vehicle holds 65.5 MJ of translational energy at 175 mph (78.2 m/s), 70.7 MJ with +8 % rotating inertia. The brake is adhesion-limited at high speed, where μ is low. [Verified: `stoke_bank_sim.py` section 7]

**Quantified effect.** Model: 2.0 s application delay, then disc braking limited by 0.90 × μ(v) with the load-transfer penalty, capped at 30 kN, with aerodynamic drag (credited at no more than Cd 0.30), rolling drag and a drag parachute (drag area 2.5 m², assumed, out after 3 s), no dynamic brake. [Verified]

| Case | Stopping distance | Time | Mean deceleration | Per-disc energy | Adiabatic peak |
|---|---|---|---|---|---|
| Dry, μ₀ 0.15 | **3.04 km (1.89 mi)** | 79 s | 0.100 g | 5.99 MJ | 286 °C |
| Damp, μ₀ 0.10 | 3.91 km (2.43 mi) | 106 s | 0.075 g | 5.26 MJ | 254 °C |
| Wet, μ₀ 0.075 | 4.60 km (2.86 mi) | 130 s | 0.062 g | 4.71 MJ | 229 °C |
| Dry, parachute failed | **3.62 km (2.25 mi)** | 90 s | 0.089 g | 7.14 MJ | 338 °C |
| Damp, parachute failed | 4.90 km (3.05 mi) | 125 s | 0.064 g | 6.59 MJ | 313 °C |
| Wet, parachute failed | 6.01 km (3.73 mi) | 156 s | 0.051 g | 6.13 MJ | 293 °C |

- Energy split on the dry case: discs 47.9 MJ, parachute 11.7 MJ, aerodynamic 7.4 MJ, rolling 3.6 MJ. Eight ventilated discs of 45 kg friction ring each (360 kg in total) absorb 5.99 MJ each, or 7.14 MJ if the parachute fails: size them for that.
- The adiabatic peak ignores conduction, cooling, hot bands and the rise of cp with temperature, so the real surface peak is higher. A thermal disc model is required before any design. Rough cool-down times are in [COOLING.md](COOLING.md#brakes). The 360 kg of friction rings sits inside the 1,750 kg per bogie allowance. Whether it fits there is not checked. [Unverified]
- After the stop the discs give off their heat 22 cm under the floor, below the crew at the front and the fuel tank, vaporiser and batteries at the rear. A first estimate puts that floor at about 60 to 80 °C with nothing added. A thin insulating blanket on it is [suggested](COOLING.md#keeping-the-heat-off-the-floor), and [brake drums](COOLING.md#brake-drums-after-mclarens-2025-formula-1-car) are another way to steer the heat away. [Unverified]
- The launch clutch dissipates 9.94 MJ, more than one disc's braking energy, so its cooling and thermal-cycling problem is at least as big.
- On wet rail the stop is 51 % longer with the parachute and 66 % longer without it. The run needs run-off distance for the failed-parachute case beyond the 13 mile model bank, or a speed-dependent abort point.

**Mitigation.** Thermal disc model with realistic cp(T); design and prove the parachute (its drag, its release and what it does in a crosswind or under overhead wires); a defined brake-application point and a run-off length for the worst case; adhesion measurement before each run. A magnetic track brake would be a further path and was left out for its mass. **Residual: medium.**

### 7.4 Coil material at 450 °C

**Cause.** Rev E rejects 316L: it has low strength at 450 °C. Evaluate 316H, 321H and 347H first, with Incoloy 800H as an alternate only. [Reported, rev E item 7]

**What is and is not known.**
- **The design code has still not been read.** Searches did not turn up the ASME Section II Part D rows or the EN values. The figures below are second-hand, from a [supplier's article](https://www.vicsteelpipe.com/info/austenitic-stainless-steel-tubes-in-asme-sa-103445581.html) that quotes ASME Section II Part D. It gives the same value for all grades up to 500 °C and has at least one obvious typo, so treat it as indicative. [Unverified]

  | Metal temperature | Lowest of TP316H / 321H / 347H | Nominal wall needed, 25.4 mm tube |
  |---|---|---|
  | 450 °C | 83 MPa | 1.75 mm |
  | 500 °C | 76 MPa | 1.88 mm |
  | 550 °C | 64 MPa | 2.16 mm |
  | 600 °C | 42 MPa | 3.08 mm |

- **Design choice: 2.6 mm wall on the 25.4 mm tube.** 450 °C is the *steam* outlet temperature; the tube metal in the fired section runs hotter. A 2.6 mm wall needs 51 MPa, which by the table holds to about 580 °C. It would not hold at 600 °C. The temperature to hold against that is the one at the middle of the wall's thickness (assumed to be the boiler code's basis, as it is in ASME's pressure vessel rules, read second-hand; the boiler rules were not read). With the superheater facing the flame, as it first did, the estimate in section 7.8 put its hottest spot at about 578 °C there: **on the limit**. One row of water-filled tube now stands in front of it, and the hottest spot is about **516 °C**. [Verified: arithmetic, `stoke_bank_sim.py` section 1 and `boiler_sizing.py`; the metal temperature [Unverified]]
- Stabilised grades (321H and 347H) are preferred over 316H where sensitisation, intergranular corrosion and chloride stress-corrosion cracking are concerns. [Unverified: general metallurgy]
- A run fires the boilers for roughly 3 to 6 minutes in the model (203 s to 170 mph, 362 s to the end of the bank) and 11.8 minutes at the very most, and the vehicle is a single-run, low-duty machine, so the creep life needed is hours, not the 100,000 h of the usual allowable-stress basis. Thermal-cycle fatigue (20 °C to 450 °C every run) is the more likely life limiter. A short-life design basis might allow a thinner wall, but only if the approval body accepts it. [Unverified]

**Mitigation.** Before ordering tube, read the allowable stress for the chosen grade and code edition at the design metal temperature: it must be at least 51 MPa. Measure the metal temperature on the test stand, trip the burners on it, test a coil sample to burst and to thermal cycling, and control feedwater chemistry. **Residual: medium.**

### 7.5 P1: drive-line through the split feedwater tank (volume closed)

**Cause.** The rear cardan shaft passes from the gearbox rear face (x = 0.03 m) through the 0.40 m tunnel between the two tank units to the rear bogie.

**Findings.** [Verified: `steam170_cad.py --skip-build`, `mass_budget.md`]
- Geometry works: the shaft is modelled 0.11 m wide at z = 0.40-0.51 m, so it clears each tank unit by 145 mm in y and the tank and rung members by 20 mm or more.
- At the spec's 0.75 m unit width the tank was about 45 L short. Each unit is now **0.80 m wide**, leaving 40 mm to the girder. The net internal volume, less the two flange pockets, is 1.296 m³ against 1.258 m³ needed for 1,200 kg of water, 3 % ullage and 0.02 m³ of fittings (the last two assumed): **38 L to spare**.
- Not yet checked: bogie yaw and lateral travel against the shaft position, universal-joint angles, the slip joint stroke, and the tank's mountings and pipework in the 40 mm beside the girder.

**Residual: low** for capacity.

### 7.6 Endurance: 12 minutes of water at full flow

**Cause.** The feedwater is 1,200 kg and the fuel is 130 kg. At full steam flow (1.70 kg/s, 0.139 kg/s of Bio-LPG) that is **11.8 min of water** and **15.6 min of fuel**. [Verified: `stoke_bank_sim.py` section 1] This is a **single-run vehicle** that has to be refilled between runs.

**Quantified effect.** The baseline run to 170 mph (203 s) uses 346 kg of water (29 %) and 28.3 kg of fuel (22 %); on level track it takes 486 kg of water. The 175 mph-governed run to the end of the 13 mile model bank (362 s) uses 598 kg of water (50 %) and 48.9 kg of fuel (38 %). So the single-run margin is about 2 times on water. [Verified]

**What it means.**
- A record attempt that needs two runs in opposite directions (question (d)) needs a turn-round with a refill of 1,200 kg of water and 130 kg of fuel, plus clutch and disc cool-down (sections 3 and 7.3).
- Boiler warm-up and cool-down are not modelled, nor is steam consumed for auxiliaries.
- The 240 t case exhausts its water at 706 s (section 6).

**Mitigation.** Plan for refill logistics at the test site, and treat any two-way or repeat-run requirement as a programme item. **Residual: low** for one run, **medium** for a two-way timing requirement.

### 7.7 Further open items found while building the model

| Item | Finding | Status |
|---|---|---|
| P2: ballast pocket | At the spec's 1.8 m width the pocket was 116 kg short at a practical 92 % fill, so it was widened to 2.0 m. Heavier boilers, the cockpit variant, the redrawn boilers and the gas safety kit have since cut the ballast from 1,806 kg to 36 kg (39 kg with the casing, whose skin took room from the growth allowance until raising the ceiling to 20.5 t gave most of it back; 45 kg with the cooling kit; 44 kg with the safety kit and the 21.4 t ceiling; 47 kg with the yaw dampers), and the pocket is now 0.16 m long. | **Closed**, 454 kg to spare. It could not take the unused contingency as ballast. |
| Boiler mass | The spec's 1,160 kg for four boilers is not enough to hold the coil the heat transfer needs. | **Budget corrected** to 1,450 kg on a first-order estimate (7.8); 1,514 kg with the casings redrawn for a burner (7.9). |
| Wheel flange relief | The keep-out uses the tread radius. The flange tip is 28 mm further out and reaches x = ±1.215 m, so the tank faces at x = ∓1.22 m are **5 mm inside the flange**. The check passes against the tread radius only. | Each tank unit needs a pocket at least 25 mm deep and 70 mm wide in its wheel-side face (about 1 litre per unit). **Modelled in the CAD** (30 mm deep, 70 mm wide, up to z = 0.62 m); the pocketed tank clears the flange by 20 mm. The tank volume figures subtract the pocket. |
| Clutch and gearbox | With the specified centres and boxes the two meet at x = 0.72 m with zero clearance. | CAD shortens them to 0.48 m and 0.68 m with the centres unchanged. Their lengths are a CAD choice, not a design result. |
| Diffuser | No useful upsweep fits above the 0.98 m keep-out. | Omitted from the CAD. Linked to risk 2. |
| Load transfer | Under traction the **leading** bogie unloads and the trailing one carries the extra 505 kg. The spec's 10,416 / 9,584 kg figures (at its 20,000 kg) are the **braking** case. Usable adhesion falls 4.5 %, to 30.1 kN. | Documented in `mass_budget.md` section 4. |
| 1 in 200 gradient | The 13 mile, 1 in 200 bank is a model assumption. The real bank is not uniform. | The 125 mph and 170 mph times include its assistance. |
| Not modelled | In the simulator (crosswind has a separate first estimate, [WIND_AND_OPENINGS.md](WIND_AND_OPENINGS.md)): lift (a separate [first estimate](LIFT.md)), crosswind, curves, bogie hunting (a separate [first estimate](BOGIE_HUNTING.md)), boiler warm-up, turbine and clutch dynamics, wet rail in the traction run, track-circuit shunting. | Each is a risk above. |

### 7.8 Boiler sizing and mass

**Cause.** The spec allows 1,160 kg for the four boilers and gives no coil length. A first heat-transfer sizing says that is not enough.

**Method.** `boiler_sizing.py` sizes one boiler as a single tube path: finned economiser, water row, evaporator, superheater. The water row is one row of evaporator tube facing the flame; behind it the gas passes the superheater, the rest of the evaporator, then the economiser. The steam enters the superheater on the flame side and leaves from behind. (Earlier versions had the superheater facing the flame, which ran hotter.) It uses textbook correlations typed from memory, with no combustion, flow-stability or transient model. The heat-transfer formulas have since been compared with the `ht` library and the layout re-run in ThermoPower ([BOILER_SIM.md](BOILER_SIM.md)). [Unverified]

**Result,** one boiler of four:

| Section | Tube | Length | Mass | Metal: outside, averaged round the tube | Metal: hot side, middle of the wall |
|---|---|---|---|---|---|
| Economiser | 19.05 × 2.0 mm, finned | 55 m | 94 kg | 331 °C (fin tips 447 °C) | not worked out |
| Water row, facing the flame | 25.4 × 2.6 mm | 6.5 m | 10 kg | 387 °C | 398 °C |
| Evaporator | 25.4 × 2.6 mm | 51 m | 81 kg | 333 °C | 331 °C |
| Superheater | 25.4 × 2.6 mm | 17 m | 26 kg | 513 °C | **516 °C** |

With 166 kg of casing, insulation, supports and fittings (judgement), one boiler is about 380 kg and four are about **1,510 kg** (1,514 in the budget). Changing the assumptions one at a time gives about 1.4 to 1.75 t. The lightest layout in a small search of tube sizes and gas-passage heights was 1.33 t, and plain 25.4 mm bare tube throughout would be about 2.0 t.

**What changed in the original body.** Boiler mass 1,160 to 1,450 kg (before the casings were redrawn). The boiler block and thermal shield moved 0.25 m toward the cab to keep the balance. Ballast 1,806 to 1,487 kg, vertical CoG 0.778 to 0.794 m, load transfer 417 to 425 kg per bogie. Simulated times change by 0.1 s at most. The vehicle stayed at 20,000 kg at that stage (the ceiling has since been raised to 20,500 kg for the casing, see [CASING.md](CASING.md#weight-and-water), and to 21,400 kg for the [safety kit](SAFETY.md)).

**Still open.**
- **Furnace room.** The casings have been redrawn to give a burner room, which added 64 kg (included above). No burner is designed: see 7.9 and 7.10.
- **Feed pressure.** The coil drops about 12 bar, so its feed end runs near 81 bar. The economiser wall and the feed pump have to be sized for that.
- **The row facing the flame.** The superheater used to be there, on the wall's limit (578 °C at the middle of the wall, 615 °C at its outside surface, against about 580). One row of water-filled tube now stands in front of it, which brings the hottest spot in the boiler to about 516 °C (531 °C outside) with the same length of tube and the same weight; [BOILER_SIM.md](BOILER_SIM.md) compares the layouts. This holds only while that row stays wet inside: with its water film lost, its wall could run anywhere from about 550 to over 800 °C, so the burner cut-off on low feed flow (section 4) matters all the more. If the water stops with the burner lit, the simulation puts the worst case for that row past 580 °C after about 3.4 s and the superheater past it after about 9 s, so the flame has to be out within about 3 s ([BOILER_SIM.md](BOILER_SIM.md#what-if-the-feed-water-stops)). The evaporator figure assumes wetted walls too; where its film dries out it would run hotter, which is not modelled.
- The running coil holds only about 10 kg of water a boiler, against 42.5 kg in the spec. The spec's inventory, and the 60 MJ stored-energy figure, are kept as the cautious values.

**Residual: medium to high** until one boiler has been built and measured on a stand.

### 7.9 Furnace and burner: does one fit?

**Cause.** The sizing above finds the tube. Each boiler also has to burn 1.6 MW of fuel inside its casing, and no burner is designed.

**As first drawn: no.** [Verified: arithmetic, `boiler_sizing.py`; the assumptions it prints are [Unverified]]

- The tube banks took 0.60 of the 0.79 m inside each casing. The burner and its air chamber, the flame and the way out to the flue had to share the other 0.19 m, a heat release of 23 MW/m³.
- A flat, premixed surface burner would have had to give 4.3 MW/m² over the whole end of the casing, or 6.2 MW/m² over the face of the banks. One patent puts blue-flame firing at about 1.2 MW/m² and above ([US 5,520,536](https://patents.google.com/patent/US5520536A/en)); another calls 1.6 MW/m² and above high ([US 6,453,672](https://patents.google.com/patent/US6453672B1/en)). Neither gives a ceiling. A search summary of a vendor's listing says up to 10 MW/m², but the page would not open. Whether 4.3 MW/m² could be had is not established.

**Redrawn** ([BOILER_REDRAW.md](BOILER_REDRAW.md)). Two boilers share each casing, 2.34 m long, with a burner at each end firing toward a gas-tight wall in the middle. Each burner covers the end, floor and sides of a 0.40 m flame space: **1.7 MW/m²**, with 13 MW/m³ released in that space. That is about the figure the second patent calls high. **Room is shown. Combustion is not.** For scale, each boiler still takes 6.4 times the heat of one boiler in the 2009 steam car, which had 3 MW across 12 ([Wikipedia](https://en.wikipedia.org/wiki/Inspiration_(car))). [Reported]

**Services,** four boilers:

| Item | Estimate | In the layout |
|---|---|---|
| Combustion air | 2.5 kg/s (2.1 m³/s) | A grille, fan and duct each side |
| Fans | About 10 kW, assuming 2 kPa for burners and ducts on top of 0.9 kPa across the tubes | Space and 40 kg; the electricity supply is not checked |
| Flue | 4.3 m³/s at 306 °C | A roof passage for each boiler, 0.13 m² in total |
| Drag of taking the air aboard | About 190 N at 170 mph, +0.012 on Cd | In the simulator. Spare thrust at 170 mph on level track is 3 %; it would be 5 % without this drag |
| LPG vaporiser | About 51 kW of heat to turn the liquid into gas. Without it the tanks would chill and lose pressure [Unverified] | Space and 20 kg; the warmed feed water is proposed as its heat (8 kg of pipes allowed, [COOLING.md](COOLING.md)), not designed |

**Mitigation.** Ask burner makers whether this layout can be fired, then fire one casing on a stand. A round burner inside helical coils (the coil shape in the specification) would be another way; not sized. [Unverified] **Residual: high.** Every speed figure assumes this heat is released.

### 7.10 Gas safety: two burners in one casing

**Cause.** Each casing holds two boilers. As first redrawn they fired into one shared gas outlet, so if one flame went out while the other kept burning, the unburnt gas could meet the live flame and explode. [Unverified: general combustion knowledge]

**What the design now has.** [Verified from the CAD: space and mass only]
- A gas-tight wall across the middle of each casing. Each boiler is a closed chamber with its own flue to the roof.
- An explosion relief panel in the roof of each flame space, 0.26 m², venting up through a 0.22 m space to a hatch in the body roof. The burner moved from that roof to the sides to make way for it.
- A gas valve unit behind the thermal shield, and gas pipes in a sleeve along each side of the body, below the air ducts and 50 mm clear of the casing walls.
- 80 kg of mass allowances. The pumps moved 0.61 m forward to keep the balance.

**What it is meant to do. None of this is designed.** [Unverified]
- A flame detector for each burner, and two shut-off valves in series for its gas with a vent between them. Losing the flame shuts that burner's gas.
- A fan purge of each chamber before it is lit.
- All gas shut at an emergency stop, before the parachute is released.
- Gas detectors and ventilation low down, because LPG is heavier than air, and a shut-off at the tanks. A first figure for the air flow is in [COOLING.md](COOLING.md#plant-space-gas-and-the-cab).

**What it does not show.**
- The relief panels are not sized. BS EN 14994 ([gas explosion venting](https://knowledge.bsigroup.com/products/gas-explosion-venting-protective-systems)) is a place to start, and EN 12952-8 ([firing systems for water-tube boilers](https://standards.iteh.ai/catalog/standards/cen/800f0a3c-4b17-4050-b3ad-a32615c83b90/en-12952-8-2022)) for the burner side. Neither was read for this study, and whether either applies as written to boilers this small on a vehicle is not known.
- No strength check of the wall or casings, and no design of the panels, hatches or seals. A hatch must stay attached when it opens into a 170 mph airstream.
- No control system, and no assessment of how reliably one would act.
- The two flues of a casing are still side by side on the roof, so unburnt gas could still flash in the open air above them. The hatches vent upwards, which matters under overhead wires.
- One failed casing can still take out two boilers.

**Residual: high** until a competent person has designed the gas supply and burner controls, and a casing has been fired and its relief tested on a stand.

---

## 8. Performance against the rev E plausibility bands

The bands are not targets, and they were written for rev E's body and drag figure, so the model is checked against them on that body (at rev E's own 20 t) at **Cd 0.30**, without the intake drag, not on the current design. Full-model results (HEAVY resistance, 175 mph governor): [Verified: `stoke_bank_sim.py` section 6]

| Quantity | Result | Band | Position |
|---|---|---|---|
| 125 mph, time | 78.3 s | 55-62 s | +26 % beyond the upper edge |
| 125 mph, distance | 1.48 mi (2.38 km) | 1.1-1.3 mi | +14 % beyond the upper edge |
| 170 mph, time | 132.7 s | 100-130 s | +2 % beyond the upper edge |
| 170 mph, distance | 3.75 mi (6.04 km) | 3-4 mi | inside |

Only the 125 mph time is more than 25 % outside its band. The gap is explained by decomposition (same Cd, resistance, grade and lead-in in every row):

| Case | t125 | d125 | t170 | d170 |
|---|---|---|---|---|
| A: constant 788 kW at the rail, flat μ 0.15 (the bands' presumed basis) | 59.0 s | 1.22 mi | 112.9 s | 3.46 mi |
| B: A plus speed-dependent μ and load-transfer penalty | 72.0 s | 1.40 mi | 125.8 s | 3.64 mi |
| C: B plus turbine power curve and starting clutch (full model) | 78.3 s | 1.48 mi | 132.7 s | 3.75 mi |

Case A lands inside every band, so the bands assume constant rail power and flat adhesion. Most of the 125 mph gap (13 s of 19 s) comes from adhesion falling with speed and the load-transfer penalty. The rest comes from the turbine power curve, the clutch and the lower launch force of the taller gear. On rev E's body, Cd 0.24-0.40 gives 127.1 s to 144.7 s to 170 mph on the HEAVY set, so Cd 0.40 is about 11 % outside the band's upper edge. At the 0.52 target the current design gives 89.6 s to 125 mph and 203.3 s (6.61 mi) to 170 mph, 35 to 65 % beyond the bands.
