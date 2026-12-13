import math
import bmesh
import numpy as np
from mathutils import Vector
from lib.geo import box, cyl, tube, curve, sphere, lathe, part, mat, _to_obj
from parts import body_v2 as BV
import layout

CY = layout.W / 2
IN = layout.INTERIOR
EX, EY, EZ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def V(p):
    return Vector(tuple(float(c) for c in p))


def sstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def cover(name, color, rough=0.8, alpha=None):
    m = mat(name, color, 0.0, rough)
    a = IN["cover_alpha"] if alpha is None else min(alpha, IN["cover_alpha"])
    if a < 1:
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        if hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    return m


def fabric():
    return mat("seat_fabric", (0.045, 0.045, 0.05), 0.0, 0.95)


def red():
    return mat("seat_red", (0.50, 0.04, 0.05), 0.0, 0.9)


def trim_plastic():
    return cover("trim_plastic", (0.10, 0.10, 0.11), 0.7)


def dash_plastic():
    return cover("dash_plastic", (0.075, 0.075, 0.085), 0.75)


def liner_cloth():
    return cover("headliner_cloth", (0.62, 0.61, 0.58), 0.95, IN["headliner"]["alpha"])


def carpet_cloth():
    return cover("carpet_cloth", (0.13, 0.13, 0.14), 1.0)


def chrome():
    return mat("trim_chrome", (0.80, 0.81, 0.83), 1.0, 0.18)


def mirror_glass():
    return mat("mirror_glass", (0.78, 0.83, 0.88), 1.0, 0.04)


def sheet(name, P, keep, material, back=None):
    P = np.asarray(P, float)
    n, m, _ = P.shape
    keep = np.asarray(keep, bool)
    used = np.zeros((n, m), bool)
    for di in (0, 1):
        for dj in (0, 1):
            used[di:n - 1 + di, dj:m - 1 + dj] |= keep
    bm = bmesh.new()
    va, vb = {}, {}
    for i in range(n):
        for j in range(m):
            if used[i, j]:
                va[i, j] = bm.verts.new(P[i, j])
                if back is not None:
                    vb[i, j] = bm.verts.new(back[i, j])
    for i in range(n - 1):
        for j in range(m - 1):
            if not keep[i, j]:
                continue
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            bm.faces.new([va[k] for k in q])
            if back is None:
                continue
            bm.faces.new([vb[k] for k in reversed(q)])
            for a, b, ni, nj in ((q[0], q[1], i, j - 1), (q[1], q[2], i + 1, j), (q[2], q[3], i, j + 1), (q[3], q[0], i - 1, j)):
                if not (0 <= ni < n - 1 and 0 <= nj < m - 1 and keep[ni, nj]):
                    bm.faces.new((va[a], vb[a], vb[b], va[b]))
    return _to_obj(name, bm, material)


def grid_normals(P):
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    return N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)


def loft(name, rings, material, caps=True):
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    k = len(rings[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])
    return _to_obj(name, bm, material)


def holed_strip(name, c, eu, ev, half_u, half_v, holes, r, material, k=16):
    bm = bmesh.new()
    c = Vector(c)
    P = lambda u, v: bm.verts.new(c + eu * u + ev * v)
    edges = [-half_u]
    for h in sorted(holes):
        edges += [h - half_v, h + half_v]
    edges.append(half_u)
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a > 1e-5:
            bm.faces.new((P(a, -half_v), P(b, -half_v), P(b, half_v), P(a, half_v)))
    for h in holes:
        inner, outer = [], []
        for i in range(k):
            t = 2 * math.pi * i / k
            cs, sn = math.cos(t), math.sin(t)
            m = max(abs(cs), abs(sn))
            inner.append(P(h + r * cs, r * sn))
            outer.append(P(h + half_v * cs / m, half_v * sn / m))
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((inner[i], outer[i], outer[j], inner[j]))
    return _to_obj(name, bm, material)


def well(name, c, n, r, depth, material, k=20, wall=0.002):
    n = Vector(n).normalized()
    e1 = (EY if abs(n.dot(EY)) < 0.9 else EX).cross(n).normalized()
    e2 = n.cross(e1)
    prof = [(r, 0.0), (r, -depth), (0.0001, -depth), (0.0001, -depth + wall), (r - wall, -depth + wall), (r - wall, 0.0)]
    o = lathe(name, prof, material, k)
    c = Vector(c)
    for v in o.data.vertices:
        a, y, b = v.co
        v.co = c + e1 * a + e2 * b + n * y
    return o


def poly_pad(name, c, eu, ev, en, poly, t, material):
    c = Vector(c)
    rings = [[c + eu * u + ev * v + en * o for u, v in poly] for o in (-t / 2, t / 2)]
    return loft(name, rings, material)


def band(name, pts, nrm, width, thick, material):
    nrm = Vector(nrm).normalized()
    pts = [Vector(q) for q in pts]
    rings = []
    for i, q in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        sd = nrm.cross(t).normalized()
        rings.append([q + sd * (su * width / 2) + nrm * (sn * thick / 2) for su, sn in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
    return loft(name, rings, material)


def rring(c, eu, ev, w, h, r, k=3):
    r = max(min(r, w / 2 - 1e-4, h / 2 - 1e-4), 1e-4)
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for s in range(k + 1):
            a = math.radians(a0 + 90 * s / k)
            pts.append(c + eu * (cx + r * math.cos(a)) + ev * (cy + r * math.sin(a)))
    return pts


def pad(name, c, eu, ev, en, w, h, t, r, material, k=2):
    e = min(r, t / 2) * 0.6
    c = Vector(c)
    rings = [rring(c + en * o, eu, ev, w - 2 * d, h - 2 * d, r, k) for o, d in ((-t / 2, e), (-t / 2 + e, 0), (t / 2 - e, 0), (t / 2, e))]
    return loft(name, rings, material)


def place(objs, O, ex, ey, ez):
    flip = ex.cross(ey).dot(ez) < 0
    for o in objs:
        for v in o.data.vertices:
            c = v.co.copy()
            v.co = O + ex * c.x + ey * c.y + ez * c.z
        if flip:
            o.data.flip_normals()
    return objs


def side_pts(xz, inset, right):
    xz = np.asarray(xz, float).reshape(-1, 2)
    Q = BV.side_points(xz, left=not right, offset=0.0)
    N = BV.normal(Q)
    ins = np.broadcast_to(np.asarray(inset, float), (len(xz),))
    return Q - N * ins[:, None], N


def door_frame(x, z, inset, right):
    P, N = side_pts([(x, z)], inset, right)
    n_in = -V(N[0])
    ex = (EX - n_in * EX.dot(n_in)).normalized()
    ez = ex.cross(n_in)
    if ez.z < 0:
        ez = -ez
    return V(P[0]), ex, n_in, ez


def roof_pt(x, y, off=0.0):
    return V(BV.top_points([(x, y)], offset=off)[0])


def _seat_front(right):
    S = IN["seat_front"]
    y0 = layout.W - S["y"] if right else S["y"]
    s = -1 if right else 1
    x0, x1 = S["x"]
    w = S["width"]
    F, R = fabric(), red()
    p = []
    st = [(x0, 0.42, 0.495, w - 0.07), (x0 + 0.03, 0.385, 0.51, w - 0.01), (x0 + 0.14, 0.375, 0.505, w),
          (x1 - 0.12, 0.37, 0.48, w), (x1 - 0.02, 0.37, 0.47, w - 0.02), (x1, 0.39, 0.455, w - 0.09)]
    p.append(loft("cushion", [rring(Vector((x, y0, (zb + zt) / 2)), EY, EZ, ww, zt - zb, 0.04) for x, zb, zt, ww in st], F))
    slope = Vector((x1 - 0.12 - (x0 + 0.14), 0, 0.48 - 0.505)).normalized()
    up = slope.cross(EY) * -1
    p.append(pad("cushion_insert", Vector(((x0 + x1) / 2 + 0.01, y0, 0.492)) + up * 0.002, EY, slope, up, 0.26, 0.30, 0.012, 0.03, R))
    rec = math.radians(S["recline_deg"])
    d = Vector((math.sin(rec), 0, math.cos(rec)))
    t = Vector((math.cos(rec), 0, -math.sin(rec)))
    A = Vector((x1 - 0.03, y0, 0.455))
    bst = [(0.0, 0.36, 0.07), (0.05, 0.45, 0.105), (0.25, 0.47, 0.10), (0.45, 0.45, 0.085), (0.57, 0.40, 0.07), (0.61, 0.30, 0.045)]
    p.append(loft("backrest", [rring(A + d * sv + t * (th / 2), EY, t, ww, th, 0.035) for sv, ww, th in bst], F))
    p.append(pad("backrest_insert", A + d * 0.30 - t * 0.001, EY, d, t, 0.26, 0.36, 0.012, 0.03, R))
    G = mat("seat_grey", (0.42, 0.42, 0.43), 0.0, 0.85)
    for sy in (-1, 1):
        p.append(pad("bolster", Vector(((x0 + x1) / 2 + 0.01, y0 + sy * 0.165, 0.494)) + up * 0.002, EY, slope, up, 0.06, 0.32, 0.012, 0.02, G))
        p.append(pad("bolster", A + d * 0.29 - t * 0.003 + EY * (sy * 0.163), EY, d, t, 0.062, 0.40, 0.014, 0.02, G))
    p.append(pad("seatback_pocket", A + d * 0.20 + t * 0.103, EY, d, t, 0.30, 0.20, 0.012, 0.02, mat("seat_pocket", (0.03, 0.03, 0.035), 0.0, 0.9)))
    hc = A + d * 0.72 + t * 0.05
    p.append(pad("headrest", hc, EY, d, t, 0.25, 0.15, 0.085, 0.035, F, 3))
    for sy in (-1, 1):
        a = A + d * 0.59 + t * 0.04 + EY * (sy * 0.06)
        p.append(tube("headrest_post", [a, a + d * 0.075], 0.006, "steel", segs=8))
    xm = (x0 + x1) / 2
    for sy in (-1, 1):
        yr = y0 + sy * 0.19
        p.append(box("rail", (xm, yr, 0.305), (x1 - x0 - 0.02, 0.032, 0.026), "steel", 0.003))
        for xf in (x0 + 0.06, x1 - 0.06):
            p.append(box("rail_foot", (xf, yr, 0.262), (0.05, 0.04, 0.06), "paint_black", 0.004))
    p.append(box("frame", (xm, y0, 0.345), (x1 - x0 - 0.04, w - 0.05, 0.054), "paint_black", 0.01))
    yo = y0 - s * (w / 2 + 0.004)
    p.append(box("side_shield", (xm + 0.04, yo, 0.40), (0.34, 0.012, 0.085), "plastic_black", 0.005))
    p.append(cyl("recliner", (x1 - 0.045, yo - s * 0.010, 0.43), 0.024, 0.012, "plastic_grey", verts=20, axis="Y"))
    p.append(box("recliner_lever", (x1 - 0.10, yo - s * 0.012, 0.415), (0.10, 0.010, 0.018), "plastic_grey", 0.004))
    bar = [(x0 + 0.035, y0 - 0.17, 0.335), (x0 + 0.012, y0 - 0.15, 0.345), (x0 + 0.008, y0, 0.348),
           (x0 + 0.012, y0 + 0.15, 0.345), (x0 + 0.035, y0 + 0.17, 0.335)]
    p.append(tube("slide_handle", curve(bar, 3), 0.006, "steel", segs=8))
    return p


def _seat_rear():
    S = IN["seat_rear"]
    x0, x1 = S["x"]
    ya, yb = S["y"]
    yc, w = (ya + yb) / 2, yb - ya
    F, R = fabric(), red()
    p = []
    st = [(x0, 0.445, 0.505, w - 0.06), (x0 + 0.03, 0.43, 0.52, w), (x0 + 0.15, 0.43, 0.52, w), (x1 - 0.10, 0.43, 0.50, w),
          (x1 - 0.015, 0.43, 0.49, w - 0.01), (x1, 0.44, 0.48, w - 0.06)]
    p.append(loft("cushion", [rring(Vector((x, yc, (zb + zt) / 2)), EY, EZ, ww, zt - zb, 0.035) for x, zb, zt, ww in st], F))
    z0, z1 = S["back_z"]
    xf = lambda z: S["back_x"] + S["back_slope"] * (z - 0.47)
    zs = [(z0, 0.045), (z0 + 0.03, 0.06), (z0 + 0.09, 0.07), (z0 + 0.17, 0.085), (z0 + 0.33, 0.085), (z1 - 0.035, 0.07), (z1, 0.045)]
    split = ya + S["split"] * w
    lean = Vector((S["back_slope"], 0, 1)).normalized()
    wl = "backrest_wide" if S["split"] >= 0.5 else "backrest_narrow"
    wr = "backrest_narrow" if S["split"] >= 0.5 else "backrest_wide"
    for name, a, b, outer_a in ((wl, ya, split - 0.003, True), (wr, split + 0.003, yb, False)):
        rings = []
        for z, th in zs:
            cut = 0.065 * float(sstep((0.64 - z) / 0.08))
            aa, bb = (a + cut, b) if outer_a else (a, b - cut)
            rings.append(rring(Vector((xf(z) + th / 2, (aa + bb) / 2, z)), EY, EX, bb - aa, th, 0.03))
        p.append(loft(name, rings, F))
        ym = (a + b) / 2 + (0.02 if outer_a else -0.02)
        zi = (z0 + z1) / 2 + 0.04
        p.append(pad("backrest_insert", Vector((xf(zi) - 0.001, ym, zi)), EY, lean, EX, (b - a) * 0.55, 0.30, 0.012, 0.03, R))
        yl = a + 0.05 if outer_a else b - 0.05
        p.append(box("fold_latch", (xf(z1) + 0.03, yl, z1 + 0.004), (0.03, 0.035, 0.012), "plastic_grey", 0.004))
    for yi in (yc - w * 0.25, yc + w * 0.25):
        p.append(pad("cushion_insert", Vector(((x0 + x1) / 2, yi, 0.514)), EY, EX, EZ, w * 0.30, 0.30, 0.012, 0.03, R))
    zt = z1 + 0.09
    for yh in (ya + 0.17, yb - 0.17):
        p.append(pad("headrest", Vector((xf(z1) + 0.045, yh, zt)), EY, EZ, EX, 0.22, 0.13, 0.08, 0.035, F, 3))
        for sy in (-1, 1):
            a = Vector((xf(z1) + 0.035, yh + sy * 0.05, z1 - 0.01))
            p.append(tube("headrest_post", [a, a + EZ * 0.05], 0.006, "steel", segs=8))
    return p


def _dash_grid():
    D = IN["dash"]
    ya, yb = D["y"]
    cl, co, st, gl = D["cluster"], D["column"], D["stack"], D["glove"]
    hw = IN["console"]["half_width"]
    hy = D["hazard_pod"]["size"][0] / 2 - 0.011
    marks = sorted({ya, yb, D["fuse"]["y"], *cl["y"], *co["y"], *st["y"], *gl["y"], D["airbag_lid"]["y"][1],
                    CY - hw, CY + hw, CY - hy, CY + hy})
    ys = []
    for a, b in zip(marks, marks[1:]):
        k = max(1, int(round((b - a) / 0.024)))
        ys += [a + (b - a) * i / k for i in range(k)]
    ys = np.array(ys + [marks[-1]])
    r = (ys - CY) / 0.66
    zt = D["top_z"] - D["crown"] * r * r
    hood = sstep((ys - 0.215) / 0.05) * sstep((0.645 - ys) / 0.05)
    xfr = np.full(len(ys), 1.30)
    cand = np.arange(0.90, 1.30, 0.005)
    for j, y in enumerate(ys):
        P = np.c_[cand, np.full(len(cand), y), np.full(len(cand), zt[j] + 0.015)]
        ok = np.nonzero(BV.sdf(P) < -0.03)[0]
        if len(ok):
            xfr[j] = cand[ok[0]]
    return D, ys, zt, hood, xfr


def _dashboard():
    D, ys, zt, hood, xfr = _dash_grid()
    cl, co, st, gl, lid = D["cluster"], D["column"], D["stack"], D["glove"], D["airbag_lid"]
    zl = D["lower_z"]
    n_pad, n_brow = 9, 4
    breaks = [(None, 5), (cl["z"], 4), (gl["z"][1], 2), (st["z"], 4), (D["fuse"]["z"], 1), (co["z"][0], 2), (gl["z"][0], 1), (zl, 0)]
    rows, kinds = [], []
    xb = D["brow_x"] + 0.035 * hood
    rb = 0.03
    Hz = D["hazard"]
    hn = Vector((0.6, 0.0, 0.8))
    hc = Vector((Hz["x"], Hz["y"], Hz["z"])) - hn * 0.003
    hd = D["hazard_pod"]["size"][1] / 2 - 0.0025
    xc0 = float(xfr[np.argmin(np.abs(ys - CY))])
    ua, ub = ((hc.x - hd) - xc0) / (D["brow_x"] - xc0), ((hc.x + hd) - xc0) / (D["brow_x"] - xc0)
    us = list(np.linspace(0, ua, n_pad - 3, endpoint=False)) + [ua, ub, 1.0]
    for u in us:
        x = xfr + (xb - xfr) * u
        z = zt + 0.075 * hood * sstep((x - 1.24) / 0.10)
        rows.append(np.c_[x, ys, z])
        kinds.append("pad")
    ztop = zt + 0.075 * hood
    for i in range(1, n_brow + 1):
        a = (math.pi / 2) * i / n_brow
        rows.append(np.c_[xb + rb * math.sin(a), ys, ztop - rb + rb * math.cos(a)])
        kinds.append("brow")
    zf = ztop - rb
    zrow = []
    for k, (zb, cnt) in enumerate(breaks[:-1]):
        za = zf if zb is None else np.full(len(ys), zb)
        zn = np.full(len(ys), breaks[k + 1][0])
        for i in range(1 if k == 0 else 0, cnt):
            zrow.append(za + (zn - za) * i / cnt)
    zrow.append(np.full(len(ys), zl))
    for z in zrow:
        fade = sstep((z - cl["z"]) / np.maximum(zf - cl["z"], 1e-3))
        x = D["fascia_x"] + (zf - z) * D["fascia_lean"] + 0.035 * hood * fade
        rows.append(np.c_[x, ys, z])
        kinds.append("fascia")
    for dx, dz in ((-0.02, -0.012), (-0.05, -0.015)):
        q = rows[n_pad + n_brow + len(zrow) - 1].copy()
        q[:, 0] += dx
        q[:, 2] += dz
        rows.append(q)
        kinds.append("tuck")
    P = np.stack(rows, 0)
    n, m, _ = P.shape
    C = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4
    cy, cz, cx = C[:, :, 1], C[:, :, 2], C[:, :, 0]
    rk = np.array([kinds[i + 1] for i in range(n - 1)])[:, None]
    front = (rk == "fascia") | (rk == "tuck")
    hole = np.zeros((n - 1, m - 1), bool)
    hole |= front & (cy > cl["y"][0]) & (cy < cl["y"][1]) & (cz > cl["z"])
    hole |= front & (cy > co["y"][0]) & (cy < co["y"][1]) & (cz > co["z"][0]) & (cz < co["z"][1])
    hole |= front & (cy < D["fuse"]["y"]) & (cz < D["fuse"]["z"])
    hole |= front & (cy > st["y"][0]) & (cy < st["y"][1]) & (cz > st["z"])
    hole |= front & (cy > gl["y"][0]) & (cy < gl["y"][1]) & (cz > gl["z"][0]) & (cz < gl["z"][1])
    hole |= front & (np.abs(cy - CY) < IN["console"]["half_width"]) & (cz < IN["console"]["panel"]["z"][1])
    hole |= (~front) & (np.abs(cx - hc.x) < hd * 0.6) & (np.abs(cy - CY) < D["hazard_pod"]["size"][0] / 2 - 0.011)
    sd = BV.sdf(P.reshape(-1, 3)).reshape(n, m)
    bad = sd > -0.02
    hole |= bad[:-1, :-1] | bad[1:, :-1] | bad[:-1, 1:] | bad[1:, 1:]
    N = grid_normals(P)
    if N[2, m // 2, 2] < 0:
        N = -N
    back = P - N * 0.004
    is_lid = (~front) & (cx > lid["x"][0]) & (cx < lid["x"][1]) & (cy > lid["y"][0]) & (cy < lid["y"][1])
    is_knee = front & (cz < co["z"][0]) & (cy < st["y"][0])
    is_hood = (~front) & (cx > 1.25) & (cy > 0.24) & (cy < 0.62)
    zones = {"airbag_lid": is_lid, "knee_panel": is_knee & ~is_lid, "cluster_hood": is_hood,
             "top_pad": (~front) & ~is_lid & ~is_hood, "fascia": front & ~is_knee}
    Dm, Lm = dash_plastic(), cover("dash_lid", (0.11, 0.11, 0.12), 0.7)
    p = [sheet(name, P, z & ~hole, Lm if name == "airbag_lid" else Dm, back) for name, z in zones.items() if (z & ~hole).any()]
    fx = lambda z: D["fascia_x"] + (D["top_z"] - 0.03 - z) * D["fascia_lean"]
    lean = Vector((-D["fascia_lean"], 0, 1)).normalized()
    out = EY.cross(lean)
    if out.x < 0:
        out = -out
    SV = D["side_vent"]
    vw, vh = SV["size"]
    zv = SV["z"]
    for y in (D["y"][0] + SV["y_in"] + 0.005, D["y"][1] - SV["y_in"] - 0.005):
        c = Vector((fx(zv) + 0.006, y, zv))
        p.append(pad("side_vent", c, EY, lean, out, vw, vh, 0.012, 0.014, "plastic_black", 3))
        for k in (-1, 0, 1):
            p.append(box("side_vent", tuple(c + out * 0.007 + lean * (k * 0.014)), (0.004, vw - 0.022, 0.006), "plastic_grey", 0.0015))
        p.append(box("side_vent_knob", tuple(c + out * 0.011), (0.006, 0.012, 0.010), "plastic_grey", 0.002))
    CV = D["center_vent"]
    tw, bw, vh, zv = CV["top_w"], CV["bottom_w"], CV["h"], CV["z"]
    for y, sg in ((cl["y"][1] + tw / 2 - 0.0025, 1), (st["y"][1] + tw / 2 - 0.0025, -1)):
        c = Vector((fx(zv) + 0.006, y, zv))
        poly = [(sg * tw / 2, vh / 2), (-sg * tw / 2, vh / 2), (sg * (tw / 2 - bw), -vh / 2), (sg * tw / 2, -vh / 2)]
        if sg < 0:
            poly = poly[::-1]
        p.append(poly_pad("center_vent", c, EY, lean, out, poly, 0.012, "plastic_black"))
        for k in range(4):
            v = -vh / 2 + vh * (k + 0.8) / 4.6
            f = (v + vh / 2) / vh
            wl = bw + (tw - bw) * f - 0.012
            uc = sg * (tw / 2 - 0.006 - wl / 2)
            p.append(box("center_vent", tuple(c + out * 0.007 + lean * v + EY * uc), (0.004, wl, 0.005), "plastic_grey", 0.0015))
    HP = D["hazard_pod"]
    ev2 = EY.cross(hn).normalized()
    if ev2.x < 0:
        ev2 = -ev2
    pl, pw = HP["size"][1] / 2 + 0.002, HP["size"][0]
    c0 = Vector((hc.x, CY, D["top_z"] - 0.01))
    r0 = rring(c0, EX, EY, 2 * pl, pw, 0.012, 3)
    r1 = [Vector((q.x, q.y, hc.z - (hn.x / hn.z) * (q.x - hc.x))) for q in r0]
    ow, oh = HP["opening"]
    r2 = rring(hc, ev2, EY, oh, ow, 0.006, 3)
    r3 = [q - hn * HP["depth"] for q in r2]
    p.append(loft("hazard_pod", [r0, r1, r2, r3], "plastic_black", caps=False))
    SP = D["speaker"]
    Gm = mat("speaker_grille", (0.03, 0.03, 0.035), 0.0, 0.9)
    npd = n_pad
    for y in (SP["y"], layout.W - SP["y"]):
        j = int(np.argmin(np.abs(ys - y)))
        z = float(np.interp(SP["x"], P[:npd, j, 0], P[:npd, j, 2]))
        i = int(np.argmin(np.abs(P[:npd, j, 0] - SP["x"])))
        nz = Vector(tuple(N[i, j]))
        if nz.z < 0:
            nz = -nz
        e1 = EY.cross(nz).normalized()
        e2 = nz.cross(e1)
        O = Vector((SP["x"], y, z)) + nz * 0.002
        p += place([cyl("speaker_grille", (0, 0, 0), SP["r"], 0.004, Gm, verts=24, axis="Z"),
                    tube("speaker_grille", [(SP["r"] * math.cos(a), SP["r"] * math.sin(a), 0.002) for a in np.linspace(0, 2 * math.pi, 25)],
                         0.002, "plastic_black", segs=5, caps=False)], O, e1, e2, nz)
    ST = D["stripe"]
    sil = mat("dash_silver", (0.55, 0.56, 0.58), 0.6, 0.35)
    nrm = Vector((1.0, 0.0, D["fascia_lean"])).normalized()
    for path in (ST["path"], ST["path_left"]):
        pts = []
        for q in curve([(y, z, 0) for y, z in path], 4):
            y, z = q.x, q.y
            ztop = D["top_z"] - D["crown"] * ((y - CY) / 0.66) ** 2
            pts.append((D["fascia_x"] + (ztop - 0.03 - z) * D["fascia_lean"] + 0.004, y, z))
        p.append(band("trim_stripe", pts, nrm, ST["width"], 0.004, sil))
    return p


def _console():
    C = IN["console"]
    D = IN["dash"]
    hw = C["half_width"]
    x0, x1 = C["x"]
    sh, bs, cu, bo = C["shifter"], C["brake_slot"], C["cup_holders"], C["bottle"]
    zt = C["deck_z"]
    tv = cu["r"] + 0.003
    ta, tb = cu["x"] - tv, cu["x"] + tv
    bv = bo["r"] + 0.003
    ba, bb = bo["x"] - bv, bo["x"] + bv
    marks = sorted({x0, ta, tb, sh["x"][0], sh["x"][1], bs["x"][0], bs["x"][1], ba, bb, x1})
    xs = []
    for a, b in zip(marks, marks[1:]):
        k = max(1, int(round((b - a) / 0.045)))
        xs += [a + (b - a) * i / k for i in range(k)]
    xs = np.array(xs + [marks[-1]])
    zb = 0.39
    zd = np.interp(xs, [x0, sh["x"][1], sh["x"][1] + 0.055, bs["x"][0] + 0.025, ba - 0.04, ba - 0.01, x1],
                   [zt, zt, 0.43, 0.40, 0.40, zb, zb])
    tw = hw - 0.01
    zfl = C["floor_z"] + (0.35 - C["floor_z"]) * sstep((xs - (ba - 0.04)) / 0.03)
    cols = [(-hw, "floor"), (-hw, "wall"), (-tw, "deck"), (-sh["half_width"], "deck"), (-bv, "deck"), (-bs["half_width"], "deck"),
            (0.0, "deck"), (bs["half_width"], "deck"), (bv, "deck"), (sh["half_width"], "deck"), (tw, "deck"), (hw, "wall"), (hw, "floor")]
    P = np.zeros((len(xs), len(cols), 3))
    for j, (dy, kind) in enumerate(cols):
        z = zfl if kind == "floor" else zd - 0.02 if kind == "wall" else zd
        P[:, j] = np.c_[xs, np.full(len(xs), CY + dy), z]
    Cc = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4
    cx, dy = Cc[:, :, 0], np.abs(Cc[:, :, 1] - CY)
    hole = (cx > sh["x"][0]) & (cx < sh["x"][1]) & (dy < sh["half_width"])
    hole |= (cx > bs["x"][0]) & (cx < bs["x"][1]) & (dy < bs["half_width"])
    hole |= (cx > ta) & (cx < tb) & (dy < tw)
    hole |= (cx > ba) & (cx < bb) & (dy < sh["half_width"])
    N = grid_normals(P)
    N[:, :2] = (0, -1, 0)
    N[:, -2:] = (0, 1, 0)
    back = P - N * 0.004
    T = trim_plastic()
    p = [sheet("shell", P, ~hole, T, back)]
    K = mat("console_insert", (0.035, 0.035, 0.04), 0.0, 0.6)
    p.append(holed_strip("cup_tray", (cu["x"], CY, zt + 0.001), EY, EX, tw, tv, [-cu["dy"], cu["dy"]], cu["r"], K))
    for s_ in (-1, 1):
        p.append(well("cup_holder", (cu["x"], CY + s_ * cu["dy"], zt + 0.001), EZ, cu["r"], cu["depth"], K))
    p.append(holed_strip("bottle_tray", (bo["x"], CY, zb + 0.001), EY, EX, sh["half_width"], bv, [0.0], bo["r"], K))
    p.append(well("bottle_holder", (bo["x"], CY, zb + 0.001), EZ, bo["r"], bo["depth"], K))
    xm = (sh["x"][0] + sh["x"][1]) / 2
    a, b, h = sh["x"][0], sh["x"][1], sh["half_width"]
    ring = [(a, CY - h, zt + 0.004), (b, CY - h, zt + 0.004), (b, CY + h, zt + 0.004), (a, CY + h, zt + 0.004), (a, CY - h, zt + 0.004)]
    p.append(tube("shifter_bezel", [V(q) for q in ring], 0.005, chrome(), segs=6, caps=False))
    base = Vector((xm, CY, zt + 0.003))
    top = Vector((sh["boot_top"][0], CY, sh["boot_top"][1]))
    ax = (top - base).normalized()
    ev = EY.cross(ax).normalized()
    rings = []
    for i in range(7):
        f = i / 6
        sz = 2 * h - 0.004 + (2 * sh["boot_top_r"] - 2 * h + 0.004) * f ** 0.8 + (0.006 if i % 2 and i < 6 else 0.0)
        rad = 0.018 + (sh["boot_top_r"] - 0.018) * f
        rings.append(rring(base + (top - base) * f, EY, ev, sz, sz, rad, 3))
    p.append(loft("shift_boot", rings, mat("boot_leather", (0.04, 0.035, 0.035), 0.0, 0.65), caps=False))
    a, b, h = bs["x"][0], bs["x"][1], bs["half_width"]
    zs = float(np.interp((a + b) / 2, xs, zd)) + 0.003
    ring = [(a, CY - h, zs), (b, CY - h, zs), (b, CY + h, zs), (a, CY + h, zs), (a, CY - h, zs)]
    p.append(tube("brake_slot_trim", [V(q) for q in ring], 0.004, "plastic_black", segs=6, caps=False))
    zr = float(zd[-1])
    zf = float(zfl[-1])
    p.append(box("rear_face", (x1 - 0.002, CY, (zr + zf) / 2), (0.004, 2 * hw, zr - zf), T, 0.001))
    F = C["panel"]
    px = F["x"]
    pz0, pz1 = F["z"]
    O = C["outlets"]
    ov = O["r"] + 0.007
    pt = 0.006
    p.append(holed_strip("socket_panel", (px, CY, O["z"]), EY, EZ, hw, ov, [-O["dy"], O["dy"]], O["r"], T))
    lo, hi = (pz0, O["z"] - ov), (O["z"] + ov, pz1)
    for za, zb_ in (lo, hi):
        p.append(box("socket_panel", (px - pt / 2, CY, (za + zb_) / 2), (pt, 2 * hw, zb_ - za), T, 0.0005))
    fx = lambda z: D["fascia_x"] + (D["top_z"] - 0.03 - z) * D["fascia_lean"]
    xe = fx(pz0) + 0.004
    for s_ in (-1, 1):
        p.append(box("panel_side", ((px - pt + xe) / 2, CY + s_ * (hw - 0.002), (pz0 + pz1) / 2), (xe - px + pt, 0.004, pz1 - pz0), T, 0.0005))
    p.append(box("panel_side", ((px - pt + fx(pz1)) / 2, CY, pz1 + 0.002), (fx(pz1) - px + pt, 2 * hw, 0.004), T, 0.0005))
    yo = CY + O["dy"]
    p.append(well("outlet_12v", (px, yo, O["z"]), EX, O["r"] - 0.001, 0.05, "steel", 16))
    p.append(cyl("outlet_cap", (px + 0.003, yo, O["z"]), O["r"] + 0.003, 0.004, "plastic_black", verts=20, axis="X"))
    p.append(box("outlet_cap", (px + 0.004, yo, O["z"] + O["r"] + 0.004), (0.006, 0.012, 0.006), "plastic_black", 0.001))
    A = C["aux_usb"]
    aw, ah = A["size"]
    p.append(pad("aux_usb_plate", Vector((px + 0.002, CY, A["z"])), EY, EZ, EX, aw, ah, 0.004, 0.004, "plastic_grey"))
    p.append(box("usb_port", (px + 0.0042, CY + aw * 0.18, A["z"]), (0.0015, 0.014, 0.006), "paint_black", 0))
    p.append(cyl("aux_port", (px + 0.0042, CY - aw * 0.22, A["z"]), 0.0035, 0.0015, "paint_black", verts=12, axis="X"))
    return p


def _glove_box():
    D = IN["dash"]
    (ya, yb), (za, zb) = D["glove"]["y"], D["glove"]["z"]
    fx = lambda z: D["fascia_x"] + (D["top_z"] - 0.03 - z) * D["fascia_lean"]
    zc, yc = (za + zb) / 2, (ya + yb) / 2
    lean = Vector((-D["fascia_lean"], 0, 1)).normalized()
    out = EY.cross(lean)
    if out.x < 0:
        out = -out
    P = trim_plastic()
    p = [pad("lid", Vector((fx(zc) + 0.004, yc, zc)), EY, lean, out, yb - ya - 0.008, zb - za - 0.008, 0.012, 0.012, mat("glove_lid", (0.11, 0.11, 0.12), 0.0, 0.7))]
    p.append(box("handle", (fx(zb - 0.03) + 0.013, yc, zb - 0.03), (0.008, 0.075, 0.018), "plastic_grey", 0.003))
    bx0, bx1 = 1.315, fx(zc) - 0.012
    by0, by1 = ya + 0.045, yb - 0.02
    bz0, bz1 = za + 0.02, zb - 0.013
    xm, ym, zm = (bx0 + bx1) / 2, (by0 + by1) / 2, (bz0 + bz1) / 2
    t = 0.004
    p.append(box("bin", (xm, ym, bz0), (bx1 - bx0, by1 - by0, t), "plastic_black", 0.001))
    p.append(box("bin", (bx0, ym, zm), (t, by1 - by0, bz1 - bz0), "plastic_black", 0.001))
    p.append(box("bin", (xm, by0, zm), (bx1 - bx0, t, bz1 - bz0), "plastic_black", 0.001))
    p.append(box("bin", (xm, by1, zm), (bx1 - bx0, t, bz1 - bz0), "plastic_black", 0.001))
    p.append(box("bin", (xm, ym, bz1), (bx1 - bx0, by1 - by0, t), "plastic_black", 0.001))
    p.append(cyl("hinge", (bx1 + 0.004, ym, za + 0.012), 0.005, by1 - by0, "steel", verts=8, axis="Y"))
    return p


def _rear_edge_x(z):
    pts = [(zz, xx) for xx, zz in BV.REAR_DOOR[9:20]]
    pts.sort()
    return np.interp(z, [a for a, _ in pts], [b for _, b in pts])


def _door_trim(front, right):
    T = IN["door_trim"]
    xa, xb = T["front_x"] if front else T["rear_x"]
    nx, nz = (24, 14) if front else (26, 14)
    u = np.linspace(0, 1, nx)[:, None]
    v = np.linspace(0, 1, nz)[None, :]
    bx, bz = zip(*BV.BELT)
    z0 = T["bottom_z"]
    X = xa + (xb - xa) * u * np.ones_like(v)
    for _ in range(4):
        zt = np.interp(X, bx, bz) - 0.012
        Z = z0 + (zt - z0) * v
        xr = xb if front else np.minimum(xb, _rear_edge_x(Z) - T["rear_margin"])
        X = xa + (xr - xa) * u * np.ones_like(v)
    ins = T["inset"] - 0.03 * sstep((Z - (zt - 0.07)) / 0.07)
    Pt, N = side_pts(np.c_[X.ravel(), Z.ravel()], ins.ravel(), right)
    P = Pt.reshape(nx, nz, 3)
    back = (Pt + N * T["thickness"]).reshape(nx, nz, 3)
    p = [sheet("panel", P, np.ones((nx - 1, nz - 1), bool), trim_plastic(), back)]
    I0 = T["inset"]
    xm = xa + (xb - xa) * (0.50 if front else 0.36)
    za = 0.70 if front else 0.72
    aw = 0.40 if front else 0.28
    O, ex, n_in, ez = door_frame(xm, za, I0 + 0.022, right)
    p.append(pad("armrest", O, ex, ez, n_in, aw, 0.05, 0.05, 0.02, red(), 3))
    hx, hz = IN["door_handle_inner"]["front" if front else "rear"]
    if front:
        drv = not right
        ha = Vector((hx + 0.07, 0, hz - 0.03))
        hb = Vector((xm + 0.05, 0, za + 0.035))
        mid = (ha + hb) / 2
        L = (hb - ha).length + (0.02 if drv else -0.03)
        O, ex, n_in, ez = door_frame(mid.x, mid.z, I0 + 0.018, right)
        dirv = (ex * (hb.x - ha.x) + ez * (hb.z - ha.z)).normalized()
        topn = n_in.cross(dirv)
        if topn.z < 0:
            topn = -topn
        p.append(pad("switch_panel", O, dirv, n_in, topn, L, 0.05, 0.03, 0.01, "plastic_black", 3))
        sc = O + topn * 0.016
        if drv:
            p.append(cyl("mirror_switch", (0, 0, 0), 0.012, 0.008, "plastic_grey", verts=16, axis="Z"))
            place([p[-1]], sc - dirv * (L / 2 - 0.022), dirv, n_in, topn)
            p.append(pad("mirror_fold_button", sc - dirv * (L / 2 - 0.05), dirv, n_in, topn, 0.016, 0.018, 0.006, 0.003, "plastic_grey"))
            for k in range(4):
                u = -L / 2 + 0.078 + k * 0.026
                p.append(pad("window_switch", sc + dirv * u + n_in * (0.006 if k % 2 else -0.006), dirv, n_in, topn, 0.02, 0.018, 0.006, 0.003, "plastic_grey"))
            p.append(pad("window_lock_button", sc + dirv * (L / 2 - 0.015), dirv, n_in, topn, 0.016, 0.016, 0.006, 0.003, "plastic_grey"))
        else:
            p.append(pad("window_switch", sc + dirv * 0.01, dirv, n_in, topn, 0.022, 0.018, 0.006, 0.003, "plastic_grey"))
    else:
        sw = 0.06
        sc = O + ez * 0.027 + ex * (-aw / 2 + sw / 2 + 0.03) + n_in * 0.004
        p.append(pad("switch_plate", sc, ex, n_in, ez, sw, 0.034, 0.006, 0.004, "plastic_black"))
        p.append(pad("window_switch", sc + ez * 0.005, ex, n_in, ez, 0.022, 0.018, 0.006, 0.003, "plastic_grey"))
    O, ex, n_in, ez = door_frame(hx, hz, I0 + 0.004, right)
    p.append(pad("handle_bezel", O, ex, ez, n_in, 0.12, 0.055, 0.012, 0.012, "plastic_black"))
    p.append(pad("handle", O + n_in * 0.009 + ex * 0.008, ex, ez, n_in, 0.075, 0.024, 0.008, 0.006, chrome()))
    p.append(pad("lock_tab", O + n_in * 0.009 - ex * 0.043, ex, ez, n_in, 0.016, 0.024, 0.008, 0.004, "plastic_grey"))
    if front:
        px0 = xa + 0.13
        O, ex, n_in, ez = door_frame(px0 + 0.20, 0.445, I0 + 0.014, right)
        p.append(pad("pocket", O, ex, ez, n_in, 0.40, 0.10, 0.03, 0.02, "plastic_black", 3))
        O, ex, n_in, ez = door_frame(xa + 0.085, 0.50, I0 + 0.004, right)
        p.append(well("bottle_holder", O + n_in * 0.038, ez, 0.036, 0.11, "plastic_black", 20))
        O, ex, n_in, ez = door_frame(xa + 0.10, 0.60, I0 + 0.003, right)
        p += place([cyl("speaker", (0, 0, 0), 0.052, 0.008, "plastic_black", verts=24, axis="Y"),
                    cyl("speaker_ring", (0, 0.003, 0), 0.056, 0.004, "plastic_grey", verts=24, axis="Y")], O, ex, n_in, ez)
    return p


def _regulator(front, right):
    G = IN["regulator"]
    xc, zc = G["front" if front else "rear"]
    O, ex, n_in, ez = door_frame(xc, zc, G["inset"], right)
    hl = 0.25 if front else 0.21
    W_ = mat("regulator_white", (0.85, 0.85, 0.80), 0.0, 0.5)
    q = [
        box("rail", (0, 0, 0), (0.024, 0.006, 2 * hl), "zinc", 0.001),
        box("rail_bracket", (0, -0.006, hl - 0.015), (0.055, 0.006, 0.03), "zinc", 0.001),
        box("rail_bracket", (0, -0.006, -hl + 0.015), (0.055, 0.006, 0.03), "zinc", 0.001),
        cyl("pulley", (0, 0.009, hl - 0.015), 0.016, 0.008, W_, verts=16, axis="Y"),
        cyl("pulley", (0, 0.009, -hl + 0.015), 0.016, 0.008, W_, verts=16, axis="Y"),
        box("carrier", (0, 0.010, hl - 0.08), (0.07, 0.012, 0.04), "plastic_black", 0.003),
        box("glass_clamp", (0, -0.006, hl - 0.055), (0.09, 0.016, 0.022), "steel", 0.002),
        cyl("drum", (-0.085, 0.004, -0.02), 0.034, 0.022, "plastic_black", verts=24, axis="Y"),
        cyl("motor", (-0.085, 0.004, -0.095), 0.018, 0.08, "steel", verts=16, axis="Z"),
        cyl("motor_cap", (-0.085, 0.004, -0.14), 0.015, 0.012, "plastic_black", verts=16, axis="Z"),
        box("connector", (-0.062, 0.004, -0.115), (0.02, 0.018, 0.026), "plastic_grey", 0.003),
    ]
    up = [(0.014, 0.009, hl - 0.015), (-0.02, 0.009, 0.12), (-0.06, 0.009, 0.03), (-0.072, 0.009, 0.012)]
    dn = [(-0.072, 0.009, -0.05), (-0.05, 0.009, -0.10), (-0.01, 0.009, -hl + 0.06), (0.014, 0.009, -hl + 0.015)]
    q.append(tube("cable", curve(up, 4), 0.002, "wire_black", segs=6))
    q.append(tube("cable", curve(dn, 4), 0.002, "wire_black", segs=6))
    q.append(tube("cable", [(0.016, 0.009, hl - 0.015), (0.016, 0.009, -hl + 0.015)], 0.002, "wire_black", segs=6))
    return place(q, O, ex, n_in, ez)


def _mirror():
    M = IN["mirror"]
    g = roof_pt(M["glass_x"], CY)
    n = -V(BV.normal(np.array([tuple(g)]))[0])
    tan = EY.cross(n).normalized()
    if tan.z > 0:
        tan = -tan
    hx, hz = M["head"]
    tilt = math.radians(8)
    fwd = Vector((math.cos(tilt), 0, -math.sin(tilt)))
    upv = Vector((math.sin(tilt), 0, math.cos(tilt)))
    c = Vector((hx, CY, hz))
    p = [pad("mount", g + n * 0.013, EY, tan, n, 0.036, 0.046, 0.014, 0.006, "plastic_black")]
    ball = c - fwd * 0.03
    p.append(tube("stem", curve([g + n * 0.020, g + n * 0.038 + EZ * -0.01, ball + EZ * 0.012, ball], 4), 0.006, "plastic_black", segs=8))
    p.append(sphere("ball_joint", tuple(ball), 0.011, "steel", 12))
    p.append(pad("housing", c, EY, upv, fwd, 0.245, 0.068, 0.03, 0.024, "plastic_black", 3))
    p.append(pad("glass", c + fwd * 0.0155, EY, upv, fwd, 0.222, 0.05, 0.003, 0.018, mirror_glass(), 3))
    p.append(pad("day_night_tab", c - upv * 0.039 + fwd * 0.004, EY, upv, fwd, 0.03, 0.014, 0.01, 0.004, "plastic_grey"))
    return p


def floor_z(x, y):
    F = IN["floor"]
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    z = F["z"] + F["toe_slope"] * np.maximum(0, F["toe_x"] - x)
    zh = np.interp(x, [1.36, 1.40, 1.88, 1.94], [F["z"], 0.272, 0.272, F["z"]])
    z = z + (np.maximum(zh, z) - z) * sstep((0.14 - np.abs(y - CY)) / 0.04)
    hx = F["heel_x"]
    z = np.maximum(z, np.interp(x, [hx, hx + 0.05, hx + 0.11], [F["z"], 0.34, 0.365]))
    ys = np.minimum(y, layout.W - y)
    return z + 0.075 * sstep((0.16 - ys) / 0.045) * (1 - sstep((x - (hx - 0.05)) / 0.06))


def _carpets():
    F = IN["floor"]
    x0, x1 = F["x"]
    e = F["edge_y"]
    h0, h1 = F["console_hole_x"]
    hw = IN["console"]["half_width"]
    fa, fb = F["front_hole_y"]
    ch = F["cable_hole"]
    xm = sorted({x0, h0, ch["x"], h1, x1})
    xs = []
    for a, b in zip(xm, xm[1:]):
        k = max(1, int(round((b - a) / 0.04)))
        xs += [a + (b - a) * i / k for i in range(k)]
    xs = np.array(xs + [xm[-1]])
    ym = [e, 0.16, CY - ch["half_width"], CY - 0.14, fa, CY - hw, CY + hw, fb, CY + 0.14, CY + ch["half_width"], layout.W - 0.16, layout.W - e]
    ys = []
    for a, b in zip(ym, ym[1:]):
        k = max(1, int(round((b - a) / 0.045)))
        ys += [a + (b - a) * i / k for i in range(k)]
    ys = np.array(ys + [ym[-1]])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z = floor_z(X, Y)
    P = np.stack([X, Y, Z], 2)
    C = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4
    cx, cy = C[:, :, 0], C[:, :, 1]
    hole = (cx > h0) & (cx < h1) & (np.abs(cy - CY) < hw)
    hole |= (cx < h0) & (cy > fa) & (cy < fb)
    hole |= (cx > ch["x"]) & (cx < h1) & (np.abs(cy - CY) < ch["half_width"])
    back = P.copy()
    back[:, :, 2] -= F["thickness"]
    p = [sheet("carpet", P, ~hole, carpet_cloth(), back)]
    zt = F["z"] + 0.0045
    R = mat("mat_rubber", (0.03, 0.03, 0.032), 0.0, 0.7)
    for s in (0, 1):
        ym_ = lambda y: layout.W - y if s else y
        p.append(box("mat_front", (1.415, ym_(0.395), zt), (0.45, 0.40, 0.006), R, 0.002))
        p.append(box("mat_rear", (2.07, ym_(0.43), zt), (0.17, 0.29, 0.006), R, 0.002))
    return p


def _liner_half(xs, off):
    probe = np.linspace(0.40, 0.70, 61)
    half = []
    for x in xs:
        Q = BV.top_points([(x, CY - d) for d in probe], offset=off)
        ok = (BV.sdf(Q) < -0.05) & (Q[:, 2] > Q[0, 2] - 0.09)
        bad = np.nonzero(~ok)[0]
        half.append(probe[bad[0] - 1] if len(bad) and bad[0] > 0 else probe[-1] if not len(bad) else 0.40)
    return np.array(half)


def _headliner():
    H = IN["headliner"]
    drop, th = H["drop"], H["thickness"]
    xa, xb = H["x"]
    K = H["console"]
    kx = K["x"][1] - 0.012
    ky = K["half_width"] - 0.01
    sr = np.array([(x, y) for x, y, z in BV.SUNROOF])
    gx0, gx1 = sr[:, 0].min() + 0.02, sr[:, 0].max() - 0.02
    hy = 0.39
    xmk = sorted({xa, kx, gx0, gx1, xb})
    xs = []
    for a, b in zip(xmk, xmk[1:]):
        k = max(1, int(round((b - a) / 0.05)))
        xs += [a + (b - a) * i / k for i in range(k)]
    xs = np.array(xs + [xmk[-1]])
    inner = np.arange(-13, 14) * 0.03
    half = _liner_half(xs, -(drop + th))
    fr = np.array([0.25, 0.5, 0.75, 1.0])
    rows = []
    for x, hmax in zip(xs, half):
        outer = hy + (max(hmax, hy + 0.02) - hy) * fr
        dys = np.concatenate([-outer[::-1], inner, outer])
        rows.append([(x, CY + d) for d in dys])
    n, m = len(rows), len(rows[0])
    flat = [q for r in rows for q in r]
    P = BV.top_points(flat, offset=-drop).reshape(n, m, 3)
    back = BV.top_points(flat, offset=-(drop + th)).reshape(n, m, 3)
    C = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4
    cx, dy = C[:, :, 0], np.abs(C[:, :, 1] - CY)
    hole = (cx > gx0) & (cx < gx1) & (dy < hy)
    hole |= (cx < kx) & (dy < ky)
    p = [sheet("liner", P, ~hole, liner_cloth(), back)]
    ring = [(gx0, CY - hy), (gx1, CY - hy), (gx1, CY + hy), (gx0, CY + hy), (gx0, CY - hy)]
    pts = []
    for (ax, ay), (bx_, by_) in zip(ring, ring[1:]):
        pts += [(ax + (bx_ - ax) * k / 6, ay + (by_ - ay) * k / 6) for k in range(6)]
    pts.append(ring[0])
    p.append(tube("sunroof_trim", [V(q) for q in BV.top_points(pts, offset=-(drop + th + 0.002))], 0.006, "plastic_grey", segs=6, caps=False))
    sy = IN["seat_front"]["y"]
    for y in (sy, layout.W - sy):
        a, b = roof_pt(1.70, y, -(drop + th + 0.014)), roof_pt(1.78, y, -(drop + th + 0.014))
        tan = (b - a).normalized()
        nrm = EY.cross(tan)
        if nrm.z < 0:
            nrm = -nrm
        c = (a + b) / 2
        p.append(pad("sun_visor", c, EY, tan, nrm, 0.30, 0.125, 0.016, 0.02, liner_cloth_solid(), 3))
        p.append(tube("visor_rod", [c - tan * 0.058 - EY * 0.17, c - tan * 0.058 + EY * 0.17], 0.004, "plastic_grey", segs=6))
        p.append(pad("vanity_mirror", c + nrm * 0.0095 + tan * 0.01, EY, tan, nrm, 0.17, 0.075, 0.003, 0.008, "plastic_grey"))
    return p


def _grab_handles():
    H = IN["headliner"]
    G = H["grab_handles"]
    off = -(H["drop"] + H["thickness"])
    p = []
    for x, right in ((G["front"], True), (G["rear"], False), (G["rear"], True)):
        hmax = float(_liner_half([x], off)[0])
        y = CY + (hmax - 0.035) * (1 if right else -1)
        ends = []
        for dx in (-G["half_len"], G["half_len"]):
            q = BV.top_points([(x + dx, y)], offset=off)
            nin = -V(BV.normal(q)[0])
            ends.append((V(q[0]), nin))
        nin = (ends[0][1] + ends[1][1]).normalized()
        for q, _ in ends:
            p.append(pad("grab_handle_base", q + nin * 0.006, EX, EX.cross(nin).normalized(), nin, 0.036, 0.026, 0.012, 0.006, "plastic_grey"))
        (a, _), (b, _) = ends
        t = (b - a).normalized()
        path = [a + nin * 0.008, a + nin * 0.03 + t * 0.025, (a + b) / 2 + nin * G["drop"], b + nin * 0.03 - t * 0.025, b + nin * 0.008]
        p.append(tube("grab_handle", curve(path, 4), 0.009, mat("grab_handle", (0.52, 0.51, 0.49), 0.0, 0.6), segs=8))
    return p


def _flat_board(name, xr, yr, z, th, margin, material, step=0.03, cut=None):
    xs = np.linspace(xr[0], xr[1], max(2, int(round((xr[1] - xr[0]) / step)) + 1))
    ys = np.linspace(yr[0], yr[1], max(2, int(round((yr[1] - yr[0]) / step)) + 1))
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    P = np.stack([X, Y, np.full(X.shape, z)], 2)
    back = P.copy()
    back[:, :, 2] -= th
    ok = BV.sdf(P.reshape(-1, 3)).reshape(X.shape) < -margin
    ok &= BV.sdf(back.reshape(-1, 3)).reshape(X.shape) < -margin
    keep = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]
    if cut is not None:
        C = (P[:-1, :-1] + P[1:, 1:]) / 2
        keep &= ~((C[:, :, 0] > cut[0]) & (np.minimum(C[:, :, 1], layout.W - C[:, :, 1]) < cut[1]))
    return sheet(name, P, keep, material, back), P, keep


def _parcel_shelf():
    S = IN["cargo"]["shelf"]
    board, P, keep = _flat_board("shelf", S["x"], (0.04, layout.W - 0.04), S["z"], S["thickness"], S["margin"],
                                 cover("parcel_shelf", (0.10, 0.10, 0.11), 0.9), cut=S["lamp_cut"])
    p = [board]
    rows = np.nonzero(keep.any(1))[0]
    i = rows[0]
    js = np.nonzero(keep[i])[0]
    for j in (js[0], js[-1] + 1):
        q = P[i, j]
        p.append(cyl("shelf_pivot", (q[0] + 0.02, q[1] + (0.012 if j == js[0] else -0.012), q[2] - S["thickness"] / 2), 0.008, 0.024,
                     "plastic_black", verts=12, axis="Y"))
    return p


def _cargo_floor():
    F = IN["cargo"]["floor"]
    board, P, keep = _flat_board("floor_board", F["x"], F["y"], F["z"], F["thickness"], 0.02,
                                 cover("cargo_floor", (0.12, 0.12, 0.13), 0.95), step=0.07)
    xe = P[np.nonzero(keep.any(1))[0][-1] + 1, 0, 0]
    return [board, box("floor_handle", (xe - 0.03, CY, F["z"] + 0.003), (0.03, 0.10, 0.006), "plastic_black", 0.002)]


def liner_cloth_solid():
    return mat("visor_cloth", (0.60, 0.59, 0.56), 0.0, 0.95)


def build():
    info = layout.parts("body")
    name = lambda k: info[k]["nombre_es"] if k in info else None
    out = [
        part("body.seat_front_left", _seat_front(False), name("body.seat_front_left")),
        part("body.seat_front_right", _seat_front(True), name("body.seat_front_right")),
        part("body.seat_rear", _seat_rear(), name("body.seat_rear")),
        part("body.dashboard", _dashboard(), name("body.dashboard")),
        part("body.center_console", _console(), name("body.center_console")),
        part("body.glove_box", _glove_box(), name("body.glove_box")),
        part("body.rearview_mirror", _mirror(), name("body.rearview_mirror")),
        part("body.carpets", _carpets(), name("body.carpets")),
        part("body.headliner", _headliner(), name("body.headliner")),
        part("body.grab_handles", _grab_handles(), name("body.grab_handles")),
        part("body.parcel_shelf", _parcel_shelf(), name("body.parcel_shelf")),
        part("body.cargo_floor", _cargo_floor(), name("body.cargo_floor")),
    ]
    for fk, front in (("front", True), ("rear", False)):
        for sk, right in (("left", False), ("right", True)):
            out.append(part(f"body.door_trim_{fk}_{sk}", _door_trim(front, right), name(f"body.door_trim_{fk}_{sk}")))
            out.append(part(f"body.window_regulator_{fk}_{sk}", _regulator(front, right), name(f"body.window_regulator_{fk}_{sk}")))
    return out
