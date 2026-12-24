# Steam 30-PWR (Power-to-Weight Ratio): a wedge record car for miniature railways

A radio-controlled car for 7¼ in gauge track, with nobody on it, to try for the model speed record. It is a wedge of
flat sheet on four driven wheels, powered by a flash boiler, steam engine and feed pump of the kind used in
radio-control model boats. None of them is chosen yet.

**A paper study. Nothing here is designed, strength-checked, built or tested, and these are not drawings to build
from.** It has had one [review on paper](STEAM30_REVIEW.md), which gives no authority to build or run it; that page
ends with what was changed afterwards.

![The wedge record car, with its painted windows](renders/steam30/Steam30_PWR_hero.png)

The mark to beat is the Guinness
[fastest railway model](https://www.guinnessworldrecords.com/world-records/470009-fastest-railway-model):
44.82 km/h (27.84 mph), set in Japan in 2018. The car is **named for 30 mph**, a modest step past that, and **sized for
a top speed of 35 mph**, so that it has room to spare. The record page gives no rules (size, gauge, track or timing), so
**ask for them before building anything**. Whether this car would be eligible is not known.

The windscreen and cab windows are paint: a joke, and a way of making it look like a model of an engine. Whether that
is enough for it to count as one is a question for the rules.

## Read this first

- **It is a heavy thing to have loose.** About 18 kg at 35 mph carries the energy of 18 kg dropped from 12 m. Nobody
  stands beside the line, and there is a soft arrester past the braking point.
- **The club boiler codes do not cover it.** The
  [Boiler Test Code 2018, Volume 1](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-1.pdf)
  (clause 4.4) and
  [Volume 2](https://fmes.org.uk/wp-content/uploads/2021/04/Boiler-Test-Code-2018-Volume-2.pdf) (clause 2.5) both
  exclude flash boilers, so a club inspector cannot certify it under them. It needs a commercial test, an insurer who
  accepts that test, and the host track's agreement.
- **A coil that has run dry can be weakened.** Look for blisters, kinks and thinned patches, be wary of a used one, and
  have any coil tested by someone competent. The working pressure and the relief setting come from that person, and are
  well below the test pressure.
- **If the water stops with the burner on, the coil overheats in seconds.** The gas has to shut by itself.

| Protection (proposed, none tried) | In the 3D model |
|---|---|
| Gas shuts if the coil outlet gets too hot (350 °C is drawn, not proven: set it for the real boiler) | probe and valve |
| Gas shuts if the engine stops, because the pump stops with it | speed sensor and valve |
| Lost radio signal: gas shuts, water is bypassed, brakes come on | valve, brakes and servos |
| No power: the gas valve is one that closes on its own | valve |
| Brakes put on by a spring and held off by the servo. Test this with the battery unplugged | not the spring |
| Relief valve on the water feed, set no higher than the working pressure given by whoever tests the boiler | yes |
| Rail guards at all four corners, in case it leaves the rails | yes |
| Aerial outside the body, because a metal body blocks the radio | yes |
| Arrester at the end of the track | not drawn |

**A turning engine does not prove that water is flowing.** A failed pump, a blocked feed or an open bypass could leave
the coil dry with the engine still turning. Sensing the water itself has not been designed. How the plant is started,
with these cuts in place, is for whoever reviews the real thing.

## Inside

![Side view with the near side of the body removed](renders/steam30/Steam30_PWR_cutaway.png)

| | |
|---|---|
| Size | 760 mm long, 240 mm wide, 255 mm above the rail; wheelbase 420 mm |
| Weight | about 18 kg; centre of gravity about 100 mm above the rail |
| Wheels | four 117.5 mm (4 5/8 in) plain disc wheels on 5/8 in axles, the kind sold for 7¼ in wagons |
| Drive | all four wheels, by toothed belts from a countershaft; centrifugal clutch; no reverse |
| Ride | the front axle rocks on a centre pin against two rubber blocks, to keep all four wheels on the rail |
| Brakes | a 44 mm disc on each axle, under the deck, put on by springs |
| Plant | flash boiler in a case up to 240 × 112 mm; engine within 110 × 100 × 86 mm, driving its own feed pump |
| Fire | gas, from a tank lying in the feed water so that it does not freeze |
| Body | six flat pieces of 1 mm aluminium, open underneath, lifting off in one |

![The same car with the body off](renders/steam30/Steam30_PWR_chassis.png)

## What the plant has to give

Holding 35 mph takes only about 100 W at the wheels. The rest is for getting there before the track runs out.

| At the wheels at full speed | Heat into the water | Burner | From rest to 30 mph | From rest to 35 mph |
|---|---|---|---|---|
| 100 W | 2.7 kW | 4.5 kW | 340 to 840 m | never |
| 200 W | 5.3 kW | 9 kW | 120 to 220 m | 210 to 320 m |
| 400 W | 10.7 kW | 18 kW | 85 to 90 m | 115 to 125 m |

The first figure of each pair has the full power from a standstill, held back only by grip. The second has no more
pull at low speed than at 35 mph, as a small steam engine on one gear may well give. Which is nearer depends on the
engine, which has not been chosen.

**Look for 200 W at the wheels**, which is about 235 W at the engine shaft, **from an engine that pulls harder when
slow**. A run then takes about 1.8 g of water a second. With half that power 35 mph is out of reach. The heat figures
assume a small flash engine that turns 4.4 % of the heat in the water into work at the shaft. **Ask whoever supplies it
how hard it pulls when slow and how it is started**, and see it running before you pay if you can. If it burns petrol or
paraffin it needs a gas burner in its place, or the club's agreement to liquid fuel.

**Gearing.** At 35 mph the wheels turn about 2,540 rpm. Choose the first pair of pulleys to suit the engine:

| Engine speed at full power | 3,000 rpm | 5,000 rpm | 8,000 rpm | 12,000 rpm |
|---|---|---|---|---|
| Overall ratio | 1.2 : 1 | 2.0 : 1 | 3.1 : 1 | 4.7 : 1 |

## The air

![Air speed round the car at 35 mph, sliced down the middle](renders/steam30/Steam30_PWR_airflow.png)

One airflow run (OpenFOAM, half the car and its mirror image, moving ground, turning wheels) puts the air drag at about
4.2 N at 35 mph: a drag coefficient of 0.57 on the body's 240 × 207 mm face, against a first guess of 0.5. The body is
most of it; the wheels, axles and frame add about an eighth. The air presses the car down by about 1.4 N, too little to
matter on 18 kg.

**Treat the figure as rough.** It is one run on a coarse mesh of about 540,000 cells, with no finer mesh to check it
against. The force settled to within about 1 %, four faces of the mesh failed the skew check, and the belts, brake
discs and aerial were left out. The run-ups above use it. With a coefficient as high as 0.8, 200 W would need about
240 m instead of 210 m to reach 35 mph.

## Track length, for planning

**210 to 320 m to get up to 35 mph, and 140 m to stop**, level and straight, plus the timed stretch and the arrester.
For 30 mph: 120 to 220 m, and 105 m. Stopping allows one second at full speed before the brakes bite, then a gentle
0.10 g: at the adhesion assumed, 0.15 g could already slide the rear wheels. These are planning figures, not a proven
safe length. On bends tighter than 27 m radius the inner wheels would lift at 35 mph (20 m at 30 mph), by a
standing-still sum only, and a short car may derail well before that. A loop with very gentle curves would let it build
speed over more distance.

## Parts

| Part | Number | Notes |
|---|---|---|
| Wheels | 4 | 4 5/8 in tread, 5/8 in bore, for example the [17D plain disc wheel](https://www.17d-ltd.co.uk/wheels/7-25-Wheels-Bogies/7-25-inch-gauge-disc-wheel) |
| Axles | 2 | 5/8 in bright steel, 236 mm long |
| Axle bearing units | 4 | 5/8 in bore |
| Countershaft and bearings | 1 + 2 | 12 mm bright bar, 90 mm long |
| Toothed belts, 3 mm pitch, 15 mm wide | 3 | about 300, 408 and 648 mm: take the nearest stock length and slot the mountings to tension them |
| Pulleys | 6 | one 24-tooth, one 60-tooth, four 36-tooth (change the first two to suit the engine) |
| Centrifugal clutch | 1 | picked to take up just below the engine's working speed |
| Chassis plate and axle cradle | 1 + 1 | 4 mm aluminium, 640 × 156 mm and 56 × 156 mm, the cradle slotted for its brake disc; pivot pin and two rubber blocks |
| Brake discs, cable calipers | 2 + 2 | 44 mm discs from 3 mm steel, small calipers, with springs to put them on |
| Gas tank and shut-off valve | 1 + 1 | a model boat tank that lies flat; a 12 V valve that is closed without power |
| Feed water tank | 1 | about 130 × 140 × 70 mm, open-topped |
| Relief valve | 1 | adjustable, made for water, covering the boiler's pressure |
| Radio with failsafe, servos, battery | 1 set | two servos: brakes and water bypass |
| Cut-off controller | 1 | microcontroller board, thermocouple and amplifier, speed sensor, relay |
| Rail guards | 4 | steel strip |
| Paint for the windows | 1 tin | or vinyl |
| The plant | 1 set | boiler, burner, engine, feed pump, and whatever starts it |

**Body.** Side outline, in mm from the tail and above the rail, two off: (0, 48), (0, 255), (570, 175), (760, 70),
(760, 48). Between the sides, all 238 mm wide: nose face 22 mm, front slope 217 mm, top 576 mm, tail 207 mm. Cut a
55 mm hole in the tail for the flue, its centre 122 mm above the bottom edge, and an 8 mm hole in the top for the
aerial, 20 mm back from its front edge and 84 mm right of the centre line. Add slots over the boiler and beside the
burner: the pictures only paint them.

## Build it in this order

An outline of what to do first, not a firing or running procedure: that needs a competent person and the real plant.

1. Get the record's rules, and ask a club about its longest straight, tightest bend and what it would allow.
2. See the plant run, then have the boiler tested.
3. Build the chassis and wheels, and roll it unpowered to check it follows the track.
4. Fit the radio, brakes and cut-offs, and try every cut-off on the bench before there is any fire.
5. Steam it with the wheels off the rail.
6. Run it slowly, then a little faster each time, filming the wheels.

## Not checked

- The plant has not been chosen: its power, pressure, engine speed, size and pull when slow are all unknown.
- The brakes: no calipers have been chosen, and the balance between the axles, the delay and wheel lock have not been
  tried.
- How a short four-wheeler rides at 35 mph. It may weave from rail to rail; step the speed up and watch.
- Weights are estimates, the wheels worked out from their size. Aluminium wheels would save about 3.4 kg and about
  50 m of run-up to 35 mph.
- The air drag rests on one coarse run, and nothing has been measured. Side winds were not run.
- The 3D model's fit check covers the brakes, cables, drive, the rocking front axle and lifting the body off, but not
  the plant's pipework. Chassis, cradle, bearings, belts and brakes are placeholders that show where things go.
- Wheel back-to-back, flange and tread width follow the standard-gauge column of the
  [7¼ in Gauge Society's standards sheet](https://www.sevenandaquarter.org/media/documents/standardsmeasurements.pdf).
  Check the wheels you buy against it.

## Rebuild it

Run these from inside this folder.

```
python steam30_sizing.py
blender --background --factory-startup --python steam30_blender.py
blender --background --factory-startup --python steam30_blender.py -- --check
python steam30_cfd.py --work FOLDER
python steam30_cross_check.py
```

The first prints the sizes, weights, run-up and stopping distances, gearing and sheet sizes from its assumptions. The
second redraws the three pictures of the car (tested with Blender 4.1); add `-- --blend wedge.blend` to keep the scene
and turn the car round in Blender. The third draws nothing and lists any parts that cross. The fourth is the airflow
run: it needs OpenFOAM, takes about 35 minutes on a laptop, and `FOLDER` is a new folder whose path has no spaces. What
the run gave is kept in [results/airflow/steam30](results/airflow/steam30), and
`python steam30_cfd.py --picture-only` redraws the airflow picture from it without OpenFOAM (numpy and Pillow). The
last is the reviewer's check of the arithmetic, edited slightly to match the new figures.

## Licence

The code is MIT. The documents, pictures and saved results are CC BY 4.0. [LICENSING.md](../LICENSING.md) has the details
and says what none of it may be used for.
