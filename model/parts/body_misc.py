import math
import bmesh
import numpy as np
from mathutils import Vector
from lib.geo import box, cyl, tube, curve, sphere, part, mat, mirror_y, _to_obj
from parts import body_v2 as BV
import layout

CY = layout.W / 2
YAX = Vector((0, 1, 0))

GEO = {
    "front_hinge_x": BV.FRONT_DOOR[0][0] - 0.016,
    "rear_hinge_x": BV.REAR_DOOR[0][0] + 0.002,
    "front_latch": (BV.FRONT_DOOR[17][0] - 0.025, BV.HANDLES[0][1] + 0.015),
    "rear_latch": (float(np.interp(BV.HANDLES[1][1] - 0.02, [BV.REAR_DOOR[13][1], BV.REAR_DOOR[12][1]],
                                   [BV.REAR_DOOR[13][0], BV.REAR_DOOR[12][0]])) - 0.035, BV.HANDLES[1][1] - 0.02),
    "key": (BV.HANDLES[0][0] - 0.10, BV.HANDLES[0][1]),
    "b_pillar": (BV.B_PILLAR[0][0] + BV.B_PILLAR[1][0]) / 2,
    "rear_dx": BV.REAR_AXLE_X - 2.925,
    "gate_hinge_x": 3.165,
    "gate_latch_z": BV.HATCH_YZ[0][1] + 0.015,
    "hood_rear_x": 0.845,
    "hood_hinge_y": 0.178,
}

WIPERS = {"d": {"pivot_y": 0.245, "blade": 0.55, "y0": 0.375, "u": 0.055},
          "p": {"pivot_y": 0.880, "blade": 0.40, "y0": 0.985, "u": 0.035}}
REAR_WIPER = {"blade": 0.30, "arm": 0.235, "u_pivot": 0.045, "u_blade": 0.052}


def V(p):
    return Vector(tuple(float(c) for c in p))


def side_y(x, z, inset, right):
    return float(BV.side_points([(x, z)], left=not right, offset=-inset)[0][1])


def top_z(x, y):
    return float(BV.project(np.array([(x, y, 1.70)]), (0, 0, -1), span=1.2)[0][2])


def top_pt(x, y, off=0.0):
    return V(BV.top_points([(x, y)], offset=off)[0])


def surf_along(p, d, span=0.2):
    return V(BV.project(np.array([tuple(p)]), tuple(d), span=span)[0])


def sdf(p):
    return float(BV.sdf(np.atleast_2d(np.asarray(tuple(p), dtype=float)))[0])


def nrm(p):
    return V(BV.normal(np.array([tuple(p)]))[0])


_WS = None


def ws_edge_x(y):
    global _WS
    if _WS is None:
        Q, _ = BV.windshield_outline()
        lo = Q[(Q[:, 2] < 1.03) & (Q[:, 1] > 0.15) & (Q[:, 1] < layout.W - 0.15)]
        lo = lo[np.argsort(lo[:, 1])]
        _WS = (lo[:, 1], lo[:, 0])
    return float(np.interp(y, *_WS))


def glass_pt(y, u):
    x = ws_edge_x(y) + u * 0.88
    return V((x, y, top_z(x, y)))


def _m(name, color, metallic=0.0, rough=0.5):
    return mat(name, color, metallic, rough)


def webbing():
    return _m("belt_webbing", (0.07, 0.07, 0.075), 0.0, 0.9)


def red():
    return _m("buckle_red", (0.75, 0.05, 0.04), 0.0, 0.4)


def blue_cap():
    return _m("washer_cap_blue", (0.05, 0.25, 0.75), 0.0, 0.4)


def tank_white():
    return _m("washer_tank", (0.88, 0.88, 0.84), 0.0, 0.35)


def ribbon(name, points, width, thick, normal_hint, material):
    pts = [Vector(p) for p in points]
    hint = Vector(normal_hint).normalized()
    n = len(pts)
    bm = bmesh.new()
    rings = []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        nr = (hint - t * hint.dot(t)).normalized()
        w = t.cross(nr)
        p = pts[i]
        rings.append([bm.verts.new(p + w * sw * width / 2 + nr * sn * thick / 2)
                      for sw, sn in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(n - 1):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _to_obj(name, bm, material)


def _blade(y0, length, u):
    out = []
    ym = y0 + length / 2
    out.append(box("lip", (u, ym, 0.003), (0.003, length, 0.006), "rubber", 0.0008))
    out.append(box("rubber", (u, ym, 0.009), (0.009, length, 0.007), "rubber", 0.002))
    out.append(box("spine", (u, ym, 0.0135), (0.011, length - 0.008, 0.002), "steel", 0.0005))
    claws = [y0 + 0.02, y0 + length * 0.27, y0 + length * 0.48, y0 + length * 0.52, y0 + length * 0.73, y0 + length - 0.02]
    for yc in claws:
        out.append(box("claw", (u, yc, 0.016), (0.013, 0.014, 0.008), "paint_black", 0.002))
    q = length / 4

    def yoke(ya, yb, top, r):
        mid = (ya + yb) / 2
        pts = [(u, ya, 0.018), (u, (ya + mid) / 2, top * 0.8), (u, mid, top), (u, (mid + yb) / 2, top * 0.8), (u, yb, 0.018)]
        return tube("yoke", curve(pts, 4), r, "paint_black", segs=6)

    out.append(yoke(claws[1], claws[4], 0.034, 0.0045))
    out.append(yoke(claws[0], claws[2], 0.026, 0.0038))
    out.append(yoke(claws[3], claws[5], 0.026, 0.0038))
    out.append(box("adapter", (u, ym, 0.037), (0.016, 0.034, 0.010), "paint_black", 0.003))
    return out


def _arm(pv, yb, u_blade):
    pu, py, ph = pv
    out = []
    out.append(cyl("shaft", (pu, py, ph - 0.02), 0.008, 0.05, "steel", verts=12, axis="Z"))
    out.append(cyl("head", (pu, py, ph + 0.012), 0.019, 0.026, "paint_black", verts=20, axis="Z"))
    out.append(cyl("cap", (pu, py, ph + 0.027), 0.016, 0.006, "plastic_black", verts=20, axis="Z"))
    a = Vector((pu, py, ph + 0.022))
    e = Vector((u_blade, yb - 0.004, 0.045))
    d = (e - a).normalized()
    hb = a + d * 0.045
    out.append(box("hinge", (0, 0, 0), (0.026, 0.07, 0.020), "paint_black", 0.004))
    _orient(out[-1], hb, d)
    a = a + d * 0.075 + Vector((0, 0, 0.004))
    m = a + (e - a) * 0.6
    out.append(tube("channel", [tuple(a), tuple(a + (e - a) * 0.3), tuple(m)], [0.0095, 0.008, 0.0065], "paint_black", segs=8))
    out.append(tube("rod", [tuple(m), tuple(e)], 0.0042, "paint_black", segs=8))
    hook = [(u_blade, yb - 0.006, 0.045), (u_blade, yb + 0.012, 0.044), (u_blade, yb + 0.016, 0.037), (u_blade, yb + 0.010, 0.033)]
    out.append(tube("hook", curve(hook, 3), 0.0035, "paint_black", segs=8))
    sp = a + (e - a) * 0.22 + Vector((0, 0, 0.008))
    out.append(box("spring", (0, 0, 0), (0.008, 0.07, 0.006), "steel", 0))
    _orient(out[-1], sp, d)
    return out


def _orient(o, c, d):
    d = Vector(d).normalized()
    ex = Vector((d.y, -d.x, 0)).normalized() if abs(d.z) < 0.99 else Vector((1, 0, 0))
    ez = ex.cross(d)
    for v in o.data.vertices:
        p = v.co.copy()
        v.co = c + ex * p.x + d * p.y + ez * p.z
    return o


def xform(objs, origin, ex, ey, ez):
    for o in objs:
        for v in o.data.vertices:
            c = v.co.copy()
            v.co = origin + ex * c.x + ey * c.y + ez * c.z
    return objs


def local(frame, p):
    O, t, ey, n = frame
    d = V(p) - O
    return (d.dot(t), d.dot(ey), d.dot(n))


def gp(frame, u, y, h):
    O, t, ey, n = frame
    return O + t * u + ey * y + n * h


def place(pieces, frame):
    O, t, ey, n = frame
    return xform(pieces, O, t, ey, n)


def ws_frame(y0, y1, u):
    A, B = glass_pt(y0, u), glass_pt(y1, u)
    ey = (B - A).normalized()
    n = nrm((A + B) / 2)
    n = (n - ey * n.dot(ey)).normalized()
    t = ey.cross(n)
    lift = max(0.0, max(-sdf(A + (B - A) * k / 10) for k in range(11)))
    O = A - t * u - ey * y0 + n * (lift + 0.001)
    return O, t, ey, n


def wiper_pivot(key):
    y = WIPERS[key]["pivot_y"]
    x = max(ws_edge_x(y) - 0.022, GEO["hood_rear_x"] + 0.017)
    return top_pt(x, y)


def wiper_frame(key):
    w = WIPERS[key]
    return ws_frame(w["y0"], w["y0"] + w["blade"], w["u"])


def front_wiper(key):
    w = WIPERS[key]
    fr = wiper_frame(key)
    pv = local(fr, wiper_pivot(key))
    yb = w["y0"] + w["blade"] / 2
    return place(_blade(w["y0"], w["blade"], w["u"]) + _arm(pv, yb, w["u"]), fr)


def rg_frame(u):
    A = surf_along((3.30, CY, 0.99), (1, 0, 0), 0.4)
    U = surf_along((3.25, CY, 1.15), (1, 0, 0), 0.4)
    t = (U - A).normalized()
    ey = -YAX
    n = t.cross(ey)
    G = A + t * u
    S = surf_along(G, n, 0.08)
    O = A + n * (S - G).dot(n)
    edge = BV.rear_glass_outline()[0]
    zb = float(edge[np.abs(edge[:, 1] - CY) < 0.1][:, 2].min())
    return O + t * ((zb - O.z) / t.z), t, ey, n


def rear_wiper():
    w = REAR_WIPER
    up, ub = w["u_pivot"], w["u_blade"]
    yb = w["arm"]
    pieces = _blade(yb - w["blade"] / 2, w["blade"], ub) + _arm((up, 0.0, 0.0), yb, ub)
    pieces += [
        cyl("grommet", (up, 0.0, -0.002), 0.017, 0.006, "rubber", verts=16, axis="Z"),
        cyl("gear", (up, 0.0, -0.05), 0.034, 0.026, "cast_aluminium", verts=24, axis="Z"),
        cyl("motor", (up - 0.012, 0.062, -0.052), 0.022, 0.08, "steel", verts=20, axis="Y"),
        cyl("motor_end", (up - 0.012, 0.107, -0.052), 0.018, 0.012, "plastic_black", verts=16, axis="Y"),
        box("plug", (up + 0.032, 0.012, -0.052), (0.03, 0.025, 0.02), "plastic_black", 0.003),
        box("bracket", (up - 0.012, -0.03, -0.068), (0.05, 0.10, 0.004), "zinc", 0.001),
        cyl("nozzle", (up + 0.032, -0.022, 0.004), 0.006, 0.010, "plastic_black", verts=10, axis="Z"),
    ]
    for o in pieces:
        mirror_y(o)
    return place(pieces, rg_frame(0.0))


def wiper_linkage():
    pieces = []
    pv = {k: wiper_pivot(k) for k in WIPERS}
    zl = min(p.z for p in pv.values()) - 0.075
    for k, p in pv.items():
        pieces.append(cyl("housing", (p.x, p.y, p.z - 0.042), 0.016, 0.045, "cast_aluminium", verts=16, axis="Z"))
        pieces.append(cyl("boss", (p.x, p.y, p.z - 0.062), 0.020, 0.014, "cast_aluminium", verts=16, axis="Z"))
        pieces.append(cyl("grommet", (p.x, p.y, p.z - 0.004), 0.022, 0.006, "rubber", verts=16, axis="Z"))
    pd, pp = pv["d"], pv["p"]
    yl, yr = 0.11, pp.y + 0.13
    xm = (pd.x + pp.x) / 2 + 0.012
    gc = Vector((xm + 0.02, 0.58, zl - 0.012))
    ends = {"l": Vector((ws_edge_x(yl) - 0.035, yl, zl + 0.008)), "r": Vector((ws_edge_x(yr) - 0.03, yr, zl + 0.008))}
    fpts = [ends["l"], Vector((pd.x + 0.008, pd.y, pd.z - 0.064)), Vector((gc.x - 0.01, gc.y, zl + 0.012)),
            Vector((pp.x + 0.008, pp.y, pp.z - 0.064)), ends["r"]]
    pieces.append(tube("frame", curve(fpts, 4), 0.011, "steel", segs=10))
    for k, e in ends.items():
        pieces.append(cyl("bush", tuple(e), 0.018, 0.022, "rubber", verts=16, axis="Y"))
        pieces.append(box("tab", tuple(e + Vector((0, 0.02 if k == "l" else -0.02, 0.022))), (0.05, 0.012, 0.035), "steel", 0.002))
    pieces += [
        cyl("gearbox", tuple(gc), 0.045, 0.034, "cast_aluminium", verts=28, axis="Z"),
        cyl("gear_cover", tuple(gc + Vector((0, 0, -0.021))), 0.040, 0.010, "plastic_black", verts=28, axis="Z"),
        cyl("motor", (gc.x + 0.028, gc.y - 0.095, gc.z - 0.004), 0.033, 0.12, "paint_black", verts=24, axis="Y"),
        cyl("motor_cap", (gc.x + 0.028, gc.y - 0.160, gc.z - 0.004), 0.027, 0.014, "steel", verts=20, axis="Y"),
        box("connector", (gc.x + 0.062, gc.y - 0.07, gc.z - 0.004), (0.022, 0.035, 0.026), "plastic_black", 0.003),
        cyl("output", tuple(gc + Vector((0, 0, 0.024))), 0.010, 0.016, "steel", verts=12, axis="Z"),
    ]
    zc = gc.z + 0.032
    crank_end = Vector((gc.x - 0.044, gc.y + 0.022, zc))
    pieces.append(tube("crank", [(gc.x, gc.y, zc), tuple(crank_end)], 0.008, "steel", segs=8))
    pieces.append(sphere("crank_ball", tuple(crank_end), 0.009, "steel", 10))
    for k, side in (("d", -1), ("p", 1)):
        p = pv[k]
        zk = p.z - 0.082
        l0 = Vector((p.x, p.y, zk))
        lever_end = Vector((p.x - 0.045, p.y + 0.02 * side, zk))
        pieces.append(tube("lever", [tuple(l0), tuple(lever_end)], 0.007, "steel", segs=8))
        pieces.append(sphere("ball", tuple(lever_end), 0.009, "steel", 10))
        pieces.append(tube("link", [tuple(crank_end), tuple(lever_end)], 0.0055, "steel", segs=8))
        d = (lever_end - crank_end).normalized() * 0.012
        pieces.append(sphere("socket", tuple(crank_end + d), 0.011, "plastic_black", 10))
        pieces.append(sphere("socket", tuple(lever_end - d), 0.011, "plastic_black", 10))
    return pieces


def washer_reservoir():
    p = []
    T = tank_white()
    rad_lo, rad_hi = layout.bounds("cooling.radiator")
    x0, x1 = rad_lo[0] - 0.06, layout.FRONT_AXLE_X - 0.30
    y0, y1 = rad_hi[1] + 0.155, layout.WHEEL_Y_RIGHT - 0.09
    z0, z1 = layout.TIRE_R + 0.03, rad_hi[2] - 0.08
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    p.append(box("tank", (cx, cy, cz + 0.02), (sx, sy, sz - 0.04), T, 0.03))
    p.append(box("sump", (cx - 0.02, cy, z0 + 0.03), (sx - 0.07, sy - 0.04, 0.06), T, 0.015))
    for z in (z0 + 0.10, z0 + 0.19):
        p.append(box("rib", (cx, cy, z), (sx + 0.006, sy + 0.006, 0.010), T, 0.004))
    nx, ny = x1 - 0.015, cy + 0.02
    zc = layout.hood_z(nx) - 0.045
    p.append(box("shoulder", (nx - 0.02, ny, z1 + 0.01), (0.08, 0.07, 0.04), T, 0.015))
    p.append(tube("neck", curve([(nx - 0.02, ny, z1 + 0.02), (nx - 0.012, ny, z1 + 0.07), (nx - 0.002, ny, zc - 0.08),
                                 (nx, ny, zc - 0.012)], 3), 0.017, T, segs=16))
    p.append(cyl("neck_ring", (nx, ny, zc - 0.012), 0.021, 0.010, T, verts=20, axis="Z"))
    p.append(cyl("cap", (nx, ny, zc), 0.026, 0.022, blue_cap(), verts=24, axis="Z"))
    for k in range(8):
        a = k * math.pi / 4
        p.append(box("grip", (nx + 0.026 * math.cos(a), ny + 0.026 * math.sin(a), zc), (0.005, 0.005, 0.020), blue_cap(), 0))
    p.append(cyl("cap_top", (nx, ny, zc + 0.012), 0.018, 0.004, "plastic_black", verts=20, axis="Z"))
    pumps = []
    for k, py in enumerate((y0 + 0.04, y0 + 0.085)):
        px = x0 - 0.016
        pumps.append((px, py))
        p.append(cyl("pump", (px, py, z0 + 0.06), 0.016, 0.080, "plastic_black", verts=16, axis="Z"))
        p.append(box("pump_plug", (px - 0.012, py, z0 + 0.11), (0.024, 0.022, 0.026), "plastic_black", 0.003))
        p.append(cyl("grommet", (px + 0.010, py, z0 + 0.05), 0.020, 0.010, "rubber", verts=16, axis="X"))
        p.append(tube("outlet", [(px, py, z0 + 0.021), (px - 0.02, py, z0 + 0.016)], 0.005, "plastic_black", segs=8))
    yn = (0.60, 1.03)
    nz = [top_pt(GEO["hood_rear_x"] + 0.012, y) for y in yn]
    tower = layout.mirror(layout.INTERFACES["front_strut_top_left"])
    rt = layout.INTERFACES["front_strut_tower_r"]
    yh = tower[1] - rt - 0.016
    zh = tower[2] + 0.035
    px, py = pumps[0]
    hose = [(px - 0.022, py, z0 + 0.016), (px - 0.03, py - 0.004, z0 + 0.10), (px - 0.03, py - 0.01, z1 - 0.02),
            (x0 + 0.03, y0 + 0.01, z1 + 0.012), (x1 - 0.04, y0 + 0.012, z1 + 0.014), (x1 + 0.03, yh, z1 + 0.11),
            (tower[0] - 0.08, yh, zh), (tower[0] + 0.06, yh, zh), (nz[1].x - 0.01, nz[1].y + 0.06, nz[1].z - 0.06),
            (nz[1].x, nz[1].y, nz[1].z - 0.025)]
    p.append(tube("hose", curve(hose, 5), 0.004, "hose", segs=8))
    p.append(tube("hose_cross", curve([(nz[1].x + 0.004, nz[1].y - 0.01, nz[1].z - 0.03),
                                       (nz[1].x + 0.006, (yn[0] + yn[1]) / 2, nz[1].z - 0.035),
                                       (nz[0].x + 0.004, nz[0].y + 0.01, nz[0].z - 0.03)], 4), 0.0035, "hose", segs=8))
    for c in nz:
        p.append(box("nozzle", (c.x, c.y, c.z + 0.002), (0.018, 0.014, 0.012), "plastic_black", 0.004))
        p.append(cyl("nozzle_stem", (c.x, c.y, c.z - 0.012), 0.005, 0.024, "plastic_black", verts=10, axis="Z"))
    px2, py2 = pumps[1]
    p.append(tube("rear_hose", curve([(px2 - 0.022, py2, z0 + 0.016), (px2 - 0.03, py2 + 0.01, z0 - 0.01),
                                      (x0 + 0.02, y1 - 0.02, z0 - 0.02), (x1, y1 - 0.02, z0 - 0.02),
                                      (x1 + 0.03, y1 - 0.03, z0 - 0.02)], 4), 0.004, "hose", segs=8))
    p.append(tube("wire", curve([(x0 - 0.04, y0 + 0.06, z0 + 0.11), (x0 - 0.03, y0 + 0.06, z0 + 0.20),
                                 (x0 - 0.02, y0 + 0.08, z1 - 0.02)], 4), 0.003, "wire_loom", segs=6))
    for pos, dy in (((x1 - 0.05, y1 + 0.003, z1 - 0.06), 0.004), ((x0 + 0.05, y1 + 0.003, z0 + 0.10), 0.004)):
        p.append(box("tab", pos, (0.03, 0.006, 0.03), T, 0))
        p.append(cyl("bolt", (pos[0], pos[1] + dy, pos[2]), 0.007, 0.006, "zinc", verts=6, axis="Y"))
    return p


def glass_dark():
    return _m("sunroof_glass", (0.04, 0.06, 0.07), 0.0, 0.05)


def _roof_path(xy, off):
    return [V(q) for q in BV.top_points(xy, offset=off)]


def _shell_panel(name, outline_xy, off_top, off_bot, material, scales=(1.0, 0.82, 0.6, 0.36, 0.12)):
    P = np.asarray(outline_xy, dtype=float)
    c = P.mean(0)
    rings = [c + (P - c) * k for k in scales]
    bm = bmesh.new()
    tops, bots = [], []
    for r in rings:
        tops.append([bm.verts.new(tuple(q)) for q in BV.top_points(r, offset=off_top)])
        bots.append([bm.verts.new(tuple(q)) for q in BV.top_points(r, offset=off_bot)])
    ct = bm.verts.new(tuple(BV.top_points([c], offset=off_top)[0]))
    cb = bm.verts.new(tuple(BV.top_points([c], offset=off_bot)[0]))
    n = len(P)
    for i in range(len(rings) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((tops[i][k], tops[i][k2], tops[i + 1][k2], tops[i + 1][k]))
            bm.faces.new((bots[i][k], bots[i + 1][k], bots[i + 1][k2], bots[i][k2]))
    for k in range(n):
        k2 = (k + 1) % n
        bm.faces.new((tops[-1][k], tops[-1][k2], ct))
        bm.faces.new((bots[-1][k2], bots[-1][k], cb))
        bm.faces.new((tops[0][k2], tops[0][k], bots[0][k], bots[0][k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _to_obj(name, bm, material)


def sunroof_box():
    sr = np.array([(x, y) for x, y, z in BV.SUNROOF])
    xg0, xg1 = sr[:, 0].min(), sr[:, 0].max()
    yg0, yg1 = sr[:, 1].min(), sr[:, 1].max()
    lg = xg1 - xg0
    return {"x": (xg0 - 0.05, xg1 + lg + 0.03), "y": (yg0 - 0.035, yg1 + 0.035), "rail_y": (yg0 - 0.022, yg1 + 0.022),
            "glass": (xg0, xg1, yg0, yg1)}


def sunroof():
    p = []
    G = glass_dark()
    S = sunroof_box()
    (xf, xr), (ya, yb) = S["x"], S["y"]
    out = BV.sunroof_outline()
    oxy = out[:, :2]
    p.append(_shell_panel("glass", oxy, -0.003, -0.008, G))
    c = oxy.mean(0)
    seal = BV.top_points(c + (oxy - c) * 1.012, offset=-0.007)
    p.append(tube("seal", [V(q) for q in np.vstack([seal, seal[:1]])], 0.0045, "rubber", segs=6, caps=False))
    flange = BV.top_points(c + (oxy - c) * np.array([1.06, 1.035]), offset=-0.016)
    p.append(ribbon("flange", [V(q) for q in np.vstack([flange, flange[:2]])], 0.03, 0.003, (0, 0, 1), "paint_black"))
    yy = np.linspace(S["glass"][2] + 0.04, S["glass"][3] - 0.04, 16)
    p.append(ribbon("deflector", _roof_path([(xf + 0.03, y) for y in yy], -0.02), 0.022, 0.004, (0, 0, 1), "plastic_black"))
    yy = np.linspace(ya, yb, 18)
    for xm, w in ((xf, 0.05), (xr, 0.05)):
        p.append(ribbon("cross", _roof_path([(xm, y) for y in yy], -0.03), w, 0.010, (0, 0, 1), "zinc"))
    xx = np.linspace(xf - 0.02, xr + 0.02, 22)
    for yr, s in zip(S["rail_y"], (-1, 1)):
        p.append(ribbon("rail", _roof_path([(x, yr) for x in xx], -0.028), 0.03, 0.014, (0, 0, 1), "aluminium"))
        p.append(ribbon("rail_lip", _roof_path([(x, yr - s * 0.015) for x in xx], -0.02), 0.004, 0.012, (0, 0, 1), "aluminium"))
        p.append(tube("cable_tube", _roof_path([(x, yr + s * 0.022) for x in xx], -0.03), 0.004, "plastic_black", segs=8))
        for xg in (S["glass"][0] + 0.03, S["glass"][1] - 0.03):
            q = top_pt(xg, yr - s * 0.008, -0.02)
            p.append(box("slider", tuple(q), (0.05, 0.016, 0.014), "plastic_black", 0.003))
    mc = top_pt(xf, CY + 0.20, -0.06)
    p.append(box("gear_housing", tuple(mc), (0.055, 0.06, 0.026), "plastic_black", 0.006))
    p.append(cyl("motor", (mc.x - 0.005, mc.y + 0.062, mc.z), 0.018, 0.07, "steel", verts=20, axis="Y"))
    p.append(cyl("motor_end", (mc.x - 0.005, mc.y + 0.102, mc.z), 0.015, 0.012, "plastic_black", verts=16, axis="Y"))
    p.append(box("connector", (mc.x + 0.032, mc.y + 0.02, mc.z), (0.012, 0.025, 0.018), "plastic_black", 0.002))
    for yr, s in zip(S["rail_y"], (-1, 1)):
        e = top_pt(xf - 0.02, yr + s * 0.022, -0.03)
        pts = [mc + Vector((0.0, s * 0.03, 0.004)), top_pt(xf - 0.01, (mc.y + yr) / 2, -0.045), e]
        p.append(tube("drive_cable", curve(pts, 6), 0.0035, "plastic_black", segs=8))
    p += sunroof_drains()
    return p


def sunroof_drains():
    S = sunroof_box()
    (xf, xr), _ = S["x"], S["y"]
    front = [(1.62, 1.385), (1.50, 1.315), (1.38, 1.24), (1.26, 1.155), (1.14, 1.065), (1.05, 0.975),
             (1.008, 0.86), (1.005, 0.70), (1.005, 0.48)]
    rear = [(xr + 0.10, 1.44), (3.00, 1.385), (3.075, 1.30), (3.115, 1.16), (3.125, 1.00), (3.115, 0.85), (3.10, 0.70)]
    p = []
    for right in (False, True):
        for xc, path in ((xf, front), (xr, rear)):
            yr = S["rail_y"][1] if right else S["rail_y"][0]
            s = 1 if right else -1
            c = top_pt(xc, yr + s * 0.012, -0.035)
            pts = [c + Vector((0, 0, 0.004)), c + Vector((0, s * 0.04, -0.01))]
            pts += [Vector((x, side_y(x, z, 0.032, right), z)) for x, z in path]
            p.append(tube("drain", curve(pts, 5), 0.0045, "hose", segs=8))
            p.append(cyl("drain_spigot", tuple(c), 0.007, 0.016, "plastic_black", verts=10, axis="Z"))
            end = pts[-1]
            p.append(cyl("drain_valve", (end.x, end.y, end.z - 0.012), 0.008, 0.024, "rubber", verts=10, axis="Z"))
    return p


def _hood_hinge(y, right):
    p = []
    s = -1 if right else 1
    hx = GEO["hood_rear_x"] + 0.012
    hz = lambda x: top_z(x, y) - 0.025
    px, pz = hx, hz(hx) - 0.025
    p.append(box("base", (px, y, pz - 0.014), (0.085, 0.004, 0.028), "zinc", 0))
    p.append(box("flange", (px, y - s * 0.016, pz - 0.028), (0.085, 0.032, 0.004), "zinc", 0))
    p.append(box("ear", (px, y + s * 0.004, pz - 0.008), (0.03, 0.004, 0.03), "zinc", 0))
    path = [(px, y + s * 0.006, pz), (px - 0.017, y + s * 0.006, pz + 0.022), (px - 0.055, y + s * 0.006, hz(px - 0.055)),
            (px - 0.11, y + s * 0.006, hz(px - 0.11)), (px - 0.20, y + s * 0.006, hz(px - 0.20))]
    p.append(ribbon("arm", curve(path, 4), 0.022, 0.004, (0, 1, 0), "zinc"))
    p.append(box("hood_pad", (px - 0.17, y + s * 0.006, hz(px - 0.17) + 0.004), (0.08, 0.03, 0.003), "zinc", 0))
    p.append(cyl("pivot", (px, y + s * 0.003, pz), 0.008, 0.02, "steel", verts=12, axis="Y"))
    for bx in (px - 0.03, px + 0.03):
        p.append(cyl("bolt", (bx, y + s * 0.004, pz - 0.016), 0.006, 0.008, "steel", verts=6, axis="Y"))
    return p


def hood():
    p = []
    hy = GEO["hood_hinge_y"]
    p += _hood_hinge(hy, False)
    p += _hood_hinge(layout.W - hy, True)
    rad_lo, rad_hi = layout.bounds("cooling.radiator")
    lx, ly, lz = rad_lo[0] - 0.03, CY, rad_hi[2] + 0.065
    p.append(box("latch_body", (lx, ly, lz), (0.030, 0.080, 0.060), "plastic_black", 0.006))
    p.append(box("latch_plate", (lx - 0.017, ly, lz + 0.005), (0.004, 0.100, 0.085), "zinc", 0))
    p.append(box("latch_mouth", (lx - 0.020, ly, lz + 0.03), (0.006, 0.014, 0.03), "paint_black", 0))
    p.append(box("lever", (lx - 0.022, ly + 0.055, lz - 0.01), (0.006, 0.04, 0.012), "steel", 0))
    for dy in (-0.04, 0.04):
        p.append(cyl("bolt", (lx - 0.020, ly + dy, lz + 0.03), 0.007, 0.008, "steel", verts=6, axis="X"))
    hz = top_z(lx - 0.02, ly) - 0.012
    p.append(tube("striker", curve([(lx - 0.02, ly - 0.015, hz), (lx - 0.02, ly - 0.012, lz + 0.05), (lx - 0.02, ly, lz + 0.038),
                                     (lx - 0.02, ly + 0.012, lz + 0.05), (lx - 0.02, ly + 0.015, hz)], 3), 0.004, "steel", segs=8))
    p.append(box("striker_plate", (lx - 0.02, ly, hz + 0.002), (0.04, 0.07, 0.004), "zinc", 0))
    hz2 = top_z(lx - 0.045, ly + 0.03) - 0.012
    p.append(ribbon("safety_hook", [(lx - 0.045, ly + 0.03, hz2), (lx - 0.05, ly + 0.03, lz + 0.065),
                                     (lx - 0.04, ly + 0.03, lz + 0.05)], 0.014, 0.003, (0, 1, 0), "zinc"))
    cable = [(lx - 0.005, ly - 0.040, lz - 0.02), (lx - 0.010, ly - 0.10, lz - 0.022), (lx - 0.012, ly - 0.20, lz - 0.02),
             (lx - 0.012, ly - 0.32, lz - 0.015)]
    p.append(tube("cable", curve(cable, 4), 0.004, "wire_black", segs=8))
    rx, rz, ya, yb = lx - 0.035, lz - 0.02, rad_lo[1] - 0.10, rad_hi[1] - 0.05
    p.append(box("rod_bracket", (rx, ya - 0.02, rz - 0.012), (0.03, 0.03, 0.012), "zinc", 0))
    p.append(tube("rod", curve([(rx, ya - 0.03, rz - 0.008), (rx, ya - 0.005, rz), (rx, ya + 0.05, rz),
                                 (rx, yb - 0.05, rz), (rx, yb, rz), (rx, yb + 0.015, rz + 0.012)], 3), 0.0045, "paint_black", segs=8))
    p.append(box("rod_clip", (rx, yb - 0.08, rz - 0.010), (0.022, 0.03, 0.016), "plastic_black", 0))
    p.append(tube("rod_grip", [(rx, ya + 0.02, rz), (rx, ya + 0.12, rz)], 0.007, "plastic_black", segs=10))
    return p


def _door_hinge(x, z, right, face=1):
    y = side_y(x, z, 0.035, right)
    s = 1 if right else -1
    p = [
        cyl("knuckle", (x, y, z), 0.010, 0.060, "steel", verts=12, axis="Z"),
        cyl("pin", (x, y, z), 0.005, 0.075, "zinc", verts=8, axis="Z"),
        box("body_leaf", (x - face * 0.022, y - s * 0.012, z - 0.012), (0.006, 0.045, 0.040), "zinc", 0),
        box("body_arm", (x - face * 0.011, y - s * 0.004, z - 0.012), (0.022, 0.016, 0.034), "zinc", 0),
        box("door_leaf", (x + face * 0.022, y + s * 0.006, z + 0.012), (0.006, 0.030, 0.040), "zinc", 0),
        box("door_arm", (x + face * 0.011, y + s * 0.004, z + 0.012), (0.022, 0.014, 0.034), "zinc", 0),
    ]
    for dz in (-0.024, 0.0):
        p.append(cyl("bolt", (x - face * 0.026, y - s * 0.012, z + dz), 0.006, 0.006, "steel", verts=6, axis="X"))
    return p


def _check_strap(x, z, right):
    y = side_y(x, z, 0.04, right)
    return [
        box("strap", (x + 0.05, y, z), (0.12, 0.006, 0.018), "paint_black", 0),
        box("strap_stop", (x + 0.11, y, z), (0.012, 0.016, 0.026), "paint_black", 0),
        box("strap_box", (x + 0.035, y, z), (0.03, 0.03, 0.04), "plastic_black", 0),
    ]


def _striker(x, z, right):
    y = side_y(x, z, 0.03, right)
    return [tube("striker", curve([(x + 0.010, y - 0.010, z - 0.004), (x - 0.006, y - 0.010, z + 0.001),
                                   (x - 0.012, y, z + 0.005), (x - 0.006, y + 0.010, z + 0.001),
                                   (x + 0.010, y + 0.010, z - 0.004)], 3), 0.0045, "steel", segs=8),
            box("striker_base", (x + 0.013, y, z), (0.004, 0.04, 0.05), "zinc", 0)]


def door_latch(front, right):
    g = GEO
    x, z = g["front_latch"] if front else g["rear_latch"]
    y = side_y(x, z, 0.03, right)
    p = [
        box("latch", (x - 0.022, y, z), (0.030, 0.040, 0.085), "plastic_black", 0.005),
        box("latch_face", (x - 0.006, y, z), (0.004, 0.035, 0.11), "zinc", 0),
        box("rotor", (x - 0.002, y, z + 0.005), (0.006, 0.012, 0.020), "steel", 0),
    ]
    xa, za = x - 0.05, z - 0.085
    ya = side_y(xa, za, 0.048, right)
    p.append(box("actuator", (xa, ya, za), (0.05, 0.03, 0.065), "plastic_black", 0.005))
    p.append(box("actuator_plug", (xa - 0.033, ya, za - 0.01), (0.016, 0.02, 0.022), "plastic_grey", 0.003))
    p.append(tube("lock_link", [(x - 0.03, y, z - 0.044), (xa + 0.01, ya, za + 0.034)], 0.003, "steel", segs=6))
    hx, hz = BV.HANDLES[0 if front else 1]
    ex = min(hx + 0.07, x - 0.06)
    a = V((x - 0.025, y, z + 0.044))
    b = V((ex, side_y(ex, hz, 0.022, right), hz - 0.005))
    p.append(tube("handle_rod", curve([a, (a + b) / 2 + Vector((0, 0, 0.012)), b], 3), 0.0025, "steel", segs=6))
    ix, iz = layout.INTERIOR["door_handle_inner"]["front" if front else "rear"]
    ins = layout.INTERIOR["door_handle_inner"]["inset"]
    path = [(x - 0.037, side_y(x - 0.037, z - 0.02, 0.05, right), z - 0.02)]
    for k in (0.15, 0.5, 0.85, 1.0):
        cx, cz = x - 0.06 + (ix + 0.05 - (x - 0.06)) * k, z - 0.03 + (iz - (z - 0.03)) * k
        path.append((cx, side_y(cx, cz, ins, right), cz))
    p.append(tube("release_cable", curve(path, 3), 0.002, "wire_black", segs=6))
    if front and not right:
        kx, kz = g["key"]
        p += _key(kx, kz, right)
        k0 = V((kx, side_y(kx, kz, 0.014, right), kz))
        k1 = V((x - 0.03, y, z + 0.02))
        p.append(tube("key_rod", curve([k0, (k0 + k1) / 2 + Vector((0, 0, -0.01)), k1], 3), 0.0025, "steel", segs=6))
    return p


def _key(x, z, right):
    y = side_y(x, z, -0.004, right)
    s = 1 if right else -1
    return [cyl("lock_cyl", (x, y, z), 0.011, 0.016, "steel", verts=16, axis="Y"),
            cyl("lock_bezel", (x, y + s * 0.006, z), 0.014, 0.004, "plastic_black", verts=16, axis="Y"),
            box("key_slot", (x, y + s * 0.009, z), (0.003, 0.003, 0.012), "paint_black", 0)]


def _seal(outline, right):
    pts = [(x, side_y(x, z, 0.03, right), z) for x, z in outline]
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    return tube("seal", curve(pts + [pts[0]], 2), 0.008, "rubber", segs=6, caps=False)


def doors():
    p = []
    g = GEO
    hinge_z = {"f": (0.50, 0.80), "r": (0.52, 0.84)}
    for right in (False, True):
        for k, x, lz, open_ in (("f", g["front_hinge_x"], g["front_latch"], BV.FRONT_DOOR),
                                ("r", g["rear_hinge_x"], g["rear_latch"], BV.REAR_DOOR)):
            zs = hinge_z[k]
            for z in zs:
                p += _door_hinge(x, z, right)
            p += _check_strap(x, (zs[0] + zs[1]) / 2, right)
            p += _striker(lz[0], lz[1], right)
            p.append(_seal(open_, right))
    hx = g["gate_hinge_x"]
    for y in (CY - 0.36, CY + 0.36):
        z = top_z(hx, y) - 0.016
        z2 = top_z(hx + 0.04, y) - 0.022
        z3 = top_z(hx + 0.07, y) - 0.04
        p.append(box("tg_body_leaf", (hx - 0.03, y, top_z(hx - 0.03, y) - 0.02), (0.05, 0.04, 0.006), "zinc", 0))
        p.append(cyl("tg_knuckle", (hx, y, z), 0.011, 0.05, "steel", verts=12, axis="Y"))
        p.append(ribbon("tg_leaf", curve([(hx, y, z), (hx + 0.04, y, z2), (hx + 0.07, y, z3)], 3), 0.04, 0.005,
                        (0, 0, 1), "zinc"))
    tz = g["gate_latch_z"]
    tx = surf_along((3.40, CY, tz), (1, 0, 0), 0.4).x - 0.04
    p.append(box("tg_latch", (tx, CY, tz), (0.05, 0.09, 0.035), "plastic_black", 0.005))
    p.append(box("tg_latch_plate", (tx, CY, tz - 0.020), (0.07, 0.11, 0.004), "zinc", 0))
    p.append(tube("tg_striker", curve([(tx - 0.01, CY - 0.012, tz - 0.06), (tx - 0.005, CY - 0.010, tz - 0.035),
                                         (tx, CY, tz - 0.028), (tx - 0.005, CY + 0.010, tz - 0.035),
                                         (tx - 0.01, CY + 0.012, tz - 0.06)], 3), 0.0045, "steel", segs=8))
    p.append(box("tg_striker_base", (tx - 0.01, CY, tz - 0.062), (0.04, 0.05, 0.004), "zinc", 0))
    return p


def _buckle(base, top, y):
    p = [box("buckle_base", base, (0.03, 0.02, 0.012), "steel", 0),
         tube("buckle_stalk", [base, top], 0.008, "plastic_black", segs=8),
         box("buckle", (top[0], y, top[2] + 0.045), (0.035, 0.024, 0.085), "plastic_black", 0.008),
         box("buckle_btn", (top[0] - 0.0175, y, top[2] + 0.07), (0.004, 0.018, 0.026), red(), 0),
         box("buckle_slot", (top[0], y, top[2] + 0.088), (0.022, 0.006, 0.002), "paint_black", 0)]
    return p


def _tongue(pt):
    c = Vector(pt)
    return [box("tongue", tuple(c), (0.012, 0.042, 0.052), "plastic_black", 0.004),
            box("tongue_plate", tuple(c + Vector((0, 0, -0.045))), (0.003, 0.024, 0.04), "steel", 0)]


def seat_belts():
    p = []
    W_ = webbing()
    xb, dx = GEO["b_pillar"], GEO["rear_dx"]
    for right in (False, True):
        sgn = 1 if right else -1
        yin = lambda x, z, ins: side_y(x, z, ins, right)
        rx = xb
        ret = (rx, yin(rx, 0.40, 0.07), 0.40)
        dring = (rx - 0.005, yin(rx, 1.16, 0.05), 1.16)
        p.append(box("retractor", ret, (0.06, 0.05, 0.10), "plastic_black", 0.008))
        p.append(cyl("spool", (rx, ret[1], 0.40), 0.028, 0.065, "steel", verts=16, axis="X"))
        p.append(box("ret_bracket", (rx, ret[1] - sgn * 0.028, 0.40), (0.05, 0.004, 0.15), "zinc", 0))
        hidden = [(rx, ret[1], 0.45)] + [(rx, yin(rx, z, 0.06), z) for z in (0.65, 0.85, 1.0, 1.13)]
        p.append(ribbon("web_pillar", hidden, 0.046, 0.0025, (0, 1, 0), W_))
        p.append(box("adjuster", (rx, yin(rx, 1.14, 0.045), 1.14), (0.03, 0.012, 0.12), "plastic_black", 0.003))
        p.append(box("d_ring", dring, (0.065, 0.016, 0.045), "plastic_black", 0.008))
        p.append(box("d_ring_slot", (dring[0], dring[1] - sgn * 0.009, dring[2] - 0.005), (0.050, 0.004, 0.008), "paint_black", 0))
        ax = rx - 0.08
        anchor = (ax, yin(ax, 0.30, 0.08), 0.30)
        tongue = (rx - 0.055, yin(rx - 0.055, 0.74, 0.085), 0.74)
        front = [dring, (rx - 0.025, yin(rx - 0.025, 1.05, 0.08), 1.05), (rx - 0.045, yin(rx - 0.045, 0.90, 0.088), 0.90),
                 tongue, (rx - 0.065, yin(rx - 0.065, 0.55, 0.085), 0.55), anchor]
        p.append(ribbon("web_front", curve(front, 3), 0.046, 0.0025, (0, 1, 0), W_))
        p += _tongue(tongue)
        p.append(box("anchor_plate", anchor, (0.04, 0.006, 0.06), "steel", 0))
        p.append(cyl("anchor_bolt", (anchor[0], anchor[1] - sgn * 0.006, anchor[2] - 0.01), 0.01, 0.01, "steel", verts=6, axis="Y"))
        seat_y = layout.DRIVER_Y if not right else layout.W - layout.DRIVER_Y
        by = seat_y + (0.26 if not right else -0.26)
        p += _buckle((rx - 0.15, by, 0.24), (rx - 0.17, by, 0.48), by)

        gx = 2.86 + dx
        guide = (gx, yin(gx, 1.03, 0.13), 1.03)
        rret = (2.95 + dx, yin(2.95 + dx, 0.98, 0.13), 0.98)
        p.append(box("r_retractor", rret, (0.10, 0.05, 0.06), "plastic_black", 0.008))
        p.append(cyl("r_spool", rret, 0.024, 0.06, "steel", verts=16, axis="X"))
        p.append(box("r_guide", guide, (0.04, 0.05, 0.016), "plastic_black", 0.005))
        ylow = CY + sgn * (CY - 0.30)
        r_anchor = (2.46 + dx, ylow, 0.50)
        r_tongue = (2.80 + dx, (guide[1] + ylow) / 2, 0.80)
        rear = [(rret[0] - 0.04, rret[1], rret[2] + 0.02), guide, (2.835 + dx, guide[1], 0.95), r_tongue,
                (2.70 + dx, ylow, 0.64), r_anchor]
        p.append(ribbon("web_rear", curve(rear, 3), 0.046, 0.0025, (1, 0, -0.25), W_))
        p += _tongue(r_tongue)
        p.append(box("r_anchor", r_anchor, (0.04, 0.006, 0.06), "steel", 0))
        by = CY + sgn * 0.20
        p += _buckle((2.66 + dx, by, 0.36), (2.68 + dx, by, 0.44), by)

    cret = (2.88 + dx, CY + 0.12, 1.02)
    p.append(box("c_retractor", cret, (0.08, 0.06, 0.06), "plastic_black", 0.008))
    p.append(cyl("c_spool", cret, 0.022, 0.05, "steel", verts=16, axis="Y"))
    c_tongue = (2.80 + dx, CY + 0.12, 0.80)
    p.append(ribbon("web_center", curve([(2.87 + dx, CY + 0.12, 1.00), (2.835 + dx, CY + 0.12, 0.93), c_tongue,
                                         (2.74 + dx, CY + 0.10, 0.58), (2.68 + dx, CY + 0.08, 0.44)], 3), 0.046, 0.0025,
                    (1, 0, -0.25), W_))
    p += _tongue(c_tongue)
    p += _buckle((2.66 + dx, CY - 0.02, 0.36), (2.68 + dx, CY - 0.02, 0.44), CY - 0.02)
    p += _buckle((2.66 + dx, CY + 0.07, 0.36), (2.68 + dx, CY + 0.07, 0.44), CY + 0.07)
    return p


def build():
    info = layout.parts("body")
    name = lambda k: info[k]["nombre_es"]
    return [
        part("body.wiper_front_left", front_wiper("d"), name("body.wiper_front_left")),
        part("body.wiper_front_right", front_wiper("p"), name("body.wiper_front_right")),
        part("body.wiper_rear", rear_wiper(), name("body.wiper_rear")),
        part("body.wiper_motor_linkage", wiper_linkage(), name("body.wiper_motor_linkage")),
        part("body.washer_reservoir", washer_reservoir(), name("body.washer_reservoir")),
        part("body.sunroof", sunroof(), name("body.sunroof")),
        part("body.hood", hood(), name("body.hood")),
        part("body.doors_locks_hinges", doors(), name("body.doors_locks_hinges")),
        part("body.seat_belts", seat_belts(), name("body.seat_belts")),
    ] + [part(f"body.door_latch_{fk}_{sk}", door_latch(front, right), info.get(f"body.door_latch_{fk}_{sk}", {}).get("nombre_es"))
         for fk, front in (("front", True), ("rear", False)) for sk, right in (("left", False), ("right", True))]
