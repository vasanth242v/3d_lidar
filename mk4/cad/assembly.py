"""MK4 hardware reference, kinematics and wiring study."""

from geometry import *


def arm_point(deg, x, y, z, height=PIVOT):
    t = radians(deg)
    return x, y * cos(t) + z * sin(t), height - y * sin(t) + z * cos(t)


def pose(i):
    # Two complete rows per cycle. Start facing forward midway through the level row.
    if i <= 30:
        return PAN * sin(pi * i / 60), 0.0
    if i <= 42:
        return PAN, 7.5 * (1 - cos(pi * (i - 30) / 12))
    if i <= 102:
        return PAN * cos(pi * (i - 42) / 60), 15.0
    if i <= 114:
        return -PAN, 7.5 * (1 + cos(pi * (i - 102) / 12))
    return -PAN * cos(pi * (i - 114) / 60), 0.0


def pitch_curve(tilt, h):
    # Explicit end tangents and constant length (trial harness slack).
    L = h - 20.0
    q0 = np.array([3.0, 18.0, 33.0])
    q3 = np.array(arm_point(tilt, 0, 9, -6.5, h))
    slope = np.array((0, cos(0.75), sin(0.75)))
    final = np.array((0, cos(radians(tilt)), -sin(radians(tilt))))
    u = np.linspace(0, 1, 201)[:, None]
    v = 1 - u
    lo, hi = 0.0, 90.0
    for _ in range(24):
        m = (lo + hi) / 2
        q1 = q0 + m * slope
        q2 = q3 + (0.42 - 0.20 * tilt / TILT) * m * final
        points = v**3 * q0 + 3 * v * v * u * q1 + 3 * v * u * u * q2 + u**3 * q3
        length = np.linalg.norm(np.diff(points, axis=0), axis=1).sum()
        if length > L:
            hi = m
        else:
            lo = m
    d = 3 * (v * v * (q1 - q0) + 2 * v * u * (q2 - q1) + u * u * (q3 - q2))
    dd = 6 * (v * (q2 - 2 * q1 + q0) + u * (q3 - 2 * q2 + q1))
    radius = (
        np.linalg.norm(d, axis=1) ** 3
        / np.maximum(1e-10, np.linalg.norm(np.cross(d, dd), axis=1))
    ).min()
    return (q0, q1, q2, q3), length, radius


def wire(name, path, r):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = r
    data.bevel_resolution = 3
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(path) - 1)
    for b, co in zip(spline.bezier_points, path):
        b.co = co
        b.handle_left_type = b.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def assemble(h=PIVOT):
    s = reset()
    materials()
    a = axis("PAN | limited Z")
    b = axis("TILT | direct X", a, (0, 0, h))
    fixed = "01   /   Stationary base"
    yaw = "02   /   Pan carriage"
    pitch = "03   /   Sensor pod"
    hardware = "04   /   Purchased hardware • proxies"
    screws = "05   /   Fasteners • schematic"
    harness = "06   /   Flexible wiring"
    beam = "07   /   Optical axis"
    obs = {}

    def add(n, o, mat, group, parent=None, loc=CENTER, rounding=0):
        obs[n] = stamp(o, n, group, mat, parent, loc)
        if rounding:
            m = o.modifiers.new("Visual edge break", "BEVEL")
            m.width = rounding
            m.segments = 3
        return o

    add("01 Tray", base(), "Slate", fixed)
    add("02 Cover", cover(), "Glacier", fixed)
    add("03 Hub", hub(), "Alloy", yaw, a)
    add("04 Deck", deck(), "Ink", yaw, a)
    slide = axis("Unwrapped yaw marker", a, (0, -TRACK_RADIUS, 0))
    add("10 Indicator", follower(), "Copper", yaw, slide)
    clip = cut(rod(2.8, 26.2, 26.7), rod(1.2, 26, 27))
    cut(clip, box("Gap", -0.82, 0.82, 0, 4, 26, 27))
    add("Clip proxy", clip, "Alloy", hardware, slide)
    # Surface witness marks on deck alongside the radial slot
    for j in range(-3, 4):
        y = -indicator_radius(j * 60)
        add(
            "Scale " + str(j),
            box("Mark", 4, 8 if j in (-3, 0, 3) else 6, y - 0.21, y + 0.21, 30, 30.04),
            "Amber" if j else "Paper",
            yaw,
            a,
        )
    add("05 Idler", fork(False, h), "Glacier", yaw, a)
    add("06 Drive support", fork(True, h), "Glacier", yaw, a)
    add("07 Cradle", cradle(), "Copper", pitch, b)
    add("08 Spacer", bearing_spacer(), "Alloy", pitch, b)
    add(
        "Motor",
        box("Motor", -21, 21, -21, 21, -MOTOR_DEPTH + 4, -4),
        "Ink",
        hardware,
        rounding=2.3,
    )
    for i, z in enumerate([-MOTOR_DEPTH, -5]):
        add(
            "Motor end " + str(i),
            slab("Cap", -21, 21, -21, 21, z, z + 5, 4),
            "Alloy",
            hardware,
            rounding=0.55,
        )
    add("Pilot", rod(11, 0, 2), "Alloy", hardware)
    t = np.degrees(acos(-1.9 / 2.5))
    add(
        "D shaft",
        solid("Shaft", arc(0, 0, 2.5, -t, t, 64), 2, 20),
        "Alloy",
        hardware,
        a,
    )
    for i, (pts, r, z, parent) in enumerate(
        [
            (RIM_POS, 2, 22, None),
            (BOLT_POS, 2.8, 27.7, a),
            (FEET, 2.8, 35, a),
            ([(x, y) for x in (-15.5, 15.5) for y in (-15.5, 15.5)], 2.9, 2, None),
        ]
    ):
        for k, (x, y) in enumerate(pts):
            screw = rod(r, z, z + 1.8, x, y, n=32)
            cut(screw, rod(0.47 * r, z + 0.9, z + 2, x, y, n=6))
            add("Socket %d.%d" % (i, k), screw, "Alloy", screws, parent)
    # Approximate reference SG90 with axis pointing inward from +X.
    add(
        "SG90 case",
        box("case", 36, 53.8, -6.1, 16.6, h - 6.1, h + 6.1),
        "Slate",
        hardware,
        a,
        rounding=1,
    )
    add(
        "SG90 barrel",
        box("case", 30.2, 36, -6.1, 16.6, h - 6.1, h + 6.1),
        "Ink",
        hardware,
        a,
        rounding=0.7,
    )
    for i, y in enumerate(SERVO_HOLES):
        y0, y1 = (-10.8, -6.1) if i == 0 else (16.6, 21.4)
        tab = box("ear", 36, 38, y0, y1, h - 6.1, h + 6.1)
        hole(tab, 2.3, 35, 39, y, h, 0)
        add("Servo tab " + str(i), tab, "Slate", hardware, a)
        add("SG screw " + str(i), rod(1.95, 38, 39.6, y, h, 0), "Alloy", screws, a)
    add("Gearbox", rod(5.95, 26.5, 30.2, 0, h, 0), "Slate", hardware, a)
    add("Servo spline", rod(2.45, 23.5, 26.5, 0, 0, 0), "Alloy", hardware, b)
    horn = solid(
        "Horn",
        [(-2, -9.8), (2, -9.8), (4, 0), (2, 9.8), (-2, 9.8), (-4, 0)],
        21.5,
        23.5,
        0,
    )
    for z in (-7, 7):
        hole(horn, 1.9, 21, 24, 0, z, 0)
    add("Horn", horn, "Paper", hardware, b)
    add(
        "Bearing",
        hole(rod(4, -31, -26, 0, h, 0), 3, -32, -25, 0, h, 0),
        "Alloy",
        hardware,
        a,
    )
    add("Pivot bolt", rod(2.7, -33, -31, 0, h, 0), "Ink", screws, a)
    # The front pupil model is oriented along -Y, the rear mounting plane is Y4.
    add(
        "TF-Luna",
        box("case", -13.25, 13.25, -7.5, 4, -12.25, 9),
        "Ink",
        hardware,
        b,
        rounding=1.15,
    )
    for i, sign in enumerate((-1, 1)):
        x = 5.25 * sign
        add("Optic " + str(i), rod(5.25, -9.4, -7.5, 0, x, 1), "Slate", hardware, b)
        add("Lens " + str(i), rod(4.65, -9.5, -9.4, 0, x, 1), "Lens", hardware, b)
        add("Aperture " + str(i), rod(3.35, -9.55, -9.5, 0, x, 1), "Glass", hardware, b)
        xx = sign * EAR_PITCH / 2
        ear = rod(2.25, 2, 4, 0, xx, 1)
        op(ear, box("root", *sorted((sign * 13.25, xx)), 2, 4, -2.25, 2.25))
        hole(ear, 2.2, 1, 5, 0, xx, 1)
        add("TF tab " + str(i), ear, "Ink", hardware, b)
        add("TF head " + str(i), rod(1.85, 0.3, 2, 0, xx, 1), "Alloy", screws, b)
        add("TF nut " + str(i), rod(2.2, 7.5, 9, 0, xx, 1, n=6), "Alloy", screws, b)
    add("Port", box("plug", -5, 5, 4, 9, -9, -4), "Paper", hardware, b)
    add("Sight line", rod(0.37, -52, -9.6, 0, -5.25, 1), "Beam", beam, b)
    add(
        "Fixed termination",
        box("terminal", 0, 9.5, 45.15, 46.65, -3, 19),
        "Amber",
        harness,
    )
    add(
        "Pan termination",
        box("terminal", 0, 9.5, 17.3, 18.7, 9, 33),
        "Amber",
        harness,
        a,
    )
    add("Pan flex", ribbon(), "Copper", harness)
    add(
        "Servo pigtail",
        wire(
            "ctrl",
            [(48, 16, h), (47, 25, h - 7), (40, 27, 45), (22, 27, 38), (6, 18, 33)],
            1.2,
        ),
        "Ink",
        harness,
        a,
    )
    lead = add(
        "Tilt pigtail",
        wire("data", [(3, 18, 33), (0, 9, h - 6.5)], 1.0),
        "Copper",
        harness,
        a,
    )
    lead.data.resolution_u = 80
    for pt in lead.data.splines[0].bezier_points:
        pt.handle_left_type = pt.handle_right_type = "FREE"

    def move(pan, tilt, key=None):
        a.rotation_euler.z = radians(pan)
        b.rotation_euler.x = -radians(tilt)
        slide.location.y = -indicator_radius(pan)
        if key:
            slide.keyframe_insert("location", frame=key)
        (q0, q1, q2, q3), _, _ = pitch_curve(tilt, h)
        start, end = lead.data.splines[0].bezier_points
        start.co = q0
        end.co = q3
        start.handle_right = q1
        end.handle_left = q2
        if key:
            start.keyframe_insert("handle_right", frame=key)
            end.keyframe_insert("co", frame=key)
            end.keyframe_insert("handle_left", frame=key)
        if key:
            a.keyframe_insert("rotation_euler", frame=key)
            b.keyframe_insert("rotation_euler", frame=key)
        else:
            bpy.context.view_layer.update()

    move(0, 0)
    return obs, move


def animate(obs, move):
    s = bpy.context.scene
    s.frame_start = 1
    s.frame_end = FRAMES
    s.render.fps = 24
    flex = obs["Pan flex"]
    flex.shape_key_add(name="Neutral")
    for i in range(FRAMES + 1):
        p, t = pose(i)
        move(p, t, i + 1)
        if abs(p) < 1e-5:
            continue
        key = flex.shape_key_add(name="Yaw %03d" % i, from_mix=False)
        key.data.foreach_set("co", ribbon_vertices(p).astype("f4").ravel())
        for f, v in [(i, 0.0), (i + 1, 1.0), (i + 2, 0.0)]:
            key.value = v
            key.keyframe_insert(data_path="value", frame=f)
    for f, label in [
        (1, "Forward"),
        (31, "+180° / change row"),
        (43, "Full pass starts"),
        (73, "Forward at +15°"),
        (103, "−180° / change row"),
        (115, "Level return"),
    ]:
        s.timeline_markers.new(label, frame=f)
    s.frame_set(1)
