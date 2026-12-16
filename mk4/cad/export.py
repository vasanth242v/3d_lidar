"""Oriented exports and independent STL reimport."""

import sys, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import *


def main():
    reset()
    record = {}
    for name, fn, rot in [
        ("01_tray", base, 0),
        ("02_retainer", cover, 0),
        ("03_metal_hub", hub, 0),
        ("04_deck", deck, 0),
        ("05_idler", lambda: fork(False), 0),
        ("06_servo", lambda: fork(True), 0),
        ("07_cradle", cradle, -90),
        ("08_spacer", bearing_spacer, 90),
        ("09_coupon", gauge, 0),
        ("10_follower_metal", follower, 0),
    ]:
        o = fn()
        if rot:
            o.data.transform(
                Matrix(
                    ((1, 0, 0), (0, 0, 1), (0, -1, 0))
                    if rot < 0
                    else ((0, 0, 1), (0, 1, 0), (-1, 0, 0))
                ).to_4x4()
            )
        s = stats(o)
        print(name, s, flush=True)
        check_stat(s)
        path = stl(o, name)
        bpy.ops.wm.stl_import(filepath=str(path), use_scene_unit=False)
        rr = stats(bpy.context.object)
        check_stat(rr)
        assert (
            np.allclose(s["mm"], rr["mm"], atol=0.0001)
            and abs(s["volume"] - rr["volume"]) < 0.01
        )
        record[name] = rr
    (CHECK / "parts.json").write_text(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
