# Steam 30-PWR technical review

24 December 2026 · [Study](README.md) · [Repeatable checks](steam30_cross_check.py)

**The 30 mph calculation holds up. The layout needs revision before anyone can claim the parts fit.**
At the assumed 200 W at the wheels, the model reaches 30 mph in 120 m on level track in still air.
Both brake discs intersect the chassis. The front disc also passes through the feed tank and controller.
The proposed power, braking, stability and boiler protections have no physical test evidence.
This review gives no authority to build, fire or run the car.

## What the figures support

I used the model's estimated 18.455 kg mass and 3.10 kg equivalent rotating mass. I independently
integrated the force balance over speed, splitting the calculation where the adhesion limit gives way
to the power limit. The six distances agree with the sizing script to within 0.1 m. The precision
below is for comparing calculations. The inputs are much less certain.

| Power at wheels | To 30 mph | Time | To 35 mph | Time |
|---:|---:|---:|---:|---:|
| 100 W | 332.85 m | 35.07 s | 1,569.64 m | 117.02 s |
| 200 W | 119.53 m | 15.27 s | 208.40 m | 21.35 s |
| 400 W | 82.76 m | 12.08 s | 116.10 m | 14.37 s |

Holding 30 mph takes **70.12 W** and holding 35 mph takes **99.07 W** under the sizing assumptions.
At 200 W, increasing the drag coefficient from 0.57 to 0.80 raises the distances to 127 m and 237 m.
The larger unknown is whether the engine and clutch can deliver the assumed pull across the speed range.
The calculation assumes up to 27.16 N from rest. A peak power rating alone cannot establish this.

The 200 W heat balance also checks out. The assumed 85% drive, 4.4% engine and 60% boiler efficiencies
give 235 W at the shaft, 5.35 kW into the water and 8.91 kW from the burner. The steam enthalpy agrees
with [NIST Table 3 at 2 MPa absolute and 300 °C](https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab3.pdf#page=30).
The resulting 1.81 g/s gives 325 g of water in 180 s. These are hypothetical plant requirements.

## Findings that affect the design

### 1. The brakes occupy space already used by other parts

In the saved scene `Steam30_PWR.blend`, both disc centres are 58.75 mm above the rail. Adding the
40 mm radius puts the disc tops at 98.75 mm. The plate runs from 86 to 90 mm. Both discs cross its
full thickness and project **8.75 mm above the deck**. At the front, the tank ends at x = 185 mm
and the controller starts at x = 196 mm, only 5 and 6 mm from the axle centre respectively.
At deck height the circular disc extends about 25 mm either way. The parts also overlap across the car.

Blender confirms intersections with the front cradle and one rubber block. The front brake cable
crosses the tank floor, controller and receiver. The other cable crosses the bypass servo.
The sizing checks compare selected boxes with the roof and rail. They miss these internal clashes.
Revise the brake layout first, then check the full axle movement, cable routes and body removal.

### 2. Stopping distance has no allowance for delay or reduced adhesion

| Speed | Immediate 0.15 g | One second at speed, then 0.10 g | Energy including estimated rotation |
|---|---:|---:|---:|
| 30 mph | 61.1 m | 105.1 m | 1.94 kJ |
| 35 mph | 83.2 m | 140.4 m | 2.64 kJ |

The second column uses the study's constant deceleration. The third is a sensitivity example.
Neither establishes a safe track length. The sizing script asks for a braking force equal to its
entire assumed adhesion allowance. A simplified load-transfer check at 0.15 g moves 3.5% of the
weight forward, leaving about 48.3% on the rear axle. With equal braking and ignoring other
resistance, that axle would need 13.58 N against about 13.11 N available. The single clamp-force
estimate also omits rotating inertia. Brake balance, lock-up, actuation delay and stopping
performance remain open. The quoted 20 m and 27 m radii describe a static tipping calculation only.
They cannot predict flange climb or dynamic wheel unloading.

### 3. The protection table mixes proposed functions with proven limits

Replace references to the boiler's “proven pressure” with a requirement for an independently
established safe operating envelope and suitable overpressure protection. A hydraulic test pressure
does not define the permissible working pressure or relief setting. See [HSE guidance on pressure
equipment](https://www.hse.gov.uk/pressure-systems/about.htm).

The [2018 Boiler Test Code, Volume 1 §4.4](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-1.pdf)
and [Volume 2 §2.5](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-2.pdf)
exclude flash boilers from those codes. Volume 1 directs owners to professional or commercial testing
organisations. The scope of those codes is the point to cite.

Label the illustrated 350 °C trip as **unverified**. An engine speed signal cannot prove water flow
through the coil. The consequences of pump failure, a blocked feed, radio loss, bypass operation
and residual heat need assessment together. Remove the suggested start-up override and running
sequence from the paper study pending a competent review of the actual plant and controls.

## Airflow and a numerical edge case

Reprocessing the last 300 of the [800 force samples](results/airflow/steam30/postProcessing/forces_total/0/coefficient.dat)
gives CdA 0.028279 m², Cd 0.5692, drag 4.24 N and downforce 1.44 N at 35 mph.
The standard deviation is 1.15% of mean drag. The second half of the window averages 0.40% below
the first. The airflow image regenerated from the saved slice matches the supplied PNG byte for byte.
The independent single-process OpenFOAM check reached its six-minute limit during meshing.
The figures above therefore come from the archived run. The [summary](results/airflow/steam30/results.json)
reports one failed mesh check over 536,436 cells. It does not contain the count of four skew cells
quoted in the text. A second mesh and the original check log would help quantify the uncertainty.

**The 100 W case is marginal at 35 mph.** Sizing uses air density 1.20 kg/m³. Using the airflow
case's 1.225 kg/m³ with the same rounded Cd raises the holding requirement to 100.43 W. In that
case 100 W cannot reach 35 mph, though it can still reach 30 mph in about 337 m.

In [run_up](steam30_sizing.py), an exact holding-power input at 35 mph currently returns 3,273 m.
The last integration midpoint falls just below the target, so it misses zero remaining force at
the endpoint. The correct time is unbounded. Add this guard immediately after calculating
`v_end` and before the integration loop.

```python
if v_end > 0 and power_w <= resistance(v_end, mass, cda) * v_end:
    return None
```

I tested this change in memory at both speeds, just below, at and above the holding power.
All six cases behaved as expected and the complete baseline sizing output was unchanged.

## Corrections for the next issue

| In the study | Suggested wording or correction |
|---|---|
| Record | [Guinness](https://www.guinnessworldrecords.com/world-records/470009-fastest-railway-model) lists 44.82 km/h (27.84 mph) in Japan in 2018. Eligibility of this car remains open. |
| Wheel dimensions | The [Society's standard-gauge column](https://www.sevenandaquarter.org/media/documents/standardsmeasurements.pdf) confirms 6 13/16 in back-to-back and 3/16 in flange depth. The [17D wheel](https://www.17d-ltd.co.uk/7-25-inch-gauge-disc-wheel) matches the nominal tread, width and bore. The 1.4 kg mass still needs verification. |
| Length | 760 mm is the body length. The flue rim takes the drawn length to 774 mm. |
| Panels | For a 240 mm outer width and two 1 mm sides, the clear span is 238 mm before joints. Blender uses 1.2 mm sides and a 237.6 mm span. The vents are surface details and the flue crosses an uncut tail panel. |
| Engine space | Call 110 × 100 × 86 mm a target. The parts table allocates 50 × 101 × 86 mm and the drawn crankshaft spans 102 mm. |
| Drive | 60/24 gives exactly 2.5 to 1, or 6,358 rpm at 35 mph. Rounded radii give 6,325 rpm. Using tooth counts and 3 mm pitch gives paths of 299.90, 408.05 and 648.03 mm. Verify belt selection, adjustment and width. Drawn pulley faces are 10 mm for proposed 15 mm belts. |
| Reporting | Insert a space before the record-power parenthesis in `report()`. Use “assumed adhesion” in place of “poor rail” and “ideal stopping distance” in place of “the track it needs”. |

## Repeat the checks

```text
python steam30_cross_check.py
blender -b Steam30_PWR.blend --python-exit-code 1 -P steam30_cross_check.py
```

The first checks the archived force data, acceleration figures and plant arithmetic. The second also
reports selected mesh contacts. Contact alone can be intentional, so the brake finding above includes
a dimensional check. The script reports the equilibrium result and contacts for review. Its exit
status checks numerical agreement only. No files in the model are changed.

Reviewed working files, identified by the first 12 characters of SHA-256, were `STEAM30.md`
(`0b37e36bf0ef`), `steam30_sizing.py` (`6686cabb1d45`), `steam30_blender.py` (`8f875a810f33`),
`Steam30_PWR.blend` (`94a3afa2918a`) and `steam30_cfd.py` (`781c0a7ee64c`).

## What was changed afterwards

24 December 2026. The review above is left as written. Each point was checked before acting on it.

| Point | What was done |
|---|---|
| Brake discs cross the plate, tank and controller | Confirmed. The discs are now 44 mm (were 80 mm) and sit under the plate, the cradle is slotted, and the cables run below the plate. A new fit check, `steam30_blender.py -- --check`, found these clashes in the old model and finds none now, with the front axle rocked 2° each way |
| Stopping has no delay or adhesion margin | Now 1 s at full speed, then 0.10 g: 140 m from 35 mph, 105 m from 30 mph. The sizing refuses a braking rate that would slide the rear wheels |
| Pull at low speed is unproven | The study now gives both cases: 210 to 320 m to reach 35 mph with 200 W |
| "Proven pressure" | Replaced: the working pressure and relief setting come from whoever tests the boiler, and are below the test pressure |
| Boiler codes | Now worded as their scope |
| 350 °C trip, engine speed and water flow, start-up override | The trip is marked unproven, the limit of the speed signal is stated and the override is gone. Water-flow sensing is still not designed |
| Running sequence | Kept, as an outline of what to test first, headed as not a procedure |
| Air density and the 100 W case | The sizing uses 1.225 kg/m³. 100 W does not reach 35 mph |
| Run-up at exactly the holding power | Guard added |
| Skew count not in the results | Added to `results.json`; the airflow script now records it. It is four faces |
| Panel width, sheet thickness, flue hole, engine space, crankshaft, pulleys, report wording | Corrected. The flue now stops inside the tail, so the body lifts off, and there is a hole for the aerial |
| Also found on the way | The pivot pin, the exhaust and the water bypass pipe each ran into another part. All fixed |
| Not done | The vents are still painted on, the wheel weight is still an estimate and there is no second airflow mesh |

The cross-check script needed small edits to run against the new figures: it takes the air density from the study,
allows for a speed that is out of reach, and also checks the new low-pull run-ups.

In this folder the study page, called `STEAM30.md` above, is [README.md](README.md).
