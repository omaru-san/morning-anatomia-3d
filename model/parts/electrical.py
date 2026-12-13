import importlib
import math
import bmesh
from mathutils import Matrix, Vector
import layout as LY
from lib.geo import box, cyl, lathe, tube, curve, part, mat, shift, _to_obj
from parts import fuses as FU

W = LY.W
K = {}
EXITS = {}

IF = LY.INTERFACES
BAT_LO, BAT_HI = LY.bounds("electrical.battery")
EFB_LO, EFB_HI = LY.bounds("electrical.engine_fuse_box")
ECM_LO, ECM_HI = LY.bounds("electronics.ecm")
GB_LO, GB_HI = LY.bounds("transmission.gearbox")
TP = Vector(IF["battery_terminal_pos"])
TN = Vector(IF["battery_terminal_neg"])
COL_ANG = math.radians(IF["column_tilt_deg"])
WC = Vector(IF["steering_wheel_center"])
ND = Vector((math.cos(COL_ANG), 0, math.sin(COL_ANG)))
UP = Vector((-math.sin(COL_ANG), 0, math.cos(COL_ANG)))
LXV = Vector((0, -1, 0))
V = Vector


def _body_ref():
    try:
        return importlib.import_module("parts.body_v2")
    except Exception:
        return None


def _antenna_spec():
    bv = _body_ref()
    spec = getattr(bv, "ANTENNA", None) if bv else None
    if spec:
        (ax, ay), length, tilt = spec
    else:
        ax, ay, length, tilt = 2.95, W / 2, 0.19, math.radians(31)
    prof = getattr(bv, "PROFILE", None) if bv else None
    pts = sorted((x, z) for x, z in prof if z > 1.38 and 1.0 < x < 3.25) if prof else []
    if len(pts) < 2:
        pts = [(1.5, LY.H - 0.10), (2.4, LY.H), (3.2, LY.H - 0.07)]
    return ax, ay, length, tilt, pts


def _interp(pts, x):
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def _m(name, rgb, metal=0.0, rough=0.5):
    return mat("el_" + name, rgb, metal, rough)


def _materials():
    K.update(
        case=_m("batt_case", (0.07, 0.075, 0.08), 0, 0.6),
        lid=_m("batt_lid", (0.20, 0.205, 0.21), 0, 0.5),
        lead=_m("lead", (0.50, 0.50, 0.52), 0.7, 0.45),
        red=_m("red_cover", (0.72, 0.05, 0.04), 0, 0.45),
        yellow=_m("srs_yellow", (0.95, 0.72, 0.05), 0, 0.45),
        eye=_m("eye_green", (0.10, 0.60, 0.20), 0, 0.2),
        lcd=_m("lcd", (0.01, 0.02, 0.04), 0.2, 0.08),
        seal=_m("seal", (0.16, 0.16, 0.17), 0, 0.8),
        label=_m("label", (0.85, 0.85, 0.80), 0, 0.6),
        braid=_m("braid", (0.66, 0.64, 0.58), 0.8, 0.5),
        relay=_m("relay", (0.13, 0.13, 0.14), 0, 0.5),
        pad=_m("pad", (0.07, 0.07, 0.075), 0, 0.75),
        dial=_m("dial", (0.02, 0.02, 0.025), 0, 0.35),
        gloss=_m("gloss_black", (0.012, 0.012, 0.014), 0.1, 0.12),
        ui=_m("ui_tile", (0.05, 0.16, 0.30), 0.0, 0.3),
        sensor_face=_m("sensor_face", (0.55, 0.56, 0.58), 0.3, 0.4),
        slot=_m("fuse_slot", (0.008, 0.008, 0.01), 0, 0.7),
        deck=_m("fuse_deck", (0.10, 0.10, 0.11), 0, 0.6),
        warn=[_m("w_amber", (1.0, 0.55, 0.05), 0, 0.3), _m("w_red", (0.9, 0.08, 0.05), 0, 0.3),
              _m("w_green", (0.1, 0.8, 0.25), 0, 0.3), _m("w_blue", (0.1, 0.35, 1.0), 0, 0.3)],
    )


def _xf(ps, m):
    for o in ps:
        o.data.transform(m)
    return ps


def _frame(origin, z, x=(1, 0, 0)):
    z = Vector(z).normalized()
    x = Vector(x)
    x = x - z * x.dot(z)
    if x.length < 1e-6:
        x = Vector((0, 0, 1)) - z * z.z
    x.normalize()
    y = z.cross(x)
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = x[i], y[i], z[i], origin[i]
    return m


def _zl(name, prof, material, segs=32):
    o = lathe(name, prof, material, segs)
    o.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return o


def _zc(name, c, r, h, material, verts=24):
    return cyl(name, c, r, h, material, verts=verts, axis="Z")


def _hex(c, r, h, material="steel"):
    return cyl("hex", c, r, h, material, verts=6, axis="Z")


def _rz(o, ang):
    o.data.transform(Matrix.Rotation(ang, 4, "Z"))
    return o


def _prism(name, poly, z0, z1, material):
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in poly]
    hi = [bm.verts.new((x, y, z1)) for x, y in poly]
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    return _to_obj(name, bm, material)


def _plug(l, w, h, material="plastic_black", latch=True):
    ps = [box("plug", (l / 2, 0, 0), (l, w, h), material, min(0.0015, h * 0.2)),
          box("plug_seal", (l + 0.0004, 0, 0), (0.0012, w * 0.75, h * 0.65), K["seal"], 0)]
    if latch:
        ps.append(box("plug_latch", (l * 0.55, 0, h / 2 + 0.0012), (l * 0.45, w * 0.4, 0.0025), material, 0.0006))
    return ps


def _plug_at(loc, d, up, l, w, h, material="plastic_black"):
    m = _frame(loc, up, d)
    ps = _xf(_plug(l, w, h, material), m)
    return ps, m @ Vector((l + 0.002, 0, 0))


def _run(name, pts, r, material, samples=4, segs=8):
    return tube(name, curve(pts, samples), r, material, segs)


def _lead(a, b, r=0.004, material="wire_loom", lift=(0, 0, 0.0), via=None):
    a, b = Vector(a), Vector(b)
    pts = [a]
    if via:
        pts += [Vector(v) for v in via]
    else:
        pts.append((a + b) / 2 + Vector(lift))
    pts.append(b)
    return _run("lead", pts, r, material, 4, 6)


def _lug(c, axis, r=0.009):
    return [cyl("lug", c, r, 0.0025, "copper", 16, axis), cyl("lug_bolt", c, r * 0.6, 0.008, "steel", 6, axis)]


def _battery():
    (x0, y0, z0), (x1, y1, z1) = BAT_LO, BAT_HI
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sx, sy = x1 - x0, y1 - y0
    p = [box("case", (cx, cy, (z0 + z1 - 0.017) / 2), (sx - 0.003, sy - 0.003, z1 - z0 - 0.017), K["case"], 0.006),
         box("lid", (cx, cy, z1 - 0.0085), (sx, sy, 0.017), K["lid"], 0.004)]
    for k in range(4):
        p.append(box("rib", (x0 + 0.03 + (sx - 0.06) * k / 3, y0 + 0.0008, z0 + 0.095), (0.006, 0.004, 0.16), K["case"], 0.001))
        p.append(box("rib", (x1 - 0.0008, y0 + 0.03 + (sy - 0.06) * k / 3, z0 + 0.095), (0.004, 0.006, 0.16), K["case"], 0.001))
        p.append(box("rib", (x0 + 0.0008, y0 + 0.03 + (sy - 0.06) * k / 3, z0 + 0.095), (0.004, 0.006, 0.16), K["case"], 0.001))
    yc = y0 + 0.07
    p.append(box("cap_strip", (cx, yc, z1 + 0.002), (0.135, 0.03, 0.004), K["lid"], 0.0015))
    for k in range(6):
        x = cx - 0.0525 + 0.021 * k
        p.append(_zc("cell_cap", (x, yc, z1 + 0.0065), 0.0085, 0.005, K["lid"], 20))
        p.append(box("cap_slot", (x, yc, z1 + 0.0092), (0.0018, 0.011, 0.001), "plastic_black", 0))
    ex, ey = cx + 0.035, y0 + 0.13
    p.append(_zc("eye_ring", (ex, ey, z1 + 0.001), 0.009, 0.003, "plastic_black", 20))
    p.append(_zc("eye", (ex, ey, z1 + 0.0025), 0.005, 0.001, K["eye"], 16))
    for t in (TP, TN):
        p.append(_zc("post_boss", (t.x, t.y, z1 + 0.002), 0.015, 0.004, K["lid"], 24))
    p.append(box("plus_h", (TP.x + 0.03, TP.y, z1 + 0.0005), (0.012, 0.003, 0.001), K["red"], 0))
    p.append(box("plus_v", (TP.x + 0.03, TP.y, z1 + 0.0005), (0.003, 0.012, 0.001), K["red"], 0))
    p.append(box("minus", (TN.x - 0.03, TN.y, z1 + 0.0005), (0.012, 0.003, 0.001), "plastic_white", 0))
    hy = y0 + 0.012
    p.append(box("holddown", (cx, hy, z1 + 0.0045), (sx + 0.02, 0.018, 0.009), "paint_black", 0.002))
    for x in (x0 - 0.0065, x1 + 0.0065):
        p.append(_zc("jbolt", (x, hy, (z0 + z1 + 0.01) / 2), 0.003, z1 - z0 + 0.008, "steel", 10))
        p.append(_hex((x, hy, z1 + 0.011), 0.0055, 0.005))
    tz = z0 - 0.0065
    p.append(box("tray", (cx, cy, tz), (sx + 0.026, sy + 0.016, 0.013), "paint_black", 0.003))
    for dx in (-1, 1):
        p.append(box("lip", (cx + dx * (sx / 2 + 0.0105), cy, z0 + 0.008), (0.004, sy + 0.016, 0.016), "paint_black", 0.001))
    for dy in (-1, 1):
        p.append(box("lip", (cx, cy + dy * (sy / 2 + 0.0065), z0 + 0.008), (sx + 0.026, 0.003, 0.016), "paint_black", 0.001))
    leg_y = y0 + 0.075
    leg_z = 0.45
    for x in (x0 + 0.03, x1 - 0.03):
        h = tz - 0.0065 - leg_z
        p.append(box("tray_leg", (x, leg_y, leg_z + h / 2), (0.03, 0.008, h), "paint_black", 0.002))
        p.append(box("tray_foot", (x, leg_y + 0.012, leg_z + 0.003), (0.03, 0.03, 0.006), "paint_black", 0.002))
        p.append(_hex((x, leg_y + 0.016, leg_z + 0.008), 0.006, 0.005))
    p.append(box("tray_brace", (cx, leg_y, tz - 0.03), (x1 - x0 - 0.03, 0.006, 0.02), "paint_black", 0.002))
    EXITS["body_ground"] = V((x1 - 0.03, leg_y - 0.004, 0.50))
    return part("electrical.battery", p, "Batería 12 V")


def _terminals():
    p = []
    z = BAT_HI[2] + 0.004
    for t, pos in ((TP, True), (TN, False)):
        x, y = t.x, t.y
        p.append(shift(_zl("post", [(0.0008, 0), (0.0095, 0), (0.0082, 0.018), (0.0008, 0.018)], K["lead"], 20), x, y, z))
        p.append(shift(_zl("clamp", [(0.0092, 0.003), (0.0145, 0.003), (0.0145, 0.014), (0.0092, 0.014)], "zinc", 20), x, y, z))
        d = -1 if pos else 1
        p.append(box("clamp_ear", (x + d * 0.02, y, z + 0.0085), (0.018, 0.014, 0.007), "zinc", 0.002))
        p.append(cyl("pinch", (x, y - 0.017, z + 0.0085), 0.0035, 0.012, "steel", 6, "Y"))
        p.append(_hex((x + d * 0.022, y, z + 0.0135), 0.0055, 0.004))
    p.append(box("pos_cover", (TP.x - 0.006, TP.y, z + 0.019), (0.040, 0.034, 0.022), K["red"], 0.008))
    A = LY.FUSES["battery"]["ams"]
    seat = FU.battery_ams_seat()
    hl, hw, hh = A["holder"]
    p.append(box("ams_holder", (seat.x, seat.y, seat.z - hh / 2), (hl, hw, hh), "plastic_black", 0.001))
    for s in (-1, 1):
        p.append(box("cable_lug", (TP.x + s * 0.008, TP.y - 0.0205, z + 0.012), (0.009, 0.008, 0.006), "copper", 0.001))
    EXITS["batt_fb"] = V((TP.x - 0.008, TP.y - 0.026, z + 0.012))
    EXITS["batt_alt"] = V((TP.x + 0.008, TP.y - 0.026, z + 0.012))
    EXITS["batt_st"] = V((TP.x - 0.03, TP.y, z + 0.0085))
    EXITS["batt_neg"] = V((TN.x + 0.03, TN.y, z + 0.0085))
    return part("electrical.battery_terminals", p, "Bornes de batería (+/-)")


def _ground_straps():
    p = []
    a = EXITS["batt_neg"]
    x1 = BAT_HI[0]
    lug1 = V((x1 + 0.016, 0.335, GB_HI[2] + 0.006))
    p.append(_run("neg_cable", [a, a + V((0.012, 0, 0)), V((x1 + 0.016, a.y, BAT_HI[2] - 0.01)), V((x1 + 0.017, 0.35, 0.70)),
                                lug1 + V((0, 0.004, 0.022)), lug1 + V((0, 0, 0.004))], 0.006, "wire_black"))
    p += _lug(lug1, "Z", 0.010)
    p.append(box("gbx_pad", lug1 - V((0, 0, 0.004)), (0.03, 0.03, 0.004), "cast_aluminium", 0.001))
    g = EXITS["body_ground"]
    p.append(_run("body_strap", [lug1 + V((-0.004, -0.008, 0.002)), lug1 + V((-0.01, -0.03, -0.02)), V((g.x + 0.008, g.y + 0.02, g.z + 0.03)),
                                 g + V((0, 0.006, 0))], 0.0045, K["braid"]))
    p += _lug(g + V((0, 0.0035, 0)), "Y")
    return part("electrical.ground_straps", p, "Cables de masa")


def _pa(r, a):
    return r * math.cos(a), -r * math.sin(a)


def _alternator():
    ab, pa = IF["alternator_body"], IF["pulley_alternator"]
    ax, az = ab["axis_xz"]
    y0, y1 = ab["y"]
    R = ab["r"]
    Ln = y1 - y0
    zp0 = pa["center"][1] - pa["width"] / 2 - y0
    zp1 = zp0 + pa["width"]
    pr = pa["r"]
    p = [
        _zl("rear_cover", [(0.006, 0.0), (R * 0.62, 0.0), (R * 0.85, 0.004), (R * 0.9, 0.012), (R * 0.9, 0.030), (0.006, 0.030)], "plastic_black", 40),
        _zl("rear_frame", [(0.012, 0.028), (R * 0.97, 0.028), (R * 0.97, 0.047), (0.012, 0.047)], "cast_aluminium", 48),
        _zl("stator", [(R * 0.8, 0.047), (R, 0.047), (R, 0.065), (R * 0.8, 0.065)], "iron", 48),
        _zl("front_frame", [(0.012, 0.065), (R * 0.97, 0.065), (R * 0.97, Ln - 0.008), (R * 0.75, Ln), (0.012, Ln)], "cast_aluminium", 48),
        _zl("nose", [(0.008, Ln - 0.002), (0.022, Ln - 0.002), (0.022, zp0 - 0.002), (0.016, zp0), (0.008, zp0)], "cast_aluminium", 32),
        _zl("shaft", [(0.0008, zp0 - 0.002), (0.0085, zp0 - 0.002), (0.0085, zp1 + 0.004), (0.0008, zp1 + 0.004)], "steel", 16),
    ]
    for k in range(12):
        a = 2 * math.pi * k / 12
        p.append(_rz(box("vent_r", (R * 0.97, 0, 0.0375), (0.002, 0.012, 0.013), K["seal"], 0), a))
        p.append(_rz(box("vent_f", (R * 0.97, 0, (0.065 + Ln) / 2 - 0.002), (0.002, 0.012, Ln - 0.083), K["seal"], 0), a + 0.26))
    for k in range(8):
        p.append(_rz(box("ff_slot", (R * 0.6, 0, Ln + 0.0002), (R * 0.4, 0.008, 0.001), K["seal"], 0), k * math.pi / 4 + 0.2))
    prof = [(0.010, zp0), (pr - 0.003, zp0), (pr, zp0 + 0.002)]
    n = 6
    pitch = (zp1 - zp0 - 0.004) / n
    for i in range(n):
        z = zp0 + 0.002 + i * pitch
        prof += [(pr, z), (pr - 0.0025, z + pitch / 2)]
    prof += [(pr, zp1 - 0.002), (pr - 0.002, zp1), (0.010, zp1)]
    p.append(_zl("pulley", prof, "steel", 40))
    p.append(_hex((0, 0, zp1 + 0.003), 0.009, 0.006))
    face_x = IF["block_front_face_x"] - 0.013 - ax
    for a in (math.radians(45), math.radians(-45)):
        ex, ey = _pa(R + 0.006, a)
        th = math.atan2(ey, ex)
        for z in (0.034, Ln - 0.014):
            p.append(_rz(box("ear", (R + 0.004, 0, z), (0.024, 0.016, 0.008), "cast_aluminium", 0.002), th))
        zl = (0.034 + Ln - 0.014) / 2
        p.append(_zc("sleeve", (ex, ey, zl), 0.0068, Ln - 0.040, "steel", 16))
        p.append(_hex((ex, ey, Ln - 0.006), 0.008, 0.006))
        p.append(box("bracket", ((ex + face_x) / 2, ey, zl), (face_x - ex, 0.012, Ln - 0.040), "cast_aluminium", 0.002))
    for a in (2.4, 3.3, 4.2):
        bx, by = _pa(R * 0.86, a)
        p.append(_zc("thru_bolt", (bx, by, 0.052), 0.0022, 0.052, "steel", 8))
    bx = -R * 0.9
    p.append(cyl("bplus_pad", (bx - 0.004, 0, 0.016), 0.008, 0.008, "plastic_black", 16, "X"))
    p.append(cyl("bplus_stud", (bx - 0.012, 0, 0.016), 0.0035, 0.014, "steel", 8, "X"))
    p.append(cyl("bplus_nut", (bx - 0.010, 0, 0.016), 0.0065, 0.005, "zinc", 6, "X"))
    p.append(box("reg_neck", (0, -R * 0.9 - 0.002, 0.016), (0.014, 0.008, 0.012), "plastic_black", 0.001))
    reg, reg_exit = _plug_at((0, -R * 0.9 - 0.005, 0.016), (0, -1, 0), (0, 0, 1), 0.014, 0.013, 0.010)
    p += reg
    m = _frame((ax, y0, az), (0, 1, 0), (1, 0, 0))
    _xf(p, m)
    EXITS["alt_bplus"] = m @ V((bx - 0.020, 0, 0.016))
    EXITS["alt_reg"] = m @ reg_exit
    return part("electrical.alternator", p, "Alternador")


def _slot(p, c, sx, sy):
    S = LY.FUSES["slot"]
    p.append(box("empty_slot", (c[0], c[1], c[2] + S["rim"] / 2), (sx + S["pad"], sy + S["pad"], S["rim"]), K["slot"], 0))


def _engine_fuse_box():
    (x0, y0, z0), (x1, y1, z1) = EFB_LO, EFB_HI
    E = LY.FUSES["engine"]
    F = LY.FUSES
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    L, Wd = x1 - x0, y1 - y0
    dz, wt = E["deck_z"], E["wall"]
    p = [box("housing", (cx, cy, (z0 + dz - 0.002) / 2), (L, Wd, dz - 0.002 - z0), "plastic_black", 0.004),
         box("deck", (cx, cy, dz - 0.001), (L - 2 * wt, Wd - 2 * wt, 0.002), K["deck"], 0)]
    rh = z1 - dz + 0.002
    for sx in (-1, 1):
        p.append(box("rim", (cx + sx * (L - wt) / 2, cy, dz - 0.002 + rh / 2), (wt, Wd, rh), "plastic_black", 0))
        p.append(box("rim", (cx, cy + sx * (Wd - wt) / 2, dz - 0.002 + rh / 2), (L - 2 * wt, wt, rh), "plastic_black", 0))
    for g in E["grids"].values():
        for fid, _, u, v in FU.grid_cells(g):
            if fid:
                continue
            c = FU.engine_uv(u, v)
            if g["kind"] == "mini":
                _slot(p, c, F["mini"]["w"], F["mini"]["t"])
            elif g["kind"] == "cartridge":
                _slot(p, c, F["cartridge"]["w"], F["cartridge"]["l"])
            else:
                _slot(p, c, F["relay"]["s"], F["relay"]["s"])
    (pu0, pu1), (pv0, pv1) = E["puller"]["u"], E["puller"]["v"]
    pc = FU.engine_uv((pu0 + pu1) / 2, (pv0 + pv1) / 2)
    pl, pw = pu1 - pu0, pv1 - pv0
    p.append(box("puller", (pc[0], pc[1], dz + 0.002), (pw * 0.55, pl * 0.75, 0.004), "plastic_white", 0.001))
    for s in (-1, 1):
        p.append(box("puller", (pc[0] + s * pw * 0.3, pc[1] - pl * 0.38, dz + 0.002), (pw * 0.18, pl * 0.3, 0.004), "plastic_white", 0.0008))
    C = E["cover"]
    ct, cg = C["thick"], C["gap"]
    yc = y0 - cg - ct / 2
    p.append(box("cover", (cx, yc, z1 - Wd / 2), (L, ct, Wd), "plastic_black", 0.002))
    p.append(box("cover_label", (cx, yc - ct / 2 - 0.0004, z1 - Wd / 2), (L - 0.03, 0.0008, Wd - 0.03), K["label"], 0))
    for i in range(4):
        p.append(box("label_line", (cx - 0.01, yc - ct / 2 - 0.0009, z1 - 0.03 - 0.016 * i), (L - 0.06, 0.0005, 0.003), "plastic_black", 0))
    p.append(cyl("cover_hinge", (cx, y0 - 0.002, z1 - 0.002), 0.0028, L * 0.8, "plastic_black", 10, "X"))
    for dx in (-1, 1):
        p.append(box("latch", (cx + dx * (L / 2 + 0.003), cy, z1 - 0.02), (0.006, 0.022, 0.026), "plastic_black", 0.0015))
    for k in range(3):
        p.append(box("side_rib", (x0 + 0.03 + 0.04 * k, y1 + 0.001, (z0 + dz) / 2), (0.005, 0.003, dz - z0 - 0.03), "plastic_black", 0.001))
    B = E["bplus"]
    bpz, bpy = B["z"], cy + B["dy"]
    p.append(box("bplus_boss", (x0 - 0.004, bpy, bpz), (0.010, 0.028, 0.028), "plastic_black", 0.002))
    p.append(cyl("bplus_stud", (x0 - 0.014, bpy, bpz), 0.004, 0.016, "steel", 8, "X"))
    p.append(cyl("bplus_nut", (x0 - 0.012, bpy, bpz), 0.007, 0.005, "zinc", 6, "X"))
    p.append(box("bplus_cap", (x0 - 0.012, bpy, bpz + 0.012), (0.02, 0.026, 0.006), K["red"], 0.002))
    outs = []
    for dx, w in ((-0.03, 0.040), (0.028, 0.050)):
        p.append(box("out_conn", (cx + dx, cy, z0 - 0.011), (0.034, w, 0.022), K["relay"], 0.002))
        p.append(box("out_latch", (cx + dx + 0.018, cy, z0 - 0.008), (0.004, w * 0.5, 0.012), "plastic_grey", 0.001))
        outs.append(V((cx + dx, cy, z0 - 0.024)))
    p.append(box("bracket", (x1 + 0.0025, cy - 0.01, (z0 + dz) / 2), (0.005, Wd * 0.5, (dz - z0) * 0.8), "paint_black", 0.001))
    for y in (cy - 0.01 - Wd * 0.17, cy - 0.01 + Wd * 0.17):
        p.append(cyl("bracket_bolt", (x1 + 0.006, y, z0 + 0.03), 0.006, 0.005, "steel", 6, "X"))
    EXITS["efb_bplus"] = V((x0 - 0.024, bpy, bpz))
    EXITS["efb_out"], EXITS["efb_out2"] = outs[1], outs[0]
    return part("electrical.engine_fuse_box", p, "Caja de fusibles y relés del vano motor")


def _ecm():
    (x0, y0, z0), (x1, y1, z1) = ECM_LO, ECM_HI
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2
    L, Wd, Hh = x1 - x0, y1 - y0, z1 - z0
    p = [box("base", (cx, cy, z0 + 0.008), (L, Wd, 0.016), "cast_aluminium", 0.003),
         box("cover", (cx, cy, z0 + 0.016 + (Hh - 0.024) / 2), (L - 0.008, Wd - 0.008, Hh - 0.024), "cast_aluminium", 0.004),
         box("label", (cx + 0.015, cy + 0.03, z1 - 0.0076), (0.045, 0.05, 0.0008), K["label"], 0)]
    for k in range(7):
        y = y0 + 0.02 + (Wd - 0.04) * k / 6
        if abs(y - (cy + 0.03)) < 0.03:
            continue
        p.append(box("fin", (cx, y, z1 - 0.0045), (L - 0.024, 0.003, 0.009), "cast_aluminium", 0.001))
    plugs = {}
    for key, dy in (("ecm_a", 0.037), ("ecm_b", -0.037)):
        y = cy + dy
        p.append(box("header", (x0 - 0.004, y, cz), (0.010, 0.064, 0.034), "plastic_black", 0.002))
        p.append(box("plug", (x0 - 0.017, y, cz), (0.018, 0.060, 0.030), "plastic_grey", 0.003))
        p.append(box("lever", (x0 - 0.020, y, cz + 0.016), (0.012, 0.050, 0.004), "plastic_black", 0.0015))
        p.append(box("plug_back", (x0 - 0.0265, y, cz), (0.0012, 0.048, 0.018), K["seal"], 0))
        plugs[key] = V((x0 - 0.028, y, cz))
    fw = LY.FIREWALL_X
    for dy in (-0.055, 0.055):
        p.append(box("ear", (x1 + 0.006, cy + dy, z0 + 0.004), (0.014, 0.022, 0.005), "cast_aluminium", 0.002))
        p.append(_hex((x1 + 0.006, cy + dy, z0 + 0.009), 0.005, 0.005))
    p.append(box("bracket_shelf", ((x1 + fw) / 2 - 0.002, cy, z0 - 0.003), (fw - x1 + 0.016, Wd * 0.75, 0.004), "paint_black", 0.001))
    p.append(box("bracket_wall", (fw - 0.002, cy, z0 - 0.03), (0.004, Wd * 0.75, 0.06), "paint_black", 0.001))
    EXITS.update(plugs)
    return part("electronics.ecm", p, "ECM (computador del motor)")


def _starter():
    seat = IF["starter_seat"]
    sx, sy0, sz = seat["axis_x"], seat["face_y"], seat["axis_z"]
    ix, iz = IF["crank_axis"]["x"], IF["crank_axis"]["z"]
    ang = math.atan2(sz - iz, sx - ix) + math.pi / 2
    bosses = [(s * 0.050 * math.cos(ang), s * 0.050 * math.sin(ang)) for s in (-1, 1)]
    p = [
        _zl("flange", [(0.010, 0.0), (0.040, 0.0), (0.040, 0.010), (0.010, 0.010)], "cast_aluminium", 40),
        _zl("yoke", [(0.030, 0.010), (0.038, 0.010), (0.038, 0.125), (0.030, 0.125)], "paint_black", 40),
        _zl("band1", [(0.0375, 0.026), (0.0392, 0.026), (0.0392, 0.031), (0.0375, 0.031)], "steel", 40),
        _zl("band2", [(0.0375, 0.108), (0.0392, 0.108), (0.0392, 0.113), (0.0375, 0.113)], "steel", 40),
        _zl("end_cap", [(0.004, 0.125), (0.037, 0.125), (0.036, 0.140), (0.028, 0.150), (0.004, 0.152)], "cast_aluminium", 32),
    ]
    for bx, bz in bosses:
        th = math.atan2(-bx, bz)
        p.append(_rz(box("ear", (0, 0.03, 0.005), (0.022, 0.05, 0.010), "cast_aluminium", 0.003), th))
        p.append(_zc("ear_end", (bx, bz, 0.005), 0.011, 0.010, "cast_aluminium", 20))
        p.append(_zc("bolt", (bx, bz, 0.013), 0.0075, 0.006, "steel", 6))
    for a in (2.3, 3.9):
        p.append(_zc("thru_bolt", (0.0385 * math.cos(a), 0.0385 * math.sin(a), 0.072), 0.0025, 0.12, "steel", 8))
    so = 0.058
    sol = [_zl("solenoid", [(0.004, 0.013), (0.023, 0.013), (0.023, 0.100), (0.004, 0.100)], "zinc", 32),
           _zl("sol_cap", [(0.004, 0.100), (0.021, 0.100), (0.019, 0.114), (0.004, 0.114)], "plastic_black", 32),
           _zc("stud_b", (-0.009, 0, 0.12), 0.004, 0.014, "copper", 8),
           _hex((-0.009, 0, 0.118), 0.0068, 0.005),
           _zc("stud_m", (0.009, 0, 0.118), 0.003, 0.01, "copper", 8),
           _hex((0.009, 0, 0.117), 0.0055, 0.004)]
    for o in sol:
        o.data.transform(Matrix.Translation((0, so, 0)))
    p += sol
    p.append(_run("m_strap", [(0.009, so, 0.121), (0.011, so - 0.012, 0.126), (0.012, 0.034, 0.128)], 0.0025, "copper", 4, 8))
    s_plug, s_exit = _plug_at((-0.021, so, 0.07), (-1, 0, 0), (0, 1, 0), 0.014, 0.010, 0.008)
    p += s_plug
    nose = 0.016
    _xf(p, Matrix.Translation((0, 0, nose)))
    p.append(_zl("nose", [(0.009, 0.0), (0.026, 0.0), (0.026, nose), (0.009, nose)], "cast_aluminium", 32))
    p.append(_zl("pinion_shaft", [(0.0005, -0.0275), (0.0075, -0.0275), (0.0075, 0.0005), (0.0005, 0.0005)], "steel", 24))
    p.append(_zl("pinion", [(0.0060, -0.0267), (0.0102, -0.0267), (0.0102, -0.0177), (0.0060, -0.0177)], "steel", 30))
    for k in range(10):
        p.append(_rz(box("pinion_tooth", (0.0118, 0, -0.0222), (0.0036, 0.0034, 0.009), "steel", 0.0006), 2 * math.pi * k / 10))
    m = _frame((sx, sy0 - 0.0022, sz), (0, -1, 0), (1, 0, 0))
    _xf(p, m)
    EXITS["starter_b"] = m @ Vector((-0.009, so, 0.13 + nose))
    EXITS["starter_s"] = m @ (s_exit + Vector((0, 0, nose)))
    return part("electrical.starter_motor", p, "Motor de partida")


def _interior_fuse_panel():
    I = LY.FUSES["interior"]
    F = LY.FUSES
    (hx0, hx1), (hy0, hy1), (hz0, hz1) = I["housing"]["x"], I["housing"]["y"], I["housing"]["z"]
    cx, cy, cz = (hx0 + hx1) / 2, (hy0 + hy1) / 2, (hz0 + hz1) / 2
    fx = I["face_x"]
    S = F["slot"]
    p = [box("housing", (cx, cy, cz), (hx1 - hx0, hy1 - hy0, hz1 - hz0), "plastic_black", 0.003)]
    for fid, _, y, z in FU.interior_cells():
        if not fid:
            p.append(box("empty_slot", (fx + S["rim"] / 2, y, z), (S["rim"], F["mini"]["t"] + S["pad"], F["mini"]["w"] + S["pad"]), K["slot"], 0))
    M = I["memory"]
    yc, zc = FU.memory_center()
    sy, sz = M["size"]
    fw = 0.0015
    for dy, dzz, wy, wz in ((0, sz / 2 + fw, sy + 4 * fw, fw), (0, -sz / 2 - fw, sy + 4 * fw, fw),
                            (sy / 2 + fw, 0, fw, sz + 2 * fw), (-sy / 2 - fw, 0, fw, sz + 2 * fw)):
        p.append(box("memory_frame", (fx + 0.002, yc + dy, zc + dzz), (0.004, wy, wz), K["relay"], 0))
    for z in (hz1 + 0.006, hz0 - 0.006):
        p.append(box("tab", (hx0 + 0.008, I["tab_y"], z), (0.012, 0.03, 0.012), "plastic_black", 0.002))
        p.append(cyl("screw", (hx0 + 0.015, I["tab_y"], z), 0.004, 0.004, "steel", 12, "X"))
    for y in I["conn_y"]:
        p.append(box("conn", (hx0 - 0.012, y, cz), (0.024, 0.03, 0.05), "plastic_grey", 0.003))
    EXITS["ifp"] = Vector((hx0 - 0.026, I["tab_y"], cz))
    return part("electrical.interior_fuse_panel", p, "Caja de fusibles interior")


def _horn():
    p = [_zl("back", [(0.003, -0.03), (0.03, -0.03), (0.043, -0.018), (0.045, -0.004), (0.003, -0.004)], "paint_black", 40),
         _zl("front", [(0.003, -0.004), (0.045, -0.004), (0.044, 0.0), (0.036, 0.007), (0.012, 0.011), (0.003, 0.011)], "paint_black", 40),
         _zl("ring1", [(0.020, 0.008), (0.023, 0.008), (0.023, 0.0105), (0.020, 0.0105)], "plastic_grey", 40),
         _zl("ring2", [(0.031, 0.005), (0.034, 0.005), (0.034, 0.0075), (0.031, 0.0075)], "plastic_grey", 40),
         _zc("rivet", (0, 0, 0.013), 0.006, 0.004, "steel", 16),
         _zc("boss", (0, 0, -0.034), 0.008, 0.008, "steel", 6),
         box("strap", (0, -0.035, -0.037), (0.014, 0.07, 0.003), "steel", 0.001),
         box("strap_bend", (0, -0.0705, -0.05), (0.014, 0.003, 0.028), "steel", 0.001),
         cyl("strap_bolt", (0, -0.075, -0.058), 0.006, 0.006, "steel", 6, "Y")]
    for sx in (-0.012, 0.012):
        p.append(box("spade", (sx, 0.022, -0.034), (0.006, 0.008, 0.008), "brass", 0.0005))
    hp, hexit = _plug_at((0.022, -0.004, -0.036), (1, 0, 0), (0, -1, 0), 0.016, 0.012, 0.01)
    p += hp
    m = _frame((0.145, 0.558, 0.42), (-1, 0, -0.25), (0, 1, 0))
    _xf(p, m)
    EXITS["horn"] = m @ hexit
    return part("electrical.horn", p, "Bocina")


def _bcm():
    cx, cy, cz = 1.37, 0.22, 0.69
    p = [box("housing", (cx, cy, cz), (0.12, 0.15, 0.04), "plastic_black", 0.004),
         box("label", (cx + 0.015, cy, cz + 0.0205), (0.06, 0.08, 0.001), K["label"], 0)]
    for k in range(5):
        p.append(box("rib", (cx - 0.045, cy - 0.06 + 0.03 * k, cz + 0.021), (0.022, 0.004, 0.003), "plastic_black", 0.001))
    for x, y in ((cx - 0.068, cy - 0.06), (cx - 0.068, cy + 0.06), (cx + 0.068, cy - 0.06), (cx + 0.068, cy + 0.06)):
        p.append(box("tab", (x, y, cz - 0.016), (0.018, 0.02, 0.004), "plastic_black", 0.0015))
        p.append(_zc("bush", (x - 0.002 * (1 if x > cx else -1), y, cz - 0.016), 0.004, 0.005, "steel", 12))
    for y in (cy - 0.045, cy, cy + 0.045):
        p.append(box("header", (cx - 0.064, y, cz), (0.008, 0.038, 0.03), "plastic_black", 0.0015))
        p.append(box("plug", (cx - 0.078, y, cz), (0.022, 0.034, 0.026), "plastic_grey", 0.003))
        p.append(box("latch", (cx - 0.078, y, cz + 0.015), (0.012, 0.012, 0.004), "plastic_grey", 0.001))
    EXITS["bcm"] = Vector((cx - 0.092, cy, cz))
    return part("electronics.bcm", p, "BCM (módulo de control de carrocería)")


def _hall(r=0.0095, probe=0.026, head=0.016, ear=True, mat_body="plastic_black"):
    p = [_zc("probe", (0, 0, -probe / 2), r, probe, mat_body, 20),
         _zl("oring", [(r - 0.0005, -0.0045), (r + 0.0015, -0.0045), (r + 0.0015, -0.0015), (r - 0.0005, -0.0015)], "rubber", 20),
         _zc("head", (0, 0, head / 2), r * 1.12, head, mat_body, 20),
         box("neck", (r + 0.004, 0, head - 0.006), (0.010, 0.012, 0.010), mat_body, 0.002)]
    if ear:
        p.append(box("ear", (-(r + 0.008), 0, 0.0025), (0.018, 0.014, 0.005), mat_body, 0.002))
        p.append(_zc("bush", (-(r + 0.010), 0, 0.0025), 0.0042, 0.0055, "steel", 12))
        p.append(_hex((-(r + 0.010), 0, 0.0075), 0.0062, 0.005))
    pl, ex = _plug_at((r + 0.008, 0, head - 0.006), (1, 0, 0), (0, 0, 1), 0.02, 0.016, 0.012)
    return p + pl, ex


def _place(pid, name, ps, ex, origin, z, x, key=None):
    m = _frame(origin, z, x)
    _xf(ps, m)
    if key:
        EXITS[key] = m @ ex
    return part(pid, ps, name)


def _thread_switch(thread_r, hex_r, body_mat="steel", head_mat="plastic_black", conn_side=True):
    p = [_zc("thread", (0, 0, -0.008), thread_r, 0.016, body_mat, 16)]
    for k in range(4):
        p.append(_zl("thr", [(thread_r, -0.014 + 0.004 * k), (thread_r + 0.0008, -0.013 + 0.004 * k),
                             (thread_r, -0.012 + 0.004 * k)], body_mat, 16))
    p += [_zc("hex", (0, 0, 0.005), hex_r, 0.010, body_mat, 6),
          _zc("crimp", (0, 0, 0.0115), hex_r * 0.82, 0.003, body_mat, 20),
          _zc("head", (0, 0, 0.019), hex_r * 0.75, 0.013, head_mat, 20)]
    if conn_side:
        pl, ex = _plug_at((hex_r * 0.6, 0, 0.02), (1, 0, 0), (0, 0, 1), 0.018, 0.014, 0.011)
    else:
        pl, ex = _plug_at((0, 0, 0.025), (0, 0, 1), (1, 0, 0), 0.016, 0.014, 0.011)
    return p + pl, ex


def _knock():
    p = [_zl("disc", [(0.0045, 0.0), (0.016, 0.0), (0.016, 0.004), (0.014, 0.016), (0.0045, 0.016)], "plastic_black", 32),
         _zl("sleeve", [(0.0042, -0.001), (0.0062, -0.001), (0.0062, 0.017), (0.0042, 0.017)], "steel", 16),
         _zc("bolt_head", (0, 0, 0.020), 0.0075, 0.006, "steel", 6),
         _zc("washer", (0, 0, 0.0168), 0.0085, 0.0015, "steel", 20),
         box("arm", (0.020, 0, 0.007), (0.014, 0.012, 0.010), "plastic_black", 0.002)]
    pl, ex = _plug_at((0.026, 0, 0.007), (1, 0, 0), (0, 0, 1), 0.018, 0.016, 0.012)
    return p + pl, ex


def _map_iat():
    p = [box("body", (0, 0, 0.009), (0.036, 0.028, 0.018), "plastic_black", 0.003),
         _zc("port", (0, 0, -0.006), 0.0055, 0.012, "plastic_black", 16),
         _zl("oring", [(0.0055, -0.009), (0.0072, -0.009), (0.0072, -0.006), (0.0055, -0.006)], "rubber", 16),
         _zc("iat_tip", (0.006, 0, -0.016), 0.0022, 0.012, "copper", 8),
         box("ear", (-0.024, 0, 0.0025), (0.018, 0.016, 0.005), "plastic_black", 0.002),
         _zc("bush", (-0.026, 0, 0.0025), 0.0042, 0.0055, "steel", 12),
         _hex((-0.026, 0, 0.0075), 0.0062, 0.005),
         box("label", (0, 0, 0.0182), (0.02, 0.016, 0.0006), K["label"], 0)]
    pl, ex = _plug_at((0.018, 0, 0.009), (1, 0, 0), (0, 0, 1), 0.02, 0.02, 0.012)
    return p + pl, ex


def _o2(pid, name, origin, zdir, xhint, cable, up):
    p = [_zl("shield", [(0.004, -0.026), (0.0065, -0.026), (0.0075, -0.022), (0.0075, -0.008), (0.004, -0.008)], "steel", 20),
         _zl("thread", [(0.004, -0.008), (0.009, -0.008), (0.009, 0.0), (0.004, 0.0)], "steel", 20),
         _zl("gasket", [(0.009, 0.0), (0.0115, 0.0), (0.0115, 0.0015), (0.009, 0.0015)], "copper", 20),
         _zc("hex", (0, 0, 0.0075), 0.0127, 0.011, "steel", 6),
         _zl("body", [(0.003, 0.013), (0.0085, 0.013), (0.0085, 0.030), (0.0065, 0.034), (0.0065, 0.046), (0.003, 0.046)], "steel", 20),
         _zl("boot", [(0.002, 0.045), (0.0068, 0.045), (0.0068, 0.056), (0.0045, 0.064), (0.002, 0.064)], "rubber", 16)]
    for k in range(4):
        p.append(_rz(box("slot", (0.0074, 0, -0.016), (0.0012, 0.003, 0.007), K["seal"], 0), k * math.pi / 2 + 0.4))
    m = _frame(origin, zdir, xhint)
    _xf(p, m)
    pts = [m @ Vector((0, 0, 0.062)), m @ Vector((0, 0, 0.08))] + [Vector(c) for c in cable]
    p.append(_run("cable", pts, 0.0028, "wire_black", 6, 8))
    d = (pts[-1] - pts[-2]).normalized()
    pl, ex = _plug_at(pts[-1], d, up, 0.024, 0.016, 0.014, "plastic_grey")
    p += pl
    EXITS[pid] = ex
    return part(pid, p, name)


def _airbag_driver():
    outer = [(0.0722, -0.008), (0.0668, 0.0075), (0.0465, 0.0148), (0.02, 0.016), (0.001, 0.0162)]
    inner = [(0.001, 0.0142), (0.02, 0.0140), (0.0455, 0.0125), (0.0648, 0.0058), (0.0698, -0.008)]
    cover = lathe("cover", inner + outer, K["pad"], 48)
    cover.data.transform(Matrix.Diagonal((1.08, 1, 0.86, 1)))
    emb = lathe("emblem", [(0.0105, 0.0162), (0.0135, 0.0162), (0.0135, 0.0177), (0.0105, 0.0177)], "steel", 32)
    emb.data.transform(Matrix.Diagonal((1.9, 1, 1, 1)))
    seam = box("seam", (0, 0.0160, 0.028), (0.07, 0.0012, 0.0015), K["seal"], 0)
    p = [cover, emb, seam]
    _xf(p, _wm())
    return part("electronics.airbag_driver", p, "Airbag del conductor")


def _clock_spring():
    yb, yf = -0.0885, -0.0738
    p = [lathe("stator", [(0.0125, yb), (0.052, yb), (0.052, yf - 0.004), (0.0125, yf - 0.004)], "plastic_black", 40),
         lathe("rotor", [(0.0125, yf - 0.004), (0.040, yf - 0.004), (0.040, yf), (0.0125, yf)], "plastic_grey", 40),
         box("cancel_cam", (0.0, yf - 0.002, 0.043), (0.01, 0.004, 0.006), "plastic_grey", 0.001),
         box("tab", (0.056, yb + 0.004, 0.026), (0.016, 0.006, 0.014), "plastic_black", 0.001),
         box("stator_neck", (0, yb + 0.007, -0.056), (0.036, 0.012, 0.012), "plastic_black", 0.002)]
    py, ey = _plug_at((0.009, yb + 0.007, -0.061), (0, 0, -1), (0, 1, 0), 0.016, 0.012, 0.011, K["yellow"])
    pb, eb = _plug_at((-0.010, yb + 0.007, -0.061), (0, 0, -1), (0, 1, 0), 0.016, 0.010, 0.011)
    p += py + pb
    m = _wm()
    _xf(p, m)
    EXITS["clock_y"] = m @ ey
    EXITS["clock_b"] = m @ eb
    return part("electronics.clock_spring", p, "Cinta espiral del volante (clock spring)")


def _immobilizer():
    p = [box("module", (-0.052, -0.150, 0.012), (0.022, 0.06, 0.04), "plastic_black", 0.003),
         box("module_label", (-0.0632, -0.150, 0.012), (0.0006, 0.035, 0.024), K["label"], 0)]
    pl, ex = _plug_at((-0.052, -0.180, 0.012), (0, -1, 0), (-1, 0, 0), 0.016, 0.012, 0.018)
    m = _wm()
    p = _xf(p + pl, m)
    EXITS["immo"] = m @ ex
    return part("electronics.immobilizer", p, "Unidad del inmovilizador")


def _ignition_exit():
    G = LY.CONTROLS["ignition"]
    cx, _, cz = G["center"]
    w1 = G["switch_s"][1]
    return _wp(cx - 0.006, -w1 - 0.026, cz - 0.004), _wp(cx - 0.006, -w1 - 0.050, cz - 0.004)


def _airbag_passenger():
    p = [box("housing", (0, 0, -0.045), (0.29, 0.11, 0.09), "zinc", 0.006),
         box("flange", (0, 0, -0.004), (0.30, 0.12, 0.006), "plastic_black", 0.002),
         box("bag", (0, 0, 0.0005), (0.28, 0.10, 0.006), "fabric", 0.002),
         cyl("inflator", (0, 0, -0.108), 0.025, 0.27, "steel", 28, "X"),
         cyl("infl_cap", (0.138, 0, -0.108), 0.018, 0.012, "steel", 20, "X")]
    for sx in (-0.11, 0.11):
        for sy in (-1, 1):
            p.append(box("tab", (sx, sy * 0.058, -0.065), (0.03, 0.003, 0.05), "steel", 0.001))
            p.append(cyl("tab_bolt", (sx, sy * 0.062, -0.08), 0.005, 0.006, "steel", 6, "Y"))
    pl, ex = _plug_at((0.145, 0, -0.108), (1, 0, 0), (0, 0, 1), 0.016, 0.014, 0.012, K["yellow"])
    p += pl
    m = _frame((1.33, 1.164, 0.928), (0.3, 0, 1), (0, 1, 0))
    _xf(p, m)
    EXITS["abag_p"] = m @ ex
    return part("electronics.airbag_passenger", p, "Airbag del copiloto")


def _srs():
    cx, cy, cz = LY.SRS_UNIT["center"]
    p = [box("base", (cx, cy, cz - 0.016), (0.13, 0.11, 0.006), "cast_aluminium", 0.002),
         box("housing", (cx, cy, cz + 0.002), (0.115, 0.095, 0.032), "plastic_black", 0.005),
         _prism("arrow", [(-0.025, -0.006), (0.0, -0.006), (0.0, -0.014), (0.02, 0.0), (0.0, 0.014), (0.0, 0.006), (-0.025, 0.006)],
                0.0, 0.001, "plastic_white"),
         box("label", (cx + 0.02, cy, cz + 0.0185), (0.04, 0.06, 0.0008), K["yellow"], 0)]
    p[2].data.transform(Matrix.Translation((cx - 0.025, cy, cz + 0.018)) @ Matrix.Rotation(math.pi, 4, "Z"))
    for x, y in ((cx - 0.072, cy - 0.045), (cx - 0.072, cy + 0.045), (cx + 0.072, cy)):
        p.append(box("ear", (x, y, cz - 0.016), (0.022, 0.02, 0.006), "cast_aluminium", 0.002))
        p.append(_hex((x, y, cz - 0.01), 0.006, 0.006))
    p.append(box("conn", (cx - 0.07, cy, cz), (0.024, 0.06, 0.022), K["yellow"], 0.003))
    p.append(box("conn_latch", (cx - 0.07, cy, cz + 0.013), (0.012, 0.02, 0.004), K["yellow"], 0.001))
    EXITS["srs"] = Vector((cx - 0.084, cy, cz))
    return part("electronics.srs_control_unit", p, "Unidad de control de airbags (ACU/SRS)")


def _obd():
    def trap(s):
        return [(-0.0225 * s, 0.0065 * s), (-0.0205 * s, 0.009 * s), (0.0205 * s, 0.009 * s), (0.0225 * s, 0.0065 * s),
                (0.0185 * s, -0.007 * s), (0.016 * s, -0.009 * s), (-0.016 * s, -0.009 * s), (-0.0185 * s, -0.007 * s)]
    p = [_prism("shell", trap(1.0), 0.0, 0.025, "plastic_black"),
         _prism("cavity", trap(0.8), 0.0251, 0.0253, K["seal"]),
         _prism("flange", trap(1.45), 0.003, 0.007, "plastic_black"),
         _zc("boot", (0, 0, -0.006), 0.009, 0.012, "plastic_black", 16)]
    for row, y in ((0, 0.0035), (1, -0.0035)):
        for i in range(8):
            p.append(box("pin", (-0.01325 + 0.0038 * i, y, 0.0256), (0.0018, 0.0012, 0.0008), "brass", 0))
    for sx in (-0.036, 0.036):
        p.append(box("ear", (sx, 0, 0.005), (0.016, 0.012, 0.004), "plastic_black", 0.001))
        p.append(_zc("screw", (sx, 0, 0.008), 0.0035, 0.004, "steel", 10))
    m = _frame((1.415, 0.31, 0.548), (0, 0, -1), (0, 1, 0))
    _xf(p, m)
    EXITS["obd"] = m @ Vector((0, 0, -0.014))
    return part("electronics.obd2_port", p, "Conector de diagnóstico OBD-II")


def _wss(pid, name, cx, cy, front, right):
    s = -1 if right else 1
    c = V((cx, cy, LY.TIRE_R))
    if front:
        a = math.radians(150)
        zdir = V((math.cos(a), 0, math.sin(a)))
        o = c + zdir * 0.0665 + V((0, s * 0.045, 0))
        xh = V((0, s, 0))
    else:
        a = math.radians(120)
        o = c + V((0.049 * math.cos(a), s * 0.0425, 0.049 * math.sin(a)))
        zdir = V((0, s, 0))
        xh = V((1, 0, 0))
    p = [_zc("probe", (0, 0, -0.009), 0.0075, 0.018, "plastic_black", 20),
         _zl("oring", [(0.007, -0.004), (0.0088, -0.004), (0.0088, -0.0015), (0.007, -0.0015)], "rubber", 16),
         _zc("head", (0, 0, 0.006), 0.0095, 0.012, "plastic_black", 20),
         box("ear", (-0.012, 0, 0.003), (0.018, 0.014, 0.006), "plastic_black", 0.002),
         _zc("bush", (-0.016, 0, 0.003), 0.0045, 0.0065, "steel", 12),
         _hex((-0.016, 0, 0.0085), 0.0065, 0.005),
         _zl("boot", [(0.002, 0.012), (0.0055, 0.012), (0.004, 0.024), (0.002, 0.024)], "rubber", 12)]
    m = _frame(o, zdir, xh)
    _xf(p, m)
    a0 = m @ V((0, 0, 0.022))
    if front:
        pts = [a0, a0 + zdir * 0.014, V((a0.x - 0.012, c.y + s * 0.10, a0.z + 0.02)), V((a0.x - 0.012, c.y + s * 0.125, a0.z + 0.07)),
               V((a0.x - 0.006, c.y + s * 0.128, 0.46)), V((a0.x - 0.012, c.y + s * 0.13, 0.55))]
    else:
        pts = [a0, a0 + V((0, s * 0.02, 0)), V((a0.x, c.y + s * 0.115, a0.z + 0.012)), V((a0.x - 0.03, c.y + s * 0.125, a0.z + 0.07)),
               V((a0.x - 0.07, c.y + s * 0.13, 0.45)), V((a0.x - 0.11, c.y + s * 0.13, 0.50))]
    p.append(_run("cable", pts, 0.0026, "wire_black", 6, 8))
    for t in (2, 3):
        p.append(_zc("grommet", pts[t], 0.0055, 0.012, "rubber", 12))
    dd = (pts[-1] - pts[-2]).normalized()
    pl, _ = _plug_at(pts[-1], dd, (0, 0, 1) if abs(dd.z) < 0.9 else (1, 0, 0), 0.022, 0.014, 0.012)
    p += pl
    return part(pid, p, name)


def _dial(p, cx, cy, d, r, n, a0, a1, needle, red_from=None):
    z = -d + 0.0012
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        major = k % 2 == 0
        mt = K["warn"][1] if red_from is not None and k >= red_from else "plastic_white"
        t = box("tick", (r * (0.80 if major else 0.84), 0, z), (r * (0.16 if major else 0.08), 0.0014, 0.0012), mt, 0)
        p.append(shift(_rz(t, a), cx, cy, 0))
    nd = box("needle", (r * 0.36, 0, z + 0.0016), (r * 0.78, 0.0018, 0.0012), K["warn"][0], 0)
    p.append(shift(_rz(nd, math.radians(needle)), cx, cy, 0))
    p.append(_zc("hub", (cx, cy, z + 0.0025), r * 0.12, 0.004, "plastic_black", 16))


def _cluster():
    p = [box("housing", (0, -0.004, -0.062), (0.30, 0.125, 0.05), "plastic_black", 0.012),
         box("lens_frame", (0, -0.004, -0.0395), (0.292, 0.118, 0.004), "plastic_black", 0.0015),
         box("visor", (0, 0.062, -0.010), (0.31, 0.012, 0.058), K["pad"], 0.005)]
    pods = ((-0.090, -0.008, 0.042, 0.030), (0.0, 0.0, 0.053, 0.036), (0.090, -0.008, 0.042, 0.030))
    for px, py, r, d in pods:
        p.append(shift(_zl("pod", [(r, -d), (r + 0.004, -d), (r + 0.004, 0.0), (r, 0.0)], "plastic_black", 48), px, py, 0))
        p.append(shift(_zl("rim", [(r - 0.0005, -0.003), (r + 0.0055, -0.003), (r + 0.0055, 0.0015), (r - 0.0005, 0.0015)], "steel", 48), px, py, 0))
        p.append(_zc("dial", (px, py, -d), r, 0.002, K["dial"], 48))
    tx, ty, tr, td = pods[0]
    _dial(p, tx, ty, td, tr, 16, 225, -45, 200, red_from=13)
    sx, sy, sr, sd = pods[1]
    _dial(p, sx, sy, sd, sr, 18, 225, -45, 210)
    p.append(box("odo_lcd", (sx, sy - 0.030, -sd + 0.0013), (0.026, 0.009, 0.0012), K["lcd"], 0))
    ix, iy, ir, idp = pods[2]
    p.append(box("trip_lcd", (ix, iy - 0.006, -idp + 0.0013), (0.040, 0.024, 0.0012), K["lcd"], 0))
    for side, col in ((-1, K["warn"][2]), (1, K["warn"][3])):
        for k in range(6):
            a = math.radians(90 + side * (40 + 12 * k))
            seg = box("seg", (ir * 0.78, 0, -idp + 0.0014), (0.007, 0.0035, 0.0012), col if k < 4 else "plastic_white", 0)
            p.append(shift(_rz(seg, a), ix, iy, 0))
    for i in range(6):
        p.append(box("tell", (sx - 0.025 + 0.01 * i, sy - 0.042, -sd + 0.0013), (0.006, 0.005, 0.0012), K["warn"][i % 4], 0))
    for sxx in (-0.158, 0.158):
        p.append(box("ear", (sxx, 0.035, -0.05), (0.02, 0.016, 0.004), "plastic_black", 0.001))
        p.append(_zc("screw", (sxx + (0.004 if sxx > 0 else -0.004), 0.035, -0.047), 0.0035, 0.004, "steel", 10))
    pl, ex = _plug_at((0.04, -0.02, -0.087), (0, 0, -1), (0, 1, 0), 0.02, 0.04, 0.014)
    p += pl
    m = _frame((1.445, IF["steering_wheel_center"][1], 0.985), (1, 0, 0.3), (0, 1, 0))
    _xf(p, m)
    EXITS["cluster"] = m @ ex
    return part("electronics.instrument_cluster", p, "Tablero de instrumentos (tres esferas, velocímetro al centro)")


def _head_unit():
    fw, fh = 0.178, 0.100
    p = [box("cage", (0, 0, -0.082), (fw + 0.004, fh + 0.004, 0.152), "zinc", 0.002),
         box("chassis_back", (0, 0, -0.162), (fw - 0.006, fh - 0.006, 0.012), "plastic_black", 0.002),
         box("trim_top", (0, fh / 2 + 0.009, -0.006), (fw + 0.044, 0.018, 0.016), K["pad"], 0.004),
         box("trim_bot", (0, -fh / 2 - 0.009, -0.006), (fw + 0.044, 0.018, 0.016), K["pad"], 0.004),
         box("trim_l", (-fw / 2 - 0.011, 0, -0.006), (0.022, fh + 0.002, 0.016), K["pad"], 0.003),
         box("trim_r", (fw / 2 + 0.011, 0, -0.006), (0.022, fh + 0.002, 0.016), K["pad"], 0.003),
         box("face", (0, 0, -0.005), (fw, fh, 0.010), K["gloss"], 0.003),
         box("screen", (0.012, -0.003, 0.0006), (0.150, 0.084, 0.0012), K["lcd"], 0),
         box("disc_slot", (0.012, fh / 2 - 0.0035, 0.0004), (0.13, 0.0016, 0.001), K["seal"], 0),
         box("logo", (-0.077, -0.041, 0.0004), (0.018, 0.004, 0.0008), "steel", 0)]
    for i in range(3):
        for j in range(2):
            p.append(box("tile", (-0.035 + 0.047 * i + 0.012, 0.016 - 0.034 * j - 0.003, 0.0013), (0.038, 0.026, 0.0004), K["ui"], 0))
    for k in range(5):
        p.append(box("button", (-0.077, 0.032 - 0.013 * k, 0.0015), (0.016, 0.010, 0.003), "plastic_grey", 0.001))
    for k in range(7):
        p.append(box("fin", (-0.072 + 0.024 * k, 0, -0.170), (0.003, 0.08, 0.008), "aluminium", 0.0005))
    for sxx in (-1, 1):
        p.append(box("ear", (sxx * (fw / 2 + 0.003), 0, -0.05), (0.004, 0.03, 0.02), "zinc", 0.001))
    pl, ex = _plug_at((0.03, -0.025, -0.168), (0, 0, -1), (0, 1, 0), 0.026, 0.05, 0.02)
    p += pl
    p.append(_zc("ant_plug", (-0.05, -0.03, -0.180), 0.005, 0.024, "plastic_black", 12))
    m = _frame((1.432, W / 2, 0.935), (1, 0, 0.15), (0, 1, 0))
    _xf(p, m)
    EXITS["head"] = m @ ex
    EXITS["head_ant"] = m @ V((-0.05, -0.03, -0.192))
    return part("electronics.head_unit", p, "Radio 2-DIN (Pioneer, no original) en la consola central")


def _clutch_switch():
    c = V(IF["pedal_box"]["clutch_switch_contact"])
    tab_x = c.x + 0.026
    p = [cyl("plunger", (c.x + 0.008, c.y, c.z), 0.0035, 0.012, "plastic_white", 12, "X"),
         cyl("tip", (c.x + 0.0025, c.y, c.z), 0.0045, 0.003, "rubber", 12, "X"),
         cyl("thread", (tab_x + 0.004, c.y, c.z), 0.0065, 0.032, "zinc", 16, "X")]
    for k in range(6):
        p.append(cyl("thr", (tab_x - 0.010 + 0.004 * k, c.y, c.z), 0.0072, 0.0012, "zinc", 16, "X"))
    p += [cyl("hex", (tab_x - 0.003, c.y, c.z), 0.0095, 0.004, "zinc", 6, "X"),
          cyl("hex", (tab_x + 0.0065, c.y, c.z), 0.0095, 0.004, "zinc", 6, "X"),
          box("head", (tab_x + 0.028, c.y, c.z), (0.018, 0.016, 0.016), "plastic_black", 0.002)]
    pl, ex = _plug_at(V((tab_x + 0.037, c.y, c.z)), (1, 0, 0), (0, 0, 1), 0.014, 0.014, 0.010)
    p += pl
    EXITS["clutch"] = ex
    return part("electronics.clutch_switch", p, "Interruptor del pedal de embrague")


def _antenna():
    ax, ay, length, tilt, roof = _antenna_spec()
    zr = _interp(roof, ax)
    pod = _zl("base", [(0.0008, 0.0), (0.016, 0.0), (0.0172, 0.004), (0.0145, 0.013), (0.009, 0.022), (0.0008, 0.025)], "plastic_black", 32)
    gas = _zc("gasket", (0, 0, 0.0008), 0.0175, 0.0016, "rubber", 32)
    for o in (pod, gas):
        o.data.transform(Matrix.Translation((ax, ay, zr)) @ Matrix.Diagonal((1.7, 1, 1, 1)))
    d = V((math.sin(tilt), 0, math.cos(tilt)))
    b = V((ax + 0.006, ay, zr + 0.018))
    tip = b + d * length
    p = [pod, gas,
         tube("ferrule", [b - d * 0.004, b + d * 0.016], 0.0045, "steel", 12),
         tube("mast", [b + d * 0.014, tip], 0.0032, "rubber", 10),
         tube("tip", [tip - d * 0.004, tip + d * 0.004], 0.0042, "plastic_black", 10)]
    for k in range(8):
        c = b + d * (0.03 + 0.02 * k)
        p.append(tube("grip", [c - d * 0.002, c + d * 0.002], 0.0036, "rubber", 10))
    p.append(_zc("roof_nut", (ax, ay, zr - 0.006), 0.012, 0.006, "zinc", 6))
    p.append(box("amp", (ax - 0.012, ay, zr - 0.020), (0.055, 0.035, 0.016), "plastic_black", 0.003))
    start = V((ax - 0.042, ay, zr - 0.020))
    pts = [start, start + V((-0.02, 0, -0.004))]
    for x, y, dz in ((ax - 0.18, ay - 0.26, 0.07), (2.40, 0.32, 0.075), (2.00, 0.32, 0.075), (1.62, 0.31, 0.08)):
        pts.append(V((x, y, _interp(roof, x) - dz)))
    h = EXITS["head_ant"]
    bv = _body_ref()
    if bv:
        edge = sorted(bv.FRONT_DOOR[5:12])
        pillar = [(x, _interp(edge, x) + 0.014) for x in (1.56, 1.46, 1.36, 1.27, 1.19, 1.12)]
        pts += [V(q) for q in bv.side_points(pillar, True, -0.05)]
        pts += [V((1.16, 0.125, 0.985)), V((1.20, 0.17, 0.945))]
    else:
        pts += [V((1.42, 0.26, 1.18)), V((1.30, 0.26, 1.03))]
    pts += [V((1.265, 0.40, 0.965)), V((h.x - 0.01, h.y - 0.10, h.z + 0.01)), h]
    p.append(_run("coax", pts, 0.0025, "wire_black", 6, 8))
    return part("electronics.roof_antenna", p, "Antena de techo (varilla desmontable)")


def _ect_seat():
    co = IF["coolant_outlet"]
    try:
        cy = importlib.import_module("parts.cooling_hvac").CO_Y
    except Exception:
        cy = co["face_y"] - 0.0205
    return V((co["center"][0] + 0.005, cy, co["center"][2] + 0.051))


def _tps_cap():
    p = [_zl("body", [(0.002, 0.0), (0.0115, 0.0), (0.0115, 0.005), (0.009, 0.007), (0.002, 0.007)], "plastic_black", 32),
         _zl("ring", [(0.0115, 0.0), (0.0128, 0.0), (0.0128, 0.0025), (0.0115, 0.0025)], "plastic_grey", 32)]
    for k in range(3):
        a = math.pi / 2 + k * 2 * math.pi / 3
        p.append(_zc("screw", (0.0085 * math.cos(a), 0.0085 * math.sin(a), 0.0075), 0.0018, 0.0015, "steel", 8))
    return p


def _engine_ref():
    try:
        e = importlib.import_module("parts.engine")
        return V((e.XC + 0.060, 0.700, e.VC_TOP + 0.030))
    except Exception:
        return V((IF["crank_axis"]["x"] + 0.060, 0.700, 0.776))


def _engine_sensors():
    out = []
    ca = IF["crank_axis"]
    a = math.radians(40)
    rad = V((math.cos(a), 0, math.sin(a)))
    o = V((ca["x"], IF["block_left_face_y"] - 0.035, ca["z"])) + rad * IF["gearbox_bell_r"]
    ps, ex = _hall()
    out.append(_place("electronics.sensor_ckp", "Sensor de posición del cigüeñal (CKP)", ps, ex, o, rad, (0, 0, 1), "ckp"))
    for key, pid, name in (("cmp_sensor_intake", "electronics.sensor_cmp_intake", "Sensor de posición del árbol de levas de admisión (CMP)"),
                           ("cmp_sensor_exhaust", "electronics.sensor_cmp_exhaust", "Sensor de posición del árbol de levas de escape (CMP)")):
        q = IF[key]
        d = V(q["dir"])
        ps, ex = _hall()
        out.append(_place(pid, name, ps, ex, V(q["point"]) + d * 0.008, d, (-1, 0, 0) if "intake" in key else (0, 0, 1), key))
    ps, ex = _thread_switch(0.0055, 0.008, "brass", "plastic_black", conn_side=False)
    out.append(_place("electronics.sensor_ect", "Sensor de temperatura del refrigerante (ECT)", ps, ex,
                      _ect_seat() + V((0, 0, 0.0005)), (0, 0, 1), (1, 0, 0), "ect"))
    kb = IF["knock_sensor_boss"]
    ps, ex = _knock()
    out.append(_place("electronics.sensor_knock", "Sensor de detonación", ps, ex, V(kb["point"]) + V(kb["dir"]) * 0.0006, kb["dir"], (0, -1, 0), "knock"))
    ps, ex = _map_iat()
    out.append(_place("electronics.sensor_map_iat", "Sensor MAP con temperatura de aire (MAPS/IATS)", ps, ex,
                      V(IF["map_sensor_boss"]) + V((0, 0, 0.0008)), (0, 0, 1), (-1, 0, 0), "map"))
    th = IF["tps_housing"]
    ym = sum(th["y"]) / 2 - 0.004
    out.append(_place("electronics.sensor_tps", "Sensor de posición de mariposa (TPS/ETC)", _tps_cap(), V((0, 0, 0)),
                      (th["x"][0] - 0.0004, ym, th["z"][0] + 0.016), (-1, 0, 0), (0, 1, 0)))
    EXITS["tps"] = V((th["x"][0] - 0.011, ym, th["z"][1] - 0.012))
    ps, ex = _hall(r=0.011, probe=0.03, head=0.018)
    out.append(_place("electronics.sensor_vehicle_speed", "Sensor de velocidad del vehículo", ps, ex,
                      (GB_HI[0] - 0.006, 0.53, 0.45), (1, 0, 0), (0, 0, 1), "vss"))
    ps, ex = _thread_switch(0.009, 0.013, "steel", "plastic_black", conn_side=True)
    out.append(_place("electronics.backup_lamp_switch", "Interruptor de marcha atrás", ps, ex,
                      (0.81, 0.47, 0.5035), (0.25, 0, 0.97), (0, 1, 0), "backup"))
    ob = IF["o2_upstream_boss"]
    d = V(ob["dir"]).normalized()
    out.append(_o2("electronics.sensor_o2_upstream", "Sonda lambda anterior", V(ob["point"]) + d * 0.016, d, (0, 1, 0),
                   [(0.93, 0.905, 0.735), (0.925, 0.915, 0.762), (0.905, 0.92, 0.772)], (0, 0, 1)))
    ob = IF["o2_downstream_boss"]
    d = V(ob["dir"]).normalized()
    out.append(_o2("electronics.sensor_o2_downstream", "Sonda lambda posterior", V(ob["point"]) + d * 0.014, d, (1, 0, 0),
                   [(1.045, 0.785, 0.43), (1.01, 0.78, 0.45), (0.975, 0.775, 0.53), (0.958, 0.77, 0.62), (0.955, 0.77, 0.67)],
                   (1, 0, 0)))
    return out


def _wm(o=(0, 0, 0)):
    m = Matrix.Identity(4)
    org = _wp(*o)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = LXV[i], ND[i], UP[i], org[i]
    return m


def _wp(x, y, z):
    return WC + LXV * x + ND * y + UP * z


def _tape(p, pts, rr):
    for i in range(2, len(pts) - 1, 2):
        t = (pts[i + 1] - pts[i - 1]).normalized()
        o = _zc("tape", (0, 0, 0), rr + 0.0015, 0.012, "plastic_black", 12)
        o.data.transform(_frame(pts[i], t, (0, 0, 1)))
        p.append(o)


def _harness():
    p = []
    E = EXITS
    loom, r1, r2, r3 = "wire_loom", 0.011, 0.0075, 0.0038
    fw = LY.FIREWALL_X
    grom = V((fw, 0.20, 0.662))
    hub = V((1.20, 0.22, 0.74))
    j1 = V((0.80, 0.43, 0.85))

    eng = [E["ecm_a"], E["ecm_a"] + V((-0.012, 0, 0)), V((0.842, 0.30, 0.77)), V((0.840, 0.37, 0.83)), j1, V((0.70, 0.43, 0.838)),
           V((0.60, 0.43, 0.80)), V((0.50, 0.43, 0.76)), V((0.455, 0.47, 0.745)), V((0.45, 0.56, 0.745)), V((0.45, 0.70, 0.745)),
           V((0.45, 0.85, 0.742)), V((0.452, 0.96, 0.735)), V((0.462, 1.03, 0.73)), V((0.48, 1.06, 0.722))]
    p.append(_run("engine_front", eng, r2, loom, 5, 10))
    rr = [j1, V((0.845, 0.50, 0.865)), V((0.852, 0.60, 0.855)), V((0.862, 0.68, 0.785)), V((0.865, 0.80, 0.755)), V((0.865, 0.95, 0.75)),
          V((0.87, 1.04, 0.72)), V((0.905, 1.052, 0.672)), V((0.881, 1.052, 0.651))]
    p.append(_run("engine_rear", rr, r2, loom, 4, 8))

    p.append(_lead(V((0.45, 0.665, 0.745)), E["tps"], r3, via=[V((0.452, 0.678, 0.66)), E["tps"] + V((-0.012, 0, 0.004))]))
    p.append(_lead(V((0.45, 0.81, 0.745)), E["map"], r3, via=[V((0.425, 0.81, 0.70)), V((0.425, 0.81, 0.585)), E["map"] + V((-0.012, 0, 0.003))]))
    low = [V((0.45, 0.865, 0.742)), V((0.425, 0.865, 0.70)), V((0.425, 0.865, 0.52)), V((0.455, 0.86, 0.445)), V((0.52, 0.85, 0.44))]
    p.append(_run("low_branch", low, r3 + 0.001, loom, 4, 8))
    ops = IF["oil_pressure_switch"]
    p.append(_lead(low[-1], V((ops[0] - 0.050, ops[1], ops[2] + 0.012)), r3, via=[V((0.534, 0.835, 0.445))]))
    p.append(_lead(low[-1], E["knock"], r3, via=[V((0.56, 0.84, 0.447))]))
    oi = IF["ocv_intake"]
    oe = V((oi["face_x"] - 0.067, oi["y"], oi["z"]))
    p.append(_lead(V((0.452, 0.97, 0.735)), oe, r3, via=[V((0.50, 1.04, 0.728)), V((0.512, 1.052, 0.665)), oe + V((-0.008, 0, 0.001))]))
    p.append(_lead(eng[-1], E["alt_reg"], r3, via=[V((0.51, 1.04, 0.70)), E["alt_reg"] + V((0, 0, 0.012))]))
    ci = E["cmp_sensor_intake"]
    p.append(_lead(V((0.45, 0.70, 0.745)), ci, r3, via=[V((0.47, 0.69, 0.70)), V((0.50, 0.688, 0.68)), V((0.55, 0.682, 0.665)),
                                                         V((0.60, 0.678, 0.65)), ci + V((-0.008, 0, 0.001))]))
    ce = E["cmp_sensor_exhaust"]
    p.append(_lead(V((0.859, 0.64, 0.80)), ce, r3, via=[V((0.856, 0.655, 0.72)), V((0.835, 0.66, 0.68)), V((0.79, 0.672, 0.678)),
                                                          ce + V((0.004, 0, 0.004))]))
    et = E["ect"]
    p.append(_lead(V((0.862, 0.68, 0.785)), et, r3, via=[V((0.80, 0.678, 0.75)), V((et.x + 0.004, et.y, et.z + 0.014))]))
    coil = _engine_ref()
    p.append(_lead(V((0.863, 0.70, 0.778)), coil + V((0.006, 0, 0)), r3, via=[V((0.80, 0.70, 0.778))]))
    p.append(_lead(V((0.857, 0.62, 0.82)), E["ckp"], r3, via=[V((0.856, 0.655, 0.72)), V((0.866, 0.655, 0.65)), V((0.862, 0.655, 0.56))]))
    p.append(_lead(V((0.865, 0.92, 0.75)), E["electronics.sensor_o2_upstream"], r3, via=[V((0.872, 0.92, 0.765))]))
    p.append(_lead(V((0.865, 0.78, 0.756)), E["electronics.sensor_o2_downstream"], r3, via=[V((0.93, 0.772, 0.73)), E["electronics.sensor_o2_downstream"] + V((0, 0, 0.012))]))
    gb = [V((0.842, 0.30, 0.77)), V((0.835, 0.30, 0.66)), V((0.835, 0.30, 0.57)), V((0.82, 0.37, 0.548)), V((0.818, 0.45, 0.545))]
    p.append(_run("gearbox_branch", gb, r3 + 0.001, loom, 4, 8))
    p.append(_lead(gb[-1], E["backup"], r3, via=[E["backup"] + V((0, 0.008, 0.008))]))
    p.append(_lead(gb[-1], E["vss"], r3, via=[V((0.84, 0.50, 0.535)), V((0.88, 0.53, 0.50))]))

    body = [E["ecm_b"], E["ecm_b"] + V((-0.01, 0, 0)), V((0.842, 0.16, 0.70)), V((0.86, 0.15, 0.668)), V((0.95, 0.18, 0.662)), grom]
    p.append(_run("body_trunk", body, r1, loom, 5, 10))
    fo = E["efb_out"]
    fb = [fo, fo + V((0, 0, -0.012)), V((0.70, 0.125, 0.645)), V((0.80, 0.125, 0.655)), V((0.86, 0.15, 0.668))]
    p.append(_run("fusebox_out", fb, r2, loom, 4, 8))
    p.append(_lead(E["efb_out2"], fb[2], r2, via=[E["efb_out2"] + V((0, 0, -0.012)), V((0.62, 0.13, 0.636))]))
    p.append(_zl("grommet", [(0.012, -0.02), (0.022, -0.012), (0.034, -0.004), (0.034, 0.004), (0.012, 0.006)], "rubber", 28))
    p[-1].data.transform(_frame(grom, (1, 0, 0), (0, 0, 1)))

    bs = E["starter_b"]
    st = [E["batt_st"], E["batt_st"] + V((-0.012, 0, 0)), V((0.443, TP.y + 0.012, 0.80)), V((0.441, 0.40, 0.66)), V((0.455, 0.46, 0.56)),
          V((0.50, 0.485, 0.505)), V((bs.x, bs.y - 0.03, bs.z)), bs]
    p.append(_run("bplus_starter", st, 0.0065, "wire_red", 4, 8))
    p.append(_lead(E["starter_s"], V((0.45, 0.56, 0.745)), 0.0025, "wire_black",
                   via=[E["starter_s"] + V((-0.01, 0, 0)), V((0.48, 0.50, 0.53)), V((0.452, 0.50, 0.62))]))
    fbx = E["efb_bplus"]
    bf = [E["batt_fb"], E["batt_fb"] + V((0, 0, 0.01)), V((TP.x, TP.y - 0.10, 0.866)), V((fbx.x + 0.012, fbx.y + 0.056, 0.845)),
          V((fbx.x + 0.012, fbx.y + 0.016, 0.78)), V((fbx.x + 0.006, fbx.y, fbx.z + 0.02)), fbx]
    p.append(_run("bplus_fusebox", bf, 0.0075, "wire_red", 4, 8))
    ba = E["batt_alt"]
    ab = [E["alt_bplus"], E["alt_bplus"] + V((-0.008, 0, 0.006)), V((0.443, 1.035, 0.62)), V((0.446, 1.00, 0.716)), V((0.446, 0.80, 0.722)),
          V((0.446, 0.56, 0.722)), V((0.446, 0.46, 0.75)), V((0.457, 0.40, 0.84)), V((0.452, 0.345, 0.842)), V((ba.x, ba.y - 0.008, ba.z + 0.004)), ba]
    p.append(_run("bplus_alt", ab, 0.005, "wire_red", 4, 8))

    fr = [V((0.50, 0.43, 0.75)), V((0.44, 0.42, 0.775)), V((0.33, 0.40, 0.78)), V((0.25, 0.47, 0.75)), V((0.20, 0.53, 0.68)),
          V((0.17, 0.56, 0.58))]
    p.append(_run("front_branch", fr, r2, loom, 4, 8))
    p.append(_lead(fr[-1], E["horn"], r3, via=[V((0.165, 0.575, 0.52))]))
    hl = [fr[2], V((0.325, 0.36, 0.79)), V((0.32, 0.33, 0.79))]
    p.append(_run("lamp_l", hl, r3, loom, 4, 8))
    pl, _ = _plug_at(hl[-1], (0, -1, 0), (0, 0, 1), 0.016, 0.02, 0.014)
    p += pl

    cab = [grom, V((1.03, 0.20, 0.68)), V((1.12, 0.21, 0.72)), hub]
    p.append(_run("cabin_trunk", cab, r1, loom, 4, 10))
    p.append(_lead(hub, E["bcm"], r2, via=[V((1.24, 0.22, 0.70))]))
    p.append(_lead(hub, E["ifp"], r2, via=[V((1.27, 0.18, 0.66)), V((1.32, 0.16, 0.61))]))
    p.append(_lead(V((1.27, 0.18, 0.66)), E["obd"], r3, via=[V((1.33, 0.26, 0.60)), V((1.40, 0.31, 0.57))]))
    p.append(_lead(hub, E["clutch"], r3, via=[V((1.19, 0.30, 0.78)), E["clutch"] + V((0.020, 0, 0.012))]))
    pb = IF["pedal_box"]
    stop = V(pb["stop_switch_contact"]) + V((0.099, 0.025, 0.0915))
    p.append(_lead(V((1.20, stop.y, 0.866)), stop, r3, via=[V((stop.x, stop.y, 0.852))]))
    aps = V(pb["aps_connector"]) + V((0.0, 0.0, 0.0115))
    p.append(_lead(V((1.20, aps.y, 0.866)), aps, r3, via=[V((1.12, aps.y, 0.80)), V((1.05, aps.y, 0.72)), aps + V((0, 0, 0.025))]))
    dash = [hub, V((1.20, 0.26, 0.82)), V((1.20, 0.40, 0.866)), V((1.20, 0.60, 0.866)), V((1.20, 0.95, 0.866)), V((1.20, 1.15, 0.862)),
            V((1.22, 1.26, 0.86))]
    p.append(_run("dash_branch", dash, r2, loom, 4, 8))
    p.append(_lead(V((1.20, 0.45, 0.866)), E["cluster"], r3, via=[V((1.30, 0.46, 0.90))]))
    p.append(_lead(V((1.20, 0.75, 0.866)), E["head"], r3, via=[V((1.22, 0.77, 0.89))]))
    im = E["immo"]
    p.append(_lead(V((1.20, 0.50, 0.866)), im, r3, via=[V((1.30, 0.50, 0.80)), V((1.40, 0.50, 0.77)), im - ND * 0.03]))
    for key, y0, mat_, lx in (("clock_b", 0.55, loom, -0.010), ("clock_y", 0.56, K["yellow"], 0.009)):
        c = E[key]
        p.append(_lead(V((1.20, y0, 0.866)), c, r3, mat_,
                       via=[V((1.32, y0, 0.80)), _wp(lx, -0.24, -0.088), _wp(lx, -0.10, -0.088), c - UP * 0.012]))
    ig, ig_out = _ignition_exit()
    p.append(_lead(V((1.20, 0.50, 0.866)), ig, r3, via=[V((1.30, 0.50, 0.80)), ig_out]))
    p.append(_lead(V((1.20, 1.10, 0.864)), E["abag_p"], r3, K["yellow"], via=[V((1.26, 1.32, 0.84))]))
    p.append(_run("srs_branch", [V((1.20, 0.66, 0.866)), V((1.28, 0.655, 0.85)), V((1.345, 0.655, 0.80)), V((1.35, 0.655, 0.52)),
                                 V((1.33, 0.72, 0.43)), V((1.30, 0.79, 0.405)), E["srs"]], 0.006, K["yellow"], 4, 8))

    floor = [V((1.32, 0.16, 0.61)), V((1.35, 0.10, 0.50)), V((1.42, 0.085, 0.32)), V((1.55, 0.085, 0.235)), V((2.20, 0.085, 0.235)),
             V((2.55, 0.09, 0.25)), V((2.64, 0.08, 0.42)), V((2.72, 0.07, 0.60)), V((2.80, 0.075, 0.68)), V((3.00, 0.11, 0.78)),
             V((3.20, 0.18, 0.80)), V((3.28, 0.20, 0.86)), V((3.29, 0.192, 0.875))]
    p.append(_run("floor_branch", floor, r2, loom, 4, 8))
    pl, _ = _plug_at(floor[-1], (0, -1, 0), (0, 0, 1), 0.018, 0.024, 0.016)
    p += pl
    for pts, rr_ in ((eng, r2), (rr, r2), (body, r1), (fb, r2), (fr, r2), (cab, r1), (dash, r2), (floor, r2)):
        _tape(p, pts, rr_)
    return part("electronics.main_wiring_harness", p, "Arnés principal de cableado")


def build():
    _materials()
    EXITS.clear()
    out = [_battery(), _terminals(), _ground_straps(), _alternator(), _starter(), _engine_fuse_box(),
           _interior_fuse_panel(), _horn(), _ecm(), _bcm()]
    out += _engine_sensors()
    for corner, x, y, front, right in (("front_left", LY.FRONT_AXLE_X, LY.WHEEL_Y_LEFT, True, False),
                                       ("front_right", LY.FRONT_AXLE_X, LY.WHEEL_Y_RIGHT, True, True),
                                       ("rear_left", LY.REAR_AXLE_X, LY.WHEEL_Y_LEFT, False, False),
                                       ("rear_right", LY.REAR_AXLE_X, LY.WHEEL_Y_RIGHT, False, True)):
        lado = ("delantero " if front else "trasero ") + ("derecho" if right else "izquierdo")
        out.append(_wss(f"electronics.wheel_speed_sensor_{corner}", f"Sensor de velocidad de rueda {lado} (ABS)", x, y, front, right))
    out += [_srs(), _airbag_driver(), _airbag_passenger(), _clock_spring(), _cluster(), _obd(), _immobilizer(),
            _head_unit(), _clutch_switch(), _antenna()]
    out.append(_harness())
    return out
