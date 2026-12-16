"""Repeatable geometry screens, no power, torque or endurance inference."""

import sys, json, itertools
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assembly import *


def tree(o):
    if o.type == "CURVE":
        ob = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = ob.to_mesh()
        result = BVHTree.FromPolygons(
            [ob.matrix_world @ v.co for v in m.vertices],
            [p.vertices[:] for p in m.polygons],
        )
        ob.to_mesh_clear()
        return result
    return BVHTree.FromPolygons(
        [o.matrix_world @ v.co for v in o.data.vertices],
        [p.vertices[:] for p in o.data.polygons],
    )


def cable():
    lengths = []
    radii = []
    positions = []
    for yaw in range(-int(PAN), int(PAN) + 1):
        p = cable_xy(yaw)
        lengths.append(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()))
        radii.extend(np.linalg.norm(ribbon_vertices(yaw)[:, :2], axis=1))
        positions.append(len(p))
    return dict(
        yaw_samples=len(lengths),
        analytic=radians(NEUTRAL) * (RI + RO) + pi * (RO - RI) / 2,
        chord_range=[min(lengths), max(lengths)],
        variation=np.ptp(lengths),
        inner_margin=min(radii) - 16,
        outer_margin=48 * cos(pi / 144) - max(radii),
        inner_bend=(RO - RI - FLEX_T) / 2,
        vertical=[FLEX_Z - FLEX_W / 2 - 4, RIM_Z - (FLEX_Z + FLEX_W / 2)],
    )


def scan(h):
    obs, move = assemble(h)

    def names(*groups):
        return [k for k, v in obs.items() if v.users_collection[0].name[:2] in groups]

    frozen = ["01 Tray", "02 Cover", "Fixed termination"] + [
        n for n in obs if n.startswith("Socket 0.")
    ]
    yaw = [
        "03 Hub",
        "04 Deck",
        "05 Idler",
        "06 Drive support",
        "Pan termination",
        "SG90 case",
        "SG90 barrel",
        "Servo tab 0",
        "Servo tab 1",
        "Gearbox",
        "Bearing",
        "Servo pigtail",
        "10 Indicator",
        "Clip proxy",
    ]
    tilted = [
        "07 Cradle",
        "TF-Luna",
        "Optic 0",
        "Optic 1",
        "Port",
        "TF tab 0",
        "TF tab 1",
        "Horn",
        "TF head 0",
        "TF head 1",
        "TF nut 0",
        "TF nut 1",
        "Tilt pigtail",
    ]
    keyset = frozen + yaw + tilted + ["Pan flex", "D shaft"]
    pairlist = list(itertools.product(tilted, yaw)) + list(
        itertools.product(tilted + yaw, frozen)
    )
    pairlist += [
        ("Pan flex", n) for n in ["03 Hub", "01 Tray", "02 Cover", "04 Deck", "D shaft"]
    ]
    pairlist.extend(
        [
            ("Tilt pigtail", "07 Cradle"),
            ("Tilt pigtail", "TF-Luna"),
            ("Servo pigtail", "06 Drive support"),
            ("04 Deck", "10 Indicator"),
            ("04 Deck", "Clip proxy"),
            ("10 Indicator", "Pan flex"),
        ]
    )
    hits = {}
    miss = {}
    nr = 0
    statics = {k: tree(obs[k]) for k in frozen}
    # Ray screen in the pan frame. All base obstacles rotated into view via inverse mapping.
    samples = []
    for sign in (-1, 1):
        for i in range(-1, 8):
            rim = (
                Vector((cos(i * pi / 4), 0, sin(i * pi / 4)))
                if i >= 0
                else Vector((0, 0, 0))
            )
            start = Vector((sign * 5.25, -9.6, 0)) + rim * 5.25
            d = (Vector((0, -1, 0)) + rim * np.tan(radians(1.15))).normalized()
            samples.append((start, d))
    for tilt in range(-int(TILT), int(TILT) + 1):
        move(0, tilt)
        optical = [
            "04 Deck",
            "05 Idler",
            "06 Drive support",
            "07 Cradle",
            "SG90 case",
            "SG90 barrel",
            "Horn",
            "Servo pigtail",
            "Tilt pigtail",
            "TF head 0",
            "TF head 1",
        ]
        # Test the radial marker at its actual yaw-dependent position.
        marker = tree(obs["10 Indicator"])
        trees = {name: tree(obs[name]) for name in optical}
        rot = Matrix.Rotation(-radians(tilt), 3, "X")
        for origin, d in samples:
            o = rot @ origin + Vector((0, 0, h))
            direction = rot @ d
            first = next(
                (
                    name
                    for name, t in trees.items()
                    if t.ray_cast(o, direction, 150)[0] is not None
                ),
                None,
            )
            for yawangle in range(-int(PAN), int(PAN) + 1, 5):
                rz = Matrix.Rotation(radians(yawangle), 3, "Z")
                oo, dd = rz @ o, rz @ direction
                marker_o = o + Vector((0, indicator_radius(yawangle) - TRACK_RADIUS, 0))
                target = (
                    first
                    or (
                        "indicator"
                        if marker.ray_cast(marker_o, direction, 150)[0] is not None
                        else None
                    )
                    or next(
                        (
                            n
                            for n, tr in statics.items()
                            if tr.ray_cast(oo, dd, 150)[0] is not None
                        ),
                        None,
                    )
                )
                nr += 1
                if target:
                    by = miss.setdefault(target, {})
                    by[tilt] = by.get(tilt, 0) + 1
    seq = [pose(i) for i in range(FRAMES)] + [
        (v, t)
        for v in range(-180, 181, 30)
        for t in range(-int(TILT), int(TILT) + 1, 5)
    ]
    for p, t in seq:
        move(p, t)
        ob = obs["Pan flex"]
        ob.data.vertices.foreach_set("co", ribbon_vertices(p).astype("f4").ravel())
        ob.data.update()
        trees = {**statics, **{k: tree(obs[k]) for k in keyset if k not in frozen}}
        for u, v in pairlist:
            if trees[u].overlap(trees[v]):
                x = hits.setdefault(u + " / " + v, dict(first=[p, t], count=0))
                x["count"] += 1
    log = dict(
        pivot=h,
        rays=nr,
        blocks=miss,
        pairs=len(pairlist),
        poses=len(seq),
        contacts=hits,
    )
    print(log, flush=True)
    return log


if __name__ == "__main__":
    cc = [pitch_curve(v, PIVOT) for v in np.linspace(-TILT, TILT, 141)]
    report = {
        "cable": cable(),
        "pitch_span": [min(v[1] for v in cc), max(v[1] for v in cc)],
        "pitch_min_radius": min(v[2] for v in cc),
    }
    print(report, flush=True)
    for k, h in [("MK4", PIVOT)]:
        report[k] = scan(h)
        (CHECK / "screen.json").write_text(json.dumps(report, indent=2))
