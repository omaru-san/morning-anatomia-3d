import math
import numpy as np
from mathutils import Vector as V, Matrix
from lib.geo import lathe, box, cyl, tube, curve, part, mat
from parts.drivetrain_steering import W, along, beam
from parts import body_v2 as BV
import layout

C = layout.CONTROLS
IN = layout.INTERIOR
CY = layout.W / 2


def M(name, color, metallic=0.0, rough=0.55):
    return mat(name, color, metallic, rough)


def frame(n, t):
    n = V(n).normalized()
    t = (V(t) - n * V(t).dot(n)).normalized()
    return t, n.cross(t), n


def put(objs, origin, ex, ey, ez):
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = ex[i], ey[i], ez[i], origin[i]
    for o in objs:
        o.data.transform(m)
    return objs


def along_z(name, profile, material, segs=24):
    o = lathe(name, profile, material, segs)
    o.data.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    return o


def _info(pid):
    return layout.parts(pid.split(".")[0]).get(pid, {}).get("nombre_es")


def _switch_body(side, material):
    S = C["column_switch"]
    (s0, s1), (r0, r1), hh = S["s"], S["r"], S["half_height"]
    return W(box("switch_body", (side * (r0 + r1) / 2, -(s0 + s1) / 2, 0.0), (r1 - r0, s1 - s0, 2 * hh), material, 0.004))


def _stalk(side, body_m, lever_m, ring_m, ring_names):
    S = C["stalk"]
    r0 = C["column_switch"]["r"][1]
    d = V(S["dir"])
    d.x *= side
    d.normalize()
    o = V((side * (r0 - 0.002), -S["s"], 0.0))
    L, r = S["length"], S["r"]
    p = [_switch_body(side, body_m)]
    p.append(W(along("lever", [(0.0001, 0.0), (r * 1.25, 0.0), (r, 0.03), (r * 0.9, L * 0.55), (0.0001, L * 0.55)], lever_m, o, d, 16)))
    a, b = L * 0.55, L * 0.80
    p.append(W(along(ring_names[0], [(0.0001, a), (r * 1.45, a), (r * 1.45, b), (0.0001, b)], ring_m, o, d, 16)))
    p.append(W(along(ring_names[1], [(0.0001, b), (r * 1.3, b), (r * 1.3, L - 0.006), (r * 0.8, L), (0.0001, L)], lever_m, o, d, 16)))
    up = V((0, 0, 1))
    mk = o + d * ((a + b) / 2) + up * (r * 1.45)
    p.append(W(box("index_mark", tuple(mk), (0.004, 0.004, 0.0015), "plastic_white", 0.0005)))
    return p


def light_stalk():
    return _stalk(1, M("ctl_switch_body", (0.06, 0.06, 0.065)), M("ctl_light_stalk", (0.09, 0.09, 0.10), 0.0, 0.5),
                  M("ctl_light_ring", (0.18, 0.17, 0.12), 0.0, 0.45), ("headlamp_ring", "fog_ring"))


def wiper_stalk():
    return _stalk(-1, M("ctl_switch_body_r", (0.065, 0.06, 0.06)), M("ctl_wiper_stalk", (0.10, 0.10, 0.12), 0.0, 0.5),
                  M("ctl_wiper_ring", (0.12, 0.15, 0.20), 0.0, 0.45), ("intermittent_ring", "rear_wiper_knob"))


def _key_axis():
    G = C["ignition"]
    d = V((-G["key_tilt"], 1.0, 0.0)).normalized()
    cx, _, cz = G["center"]
    base = V((cx, -G["key_base_s"], cz))
    t = (G["key_base_s"] - G["key_face_s"])
    return base, d, t


def ignition_switch():
    G = C["ignition"]
    body = M("ctl_ignition_body", (0.42, 0.43, 0.45), 0.7, 0.5)
    cx, s, cz = G["center"]
    sx, ss, sz = G["size"]
    p = [W(box("lock_housing", (cx, -s, cz), (sx, ss, sz), body, 0.005))]
    (c0, c1), (q0, q1) = G["clamp_s"], G["clamp_r"]
    p.append(W(lathe("column_clamp", [(q0, -c0), (q1, -c0), (q1, -c1), (q0, -c1)], body, 28)))
    p.append(W(box("clamp_web", (cx * 0.62, -(c0 + c1) / 2, cz * 0.62), (0.018, c1 - c0, 0.016), body, 0.003)))
    base, d, t = _key_axis()
    kr = G["key_r"]
    p.append(W(along("key_cylinder", [(0.0001, -0.004), (kr, -0.004), (kr, t - 0.004), (0.0001, t - 0.004)], "steel", base, d, 20)))
    p.append(W(along("bezel", [(kr - 0.001, t - 0.004), (kr + 0.005, t - 0.004), (kr + 0.005, t - 0.001), (kr + 0.003, t), (kr - 0.001, t)],
                     M("ctl_ignition_bezel", (0.75, 0.76, 0.78), 1.0, 0.2), base, d, 20)))
    face = base + d * t
    p.append(W(beam("key_slot", face - V((0, 0, 0.006)), face + V((0, 0, 0.006)), 0.0025, 0.0006, "plastic_black", up=tuple(d))))
    (w0, w1), wr = G["switch_s"], G["switch_r"]
    p.append(W(along("electric_switch", [(0.0001, -w0), (wr, -w0), (wr, -w1 + 0.003), (wr - 0.003, -w1), (0.0001, -w1)],
                     M("ctl_ignition_switch", (0.10, 0.10, 0.11), 0.0, 0.5), V((cx, 0, cz)), V((0, 1, 0)), 20)))
    p.append(W(box("connector", (cx - 0.006, -w1 - 0.009, cz - 0.004), (0.018, 0.018, 0.014), "plastic_white", 0.002)))
    return p


def immobilizer_antenna():
    A = C["antenna"]
    base, d, t = _key_axis()
    (a0, a1), (r0, r1) = A["s"], A["r"]
    k = C["ignition"]["key_base_s"]
    y0, y1 = k - a1, k - a0
    p = [W(along("bobbin", [(r0, y0), (r1, y0), (r1, y1), (r0, y1)], M("ctl_antenna_bobbin", (0.08, 0.08, 0.09)), base, d, 24)),
         W(along("coil", [(r1, y0 + 0.002), (r1 + 0.0012, y0 + 0.002), (r1 + 0.0012, y1 - 0.002), (r1, y1 - 0.002)], "copper", base, d, 24))]
    side = V((-1, 0, 0))
    c = base + d * ((y0 + y1) / 2) + side * (r1 + 0.003)
    p.append(W(box("connector", tuple(c + side * 0.004), (0.010, 0.008, 0.008), "plastic_black", 0.0015)))
    p.append(W(tube("lead", [c + side * 0.008, c + side * 0.012 + V((0, -0.01, 0)), c + side * 0.010 + V((0, -0.035, 0.004))],
                    0.0012, "wire_black", segs=6)))
    return p


def mdps_ecu():
    E = C["mdps_ecu"]
    x, y, z = E["center"]
    sx, sy, sz = E["size"]
    silver = M("ctl_mdps_ecu", (0.66, 0.68, 0.70), 0.85, 0.38)
    return [W(box("ecu_case", (x, y, z), (sx, sy, sz), silver, 0.004)),
            W(box("ecu_cover", (x + sx / 2 + 0.002, y, z), (0.004, sy - 0.01, sz - 0.01), "plastic_black", 0.002)),
            W(box("ecu_plug", (x + sx / 2 + 0.017, y + 0.025, z - 0.015), (0.028, 0.022, 0.030), "plastic_black", 0.002)),
            W(box("ecu_plug", (x + sx / 2 + 0.017, y - 0.025, z - 0.015), (0.028, 0.022, 0.030), "plastic_black", 0.002))]


def _spot(key):
    q = (IN["dash"] if key == "hazard" else IN["console"])[key]
    return V((q["x"], q["y"], q["z"])), V(q.get("normal", C[key + "_normal"])).normalized()


def hazard_switch():
    c, n = _spot("hazard")
    H = C["hazard"]
    ex, ey, ez = frame(n, (0, 1, 0))
    red = M("ctl_hazard_red", (0.70, 0.05, 0.04), 0.0, 0.35)
    bw, bh, bd = H["button"]
    hw, hh, hd = H["housing"]
    p = [box("button", (0, 0, -bd / 2), (bw, bh, bd), red, 0.003),
         box("housing", (0, 0, -bd - hd / 2), (hw, hh, hd), "plastic_black", 0.002)]
    tri = [V((0.0, 0.006, 0.0)), V((0.0052, -0.003, 0.0)), V((-0.0052, -0.003, 0.0)), V((0.0, 0.006, 0.0))]
    p.append(tube("symbol", tri, 0.0009, "plastic_white", segs=4, caps=False))
    return put(p, c, ex, ey, ez)


def flasher_unit():
    c, n = _spot("hazard")
    F = C["flasher"]
    o = c + V(F["offset"])
    sx, sy, sz = F["size"]
    body = M("ctl_flasher", (0.05, 0.22, 0.32), 0.0, 0.5)
    p = [box("case", tuple(o), (sx, sy, sz), body, 0.003),
         box("label", tuple(o + V((sx / 2 + 0.0004, 0, 0.004))), (0.0008, sy * 0.7, sz * 0.4), "plastic_white", 0),
         box("socket", tuple(o - V((0, 0, sz / 2 + 0.006))), (sx + 0.004, sy + 0.004, 0.012), "plastic_black", 0.002)]
    a = o - V((0, 0, sz / 2 + 0.012))
    route = [a + V((0, 0, 0.002)), a + V((-0.01, 0, -0.008)), a + V((-0.05, 0, -F["wire_drop"]))]
    p.append(tube("wire", curve(route, 4), 0.0025, "wire_loom", segs=6))
    return p


def cigarette_lighter():
    c, n = _spot("lighter")
    ex, ey, ez = frame(n, (0, 1, 0))
    chrome = M("ctl_lighter_chrome", (0.80, 0.81, 0.83), 1.0, 0.18)
    p = [along_z("socket", [(0.0001, -0.060), (0.0112, -0.060), (0.0112, -0.0025), (0.0135, -0.0025), (0.0135, 0.0), (0.0001, 0.0)],
                 "steel", 24),
         along_z("knob", [(0.0001, 0.0), (0.0105, 0.0), (0.0105, 0.010), (0.009, 0.012), (0.0001, 0.012)],
                 M("ctl_lighter_knob", (0.06, 0.06, 0.065), 0.0, 0.4), 20),
         along_z("ring", [(0.0106, 0.0002), (0.0122, 0.0002), (0.0122, 0.0022), (0.0106, 0.0022)], chrome, 20),
         box("connector", (0, 0, -0.066), (0.016, 0.012, 0.012), "plastic_white", 0.002)]
    return put(p, c, ex, ey, ez)


def blower_resistor():
    R = C["blower_resistor"]
    m = V(R["mount"])
    sx, sy, sz = R["size"]
    body = M("ctl_blower_resistor", (0.55, 0.38, 0.18), 0.0, 0.6)
    p = [box("flange", tuple(m - V((0, 0, sz / 2))), (sx, sy, sz), body, 0.001),
         box("body", tuple(m - V((0, 0, sz + 0.006))), (sx * 0.62, sy * 0.7, 0.012), body, 0.002),
         box("connector", tuple(m - V((0.004, 0, sz + 0.018))), (0.022, 0.014, 0.012), "plastic_grey", 0.002)]
    for dx in (-1, 1):
        p.append(cyl("screw", tuple(m - V((-dx * (sx / 2 - 0.005), 0, sz + 0.0015))), 0.0028, 0.003, "steel", verts=8, axis="Z"))
    return p


def pressure_switch():
    P = C["pressure_switch"]
    m = V(P["mount"])
    t = (V(P["line_next"]) - V(P["line_prev"])).normalized()
    away = V(P["away"])
    n = (away - t * away.dot(t)).normalized()
    side = t.cross(n)
    r = P["line_r"]
    alu = M("ctl_pressure_switch", (0.78, 0.74, 0.55), 0.8, 0.35)
    p = [along_z("saddle", [(0.0001, r * 0.9), (0.0085, r * 0.9), (0.0085, r + 0.006), (0.0001, r + 0.006)], "aluminium", 16),
         along_z("hex", [(0.0001, r + 0.006), (0.0105, r + 0.006), (0.0105, r + 0.016), (0.0001, r + 0.016)], alu, 6),
         along_z("body", [(0.0001, r + 0.016), (0.0085, r + 0.016), (0.0085, r + 0.034), (0.0001, r + 0.034)], alu, 16),
         box("connector", (0, 0, r + 0.042), (0.016, 0.012, 0.014), M("ctl_pressure_plug", (0.12, 0.12, 0.13), 0.0, 0.5), 0.002)]
    return put(p, m, t, side, n)


def _ground(xz, cable_dir, right):
    G = C["grounds"]
    Q = BV.side_points([xz], left=not right, offset=0.0)
    N = BV.normal(Q)
    q, nout = V(Q[0]), V(N[0])
    n = -nout
    o = q + n * G["inset"]
    ex, ey, ez = frame(n, cable_dir)
    e0, e1 = G["eye_r"]
    cr, cl = G["cable_r"], G["cable_len"]
    tin = M("ctl_ground_lug", (0.72, 0.66, 0.50), 0.9, 0.35)
    p = [along_z("eye", [(e0, -0.004), (e1, -0.004), (e1, -0.0025), (e0, -0.0025)], tin, 12),
         box("tongue", (e1 + 0.008, 0, -0.00325), (0.018, 0.010, 0.0015), tin, 0.0004),
         along_z("washer", [(0.0001, -0.0025), (e1 - 0.001, -0.0025), (e1 - 0.001, -0.0010), (0.0001, -0.0010)], "zinc", 12),
         along_z("bolt", [(0.0001, -0.0045), (0.0040, -0.0045), (0.0040, -0.0010), (0.0068, -0.0010), (0.0068, 0.0040), (0.0001, 0.0040)],
                 "steel", 6)]
    x0 = e1 + 0.012
    zc = -0.0025 + cr + 0.0012
    p.append(tube("crimp", [V((x0, 0, zc)), V((x0 + 0.012, 0, zc))], cr + 0.0012, tin, segs=8))
    p.append(tube("cable", curve([(x0 + 0.010, 0, zc), (x0 + cl * 0.5, 0, zc + 0.003), (x0 + cl, 0, zc + 0.012)], 3), cr,
                  M("ctl_ground_cable", (0.02, 0.02, 0.02), 0.0, 0.6), segs=6))
    return put(p, o, ex, ey, ez)


def grounds():
    G = C["grounds"]
    out = []
    for zone in ("front", "dash", "floor", "rear"):
        Z = G[zone]
        for side, right in (("left", False), ("right", True)):
            pid = f"electrical.ground_{zone}_{side}"
            out.append(part(pid, _ground(Z["xz"], Z["cable_dir"], right), _info(pid)))
    return out


def build():
    groups = {
        "electrical.ignition_switch": ignition_switch(),
        "electronics.immobilizer_antenna": immobilizer_antenna(),
        "steering.mdps_ecu": mdps_ecu(),
        "lighting.light_switch_stalk": light_stalk(),
        "body.wiper_switch_stalk": wiper_stalk(),
        "lighting.hazard_switch": hazard_switch(),
        "lighting.flasher_unit": flasher_unit(),
        "electrical.cigarette_lighter": cigarette_lighter(),
        "hvac.blower_resistor": blower_resistor(),
        "hvac.pressure_switch": pressure_switch(),
    }
    out = [part(pid, pieces, _info(pid)) for pid, pieces in groups.items()]
    return out + grounds()
