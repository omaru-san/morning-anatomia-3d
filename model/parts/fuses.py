import math
from mathutils import Matrix, Vector
import layout as LY
from lib.geo import box, cyl, part, mat

FZ = LY.FUSES
MINI_RGB = {5: (0.70, 0.55, 0.35), 7.5: (0.45, 0.28, 0.15), 10: (0.85, 0.10, 0.08), 15: (0.10, 0.30, 0.85),
            20: (0.95, 0.80, 0.10), 25: (0.90, 0.90, 0.86), 30: (0.10, 0.65, 0.20)}
CART_RGB = {20: (0.10, 0.30, 0.85), 25: (0.90, 0.90, 0.86), 30: (0.95, 0.45, 0.65), 40: (0.10, 0.60, 0.25),
            50: (0.80, 0.10, 0.08), 60: (0.95, 0.80, 0.10)}
K = {}


def _materials():
    K.clear()
    K.update(
        relay=mat("fz_relay", (0.02, 0.02, 0.022), 0.0, 0.45),
        relay_mark=mat("fz_relay_mark", (0.75, 0.75, 0.72), 0.0, 0.5),
        window=mat("fz_window", (0.86, 0.89, 0.92), 0.0, 0.08),
        multi=mat("fz_multi", (0.16, 0.16, 0.17), 0.0, 0.5),
        carrier=mat("fz_carrier", (0.88, 0.87, 0.82), 0.0, 0.45),
        base=mat("fz_cart_base", (0.05, 0.05, 0.055), 0.0, 0.55),
    )


def _amp_mat(table, prefix, amps):
    return mat(f"fz_{prefix}_{amps}", table.get(amps, (0.6, 0.6, 0.6)), 0.0, 0.35)


def _name(fid):
    pid = "fuses." + fid
    try:
        return pid, LY.info(pid)["nombre_es"]
    except KeyError:
        return pid, pid


def _frame(origin, z, x):
    z = Vector(z).normalized()
    x = Vector(x)
    x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = x[i], y[i], z[i], origin[i]
    return m


def _xf(ps, m):
    for o in ps:
        o.data.transform(m)
    return ps


def mini(fid, origin, out_dir, long_dir, amps):
    d = FZ["mini"]
    body = _amp_mat(MINI_RGB, "mini", amps)
    g, hd = d["gap"], d["head"]
    p = [box("leg", (s * d["leg_dx"], 0, g / 2), (d["leg_w"], d["leg_t"], g), "zinc", 0) for s in (-1, 1)]
    p.append(box("body", (0, 0, g + hd / 2), (d["w"], d["t"], hd), body, 0))
    p.append(box("grip", (0, 0, g + hd + d["grip"] / 2), (d["w"] * 0.9, d["t"], d["grip"]), body, 0))
    _xf(p, _frame(Vector(origin) + Vector(out_dir) * FZ["seat_gap"], out_dir, long_dir))
    pid, nombre = _name(fid)
    return part(pid, p, nombre)


def cartridge(fid, center, amps):
    d = FZ["cartridge"]
    x, y, z = center
    z += FZ["seat_gap"]
    l, w, h, b = d["l"], d["w"], d["h"], d["base"]
    p = [box("base", (x, y, z + b / 2), (w, l, b), K["base"], 0),
         box("body", (x, y, z + b + (h - b) / 2), (w, l, h - b), _amp_mat(CART_RGB, "cart", amps), 0.0008),
         box("window", (x, y, z + h + 0.0003), (d["win"][1], d["win"][0], 0.0006), K["window"], 0)]
    pid, nombre = _name(fid)
    return part(pid, p, nombre)


def relay(fid, origin, out_dir, up_dir):
    d = FZ["relay"]
    s, h, lift = d["s"], d["h"], d["lift"]
    lw, lt = d["leg"]
    p = [box("leg", (sx * d["leg_dx"], sy * d["leg_dx"], lift / 2), (lw, lt, lift), "brass", 0)
         for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1))]
    p.append(box("body", (0, 0, lift + h / 2), (s, s, h), K["relay"], 0.0012))
    p.append(box("top_mark", (0, s * 0.18, lift + h + 0.0002), (s * 0.55, s * 0.22, 0.0004), K["relay_mark"], 0))
    _xf(p, _frame(Vector(origin) + Vector(out_dir) * FZ["seat_gap"], out_dir, up_dir))
    pid, nombre = _name(fid)
    return part(pid, p, nombre)


def engine_uv(u, v, z=None):
    ox, oy = FZ["engine"]["origin"]
    return (ox + v, oy - u, FZ["engine"]["deck_z"] if z is None else z)


def grid_cells(g):
    skip = set(tuple(s) for s in g.get("skip", ()))
    used = {(r, c): (fid, a) for fid, (r, c, a) in g["cells"].items()}
    for r in range(1, g["rows"] + 1):
        for c in range(1, g["cols"] + 1):
            if (r, c) in skip:
                continue
            fid, amps = used.get((r, c), (None, None))
            yield fid, amps, g["u0"] + (c - 1) * g["du"], g["v0"] + (r - 1) * g["dv"]


def interior_yz(fila, col):
    I = FZ["interior"]
    return I["y_first"] + (fila - 1) * I["pitch_y"], I["z_first"] + (col - 1) * I["pitch_z"]


def interior_cells():
    I = FZ["interior"]
    M = I["memory"]
    used = {(f, c): (fid, a) for fid, (f, c, a) in I["cells"].items()}
    for f in range(1, I["filas"] + 1):
        for c in range(1, I["cols"] + 1):
            if M["filas"][0] <= f <= M["filas"][1] and M["cols"][0] <= c <= M["cols"][1]:
                continue
            fid, amps = used.get((f, c), (None, None))
            y, z = interior_yz(f, c)
            yield fid, amps, y, z


def memory_center():
    M = FZ["interior"]["memory"]
    ys = [interior_yz(f, M["cols"][0])[0] for f in M["filas"]]
    zs = [interior_yz(M["filas"][0], c)[1] for c in M["cols"]]
    return sum(ys) / 2, sum(zs) / 2


def _interior():
    I = FZ["interior"]
    fx = I["face_x"]
    sg = FZ["seat_gap"]
    out = []
    for fid, amps, y, z in interior_cells():
        if fid:
            out.append(mini(fid, (fx, y, z), (1, 0, 0), (0, 0, 1), amps))
    M = I["memory"]
    yc, zc = memory_center()
    dep = M["depth"]
    sy, sz = M["size"]
    tw, th, td = M["tab"]
    p = [box("carrier", (fx + sg + dep / 2, yc, zc), (dep, sy, sz), K["carrier"], 0.0006),
         box("pull_tab", (fx + sg + dep + td / 2, yc, zc + sz / 2 - th / 2), (td, tw * 2, th * 0.5), K["carrier"], 0.0004)]
    pid, nombre = _name(M["id"])
    out.append(part(pid, p, nombre))
    for fid, (fila, amps) in M["fuses"].items():
        y = interior_yz(fila, M["cols"][0])[0]
        out.append(mini(fid, (fx + sg + dep, y, zc - 0.0015), (1, 0, 0), (0, 0, 1), amps))
    R = I["relays"]
    for fid, z in zip(R["ids"], R["z"]):
        out.append(relay(fid, (fx, R["y"], z), (1, 0, 0), (0, 0, 1)))
    return out


def multifuse_parts():
    E = FZ["engine"]["multifuse"]
    (u0, u1), (v0, v1) = E["u"], E["v"]
    half = (v1 - v0) / 2
    for fid, (k, amps) in E["parts"].items():
        yield fid, amps, (u0, u1), (v0 + k * half, v0 + (k + 1) * half)


def _multifuse(fid, amps, us, vs):
    E = FZ["engine"]["multifuse"]
    t = E["thick"]
    z = FZ["engine"]["deck_z"] + FZ["seat_gap"]
    uc, vc = (us[0] + us[1]) / 2, (vs[0] + vs[1]) / 2
    lu, lv = us[1] - us[0], vs[1] - vs[0] - 0.001
    cx, cy, _ = engine_uv(uc, vc)
    p = [box("body", (cx, cy, z + t / 2), (lv, lu, t), K["multi"], 0.0008),
         box("window", (cx, cy + lu * 0.08, z + t + 0.0003), (lv * 0.45, lu * 0.55, 0.0006), K["window"], 0),
         box("amp_band", (cx, cy + lu * 0.08, z + t + 0.0007), (lv * 0.12, lu * 0.55, 0.0003),
             _amp_mat(CART_RGB, "multi", amps), 0)]
    sx, sy, _ = engine_uv(us[1] - 0.0055, vc)
    p.append(cyl("stud", (sx, sy, z + t + 0.003), 0.0025, 0.006, "steel", 8, "Z"))
    p.append(cyl("nut", (sx, sy, z + t + 0.0015), 0.0048, 0.003, "zinc", 6, "Z"))
    pid, nombre = _name(fid)
    return part(pid, p, nombre)


def _engine():
    out = []
    for fid, amps, us, vs in multifuse_parts():
        out.append(_multifuse(fid, amps, us, vs))
    for g in FZ["engine"]["grids"].values():
        for fid, amps, u, v in grid_cells(g):
            if not fid:
                continue
            c = engine_uv(u, v)
            if g["kind"] == "mini":
                out.append(mini(fid, c, (0, 0, 1), (1, 0, 0), amps))
            elif g["kind"] == "cartridge":
                out.append(cartridge(fid, c, amps))
            else:
                out.append(relay(fid, c, (0, 0, 1), (1, 0, 0)))
    return out


def battery_ams_seat():
    A = FZ["battery"]["ams"]
    tp = Vector(LY.INTERFACES["battery_terminal_pos"])
    _, hi = LY.bounds("electrical.battery")
    top = hi[2] + 0.004 + 0.030
    return Vector((tp.x + A["dx"], tp.y, top + A["holder"][2]))


def _battery():
    A = FZ["battery"]["ams"]
    c = battery_ams_seat() + Vector((0, 0, FZ["seat_gap"]))
    l, w, h = A["body"]
    body = _amp_mat(MINI_RGB, "mini", A["amps"])
    p = [box("tab", (c.x + s * (l / 2 + 0.002), c.y, c.z + 0.0006), (0.004, w * 0.8, 0.0012), "zinc", 0) for s in (-1, 1)]
    p.append(box("body", (c.x, c.y, c.z + h / 2), (l, w, h), body, 0.0006))
    p.append(box("window", (c.x, c.y, c.z + h + 0.0003), (l * 0.5, w * 0.6, 0.0006), K["window"], 0))
    pid, nombre = _name(A["id"])
    return part(pid, p, nombre)


def build():
    _materials()
    return _interior() + _engine() + [_battery()]
