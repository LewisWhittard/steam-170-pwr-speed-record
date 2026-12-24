# Steam 170-PWR (Power-to-Weight Ratio): a ride-on scale model for miniature railways

A 1:7.8 model for 7¼ in gauge outdoor track, powered the way a model steam hydroplane is: a flash boiler and a
small piston engine. The body is the Steam 170-PWR casing at model scale.

**A paper study. Nothing here is designed, strength-checked, built or tested, and these are not drawings to build
from.**

![The model with its driving truck](renders/mini_rail/Steam170_PWR_model_hero.png)

## Read this first

- **A club boiler inspector cannot certify this boiler.** The model engineering
  [Boiler Test Code 2018, Volume 1](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-1.pdf)
  (clause 4.4) says flash steam, coil and stainless steel boilers shall not be tested under it, and sends their
  owners to professional or commercial testing organisations.
  [Volume 2](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-2.pdf) (clause 2.5), for
  small boilers, excludes flash and coil boilers too. Tracks ask for certificates: Rugby's
  [visitor rules](https://irp.cdn-website.com/d3fd661f/files/uploaded/RMES%20visitors-1%20%20info_ORm6c9QHSPoxju9iB6wQ.pdf),
  for one, ask visiting steam locos for current hydraulic and steam test certificates, and for insurance. So before
  it runs near anyone it would need a commercial test, an insurer who accepts that test, and the host track's
  agreement. None of those has been approached.
- **If the water stops while the burner is on, the coil overheats in seconds.** The estimate is about 28 s for the
  tube as a whole to reach 600 °C, and about 9 s for the part facing the burner. The gas has to shut by itself.
- **Driver only.** No passengers behind a flash boiler.
- **It can tip.** On a 10 m bend, at about 10 mph with the driver sitting still.

What the design asks for, and what the drawing shows:

| Protection | In the 3D model |
|---|---|
| Probe at the coil outlet shuts the gas at 350 °C | the probe; not the valve |
| Gas also shuts if the flame goes out or the water pressure is lost | not drawn |
| Relief valve on the cold water feed, 25 bar | yes |
| Brake that comes on, and gas that shuts, when the driver lets go of the lever | a lever and discs only |
| Gas bottle upright on the truck, its valve within reach | yes |
| Boiler inside a lagged case, exhaust straight up and away from the driver | yes |
| Whistle or horn (Rugby's rules ask for one) and a safety chain to the driving truck | not drawn |

## Inside

![Cutaway of the locomotive](renders/mini_rail/Steam170_PWR_model_cutaway.png)

| | |
|---|---|
| Size | 1.66 m long over the end caps, 0.29 m wide, 0.27 m above the rail; about 2.5 m with the driving truck |
| Weight | loco 60 kg (true scale weight would be 45 kg), truck and gas 45 kg, driver 90 kg |
| Boiler | 9 m of 8 × 1 mm stainless tube in two coils, 0.25 L of water, 20 bar absolute, 300 °C |
| Fire | propane burner, 14 kW at full pull; a 3.9 kg bottle lasts about 3½ hours of that |
| Engine | 3 cylinders, single-acting uniflow, 22 mm bore × 20 mm stroke, 22.8 cc, 35 % cut-off |
| Output | 1.85 N m, 0.38 kW at about 2,000 rpm |
| Drive | centrifugal clutch, forward/reverse box, 4.5:1, all four axles |
| Water | 5 L tank, about half an hour at full pull; the pump runs off the engine and returns the spare |
| Pull | 121 N from the engine; 82 N needed to start on a 1 in 80 climb; grip 88 N on a poor rail, 147 N dry |
| Speed | 6 mph with a driver, the limit [Rugby](https://irp.cdn-website.com/d3fd661f/files/uploaded/RMES%20visitors-1%20%20info_ORm6c9QHSPoxju9iB6wQ.pdf) and [West Wilts](https://wwsme.org/fixed-track-sop/) publish for their tracks |
| Stopping | about 6 m from 6 mph, including a second to react |

**Why a clutch.** With the gas turned down, the engine can tick over, and so keep pumping water through the coil,
while the model stands in a station. It also means the engine need not start itself: at this cut-off it is spun up
first, then drives away.

**Wheels.** Back to back 6 13/16 in, flange 3/16 in deep, tread 13/16 in wide, as quoted by a web search from the
[7¼ in Gauge Society's standards sheet](https://www.sevenandaquarter.org/media/documents/standardsmeasurements.pdf).
The sheet itself would not download here, so check it before cutting metal.

## What comes from the hydroplanes

Model flash steam hydroplanes use a coil boiler, a burner and a small piston engine, and have passed 120 mph
([flash steam history and method](https://onthewire.co.uk/flash.htm)). This model takes that arrangement and turns
it down hard. That page says a flash boiler can reach over 4,000 psi and 650 to 680 °C; this one runs at about
275 psi and 300 °C, because a loco has to stop, start and run for an hour with someone sitting behind it.

## A second body: the hydroplane shell

The same running gear under a three-point hydroplane shape (an original one): pointed hull, two front sponsons and a
tail fin. It is 0.39 m wide over the sponsons and 0.39 m high at the fin, so check the host track's clearances.

![The hydroplane-shaped body](renders/mini_rail/Steam170_PWR_model_hydroplane.png)

## Beating the model speed record

The Guinness [fastest railway model](https://www.guinnessworldrecords.com/world-records/470009-fastest-railway-model)
is 44.82 km/h (27.84 mph), set in Japan in 2018. **On paper this model can beat it, but only with nobody on it.**

| On the same engine and boiler (323 W at the rail) | Driver aboard | Loco on its own |
|---|---|---|
| Top speed on level track | 19 mph | 46 mph |
| Power needed for 27.84 mph | 759 W | 118 W |

For a run at 30 mph the loco would be geared 0.90:1 instead of 4.5:1, carry its own small gas canister in place of
most of the water tank, and be driven and stopped by radio. From rest it needs about 340 m to reach that speed and
60 m to stop, on level track with no bend tighter than 24 m. Twice the engine and boiler power would cut the run-up
to about 130 m. The 46 mph is a limit on endless track, not a speed to expect.

- **Stop it without anyone near it:** brakes and gas shut-off that act by themselves if the radio signal is lost, an
  arrester at the end, and nobody beside the line.
- **Get the rules first.** Guinness's page gives none: no size or gauge limit, track length or timing method. A
  ride-on 7¼ in loco may not count as a "railway model".
- **Not with a rider.** That needs more than twice the power, on a machine that tips at about 10 mph on a 10 m bend.

## Scale speed

At 1:7.8, 6 mph on the model looks like 47 mph. The 1938 steam record's 126 mph would be 16 mph on the model, and
170 mph would be 22 mph. **It is not designed to carry a driver at either.** At those speeds it would need bends no
tighter than 26 m and 47 m, different gearing and a private straight track, with its own safety case.

## Not checked

- The engine's efficiency and the coil's heat transfer are assumptions. A poor small engine would use more water and
  gas than shown.
- Whether a 3.9 kg bottle can give 1.1 kg of gas an hour in cold weather.
- Frame, bogies, brakes, valve gear and pipework are placeholders that show where things go.
- The 1 in 80 climb, 10 m bend and rolling resistance are guesses until a host track is chosen.

## Rebuild it

```
python mini_rail_sizing.py
blender --background --factory-startup --python mini_rail_blender.py
```

The first prints every number above from its assumptions. The second redraws the three pictures (tested with Blender
4.1); add `-- --blend model.blend` to keep the scene and turn the model round in Blender.
