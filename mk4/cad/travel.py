"""Screen turn proximity and follower travel using the same dimensions as the assembly."""

from pathlib import Path
import sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import *


def rect_distance(points, lo, hi):
    return np.linalg.norm(points - np.clip(points, lo, hi), axis=1)


def sweep(neutral, limit):
    # Dense U-turn, nearest point to two terminal rectangles at cable height.
    # Subtract half strip thickness. Chord sampling error at the turn below 0.001 mm.
    worst = [1e6, None, None]
    nonlocal_gap = 1e6
    minwrap = 1e6
    for yaw in np.linspace(-limit, limit, int(4 * limit) + 1):
        a = radians(yaw)
        phi = radians(neutral) + a * RI / (RI + RO)
        minwrap = min(minwrap, np.degrees(phi - a))
        xy = cable_xy(yaw, N=512, neutral=neutral)
        turn = xy[512] + 0  # outer arc end
        mid = turn * (RI + RO) / (2 * RO)
        ts = np.linspace(phi, phi + pi, 481)
        cap = mid + (RO - RI) / 2 * np.column_stack((-np.sin(ts), np.cos(ts)))
        unrotate = np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])
        for name, points, low, high in (
            ("stationary", cap, [0, 45.15], [9.5, 46.65]),
            ("rotating", cap @ unrotate, [0, 17.3], [9.5, 18.7]),
        ):
            gap = float(rect_distance(points, low, high).min() - FLEX_T / 2)
            if gap < worst[0]:
                worst = [gap, float(yaw), name]
        # Test both circular limbs against each connector, excluding just
        # the first 5 mm of their own bonded end, plus turn checked above.
        outer, inner = xy[:513], xy[-513:]
        oa = outer[np.linspace(0, phi * RO, 513) > 5]
        ia = inner[np.linspace((phi - a) * RI, 0, 513) > 5]
        for points, low, high in [
            (np.vstack((oa, inner)), [0, 45.15], [9.5, 46.65]),
            (np.vstack((ia, outer)) @ unrotate, [0, 17.3], [9.5, 18.7]),
        ]:
            nonlocal_gap = min(
                nonlocal_gap, float(rect_distance(points, low, high).min() - FLEX_T / 2)
            )
    return dict(
        fold_clearance_mm=worst[0],
        at_yaw=worst[1],
        terminal=worst[2],
        arc_gap=nonlocal_gap,
        min_inner_wrap_deg=minwrap,
        length_mm=radians(neutral) * (RI + RO) + pi * (RO - RI) / 2,
    )


def guide_check():
    # Exact distance to polygonal walls for a centered Ø3 tip, not a friction simulation.
    poly = np.array(groove())
    v = np.roll(poly, -1, axis=0) - poly
    vv = (v * v).sum(1)
    clearance = []
    for p in np.linspace(-TRACK_END, TRACK_END, 1561):
        w = track_xy(p) - poly
        t = np.clip((w * v).sum(1) / vv, 0, 1)
        clearance.append(np.linalg.norm(w - v * t[:, None], axis=1).min() - PIN_R)
    return dict(
        min_margin=min(clearance),
        radii=[indicator_radius(a) for a in [-180, 0, 180]],
        floor_clearance=22.25 - 21.5,
        clip_recess=27.3 - 26.7,
    )


if __name__ == "__main__":
    log = {
        "MK3 at 120": sweep(180, 120),
        "extension only": sweep(180, 180),
        "MK4 at 180": sweep(NEUTRAL, 180),
        "MK4 cable only at 200": sweep(NEUTRAL, 200),
        "guide": guide_check(),
    }
    print(log, flush=True)
    (CHECK / "travel.json").write_text(json.dumps(log, indent=2))
