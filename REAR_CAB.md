# Research: the crew at the back, driving by screen

*The rear cab was not taken. The crush nose chosen instead is now in the 3D model and the weights, as space and weight only.*

The idea: seat the crew at the tail, with cameras and a screen in place of a windscreen, so the whole vehicle is between them and whatever it hits.

## The short answer

- **It helps in the likelier crashes:** running out of track, or hitting something after braking hard. On paper, the head-on speed the crew might come through rises from about 45 mph to between 65 and 85 mph.
- **It still does not make 170 mph survivable.** Stopping from that gently enough needs about 10 m of crushing, more than the whole body.
- **It trades one danger for others.** The boilers, turbine and fuel are all ahead of the crew, and fire, steam and hot gas blow back towards them.
- **There is a simpler way to get most of the gain:** leave the crew where they are and build the front end cap as a crush nose, as a Formula 1 car does with its nose. On paper that gives about 75 mph. **This is the one chosen.**

![Three side views of the vehicle: before; with the crew at the back facing backwards and watching a screen, cameras at the nose and the fuel moved forward; and as chosen, with the crew left at the front and a crush nose in the front end cap](renders/cockpit/Steam170_PWR_rear_cab.png)

## What would change

- **They sit facing backwards.** The tail is too low to seat them facing forwards, so the cab becomes a mirror image of today's. A screen makes that possible, and it suits a head-on hit: rear-facing seats [did better in isolated tests, though the point is debated](https://jmvh.org/wp-content/uploads/2025/11/ADFHealth_8_2_76-81.pdf). They should sit up, not lie back, or a head-on hit would drive them up the seat.
- **The hood over them can be solid:** no glass to break and nothing for a bird to come through. The Formula 1 cell, hoops and harness still go inside.
- **The nose becomes a crush structure,** where the cab was.
- **The fuel moves forward** to just behind that structure. This is the weakest part of the idea.

| How much can crush ahead of the crew | Head-on speed they might come through |
|---|---:|
| Before: a 0.7 m crush zone | 45 mph |
| Crew at the back, fuel moved forward: 1.45 m | 65 mph |
| Crew at the back, fuel found a home elsewhere: 2.4 m | 85 mph |
| **Crew at the front, plus a 1.25 m crush nose in the front cap: 1.9 m (in the model now)** | **75 mph** |

These take 30 g as what a harnessed crew might come through (assumed), a structure that crushes perfectly evenly while pushing back with about 6 MN, and every heavy part staying on its mountings. Real figures would be lower.

## Against it

- **What is ahead of them.** Drag racing moved the engine behind the driver after [a gearbox that exploded in front of one cost him half a foot](https://nhra.com/news/2015/front-back-rear-engine-transition). Here the boilers at 69 bar, the turbine at 24,000 rpm and the fuel would all be ahead. The fire wall, mountings and burst shields would have to stand much more.
- **Fire and heat travel backwards** at speed. The airflow runs have the roof gas at up to about 120 °C over the tail.
- **Everything depends on the cameras.** NASA's X-59 research aircraft [has no forward window and uses cameras and a screen](https://www.nasa.gov/aeronautics/nasa-completes-tests-of-x-59-external-vision-system), though it keeps side windows. A US air tanker's camera view [gave poor depth and washed out in changing light](https://www.airandspaceforces.com/article/eyes-on-the-boom-re-visioning-the-kc-46/) and had to be redesigned. This vehicle would need two cameras, two screens on separate power, lens washing, and automatic braking if the picture is lost. Driving forwards while facing backwards would take practice.
- **A hit from behind,** after a spin, has only the 0.7 m rear crush zone.
- **Balance:** about 0.85 t shifts on to the rear bogie (the crew's end now carries the safety kit) and would have to be moved back.
- Whether anyone would approve a rail vehicle driven by screen alone was not looked up.

## The crush nose instead

The front cap already reaches 1.6 m ahead of the chassis and holds nothing but the buffers and draw hook. Built as a crush structure and bolted to the chassis, it gives most of the rear cab's gain while the crew keep a windscreen, and the boilers, fuel and any fire stay behind them. In the model it is two blocks each side, 1.25 m long, clear of the draw hook and buffers, at 220 kg with its mounting; they sit a little below the underframe, because the cap slopes down to its tip. It still has to come off with the cap for coupling, which at that weight needs lifting gear. It is meant to bolt to the chassis by a mounting of its own, so that the cap's [latches](WIND_AND_OPENINGS.md#end-cap-fixings) do not carry it. The cap's rounded tip would not crush as evenly as the sum assumes.

## What the rear cab might also buy

The windscreen and raised roof leave the front, where the airflow model finds its [biggest patch of drag](CASING.md#what-the-airflow-model-says). The hood at the tail would cost something back. Only an airflow run can say which way it goes, and with so little thrust to spare it matters.

## Next steps

1. Size the crush nose and its mounting: the 220 kg is an allowance.
2. Check the chassis, the cell and every heavy mounting can stand its 6 MN push and 30 g.
3. Ask a crashworthiness engineer whether any of this holds up.
4. Only if the rear cab is taken further: an airflow run with the hood at the tail, a place for the fuel away from both ends, and the pod's layout.

The figures come from `python cockpit_study.py --layout-picture renders/cockpit/Steam170_PWR_rear_cab.png`.
