"""Assemble Blender-rendered frames with a synchronized top-view flex diagram. System Python + Pillow."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, math

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "checks" / "animation.json").read_text())
frames = []


def font(sz, bold=False):
    try:
        return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", sz)
    except OSError:
        return ImageFont.truetype("DejaVuSans.ttf", sz)


for i, state in enumerate(data[::2]):
    pic = Image.open(root.parent / "tmp" / "mk4_frames" / f"{2 * i:03d}.png").convert(
        "RGB"
    )
    panel = Image.new("RGB", (320, 480), "#102536")
    d = ImageDraw.Draw(panel)

    def label(x, y, s, sz=14, c="#E7F5FA", bold=False):
        d.text((x, y), s, fill=c, font=font(sz, bold))

    label(23, 17, "MK4   /   DIRECT VIEW", 15, "#68DACC", True)
    label(23, 46, "Reversing sweep", 25, "white", True)
    px, py = 160, 223

    def pt(x, y):
        return px + x * 2.3, py - y * 2.3

    def ring(r, fill, outline):
        d.ellipse([pt(-r, r), pt(r, -r)], fill=fill, outline=outline, width=2)

    ring(52, "#1F394C", "#6C899E")
    ring(48, "#142D3F", "#395366")
    ring(16, "#2A4455", "#6C899E")
    yaw = state["yaw"]
    a = math.radians(yaw)
    d.line([pt(*q) for q in state["xy"]], fill="#FF9152", width=4, joint="curve")
    for q in (state["xy"][0], state["xy"][-1]):
        x, y = pt(*q)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#ffd9a3")

    def ray(t, r):
        return pt(r * math.sin(t), -r * math.cos(t))

    d.line([pt(0, 0), ray(a, 55)], fill="#67FAE0", width=3)
    d.polygon([ray(a, 58), ray(a - 0.056, 51), ray(a + 0.056, 51)], fill="#67FAE0")
    label(141, 84, "REAR", 11, "#a7becc", True)
    label(132, 354, "FRONT", 11, "#a7becc", True)
    label(22, 384, "Yaw  %+.1f°" % yaw, 19, "#67FAE0", True)
    label(190, 384, "Tilt  %+.0f°" % state["tilt"], 19, "white", True)
    label(22, 421, "Rolling cable", 14, "#FF9152", True)
    label(162, 421, "Direct beam", 14, "#67FAE0", True)
    label(22, 446, "Concept   /   illustration speed", 13, "#a7becc")
    frame = Image.new("RGB", (960, 480))
    frame.paste(pic, (0, 0))
    frame.paste(panel, (640, 0))
    frames.append(frame)
target = root / "drawings" / "MK4_motion.gif"
frames[0].save(
    target, save_all=True, append_images=frames[1:], duration=[80, 80, 90] * 24, loop=0
)
assert Image.open(target).n_frames == 72
