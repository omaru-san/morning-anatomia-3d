import math
import bmesh
from mathutils import Vector
from lib.geo import lathe, box, cyl, sphere, tube, curve, shift, mirror_y, part, mat, _to_obj
import layout

V = Vector
IF = layout.INTERFACES
W = layout.W
FX, RX = layout.FRONT_AXLE_X, layout.REAR_AXLE_X
WY = layout.WHEEL_Y_LEFT
WZ = layout.TIRE_R
FW = layout.FIREWALL_X
C_F = V((FX, WY, WZ))
C_R = V((RX, WY, WZ))

STRUT_P0 = V(IF["front_strut_lower_left"])
STRUT_P1 = V(IF["front_strut_top_left"])
STRUT_L = (STRUT_P1 - STRUT_P0).length
STRUT_U = (STRUT_P1 - STRUT_P0).normalized()
STRUT_R = (V((1, 0, 0)) - STRUT_U * STRUT_U.x).normalized()
STRUT_N = STRUT_U.cross(STRUT_R)

BALL = V(IF["front_ball_joint_left"])
STEER_EYE = V(IF["steering_arm_eye_left"])
LINK_TOP = V(IF["stabilizer_link_top_left"])
LINK_LOW = V(IF["stabilizer_link_low_left"])
BAR_END = LINK_LOW + V((0, 0.016, 0))
BAR_X, BAR_Z = IF["stabilizer_bar"]["x"], IF["stabilizer_bar"]["z"]

SF = IF["subframe_crossmember"]
CROSS_X, CROSS_W = sum(SF["x"]) / 2, SF["x"][1] - SF["x"][0]
CROSS_Z, CROSS_H = sum(SF["z"]) / 2, SF["z"][1] - SF["z"][0]
SIDE_Y = 0.43
ARM_F = V((FX - 0.023, SIDE_Y - 0.060, CROSS_Z + 0.003))
ARM_R = V((FX + 0.184, SIDE_Y - 0.070, CROSS_Z))

PIVOT = V(IF["rear_beam_pivot_left"])
ARM_Y = PIVOT.y
BEAM_X = IF["rear_beam_x"]
SPRING_R = V(IF["rear_spring_left"])
SHOCK_LOW = V(IF["rear_shock_low_left"])
SHOCK_TOP = V(IF["rear_shock_top_left"])
SPRING_TOP_Z = SHOCK_TOP.z - 0.085

SPARE_C = V((RX + 0.135, W / 2, 0.27))

FL_HOSE_END = C_F + V((0.0965, 0.110, 0.0))
WCYL_END = C_R + V((-0.007, 0.046, 0.0795))
PB_GROMMET = C_R + V((-0.040, 0.0235, -0.060))

BB = IF["brake_booster"]
BOOSTER_C = V((BB["x"][1], BB["y"], BB["z"]))
BOOSTER_LEN = BB["x"][1] - BB["x"][0]
BOOSTER_K = BB["r"] / 0.119
PEDAL_Y = IF["brake_pedal_y"]
RES_C = V(IF["brake_fluid_reservoir"])
NECK_X = (RES_C.x - 0.022, RES_C.x + 0.004)
RES_TANK = RES_C + V((-0.0065, 0.0, 0.0))
NECK_Y = RES_C.y - 0.012
MC_PORT_X = (BOOSTER_C.x - 0.209, BOOSTER_C.x - 0.184)
VAC_END = V(IF["booster_vacuum_route"][-1])

ABS_LO, ABS_HI = (V(p) for p in layout.bounds("brakes.abs_module"))
ABS_ECU_T = 0.018
ABS_C = V(((ABS_LO.x + ABS_ECU_T + ABS_HI.x) / 2, ABS_LO.y + 0.065, (ABS_LO.z + 0.008 + ABS_HI.z - 0.006) / 2))
ABS_TOP = ABS_HI.z - 0.006
ABS_PORT_TOP = ABS_TOP + 0.012
ABS_IN = [(ABS_HI.x - 0.025, ABS_LO.y + 0.035), (ABS_HI.x - 0.025, ABS_LO.y + 0.070)]
ABS_OUT_X = ABS_LO.x + 0.045
ABS_OUT = [ABS_LO.y + 0.020, ABS_LO.y + 0.050, ABS_LO.y + 0.080, ABS_LO.y + 0.110]

BUNDLE_X = FW - 0.022
BUNDLE_Y = BOOSTER_C.y + BB["r"] + 0.024
BUNDLE_Z = 0.800
UNDER_Z = BOOSTER_C.z - BB["r"] - 0.015
FLOOR_LINE_Z = 0.164
REAR_TAB = V((BEAM_X - 0.089, 0.30, PIVOT.z + 0.07))


def M_(name, color, metallic, rough):
    return mat(name, color, metallic, rough)



def chassis_paint():
    return M_("chassis_paint", (0.075, 0.075, 0.08), 0.35, 0.5)


def spring_paint():
    return M_("spring_paint", (0.16, 0.20, 0.30), 0.5, 0.35)


def brake_line():
    return M_("brake_line", (0.62, 0.64, 0.62), 0.85, 0.35)


def axis_frame(d):
    d = Vector(d).normalized()
    return Vector((0, 1, 0)).rotation_difference(d).to_matrix()


def orient(o, origin, direction):
    q = axis_frame(direction)
    origin = Vector(origin)
    for v in o.data.vertices:
        v.co = q @ v.co + origin
    return o


def lathe_on(name, profile, material, p0, p1, segs=32):
    return orient(lathe(name, profile, material, segs), p0, Vector(p1) - Vector(p0))


def obox(name, center, dims, material, axes=None, bevel=0.002):
    o = box(name, (0, 0, 0), dims, material, bevel)
    e1, e2, e3 = axes or (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    c = Vector(center)
    for v in o.data.vertices:
        x, y, z = v.co
        v.co = c + e1 * x + e2 * y + e3 * z
    return o


def rbox(name, center, dims, material, rot_y=0.0, bevel=0.002):
    return shift(box(name, (0, 0, 0), dims, material, bevel, rot_y), *center)


def prism(name, pts, c0, c1, material, axis="z", bevel=0.003):
    bm = bmesh.new()

    def P(a, b, c):
        if axis == "z":
            return (a, b, c)
        if axis == "y":
            return (a, c, b)
        return (c, a, b)

    lo = [bm.verts.new(P(a, b, c0)) for a, b in pts]
    hi = [bm.verts.new(P(a, b, c1)) for a, b in pts]
    n = len(pts)
    bm.faces.new(lo)
    bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, profile=0.5, affect="EDGES")
    return _to_obj(name, bm, material)


def sweep(name, pts, w, h, material, up=(0, 0, 1)):
    pts = [Vector(p) for p in pts]
    up = Vector(up)
    n = len(pts)
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        s = t.cross(up).normalized()
        u = s.cross(t).normalized()
        ww = w[i] if isinstance(w, (list, tuple)) else w
        hh = h[i] if isinstance(h, (list, tuple)) else h
        rings.append([bm.verts.new(p + s * a * ww / 2 + u * b * hh / 2)
                      for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(n - 1):
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return _to_obj(name, bm, material)


def route(points, r=0.03, n=5):
    pts = [Vector(p) for p in points]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1 = min(r, (b - a).length * 0.45)
        d2 = min(r, (c - b).length * 0.45)
        p1 = b + (a - b).normalized() * d1
        p2 = b + (c - b).normalized() * d2
        for k in range(n + 1):
            t = k / n
            out.append((1 - t) ** 2 * p1 + 2 * (1 - t) * t * b + t * t * p2)
    out.append(pts[-1])
    return out


def pipe(name, points, radius, material, r=0.03, segs=8):
    return tube(name, route(points, r), radius, material, segs=segs)


def coil(name, p0, p1, R, wire, turns, material, n=24, dead=0.85, segs=8):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix()
    cp = 2.1 * wire
    active = (L - 2 * wire - 2 * dead * cp) / (turns - 2 * dead)
    steps = int(turns * n)
    pts = []
    for i in range(steps + 1):
        t = turns * i / steps
        if t < dead:
            h = t * cp
        elif t > turns - dead:
            h = dead * cp + (turns - 2 * dead) * active + (t - turns + dead) * cp
        else:
            h = dead * cp + (t - dead) * active
        a = 2 * math.pi * t
        pts.append(p0 + q @ Vector((R * math.cos(a), R * math.sin(a), wire + h)))
    return tube(name, pts, wire, material, segs=segs)


def mirror_w(o):
    mirror_y(o)
    return shift(o, dy=W)


def both(fn):
    left = fn()
    right = [mirror_w(p) for p in fn()]
    return left, right


def ax(s):
    return STRUT_P0 + STRUT_U * s



def Yside(side):
    return (lambda y: y) if side > 0 else (lambda y: W - y)


def tilt(o, fn):
    for v in o.data.vertices:
        v.co.z += fn(v.co.y)
    return o


def arm_z(x):
    return PIVOT.z + (WZ + 0.006 - PIVOT.z) * (x - PIVOT.x) / (RX - PIVOT.x)


def at_x(pts, x):
    pts = [V(p) for p in pts]
    for a, b in zip(pts, pts[1:]):
        if min(a.x, b.x) <= x <= max(a.x, b.x) and a.x != b.x:
            return a.lerp(b, (x - a.x) / (b.x - a.x))
    return pts[-1]


def _front_strut():
    U, R, N = STRUT_U, STRUT_R, STRUT_N
    P0 = STRUT_P0
    T = STRUT_L
    lt = lambda name, prof, m, segs=32: lathe_on(name, prof, m, P0, P0 + U, segs)
    paint = chassis_paint()
    out = [
        lt("tube", [(0.020, -0.004), (0.026, -0.004), (0.026, 0.282), (0.021, 0.292), (0.013, 0.294), (0.013, 0.284), (0.020, 0.280)], paint),
        lt("seat", [(0.026, 0.234), (0.068, 0.238), (0.080, 0.252), (0.077, 0.256), (0.066, 0.245), (0.026, 0.244)], paint, 48),
        lt("seat_pad", [(0.050, 0.244), (0.072, 0.247), (0.072, 0.252), (0.050, 0.250)], "rubber", 40),
        lt("bump", [(0.011, 0.294), (0.019, 0.296), (0.022, 0.312), (0.018, 0.330), (0.011, 0.332)], "rubber", 24),
        lt("upper_seat", [(0.012, T - 0.030), (0.074, T - 0.028), (0.078, T - 0.022), (0.074, T - 0.016), (0.030, T - 0.012),
                          (0.012, T - 0.012)], "steel", 48),
        lt("upper_pad", [(0.045, T - 0.036), (0.070, T - 0.036), (0.070, T - 0.029), (0.045, T - 0.029)], "rubber", 40),
        lt("mount", [(0.012, T - 0.012), (0.066, T - 0.010), (0.070, T + 0.004), (0.064, T + 0.018), (0.040, T + 0.026),
                     (0.012, T + 0.028)], "rubber", 48),
        lt("mount_plate", [(0.012, T + 0.024), (0.072, T + 0.024), (0.072, T + 0.030), (0.012, T + 0.030)], "steel", 48),
        tube("rod", [ax(0.28), ax(T + 0.051)], 0.011, "steel", segs=16),
        tube("nut", [ax(T + 0.038), ax(T + 0.050)], 0.012, "steel", segs=6),
    ]
    b0, b1 = 0.335, T - 0.043
    boot = [(0.030 if k % 2 == 0 else 0.035, b0 + k * (b1 - b0) / 8) for k in range(9)]
    boot += [(0.012, b1), (0.012, b0)]
    out.append(lt("boot", boot, "rubber", 32))
    out.append(coil("spring", ax(0.247), ax(T - 0.029), 0.062, 0.0058, 5.5, spring_paint()))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        d = R * math.cos(a) * 0.05 + N * math.sin(a) * 0.05
        out.append(tube("stud", [ax(T + 0.030) + d, ax(T + 0.058) + d], 0.005, "steel", segs=8))
    out.append(lt("clamp", [(0.024, -0.012), (0.035, -0.012), (0.035, 0.092), (0.024, 0.092)], "cast_aluminium", 36))
    for s in (0.012, 0.068):
        out.append(obox("lug", ax(s) - R * 0.042, (0.020, 0.028, 0.016), "cast_aluminium", (R, N, U)))
        out.append(tube("bolt", [ax(s) - R * 0.042 - N * 0.022, ax(s) - R * 0.042 + N * 0.022], 0.006, "steel", segs=10))
    b = ax(0.13)
    out.append(obox("link_tab", (b + R * 0.03 + V((0.004, 0.012, 0))), (0.032, 0.006, 0.030), paint, (R, N, U)))
    out.append(obox("hose_tab", ax(0.20) + R * 0.034 - N * 0.012, (0.026, 0.020, 0.004), paint, (R, N, U)))

    c = C_F
    knuckle = lathe("k_boss", [(0.050, 0.026), (0.063, 0.026), (0.066, 0.040), (0.062, 0.064), (0.050, 0.064)], "cast_aluminium", 40)
    shift(knuckle, *c)
    out.append(knuckle)
    out.append(tube("k_upper", [c + V((0.003, 0.0475, 0.0745)), c + V((0.007, 0.0775, 0.0805)), ax(0.01)],
                    [0.020, 0.020, 0.022], "cast_aluminium", segs=12))
    out.append(rbox("k_lower", c + V((0.0, 0.0675, -0.060)), (0.044, 0.050, 0.026), "cast_aluminium", bevel=0.006))
    out.append(cyl("k_pinch", c + V((0.0, 0.0675, -0.060)), 0.005, 0.058, "steel", 10, axis="X"))
    out.append(sweep("k_steer", [c + V((0.050, 0.0545, -0.041)), c + V((0.074, 0.0785, -0.038)), c + V((0.104, 0.0955, -0.0365)),
                                 STEER_EYE + V((-0.0081, -0.0059, 0.0015))], [0.026, 0.024, 0.022, 0.022], 0.016, "cast_aluminium"))
    out.append(lathe_on("k_eye", [(0.0095, -0.011), (0.016, -0.011), (0.016, 0.011), (0.0095, 0.011)], "cast_aluminium",
                        STEER_EYE + V((0, 0, 0.0015)), STEER_EYE + V((0, 0, 1)), 24))
    for z in (WZ - 0.063, WZ + 0.063):
        out.append(rbox("k_ear", (FX + 0.080, WY + 0.047, z), (0.040, 0.014, 0.012), "cast_aluminium", bevel=0.003))
    return out


def _lower_arm():
    paint = chassis_paint()
    B, F, R = BALL, ARM_F, ARM_R
    poly = [(B.x - 0.028, B.y - 0.025), (B.x + 0.024, B.y - 0.023), (B.x + 0.040, B.y + 0.015), (B.x + 0.046, B.y + 0.070),
            (R.x - 0.070, R.y - 0.070), (R.x - 0.010, R.y - 0.038), (R.x + 0.025, R.y - 0.015), (R.x + 0.020, R.y + 0.020),
            (R.x - 0.018, R.y + 0.024), (F.x + 0.097, F.y - 0.030), (F.x + 0.037, F.y - 0.052), (F.x + 0.031, F.y - 0.002),
            (F.x - 0.031, F.y - 0.002), (F.x - 0.026, F.y - 0.070), (B.x - 0.036, B.y + 0.025)]
    z_out, z_in = B.z + 0.001, CROSS_Z

    def zc(y):
        t = min(max((y - B.y) / (R.y - B.y), 0.0), 1.0)
        return z_out + (z_in - z_out) * t

    out = [
        tilt(prism("plate", poly, -0.013, 0.013, paint, bevel=0.006), zc),
        tube("f_eye", [V((F.x - 0.031, F.y, F.z)), V((F.x + 0.031, F.y, F.z))], 0.022, paint, segs=20),
        tube("f_bush", [V((F.x - 0.041, F.y, F.z)), V((F.x + 0.041, F.y, F.z))], 0.014, "rubber", segs=16),
        cyl("r_eye", R, 0.034, 0.046, paint, 28, axis="Z"),
        cyl("r_bush", R, 0.026, 0.054, "rubber", 28, axis="Z"),
        cyl("r_bolt", R, 0.007, 0.075, "steel", 10, axis="Z"),
        tube("f_bolt", [V((F.x - 0.051, F.y, F.z)), V((F.x + 0.051, F.y, F.z))], 0.006, "steel", segs=10),
    ]
    return out


def _ball_joint():
    c = BALL
    return [
        cyl("housing", (c.x, c.y, c.z - 0.004), 0.024, 0.030, "steel", 28, axis="Z"),
        lathe_on("boot", [(0.006, 0.0), (0.022, 0.0), (0.020, 0.010), (0.012, 0.020), (0.008, 0.022), (0.006, 0.022)],
                 "rubber", c + V((0, 0, 0.011)), c + V((0, 0, 0.1)), 24),
        cyl("stud", (c.x, c.y, c.z + 0.028), 0.008, 0.030, "steel", 12, axis="Z"),
    ]


def _stab_link():
    lo, hi = LINK_LOW, LINK_TOP
    out = [
        tube("rod", [lo + V((0, 0, 0.012)), hi - V((0, 0, 0.012))], 0.0065, "steel", segs=12),
        sphere("ball_lo", lo, 0.014, "plastic_black", 16),
        sphere("ball_hi", hi, 0.014, "plastic_black", 16),
        tube("stud_lo", [lo, V((lo.x, lo.y + 0.030, lo.z))], 0.0055, "steel", segs=10),
        tube("stud_hi", [hi, V((hi.x, hi.y - 0.018, hi.z))], 0.0055, "steel", segs=10),
        cyl("nut_lo", (lo.x, lo.y + 0.032, lo.z), 0.009, 0.007, "steel", 6),
        cyl("nut_hi", (hi.x, hi.y - 0.020, hi.z), 0.009, 0.007, "steel", 6),
    ]
    for p, sgn in ((lo, 1), (hi, -1)):
        out.append(lathe_on("boot", [(0.006, 0.0), (0.012, 0.0), (0.010, 0.010), (0.006, 0.012)], "rubber",
                            p, p + V((0, sgn, 0)), 16))
    return out


BAR_BUSH_Y = SIDE_Y + 0.05


def _stab_bar_pts():
    left = [BAR_END, BAR_END + V((0.035, 0.013, -0.004)), V((BAR_X - 0.070, BAR_END.y + 0.024, BAR_Z)),
            V((BAR_X - 0.025, BAR_END.y + 0.048, BAR_Z)), V((BAR_X, SIDE_Y - 0.050, BAR_Z)), V((BAR_X, BAR_BUSH_Y, BAR_Z))]
    right = [V(layout.mirror(tuple(p))) for p in reversed(left)]
    return left + right


def _stabilizer_bar():
    paint = chassis_paint()
    out = [tube("bar", route(_stab_bar_pts(), 0.05, 6), 0.0105, paint, segs=14)]
    for y in (BAR_END.y, W - BAR_END.y):
        out.append(rbox("eye", (BAR_END.x, y, BAR_END.z), (0.034, 0.012, 0.030), paint, bevel=0.008))
    for y in (BAR_BUSH_Y, W - BAR_BUSH_Y):
        out.append(cyl("bush", (BAR_X, y, BAR_Z), 0.0165, 0.032, "rubber", 24))
        out.append(lathe_on("strap", [(0.0165, -0.012), (0.0185, -0.012), (0.0185, 0.012), (0.0165, 0.012)], "steel",
                            V((BAR_X, y, BAR_Z)), V((BAR_X, y + 1, BAR_Z)), 24))
        for dx in (-0.034, 0.034):
            out.append(rbox("foot", (BAR_X + dx, y, BAR_Z + 0.009), (0.022, 0.028, 0.004), "steel", bevel=0.001))
            out.append(cyl("bolt", (BAR_X + dx, y, BAR_Z + 0.0035), 0.007, 0.008, "steel", 6, axis="Z"))
    return out


def _subframe():
    paint = chassis_paint()
    z = CROSS_Z
    out = []
    for y in (SIDE_Y, W - SIDE_Y):
        out.append(sweep("rail", [V((FX - 0.206, y, z + 0.007)), V((FX - 0.116, y, z - 0.001)), V((FX + 0.274, y, z - 0.001)),
                                  V((FX + 0.369, y, z + 0.003))], 0.060, [0.036, 0.045, 0.045, 0.036], paint))
        for x, bolt in ((FX - 0.186, 0.050), (FX + 0.344, 0.11)):
            out.append(cyl("mount", (x, y, z + 0.004), 0.032, 0.050, paint, 28, axis="Z"))
            out.append(cyl("mount_rb", (x, y, z + 0.042), 0.028, 0.026, "rubber", 28, axis="Z"))
            out.append(cyl("mount_bolt", (x, y, z + 0.049), 0.008, bolt, "steel", 10, axis="Z"))
            out.append(cyl("washer", (x, y, z - 0.024), 0.024, 0.004, "steel", 24, axis="Z"))
    out.append(sweep("cross", [V((CROSS_X, SIDE_Y, z)), V((CROSS_X, W - SIDE_Y, z))], CROSS_W, CROSS_H, paint))
    for side in (1, -1):
        y0 = SIDE_Y if side > 0 else W - SIDE_Y
        for x in (ARM_F.x - 0.038, ARM_F.x + 0.038):
            out.append(rbox("fbrk", (x, y0 - side * 0.045, z + 0.004), (0.006, 0.060, 0.050), paint, bevel=0.0015))
        rx = ARM_R.x
        for zz in (ARM_R.z - 0.030, ARM_R.z + 0.030):
            pts = [(rx - 0.030, y0), (rx - 0.030, y0 - side * 0.055), (rx, y0 - side * 0.072), (rx + 0.030, y0 - side * 0.055), (rx + 0.040, y0)]
            out.append(prism("rbrk", pts, zz - 0.003, zz + 0.003, paint, bevel=0.001))
    return out


def _torsion_beam():
    paint = chassis_paint()
    out = []
    bx, bz = BEAM_X, arm_z(BEAM_X)
    prof = [(bx - 0.050, bz - 0.024), (bx - 0.047, bz + 0.019), (bx, bz + 0.036), (bx + 0.047, bz + 0.019), (bx + 0.050, bz - 0.024),
            (bx + 0.040, bz - 0.024), (bx + 0.037, bz + 0.013), (bx, bz + 0.026), (bx - 0.037, bz + 0.013), (bx - 0.040, bz - 0.024)]
    out.append(prism("beam", prof, ARM_Y + 0.01, W - ARM_Y - 0.01, paint, axis="y", bevel=0.002))
    sr, sl = SPRING_R, SHOCK_LOW
    for side in (1, -1):
        Y = Yside(side)
        xs = (PIVOT.x + 0.015, BEAM_X - 0.030, RX - 0.026, SHOCK_LOW.x + 0.030)
        arm = [V((x, Y(ARM_Y + (0.004 if i == 3 else 0.0)), arm_z(x))) for i, x in enumerate(xs)]
        out.append(sweep("arm", arm, 0.040, [0.050, 0.058, 0.055, 0.040], paint))
        pv = V((PIVOT.x, Y(ARM_Y), PIVOT.z))
        out.append(lathe_on("eye", [(0.026, -0.032), (0.038, -0.032), (0.038, 0.032), (0.026, 0.032)], paint, pv, pv + V((0, 1, 0)), 32))
        out.append(lathe_on("bush", [(0.010, -0.036), (0.026, -0.036), (0.026, 0.036), (0.010, 0.036)], "rubber", pv, pv + V((0, 1, 0)), 32))
        out.append(cyl("bolt", pv, 0.008, 0.10, "steel", 12))
        for dy in (-0.039, 0.039):
            out.append(prism("brk", [(PIVOT.x - 0.035, PIVOT.z), (PIVOT.x - 0.035, PIVOT.z + 0.09), (PIVOT.x + 0.035, PIVOT.z + 0.09),
                                     (PIVOT.x + 0.035, PIVOT.z), (PIVOT.x, PIVOT.z - 0.035)],
                             Y(ARM_Y) + dy - 0.0025, Y(ARM_Y) + dy + 0.0025, "steel", axis="y", bevel=0.001))
        out.append(rbox("brk_top", (PIVOT.x, Y(ARM_Y), PIVOT.z + 0.09), (0.09, 0.09, 0.006), "steel", bevel=0.001))
        pad = [(sr.x - 0.060, ARM_Y + 0.02), (sr.x + 0.060, ARM_Y + 0.02), (sr.x + 0.065, sr.y), (sr.x + 0.030, sr.y + 0.062),
               (sr.x - 0.030, sr.y + 0.062), (sr.x - 0.065, sr.y)]
        out.append(prism("pad", [(x, Y(y)) for x, y in pad], sr.z - 0.012, sr.z, paint, bevel=0.002))
        out.append(prism("pad_web", [(sr.x - 0.05, sr.z - 0.010), (sr.x + 0.05, sr.z - 0.010), (sr.x + 0.03, sr.z - 0.040),
                                     (sr.x - 0.03, sr.z - 0.040)],
                         Y(ARM_Y + 0.018) - 0.003, Y(ARM_Y + 0.018) + 0.003, paint, axis="y", bevel=0.001))
        c = V((RX, Y(WY), WZ))
        plate = lathe("carrier", [(0.030, 0.027), (0.060, 0.027), (0.060, 0.042), (0.030, 0.042)], paint, 40)
        if side < 0:
            mirror_y(plate)
        out.append(shift(plate, *c))
        out.append(sweep("gusset", [V((RX + 0.01, Y(WY + 0.0375), WZ + 0.0015)), V((RX + 0.01, Y(ARM_Y), WZ + 0.0065))], 0.075, 0.05, paint))
        out.append(rbox("shock_brk", (sl.x, Y(sl.y + 0.0235), sl.z + 0.002), (0.042, 0.005, 0.050), paint, bevel=0.001))
        out.append(rbox("shock_web", (sl.x, Y(sl.y + 0.001), sl.z + 0.027), (0.042, 0.050, 0.005), paint, bevel=0.001))
        out.append(cyl("shock_bolt", (sl.x, Y(sl.y + 0.001), sl.z), 0.007, 0.065, "steel", 12))
    return out


def _rear_spring():
    p0 = SPRING_R
    p1 = V((SPRING_R.x, SPRING_R.y, SPRING_TOP_Z))
    return [
        coil("coil", p0, p1, 0.049, 0.0058, 5.0, spring_paint(), n=24),
        cyl("iso_lo", (p0.x, p0.y, p0.z + 0.003), 0.056, 0.006, "rubber", 32, axis="Z"),
        cyl("iso_hi", (p1.x, p1.y, p1.z - 0.003), 0.056, 0.006, "rubber", 32, axis="Z"),
        cyl("seat_hi", (p1.x, p1.y, p1.z + 0.004), 0.062, 0.008, "steel", 32, axis="Z"),
        lathe_on("bump", [(0.004, 0.0), (0.020, 0.0), (0.022, 0.03), (0.016, 0.055), (0.004, 0.058)], "rubber",
                 p1 + V((0, 0, -0.004)), p1 + V((0, 0, -1)), 24),
    ]


def _rear_shock():
    a, b = SHOCK_LOW, SHOCK_TOP
    u = (b - a).normalized()
    L = (b - a).length
    p = lambda s: a + u * s
    lt = lambda name, prof, m, segs=28: lathe_on(name, prof, m, a, b, segs)
    return [
        lathe_on("eye", [(0.010, -0.017), (0.021, -0.017), (0.021, 0.017), (0.010, 0.017)], "paint_black",
                 a, a + V((0, 1, 0)), 28),
        lathe_on("eye_bush", [(0.007, -0.019), (0.010, -0.019), (0.010, 0.019), (0.007, 0.019)], "rubber",
                 a, a + V((0, 1, 0)), 20),
        lt("body", [(0.008, 0.015), (0.020, 0.018), (0.025, 0.030), (0.025, 0.235), (0.020, 0.242), (0.008, 0.242)], "paint_black"),
        lt("cover", [(0.010, 0.215), (0.029, 0.215), (0.029, 0.300), (0.024, 0.306), (0.010, 0.306)], "plastic_black"),
        tube("rod", [p(0.300), p(L - 0.004)], 0.0075, "steel", segs=14),
        lt("bush_lo", [(0.008, L - 0.040), (0.022, L - 0.040), (0.022, L - 0.024), (0.008, L - 0.024)], "rubber"),
        lt("washer", [(0.008, L - 0.044), (0.026, L - 0.044), (0.026, L - 0.040), (0.008, L - 0.040)], "steel"),
        lt("bush_hi", [(0.008, L - 0.018), (0.022, L - 0.018), (0.022, L - 0.004), (0.008, L - 0.004)], "rubber"),
        lt("bracket", [(0.008, L - 0.024), (0.045, L - 0.024), (0.045, L - 0.018), (0.008, L - 0.018)], "steel", 6),
        tube("nut", [p(L - 0.004), p(L + 0.006)], 0.010, "steel", segs=6),
    ]


def polar2(r, a):
    return r * math.cos(a), r * math.sin(a)


def _booster():
    c = BOOSTER_C
    fwd = c - V((1, 0, 0))
    k, s = BOOSTER_K, BOOSTER_LEN / 0.150
    prof = [(0.030, 0.0), (0.096, 0.003), (0.110, 0.015), (0.114, 0.050), (0.119, 0.062), (0.119, 0.072),
            (0.114, 0.082), (0.112, 0.125), (0.098, 0.143), (0.050, 0.150), (0.030, 0.150)]
    front = BOOSTER_LEN
    out = [
        lathe_on("shell", [(r * k, y * s) for r, y in prof], "zinc", c, fwd, 64),
        lathe_on("mc", [(0.010, front), (0.026, front), (0.026, front + 0.128), (0.022, front + 0.140), (0.010, front + 0.140)],
                 "cast_aluminium", c, fwd, 32),
        lathe_on("mc_seal", [(0.020, front), (0.032, front), (0.032, front + 0.010), (0.020, front + 0.010)], "rubber", c, fwd, 32),
        rbox("mc_flange", (c.x - front - 0.015, c.y, c.z), (0.012, 0.100, 0.040), "cast_aluminium", bevel=0.006),
        lathe_on("boot", [(0.008, 0.0), (0.020, 0.0), (0.016, -0.03), (0.008, -0.03)], "rubber", c, fwd, 20),
    ]
    for dy in (-0.042, 0.042):
        out.append(cyl("nut", (c.x - front - 0.019, c.y + dy, c.z), 0.008, 0.012, "steel", 6, axis="X"))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        y, z = polar2(0.075 * k, a)
        out.append(cyl("stud", (c.x + 0.012, c.y + y, c.z + z), 0.005, 0.03, "steel", 8, axis="X"))
    for x in MC_PORT_X:
        out.append(cyl("port", (x, c.y + 0.031, c.z), 0.008, 0.014, "cast_aluminium", 12))
        out.append(cyl("port_nut", (x, c.y + 0.040, c.z), 0.0065, 0.006, "brass", 6))
    for x in NECK_X:
        out.append(cyl("neck", (x, NECK_Y, c.z + 0.030), 0.009, 0.012, "cast_aluminium", 16, axis="Z"))
    body = V((VAC_END.x, VAC_END.y - 0.018, VAC_END.z + 0.020))
    out.append(cyl("check_grommet", (body.x + 0.0065, body.y, body.z), 0.016, 0.003, "rubber", 24, axis="X"))
    out.append(cyl("check_valve", body, 0.012, 0.016, "plastic_black", 20, axis="X"))
    out.append(tube("check_nipple", [body, VAC_END], 0.0055, "plastic_black", segs=12))
    return out


def _reservoir():
    c = RES_TANK
    body = M_("reservoir", (0.85, 0.84, 0.76), 0.0, 0.35)
    fluid = M_("brake_fluid", (0.55, 0.42, 0.12), 0.0, 0.3)
    out = [
        rbox("tank", c, (0.045, 0.108, 0.052), body, bevel=0.010),
        rbox("fluid_band", (c.x - 0.0230, c.y, c.z - 0.008), (0.002, 0.098, 0.030), fluid, bevel=0.0005),
        cyl("cap", (c.x, c.y + 0.015, c.z + 0.035), 0.022, 0.018, "plastic_black", 32, axis="Z"),
        cyl("cap_top", (c.x, c.y + 0.015, c.z + 0.045), 0.018, 0.004, "plastic_grey", 32, axis="Z"),
        rbox("mark_max", (c.x - 0.0230, c.y - 0.035, c.z + 0.012), (0.002, 0.012, 0.0015), "plastic_black", bevel=0),
        rbox("mark_min", (c.x - 0.0230, c.y - 0.035, c.z - 0.016), (0.002, 0.012, 0.0015), "plastic_black", bevel=0),
        rbox("sensor", (c.x + 0.012, c.y - 0.040, c.z - 0.030), (0.016, 0.016, 0.012), "plastic_black", bevel=0.002),
    ]
    for x in NECK_X:
        out.append(cyl("feed", (x, NECK_Y, c.z - 0.033), 0.007, 0.016, body, 16, axis="Z"))
    return out


def _abs_module():
    lo, hi, c = ABS_LO, ABS_HI, ABS_C
    bh = ABS_TOP - (lo.z + 0.008)
    out = [
        rbox("block", c, (hi.x - lo.x - ABS_ECU_T, 0.130, bh), "aluminium", bevel=0.006),
        rbox("ecu", (lo.x + ABS_ECU_T / 2, c.y, c.z), (ABS_ECU_T, 0.128, bh - 0.002), "plastic_black", bevel=0.005),
        rbox("connector", (lo.x - 0.004, c.y + 0.02, c.z + 0.01), (0.014, 0.05, 0.04), "plastic_grey", bevel=0.003),
        cyl("motor", (c.x, lo.y + 0.158, c.z - 0.005), 0.036, 0.056, "paint_black", 32),
        cyl("motor_cap", (c.x, lo.y + 0.189, c.z - 0.005), 0.026, 0.006, "steel", 32),
        rbox("bracket", ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.003), (hi.x - lo.x, hi.y - lo.y, 0.006), "paint_black", bevel=0.001),
    ]
    for y in (hi.y - 0.012,):
        out.append(rbox("bracket_arm", ((hi.x + FW) / 2, y, lo.z + 0.003), (FW - hi.x, 0.020, 0.006), "paint_black", bevel=0.001))
        out.append(rbox("bracket_foot", (FW - 0.003, y, lo.z + 0.020), (0.006, 0.020, 0.040), "paint_black", bevel=0.001))
    for y in (c.y - 0.04, c.y + 0.04):
        out.append(cyl("iso", (c.x, y, lo.z + 0.007), 0.010, 0.002, "rubber", 16, axis="Z"))
    for x, y in ABS_IN:
        out.append(cyl("in_port", (x, y, ABS_TOP + 0.006), 0.0075, 0.012, "brass", 6, axis="Z"))
    for y in ABS_OUT:
        out.append(cyl("out_port", (ABS_OUT_X, y, ABS_TOP + 0.006), 0.0075, 0.012, "brass", 6, axis="Z"))
    return out


FL_TAB = ax(0.20) + STRUT_R * 0.040 - STRUT_N * 0.012


def _lines():
    m = brake_line()
    out = []
    c = BOOSTER_C
    pt = ABS_PORT_TOP
    for k, (px, (ix, iy)) in enumerate(zip(MC_PORT_X, ABS_IN)):
        z = BUNDLE_Z + 0.012 * k
        out.append(pipe("mc_abs", [(px, c.y + 0.043, c.z), (px, c.y + 0.075, c.z), (px, BUNDLE_Y, z), (BUNDLE_X, BUNDLE_Y, z),
                                   (BUNDLE_X, iy, z), (ix, iy, z), (ix, iy, pt)], 0.0024, m, 0.025))
    fl, rr, rl, fr = ABS_OUT
    ox = ABS_OUT_X
    zf = BUNDLE_Z + 0.024
    yd = BUNDLE_Y - 0.015
    out.append(pipe("fl", [(ox, fl, pt), (ox, fl, zf), (BUNDLE_X, fl, zf), (BUNDLE_X, yd, zf), (BUNDLE_X, yd, UNDER_Z),
                           (BUNDLE_X, 0.255, UNDER_Z), (0.85, 0.245, UNDER_Z - 0.008), (0.80, 0.235, 0.565),
                           FL_TAB + V((0.006, 0, 0.006))], 0.0024, m, 0.03))
    tab_r = V(layout.mirror(tuple(FL_TAB)))
    out.append(pipe("fr", [(ox, fr, pt), (ox, fr, 0.70), (ox - 0.02, W - 0.265, 0.70), (0.84, W - 0.25, 0.62),
                           (0.80, W - 0.235, 0.565), tab_r + V((0.006, 0, 0.006))], 0.0024, m, 0.03))
    for name, y, xd, yu, zr in (("rl", rl, 0.962, 1.235, 0.725), ("rr", rr, 0.975, 1.250, 0.712)):
        pts = [(ox, y, pt), (ox, y, zr), (xd, y, zr), (xd, yu, zr), (xd, yu, 0.19), (FW + 0.036, yu, FLOOR_LINE_Z)]
        x2 = REAR_TAB.x - 0.010
        if name == "rl":
            pts += [(x2, yu, FLOOR_LINE_Z - 0.002), (x2 + 0.005, REAR_TAB.y, FLOOR_LINE_Z - 0.002), (REAR_TAB.x, REAR_TAB.y, REAR_TAB.z)]
        else:
            pts += [(REAR_TAB.x, yu, FLOOR_LINE_Z), (REAR_TAB.x, W - REAR_TAB.y, FLOOR_LINE_Z + 0.006), (REAR_TAB.x, W - REAR_TAB.y, REAR_TAB.z)]
        out.append(pipe(name, pts, 0.0024, m, 0.03))
    arm_tab_x = BEAM_X + 0.016
    for side in (1, -1):
        Y = Yside(side)
        tab = FL_TAB if side > 0 else tab_r
        out.append(cyl("f_fit", tab + V((0, 0, 0.004)), 0.007, 0.016, "brass", 6, axis="Z"))
        e = FL_HOSE_END
        hose = [e + V((0, 0.014, 0)), V((e.x - 0.004, e.y + 0.017, WZ + 0.030)), ax(0.06) + STRUT_R * 0.075 + STRUT_N * 0.003,
                ax(0.136) + STRUT_R * 0.057, FL_TAB - STRUT_U * 0.006]
        hose = [V((p[0], Y(p[1]), p[2])) for p in hose]
        out.append(tube("f_hose", route(hose, 0.04, 6), 0.0052, "hose", segs=10))
        out.append(cyl("f_ferrule", V((e.x, Y(e.y + 0.0075), e.z)), 0.0075, 0.014, "steel", 6))
        b = V((REAR_TAB.x, Y(REAR_TAB.y), REAR_TAB.z))
        out.append(rbox("r_tab_body", b + V((0, 0, 0.012)), (0.03, 0.03, 0.004), "steel", bevel=0.001))
        out.append(cyl("r_fit_body", b + V((0, 0, 0.004)), 0.007, 0.014, "brass", 6, axis="Z"))
        arm_tab = V((arm_tab_x, Y(ARM_Y), arm_z(arm_tab_x) + 0.038))
        out.append(tube("r_hose", route([b + V((0.006, 0, 0)), V((b.x + 0.045, Y(0.28), b.z + 0.005)),
                                         V((arm_tab_x - 0.020, Y(0.246), arm_tab.z + 0.027)), arm_tab + V((-0.006, 0, 0.004))], 0.03, 6),
                        0.0052, "hose", segs=10))
        out.append(rbox("r_tab_arm", arm_tab, (0.03, 0.03, 0.004), "steel", bevel=0.001))
        out.append(cyl("r_fit_arm", arm_tab + V((0, 0, 0.006)), 0.007, 0.012, "brass", 6, axis="Z"))
        w = WCYL_END
        x1 = SPRING_R.x - 0.035
        pts = [arm_tab + V((0.006, 0, 0.006)), (x1, Y(ARM_Y), arm_z(x1) + 0.035), (w.x - 0.030, Y(0.20), w.z - 0.010),
               (w.x, Y(w.y + 0.030), w.z), (w.x, Y(w.y + 0.0005), w.z)]
        out.append(pipe("r_arm_line", pts, 0.0024, m, 0.02))
    for x in (1.30, 1.70, 2.10):
        out.append(rbox("clip", (x, 1.2425, FLOOR_LINE_Z + 0.0025), (0.012, 0.032, 0.009), "plastic_black", bevel=0.002))
    return out


PB = IF["pedal_box"]
PB_PIVOT_X, PB_PIVOT_Z = PB["pivot"]["x"], PB["pivot"]["z"]
PB_ARM_Y = PB["brake_arm_y"]
CLUTCH_Y = IF["clutch_pedal_y"]
ACC_Y = IF["accelerator_pedal_y"]
PAD_N = V((0.8, 0.0, 0.6))
PAD_T = V((-0.6, 0.0, 0.8))
Y_AX = V((0, 1, 0))


def pedal_pad(c, n, t, w, l, ribs):
    c, n, t = V(c), V(n).normalized(), V(t).normalized()
    s = t.cross(n).normalized()
    alu = M_("pedal_alu", (0.80, 0.81, 0.83), 0.9, 0.28)
    out = [obox("pad_base", c - n * 0.006, (w, l, 0.012), "rubber", (s, t, n), 0.004),
           obox("pad_cover", c + n * 0.0015, (w - 0.004, l - 0.004, 0.003), alu, (s, t, n), 0.0012)]
    for k in range(ribs):
        u = (k - (ribs - 1) / 2) * (l - 0.022) / max(ribs - 1, 1)
        out.append(obox("pad_rib", c + t * u + n * 0.0040, (w - 0.014, 0.0045, 0.002), "rubber", (s, t, n), 0.0008))
    return out


def holed_plate(name, center, size, hole, material, axis="x"):
    c = V(center)
    a, b, t = size
    h = hole / 2
    out = []
    for da, db, sa, sb in (((a / 2 + h) / 2, 0, a / 2 - h, b), (-(a / 2 + h) / 2, 0, a / 2 - h, b),
                           (0, (b / 2 + h) / 2, 2 * h, b / 2 - h), (0, -(b / 2 + h) / 2, 2 * h, b / 2 - h)):
        if axis == "x":
            out.append(rbox(name, (c.x, c.y + da, c.z + db), (t, sa, sb), material, bevel=0.0006))
        else:
            out.append(rbox(name, (c.x + db, c.y + da, c.z), (sb, sa, t), material, bevel=0.0006))
    return out


def threaded_switch(contact, body_mat, head_mat):
    c = V(contact)
    tab_x = c.x + 0.026
    out = [cyl("plunger", (c.x + 0.008, c.y, c.z), 0.0035, 0.012, "plastic_white", 12, axis="X"),
           cyl("tip", (c.x + 0.0025, c.y, c.z), 0.0045, 0.003, "rubber", 12, axis="X"),
           cyl("thread", (tab_x + 0.004, c.y, c.z), 0.0065, 0.032, body_mat, 16, axis="X")]
    for k in range(6):
        out.append(cyl("thr", (tab_x - 0.010 + 0.004 * k, c.y, c.z), 0.0072, 0.0012, body_mat, 16, axis="X"))
    out += [cyl("nut", (tab_x - 0.003, c.y, c.z), 0.0095, 0.004, body_mat, 6, axis="X"),
            cyl("nut", (tab_x + 0.0065, c.y, c.z), 0.0095, 0.004, body_mat, 6, axis="X"),
            rbox("head", (tab_x + 0.028, c.y, c.z), (0.018, 0.016, 0.016), head_mat, bevel=0.002),
            rbox("plug", (tab_x + 0.044, c.y, c.z), (0.014, 0.014, 0.012), "plastic_black", bevel=0.0015)]
    return out, tab_x


def _pedal_bracket():
    paint = chassis_paint()
    px, pz = PB_PIVOT_X, PB_PIVOT_Z
    out = []
    prof = [(FW + 0.003, 0.872), (px + 0.050, 0.872), (px + 0.050, 0.700), (px + 0.030, 0.690), (px + 0.000, 0.725),
            (FW + 0.030, 0.700), (FW + 0.003, 0.700)]
    for y in (PB_ARM_Y - 0.025, PB_ARM_Y + 0.025, CLUTCH_Y - 0.025, CLUTCH_Y + 0.025):
        out.append(prism("side_plate", prof, y - 0.0015, y + 0.0015, paint, axis="y", bevel=0.0006))
        out.append(cyl("pivot_boss", (px, y, pz), 0.012, 0.006, paint, 20))
    y0, y1 = CLUTCH_Y - 0.030, PB_ARM_Y + 0.030
    out.append(rbox("top_plate", ((FW + px + 0.050) / 2, (y0 + y1) / 2, 0.8745), (px + 0.050 - FW, y1 - y0, 0.005), paint, bevel=0.001))
    out.append(rbox("top_lip", (px + 0.048, (y0 + y1) / 2, 0.860), (0.004, y1 - y0, 0.025), paint, bevel=0.001))
    out += holed_plate("firewall_plate", (FW + 0.002, BOOSTER_C.y, BOOSTER_C.z), (0.130, 0.170, 0.004), 0.050, paint)
    k = BOOSTER_K
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        y, z = polar2(0.075 * k, a)
        out.append(cyl("stud_nut", (FW + 0.0075, BOOSTER_C.y + y, BOOSTER_C.z + z), 0.0075, 0.007, "zinc", 6, axis="X"))
    out.append(cyl("pivot_shaft", (px, (y0 + y1) / 2, pz), 0.006, y1 - y0 + 0.012, "steel", 16))
    out.append(cyl("pivot_head", (px, y0 - 0.006, pz), 0.010, 0.005, "steel", 6))
    out.append(cyl("pivot_nut", (px, y1 + 0.006, pz), 0.010, 0.007, "steel", 6))
    stop = V(PB["clutch_cable_stop"])
    out += holed_plate("cable_tab", (stop.x + 0.002, stop.y, stop.z), (0.047, 0.050, 0.004), 0.008, paint)
    for y in (PB_ARM_Y, CLUTCH_Y):
        c = V(PB["stop_switch_contact"]) if y == PB_ARM_Y else V(PB["clutch_switch_contact"])
        tab_x = c.x + 0.026 + 0.0015
        out += holed_plate("switch_tab", (tab_x, y, c.z), (0.047, 0.040, 0.003), 0.017, paint)
        out.append(rbox("switch_tab_top", (tab_x, y, c.z + 0.035), (0.003, 0.047, 0.032), paint, bevel=0.0006))
        out.append(rbox("spring_post", (px + 0.046, y + 0.0145, 0.712), (0.006, 0.004, 0.018), paint, bevel=0.0006))
    return out


def _pedal():
    paint = chassis_paint()
    px, pz, ya = PB_PIVOT_X, PB_PIVOT_Z, PB_ARM_Y
    pad = V(PB["brake_pad"])
    yb = pad.y
    back = pad - PAD_N * 0.014
    clevis = V(PB["brake_pushrod_clevis"])
    top = [V((px - 0.004, ya, pz + 0.030)), V((px - 0.001, ya, pz + 0.014))]
    arm = [V((px + 0.001, ya, pz - 0.014)), V((clevis.x - 0.002, ya, clevis.z + 0.010)), V((clevis.x + 0.004, ya, clevis.z - 0.045)),
           V((clevis.x + 0.016, yb, clevis.z - 0.115)), V((clevis.x + 0.045, yb, 0.530)), V((back.x - 0.055, yb, 0.455)), back]
    out = [sweep("arm_top", top, 0.028, 0.008, paint, up=Y_AX),
           sweep("arm", route(arm, 0.035, 6), 0.026, 0.008, paint, up=Y_AX),
           lathe_on("pivot_bush", [(0.0064, -0.015), (0.0125, -0.015), (0.0125, 0.015), (0.0064, 0.015)], "plastic_white",
                    (px, ya, pz), (px, ya + 1, pz), 20),
           lathe_on("pivot_sleeve", [(0.0125, -0.011), (0.016, -0.011), (0.016, 0.011), (0.0125, 0.011)], paint,
                    (px, ya, pz), (px, ya + 1, pz), 20),
           rbox("pad_mount", back - PAD_N * 0.002, (0.012, 0.040, 0.050), paint, rot_y=0.6435, bevel=0.002)]
    out += pedal_pad(pad, PAD_N, PAD_T, 0.082, 0.064, 6)
    sc = V(PB["stop_switch_contact"])
    out.append(rbox("striker", (sc.x - 0.0012, ya, sc.z), (0.0024, 0.012, 0.014), "rubber", bevel=0.0006))
    out.append(tube("pushrod", [BOOSTER_C + V((-0.02, 0, 0)), clevis + V((-0.012, 0, 0))], 0.0055, "steel", segs=10))
    out.append(cyl("pushrod_nut", (clevis.x - 0.016, ya, clevis.z), 0.008, 0.006, "steel", 6, axis="X"))
    for dy in (-0.0065, 0.0065):
        out.append(rbox("clevis", (clevis.x - 0.002, ya + dy, clevis.z), (0.022, 0.003, 0.016), "zinc", bevel=0.001))
    out.append(cyl("clevis_pin", clevis, 0.004, 0.022, "steel", 10))
    out.append(cyl("clevis_clip", (clevis.x, ya + 0.012, clevis.z), 0.006, 0.002, "steel", 10))
    spring_y = ya + 0.0145
    out.append(rbox("spring_tab", (px + 0.010, spring_y - 0.0025, 0.722), (0.010, 0.004, 0.008), paint, bevel=0.0006))
    out.append(coil("return_spring", (px + 0.013, spring_y, 0.721), (px + 0.043, spring_y, 0.712), 0.0045, 0.0009, 9, "steel", n=12, segs=6))
    sw, tab_x = threaded_switch(sc, "plastic_white", "plastic_black")
    out += sw
    plug = V((tab_x + 0.051, ya, sc.z))
    out.append(pipe("switch_wire", [plug, plug + V((0.012, 0, 0.004)), plug + V((0.020, 0.015, 0.030)), plug + V((0.022, 0.025, 0.070))],
                    0.0032, "wire_loom", 0.012, 8))
    out.append(rbox("wire_plug", plug + V((0.022, 0.025, 0.080)), (0.016, 0.022, 0.020), "plastic_black", bevel=0.002))
    out += _pedal_bracket()
    return out


def _accelerator():
    acc = PB["accelerator_pad"]
    top, bot = V(acc["top"]), V(acc["bottom"])
    t = (top - bot).normalized()
    n = V((-t.z, 0.0, t.x))
    if n.x < 0:
        n = -n
    c = (top + bot) / 2
    y = ACC_Y
    piv = V(PB["accelerator_pivot"])
    con = V(PB["aps_connector"])
    paint = chassis_paint()
    out = [rbox("base_plate", (FW + 0.0025, y - 0.004, 0.618), (0.005, 0.062, 0.108), paint, bevel=0.001)]
    for dy, z in ((-0.024, 0.660), (0.016, 0.660), (-0.004, 0.574)):
        out.append(cyl("stud_nut", (FW + 0.0085, y + dy, z), 0.0065, 0.007, "zinc", 6, axis="X"))
    out.append(rbox("housing", (piv.x - 0.004, y, piv.z + 0.022), (0.048, 0.034, 0.058), "plastic_black", bevel=0.006))
    out.append(rbox("housing_rib", (piv.x - 0.004, y + 0.0175, piv.z + 0.022), (0.040, 0.002, 0.048), "plastic_black", bevel=0.0006))
    out.append(cyl("sensor_body", (piv.x, y - 0.0245, piv.z), 0.024, 0.015, "plastic_black", 32))
    out.append(cyl("sensor_cover", (piv.x, y - 0.033, piv.z), 0.020, 0.003, "plastic_grey", 32))
    out.append(rbox("connector", (con.x, con.y, con.z - 0.010), (0.020, 0.016, 0.020), "plastic_black", bevel=0.0015))
    out.append(rbox("plug", (con.x, con.y, con.z + 0.0055), (0.018, 0.014, 0.011), "plastic_grey", bevel=0.0015))
    out.append(cyl("pivot_cap", (piv.x, y + 0.019, piv.z), 0.009, 0.004, "plastic_grey", 16))
    attach = c + t * 0.030 - n * 0.013
    lever = [piv + V((0.004, 0, -0.012)), piv + V((0.016, 0, -0.040)), V((piv.x + 0.055, y, piv.z - 0.105)),
             V((attach.x - 0.040, y, attach.z + 0.050)), attach]
    out.append(tube("lever", curve(lever, 6), 0.0045, paint, 10))
    out.append(obox("pad_mount", attach + n * 0.004, (0.010, 0.040, 0.026), "plastic_black", (n, Y_AX, t), 0.002))
    out += pedal_pad(c, n, t, 0.046, 0.165, 9)
    return out


def _parking_brake():
    yc = W / 2
    paint = chassis_paint()
    piv = V((1.99, yc, 0.375))
    out = [
        rbox("base", (1.94, yc, 0.342), (0.20, 0.060, 0.010), paint, bevel=0.002),
        rbox("base_foot_f", (1.845, yc, 0.336), (0.03, 0.09, 0.004), paint, bevel=0.001),
        rbox("base_foot_r", (2.035, yc, 0.336), (0.03, 0.09, 0.004), paint, bevel=0.001),
        cyl("pivot", piv, 0.009, 0.05, "steel", 12),
    ]
    for dy in (-0.012, 0.012):
        out.append(prism("sector", [(1.92, 0.347), (2.01, 0.347), (2.01, 0.39), (1.965, 0.40), (1.92, 0.375)],
                         yc + dy - 0.002, yc + dy + 0.002, paint, axis="y", bevel=0.001))
    lever = [V((2.012, yc, 0.368)), piv, V((1.90, yc, 0.408)), V((1.85, yc, 0.425))]
    out.append(sweep("lever", lever, 0.034, 0.010, paint, up=(0, 1, 0)))
    out.append(tube("grip", route([V((1.86, yc, 0.422)), V((1.76, yc, 0.452)), V((1.68, yc, 0.474))], 0.04, 6),
                    [0.016] * 2 + [0.018] * 8 + [0.017] * 3, "plastic_black", segs=20))
    out.append(cyl("button", (1.672, yc, 0.476), 0.010, 0.02, "plastic_grey", 16, axis="X"))
    out.append(tube("pawl_rod", [V((1.69, yc, 0.47)), V((1.97, yc, 0.388))], 0.003, "steel", segs=6))
    eq = V((2.07, yc, 0.352))
    out.append(tube("rod", [V((2.012, yc, 0.362)), eq], 0.004, "steel", segs=8))
    out.append(rbox("equalizer", eq, (0.014, 0.11, 0.012), "steel", bevel=0.003))
    m = M_("cable_sheath", (0.03, 0.03, 0.032), 0.0, 0.6)
    g = PB_GROMMET
    for side in (1, -1):
        Y = Yside(side)
        L = lambda lx, ly, lz: V((RX + lx, Y(WY + ly), WZ + lz))
        pts = [(2.075, Y(0.745), 0.352), (2.11, Y(0.70), 0.32), (2.14, Y(0.645), 0.24), (2.16, Y(0.64), 0.19),
               (2.22, Y(0.60), 0.177), (2.35, Y(0.375), 0.177), (2.60, Y(0.32), 0.177), (2.79, Y(0.268), 0.19),
               (BEAM_X + 0.011, Y(0.215), 0.205), (g.x - 0.035, Y(g.y + 0.061), g.z - 0.002), (g.x, Y(g.y + 0.036), g.z),
               (g.x, Y(g.y + 0.0205), g.z)]
        out.append(tube("cable", route(pts, 0.05, 6), 0.004, m, segs=8))
        out.append(cyl("grommet", (2.155, Y(0.641), 0.20), 0.012, 0.012, "rubber", 16, axis="Z"))
        out.append(cyl("end", (g.x, Y(g.y + 0.0105), g.z), 0.006, 0.020, "steel", 10))
        out.append(tube("wire", [L(-0.040, 0.0125, -0.060), L(-0.044, 0.003, -0.059), L(-0.048, -0.005, -0.0575)],
                        0.0015, "steel", segs=6))
        out.append(cyl("nipple", L(-0.048, -0.005, -0.0575), 0.0025, 0.006, "steel", 10, axis="X"))
        for x in (2.45, 2.70):
            p = at_x(pts, x)
            out.append(rbox("clip", (p.x, p.y, p.z + 0.004), (0.012, 0.016, 0.012), "plastic_black", bevel=0.002))
    return out


def _spare():
    c = SPARE_C
    up = c + V((0, 0, 1))
    tire = [(0.179, -0.044), (0.186, -0.046), (0.192, -0.0505), (0.205, -0.0525), (0.225, -0.0515), (0.241, -0.046),
            (0.249, -0.036), (0.2513, -0.022), (0.2513, 0.022), (0.249, 0.036), (0.241, 0.046), (0.225, 0.0515),
            (0.205, 0.0525), (0.192, 0.0505), (0.186, 0.046), (0.179, 0.044)]
    rim = [(0.191, -0.0505), (0.183, -0.047), (0.178, -0.040), (0.178, -0.016), (0.163, -0.008), (0.163, 0.012),
           (0.178, 0.020), (0.178, 0.040), (0.183, 0.047), (0.191, 0.0505), (0.187, 0.0505), (0.180, 0.046),
           (0.174, 0.040), (0.174, 0.022), (0.159, 0.014), (0.159, -0.010), (0.174, -0.018), (0.174, -0.040),
           (0.180, -0.046), (0.187, -0.0505)]
    wheel_paint = M_("spare_wheel", (0.10, 0.10, 0.11), 0.6, 0.45)
    disc = [(0.032, -0.020), (0.075, -0.020), (0.110, -0.028), (0.160, -0.006), (0.160, 0.002), (0.108, -0.020),
            (0.075, -0.012), (0.032, -0.012)]
    out = [
        lathe_on("tire", tire, "rubber", c, up, 72),
        lathe_on("rim", rim, wheel_paint, c, up, 72),
        lathe_on("disc", disc, wheel_paint, c, up, 48),
    ]
    for k in range(4):
        x, y = polar2(0.050, math.pi / 4 + k * math.pi / 2)
        out.append(cyl("lug", (c.x + x, c.y + y, c.z - 0.016), 0.008, 0.010, "rubber", 12, axis="Z"))
    for k in range(6):
        x, y = polar2(0.125, k * math.pi / 3)
        out.append(cyl("vent", (c.x + x, c.y + y, c.z - 0.021), 0.014, 0.010, "rubber", 16, axis="Z"))
    out.append(cyl("hold_bolt", (c.x, c.y, c.z + 0.02), 0.006, 0.09, "steel", 10, axis="Z"))
    out.append(cyl("wing_hub", (c.x, c.y, c.z + 0.068), 0.012, 0.012, "plastic_black", 16, axis="Z"))
    out.append(rbox("wing", (c.x, c.y, c.z + 0.072), (0.08, 0.012, 0.016), "plastic_black", bevel=0.005))
    return out


def _jack_tools():
    c = SPARE_C
    tray = [(0.020, -0.010), (0.150, -0.010), (0.152, 0.050), (0.146, 0.056), (0.020, 0.056)]
    foam = M_("foam_tray", (0.05, 0.05, 0.055), 0.0, 0.95)
    jack_m = M_("jack_paint", (0.10, 0.12, 0.16), 0.5, 0.45)
    out = [lathe_on("tray", tray, foam, c, c + V((0, 0, 1)), 48)]
    z = c.z + 0.052
    jx, jy = c.x, c.y - 0.070
    L, H = 0.20, 0.08
    out.append(rbox("jack_base", (jx, jy - H / 2 - 0.008, z), (0.09, 0.016, 0.022), jack_m, bevel=0.003))
    out.append(rbox("jack_saddle", (jx, jy + H / 2 + 0.006, z), (0.045, 0.012, 0.020), jack_m, bevel=0.003))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(sweep("jack_arm", [V((jx + sx * L / 2, jy, z + 0.006)), V((jx + sx * 0.012, jy + sy * H / 2, z + 0.006))],
                             0.014, 0.010, jack_m))
    out.append(tube("jack_screw", [V((jx - L / 2 - 0.020, jy, z + 0.006)), V((jx + L / 2 + 0.01, jy, z + 0.006))], 0.006, "steel", segs=10))
    out.append(lathe_on("jack_eye", [(0.004, -0.008), (0.012, -0.008), (0.012, 0.008), (0.004, 0.008)], "steel",
                        V((jx - L / 2 - 0.025, jy, z + 0.006)), V((jx - L / 2 - 0.025, jy, z + 1)), 16))
    for sx in (-1, 1):
        out.append(cyl("jack_pivot", (jx + sx * L / 2, jy, z + 0.006), 0.010, 0.03, "steel", 12))
    out.append(tube("wrench", route([V((c.x - 0.11, c.y + 0.040, z)), V((c.x + 0.09, c.y + 0.040, z)),
                                     V((c.x + 0.09, c.y + 0.10, z))], 0.02, 5), 0.0085, "steel", segs=12))
    out.append(cyl("socket", (c.x - 0.11, c.y + 0.040, z), 0.014, 0.04, "steel", 6, axis="X"))
    out.append(cyl("hook_thread", (c.x + 0.02, c.y + 0.085, z), 0.008, 0.06, "zinc", 12, axis="X"))
    out.append(lathe_on("hook_ring", [(0.010, -0.005), (0.022, -0.005), (0.022, 0.005), (0.010, 0.005)], "zinc",
                        V((c.x - 0.03, c.y + 0.085, z)), V((c.x - 0.03, c.y + 0.085, z + 1)), 24))
    return out


def build():
    objs = []
    l, r = both(_front_strut)
    objs.append(part("suspension_front.left.strut", l, "Amortiguador y resorte delantero izquierdo"))
    objs.append(part("suspension_front.right.strut", r, "Amortiguador y resorte delantero derecho"))
    l, r = both(_lower_arm)
    objs.append(part("suspension_front.left.lower_arm", l, "Bandeja inferior delantera izquierdo"))
    objs.append(part("suspension_front.right.lower_arm", r, "Bandeja inferior delantera derecho"))
    l, r = both(_ball_joint)
    objs.append(part("suspension_front.left.ball_joint", l, "Rótula inferior delantera izquierdo"))
    objs.append(part("suspension_front.right.ball_joint", r, "Rótula inferior delantera derecho"))
    l, r = both(_stab_link)
    objs.append(part("suspension_front.left.stabilizer_link", l, "Bieleta de barra estabilizadora izquierdo"))
    objs.append(part("suspension_front.right.stabilizer_link", r, "Bieleta de barra estabilizadora derecho"))
    objs.append(part("suspension_front.stabilizer_bar", _stabilizer_bar(), "Barra estabilizadora delantera"))
    objs.append(part("suspension_front.subframe", _subframe(), "Subchasis delantero"))
    objs.append(part("suspension_rear.torsion_beam", _torsion_beam(), "Eje trasero de barra de torsión (CTBA)"))
    l, r = both(_rear_spring)
    objs.append(part("suspension_rear.left.coil_spring", l, "Resorte trasero izquierdo"))
    objs.append(part("suspension_rear.right.coil_spring", r, "Resorte trasero derecho"))
    l, r = both(_rear_shock)
    objs.append(part("suspension_rear.left.shock_absorber", l, "Amortiguador trasero izquierdo"))
    objs.append(part("suspension_rear.right.shock_absorber", r, "Amortiguador trasero derecho"))
    objs.append(part("brakes.master_cylinder_booster", _booster(), "Bomba de freno y servofreno"))
    objs.append(part("brakes.fluid_reservoir", _reservoir(), "Depósito de líquido de frenos"))
    objs.append(part("brakes.abs_module", _abs_module(), "Unidad hidráulica y módulo ABS"))
    objs.append(part("brakes.lines_hoses", _lines(), "Cañerías y flexibles de freno"))
    objs.append(part("brakes.parking_brake", _parking_brake(), "Freno de mano"))
    objs.append(part("brakes.pedal_stop_switch", _pedal(), "Pedal de freno e interruptor de luz de freno"))
    objs.append(part("intake.accelerator_pedal", _accelerator(), "Pedal de acelerador con sensor de posición (APS)"))
    objs.append(part("wheels.spare", _spare(), "Rueda de repuesto temporal T105/70D14"))
    objs.append(part("wheels.jack_tools", _jack_tools(), "Gata y herramientas"))
    return objs
