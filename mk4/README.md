# MK4 design files

[Project overview](../README.md) · [Assembly drawing](drawings/01_overview.png) · [Cable positions](drawings/02_turn_states.png) · [Dimensions](drawings/03_interfaces.png)

## Inspect the design

Open [the Blender scene](cad/MK4.blend) and press **Space**. Compare frames 31 and 115. The scanner faces the rear at both frames, but the orange marker moves from a 41 mm radius to 29 mm. The saved animation uses 0° and +15° tilt. The separate clearance analysis covers −35° to +35°.

| Question | Where to look |
| --- | --- |
| Which constraints shaped the design? | [Requirements](requirements.md) and [design decisions](decision_log.md) |
| How are the deck and flex cable modeled? | [Geometry](cad/geometry.py) and [assembly motion](cad/assembly.py) |
| How does a range become a 3D point? | [Point transform](direct_view.py) and [scan plan](scan_plan.py) |
| Which results can I reproduce? | [Validation report](validation_report.md) and [output data](checks) |
| Which parts are provisional? | [Assembly notes](assembly.md) and [STL models](exports) |

## Rebuild the model

Run the following from this `mk4` directory in PowerShell with Blender 5.3.1 on your PATH. The scripts replace generated files in this copy. Each runs in its own background Blender session.

```powershell
foreach ($job in 'export', 'travel', 'verify', 'build', 'reopen', 'frames') {
    blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python "cad/$job.py"
    if ($LASTEXITCODE) { throw "Blender failed during $job" }
}
python direct_view.py
python scan_plan.py
```

`export` creates and reimports the ten STL meshes. `travel` calculates cable and marker clearances. `verify` samples sight lines and checks surface intersections. `build` saves the assembly. `reopen` verifies all 144 frames in the saved scene. `frames` exports the cable positions for the animation.

To regenerate the figures, append `-- --pictures` to the Blender command for `build` and `-- --frames` to the one for `reopen`. Then run `python cad/sheets.py` and `python cad/movie.py` with NumPy, Matplotlib and Pillow installed. The animation script reads intermediate frames from `../tmp/mk4_frames`.

## Coordinates and units

The base underside is the origin. Forward is −Y, up is +Z and the tilt pivot is 74 mm above the base. Distances are in millimeters and joint angles in degrees. The CSV describes the order of directions. A real scanner would need synchronized angle and range measurements, calibrated offsets and independent travel limits.
