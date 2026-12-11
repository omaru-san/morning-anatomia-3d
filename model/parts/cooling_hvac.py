import math
import bmesh
from mathutils import Vector
from lib.geo import lathe, box, cyl, tube, curve, part, mat, _to_obj
import layout

FIN = mat("rad_fin", (0.55, 0.57, 0.59), 0.7, 0.55)
COND_FIN = mat("cond_fin", (0.16, 0.17, 0.18), 0.6, 0.55)
TANK = mat("rad_tank", (0.06, 0.06, 0.065), 0.0, 0.5)
CASE = mat("hvac_case", (0.17, 0.18, 0.19), 0.0, 0.6)
RES = mat("reservoir", (0.88, 0.88, 0.84), 0.0, 0.3)
COOLANT = mat("coolant", (0.10, 0.55, 0.25), 0.0, 0.3)
CAP_BLUE = mat("cap_low", (0.10, 0.25, 0.65), 0.0, 0.5)
CAP_RED = mat("cap_high", (0.65, 0.08, 0.06), 0.0, 0.5)

IF = layout.INTERFACES
FW = layout.FIREWALL_X
CABIN_D = Vector((FW - 0.980, 0.0, 0.0))
FRONT_D = Vector(layout.ENVELOPES["cooling.radiator"]["center"]) - Vector((0.25, 0.7975, 0.49))

BELT_Y0, BELT_Y1 = IF["belt_width_y"]
TIMING_FACE_Y = IF["timing_cover_face_y"]
WP = IF["pulley_water_pump"]
COMP = IF["ac_compressor_body"]
COMP_PUL = IF["pulley_ac_compressor"]
CO = IF["coolant_outlet"]
TH = IF["thermostat_housing"]
RES_LO, RES_HI = layout.bounds("cooling.coolant_reservoir")
RES_CAP = Vector(IF["coolant_reservoir_cap"])

RAD_IN = Vector((0.296, 0.545, 0.625)) + FRONT_D
RAD_OUT = Vector((0.296, 1.052, 0.345)) + FRONT_D
RAD_OVF = Vector((0.292, 0.552, 0.688)) + FRONT_D
COND_IN = Vector((0.215, 1.084, 0.635)) + FRONT_D
COND_OUT = Vector((0.215, 1.084, 0.370)) + FRONT_D

CO_PAD = 0.010
CO_Y = CO["face_y"] - CO_PAD - 0.011
CO_UP_A = Vector((CO["center"][0] - 0.006, CO_Y - 0.001, CO["center"][2] + 0.032))
CO_UP_D = Vector((-1.0, 0.11, 0.7)).normalized()
CO_UP_B = CO_UP_A + CO_UP_D * 0.040
HEATER_Z = (CO["center"][2] + 0.032, CO["center"][2] - 0.020)
HEATER_NIPS = [(Vector((CO["center"][0] + 0.010, CO_Y, CO["center"][2] + 0.040)), Vector((0.55, 0.0, 0.835)).normalized(),
                (0.830, 0.684, 0.700)),
               (Vector((CO["center"][0] + 0.010, CO_Y, CO["center"][2] - 0.028)), Vector((0.9, 0.0, -0.44)).normalized(),
                (0.830, 0.684, 0.600))]
HEATER_NIP_L = 0.040
HEATER_Y = 0.690

TH_NIP_X = TH["face_x"] - 0.072
RES_NIP = Vector((RES_LO[0] - 0.012, RES_LO[1] + 0.030, RES_LO[2] + 0.022))

COMP_X, COMP_Z = COMP["axis_xz"]
COMP_R = COMP["r"]
PORT_D = Vector((COMP_X - 0.060, COMP["y"][0] + 0.030, COMP_Z + 0.030))
PORT_S = Vector((COMP_X - 0.060, COMP["y"][0] + 0.040, COMP_Z - 0.027))

TXV = Vector((FW + 0.012, 1.010, 0.715))
SUCTION_END = Vector((FW - 0.025, 1.000, 0.700))
LIQUID_END = Vector((FW - 0.025, 1.020, 0.732))
LINE_Z = 0.748


def _xf(o, fn):
    for v in o.data.vertices:
        v.co = fn(Vector(v.co))
    return o


def _move(o, c):
    return _xf(o, lambda p: p + Vector(c))


def _front(pieces):
    return [_move(o, FRONT_D) for o in pieces]


def _cabin(pieces):
    return [_move(o, CABIN_D) for o in pieces]


def _rot_y(o, ang, pivot):
    ca, sa = math.cos(ang), math.sin(ang)
    px, pz = pivot[0], pivot[2]

    def f(p):
        x, z = p.x - px, p.z - pz
        return Vector((px + x * ca - z * sa, p.y, pz + x * sa + z * ca))
    return _xf(o, f)


def _rot_z(o, ang, pivot):
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = pivot[0], pivot[1]

    def f(p):
        x, y = p.x - px, p.y - py
        return Vector((px + x * ca - y * sa, py + x * sa + y * ca, p.z))
    return _xf(o, f)


_AXES = {
    "Y": lambda p: p,
    "-Y": lambda p: Vector((-p.x, -p.y, p.z)),
    "X": lambda p: Vector((p.y, -p.x, p.z)),
    "-X": lambda p: Vector((-p.y, p.x, p.z)),
    "Z": lambda p: Vector((p.x, -p.z, p.y)),
    "-Z": lambda p: Vector((p.x, p.z, -p.y)),
}


def rlathe(name, profile, material, center, axis="Y", segs=48):
    o = lathe(name, profile, material, segs)
    rot = _AXES[axis]
    c = Vector(center)
    return _xf(o, lambda p: rot(p) + c)


def seg(name, a, b, r, material, segs=16):
    return tube(name, [Vector(a), Vector(b)], r, material, segs)


def hose(name, pts, r, material="hose", samples=6, segs=14, clamps=True):
    pts = [Vector(p) for p in pts]
    out = [tube(name, curve(pts, samples), r, material, segs)]
    if clamps:
        for a, b in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            d = (b - a).normalized()
            c = a + d * 0.014
            out.append(seg(name + "_clamp", c - d * 0.005, c + d * 0.005, r * 1.15, "steel", segs))
    return out


def mesh(name, verts, faces, material):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    return _to_obj(name, bm, material)


def prism_z(name, poly, z0, z1, material):
    n = len(poly)
    verts = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    faces = [list(range(n)), list(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return mesh(name, verts, faces, material)


def plate_with_hole(name, x0, x1, yc, zc, ylo, yhi, zlo, zhi, rc, material, n=64):
    angs = {2 * math.pi * k / n for k in range(n)}
    for cy_, cz_ in ((yhi, zhi), (ylo, zhi), (ylo, zlo), (yhi, zlo)):
        angs.add(math.atan2(cz_ - zc, cy_ - yc) % (2 * math.pi))
    angs = sorted(angs)
    m = len(angs)
    verts = []
    for x in (x0, x1):
        for a in angs:
            dy, dz = math.cos(a), math.sin(a)
            verts.append((x, yc + rc * dy, zc + rc * dz))
        for a in angs:
            dy, dz = math.cos(a), math.sin(a)
            ts = []
            if abs(dy) > 1e-9:
                ts.append(((yhi if dy > 0 else ylo) - yc) / dy)
            if abs(dz) > 1e-9:
                ts.append(((zhi if dz > 0 else zlo) - zc) / dz)
            t = min(ts)
            verts.append((x, yc + t * dy, zc + t * dz))
    faces = []
    for k in range(m):
        k2 = (k + 1) % m
        fi, fo, bi, bo = k, m + k, 2 * m + k, 3 * m + k
        fi2, fo2, bi2, bo2 = k2, m + k2, 2 * m + k2, 3 * m + k2
        faces += [(fi, fi2, fo2, fo), (bi, bo, bo2, bi2), (fi, bi, bi2, fi2), (fo, fo2, bo2, bo)]
    return mesh(name, verts, faces, material)


def fan_blade(name, c, phi0, material, r0=0.046, r1=0.150, nr=7, nc=6, thick=0.0032):
    cx, cy, cz = c
    verts = []
    for layer in (-1, 1):
        for i in range(nr):
            t = i / (nr - 1)
            r = r0 + (r1 - r0) * t
            chord = 0.050 + 0.050 * t
            pitch = math.radians(40 - 20 * t)
            phi = phi0 + 0.40 * t * t
            half = chord / (2 * r) * math.cos(pitch)
            for j in range(nc):
                s = -1 + 2 * j / (nc - 1)
                th = phi + s * half
                xo = s * chord / 2 * math.sin(pitch) - 0.004 * (1 - s * s) + layer * thick / 2
                verts.append((cx + xo, cy + r * math.cos(th), cz + r * math.sin(th)))

    def idx(l, i, j):
        return l * nr * nc + i * nc + j
    faces = []
    for i in range(nr - 1):
        for j in range(nc - 1):
            faces.append((idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1)))
            faces.append((idx(1, i, j), idx(1, i, j + 1), idx(1, i + 1, j + 1), idx(1, i + 1, j)))
    ring = [(0, j) for j in range(nc)] + [(i, nc - 1) for i in range(1, nr)] + \
           [(nr - 1, j) for j in range(nc - 2, -1, -1)] + [(i, 0) for i in range(nr - 2, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        faces.append((idx(0, *a), idx(0, *b), idx(1, *b), idx(1, *a)))
    return mesh(name, verts, faces, material)


def ribbed_pulley(r_out, width, ribs, r_hub=0.012):
    prof = [(r_hub, 0.0), (r_out - 0.006, 0.0), (r_out - 0.006, 0.002)]
    step = (width - 0.004) / ribs
    for k in range(ribs):
        y = 0.002 + k * step
        prof += [(r_out, y + step * 0.25), (r_out - 0.003, y + step * 0.5), (r_out, y + step * 0.75)]
    prof += [(r_out - 0.006, width - 0.002), (r_out - 0.006, width), (r_hub, width)]
    return prof


def radiator():
    e = layout.ENVELOPES["cooling.radiator"]
    cx = e["center"][0]
    yl, yr = 0.565, 1.030
    zb, zt = 0.318, 0.662
    ym, yw = (yl + yr) / 2, yr - yl
    p = [box("core", (cx, ym, (zb + zt) / 2), (0.020, yw, zt - zb), FIN, 0)]
    n = 38
    for k in range(n):
        z = zb + 0.004 + k * (zt - zb - 0.008) / (n - 1)
        p.append(box("tube", (cx, ym, z), (0.026, yw, 0.0024), "aluminium", 0))
    for z in (zb - 0.003, zt + 0.003):
        p.append(box("plate", (cx, ym, z), (0.028, yw, 0.006), "aluminium", 0.001))
    for yc, sgn in ((0.5440, -1), (1.0510, 1)):
        p.append(box("tank", (cx, yc, 0.49), (0.034, 0.040, 0.376), TANK, 0.010))
        p.append(box("header", (cx, yc - sgn * 0.0195, 0.49), (0.036, 0.006, 0.362), "aluminium", 0.001))
        for z in (0.36, 0.43, 0.50, 0.57, 0.64):
            p.append(box("rib", (cx + 0.016, yc, z), (0.006, 0.036, 0.004), TANK, 0.001))
            p.append(box("rib", (cx - 0.016, yc, z), (0.006, 0.036, 0.004), TANK, 0.001))
        p.append(cyl("pin_lo", (cx, yc, 0.290), 0.008, 0.024, "rubber", 16, axis="Z"))
        p.append(box("lug", (cx, yc, 0.684), (0.020, 0.030, 0.012), TANK, 0.003))
        p.append(cyl("pin_hi", (cx, yc, 0.696), 0.007, 0.016, "rubber", 16, axis="Z"))
    p.append(cyl("neck_boss", (cx, 0.552, 0.684), 0.021, 0.016, TANK, 32, axis="Z"))
    p.append(cyl("neck", (cx, 0.552, 0.696), 0.017, 0.012, "brass", 32, axis="Z"))
    p.append(seg("overflow_nip", (cx + 0.012, 0.552, 0.688), (0.292, 0.552, 0.688), 0.0045, "brass", 12))
    p.append(seg("inlet", (cx + 0.012, 0.545, 0.625), (0.312, 0.545, 0.625), 0.0135, TANK, 20))
    p.append(seg("inlet_bead", (0.296, 0.545, 0.625), (0.300, 0.545, 0.625), 0.0152, TANK, 20))
    p.append(seg("outlet", (cx + 0.012, 1.052, 0.345), (0.312, 1.052, 0.345), 0.0135, TANK, 20))
    p.append(seg("outlet_bead", (0.296, 1.052, 0.345), (0.300, 1.052, 0.345), 0.0152, TANK, 20))
    p.append(cyl("drain", (cx - 0.010, 1.058, 0.300), 0.008, 0.012, "plastic_white", 12, axis="Z"))
    p.append(box("drain_wing", (cx - 0.010, 1.058, 0.290), (0.004, 0.020, 0.010), "plastic_white", 0.001))
    return part("cooling.radiator", _front(p), "Radiador")


def radiator_cap():
    cx, cy = 0.25, 0.552
    prof = [(0.0, 0.0), (0.024, 0.0), (0.024, 0.010), (0.029, 0.012), (0.030, 0.022),
            (0.027, 0.027), (0.0, 0.028)]
    p = [rlathe("cap", prof, "steel", (cx, cy, 0.702), "Z", 48)]
    for k in range(16):
        a = 2 * math.pi * k / 16
        p.append(box("grip", (cx + 0.029 * math.cos(a), cy + 0.029 * math.sin(a), 0.719),
                     (0.004, 0.004, 0.012), "steel", 0.0005))
    p.append(box("handle", (cx, cy, 0.734), (0.006, 0.040, 0.010), "steel", 0.002))
    return part("cooling.radiator_cap", _front(p), "Tapa del radiador")


def fan():
    yc, zc = 0.7975, 0.49
    p = [plate_with_hole("shroud", 0.268, 0.275, yc, zc, 0.567, 1.028, 0.318, 0.662, 0.163, "plastic_black")]
    for (y, z, dy, dz) in ((yc, 0.660, 0.461, 0.004), (yc, 0.320, 0.461, 0.004),
                           (0.569, zc, 0.004, 0.344), (1.026, zc, 0.004, 0.344)):
        p.append(box("lip", (0.286, y, z), (0.028, dy, dz), "plastic_black", 0.001))
    p.append(rlathe("venturi", [(0.163, 0.0), (0.168, 0.0), (0.168, 0.052), (0.163, 0.058)],
                    "plastic_black", (0.275, yc, zc), "X", 64))
    for k in range(5):
        p.append(fan_blade("blade", (0.302, yc, zc), 2 * math.pi * k / 5, "plastic_black"))
    p.append(rlathe("hub", [(0.0, -0.002), (0.030, 0.0), (0.044, 0.008), (0.046, 0.030), (0.0, 0.030)],
                    "plastic_black", (0.287, yc, zc), "X", 40))
    p.append(rlathe("motor", [(0.0, 0.0), (0.041, 0.0), (0.042, 0.004), (0.042, 0.056), (0.036, 0.064),
                              (0.012, 0.066), (0.0, 0.066)], "paint_black", (0.317, yc, zc), "X", 40))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        a0 = Vector((0.334, yc + 0.040 * math.cos(a), zc + 0.040 * math.sin(a)))
        a1 = Vector((0.330, yc + 0.165 * math.cos(a), zc + 0.165 * math.sin(a)))
        p.append(seg("strut", a0, a1, 0.004, "plastic_black", 8))
    p.append(box("connector", (0.290, 0.600, 0.640), (0.020, 0.024, 0.016), "plastic_grey", 0.002))
    p.append(tube("lead", curve([(0.356, yc - 0.030, zc + 0.025), (0.345, 0.700, 0.600), (0.300, 0.612, 0.640)]),
                  0.0035, "wire_loom", 8))
    return part("cooling.fan", _front(p), "Electroventilador")


def condenser():
    cx = 0.215
    yl, yr = 0.557, 1.037
    zb, zt = 0.335, 0.645
    ym, yw = (yl + yr) / 2, yr - yl
    p = [box("core", (cx, ym, (zb + zt) / 2), (0.010, yw, zt - zb), COND_FIN, 0)]
    n = 30
    for k in range(n):
        z = zb + 0.004 + k * (zt - zb - 0.008) / (n - 1)
        p.append(box("tube", (cx, ym, z), (0.014, yw, 0.002), "aluminium", 0))
    for y in (0.545, 1.049):
        p.append(cyl("header", (cx, y, 0.490), 0.012, 0.330, "aluminium", 20, axis="Z"))
        for z in (0.655, 0.325):
            p.append(cyl("plug", (cx, y, z), 0.0125, 0.006, "aluminium", 20, axis="Z"))
    for z in (0.340, 0.640):
        p.append(box("side", (cx, ym, z), (0.016, yw, 0.004), "aluminium", 0.001))
    p.append(cyl("modulator", (cx, 0.517, 0.48), 0.018, 0.25, "aluminium", 24, axis="Z"))
    p.append(cyl("mod_cap", (cx, 0.517, 0.353), 0.016, 0.012, "steel", 6, axis="Z"))
    for z in (0.40, 0.58):
        p.append(seg("mod_link", (cx, 0.517, z), (cx, 0.545, z), 0.006, "aluminium", 10))
    for z, r in ((0.635, 0.0065), (0.370, 0.005)):
        p.append(box("fitting", (cx, 1.066, z), (0.022, 0.016, 0.030), "aluminium", 0.002))
        p.append(seg("stub", (cx, 1.070, z), (cx, 1.084, z), r, "aluminium", 12))
    for y in (0.545, 1.049):
        for z in (0.40, 0.60):
            p.append(box("bracket", (0.231, y, z), (0.020, 0.010, 0.020), "rubber", 0.002))
    return part("hvac.condenser", _front(p), "Condensador de A/C")


def coolant_reservoir():
    lo, hi = Vector(RES_LO), Vector(RES_HI)
    c = (lo + hi) / 2
    sx, sy, sz = hi - lo
    p = [box("body", c, (sx - 0.002, sy - 0.002, sz - 0.002), RES, 0.022),
         box("seam", c, (sx + 0.002, sy + 0.002, 0.004), RES, 0.002),
         box("level", (hi.x + 0.0005, c.y + 0.035, c.z - 0.025), (0.003, 0.030, sz * 0.55), COOLANT, 0.001),
         box("mark_max", (hi.x + 0.001, c.y + 0.035, c.z + 0.040), (0.002, 0.045, 0.003), "plastic_black", 0),
         box("mark_min", (hi.x + 0.001, c.y + 0.035, c.z - 0.045), (0.002, 0.045, 0.003), "plastic_black", 0),
         cyl("neck", (RES_CAP.x, RES_CAP.y, hi.z + 0.004), 0.020, 0.020, RES, 32, axis="Z"),
         rlathe("cap", [(0.0, 0.0), (0.027, 0.0), (0.028, 0.016), (0.023, 0.022), (0.0, 0.022)],
                "plastic_black", (RES_CAP.x, RES_CAP.y, RES_CAP.z - 0.008), "Z", 32),
         box("tab_front", (lo.x - 0.012, hi.y - 0.035, hi.z - 0.018), (0.026, 0.040, 0.010), RES, 0.003),
         box("tab_low", (c.x, hi.y + 0.008, lo.z + 0.030), (0.050, 0.016, 0.030), RES, 0.003),
         seg("nipple", (lo.x + 0.006, RES_NIP.y, RES_NIP.z), RES_NIP, 0.0045, RES, 12)]
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.append(box("cap_rib", (RES_CAP.x + 0.028 * math.cos(a), RES_CAP.y + 0.028 * math.sin(a), RES_CAP.z + 0.002),
                     (0.004, 0.004, 0.012), "plastic_black", 0.0005))
    return part("cooling.coolant_reservoir", p, "Depósito de expansión de refrigerante")


def water_pump():
    x, _, z = WP["center"]
    y0 = TIMING_FACE_Y + 0.0045
    house = [(0.0, 0.0), (0.056, 0.0), (0.056, 0.005), (0.044, 0.008), (0.028, 0.010), (0.0, 0.010)]
    p = [rlathe("housing", house, "cast_aluminium", (x, y0, z), "Y", 48)]
    for k in range(5):
        a = math.pi / 10 + k * 2 * math.pi / 5
        p.append(cyl("bolt", (x + 0.050 * math.cos(a), y0 + 0.007, z + 0.050 * math.sin(a)), 0.005, 0.005, "steel", 6))
    p.append(rlathe("pulley", ribbed_pulley(WP["r"], BELT_Y1 - BELT_Y0, 4, 0.016), "steel", (x, BELT_Y0, z), "Y", 56))
    p.append(rlathe("web", [(0.016, 0.0), (WP["r"] - 0.006, 0.0), (WP["r"] - 0.006, 0.004), (0.016, 0.004)], "steel",
                    (x, BELT_Y0 + 0.008, z), "Y", 40))
    p.append(cyl("hub", (x, (y0 + BELT_Y0) / 2 + 0.005, z), 0.018, BELT_Y0 - y0, "steel", 24))
    p.append(cyl("flange", (x, BELT_Y1 + 0.003, z), 0.020, 0.006, "steel", 24))
    for k in range(4):
        a = k * math.pi / 2
        p.append(cyl("pbolt", (x + 0.012 * math.cos(a), BELT_Y1 + 0.007, z + 0.012 * math.sin(a)), 0.004,
                     0.004, "steel", 6))
    return part("cooling.water_pump", p, "Bomba de agua")


def thermostat():
    fx = TH["face_x"] - 0.0015
    _, y, z = TH["center"]
    r = TH["r"]
    nr = TH["hose_nipple_r"]
    body_l = fx - TH["center"][0]
    p = [rlathe("flange", [(0.0, 0.0), (r + 0.003, 0.0), (r + 0.003, 0.008), (0.0, 0.008)], "cast_aluminium",
                (fx, y, z), "-X", 40),
         rlathe("body", [(0.0, 0.008), (r, 0.008), (r, body_l + 0.004), (r - 0.005, body_l + 0.014),
                         (nr + 0.002, body_l + 0.020), (0.0, body_l + 0.020)], "cast_aluminium", (fx, y, z), "-X", 40),
         seg("nipple", (fx - body_l - 0.016, y, z), (TH_NIP_X, y, z), nr, "cast_aluminium", 24),
         seg("nipple_bead", (TH_NIP_X + 0.010, y, z), (TH_NIP_X + 0.014, y, z), nr + 0.0018, "cast_aluminium", 24),
         box("rib", (fx - body_l / 2 - 0.004, y, z + r - 0.002), (body_l, 0.006, 0.010), "cast_aluminium", 0.002)]
    for s in (-1, 1):
        e = (r + 0.006) * 0.7071
        p.append(box("ear", (fx - 0.004, y - e, z + s * e), (0.008, 0.018, 0.018), "cast_aluminium", 0.003))
        p.append(cyl("bolt", (fx - 0.011, y - e - 0.001, z + s * (e + 0.001)), 0.0065, 0.006, "steel", 6, axis="X"))
    return part("cooling.thermostat", p, "Termostato")


def coolant_outlet_housing():
    x, fy, z = CO["center"][0], CO["face_y"], CO["center"][2]
    z0, z1 = z - 0.034, z + 0.042
    fy -= CO_PAD
    p = [rlathe("flange", [(0.0, 0.0), (0.022, 0.0), (0.022, 0.006), (0.0, 0.006)], "cast_aluminium", (x, fy, z), "-Y", 40),
         box("body", (x, CO_Y + 0.0005, (z0 + z1) / 2), (0.032, 0.019, z1 - z0), "cast_aluminium", 0.007),
         seg("upper_nip", CO_UP_A, CO_UP_B, 0.0135, "cast_aluminium", 24),
         seg("upper_bead", CO_UP_B - CO_UP_D * 0.010, CO_UP_B - CO_UP_D * 0.006, 0.0150, "cast_aluminium", 24),
         cyl("ect_boss", (x + 0.008, CO_Y, z1 + 0.004), 0.009, 0.010, "cast_aluminium", 16, axis="Z")]
    for a, d, _ in HEATER_NIPS:
        b = a + d * HEATER_NIP_L
        p.append(seg("heater_nip", a, b, 0.008, "cast_aluminium", 16))
        p.append(seg("heater_bead", b - d * 0.010, b - d * 0.007, 0.0092, "cast_aluminium", 16))
    for dz in (-0.024, 0.026):
        p.append(cyl("bolt", (x + 0.012, fy - 0.012, z + dz), 0.005, 0.006, "steel", 6))
    return part("cooling.coolant_outlet_housing", p, "Carcasa de salida de agua (con sensor ECT)")


def hoses():
    p = []
    up = [RAD_IN, RAD_IN + Vector((0.030, 0.003, 0.004)), (0.365, 0.565, 0.657), (0.430, 0.605, 0.690),
          (0.500, 0.645, 0.705), (0.560, 0.672, 0.708), (0.615, 0.676, 0.708), (0.660, 0.676, 0.704),
          CO_UP_B + CO_UP_D * 0.012, CO_UP_B - CO_UP_D * 0.012]
    p += hose("upper", up, 0.0155)
    y, z = TH["center"][1], TH["center"][2]
    lo = [RAD_OUT, RAD_OUT + Vector((0.034, 0.002, 0.007)), (0.362, 1.060, 0.398), (0.400, 1.066, 0.446),
          (0.445, 1.072, 0.468), (TH_NIP_X - 0.012, y, z), (TH_NIP_X + 0.024, y, z)]
    p += hose("lower", lo, 0.0185)
    for (a, d, via), zz in zip(HEATER_NIPS, HEATER_Z):
        b = a + d * HEATER_NIP_L
        p += hose("heater", [b - d * 0.016, b + d * 0.012, via, (0.885, HEATER_Y, zz), (FW - 0.080, HEATER_Y, zz),
                             (FW - 0.034, HEATER_Y, zz)], 0.0105)
    ovf = [RAD_OVF - Vector((0.010, 0, 0)), RAD_OVF + Vector((0.008, 0.008, -0.002)),
           RAD_OVF + Vector((0.014, 0.070, -0.008)), RAD_OVF + Vector((0.014, 0.250, -0.012)),
           (RES_NIP.x - 0.008, RES_NIP.y - 0.050, RAD_OVF.z - 0.018), (RES_NIP.x - 0.008, RES_NIP.y - 0.010, RES_NIP.z + 0.080),
           (RES_NIP.x - 0.006, RES_NIP.y, RES_NIP.z + 0.020), RES_NIP + Vector((-0.002, 0, 0)), RES_NIP + Vector((0.010, 0, 0))]
    p += hose("overflow", ovf, 0.0055, clamps=False)
    return part("cooling.hoses", p, "Mangueras de refrigerante (superior, inferior y calefacción)")


def compressor():
    x, z = COMP_X, COMP_Z
    y0, y1 = COMP["y"]
    R = COMP_R
    body = [(0.0, 0.0), (R - 0.008, 0.0), (R - 0.004, 0.004), (R - 0.004, 0.026), (R, 0.028), (R, 0.036),
            (R - 0.003, 0.038), (R - 0.003, 0.100), (R, 0.102), (R, 0.110), (R - 0.006, 0.113), (R - 0.008, 0.128),
            (0.036, 0.134), (0.030, 0.140), (0.028, y1 - 0.007 - y0), (0.0, y1 - 0.007 - y0)]
    p = [rlathe("body", body, "cast_aluminium", (x, y0, z), "Y", 48),
         rlathe("coil", [(0.028, 0.0), (0.042, 0.0), (0.042, 0.010), (0.028, 0.010)], "paint_black",
                (x, y1 - 0.007, z), "Y", 40),
         rlathe("pulley", ribbed_pulley(COMP_PUL["r"], BELT_Y1 - BELT_Y0, 4, 0.030), "steel", (x, BELT_Y0, z), "Y", 48),
         rlathe("clutch", [(0.0, 0.0), (0.046, 0.0), (0.046, 0.003), (0.040, 0.006), (0.012, 0.007), (0.0, 0.009)],
                "steel", (x, BELT_Y1, z), "Y", 48)]
    for k in range(3):
        a = k * 2 * math.pi / 3
        p.append(cyl("rivet", (x + 0.030 * math.cos(a), BELT_Y1 + 0.006, z + 0.030 * math.sin(a)), 0.005,
                     0.004, "steel", 8))
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        if math.cos(a) < 0.3:
            p.append(box("fin", (x + (R - 0.002) * math.cos(a), (y0 + 0.069), z + (R - 0.002) * math.sin(a)),
                         (0.006, 0.060, 0.006), "cast_aluminium", 0.001))
    for yy in (y0 + 0.022, y0 + 0.082):
        for dz in (0.036, -0.036):
            p.append(box("ear", (x + 0.036, yy, z + dz), (0.036, 0.016, 0.018), "cast_aluminium", 0.004))
            p.append(cyl("ear_bolt", (x + 0.044, yy, z + dz), 0.005, 0.024, "steel", 12))
    for q in (PORT_D, PORT_S):
        p.append(box("port", q + Vector((0.013, 0, 0)), (0.028, 0.022, 0.018), "aluminium", 0.002))
        p.append(cyl("port_stud", q + Vector((-0.002, 0.014, 0)), 0.003, 0.010, "steel", 6, axis="X"))
    p.append(box("plug", (x - 0.010, y0 + 0.090, z - R - 0.005), (0.020, 0.018, 0.014), "plastic_black", 0.002))
    p.append(cyl("relief", (x + 0.020, y0 + 0.006, z + 0.040), 0.006, 0.012, "brass", 6))
    return part("hvac.compressor", p, "Compresor de A/C")


def refrigerant_lines():
    p = []
    disc = [PORT_D, PORT_D + Vector((-0.022, 0.005, 0)), (0.425, 1.060, 0.420), (0.415, 1.112, 0.432),
            (0.402, 1.122, 0.500), (0.372, 1.125, 0.580), (0.320, 1.122, 0.625), (0.262, 1.112, 0.636),
            COND_IN + Vector((0.016, 0.022, 0.0)), COND_IN + Vector((0.0, 0.010, 0.0)), COND_IN]
    liq = [COND_OUT, COND_OUT + Vector((0.0, 0.014, 0.0)), (0.240, 1.136, 0.378), (0.300, 1.178, 0.400),
           (0.368, 1.188, 0.480), (0.385, 1.196, 0.620), (0.400, 1.202, 0.720), (0.450, 1.204, LINE_Z + 0.010),
           (0.900, 1.204, LINE_Z + 0.010), (0.950, 1.198, LINE_Z + 0.012), (0.988, 1.165, LINE_Z + 0.018),
           (0.992, 1.100, LINE_Z + 0.017), (0.990, 1.045, LIQUID_END.z + 0.008), (0.975, LIQUID_END.y + 0.010, LIQUID_END.z),
           LIQUID_END]
    suc = [PORT_S, PORT_S + Vector((-0.020, 0.004, 0)), (0.428, 1.080, 0.372), (0.418, 1.150, 0.385),
           (0.402, 1.168, 0.450), (0.396, 1.170, 0.600), (0.405, 1.174, 0.700), (0.440, 1.178, LINE_Z),
           (0.520, 1.180, LINE_Z), (0.900, 1.180, LINE_Z), (0.945, 1.174, LINE_Z), (0.978, 1.150, LINE_Z - 0.003),
           (0.984, 1.100, LINE_Z - 0.008), (0.982, 1.040, SUCTION_END.z + 0.012), (0.975, SUCTION_END.y + 0.012, SUCTION_END.z),
           SUCTION_END]
    p.append(tube("discharge", curve(disc, 5), 0.0065, "aluminium", 12))
    p.append(tube("liquid", curve(liq, 5), 0.0055, "aluminium", 12))
    p.append(tube("suction", curve(suc, 5), 0.0080, "aluminium", 12))
    p.append(tube("discharge_flex", curve(disc[2:6], 4)[2:-2], 0.0095, "hose", 12))
    p.append(tube("suction_flex", curve(suc[3:7], 4)[2:-2], 0.0115, "hose", 12))
    for q in (PORT_D, PORT_S):
        p.append(box("block", q + Vector((-0.006, 0, 0)), (0.012, 0.020, 0.016), "aluminium", 0.002))
    for q in (COND_IN, COND_OUT):
        p.append(box("block", q + Vector((0.0, 0.006, 0.0)), (0.016, 0.012, 0.016), "aluminium", 0.002))
    for x, y, z, capm in ((0.640, 1.180, LINE_Z, CAP_BLUE), (0.560, 1.204, LINE_Z + 0.010, CAP_RED)):
        p.append(cyl("port", (x, y, z + 0.016), 0.0075, 0.022, "aluminium", 12, axis="Z"))
        p.append(cyl("port_cap", (x, y, z + 0.030), 0.0095, 0.012, capm, 16, axis="Z"))
    for x in (0.720, 0.800):
        p.append(box("clip", (x, 1.191, LINE_Z + 0.006), (0.014, 0.046, 0.034), "plastic_black", 0.003))
    p.append(box("switch", (0.760, 1.204, LINE_Z + 0.022), (0.016, 0.016, 0.016), "aluminium", 0.002))
    p.append(box("switch_plug", (0.760, 1.204, LINE_Z + 0.038), (0.014, 0.014, 0.014), "plastic_grey", 0.002))
    return part("hvac.refrigerant_lines", p, "Líneas y puertos de carga de refrigerante")


def heater_evaporator_unit():
    x0, x1 = 1.000, 1.270
    y0, y1 = 0.641, 1.025
    z0, z1 = 0.455, 0.750
    xm, ym, zm = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    p = [box("case", (xm, ym, zm), (x1 - x0, y1 - y0, z1 - z0), CASE, 0.025),
         box("seam", (1.130, ym, zm), (0.008, y1 - y0 + 0.008, z1 - z0 + 0.008), CASE, 0.006),
         box("seam2", (xm, ym, zm), (x1 - x0 + 0.006, 0.006, z1 - z0 + 0.006), CASE, 0.004),
         box("defrost", (1.060, 0.830, z1 + 0.020), (0.070, 0.300, 0.040), CASE, 0.008),
         box("defrost_mouth", (1.060, 0.830, z1 + 0.041), (0.060, 0.290, 0.003), "plastic_black", 0),
         box("vent", (x1 + 0.020, 0.830, 0.680), (0.040, 0.240, 0.080), CASE, 0.008),
         box("vent_mouth", (x1 + 0.041, 0.830, 0.680), (0.003, 0.230, 0.070), "plastic_black", 0),
         box("foot_l", (1.200, y0 - 0.025, 0.470), (0.090, 0.050, 0.070), CASE, 0.008),
         box("foot_l_mouth", (1.200, y0 - 0.051, 0.470), (0.080, 0.003, 0.060), "plastic_black", 0),
         box("foot_r", (1.240, 0.990, z0 - 0.015), (0.060, 0.050, 0.030), CASE, 0.006),
         box("core_cover", (1.090, y0 - 0.004, 0.560), (0.110, 0.008, 0.200), "plastic_grey", 0.003),
         box("evap_cover", (1.045, 0.900, z0 - 0.004), (0.070, 0.180, 0.008), "plastic_grey", 0.003),
         tube("drain", curve([(1.040, 0.990, z0 + 0.01), (1.030, 0.990, z0 - 0.030), (0.990, 0.990, 0.360),
                              (0.955, 0.990, 0.352)], 6), 0.008, "rubber", 12),
         cyl("actuator", (1.200, y0 - 0.018, 0.680), 0.022, 0.030, "plastic_black", 24),
         box("lever", (1.200, y0 - 0.036, 0.660), (0.010, 0.006, 0.050), "steel", 0.001),
         cyl("mode_cam", (1.180, y0 - 0.010, 0.590), 0.030, 0.012, "plastic_white", 32)]
    p = _cabin(p)
    for z in HEATER_Z:
        p.append(seg("core_pipe", (FW + 0.040, HEATER_Y, z), (FW - 0.045, HEATER_Y, z), 0.0085, "aluminium", 14))
        p.append(seg("core_bead", (FW - 0.031, HEATER_Y, z), (FW - 0.027, HEATER_Y, z), 0.0100, "aluminium", 14))
    p.append(box("txv", TXV, (0.018, 0.044, 0.060), "aluminium", 0.003))
    p.append(seg("txv_s", (TXV.x - 0.002, SUCTION_END.y, SUCTION_END.z), SUCTION_END - Vector((0.010, 0, 0)), 0.008,
                 "aluminium", 12))
    p.append(seg("txv_l", (TXV.x - 0.002, LIQUID_END.y, LIQUID_END.z), LIQUID_END - Vector((0.010, 0, 0)), 0.0055,
                 "aluminium", 12))
    return part("hvac.heater_evaporator_unit", p, "Caja de calefacción y evaporador")


def blower_motor():
    cx, cy = 1.150, 1.165
    poly = []
    n = 56
    phi0 = math.radians(200)
    for k in range(n + 1):
        t = k / n
        a = phi0 - 2 * math.pi * t * 0.92
        r = 0.082 + 0.040 * t
        poly.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly += [(1.215, 1.030), (1.060, 1.030)]
    p = [prism_z("scroll", poly, 0.470, 0.600, CASE),
         box("duct", (1.120, 1.035, 0.535), (0.120, 0.030, 0.110), CASE, 0.006),
         rlathe("bell", [(0.064, 0.0), (0.080, 0.0), (0.080, 0.003), (0.066, 0.006)], CASE, (cx, cy, 0.600), "Z", 48),
         cyl("eye", (cx, cy, 0.6002), 0.064, 0.0006, "plastic_black", 48, axis="Z"),
         rlathe("flange", [(0.0, 0.0), (0.072, 0.0), (0.072, 0.010), (0.050, 0.014), (0.0, 0.014)], CASE,
                (cx, cy, 0.456), "Z", 48),
         rlathe("can", [(0.0, 0.0), (0.046, 0.0), (0.048, 0.006), (0.048, 0.056), (0.040, 0.060), (0.0, 0.060)],
                "steel", (cx, cy, 0.456), "-Z", 40),
         cyl("can_end", (cx, cy, 0.390), 0.020, 0.010, "plastic_black", 24, axis="Z"),
         box("plug", (cx + 0.050, cy, 0.425), (0.020, 0.024, 0.022), "plastic_grey", 0.003),
         tube("cool_tube", curve([(cx - 0.040, cy + 0.020, 0.430), (cx - 0.070, cy + 0.040, 0.455),
                                  (cx - 0.075, cy + 0.045, 0.480)], 6), 0.006, CASE, 10),
         box("resistor", (1.120, 1.030, 0.475), (0.040, 0.020, 0.008), "plastic_black", 0.002),
         box("res_plug", (1.120, 1.030, 0.468), (0.024, 0.014, 0.012), "plastic_grey", 0.002)]
    for k in range(32):
        a = 2 * math.pi * k / 32
        p.append(box("vane", (cx + 0.058 * math.cos(a), cy + 0.058 * math.sin(a), 0.598), (0.012, 0.0015, 0.006),
                     "plastic_white", 0))
        _rot_z(p[-1], a + 0.5, (cx + 0.058 * math.cos(a), cy + 0.058 * math.sin(a)))
    xi0, xi1, yi0, yi1 = 1.030, 1.270, 1.045, 1.285
    p.append(box("intake", ((xi0 + xi1) / 2, (yi0 + yi1) / 2, 0.720), (xi1 - xi0, yi1 - yi0, 0.160), CASE, 0.015))
    p.append(box("fresh", (1.060, 1.165, 0.818), (0.050, 0.200, 0.040), CASE, 0.006))
    p.append(box("fresh_mouth", (1.060, 1.165, 0.839), (0.042, 0.190, 0.003), "plastic_black", 0))
    for k in range(6):
        p.append(box("recirc", (xi1 + 0.002, 1.165, 0.680 + k * 0.016), (0.006, 0.180, 0.006), "plastic_black", 0.001))
    p.append(cyl("door_act", (1.150, yi1 + 0.012, 0.740), 0.022, 0.024, "plastic_black", 24))
    for y in (yi0 + 0.004, yi1 - 0.004):
        p.append(box("rail", ((xi0 + xi1) / 2, y, 0.620), (xi1 - xi0, 0.008, 0.040), CASE, 0.002))
    p.append(box("rail_f", (xi0 + 0.004, (yi0 + yi1) / 2, 0.620), (0.008, yi1 - yi0, 0.040), CASE, 0.002))
    return part("hvac.blower_motor", _cabin(p), "Ventilador del habitáculo (blower)")


def cabin_filter():
    x0, x1 = 1.040, 1.262
    y0, y1 = 1.055, 1.275
    z0, z1 = 0.606, 0.632
    np_ = 24
    pitch = (y1 - y0 - 0.010) / np_
    verts, faces = [], []
    xs = (x0 + 0.006, x1 - 0.006)
    pts = []
    for k in range(2 * np_ + 1):
        y = y0 + 0.005 + k * pitch / 2
        z = (z1 - 0.002) if k % 2 else (z0 + 0.002)
        pts.append((y, z))
    m = len(pts)
    for x in xs:
        for y, z in pts:
            verts.append((x, y, z))
    for k in range(m - 1):
        faces.append((k, k + 1, m + k + 1, m + k))
    th = 0.0012
    verts2 = [(x, y, z + th) for x, y, z in verts]
    base = len(verts)
    verts += verts2
    for k in range(m - 1):
        faces.append((base + k, base + m + k, base + m + k + 1, base + k + 1))
    for k in range(m - 1):
        faces.append((k, base + k, base + k + 1, k + 1))
        faces.append((m + k, m + k + 1, base + m + k + 1, base + m + k))
    faces.append((0, m, base + m, base))
    faces.append((m - 1, base + m - 1, base + 2 * m - 1, 2 * m - 1))
    p = [mesh("media", verts, faces, "filter_paper")]
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for y in (y0 + 0.002, y1 - 0.002):
        p.append(box("frame", (xm, y, (z0 + z1) / 2), (x1 - x0, 0.004, z1 - z0), "plastic_white", 0.001))
    for x in (x0 + 0.003, x1 - 0.003):
        p.append(box("frame", (x, ym, (z0 + z1) / 2), (0.006, y1 - y0, z1 - z0), "plastic_white", 0.001))
    p.append(box("pull_tab", (x1 + 0.008, ym, z1 - 0.004), (0.014, 0.040, 0.004), "plastic_white", 0.001))
    return part("hvac.cabin_filter", _cabin(p), "Filtro de polen (aire del habitáculo)")


def control_panel():
    c = Vector((1.438, 0.797, 0.822))
    p = [box("bezel", c, (0.020, 0.250, 0.085), "plastic_black", 0.006),
         box("housing", c + Vector((-0.040, 0, 0)), (0.060, 0.220, 0.070), "plastic_grey", 0.004),
         box("trim", c + Vector((0.0105, 0, 0)), (0.002, 0.236, 0.072), mat("cp_trim", (0.12, 0.12, 0.13), 0.4, 0.35), 0.001)]
    for dy in (-0.080, 0.0, 0.080):
        p.append(rlathe("knob", [(0.0, 0.0), (0.024, 0.0), (0.024, 0.004), (0.022, 0.018), (0.020, 0.020), (0.0, 0.021)],
                        "plastic_black", c + Vector((0.011, dy, 0.004)), "X", 40))
        p.append(box("pointer", c + Vector((0.033, dy, 0.016)), (0.002, 0.003, 0.010), "plastic_white", 0))
        for k in range(12):
            a = 2 * math.pi * k / 12
            p.append(box("knurl", c + Vector((0.022, dy + 0.0235 * math.cos(a), 0.004 + 0.0235 * math.sin(a))),
                         (0.012, 0.003, 0.003), "plastic_black", 0))
    for dy, lbl in ((-0.040, "plastic_grey"), (0.040, "plastic_grey")):
        p.append(box("button", c + Vector((0.016, dy, -0.022)), (0.010, 0.026, 0.016), lbl, 0.003))
        p.append(box("led", c + Vector((0.0215, dy, -0.016)), (0.001, 0.006, 0.002), "lamp_amber", 0))
    p.append(box("ac_btn", c + Vector((0.016, 0.0, -0.034)), (0.008, 0.030, 0.010), "plastic_grey", 0.002))
    for o in p:
        _rot_y(o, math.radians(18), c)
    for k in range(3):
        y = c.y - 0.060 + k * 0.060
        e = Vector((1.272, y, 0.565)) + CABIN_D
        p.append(tube("cable", curve([Vector((1.385, y, 0.800)), Vector((1.360, y, 0.740)), Vector((1.335, y, 0.625)),
                                      Vector((1.300, y, 0.575)), e + Vector((0.010, 0, 0))], 8),
                      0.0035, "wire_black", 8))
        p.append(box("clip", e + Vector((0.006, 0, 0)), (0.012, 0.016, 0.014), "plastic_black", 0.002))
    return part("hvac.control_panel", p, "Panel de control de A/C y calefacción (manual)")


def build():
    return [
        radiator(), radiator_cap(), fan(), coolant_reservoir(), water_pump(), thermostat(), coolant_outlet_housing(),
        hoses(), compressor(), condenser(), refrigerant_lines(), blower_motor(), cabin_filter(),
        heater_evaporator_unit(), control_panel(),
    ]
