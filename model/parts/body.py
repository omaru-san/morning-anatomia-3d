import bpy
import bmesh
import math
import numpy as np
from lib.geo import xray

L, W, H = 3.595, 1.595, 1.485
FRONT_AXLE_X, REAR_AXLE_X = 0.676, 3.076

TOP = [(0.0, 0.55), (0.05, 0.68), (0.15, 0.76), (0.50, 0.88), (0.85, 0.97), (1.45, 1.40), (1.70, 1.465),
       (2.20, 1.485), (2.80, 1.47), (3.20, 1.42), (3.32, 1.25), (3.45, 1.02), (3.55, 0.86), (3.595, 0.62)]
BELT = [(0.0, 0.50), (0.05, 0.64), (0.15, 0.72), (0.50, 0.84), (0.85, 0.93), (1.50, 0.95), (2.50, 1.00),
        (3.20, 1.05), (3.45, 0.98), (3.55, 0.84), (3.595, 0.60)]
BOTTOM = [(0.0, 0.32), (0.10, 0.20), (0.30, 0.17), (3.30, 0.17), (3.50, 0.25), (3.595, 0.38)]
HALF_W = [(0.0, 0.55), (0.08, 0.70), (0.25, 0.775), (0.60, 0.7975), (3.00, 0.7975), (3.40, 0.76),
          (3.55, 0.68), (3.595, 0.58)]
ROOF_W = [(0.85, 0.60), (1.45, 0.56), (2.20, 0.58), (3.20, 0.55), (3.45, 0.56)]

WINDSHIELD = (0.92, 1.44)
SIDE_GLASS = [(1.12, 1.93), (2.04, 2.82)]
REAR_GLASS = (3.25, 3.44)


def _curve(keys, xs, passes=1):
    kx, kz = zip(*keys)
    v = np.interp(xs, kx, kz)
    for _ in range(passes):
        p = np.concatenate(([v[0]], v, [v[-1]]))
        v = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return v


def build_shell():
    xs = np.linspace(0, L, 91)
    top, belt, bot = _curve(TOP, xs), _curve(BELT, xs), _curve(BOTTOM, xs)
    hw, rw = _curve(HALF_W, xs), _curve(ROOF_W, xs)
    cy = W / 2

    bm = bmesh.new()
    rings = []
    for i, x in enumerate(xs):
        h, zb, zl, zt = hw[i], bot[i], belt[i], max(top[i], belt[i] + 0.02)
        g = min(1.0, max(0.0, (zt - zl - 0.04) / 0.25))
        rr = (1 - g) * 0.80 * h + g * rw[i]
        side = zl - zb
        half = [
            (0.80 * h, zb), (0.97 * h, zb + 0.15 * side), (h, zb + 0.45 * side), (h, zb + 0.85 * side),
            (0.975 * h, zl), (0.45 * 0.95 * h + 0.55 * rr, zl + 0.5 * (zt - zl)),
            (rr + 0.03 * g, zt - 0.045 * g), (0.6 * rr, zt - 0.008 * g), (0.0, zt),
        ]
        pts = half + [(-y, z) for y, z in reversed(half[:-1])]
        rings.append([bm.verts.new((x, cy + y, z)) for y, z in pts])

    n = len(rings[0])
    body_faces, glass = [], []
    for i in range(len(rings) - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        for j in range(n):
            j2 = (j + 1) % n
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            seg = j if j < 8 else 15 - j
            is_glass = False
            if j < 16:
                if seg in (4, 5) and any(a <= xm <= b for a, b in SIDE_GLASS):
                    is_glass = True
                if seg in (6, 7) and (WINDSHIELD[0] <= xm <= WINDSHIELD[1] or REAR_GLASS[0] <= xm <= REAR_GLASS[1]):
                    is_glass = True
            f.material_index = 1 if is_glass else 0
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    me = bpy.data.meshes.new("body.shell")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(xray("shell_body", (0.55, 0.75, 1.0)))
    me.materials.append(xray("shell_glass", (0.25, 0.55, 1.0), strength=0.7, lo=0.05, hi=0.5, blend=0.25))
    o = bpy.data.objects.new("body.shell", me)
    scene = bpy.context.scene
    scene.collection.objects.link(o)

    sub = o.modifiers.new("subsurf", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2

    cutters = []
    for ax in (FRONT_AXLE_X, REAR_AXLE_X):
        for yc in (0.07, W - 0.07):
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.335, depth=0.44, location=(ax, yc, 0.2915),
                                                rotation=(math.pi / 2, 0, 0))
            c = bpy.context.object
            cutters.append(c)
            b = o.modifiers.new("arch", "BOOLEAN")
            b.operation = "DIFFERENCE"
            b.object = c
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    for c in cutters:
        bpy.data.objects.remove(c)
    for p in o.data.polygons:
        p.use_smooth = True
    o.visible_shadow = False
    o["system"] = "body"
    return o
