"""Check the saved file, optionally render an animation from its actual keyframes."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly import *

bpy.ops.wm.open_mainfile(filepath=str(ROOT / "cad" / "MK4.blend"), use_scripts=False)
s = bpy.context.scene
obs = bpy.data.objects
assert abs(s.unit_settings.scale_length - 0.001) < 1e-8 and s.frame_end == FRAMES
for key, span in [("01 Tray", 108), ("04 Deck", 92), ("07 Cradle", 43)]:
    assert abs(obs[key].dimensions.x - span) < 1e-4
errors = []
lengths = []
angles = []
for i in range(FRAMES):
    s.frame_set(i + 1)
    p, t = pose(i)
    a = obs["PAN | limited Z"]
    b = obs["TILT | direct X"]
    assert (
        abs(a.rotation_euler.z - radians(p)) < 1e-5
        and abs(b.rotation_euler.x + radians(t)) < 1e-5
    )
    pin = obs["10 Indicator"].matrix_world.translation
    assert np.linalg.norm(np.array(pin[:2]) - track_xy(p)) < 0.0001
    dg = bpy.context.evaluated_depsgraph_get()
    v = obs["Pan flex"].evaluated_get(dg).data.vertices
    got = np.array([x.co[:] for x in v])
    errors.append(float(np.max(np.abs(got - ribbon_vertices(p)))))
    curve = obs["Tilt pigtail"].evaluated_get(dg).data.splines[0]
    lengths.append(curve.calc_length(resolution=200))
    angles.append([p, t])
assert max(errors) < 0.001 and np.ptp(lengths) < 0.01, (max(errors), np.ptp(lengths))
log = dict(
    frames=len(angles),
    min_deg=np.min(angles, axis=0).tolist(),
    max_deg=np.max(angles, axis=0).tolist(),
    flex_max_axis_error_mm=max(errors),
    tail_length_range_mm=[min(lengths), max(lengths)],
)
print(log, flush=True)
(CHECK / "readback.json").write_text(json.dumps(log, indent=2))
if "--frames" in sys.argv:
    s.cycles.samples = 2
    s.render.resolution_x = 640
    s.render.resolution_y = 480
    s.camera.data.ortho_scale = 224
    out = ROOT.parent / "tmp" / "mk4_frames"
    out.mkdir(parents=True, exist_ok=True)
    for i in range(0, FRAMES, 2):
        s.frame_set(i + 1)
        s.render.filepath = str(out / f"{i:03d}.png")
        bpy.ops.render.render(write_still=True)
