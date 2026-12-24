# Steam 170-PWR — independent technical peer review

**12 December 2026 · Revision `d5329bf` · Review by OpenAI Codex**

**Recommendation — continue the paper study with major revisions.** The model reproduces the published acceleration times. The strongest reason to keep developing the concept is that the arithmetic works under the declared assumptions. The strongest reason to withhold a feasibility claim is how little those assumptions can change before the level-track result disappears. A 2% reduction in shaft power adds 5.1 km to the run-up. A 3% reduction leaves insufficient thrust to hold 170 mph on the level.

This is an independent computational and documentary review by an AI assistant. It covers the current 21.4 t configuration described in [DETAILS.md](DETAILS.md), including the casing, yaw dampers and front water row. It provides no professional engineering sign-off, operating limits or authority to build or test. The working rev E specification was unavailable, so conformity to it remains unassessed.

## What held up

I reran the acceleration simulation and separately integrated the published force equations over speed. The second calculation used no project acceleration solver. Both calculations describe the same hypothetical vehicle in still air, with the heavier resistance set and a drag coefficient of 0.52 on 4.45 m².

| From rest | Published and reproduced | Separate integration |
|---|---:|---:|
| 126 mph, model bank | 90.8 s · 2.87 km | 90.78 s · 2,875 m |
| 126 mph, level | 92.7 s · 2.98 km | 92.75 s · 2,980 m |
| 170 mph, model bank | 203.3 s · 10.64 km | 203.26 s · 10,642 m |
| 170 mph, level | 286.1 s · 16.66 km | 286.13 s · 16,656 m |

The level run consumed 486.43 kg of water and 39.80 kg of fuel by 170 mph. The default dry, level stop from 175 mph reproduced 3.04 km with the parachute and 3.62 km without. These are numerical checks under the stated model assumptions.

Three practices are worth retaining. The [front page](README.md) keeps the optimistic airflow result out of the baseline. The [boiler study](BOILER_SIM.md) discloses failed solver runs and checks water conservation. The [plan](PHASED_PLAN.md) puts record eligibility first. Whether a solo turbine vehicle qualifies remains open, and the project's own 240 t trailing-load case misses even 126 mph.

## Findings that change decisions

### 1. The proposed plant test can pass while the vehicle misses its target

**High priority.** [Stage 1](PHASED_PLAN.md#L56) proposes accepting shaft power within 15% of the model at the turbine's best speed. That point corresponds to **150 mph**. The 895 kW shaft rating is an input. [The cycle calculation](stoke_bank_sim.py#L240) derives the efficiency needed to deliver it. It supplies no independent evidence that the turbine can do so.

At 170 mph the [drive curve](stoke_bank_sim.py#L404) gives 773.6 kW at the rail, below the 787.6 kW peak. Body drag, mechanical resistance and intake drag require 751.1 kW. The remaining **22.5 kW** is just 296 N at this speed.

I varied only rated shaft power, retaining the curve shape, steam flow, mass, drag and level track. The track ends at 22.921 km in this test. These are sensitivity cases, with no probability assigned.

| Shaft power relative to baseline | Net force at 170 mph | Level run-up to 170 mph | Peak within model distance |
|---|---:|---:|---:|
| 100% | +296 N | 16.66 km | 171.25 mph |
| 98% | +93 N | 21.76 km | 170.12 mph |
| 97.5% | +42 N | Target missed | 169.83 mph |
| 97% | −9 N | Target missed | 169.55 mph |
| 90% | −722 N | Target missed | 165.36 mph |

The 97.5% case shows why a positive force margin alone is insufficient. A 10% shortfall falls well inside the proposed tolerance yet misses the goal by over 4 mph. [Cooling](COOLING.md#L39) also identifies about 12.5 kW of pump and fan demand plus other loads without a defined supply. The effect on traction depends on where that power comes from.

**Revision requested.** Keep the plant comparison as a test of the model. Add a separate decision on each speed target using the measured power curve through the relevant speed range, auxiliary supply and losses, measured drag, consumables and available distance. Report which targets remain achievable when uncertainties act together.

### 2. The pressure and temperature calculations use different reference points

**High priority.** [The coil estimate](stoke_bank_sim.py#L269) uses 1.1 × 68.9 bar = **75.79 bar** to derive an indicative wall temperature of 578.8 °C. [The sizing script](boiler_sizing.py#L411) predicts a 12.21 bar water-side drop, giving **81.11 bar** at the feed end. Even after the economiser's 2.21 bar drop, the [front water row](boiler_model.mo#L243) starts near **78.90 bar** in that same steady calculation. This matters because it is the first row to cross the common 580 °C threshold in the reported worst feed-loss scenario.

The locations of peak pressure and peak temperature differ. The figures above establish a mismatch in the calculation basis. They do not establish a particular failure temperature or prove that the tube fails. The project also [identifies its material data as second-hand](engineering_challenges.md#L282).

**Revision requested.** Document pressure, temperature, tube geometry and material assumptions by section and load case. Have a qualified pressure specialist establish the applicable limits before interpreting a temperature difference as usable margin. [HSE guidance on safe operating limits](https://www.hse.gov.uk/pubns/priced/l122.pdf#page=27) provides general context. I have made no determination of regulatory applicability.

### 3. The feed-loss study measures a threshold crossing with continued firing

**High priority.** The [reported 3.4–3.7 seconds](BOILER_SIM.md#L87) describe a dry-wall scenario with sustained heat input. [Both tube models](boiler_cross_check.py#L198) use the same [hot-spot calculation](boiler_sim.py#L507). Agreement is useful evidence about sensitivity to the tube solver. It cannot independently validate the assumed flame, drying behaviour or temperature limit.

The study explicitly says the trip has never been timed. There is a further gap between identifying a crossing and showing what happens after a trip. The run does not establish the maximum temperature reached during and after shutdown. Subtracting a fraction of a second from the crossing time cannot establish that outcome.

**Revision requested.** Describe the three-second figure as an unresolved response-time hypothesis throughout the summary. Require a separate transient assessment of the complete response, including residual heating, uncertainty and the section-specific limits above. Keep the failed and incomplete runs visible alongside the successful results.

### 4. The course calculation joins three different assumptions

**High priority.** [The run plan](run_plan.py#L32) finds first arrival at the target, adds 402 m, then starts a separate braking calculation at target +3 mph. It does not calculate the speed at the end of the timed section. To test that gap, I continued the simulator's full-power equations for those 402 m on level track. This is a diagnostic case. A controller holding the target would give a different result.

| Target | Assumed braking start | Computed exit at continued full power |
|---|---:|---:|
| 127 mph | 130 mph | 131.81 mph |
| 141 mph | 144 mph | 144.08 mph |
| 170 mph | 173 mph | 170.14 mph |

At step 1 the same failed-parachute model gives **5,598 m** total instead of **5,543 m**. At step 2 the [venue table](PHASED_PLAN.md#L104) compares 141 mph to Velim's conditional maximum. Its own 144 mph braking case is 231.75 km/h, above the **230 km/h subject to prior approval** listed by [VUZ](https://www.cdvuz.cz/vuz-test-centre-velim/). The operator also lists two 1.979 km straights. Even the 3.06 km first run-up exceeds one straight. The plan already flags curves as unresolved.

**Revision requested.** Model a continuous run with an explicit timed-section control assumption. Report average timed speed, maximum speed and braking entry speed separately. Compare the full speed profile against the route and label the existing totals as illustrative lengths. No venue suitability follows from this comparison.

## Software and evidence corrections

### 5. Make both acceleration solvers agree on when a run ends

**High priority for the planning tools.** [RK4](stoke_bank_sim.py#L524) stops for water, fuel and distance. [The SciPy helper](stoke_bank_sim.py#L544) checks only target speed within 900 s. This is reasonable for a numerical comparison, but [the headwind search](run_plan.py#L40) treats any finite time as success.

| Level case | RK4 | SciPy helper |
|---|---|---|
| 100 kg usable water, deliberate boundary test | Water exhausted at 93.41 mph | Reports 170 mph at 16.66 km |
| Normal loads, 2.5 mph headwind | 169.91 mph by 22.92 km | Reports 170 mph at 24.09 km |

The still-air baseline passes both. The quoted 3 mph headwind figure is useful as an approximate force-balance limit. It gives no assurance of reaching the target within the published course. Even 1 mph increases the modelled run-up from 16.66 to 18.31 km.

**Revision requested.** Share terminal events and explicit termination reasons. Keep an unlimited-distance calculation available under a distinct name. Add both rows above as regression cases, along with the nominal case and a fuel-limited run.

### 6. Reconcile the mass state across the studies

**Medium priority.** [The wheel-load calculation](lift_study.py#L81) subtracts fuel and water use equally from both bogies. The [mass table](mass_budget.md#L37) locates both tanks aft. Assuming the removed liquids have the listed tank assembly centroids, the change in moment is 486.43 × 0.620 + 39.80 × 3.400 = **437 kg·m**. Across the 5.6 m bogie spacing, the front carries 78 kg more and the rear 78 kg less than an equal split predicts.

Changing just that load split shifted the adverse 10 mph case from 24.39% to 24.87% of standing wheel load. The broad conclusion survived this check. The actual liquid centroids remain unknown. The acceleration model also carries the full initial mass throughout.

The [ballast section](mass_budget.md#L150) already identifies a separate issue. If no contingency becomes equipment, maintaining 21.4 t would take 1,555 kg of ballast against 501 kg of practical pocket capacity. The current pocket fits the 47 kg baseline plug. Describing the pocket issue as closed needs that qualification.

**Revision requested.** Define common mass and moment cases for initial load, timed section, depleted tanks and unused contingency. Carry these through the dynamics studies, or document why each fixed-mass approximation bounds the result of interest.

### 7. Correct the clutch peak and rail force, then check lower-drag stops

**Medium priority.** The [run recorder](stoke_bank_sim.py#L493) and the equations being integrated disagree in two places.

* Peak clutch slip is sampled only above 1 m/s. At rest the model gives 895 × 4 × 0.2 × 0.8 = **572.8 kW**, all slip. The report prints 551 kW. The integrated 9.94 MJ includes launch and is unaffected by this reporting error.
* The recorded rail force omits the governor factor applied by [the equations of motion](stoke_bank_sim.py#L452). In the last recorded governed sample, available force was 9.95 kN and applied force about 9.12 kN. Record both quantities and test their equality when the governor is inactive.

The [braking model](stoke_bank_sim.py#L571) caps credited body drag at 0.30. This is cautious relative to 0.52, but the project's own lower-drag cases produce longer stops. For the same 175 mph dry, failed-parachute case I obtained 3,622 m at the cap, 3,653 m at the casing estimate and 3,714 m at Cd 0.24. The corresponding energy per disc was 7.14, 7.21 and 7.33 MJ. Carry the lower-drag cases into the [planning figures](PHASED_PLAN.md#L60) before treating 7.1 MJ as a bounding value.

### 8. Publish one current set of figures

**Editorial priority.** The generated mass report matched the tracked file line for line. Several summaries still describe earlier configurations.

| Location | Correction |
|---|---|
| [README](README.md#L39) and [mass budget](mass_budget.md#L142) | 503 kg is the **increment** over the old shell. Total skin allowance is 1,403 kg. Room below the ceiling is 7.8% of calculated mass, including 7.6% contingency and 47 kg ballast. “About 9%” predates the yaw dampers. |
| [Casing script](casing_water.py#L239) | The “now” calculation ends at 19,665 kg and 8.6% contingency. Include the 180 kg yaw equipment or label this as historical. Rename “as measured” to “CFD estimate”. |
| [Execution record](DETAILS.md#L34) | Both current checks count 242 detail shapes, versus 238 documented. The tracked STEP contains 381 `MANIFOLD_SOLID_BREP` entries and four named `coilev_front` rows. The old re-import record reports 377 solids. Refresh the import and validity check before updating its status. |

Generate the summary tables from one versioned set of inputs and results. Include the reviewable baseline requirements currently attributed to the unpublished rev E. Archive compact result files, solver completion status, tool versions and input revisions for the CFD and boiler studies so another reviewer can inspect individual cases without rebuilding the entire toolchain.

## Reproduction notes and limits

I used Python 3.11.7, NumPy 1.24.3 and SciPy 1.13.1 on Windows. All 23 Python sources parsed. The following commands completed successfully using that interpreter. I ran the mass generator in a temporary directory and compared the resulting Markdown after normalising line endings.

```text
python steam170_cad.py --skip-build
python steam170_cad.py --check-scad steam170.scad
python stoke_bank_sim.py
python run_plan.py
python boiler_sizing.py
python risk_numbers.py
python casing_water.py
python wind_study.py
python cooling_study.py
python hunting_study.py
python lift_study.py
python cockpit_study.py
python safety_study.py
```

The CAD checks covered 227 envelopes and 19,337 non-bonded pairs. The SCAD comparison matched 419 parameters and both tables. I inspected the tracked STEP as text. I did not rebuild the solids, run OpenSCAD, render the Blender scene, or rerun OpenFOAM or OpenModelica. The wind script ran without CFD result directories. I did not audit every external reference, physical assumption, record rule or standard.

For the separate integration, I used the full-power force curve with the 60 mph clutch breakpoint. Adhesion and the governor do not bind up to 170 mph in the baseline. I integrated `dt/dv = 23,112 / F_net(v)` and `dx/dv = v × dt/dv` by numerical quadrature, with force in newtons and speed in m/s. For the bank I solved for the speed at 2,000 m (49.235 m/s), then added the downhill force of 1,049.67 N. This checks the integration independently while retaining the project's physics and full-flow fuel rate.

To reproduce the main sensitivity and a boundary test from the repository root, run the following in Python.

```python
from dataclasses import replace
import stoke_bank_sim as sim

for scale in (1, .98, .975, .97, .90):
    cycle = replace(sim.Cycle(), p_shaft_w=895_000 * scale)
    p = sim.finalise(sim.Params(grade=0, cycle=cycle))
    run = sim.run_accel(p)
    print(scale, run["peak_v"] / sim.MPH, run["ev"].get("170"))

p = sim.finalise(sim.Params(grade=0, headwind=2.5 * sim.MPH))
print(p.x_end, sim.run_accel(p)["status"], sim.run_accel_scipy(p))
```

The [Ahmed-body results](CASING.md#checked-against-a-standard-test-shape) and [bogie textbook checks](BOGIE_HUNTING.md#how-far-to-trust-it) are valuable checks on specific calculations. The casing's absolute drag and the vehicle's actual stability remain unmeasured. In particular, the hunting study's 98% refers to perturbations around a selected example. The wider search found 158 of 2,000 damped combinations passed its screen. Neither fraction estimates the probability of a successful run. For the distinction between checking calculations and comparing predictions with measurements, see NASA Glenn's [verification](https://www.grc.nasa.gov/www/wind/valid/tutorial/verassess.html) and [validation](https://www.grc.nasa.gov/www/wind/valid/tutorial/valassess.html) guidance.

**Next decision.** Retain the eligibility enquiry and the proposed replay against measured vehicle data in Stage 0. In parallel, resolve the pressure basis and replace the isolated power tolerance with a complete run assessment. Those steps would tell a reviewer much more about the 170 mph goal than another refinement of the nominal acceleration time.
