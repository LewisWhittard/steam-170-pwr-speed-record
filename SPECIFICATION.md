# Steam 170-PWR (Power-to-Weight Ratio) — Corrected Baseline Specification (rev B)

> **SUPERSEDED. Do not build from this file.** This is rev B. The current master spec is **rev E**; where the two disagree, rev E wins. The main changes since rev B are: one front ballast pocket instead of front and rear pockets; a raised cab floor at about 1.00 m instead of "lowered between the inner axles"; load transfer of about ±416 kg per bogie (±208 kg per axle) instead of ±0.2 t per bogie; 5.45 MW into steam instead of "about 5 MW"; coil alloys 316H, 321H or 347H first instead of 316L; contingency 1,654 kg and ballast 1,806 kg; vertical CoG about 0.78 m; a Cd 0.50 case; a placement and interference check in the CAD; and, since the streamlined casing, an operating-mass ceiling of 20,500 kg instead of 20,000 kg ([mass_budget.md](mass_budget.md)). Kept for history only.
>
> Real locomotive, class and operator names that appeared in the rev A column below have been removed to follow the naming rule (only "Steam 170-PWR" and "the 1938 steam record").

**Designation:** Steam 170-PWR (Power-to-Weight Ratio), a flash-steam turbine record-attempt vehicle (open-source concept study).
**Status:** Preliminary concept. Not a certified design. No claim of endorsement by, or affiliation with, any railway operator, manufacturer or heritage body.

## 0. What changed from rev A, and why

| # | Rev A | Rev B | Reason |
|---|-------|-------|--------|
| 1 | Names: a real operator's name and brand, a real class and locomotive number, a designer's name and other real locomotive designations (all withheld here) | Neutral designation **Steam 170-PWR**. Shape described as an *original* streamlined wedge-nose body. | The operator name is a current registered brand. The class and number names imply a real locomotive lineage. Avoids trademark and passing-off risk. |
| 2 | Benchmark "126 mph" | Benchmarks = the **1938 steam record: 125 mph (201.16 km/h) ratified, 126 mph (202.77 km/h) brief reading** | Per the Guinness record page. 125.88 mph is a secondary-source figure and is not used. See `RECORD_RULES_AND_CLASSIFICATION.md`. |
| 3 | Overall length 9.75 m (undefined) | 9.75 m **over buffers**. Body 8.55 m. | Buffers and couplers add about 0.6 m each end. 9.75 m cannot be the body length. |
| 4 | Turbine to gearbox to cardans, no start-up device | Adds **starting clutch or fluid coupling plus forward/reverse box** | A fixed-ratio turbine drive cannot start from rest: turbine speed is locked to road speed. |
| 5 | Cd = 0.24 | **Cd = 0.30 baseline**, with 0.24 (best case) and 0.40 (exposed bogies, buffers, crosswind) as sensitivity runs | 0.24 is optimistic for a vehicle with open bogies and buffer apertures. |
| 6 | 20 t with no itemisation | **18.19 t calculated plus 1.81 t removable ballast = 20.00 t** | Honest build-up. Ballast is kept for adhesion and track-circuit shunting. |
| 7 | Bogie geometry unspecified | Bogie centres ±2.8 m, wheelbase 2.2 m | Needed to define axle positions and the overhang. |
| 8 | Run assumed to use the full 13 miles | Sim reports the distance actually used | At about 790 kW at the wheel, 170 mph needs roughly 2 to 3 min and 5 to 6 km. The bank is far longer than needed. |
| 9 | 1.88 m height with a normal seated crew | Crew **semi-reclined**, cab floor lowered between the inner axles | 1.88 m leaves no conventional headroom. |
| 10 | Output files named after a real locomotive | `Steam170_PWR_assembly.step` / `.stl` | Removes the trademark. |

## 1. Vehicle

| Item | Value |
|---|---|
| Wheel arrangement | Bo-Bo, 4 driven axles, standard gauge 1,435 mm |
| Length over buffers | 9.75 m (body 8.55 m) |
| Width / height | 2.28 m / 1.88 m (above rail) |
| Wheel diameter | 914 mm, flanged |
| Bogie centres | ±2.8 m from the vehicle centre |
| Bogie wheelbase | 2.2 m (axles at x = ±1.7 m and ±3.9 m) |
| Operating mass (ceiling) | **20,000 kg**, 5,000 kg per axle |
| Chassis | Steel ladder/spaceframe, crash-rated headstocks |
| Body | Non-structural carbon-fibre shell. Original wedge nose, tapered tail, flush glazing, underbody skirts and diffuser. |
| Couplings | UK oval buffers, screw coupling, brake pipe and main reservoir pipe at both ends |

## 2. Steam plant

- 4 independent monotube flash boilers with helical coils (316L or Incoloy 800H). Check allowable stress at 450 °C when selecting the alloy.
- 68.9 bar (1,000 psi) at 450 °C superheat, with automated Bio-LPG burners.
- Full-power steam flow is about 1.7 kg/s (about 6.1 t/h). Thermal input is about 5 MW.

## 3. Drive

- Non-condensing two-stage impulse turbine, **895 kW (1,200 bhp)** at the shaft.
- Isentropic drop about 885 kJ/kg (68.9 bar / 450 °C to 1.013 bar). Turbine efficiency about 60 %. Specific steam consumption about 6 to 8 kg/kWh.
- Chain: turbine, **starting clutch or fluid coupling**, **forward/reverse box**, reduction gearbox, cardan shafts, final drives, 4 axles.
- Transmission efficiency 88 % (shaft to railhead).
- Axle speed at 170 mph (76 m/s) is about 1,590 rpm.

## 4. Mass and balance (computed)

| Group | kg |
|---|---|
| Structure and couplings | 3,630 |
| Bogies, wheelsets, axleboxes | 6,140 |
| Drive (cardans, turbine, clutch, gearbox) | 1,190 |
| Steam plant (boilers, burners, pumps, piping) | 1,690 |
| Body, shielding, cab | 1,180 |
| Fluids (water 1,200 incl. reserve, tank, boiler inventory, LPG) | 1,840 |
| Brakes, systems, battery | 680 |
| Crew x2 | 190 |
| **Subtotal** | **16,540** |
| Design-growth contingency (10 %) | 1,650 |
| Removable ballast (front and rear pockets) | 1,810 |
| **Operating mass** | **20,000** |

- Longitudinal CoG is at x ≈ 0.000 m (±1 mm). Vertical CoG is at about **0.77 m** above railhead.
- Bogie loads are 9,999.6 kg front and 10,000.4 kg rear, so each axle carries **about 5,000 kg**.
- Traction and braking load transfer at the 29 kN adhesion limit is about ±0.2 t per bogie.
- The detailed table and sources go in `mass_budget.md`.

## 5. Performance model assumptions

- Aerodynamics: Cd = 0.30 (sensitivity 0.24 and 0.40), A = 4.1 m², ρ = 1.225 kg/m³.
- Rolling resistance: Davis form for a 20 t Bo-Bo. State the coefficients used.
- Adhesion μ = 0.15 dry, with speed-dependent reduction. State the formula.
- Gradient 1 in 200 (0.5 %) down, preceded by level approach track. Treat it as a **model gradient**. The real bank is not uniform.
- Rotating inertia of about 8 % added to the mass.
- Results table: time and distance to 125 mph and 126 mph, time and distance to 170 mph, peak speed, water and Bio-LPG used, tractive margin, and emergency braking distance from 175 mph. Include a Cd sensitivity table.

## 6. Record eligibility, to be confirmed before any build

1. Whether a light flash-steam turbine vehicle counts as a "steam locomotive" for the record is **the record body's decision**, not an engineering one. Ask them in writing before spending money.
2. The 1938 record was set hauling a 240 t train with a dynamometer car. Ask whether a light, trainless vehicle is accepted.
3. Agree the measurement method up front (peak or sustained over a set distance), the independent timing (GPS and trackside) and the witnesses.
4. The current UK main lines cannot host 170 mph. A real attempt needs a test track or approved overseas site, plus the regulator's authorisation and PSSR 2000 boiler certification.

## 7. Deliverables (unchanged scope, renamed)

1. `steam170_cad.py` (CadQuery) and `steam170.scad` (OpenSCAD) export `Steam170_PWR_assembly.step` and `.stl`.
2. `mass_budget.md`
3. `stoke_bank_sim.py`
4. `engineering_challenges.md`, with the five risks (hunting, aero lift, gear ratio and start-up, PSSR certification, track-circuit shunting) plus the eligibility risk.
