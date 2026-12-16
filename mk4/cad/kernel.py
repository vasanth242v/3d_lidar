from math import sin, cos, radians, sqrt, pi
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "exports"
CHECK = ROOT / "checks"
CENTER = (0, 0, 0)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 0.001
    s.unit_settings.length_unit = "MILLIMETERS"
    bpy.context.preferences.filepaths.save_version = 0
    return s


def mesh(name, verts, faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def select(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def solid(name, profile, start, end, axis=2):
    # Extrude a simple XY, YZ or ZX polygon. Ensure CCW.
    q = list(profile)
    if (
        sum(
            x * q[(i + 1) % len(q)][1] - y * q[(i + 1) % len(q)][0]
            for i, (x, y) in enumerate(q)
        )
        < 0
    ):
        q.reverse()

    def pos(u, v, d):
        return ((d, u, v), (v, d, u), (u, v, d))[axis]

    v = [pos(a, b, d) for d in (start, end) for a, b in q]
    n = len(q)
    f = [list(reversed(range(n))), list(range(n, 2 * n))] + [
        (i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)
    ]
    return mesh(name, v, f)


def box(name, x0, x1, y0, y1, z0, z1):
    return solid(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def arc(u, v, r, start, end, n=9):
    return [
        (u + r * cos(radians(a)), v + r * sin(radians(a)))
        for a in np.linspace(start, end, n + 1)
    ]


def op(target, tool, kind="UNION"):
    select(target)
    m = target.modifiers.new("Profile • " + kind, "BOOLEAN")
    m.operation = kind
    m.solver = "EXACT"
    m.object = tool
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    return target


def triangles(ob):
    m = ob.data
    m.calc_loop_triangles()
    v = np.array([v.co[:] for v in m.vertices])
    f = np.array([t.vertices[:] for t in m.loop_triangles])
    return v[f]


def stl(ob, name, print_pose=False):
    # Carrier rotates 180 about X for flat printing. Center lower plane at zero.
    t = triangles(ob)
    if print_pose:
        t *= [1, -1, -1]
    t[:, :, 2] -= t[:, :, 2].min()
    q = np.zeros(len(t), dtype="3f4,(3,3)f4,u2")
    normals = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    q["f0"] = normals / np.linalg.norm(normals, axis=1)[:, None]
    q["f1"] = t
    path = OUT / (name + ".stl")
    path.write_bytes(
        b"MK4 / mm / engineering study only".ljust(80)
        + len(t).to_bytes(4, "little")
        + q.tobytes()
    )
    return path


def stamp(ob, name, group, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    ob.name = name
    if parent:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    col = bpy.data.collections.get(group)
    if not col:
        col = bpy.data.collections.new(group)
        bpy.context.scene.collection.children.link(col)
    for old in list(ob.users_collection):
        old.objects.unlink(ob)
    col.objects.link(ob)
    if mat:
        m = bpy.data.materials.get(mat)
        ob.data.materials.clear()
        ob.data.materials.append(m)
        for poly in getattr(ob.data, "polygons", []):
            poly.material_index = 0
        ob.color = m.diffuse_color
    return ob


def materials():
    for k, h, metal, rough in [
        ("Slate", "263D54", 0.31, 0.36),
        ("Ink", "101F30", 0.26, 0.29),
        ("Alloy", "9AAEBB", 0.65, 0.26),
        ("Copper", "F2692E", 0.30, 0.32),
        ("Glacier", "108899", 0.26, 0.3),
        ("Glass", "A8E1ED", 0.63, 0.17),
        ("Beam", "00F6CC", 0.1, 0.24),
        ("Paper", "D9E4EA", 0, 0.77),
        ("Amber", "FFB343", 0.35, 0.35),
        ("Lens", "102F42", 0.6, 0.1),
    ]:
        col = tuple((int(h[i : i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1,)
        m = bpy.data.materials.new(k)
        m.diffuse_color = col
        m.use_nodes = True
        p = m.node_tree.nodes.get("Principled BSDF")
        for key, val in [
            ("Base Color", col),
            ("Metallic", metal),
            ("Roughness", rough),
        ]:
            p.inputs[key].default_value = val
        if k == "Beam":
            p.inputs["Emission Color"].default_value = col
            p.inputs["Emission Strength"].default_value = 2.0


def axis(name, parent=None, loc=(0, 0, 0)):
    a = stamp(
        bpy.data.objects.new(name, None), name, "00  /  Kinematics", None, parent, loc
    )
    a.empty_display_size = 3
    return a


def cylinder(r, start, end, x=0, y=0):
    return solid("round", arc(x, y, r, 0, 360, 64)[:-1], start, end)


from mathutils.bvhtree import BVHTree


def stats(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bad = sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    vol = bm.calc_volume(signed=True)
    bm.free()
    t = triangles(ob)
    v, f = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True)
    f = f.reshape(-1, 3)
    tree = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
    crosses = sum(
        1 for i, j in tree.overlap(tree) if i < j and set(f[i]).isdisjoint(f[j])
    )
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    graph = [set() for x in v]
    for a, b, c in f:
        graph[a].update((b, c))
        graph[b].update((a, c))
        graph[c].update((a, b))
    left = set(range(len(v)))
    shells = 0
    while left:
        shell = {left.pop()}
        shells += 1
        while shell:
            j = shell.pop()
            more = graph[j] & left
            left -= more
            shell.update(more)
    return dict(
        mm=np.ptp(v, axis=0).round(5).tolist(),
        volume=round(vol, 5),
        faces=len(t),
        bad_edges=bad,
        crossings=crosses,
        shells=shells,
        min_area=float(area.min()),
        bed_mm2=round(float(area[(t[:, :, 2] == v[:, 2].min()).all(1)].sum()), 4),
    )


def check_stat(s):
    assert (
        s["shells"] == 1
        and s["bad_edges"] == s["crossings"] == 0
        and s["volume"] > 0
        and s["min_area"] > 0
    ), s


def studio(center, size, direction, floor):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 6
    s.cycles.max_bounces = 4
    s.cycles.use_denoising = True
    s.render.resolution_x = 1440
    s.render.resolution_y = 1080
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.world = bpy.data.worlds.new("Studio")
    s.world.color = (0.5, 0.6, 0.74)
    s.view_settings.view_transform = "AgX"
    group = "90  /  Studio"
    target = Vector(center)
    cam = bpy.data.cameras.new("Inspection")
    cam.type = "ORTHO"
    cam.ortho_scale = size
    cam.clip_end = 5000.0
    cam.clip_start = 0.1
    loc = target + Vector(direction).normalized() * 320
    quat = (target - loc).to_track_quat("-Z", "Y")
    s.camera = stamp(
        bpy.data.objects.new("Camera", cam),
        "Camera",
        group,
        None,
        None,
        loc,
        quat.to_euler(),
    )
    for i, (offset, power, width, color) in enumerate(
        [
            ((-100, -100, 170), 340000, 140, (1, 0.91, 0.79)),
            ((40, 120, 140), 440000, 120, (0.76, 0.9, 1)),
            ((150, -75, 50), 145000, 90, (1, 1, 1)),
        ]
    ):
        light = bpy.data.lights.new("Panel " + str(i), "AREA")
        light.energy = power
        light.shape = "DISK"
        light.size = width
        light.color = color
        stamp(
            bpy.data.objects.new("Light", light),
            "Panel " + str(i),
            group,
            None,
            None,
            target + Vector(offset),
            (-Vector(offset)).to_track_quat("-Z", "Y").to_euler(),
        )
    stamp(
        box("floor", -1500, 1500, -1500, 1500, floor - 3, floor),
        "Surface",
        group,
        "Paper",
    )
    for ob in bpy.data.collections[group].objects:
        ob.hide_set(True)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.shading.color_type = "MATERIAL"
            view.shading.show_cavity = True
            view.shading.cavity_type = "BOTH"
            view.shading.show_specular_highlight = True
            view.overlay.show_overlays = False
            view.clip_end = 5000
            view.region_3d.view_location = target
            view.region_3d.view_rotation = quat
            view.region_3d.view_distance = size * 1.07
            view.region_3d.view_perspective = "ORTHO"
