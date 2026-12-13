import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector, Matrix
from lib.geo import mat, M, xray, lathe, box, cyl, tube, part
import layout
from parts import body_v2 as body

L, W = layout.L, layout.W
CY = W / 2


def _set(m, **kw):
    b = m.node_tree.nodes.get("Principled BSDF")
    if b is None:
        return m
    for k, v in kw.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m


def _glass(name, color, alpha, rough=0.05):
    return _set(mat(name, color, 0.0, rough), Alpha=alpha)


def _lens_clear():
    return _glass("lens_clear", (0.85, 0.92, 1.0), 0.16, 0.05)


def _lens_red():
    m = _glass("lens_red", (0.85, 0.03, 0.03), 0.62, 0.15)
    return _set(m, **{"Emission Color": (0.9, 0.05, 0.04, 1), "Emission Strength": 0.25})


def _lens_amber():
    m = _glass("lens_amber", (1.0, 0.50, 0.04), 0.6, 0.15)
    return _set(m, **{"Emission Color": (1.0, 0.45, 0.04, 1), "Emission Strength": 0.3})


def _chrome():
    return mat("lamp_reflector", (0.88, 0.89, 0.92), 0.55, 0.22)


def _ring_chrome():
    return mat("lamp_chrome_ring", (0.92, 0.93, 0.95), 0.9, 0.12)


def _bulb_glass():
    m = _glass("bulb_glass", (0.98, 0.96, 0.88), 0.75, 0.05)
    return _set(m, **{"Emission Color": (1.0, 0.92, 0.75, 1), "Emission Strength": 0.6})


def _led():
    m = mat("lamp_led_amber", (1.0, 0.55, 0.08), 0.0, 0.3)
    return _set(m, **{"Emission Color": (1.0, 0.5, 0.05, 1), "Emission Strength": 1.2})


def _housing():
    return xray("lamp_housing", (0.55, 0.60, 0.68), strength=0.55, lo=0.0, hi=0.6, blend=0.2)


def _obj(name, verts, faces, material, sharp=40):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(sharp))
    for m in (material if isinstance(material, list) else [material]):
        me.materials.append(M(m) if isinstance(m, str) else m)
    return bpy.data.objects.new(name, me)


def _place(o, origin, fwd, up=(0, 0, 1)):
    f = Vector(fwd).normalized()
    u = Vector(up)
    u = (u - f * u.dot(f)).normalized()
    r = f.cross(u)
    R = Matrix((r, f, u)).transposed()
    for v in o.data.vertices:
        v.co = Vector(origin) + R @ v.co
    return o


def _place_all(objs, origin, fwd, up=(0, 0, 1)):
    for o in objs:
        _place(o, origin, fwd, up)
    return objs


def _unit(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def _side(P, left):
    return np.asarray(P, dtype=float) if left else body.mirrored(P)


def _cast(C, D, dist):
    D = D / np.linalg.norm(D, axis=1, keepdims=True)
    S = body.project(C + D * dist[:, None], D, span=0.12)
    return S, D


def _domed_lamp(name, outline, center, depth, bulge=0.006, lift=0.004, rings=6, n=64, split=None,
                mats=None, shrink=0.65):
    c_s = body.snap(np.asarray(center, dtype=float)[None])[0]
    C = c_s - body.normal(c_s[None])[0] * depth
    idx = np.linspace(0, len(outline), n, endpoint=False).astype(int)
    bnd = outline[idx]
    V = bnd - C
    dist_b = np.linalg.norm(V, axis=1)
    db = V / dist_b[:, None]
    dc = _unit(c_s - C)
    dist_c = np.linalg.norm(c_s - C)
    dirs, dists, frac = [dc], [dist_c], [0.0]
    for k in range(1, rings + 1):
        t = k / rings
        for i in range(n):
            dirs.append(_unit(dc * (1 - t) + db[i] * t))
            dists.append(dist_c * (1 - t) + dist_b[i] * t)
            frac.append(t)
    P, D = _cast(C, np.array(dirs), np.array(dists))
    Nn = body.normal(P)
    frac = np.array(frac)
    P = P + Nn * (lift + bulge * (1 - frac ** 2))[:, None]
    faces = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for k in range(rings - 1):
        a0, b0 = 1 + k * n, 1 + (k + 1) * n
        for i in range(n):
            i2 = (i + 1) % n
            faces.append([a0 + i, b0 + i, b0 + i2, a0 + i2])
    lens = _obj(name + "_lens", P.tolist(), faces, list(mats or [_lens_clear()]))
    if split is not None:
        co, no = split
        bm = bmesh.new()
        bm.from_mesh(lens.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no)
        for f in bm.faces:
            f.material_index = 1 if Vector(no).dot(f.calc_center_median() - Vector(co)) > 0 else 0
        bm.to_mesh(lens.data)
        bm.free()
    edge = P[1 + (rings - 1) * n:]
    back = C + (edge - C) * shrink
    hv = edge.tolist() + back.tolist() + [C.tolist()]
    hf = []
    for i in range(n):
        i2 = (i + 1) % n
        hf.append([i, i2, n + i2, n + i])
        hf.append([n + i, n + i2, 2 * n])
    housing = _obj(name + "_housing", hv, hf, _housing())
    bez = tube(name + "_bezel", [Vector(p) for p in np.vstack([edge, edge[:1]])], 0.0035, "plastic_grey", segs=5)
    return [lens, housing, bez], C


def _inside(p, C, depth):
    s = body.snap(np.asarray(p, dtype=float)[None])[0]
    d = _unit(C - s)
    return s + d * depth, -d


def _reflector(r_in, r_out, f, segs=40):
    prof = []
    for k in range(9):
        r = r_in + (r_out - r_in) * k / 8
        prof.append((r, r * r / (4 * f) - r_in * r_in / (4 * f)))
    outer = [(r + 0.002, y - 0.002) for r, y in reversed(prof)]
    return lathe("refl", prof + outer, _chrome(), segs)


def _bulb(kind):
    g = _bulb_glass()
    parts = []
    if kind == "H4":
        parts.append(lathe("glass", [(0.0001, 0.014), (0.0055, 0.016), (0.0058, 0.030), (0.0055, 0.046),
                                     (0.003, 0.050), (0.0001, 0.051)], g, 20))
        parts.append(lathe("cap", [(0.0001, 0.0455), (0.0045, 0.0455), (0.0045, 0.0515), (0.0001, 0.052)],
                           "paint_black", 16))
        parts.append(lathe("flange", [(0.004, 0.006), (0.019, 0.006), (0.019, 0.010), (0.010, 0.012),
                                      (0.0065, 0.016), (0.004, 0.016)], "brass", 28))
        for a in (0.0, 2.1, 4.2):
            parts.append(box("tab", (0.021 * math.cos(a), 0.008, 0.021 * math.sin(a)), (0.006, 0.003, 0.006),
                             "brass", 0.0005))
        parts.append(cyl("base", (0, -0.006, 0), 0.012, 0.024, "plastic_black", 20))
        parts.append(box("plug", (0, -0.026, 0.0), (0.020, 0.018, 0.012), "plastic_black", 0.002))
    elif kind == "H27":
        parts.append(lathe("glass", [(0.0001, 0.012), (0.0045, 0.013), (0.0048, 0.024), (0.0045, 0.032),
                                     (0.0025, 0.035), (0.0001, 0.0355)], g, 18))
        parts.append(lathe("flange", [(0.003, 0.006), (0.0145, 0.006), (0.0145, 0.009), (0.006, 0.010),
                                      (0.005, 0.013), (0.003, 0.013)], "zinc", 24))
        parts.append(box("key", (0.016, 0.0075, 0), (0.005, 0.003, 0.004), "zinc", 0.0005))
        parts.append(cyl("base", (0, -0.002, 0), 0.008, 0.016, "plastic_black", 16))
        parts.append(box("plug", (0, -0.016, 0.0), (0.014, 0.014, 0.010), "plastic_black", 0.002))
    elif kind in ("P21W", "P21/5W", "PY21W"):
        g = M("lamp_amber") if kind == "PY21W" else g
        parts.append(lathe("glass", [(0.0001, 0.016), (0.008, 0.018), (0.013, 0.028), (0.012, 0.036),
                                     (0.006, 0.042), (0.0001, 0.043)], g, 20))
        parts.append(cyl("cap", (0, 0.008, 0), 0.0076, 0.018, "zinc", 16))
        parts.append(cyl("socket", (0, -0.006, 0), 0.0135, 0.016, "plastic_black", 16))
        for s in (-1, 1):
            parts.append(box("tab", (s * 0.015, -0.006, 0), (0.008, 0.010, 0.006), "plastic_black", 0.001))
    elif kind in ("W5W", "W10W", "W16W"):
        r, ln = {"W5W": (0.0045, 0.016), "W10W": (0.0055, 0.020), "W16W": (0.0075, 0.028)}[kind]
        parts.append(lathe("glass", [(0.0001, 0.006), (r * 0.8, 0.007), (r, 0.006 + ln * 0.5),
                                     (r * 0.7, 0.006 + ln), (0.0001, 0.007 + ln)], g, 16))
        parts.append(box("wedge", (0, 0.002, 0), (0.008, 0.008, 0.003), g, 0.0005))
        parts.append(cyl("socket", (0, -0.006, 0), 0.0095, 0.014, "plastic_black", 14))
    elif kind == "festoon":
        parts.append(cyl("glass", (0, 0, 0), 0.005, 0.026, g, 12, axis="X"))
        for s in (-1, 1):
            parts.append(cyl("capf", (s * 0.016, 0, 0), 0.0045, 0.008, "zinc", 12, axis="X"))
    return parts


def _lamp_unit(origin, fwd, kind, r_in, r_out, f, up=(0, 0, 1)):
    return _place_all([_reflector(r_in, r_out, f)] + _bulb(kind), origin, fwd, up)


def _headlamp_frame(left):
    return _domed_lamp("hl", _side(body.headlamp_outline(), left), _side(body.HEADLAMP_CENTER, left), 0.13,
                       bulge=0.008)


def _headlamp(left):
    side = "left" if left else "right"
    parts, C = _headlamp_frame(left)
    p, d = _inside(_side((0.15, 0.245, 0.765), left), C, 0.075)
    fwd = _unit(d * 0.35 + np.array([-1.0, 0, 0]) * 0.65)
    parts += _lamp_unit(p, fwd, "H4", 0.013, 0.064, 0.022)
    parts += _place_all([lathe("dust_cap", [(0.0001, -0.075), (0.036, -0.075), (0.040, -0.062), (0.040, -0.046),
                                            (0.030, -0.040), (0.0001, -0.040)], "rubber", 24)], p, fwd)
    p2, d2 = _inside(_side((0.30, 0.165, 0.845), left), C, 0.045)
    fwd2 = _unit(d2 * 0.4 + np.array([-1.0, 0, 0]) * 0.6)
    parts += _lamp_unit(p2, fwd2, "W5W", 0.006, 0.020, 0.010)
    return part(f"lighting.headlamp_{side}", parts, layout.info(f"lighting.headlamp_{side}")["nombre_es"])


def _turn_front(left):
    side = "left" if left else "right"
    C = _headlamp_frame_center(left)
    p, d = _inside(_side((0.115, 0.36, 0.73), left), C, 0.05)
    fwd = _unit(d * 0.4 + np.array([-1.0, 0, 0]) * 0.6)
    parts = _lamp_unit(p, fwd, "PY21W", 0.010, 0.030, 0.012)
    parts += _place_all([lathe("cup_rim", [(0.030, 0.021), (0.033, 0.021), (0.033, 0.025), (0.030, 0.025)],
                               _lens_amber(), 24)], p, fwd)
    return part(f"lighting.turn_signal_front_{side}", parts,
                layout.info(f"lighting.turn_signal_front_{side}")["nombre_es"])


def _headlamp_frame_center(left):
    c = _side(body.HEADLAMP_CENTER, left)
    s = body.snap(np.asarray(c, dtype=float)[None])[0]
    return s - body.normal(s[None])[0] * 0.13


def _inside_poly(y, z, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        (y1, z1), (y2, z2) = poly[i], poly[(i + 1) % n]
        if (z1 > z) != (z2 > z) and y < y1 + (z - z1) * (y2 - y1) / (z2 - z1):
            inside = not inside
    return inside


def _ray_poly(o, d, poly):
    best = None
    n = len(poly)
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n])
        e = b - a
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        w = a - o
        t = (w[0] * e[1] - w[1] * e[0]) / den
        u = (w[0] * d[1] - w[1] * d[0]) / den
        if t > 0 and 0 <= u <= 1 and (best is None or t < best):
            best = t
    return o + d * best


def _fog_bezel(poly, c, r, n=48, rings=3):
    o = np.array([c[1], c[2]])
    r_in = r + 0.006
    yz = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = np.array([math.cos(a), math.sin(a)])
        out = _ray_poly(o, d, poly) - d * 0.002
        for k in range(rings + 1):
            t = k / rings
            yz.append(tuple(o + d * r_in * (1 - t) + out * t - o * t))
    Q = body.front_points(yz, 0.0015)
    F = []
    for i in range(n):
        i2 = (i + 1) % n
        for k in range(rings):
            F.append([i * (rings + 1) + k, i * (rings + 1) + k + 1, i2 * (rings + 1) + k + 1, i2 * (rings + 1) + k])
    parts = [_obj("frame_plate", Q.tolist(), F, "plastic_black")]
    zs = [q[1] for q in poly]
    ys = [q[0] for q in poly]
    for z in np.arange(min(zs) + 0.014, max(zs) - 0.008, 0.019):
        run = []
        for y in np.linspace(min(ys), max(ys), 40):
            ok = _inside_poly(y, z, poly) and math.hypot(y - o[0], z - o[1]) > r + 0.012
            if ok:
                run.append((y, z))
            if (not ok or y == max(ys)) and len(run) > 2:
                Q = body.front_points(run[1:-1] if len(run) > 4 else run, 0.004)
                parts.append(tube("slat", [Vector(p) for p in Q], 0.0022, "plastic_black", segs=6))
            if not ok:
                run = []
    return parts


def _fog(left):
    side = "left" if left else "right"
    c = _side(body.FOGLAMP["center"], left)
    n = np.array(body.FOGLAMP["normal"], dtype=float)
    if not left:
        n[1] = -n[1]
    n = _unit(n)
    r = body.FOGLAMP["radius"]
    c = body.project(c[None], -n, span=0.05)[0]
    parts = [
        lathe("lens", [(0.0001, 0.007), (0.018, 0.006), (r - 0.003, 0.003), (r, 0.0), (r, -0.004),
                       (0.0001, -0.004)], _lens_clear(), 40),
        lathe("chrome_ring", [(r, 0.004), (r + 0.007, 0.004), (r + 0.008, 0.0), (r + 0.007, -0.006),
                              (r, -0.006)], _ring_chrome(), 40),
        lathe("body", [(r + 0.003, -0.006), (r + 0.004, -0.030), (r - 0.002, -0.055), (0.018, -0.068),
                       (0.0001, -0.070), (0.0001, -0.006)], _housing(), 32),
    ]
    refl = _reflector(0.009, r - 0.004, 0.013)
    for v in refl.data.vertices:
        v.co.y -= 0.044
    parts.append(refl)
    bulb = _bulb("H27")
    for b in bulb:
        for v in b.data.vertices:
            v.co.y -= 0.050
    parts += bulb
    for s in (-1, 1):
        parts.append(box("tab", (s * (r + 0.010), -0.035, 0), (0.014, 0.024, 0.010), "plastic_black", 0.002))
    _place_all(parts, c, n)
    edge = _side(body.fog_frame_outline(), left)
    poly = [(q[1], q[2]) for q in edge]
    parts += _fog_bezel(poly, c, r)
    edge = edge + body.normal(edge) * 0.002
    parts.append(tube("frame_rim", [Vector(p) for p in np.vstack([edge, edge[:1]])], 0.004, "plastic_black", segs=6))
    return part(f"lighting.fog_lamp_front_{side}", parts, layout.info(f"lighting.fog_lamp_front_{side}")["nombre_es"])


def _side_repeater(left):
    side = "left" if left else "right"
    c, r, s = body.mirror_frame(left)
    dz = -0.028
    pts = []
    for k in range(9):
        u = 0.15 + 0.75 * k / 8
        dy = s * u * r[1]
        q = 1 - u * u - (dz / r[2]) ** 2
        pts.append(np.array([c[0] - r[0] * math.sqrt(max(q, 0.0)) - 0.002, c[1] + dy, c[2] + dz]))
    nrm = _unit([-0.85, s * 0.35, -0.4])
    parts = [
        tube("lens", [Vector(p) for p in pts], 0.0055, _lens_amber(), segs=10),
        tube("housing", [Vector(p - nrm * 0.008) for p in pts], 0.0065, _housing(), segs=10),
        tube("board", [Vector(p - nrm * 0.006) for p in pts[1:-1]], 0.0022, "pcb", segs=6),
    ]
    for p in pts[1:-1]:
        parts.append(box("led", tuple(p - nrm * 0.003), (0.004, 0.004, 0.003), _led(), 0.0005))
    return part(f"lighting.side_repeater_{side}", parts, layout.info(f"lighting.side_repeater_{side}")["nombre_es"])


def _tail(left):
    side = "left" if left else "right"
    parts, C = _domed_lamp("tl", _side(body.taillamp_outline(), left), _side(body.TAILLAMP_CENTER, left), 0.10,
                           bulge=0.005, split=((3.40, CY, 0.975), (-0.25, 0, 1.0)), mats=[_lens_red(), _lens_amber()])
    back = np.array([1.0, 0, 0])
    for q, kind, depth in (((3.345, 0.19, 1.035), "P21W", 0.050), ((3.44, 0.175, 0.86), "P21/5W", 0.050)):
        p, d = _inside(_side(q, left), C, depth)
        fwd = _unit(d * 0.5 + back * 0.5)
        parts += _lamp_unit(p, fwd, kind, 0.010, 0.026, 0.011)
    pc = C + (body.snap(_side(body.TAILLAMP_CENTER, left)[None])[0] - C) * 0.15
    parts += _place_all([box("bulb_plate", (0, 0, 0), (0.05, 0.008, 0.20), _housing(), 0.004)], pc, back)
    return part(f"lighting.tail_lamp_{side}", parts, layout.info(f"lighting.tail_lamp_{side}")["nombre_es"])


def _rear_grid(y0, y1, z0, z1, ny, nz, offset):
    pts = [(y, z) for z in np.linspace(z0, z1, nz) for y in np.linspace(y0, y1, ny)]
    Q = body.rear_points(pts, offset)
    faces = [[j * ny + i, j * ny + i + 1, (j + 1) * ny + i + 1, (j + 1) * ny + i]
             for j in range(nz - 1) for i in range(ny - 1)]
    return Q, faces


def _rear_bumper_lamp(left):
    side = "left" if left else "right"
    R = np.array(body.REAR_BUMPER_LAMP)
    y0, y1 = R[:, 1].min(), R[:, 1].max()
    z0, z1 = R[:, 2].min(), R[:, 2].max()
    if not left:
        y0, y1 = W - y1, W - y0
    zs = z0 + (z1 - z0) * 0.38
    parts = []
    for name, za, zb, m in (("lens_red", zs + 0.003, z1, _lens_red()), ("lens_clear", z0, zs - 0.003, _lens_clear())):
        Q, F = _rear_grid(y0, y1, za, zb, 5, 4, 0.003)
        parts.append(_obj(name, Q.tolist(), F, m))
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    ring = body.rear_points([(y0 - 0.010, z0 - 0.012), (y1 + 0.010, z0 - 0.012), (y1 + 0.010, z1 + 0.012),
                             (y0 - 0.010, z1 + 0.012)], 0.002)
    parts.append(tube("molding", [Vector(p) for p in np.vstack([ring, ring[:1]])], 0.006, "plastic_black", segs=6))
    mid = body.rear_points([(y0, zs), (y1, zs)], 0.003)
    parts.append(tube("divider", [Vector(p) for p in mid], 0.0025, "plastic_black", segs=6))
    c = body.rear_points([(cy, cz)])[0]
    parts.append(box("housing", tuple(c + np.array([-0.032, 0, 0])), (0.055, y1 - y0 + 0.008, z1 - z0 + 0.008),
                     _housing(), 0.006))
    prism = body.rear_points([(cy, (zs + z1) / 2)])[0]
    for k in range(-2, 3):
        parts.append(box("prism", tuple(prism + np.array([-0.008, 0, k * 0.018])), (0.002, y1 - y0 - 0.02, 0.010),
                         _lens_red(), 0.0008))
    pr = body.rear_points([(cy, (z0 + zs) / 2)])[0]
    parts += _lamp_unit(pr + np.array([-0.040, 0, 0]), (1, 0, 0), "W16W", 0.006, 0.022, 0.009)
    return part(f"lighting.rear_bumper_lamp_{side}", parts,
                layout.info(f"lighting.rear_bumper_lamp_{side}")["nombre_es"])


def _hmsl():
    R = np.array(body.BRAKE_LIGHT_3RD)
    y0, y1 = R[:, 1].min(), R[:, 1].max()
    z0, z1 = R[:, 2].min(), R[:, 2].max()
    ny, nz = 14, 4
    pts = np.array([(3.0, y, z) for z in np.linspace(z0, z1, nz) for y in np.linspace(y0, y1, ny)])
    Q = body.project(pts, (1, 0, 0), span=0.45) + np.array([0.003, 0, 0])
    F = [[j * ny + i, j * ny + i + 1, (j + 1) * ny + i + 1, (j + 1) * ny + i]
         for j in range(nz - 1) for i in range(ny - 1)]
    parts = [_obj("lens", Q.tolist(), F, _lens_red())]
    cx = Q[:, 0].mean()
    cz = (z0 + z1) / 2
    parts.append(box("housing", (cx - 0.020, (y0 + y1) / 2, cz), (0.034, y1 - y0 + 0.006, z1 - z0 + 0.006),
                     _housing(), 0.004))
    for t in (0.3, 0.7):
        y = y0 + (y1 - y0) * t
        parts += _lamp_unit((cx - 0.030, y, cz), (1, 0, 0), "W5W", 0.005, 0.011, 0.006)
    return part("lighting.high_mount_stop_lamp", parts, layout.info("lighting.high_mount_stop_lamp")["nombre_es"])


def _plate_lamps():
    parts = []
    ztop = max(z for _, z in body.PLATE_REAR_YZ)
    for s in (-1, 1):
        y = CY + s * 0.20
        p = body.rear_points([(y, ztop + 0.006)])[0]
        nrm = body.normal(p[None])[0]
        c = p - nrm * 0.014
        parts.append(box("housing", tuple(c), (0.028, 0.065, 0.024), "plastic_black", 0.004))
        parts.append(box("lens", tuple(c + np.array([0.006, 0, -0.012])), (0.018, 0.055, 0.004), _lens_clear(), 0.0015))
        parts += _place_all(_bulb("W5W"), c + np.array([0.0, 0, 0.004]), (0, 0, -1), (1, 0, 0))
    return part("lighting.license_plate_lamps", parts, layout.info("lighting.license_plate_lamps")["nombre_es"])


def _roof_frame(x0, x1, off):
    a, b = (Vector(tuple(q)) for q in body.top_points([(x0, CY), (x1, CY)], offset=off))
    tan = (b - a).normalized()
    nrm = Vector((0, 1, 0)).cross(tan)
    if nrm.z > 0:
        nrm = -nrm
    return (a + b) / 2, tan, nrm


def _interior():
    from parts.interior import pad
    parts = []
    H = layout.INTERIOR["headliner"]
    K = H["console"]
    x0, x1 = K["x"]
    hw, dep = K["half_width"], K["depth"]
    O, tan, nrm = _roof_frame(x0, x1, -(H["drop"] + H["thickness"]))
    EY = Vector((0, 1, 0))
    c = O + nrm * (dep / 2 + 0.001)
    parts.append(pad("overhead_console", c, EY, tan, nrm, 2 * hw, x1 - x0, dep, 0.015, "plastic_grey", 3))
    zb = O + nrm * (dep + 0.001)
    for s in (-1, 1):
        q = zb + EY * (s * 0.068) - tan * 0.008
        parts.append(pad("map_lens", q + nrm * 0.002, EY, tan, nrm, 0.062, 0.052, 0.004, 0.006, _lens_clear()))
        parts += _place_all(_bulb("W10W"), tuple(q - nrm * 0.003), tuple(-nrm), tuple(tan))
    parts.append(box("door_switch", tuple(zb - tan * 0.036 + nrm * 0.003), (0.012, 0.032, 0.006), "plastic_black", 0.002))
    lv = zb + tan * 0.018 + nrm * 0.006
    parts.append(pad("sunroof_switch", lv, EY, tan, nrm, 0.022, 0.034, 0.012, 0.005, "plastic_black"))
    cx, cz = layout.REAR_AXLE_X + 0.115, 0.86
    cyy = float(body.side_points([(cx, cz)], True)[0][1]) + 0.085
    parts.append(box("cargo_housing", (cx, cyy, cz), (0.07, 0.018, 0.03), "plastic_grey", 0.004))
    parts.append(box("cargo_lens", (cx, cyy + 0.010, cz), (0.055, 0.004, 0.02), _lens_clear(), 0.0015))
    parts += _place_all(_bulb("festoon"), (cx, cyy + 0.002, cz), (0, 1, 0), (0, 0, 1))
    return part("lighting.interior_lamps", parts, layout.info("lighting.interior_lamps")["nombre_es"])


def _dome():
    from parts.interior import pad
    parts = []
    H = layout.INTERIOR["headliner"]
    dx = max(x for x, _, _ in body.SUNROOF) + 0.11
    O, tan, nrm = _roof_frame(dx - 0.04, dx + 0.04, -(H["drop"] + H["thickness"] + 0.002))
    EY = Vector((0, 1, 0))
    parts.append(pad("dome_base", O + nrm * 0.006, EY, tan, nrm, 0.15, 0.08, 0.012, 0.012, "plastic_grey", 3))
    parts.append(pad("dome_lens", O + nrm * 0.014, EY, tan, nrm, 0.12, 0.06, 0.006, 0.01, _lens_clear(), 3))
    parts += _place_all(_bulb("festoon"), tuple(O + nrm * 0.006), (0, 0, -1), (0, 1, 0))
    parts.append(box("dome_switch", tuple(O + nrm * 0.013 + EY * 0.068), (0.018, 0.010, 0.006), "plastic_black", 0.002))
    info = layout.parts("lighting").get("lighting.dome_lamp", {})
    return part("lighting.dome_lamp", parts, info.get("nombre_es"))


def build():
    objs = []
    for left in (True, False):
        objs += [_headlamp(left), _turn_front(left), _fog(left), _side_repeater(left), _tail(left),
                 _rear_bumper_lamp(left)]
    objs += [_hmsl(), _plate_lamps(), _interior(), _dome()]
    ids = set(layout.parts("lighting")) - set(layout.CONTROLS["ids"])
    names = {o.name for o in objs}
    missing = ids - names
    if missing:
        raise RuntimeError(f"faltan piezas de iluminación: {sorted(missing)}")
    for o in objs:
        o["system"] = "lighting"
    return objs
