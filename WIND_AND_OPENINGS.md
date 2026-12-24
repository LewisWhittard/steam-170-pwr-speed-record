# Wind, joints, end caps and where the hot gas goes

First estimates of what the drag runs on the [casing](CASING.md) left out: wind along and across the track, the joints in the skin, what holds the end caps on, and the open outlets on the roof. Numbers come from `python wind_study.py` and the airflow model. Everything marked **assumed** is a round figure chosen here. None of it is a design, a test or a check by an engineer.

## The short version

- **Wind decides the day.** At the 0.52 drag target, a headwind of 3 mph takes all the thrust to spare on level track, and a side wind adds drag too. A record run needs calm air or a following wind, unless the casing proves as good as simulated.
- **A side wind does not look like tipping it over.** With a 46 mph wind across the track, the upwind wheels of the worse bogie lose 34 % of their load, against a usual approval limit of 90 %.
- **The open outlets cost no drag that the model can see,** and at speed the burner air intakes took in no flue gas or steam.
- **The roof behind the outlets gets too hot for ordinary carbon fibre,** back to about 3 m behind the middle. [Heat-proof carbon and a small metal plate](COOLING.md#the-roof-behind-the-flues) would deal with it within the weight set aside.
- **Each end cap needs fixings for about 52 kN:** six latches of about 10 kN each.

## Wind along the track

| Wind | To 170 mph, level track | To 170 mph, down the bank |
|---|---|---|
| 3 m/s from behind | 223.2 s, 12.09 km | 183.6 s, 9.29 km |
| Still air (the published figures) | 286.1 s, 16.66 km | 203.3 s, 10.64 km |
| 1 m/s headwind | 362.0 s, 22.31 km | 212.4 s, 11.28 km |
| 3 m/s headwind | not reached (peaks at 167.7 mph) | 239.0 s, 13.17 km |
| 5 m/s headwind | not reached (peaks at 165.2 mph) | 299.8 s, 17.62 km |

At the 0.52 drag target, **a headwind of 1.3 m/s (3 mph) takes all the thrust to spare on level track**, and 5.9 m/s (13 mph) does so down the bank. If the casing really does as well as the airflow model says (Cd 0.28), it would take 29 m/s (65 mph). So on paper a record run needs a calm day or a following wind, unless the casing proves as good as simulated. What a record body allows by way of wind was not looked up.

## Panel joints and cap joints

The airflow model's skin is smooth. A real casing has joints: assume 8 panel joints and the 2 cap joints, 74 m of joint across the airflow. A step of 1 mm facing forwards round every one would add at most 0.074 m² of drag area, or about 0.025 m² once the slowed air next to the skin is allowed for.

| Allowance for steps and sealed gaps (assumed) | Drag area | Drag at 170 mph | Share of the 296 N to spare on level track |
|---|---:|---:|---:|
| Low | 0.02 m² | 71 N | 24 % |
| **Carried** | **0.05 m²** | **177 N** | **60 %** |
| High | 0.15 m² | 531 N | 179 % |

It is not added to the published speeds: the 2.31 m² they use is a target that has to cover it, and the airflow model's 1.24 m² leaves room. But if the real shape only just meets the target, the joints would take more than half of what is left. So they need to be sealed and flush to within about a millimetre.

## End cap fixings

A cap that came loose at 170 mph could derail the vehicle. The weights now allow 24 kg for latches and locating pins. The loads below are at the 175 mph governor speed and are added as if they all pulled the same way, then tripled for safety.

| Load on one cap | Front | Rear |
|---|---:|---:|
| Airflow, from the model (largest in the side wind) | 4.8 kN | 2.3 kN |
| Full air pressure getting inside through a failed seal (assumed) | 8.9 kN | 9.6 kN |
| A 3 g knock to a cap of about 124 kg front, 165 kg rear (assumed) | 3.6 kN | 4.9 kN |
| Total | 17.4 kN | 16.7 kN |
| Times 3 for safety | 52 kN | 50 kN |
| **For each of 6 latches, with one left undone** | **10.4 kN** | **10.0 kN** |

These leave out the [crush nose](REAR_CAB.md#the-crush-nose-instead) now inside the front cap, which is meant to bolt to the chassis by a mounting of its own. If the cap's latches had to hold its 220 kg as well, the front cap's knock would be about 10 kN instead of 3.6 kN, and each latch about 14 kN.

In still air the model has the front cap pushed on to the vehicle and the rear one pulled off it, each by about 1 kN. The side wind pushes the front cap sideways with about 4.5 kN, so locating pins have to take that. No latch is chosen, and the 24 kg has not been checked against real ones.

## The roof outlets and intakes

The airflow model was run again with the openings working at full power: the four flue slots, the turbine exhaust and the two burner air intakes. The small side vents are not in it.

![Two views of the hot gas: from the side in still air it streams back close over the roof from just behind the cab, and a slice across the vehicle shows a side wind blowing it off to one side](renders/wind/Steam170_PWR_hot_air.png)

- **Drag:** 1.20 m² with the openings working, 1.24 m² with them shut. The difference is too small to trust: read it as no change.
- **Intakes:** at speed they took in no flue gas and no exhaust steam, in still air or in the side wind. Standing still was not run.
- **Heat:** the gas stays close to the roof.

| Hottest air next to the skin | Still air | 46 mph side wind |
|---|---:|---:|
| Canopy, behind the turbine exhaust | 138 °C | 132 °C |
| Roof just behind the flue outlets | 277 °C | 292 °C |
| Roof more than 3 m behind the middle | 122 °C | 111 °C |
| Rear end cap (the parachute is low down inside it) | 88 °C | 69 °C |

Common carbon-fibre resins soften somewhere around 120 to 180 °C. In still air the model has the air next to the skin above 120 °C as far back as 3.2 m behind the middle, and above 180 °C to about 0.9 m behind it. These are upper estimates. So **the protection has to run from the exhaust back to about 3 m behind the middle, and the first half metre behind the flue outlets should be metal.** [The 15 kg set aside has been checked against that](COOLING.md#the-roof-behind-the-flues): a blanket over ordinary carbon would be about 21 kg, but heat-proof carbon with a small plate about 4 kg.

## Crosswind

One further run took the whole vehicle at 170 mph with a 20.4 m/s (46 mph) wind straight across the track, so the air meets it 15° off the nose. Figures for other wind speeds are drawn as straight lines between this run and the still-air one.

![Chart of the load lost from the upwind wheels of the worse bogie against side wind speed: 34 % at 20 m/s, reaching the 90 % limit only at about 45 m/s](renders/wind/Steam170_PWR_crosswind.png)

| At 170 mph with a 46 mph side wind | |
|---|---:|
| Sideways force | 14.7 kN |
| Upward lift (1.9 kN in still air) | 21.9 kN, about 10 % of the weight |
| Load lost from the upwind wheels: front bogie | 34 % |
| Load lost from the upwind wheels: rear bogie | 5 % |
| Extra drag along the track | 1.6 kN |

**Staying on the track.** The usual approval limit is that the upwind wheels keep at least a tenth of their load, that is, lose no more than 90 % ([as described in a study for a new British high-speed line](https://learninglegacy.hs2.org.uk/document/an-automated-digital-method-for-the-assessment-of-crosswind-safety-for-the-hs2-route/); the standard itself was not read). Carried past the run, the straight line reaches that at about 45 m/s (101 mph): a guide only. This is a steady-wind sum. It leaves out gusts, curves, track faults, the body leaning on its springs and [bogie hunting](engineering_challenges.md#1-high-speed-bogie-hunting-at-54-t-axle-load-and-22-m-wheelbase), all of which a real assessment would include. [LIFT.md](LIFT.md) adds curves, rough track and the body leaning, roughly.

**Speed.** The side wind's extra 1.6 kN of drag is far more than the 296 N to spare on level track, and more than the 1,346 N down the bank. Lighter winds were not run. A straight line gives about 300 N at 5 m/s (11 mph), which is probably high, since drag usually rises slowly at first.

## How far to trust it

- The airflow meshes are coarse (0.5 million cells for half the vehicle, 1.2 million for the whole), the model is steady with one air density, and nothing has been measured. On a [standard test shape](CASING.md#checked-against-a-standard-test-shape) the same set-up read 22 to 28 % high on drag. Its side forces have not been checked against anything.
- One side wind angle. The skin is smooth and the side vents are missing. Each mesh had one minor warning (a few skewed faces).
- The joint, latch and knock figures are assumptions.
- Standing still, where the intakes could breathe their own exhaust, is not studied.

## To reproduce

```
python wind_study.py
python casing_geometry.py --out OUT_half
python casing_geometry.py --out OUT_full --full
python casing_cfd.py --stl OUT_half/stl/casing_covered --work RUN_closed
python casing_cfd.py --stl OUT_half/stl/casing_covered --work RUN_still --openings
python casing_cfd.py --stl OUT_full/stl/casing_covered --work RUN_yaw --openings --full --yaw 15
python wind_study.py --closed RUN_closed --still RUN_still --yaw RUN_yaw --out renders/wind
```

The first line needs no airflow software. The three `casing_cfd.py` runs need OpenFOAM and took about 30, 35 and 90 minutes on a four-core laptop.

Their outputs are kept in [results/airflow](results/README.md), so the last command also works without OpenFOAM: use `results/airflow/buffers_covered_second` for `RUN_closed`, `results/airflow/openings_still` for `RUN_still` and `results/airflow/openings_side_wind` for `RUN_yaw`.
