# Steam Speed Record: Classification and Rules (as currently understood)

**Status:** working notes, not legal or regulatory advice. Items are tagged **[Verified]** (read on the Guinness record page during this session), **[Reported]** (from secondary sources) or **[Unverified]** (my understanding, or not found). Confirm everything with Guinness World Records and the relevant regulator before relying on it.

**Naming:** to follow the project naming rule (only "Steam 170-PWR" and "the 1938 steam record"), real locomotive, class and operator names have been removed from this file. The record facts are unchanged. Where a name was removed, the entry says so.

## 1. What the record is

| Item | Understanding | Tag |
|---|---|---|
| Category title | "Fastest steam locomotive" | Verified |
| Holder | The 1938 steam record, set on 3 July 1938 at Stoke Bank. Locomotive name, class, number and operator withheld under the naming rule. | Verified |
| Ratified speed | **125 mph (201.16 km/h)**, with a brief reading of **126 mph (202.77 km/h)**. The page's "What" field says 201 km/h. | Verified |
| Commonly quoted figures | 126 mph, 202.58 km/h and 125.88 mph appear in secondary sources (Wikipedia-derived). **Do not treat 125.88 as the official figure.** | Reported |
| Re-examination | The Guinness page notes a later analysis suggesting the maximum might be revised down to about 124 mph (199.55 km/h). This is the page's commentary, not an official change. | Verified |
| Measurement | Dynamometer-car chart, paper fed at 24 in per mile, half-second time marks, quarter-mile distance marks, hand marks at mileposts or landmarks. Timed over 402 m (440 yd). Peak between mileposts 93 and 90. | Verified |
| Controversy | 126 mph is disputed. The locomotive's designer preferred 125. The speed was held only briefly. | Verified |
| Closest rival | A 1936 contender (name, class and operator withheld under the naming rule), 200.4 km/h (124.52 mph), 11 May 1936. Its chart is lost, so it cannot be re-examined. | Verified |
| Train hauled | Seven coaches plus the dynamometer car, about 240 t | Reported |

**Consequence for Steam 170-PWR:** to be unambiguous, the target is to exceed **126 mph (202.77 km/h)** over a measured distance. The sim benchmark is now 125 mph (ratified) and 126 mph (brief reading).

## 2. What Guinness does not say

- **No definition of "steam locomotive"** is given on the record page. [Verified]
- Nothing found on whether a light, trainless or turbine-driven vehicle qualifies. [Unverified]
- Nothing found on the required timing method for a new attempt, the number of runs, the direction, or whether a peak speed or a sustained average is needed. [Unverified]
- The page points to general Guinness guidance: "What makes a Guinness World Records title?", "How are records measured?" and "How to collect and submit evidence". These are the documents to read and quote. [Verified that the links exist; content not read]
- The page mentions a US team building a new locomotive (name withheld under the naming rule) to attempt the record. No authenticated attempt has been made. [Verified]

## 3. Locomotive classifications relevant to Steam 170-PWR

| Scheme | Classification of Steam 170-PWR | Notes | Tag |
|---|---|---|---|
| UIC wheel arrangement | **Bo-Bo** (two bogies, two driven axles each, individually driven) | The Whyte notation (e.g. 4-6-2) applies to rigid-frame and pony-truck steam designs and does not describe this vehicle. | Verified (standard notation) |
| Motive power (broad) | Steam, **turbine** (not reciprocating) | Steam turbine locomotives have existed with direct-gear, geared and electric transmissions. | Unverified in detail |
| Boiler type | **Flash (monotube) steam generator**, not a fire-tube or water-tube shell boiler | A key eligibility question: does a flash boiler plus turbine count as a "steam locomotive"? | Unverified |
| Steam cycle | Non-condensing, exhaust to atmosphere | Same as most historic steam locomotives, which also exhausted to atmosphere. | Verified (general knowledge) |
| Fuel | Bio-LPG | Fuel type is not a restriction found anywhere. Oil and coal were both used historically. | Unverified |
| Transmission | Mechanical: clutch or fluid coupling, F/R box, reduction gear, cardan, axle final drives | Differs from the classic direct-coupled rod drive. | n/a |

## 4. Eligibility risk summary (for the project)

| Question | Likelihood of dispute | Action |
|---|---|---|
| Is a flash-steam turbine vehicle a "steam locomotive"? | Medium to high | Ask Guinness in writing and publish their reply in the repository. |
| Does it need to haul a train, as the 1938 run did? | Medium to high | Same. If yes, add a load case to the simulator (for example 240 t). |
| Is a 20.5 t vehicle a "locomotive" rather than a "steam-powered vehicle"? | Medium | Same. |
| Is the measuring method accepted? | Medium | Agree GPS plus trackside timing and a measured distance in advance. |
| Does a speed above the record need to beat 126 mph by a margin? | Unknown | Target well above 126 mph. |
| Is any launch help (push or catapult) allowed, and must the run be made in both directions? | Catapult: high (a judgement). Directions: unknown | Ask in the same query. See `CATAPULT.md`. |

## 5. Rules that sit outside the record body

| Topic | Understanding | Tag |
|---|---|---|
| UK boiler certification | Steam boilers at this pressure fall under the Pressure Systems Safety Regulations 2000 (PSSR) and pressure-equipment regulations. | Unverified in detail |
| Running on the UK network | Requires approval from the infrastructure manager and regulator. 170 mph is above current main-line speeds (125 mph on the fastest UK main line), so a test track or an overseas site is needed. | Reported |
| Track-circuit shunting | Light vehicles may fail to shunt track circuits reliably. See `engineering_challenges.md`. | Unverified |

## 6. Next steps

1. Read the three Guinness guideline pages linked above and quote the exact wording here.
2. Submit a pre-application query to Guinness covering the questions in section 4.
3. ~~Update `SPECIFICATION.md` and `stoke_bank_sim.py` benchmarks to 125 mph (ratified) and 126 mph (brief reading).~~ Done in rev E: `stoke_bank_sim.py` reports both benchmarks, and `SPECIFICATION.md` is superseded (see its banner).
