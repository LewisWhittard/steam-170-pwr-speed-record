# Steam 170-PWR (Power-to-Weight Ratio): risk register (rev E)

Preliminary open-source concept study. **Not a certified design.** No claim of affiliation with, or endorsement by, any railway operator, manufacturer or heritage body. The benchmark is referred to only as "the 1938 steam record".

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
| Hunting wavelengths, lift, stored energy, buffer drag, ballast-off case, wet braking, trailing-load power sweep | `python risk_numbers.py` |
| Boiler heat transfer, coil mass, metal temperature | `python boiler_sizing.py` |

Units are SI with imperial in brackets for the main figures. Speeds use 1 mph = 0.44704 m/s.

### Summary

| # | Risk | Headline number | Residual risk after the listed mitigation |
|---|---|---|---|
| 6 | **Record eligibility (gating)** | Four questions (a)-(d) unanswered. With a 240 t train the model peaks at 112 mph (181 km/h) as built, and still does not reach 126 mph with 3 times the power and unlimited water (peak 124.5 mph). | **High. Cannot be reduced by engineering.** |
| 1 | High-speed bogie hunting | Bogie kinematic frequency 2.6-7.4 Hz at 170 mph depending on wheel wear. No stability analysis exists. | High until tested |
| 2 | Aerodynamic lift | 3.5-13.8 kN (1.8-7.0 % of weight) at 170 mph for an assumed C_L of 0.05-0.20. | Medium to high until wind-tunnel data |
| 3 | Gear ratio and start-up clutch | 19.03 : 1. Clutch slips 26.9 s and dissipates 7.43 MJ per launch. Ratio optimum is flat. | Medium |
| 4 | PSSR 2000 and pressure equipment | About 60 MJ stored in the 170 kg boiler inventory, comparable with the vehicle's 66 MJ of kinetic energy at 175 mph. Coil stress figures are second-hand, not read from the design code. | High (programme), medium (technical) |
| 5 | Track-circuit shunting | 5,000 kg per axle, of which 372 kg per axle is removable ballast. | Low on a private test track, high on a signalled line |

Additional items (section 7): buffer-aperture drag, crew layout and clear height, brake energy at 175 mph, coil material, water tank (P1), endurance, items found while building (ballast pocket and others) and boiler sizing (7.8).

---

## 1. High-speed bogie hunting at 5 t axle load and 2.2 m wheelbase

**Cause.** Coned wheel treads steer a wheelset by creep forces. The wheelset therefore oscillates sideways at a kinematic (Klingel) wavelength set by the conicity. Above a critical speed that oscillation becomes self-excited, grows until the flanges hit the rail, and settles into a limit cycle that loads the track and the vehicle. Wear raises conicity, so a vehicle that is stable when new can hunt after a few thousand kilometres. Steam 170-PWR combines a light axle load (5,000 kg), a short bogie wheelbase (2.2 m), a design maximum of 175 mph (78.2 m/s) and no multibody model. **No stability analysis has been done in this study.** [Unverified]

**Quantified effect.** Klingel wavelength for a wheelset, L = 2π√(r₀ b / λ), and for a bogie with a rigid frame, L_bogie = L √(1 + (a/b)²). Inputs: r₀ = 0.457 m, b = 0.75 m (half the contact spacing, assumed), a = 1.10 m (half of 2.2 m). [Verified: arithmetic, `risk_numbers.py`; inputs and the conicities are [Unverified]]

| Equivalent conicity | Bogie wavelength | Bogie frequency at 125 mph | at 170 mph | Wheelset frequency at 170 mph |
|---|---|---|---|---|
| 0.05 (new) | 29.2 m (96 ft) | 1.9 Hz | 2.6 Hz | 4.6 Hz |
| 0.10 | 20.6 m (68 ft) | 2.7 Hz | 3.7 Hz | 6.5 Hz |
| 0.20 | 14.6 m (48 ft) | 3.8 Hz | 5.2 Hz | 9.2 Hz |
| 0.40 (worn) | 10.3 m (34 ft) | 5.4 Hz | 7.4 Hz | 13.1 Hz |

- The frequency at top speed moves by a factor of nearly 3 between a new and a worn profile. The design has to be stable across that whole range, or the wheels have to be re-profiled before each run.
- Free lateral play in the track is about 15 mm in total (about ±7.5 mm each side) for a 1,435 mm gauge, 1,360 mm back-to-back and 30 mm flanges. A limit cycle larger than that means flange contact. [Unverified: textbook values]
- These are kinematic numbers only. They say where the excitation sits, not whether the bogie is stable. The critical speed needs creep coefficients, primary and secondary stiffness, yaw damper rates and the bogie inertia, none of which exist yet.

**Mitigation.**
1. Multibody model (linear critical-speed eigenvalue analysis, then non-linear run on a measured rail profile) before any metal is cut.
2. Yaw dampers on every bogie (already in the spec section 3) sized by that model, with primary yaw stiffness chosen for a 5 t axle.
3. Controlled wheel and rail profile: new or re-turned wheels before each run, conicity measured, and a rail profile survey of the test track.
4. Staged speed build-up (for example 100, 125, 150 mph) with bogie-frame lateral accelerometers and a pre-agreed abort criterion.
5. Test track chosen for rail condition and straightness (also relevant to risk 6).

**Residual risk: high until tested.** The consequence is derailment at about 76 m/s. A desk study narrows the design space but cannot retire the risk. Only instrumented running, built up in steps, can.

---

## 2. Aerodynamic ground-effect lift on a light, low vehicle

**Cause.** A flat-floored body close to the ground, with fast underbody flow, can generate net lift. Steam 170-PWR weighs only 196.2 kN (20 t), so the lift-to-weight ratio is much worse than for a heavy locomotive at the same speed. Over the well between the inner axles (|x| ≤ 1.22 m) the skirts reach z = 0.20 m; elsewhere the body-mounted solids are at or above z = 0.98 m (the bogie frames and wheels are lower). No diffuser fits above the 0.98 m keep-out, so the CAD omits it. No CFD or wind-tunnel data exist. [Verified from the CAD]

**Quantified effect.** Lift = q · A_plan · C_L, with q = 3,538 Pa at 170 mph (3,749 Pa at 175 mph) and ρ = 1.225 kg/m³. C_L and A_plan are **assumed** (A_plan 17.0-19.5 m², the 8.55 m × 2.28 m rectangle being the upper bound). [Verified: arithmetic; C_L [Unverified]]

| Speed | C_L | Lift | Share of weight |
|---|---|---|---|
| 170 mph | 0.05 | 3.0-3.5 kN (307-352 kgf) | 1.5-1.8 % |
| 170 mph | 0.10 | 6.0-6.9 kN (613-703 kgf) | 3.1-3.5 % |
| 170 mph | 0.20 | 12.0-13.8 kN (1,226-1,406 kgf) | 6.1-7.0 % |
| 175 mph | 0.20 | 12.8-14.6 kN (1,299-1,490 kgf) | 6.5-7.5 % |
| 125 mph | 0.20 | 6.5-7.5 kN (663-760 kgf) | 3.3-3.8 % |

- Lift scales with v², so the penalty at 170 mph is 1.85 times that at 125 mph.
- Wheel load falls by the same share, so braking force (adhesion-limited, see section 7.3) and lateral guidance margin fall by up to about 7 % at top speed for C_L 0.20. Traction is not the concern: the simulator shows 179 % adhesion margin at 170 mph.
- If the centre of pressure lies ahead of the CoG (assumed), lift also unloads the leading bogie. For C_L 0.20 at 170 mph and a centre of pressure 1.0 m ahead of the CoG, about 251 kg moves off the leading bogie (126 kg at 0.5 m). The static load transfer at the adhesion limit is 425 kg, so the two add. [Verified: arithmetic]
- The simulator does not include lift, crosswind or pitch.

**Mitigation.**
1. Moving-belt wind-tunnel test or CFD with ground simulation of the underbody, skirts and well, before freezing the shell.
2. Underbody shaping: the well is the only low volume, so the diffuser and skirt design must be done there. The present omission of a diffuser is a CAD limitation, not a design decision.
3. Trim: nose-down centre-of-pressure placement, small downforce devices (each costs drag).
4. Ballast (1,487 kg) helps only if it is kept. It does not help with the pitch moment.
5. Speed build-up with wheel-load or suspension-deflection instrumentation.

**Residual risk: medium to high** until measured C_L is available. The estimate spans a factor of 4 in lift.

---

## 3. Gear ratio selection and start-up clutch

**Cause.** An impulse turbine develops its maximum torque at standstill and falls linearly with speed (torque ∝ 1 − ν, power ∝ 4ν(1 − ν), where ν = N/N₀ and N₀ is twice the speed N_opt of best efficiency). With a fixed gear ratio and no clutch, turbine speed is locked to road speed: at 30 mph the turbine would turn at only 5,333 rpm (ν = 0.11). So a starting clutch is mandatory. [Verified: `stoke_bank_sim.py` section 2]

**Quantified effect (baseline: Cd 0.30, HEAVY resistance).** [Verified: `stoke_bank_sim.py` sections 2-4]

- **Selected ratio 19.03 : 1.** N_opt = 24,000 rpm is reached at 135 mph (217 km/h). Axle speed at 170 mph is 1,588 rpm.
- **Turbine speed range** over the run: 9,600 rpm (clutch-held, 0.40 N_opt) to 30,898 rpm (1.29 N_opt). At 170 mph the turbine turns at 30,222 rpm (ν = 0.63) and delivers 835 kW (93 % of rated).
- **Ratio optimum is flat.** Time to 170 mph: 130.8 s at 130 mph design speed, 130.3 s at 135, 130.5 s at 140, 132.7 s at 150. It is 200.2 s at 100 mph design speed. A ±5 mph change in design speed costs under 1 s, so the ratio can be chosen for mechanical reasons.
- **Clutch heat is the sensitive variable.** Lock-up at 0.30 N_opt: 4.2 MJ, 129.6 s to 170 mph. At 0.40 (selected): 7.43 MJ, 130.3 s. At 0.65: 20.0 MJ, 135.1 s.
- **Duty at the selected lock-up:** the clutch slips for 26.9 s up to 54 mph (87 km/h). Heat 7.43 MJ, peak slip power 548 kW, mean 276 kW. For an 80 kg steel pack (cp 500 J/kgK) the adiabatic rise is 186 K per launch. That needs forced oil cooling and a cool-down interval.
- **Launch torque.** The clutch carries 570 N·m at 9,600 rpm, 1.6 times the 356 N·m rated shaft torque at N_opt. At the axles the launch is 9.54 kN·m in total, 2.39 kN·m per axle. The gearbox, cardans and final drives are sized by this launch torque, not by the cruise torque. [Verified: `risk_numbers.py`]
- **Launch is power-limited on dry rail** (20.9 kN against 28.23 kN usable adhesion) but becomes **adhesion-limited on damp rail**: usable adhesion is 19.1 kN at μ₀ 0.10 and 14.4 kN at μ₀ 0.075. Wheel-slip protection is then in the launch path.
- **Turbine rotor.** The full isentropic drop of 879 kJ/kg gives a spouting velocity of 1,326 m/s. With textbook blade-speed ratios the wheel diameter comes out at about 0.26 m (velocity-compounded) to 0.37 m (two pressure stages), with tip speeds of about 330-470 m/s at 24,000 rpm and up to about 600 m/s at 1.29 N_opt. The 0.8 × 0.5 × 0.5 m turbine box leaves little room for casing, nozzle ring and exhaust around a 0.37 m wheel. [Unverified: blade-speed ratios; no rotor-stress or critical-speed analysis]

**Mitigation.**
1. Wet multi-plate clutch with forced oil cooling and a thermal model built from the 7.43 MJ launch duty, plus a defined cool-down time between runs. A fluid coupling is the alternative in the spec. Its slip heat and torque curve are not modelled here.
2. Wheel-slip protection and torque limiting in the launch.
3. Freeze the ratio late. It costs under 1 s over a ±5 mph change, so choose it from gearbox and rotor limits.
4. Rotor-dynamic and stress analysis at 31,000 rpm, with an overspeed trip and a throttle governor. The simulator already caps the run at 175 mph.
5. Torsional vibration analysis of the whole drive line, including the clutch lock-up transient.

**Residual risk: medium.** The performance impact of the ratio is small. The risk sits in clutch cooling, lock-up transient loads and rotor mechanics, none of which are modelled.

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

  A flooded coil is the only case that fits in a boiler of this size, so about **60 MJ** is the figure to use. For comparison, the vehicle's kinetic energy at 175 mph is 66.1 MJ.
- **Dry-out.** Each boiler is fired at about 1.36 MW (5.44 MW into steam in total [Verified: sim section 1]). *Illustrative only:* on the sizing in section 7.8 each coil is about 129 m (423 ft) long and 212 kg, and with no feed and no steam cooling it would heat at about 12.8 K/s (23 °F/s) on average, faster where the flux is highest. The conclusion that matters is that feed-loss protection must act within seconds. [Unverified]
- **Coil wall.** Tube 25.4 × 2.6 mm in the evaporator and superheater (economiser 19.05 × 2.0 mm, finned), design pressure 7.58 MPa (1.1 × working) at the outlet. With 12.5 % mill tolerance, 12 % bend thinning and 0.3 mm wastage, the 2.6 mm wall needs an allowable stress of at least 51 MPa at the design metal temperature. By the second-hand figures in section 7.4 that holds to about 580 °C. Steam velocity at the outlet is 60 m/s. [Verified: arithmetic; the stresses [Unverified]]

**Mitigation.**
1. Engage a conformity-assessment body and the regulator at concept stage, and agree the design code and the approach to a short-life, low-duty design basis before detailed design.
2. Feed-loss, over-temperature and over-pressure protection with independent trips (burner cut-off on low feed flow and on coil-metal temperature), plus safety valves sized for the full 1.7 kg/s.
3. Burner-management system for the LPG firing. The LPG tank sits in the rear overhang at x = -3.55 m.
4. Water quality control (demineralised feedwater) for the austenitic coils; see section 7.4.
5. Hydrostatic and burst testing of a coil sample.

**Residual risk: high for the programme, medium technically.** Certification is a long, costly process and the vehicle has no precedent to follow. It is also the item most likely to fix the schedule.

---

## 5. Track-circuit shunting of a light vehicle

**Cause.** Track circuits detect a vehicle through the low-resistance path its wheelsets form across the rails. A light vehicle, with few axles and contaminated or oxidised rail heads, can fail to shut the circuit reliably, leaving the signalling system showing the line as clear while the vehicle occupies it. Disc-only braking (the case here) provides no tread cleaning. [Unverified: general knowledge; no network standard was read]

**Quantified effect.**
- Axle load is 5,000 kg and the vehicle has 4 axles (20,000 kg). 1,487 kg of that is removable ballast, so without it the axle load is 4,628 kg (-7.4 %). [Verified: `mass_budget.md`, `risk_numbers.py`]
- The simulator's dry-rail run is *faster* without the ballast: 124.8 s to 170 mph against 130.3 s, and 72.5 s to 125 mph against 74.4 s. The ballast costs about 5.5 s. It is carried for shunting and adhesion margin, not for performance. Usable launch adhesion falls from 28.23 kN to 26.13 kN. [Verified: `risk_numbers.py`]
- Any minimum axle load or wheel-rail contact requirement that the infrastructure manager applies is **[Unverified]**. No value is quoted here.

**Mitigation.**
1. Run on a test track without track-circuit detection, or with axle counters or temporary protection (also needed for risk 1 and risk 6).
2. Keep the ballast fitted for any run on a signalled line. The 20 t operating mass is a ceiling in the spec, so adding mass is not free.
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
| (c) | Is a 20 t vehicle a "locomotive"? | It may be classed as a steam-powered vehicle. |
| (d) | What timing method is accepted? Peak or sustained, GPS plus trackside, number of runs, direction. | Decides the test site, the instrumentation and whether a second run in the opposite direction, with a refill, is needed. |

The 1938 benchmark and its figures, as given in rev E section 2: 125 mph (201.16 km/h) ratified, a brief 126 mph (202.77 km/h) reading, a later re-examination suggesting about 124 mph (199.55 km/h), timed over 402 m. These are carried over with the tags in the spec and were not re-read from the source in this work. The target is to exceed 126 mph.

**Quantified effect.**
- **Question (b), 240 t trailing load, first screen.** With coach resistance assumed (1.5 N/kN plus 0.03 N/kN per m/s, plus an extra CdA of 2.4 m²) and the adhesion of a 20 t vehicle:
  - As built (1,200 kg water): **peak 112.2 mph (180.6 km/h), water exhausted at 724 s, 126 mph never reached.**
  - Scaling rated power and steam flow together by 2 or 3 does not help: peak 112.5 mph, water exhausted at 692 s. The run is limited by water and, once power is raised, by adhesion (2 times and 3 times the power give the same result), not by power.
  - With unlimited water and fuel and 1 to 3 times the power, the peak over the 13 mile model bank is 122.2 to 124.5 mph. 126 mph is still not reached.
  - Energy check: 434 MJ of kinetic energy at 126 mph against 556 MJ at the rail from all 1,200 kg of water (6.84 kg/kWh, 88 % transmission), before any resistance or clutch loss. [Verified: `risk_numbers.py`; the coach resistance is [Unverified]]
  - **If the record body requires a train, Steam 170-PWR as specified is not a candidate.** It would need more adhesion weight and more water, which is a different vehicle.
- **Question (d), timing.** The 402 m timed section takes 7.1 s at 126 mph (56.3 m/s) and 5.3 s at 170 mph (76.0 m/s). The modelled vehicle reaches 126 mph at 75.2 s and 2.34 km (1.45 mi) and 170 mph at 130.3 s and 6.06 km (3.76 mi) on the model bank. [Verified: `stoke_bank_sim.py`; the bank gradient is a model assumption]
- **UK network.** The main line is limited to 125 mph, so a test track or overseas site is needed [Reported, rev E section 2], plus regulator approval and certification (risk 4).

**Mitigation.** There is no engineering mitigation. The only action is administrative:
1. Send the four questions to the record body in writing, quote the 'what makes a record' and 'how are records measured' guidance in the answer, and publish the reply in the repository.
2. Do not commit hardware spend before the reply.
3. Decide in advance what the project is if the answer is no: a technology demonstrator with an independent speed measurement.

**Residual risk: high.** It is outside the project's control and it can end the record purpose of the project in one letter.

---

## 7. Additional items

### 7.1 Buffer-aperture drag

**Cause.** UK oval buffers (4 in total, centre 1.05 m above rail) and screw couplings have to be present for rail-running, rescue and towing. Rev E calls for them to be shrouded or retractable in the nose and tail fairings. **The CAD shows them extended.** The shroud and retract mechanism is not modelled. [Verified: `steam170_cad.py` notes]

**Quantified effect.** Each head is an oval 0.370 × 0.280 m (CAD solids, elliptical), so two heads at the leading end present 0.163 m² of frontal area (the earlier box placeholder gave 0.207 m²). With an assumed flat-plate Cd of 0.8-1.2, that adds CdA 0.13-0.20 m², which is **ΔCd +0.032 to +0.048** on A = 4.1 m². That is 11-16 % of the baseline CdA (1.23 m²). It would add 35-53 kW at 170 mph, against 437 kW total road power. [Verified: arithmetic; plate Cd [Unverified]]

Simulator cost of drag (uncapped, to the end of the bank, HEAVY set): [Verified]

| Cd | Time to 170 mph | Peak speed |
|---|---|---|
| 0.24 | 124.4 s | 207.5 mph |
| 0.30 | 130.3 s | 200.0 mph |
| 0.36 | 137.4 s | 193.4 mph |
| 0.40 | 143.2 s | 189.3 mph |
| 0.50 | 164.4 s | 180.3 mph |

Each +0.01 of Cd costs about 1.0 s to 170 mph between Cd 0.24 and 0.30, rising to about 2.1 s between 0.40 and 0.50, and 11 kW at 170 mph. At Cd 0.50 (exposed bogies and buffer apertures), the uncapped peak on the model bank is only 5 mph above the 175 mph design maximum. Aerodynamic drag is 76 % of the road resistance at 170 mph.

**Mitigation.** Shroud or retract the buffers for the record run (rescue and towing need them for non-record running), close the aperture gaps, fair the bogies, and measure Cd in a tunnel. **Residual: medium**, as the Cd 0.30 baseline depends on the shroud existing and working.

### 7.2 Crew layout and clear height in a 1.88 m body

**Cause.** The cab is over the leading bogie with a raised floor (top at z = 1.00 m). Above it the roof is at 1.88 m, less the 30 mm shell, so the clear height is under 0.9 m, as the spec says. An adult cannot sit upright; the crew have to recline.

**Layout.** [Verified from the CAD, `steam170_cad.py --skip-build`, for the assumed figure]
- Clear height is **0.85 m (33.5 in)** at the rear of the cab, falling to **0.52 m (20.5 in)** at the windscreen, where the nose roof slopes down to 1.30 m at the tip.
- Two 1.88 m adults sit side by side, semi-reclined (trunk 40° and thighs 20° above horizontal), from x = 2.38 m to 4.14 m, with their lower legs and feet forward under the nose. The cab's back wall moved 0.42 m toward the middle (x = 2.33 m) and the instrumentation moved into two racks beside the crew.
- The CAD fails the build if the figure leaves its boxes or a box comes within 20 mm of the floor, roof, side wall or back wall. The tightest gap is **22.5 mm**, at the feet. The feet fit only with the ankles pointed (feet 40° above horizontal).
- The forward view from the eye point through the windscreen is about 6° down to 8° up.

**What this does not show.** It is a space check, not a cab design. Thigh and foot lengths follow a published stature table ([Healthcare 10(10):2054](https://pmc.ncbi.nlm.nih.gov/articles/PMC9602786/)); the other body dimensions and all angles are assumptions [Unverified]. There are no seats, controls, access or escape route, heat or noise protection beside a 69 bar plant, or crash structure, and the only allowance for a helmet is the 0.14 m head radius. Sightlines have not been compared with any driving-cab standard. The deck over the bogies is only 20 mm deep, so seat mountings and insulation have to come out of the same clear height.

**Mitigation.** A full-scale mock-up with crew before the cab shape is frozen. If the mock-up fails, the fallbacks are a single crew member, remote or uncrewed driving, or a different height. **Residual: high** for a crewed run until a mock-up and an escape route exist.

### 7.3 Brake energy at 175 mph

**Cause.** The vehicle holds 61.2 MJ of translational energy at 175 mph (78.2 m/s), 66.1 MJ with +8 % rotating inertia. The brake is adhesion-limited at high speed, where μ is low. [Verified: `stoke_bank_sim.py` section 7]

**Quantified effect.** Model: 2.0 s application delay, then disc braking limited by 0.90 × μ(v) with the load-transfer penalty, capped at 30 kN, with aerodynamic and rolling drag, no dynamic brake. [Verified]

| Case | Stopping distance | Time | Mean deceleration | Per-disc energy | Adiabatic peak |
|---|---|---|---|---|---|
| Dry, μ₀ 0.15 | **3.61 km (2.25 mi)** | 90 s | 0.089 g | 6.68 MJ | 317 °C |
| Damp, μ₀ 0.10 | 4.90 km (3.04 mi) | 124 s | 0.064 g | 6.16 MJ | 294 °C |
| Wet, μ₀ 0.075 | 6.00 km (3.73 mi) | 156 s | 0.051 g | 5.73 MJ | 275 °C |

- Energy split on the dry case: discs 53.4 MJ (81 %), aerodynamic 8.5 MJ, rolling 4.2 MJ. Eight ventilated discs of 45 kg friction ring each (360 kg in total) absorb 6.68 MJ each.
- The adiabatic peak ignores conduction, cooling, hot bands and the rise of cp with temperature, so the real surface peak is higher. A thermal disc model is required before any design. The 360 kg of friction rings sits inside the 1,750 kg per bogie allowance. Whether it fits there is not checked. [Unverified]
- The launch clutch dissipates 7.43 MJ, about the same as one disc's braking energy, so the cooling and thermal-cycling problems are similar in size.
- The stopping distance on wet rail is 66 % longer. The run needs run-off distance beyond the 13 mile model bank, or a speed-dependent abort point.

**Mitigation.** Thermal disc model with realistic cp(T); a second, independent braking path such as a track brake or a drag device; a defined brake-application point and a run-off length for the worst-case adhesion; adhesion measurement before each run. **Residual: medium.**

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

- **Design choice: 2.6 mm wall on the 25.4 mm tube.** 450 °C is the *steam* outlet temperature; the tube metal in the fired section runs hotter, 538 °C at the superheater's hot end on the estimate in section 7.8. A 2.6 mm wall needs 51 MPa, which by the table holds to about 580 °C. It would not hold at 600 °C. [Verified: arithmetic, `stoke_bank_sim.py` section 1; the metal temperature [Unverified]]
- Stabilised grades (321H and 347H) are preferred over 316H where sensitisation, intergranular corrosion and chloride stress-corrosion cracking are concerns. [Unverified: general metallurgy]
- A run fires the boilers for roughly 2 to 6 minutes in the model (130 s to 170 mph, 348 s to the end of the bank) and 11.8 minutes at the very most, and the vehicle is a single-run, low-duty machine, so the creep life needed is hours, not the 100,000 h of the usual allowable-stress basis. Thermal-cycle fatigue (20 °C to 450 °C every run) is the more likely life limiter. A short-life design basis might allow a thinner wall, but only if the approval body accepts it. [Unverified]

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

**Quantified effect.** The baseline run to 170 mph (130 s) uses 218 kg of water (18 %) and 17.9 kg of fuel (14 %). The 175 mph-governed run to the end of the 13 mile model bank (348 s) uses 422 kg of water (35 %) and 34.6 kg of fuel (27 %). So the single-run margin is about 2.8 times on water. [Verified]

**What it means.**
- A record attempt that needs two runs in opposite directions (question (d)) needs a turn-round with a refill of 1,200 kg of water and 130 kg of fuel, plus clutch and disc cool-down (sections 3 and 7.3).
- Boiler warm-up and cool-down are not modelled, nor is steam consumed for auxiliaries.
- The 240 t case exhausts its water at 724 s (section 6).

**Mitigation.** Plan for refill logistics at the test site, and treat any two-way or repeat-run requirement as a programme item. **Residual: low** for one run, **medium** for a two-way timing requirement.

### 7.7 Further open items found while building the model

| Item | Finding | Status |
|---|---|---|
| P2: ballast pocket | At the spec's 1.8 m width the pocket was 116 kg short at a practical 92 % fill, so it is now 2.0 m wide: 0.180 m³, 1,878 kg at 92 %. The heavier boilers (7.8) have since cut the ballast to 1,487 kg. | **Closed**, 391 kg to spare. It still could not take all the unused contingency as ballast. |
| Boiler mass | The spec's 1,160 kg for four boilers is not enough to hold the coil the heat transfer needs. | **Budget corrected** to 1,450 kg on a first-order estimate (7.8). |
| Wheel flange relief | The keep-out uses the tread radius. The flange tip is 28 mm further out and reaches x = ±1.215 m, so the tank faces at x = ∓1.22 m are **5 mm inside the flange**. The check passes against the tread radius only. | Each tank unit needs a pocket at least 25 mm deep and 70 mm wide in its wheel-side face (about 1 litre per unit). **Modelled in the CAD** (30 mm deep, 70 mm wide, up to z = 0.62 m); the pocketed tank clears the flange by 20 mm. The tank volume figures subtract the pocket. |
| Clutch and gearbox | With the specified centres and boxes the two meet at x = 0.72 m with zero clearance. | CAD shortens them to 0.48 m and 0.68 m with the centres unchanged. Their lengths are a CAD choice, not a design result. |
| Diffuser | No useful upsweep fits above the 0.98 m keep-out. | Omitted from the CAD. Linked to risk 2. |
| Load transfer | Under traction the **leading** bogie unloads and the trailing one carries the extra 425 kg. The spec's 10,416 / 9,584 kg figures are the **braking** case. Usable adhesion falls 4.1 %, to 28.23 kN. | Documented in `mass_budget.md` section 4. |
| 1 in 200 gradient | The 13 mile, 1 in 200 bank is a model assumption. The real bank is not uniform. | The 125 mph and 170 mph times include its assistance. |
| Not modelled | Lift, crosswind, curves, bogie hunting, boiler warm-up, turbine and clutch dynamics, wet rail in the traction run, track-circuit shunting. | Each is a risk above. |

### 7.8 Boiler sizing and mass

**Cause.** The spec allows 1,160 kg for the four boilers and gives no coil length. A first heat-transfer sizing says that is not enough.

**Method.** `boiler_sizing.py` sizes one boiler as a single tube path with three sections (finned economiser, evaporator, superheater), the gas passing superheater, evaporator, then economiser. It uses textbook correlations typed from memory and not checked against a source, with no combustion, flow-stability or transient model. [Unverified]

**Result,** one boiler of four:

| Section | Tube | Length | Mass | Metal temperature |
|---|---|---|---|---|
| Economiser | 19.05 × 2.0 mm, finned | 55 m | 94 kg | 331 °C (fin tips 447 °C) |
| Evaporator | 25.4 × 2.6 mm | 60 m | 95 kg | 379 °C |
| Superheater | 25.4 × 2.6 mm | 14 m | 23 kg | 538 °C |

With 150 kg of casing, insulation, supports and fittings (judgement), one boiler is about 360 kg and four are about **1,450 kg**. Changing the assumptions one at a time gives about 1.3 to 1.7 t. The lightest layout in a small search of tube sizes and gas-passage heights was 1.27 t, and plain 25.4 mm bare tube throughout would be about 1.9 t.

**What changed in the design.** Boiler mass 1,160 to 1,450 kg. The boiler block and thermal shield moved 0.25 m toward the cab to keep the balance. Ballast 1,806 to 1,487 kg, vertical CoG 0.778 to 0.794 m, load transfer 417 to 425 kg per bogie. Simulated times change by 0.1 s at most. The vehicle stays at 20,000 kg.

**Still open.**
- **Furnace room.** The tube banks take 0.16 of the 0.29 m³ inside each casing. What is left means about 12 MW/m³ of heat release, which is very intense for a burner. No burner, gas path or flue outlet is designed.
- **Feed pressure.** The coil drops about 12 bar, so its feed end runs near 81 bar. The economiser wall and the feed pump have to be sized for that.
- **Superheater metal** at 538 °C is only about 40 K below what the 2.6 mm wall covers on the second-hand stresses. Poor feed control or uneven firing could exceed it. The evaporator figure assumes wetted walls; where the water film dries out it would run hotter, which is not modelled.
- The running coil holds only about 10 kg of water a boiler, against 42.5 kg in the spec. The spec's inventory, and the 60 MJ stored-energy figure, are kept as the cautious values.

**Residual: medium to high** until one boiler has been built and measured on a stand.

---

## 8. Performance against the rev E plausibility bands

The bands are not targets. Full-model results, baseline (Cd 0.30, HEAVY resistance, 175 mph governor): [Verified: `stoke_bank_sim.py` section 6]

| Quantity | Result | Band | Position |
|---|---|---|---|
| 125 mph, time | 74.4 s | 55-62 s | +20 % beyond the upper edge |
| 125 mph, distance | 1.42 mi (2.29 km) | 1.1-1.3 mi | +9 % beyond the upper edge |
| 170 mph, time | 130.3 s | 100-130 s | +0.2 % beyond the upper edge |
| 170 mph, distance | 3.76 mi (6.06 km) | 3-4 mi | inside |

No result is more than 25 % outside a band. The gap is explained by decomposition (same Cd, resistance, grade and lead-in in every row):

| Case | t125 | d125 | t170 | d170 |
|---|---|---|---|---|
| A: constant 788 kW at the rail, flat μ 0.15 (the bands' presumed basis) | 59.0 s | 1.22 mi | 112.9 s | 3.46 mi |
| B: A plus speed-dependent μ and load-transfer penalty | 72.0 s | 1.40 mi | 125.8 s | 3.64 mi |
| C: B plus turbine power curve and starting clutch (full model) | 74.4 s | 1.42 mi | 130.3 s | 3.76 mi |

Case A lands inside every band, so the bands assume constant rail power and flat adhesion. Most of the 125 mph gap (13 s of 15 s) comes from adhesion falling with speed and the load-transfer penalty. The rest comes from the turbine power curve and the clutch. Across Cd 0.24-0.40 the 170 mph time runs from 124.4 s to 143.2 s on the HEAVY set, so Cd 0.40 is about 10 % outside the band's upper edge.
