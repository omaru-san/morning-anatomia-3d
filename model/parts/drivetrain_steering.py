import math
import bmesh
from mathutils import Vector as V
from lib.geo import lathe, box, cyl, sphere, tube, curve, shift, part, mat, _to_obj
import layout

IF = layout.INTERFACES
I = (IF["crank_axis"]["x"], IF["crank_axis"]["z"])
BELL_IN = 0.130
TUBE_R = 0.020
RING_FLY_ROOT, RING_FLY_TIP, RING_FLY_TEETH = 0.1225, 0.127, 110
FLY_CLEAR = RING_FLY_TIP + 0.003 + 0.004 + TUBE_R
DIFF_DROP = 0.108
_DL = (IF["differential_axis"]["x"], IF["differential_axis"]["z"])
D = _DL if math.hypot(_DL[0] - I[0], _DL[1] - I[1]) >= FLY_CLEAR else (I[0] + math.sqrt(FLY_CLEAR ** 2 - DIFF_DROP ** 2), I[1] - DIFF_DROP)
RATIOS = {"1": 3.545, "2": 1.895, "3": 1.192, "4": 0.906, "5": 0.719}
REVERSE, FINAL = 3.636, 4.235
C_IO, C_OD = 0.0715, 0.095
MODULE = 0.0022
R_PINION = C_OD / (1 + FINAL)
R_RING = C_OD * FINAL / (1 + FINAL)
R_REV_IN, R_IDLER = 0.0145, 0.017
R_REV_OUT = R_REV_IN * REVERSE


def _meet(a, ra, b, rb, away):
    dx, dz = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dz)
    t = (ra * ra - rb * rb + d * d) / (2 * d)
    h = math.sqrt(max(ra * ra - t * t, 0.0))
    ux, uz = dx / d, dz / d
    cands = [(a[0] + t * ux + s * h * -uz, a[1] + t * uz + s * h * ux) for s in (-1, 1)]
    return max(cands, key=lambda c: math.hypot(c[0] - away[0], c[1] - away[1]))


O = _meet(I, C_IO, D, C_OD, (I[0], I[1] - 1.0))
P_IDLER = _meet(I, R_REV_IN + R_IDLER, O, R_REV_OUT + R_IDLER, D)
CASE_C = ((I[0] + O[0]) / 2, (I[1] + O[1]) / 2)
R_CASE_I, R_CASE_O_BIG, R_CASE_O_SMALL, R_CASE_D_SMALL, R_CASE_D_BIG = 0.056, 0.066, 0.047, 0.058, 0.086
CASE_WALL = 0.005
Y_PART, Y_FLANGE = 0.578, 0.683
Y_DIFF_ZONE, Y_RING_ZONE = 0.4985, 0.547
RING_Y = (0.552, 0.570)
GEAR_Y = {"1": (0.531, 0.544), "2": (0.500, 0.511), "3": (0.472, 0.484), "4": (0.432, 0.444), "5": (0.398, 0.410), "R": (0.517, 0.526)}
SYNCHROS = [("sync_1_2", (0.514, 0.529), True), ("sync_3_4", (0.450, 0.466), False), ("sync_5", (0.376, 0.392), False)]
FLY_Y0, FLY_Y1, FLY_R = 0.6565, 0.683, 0.118
DISC_R = 0.095
STARTER_WINDOW = math.radians(22)
DISC_HUB = (0.638, 0.660)
RELEASE_FACE = 0.622
FACE_Y = IF["block_left_face_y"]
BELL_R = IF["gearbox_bell_r"]
GB_LO, _ = layout.bounds("transmission.gearbox")
END_Y = GB_LO[1] + 0.008
STARTER_SEAT = (IF["starter_seat"]["axis_x"], IF["starter_seat"]["face_y"], IF["starter_seat"]["axis_z"])
ML = IF["engine_mount_left"]
MOUNT_SEAT = (sum(ML["x"]) / 2, sum(ML["y"]) / 2, ML["base_z"])
JOINT_L = V((D[0], IF["inner_joint_left"][1], D[1]))
JOINT_R = V((D[0], IF["inner_joint_right"][1], D[1]))
JOINT_MAX_R = IF["inner_joint_max_r"]
LEVER_PIVOT = V(IF["clutch_release_lever"]["pivot"])
LEVER_EYE = V(IF["clutch_release_lever"]["cable_eye"])
CABLE_BRACKET = V(IF["clutch_cable_bracket"])
CABLE_ROUTE = [V(q) for q in IF["clutch_cable_route"]]
CABLE_FW = V(IF["clutch_cable_firewall"])
CABLE_R = IF["clutch_cable_r"]
PEDAL_Y = IF["clutch_pedal_y"]
PB = IF["pedal_box"]
SHIFT_C = V(IF["gearbox_shift_levers"]["center"])
SHIFT_S = V(IF["gearbox_shift_levers"]["size"])
SHIFT_FW = V(IF["shift_cables_firewall"])

SR = IF["steering_rack"]
RX, RZ = SR["axis_x"], SR["axis_z"]
RACK_TOP = SR["max_z_center"]
RACK_TUBE_R = SR["tube_r"] + 0.001
RACK_MOUNTS_Y = SR["mounts_y"]
BOOT_L = 0.095
HOUSING_Y = (SR["y"][0] + BOOT_L, SR["y"][1] - BOOT_L)
LOWER_JOINT = V(IF["column_lower_joint"])
UPPER_JOINT = V(IF["column_upper_joint"])
PIN_Y = LOWER_JOINT.y
PIN_O = V((RX, PIN_Y, RZ))
PD = (LOWER_JOINT - PIN_O).normalized()
COL_ANG = math.radians(IF["column_tilt_deg"])
WHEEL_C = V(IF["steering_wheel_center"])
ND = V((math.cos(COL_ANG), 0, math.sin(COL_ANG)))
UP = V((-math.sin(COL_ANG), 0, math.cos(COL_ANG)))
LX = V((0, -1, 0))

WY_L, WY_R = layout.WHEEL_Y_LEFT, layout.WHEEL_Y_RIGHT
AX, TR = layout.FRONT_AXLE_X, layout.TIRE_R
HUB_FACE = 0.025
THREAD_END = 0.0615
FW_X = layout.FIREWALL_X


def frame(d):
    d = V(d).normalized()
    ref = V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))
    x = ref.cross(d).normalized()
    return x, d, x.cross(d).normalized()


def place(o, origin, X, Y, Z):
    origin = V(origin)
    for v in o.data.vertices:
        x, y, z = v.co
        v.co = origin + x * X + y * Y + z * Z
    return o


def scale(o, sx=1.0, sy=1.0, sz=1.0):
    for v in o.data.vertices:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    return o


def along(name, profile, material, origin, direction, segs=40):
    return place(lathe(name, profile, material, segs), origin, *frame(direction))


def around_y(name, profile, material, cx, cz, segs=48):
    return shift(lathe(name, profile, material, segs), cx, 0, cz)


def beam(name, p0, p1, w, t, material, up=(0, 0, 1), bevel=0.002):
    p0, p1 = V(p0), V(p1)
    d = (p1 - p0)
    length = d.length
    d.normalize()
    up = V(up)
    z = (up - d * up.dot(d)).normalized()
    x = d.cross(z)
    o = box(name, (0, length / 2, 0), (w, length, t), material, bevel)
    return place(o, p0, x, d, z)


def loft(name, sections, material):
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y, z)) for x, z in pts] for y, pts in sections]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _to_obj(name, bm, material)


def lobes(circles, center, n=56):
    cx, cz = center
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        ux, uz = math.cos(a), math.sin(a)
        best = 0.0
        for x, z, r in circles:
            dx, dz = x - cx, z - cz
            b = ux * dx + uz * dz
            disc = r * r - (dx * dx + dz * dz - b * b)
            if disc >= 0:
                best = max(best, b + math.sqrt(disc))
        pts.append((cx + best * ux, cz + best * uz))
    return pts


def boot_profile(length, r0, r1, n, depth):
    pts = [(0.001, 0.0), (r0, 0.0)]
    steps = 2 * n
    for i in range(1, steps):
        f = i / steps
        base = r0 + (r1 - r0) * f
        pts.append((max(base + (depth if i % 2 else -depth * 0.3) * (1 - 0.5 * f), r1), length * f))
    pts += [(r1, length), (0.001, length)]
    return pts


def ujoint(c, a_in, a_out, material="steel"):
    c = V(c)
    out = []
    for k, a in enumerate((a_in, a_out)):
        x, y, z = frame(a)
        out.append(place(lathe("yoke_hub", [(0.001, 0.014), (0.015, 0.014), (0.015, 0.038), (0.001, 0.038)], material, 24), c, x, y, z))
        for s in (-1, 1):
            ctr = (s * 0.015, 0.006, 0) if k == 0 else (0, 0.006, s * 0.015)
            dims = (0.006, 0.026, 0.024) if k == 0 else (0.024, 0.026, 0.006)
            out.append(place(box("ear", ctr, dims, material, 0.002), c, x, y, z))
        arm = cyl("spider", (0, 0, 0), 0.0055, 0.036, "steel", verts=12, axis="X" if k == 0 else "Z")
        out.append(place(arm, c, x, y, z))
    return out


def lathe_arc(name, profile, cx, cz, a0, a1, material, segs=48):
    bm = bmesh.new()
    rings = []
    for i in range(segs + 1):
        a = a0 + (a1 - a0) * i / segs
        rings.append([bm.verts.new((cx + r * math.cos(a), y, cz + r * math.sin(a))) for r, y in profile])
    n = len(profile)
    for i in range(segs):
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _to_obj(name, bm, material)


def gear_ring(name, cx, cz, r_bore, r_root, r_tip, n, y0, y1, material, phase=0.0):
    bm = bmesh.new()
    outer, inner = [], []
    for k in range(n):
        a0 = phase + 2 * math.pi * k / n
        step = 2 * math.pi / n
        for f, r in ((0.0, r_root), (0.18, r_tip), (0.50, r_tip), (0.68, r_root)):
            a = a0 + f * step
            outer.append((cx + r * math.cos(a), cz + r * math.sin(a)))
            inner.append((cx + r_bore * math.cos(a), cz + r_bore * math.sin(a)))
    return ring_prism(name, outer, inner, y0, y1, material, bm)


def ring_prism(name, outer, inner, y0, y1, material, bm=None):
    bm = bm or bmesh.new()
    m = len(outer)
    o0 = [bm.verts.new((x, y0, z)) for x, z in outer]
    o1 = [bm.verts.new((x, y1, z)) for x, z in outer]
    i0 = [bm.verts.new((x, y0, z)) for x, z in inner]
    i1 = [bm.verts.new((x, y1, z)) for x, z in inner]
    for k in range(m):
        k2 = (k + 1) % m
        bm.faces.new((o0[k], o0[k2], o1[k2], o1[k]))
        bm.faces.new((i0[k2], i0[k], i1[k], i1[k2]))
        bm.faces.new((o0[k2], o0[k], i0[k], i0[k2]))
        bm.faces.new((o1[k], o1[k2], i1[k2], i1[k]))
    return _to_obj(name, bm, material)


def pitch(ratio):
    return C_IO / (1 + ratio), C_IO * ratio / (1 + ratio)


def teeth(r):
    return max(10, int(round(2 * r / MODULE)))


def spur(name, c, r, y0, y1, bore, material="steel"):
    return gear_ring(name, c[0], c[1], bore, r - 1.25 * MODULE / 2, r + MODULE / 2, teeth(r), y0, y1, material)


def case_circles(y, wall=0.0):
    if y >= Y_RING_ZONE:
        cs = [(I, R_CASE_I), (O, R_CASE_O_BIG), (D, R_CASE_D_BIG)]
    elif y >= Y_DIFF_ZONE:
        cs = [(I, R_CASE_I), (O, R_CASE_O_BIG), (D, R_CASE_D_SMALL)]
    else:
        cs = [(I, R_CASE_I), (O, R_CASE_O_SMALL)]
    return [(c[0], c[1], r - wall) for c, r in cs]


def outline(y, wall=0.0, grow=0.0):
    return lobes([(x, z, r + grow) for x, z, r in case_circles(y, wall)], CASE_C)


def top_z(poly, x):
    best = None
    n = len(poly)
    for k in range(n):
        (x0, z0), (x1, z1) = poly[k], poly[(k + 1) % n]
        if min(x0, x1) <= x <= max(x0, x1) and x0 != x1:
            z = z0 + (z1 - z0) * (x - x0) / (x1 - x0)
            best = z if best is None else max(best, z)
    return best


def case_top_over(x0, x1, y0, y1):
    best = -1.0
    for y in (y0, (y0 + y1) / 2, y1):
        poly = outline(y)
        for k in range(9):
            z = top_z(poly, x0 + (x1 - x0) * k / 8)
            if z is not None:
                best = max(best, z)
    return best


def circle_like(poly, c, r):
    out = []
    for x, z in poly:
        a = math.atan2(z - CASE_C[1], x - CASE_C[0])
        out.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return out


def shell_loft(name, ys, material):
    bm = bmesh.new()
    outer = [[bm.verts.new((x, y, z)) for x, z in outline(y)] for y in ys]
    inner = [[bm.verts.new((x, y, z)) for x, z in outline(y, CASE_WALL)] for y in ys]
    n = len(outer[0])
    for rings, flip in ((outer, False), (inner, True)):
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                k2 = (k + 1) % n
                f = (a[k], a[k2], b[k2], b[k])
                bm.faces.new(tuple(reversed(f)) if flip else f)
    for j, flip in ((0, True), (-1, False)):
        for k in range(n):
            k2 = (k + 1) % n
            f = (outer[j][k], outer[j][k2], inner[j][k2], inner[j][k])
            bm.faces.new(tuple(reversed(f)) if flip else f)
    return _to_obj(name, bm, material)


def bell_flange_outline():
    tx, tz = D
    out = []
    n = 128
    for k in range(n):
        a = 2 * math.pi * k / n
        ux, uz = math.cos(a), math.sin(a)
        r = BELL_R
        dx, dz = tx - I[0], tz - I[1]
        b = ux * dx + uz * dz
        perp2 = dx * dx + dz * dz - b * b
        nr = TUBE_R + 0.001
        if b > 0 and perp2 < nr * nr:
            r = min(r, b - math.sqrt(nr * nr - perp2))
        out.append((I[0] + r * ux, I[1] + r * uz))
    return out


def gearbox():
    ix, iz = I
    dx, dz = D
    p = []
    sy = STARTER_SEAT[1]
    rear = [(0.088, Y_PART + 0.005), (0.104, 0.600), (0.121, 0.625), (0.1255, sy), (0.1215, sy), (0.117, 0.625), (0.100, 0.600),
            (0.084, Y_PART + 0.005)]
    front = [(0.1255, sy), (BELL_IN + 0.004, 0.648), (BELL_IN + 0.004, Y_FLANGE), (BELL_IN, Y_FLANGE), (BELL_IN, 0.648), (0.1215, sy)]
    sa = math.atan2(STARTER_SEAT[2] - iz, STARTER_SEAT[0] - ix)
    p.append(lathe_arc("bell_front", front, ix, iz, sa + math.radians(9), sa + 2 * math.pi - math.radians(9), "cast_aluminium", 64))
    p.append(lathe_arc("bell_rear", rear, ix, iz, sa + STARTER_WINDOW, sa + 2 * math.pi - STARTER_WINDOW, "cast_aluminium", 56))
    fl = bell_flange_outline()
    p.append(ring_prism("bell_flange", fl, [(ix + BELL_IN * math.cos(2 * math.pi * k / len(fl)), iz + BELL_IN * math.sin(2 * math.pi * k / len(fl)))
                                             for k in range(len(fl))], Y_FLANGE, FACE_Y - 0.0005, "cast_aluminium"))
    p.append(around_y("output_tube", [(TUBE_R - 0.0055, Y_PART), (TUBE_R, Y_PART), (TUBE_R, FACE_Y - 0.0005), (TUBE_R - 0.0055, FACE_Y - 0.0005)],
                      "cast_aluminium", dx, dz, 32))
    ys = [END_Y, END_Y + 0.007, Y_DIFF_ZONE - 0.0005, Y_DIFF_ZONE, Y_RING_ZONE - 0.0005, Y_RING_ZONE, Y_PART]
    p.append(shell_loft("gear_case", ys, "cast_aluminium"))
    end = outline(END_Y)
    p.append(ring_prism("end_cover", end, circle_like(end, I, 0.004), END_Y - 0.004, END_Y + 0.001, "cast_aluminium"))
    part_o = lobes([(ix, iz, 0.094)] + [(x, z, r) for x, z, r in case_circles(Y_PART)], CASE_C)
    p.append(ring_prism("partition", part_o, circle_like(part_o, I, 0.016), Y_PART, Y_PART + 0.008, "cast_aluminium"))
    split = lobes([(x, z, r + (0.0 if (x, z) == D else 0.006)) for x, z, r in case_circles(Y_PART)], CASE_C)
    p.append(ring_prism("split_flange", split, outline(Y_PART, CASE_WALL - 0.001), Y_PART - 0.008, Y_PART, "cast_aluminium"))
    cy = END_Y + 0.030
    cover = outline(cy, grow=0.005)
    p.append(ring_prism("cover_flange", cover, outline(cy, CASE_WALL - 0.001), cy - 0.005, cy + 0.005, "cast_aluminium"))
    for pts, y, k0 in ((cover, cy - 0.008, 0), (split, Y_PART - 0.011, 3)):
        for k in range(k0, len(pts), 7):
            x, z = pts[k]
            if math.hypot(x - D[0], z - D[1]) < R_CASE_D_BIG + 0.012:
                continue
            p.append(cyl("bolt", (x + (CASE_C[0] - x) * 0.04, y, z + (CASE_C[1] - z) * 0.04), 0.0055, 0.008, "steel", verts=6))
    for deg in (20, 60, 100, 140):
        p.append(shift(box("rib", ((BELL_IN + BELL_R) / 2, 0.666, 0), (BELL_R - BELL_IN, 0.034, 0.008), "cast_aluminium", 0.002,
                           rot_y=-math.radians(deg)), ix, 0, iz))
    for deg in (5, 60, 115, 245, 290):
        a = math.radians(deg)
        p.append(cyl("flange_boss", (ix + (BELL_R + 0.004) * math.cos(a), 0.6775, iz + (BELL_R + 0.004) * math.sin(a)), 0.012, 0.031,
                     "cast_aluminium", verts=16))
    sx, sy, sz = STARTER_SEAT
    toward = math.atan2(iz - sz, ix - sx)
    a0, a1 = toward + math.radians(70), toward + math.radians(290)
    p.append(lathe_arc("starter_pad", [(0.033, sy), (0.050, sy), (0.050, FLY_Y0 - 0.0045), (0.033, FLY_Y0 - 0.0045)], sx, sz, a0, a1,
                       "cast_aluminium", 32))
    p.append(lathe_arc("starter_face", [(0.033, sy - 0.0015), (0.049, sy - 0.0015), (0.049, sy), (0.033, sy)], sx, sz, a0, a1,
                       mat("machined_face", (0.80, 0.80, 0.78), 0.9, 0.18), 32))
    ang = math.atan2(sz - iz, sx - ix)
    for s in (-1, 1):
        bx = sx + s * 0.050 * math.cos(ang + math.pi / 2)
        bz = sz + s * 0.050 * math.sin(ang + math.pi / 2)
        p.append(cyl("starter_boss", (bx, (sy + Y_FLANGE) / 2, bz), 0.011, Y_FLANGE - sy, "cast_aluminium", verts=16))
        p.append(cyl("starter_hole", (bx, sy - 0.0005, bz), 0.005, 0.002, "paint_black", verts=12))
    p.append(around_y("guide_sleeve", [(0.0135, Y_PART + 0.008), (0.020, Y_PART + 0.008), (0.020, 0.613), (0.0135, 0.613)],
                      "cast_aluminium", ix, iz, 24))
    for y, c in ((END_Y + 0.001, I), (END_Y + 0.001, O)):
        p.append(around_y("bearing_boss", [(0.016, y), (0.024, y), (0.024, y + 0.012), (0.016, y + 0.012)], "cast_aluminium", c[0], c[1], 24))
    p.append(around_y("seal_boss_left", [(0.017, Y_DIFF_ZONE - 0.004), (0.028, Y_DIFF_ZONE - 0.004), (0.028, Y_DIFF_ZONE + 0.003),
                                         (0.017, Y_DIFF_ZONE + 0.003)], "cast_aluminium", dx, dz, 24))
    mx, my, mz = MOUNT_SEAT
    mb = case_top_over(mx - 0.034, mx + 0.034, my - 0.027, my + 0.027) - 0.002
    p.append(box("mount_pedestal", (mx, my, (mz - 0.0005 + mb) / 2), (0.068, 0.054, mz - 0.0005 - mb), "cast_aluminium", 0.006))
    for s in (-1, 1):
        rb = case_top_over(mx + s * 0.040 - 0.006, mx + s * 0.040 + 0.006, my - 0.006, my + 0.006) - 0.002
        p.append(box("pedestal_rib", (mx + s * 0.040, my, (mz - 0.010 + rb) / 2), (0.012, 0.012, mz - 0.010 - rb), "cast_aluminium", 0.002))
    lx, lz = LEVER_PIVOT.x, LEVER_PIVOT.z
    r_at = 0.100 + (0.117 - 0.100) * (LEVER_PIVOT.y - 0.600) / 0.025
    bell_top = iz + math.sqrt(r_at * r_at - (lx - ix) ** 2)
    p.append(cyl("fork_boss", (lx, LEVER_PIVOT.y, (bell_top - 0.006 + lz - 0.008) / 2), 0.015, lz - 0.008 - bell_top + 0.006,
                 "cast_aluminium", verts=24, axis="Z"))
    sc, ss = SHIFT_C, SHIFT_S
    t_bot = sc.z - ss.z / 2 - 0.060
    t_top = sc.z - ss.z / 2
    p.append(box("shift_tower", (sc.x, sc.y, (t_bot + t_top) / 2), (ss.x - 0.004, ss.y + 0.010, t_top - t_bot), "cast_aluminium", 0.006))
    nx = sc.x - 0.075
    nz = top_z(outline(sc.y), nx) - 0.012
    p.append(beam("shift_neck", V((nx, sc.y, nz)), V((sc.x - 0.012, sc.y, t_bot + 0.020)), 0.050, 0.030, "cast_aluminium",
                  up=(1, 0, 1), bevel=0.006))
    bz = top_z(outline(0.380), 0.724)
    p.append(cyl("breather", (0.724, 0.38, bz + 0.012), 0.006, 0.03, "steel", verts=12, axis="Z"))
    p.append(cyl("breather_cap", (0.724, 0.38, bz + 0.028), 0.010, 0.007, "plastic_black", verts=16, axis="Z"))
    return p


def input_shaft():
    c = I
    y_end = FLY_Y1 - 0.006
    p = [around_y("shaft", [(0.001, END_Y + 0.004), (0.012, END_Y + 0.004), (0.012, DISC_HUB[1]), (0.0075, DISC_HUB[1] + 0.002),
                            (0.0075, y_end), (0.001, y_end)], "steel", c[0], c[1], 24)]
    for k in range(12):
        a = 2 * math.pi * k / 12
        p.append(shift(box("spline", (0.0125 * math.cos(a), (DISC_HUB[0] + DISC_HUB[1]) / 2, 0.0125 * math.sin(a)),
                           (0.002, DISC_HUB[1] - DISC_HUB[0] + 0.010, 0.002), "steel", 0), c[0], 0, c[1]))
    for g, (y0, y1) in GEAR_Y.items():
        if g == "R":
            p.append(spur("gear_R", c, R_REV_IN, y0, y1, 0.011))
        else:
            p.append(spur(f"gear_{g}", c, pitch(RATIOS[g])[0], y0, y1, 0.011))
    for y in (END_Y + 0.010, Y_PART - 0.003):
        p.append(around_y("bearing", [(0.012, y - 0.006), (0.020, y - 0.006), (0.020, y + 0.006), (0.012, y + 0.006)], "steel", c[0], c[1], 24))
    return p


def output_shaft():
    c = O
    p = [around_y("shaft", [(0.001, END_Y + 0.004), (0.014, END_Y + 0.004), (0.014, Y_PART - 0.001), (0.001, Y_PART - 0.001)], "steel", c[0], c[1], 24)]
    for g, (y0, y1) in GEAR_Y.items():
        if g != "R":
            p.append(spur(f"gear_{g}", c, pitch(RATIOS[g])[1], y0, y1, 0.0145))
    p.append(spur("final_pinion", c, R_PINION, RING_Y[0], RING_Y[1], 0.0135))
    for name, (y0, y1), rev in SYNCHROS:
        p.append(around_y(name + "_hub", [(0.0145, y0 + 0.002), (0.026, y0 + 0.002), (0.026, y1 - 0.002), (0.0145, y1 - 0.002)], "steel", c[0], c[1], 32))
        ym = (y0 + y1) / 2
        p.append(around_y(name + "_sleeve", [(0.027, y0), (0.034, y0), (0.034, ym - 0.002), (0.031, ym - 0.002), (0.031, ym + 0.002),
                                             (0.034, ym + 0.002), (0.034, y1), (0.027, y1)], mat("synchro_brass", (0.72, 0.55, 0.25), 0.8, 0.35),
                          c[0], c[1], 32))
        for yy in (y0 - 0.002, y1 + 0.002):
            p.append(around_y(name + "_cone", [(0.020, yy - 0.0015), (0.029, yy - 0.0015), (0.029, yy + 0.0015), (0.020, yy + 0.0015)],
                              mat("synchro_brass", (0.72, 0.55, 0.25), 0.8, 0.35), c[0], c[1], 32))
        if rev:
            p.append(gear_ring(name + "_reverse", c[0], c[1], 0.034, R_REV_OUT - 0.0027, R_REV_OUT + 0.0011, teeth(R_REV_OUT),
                               y0 + 0.003, y1 - 0.003, "steel"))
    for y in (END_Y + 0.010, Y_PART - 0.003):
        p.append(around_y("bearing", [(0.014, y - 0.006), (0.022, y - 0.006), (0.022, y + 0.006), (0.014, y + 0.006)], "steel", c[0], c[1], 24))
    return p


def reverse_idler():
    c = P_IDLER
    y0, y1 = SYNCHROS[0][1]
    return [around_y("shaft", [(0.001, y0 - 0.004), (0.006, y0 - 0.004), (0.006, Y_PART), (0.001, Y_PART)], "steel", c[0], c[1], 16),
            spur("idler", c, R_IDLER, y0 + 0.003, y1 - 0.003, 0.0062)]


def differential():
    dx, dz = D
    p = [gear_ring("ring_gear", dx, dz, 0.060, R_RING - 1.25 * MODULE / 2, R_RING + MODULE / 2, teeth(R_RING), RING_Y[0], RING_Y[1], "steel")]
    p.append(around_y("ring_flange", [(0.030, RING_Y[0] - 0.004), (0.061, RING_Y[0] - 0.004), (0.061, RING_Y[0] + 0.004),
                                      (0.030, RING_Y[0] + 0.004)], "iron", dx, dz, 48))
    yl, yr = Y_DIFF_ZONE + 0.006, RING_Y[1] + 0.002
    p.append(around_y("case_left", [(0.0135, yl), (0.030, yl), (0.034, yl + 0.008), (0.0135, yl + 0.008)], "iron", dx, dz, 32))
    p.append(around_y("case_right", [(0.0135, yr - 0.010), (0.034, yr - 0.010), (0.030, yr), (0.0135, yr)], "iron", dx, dz, 32))
    ym = (yl + 0.008 + yr - 0.010) / 2
    pa = math.atan2(O[1] - dz, O[0] - dx) + math.pi / 2
    ux, uz = math.cos(pa), math.sin(pa)
    for s in (-1, 1):
        p.append(beam("cage_strap", V((dx + s * 0.034 * ux, yl + 0.004, dz + s * 0.034 * uz)), V((dx + s * 0.034 * ux, yr - 0.005, dz + s * 0.034 * uz)),
                      0.020, 0.008, "iron", up=(s * ux, 0, s * uz)))
        sat = V((dx + s * 0.016 * ux, ym, dz + s * 0.016 * uz))
        p.append(along("satellite", [(0.004, 0.0), (0.006, 0.0), (0.016, 0.006), (0.015, 0.011), (0.004, 0.011)], "steel", sat, (s * ux, 0, s * uz), 20))
    p.append(beam("cross_pin", V((dx - 0.036 * ux, ym, dz - 0.036 * uz)), V((dx + 0.036 * ux, ym, dz + 0.036 * uz)), 0.009, 0.009, "steel",
                  up=(0, 1, 0), bevel=0.003))
    for s in (-1, 1):
        y = ym + s * 0.012
        p.append(along("side_gear", [(0.0135, 0.0), (0.019, 0.0), (0.019, 0.004), (0.010, 0.012), (0.0135, 0.012)], "steel",
                       V((dx, y, dz)), (0, s, 0), 24))
    p.append(around_y("output_left", [(0.001, JOINT_L.y + 0.050), (0.0135, JOINT_L.y + 0.050), (0.0135, ym - 0.012), (0.001, ym - 0.012)],
                      "steel", dx, dz, 20))
    p.append(around_y("output_right", [(0.001, ym + 0.012), (0.013, ym + 0.012), (0.013, JOINT_R.y - 0.053), (0.001, JOINT_R.y - 0.053)],
                      "steel", dx, dz, 20))
    return p


def flywheel():
    ix, iz = I
    fy0, fy1 = FLY_Y0, FLY_Y1
    prof = [(0.011, fy0 + 0.0095), (0.046, fy0 + 0.0095), (0.052, fy0), (FLY_R, fy0), (FLY_R, fy1), (0.031, fy1), (0.031, fy1 - 0.004),
            (0.011, fy1 - 0.004)]
    p = [around_y("disc", prof, "iron", ix, iz, 64),
         around_y("friction_face", [(0.053, fy0 - 0.0004), (FLY_R - 0.003, fy0 - 0.0004), (FLY_R - 0.003, fy0), (0.053, fy0)],
                  mat("machined_face", (0.80, 0.80, 0.78), 0.9, 0.18), ix, iz, 64),
         gear_ring("ring_gear", ix, iz, FLY_R - 0.0015, RING_FLY_ROOT, RING_FLY_TIP, RING_FLY_TEETH, fy0 + 0.0095, fy1 - 0.003, "steel")]
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        p.append(cyl("crank_bolt", (ix + 0.019 * math.cos(a), fy0 + 0.0075, iz + 0.019 * math.sin(a)), 0.0055, 0.004, "steel", verts=6))
    return p


def clutch_disc():
    ix, iz = I
    h0, h1 = DISC_HUB
    fr = mat("clutch_lining", (0.30, 0.24, 0.18), 0.0, 0.9)
    yA = FLY_Y0 - 0.0005
    p = [around_y("lining_flywheel", [(0.0675, yA - 0.003), (DISC_R, yA - 0.003), (DISC_R, yA), (0.0675, yA)], fr, ix, iz, 64),
         around_y("segment_plate", [(0.045, yA - 0.0045), (DISC_R - 0.002, yA - 0.0045), (DISC_R - 0.002, yA - 0.003), (0.045, yA - 0.003)],
                  "steel", ix, iz, 64),
         around_y("lining_plate", [(0.0675, yA - 0.0075), (DISC_R, yA - 0.0075), (DISC_R, yA - 0.0045), (0.0675, yA - 0.0045)], fr, ix, iz, 64),
         around_y("hub_flange", [(0.022, yA - 0.0060), (0.050, yA - 0.0060), (0.050, yA - 0.0035), (0.022, yA - 0.0035)], "steel", ix, iz, 48),
         around_y("hub", [(0.0125, h0), (0.022, h0), (0.022, h1), (0.0125, h1)], "steel", ix, iz, 32)]
    for k in range(6):
        p.append(shift(box("damper_spring", (0.038, yA - 0.0048, 0), (0.011, 0.009, 0.022), "steel", 0, rot_y=k * math.pi / 3 + 0.25), ix, 0, iz))
    for k in range(18):
        a = 2 * math.pi * k / 18
        p.append(cyl("rivet", (ix + 0.081 * math.cos(a), yA - 0.0038, iz + 0.081 * math.sin(a)), 0.0018, 0.0068, "steel", verts=6))
    return p


def pressure_plate():
    ix, iz = I
    y0 = FLY_Y0 - 0.0085
    cover = [(0.118, FLY_Y0 - 0.0005), (0.118, FLY_Y0 - 0.0035), (0.109, FLY_Y0 - 0.0035), (0.108, y0 - 0.016), (0.100, y0 - 0.022),
             (0.072, y0 - 0.022), (0.072, y0 - 0.0195), (0.098, y0 - 0.0195), (0.1055, y0 - 0.014), (0.1065, FLY_Y0 - 0.0005)]
    p = [around_y("cover", cover, "steel", ix, iz, 64),
         around_y("pressure_ring", [(0.069, y0 - 0.010), (0.097, y0 - 0.010), (0.097, y0), (0.069, y0)], "iron", ix, iz, 64),
         around_y("diaphragm_rim", [(0.060, y0 - 0.0135), (0.086, y0 - 0.0125), (0.086, y0 - 0.0108), (0.060, y0 - 0.0118)], "steel", ix, iz, 64)]
    yt = RELEASE_FACE + 0.0012
    for k in range(18):
        a = 2 * math.pi * k / 18
        ca, sa = math.cos(a), math.sin(a)
        p.append(beam("finger", V((ix + 0.0245 * ca, yt, iz + 0.0245 * sa)), V((ix + 0.062 * ca, y0 - 0.0130, iz + 0.062 * sa)),
                      0.0085, 0.0018, "steel", up=(0, 1, 0), bevel=0))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        p.append(beam("strap", V((ix + 0.101 * math.cos(a), y0 - 0.005, iz + 0.101 * math.sin(a))),
                      V((ix + 0.1035 * math.cos(a + 0.35), FLY_Y0 - 0.0045, iz + 0.1035 * math.sin(a + 0.35))), 0.007, 0.0015, "steel",
                      up=(0, 1, 0), bevel=0))
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.append(cyl("cover_bolt", (ix + 0.111 * math.cos(a), FLY_Y0 - 0.0055, iz + 0.111 * math.sin(a)), 0.005, 0.004, "steel", verts=6))
    return p


def release_bearing():
    ix, iz = I
    yf = RELEASE_FACE
    return [around_y("bearing", [(0.024, yf - 0.016), (0.036, yf - 0.016), (0.036, yf - 0.004), (0.031, yf), (0.024, yf)], "steel", ix, iz, 40),
            around_y("carrier", [(0.0205, yf - 0.022), (0.026, yf - 0.022), (0.026, yf - 0.006), (0.0205, yf - 0.006)], "plastic_black", ix, iz, 32),
            around_y("carrier_ears", [(0.026, yf - 0.021), (0.042, yf - 0.021), (0.042, yf - 0.017), (0.026, yf - 0.017)], "plastic_black", ix, iz, 32)]


def clutch():
    ix, iz = I
    p = []
    fx, fy, fz = LEVER_PIVOT
    f0 = iz + 0.068
    yb = RELEASE_FACE - 0.019
    p.append(cyl("fork_shaft", (fx, fy, (f0 + fz + 0.010) / 2), 0.008, fz + 0.010 - f0, "steel", verts=16, axis="Z"))
    p.append(box("fork_bridge", (ix, yb - 0.006, f0), (0.100, 0.008, 0.012), "steel", 0.002))
    for s in (-1, 1):
        p.append(box("fork_arm", (ix + s * 0.047, yb - 0.006, (f0 + iz) / 2), (0.010, 0.008, f0 - iz + 0.010), "steel", 0.002))
        p.append(box("fork_finger", (ix + s * 0.044, yb - 0.0035, iz), (0.006, 0.004, 0.014), "steel", 0.001))
    e = LEVER_EYE
    arm = e - LEVER_PIVOT
    p.append(cyl("lever_hub", LEVER_PIVOT, 0.013, 0.012, "steel", verts=20, axis="Z"))
    p.append(beam("release_lever", LEVER_PIVOT, e + arm.normalized() * 0.010, 0.016, 0.005, "steel"))
    p.append(cyl("lever_bolt", LEVER_PIVOT + V((0, 0, 0.008)), 0.007, 0.006, "steel", verts=6, axis="Z"))
    p.append(cyl("lever_eye", e, 0.010, 0.006, "steel", verts=16, axis="Z"))
    return p


def shift_levers():
    sc, ss = SHIFT_C, SHIFT_S
    zt = sc.z - ss.z / 2
    p = []
    for k, (dy, z) in enumerate(((-0.015, sc.z + 0.007), (0.015, sc.z - 0.007))):
        y = sc.y + dy
        x0 = sc.x - 0.018 + 0.004 * k
        p.append(cyl("lever_shaft", (x0, y, (zt + z) / 2), 0.008, z - zt + 0.004, "steel", verts=16, axis="Z"))
        p.append(box("lever", ((x0 + sc.x + ss.x / 2 - 0.004) / 2, y, z), (sc.x + ss.x / 2 - 0.004 - x0, 0.014, 0.006), "steel", 0.002))
        p.append(sphere("lever_ball", (sc.x + ss.x / 2 - 0.006, y, z), 0.007, "steel", 12))
    return p


def clutch_cable():
    p = []
    b = CABLE_BRACKET
    route = list(CABLE_ROUTE)
    u = (route[1] - route[0]).normalized()
    case_top = case_top_over(b.x - 0.017, b.x + 0.017, b.y - 0.017, b.y + 0.017) + 0.0005
    p.append(beam("bracket_stand", V((b.x, b.y, case_top)), b + V((0, 0, 0.016)), 0.030, 0.004, "steel", up=u))
    p.append(box("bracket_foot", (b.x, b.y, case_top + 0.002), (0.034, 0.034, 0.005), "steel", 0.001))
    p.append(cyl("bracket_bolt", (b.x, b.y, case_top + 0.007), 0.006, 0.006, "steel", verts=6, axis="Z"))
    p.append(along("end_ferrule", [(0.001, -0.004), (0.0085, -0.004), (0.0085, 0.030), (0.006, 0.036), (0.001, 0.036)],
                   "steel", b, u, 16))
    p.append(along("ferrule_nut", [(0.001, -0.009), (0.010, -0.009), (0.010, -0.003), (0.001, -0.003)], "steel", b, u, 6))
    sheath = curve([b + u * 0.036] + route[1:], 10)
    p.append(tube("conduit", sheath, CABLE_R, "plastic_black", 10))
    eye = LEVER_EYE
    w = (eye - b)
    p.append(along("inner_cable", [(0.001, -0.004), (0.0016, -0.004), (0.0016, w.length + 0.022), (0.001, w.length + 0.022)],
                   "steel", b, w, 8))
    p.append(along("adjust_thread", [(0.001, w.length - 0.020), (0.0032, w.length - 0.020), (0.0032, w.length + 0.022),
                                     (0.001, w.length + 0.022)], "steel", b, w, 10))
    p.append(along("adjust_seat", [(0.001, w.length + 0.003), (0.0065, w.length + 0.003), (0.0065, w.length + 0.008),
                                   (0.001, w.length + 0.008)], "rubber", b, w, 16))
    p.append(along("adjust_nut", [(0.001, w.length + 0.008), (0.0075, w.length + 0.008), (0.0075, w.length + 0.016),
                                  (0.001, w.length + 0.016)], "steel", b, w, 6))
    p.append(along("grommet", [(CABLE_R, -0.012), (0.020, -0.012), (0.020, -0.004), (0.016, 0.0), (0.016, 0.006), (0.020, 0.010),
                               (0.020, 0.016), (CABLE_R, 0.016)], "rubber", CABLE_FW, (1, 0, 0), 24))
    stop = V(PB["clutch_cable_stop"])
    hook = V(PB["clutch_cable_hook"])
    cab = [CABLE_FW, CABLE_FW + V((0.012, 0.006, 0.040)), V((1.016, (CABLE_FW.y + stop.y) / 2, 0.690)), V((1.019, stop.y, 0.760)),
           V((1.022, stop.y, 0.815)), V((stop.x - 0.030, stop.y, stop.z)), V((stop.x - 0.022, stop.y, stop.z))]
    p.append(tube("conduit_cabin", curve(cab, 8), CABLE_R, "plastic_black", 10))
    p.append(along("stop_ferrule", [(0.001, -0.022), (0.0075, -0.022), (0.0075, -0.001), (0.001, -0.001)], "steel", stop, (1, 0, 0), 12))
    p.append(cyl("cabin_cable", ((stop.x + hook.x) / 2 - 0.004, stop.y, hook.z), 0.0016, hook.x - stop.x - 0.008, "steel", verts=8, axis="X"))
    p.append(cyl("cable_end", (hook.x - 0.0075, stop.y, hook.z), 0.0035, 0.008, "steel", verts=10, axis="X"))
    return p


def coil_spring(name, p0, p1, R, wire, turns, material):
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    X, Y, Z = frame(d)
    n = int(turns * 12)
    pts = [p0 + Y * (d.length * k / n) + X * (R * math.cos(2 * math.pi * turns * k / n)) + Z * (R * math.sin(2 * math.pi * turns * k / n))
           for k in range(n + 1)]
    return tube(name, [p0 - Y * 0.004] + pts + [p1 + Y * 0.004], wire, material, 6)


def pedal_pad(c, n, t, w, l, ribs):
    alu = mat("pedal_alu", (0.80, 0.81, 0.83), 0.9, 0.28)
    s_ = t.cross(n).normalized()
    out = [place(box("pad_base", (0, 0, -0.006), (w, l, 0.012), "rubber", 0.004), c, s_, t, n),
           place(box("pad_cover", (0, 0, 0.0015), (w - 0.004, l - 0.004, 0.003), alu, 0.0012), c, s_, t, n)]
    for k in range(ribs):
        u = (k - (ribs - 1) / 2) * (l - 0.022) / max(ribs - 1, 1)
        out.append(place(box("pad_rib", (0, u, 0.004), (w - 0.014, 0.0045, 0.002), "rubber", 0.0008), c, s_, t, n))
    return out


def clutch_pedal():
    p = []
    paint = mat("chassis_paint", (0.075, 0.075, 0.08), 0.35, 0.5)
    px, pz = PB["pivot"]["x"], PB["pivot"]["z"]
    y = PEDAL_Y
    hook = V(PB["clutch_cable_hook"])
    pad = V(PB["clutch_pad"])
    n = V((0.8, 0.0, 0.6))
    t = V((-0.6, 0.0, 0.8))
    back = pad - n * 0.014
    up = [V((hook.x + 0.001, y, hook.z + 0.012)), V((hook.x + 0.001, y, hook.z)), V((px, y, pz + 0.014))]
    arm = [V((px + 0.001, y, pz - 0.014)), V((px + 0.006, y, pz - 0.080)), V((px + 0.022, y, pz - 0.180)), V((px + 0.060, y, 0.525)),
           V((back.x - 0.050, y, 0.462)), back]
    p.append(flat_arm("arm_top", curve(up, 4), 0.022, 0.008, paint))
    p.append(flat_arm("arm", curve(arm, 6), 0.026, 0.008, paint))
    p.append(along("pivot_bush", [(0.0064, -0.015), (0.0125, -0.015), (0.0125, 0.015), (0.0064, 0.015)], "plastic_white", (px, y, pz), (0, 1, 0), 20))
    p.append(along("pivot_sleeve", [(0.0125, -0.011), (0.016, -0.011), (0.016, 0.011), (0.0125, 0.011)], paint, (px, y, pz), (0, 1, 0), 20))
    p.append(cyl("hook_pin", hook, 0.005, 0.020, "steel", verts=12))
    p.append(place(box("pad_mount", (0, 0, 0), (0.040, 0.050, 0.012), paint, 0.002), back - n * 0.002, V((0, 1, 0)), t, n))
    p += pedal_pad(pad, n, t, 0.066, 0.060, 5)
    sc = V(PB["clutch_switch_contact"])
    p.append(box("striker", (sc.x - 0.0012, y, sc.z), (0.0024, 0.012, 0.014), "rubber", 0.0006))
    sy = y + 0.0145
    p.append(box("spring_tab", (px + 0.010, sy - 0.0025, 0.722), (0.010, 0.004, 0.008), paint, 0.0006))
    p.append(coil_spring("return_spring", (px + 0.013, sy, 0.721), (px + 0.037, sy, 0.713), 0.0045, 0.0009, 8, "steel"))
    return p


def flat_arm(name, pts, w, h, material):
    bm = bmesh.new()
    rings = []
    n = len(pts)
    for i, q in enumerate(pts):
        tg = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        s_ = tg.cross(V((0, 1, 0))).normalized()
        rings.append([bm.verts.new(q + s_ * a * w / 2 + V((0, b * h / 2, 0))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(n - 1):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _to_obj(name, bm, material)


def shift_cables():
    pieces = []
    sc, ss = SHIFT_C, SHIFT_S
    lx = sc.x + ss.x / 2 - 0.006
    bx = lx + 0.024
    fw = SHIFT_FW
    paths = []
    for k, (dy, z) in enumerate(((-0.015, sc.z + 0.007), (0.015, sc.z - 0.007))):
        y = sc.y + dy
        o = (k - 0.5) * 0.030
        paths.append((y, z, [V((bx + 0.012, y, z)), V((bx + 0.040, y + 0.05, z - 0.016)), V((fw.x - 0.030, fw.y + o - 0.035, fw.z + 0.020)),
                             V((fw.x, fw.y + o, fw.z)), V((1.04, 0.60 + o, 0.425)), V((1.10, 0.615 + o, 0.36)),
                             V((1.20, 0.70 + o * 0.8, 0.322)), V((1.32, 0.765 + o * 1.3, 0.30)), V((1.43, 0.795 + o * 1.3, 0.295)),
                             V((1.446, 0.795 + o * 1.3, 0.295))]))
    for y, z, path in paths:
        pieces.append(cyl("rod", ((lx + bx) / 2, y, z), 0.003, bx - lx, "steel", verts=8, axis="X"))
        pieces.append(cyl("end_fitting", (bx + 0.006, y, z), 0.008, 0.022, "steel", verts=6, axis="X"))
        pieces.append(cyl("eyelet", (lx, y, z), 0.009, 0.006, "plastic_black", verts=16, axis="Z"))
        pieces.append(tube("conduit", curve(path, 8), 0.0055, "plastic_black", 8))
    pieces.append(box("cable_bracket", (bx, sc.y, sc.z - 0.002), (0.005, 0.07, 0.040), "steel", 0.001))
    pieces.append(box("bracket_foot", ((bx + sc.x) / 2 + 0.010, sc.y, sc.z - ss.z / 2 - 0.0025), (bx - sc.x - 0.016, 0.06, 0.005), "steel", 0.001))
    pieces.append(along("grommet", [(0.026, 0.0), (0.050, 0.0), (0.050, 0.008), (0.040, 0.016), (0.030, 0.030), (0.026, 0.030)],
                        "rubber", fw, (1, 0, 0), 32))
    bx, by, bz = 1.52, 0.7975, 0.295
    pieces.append(box("base", (bx, by, bz), (0.14, 0.13, 0.05), "cast_aluminium", 0.008))
    pieces.append(box("base_flange", (bx, by, bz - 0.022), (0.17, 0.15, 0.006), "cast_aluminium", 0.002))
    for yy in (0.775, 0.815):
        pieces.append(box("cable_lug", (1.448, yy, bz), (0.012, 0.022, 0.024), "plastic_black", 0.002))
    up = V((0, 0, 1))
    pieces.append(place(lathe("pivot_dome", [(0.001, 0.0), (0.045, 0.0), (0.04, 0.02), (0.025, 0.032), (0.001, 0.035)], "plastic_black", 32),
                        (bx, by, bz + 0.024), *frame(up)))
    top = V((1.555, by, 0.60))
    lever = curve([(bx, by, bz + 0.03), (1.528, by, 0.44), (top.x, by, top.z - 0.03)], 6)
    pieces.append(tube("lever", lever, 0.0075, "steel", 12))
    ldir = (top - V(lever[-2])).normalized()
    pieces.append(along("boot", boot_profile(0.09, 0.044, 0.010, 4, 0.006), "rubber", (bx, by, bz + 0.032),
                        (V(lever[3]) - V((bx, by, bz + 0.03))).normalized(), 32))
    pieces.append(along("knob", [(0.001, -0.032), (0.012, -0.032), (0.020, -0.022), (0.027, 0.0), (0.026, 0.018), (0.016, 0.032), (0.001, 0.036)],
                        mat("leather_black", (0.05, 0.045, 0.045), 0.0, 0.7), top, ldir, 32))
    pieces.append(along("knob_trim", [(0.020, -0.036), (0.014, -0.036), (0.014, -0.030), (0.020, -0.028)],
                        mat("trim_silver", (0.70, 0.71, 0.73), 0.9, 0.25), top, ldir, 32))
    return pieces


def driveshaft(right):
    inw = V((0, -1, 0)) if right else V((0, 1, 0))
    jc = JOINT_R if right else JOINT_L
    wc = V((AX, WY_R if right else WY_L, TR))
    p = []
    hr = JOINT_MAX_R - 0.003
    housing = [(0.001, -0.012), (0.016, -0.012), (0.016, 0.004), (0.030, 0.006), (hr - 0.002, 0.012), (hr, 0.022), (hr, 0.078),
               (hr - 0.004, 0.090), (0.026, 0.098), (0.001, 0.098)]
    p.append(along("tripod_housing", housing, "iron", jc + inw * 0.050, -inw, 40))
    ci = jc
    hub = wc + inw * HUB_FACE
    bell = [(0.001, 0.0), (0.026, 0.0), (0.040, 0.012), (0.045, 0.030), (0.043, 0.052), (0.034, 0.068), (0.022, 0.072), (0.001, 0.072)]
    p.append(along("cv_bell", bell, "iron", hub + inw * 0.0005, inw, 40))
    spline = HUB_FACE + 0.040
    p.append(along("axle_spline", [(0.001, -0.002), (0.0115, -0.002), (0.0115, spline), (0.001, spline)], "steel", hub, -inw, 20))
    p.append(along("axle_thread", [(0.001, spline - 0.002), (0.008, spline - 0.002), (0.008, HUB_FACE + THREAD_END - 0.001),
                                   (0.006, HUB_FACE + THREAD_END), (0.001, HUB_FACE + THREAD_END)], "steel", hub, -inw, 12))
    co = wc + inw * (HUB_FACE + 0.035)
    d = co - ci
    length = d.length
    dn = d.normalized()
    mouth = 0.046
    p.append(along("shaft", [(0.001, 0.0), (0.0125, 0.0), (0.0125, length), (0.001, length)], "steel", ci, d, 20))
    p.append(along("inner_boot", boot_profile(0.105, 0.036, 0.0135, 5, 0.005), "rubber", ci + dn * mouth, d, 24))
    p.append(along("outer_boot", boot_profile(0.095, 0.036, 0.0135, 5, 0.005), "rubber", co - dn * 0.028, -d, 24))
    for s, r in ((mouth + 0.002, 0.038), (mouth + 0.103, 0.016), (length - 0.123, 0.016), (length - 0.030, 0.038)):
        p.append(along("clamp", [(r - 0.003, -0.004), (r + 0.002, -0.004), (r + 0.002, 0.004), (r - 0.003, 0.004)], "steel",
                       ci + dn * s, d, 24))
    return p


def tie_points(right):
    y0, y1 = HOUSING_Y
    bi = V((RX, y1 + 0.025 if right else y0 - 0.025, RZ))
    eye = V(IF["steering_arm_eye_right" if right else "steering_arm_eye_left"])
    return bi, eye - V((0, 0, 0.040)), eye


def rack():
    p = []
    y0, y1 = HOUSING_Y
    tr = RACK_TUBE_R
    housing = [(0.001, y0), (0.020, y0), (0.026, y0 + 0.006), (0.034, y0 + 0.012), (0.034, PIN_Y + 0.036),
               (tr, PIN_Y + 0.046), (tr, y1 - 0.025), (0.030, y1 - 0.019), (0.030, y1 - 0.010), (0.020, y1), (0.001, y1)]
    p.append(around_y("housing", housing, "cast_aluminium", RX, RZ, 40))
    p.append(along("pinion_housing", [(0.001, 0.0), (0.031, 0.0), (0.031, 0.068), (0.026, 0.076), (0.013, 0.079),
                                      (0.013, 0.086), (0.009, 0.086), (0.009, 0.100), (0.001, 0.100)], "cast_aluminium", PIN_O, PD, 40))
    p.append(place(box("pinion_cap", (0, 0.03, 0.0), (0.036, 0.03, 0.05), "cast_aluminium", 0.004), PIN_O, *frame(PD)))
    foot_z = IF["subframe_crossmember"]["z"][1] + 0.003
    kz = (RACK_TOP - 0.0012 - RZ)
    for y in RACK_MOUNTS_Y:
        bush = around_y("bushing", [(tr - 0.001, y - 0.016), (0.031, y - 0.016), (0.031, y + 0.016), (tr - 0.001, y + 0.016)], "rubber", 0, 0, 24)
        p.append(shift(scale(bush, 1.0, 1.0, (kz - 0.0013) / 0.031), RX, 0, RZ))
        band = around_y("clamp", [(0.031, y - 0.017), (0.036, y - 0.017), (0.036, y + 0.017), (0.031, y + 0.017)], "steel", 0, 0, 24)
        p.append(shift(scale(band, 1.0, 1.0, kz / 0.036), RX, 0, RZ))
        for s in (-1, 1):
            p.append(box("ear", (RX + s * 0.0385, y, RZ - 0.006), (0.005, 0.034, 0.026), "steel", 0.001))
        p.append(box("web", (RX + 0.004, y, (RZ - 0.018 + foot_z) / 2), (0.006, 0.034, RZ - 0.018 - foot_z), "steel", 0.001))
        p.append(box("saddle", (RX, y, RZ - 0.019), (0.077, 0.034, 0.004), "steel", 0.001))
        p.append(box("foot", (RX + 0.012, y, foot_z), (0.050, 0.034, 0.005), "steel", 0.001))
    for right in (False, True):
        end = V((RX, y1 if right else y0, RZ))
        bi, bo = tie_points(right)[:2]
        d = (bo - bi).normalized()
        p.append(along("boot", boot_profile(BOOT_L, 0.028, 0.0095, 5, 0.006), "rubber", end, (bo - end), 24))
        p.append(along("inner_rod", [(0.001, 0.0), (0.0075, 0.0), (0.0075, 0.10), (0.001, 0.10)], "steel", bi, d, 16))
        p.append(sphere("inner_ball", bi, 0.014, "steel", 12))
    return p


def tie_rod_end(right):
    bi, bo, eye = tie_points(right)
    d = bo - bi
    length = d.length
    top = eye.z + 0.026
    p = [
        along("jam_nut", [(0.001, 0.094), (0.0125, 0.094), (0.0125, 0.106), (0.001, 0.106)], "steel", bi, d, 6),
        along("body", [(0.001, 0.106), (0.0105, 0.106), (0.0105, 0.130), (0.013, 0.137), (0.012, length - 0.016),
                       (0.001, length - 0.016)], "iron", bi, d, 20),
        cyl("socket", bo, 0.020, 0.032, "iron", verts=24, axis="Z"),
        cyl("socket_cap", bo - V((0, 0, 0.018)), 0.015, 0.006, "iron", verts=24, axis="Z"),
        along("dust_boot", [(0.001, 0.0), (0.018, 0.0), (0.019, 0.003), (0.013, 0.008), (0.008, 0.0095), (0.001, 0.0095)],
              "rubber", bo + V((0, 0, 0.0155)), (0, 0, 1), 24),
        along("stud", [(0.001, 0.0), (0.0085, 0.0), (0.0065, top - bo.z - 0.03), (0.005, top - bo.z - 0.016), (0.001, top - bo.z - 0.016)],
              "steel", bo + V((0, 0, 0.016)), (0, 0, 1), 16),
        cyl("castle_nut", V((eye.x, eye.y, top - 0.008)), 0.009, 0.01, "steel", verts=6, axis="Z"),
    ]
    return p


def W(o):
    return place(o, WHEEL_C, LX, ND, UP)


def wheel():
    p = []
    rim = [(0.185 + 0.0145 * math.cos(a), 0.0145 * math.sin(a) * 1.15) for a in [2 * math.pi * k / 12 for k in range(12)]]
    p.append(W(lathe("rim", rim, "rubber", 64)))
    pad = scale(lathe("airbag", [(0.001, 0.012), (0.045, 0.011), (0.064, 0.004), (0.070, -0.012), (0.066, -0.040), (0.001, -0.040)], "plastic_black", 48), 1.08, 1, 0.86)
    p.append(W(pad))
    p.append(W(lathe("hub_shroud", [(0.001, -0.040), (0.058, -0.040), (0.050, -0.065), (0.022, -0.072), (0.001, -0.072)], "plastic_black", 40)))
    p.append(W(lathe("emblem", [(0.001, 0.0135), (0.016, 0.0135), (0.016, 0.0115), (0.001, 0.0115)], mat("trim_silver", (0.70, 0.71, 0.73), 0.9, 0.25), 32)))
    for s in (-1, 1):
        p.append(W(beam("spoke", (s * 0.060, -0.030, -0.012), (s * 0.176, -0.004, -0.028), 0.050, 0.016, "plastic_black", up=(0, 1, 0), bevel=0.005)))
        p.append(W(box("switch_panel", (s * 0.105, -0.010, -0.018), (0.040, 0.006, 0.034), "plastic_grey", 0.003)))
        for k in range(2):
            p.append(W(box("button", (s * (0.095 + 0.018 * k), -0.006, -0.018), (0.012, 0.004, 0.022), "plastic_black", 0.002)))
    p.append(W(beam("spoke_low", (0.0, -0.032, -0.055), (0.0, -0.004, -0.176), 0.060, 0.016, "plastic_black", up=(0, 1, 0), bevel=0.005)))
    return p


def column():
    p = [
        W(lathe("upper_shaft", [(0.001, -0.072), (0.011, -0.072), (0.011, -0.095), (0.001, -0.095)], "steel", 20)),
        W(lathe("jacket", [(0.001, -0.090), (0.029, -0.090), (0.029, -0.100), (0.025, -0.104), (0.025, -0.300),
                           (0.030, -0.306), (0.030, -0.322), (0.001, -0.322)], "paint_black", 32)),
        W(box("lock_housing", (0.0, -0.150, 0.033), (0.046, 0.060, 0.030), "cast_aluminium", 0.005)),
        W(cyl("key_cyl", (0.0, -0.140, 0.052), 0.010, 0.016, "steel", verts=16, axis="Z")),
        W(box("tilt_plate", (0.0, -0.225, 0.062), (0.14, 0.10, 0.006), "paint_black", 0.002)),
        W(box("tilt_side_l", (0.034, -0.225, 0.040), (0.006, 0.09, 0.045), "paint_black", 0.002)),
        W(box("tilt_side_r", (-0.034, -0.225, 0.040), (0.006, 0.09, 0.045), "paint_black", 0.002)),
        W(cyl("tilt_bolt", (0.0, -0.245, 0.028), 0.006, 0.09, "steel", verts=12, axis="X")),
        W(beam("tilt_lever", (0.04, -0.245, 0.028), (0.05, -0.12, 0.0), 0.014, 0.006, "plastic_black", up=(1, 0, 0))),
        W(lathe("lower_shaft", [(0.001, -0.405), (0.011, -0.405), (0.011, -0.466), (0.001, -0.466)], "steel", 20)),
    ]
    u1 = UPPER_JOINT
    u2 = LOWER_JOINT
    d = u2 - u1
    p += ujoint(u1, ND, d.normalized())
    p += ujoint(u2, -d.normalized(), -PD)
    length = d.length
    p.append(along("inter_shaft", [(0.001, 0.035), (0.010, 0.035), (0.010, length - 0.035), (0.001, length - 0.035)], "steel", u1, d, 16))
    p.append(along("inter_sleeve", [(0.001, 0.06), (0.0145, 0.06), (0.0145, 0.20), (0.012, 0.205), (0.001, 0.205)], "steel", u1, d, 20))
    t = (FW_X + 0.005 - u2.x) / (u1.x - u2.x)
    g = u2 + (u1 - u2) * t
    p.append(along("firewall_boot", [(0.011, -0.03), (0.016, -0.03), (0.040, -0.008), (0.050, -0.004), (0.050, 0.004),
                                     (0.030, 0.012), (0.016, 0.03), (0.011, 0.03)], "rubber", g, -d, 32))
    return p


def mdps():
    silver = "aluminium"
    p = [
        W(lathe("torque_sensor", [(0.001, -0.300), (0.036, -0.300), (0.036, -0.322), (0.001, -0.322)], silver, 32)),
        W(lathe("gear_housing", [(0.001, -0.318), (0.036, -0.318), (0.054, -0.332), (0.056, -0.392), (0.040, -0.408), (0.001, -0.408)], silver, 40)),
        W(cyl("worm_barrel", (0.0, -0.365, -0.050), 0.026, 0.11, silver, verts=24, axis="X")),
        W(cyl("motor_flange", (-0.060, -0.365, -0.050), 0.040, 0.010, silver, verts=32, axis="X")),
        W(cyl("motor", (-0.122, -0.365, -0.050), 0.038, 0.115, "paint_black", verts=32, axis="X")),
        W(cyl("motor_cap", (-0.185, -0.365, -0.050), 0.024, 0.012, silver, verts=24, axis="X")),
        W(box("motor_plug", (-0.10, -0.365, -0.094), (0.026, 0.020, 0.016), "plastic_black", 0.002)),
        W(box("ecu", (0.075, -0.360, -0.020), (0.032, 0.105, 0.085), silver, 0.004)),
        W(box("ecu_cover", (0.093, -0.360, -0.020), (0.004, 0.095, 0.075), "plastic_black", 0.002)),
        W(box("ecu_plug_a", (0.108, -0.335, -0.035), (0.028, 0.022, 0.030), "plastic_black", 0.002)),
        W(box("ecu_plug_b", (0.108, -0.385, -0.035), (0.028, 0.022, 0.030), "plastic_black", 0.002)),
    ]
    return p


def build():
    groups = {
        "transmission.gearbox": gearbox() + shift_levers(),
        "transmission.flywheel": flywheel(),
        "transmission.clutch_disc": clutch_disc(),
        "transmission.pressure_plate": pressure_plate(),
        "transmission.release_bearing": release_bearing(),
        "transmission.clutch": clutch(),
        "transmission.input_shaft": input_shaft(),
        "transmission.output_shaft": output_shaft(),
        "transmission.reverse_idler": reverse_idler(),
        "transmission.differential": differential(),
        "transmission.clutch_cable": clutch_cable(),
        "transmission.clutch_pedal": clutch_pedal(),
        "transmission.shift_lever_cables": shift_cables(),
        "transmission.fill_drain_plugs": [
            cyl("fill_boss", (D[0] - R_CASE_D_BIG - 0.006, 0.560, D[1] + 0.015), 0.016, 0.02, "cast_aluminium", verts=24, axis="X"),
            cyl("fill_plug", (D[0] - R_CASE_D_BIG - 0.020, 0.560, D[1] + 0.015), 0.012, 0.010, "steel", verts=6, axis="X"),
            cyl("drain_boss", (D[0], 0.560, D[1] - R_CASE_D_BIG - 0.006), 0.016, 0.016, "cast_aluminium", verts=24, axis="Z"),
            cyl("drain_plug", (D[0], 0.560, D[1] - R_CASE_D_BIG - 0.0155), 0.011, 0.010, "steel", verts=6, axis="Z"),
        ],
        "axles.left_driveshaft": driveshaft(False),
        "axles.right_driveshaft": driveshaft(True),
        "steering.rack": rack(),
        "steering.left.tie_rod_end": tie_rod_end(False),
        "steering.right.tie_rod_end": tie_rod_end(True),
        "steering.column": column(),
        "steering.mdps_motor": mdps(),
        "steering.wheel": wheel(),
    }
    objs = [part(pid, pieces, layout.info(pid)["nombre_es"]) for pid, pieces in groups.items()]
    for o in objs:
        for k, v in anim_props().get(o.name, {}).items():
            if v is not None:
                o[k] = v
    return objs


def anim_props():
    ax = [0.0, -1.0, 0.0]
    crank = [I[0], FACE_Y, I[1]]
    out_r = {g: -1.0 / r for g, r in RATIOS.items()}
    out_r["R"] = 1.0 / REVERSE
    return {
        "transmission.flywheel": {"axis_origin": crank, "axis_dir": ax, "ratio": 1.0},
        "transmission.clutch_disc": {"axis_origin": crank, "axis_dir": ax, "ratio": 1.0, "ratio_note": "con el embrague acoplado"},
        "transmission.pressure_plate": {"axis_origin": crank, "axis_dir": ax, "ratio": 1.0},
        "transmission.release_bearing": {"axis_origin": crank, "axis_dir": ax, "ratio": None},
        "transmission.input_shaft": {"axis_origin": [I[0], Y_PART, I[1]], "axis_dir": ax, "ratio": 1.0, "ratio_note": "con el embrague acoplado"},
        "transmission.output_shaft": {"axis_origin": [O[0], Y_PART, O[1]], "axis_dir": ax, "ratio": None, "ratio_by_gear": out_r,
                                      "gear_ratios": dict(RATIOS, R=REVERSE)},
        "transmission.reverse_idler": {"axis_origin": [P_IDLER[0], Y_PART, P_IDLER[1]], "axis_dir": ax, "ratio": None,
                                       "ratio_by_gear": {"R": -R_REV_IN / R_IDLER}},
        "transmission.differential": {"axis_origin": [D[0], Y_PART, D[1]], "axis_dir": ax, "ratio": None,
                                      "ratio_by_gear": {g: -v / FINAL for g, v in out_r.items()}, "final_drive": FINAL},
    }
