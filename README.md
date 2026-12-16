# MK4 · A 360° 3D LiDAR scanner

**How can a wired sensor see all the way around a robot without twisting its cable?** I modeled a TF-Luna on a rotating platform that sweeps from −180° to +180°, tilts, then scans back. A flexible ribbon rolls under the platform as it turns.

![Blender animation of the MK4 scanner rotating and tilting, paired with a top view of the moving ribbon and beam](mk4/drawings/MK4_motion.gif)

*Blender simulation at illustrative speed. The mechanism is a design study awaiting physical tests.*

[Open the Blender model](mk4/cad/MK4.blend) · [Inspect the scan planner](mk4/scan_plan.py) · [Read the validation report](mk4/validation_report.md)

## From MK2 to MK4

I followed Charles Grassin’s [3D LiDAR Scanner MK2](https://github.com/CGrassin/3d_lidar) to understand how a single range sensor can produce a 3D scan. His design steers the beam with a mirror. For MK4, I put the sensor itself on a tilting cradle and explored how far the head could turn with a wired connection.

My first direct-view model, MK3, covered 240°. Extending its travel to a full turn brought the cable fold within **1.15 mm** of the moving connector. I changed the cable route and shortened the active ribbon by 22.34 mm. The revised model gave **7.57 mm** of clearance at the same travel limits. The larger rotating deck adds material, so motor load is one of the next things to test.

| Modeled configuration | Total sweep | Active ribbon | Minimum fold clearance |
| --- | ---: | ---: | ---: |
| MK3 | 240° | 245.04 mm | 15.48 mm |
| MK3 with extended travel | 360° | 245.04 mm | 1.15 mm |
| **MK4** | **360°** | **222.70 mm** | **7.57 mm** |

[Compare the design options](mk4/decision_log.md) · [Inspect the clearance calculations](mk4/cad/travel.py) · [View the results](mk4/checks/travel.json)

## One heading, two cable positions

At both ends of a sweep, the sensor faces the rear. The cable winds differently at each end. A pin riding in a spiral groove sits 29 mm from the center at −180° and 41 mm away at +180°. That gives the operator a visible indication of the winding state.

![Top views at minus 180, zero and plus 180 degrees, showing the position indicator above and cable path below](mk4/drawings/02_turn_states.png)

The [Python planner](mk4/scan_plan.py) keeps the signed angle for motion and uses a circular index for the map. Both rear positions land in bin zero. The planner retains the final position for the reversal and excludes its duplicate reading from the map.

## Run the scan checks

From the repository root, run these commands with Python 3.11. Both scripts use the standard library and work offline.

```sh
python mk4/direct_view.py
python mk4/scan_plan.py
```

The first script checks three known 3D points. The second generates [a sample scan plan](mk4/checks/raster_example.csv) for five elevations. Each row has 361 positions and 360 distinct headings. Across all five rows, the planner excludes five duplicate endpoints and keeps 1,800 directions.

To inspect the mechanism, open [MK4.blend](mk4/cad/MK4.blend) in Blender 5.3.1 and press **Space**. Frames 43–103 show a full pass at +15° tilt. [Rebuild the model and rerun the geometry checks](mk4/README.md).

## What the model shows

| Check | Result |
| --- | --- |
| [Optical path](mk4/checks/screen.json) | 93,294 sampled rays cleared the modeled parts over a ±35° tilt range. |
| [Motion](mk4/checks/readback.json) | All 144 saved frames matched the planned joint angles and indicator positions. |
| [Parts](mk4/checks/parts.json) | Each of the 10 exported meshes reopened as a single connected shell. |

The next bench tests are cable fatigue, reversal repeatability and scan alignment against a fixed target. The MK4 model has no motor controller or measured point cloud. The MK2 firmware assumes a rotating mirror and is incompatible with the MK4 motion limits.

## Reference and credit

The [MK2 reference folder](reference/mk2) contains Charles Grassin’s original firmware, Processing viewer, electronics diagram, mechanical files, photograph and documentation. I preserved the [MIT license and copyright notice](reference/mk2/LICENSE). The files match [upstream revision 12f4625](https://github.com/CGrassin/3d_lidar/tree/12f4625f1f74d1640e0fbab33b1ab99635cf66d7).

The [MK4 folder](mk4) contains my follow-on design study, Python tools, drawings and simulation results.
