import math
import bmesh
from mathutils import Vector
from lib.geo import lathe, box, cyl, tube, curve, part, mat, _to_obj
import layout

INTF = layout.INTERFACES
IN_X, IN_Z = INTF["intake_ports"]["x"], INTF["intake_ports"]["z"]
EX_X, EX_Z = INTF["exhaust_ports"]["x"], INTF["exhaust_ports"]["z"]
CYL_Y = list(INTF["intake_ports"]["y"])

PL = INTF["intake_plenum"]
PLX0, PLX1 = PL["x"]
PLY0, PLY1 = PL["y"]
PLZ0, PLZ1 = PL["z"]
RUN_HW = INTF["intake_runner_half_width_y"]
RUN_R = RUN_HW - 0.003
RAIL = INTF["fuel_rail"]
RAIL_X, RAIL_Z, RAIL_R = RAIL["x"], RAIL["z"], RAIL["r"]
RAIL_Y0, RAIL_Y1 = RAIL["y"]
TB = INTF["throttle_body"]
TB_F, TB_I = Vector(TB["flange_center"]), Vector(TB["inlet_center"])
TPS = INTF["tps_housing"]
PCSV = INTF["purge_valve"]
IN_FLANGE_X = IN_X - 0.002
EX_FLANGE_X = EX_X + 0.003
IN_STUDS = [(CYL_Y[0] - 0.0205, 0.022), ((CYL_Y[0] + CYL_Y[1]) / 2, 0.0), ((CYL_Y[1] + CYL_Y[2]) / 2, 0.0),
            ((CYL_Y[2] + CYL_Y[3]) / 2, 0.0), (CYL_Y[3] + 0.0205, 0.022)]
HEAD_FRONT_X = INTF["crank_axis"]["x"] - 0.105

AB_LO, AB_HI = layout.bounds("intake.air_filter_box")
AB_LID = INTF["airbox_lid_z"]
AB_OUT = INTF["airbox_outlet"]
AB_IN = INTF["airbox_duct_inlet"]
DU_LO, DU_HI = layout.bounds("intake.air_intake_duct")
DU_MOUTH = INTF["air_intake_duct_mouth"]
EM_LO, EM_HI = layout.bounds("exhaust.manifold")

CAT = INTF["catalytic_converter"]
CAT_IN, CAT_OUT, CAT_R = Vector(CAT["inlet"]), Vector(CAT["outlet"]), CAT["r"]
CAT_AX = (CAT_OUT - CAT_IN).normalized()
CAT_LEN = (CAT_OUT - CAT_IN).length
FRONT_PIPE = [Vector(p) for p in INTF["front_pipe"]]
PIPE_R = INTF["front_pipe_r"]

TANK_LO, TANK_HI = layout.bounds("fuel.tank")
TANK_X0, TANK_Y0, TANK_Z0 = TANK_LO
TANK_X1, TANK_Y1, TANK_Z1 = TANK_HI
TUNNEL_Y = layout.ENVELOPES["fuel.tank"]["center"][1]
CH_Y0, CH_Y1, CH_Z = TUNNEL_Y - 0.055, TUNNEL_Y + 0.055, TANK_Z0 + 0.065
PIPE_Z = 0.205
PUMP_XY = (TANK_X1 - 0.155, TANK_Y1 - 0.20)
ROLLOVER = (TANK_X1 - 0.075, TANK_Y1 - 0.06)
FILL_IN = (TANK_X1 - 0.035, TANK_Y0 + 0.06)

CAN_C = Vector(INTF["evap_canister"]["center"])
CAN_X0, CAN_X1 = CAN_C.x - 0.10, CAN_C.x + 0.10
CAN_Y0, CAN_Y1 = CAN_C.y - 0.06, CAN_C.y + 0.06
CAN_Z0 = TANK_Z1 + 0.006
CAN_Z1 = CAN_Z0 + 2 * (CAN_C.z - CAN_Z0)

FRONT_END = FRONT_PIPE[-1]
CENTER_END_X = TANK_X0 - 0.18
RES_X0, RES_X1 = FRONT_END.x + 0.20, FRONT_END.x + 0.58

REAR_X = layout.REAR_AXLE_X
MUF_Y, MUF_Z = 0.42, 0.27
MUF_X0, MUF_X1 = REAR_X + 0.13, REAR_X + 0.385
MUF_A, MUF_B = 0.085, 0.065

LINE_Y = 1.03
LINE_Z = TANK_Z0 + 0.002
RISE_Y = 1.19
FW_X = layout.FIREWALL_X


def _place(o, origin, direction):
    q = Vector((0, 1, 0)).rotation_difference(Vector(direction).normalized()).to_matrix()
    for v in o.data.vertices:
        v.co = q @ v.co + Vector(origin)
    return o


def _lathe_at(name, profile, origin, direction, material, segs=32):
    return _place(lathe(name, profile, material, segs), origin, direction)


def _round_poly(pts, r, seg=4):
    out = []
    n = len(pts)
    for i in range(n):
        p, a, b = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % n])
        da, db = a - p, b - p
        ra, rb = min(r, da.length * 0.45), min(r, db.length * 0.45)
        p0, p1 = p + da.normalized() * ra, p + db.normalized() * rb
        for k in range(seg + 1):
            t = k / seg
            q = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p + t * t * p1
            out.append((q.x, q.y))
    return out


def _superellipse(a, b, cu=0.0, cv=0.0, n=2.5, segs=32):
    out = []
    for k in range(segs):
        t = 2 * math.pi * k / segs
        c, s = math.cos(t), math.sin(t)
        out.append((cu + a * math.copysign(abs(c) ** (2 / n), c), cv + b * math.copysign(abs(s) ** (2 / n), s)))
    return out


def _prism(name, profile, axis, stations, material, caps=True):
    cu = sum(p[0] for p in profile) / len(profile)
    cv = sum(p[1] for p in profile) / len(profile)
    bm = bmesh.new()
    rings = []
    for st in stations:
        pos, s = st[0], st[1]
        su, sv = (s, s) if not isinstance(s, tuple) else s
        du, dv = st[2] if len(st) > 2 else (0.0, 0.0)
        ring = []
        for u, v in profile:
            uu, vv = cu + (u - cu) * su + du, cv + (v - cv) * sv + dv
            co = {"X": (pos, uu, vv), "Y": (uu, pos, vv), "Z": (uu, vv, pos)}[axis]
            ring.append(bm.verts.new(co))
        rings.append(ring)
    n = len(profile)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
    if caps:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    return _to_obj(name, bm, material)


def _sheet(name, poly, axis, p0, p1, t, material):
    pts = [Vector(p) for p in poly]
    off = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        d = (b - a).normalized()
        off.append(pts[i] + Vector((-d.y, d.x)) * t)
    prof = [(p.x, p.y) for p in pts] + [(p.x, p.y) for p in reversed(off)]
    return _prism(name, prof, axis, [(p0, 1.0), (p1, 1.0)], material)


def _resample(points, step):
    pts = [Vector(p) for p in points]
    d = [0.0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + (b - a).length)
    n = max(2, int(d[-1] / step) + 1)
    out, j = [], 0
    for i in range(n):
        s = d[-1] * i / (n - 1)
        while j < len(d) - 2 and d[j + 1] < s:
            j += 1
        t = (s - d[j]) / max(d[j + 1] - d[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], t))
    return out


def _pipe(name, pts, r, material, segs=16, samples=10):
    return tube(name, curve(pts, samples), r, material, segs)


def _corrugated(name, pts, r, pitch, material, cuff=0.03, segs=16, depth=0.86):
    path = _resample(curve(pts, 16), pitch / 2)
    total = sum((b - a).length for a, b in zip(path, path[1:]))
    radii, s = [], 0.0
    for i, p in enumerate(path):
        if i:
            s += (p - path[i - 1]).length
        if s < cuff or s > total - cuff:
            radii.append(r)
        else:
            radii.append(r if i % 2 == 0 else r * depth)
    return tube(name, path, radii, material, segs)


def _clamp(name, p, d, r, w=0.008, t=0.002, segs=24, material="steel"):
    return _lathe_at(name, [(r, 0), (r + t, 0), (r + t, w), (r, w)], p, d, material, segs)


def _boss(name, point, direction, r, below, above, material="steel"):
    d = Vector(direction).normalized()
    return _lathe_at(name, [(0.001, 0), (r, 0), (r, below + above), (0.001, below + above)],
                     Vector(point) - d * below, d, material, 6)


def _nipple(name, base, direction, r, length, material="plastic_black"):
    return _lathe_at(name, [(0.001, 0), (r, 0), (r, length - 0.004), (r * 1.25, length - 0.002), (r, length),
                            (0.001, length)], base, direction, material, 12)


def _hanger(name, x, y, z_pipe, z_top, side=1.0):
    yo = y + side * 0.015
    return [
        tube(name + "_rod", [Vector((x, y, z_pipe)), Vector((x, yo, (z_pipe + z_top) / 2)), Vector((x, yo, z_top))],
             0.005, "steel", 8),
        cyl(name + "_iso", (x, yo, z_top), 0.018, 0.022, "rubber", 16, axis="X"),
        box(name + "_brk", (x, yo, z_top + 0.022), (0.03, 0.03, 0.006), "paint_black", 0.001),
        tube(name + "_pin", [Vector((x, yo, z_top)), Vector((x, yo, z_top + 0.02))], 0.004, "steel", 8),
    ]


def _flange2(name, x, y, z, thick, material="steel", sign=1.0):
    prof = _superellipse(0.058, 0.034, y, z, 2.0, 24)
    parts = [_prism(name, prof, "X", [(x, 1.0), (x + sign * thick, 1.0)], material)]
    for dy in (-0.042, 0.042):
        parts.append(cyl(name + "_nut", (x + sign * (thick + 0.004), y + dy, z), 0.006, 0.008, "steel", 6, axis="X"))
    return parts


def _air_filter_box():
    (x0, y0, z0), (x1, y1, z1) = AB_LO, AB_HI
    lid = AB_LID
    oc, od, orad = Vector(AB_OUT["center"]), Vector(AB_OUT["dir"]).normalized(), AB_OUT["r"]
    low = _round_poly([(x0 + 0.045, z0), (x1, z0), (x1, lid - 0.004), (x0, lid - 0.004), (x0, oc.z + orad + 0.03)], 0.014)
    top = _round_poly([(x0 + 0.003, lid), (x1 - 0.003, lid), (x1 - 0.008, z1 - 0.004), (x0 + 0.012, z1 - 0.004)], 0.02)
    ends = lambda a, b: [(a, 0.93), (a + 0.006, 0.98), (a + 0.012, 1.0), (b - 0.012, 1.0), (b - 0.006, 0.98), (b, 0.93)]
    parts = [
        _prism("lower", low, "Y", ends(y0 + 0.004, y1 - 0.004), "plastic_black"),
        _prism("lid", top, "Y", ends(y0 + 0.006, y1 - 0.006), "plastic_black"),
        _prism("lip", _round_poly([(x0 - 0.002, lid - 0.008), (x1 + 0.002, lid - 0.008), (x1 + 0.002, lid),
                                   (x0 - 0.002, lid)], 0.002), "Y", [(y0, 1.0), (y1, 1.0)], "plastic_black"),
    ]
    for k in range(5):
        yy = y0 + 0.03 + k * (y1 - y0 - 0.06) / 4
        parts.append(box("rib", ((x0 + x1) / 2, yy, z1 - 0.002), (x1 - x0 - 0.06, 0.006, 0.006), "plastic_black", 0.002))
    parts.append(box("plaque", ((x0 + x1) / 2, (y0 + y1) / 2, z1 - 0.003), (0.05, 0.10, 0.004), "plastic_grey", 0.002))
    for xx in (x0 + 0.05, x1 - 0.05):
        parts.append(box("clip", (xx, y0 - 0.002, lid + 0.002), (0.026, 0.008, 0.040), "plastic_grey", 0.002))
        parts.append(cyl("clip_pin", (xx, y0 - 0.003, lid - 0.012), 0.004, 0.032, "steel", 8, axis="X"))
    for yy in (y0 + 0.05, y1 - 0.06):
        parts.append(box("clip", (x1 + 0.002, yy, lid + 0.002), (0.008, 0.026, 0.040), "plastic_grey", 0.002))
    parts.append(_lathe_at("spout", [(orad - 0.004, -0.045), (orad + 0.002, -0.045), (orad + 0.002, -0.012),
                                     (orad - 0.001, -0.008), (orad - 0.001, 0.0), (orad - 0.004, 0.0)],
                           oc, od, "plastic_black", 32))
    ic, idr, ir = Vector(AB_IN["center"]), Vector(AB_IN["dir"]), AB_IN["r"]
    parts.append(_lathe_at("socket", [(ir - 0.002, -0.022), (ir + 0.006, -0.022), (ir + 0.006, -0.004), (ir + 0.003, 0.0),
                                      (ir - 0.002, 0.0)], ic, idr, "plastic_black", 32))
    parts.append(_nipple("breather_nip", (x1 - 0.004, y1 - 0.045, lid - 0.09), (1, 0, 0), 0.0075, 0.022))
    for yy in (y0 + 0.05, y1 - 0.05):
        parts.append(_lathe_at("foot", [(0.001, -0.022), (0.006, -0.022), (0.006, -0.006), (0.012, -0.004), (0.012, 0.004),
                                        (0.001, 0.004)], (x0 + 0.11, yy, z0), (0, 0, 1), "rubber", 16))
    return parts


def _air_filter():
    (x0, y0, _), (x1, y1, _) = AB_LO, AB_HI
    fx0, fx1, fy0, fy1 = x0 + 0.018, x1 - 0.018, y0 + 0.016, y1 - 0.016
    fz0, fz1 = AB_LID - 0.034, AB_LID - 0.004
    n = 24
    zig = [(fx0 + 0.008 + (fx1 - fx0 - 0.016) * k / n, fz1 - 0.003 if k % 2 == 0 else fz0 + 0.003) for k in range(n + 1)]
    parts = [_sheet("pleats", zig, "Y", fy0 + 0.006, fy1 - 0.006, 0.0015, "filter_paper")]
    fr = mat("filter_frame", (0.85, 0.42, 0.10), 0.0, 0.7)
    for (cx, cy, dx, dy) in (((fx0 + fx1) / 2, fy0 + 0.004, fx1 - fx0, 0.008), ((fx0 + fx1) / 2, fy1 - 0.004, fx1 - fx0, 0.008),
                             (fx0 + 0.004, (fy0 + fy1) / 2, 0.008, fy1 - fy0), (fx1 - 0.004, (fy0 + fy1) / 2, 0.008, fy1 - fy0)):
        parts.append(box("frame", (cx, cy, (fz0 + fz1) / 2), (dx, dy, fz1 - fz0), fr, 0.002))
    seal = _round_poly([(x0 + 0.001, AB_LID - 0.004), (x1 - 0.001, AB_LID - 0.004), (x1 - 0.001, AB_LID),
                        (x0 + 0.001, AB_LID)], 0.0015)
    parts.append(_prism("seal", seal, "Y", [(y0 + 0.001, 1.0), (y1 - 0.001, 1.0)], fr))
    return parts


def _air_intake_duct():
    (x0, y0, z0), (x1, y1, z1) = DU_LO, DU_HI
    cx, cz = (x0 + x1) / 2, (z0 + z1 - 0.006) / 2
    a, b = (x1 - x0) / 2, (z1 - 0.006 - z0) / 2
    prof = _superellipse(a, b, cx, cz, 4.0, 40)
    ic, ir = Vector(AB_IN["center"]), AB_IN["r"]
    mc, mr = Vector(DU_MOUTH["center"]), DU_MOUTH["r"]
    rl = ((ir + 0.001) / a, (ir + 0.001) / b, (ic.x - cx, ic.z - cz))
    rm = ((mr + 0.001) / a, (mr + 0.001) / b, (mc.x - cx, mc.z - cz))
    st = [(y0 + 0.022, rl[:2], rl[2]), (y0 + 0.045, (0.62, 0.95), ((ic.x - cx) * 0.5, 0.0)), (y0 + 0.075, 0.97),
          (y0 + 0.085, 1.0), (y1 - 0.075, 1.0), (y1 - 0.065, 0.97), (y1 - 0.035, (0.6, 0.95), ((mc.x - cx) * 0.5, 0.0)),
          (y1 - 0.012, rm[:2], rm[2])]
    parts = [_prism("body", prof, "Y", st, "plastic_black")]
    parts.append(_lathe_at("neck_l", [(ir - 0.003, 0.0), (ir, 0.0), (ir, 0.024), (ir - 0.003, 0.024)],
                           ic - Vector((0, 0.002, 0)), (0, 1, 0), "plastic_black", 32))
    parts.append(_clamp("clamp_l", ic + Vector((0, 0.008, 0)), (0, 1, 0), ir, 0.008, 0.0025))
    parts.append(_lathe_at("bell", [(mr - 0.003, -0.016), (mr, -0.016), (mr + 0.002, -0.006), (mr + 0.007, 0.0),
                                    (mr + 0.004, 0.0), (mr - 0.003, -0.006)], mc, DU_MOUTH["dir"], "plastic_black", 32))
    ys = y0 + 0.10
    n = 9
    for k in range(n):
        yy = ys + k * (y1 - 0.10 - ys) / (n - 1)
        parts.append(box("rib", (cx, yy, z1 - 0.004), (2 * a - 0.03, 0.010, 0.008), "plastic_black", 0.003))
    parts.append(box("spine", (cx, (ys + y1 - 0.10) / 2, z1 - 0.005), (0.012, y1 - 0.10 - ys, 0.006), "plastic_black", 0.002))
    for yy in ((CYL_Y[0] + CYL_Y[1]) / 2, (CYL_Y[2] + CYL_Y[3]) / 2):
        xx = INTF["crank_axis"]["x"] + 0.085
        zb = INTF["coil_top_z"] - 0.039
        parts.append(_lathe_at("post", [(0.001, 0), (0.007, 0), (0.007, z0 - zb), (0.011, z0 - zb + 0.002), (0.011, z0 - zb + 0.006),
                                        (0.001, z0 - zb + 0.006)], (xx, yy, zb), (0, 0, 1), "rubber", 16))
        parts.append(box("tab", (xx, yy, z0 + 0.004), (0.03, 0.03, 0.008), "plastic_black", 0.002))
    return parts


def _intake_duct():
    pts = [Vector(p) for p in INTF["intake_hose"]]
    r = INTF["intake_hose_r"]
    d0 = Vector(AB_OUT["dir"]).normalized()
    path = [pts[0] - d0 * 0.03] + pts
    parts = [_corrugated("hose", path, r + 0.002, 0.012, "hose", 0.035, 20, 0.88)]
    d1 = (pts[-1] - pts[-2]).normalized()
    parts.append(_clamp("clamp_box", pts[0] - d0 * 0.012, d0, r + 0.002, 0.010, 0.0025))
    parts.append(box("clamp_screw", tuple(pts[0] - d0 * 0.008 + Vector((0, -r - 0.008, 0))), (0.010, 0.008, 0.010), "steel", 0.001))
    parts.append(_clamp("clamp_tb", pts[-1] - d1 * 0.02, d1, r + 0.002, 0.010, 0.0025))
    return parts


def _tb_axis():
    u = (TB_I - TB_F).normalized()
    s = (Vector((1, 0, 0)) - u * u.x).normalized()
    return u, s, (TB_I - TB_F).length


def _throttle_body():
    u, s, ln = _tb_axis()
    br, rr = TB["bore_r"], TB["body_r"]
    prof = [(br, 0.0), (rr, 0.0), (rr, 0.009), (br + 0.007, 0.012), (br + 0.007, ln - 0.016), (br + 0.005, ln - 0.012),
            (br + 0.005, ln - 0.004), (br + 0.007, ln - 0.002), (br + 0.007, ln), (br, ln)]
    parts = [_lathe_at("body", prof, TB_F, u, "cast_aluminium", 40)]
    mid = TB_F + u * (ln * 0.45)
    pl = Vector((0, 0, 1)).cross(s).normalized()
    pd = (u * math.cos(0.3) + pl * math.sin(0.3)).normalized()
    parts.append(_lathe_at("plate", [(0.001, -0.0012), (br - 0.0005, -0.0012), (br - 0.0005, 0.0012), (0.001, 0.0012)],
                           mid, pd, "aluminium", 32))
    parts.append(_lathe_at("shaft", [(0.001, -br - 0.008), (0.004, -br - 0.008), (0.004, br + 0.008), (0.001, br + 0.008)],
                           mid, s, "steel", 10))
    (tx0, tx1), (ty0, ty1), (tz0, tz1) = TPS["x"], TPS["y"], TPS["z"]
    parts.append(box("etc_housing", ((tx0 + tx1) / 2, (ty0 + ty1) / 2, (tz0 + tz1) / 2), (tx1 - tx0, ty1 - ty0, tz1 - tz0),
                     "cast_aluminium", 0.005))
    parts.append(_lathe_at("etc_motor", [(0.001, 0), (0.014, 0), (0.014, 0.040), (0.010, 0.044), (0.001, 0.044)],
                           ((tx0 + tx1) / 2 + 0.004, ty1 + 0.004, tz0 - 0.002), (0, 1, 0), "cast_aluminium", 20))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        n2 = u.cross(s)
        p = TB_F + u * 0.010 + (s * math.cos(a) + n2 * math.sin(a)) * (rr - 0.007)
        parts.append(_lathe_at("bolt", [(0.001, 0), (0.005, 0), (0.005, 0.006), (0.001, 0.006)], p, u, "steel", 6))
    return parts


def _runner_path(yc):
    return [(PLX0 + 0.040, yc, PLZ1 - 0.02), (PLX0 + 0.038, yc, PLZ1 + 0.03), (PLX0 + 0.052, yc, IN_Z - 0.002),
            (PLX0 + 0.080, yc, IN_Z + 0.008), (IN_FLANGE_X - 0.03, yc, IN_Z + 0.002), (IN_FLANGE_X - 0.004, yc, IN_Z)]


def _intake_manifold():
    cz = (PLZ0 + PLZ1) / 2
    prof = _round_poly([(PLX0, PLZ0), (PLX1, PLZ0), (PLX1, PLZ1), (PLX0, PLZ1)], 0.022, 5)
    st = [(PLY0 + 0.008, (0.80, 0.80)), (PLY0 + 0.020, 0.97), (PLY0 + 0.030, 1.0), (PLY1 - 0.026, 1.0),
          (PLY1 - 0.012, 0.95), (PLY1 - 0.002, (0.78, 0.82))]
    parts = [_prism("plenum", prof, "Y", st, "plastic_black")]
    u, s, ln = _tb_axis()
    parts.append(_lathe_at("tb_neck", [(0.001, -0.030), (TB["body_r"] - 0.004, -0.030), (TB["body_r"], -0.004),
                                       (TB["body_r"], 0.0), (0.001, 0.0)], TB_F, u, "plastic_black", 32))
    for yy in (PLY0 + 0.08, (PLY0 + PLY1) / 2, PLY1 - 0.07):
        parts.append(box("seam", (PLX0 + 0.002, yy, cz), (0.006, 0.006, PLZ1 - PLZ0 - 0.03), "plastic_black", 0.002))
    parts.append(box("seam_h", ((PLX0 + PLX1) / 2, (PLY0 + PLY1) / 2, cz), (PLX1 - PLX0 + 0.004, PLY1 - PLY0 - 0.05, 0.005),
                     "plastic_black", 0.0015))
    for yc in CYL_Y:
        parts.append(_pipe("runner", _runner_path(yc), RUN_R, "plastic_black", 16, 6))
        parts.append(_boss("inj_boss", _inj_tip(yc), _inj_dir(yc), 0.010, 0.008, 0.004, "plastic_black"))
    fy0, fy1 = CYL_Y[0] - 0.030, min(CYL_Y[3] + 0.030, PLY1)
    parts.append(box("head_flange", (IN_FLANGE_X - 0.005, (fy0 + fy1) / 2, IN_Z + 0.002), (0.010, fy1 - fy0, 0.052),
                     "plastic_black", 0.003))
    for yy, dz in IN_STUDS:
        parts.append(cyl("nut", (IN_FLANGE_X - 0.013, yy, IN_Z + dz), 0.0055, 0.006, "steel", 6, axis="X"))
    mb = INTF["map_sensor_boss"]
    parts.append(cyl("map_boss", (mb[0], mb[1], mb[2] - 0.006), 0.011, 0.012, "plastic_black", 20, axis="Z"))
    pn = INTF["pcv_plenum_nipple"]
    parts.append(cyl("pcv_boss", (pn[0], pn[1], pn[2] - 0.006), 0.009, 0.012, "plastic_black", 16, axis="Z"))
    parts.append(_nipple("pcv_nip", (pn[0], pn[1], pn[2] - 0.002), (0, 0, 1), 0.0065, 0.018))
    bn = INTF["booster_vacuum_nipple"]
    parts.append(box("vac_boss", (bn[0], PLY0 + 0.012, bn[2] - 0.006), (0.016, 0.024, 0.014), "plastic_black", 0.003))
    parts.append(_nipple("vac_nip", (bn[0], PLY0 + 0.006, bn[2]), (0, -1, 0), 0.0065, 0.018))
    pc = Vector(PCSV["center"])
    parts.append(_nipple("purge_nip", (PLX0 + 0.004, pc.y + 0.045, pc.z - 0.01), (-1, 0, 0), 0.0055, 0.016))
    for yy in (CYL_Y[0] - 0.01, (CYL_Y[1] + CYL_Y[2]) / 2):
        parts.append(box("stay", ((PLX1 + IN_X) / 2, yy, PLZ0 + 0.035), (IN_X - PLX1, 0.014, 0.006), "steel", 0.001))
        parts.append(cyl("stay_bolt", (IN_X - 0.006, yy, PLZ0 + 0.035), 0.006, 0.008, "steel", 6, axis="X"))
    return parts


def _pcv_hoses():
    pv = INTF["pcv_valve_port"]
    pp, pd = Vector(pv["point"]), Vector(pv["dir"]).normalized()
    pn = Vector(INTF["pcv_plenum_nipple"])
    y_out = INTF["intake_ports"]["y"][0] - RUN_HW - 0.012
    pcv = [pp + pd * 0.004, pp + pd * 0.022 + Vector((0, 0, -0.004)), Vector((RAIL_X - 0.03, y_out, pp.z - 0.035)),
           Vector((pn.x + 0.008, pn.y, pn.z + 0.06)), pn + Vector((0, 0, 0.014))]
    vr = [Vector(p) for p in INTF["booster_vacuum_route"]]
    vac = [vr[0] + Vector((0, -0.006, 0))] + vr[1:]
    bp_y = 0.760
    bp = Vector((INTF["crank_axis"]["x"] + 0.104, bp_y, 0.740))
    bn = Vector((AB_HI[0] + 0.016, AB_HI[1] - 0.045, AB_LID - 0.09))
    breather = [bp, bp + Vector((0.025, -0.004, -0.004)), Vector((bp.x + 0.035, 0.70, bp.z - 0.012)),
                Vector((bn.x + 0.03, bn.y + 0.01, bn.z + 0.005)), bn]
    return [
        _pipe("pcv", pcv, 0.0075, "hose", 12),
        _clamp("pcv_clamp", pn + Vector((0, 0, 0.006)), (0, 0, 1), 0.0075, 0.006),
        _clamp("pcv_clamp", pp + pd * 0.008, pd, 0.0075, 0.006),
        _pipe("breather", breather, 0.009, "hose", 12),
        _clamp("breather_clamp", bn + Vector((0.004, 0, 0)), (1, 0, 0), 0.009, 0.006),
        _clamp("breather_clamp", bp + Vector((0.006, 0, 0)), (1, 0, 0), 0.009, 0.006),
        _pipe("booster_vacuum", vac, 0.0075, "hose", 12),
        _clamp("vac_clamp", vac[0] + Vector((0, -0.006, 0)), (0, -1, 0), 0.0075, 0.006),
    ]


def _exhaust_manifold():
    (x0, y0, z0), (x1, y1, z1) = EM_LO, EM_HI
    fy0, fy1 = CYL_Y[0] - 0.036, CYL_Y[3] + 0.036
    parts = [box("flange", (EX_FLANGE_X + 0.006, (fy0 + fy1) / 2, EX_Z), (0.012, fy1 - fy0, 0.056), "iron", 0.003)]
    for cy in CYL_Y:
        for s in (-1, 1):
            parts.append(cyl("nut", (EX_FLANGE_X + 0.016, cy + s * 0.030, EX_Z + s * 0.016), 0.0058, 0.008, "steel", 6, axis="X"))
    top = CAT_IN - CAT_AX * 0.068
    for yc in CYL_Y:
        k = yc - CAT_IN.y
        path = [(EX_FLANGE_X + 0.008, yc, EX_Z), (EX_X + 0.026, yc - k * 0.05, EX_Z + 0.002),
                (EX_X + 0.042, yc - k * 0.45, EX_Z - 0.006), (top.x + 0.012, CAT_IN.y + k * 0.22, top.z - 0.012)]
        parts.append(_pipe("runner", path, 0.0165, "exhaust_steel", 14, 6))
    parts.append(_lathe_at("collector", [(0.001, 0.0), (CAT_R + 0.002, 0.0), (CAT_R - 0.004, -0.016), (0.044, -0.042),
                                         (0.027, -0.066), (0.012, -0.075), (0.001, -0.077)], CAT_IN, CAT_AX, "exhaust_steel", 40))
    parts.append(_lathe_at("flange_out", [(0.001, 0), (CAT_R + 0.008, 0), (CAT_R + 0.008, -0.008), (0.001, -0.008)],
                           CAT_IN, CAT_AX, "iron", 40))
    ob = INTF["o2_upstream_boss"]
    parts.append(_boss("o2_boss", ob["point"], ob["dir"], 0.012, 0.012, 0.016))
    oy = ob["point"][1]
    shield = [(EX_FLANGE_X + 0.014, z1), (x1 - 0.035, z1), (x1 - 0.008, z1 - 0.012), (x1, z1 - 0.04), (x1, z0 + 0.05),
              (x1 - 0.008, z0 + 0.03)]
    for ya, yb in ((y0, oy - 0.018), (oy + 0.018, y1)):
        parts.append(_sheet("heat_shield", shield, "Y", ya, yb, -0.0025, "aluminium"))
        for yy in (ya + 0.025, yb - 0.025):
            bead = [Vector((p[0], yy, p[1])) for p in shield[:4]]
            parts.append(tube("shield_bead", curve(bead, 6), 0.004, "aluminium", 10))
    for yy in (y0 + 0.02, y1 - 0.02):
        parts.append(cyl("shield_bolt", (EX_FLANGE_X + 0.026, yy, z1 + 0.002), 0.006, 0.008, "steel", 6, axis="Z"))
    return parts


def _catalytic_converter():
    r = CAT_R
    L = CAT_LEN
    prof = [(0.001, 0.0), (r - 0.012, 0.0), (r - 0.012, 0.006), (r - 0.006, 0.022), (r, 0.034), (r, L - 0.040),
            (r - 0.008, L - 0.024), (0.032, L - 0.010), (0.028, L - 0.004), (0.050, L - 0.004), (0.050, L), (0.001, L)]
    parts = [_lathe_at("can", prof, CAT_IN, CAT_AX, "exhaust_steel", 48)]
    for sv in (0.060, 0.085, 0.110):
        parts.append(_lathe_at("bead", [(r - 0.001, 0), (r + 0.0028, 0.002), (r + 0.0028, 0.006), (r - 0.001, 0.008)],
                               CAT_IN + CAT_AX * sv, CAT_AX, "exhaust_steel", 48))
    n = Vector((-CAT_AX.z, 0, CAT_AX.x))
    if n.x < 0:
        n = -n
    side = Vector((0, 1, 0))
    arc = [math.pi * (-0.42 + 0.84 * k / 16) for k in range(17)]
    bm = bmesh.new()
    rings = []
    for s0 in (0.045, L - 0.045):
        c0 = CAT_IN + CAT_AX * s0
        dirs = [n * math.cos(a) + side * math.sin(a) for a in arc]
        rings.append(([bm.verts.new(c0 + v * (r + 0.009)) for v in dirs], [bm.verts.new(c0 + v * (r + 0.006)) for v in dirs]))
    (o0, i0), (o1, i1) = rings
    m = len(o0)
    for k in range(m - 1):
        bm.faces.new((o0[k], o0[k + 1], o1[k + 1], o1[k]))
        bm.faces.new((i0[k + 1], i0[k], i1[k], i1[k + 1]))
    for o, i in ((o0, i0), (o1, i1)):
        for k in range(m - 1):
            bm.faces.new((o[k + 1], o[k], i[k], i[k + 1]))
    bm.faces.new((o0[0], o1[0], i1[0], i0[0]))
    bm.faces.new((o1[-1], o0[-1], i0[-1], i1[-1]))
    parts.append(_to_obj("shield", bm, "aluminium"))
    for a in range(3):
        ang = math.pi / 2 + a * 2 * math.pi / 3
        side2 = n.cross(CAT_AX)
        p = CAT_OUT - CAT_AX * 0.004 + (n * math.cos(ang) + side2 * math.sin(ang)) * 0.043
        parts.append(_lathe_at("bolt", [(0.001, 0), (0.005, 0), (0.005, 0.03), (0.001, 0.03)], p - CAT_AX * 0.01, CAT_AX, "steel", 6))
    return parts


def _flex_split():
    p0, p1 = FRONT_PIPE[-2], FRONT_PIPE[-1]
    return p0.lerp(p1, 0.12), p0.lerp(p1, 0.62)


def _front_pipe():
    fa, fb = _flex_split()
    parts = [_lathe_at("flange", [(0.001, 0), (0.050, 0), (0.050, 0.008), (0.001, 0.008)], CAT_OUT, CAT_AX, "iron", 40)]
    head = [CAT_OUT + CAT_AX * 0.006, CAT_OUT + CAT_AX * 0.022]
    path_a = head + FRONT_PIPE[1:-1] + [fa]
    parts.append(_pipe("pipe_a", path_a, PIPE_R, "exhaust_steel", 16, 8))
    n = 36
    path = [fa.lerp(fb, k / n) for k in range(n + 1)]
    radii = [PIPE_R + 0.0075 if k % 2 == 0 else PIPE_R + 0.0045 for k in range(n + 1)]
    radii[0] = radii[-1] = PIPE_R + 0.0035
    parts.append(tube("bellows", path, radii, "steel", 20))
    d = (fb - fa).normalized()
    for p in (fa - d * 0.014, fb):
        parts.append(_lathe_at("ferrule", [(0.001, 0), (PIPE_R + 0.0055, 0), (PIPE_R + 0.0055, 0.014), (0.001, 0.014)], p, d,
                               "exhaust_steel", 24))
    parts.append(_pipe("pipe_b", [fb, FRONT_END], PIPE_R, "exhaust_steel", 16, 2))
    parts += _flange2("flange_b", FRONT_END.x, FRONT_END.y, FRONT_END.z, -0.007, "iron", -1.0)
    ob = INTF["o2_downstream_boss"]
    parts.append(_boss("o2_boss", ob["point"], ob["dir"], 0.011, 0.012, 0.014))
    parts += _hanger("hanger", FRONT_END.x - 0.05, FRONT_END.y, FRONT_END.z, FRONT_END.z + 0.05, -1.0)
    return parts


def _center_pipe():
    parts = []
    parts += _flange2("flange_a", FRONT_END.x, FRONT_END.y, FRONT_END.z, 0.007, "iron", 1.0)
    parts.append(_pipe("pipe", [FRONT_END, FRONT_END + Vector((0.06, -0.004, -0.008)),
                                Vector((FRONT_END.x + 0.13, TUNNEL_Y + 0.005, PIPE_Z + 0.002)),
                                Vector((RES_X0 - 0.02, TUNNEL_Y, PIPE_Z))], PIPE_R, "exhaust_steel", 16, 6))
    parts.append(_pipe("pipe2", [(RES_X1 + 0.02, TUNNEL_Y, PIPE_Z), (CENTER_END_X, TUNNEL_Y, PIPE_Z)], PIPE_R, "exhaust_steel", 16, 2))
    prof = _superellipse(0.066, 0.042, TUNNEL_Y, PIPE_Z + 0.008, 2.4, 36)
    rx0, rx1 = RES_X0, RES_X1
    parts.append(_prism("resonator", prof, "X",
                        [(rx0 - 0.03, (0.36, 0.5), (0, -0.008)), (rx0 - 0.012, 0.9), (rx0, 1.0), (rx0 + 0.006, 1.0),
                         (rx0 + 0.009, 0.975), (rx1 - 0.009, 0.975), (rx1 - 0.006, 1.0), (rx1, 1.0), (rx1 + 0.012, 0.9),
                         (rx1 + 0.03, (0.36, 0.5), (0, -0.008))], "exhaust_steel"))
    parts += _flange2("flange_b", CENTER_END_X, TUNNEL_Y, PIPE_Z, -0.007, "iron", -1.0)
    parts += _hanger("hanger", RES_X1 + 0.09, TUNNEL_Y, PIPE_Z, PIPE_Z + 0.045, 1.0)
    return parts


def _rear_path():
    return [(CENTER_END_X, TUNNEL_Y, PIPE_Z), (CENTER_END_X + 0.15, TUNNEL_Y, PIPE_Z), (TANK_X1 - 0.06, TUNNEL_Y, PIPE_Z),
            (TANK_X1 + 0.06, TUNNEL_Y - 0.06, PIPE_Z + 0.002), (REAR_X - 0.17, MUF_Y + 0.05, PIPE_Z + 0.006),
            (REAR_X - 0.02, MUF_Y + 0.012, PIPE_Z + 0.012), (MUF_X0 - 0.06, MUF_Y + 0.004, MUF_Z - 0.03),
            (MUF_X0 + 0.01, MUF_Y, MUF_Z - 0.025)]


def _muffler():
    parts = []
    parts += _flange2("flange", CENTER_END_X, TUNNEL_Y, PIPE_Z, 0.007, "iron", 1.0)
    parts.append(_pipe("rear_pipe", _rear_path(), PIPE_R, "exhaust_steel", 16, 8))
    prof = _superellipse(MUF_A, MUF_B, MUF_Y, MUF_Z, 2.6, 40)
    x0, x1 = MUF_X0, MUF_X1
    st = [(x0, 0.93), (x0 + 0.005, 0.985), (x0 + 0.010, 1.0), (x0 + 0.016, 1.0), (x0 + 0.019, 0.975),
          (x1 - 0.019, 0.975), (x1 - 0.016, 1.0), (x1 - 0.010, 1.0), (x1 - 0.005, 0.985), (x1, 0.93)]
    parts.append(_prism("can", prof, "X", st, "exhaust_steel"))
    for xx in (x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3):
        parts.append(_prism("bead", _superellipse(MUF_A - 0.0015, MUF_B - 0.0012, MUF_Y, MUF_Z, 2.6, 40), "X",
                            [(xx - 0.004, 0.99), (xx, 1.005), (xx + 0.004, 0.99)], "exhaust_steel"))
    tail = [(x1 - 0.01, MUF_Y + 0.015, MUF_Z - 0.035), (x1 + 0.03, MUF_Y + 0.02, MUF_Z - 0.045),
            (x1 + 0.065, MUF_Y + 0.025, MUF_Z - 0.058)]
    parts.append(_pipe("tail", tail, 0.019, "exhaust_steel", 16, 8))
    td = (Vector(tail[-1]) - Vector(tail[-2])).normalized()
    parts.append(_lathe_at("tip", [(0.019, 0.0), (0.023, 0.0), (0.023, 0.022), (0.021, 0.024), (0.019, 0.024)],
                           Vector(tail[-1]) - td * 0.004, td, "steel", 32))
    for xx in (x0 + 0.05, x1 - 0.05):
        parts += _hanger("hanger", xx, MUF_Y, MUF_Z + MUF_B - 0.005, MUF_Z + MUF_B + 0.045, 1.0)
    return parts


def _tank_profile():
    pts = [(TANK_Y0, TANK_Z0), (CH_Y0 - 0.02, TANK_Z0), (CH_Y0, TANK_Z0 + 0.02), (CH_Y0 + 0.006, CH_Z),
           (CH_Y1 - 0.006, CH_Z), (CH_Y1, TANK_Z0 + 0.02), (CH_Y1 + 0.02, TANK_Z0), (TANK_Y1, TANK_Z0),
           (TANK_Y1, TANK_Z1 - 0.02), (TANK_Y1 - 0.03, TANK_Z1), (TANK_Y0 + 0.03, TANK_Z1), (TANK_Y0, TANK_Z1 - 0.02)]
    return _round_poly(pts, 0.016, 4)


def _tank_mat():
    m = mat("fuel_tank_hdpe", (0.06, 0.06, 0.065), 0.0, 0.55)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
    return m


def _tank():
    st = [(TANK_X0, 0.90), (TANK_X0 + 0.006, 0.96), (TANK_X0 + 0.016, 0.99), (TANK_X0 + 0.03, 1.0),
          (TANK_X1 - 0.03, 1.0), (TANK_X1 - 0.016, 0.99), (TANK_X1 - 0.006, 0.96), (TANK_X1, 0.90)]
    parts = [_prism("shell", _tank_profile(), "X", st, _tank_mat())]
    for xx in (TANK_X0 + 0.06, TANK_X0 + 0.12):
        parts.append(box("rib", (xx, (TANK_Y0 + CH_Y0) / 2, TANK_Z1 + 0.002), (0.012, CH_Y0 - TANK_Y0 - 0.06, 0.006), _tank_mat(), 0.002))
    parts.append(box("rib", ((TANK_X0 + TANK_X1) / 2, TANK_Y0 + 0.15, TANK_Z1 + 0.002), (0.30, 0.012, 0.006), _tank_mat(), 0.002))
    for yy in (TANK_Y0 + 0.09, TANK_Y1 - 0.09):
        strap = [(TANK_X0 - 0.035, TANK_Z1 + 0.01), (TANK_X0 - 0.012, TANK_Z1 - 0.01), (TANK_X0 - 0.008, TANK_Z0 + 0.02),
                 (TANK_X0 + 0.01, TANK_Z0 - 0.002), (TANK_X1 - 0.01, TANK_Z0 - 0.002), (TANK_X1 + 0.008, TANK_Z0 + 0.02),
                 (TANK_X1 + 0.012, TANK_Z1 - 0.01), (TANK_X1 + 0.035, TANK_Z1 + 0.01)]
        parts.append(_sheet("strap", strap, "Y", yy - 0.016, yy + 0.016, -0.003, "paint_black"))
        for xx in (TANK_X0 - 0.03, TANK_X1 + 0.03):
            parts.append(cyl("strap_bolt", (xx, yy, TANK_Z1 + 0.012), 0.008, 0.01, "steel", 6, axis="Z"))
    shield = [(CH_Y0 + 0.008, TANK_Z0 + 0.004), (CH_Y0 + 0.012, CH_Z - 0.012), (CH_Y0 + 0.02, CH_Z - 0.006),
              (CH_Y1 - 0.02, CH_Z - 0.006), (CH_Y1 - 0.012, CH_Z - 0.012), (CH_Y1 - 0.008, TANK_Z0 + 0.004)]
    parts.append(_sheet("heat_shield", shield, "X", TANK_X0 - 0.01, TANK_X1 + 0.01, -0.002, "aluminium"))
    rx, ry = ROLLOVER
    parts.append(_lathe_at("rollover", [(0.001, 0), (0.018, 0), (0.018, 0.016), (0.012, 0.02), (0.012, 0.026), (0.001, 0.026)],
                           (rx, ry, TANK_Z1), (0, 0, 1), "plastic_black", 24))
    parts.append(_nipple("rollover_nip", (rx - 0.008, ry, TANK_Z1 + 0.02), (-1, 0, 0), 0.0045, 0.026))
    fx, fy = FILL_IN
    parts.append(_lathe_at("filler_spigot", [(0.020, 0), (0.026, 0), (0.026, 0.03), (0.020, 0.03)], (fx, fy, TANK_Z1 - 0.004),
                           (0, 0, 1), "plastic_black", 32))
    parts.append(_nipple("vent_spigot", (fx - 0.045, fy + 0.02, TANK_Z1 - 0.002), (0, 0, 1), 0.006, 0.025))
    return parts


def _pump_module():
    px, py = PUMP_XY
    top = TANK_Z1
    return [
        _lathe_at("flange", [(0.001, 0), (0.068, 0), (0.068, 0.006), (0.056, 0.008), (0.054, 0.024), (0.040, 0.034),
                             (0.001, 0.036)], (px, py, top), (0, 0, 1), "plastic_black", 48),
        _lathe_at("lock_ring", [(0.060, 0), (0.074, 0), (0.074, 0.008), (0.060, 0.008)], (px, py, top + 0.004), (0, 0, 1), "steel", 48),
        _lathe_at("reservoir", [(0.040, 0), (0.044, 0), (0.046, 0.004), (0.046, 0.094), (0.040, 0.094), (0.040, 0.090),
                                (0.042, 0.090), (0.042, 0.004)], (px, py, TANK_Z0 + 0.008), (0, 0, 1), "plastic_white", 40),
        _lathe_at("reservoir_floor", [(0.001, 0), (0.042, 0), (0.042, 0.004), (0.001, 0.004)], (px, py, TANK_Z0 + 0.008), (0, 0, 1),
                  "plastic_white", 40),
        cyl("pump_motor", (px, py, TANK_Z0 + 0.055), 0.014, 0.07, "steel", 20, axis="Z"),
        _lathe_at("strainer", [(0.001, 0), (0.030, 0), (0.030, 0.004), (0.001, 0.004)], (px, py, TANK_Z0 + 0.004), (0, 0, 1),
                  "filter_paper", 24),
        tube("guide", [Vector((px - 0.032, py, top)), Vector((px - 0.032, py, TANK_Z0 + 0.10))], 0.0035, "steel", 8),
        tube("guide", [Vector((px + 0.032, py, top)), Vector((px + 0.032, py, TANK_Z0 + 0.10))], 0.0035, "steel", 8),
        tube("float_arm", [Vector((px, py + 0.046, TANK_Z0 + 0.07)), Vector((px - 0.03, py + 0.11, TANK_Z0 + 0.05))], 0.0015, "steel", 6),
        box("float", (px - 0.035, py + 0.12, TANK_Z0 + 0.045), (0.03, 0.012, 0.018), "plastic_white", 0.003),
        box("sender", (px + 0.002, py + 0.049, TANK_Z0 + 0.06), (0.03, 0.006, 0.04), "plastic_black", 0.002),
        box("connector", (px + 0.03, py + 0.02, top + 0.038), (0.026, 0.018, 0.02), "plastic_grey", 0.003),
        _nipple("outlet", (px - 0.02, py - 0.035, top + 0.026), (-1, 0, 0), 0.0055, 0.034, "plastic_black"),
        cyl("outlet_riser", (px - 0.02, py - 0.035, top + 0.018), 0.007, 0.02, "plastic_black", 12, axis="Z"),
    ]


def _fuel_filter():
    px, py = PUMP_XY
    z = TANK_Z0 + 0.020
    return [
        _lathe_at("cartridge", [(0.019, 0), (0.0385, 0), (0.0385, 0.066), (0.019, 0.066)], (px, py, z), (0, 0, 1),
                  "filter_paper", 36),
        _lathe_at("cap_lo", [(0.016, 0), (0.0395, 0), (0.0395, 0.004), (0.016, 0.004)], (px, py, z - 0.002), (0, 0, 1),
                  "plastic_grey", 36),
        _lathe_at("cap_hi", [(0.016, 0), (0.0395, 0), (0.0395, 0.004), (0.016, 0.004)], (px, py, z + 0.064), (0, 0, 1),
                  "plastic_grey", 36),
    ]


def _door_frame():
    import numpy as np
    from parts import body_v2
    fx, fz, fr = body_v2.FUEL_DOOR
    s = body_v2.side_points([(fx, fz)], True)[0]
    n = body_v2.normal(np.array([s]))[0]
    n = Vector(n).normalized()
    if n.y > 0:
        n = -n
    return Vector(s), n, fr


def _filler_path(s, n):
    fx, fz = s.x, s.z
    p0 = s - n * 0.045
    pts = [p0, p0 - n * 0.04 + Vector((-0.01, 0, -0.01)), Vector((fx - 0.12, max(s.y + 0.09, 0.10), fz - 0.07)),
           Vector((REAR_X - 0.135, 0.11, fz - 0.13)), Vector((REAR_X - 0.265, 0.14, fz - 0.22)),
           Vector((TANK_X1 - 0.03, 0.24, 0.42)), Vector((FILL_IN[0] - 0.01, 0.36, 0.37)),
           Vector((FILL_IN[0], FILL_IN[1] - 0.03, TANK_Z1 + 0.035)), Vector((FILL_IN[0], FILL_IN[1], TANK_Z1 + 0.024))]
    return pts


def _filler_neck():
    s, n, fr = _door_frame()
    pocket = [(fr - 0.022, 0.0), (fr - 0.014, 0.0), (fr - 0.014, -0.004), (fr - 0.026, -0.008), (fr - 0.030, -0.034),
              (0.032, -0.036), (0.032, -0.030), (fr - 0.034, -0.030), (fr - 0.030, -0.006)]
    parts = [
        _lathe_at("pocket", pocket, s, n, "plastic_black", 40),
        _lathe_at("cap", [(0.001, 0.0), (0.028, 0.0), (0.030, 0.004), (0.030, 0.014), (0.024, 0.018), (0.001, 0.018)],
                  s - n * 0.036, n, "plastic_black", 32),
        _lathe_at("neck_head", [(0.024, 0.0), (0.031, 0.0), (0.031, 0.03), (0.024, 0.045)], s - n * 0.034, -n, "exhaust_steel", 32),
    ]
    grip_c = s - n * 0.016
    parts.append(box("grip", tuple(grip_c), (0.044, 0.010, 0.010), "plastic_black", 0.003))
    path = _filler_path(s, n)
    parts.append(_pipe("neck", path, 0.024, "exhaust_steel", 18, 10))
    parts.append(_lathe_at("grommet", [(0.024, 0), (0.034, 0), (0.034, 0.012), (0.024, 0.012)], (FILL_IN[0], FILL_IN[1], TANK_Z1 + 0.024),
                           (0, 0, 1), "rubber", 32))
    off = Vector((-0.034, 0.008, 0.012))
    vent = [p + off for p in path[1:-2]] + [Vector((FILL_IN[0] - 0.045, FILL_IN[1] + 0.02, TANK_Z1 + 0.04)),
                                            Vector((FILL_IN[0] - 0.045, FILL_IN[1] + 0.02, TANK_Z1 + 0.018))]
    parts.append(tube("vent", curve(vent, 8), 0.006, "hose", 10))
    for i in (2, 4, 6):
        d = path[i + 1] - path[i - 1]
        parts.append(_clamp("clamp", path[i] - d.normalized() * 0.005, d, 0.0245, 0.01, 0.003, 24, "paint_black"))
    parts.append(box("bracket", tuple(path[3] + Vector((0, 0.03, 0.02))), (0.03, 0.03, 0.004), "paint_black", 0.001))
    return parts


def _evap_canister():
    prof = _round_poly([(CAN_Y0, CAN_Z0), (CAN_Y1, CAN_Z0), (CAN_Y1, CAN_Z1), (CAN_Y0, CAN_Z1)], 0.025, 5)
    zc = (CAN_Z0 + CAN_Z1) / 2
    parts = [
        _prism("body", prof, "X", [(CAN_X0, 0.9), (CAN_X0 + 0.008, 1.0), (CAN_X1 - 0.03, 1.0), (CAN_X1 - 0.028, 1.03),
                                   (CAN_X1 - 0.02, 1.03), (CAN_X1 - 0.018, 1.0), (CAN_X1 - 0.008, 1.0), (CAN_X1, 0.9)], "plastic_black"),
        box("seam", ((CAN_X0 + CAN_X1) / 2, (CAN_Y0 + CAN_Y1) / 2, CAN_Z1 + 0.002), (CAN_X1 - CAN_X0 - 0.03, 0.004, 0.004), "plastic_black", 0.001),
    ]
    for xx in (CAN_X0 + 0.04, CAN_X1 - 0.05):
        parts.append(box("strap", (xx, (CAN_Y0 + CAN_Y1) / 2, CAN_Z1 + 0.003), (0.03, CAN_Y1 - CAN_Y0 + 0.02, 0.004), "paint_black", 0.001))
        for yy in (CAN_Y0 - 0.012, CAN_Y1 + 0.012):
            parts.append(box("strap_leg", (xx, yy, (CAN_Z0 + CAN_Z1) / 2 - 0.003), (0.03, 0.004, CAN_Z1 - CAN_Z0 + 0.006),
                             "paint_black", 0.001))
            parts.append(box("strap_foot", (xx, yy + (0.01 if yy > CAN_C.y else -0.01), CAN_Z0 - 0.003), (0.03, 0.024, 0.004),
                             "paint_black", 0.001))
    parts += [
        _lathe_at("ccv", [(0.001, 0), (0.016, 0), (0.016, 0.040), (0.012, 0.045), (0.001, 0.045)],
                  (CAN_X1, CAN_C.y - 0.03, zc), (1, 0, 0), "plastic_black", 24),
        box("ccv_conn", (CAN_X1 + 0.025, CAN_C.y - 0.03, zc + 0.022), (0.018, 0.014, 0.012), "plastic_grey", 0.002),
        _nipple("ccv_vent", (CAN_X1 + 0.045, CAN_C.y - 0.03, zc), (1, 0, 0), 0.005, 0.016),
        _nipple("port_purge", (CAN_X0 + 0.002, CAN_C.y - 0.02, zc + 0.012), (-1, 0, 0), 0.0055, 0.024),
        _nipple("port_tank", (CAN_X1 - 0.002, CAN_C.y + 0.03, zc + 0.01), (1, 0, 0), 0.0055, 0.024),
    ]
    return parts


def _riser(dy):
    up = INTF["coil_top_z"] + 0.025
    y = RISE_Y + dy
    return [(FW_X + 0.12, LINE_Y + dy + 0.02, LINE_Z + 0.006), (FW_X + 0.035, LINE_Y + dy + 0.03, 0.27),
            (FW_X - 0.010, LINE_Y + dy + 0.06, 0.37), (FW_X - 0.012, y, 0.47), (FW_X - 0.012, y, 0.70), (FW_X - 0.022, y, up - 0.012), (FW_X - 0.06, y, up),
            (0.76, y, up), (0.67, y - 0.01, up)]


def _feed_path():
    px, py = PUMP_XY
    return [(px - 0.054, py - 0.035, TANK_Z1 + 0.026), (TANK_X0 + 0.10, py - 0.035, TANK_Z1 + 0.026),
            (TANK_X0 - 0.012, py - 0.04, TANK_Z1 + 0.012), (TANK_X0 - 0.022, py - 0.04, TANK_Z0 + 0.02),
            (TANK_X0 - 0.06, LINE_Y - 0.02, LINE_Z), (TANK_X0 - 0.14, LINE_Y, LINE_Z), (1.30, LINE_Y, LINE_Z)] + _riser(0.0) + [
            (0.60, 1.10, 0.785), (RAIL_X + 0.003, RAIL_Y1 - 0.012, RAIL_Z + 0.075), (RAIL_X, RAIL_Y1 - 0.015, RAIL_Z + 0.048)]


def _vapor_path():
    pc = Vector(PCSV["center"])
    dy = 0.03
    return [(CAN_X0 - 0.024, CAN_C.y - 0.02, (CAN_Z0 + CAN_Z1) / 2 + 0.012), (TANK_X0 + 0.04, CAN_C.y - 0.04, CAN_Z0 + 0.02),
            (TANK_X0 - 0.014, PUMP_XY[1] - 0.005, TANK_Z1 + 0.01), (TANK_X0 - 0.024, PUMP_XY[1] - 0.005, TANK_Z0 + 0.02),
            (TANK_X0 - 0.07, LINE_Y + dy - 0.02, LINE_Z), (TANK_X0 - 0.14, LINE_Y + dy, LINE_Z), (1.30, LINE_Y + dy, LINE_Z)] + \
        _riser(dy) + [(0.58, 1.17, 0.76), (0.50, 1.10, 0.71), (0.465, 1.02, 0.665), (pc.x - 0.012, 0.90, PLZ1 + 0.045),
                      (pc.x - 0.004, pc.y + 0.03, PLZ1 + 0.03), (pc.x, pc.y, PLZ1 + 0.016)]


def _lines():
    pc = Vector(PCSV["center"])
    feed = _feed_path()
    vap = _vapor_path()
    parts = [
        tube("feed", curve(feed, 8), 0.004, "steel", 8),
        tube("vapor", curve(vap, 8), 0.0045, "steel", 8),
        _lathe_at("qc_pump", [(0.001, 0), (0.008, 0), (0.008, 0.022), (0.006, 0.024), (0.001, 0.024)],
                  feed[0], (1, 0, 0), "plastic_grey", 16),
        _lathe_at("qc_rail", [(0.001, 0), (0.008, 0), (0.008, 0.022), (0.006, 0.024), (0.001, 0.024)],
                  feed[-1], Vector(feed[-2]) - Vector(feed[-1]), "plastic_grey", 16),
        _lathe_at("qc_pcsv", [(0.001, 0), (0.007, 0), (0.007, 0.018), (0.005, 0.02), (0.001, 0.02)],
                  vap[-1], Vector(vap[-2]) - Vector(vap[-1]), "plastic_grey", 16),
    ]
    rx, ry = ROLLOVER
    vt = [(rx - 0.034, ry, TANK_Z1 + 0.02), (rx - 0.07, ry, TANK_Z1 + 0.03), (CAN_X1 + 0.06, CAN_C.y + 0.03, CAN_Z0 + 0.04),
          (CAN_X1 + 0.024, CAN_C.y + 0.03, (CAN_Z0 + CAN_Z1) / 2 + 0.01)]
    parts.append(tube("vapor_tank", curve(vt, 8), 0.0055, "hose", 10))
    for xx in (1.35, 1.65, 1.95):
        parts.append(box("clip", (xx, LINE_Y + 0.0175, LINE_Z + 0.008), (0.016, 0.06, 0.010), "plastic_black", 0.002))
    for z in (0.47, 0.58):
        parts.append(box("clip", (FW_X - 0.008, RISE_Y + 0.015, z), (0.008, 0.052, 0.012), "plastic_black", 0.002))
    return parts


def _inj_top(yc):
    return Vector((RAIL_X, yc, RAIL_Z - RAIL_R + 0.002))


def _inj_tip(yc):
    return Vector((IN_FLANGE_X - 0.007, yc, IN_Z + 0.022))


def _inj_dir(yc):
    return (_inj_tip(yc) - _inj_top(yc)).normalized()


def _rail_injectors():
    ln = RAIL_Y1 - RAIL_Y0
    parts = [
        _lathe_at("rail", [(0.001, 0), (RAIL_R - 0.002, 0), (RAIL_R, 0.004), (RAIL_R, ln - 0.004), (RAIL_R - 0.002, ln),
                           (0.001, ln)], (RAIL_X, RAIL_Y0, RAIL_Z), (0, 1, 0), "steel", 24),
        cyl("inlet_riser", (RAIL_X, RAIL_Y1 - 0.015, RAIL_Z + 0.022), 0.0065, 0.028, "steel", 12, axis="Z"),
        _nipple("inlet", (RAIL_X, RAIL_Y1 - 0.015, RAIL_Z + 0.034), (0, 0, 1), 0.0055, 0.016, "steel"),
    ]
    hx = HEAD_FRONT_X
    for yy in ((CYL_Y[0] + CYL_Y[1]) / 2, (CYL_Y[1] + CYL_Y[2]) / 2):
        parts.append(box("bracket", ((RAIL_X + hx - 0.008) / 2, yy, RAIL_Z + 0.006), (hx - 0.008 - RAIL_X, 0.014, 0.004), "steel", 0.001))
        parts.append(box("bracket_up", (hx - 0.0062, yy, RAIL_Z + 0.0), (0.004, 0.014, 0.034), "steel", 0.001))
        parts.append(cyl("bolt", (hx - 0.012, yy, RAIL_Z + 0.002), 0.0055, 0.007, "steel", 6, axis="X"))
    for yc in CYL_Y:
        top, tip = _inj_top(yc), _inj_tip(yc)
        d = _inj_dir(yc)
        ln_i = (tip - top).length
        k = ln_i / 0.035
        inj = [(0.001, 0), (0.0085, 0), (0.0085, 0.004 * k), (0.0075, 0.006 * k), (0.0075, 0.010 * k), (0.0095, 0.012 * k),
               (0.0095, 0.022 * k), (0.007, 0.024 * k), (0.0055, 0.026 * k), (0.0055, 0.032 * k), (0.0045, 0.035 * k),
               (0.001, 0.035 * k)]
        parts.append(_lathe_at("cup", [(0.001, 0), (0.010, 0), (0.010, 0.008), (0.001, 0.008)], top - d * 0.004, d, "steel", 20))
        parts.append(_lathe_at("injector", inj, top + d * 0.002, d, "plastic_black", 20))
        parts.append(_lathe_at("oring", [(0.0055, 0), (0.0072, 0), (0.0072, 0.003), (0.0055, 0.003)], top + d * (ln_i - 0.006), d,
                               "rubber", 16))
        c = top + d * (ln_i * 0.5)
        parts.append(box("plug", (c.x - 0.014, yc, c.z + 0.002), (0.012, 0.014, 0.012), "plastic_grey", 0.002))
    return parts


def _purge_valve():
    x, y, z = PCSV["center"]
    r = PCSV["r"] * 0.62
    z0 = z - 0.024
    return [
        _lathe_at("body", [(0.001, 0), (r - 0.003, 0), (r, 0.005), (r, 0.040), (r - 0.003, 0.046), (0.001, 0.046)],
                  (x, y, z0), (0, 0, 1), "plastic_black", 28),
        _nipple("inlet", (x, y, z0 + 0.044), (0, 0, 1), 0.0045, 0.018),
        _nipple("outlet", (x, y + r - 0.002, z0 + 0.014), (0, 1, 0), 0.0045, 0.018),
        box("connector", (x - r - 0.006, y, z0 + 0.030), (0.014, 0.018, 0.016), "plastic_grey", 0.002),
        box("bracket", ((x + r + PLX0) / 2, y, z0 + 0.022), (PLX0 - x - r, 0.026, 0.004), "steel", 0.001),
        tube("purge_hose", curve([(x, y + r + 0.012, z0 + 0.014), (x, y + r + 0.03, z0 + 0.014),
                                  (PLX0 - 0.02, y + 0.045, z - 0.01), (PLX0 + 0.006, y + 0.045, z - 0.01)], 8),
             0.0055, "hose", 10),
    ]


BUILDERS = {
    "intake.air_filter_box": _air_filter_box,
    "intake.air_filter": _air_filter,
    "intake.air_intake_duct": _air_intake_duct,
    "intake.intake_duct": _intake_duct,
    "intake.throttle_body": _throttle_body,
    "intake.intake_manifold": _intake_manifold,
    "intake.pcv_hoses": _pcv_hoses,
    "fuel.tank": _tank,
    "fuel.pump_module": _pump_module,
    "fuel.filter": _fuel_filter,
    "fuel.filler_neck_cap": _filler_neck,
    "fuel.lines": _lines,
    "fuel.rail_injectors": _rail_injectors,
    "fuel.evap_canister": _evap_canister,
    "fuel.purge_control_valve": _purge_valve,
    "exhaust.manifold": _exhaust_manifold,
    "exhaust.catalytic_converter": _catalytic_converter,
    "exhaust.front_pipe": _front_pipe,
    "exhaust.center_pipe": _center_pipe,
    "exhaust.muffler": _muffler,
}


def build():
    out = []
    for system in ("intake", "fuel", "exhaust"):
        for pid, info in layout.parts(system).items():
            if pid not in BUILDERS:
                continue
            out.append(part(pid, BUILDERS[pid](), info.get("nombre_es")))
    return out
