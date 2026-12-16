"""Generate MK4.blend and independent service views. Run in a new Blender background session."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly import *


def picture(s, path):
    s.render.filepath = str(ROOT / "drawings" / path)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    obs, move = assemble()
    animate(obs, move)
    s = bpy.context.scene
    studio((0, 0, 29), 199, (0.63, -1, 0.55), -MOTOR_DEPTH - 0.1)
    s.render.filepath = "//../drawings/assembly.png"
    note = bpy.data.texts.new("READ FIRST")
    note.write(
        "MK4  /  Concept study, no continuous rotation. Space plays a slow illustrative cycle.\n01-03 represent custom parts, 04-06 include approximate hardware and cable envelopes.\nRead the accompanying validation report before any fabrication. Build only in a fresh session.\n"
    )
    for file in ("geometry.py", "assembly.py", "build.py", "kernel.py"):
        source = (ROOT / "cad" / file).read_text(encoding="utf-8")
        bpy.data.texts.new(file).write(source)
    s["status"] = "Concept. No powered operation approved."
    s["pan_limit_deg"] = PAN
    s["tilt_limit_deg"] = TILT
    s["height_mm"] = PIVOT
    select(obs["07 Cradle"])
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "cad" / "MK4.blend"), compress=True)
    if "--pictures" in sys.argv:
        picture(s, "assembly.png")
        s.camera.location = (-122, 214, 150)
        s.camera.rotation_euler = (
            (Vector((0, 0, 30)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
        )
        picture(s, "rear.png")
        s.camera.location = (0, 0, 320)
        s.camera.rotation_euler = (0, 0, 0)
        s.camera.data.ortho_scale = 138
        s.render.resolution_x = s.render.resolution_y = 960
        for name, obj in obs.items():
            obj.hide_render = name not in (
                "01 Tray",
                "02 Cover",
                "03 Hub",
                "10 Indicator",
                "Clip proxy",
                "Pan flex",
                "Motor",
                "D shaft",
                "Pilot",
            ) and not name.startswith("Socket 0.")
        for f, tag in [(1, "center"), (31, "positive"), (103, "negative")]:
            s.frame_set(f)
            picture(s, "track_" + tag + ".png")
        for n, o in obs.items():
            o.hide_render = n not in (
                "01 Tray",
                "03 Hub",
                "Pan flex",
                "Fixed termination",
                "Pan termination",
                "Motor",
                "D shaft",
                "Pilot",
            ) and not n.startswith("Socket 3.")
        s.camera.location = (0, 0, 300)
        s.camera.rotation_euler = (0, 0, 0)
        s.camera.data.ortho_scale = 138
        s.render.resolution_x = s.render.resolution_y = 960
        for f, tag in [(1, "center"), (31, "positive"), (103, "negative")]:
            s.frame_set(f)
            picture(s, "flex_" + tag + ".png")
