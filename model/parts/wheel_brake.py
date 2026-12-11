import math
import bmesh
from lib.geo import lathe, box, cyl, tube, join, shift, mirror_y, polar, mat, _to_obj

TIRE_R = 0.277
DISC_Y = 0.006
HUB_Y = -0.035
FRONT_DISC_R = 0.1205
NUT_A = [math.pi / 4 + k * math.pi / 2 for k in range(4)]


def _polished():
    return mat("wheel_polished", (0.82, 0.83, 0.85), 1.0, 0.16)


def _dark():
    return mat("wheel_dark", (0.030, 0.032, 0.036), 0.1, 0.6)


def _arc(name, profile, a0, a1, material, segs=16):
    bm = bmesh.new()
    rings = []
    for i in range(segs + 1):
        a = a0 + (a1 - a0) * i / segs
        rings.append([bm.verts.new((r * math.cos(a), y, r * math.sin(a))) for r, y in profile])
    n = len(profile)
    for i in range(segs):
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    return _to_obj(name, bm, material)


def _strip(name, p0, p1, w, yf, yb, material, n=5):
    bm = bmesh.new()
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]
    ln = math.hypot(dx, dz)
    px, pz = -dz / ln, dx / ln
    rows = []
    for i in range(n + 1):
        t = i / n
        cx, cz = p0[0] + dx * t, p0[1] + dz * t
        hw = (w[0] + (w[1] - w[0]) * t) / 2
        f = yf[0] + (yf[1] - yf[0]) * t
        b = yb[0] + (yb[1] - yb[0]) * t
        rows.append([bm.verts.new((cx + px * hw, f, cz + pz * hw)), bm.verts.new((cx - px * hw, f, cz - pz * hw)),
                     bm.verts.new((cx - px * hw, b, cz - pz * hw)), bm.verts.new((cx + px * hw, b, cz + pz * hw))])
    for i in range(n):
        for j in range(4):
            j2 = (j + 1) % 4
            bm.faces.new((rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    return _to_obj(name, bm, material)


def _tire():
    half = [
        (0.1785, -0.050), (0.1785, -0.0632), (0.1960, -0.0632), (0.1990, -0.0655), (0.2005, -0.0715),
        (0.2050, -0.0768), (0.2140, -0.0812), (0.2290, -0.0825), (0.2450, -0.0814), (0.2570, -0.0778),
        (0.2650, -0.0724), (0.2700, -0.0660), (0.2722, -0.0600),
    ]
    profile = half + [(0.2722, -0.0390), (0.2700, -0.0370), (0.2700, -0.0310), (0.2722, -0.0290),
                      (0.2722, 0.0290), (0.2700, 0.0310), (0.2700, 0.0370), (0.2722, 0.0390)]
    profile += [(r, -y) for r, y in reversed(half)]
    parts = [lathe("tire", profile, "rubber", 64)]
    top = TIRE_R
    for k in range(52):
        a = k * 2 * math.pi / 52
        b = a + math.pi / 52
        for s in (-1, 1):
            parts.append(box("shoulder", ((top + 0.2690) / 2, s * 0.0505, 0), (top - 0.2690, 0.021, 0.024), "rubber", 0, rot_y=a))
            parts.append(box("mid", ((top + 0.2700) / 2, s * 0.0170, 0), (top - 0.2700, 0.022, 0.028), "rubber", 0, rot_y=b))
            parts.append(box("sipe", ((top + 0.2700) / 2, s * 0.0505, 0), (top - 0.2700, 0.003, 0.036), "rubber", 0, rot_y=b))
    parts.append(lathe("rib", [(0.2700, -0.0045), (top, -0.0045), (top, 0.0045), (0.2700, 0.0045)], "rubber", 64))
    return parts


def _rim():
    polished, dark = _polished(), _dark()
    barrel = [
        (0.1720, -0.0700), (0.1940, -0.0700), (0.1965, -0.0665), (0.1940, -0.0632), (0.1785, -0.0625),
        (0.1785, -0.0480), (0.1600, -0.0360), (0.1600, -0.0040), (0.1785, 0.0080), (0.1785, 0.0625),
        (0.1940, 0.0632), (0.1965, 0.0665), (0.1940, 0.0700), (0.1720, 0.0700), (0.1720, 0.0120),
        (0.1540, -0.0020), (0.1540, -0.0340), (0.1720, -0.0480), (0.1700, -0.0640),
    ]
    parts = [
        lathe("barrel", barrel, dark, 72),
        lathe("lip", [(0.1690, -0.0712), (0.1950, -0.0712), (0.1950, -0.0700), (0.1690, -0.0690)], polished, 72),
        lathe("center", [(0.032, -0.060), (0.078, -0.060), (0.081, -0.056), (0.081, -0.041), (0.032, -0.041)], dark, 48),
        lathe("center_face", [(0.031, -0.0607), (0.077, -0.0607), (0.077, -0.0598), (0.031, -0.0598)], polished, 48),
    ]
    for a in NUT_A:
        for s in (-1, 1):
            r0, r1 = 0.060, 0.172
            p0 = polar(r0, a + s * 0.06)
            p1 = polar(r1, a + s * 0.19)
            parts.append(_strip("spoke", p0, p1, (0.018, 0.027), (-0.0605, -0.0690), (-0.044, -0.056), dark))
            parts.append(_strip("spoke_face", p0, p1, (0.0174, 0.0264), (-0.0612, -0.0697), (-0.0600, -0.0685), polished))
        x, z = polar(0.050, a)
        parts.append(cyl("pocket", (x, -0.0612, z), 0.0145, 0.0012, dark, verts=24))
        parts.append(lathe("seat", [(0.0, -0.062), (0.0125, -0.062), (0.0095, -0.066), (0.0, -0.066)], "steel", 16))
        shift(parts[-1], dx=x, dz=z)
        parts.append(cyl("nut", (x, -0.0705, z), 0.0121, 0.010, "steel", verts=6))
        parts.append(cyl("nut_tip", (x, -0.0765, z), 0.0085, 0.003, "steel", verts=16))
    parts.append(lathe("cap", [(0.0, -0.0672), (0.020, -0.0667), (0.0270, -0.0650), (0.0300, -0.0625), (0.0300, -0.0570),
                               (0.0282, -0.0570), (0.0282, -0.0620), (0.0255, -0.0640), (0.0, -0.0650)], "plastic_black", 48))
    oval = [(0.0185 * math.cos(t), -0.0676, 0.0105 * math.sin(t)) for t in [k * 2 * math.pi / 32 for k in range(33)]]
    parts.append(tube("logo_ring", oval, 0.0009, polished, segs=6))
    return parts


def _disc(radius):
    hat_r = 0.076
    parts = [
        lathe("ring_a", [(hat_r - 0.001, -0.010), (radius, -0.010), (radius, -0.0035), (hat_r - 0.001, -0.0035)], "iron", 72),
        lathe("ring_b", [(hat_r - 0.001, 0.0035), (radius, 0.0035), (radius, 0.010), (hat_r - 0.001, 0.010)], "iron", 72),
    ]
    mid = (hat_r + 0.004 + radius - 0.003) / 2
    for k in range(30):
        parts.append(box("vane", (mid, 0, 0), (radius - hat_r - 0.007, 0.007, 0.004), "iron", 0, rot_y=k * 2 * math.pi / 30))
    parts.append(lathe("hat", [(hat_r, -0.010), (hat_r, -0.047), (0.033, -0.047), (0.033, -0.041),
                               (hat_r - 0.007, -0.041), (hat_r - 0.007, -0.010)], "iron"))
    return parts


def _hub():
    parts = [
        lathe("flange", [(0.013, 0.0), (0.062, 0.0), (0.062, 0.012), (0.036, 0.012), (0.036, 0.060), (0.013, 0.060)], "steel"),
        lathe("boss", [(0.013, -0.020), (0.030, -0.020), (0.030, 0.0), (0.013, 0.0)], "steel"),
        cyl("axle_nut", (0, -0.022, 0), 0.016, 0.008, "steel", verts=6),
    ]
    for a in NUT_A:
        x, z = polar(0.050, a)
        parts.append(cyl("stud", (x, -0.020, z), 0.006, 0.040, "steel", verts=16))
    return parts


def _pad(dx, y_plate, y_fric, half):
    return [
        box("plate", (0.106 + dx, y_plate, 0), (0.044, 0.005, 2 * half + 0.012), "backing", 0.002),
        box("fric", (0.106 + dx, y_fric, 0), (0.038, 0.010, 2 * half), "friction", 0.002),
        box("ear1", (0.106 + dx, y_plate, half + 0.010), (0.016, 0.005, 0.012), "backing", 0.001),
        box("ear2", (0.106 + dx, y_plate, -half - 0.010), (0.016, 0.005, 0.012), "backing", 0.001),
    ]


def _caliper(dx, half, t):
    z = half + 0.014
    return [
        box("bridge", (0.136 + dx, 0.004, 0), (0.016, 0.086 + t, 2 * half), "caliper", 0.005),
        box("fingers", (0.106 + dx, -0.030 - t / 2, 0), (0.056, 0.012, 2 * half - 0.010), "caliper", 0.004),
        box("housing", (0.108 + dx, 0.036 + t / 2, 0), (0.056, 0.016, 2 * half), "caliper", 0.005),
        cyl("piston", (0.104 + dx, 0.058 + t / 2, 0), 0.028, 0.040, "caliper", verts=40),
        box("arm1", (0.106 + dx, 0.0, z), (0.054, 0.062 + t, 0.014), "iron", 0.004),
        box("arm2", (0.106 + dx, 0.0, -z), (0.054, 0.062 + t, 0.014), "iron", 0.004),
        cyl("pin1", (0.126 + dx, 0.052 + t / 2, z - 0.004), 0.007, 0.034, "steel", verts=6),
        cyl("pin2", (0.126 + dx, 0.052 + t / 2, -z + 0.004), 0.007, 0.034, "steel", verts=6),
        cyl("bleeder", (0.118 + dx, 0.066 + t / 2, half * 0.7), 0.004, 0.022, "steel", verts=12, axis="Z"),
        cyl("hose", (0.104 + dx, 0.090 + t / 2, 0), 0.006, 0.030, "rubber", verts=16),
    ]


def _drum():
    profile = [
        (0.033, -0.041), (0.084, -0.041), (0.094, -0.0395), (0.100, -0.0340), (0.1010, -0.0260),
        (0.1050, -0.0225), (0.1050, -0.0185), (0.1010, -0.0150), (0.1010, -0.0070), (0.1050, -0.0035),
        (0.1050, 0.0005), (0.1010, 0.0040), (0.1010, 0.0100), (0.1040, 0.0110), (0.1040, 0.0150),
        (0.0900, 0.0150), (0.0900, -0.0290), (0.0840, -0.0350), (0.0330, -0.0350),
    ]
    parts = [lathe("drum", profile, "iron", 72)]
    for k in range(2):
        x, z = polar(0.072, math.pi / 2 * k)
        parts.append(cyl("screw", (x, -0.0415, z), 0.0045, 0.002, "steel", verts=12))
    return parts


def _shoe_arcs():
    gap_top, gap_bot = 0.32, 0.26
    return [(math.pi / 2 + gap_top, 3 * math.pi / 2 - gap_bot), (-math.pi / 2 + gap_bot, math.pi / 2 - gap_top)]


def _shoes():
    parts = []
    for a0, a1 in _shoe_arcs():
        parts.append(_arc("lining", [(0.0850, -0.0255), (0.0890, -0.0255), (0.0890, 0.0015), (0.0850, 0.0015)],
                          a0 + 0.06, a1 - 0.06, "friction", 20))
        parts.append(_arc("table", [(0.0815, -0.0270), (0.0850, -0.0270), (0.0850, 0.0030), (0.0815, 0.0030)],
                          a0, a1, "backing", 20))
        parts.append(_arc("web", [(0.0660, -0.0140), (0.0815, -0.0140), (0.0815, -0.0100), (0.0660, -0.0100)],
                          a0, a1, "backing", 20))
    p_tl, p_tr = polar(0.072, math.pi / 2 + 0.40), polar(0.072, math.pi / 2 - 0.40)
    p_bl, p_br = polar(0.074, 3 * math.pi / 2 - 0.34), polar(0.074, -math.pi / 2 + 0.34)
    coil = []
    n = 40
    for i in range(n + 1):
        t = i / n
        x = p_tl[0] + (p_tr[0] - p_tl[0]) * t
        zc = p_tl[1] - 0.012
        ang = t * 14 * math.pi
        coil.append((x, -0.006 + 0.0035 * math.cos(ang), zc + 0.0035 * math.sin(ang)))
    parts.append(tube("spring_top", coil, 0.0009, "steel", segs=6, caps=False))
    parts.append(tube("hook_tl", [(p_tl[0], -0.006, p_tl[1] - 0.012), (p_tl[0], -0.010, p_tl[1])], 0.0012, "steel", 6))
    parts.append(tube("hook_tr", [(p_tr[0], -0.006, p_tr[1] - 0.012), (p_tr[0], -0.010, p_tr[1])], 0.0012, "steel", 6))
    coil = []
    for i in range(n + 1):
        t = i / n
        x = p_bl[0] + (p_br[0] - p_bl[0]) * t
        ang = t * 10 * math.pi
        coil.append((x, -0.006 + 0.003 * math.cos(ang), p_bl[1] + 0.010 + 0.003 * math.sin(ang)))
    parts.append(tube("spring_bot", coil, 0.0009, "steel", segs=6, caps=False))
    parts.append(box("strut", (0.0, -0.016, 0.052), (0.118, 0.004, 0.008), "steel", 0.001))
    parts.append(box("adjuster", (0.012, -0.016, 0.052), (0.022, 0.009, 0.009), "steel", 0.001))
    parts.append(box("pb_lever", (-0.052, -0.005, 0.0), (0.008, 0.004, 0.110), "backing", 0.001))
    for a0, a1 in _shoe_arcs():
        x, z = polar(0.074, (a0 + a1) / 2)
        parts.append(cyl("hold_pin", (x, 0.001, z), 0.0025, 0.034, "steel", verts=10))
        parts.append(cyl("hold_cup", (x, -0.0160, z), 0.0055, 0.003, "steel", verts=12))
    plate = [(0.040, 0.0160), (0.060, 0.0160), (0.066, 0.0140), (0.094, 0.0140), (0.1000, 0.0110),
             (0.1075, 0.0100), (0.1080, 0.0130), (0.1010, 0.0200), (0.070, 0.0200), (0.064, 0.0220),
             (0.058, 0.0220), (0.058, 0.0262), (0.040, 0.0262)]
    parts.append(lathe("backing_plate", plate, "paint_black", 72))
    parts.append(box("anchor", (0.0, -0.004, -0.078), (0.034, 0.036, 0.012), "iron", 0.002))
    parts.append(cyl("grommet", (-0.040, 0.0205, -0.060), 0.007, 0.006, "rubber", verts=16))
    return parts


def _wheel_cylinder():
    zc = 0.0765
    return [
        cyl("body", (0.0, -0.010, zc), 0.0095, 0.034, "iron", verts=24, axis="X"),
        cyl("boot_l", (-0.0195, -0.010, zc), 0.0085, 0.005, "rubber", verts=20, axis="X"),
        cyl("boot_r", (0.0195, -0.010, zc), 0.0085, 0.005, "rubber", verts=20, axis="X"),
        cyl("push_l", (-0.0235, -0.010, zc), 0.004, 0.006, "steel", verts=12, axis="X"),
        cyl("push_r", (0.0235, -0.010, zc), 0.004, 0.006, "steel", verts=12, axis="X"),
        box("mount", (0.0, 0.0045, zc + 0.002), (0.028, 0.019, 0.016), "iron", 0.002),
        cyl("inlet", (-0.007, 0.030, zc + 0.003), 0.0055, 0.022, "iron", verts=12),
        cyl("pipe_nut", (-0.007, 0.043, zc + 0.003), 0.0055, 0.006, "steel", verts=6),
        cyl("bleeder", (0.008, 0.030, zc + 0.003), 0.0035, 0.024, "steel", verts=10),
        cyl("bleeder_cap", (0.008, 0.043, zc + 0.003), 0.0045, 0.004, "rubber", verts=12),
    ]


def build_corner(corner, center, right, front):
    wheel = _tire() + _rim()
    if front:
        radius = FRONT_DISC_R
        dx = radius - 0.128
        half, t = 0.045, 0.020
        yo = t / 2 + 0.0125
        groups = {
            f"brakes.{corner}.disc": (_disc(radius), DISC_Y),
            f"brakes.{corner}.pads": (_pad(dx, -yo, -yo + 0.0075, half) + _pad(dx, yo, yo - 0.0075, half), DISC_Y),
            f"brakes.{corner}.caliper": (_caliper(dx, half, t - 0.022), DISC_Y),
        }
    else:
        groups = {
            f"brakes.{corner}.drum": (_drum(), 0.0),
            f"brakes.{corner}.shoes": (_shoes(), 0.0),
            f"brakes.{corner}.wheel_cylinder": (_wheel_cylinder(), 0.0),
        }
    groups = {f"wheels.{corner}.wheel_tire": (wheel, 0.0), **groups,
              f"axles.{corner}.wheel_hub_bearing": (_hub(), HUB_Y)}
    out = []
    for name, (parts, dy) in groups.items():
        for p in parts:
            shift(p, dy=dy)
            if right:
                mirror_y(p)
        o = join(name, parts)
        o.location = center
        o["system"] = name.split(".")[0]
        out.append(o)
    return out
