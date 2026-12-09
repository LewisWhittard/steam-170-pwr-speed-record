# Could a steam catapult launch it?

A paper estimate for the current design ([the cockpit variant](CAB_VARIANT.md) under the [streamlined casing](CASING.md), 20.5 t), at the 0.52 drag target with the drag of the burners' air intake included. Not a design, and not legal advice. Numbers come from `python catapult_study.py`; the rules and law linked here were read in December 2026.

## Short answer

- **Physics:** possible in principle. At half a g, about 320 m of catapult reaches 126 mph and about 590 m reaches 170 mph.
- **Need:** none. In the model the vehicle reaches 126 mph by itself in about 3 km or less, down the bank, on the flat or even up it.
- **Record:** very unlikely to count (a judgement). No rail rule either way was found.
- **Law:** no ban found, but it is a steam pressure system and new railway equipment, and needs approval as both.

## If Stoke Bank is allowed, why not a catapult?

They are different kinds of help.

| | The slope | A catapult |
|---|---|---|
| What it is | The track itself | A machine putting energy in from outside |
| Size of the push | 1 in 200: about 1 kN | About 115 kN for 12 to 16 s |
| With the engine off | The slope alone takes the vehicle to about 29 mph | Release at 128 mph and the 402 m timed section still averages 126 mph |
| Used before | By the 1938 record | No example found |

The engine-off row is the problem: a catapult could take the record with nothing on board working. Released at 170 mph with the engine off, the vehicle stays above 126 mph for 3.8 km on the level.

The slope is not needed either. From a standing start:

| Model result | 126 mph | 170 mph | Water used by 170 mph |
|---|---|---|---|
| Down the bank | 86.9 s, 2.75 km | 193.1 s, 10.09 km | 328 kg |
| Flat track | 88.5 s, 2.84 km | 259.7 s, 14.90 km | 441 kg |
| Up the bank (1 in 200) | 95.9 s, 3.11 km | not reached | |

## The nearest written rules

Nothing about launch help was found for the steam rail record, and its record page does not define a steam locomotive ([record page](https://guinnessworldrecords.com/world-records/62943-fastest-steam-locomotive)). Car speed records have detailed rules. They do not apply to rail, but they show how a record body thinks:

- A car's propulsion and steering must be "constantly and entirely controlled by a Driver on board" ([FIA International Sporting Code 2026](https://www.fia.com/system/files/documents/2026_international_sporting_code_fr-en_clean_version_25.06.2026.pdf), definition of Automobile). A catapult is not.
- A push start is allowed only for one category of flying-start record, only to get the car started, and for no more than 300 m ([FIA Appendix D](https://api.fia.com/system/files/documents/2026_appendix_d_0.pdf), D12.1.1).
- For short-distance records the course may slope by up to 1 % over any 100 m (D6.2.4). A 1 in 200 bank is 0.5 %.
- Those records are the average of runs in opposite directions (D13.3.1). A one-way downhill run, as in 1938, would not pass this.

## The law (UK, outline only)

- Steam at any pressure is covered by the Pressure Systems Safety Regulations 2000 ([regulation 2](https://www.legislation.gov.uk/uksi/2000/128/regulation/2)). The catapult's boiler, accumulator and pipework would need a written scheme of examination before use.
- New or altered infrastructure and vehicles on the main line need the rail regulator's authorisation before use ([ORR](https://www.orr.gov.uk/monitoring-regulation/rail/investing-rail-network/interoperability)), and operating them brings in railway safety law.
- 170 mph is above UK main-line speeds, so a run needs a test track or a site abroad whether or not there is a catapult.

## Size of the thing

Constant acceleration on level track:

| Release speed | Acceleration | Length | Time | Energy | Peak force |
|---|---|---|---|---|---|
| 126 mph | 0.5 g | 323 m | 11.5 s | 36 MJ | 114 kN |
| 126 mph | 1.0 g | 162 m | 5.7 s | 36 MJ | 223 kN |
| 170 mph | 0.5 g | 589 m | 15.5 s | 67 MJ | 118 kN |
| 170 mph | 1.0 g | 294 m | 7.7 s | 66 MJ | 227 kN |

For scale, an aircraft carrier's steam catapult is about 93 m long ([US Navy training manual](https://navyaviation.tpub.com/14310/css/Chapter-4-Steam-Powered-Catapults-135.htm)).

What limits it:

- **Wheel skid.** The rail has to spin up the wheels and drive line. Beyond about 1.0 g dry or 0.5 g wet they skid and get damaged, so half a g is already at the wet-rail limit.
- **Where the push goes in.** A shuttle at rail level would move 1.4 t from the front bogie to the rear at 0.5 g. Pushing on the buffers (with the end cap off) moves only 0.34 t, the other way.
- **Steam.** One 170 mph shot needs about 360 kg of steam even with no losses or leaks, more than the 328 kg of water the vehicle uses to get there itself. About 7 % of the heat reaches the vehicle.

Not estimated, and harder (judgement):

- Sealing a slot hundreds of metres long. The 1840s atmospheric railways struggled with exactly this. A cable or a pusher truck avoids the slot: theme-park launchers already reach about 150 mph ([launched roller coasters](https://en.wikipedia.org/wiki/Launched_roller_coaster)).
- A launch fitting and underframe for 100 kN or more, a release that cannot stick, a safe way to abort part-way, and a stationary boiler and accumulator with its own exclusion zone.
- Crew: seats and head restraints for the launch load, on top of braking and crash loads.

## What it would save

| Track needed to run 170 mph | Run-up | Timed section | Emergency stop | Total |
|---|---|---|---|---|
| No launch | 10.09 km | 0.40 km | 3.01 km | 13.49 km |
| Catapult at 0.5 g | 0.59 km | 0.40 km | 3.01 km | 4.00 km |

The stop is the same either way. A catapult to 126 mph, then full steam, reaches 170 mph at 7.89 km instead of 10.09 km.

A far smaller help does something useful: a push to 60 mph over about 370 m (a winch or another vehicle) spares the start clutch its 9.5 MJ of heat on every run. It saves only about 6 s, and it would need the record body's agreement.

## Verdict

Do not build the catapult. Put one more question to the record body, alongside those in [RECORD_RULES_AND_CLASSIFICATION.md](RECORD_RULES_AND_CLASSIFICATION.md): is any launch help allowed, and must the run be made in both directions?
