# Results behind the published figures

The outputs of the airflow and boiler runs, kept so the figures can be checked and redrawn without OpenFOAM or OpenModelica. Everything here is model output. Nothing was measured.

All commands run from the folder above this one. `OUT` is any folder outside `results/`.

## Airflow (`airflow/`, about 21 MB)

OpenFOAM v2606, run on 9 and 10 December 2026 (`steam30` on 24 December). One folder for each run, laid out as `casing_cfd.py` leaves it and cut down to what the scripts read: `results.json` (drag and lift by group, mesh, iterations), the force history (`postProcessing/forces_total`, which shows how settled the run was), y+ (`postProcessing/yPlus`) and, for the runs behind a picture, the slices and surfaces it is drawn from.

| Folder | The run | Behind |
|---|---|---|
| `earlier_body_main`, `earlier_body_second` | The earlier body, on the main mesh (with surface layers) and the second | [CASING.md](../CASING.md) |
| `buffers_showing_main`, `buffers_showing_second` | The casing with its buffers showing | CASING.md |
| `buffers_covered_main`, `buffers_covered_second` | The casing with its buffers covered (the 0.28) | CASING.md. The second is also the "shut" run in [WIND_AND_OPENINGS.md](../WIND_AND_OPENINGS.md) |
| `short_caps_main`, `short_caps_second` | The first, short buffer covers | CASING.md |
| `openings_still` | The roof openings working, still air | WIND_AND_OPENINGS.md and [COOLING.md](../COOLING.md) |
| `openings_side_wind` | The same with a side wind (15° to the track) | the same two pages |
| `ahmed25_same`, `ahmed25_matched`, `ahmed35_same`, `ahmed35_matched` | The standard test shape | CASING.md, "Checked against a standard test shape" |
| `steam30` | The small Steam 30-PWR wedge car at 35 mph, one coarse mesh (`steam30_cfd.py`) | [STEAM30.md](../STEAM30.md) |

To rebuild the tables and pictures (numpy, scipy and matplotlib):

```
python casing_charts.py --current results/airflow/earlier_body_main --casing results/airflow/buffers_showing_main --casing_covered results/airflow/buffers_covered_main --out OUT
python casing_validation.py --work results/airflow --report-only --picture OUT/test_shape.png
python wind_study.py --closed results/airflow/buffers_covered_second --still results/airflow/openings_still --yaw results/airflow/openings_side_wind --out OUT
python roof_study.py --still results/airflow/openings_still --yaw results/airflow/openings_side_wind --picture OUT/roof.png
python steam30_cfd.py --picture-only --picture OUT/steam30_airflow.png
```

## Boiler (`boiler/`, about 25 MB)

OpenModelica 1.27.1 with ThermoPower 4.0.0 (commit f8c7b21) and the Modelica Standard Library 4.1.0, run on 11 and 12 December 2026. The feed-water-stops runs, one packed CSV file (`.csv.gz`) for each, at every time step the run wrote.

| File | The run |
|---|---|
| `falls1` | One boiler loses its water; the other three hold the steam pressure |
| `falls0` | Every boiler loses its water at once |
| `full1` | One boiler, with `--full-boiling` |

`screen_built_stops/` is ThermoPower's tube model and `screen_msl_stops/` the standard library's pipes. `cross_check.json` holds the firing they were run at. ThermoPower's `full1` is from the one run of that case that finished (11 December): the repeat on 12 December stuck, as [BOILER_SIM.md](../BOILER_SIM.md) says.

To work the times out again, and draw the two-model picture, with no solver (numpy, scipy, matplotlib, fluids and iapws):

```
python boiler_cross_check.py --from-saved --work results/boiler --chart OUT/second_model.png
```

That prints both comparison tables in BOILER_SIM.md. ThermoPower's `falls1` and `falls0` here are also, byte for byte, the output of the `boiler_sim.py --water-stops` runs behind its main table. The picture of those runs, `renders/boiler_sim/Steam170_PWR_water_stops.png`, is drawn as `boiler_sim.py` runs, so drawing it again means running the solver again.

## Not kept

- The airflow fields and meshes, several gigabytes. `casing_cfd.py` makes them again, at about 30 to 90 minutes a run (`steam30_cfd.py` for `steam30`, about 35 minutes).
- Trial runs, superseded runs, and the first airflow runs with the wrong turbulence setting.
- Solver logs, which carry the computer's folder paths.
- The third boiler library's unfinished runs, and the steady boiler runs behind the layout and sizing tables (`boiler_sim.py` makes them again).

The speed figures need nothing saved: `casing_water.py` and `run_plan.py` work them out again in about a minute.

Licence: CC BY 4.0, see [LICENSING.md](../LICENSING.md).
