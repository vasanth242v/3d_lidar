"""Export the analytic yaw paths paired to the animation for the diagram."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly import *

data = []
for i in range(FRAMES):
    p, t = pose(i)
    xy = cable_xy(p)
    data.append({"yaw": p, "tilt": t, "xy": xy.round(3).tolist()})
(CHECK / "animation.json").write_text(json.dumps(data, separators=(",", ":")))
