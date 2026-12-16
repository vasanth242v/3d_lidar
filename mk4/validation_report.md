# MK4 validation report

I checked the geometry and scan logic in software. The results below describe the Blender model and the offline Python examples. The physical scanner still needs a bench prototype.

[Reproduction instructions](README.md) · [Design criteria](requirements.md) · [Assembly notes](assembly.md)

## Coverage and motion

| Check | Method and observation |
| --- | --- |
| [Saved animation](checks/readback.json) | Reopened 144 frames and checked yaw, tilt, marker radius and ribbon positions against the model. The head reached both −180° and +180°. The animation shows two elevations, 0° and +15°. |
| [Optical clearance](checks/screen.json) | Sampled 73 yaw positions at 5° intervals, 71 tilt positions at 1° intervals, two apertures and nine rays per aperture. All 93,294 rays cleared the selected geometry over the first 150 mm. |
| [Part interference](cad/verify.py) | Checked 382 selected surface pairs in 339 poses, including the animation and a 13 × 15 grid. The only reported contact was the intended junction between the tilt lead and its terminal. |
| [Exported meshes](checks/parts.json) | Reimported all ten STLs. Each had one shell, positive volume, matching dimensions and zero detected bad edges or crossings. Very small triangles remain on some surfaces. |
| [Scan order](scan_plan.py) | Five example rows each contain 360 unique directions. The final sample shares the first sample’s map index. Its signed yaw carries over to the next row without a jump. |

The optical test assumes aperture offsets of ±5.25 mm, a 5.25 mm radius and a 1.15° half-angle for the rim rays. It checks near-field obstructions in the modeled assembly. Range accuracy and real sensor alignment require measurements.

## Cable and indicator

The [travel calculation](cad/travel.py) sampled yaw at 0.5° intervals. Simply extending MK3 travel reduced the minimum clearance between the cable fold and the connector to 1.145 mm. Changing the route raised this to 7.566 mm at −180°. Both measurements use the same ±180° travel. [Full travel results](checks/travel.json)

The rolling loop uses concentric arcs with radii of 46 mm and 18 mm, joined by a semicircle of radius 14 mm. Let ψ be signed yaw in radians and φ the angle of the outer arc. The nominal active length excludes the connector tails.

```text
φ = 160π/180 + 18ψ/64
L = 46φ + 14π + 18(φ − ψ) = 222.704 mm
```

The yaw terms cancel. In the [discretized path](checks/screen.json), the measured variation in length was approximately 0.002 mm across 361 yaw positions. The smallest modeled radial gaps were 1.825 mm at the hub and 1.814 mm at the outer wall. The upper lead’s minimum centerline bend radius was 5.30 mm.

The [marker](drawings/02_turn_states.png) follows a spiral. Its radius in millimeters is `35 + yaw_degrees / 30`. At the two rear positions this gives 29 mm and 41 mm. The guide calculation sampled 1,561 positions, including the 15° reserve at each end. The smallest nominal gap from the centered pin to the slot wall was 0.346 mm.

## What still needs hardware

- Measure the fold clearance under load and check bend ratings, strain relief, abrasion and fatigue over repeated reversals.
- Measure the effect of the larger deck and sliding pin on motor load, backlash and stopping distance. Verify the home reference and independent travel limits.
- Compare scans of a fixed target in both directions. Measure angular repeatability, timing, alignment error and the discontinuity at the rear seam.

The scan plan contains angles and map indices. It has no measured returns or motor timing.
