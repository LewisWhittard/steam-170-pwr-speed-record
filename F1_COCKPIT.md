# Research: a Formula 1 cockpit for the crew

*Now in the 3D model, the weights and the speeds, as space and weight only. Nothing is sized, designed or tested.*

The [cab study](CAB_VARIANT.md#what-the-crash-structure-cannot-do) concluded that no structure on this vehicle could protect the crew in a crash at 170 mph, so safety has to come from not crashing. Formula 1 cars go faster, and their drivers often walk away from big crashes. This asks how far Formula 1's way of doing safety carries over.

**Chosen direction: keep the current roof and the sit-up seats, and put Formula 1's safety design inside.** A further layout has been looked at since: [the crew at the back, driving by screen](REAR_CAB.md). A crush nose in the front end cap was chosen instead, to go with this design. What aircraft practice adds is in [SAFETY.md](SAFETY.md).

## What it can and cannot do

- **Hitting something solid at 170 mph is still not survivable here.** The vehicle carries about 62 MJ, about 16 times what a Formula 1 car does at 350 km/h.
- **Leaving the rails with nothing to hit might be.** A vehicle sliding on the ground slows gently: at half a g, an assumed figure, it stops in about 600 m. What hurts then is being thrown about, being crushed as it rolls, and fire, which are the things a Formula 1 cockpit is built against. This matters here: the first item on the risk register is [derailment from the bogies hunting](engineering_challenges.md#1-high-speed-bogie-hunting-at-54-t-axle-load-and-22-m-wheelbase).
- **So the model to copy is a car and a circuit:** a cell that holds the crew, and a place to crash that does little harm.

## What we would take from Formula 1

| Formula 1 has | What it does | For this vehicle |
|---|---|---|
| Survival cell | A stiff tub that does not crush | A cell round both seats, tied into the chassis |
| Halo and roll hoop | Keep the ground and large objects off the head | A hoop behind the heads, a halo bar round the helmets and a front hoop, **to be designed for 21.4 t** |
| [Six-point harness and head-and-neck restraint](https://www.redbullracing.com/int-en/bulls-guide-to-car-and-driver-safety), fitted seat | Stop the body and head being thrown about | The same, as racing parts |
| Helmet, fireproof suit, extinguisher, quick way out | Fire | The same, with the crew's own air in the cab and a second way out |
| Run-off and barriers | Give the crash somewhere to go | A test line with nothing solid close beside it |
| Crash and load tests before it races | Proof | Load tests of the cell and hoops |
| Medical crew at the trackside | Quick help | A rescue crew waiting, with the power to the overhead wires off |

## The halo has to be far stronger

A Formula 1 halo is [tested to 116 kN](https://www.motorsport.com/f1/news/halo-strength-tests-pretty-scary-formula-1-cars-1004359/) downward. This vehicle weighs 210 kN, so a copied halo is not rated even to hold it upside down, let alone to land on. The idea carries over; the part does not. For a sense of scale, IndyCar's version of the idea is a [12.6 kg titanium frame rated for about 150 kN, with a 7.8 kg screen](https://www.indycar.com/News/2020/03/03-10-PPG-Aeroscreen) that stops a 0.9 kg object at over 220 mph. Ours would need several times that strength. The model carries 250 kg for the hoops, halo and cell stiffening: an allowance, not a sizing.

## Fitting it under the current roof

![Side view of the cab before the safety kit, and as the 3D model has it now: a survival cell, a roll hoop and head restraint behind the heads, a halo bar round the helmets, a front hoop, the crew's air and a side hatch, all inside the same roof](renders/cockpit/Steam170_PWR_f1_cockpit.png)

| Room around the crew | Before | In the model now |
|---|---:|---:|
| Above the helmets, to the inside of the roof | 10 cm | 10 cm |
| Behind the helmets, for a head restraint | 5 cm | 11 cm |
| Toes short of the front crush zone | 11 cm | 5 cm |

- **The seats moved 6 cm forward** to make room for the head restraint, and the footwell is 5 cm longer.
- **The hoop and halo fit above the helmets,** with little to spare. There is 16 cm between the two seats and 13 cm outside each for their legs.
- **The roof escape hatch stays,** and a hatch in each side of the cab, 0.70 by 0.48 m, is the second way out for when the vehicle lies on its side or roof. Whether two people can get out of either, past the halo, quickly and in helmets, has to be tried.
- **The canopy carries none of the load.** The cell and hoops do, so they still protect if the canopy is torn off.

### Why not blast the roof off?

A roof fired off in an emergency was considered and is not suggested. Stoke Bank has live overhead wires, and a lid thrown upwards could hit them. It has nowhere to go if the vehicle is on its roof. A charge that fired by mistake at speed would leave the crew in a 170 mph wind, and it is one more charge beside fuel and fire. A hatch that unlatches from inside or outside, with a second way out, does the job.

## Weight and speed

Keeping the roof keeps the shape, so the speeds change only with the weight. The whole safety kit and the extra room for growth, 900 kg in all, cost about 19 s to 170 mph on level track; 200 kg is worth about 4 s.

## The option not taken: lie back and drop the canopy

A Formula 1 lie-back, at 40°, puts the helmets at 1.80 m, under the 1.88 m roof, so the raised canopy could go. It was not chosen. It leaves only 1 cm behind the helmets for a head restraint and needs a lower nose to see out. An open top would also leave the crew in a 170 mph wind, with birds, the turbine exhaust just behind them and live wires above. Racing has moved the other way: Le Mans' top class [closed its cockpits](https://www.drivingline.com/articles/fia-world-endurance-changes-safety/) in 2014, and IndyCar added its screen. Rail cabs need [impact-tested windscreens](https://standards.iteh.ai/catalog/standards/cen/70777641-a7b0-4f79-b7f9-8ed637c4b426/en-15152-2019).

What it would have bought is speed. The canopy adds 0.35 m² to the front, about 640 N of drag at 170 mph at the design's drag figure. Without it, and with no drag added back, 170 mph would take 226 s on level track instead of 286 s, and the thrust to spare would rise from 296 N to 940 N. A screen or an open top would give some of that back; only an airflow run could say how much.

## What it does not solve

- A head-on hit on anything solid.
- A bridge, platform, post or vehicle in the way. Formula 1 moves them or puts barriers in front; a railway is narrow.
- A single short vehicle is likelier to spin and roll than a long train.
- Nothing here is analysed or tested, and nobody qualified has looked at it.

## Next steps

1. Size the cell and hoops for the vehicle landing on its roof and on its side.
2. Try both ways out: two crew, helmets on, past the halo.
3. Find a test line with a clear strip beside it.
4. Ask a crashworthiness engineer whether any of this holds up.

The figures come from `python cockpit_study.py --picture renders/cockpit/Steam170_PWR_f1_cockpit.png`.
