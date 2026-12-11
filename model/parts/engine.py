import math
import bmesh
import bpy
from mathutils import Vector
from lib.geo import lathe, box, cyl, tube, curve, shift, part, mat, sphere, _to_obj
import layout

IF = layout.INTERFACES
XC = IF["crank_axis"]["x"]
ZC = IF["crank_axis"]["z"]
Y_GB = IF["block_left_face_y"]
Y_COVER = IF["timing_cover_face_y"]
Y_END = Y_COVER - 0.045
Y_CH = Y_COVER - 0.022
Y_BELT = IF["belt_plane_y"]
DECK = 0.570
HEAD_TOP = 0.690
CYL_Y = list(IF["intake_ports"]["y"])
IN_FACE = IF["intake_ports"]["x"]
IN_Z = IF["intake_ports"]["z"]
EX_FACE = IF["exhaust_ports"]["x"]
EX_Z = IF["exhaust_ports"]["z"]
CAMS = [(XC - 0.060, 0.652), (XC + 0.060, 0.652)]
CAM_R = 0.048
CRANK_SPR_R = 0.024
CRANK_PUL_R = IF["pulley_crank"]["r"]


def _pul(key):
    c = IF[key]["center"]
    return (c[0], c[2], IF[key]["r"])


WP_PUL = _pul("pulley_water_pump")
ALT_PUL = _pul("pulley_alternator")
AC_PUL = _pul("pulley_ac_compressor")
RELIEF = IF["crankcase_relief"]["axis_xz"]
RELIEF_R = IF["crankcase_relief"]["r"]
PAN_RAIL = 0.310
VC_TOP = HEAD_TOP + 0.056

SKIRT = [(-0.125, PAN_RAIL), (0.125, PAN_RAIL), (0.125, 0.430), (0.095, 0.470), (0.095, DECK - 0.001),
         (-0.095, DECK - 0.001), (-0.095, 0.470), (-0.125, 0.430)]
HEAD = [(-0.105, 0.573), (0.105, 0.573), (0.105, 0.665), (0.097, HEAD_TOP), (-0.097, HEAD_TOP),
        (-0.105, 0.665)]


def ghost(name, color, alpha):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 0.2
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Alpha"].default_value = alpha
    return m


def M_(key, color, metallic=0.0, rough=0.5):
    return mat(key, color, metallic, rough)


def hull2d(pts):
    pts = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def circ(cx, cz, r, n=48, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cz + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def prism(name, pts, y0, y1, material, dx=0.0, dz=0.0):
    bm = bmesh.new()
    a = [bm.verts.new((p[0] + dx, y0, p[1] + dz)) for p in pts]
    b = [bm.verts.new((p[0] + dx, y1, p[1] + dz)) for p in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return _to_obj(name, bm, material)


def orient(o, origin, axis):
    q = Vector((0, 1, 0)).rotation_difference(Vector(axis).normalized())
    for v in o.data.vertices:
        v.co = q @ v.co + Vector(origin)
    return o


def obox(name, center, dims, ang, material, bevel=0.0):
    o = box(name, (0, 0, 0), dims, material, bevel, rot_y=ang)
    return shift(o, *center)


def seg_box(name, p0, p1, y, wy, hz, material, extra=0.0):
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dz) + extra
    return obox(name, ((p0[0] + p1[0]) / 2, y, (p0[1] + p1[1]) / 2), (length, wy, hz), math.atan2(dz, dx), material)


def gear(name, cx, cz, r, teeth, y0, y1, material, depth=0.004):
    pts = []
    s = 2 * math.pi / teeth
    for i in range(teeth):
        a = i * s
        for f, rr in ((0.0, r - depth), (0.28, r + depth * 0.6), (0.52, r + depth * 0.6), (0.80, r - depth)):
            pts.append((cx + rr * math.cos(a + f * s), cz + rr * math.sin(a + f * s)))
    return prism(name, pts, y0, y1, material)


def closed_sweep(name, path, y, profile, material):
    n = len(path)
    cx = sum(p[0] for p in path) / n
    cz = sum(p[1] for p in path) / n
    bm = bmesh.new()
    rings = []
    for i in range(n):
        p0, p1 = path[i - 1], path[(i + 1) % n]
        tx, tz = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(tx, tz) or 1.0
        nx, nz = tz / ln, -tx / ln
        if nx * (path[i][0] - cx) + nz * (path[i][1] - cz) < 0:
            nx, nz = -nx, -nz
        rings.append([bm.verts.new((path[i][0] + nx * o, y + w, path[i][1] + nz * o)) for o, w in profile])
    m = len(profile)
    for i in range(n):
        i2 = (i + 1) % n
        for k in range(m):
            k2 = (k + 1) % m
            bm.faces.new((rings[i][k], rings[i][k2], rings[i2][k2], rings[i2][k]))
    return _to_obj(name, bm, material)


def resample(path, step):
    pts = [Vector((p[0], p[1])) for p in path]
    pts.append(pts[0])
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + (b - a).length)
    total = lens[-1]
    n = max(3, round(total / step))
    out, j = [], 0
    for i in range(n):
        d = total * i / n
        while lens[j + 1] < d:
            j += 1
        t = (d - lens[j]) / max(lens[j + 1] - lens[j], 1e-9)
        q = pts[j].lerp(pts[j + 1], t)
        out.append((q.x, q.y))
    return out, total / n


def loop_path(circles, n=72):
    pts = []
    for cx, cz, r in circles:
        pts += circ(cx, cz, r, n)
    return hull2d(pts)


def long_segments(path, count):
    segs = []
    n = len(path)
    for i in range(n):
        a, b = path[i], path[(i + 1) % n]
        segs.append((math.hypot(b[0] - a[0], b[1] - a[1]), a, b))
    segs.sort(reverse=True)
    return [(a, b) for _, a, b in segs[:count]]


def outward(a, b, center):
    tx, tz = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(tx, tz)
    nx, nz = tz / ln, -tx / ln
    mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    if nx * (mx - center[0]) + nz * (mz - center[1]) < 0:
        nx, nz = -nx, -nz
    return nx, nz


def carve(poly, center, r, step=0.003):
    pts, _ = resample(poly, step)
    out = []
    for x, z in pts:
        dx, dz = x - center[0], z - center[1]
        d = math.hypot(dx, dz)
        if d < r:
            x, z = center[0] + dx / max(d, 1e-9) * r, center[1] + dz / max(d, 1e-9) * r
        out.append((x, z))
    clean = [out[0]]
    for q in out[1:]:
        if math.hypot(q[0] - clean[-1][0], q[1] - clean[-1][1]) > 0.0015:
            clean.append(q)
    return clean


def carve_radial(poly, origin, center, r, step=0.003):
    pts, _ = resample(poly, step)
    ox, oz = origin
    cx, cz = center[0] - ox, center[1] - oz
    out = []
    for x, z in pts:
        dx, dz = x - ox, z - oz
        rp = math.hypot(dx, dz)
        ux, uz = dx / rp, dz / rp
        b = ux * cx + uz * cz
        disc = b * b - (cx * cx + cz * cz - r * r)
        if disc > 0:
            r1 = b - math.sqrt(disc)
            if 0 < r1 < rp:
                rp = r1
        out.append((ox + ux * rp, oz + uz * rp))
    return out


def skirt_outline():
    return carve([(XC + x, z) for x, z in SKIRT], RELIEF, RELIEF_R)


def cover_outline():
    pts = [(XC + x, z) for x, z in SKIRT + HEAD]
    for cx, cz in CAMS:
        pts += circ(cx, cz, CAM_R + 0.018, 32)
    pts += circ(XC, ZC, 0.068, 32)
    th, al = IF["thermostat_housing"], IF["alternator_body"]
    out, _ = resample(hull2d(pts), 0.004)
    bands = [(th["center"][2] - th["r"] - 0.006, th["center"][2] + th["r"] + 0.006, th["face_x"] + 0.0055),
             (al["axis_xz"][1] - 0.055, al["axis_xz"][1] + 0.055, al["axis_xz"][0] + al["r"] + 0.0035)]
    return [(max(x, xm) if z0 <= z <= z1 else x, z) for x, z in out for z0, z1, xm in [next((b for b in bands if b[0] <= z <= b[1]), (0, 0, 0))]]


def _ports(p, face, z, sign, tag, stretch_axis):
    p.append(box(f"{tag}_pad", (face - sign * 0.004, 0.885, z), (0.010, 0.290, 0.062), "aluminium", 0.003))
    for cy in CYL_Y:
        port = cyl(f"{tag}_port", (face + sign * 0.0005, cy, z), 0.016, 0.002, "paint_black", 24, axis="X")
        for v in port.data.vertices:
            if stretch_axis == "y":
                v.co.y = cy + (v.co.y - cy) * 1.15
            else:
                v.co.z = z + (v.co.z - z) * 1.35
        p.append(port)


def _block():
    alu = "cast_aluminium"
    skirt = skirt_outline()
    flat = lambda a, b, z0, tol: abs(a[1] - z0) < tol and abs(b[1] - z0) < tol
    p = wall_shell("crankcase_wall", skirt, Y_GB + 0.013, Y_END, alu, 0.003,
                   skip=lambda a, b: flat(a, b, PAN_RAIL, 0.0008) or flat(a, b, DECK - 0.001, 0.0008))
    p.append(ring_plate("end_wall", skirt, (XC, ZC), 0.024, Y_END - 0.008, Y_END, alu))
    bulk = clip_below(skirt, BULK_TOP)
    for yj in JOURNAL_Y:
        p.append(ring_plate("bulkhead", bulk, (XC, ZC), 0.025, yj - 0.007, yj + 0.007, alu, shrink=0.006))
        p.append(ring_y("main_bearing", XC, ZC, yj, 0.0212, 0.0232, 0.020, "brass", 40))
    for by in (0.735, 0.810, 0.885, 0.960, 1.035):
        for s in (-1, 1):
            p.append(box("bulkhead", (XC + s * 0.127, by, (PAN_RAIL + 0.424) / 2), (0.006, 0.014, 0.424 - PAN_RAIL), alu, 0))
    for by in (0.735, 0.810, 0.885, 0.960, 1.035):
        p.append(cyl("bolt", (XC - 0.118, by, PAN_RAIL + 0.002), 0.007, 0.006, "steel", 6, axis="Z"))
    flange = carve_radial(hull2d(circ(XC, ZC, 0.142, 64, math.pi / 2) + [(XC + x, z) for x, z in SKIRT if z > 0.4]),
                          (XC, ZC), RELIEF, RELIEF_R + 0.004)
    p.append(ring_plate("bell_flange", flange, (XC, ZC), 0.034, Y_GB, Y_GB + 0.013, alu, n=128))
    for k in range(9):
        a = math.radians(-160 + k * 40)
        x, z = XC + 0.150 * math.cos(a), ZC + 0.150 * math.sin(a)
        if z > 0.235 and math.hypot(x - RELIEF[0], z - RELIEF[1]) > RELIEF_R + 0.016 and not (z > 0.40 and abs(x - XC) < 0.11):
            p.append(cyl("bell_boss", (x, Y_GB + 0.016, z), 0.010, 0.024, alu, 16))
    gz = DECK - 0.0005
    for cy in CYL_Y:
        p.append(orient(lathe("gasket_ring", [(BORE / 2 + 0.0002, 0.0), (0.0405, 0.0), (0.0405, 0.004), (BORE / 2 + 0.0002, 0.004)],
                              "steel", 48), (XC, cy, gz), (0, 0, 1)))
    ga, gb = CYL_Y[0] - 0.037, CYL_Y[-1] + 0.037
    for s in (-1, 1):
        p.append(box("gasket", (XC + s * 0.069, (ga + gb) / 2, gz + 0.002), (0.066, gb - ga, 0.004), "steel", 0.0005))
    for ya, yb in ((Y_GB, ga), (gb, Y_END)):
        p.append(box("gasket", (XC, (ya + yb) / 2, gz + 0.002), (0.204, yb - ya, 0.004), "steel", 0.0005))
    hp = [(XC + x, z) for x, z in HEAD]
    p += wall_shell("head_wall", hp, Y_GB, Y_END, "aluminium", 0.005,
                    skip=lambda a, b: flat(a, b, 0.573, 0.0008) or flat(a, b, HEAD_TOP, 0.0008))
    p.append(prism("head_end_left", hp, Y_GB, Y_GB + 0.008, "aluminium"))
    p.append(box("head_end_right", (XC, Y_END - 0.004, (0.573 + 0.628) / 2), (0.210, 0.008, 0.055), "aluminium", 0))
    cl, cr = CAMS[0][0] - XC, CAMS[1][0] - XC
    for xa, xb in ((-0.105, cl - 0.016), (cl + 0.016, cr - 0.016), (cr + 0.016, 0.105)):
        p.append(box("head_end_right", (XC + (xa + xb) / 2, Y_END - 0.004, (0.628 + 0.665) / 2), (xb - xa, 0.008, 0.037), "aluminium", 0))
    for cy in CYL_Y:
        p.append(orient(lathe("plug_well", [(0.0125, 0.0), (0.0145, 0.0), (0.0145, HEAD_TOP - 0.600), (0.0125, HEAD_TOP - 0.600)],
                              "cast_aluminium", 32), (XC, cy, 0.600), (0, 0, 1)))
    _valve_static(p)
    _cam_bearings(p)
    for cy in CYL_Y:
        for s in (-1, 1):
            p.append(cyl("head_bolt_boss", (XC + s * 0.100, cy + 0.0375, 0.677), 0.009, 0.026, "aluminium", 12, axis="Z"))
    _ports(p, IN_FACE, IN_Z, -1, "in", "z")
    _ports(p, EX_FACE, EX_Z, 1, "ex", "y")
    for cy in CYL_Y:
        for s in (-1, 1):
            p.append(cyl("ex_stud", (EX_FACE + 0.012, cy + s * 0.030, EX_Z + s * 0.016), 0.004, 0.026, "steel", 8, axis="X"))
    for sy in (0.752, 0.810, 0.885, 0.960, 1.018):
        p.append(cyl("in_stud", (IN_FACE - 0.010, sy, IN_Z + (0.022 if sy in (0.752, 1.018) else 0.0)), 0.004, 0.022,
                     "steel", 8, axis="X"))
    co = IF["coolant_outlet"]["center"]
    p.append(cyl("coolant_out_pad", (co[0], Y_GB - 0.004, co[2]), 0.030, 0.008, "aluminium", 32))
    p.append(cyl("coolant_out_hole", (co[0], Y_GB - 0.0085, co[2]), 0.019, 0.002, "paint_black", 24))
    for key in ("cmp_sensor_intake", "cmp_sensor_exhaust"):
        q = IF[key]["point"]
        p.append(cyl("cmp_boss", (q[0], Y_GB - 0.004, q[2]), 0.013, 0.008, "aluminium", 20))
    for cx, cz in CAMS:
        p.append(cyl("cam_plug", (cx, Y_GB - 0.003, cz), 0.017, 0.006, "steel", 24))
    wi = IF["water_inlet_pad"]
    wx = XC - 0.095
    p.append(cyl("water_inlet_pad", ((wi["center"][0] + wx) / 2, wi["center"][1], wi["center"][2]), wi["r"],
                 wx - wi["center"][0], "cast_aluminium", 32, axis="X"))
    p.append(cyl("water_inlet_hole", (wi["center"][0] + 0.0012, wi["center"][1], wi["center"][2]), wi["r"] * 0.62, 0.002,
                 "paint_black", 24, axis="X"))
    ks = IF["knock_sensor_boss"]["point"]
    kx = XC - 0.111
    p.append(cyl("knock_boss", ((ks[0] + kx) / 2, ks[1], ks[2]), 0.013, kx - ks[0], "cast_aluminium", 20, axis="X"))
    outline = cover_outline()
    tg = ghost("timing_cover_ghost", (0.55, 0.62, 0.75), 0.10)
    p += wall_shell("timing_cover", outline, Y_END + 0.002, Y_COVER, tg, 0.003)
    p.append(ring_plate("timing_cover", outline, (XC, ZC), 0.020, Y_COVER - 0.003, Y_COVER, tg, n=128))
    cx_ = sum(x for x, _ in outline) / len(outline)
    cz_ = sum(z for _, z in outline) / len(outline)
    inset = lambda x, z, d: (x + (cx_ - x) * d / math.hypot(cx_ - x, cz_ - z), z + (cz_ - z) * d / math.hypot(cx_ - x, cz_ - z))
    ring = [inset(x, z, 0.0045) for x, z in resample(outline, 0.02)[0]]
    rim = [(x, Y_END + 0.004, z) for x, z in ring]
    p.append(tube("cover_rim", rim + [rim[0]], 0.004, "cast_aluminium", 6, caps=False))
    face = [(x, Y_COVER - 0.002, z) for x, z in ring]
    p.append(tube("cover_face_rim", face + [face[0]], 0.003, "cast_aluminium", 6, caps=False))
    p.append(lathe("wp_pad", [(0.030, Y_COVER - 0.004), (0.046, Y_COVER - 0.004), (0.046, Y_COVER + 0.004),
                              (0.030, Y_COVER + 0.004)], "cast_aluminium", 40))
    shift(p[-1], WP_PUL[0], 0, WP_PUL[1])
    seal = lathe("crank_seal", [(0.022, Y_COVER - 0.004), (0.034, Y_COVER - 0.004), (0.034, Y_COVER + 0.003),
                                (0.022, Y_COVER + 0.003)], "cast_aluminium", 40)
    p.append(shift(seal, XC, 0, ZC))
    return p


def _valve_cover():
    prof = [(-0.100, HEAD_TOP), (0.100, HEAD_TOP), (0.100, HEAD_TOP + 0.007), (0.092, HEAD_TOP + 0.009),
            (0.090, HEAD_TOP + 0.038), (0.080, HEAD_TOP + 0.052), (0.070, HEAD_TOP + 0.056),
            (-0.070, HEAD_TOP + 0.056), (-0.080, HEAD_TOP + 0.052), (-0.090, HEAD_TOP + 0.038),
            (-0.092, HEAD_TOP + 0.009), (-0.100, HEAD_TOP + 0.007)]
    y0, y1 = 0.700, 1.062
    c = "aluminium"
    fc = IF["oil_filler_cap"]
    vp = [(XC + x, z) for x, z in prof]
    p = wall_shell("vc_wall", vp, y0, y1, c, 0.004,
                   skip=lambda a, b: abs(a[1] - HEAD_TOP) < 0.0008 and abs(b[1] - HEAD_TOP) < 0.0008)
    p.append(prism("vc_end", vp, y0, y0 + 0.004, c))
    p.append(prism("vc_end", vp, y1 - 0.004, y1, c))
    for k in range(3):
        y = 0.7125 + k * 0.075 + 0.0375
        p.append(box("vc_rib", (XC, y, VC_TOP + 0.004), (0.130, 0.008, 0.008), c, 0.002))
    for cy in CYL_Y:
        p.append(cyl("coil_well", (XC, cy, VC_TOP + 0.001), 0.019, 0.004, "paint_black", 24, axis="Z"))
    p.append(box("vc_spine_f", (XC - 0.050, 0.881, VC_TOP + 0.003), (0.010, 0.330, 0.006), c, 0.002))
    p.append(box("vc_spine_r", (XC + 0.050, 0.881, VC_TOP + 0.003), (0.010, 0.330, 0.006), c, 0.002))
    p.append(cyl("filler_neck", (fc[0], fc[1], VC_TOP + 0.004), 0.031, 0.012, c, 32, axis="Z"))
    for k in range(5):
        y = y0 + 0.012 + k * (y1 - y0 - 0.024) / 4
        for s in (-1, 1):
            p.append(cyl("vc_bolt", (XC + s * 0.096, y, HEAD_TOP + 0.010), 0.005, 0.006, "steel", 6, axis="Z"))
    pc = IF["pcv_valve_port"]["point"]
    p.append(box("pcv_boss", (XC - 0.072, pc[1], VC_TOP - 0.010), (0.020, 0.026, 0.022), c, 0.004))
    p.append(cyl("pcv_valve", (XC - 0.080, pc[1], pc[2]), 0.0085, 0.016, "steel", 16, axis="X"))
    p.append(cyl("pcv_port", ((pc[0] + XC - 0.088) / 2, pc[1], pc[2]), 0.006, XC - 0.088 - pc[0], c, 16, axis="X"))
    p.append(box("breather_boss", (XC + 0.072, 0.760, VC_TOP - 0.006), (0.020, 0.024, 0.016), c, 0.004))
    p.append(cyl("breather_port", (XC + 0.092, 0.760, VC_TOP - 0.006), 0.007, 0.028, c, 16, axis="X"))
    return p


def _timing_chain():
    path = loop_path([(XC, ZC, CRANK_SPR_R)] + [(x, z, CAM_R) for x, z in CAMS], 96)
    pins, pitch = resample(path, 0.0085)
    p = []
    n = len(pins)
    for i in range(n):
        a, b = pins[i], pins[(i + 1) % n]
        off = 0.0055 if i % 2 == 0 else 0.0040
        for s in (-1, 1):
            p.append(seg_box("plate", a, b, Y_CH + s * off, 0.0013, 0.0068, "steel", extra=0.004))
    center = (XC, (ZC + CAMS[0][1]) / 2)
    segs = long_segments(path, 3)
    runs = sorted(segs, key=lambda s: (s[0][0] + s[1][0]) / 2)
    front, top, rear = runs[0], runs[1], runs[2]
    for (a, b), name, length, thick, mat_ in ((front, "fixed_guide", 0.80, 0.008, "plastic_black"),
                                              (rear, "tensioner_arm", 0.78, 0.008, "plastic_black"),
                                              (top, "top_guide", 0.70, 0.006, "plastic_black")):
        nx, nz = outward(a, b, center)
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        tx, tz = b[0] - a[0], b[1] - a[1]
        pts = []
        for k in range(9):
            t = (k / 8 - 0.5) * length
            bow = 0.004 * (1 - (2 * k / 8 - 1) ** 2)
            o = 0.0034 + thick / 2 - bow
            pts.append((mx + tx * t + nx * o, mz + tz * t + nz * o))
        for q0, q1 in zip(pts, pts[1:]):
            p.append(seg_box(name, q0, q1, Y_CH, 0.016, thick, mat_, extra=0.003))
        if name != "top_guide":
            back = [(x + nx * (thick / 2 + 0.003), z + nz * (thick / 2 + 0.003)) for x, z in pts]
            for q0, q1 in zip(back, back[1:]):
                p.append(seg_box(name + "_back", q0, q1, Y_CH - 0.002, 0.006, 0.010, "steel", extra=0.002))
            end = pts[0] if pts[0][1] < pts[-1][1] else pts[-1]
            far = pts[-1] if end is pts[0] else pts[0]
            piv = (far[0] + nx * 0.010, far[1] + nz * 0.010)
            p.append(cyl("guide_bolt", (piv[0], Y_CH + 0.004, piv[1]), 0.006, 0.020, "steel", 6))
            if name == "tensioner_arm":
                tb = (end[0] + nx * 0.030, end[1] + nz * 0.030 + 0.03)
                p.append(seg_box("tensioner_body", (tb[0], tb[1]), (tb[0] - nx * 0.022, tb[1] - nz * 0.022 - 0.006), Y_CH - 0.003, 0.020, 0.022, "iron"))
                hit = (end[0] + nx * 0.010 + tx * 0.0, end[1] + nz * 0.010 + 0.03)
                p.append(seg_box("tensioner_plunger", tb, hit, Y_CH - 0.003, 0.008, 0.008, "steel", extra=0.004))
            else:
                p.append(cyl("guide_bolt2", (end[0] + nx * 0.010, Y_CH + 0.004, end[1] + nz * 0.010), 0.006, 0.020, "steel", 6))
    return p


def _drive_belt():
    circles = [(XC, ZC, CRANK_PUL_R + 0.0028), (AC_PUL[0], AC_PUL[1], AC_PUL[2] + 0.0028),
               (ALT_PUL[0], ALT_PUL[1], ALT_PUL[2] + 0.0028), (WP_PUL[0], WP_PUL[1], WP_PUL[2] + 0.0028)]
    path, _ = resample(loop_path(circles, 120), 0.009)
    w = 0.0107
    prof = [(0.0022, -w), (0.0022, w), (-0.0008, w)]
    for k in range(6):
        yk = w - k * 2 * w / 6
        prof += [(-0.0028, yk - w / 6), (-0.0008, yk - 2 * w / 6)]
    return [closed_sweep("belt", path, Y_BELT, prof, "rubber")]


def _mounts():
    r = []
    st, rb = "paint_black", "rubber"
    mr = IF["engine_mount_right"]["center"]
    mx, mz = mr[0], mr[2]
    r.append(box("rm_plate", (mx, Y_COVER + 0.005, mz - 0.012), (0.120, 0.010, 0.080), st, 0.004))
    for x, z in ((mx - 0.048, mz - 0.042), (mx + 0.048, mz - 0.042), (mx, mz + 0.018)):
        r.append(cyl("rm_bolt", (x, Y_COVER + 0.012, z), 0.007, 0.008, "steel", 6))
    r.append(box("rm_arm", (mx, 1.145, mz), (0.050, 0.040, 0.030), st, 0.006))
    r.append(box("rm_housing", mr, (0.110, 0.075, 0.065), "cast_aluminium", 0.010))
    r.append(cyl("rm_bush", (mx, 1.159, mz), 0.022, 0.004, rb, 32))
    r.append(cyl("rm_cap", (mx, mr[1], mz + 0.037), 0.030, 0.010, rb, 32, axis="Z"))
    r.append(box("rm_body_plate", (mx, mr[1], mz + 0.046), (0.130, 0.070, 0.006), st, 0.002))
    for x in (mx - 0.050, mx + 0.050):
        r.append(cyl("rm_stud", (x, mr[1], mz + 0.056), 0.006, 0.016, "steel", 6, axis="Z"))
    ml = IF["engine_mount_left"]
    lx, ly = sum(ml["x"]) / 2, sum(ml["y"]) / 2
    lz = ml["z"][0] + 0.028
    gz = ml["base_z"]
    r.append(box("lm_base", (lx, ly, gz + 0.005), (0.070, 0.056, 0.010), st, 0.003))
    for x in (lx - 0.026, lx + 0.026):
        r.append(cyl("lm_bolt", (x, ly, gz + 0.012), 0.006, 0.008, "steel", 6, axis="Z"))
    for s in (-1, 1):
        r.append(box("lm_web", (lx + s * 0.022, ly, (gz + lz - 0.030) / 2 + 0.005), (0.010, 0.040, lz - 0.030 - gz), st, 0.003))
    r.append(box("lm_housing", (lx, ly, lz), (0.080, 0.056, 0.058), "cast_aluminium", 0.010))
    r.append(cyl("lm_bush", (lx, ly - 0.029, lz), 0.019, 0.004, rb, 32))
    r.append(cyl("lm_cap", (lx, ly, lz + 0.033), 0.026, 0.008, rb, 32, axis="Z"))
    r.append(box("lm_body_plate", (lx, ly, lz + 0.040), (0.096, 0.050, 0.006), st, 0.002))
    for x in (lx - 0.036, lx + 0.036):
        r.append(cyl("lm_stud", (x, ly, lz + 0.049), 0.006, 0.014, "steel", 6, axis="Z"))
    ry = IF["engine_torque_rod_y"]
    ea, eb = IF["torque_rod_eyes"]["engine"], IF["torque_rod_eyes"]["subframe"]
    a, b = (ea[0], ea[2]), (eb[0], eb[2])
    bx = XC + 0.131
    r.append(box("rr_bracket", (bx, ry, 0.385), (0.012, 0.060, 0.060), st, 0.003))
    for s in (-1, 1):
        r.append(box("rr_ear", (bx + 0.012, ry + s * 0.020, 0.346), (0.030, 0.006, 0.036), st, 0.002))
    r.append(cyl("rr_eye_f", (a[0], ry, a[1]), 0.014, 0.034, st, 24))
    r.append(cyl("rr_bush_f", (a[0], ry, a[1]), 0.009, 0.036, rb, 20))
    r.append(seg_box("rr_rod", (a[0] + 0.006, a[1] - 0.011), (b[0] - 0.012, b[1] + 0.019), ry, 0.020, 0.016, st))
    r.append(cyl("rr_eye_r", (b[0], ry, b[1]), 0.022, 0.034, st, 32))
    r.append(cyl("rr_bush_r", (b[0], ry, b[1]), 0.015, 0.036, rb, 32))
    r.append(cyl("rr_sleeve", (b[0], ry, b[1]), 0.006, 0.046, "steel", 16))
    cz = IF["subframe_crossmember"]["z"][1]
    r.append(box("rr_base", (b[0], ry, cz + 0.003), (0.044, 0.050, 0.006), st, 0.002))
    for s in (-1, 1):
        r.append(box("rr_clevis", (b[0], ry + s * 0.022, cz + 0.0175), (0.036, 0.005, 0.030), st, 0.002))
        r.append(cyl("rr_base_bolt", (b[0] + s * 0.016, ry - 0.016 * s, cz + 0.008), 0.005, 0.004, "steel", 6, axis="Z"))
    return r


def _ocv():
    p = []
    for key, tag in (("ocv_intake", "in"), ("ocv_exhaust", "ex")):
        o = IF[key]
        x0, y, z, s = o["face_x"], o["y"], o["z"], o["dir"][0]
        p.append(box(f"ocv_{tag}_flange", (x0 + s * 0.003, y, z + 0.010), (0.006, 0.026, 0.044), "steel", 0.002))
        p.append(cyl(f"ocv_{tag}_bolt", (x0 + s * 0.008, y, z + 0.024), 0.005, 0.006, "steel", 6, axis="X"))
        p.append(cyl(f"ocv_{tag}_can", (x0 + s * 0.024, y, z), 0.0125, 0.034, "zinc", 28, axis="X"))
        p.append(cyl(f"ocv_{tag}_cap", (x0 + s * 0.043, y, z), 0.011, 0.006, "plastic_black", 28, axis="X"))
        p.append(box(f"ocv_{tag}_conn", (x0 + s * 0.055, y, z), (0.020, 0.018, 0.014), "plastic_black", 0.002))
        p.append(box(f"ocv_{tag}_latch", (x0 + s * 0.058, y, z + 0.009), (0.010, 0.010, 0.004), "plastic_grey", 0.001))
    return p


def _filler_cap():
    fc = IF["oil_filler_cap"]
    top = VC_TOP + 0.010
    p = [orient(lathe("cap_body", [(0.0005, 0.0), (0.030, 0.0), (0.030, 0.012), (0.027, 0.020), (0.0005, 0.020)],
                      "plastic_black", 32), (fc[0], fc[1], top - 0.002), (0, 0, 1))]
    for k in range(10):
        a = k * 2 * math.pi / 10
        g = box("grip", (0, 0, 0), (0.006, 0.006, 0.014), "plastic_black", 0)
        shift(g, fc[0] + 0.030 * math.cos(a), fc[1] + 0.030 * math.sin(a), top + 0.008)
        p.append(g)
    p.append(cyl("cap_mark", (fc[0], fc[1], top + 0.0185), 0.012, 0.0015, M_("oil_mark_yellow", (0.85, 0.62, 0.05), 0, 0.5), 24, axis="Z"))
    return p


def _dipstick():
    ring_c = IF["dipstick_ring"]
    base = IF["dipstick_tube_base"]
    rx, ry, rz = ring_c
    route = [(base[0] - 0.008, base[1], base[2]), (base[0] - 0.012, base[1] + 0.001, base[2] + 0.030),
             (rx + 0.016, ry, 0.540), (rx + 0.005, ry, 0.640), (rx + 0.002, ry, 0.700), (rx, ry, rz - 0.031)]
    pts = curve(route, 8)
    p = [tube("dip_tube", pts, 0.0055, "steel", 12)]
    p.append(cyl("dip_boss", (base[0], base[1], base[2]), 0.011, 0.016, "cast_aluminium", 16, axis="X"))
    p.append(box("dip_clip", (rx + 0.033, ry, 0.600), (0.046, 0.010, 0.010), "steel", 0.002))
    p.append(cyl("dip_grommet", (rx, ry, rz - 0.026), 0.0075, 0.012, "rubber", 16, axis="Z"))
    yel = M_("dip_yellow", (0.95, 0.70, 0.04), 0.0, 0.45)
    ring = [(rx + 0.018 * math.sin(a), ry, rz + 0.018 * math.cos(a)) for a in [2 * math.pi * k / 24 for k in range(25)]]
    p.append(tube("dip_ring", ring, 0.0035, yel, 10, caps=False))
    p.append(cyl("dip_stem", (rx, ry, rz - 0.017), 0.005, 0.010, yel, 16, axis="Z"))
    return p


def _oil_filter():
    f = IF["oil_filter"]
    axis = Vector(f["axis"]).normalized()
    base = Vector(f["base"])
    r, ln = f["r"], f["length"]
    p = [orient(lathe("filter_boss", [(0.0005, -0.004), (r + 0.002, -0.004), (r + 0.002, 0.012), (0.0005, 0.012)],
                      "cast_aluminium", 48), base, axis)]
    blue = M_("filter_blue", (0.06, 0.16, 0.42), 0.3, 0.45)
    prof = [(0.0005, 0.012), (r - 0.003, 0.012), (r, 0.016), (r, ln - 0.013), (r - 0.002, ln - 0.005),
            (r - 0.008, ln - 0.001), (0.0005, ln)]
    p.append(orient(lathe("filter_can", prof, blue, 48), base, axis))
    p.append(orient(lathe("filter_seal", [(r - 0.010, 0.011), (r - 0.004, 0.011), (r - 0.004, 0.015), (r - 0.010, 0.015)],
                          "rubber", 48), base, axis))
    for k in range(16):
        a = k * 2 * math.pi / 16
        fl = box("flute", (0, 0, 0), (0.003, 0.012, 0.006), blue, 0, rot_y=a)
        p.append(orient(shift(fl, (r - 0.0005) * math.cos(a), ln - 0.019, (r - 0.0005) * math.sin(a)), base, axis))
    return p


def _pressure_switch():
    x0, y, z = IF["oil_pressure_switch"]
    return [
        cyl("ops_boss", (x0 + 0.002, y, z), 0.011, 0.006, "cast_aluminium", 20, axis="X"),
        cyl("ops_thread", (x0 - 0.004, y, z), 0.007, 0.008, "brass", 16, axis="X"),
        cyl("ops_hex", (x0 - 0.013, y, z), 0.0125, 0.010, "steel", 6, axis="X"),
        cyl("ops_body", (x0 - 0.028, y, z), 0.011, 0.020, "steel", 24, axis="X"),
        cyl("ops_term", (x0 - 0.043, y, z), 0.005, 0.010, "plastic_black", 16, axis="X"),
        box("ops_conn", (x0 - 0.050, y, z + 0.006), (0.012, 0.014, 0.018), "plastic_black", 0.002),
    ]


PAN_REAR = 0.020


def _oil_pan():
    p = []
    up = [(XC + x, z) for x, z in [(-0.125, PAN_RAIL), (PAN_REAR + 0.020, PAN_RAIL), (PAN_REAR + 0.008, 0.290), (PAN_REAR, 0.278),
                                   (PAN_REAR - 0.004, 0.272), (-0.121, 0.272), (-0.125, 0.284)]]
    p += wall_shell("upper_pan_wall", up, 0.708, Y_END, "cast_aluminium", 0.005,
                    skip=lambda a, b: (a[1] > PAN_RAIL - 0.0008 and b[1] > PAN_RAIL - 0.0008) or (a[1] < 0.2728 and b[1] < 0.2728))
    p.append(prism("upper_pan_end", up, 0.708, 0.714, "cast_aluminium"))
    p.append(prism("upper_pan_end", up, Y_END - 0.006, Y_END, "cast_aluminium"))
    p.append(box("upper_pan_end", (XC - 0.050, Y_END + 0.020, 0.297), (0.120, 0.040, 0.026), "cast_aluminium", 0.006))
    for by in (0.78, 0.88, 0.98):
        p.append(box("pan_rib", (XC - 0.126, by, 0.290), (0.006, 0.010, 0.030), "cast_aluminium", 0.002))
    lo_z, hi_z, rects = pan_rects()
    ya, yb = IF["sump_deep"]["y"]
    bm = bmesh.new()
    loops = []
    for z, xa, xb, y0, y1 in rects:
        loops.append([bm.verts.new((XC + xx, yy, z)) for xx, yy in ((xa, y0), (xb, y0), (xb, y1), (xa, y1))])
    for a, b in zip(loops, loops[1:]):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(loops[-1])))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if not e.is_boundary], offset=0.006, segments=2, profile=0.5, affect="EDGES")
    p.append(_to_obj("lower_pan", bm, "steel"))
    z, xa, xb, y0, y1 = rects[0]
    w = 0.008
    for cx_, cy_, sx, sy in (((xa + xb) / 2, y0 - w / 2, xb - xa + 2 * w, w), ((xa + xb) / 2, y1 + w / 2, xb - xa + 2 * w, w),
                             (xa - w / 2, (y0 + y1) / 2, w, y1 - y0), (xb + w / 2, (y0 + y1) / 2, w, y1 - y0)):
        p.append(box("pan_lip", (XC + cx_, cy_, hi_z + 0.002), (sx, sy, 0.004), "steel", 0.001))
    p.append(box("pan_bead", (XC + (PAN_REAR - 0.126) / 2 + 0.004, (ya + yb) / 2, lo_z - 0.001), (0.050, 0.22, 0.003),
                 "steel", 0.001))
    return p


def _drain_plug():
    sd = IF["sump_deep"]
    x, y, z = XC - 0.040, (sd["y"][0] + sd["y"][1]) / 2 + 0.032, sd["z_bottom"] - 0.001
    return [
        cyl("dp_washer", (x, y, z - 0.001), 0.012, 0.002, "copper", 24, axis="Z"),
        cyl("dp_hex", (x, y, z - 0.007), 0.0095, 0.009, "steel", 6, axis="Z"),
        cyl("dp_boss", (x, y, z + 0.002), 0.016, 0.006, "steel", 24, axis="Z"),
    ]


def _oil_pump():
    y0, y1 = Y_END + 0.001, Y_CH - 0.0075
    p = [shift(lathe("pump_body", [(0.019, y0), (0.050, y0), (0.050, y1 - 0.002), (0.047, y1), (0.019, y1)],
                     "cast_aluminium", 48), XC, 0, ZC)]
    for k in range(7):
        a = k * 2 * math.pi / 7 + 0.2
        p.append(cyl("pump_bolt", (XC + 0.042 * math.cos(a), y1 + 0.0015, ZC + 0.042 * math.sin(a)), 0.0045, 0.004, "steel", 6))
    p.append(box("relief_boss", (XC - 0.050, (y0 + y1) / 2, ZC - 0.030), (0.024, y1 - y0, 0.030), "cast_aluminium", 0.004))
    p.append(box("pump_feed", (XC - 0.016, (y0 + y1) / 2, ZC - 0.060), (0.030, y1 - y0 - 0.002, 0.030), "cast_aluminium", 0.004))
    return p


def _spark_plugs():
    prof = [(0.0005, -0.002), (0.0012, -0.002), (0.0012, 0.0), (0.0062, 0.0), (0.0062, 0.026), (0.0080, 0.027),
            (0.0080, 0.0275), (0.0085, 0.028), (0.0085, 0.038), (0.0060, 0.040), (0.0055, 0.050), (0.0062, 0.056),
            (0.0055, 0.062), (0.0062, 0.068), (0.0048, 0.074), (0.0030, 0.075), (0.0030, 0.083), (0.0005, 0.083)]
    p = []
    for cy in CYL_Y:
        p.append(orient(lathe("plug_metal", prof[:10], "steel", 16), (XC, cy, 0.580), (0, 0, 1)))
        p.append(orient(lathe("plug_ceramic", [(0.0005, 0.038)] + prof[9:], "plastic_white", 16), (XC, cy, 0.580), (0, 0, 1)))
    return p


def _coils():
    top = VC_TOP
    p = []
    for cy in CYL_Y:
        p.append(cyl("coil_boot", (XC, cy, 0.668), 0.0095, 0.026, "rubber", 20, axis="Z"))
        p.append(cyl("coil_stem", (XC, cy, (0.678 + top) / 2 + 0.004), 0.0115, top - 0.674, "plastic_black", 24, axis="Z"))
        p.append(box("coil_head", (XC + 0.004, cy, top + 0.020), (0.062, 0.034, 0.034), "plastic_black", 0.008))
        p.append(box("coil_conn", (XC + 0.040, cy, top + 0.024), (0.018, 0.022, 0.020), "plastic_grey", 0.002))
        p.append(box("coil_tab", (XC - 0.034, cy, top + 0.008), (0.020, 0.018, 0.006), "plastic_black", 0.002))
        p.append(cyl("coil_bolt", (XC - 0.038, cy, top + 0.012), 0.005, 0.006, "steel", 6, axis="Z"))
    loom = curve([(XC + 0.060, 0.700, top + 0.030), (XC + 0.058, CYL_Y[0], top + 0.026),
                  (XC + 0.058, CYL_Y[-1], top + 0.026)], 8)
    p.append(tube("coil_loom", loom, 0.006, "wire_loom", 10))
    for cy in CYL_Y:
        p.append(tube("coil_lead", [(XC + 0.048, cy, top + 0.026), (XC + 0.058, cy, top + 0.026)], 0.003, "wire_black", 8))
    return p


def _condenser():
    top = VC_TOP
    x, y, z = XC - 0.053, 0.722, top + 0.016
    return [
        cyl("cond_can", (x, y, z), 0.010, 0.040, "zinc", 24),
        box("cond_strap", (x, y, z - 0.004), (0.024, 0.010, 0.016), "steel", 0.002),
        box("cond_foot", (x, y, top + 0.0015), (0.034, 0.014, 0.003), "steel", 0.001),
        cyl("cond_bolt", (x - 0.012, y, top + 0.004), 0.004, 0.004, "steel", 6, axis="Z"),
        tube("cond_wire", curve([(x, y + 0.020, z), (x, y + 0.034, z), (XC + 0.03, y + 0.040, z + 0.010),
                                 (XC + 0.06, 0.712, top + 0.030)], 6), 0.0022, "wire_black", 8),
    ]




BORE = 0.071
STROKE = 0.0788
THROW = STROKE / 2
ROD_L = 0.1325
PIN_H = 0.0265
CRANK_DEG = 60.0
FIRING = (1, 3, 4, 2)
TDC_DEG = {c: 180.0 * k for k, c in enumerate(FIRING)}
JOURNAL_Y = [CYL_Y[0] - 0.0375 + 0.075 * k for k in range(5)]
CRANK_AXIS_DIR = (0.0, -1.0, 0.0)
CAM_Z = CAMS[0][1]
CAM_BASE_R = 0.016
VALVE_DY = 0.0155
VALVE_HEAD_DX = 0.017
VALVE_HEAD_Z = 0.580
VALVE_SPECS = {
    "intake": {"k": 0, "head_r": 0.0125, "lift": 0.0080, "open": 350.0, "close": 580.0},
    "exhaust": {"k": 1, "head_r": 0.0105, "lift": 0.0075, "open": 140.0, "close": 370.0},
}
LINER_Z = (0.440, 0.5690)
BULK_TOP = 0.430
GAL_R = 0.0035
RET_R = 0.0055
OIL_L = 3.5
OIL_PAN_L = 3.0


def oil_mat():
    return M_("engine_oil", (0.55, 0.33, 0.04), 0.0, 0.25)


def oil_ghost():
    return ghost("engine_oil_level", (0.62, 0.38, 0.05), 0.45)


def pin_angle(c):
    return CRANK_DEG - TDC_DEG[c]


def cycle_deg(c):
    return (CRANK_DEG - TDC_DEG[c]) % 720.0


def pin_xz(phi):
    a = math.radians(phi)
    return XC - THROW * math.sin(a), ZC + THROW * math.cos(a)


def piston_pin_z(phi):
    a = math.radians(phi)
    return ZC + THROW * math.cos(a) + math.sqrt(ROD_L ** 2 - (THROW * math.sin(a)) ** 2)


def lift_at(cdeg, spec):
    span = spec["close"] - spec["open"]
    d = (cdeg - spec["open"]) % 720.0
    if d > span:
        return 0.0
    return spec["lift"] * math.sin(math.pi * d / span) ** 2


def rot_xz(v, deg):
    a = math.radians(deg)
    return v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)


def valve_frame(cam):
    spec = VALVE_SPECS[cam]
    cx, cz = CAMS[spec["k"]]
    s = -1 if cam == "intake" else 1
    hx, hz = XC + s * VALVE_HEAD_DX, VALVE_HEAD_Z
    dx, dz = hx - cx, hz - cz
    dist = math.hypot(dx, dz)
    return (cx, cz), (hx, hz), (dx / dist, dz / dist), dist


def simplify(poly, tol_deg=4.0):
    out = []
    n = len(poly)
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        a1 = math.atan2(b[1] - a[1], b[0] - a[0])
        a2 = math.atan2(c[1] - b[1], c[0] - b[0])
        d = abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi)
        if d > math.radians(tol_deg) or math.hypot(c[0] - b[0], c[1] - b[1]) > 0.04:
            out.append(b)
    return out


def signed_area(poly):
    return sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))) / 2


def wall_shell(name, poly, y0, y1, material, t, skip=None, outward=False):
    poly = simplify(poly)
    ccw = signed_area(poly) > 0
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if skip and skip(a, b):
            continue
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz)
        if ln < 1e-5:
            continue
        nx, nz = (-dz / ln, dx / ln) if ccw else (dz / ln, -dx / ln)
        if outward:
            nx, nz = -nx, -nz
        a2 = (a[0] + nx * (t / 2 + 0.0003), a[1] + nz * (t / 2 + 0.0003))
        b2 = (b[0] + nx * (t / 2 + 0.0003), b[1] + nz * (t / 2 + 0.0003))
        out.append(seg_box(name, a2, b2, (y0 + y1) / 2, y1 - y0 - 0.001, t, material, extra=t))
    return out


def ray_hit(poly, c, ang):
    ux, uz = math.cos(ang), math.sin(ang)
    best = None
    n = len(poly)
    for i in range(n):
        ax, az = poly[i][0] - c[0], poly[i][1] - c[1]
        bx, bz = poly[(i + 1) % n][0] - c[0], poly[(i + 1) % n][1] - c[1]
        ex, ez = bx - ax, bz - az
        den = ux * ez - uz * ex
        if abs(den) < 1e-12:
            continue
        t = (ax * ez - az * ex) / den
        s = (ax * uz - az * ux) / den
        if t > 1e-6 and -1e-9 <= s <= 1 + 1e-9 and (best is None or t < best):
            best = t
    return best


def ring_plate(name, poly, center, hole_r, y0, y1, material, shrink=0.0, n=96):
    bm = bmesh.new()
    outer, inner = [], []
    for k in range(n):
        a = 2 * math.pi * k / n
        r = (ray_hit(poly, center, a) or hole_r * 2) - shrink
        r = max(r, hole_r + 0.002)
        outer.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a)))
        inner.append((center[0] + hole_r * math.cos(a), center[1] + hole_r * math.sin(a)))
    rings = []
    for loop in (outer, inner):
        rings.append(([bm.verts.new((x, y0, z)) for x, z in loop], [bm.verts.new((x, y1, z)) for x, z in loop]))
    (o0, o1), (i0, i1) = rings
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((o0[k], o0[k2], i0[k2], i0[k]))
        bm.faces.new((o1[k], i1[k], i1[k2], o1[k2]))
        bm.faces.new((o0[k], o1[k], o1[k2], o0[k2]))
        bm.faces.new((i0[k], i0[k2], i1[k2], i1[k]))
    return _to_obj(name, bm, material)


def clip_below(poly, zmax):
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ia, ib = a[1] <= zmax, b[1] <= zmax
        if ia:
            out.append(a)
        if ia != ib:
            t = (zmax - a[1]) / (b[1] - a[1])
            out.append((a[0] + (b[0] - a[0]) * t, zmax))
    return out


def ring_y(name, cx, cz, y, r0, r1, w, material, segs=40):
    return shift(lathe(name, [(r0, -w / 2), (r1, -w / 2), (r1, w / 2), (r0, w / 2)], material, segs), cx, y, cz)


def along_axis(name, profile, origin, axis, material, segs=24):
    return orient(lathe(name, profile, material, segs), origin, axis)


def _crankshaft():
    p = []
    for yj in JOURNAL_Y:
        p.append(cyl("main_journal", (XC, yj, ZC), 0.021, 0.028, "steel", 32))
    for i, cy in enumerate(CYL_Y):
        px, pz = pin_xz(pin_angle(i + 1))
        p.append(cyl("crank_pin", (px, cy, pz), 0.0175, 0.0225, "steel", 32))
        a = math.atan2(pz - ZC, px - XC) + math.pi
        arc = [(XC + 0.058 * math.cos(a + math.radians(d)), ZC + 0.058 * math.sin(a + math.radians(d)))
               for d in range(-55, 56, 5)]
        web = hull2d(circ(XC, ZC, 0.027, 32) + circ(px, pz, 0.022, 32) + arc)
        for s in (-1, 1):
            ya, yb = cy + s * 0.011, cy + s * 0.0235
            p.append(prism("web", web, min(ya, yb), max(ya, yb), "iron"))
        p.append(tube("oil_drill", [(XC, JOURNAL_Y[i], ZC), (px, cy, pz)], 0.0022, oil_mat(), 8))
    y_tail0 = 0.6835
    p.append(cyl("rear_seal_journal", (XC, (y_tail0 + JOURNAL_Y[0] - 0.014) / 2, ZC), 0.0225,
                 JOURNAL_Y[0] - 0.014 - y_tail0, "steel", 32))
    p.append(shift(lathe("rear_flange", [(0.008, y_tail0), (0.0245, y_tail0), (0.0245, y_tail0 + 0.006), (0.008, y_tail0 + 0.006)],
                         "steel", 32), XC, 0, ZC))
    y_n0 = JOURNAL_Y[-1] + 0.014
    p.append(cyl("snout", (XC, (y_n0 + Y_COVER + 0.004) / 2, ZC), 0.017, Y_COVER + 0.004 - y_n0, "steel", 24))
    p.append(gear("crank_sprocket", XC, ZC, CRANK_SPR_R, 19, Y_CH - 0.006, Y_CH + 0.006, "steel", 0.0028))
    p.append(gear("pump_drive", XC, ZC, 0.0172, 8, Y_END + 0.002, Y_CH - 0.0095, "steel", 0.0015))
    groove = []
    for k in range(6):
        y0 = Y_BELT - 0.0105 + k * 0.0035
        groove += [(CRANK_PUL_R - 0.003, y0 + 0.0003), (CRANK_PUL_R, y0 + 0.0017)]
    prof = [(0.012, Y_COVER + 0.004), (0.026, Y_COVER + 0.004), (0.026, Y_BELT - 0.016), (0.050, Y_BELT - 0.016),
            (0.050, Y_BELT - 0.014), (CRANK_PUL_R + 0.002, Y_BELT - 0.013), (CRANK_PUL_R + 0.002, Y_BELT - 0.0105)]
    prof += groove
    prof += [(CRANK_PUL_R + 0.002, Y_BELT + 0.0105), (CRANK_PUL_R + 0.002, Y_BELT + 0.012),
             (0.048, Y_BELT + 0.012), (0.044, Y_BELT + 0.009), (0.022, Y_BELT + 0.009), (0.012, Y_BELT + 0.006)]
    p.append(shift(lathe("crank_pulley", prof, "iron", 48), XC, 0, ZC))
    p.append(shift(lathe("damper_rubber", [(0.050, Y_BELT - 0.0135), (0.053, Y_BELT - 0.0135), (0.053, Y_BELT + 0.011),
                                           (0.050, Y_BELT + 0.011)], "rubber", 48), XC, 0, ZC))
    p.append(cyl("pulley_bolt", (XC, Y_BELT + 0.013, ZC), 0.012, 0.010, "steel", 6))
    return p


def _piston(c):
    cy = CYL_Y[c - 1]
    pz = piston_pin_z(pin_angle(c))
    r = BORE / 2 - 0.0003
    g = r - 0.0009
    prof = [(0.0300, -0.020), (r, -0.020), (r, 0.009), (g, 0.009), (g, 0.0115), (r, 0.0115), (r, 0.0145),
            (g, 0.0145), (g, 0.0170), (r, 0.0170), (r, 0.0200), (g, 0.0200), (g, 0.0225), (r, 0.0225),
            (r, PIN_H), (0.0005, PIN_H), (0.0005, 0.0142), (0.0300, 0.0142)]
    p = [orient(lathe("piston", prof, "alloy", 56), (XC, cy, pz), (0, 0, 1))]
    for z0, z1 in ((0.0092, 0.0113), (0.0147, 0.0168), (0.0202, 0.0223)):
        p.append(orient(lathe("ring", [(g + 0.0001, z0), (r - 0.0001, z0), (r - 0.0001, z1), (g + 0.0001, z1)], "iron", 56),
                        (XC, cy, pz), (0, 0, 1)))
    p.append(cyl("wrist_pin", (XC, cy, pz), 0.0085, 0.058, "steel", 24))
    for s in (-1, 1):
        p.append(box("pin_boss", (XC, cy + s * 0.0215, pz), (0.022, 0.018, 0.022), "alloy", 0.003))
    return p


def _rod(c):
    cy = CYL_Y[c - 1]
    phi = pin_angle(c)
    px, pz = pin_xz(phi)
    sz = piston_pin_z(phi)
    small, big = (XC, sz), (px, pz)
    dx, dz = big[0] - small[0], big[1] - small[1]
    ln = math.hypot(dx, dz)
    ux, uz = dx / ln, dz / ln
    nx, nz = -uz, ux
    st = "steel"
    p = [ring_y("small_end", XC, sz, cy, 0.0089, 0.0130, 0.020, st, 32),
         ring_y("big_end", px, pz, cy, 0.0178, 0.0255, 0.020, st, 40),
         ring_y("bearing_shell", px, pz, cy, 0.0176, 0.0179, 0.018, "brass", 40)]
    a = (small[0] + ux * 0.011, small[1] + uz * 0.011)
    b = (big[0] - ux * 0.024, big[1] - uz * 0.024)
    p.append(seg_box("beam", a, b, cy, 0.018, 0.009, st, extra=0.004))
    for s in (-1, 1):
        fa = (a[0] + nx * s * 0.0055, a[1] + nz * s * 0.0055)
        fb = (b[0] + nx * s * 0.0095, b[1] + nz * s * 0.0095)
        p.append(seg_box("flange", fa, fb, cy, 0.018, 0.003, st, extra=0.004))
    for s in (-1, 1):
        bx, bz = big[0] + nx * s * 0.0212, big[1] + nz * s * 0.0212
        p.append(tube("cap_bolt", [(bx - ux * 0.014, cy, bz - uz * 0.014), (bx + ux * 0.010, cy, bz + uz * 0.010)], 0.0028, st, 8))
        p.append(tube("cap_nut", [(bx + ux * 0.007, cy, bz + uz * 0.007), (bx + ux * 0.0115, cy, bz + uz * 0.0115)], 0.0036, st, 6))
    return p


def _liners():
    p = []
    for cy in CYL_Y:
        prof = [(BORE / 2 + 0.0001, LINER_Z[0]), (0.0372, LINER_Z[0]), (0.0372, LINER_Z[1]), (BORE / 2 + 0.0001, LINER_Z[1])]
        p.append(orient(lathe("liner", [(r, z - LINER_Z[0]) for r, z in prof], "iron", 56), (XC, cy, LINER_Z[0]), (0, 0, 1)))
    return p


def cam_lobe_pts(cam, c, n=72):
    spec = VALVE_SPECS[cam]
    (cx, cz), _, u, _ = valve_frame(cam)
    center = (spec["open"] + spec["close"]) / 2
    nose = rot_xz(u, (cycle_deg(c) - center) / 2)
    dur = (spec["close"] - spec["open"]) / 2
    pts = []
    for k in range(n):
        psi = -180 + 360 * k / n
        r = CAM_BASE_R + (spec["lift"] * math.cos(math.pi * psi / dur) ** 2 if abs(psi) < dur / 2 else 0.0)
        d = rot_xz(nose, psi)
        pts.append((cx + r * d[0], cz + r * d[1]))
    return pts


def _camshaft(cam):
    spec = VALVE_SPECS[cam]
    cx, cz = CAMS[spec["k"]]
    y0 = 0.7165
    p = [cyl("shaft", (cx, (y0 + Y_END) / 2, cz), 0.0115, Y_END - y0, "iron", 24)]
    for yj in JOURNAL_Y:
        p.append(cyl("journal", (cx, yj, cz), 0.0125, 0.014, "steel", 32))
    p.append(gear("cmp_target", cx, cz, 0.022, 4, y0, y0 + 0.004, "steel", 0.006))
    for i, cy in enumerate(CYL_Y):
        lobe = cam_lobe_pts(cam, i + 1)
        for s in (-1, 1):
            yv = cy + s * VALVE_DY
            p.append(prism("lobe", lobe, yv - 0.006, yv + 0.006, "steel"))
    p.append(gear("cam_sprocket", cx, cz, CAM_R, 38, Y_CH - 0.005, Y_CH + 0.005, "steel", 0.0028))
    p.append(shift(lathe("cvvt_phaser", [(0.010, Y_END + 0.0005), (0.040, Y_END + 0.0005), (0.042, Y_END + 0.004),
                                          (0.042, Y_CH - 0.005), (0.010, Y_CH - 0.005)], "iron", 48), cx, 0, cz))
    p.append(shift(lathe("phaser_plate", [(0.008, Y_CH + 0.005), (0.034, Y_CH + 0.005), (0.034, Y_CH + 0.009),
                                           (0.008, Y_CH + 0.009)], "steel", 48), cx, 0, cz))
    p.append(cyl("cam_bolt", (cx, Y_CH + 0.012, cz), 0.009, 0.007, "steel", 6))
    for k in range(4):
        bx, bz = cx + 0.025 * math.cos(k * math.pi / 2 + 0.4), cz + 0.025 * math.sin(k * math.pi / 2 + 0.4)
        p.append(cyl("phaser_bolt", (bx, Y_CH + 0.010, bz), 0.0035, 0.004, "steel", 6))
    return p


SPRING_S = (0.0215, 0.058)


def lobe_lift(cam, c):
    (cx, cz), _, u, _ = valve_frame(cam)
    return max(0.0, max((x - cx) * u[0] + (z - cz) * u[1] for x, z in cam_lobe_pts(cam, c)) - CAM_BASE_R)


def _valves(cam, c):
    spec = VALVE_SPECS[cam]
    (cx, cz), (hx, hz), u, dist = valve_frame(cam)
    lift = lobe_lift(cam, c)
    s_top = dist - CAM_BASE_R - 0.0003
    up = (-u[0], 0.0, -u[1])
    e1 = Vector((0, 1, 0))
    e2 = Vector(up).cross(e1)
    R = spec["head_r"]
    p = []
    for sy in (-1, 1):
        y = CYL_Y[c - 1] + sy * VALVE_DY
        o = Vector((hx + u[0] * lift, y, hz + u[1] * lift))
        prof = [(0.0005, 0.0), (R, 0.0), (R, 0.0012), (R - 0.002, 0.0026), (0.0048, 0.0065), (0.0028, 0.011),
                (0.0028, s_top - 0.003), (0.0005, s_top - 0.003)]
        p.append(along_axis("valve", prof, o, up, "steel", 32))
        p.append(along_axis("bucket", [(0.0118, 0.050), (0.0135, 0.050), (0.0135, s_top), (0.0005, s_top),
                                       (0.0005, s_top - 0.003), (0.0118, s_top - 0.003)], o, up, "steel", 32))
        p.append(along_axis("retainer", [(0.0031, 0.057), (0.0088, 0.0595), (0.0088, 0.0615), (0.0031, 0.0615)], o, up, "steel", 20))
        seat = Vector((hx, y, hz)) + Vector(up) * SPRING_S[0]
        top = o + Vector(up) * SPRING_S[1]
        turns, n = 5.5, 88
        pts = []
        for k in range(n + 1):
            t = k / n
            a = 2 * math.pi * turns * t
            pts.append(seat.lerp(top, t) + 0.0084 * (math.cos(a) * e1 + math.sin(a) * e2))
        p.append(tube("spring", pts, 0.0013, "zinc", 6, caps=True))
    return p


def _valve_static(p):
    for cam in VALVE_SPECS:
        _, (hx, hz), u, _ = valve_frame(cam)
        up = (-u[0], 0.0, -u[1])
        for cy in CYL_Y:
            for sy in (-1, 1):
                o = Vector((hx, cy + sy * VALVE_DY, hz))
                p.append(along_axis("valve_guide", [(0.0031, 0.012), (0.0052, 0.012), (0.0052, 0.0185), (0.0031, 0.0185)],
                                    o, up, "iron", 16))
                p.append(along_axis("spring_seat", [(0.0055, 0.0186), (0.0105, 0.0186), (0.0105, 0.0200), (0.0055, 0.0200)],
                                    o, up, "steel", 24))
                hr = VALVE_SPECS[cam]["head_r"]
                p.append(along_axis("valve_seat", [(hr + 0.0003, -0.0004), (hr + 0.0018, -0.0004), (hr + 0.0018, 0.0016),
                                                   (hr + 0.0003, 0.0016)], o, up, "iron", 32))


def _cam_bearings(p):
    for cx, cz in CAMS:
        for yj in JOURNAL_Y:
            p.append(ring_y("cam_bearing", cx, cz, yj, 0.0128, 0.0200, 0.013, "cast_aluminium", 32))
            p.append(box("cam_pedestal", (cx, yj, (0.590 + cz - 0.017) / 2), (0.028, 0.013, cz - 0.017 - 0.590), "cast_aluminium", 0.002))
            p.append(box("cam_cap", (cx, yj, cz + 0.0245), (0.044, 0.013, 0.009), "cast_aluminium", 0.002))
            for s in (-1, 1):
                p.append(cyl("cap_bolt", (cx + s * 0.017, yj, cz + 0.031), 0.0035, 0.005, "steel", 6, axis="Z"))


OIL_X = (-0.117, 0.008)
OIL_Y = (0.716, 1.065)
PAN_INSET = 0.003


def pan_rects():
    sd = IF["sump_deep"]
    lo_z, hi_z = sd["z_bottom"], 0.272
    ya, yb = sd["y"]
    return lo_z, hi_z, [(hi_z, -0.120, PAN_REAR - 0.006, 0.712, 1.068), (hi_z - 0.012, -0.116, PAN_REAR - 0.008, 0.716, 1.064),
                        (lo_z + 0.012, -0.100, PAN_REAR - 0.026, ya - 0.007, yb + 0.007), (lo_z, -0.092, PAN_REAR - 0.034, ya, yb)]


def oil_loops():
    lo_z, hi_z, rects = pan_rects()
    d = PAN_INSET
    low = [(z if z > lo_z else lo_z + d, xa + d, xb - d, y0 + d, y1 - d) for z, xa, xb, y0, y1 in reversed(rects[1:])]
    top = (hi_z, OIL_X[0], OIL_X[1], OIL_Y[0], OIL_Y[1])
    loops = low + [top]
    vol = 0.0
    for a, b in zip(loops, loops[1:]):
        aa = (a[2] - a[1]) * (a[4] - a[3])
        ab = (b[2] - b[1]) * (b[4] - b[3])
        vol += (b[0] - a[0]) * (aa + ab + math.sqrt(aa * ab)) / 3
    area = (OIL_X[1] - OIL_X[0]) * (OIL_Y[1] - OIL_Y[0])
    h = hi_z + (OIL_PAN_L / 1000.0 - vol) / area
    return loops + [(h, OIL_X[0], OIL_X[1], OIL_Y[0], OIL_Y[1])], h


def _oil_level():
    loops, h = oil_loops()
    bm = bmesh.new()
    vl = [[bm.verts.new((XC + xx, yy, z)) for xx, yy in ((xa, y0), (xb, y0), (xb, y1), (xa, y1))]
          for z, xa, xb, y0, y1 in loops]
    for a, b in zip(vl, vl[1:]):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(vl[0])))
    bm.faces.new(vl[-1])
    return [_to_obj("oil", bm, oil_ghost())]


def _oil_pickup():
    sx, sy, sz = XC - 0.052, 0.893, 0.227
    yf = Y_END - 0.0065
    route = [(XC - 0.016, yf, 0.293), (XC - 0.018, yf - 0.016, 0.290), (XC - 0.034, 1.010, 0.275),
             (XC - 0.050, 0.945, 0.252), (sx, 0.915, sz + 0.012), (sx, sy + 0.010, sz + 0.006)]
    p = [tube("pickup_tube", curve(route, 8), 0.0075, "steel", 16)]
    p.append(cyl("pickup_flange", (XC - 0.016, yf - 0.002, 0.293), 0.012, 0.004, "steel", 24))
    p.append(box("strainer_body", (sx, sy, sz), (0.056, 0.090, 0.010), "steel", 0.004))
    p.append(box("strainer_mesh", (sx, sy, sz - 0.0055), (0.050, 0.082, 0.0015), M_("mesh_dark", (0.12, 0.12, 0.13), 0.6, 0.6), 0.0005))
    p.append(cyl("strainer_neck", (sx, sy + 0.010, sz + 0.007), 0.0095, 0.006, "steel", 20, axis="Z"))
    return p


def gallery_paths():
    gx, gz = XC - 0.106, 0.418
    y0, y1 = 0.725, 1.062
    fb = IF["oil_filter"]["base"]
    paths = {
        "pump_to_filter": ([(XC - 0.045, 1.083, 0.345), (XC - 0.090, 1.074, 0.372), (XC - 0.113, 1.050, 0.386),
                            (XC - 0.113, 0.940, 0.386), (XC - 0.113, 0.914, 0.386), (fb[0] + 0.004, 0.914, 0.386)], GAL_R),
        "filter_to_gallery": ([(fb[0] + 0.004, 0.900, fb[2] + 0.006), (gx - 0.002, 0.900, gz - 0.004), (gx, 0.900, gz)], GAL_R),
        "main_gallery": ([(gx, y0, gz), (gx, y1, gz)], GAL_R + 0.001),
        "riser_to_head": ([(gx, y1, gz), (XC - 0.090, y1, 0.446), (XC - 0.084, y1, 0.480), (XC - 0.084, y1, 0.630)], GAL_R),
        "head_crossover": ([(XC - 0.084, y1, 0.630), (XC + 0.086, y1, 0.630)], GAL_R),
        "head_gallery_intake": ([(XC - 0.086, y1, 0.630), (XC - 0.086, y0, 0.630)], GAL_R),
        "head_gallery_exhaust": ([(XC + 0.086, y1, 0.630), (XC + 0.086, y0, 0.630)], GAL_R),
    }
    d = math.hypot(gx - XC, gz - ZC)
    ex, ez = XC + (gx - XC) * 0.026 / d, ZC + (gz - ZC) * 0.026 / d
    for k, yj in enumerate(JOURNAL_Y):
        paths[f"main_feed_{k + 1}"] = ([(gx, yj, gz), (ex, yj, ez)], GAL_R)
        for cam, (cx, cz) in zip(("intake", "exhaust"), CAMS):
            hx = XC - 0.086 if cam == "intake" else XC + 0.086
            dd = math.hypot(hx - cx, 0.630 - cz)
            paths[f"cam_feed_{cam}_{k + 1}"] = ([(hx, yj, 0.630), (cx + (hx - cx) * 0.0215 / dd, yj, cz + (0.630 - cz) * 0.0215 / dd)], GAL_R * 0.8)
    yr = 0.716
    paths["return_front"] = ([(XC - 0.082, yr, 0.590), (XC - 0.082, yr, 0.475), (XC - 0.104, yr, 0.432), (XC - 0.106, yr, 0.330)], RET_R)
    paths["return_rear"] = ([(XC + 0.082, yr, 0.590), (XC + 0.082, yr, 0.475), (XC + 0.104, yr, 0.432), (XC + 0.104, yr, 0.362)], RET_R)
    return paths


def _oil_galleries():
    p = []
    oil = oil_mat()
    ret = M_("oil_return", (0.85, 0.55, 0.10), 0.0, 0.35)
    for name, (pts, r) in gallery_paths().items():
        p.append(tube(name, pts if len(pts) < 3 else curve(pts, 6), r, ret if name.startswith("return") else oil, 10))
    for name in ("return_front", "return_rear"):
        q = gallery_paths()[name][0][-1]
        for k in range(2):
            p.append(sphere("drip", (q[0], q[1], q[2] - 0.010 - 0.009 * k), 0.0028 - 0.0005 * k, ret, 10))
    return p


def props(o, **kw):
    for key, v in kw.items():
        o[key] = list(v) if isinstance(v, tuple) else v
    return o


def _interior():
    out = []
    crank = part("engine.crankshaft", _crankshaft(), "Cigüeñal con volante y polea")
    out.append(props(crank, axis_origin=(XC, Y_GB, ZC), axis_dir=CRANK_AXIS_DIR, model_crank_deg=CRANK_DEG,
                     firing_order="1-3-4-2"))
    for c in range(1, 5):
        common = dict(cylinder=c, crank_phase_deg=TDC_DEG[c], stroke=STROKE, rod_length=ROD_L, cylinder_axis_dir=(0.0, 0.0, 1.0),
                      crank_axis_origin=(XC, CYL_Y[c - 1], ZC), crank_axis_dir=CRANK_AXIS_DIR, model_crank_deg=CRANK_DEG)
        out.append(props(part(f"engine.piston_{c}", _piston(c), f"Pistón {c}"), **common))
        out.append(props(part(f"engine.connecting_rod_{c}", _rod(c), f"Biela {c}"), **common))
    for cam, nombre in (("intake", "admisión"), ("exhaust", "escape")):
        cx, cz = CAMS[VALVE_SPECS[cam]["k"]]
        out.append(props(part(f"engine.camshaft_{cam}", _camshaft(cam), f"Árbol de levas de {nombre}"),
                         axis_origin=(cx, Y_GB, cz), axis_dir=CRANK_AXIS_DIR, ratio=0.5, cam=cam, model_crank_deg=CRANK_DEG))
    for cam, nombre in (("intake", "admisión"), ("exhaust", "escape")):
        spec = VALVE_SPECS[cam]
        _, _, u, _ = valve_frame(cam)
        for c in range(1, 5):
            o = part(f"engine.valves_{cam}_{c}", _valves(cam, c), f"Válvulas de {nombre} del cilindro {c} (x2, con resorte y taqué)")
            out.append(props(o, cylinder=c, cam=cam, lift=spec["lift"], open_deg=spec["open"], close_deg=spec["close"],
                             crank_phase_deg=TDC_DEG[c], valve_axis_dir=(u[0], 0.0, u[1]), model_crank_deg=CRANK_DEG,
                             model_lift=round(lobe_lift(cam, c), 5)))
    out.append(part("engine.cylinder_liners", _liners(), "Camisas de cilindro (x4)"))
    out.append(part("lubrication.oil_pickup", _oil_pickup(), "Chupador de aceite con colador"))
    out.append(part("lubrication.oil_galleries", _oil_galleries(), "Galerías y retornos de aceite"))
    _, h = oil_loops()
    out.append(props(part("lubrication.oil_level", _oil_level(), "Nivel de aceite en el cárter (motor detenido)"),
                     volume_l=OIL_L, pan_volume_l=OIL_PAN_L, surface_z=round(h, 4)))
    return out


def build():
    return [
        part("engine.block", _block(), "Bloque y culata (Kappa 1.25 MPI, G4LA)"),
        part("engine.valve_cover", _valve_cover(), "Tapa de válvulas"),
        part("engine.timing_chain", _timing_chain(), "Cadena de distribución"),
        part("engine.cvvt_oil_control_valves", _ocv(), "Válvulas de control de aceite CVVT (admisión/escape)"),
        part("engine.drive_belt", _drive_belt(), "Correa de accesorios"),
        part("engine.mounts", _mounts(), "Soportes de motor"),
        part("engine.oil_filler_cap", _filler_cap(), "Tapa de llenado de aceite"),
        part("engine.oil_dipstick", _dipstick(), "Varilla de nivel de aceite"),
        part("lubrication.oil_filter", _oil_filter(), "Filtro de aceite"),
        part("lubrication.oil_pan", _oil_pan(), "Cárter de aceite"),
        part("lubrication.drain_plug", _drain_plug(), "Tapón de drenaje del cárter"),
        part("lubrication.oil_pump", _oil_pump(), "Bomba de aceite"),
        part("lubrication.oil_pressure_switch", _pressure_switch(), "Interruptor de presión de aceite"),
        part("ignition.coils", _coils(), "Bobinas de encendido (x4)"),
        part("ignition.spark_plugs", _spark_plugs(), "Bujías (x4)"),
        part("ignition.condenser", _condenser(), "Condensador antiparásito"),
    ] + _interior()
