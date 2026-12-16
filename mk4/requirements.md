# MK4 design criteria

The target was a 360° pass with a single TF-Luna on a tilting cradle. Each pass begins and ends facing the rear. The cable must follow the motion through both positions and return as the scanner reverses.

These thresholds guided the geometry comparison. They are provisional until the parts and harness can be measured on a bench.

| Feature | Target |
| --- | --- |
| Travel | Sweep from −180° to +180° and back with monotonic yaw on each pass. Retain ±35° tilt. |
| Mounts | Preserve the 30.5 mm sensor spacing and 31 mm motor pattern within 0.02 mm in CAD. |
| Cable path | Avoid crossings. Keep the fold at least 2 mm from either connector and the ribbon at least 1 mm from the hub, floor, cover and rim. |
| Cable length | Limit variation in the sampled path to 0.01 mm. Keep the modeled inner bend radius at or above 13.8 mm. |
| Winding | Retain at least 25° of inner wrap at +180°. For a separate cable-only sensitivity check, retain 12° at +200°. |
| Indicator | Separate the marker positions at the rear by at least 10 mm. Extend the guide at least 10° beyond each nominal endpoint. |
| Sight lines and parts | Clear all sampled rays, check the selected moving surfaces for interference and reimport each part as one connected shell. |

The extra cable and groove travel is a geometric allowance. The planned sweep stays within ±180°. Bench testing must establish actual end protection, motor load, repeatability, harness life and mounting clearances.

[Compare the alternatives](decision_log.md) · [Review the checks](validation_report.md)
