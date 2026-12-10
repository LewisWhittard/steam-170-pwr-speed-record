# Safety: Formula 1 and aircraft practice together

*In the design as space and weight only: the 3D model, the weights and the speeds carry it. Nothing is sized, designed or tested, and nobody qualified has looked at it.*

The question: can a mix of the two make this vehicle actually safe?

## The short answer

- **Much safer, but not safe.** Hitting something solid at 170 mph would still kill the crew, whatever is fitted.
- **The two cover different halves.** Formula 1 is mostly about living through a crash. Aircraft practice is mostly about not having one, and about fire.
- **The mix has been tried.** Racing hydroplanes, which can flip at speed, [put a fighter jet's canopy over the driver from 1986](http://thunderboats.ning.com/page/ron-jones-and-the-f-16-safety-canopy), and enclosed racing boats [carry the driver's own oxygen and an escape hatch](https://en.wikipedia.org/wiki/Hydroplane_racing).
- **The best known aircraft device does not carry over:** no ejection seat.
- **The measures on the vehicle are not the best that can be done.** The bigger gains are in [how it is proved and run](#going-further).

![Side view of the vehicle with five Formula 1 measures round the cab and nose, seven aircraft measures along the vehicle and guides on the bogies, and a drawing of the overhead wire 2.7 m above the crew's helmets](renders/cockpit/Steam170_PWR_safety.png)

## Not having the crash (from aircraft)

The first risk on the register is [the bogies hunting and derailing the vehicle](engineering_challenges.md#1-high-speed-bogie-hunting-at-54-t-axle-load-and-22-m-wheelbase). No cockpit fixes that. A [first estimate](BOGIE_HUNTING.md) says springs and dampers could be chosen to keep it above the top speed, which is not proven. Two of the practices below are [already planned](engineering_challenges.md#1-high-speed-bogie-hunting-at-54-t-axle-load-and-22-m-wheelbase): working up in steps, and sensors on the bogies with an agreed point to give up. The change is to make the stop happen by itself.

| Aircraft practice | For this vehicle |
|---|---|
| Work up to full speed in steps | Each speed run clean before trying the next |
| Sensors that act by themselves | Sensors on both bogies that shut off the steam and brake at the first sign of hunting, which [shows in the bogie's sideways shaking](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11398272/) |
| A ground team watching live data | Someone outside who can call the run off |
| Limits agreed before take-off | No run on wet rail, in gusts over 10 mph ([why](LIFT.md)), or without the line walked |
| Two of everything vital | Brakes and parachute already; two shake sensors on each bogie, and a battery of its own for the automatic stop |
| Closed airspace | Nothing else on the line: this vehicle [may not even show on the signalling](engineering_challenges.md#5-track-circuit-shunting-of-a-light-vehicle) |

## Going further

In order of how much each would do. The first two are in [the plan](PHASED_PLAN.md#stage-4-high-speed-campaign-and-record-attempt), the third is in the model, and the plan now includes the last two.

1. **Prove it empty first.** Run each speed with nobody aboard before anyone rides at it, driven from the ground, with weighted dummies in the seats that record what a person would feel. If the radio link drops, it stops itself. The crew board only once it has done that speed empty. A British train has [run at 100 mph with nobody aboard](https://blog.railwaymuseum.org.uk/operation-smash-hit/), in a crash test in 1984.
2. **Three steps: about 127 mph, then 141, then a decision on 170.** The first carries not much over half the energy of 170 mph and needs about 3.1 km of level run-up instead of 16.7 km. See [the plan](PHASED_PLAN.md#stage-4-high-speed-campaign-and-record-attempt).
3. **Guides on the bogies** that hold a derailed vehicle to the rail, as [Japan's bullet trains carry](https://trid.trb.org/View/914266). They would have to clear the points and crossings on the course. The model has eight, under the axleboxes, 8 cm above the rail (assumed). They hang below the casing's skirts and are not in the airflow model, so the 0.52 drag target has to cover them.
4. **Spin the bogies on a roller rig** before they touch a track, to find where hunting starts. The [rig at Huddersfield](https://research.hud.ac.uk/institutes-centres/irr/harold/) stops at 200 km/h (124 mph), so full speed would need a [faster rig abroad](https://rvl.swjtu.edu.cn/info/1256/3709.htm).
5. **Have qualified people work through every way it can fail,** and show that each is unlikely enough or survivable.

## Fire, steam, gas and flying pieces (from both)

- **One fire handle, which also works by itself:** gas off at the tank, burners out, plant air shut, extinguishers fired, cab on its own air. The valves, detectors and extinguishers already have weight allowances.
- **A fire wall to the aircraft standard.** "Fireproof" there means [standing a flame of about 1,100 °C for 15 minutes](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC20-135.pdf). The model adds 20 kg to bring its wall up to that, with no design.
- **Each person's own air, in a sealed cab,** against steam, gas and smoke. The weights had the breathing air with the fire bottles at the far end of the vehicle, where a crash could cut it off. It is now in the cab, with an allowance for sealing the cab.
- **Plan for the turbine bursting,** as [aircraft layouts do](https://www.faa.gov/sites/faa.gov/files/2022-11/AC_20-128A.pdf): lay its shaft along the vehicle, so pieces fly out sideways and not into the cab or the fuel, and size the burst shields to hold them. The model now draws the shaft that way, with a ring round the turbine; the 120 kg of burst shields are not sized.

## Living through it (from Formula 1)

In the model: the [cell, hoops, halo and harness](F1_COCKPIT.md), with a hatch in each side of the cab as a second way out, and the [crush nose](REAR_CAB.md#the-crush-nose-instead). Also allowed for: seats that medics can lift out with the person still strapped in, and a tough one-piece screen like a fighter's canopy, built to the [rail windscreen impact standard](https://standards.iteh.ai/catalog/standards/cen/70777641-a7b0-4f79-b7f9-8ed637c4b426/en-15152-2019).

## Left out, and why

- **Ejection seats.** The overhead wire is only 2.7 m above the helmets, and a seat pushing at 15 g (assumed) is there in a fifth of a second. Fired from a rolling vehicle it would go into the ground. In one small study [6 of 26 aircrew who ejected broke a bone in their back](https://boneandjoint.org.uk/Article/10.1302/1358-992X.94BSUPP_III.BOA100). A test line with no wires or bridges removes the first problem, not the others.
- **Seats that give way under a hard landing,** as helicopters have. There is only about 6 cm under the crew, and a rail vehicle has little height to fall.
- **A canopy or roof that blows off:** see [why not](F1_COCKPIT.md#why-not-blast-the-roof-off).

## What stays dangerous

- Hitting anything solid at speed. The vehicle carries about 62 MJ.
- Leaving the rails beside a bridge, post or platform.
- The crash itself breaking a steam pipe or a fuel line.
- Everything here is untested, and nobody qualified has looked at it.

**The one change that would keep the crew truly safe is to leave them off** and drive it from the ground, as a drone is flown. The design keeps two crew, so this is not suggested. Whether a record would count without them was not looked up.

## What it adds to the vehicle

| Allowance (assumed weights) | kg |
|---|---:|
| Roll hoops, halo bars and cell stiffening | 250 |
| Crush nose in the front end cap, with its mounting | 220 |
| Derailment guides | 100 |
| Impact-tested screen, beyond plain glass | 50 |
| Data recorder and remote driving kit | 40 |
| Bogie sensors, automatic stop and its battery | 30 |
| Head restraints and lift-out seat fittings | 20 |
| Second way out: a 0.70 by 0.48 m hatch in each cab side | 20 |
| Fire wall to the aircraft standard | 20 |
| Cab sealing | 10 |
| **Total** | **760** |

- **Weight and speed.** The ceiling went from 20.5 t to 21.4 t, which kept 8.6 % of the calculated weight as room for growth (7.6 % since the [yaw dampers](BOGIE_HUNTING.md) were added). At the 0.52 drag target, 170 mph on flat track now takes 286 s and 16.7 km (267 s and 15.5 km before), 126 mph 93 s (89 s before), and the thrust to spare at 170 mph is 3.0 % (3.4 %). The stop from 175 mph is hardly longer: 3.04 km against 3.01 km.
- **Balance.** Much of the kit is at the front. To keep the bogies equal, the air brake equipment, pumps and train protection equipment moved towards the back, and the recorder went in the tail. Some of that is now near the fuel, so it must be of types that cannot spark. The centre of gravity rose from 0.865 to 0.883 m (0.880 m since the yaw dampers).
- **Shape.** The casing is unchanged apart from the flush frames of the side hatches, so the airflow runs were not made again.

## Next steps

1. Size what the model only blocks out: the cell and hoops, the crush nose, the screen, the fire wall, the burst shields and the guides.
2. Design the remote driving, with an automatic stop if the link drops.
3. Set the limits in the [stop rules](PHASED_PLAN.md#stage-4-high-speed-campaign-and-record-attempt).
4. Try both ways out with two crew in helmets.
5. Ask a crashworthiness engineer and a pressure systems engineer.

The sums behind the ejection and seat points, and the picture, come from `python safety_study.py --picture renders/cockpit/Steam170_PWR_safety.png`.
