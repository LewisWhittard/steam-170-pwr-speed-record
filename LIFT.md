# Will a wheel lift? Air lift and wheel loads at 170 mph

"Lift" can mean two things. **Air lift** is the air pulling the body upwards, a little like a wing. **Wheel lift** is a wheel leaving the rail, which several things together can cause, air lift being one. This is a first look, on paper, at both on the current design (21.4 t). Air lift is [the second risk on the register](engineering_challenges.md#2-aerodynamic-ground-effect-lift-on-a-light-low-vehicle). Numbers come from `python lift_study.py`. It is not a design, and nobody qualified has looked at it.

## Short answer

- **Air lift on its own is small.** In still air the airflow model gives about 200 kg at 170 mph, 1 % of the weight, and the rear wheels lose about 3 % of theirs. Even the worst case the risk register allows, about 2 t over the whole casing, takes only 13 % off the front wheels.
- **A side wind is the bigger air effect.** But in the calm weather a run needs, rough track takes more weight off a wheel than the air does.
- **On good, straight track no wheel comes close to lifting:** the lightest keeps 42 % of its weight even in a 46 mph side wind.
- **With everything against it at once** (more air lift than modelled, a bend and rough track) the lightest wheel keeps 24 % of its weight in a 10 mph gust, and one would leave the rail in a side wind of about 40 mph.
- **Bends are the thing to watch.** Taken this fast, a bend pushes a wheel's flange hard against the rail, and a flange pushed hard enough can climb it. The bends on a course have not been looked at.
- **Suggested limits for the day:** gusts of no more than 10 mph, only gentle bends on the fast stretch, and track in good order.
- **No spoilers or changes of shape are needed for lift** on these figures. They would cost drag the design cannot spare.
- **How far to trust it:** the airflow runs are coarse and the springs and track roughness are assumed. Read it as showing which things matter more than exactly how much.

![Weight left on the most lightly loaded wheel at 170 mph against side wind: on good straight track it falls from 79 % to 42 % at 46 mph; with everything against it at once it falls from 33 % to nothing at about 40 mph](renders/lift/Steam170_PWR_wheel_load.png)

Weight left on the most lightly loaded wheel at 170 mph. Each wheel stands with about 2,600 kg on it.

| Side wind | Good, straight track | Everything against it at once |
|---|---|---|
| None | 79 % (2,050 kg) | 33 % (860 kg) |
| 10 mph | 73 % (1,910 kg) | 24 % (640 kg) |
| 20 mph | 65 % (1,680 kg) | 16 % (420 kg) |
| 30 mph | 55 % (1,450 kg) | **8 % (210 kg)** |
| 46 mph | 42 % (1,090 kg) | **nothing: the wheel is off the rail** |

The usual approval limit for side wind is that the upwind wheels keep at least 10 % of their weight. It is applied to a bogie's two upwind wheels together, so holding the single lightest wheel to it, rough track included, is stricter. Bold is under it.

## Where a wheel's weight goes

The lightest wheel in a 10 mph gust: the front one on the side the wind comes from. In kg, rounded.

| | Good, straight track | Everything against it at once |
|---|---|---|
| Standing on it | 2,610 | 2,610 |
| Air: lift and side wind, as modelled | -180 | -180 |
| More lift than modelled | | -360 |
| Drive | -60 | -60 |
| Body moving over on its springs | -30 | -80 |
| Bend | | -310 |
| Rough track, at the worst moment | -430 | -980 |
| **Left on the rail** | **1,910 (73 %)** | **640 (24 %)** |

Braking does not make it worse. An emergency stop from 170 mph with the parachute out moves weight to the front, and in the same gust the lightest wheel keeps 73 % (26 % with everything against it).

## Pushed sideways: the flange

A wheel can also climb out of the rail sideways. The usual test limit is a sideways force of 0.8 times the weight on the wheel. The figures below are on the high side: they put the whole sideways push on the front bogie onto one flange.

| Side wind | Good, straight track | Everything against it at once |
|---|---|---|
| None | 0.00 | 0.67 |
| 10 mph | 0.18 | **0.87** |
| 46 mph | 0.74 | **1.52** |

Bold is over the limit.

- **The bend does most of it.** On a bend the track is tilted to take the outward push. Go faster than it was tilted for and the rest goes sideways into the rail. The shortfall is counted in millimetres of extra tilt it would have needed; "everything against it" takes 150 mm.
- **In a 10 mph gust** the flange limit allows about 260 mm on good track, and about 130 mm with everything else against it. Held to 100 mm, the flange figure is 0.71 and the lightest wheel keeps 29 %.
- **This may decide where the run can be made.** UK main lines are limited to 125 mph, and their bends are laid out for no more. A bend tilted 150 mm that is 110 mm short at 125 mph is about 330 mm short at 170 mph.

## Does less weight on the wheels make them weave?

Not in the [bogie weaving model](BOGIE_HUNTING.md). With up to 30 % of the weight taken off every wheel, weaving still starts no lower than it does with full weight, at 219 mph.

## What to do about it

1. **Gusts of no more than 10 mph,** measured along the course, and no run above that. Reaching the speed needs a nearly still day anyway: a [headwind](WIND_AND_OPENINGS.md) of 13 mph stops it even down the bank.
2. **Choose the stretch by its bends:** none needing more than 100 mm of extra tilt at 170 mph.
3. **Track measured and put right before the run.** Roughness is the biggest single thing taking weight off a wheel.
4. **Side stops** that catch the body at the 4 cm of sideways movement the [skirts allow for](CASING.md#fit-checks).
5. **Measure the wheel loads on the way up:** gauges on the bogies, speed raised in steps, and a figure below which the testing stops.
6. **Keep the guides** that hold a derailed vehicle to the rail ([SAFETY.md](SAFETY.md)). They are already in the model, as the backstop.

Not needed on these figures: spoilers, a shaped floor (diffuser) or ballast. Look again if a wind tunnel with a moving floor finds much more lift than the model.

## How it was worked out

- **The air:** the two [airflow runs](WIND_AND_OPENINGS.md#crosswind), in still air and in a 46 mph side wind. For other winds the loads are carried in step with the angle of the air to the track.
- **Weight:** 21.4 t less the 526 kg of water and fuel the [simulator](stoke_bank_sim.py) has used by 170 mph (on level track, which takes the most).
- **More lift than modelled:** the risk register's worst case in still air (a lift coefficient of 0.20 over the whole casing seen from above, 27.9 m², acting 1 m ahead of the middle) in place of the model's.
- **Drive and brakes:** the simulator's figures. The bogies are taken to push the body 0.5 m above the rail, and the parachute to pull at 1.2 m (both assumed).
- **Body on its springs:** the soft set from the weaving estimate, with side stops at 4 cm.
- **Bend:** 150 mm short of tilt, with the wind blowing from the inside of the bend.
- **Rough track:** a [published description](https://www.mdpi.com/2076-0825/14/3/107) of how uneven German high-speed track is, at its better and worse levels, run under one wheel with its share of the bogie and body on springs. The worst moment is taken as three standard deviations. On the worse level it is then made 40 % bigger (assumed) for one rail being worse than the other, welds and the like.

| Up and down, per wheel (assumed) | Spring | Damper |
|---|---|---|
| Between wheelset and bogie | 1 MN/m | 12 kN s/m |
| Between bogie and body | 80 kN/m | 5 kN s/m |
| Rail and track under the wheel | 90 MN/m | 100 kN s/m |

## How far to trust it

- **No lift figure is checked against a measurement,** and winds past 46 mph are a straight-line guess beyond anything run.
- **The springs matter less than the track.** Softer or stiffer ones change the rough-track figure to between 0.8 and 1.3 times what is used.
- **Very quick jolts are left out:** those changing more than 20 times a second, as running tests usually do (general knowledge, not checked against the standard). In this model they are about three and a half times bigger, and on rough track could take all the weight off a wheel for an instant.
- **Also left out:** sudden gusts, passing another train or a tunnel mouth, twisted or dipped track, points and crossings, sideways unevenness of the rail (which adds to the flange force) and the sideways force the track itself can stand.
