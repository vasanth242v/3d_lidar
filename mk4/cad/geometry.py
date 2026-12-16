"""MK4 reverse-sweep concept. All dimensions in mm. +Y rear, +Z up."""

from kernel import *
from math import acos

PAN = 180.0
NEUTRAL = 160.0
FRAMES = 144
TRACK_END = 195.0
TRACK_RADIUS = 35.0
TRACK_LEAD = 12.0
TRACK_HALF = 1.85
PIN_R = 1.5
DISC = 46.0
TILT = 35.0
PIVOT = 74.0
MOTOR_DEPTH = 23.0
MOTOR_PITCH = 31.0
PILOT_OPEN = 23.0
EAR_PITCH = 30.5
SERVO_HOLES = (-8.4, 18.9)
RI = 18.0
RO = 46.0
FLEX_T = 0.35
FLEX_W = 10.0
FLEX_Z = 14.0
DECK_Z = 25.0
RIM_Z = 20.0
LID_Z = 24.0
BOLT_POS = [(-8, -8), (-8, 8), (8, -8), (8, 8)]
FEET = [(-22, -7), (-22, 7), (25, -8), (25, 16)]
RIM_POS = [(50 * cos(radians(a)), 50 * sin(radians(a))) for a in (45, 135, 225, 315)]


def poly(name, p, z0, z1):
    return solid(name, p, z0, z1)


def slab(name, x0, x1, y0, y1, z0, z1, c=2):
    return poly(
        name,
        [
            (x0 + c, y0),
            (x1 - c, y0),
            (x1, y0 + c),
            (x1, y1 - c),
            (x1 - c, y1),
            (x0 + c, y1),
            (x0, y1 - c),
            (x0, y0 + c),
        ],
        z0,
        z1,
    )


def rod(r, a, b, u=0, v=0, axis=2, n=64):
    return solid("Round", arc(u, v, r, 0, 360, n)[:-1], a, b, axis)


def cut(ob, tool):
    return op(ob, tool, "DIFFERENCE")


def hole(ob, d, a, b, u=0, v=0, axis=2):
    return cut(ob, rod(d / 2, a, b, u, v, axis, 40))


def array(ob, pts, d, z0, z1):
    for x, y in pts:
        hole(ob, d, z0, z1, x, y)
    return ob


def base():
    body = slab("Lower tray", -54, 54, -54, 54, 0, 4, 9)
    op(body, rod(52, 3, 20, n=144))
    cut(body, rod(48, 4, 22, n=144))
    hole(body, PILOT_OPEN, -1, 6)
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = i * MOTOR_PITCH / 2, j * MOTOR_PITCH / 2
            hole(body, 3.3, -1, 6, x, y)
            hole(body, 6.6, 2, 6, x, y)
            hole(body, 4.5, -1, 6, i * 44, j * 44)
    cut(body, box("fixed terminal", -1, 10.5, 44.4, 46.9, -1, 6))
    for z in (10, 15):
        cut(body, solid("Key port", arc(0, z, 1.9, 4.5, 364.5, 40)[:-1], -55, -46, 0))
    return array(body, RIM_POS, 1.65, 12, 22)


def indicator_radius(p):
    return TRACK_RADIUS + TRACK_LEAD * p / 360


def track_xy(p):
    q = radians(p)
    r = indicator_radius(p)
    return np.array([r * sin(q), -r * cos(q)])


def groove():
    path = np.array([track_xy(p) for p in np.linspace(-TRACK_END, TRACK_END, 521)])
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    right = np.column_stack((tangent[:, 1], -tangent[:, 0]))

    def cap(i):
        return [
            path[i]
            + TRACK_HALF * (right[i] * cos(t) + tangent[i] * sin(t)) * (1 if i else -1)
            for t in np.linspace(0, pi, 25)[1:-1]
        ]

    return (
        (path + right * TRACK_HALF).tolist()
        + cap(-1)
        + (path - right * TRACK_HALF)[::-1].tolist()
        + cap(0)
    )


def cover():
    o = rod(52, RIM_Z, LID_Z, n=144)
    cut(o, rod(24, RIM_Z - 1, LID_Z + 1, n=120))
    cut(o, solid("Spiral guide", groove(), 21.5, 25))
    array(o, RIM_POS, 2.3, 18, 25)
    return array(o, RIM_POS, 4.6, 22, 25)


def follower():
    # Machined reference only, clip groove nominal. Bottom end Z22.25.
    pin = rod(PIN_R, 22.25, 26.1, n=48)
    op(pin, rod(1.16, 25.95, 26.95, n=48))
    op(pin, rod(PIN_R, 26.8, 30.35, n=48))
    op(pin, rod(3.4, 30.25, 32.25, n=48))
    return pin


def radial_slot(r, lo, hi):
    profile = arc(0, -42, r, 180, 360, 32) + arc(0, -28, r, 0, 180, 32)
    return solid("Radial slot", profile, lo, hi)


def window(a, b, r=27, s=40):
    return solid(
        "Inspection opening", arc(0, 0, s, a, b, 32) + arc(0, 0, r, b, a, 32), 24, 31
    )


def hub():
    # Turned metal trial hub, flat on -X and two recessed radial set screws.
    o = rod(16, 6, DECK_Z, n=112)
    t = np.degrees(acos(-2 / 2.65))
    cut(o, solid("D bore", arc(0, 0, 2.65, -t, t, 72), 4, DECK_Z + 2))
    for z in (10, 15):
        cut(o, solid("Tap drill", arc(0, z, 1.25, 4.5, 364.5, 40)[:-1], -18, -1, 0))
    return array(o, BOLT_POS, 2.5, 14, DECK_Z + 1)


def deck():
    o = rod(DISC, DECK_Z, 30, n=144)
    cut(o, radial_slot(1.75, 24, 31))
    cut(o, radial_slot(3.4, 24, 27.3))
    for a, b in [(-71, -42), (-138, -109), (61, 119)]:
        cut(o, window(a, b))
    for x, y in BOLT_POS:
        hole(o, 3.35, 24, 31, x, y)
        hole(o, 6.5, 27.7, 31, x, y)
    array(o, FEET, 2.5, 24, 31)
    cut(o, box("moving terminal", -1, 11, 16.8, 19.5, 23, 32))
    # Cable tie pair on deck near rotating connector.
    for x in (-6, -12):
        cut(o, box("tie", x - 1, x + 1, 16, 21, 23, 31))
    return o


def fork(right, height=PIVOT):
    if right:
        o = slab("Drive foot", 20.5, 39, -14.5, 24, 30, 35, 2.4)
        prof = [
            (-14.5, 32),
            (24, 32),
            (24, height + 7),
            (20, height + 11),
            (-10.5, height + 11),
            (-14.5, height + 7),
        ]
        op(o, solid("Servo flange", prof, 32, 36, 0))
        cut(o, box("Servo seat", 31, 37, -6.55, 17.15, height - 6.55, height + 6.55))
        for y in SERVO_HOLES:
            hole(o, 2.1, 31, 37, y, height, 0)
        cut(
            o,
            solid(
                "Service window",
                [
                    (-8, 42),
                    (17, 42),
                    (17, height - 16),
                    (14, height - 13),
                    (-5, height - 13),
                    (-8, height - 16),
                ],
                31,
                37,
                0,
            ),
        )
        array(o, FEET[2:], 3.35, 28, 36)
    else:
        o = slab("Idler foot", -33, -18, -13, 13, 30, 35, 2)
        prof = (
            [(-13, 32), (13, 32), (10, height - 2)]
            + arc(0, height, 10, 0, 180, 36)
            + [(-10, height - 2)]
        )
        op(o, solid("Idler", prof, -31, -26, 0))
        hole(o, 8.15, -33, -24, 0, height, 0)
        cut(
            o,
            solid(
                "Window",
                [
                    (-6, 42),
                    (6, 42),
                    (5, height - 16),
                    (0, height - 12),
                    (-5, height - 16),
                ],
                -32,
                -25,
                0,
            ),
        )
        array(o, FEET[:2], 3.35, 28, 36)
    return o


def cradle():
    o = box("Backplate", -21.5, 21.5, 4, 7.5, -11, 11)
    # Slot faces down for connector removal.
    cut(o, box("Connector slot", -9, 9, 3, 9, -12, 2))
    for x in (-EAR_PITCH / 2, EAR_PITCH / 2):
        hole(o, 2.35, 3, 9, 0, x, 1)
    for start in (-21.5, 18.5):
        prof = [(7.5, -11), (7.5, 11), (-2, 11), (-7, 6), (-7, -6), (-2, -11)]
        op(o, solid("Cheek", prof, start, start + 3, 0))
    hole(o, 2.5, -23, -17, 0, 0, 0)
    hole(o, 5.8, 17, 23, 0, 0, 0)
    for z in (-7, 7):
        hole(o, 1.9, 17, 23, 0, z, 0)
    return o


def bearing_spacer():
    points = []
    for x in (-26, -21.5):
        for r in (2.2, 1.65):
            points.extend((x, y, z) for y, z in arc(0, 0, r, 0, 360, 64)[:-1])
    faces = []
    for i in range(64):
        j = (i + 1) % 64
        for a, b in ((0, 128), (128, 192), (192, 64), (64, 0)):
            faces.append((i + a, j + a, j + b, i + b))
    return mesh("Sleeve", points, faces)


def gauge():
    o = slab("Gauge", -25, 25, -13, 13, 0, 3, 3)
    for x in (-EAR_PITCH / 2, EAR_PITCH / 2):
        hole(o, 2.35, -1, 4, x, 6)
    hole(o, 8.15, -1, 4, -16, -5)
    for y in SERVO_HOLES:
        hole(o, 2.1, -1, 4, y, -6)
    for x in (-7, 7):
        hole(o, 1.9, -1, 4, x, 0)
    return o


def cable_xy(angle, N=160, neutral=NEUTRAL):
    # U-turn rolling loop. Incoming tangent goes CCW from the stationary rear.
    a = radians(angle)
    bend = (RO - RI) / 2
    mid = (RO + RI) / 2
    phi = radians(neutral) + a * RI / (RI + RO)

    def radial(t):
        return np.stack((-np.sin(t), np.cos(t)), axis=-1)

    outer = RO * radial(np.linspace(0, phi, N + 1))
    cap = mid * radial(phi) + bend * radial(np.linspace(phi, phi + pi, 49))
    inner = RI * radial(np.linspace(phi, a, N + 1))
    return np.vstack((outer, cap[1:], inner[1:]))


def ribbon_vertices(angle):
    xy = cable_xy(angle)
    tangent = np.gradient(xy, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    normal = np.column_stack([tangent[:, 1], -tangent[:, 0]])
    pos = []
    for sign, zsign in [(1, -1), (1, 1), (-1, 1), (-1, -1)]:
        pos.append(
            np.column_stack(
                (
                    xy + sign * normal * FLEX_T / 2,
                    np.full(len(xy), FLEX_Z + zsign * FLEX_W / 2),
                )
            )
        )
    return np.stack(pos, 1).reshape(-1, 3)


def ribbon():
    v = ribbon_vertices(0)
    n = len(v)
    f = [[3, 2, 1, 0], [n - 4, n - 3, n - 2, n - 1]]
    for i in range(0, n - 4, 4):
        for j in range(4):
            a = i + j
            b = i + (j + 1) % 4
            f.append([a, b, b + 4, a + 4])
    o = mesh("Rolling flex", v.tolist(), f)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    if bm.calc_volume(signed=True) < 0:
        o.data.flip_normals()
    bm.free()
    return o
