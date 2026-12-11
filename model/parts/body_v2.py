import bpy
import bmesh
import math
import numpy as np
from mathutils import Vector
from lib.geo import xray, tube, box, join

L, W, H = 3.595, 1.595, 1.490
FRONT_AXLE_X, REAR_AXLE_X = 0.700, 3.085
FRONT_OVERHANG, REAR_OVERHANG = FRONT_AXLE_X, L - REAR_AXLE_X
TRACK = 1.416
CY = W / 2
TIRE_R = 0.277
GROUND_CLEARANCE = 0.152
ARCH_R = (0.342, 0.324)
FUEL_DOOR = (3.25, 0.75, 0.085)

PROFILE = [
    (0.06, 0.205), (0.026, 0.24), (0.005, 0.30), (0.0, 0.38), (0.006, 0.47), (0.03, 0.58), (0.05, 0.66),
    (0.09, 0.745), (0.155, 0.815), (0.25, 0.888), (0.36, 0.93), (0.48, 0.953), (0.60, 0.970), (0.72, 0.985),
    (0.80, 0.996), (0.86, 1.010), (0.92, 1.037), (0.98, 1.073), (1.04, 1.112), (1.15, 1.18), (1.26, 1.244), (1.37, 1.302),
    (1.48, 1.355), (1.59, 1.399), (1.70, 1.433), (1.82, 1.457), (1.95, 1.473), (2.10, 1.483), (2.30, 1.489),
    (2.50, 1.489), (2.70, 1.478), (2.90, 1.459), (3.05, 1.440), (3.17, 1.426), (3.23, 1.416), (3.258, 1.398),
    (3.258, 1.372), (3.238, 1.352), (3.228, 1.335), (3.245, 1.30), (3.27, 1.262), (3.31, 1.212), (3.35, 1.162),
    (3.385, 1.108), (3.41, 1.062), (3.428, 1.02), (3.44, 0.985), (3.458, 0.935), (3.48, 0.87), (3.51, 0.79),
    (3.53, 0.725), (3.55, 0.685), (3.572, 0.65), (3.585, 0.60), (3.594, 0.52), (3.596, 0.44), (3.592, 0.38),
    (3.58, 0.335), (3.548, 0.293), (3.495, 0.265), (3.42, 0.245), (3.30, 0.222), (3.00, 0.20), (2.40, 0.195),
    (1.30, 0.195), (0.60, 0.197), (0.30, 0.19), (0.16, 0.187), (0.11, 0.19),
]
PLAN = [(0.0, 0.36), (0.015, 0.47), (0.04, 0.57), (0.08, 0.645), (0.14, 0.70), (0.22, 0.748), (0.32, 0.781),
        (0.45, 0.80), (0.60, 0.815), (3.00, 0.815), (3.20, 0.81), (3.36, 0.793), (3.46, 0.77), (3.53, 0.738),
        (3.57, 0.692), (3.59, 0.62), (3.598, 0.52)]
BELT = [(0.0, 0.89), (0.95, 0.93), (1.40, 0.957), (2.10, 1.005), (2.70, 1.045), (3.05, 1.068), (3.25, 1.05),
        (3.45, 1.02), (3.60, 1.02)]
CREASE = [(0.0, 0.70), (1.00, 0.792), (1.958, 0.884), (2.933, 0.976), (3.30, 1.01), (3.60, 1.03)]
ROOF_HW = [(0.9, 0.46), (1.3, 0.46), (1.6, 0.48), (2.0, 0.545), (2.3, 0.565), (2.7, 0.555), (3.0, 0.51), (3.25, 0.475),
           (3.6, 0.455)]
LOW_HW = [(0.0, 0.64), (0.19, 0.72), (0.24, 0.755), (0.30, 0.774), (0.38, 0.784), (0.50, 0.7865)]
SIDE_HW = 0.7865
FLARE = 0.011

WINDOWS = {
    "front": [(2.135, 1.385), (1.96, 1.380), (1.81, 1.362), (1.72, 1.341), (1.60, 1.299), (1.50, 1.257),
              (1.42, 1.216), (1.346, 1.174), (1.27, 1.148), (1.20, 1.118), (1.20, 0.957), (1.39, 0.950),
              (1.54, 0.966), (1.80, 0.987), (2.08, 1.010), (2.135, 1.014)],
    "rear": [(2.26, 1.387), (2.573, 1.382), (2.71, 1.362), (2.76, 1.341), (2.821, 1.299), (2.866, 1.257),
             (2.908, 1.216), (2.95, 1.174), (2.985, 1.132), (3.012, 1.094), (3.022, 1.068), (2.675, 1.049),
             (2.371, 1.030), (2.245, 1.024)],
}
SAIL = [(1.20, 1.118), (1.16, 1.091), (1.10, 1.049), (1.037, 1.007), (0.998, 0.966), (0.985, 0.942), (1.20, 0.957)]
B_PILLAR = [(2.142, 1.386), (2.255, 1.387), (2.242, 1.024), (2.142, 1.015)]
QUARTER_DIVIDER = [(2.823, 1.275), (2.823, 1.052)]
FRONT_DOOR = [(1.07, 0.335), (1.062, 0.60), (1.068, 0.80), (1.08, 0.93), (0.975, 0.935), (1.03, 1.02), (1.10, 1.07),
              (1.20, 1.135), (1.34, 1.195), (1.42, 1.238), (1.50, 1.279), (1.60, 1.322), (1.72, 1.362),
              (1.81, 1.384), (1.96, 1.403), (2.13, 1.408), (2.128, 1.10), (2.125, 0.70), (2.122, 0.335),
              (2.10, 0.31), (1.60, 0.305), (1.10, 0.31), (1.07, 0.335)]
REAR_DOOR = [(2.138, 0.335), (2.138, 0.70), (2.138, 1.10), (2.138, 1.408), (2.40, 1.410), (2.58, 1.405),
             (2.72, 1.385), (2.80, 1.352), (2.87, 1.297), (2.93, 1.235), (2.99, 1.163), (3.03, 1.11), (3.045, 1.06),
             (3.00, 0.90), (2.968, 0.809), (2.875, 0.622), (2.771, 0.476), (2.677, 0.382), (2.614, 0.341),
             (2.531, 0.316), (2.30, 0.31), (2.16, 0.312), (2.138, 0.335)]
HANDLES = [(1.958, 0.847), (2.933, 0.939)]
MIRROR_X = 1.24
ANTENNA = ((2.95, CY), 0.19, math.radians(31))

GRILLE_YZ = [(-0.34, 0.715), (-0.30, 0.742), (-0.15, 0.752), (0.0, 0.753), (0.15, 0.752), (0.30, 0.742),
             (0.34, 0.715), (0.325, 0.69), (0.22, 0.668), (0.07, 0.660), (0.0, 0.668), (-0.07, 0.660),
             (-0.22, 0.668), (-0.325, 0.69)]
INTAKE_YZ = [(-0.40, 0.58), (0.0, 0.585), (0.40, 0.58), (0.415, 0.55), (0.405, 0.42), (0.385, 0.31),
             (0.36, 0.28), (0.0, 0.275), (-0.36, 0.28), (-0.385, 0.31), (-0.405, 0.42), (-0.415, 0.55)]
FOG_FRAME_YZ = [(0.13, 0.555), (0.232, 0.56), (0.248, 0.52), (0.248, 0.40), (0.236, 0.362), (0.13, 0.357),
                (0.112, 0.40), (0.112, 0.52)]
HEADLAMP = [(0.683, 0.077, 0.930), (0.525, 0.115, 0.925), (0.400, 0.183, 0.905), (0.282, 0.265, 0.865),
            (0.201, 0.342, 0.815), (0.142, 0.398, 0.770), (0.112, 0.411, 0.735), (0.096, 0.386, 0.700),
            (0.103, 0.287, 0.680), (0.138, 0.138, 0.690), (0.358, 0.018, 0.730), (0.495, 0.016, 0.800),
            (0.606, 0.027, 0.880)]
HEADLAMP_CENTER = (0.305, 0.165, 0.862)
TAILLAMP = [(3.238, 0.066, 1.040), (3.305, 0.130, 1.068), (3.335, 0.174, 1.082), (3.347, 0.197, 1.082),
            (3.362, 0.254, 1.075), (3.408, 0.251, 0.965), (3.412, 0.224, 0.945), (3.488, 0.218, 0.730),
            (3.488, 0.185, 0.716), (3.474, 0.104, 0.720), (3.452, 0.059, 0.740), (3.393, 0.024, 0.755),
            (3.354, 0.022, 0.768), (3.299, 0.039, 0.900)]
TAILLAMP_CENTER = (3.405, 0.132, 0.924)
FOGLAMP = {"center": (0.075, 0.179, 0.460), "radius": 0.038, "normal": (-0.932, -0.358, 0.058)}
REAR_BUMPER_LAMP = [(3.551, 0.193, 0.565), (3.537, 0.112, 0.565), (3.539, 0.108, 0.400), (3.555, 0.193, 0.400)]
REAR_BUMPER_LAMP_CENTER = (3.545, 0.151, 0.482)
BRAKE_LIGHT_3RD = [(3.258, 0.662, 1.392), (3.258, 0.932, 1.392), (3.254, 0.932, 1.368), (3.254, 0.662, 1.368)]
BRAKE_LIGHT_3RD_CENTER = (3.256, 0.797, 1.380)
SUNROOF = [(1.780, 0.477, 1.443), (1.800, 0.412, 1.444), (1.850, 0.397, 1.451), (2.210, 0.397, 1.477),
           (2.255, 0.412, 1.478), (2.270, 0.477, 1.482), (2.270, 1.117, 1.482), (2.255, 1.183, 1.478),
           (2.210, 1.198, 1.477), (1.850, 1.198, 1.451), (1.800, 1.183, 1.444), (1.780, 1.117, 1.443)]
SUNROOF_CENTER = (2.026, 0.798, 1.479)
REAR_GLASS_YZ = [(0.0, 1.338), (0.35, 1.336), (0.47, 1.323), (0.535, 1.285), (0.562, 1.205), (0.562, 1.09),
                 (0.535, 1.005), (0.46, 0.978), (0.0, 0.972)]
HATCH_YZ = [(0.0, 0.677), (0.50, 0.68), (0.565, 0.70), (0.586, 0.745), (0.588, 0.85), (0.570, 0.96),
            (0.585, 1.06), (0.588, 1.20), (0.57, 1.30), (0.53, 1.352)]
GARNISH_YZ = [(-0.125, 0.93), (0.125, 0.93), (0.13, 0.86), (0.10, 0.80), (-0.10, 0.80), (-0.13, 0.86)]
PLATE_REAR_YZ = [(-0.31, 0.57), (0.31, 0.57), (0.40, 0.385), (-0.40, 0.385)]
VALANCE_YZ = [(-0.72, 0.245), (0.72, 0.245), (0.725, 0.33), (0.71, 0.585), (0.585, 0.585), (0.585, 0.385),
              (-0.585, 0.385), (-0.585, 0.585), (-0.71, 0.585), (-0.725, 0.33)]
WINDSHIELD_HALF = [(0.87, 0.0, 1.015), (0.88, -0.30, 1.01), (0.93, -0.55, 0.985), (1.0, -0.665, 0.955),
                    (1.15, -0.65, 1.10), (1.32, -0.62, 1.24), (1.48, -0.585, 1.35), (1.57, -0.50, 1.40),
                    (1.62, -0.30, 1.415), (1.635, 0.0, 1.42)]


def _spline(pts, closed=True, samples=8):
    p = np.asarray(pts, dtype=float)
    n = len(p)
    out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = p[(i - 1) % n] if closed or i > 0 else 2 * p[0] - p[1]
        p1, p2 = p[i], p[(i + 1) % n]
        p3 = p[(i + 2) % n] if closed or i + 2 < n else 2 * p[-1] - p[-2]
        for s in range(samples):
            t = s / samples
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


def _poly_sdf(P, poly):
    A = poly
    B = np.roll(poly, -1, axis=0)
    AB = B - A
    ab2 = (AB * AB).sum(1)
    out = np.empty(len(P))
    for s in range(0, len(P), 3000):
        p = P[s:s + 3000]
        AP = p[:, None, :] - A[None]
        t = np.clip((AP * AB[None]).sum(2) / ab2[None], 0, 1)
        q = A[None] + t[..., None] * AB[None]
        d = np.sqrt(((p[:, None, :] - q) ** 2).sum(2)).min(1)
        ay, by = A[:, 1][None], B[:, 1][None]
        pz = p[:, 1][:, None]
        cond = (ay > pz) != (by > pz)
        xint = A[:, 0][None] + (pz - ay) / np.where(by - ay == 0, 1e-12, by - ay) * AB[:, 0][None]
        inside = ((cond & (p[:, 0][:, None] < xint)).sum(1) % 2) == 1
        out[s:s + 3000] = np.where(inside, -d, d)
    return out


class _Grid2D:
    def __init__(self, poly, x0, x1, z0, z1, res):
        self.x0, self.z0, self.res = x0, z0, res
        self.nx = int(round((x1 - x0) / res)) + 1
        self.nz = int(round((z1 - z0) / res)) + 1
        xs = x0 + res * np.arange(self.nx)
        zs = z0 + res * np.arange(self.nz)
        X, Z = np.meshgrid(xs, zs, indexing="ij")
        self.v = _poly_sdf(np.stack([X.ravel(), Z.ravel()], 1), poly).reshape(self.nx, self.nz)

    def __call__(self, x, z):
        fx = np.clip((x - self.x0) / self.res, 0, self.nx - 1.001)
        fz = np.clip((z - self.z0) / self.res, 0, self.nz - 1.001)
        i, k = fx.astype(int), fz.astype(int)
        u, w = fx - i, fz - k
        v = self.v
        r = (v[i, k] * (1 - u) * (1 - w) + v[i + 1, k] * u * (1 - w) + v[i, k + 1] * (1 - u) * w
             + v[i + 1, k + 1] * u * w)
        ox = np.maximum(self.x0 - x, 0) + np.maximum(x - (self.x0 + self.res * (self.nx - 1)), 0)
        oz = np.maximum(self.z0 - z, 0) + np.maximum(z - (self.z0 + self.res * (self.nz - 1)), 0)
        return r + ox + oz


_SIDE = None


def _side():
    global _SIDE
    if _SIDE is None:
        _SIDE = _Grid2D(_spline(PROFILE, True, 8), -0.15, 3.75, -0.05, 1.65, 0.004)
    return _SIDE


def _ip(x, table):
    kx, ky = zip(*table)
    return np.interp(x, kx, ky)


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _smax(a, b, k):
    return -_smin(-a, -b, k)


def _sstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def _flare(x, z):
    out = np.zeros_like(x)
    for ax, r in zip((FRONT_AXLE_X, REAR_AXLE_X), ARCH_R):
        d = np.hypot(x - ax, z - TIRE_R)
        out = np.maximum(out, _sstep(1 - (d - r - 0.015) / 0.12) * (d > r - 0.02))
    return FLARE * out


def _half_width(x, z):
    zb = _ip(x, BELT)
    zc = _ip(x, CREASE)
    low = _ip(z, LOW_HW)
    cw = _sstep((x - 0.85) / 0.4) * _sstep((3.35 - x) / 0.2)
    u = np.clip((z - zc) / np.maximum(zb - zc, 0.05), 0, 1)
    body = low + _flare(x, z) * _sstep((zb - 0.12 - z) / 0.1) - cw * 0.005 * _sstep((z - zc) / 0.012) - 0.026 * u * u
    hb = SIDE_HW - 0.031 - 0.012
    roof = _ip(x, ROOF_HW)
    t = np.clip((z - zb) / (H - zb), 0, 1.2)
    green = hb - (hb - roof) * t
    sec = np.where(z < zb, body, np.minimum(green, body))
    ff = np.clip((0.55 - x) / 0.55, 0, 1)
    fr = np.clip((x - 3.0) / 0.5, 0, 1)
    sec = (sec - ff * 0.035 * np.clip((z - 0.62) / 0.3, 0, 1) - ff * 0.045 * np.clip((0.36 - z) / 0.18, 0, 1)
           - fr * 0.09 * np.clip((z - 0.70) / 0.38, 0, 1) - fr * 0.03 * np.clip((0.33 - z) / 0.1, 0, 1))
    return _smin(_ip(x, PLAN), sec, 0.02)


def sdf(P):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.abs(y - CY)
    fade_f = np.clip((1.45 - x) / 0.45, 0, 1)
    fade_r = np.clip((x - 2.5) / 0.4, 0, 1)
    xe = x - fade_f * 0.07 * (r / 0.65) ** 2 + fade_r * 0.045 * (r / 0.65) ** 2
    crown = np.where(x < 1.0, 0.024, 0.032)
    ze = z + crown * (r / 0.7) ** 2 * np.clip((z - 0.6) / 0.2, 0, 1)
    d_side = _side()(xe, ze)
    d_w = r - _half_width(x, z)
    k = 0.045 + 0.025 * np.clip((x - 0.25) / 0.6, 0, 1) - 0.03 * np.clip((x - 3.15) / 0.1, 0, 1) * np.clip((z - 1.3) / 0.05, 0, 1)
    return _smax(d_side, d_w, k)


def normal(P, eps=0.002):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    g = np.stack([sdf(P + e) - sdf(P - e) for e in np.eye(3) * eps], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def project(P, D, span=0.5, steps=60):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    D = np.broadcast_to(np.asarray(D, dtype=float), P.shape)
    D = D / np.linalg.norm(D, axis=1, keepdims=True)
    T = np.linspace(-span, span, steps + 1)
    vals = np.stack([sdf(P + t * D) for t in T], 1)
    sgn = vals > 0
    ch = sgn[:, 1:] != sgn[:, :-1]
    mid = np.abs(0.5 * (T[1:] + T[:-1]))[None]
    score = np.where(ch, mid, np.inf)
    j = score.argmin(1)
    ok = np.isfinite(score.min(1))
    lo, hi = T[j], T[j + 1]
    slo = sgn[np.arange(len(P)), j]
    for _ in range(22):
        m = 0.5 * (lo + hi)
        sm = sdf(P + m[:, None] * D) > 0
        same = sm == slo
        lo = np.where(same, m, lo)
        hi = np.where(same, hi, m)
    t = np.where(ok, 0.5 * (lo + hi), 0.0)
    return P + t[:, None] * D


def snap(P, span=0.2):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    return project(P, normal(P, 0.01), span=span)


def side_points(pts2d, left=True, offset=0.0):
    P = np.array([(x, CY, z) for x, z in pts2d])
    D = np.array([0.0, -1.0 if left else 1.0, 0.0])
    P = P + D * 0.75
    Q = project(P, D, span=0.4)
    return Q + normal(Q) * offset


def corner_points(pts3d, axis_xy, offset=0.0):
    P = np.asarray(pts3d, dtype=float)
    D = P.copy()
    D[:, 0] -= axis_xy[0]
    D[:, 1] -= axis_xy[1]
    D[:, 2] = 0
    Q = project(P, D, span=0.35)
    return Q + normal(Q) * offset


def front_points(yz, offset=0.0):
    P = np.array([(0.3, y, z) for y, z in yz])
    Q = project(P, (-1, 0, 0), span=0.6)
    return Q + normal(Q) * offset


def rear_points(yz, offset=0.0):
    P = np.array([(L - 0.3, y, z) for y, z in yz])
    Q = project(P, (1, 0, 0), span=0.6)
    return Q + normal(Q) * offset


def top_points(xy, offset=0.0):
    P = np.array([(x, y, H + 0.1) for x, y in xy])
    Q = project(P, (0, 0, -1), span=0.6)
    return Q + normal(Q) * offset


def mirrored(P):
    Q = np.array(P, dtype=float)
    Q[..., 1] = W - Q[..., 1]
    return Q


def _star_mesh(nx=112, ny=46, nz=44):
    c = np.array([1.80, CY, 0.74])
    a = np.array([1.86, 0.84, 0.78])
    index = {}
    keys = []

    def vid(i, j, k):
        key = (i, j, k)
        if key not in index:
            index[key] = len(keys)
            keys.append(key)
        return index[key]

    faces = []
    for i in range(nx):
        for j in range(ny):
            faces.append([vid(i, j, 0), vid(i, j + 1, 0), vid(i + 1, j + 1, 0), vid(i + 1, j, 0)])
            faces.append([vid(i, j, nz), vid(i + 1, j, nz), vid(i + 1, j + 1, nz), vid(i, j + 1, nz)])
    for i in range(nx):
        for k in range(nz):
            faces.append([vid(i, 0, k), vid(i + 1, 0, k), vid(i + 1, 0, k + 1), vid(i, 0, k + 1)])
            faces.append([vid(i, ny, k), vid(i, ny, k + 1), vid(i + 1, ny, k + 1), vid(i + 1, ny, k)])
    for j in range(ny):
        for k in range(nz):
            faces.append([vid(0, j, k), vid(0, j, k + 1), vid(0, j + 1, k + 1), vid(0, j + 1, k)])
            faces.append([vid(nx, j, k), vid(nx, j + 1, k), vid(nx, j + 1, k + 1), vid(nx, j, k + 1)])
    K = np.array(keys, dtype=float)
    u = np.stack([K[:, 0] / nx, K[:, 1] / ny, K[:, 2] / nz], 1) * 2 - 1
    u = np.sign(u) * np.abs(u) ** 0.85
    D = u * a
    T = np.linspace(0.05, 2.2, 110)
    prev = sdf(c + T[0] * D)
    lo = np.full(len(D), T[0])
    hi = np.full(len(D), T[-1])
    found = np.zeros(len(D), bool)
    for t0, t1 in zip(T[:-1], T[1:]):
        cur = sdf(c + t1 * D)
        hit = (~found) & (prev <= 0) & (cur > 0)
        lo[hit], hi[hit] = t0, t1
        found |= hit
        prev = cur
    for _ in range(24):
        m = 0.5 * (lo + hi)
        inside = sdf(c + m[:, None] * D) <= 0
        lo = np.where(inside, m, lo)
        hi = np.where(inside, hi, m)
    V = c + (0.5 * (lo + hi))[:, None] * D
    return V, faces


def _cut_outline(bm, Q, D, side_sel):
    D = Vector(D).normalized()
    n = len(Q)
    for i in range(n):
        a, b = Vector(Q[i]), Vector(Q[(i + 1) % n])
        s = b - a
        if s.length < 1e-5:
            continue
        nrm = s.cross(D)
        if nrm.length < 1e-6:
            continue
        nrm.normalize()
        s2 = s.length_squared
        region = set()
        for f in bm.faces:
            c = f.calc_center_median()
            if not side_sel(c):
                continue
            rel = c - a
            if abs(rel.dot(nrm)) > 0.10 or abs(rel.dot(D)) > 0.12:
                continue
            t = rel.dot(s) / s2
            if -0.25 <= t <= 1.25:
                region.add(f)
        if not region:
            continue
        edges = {e for f in region for e in f.edges}
        verts = {v for f in region for v in f.verts}
        bmesh.ops.bisect_plane(bm, geom=list(region) + list(edges) + list(verts), dist=1e-6,
                               plane_co=a, plane_no=nrm)


def _inside_2d(px, py, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            if px < x1 + (py - y1) / (y2 - y1) * (x2 - x1):
                inside = not inside
    return inside


def _assign(bm, Q, D, side_sel, mat_index):
    D = Vector(D).normalized()
    e1 = D.orthogonal().normalized()
    e2 = D.cross(e1)
    ref = Vector(np.mean(Q, axis=0))
    poly = [((Vector(q) - ref).dot(e1), (Vector(q) - ref).dot(e2)) for q in Q]
    depth = [(Vector(q) - ref).dot(D) for q in Q]
    lo, hi = min(depth) - 0.12, max(depth) + 0.12
    for f in bm.faces:
        c = f.calc_center_median()
        if not side_sel(c):
            continue
        rel = c - ref
        if not lo <= rel.dot(D) <= hi:
            continue
        if _inside_2d(rel.dot(e1), rel.dot(e2), poly):
            f.material_index = mat_index


def _region(Q, D, side_sel, bm, mat_index):
    _cut_outline(bm, Q, D, side_sel)
    _assign(bm, Q, D, side_sel, mat_index)


def _chaikin(pts, closed, it=3):
    P = np.asarray(pts, dtype=float)
    for _ in range(it):
        Q = [P[0]] if not closed else []
        n = len(P) if closed else len(P) - 1
        for i in range(n):
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        if not closed:
            Q.append(P[-1])
        P = np.array(Q)
    return P


def _densify(P, closed, step=0.02):
    P = np.asarray(P, dtype=float)
    Q = []
    n = len(P) if closed else len(P) - 1
    for i in range(n):
        a, b = P[i], P[(i + 1) % len(P)]
        k = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        Q += [a + (b - a) * j / k for j in range(k)]
    if not closed:
        Q.append(P[-1])
    return np.array(Q)


def _closed(pts, step=0.03):
    return _densify(_chaikin(_densify(pts, True, 0.06), True, 2), True, step)


def _open(pts, step=0.03):
    return _densify(_chaikin(_densify(pts, False, 0.06), False, 2), False, step)


def _sym(yz):
    return [(CY + y, z) for y, z in yz]


def _half_sym(yz):
    right = [(CY + y, z) for y, z in yz]
    left = [(CY - y, z) for y, z in reversed(yz) if y > 1e-6]
    return right + left


def _sel(xr=None, yr=None, zr=None):
    def f(c):
        return ((xr is None or xr[0] < c.x < xr[1]) and (yr is None or yr[0] < c.y < yr[1])
                and (zr is None or zr[0] < c.z < zr[1]))
    return f


def _both(P, D, sel_l, sel_r):
    D = np.asarray(D, dtype=float)
    Dr = D * np.array([1, -1, 1])
    return [(P, D, sel_l), (mirrored(P), Dr, sel_r)]


def hsnap(P, span=0.25):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    D = normal(P, 0.01)
    D[:, 2] = 0
    return project(P, D, span=span)


def headlamp_outline():
    return hsnap(_densify(_chaikin(_densify(HEADLAMP, True, 0.05), True, 2), True, 0.02))


def taillamp_outline():
    return hsnap(_densify(_chaikin(_densify(TAILLAMP, True, 0.05), True, 2), True, 0.02))


def fog_frame_outline():
    yz = _closed([(y, z) for y, z in FOG_FRAME_YZ], 0.015)
    return front_points(yz)


def fog_ring(r=None):
    c, n = np.array(FOGLAMP["center"]), np.array(FOGLAMP["normal"])
    r = FOGLAMP["radius"] if r is None else r
    e1 = np.cross(n, (0, 0, 1))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e1, n)
    P = np.array([c + r * (math.cos(a) * e1 + math.sin(a) * e2) for a in np.linspace(0, 2 * math.pi, 33)[:-1]])
    return project(P, -n, span=0.1)


def windshield_outline():
    half = [(x, CY + y, z) for x, y, z in WINDSHIELD_HALF]
    full = half + [(x, W - y, z) for x, y, z in reversed(half[1:-1])]
    d = np.array([-0.45, 0, 0.89])
    Q = project(np.array(full), d, span=0.3)
    Q = np.array(_spline(Q, True, 3))
    return project(Q, d, span=0.1), d


def rear_glass_outline():
    d = np.array([0.87, 0, 0.48])
    yz = _closed(_half_sym(REAR_GLASS_YZ), 0.03)
    P = np.array([(3.2, y, z) for y, z in yz])
    P[:, 0] = 3.2 + (1.35 - P[:, 2]) * 0.55
    return project(P, d, span=0.3), d


def sunroof_outline():
    return top_points(_closed([(x, y) for x, y, z in SUNROOF], 0.03))


def _glass_regions():
    out = []
    for name, pts in WINDOWS.items():
        s = _closed(pts)
        for left in (True, False):
            Q = side_points(s, left)
            D = (0, -1, 0) if left else (0, 1, 0)
            sel = _sel(yr=(-1, CY - 0.3)) if left else _sel(yr=(CY + 0.3, 9))
            out.append((Q, D, sel))
    Q, d = windshield_outline()
    out.append((Q, d, _sel(xr=(0.85, 1.75), zr=(0.92, 9))))
    Q, d = rear_glass_outline()
    out.append((Q, d, _sel(xr=(3.1, 9), zr=(0.9, 1.36))))
    out.append((sunroof_outline(), (0, 0, 1), _sel(xr=(1.6, 2.5), zr=(1.4, 9))))
    hl = headlamp_outline()
    out += _both(hl, (-0.7, -0.7, 0), _sel(xr=(-1, 0.85), yr=(-1, CY), zr=(0.6, 1.0)),
                 _sel(xr=(-1, 0.85), yr=(CY, 9), zr=(0.6, 1.0)))
    tl = taillamp_outline()
    out += _both(tl, (0.7, -0.7, 0), _sel(xr=(3.1, 9), yr=(-1, CY), zr=(0.65, 1.12)),
                 _sel(xr=(3.1, 9), yr=(CY, 9), zr=(0.65, 1.12)))
    fr = fog_ring()
    out += _both(fr, (-0.85, -0.5, 0), _sel(xr=(-1, 0.4), yr=(-1, CY), zr=(0.3, 0.6)),
                 _sel(xr=(-1, 0.4), yr=(CY, 9), zr=(0.3, 0.6)))
    bl = rear_points(_closed([(y, z) for x, y, z in REAR_BUMPER_LAMP], 0.015))
    out += _both(bl, (1, 0, 0), _sel(xr=(3.3, 9), zr=(0.3, 0.62)), _sel(xr=(3.3, 9), zr=(0.3, 0.62)))
    return out


def _trim_regions():
    out = []
    for yz in (GRILLE_YZ, INTAKE_YZ):
        Q = front_points(_closed(_sym(yz), 0.02))
        out.append((Q, (-1, 0, 0), _sel(xr=(-1, 0.4), zr=(0.2, 0.8))))
    ff = fog_frame_outline()
    out += _both(ff, (-0.85, -0.5, 0), _sel(xr=(-1, 0.4), yr=(-1, CY), zr=(0.3, 0.6)),
                 _sel(xr=(-1, 0.4), yr=(CY, 9), zr=(0.3, 0.6)))
    for pts in (SAIL, B_PILLAR):
        s = _closed(pts, 0.02)
        for left in (True, False):
            sel = _sel(yr=(-1, CY - 0.3)) if left else _sel(yr=(CY + 0.3, 9))
            out.append((side_points(s, left), (0, -1, 0) if left else (0, 1, 0), sel))
    for yz, zr in ((VALANCE_YZ, (0.2, 0.62)), (GARNISH_YZ, (0.75, 0.97))):
        Q = rear_points(_closed(_sym(yz), 0.02))
        out.append((Q, (1, 0, 0), _sel(xr=(3.3, 9), zr=zr)))
    Q = np.array([(3.0, y, z) for y, z in _closed([(y, z) for x, y, z in BRAKE_LIGHT_3RD], 0.01)])
    Q = project(Q, (1, 0, 0), span=0.45)
    out.append((Q, (1, 0, 0), _sel(xr=(3.15, 9), zr=(1.32, 9))))
    return out


def _seam_owned():
    out = []
    for key, pts in (("door_front", FRONT_DOOR), ("door_rear", REAR_DOOR)):
        s = _open(pts)
        for left in (True, False):
            out.append((f"{key}_{_side_name(left)}", side_points(s, left, 0.0015)))
    for left in (True, False):
        sd = _side_name(left)
        out.append((f"door_rear_{sd}", side_points(_open(QUARTER_DIVIDER, 0.02), left, 0.0015)))
        out.append(("front_bumper", side_points(_open([(0.47, 0.80), (0.455, 0.70), (0.445, 0.60), (0.44, 0.51)]), left, 0.0015)))
        out.append(("rear_bumper", side_points(_open([(3.356, 0.765), (3.368, 0.66), (3.382, 0.55), (3.39, 0.455)]), left, 0.0015)))
    fx, fz, fr = FUEL_DOOR
    ring = [(fx + fr * math.cos(a), fz + fr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)]
    out.append(("fuel_door", side_points(ring, True, 0.0015)))
    for P in (headlamp_outline(), taillamp_outline(), fog_frame_outline()):
        for Q in (P, mirrored(P)):
            Q = np.vstack([Q, Q[:1]])
            out.append((None, Q + normal(Q) * 0.0015))
    hood_side = [(0.70, 0.125, 1.2), (0.76, 0.13, 1.2), (0.81, 0.14, 1.2), (0.845, 0.15, 1.2)]
    for left in (True, False):
        P = np.array([(x, y if left else W - y, z) for x, y, z in hood_side])
        Q = project(np.array(_spline(P, False, 6)), (0, 0, -1), span=0.5)
        out.append(("hood", Q + normal(Q) * 0.0015))
    P = np.array([(0.845, y, 1.3) for y in np.linspace(0.15, W - 0.15, 40)])
    Q = project(P, (0, 0, -1), span=0.5)
    out.append(("hood", Q + normal(Q) * 0.0015))
    hood_front = [(0.405, 0.735), (0.38, 0.775), (0.30, 0.795), (0.0, 0.80), (-0.30, 0.795), (-0.38, 0.775),
                  (-0.405, 0.735)]
    out.append(("hood", front_points(_open(_sym(hood_front), 0.02), 0.0015)))
    hatch = [(CY - y, z) for y, z in reversed(HATCH_YZ)] + [(CY + y, z) for y, z in HATCH_YZ[1:]]
    Q = rear_points(_open(hatch, 0.02))
    out.append(("tailgate", Q + normal(Q) * 0.0015))
    yl = CY - 0.53
    top = np.array([(3.17, y, 1.7) for y in np.linspace(yl, W - yl, 30)])
    top = project(top, (0, 0, -1), span=0.5)
    out.append(("spoiler", top + normal(top) * 0.0015))
    Q = rear_points(_open([(CY + y, z) for y, z in PLATE_REAR_YZ[3:] + PLATE_REAR_YZ[:3]], 0.02))
    out.append(("rear_bumper", Q + normal(Q) * 0.0015))
    sr = sunroof_outline()
    sr = np.vstack([sr, sr[:1]])
    out.append(("roof", sr + normal(sr) * 0.0015))
    return out


def _seam_curves():
    return [c for _, c in _seam_owned()]


def mirror_frame(left=True):
    s = -1 if left else 1
    yb = side_points([(MIRROR_X, 0.99)], left)[0][1]
    return np.array([MIRROR_X + 0.03, yb + s * 0.105, 1.0]), np.array([0.068, 0.095, 0.068]), s


def _mirror_parts(material, glass, trim):
    parts = []
    for left in (True, False):
        c, r, s = mirror_frame(left)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1.0)
        for v in bm.verts:
            x, y, z = v.co
            t = (y + 1) / 2
            kz = 0.80 + 0.40 * t if t < 0.5 else 1.0
            ky = 1.0 if y > -0.2 else 1.0 + 0.15 * (z + 1) / 2
            px = min(x * r[0] * (1.12 if x < 0 else 1.0), 0.02)
            zz = z * r[2] * kz
            zz = max(zz, -r[2] * 0.82) if x < 0.3 else zz
            v.co = (c[0] + px, c[1] + s * y * r[1] * ky, c[2] + zz)
        me = bpy.data.meshes.new("mirror")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(material)
        hous = bpy.data.objects.new("mirror", me)
        bm = bmesh.new()
        ring = []
        for k in range(28):
            a = 2 * math.pi * k / 28
            ring.append(bm.verts.new((c[0] + 0.021, c[1] + s * (0.084 * math.cos(a) + 0.004), c[2] + 0.052 * math.sin(a))))
        bm.faces.new(ring)
        me = bpy.data.meshes.new("mirror_glass")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(glass)
        gl = bpy.data.objects.new("mirror_glass", me)
        dz = -0.028
        pts = []
        for u in np.linspace(0.15, 0.9, 9):
            q = 1 - u * u - (dz / r[2]) ** 2
            pts.append(Vector((c[0] - r[0] * 1.12 * math.sqrt(max(q, 0.0)) + 0.001, c[1] + s * u * r[1], c[2] + dz)))
        rep = tube("mirror_repeater", pts, 0.0058, trim, segs=8)
        yb = c[1] - s * 0.105
        arm = box("arm", (0, 0, 0), (0.10, 0.06, 0.05), material, bevel=0.015)
        for v in arm.data.vertices:
            k = 0.6 + 0.4 * (v.co.y + 0.03) / 0.06
            v.co.x = MIRROR_X - 0.01 + v.co.x * (1.4 - 0.5 * k)
            v.co.z = 0.985 + v.co.z * k
            v.co.y = yb + s * (0.03 + v.co.y)
        parts += [hous, gl, rep, arm]
    return parts


def _handle_parts(material):
    parts = []
    for x, z in HANDLES:
        for left in (True, False):
            p = side_points([(x, z)], left)[0]
            n = normal(p[None])[0]
            bm = bmesh.new()
            prof = [(-0.085, 0.0), (-0.07, 0.012), (0.0, 0.017), (0.075, 0.013), (0.09, 0.0)]
            ring = []
            for k in range(10):
                a = 2 * math.pi * k / 10
                ring.append((math.cos(a), math.sin(a)))
            rows = []
            for xs, rz in prof:
                rows.append([bm.verts.new((p[0] + xs, p[1] + n[1] * (0.008 + 0.010 * (ca + 1) / 2) * (1 if rz > 0 else 0.4),
                                           p[2] + rz * sa)) for ca, sa in ring])
            for i in range(len(rows) - 1):
                for k in range(10):
                    k2 = (k + 1) % 10
                    bm.faces.new((rows[i][k], rows[i][k2], rows[i + 1][k2], rows[i + 1][k]))
            me = bpy.data.meshes.new("handle")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(material)
            parts.append(bpy.data.objects.new("handle", me))
    return parts


def _antenna(material):
    (ax, ay), length, tilt = ANTENNA
    base = project(np.array([(ax, ay, 1.7)]), (0, 0, -1), span=0.4)[0]
    pod = box("antenna_base", (base[0], base[1], base[2] + 0.012), (0.06, 0.03, 0.03), material, bevel=0.012)
    tip = base + np.array([math.sin(tilt) * length, 0, 0.02 + math.cos(tilt) * length])
    rod = tube("antenna_rod", [Vector(base + np.array([0, 0, 0.02])), Vector(tip)], 0.0035, material, segs=8)
    return [pod, rod]


PANELS = {
    "exterior.hood": "Capó",
    "exterior.cowl_panel": "Rejilla del parabrisas (cubretorpedo)",
    "exterior.front_bumper": "Parachoques delantero",
    "exterior.grille": "Parrilla",
    "exterior.lower_grille": "Rejilla inferior del parachoques",
    "exterior.fog_bezel_left": "Marco del neblinero izquierdo",
    "exterior.fog_bezel_right": "Marco del neblinero derecho",
    "exterior.fender_front_left": "Tapabarro delantero izquierdo",
    "exterior.fender_front_right": "Tapabarro delantero derecho",
    "exterior.pillar_a_left": "Pilar A izquierdo",
    "exterior.pillar_a_right": "Pilar A derecho",
    "exterior.door_front_left": "Puerta delantera izquierda (conductor)",
    "exterior.door_front_right": "Puerta delantera derecha (copiloto)",
    "exterior.door_rear_left": "Puerta trasera izquierda",
    "exterior.door_rear_right": "Puerta trasera derecha",
    "exterior.window_front_left": "Vidrio de la puerta delantera izquierda",
    "exterior.window_front_right": "Vidrio de la puerta delantera derecha",
    "exterior.window_rear_left": "Vidrio de la puerta trasera izquierda",
    "exterior.window_rear_right": "Vidrio de la puerta trasera derecha",
    "exterior.quarter_glass_left": "Vidrio fijo de la puerta trasera izquierda",
    "exterior.quarter_glass_right": "Vidrio fijo de la puerta trasera derecha",
    "exterior.pillar_b_left": "Pilar B izquierdo",
    "exterior.pillar_b_right": "Pilar B derecho",
    "exterior.pillar_c_left": "Pilar C izquierdo",
    "exterior.pillar_c_right": "Pilar C derecho",
    "exterior.sill_left": "Zócalo izquierdo",
    "exterior.sill_right": "Zócalo derecho",
    "exterior.quarter_panel_left": "Tapabarro trasero izquierdo (aleta)",
    "exterior.quarter_panel_right": "Tapabarro trasero derecho (aleta)",
    "exterior.roof": "Techo",
    "exterior.windshield": "Parabrisas",
    "exterior.rear_window": "Luneta (vidrio del portalón)",
    "exterior.tailgate": "Portalón",
    "exterior.tailgate_garnish": "Moldura y manilla del portalón",
    "exterior.spoiler": "Alerón trasero",
    "exterior.rear_bumper": "Parachoques trasero",
    "exterior.fuel_door": "Tapa de combustible",
    "exterior.mirror_left": "Espejo retrovisor exterior izquierdo",
    "exterior.mirror_right": "Espejo retrovisor exterior derecho",
    "exterior.handle_front_left": "Manilla exterior de la puerta delantera izquierda",
    "exterior.handle_front_right": "Manilla exterior de la puerta delantera derecha",
    "exterior.handle_rear_left": "Manilla exterior de la puerta trasera izquierda",
    "exterior.handle_rear_right": "Manilla exterior de la puerta trasera derecha",
    "exterior.wheel_arch_liners": "Pasaruedas (tapabarros interiores)",
}
SHELL_ID = "body.shell"


def _side_name(left):
    return "left" if left else "right"


def _side_pts(pts2d, left, step=0.02):
    return side_points(_open(pts2d, step), left)


def _snap3(pts, left=True, step=0.02):
    P = np.array(pts, dtype=float)
    if not left:
        P = mirrored(P)
    return snap(_densify(P, False, step), 0.1)


def _cut_paths():
    paths = []
    for left in (True, False):
        def S(pts, step=0.02, closed=False):
            paths.append((_side_pts(pts, left, step) if not closed else side_points(_closed(pts, step), left), closed))

        def T(pts):
            paths.append((_snap3(pts, left), False))

        S(FRONT_DOOR[:-1], 0.025, True)
        S(REAR_DOOR[:-1], 0.025, True)
        S([(2.823, 1.33), (2.823, 1.01)])
        S([(0.492, 0.865), (0.47, 0.80), (0.455, 0.70), (0.445, 0.60), (0.44, 0.51), (0.437, 0.465)])
        S([(3.362, 0.80), (3.356, 0.765), (3.368, 0.66), (3.382, 0.55), (3.39, 0.455), (3.393, 0.37)])
        S([(1.02, 0.335), (1.05, 0.335), (1.085, 0.335)])
        S([(2.58, 0.345), (2.65, 0.345), (2.80, 0.345)])
        S([(2.112, 1.405), (2.15, 1.405)], 0.01)
        S([(2.11, 0.33), (2.15, 0.33)], 0.01)
        S([(3.03, 1.07), (3.15, 1.058), (3.28, 1.045)])
        hs = [(0.645, 0.07), (0.70, 0.125), (0.76, 0.13), (0.81, 0.14), (0.845, 0.15)]
        hs = hs if left else [(x, W - y) for x, y in hs]
        paths.append((project(np.array([(x, y, 1.2) for x, y in _open(hs, 0.02)]), (0, 0, -1), span=0.5), False))
        c1 = [(0.845, 0.15), (0.93, 0.15), (1.0, 0.17)]
        c1 = c1 if left else [(x, W - y) for x, y in c1]
        paths.append((project(np.array([(x, y, 1.3) for x, y in _open(c1, 0.02)]), (0, 0, -1), span=0.5), False))
        T([(1.03, 0.15, 1.02), (1.0, 0.10, 0.975), (0.975, 0.057, 0.935), (0.967, 0.043, 0.922)])
        door_top = side_points([(1.71, 1.352)], True)[0]
        T([(1.56, 0.33, 1.37), (1.63, 0.27, 1.38), tuple(door_top)])
        door_back = side_points([(2.70, 1.378)], True)[0]
        T([tuple(door_back), (2.95, 0.225, 1.40), (3.165, 0.262, 1.37), (3.172, 0.27, 1.362)])
        sc = [(CY - 0.585, 1.30), (CY - 0.53, 1.30), (CY - 0.47, 1.30)]
        sc = sc if left else [(W - y, z) for y, z in sc]
        paths.append((rear_points(_open(sc, 0.01)), False))
        c7 = [(CY - 0.57, 0.712), (CY - 0.60, 0.73), (CY - 0.625, 0.745)]
        c7 = c7 if left else [(W - y, z) for y, z in c7]
        paths.append((rear_points(_open(c7, 0.015)), False))
    fx, fz, fr = FUEL_DOOR
    ring = [(fx + fr * math.cos(a), fz + fr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]]
    paths.append((side_points(ring, True), True))
    P = np.array([(0.845, y, 1.3) for y in np.linspace(0.15, W - 0.15, 60)])
    paths.append((project(P, (0, 0, -1), span=0.5), False))
    hood_front = [(0.43, 0.72), (0.405, 0.735), (0.38, 0.775), (0.30, 0.795), (0.0, 0.80), (-0.30, 0.795),
                  (-0.38, 0.775), (-0.405, 0.735), (-0.43, 0.72)]
    paths.append((front_points(_open(_sym(hood_front), 0.02)), False))
    hatch = [(CY - y, z) for y, z in reversed(HATCH_YZ)] + [(CY + y, z) for y, z in HATCH_YZ[1:]]
    ext = snap(np.array([(3.160, 0.255, 1.39), (3.170, 0.262, 1.37)]), 0.1)
    paths.append((np.vstack([ext, rear_points(_open(hatch, 0.02)), mirrored(ext[::-1])]), False))
    yl = CY - 0.56
    top = np.array([(3.17, y, 1.7) for y in np.linspace(yl, W - yl, 40)])
    paths.append((project(top, (0, 0, -1), span=0.5), False))
    return paths


def _cut_path(bm, P, closed, depth=0.05):
    P = np.asarray(P, dtype=float)
    n = len(P)
    idx = [(i, (i + 1) % n) for i in range(n if closed else n - 1)]
    segs = []
    mids = np.array([(P[i] + P[j]) / 2 for i, j in idx])
    nrms = normal(mids, 0.01)
    for (i, j), D in zip(idx, nrms):
        a, b = Vector(P[i]), Vector(P[j])
        s = b - a
        if s.length < 1e-5:
            continue
        D = Vector(D)
        pn = s.cross(D)
        if pn.length < 1e-9:
            continue
        segs.append((a, s, D.normalized(), pn.normalized()))
    lo, hi = P.min(0) - 0.3, P.max(0) + 0.3
    pool = set()
    for f in bm.faces:
        c = f.calc_center_median()
        if lo[0] < c.x < hi[0] and lo[1] < c.y < hi[1] and lo[2] < c.z < hi[2]:
            pool.add(f)

    def crosses(f, a, s, D, pn):
        c = f.calc_center_median() - a
        if abs(c.dot(pn)) > 0.08 or abs(c.dot(D)) > depth:
            return False
        rel = [v.co - a for v in f.verts]
        h = [r.dot(pn) for r in rel]
        if min(h) > -1e-7 or max(h) < 1e-7:
            return False
        t = [r.dot(s) / s.length_squared for r in rel]
        return min(t) <= 1 and max(t) >= 0

    for a, s, D, pn in segs:
        region = [f for f in pool if f.is_valid and crosses(f, a, s, D, pn)]
        if not region:
            continue
        edges = {e for f in region for e in f.edges}
        verts = {v for f in region for v in f.verts}
        res = bmesh.ops.bisect_plane(bm, geom=region + list(edges) + list(verts), dist=1e-6, plane_co=a, plane_no=pn)
        pool.update(g for g in res["geom"] if isinstance(g, bmesh.types.BMFace))
    return segs


def _mark_paths(bm, paths, segs, layer, tol=0.004):
    verts = list(bm.verts)
    X = np.array([tuple(v.co) for v in verts])
    for i, v in enumerate(verts):
        v.index = i
    on = np.zeros(len(X), bool)
    member = {}
    gid = 0
    for (P, closed), sg in zip(paths, segs):
        P = np.asarray(P, dtype=float)
        if closed:
            P = np.vstack([P, P[:1]])
        lo, hi = P.min(0) - 0.03, P.max(0) + 0.03
        cand = np.nonzero(np.all((X > lo) & (X < hi), axis=1))[0]
        A, S = P[:-1], P[1:] - P[:-1]
        N = normal((P[:-1] + P[1:]) / 2, 0.01)
        S = S - (S * N).sum(1, keepdims=True) * N
        s2 = np.maximum((S * S).sum(1), 1e-12)
        if sg:
            SA = np.array([tuple(q[0]) for q in sg])
            SS = np.array([tuple(q[1]) for q in sg])
            SD = np.array([tuple(q[2]) for q in sg])
            SP = np.array([tuple(q[3]) for q in sg])
            ss2 = (SS * SS).sum(1)
        for k in range(0, len(cand), 1000):
            ids = cand[k:k + 1000]
            r = X[ids][:, None, :] - A[None]
            h = (r * N[None]).sum(2)
            r = r - h[..., None] * N[None]
            t = np.clip((r * S[None]).sum(2) / s2[None], 0, 1)
            d = np.sqrt(((r - t[..., None] * S[None]) ** 2).sum(2))
            d = np.where(np.abs(h) < 0.025, d, np.inf).min(1)
            on[ids[d < tol]] = True
            if sg:
                r = X[ids][:, None, :] - SA[None]
                hit = ((np.abs((r * SP[None]).sum(2)) < 1e-4) & (np.abs((r * SD[None]).sum(2)) < 0.03))
                t = (r * SS[None]).sum(2) / ss2[None]
                hit &= (t > -4) & (t < 5)
                for vi, row, tr in zip(ids, hit, t):
                    js = np.nonzero(row)[0]
                    if len(js):
                        member.setdefault(vi, {}).update(zip((gid + js).tolist(), tr[js].tolist()))
        gid += len(sg)
    for e in bm.edges:
        i, j = e.verts[0].index, e.verts[1].index
        if on[i] and on[j]:
            e[layer] = 1
        elif i in member and j in member:
            mi, mj = member[i], member[j]
            for g in mi.keys() & mj.keys():
                if min(mi[g], mj[g]) <= 1.05 and max(mi[g], mj[g]) >= -0.05:
                    e[layer] = 1
                    break


def _seeds():
    out = []

    def add(pid, P, mat_index=0):
        out.append((pid, np.asarray(P, dtype=float).reshape(3), mat_index))

    top = lambda x, y: project(np.array([(x, y, H + 0.1)]), (0, 0, -1), span=1.2)[0]
    add("exterior.hood", top(0.55, CY))
    add("exterior.cowl_panel", top(0.875, 0.32))
    add("exterior.cowl_panel", top(0.875, W - 0.32))
    add("exterior.front_bumper", front_points([(CY, 0.62)])[0])
    add("exterior.grille", front_points([(CY, 0.71)])[0], 3)
    add("exterior.lower_grille", front_points([(CY, 0.43)])[0], 3)
    add("exterior.roof", top(2.4, CY))
    add("exterior.spoiler", top(3.21, CY))
    add("exterior.tailgate", rear_points([(CY + 0.35, 0.85)])[0])
    add("exterior.tailgate_garnish", rear_points([(CY, 0.865)])[0], 3)
    add("exterior.rear_bumper", rear_points([(CY, 0.62)])[0])
    add("exterior.rear_bumper", rear_points([(CY, 0.30)])[0], 3)
    ws, d = windshield_outline()
    add("exterior.windshield", project(ws.mean(0)[None], d, span=0.3)[0], 1)
    rg, d = rear_glass_outline()
    add("exterior.rear_window", project(rg.mean(0)[None], d, span=0.3)[0], 1)
    add("exterior.fuel_door", side_points([FUEL_DOOR[:2]], True)[0])
    for left in (True, False):
        sd = _side_name(left)
        sp = lambda x, z: side_points([(x, z)], left)[0]
        f = (lambda P: P) if left else mirrored
        add(f"exterior.fog_bezel_{sd}", f(front_points([(0.235, 0.45)])[0]), 3)
        add(f"exterior.fender_front_{sd}", sp(0.75, 0.70))
        add(f"exterior.door_front_{sd}", sp(1.6, 0.65))
        add(f"exterior.door_front_{sd}", sp(1.10, 1.03), 3)
        add(f"exterior.window_front_{sd}", sp(1.7, 1.15), 1)
        add(f"exterior.door_rear_{sd}", sp(2.5, 0.65))
        add(f"exterior.window_rear_{sd}", sp(2.5, 1.2), 1)
        add(f"exterior.quarter_glass_{sd}", sp(2.9, 1.15), 1)
        add(f"exterior.pillar_b_{sd}", sp(2.134, 0.8))
        add(f"exterior.pillar_b_{sd}", sp(2.2, 1.2), 3)
        add(f"exterior.sill_{sd}", sp(1.6, 0.25))
        add(f"exterior.quarter_panel_{sd}", sp(3.15, 0.92))
        add(f"exterior.pillar_c_{sd}", sp(3.10, 1.25))
        add("exterior.tailgate", f(rear_points([(CY - 0.572, 1.15)])[0]))
        wsl = ws[ws[:, 1] < CY] if left else ws[ws[:, 1] > CY]
        a = wsl[np.abs(wsl[:, 0] - 1.30).argmin()]
        b = sp(1.30, 1.178)
        add(f"exterior.pillar_a_{sd}", snap(((a + b) / 2)[None], 0.1)[0])
    return out


def _classify(bm, layer):
    bm.faces.ensure_lookup_table()
    faces = list(bm.faces)
    nf = len(faces)
    for i, f in enumerate(faces):
        f.index = i
    cent = np.array([tuple(f.calc_center_median()) for f in faces])
    nrm = np.array([tuple(f.normal) for f in faces])
    mats = np.array([f.material_index for f in faces])
    pre = np.full(nf, -1)
    liner = np.zeros(nf, bool)
    for ax, r in zip((FRONT_AXLE_X, REAR_AXLE_X), ARCH_R):
        far = np.array([max(math.hypot(v.co.x - ax, v.co.z - TIRE_R) for v in f.verts) for f in faces])
        liner |= (far <= r + 0.001) & ((cent[:, 1] < 0.253) | (cent[:, 1] > W - 0.253))
    under = (nrm[:, 2] < -0.85) & (cent[:, 2] < 0.26) & (cent[:, 0] > 0.36) & (cent[:, 0] < 3.40) & ~liner
    pre[liner] = 1
    pre[under] = 0
    parent = list(range(nf))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2 or e[layer]:
            continue
        i, j = lf[0].index, lf[1].index
        if mats[i] != mats[j] or pre[i] != pre[j]:
            continue
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
    root = np.array([find(i) for i in range(nf)])
    names = [SHELL_ID, "exterior.wheel_arch_liners"]
    label = {}
    for r in np.unique(root[pre == 0]):
        label[r] = SHELL_ID
    for r in np.unique(root[pre == 1]):
        label[r] = "exterior.wheel_arch_liners"
    from mathutils.kdtree import KDTree
    trees = {}
    for m in np.unique(mats):
        ids = np.nonzero((mats == m) & (pre < 0))[0]
        kd = KDTree(len(ids))
        for k, i in enumerate(ids):
            kd.insert(cent[i], k)
        kd.balance()
        trees[m] = (kd, ids)
    for pid, P, m in _seeds():
        kd, ids = trees[m]
        _, k, _ = kd.find(P)
        label.setdefault(root[ids[k]], pid)
    areas = {}
    for i, f in enumerate(faces):
        areas[root[i]] = areas.get(root[i], 0.0) + f.calc_area()
    adj = {}
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2:
            continue
        i, j = lf[0].index, lf[1].index
        ri, rj = root[i], root[j]
        if ri == rj or mats[i] != mats[j]:
            continue
        w = e.calc_length()
        adj.setdefault(ri, {}).setdefault(rj, 0.0)
        adj[ri][rj] += w
        adj.setdefault(rj, {}).setdefault(ri, 0.0)
        adj[rj][ri] += w
    changed = True
    while changed:
        changed = False
        for r in areas:
            if r in label or areas[r] > 0.03:
                continue
            best = max(((w, label[q]) for q, w in adj.get(r, {}).items() if q in label and label[q] != SHELL_ID),
                       default=None)
            if best:
                label[r] = best[1]
                changed = True
    out = np.zeros(nf, dtype=np.int64)
    for k, r in enumerate(root):
        lab = label.get(r, SHELL_ID)
        if lab not in names:
            names.append(lab)
        out[k] = names.index(lab)
    return names, out


def _mesh_data(me):
    nv, nl, npl = len(me.vertices), len(me.loops), len(me.polygons)
    co = np.empty(nv * 3)
    me.vertices.foreach_get("co", co)
    lv = np.empty(nl, dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    ls = np.empty(npl, dtype=np.int64)
    me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(npl, dtype=np.int64)
    me.polygons.foreach_get("loop_total", lt)
    mi = np.empty(npl, dtype=np.int64)
    me.polygons.foreach_get("material_index", mi)
    cn = np.empty(nl * 3)
    me.corner_normals.foreach_get("vector", cn)
    return {"co": co.reshape(-1, 3), "lv": lv, "ls": ls, "lt": lt, "mats": [me.materials[i] for i in mi],
            "cn": cn.reshape(-1, 3)}


def _subset(data, polys):
    polys = np.asarray(polys, dtype=np.int64)
    ls, lt = data["ls"][polys], data["lt"][polys]
    loops = np.concatenate([np.arange(a, a + n) for a, n in zip(ls, lt)]) if len(polys) else np.zeros(0, np.int64)
    used, lv = np.unique(data["lv"][loops], return_inverse=True)
    return {"co": data["co"][used], "lv": lv, "lt": lt, "mats": [data["mats"][p] for p in polys],
            "cn": data["cn"][loops]}


def _piece_data(o):
    me = o.data
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50))
    d = _mesh_data(me)
    d.pop("ls")
    bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)
    return d


def _make_object(name, datas):
    co, faces, mats_per_face, cn = [], [], [], []
    off = 0
    for d in datas:
        co.append(d["co"])
        k = 0
        for n in d["lt"]:
            faces.append((d["lv"][k:k + n] + off).tolist())
            k += n
        mats_per_face += d["mats"]
        cn.append(d["cn"])
        off += len(d["co"])
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.vstack(co).tolist(), [], faces)
    mats = []
    for m in mats_per_face:
        if m not in mats:
            mats.append(m)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", [mats.index(m) for m in mats_per_face])
    me.shade_smooth()
    me.normals_split_custom_set(np.vstack(cn).tolist())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    return o


def _materials():
    return (xray("shell_body", (0.55, 0.75, 1.0)),
            xray("shell_glass", (0.25, 0.55, 1.0), strength=0.7, lo=0.05, hi=0.5, blend=0.25),
            xray("shell_seam", (0.70, 0.88, 1.0), strength=1.4, lo=0.35, hi=0.9, blend=0.3),
            xray("shell_trim", (0.30, 0.42, 0.62), strength=0.8, lo=0.1, hi=0.55, blend=0.2))


def _shell_bmesh(split):
    V, F = _star_mesh()
    me = bpy.data.meshes.new("body.shell_raw")
    me.from_pydata(V.tolist(), [], F)
    me.update()
    raw = bpy.data.objects.new("body.shell_raw", me)
    scene = bpy.context.scene
    scene.collection.objects.link(raw)
    cutters = []
    for ax, ar in zip((FRONT_AXLE_X, REAR_AXLE_X), ARCH_R):
        for yc in (-0.03, W + 0.03):
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=72, radius1=ar, radius2=ar, depth=0.56)
            for v in bm.verts:
                x, y, z = v.co
                v.co = (x + ax, -z + yc, y + TIRE_R)
            cm = bpy.data.meshes.new("arch")
            bm.to_mesh(cm)
            bm.free()
            c = bpy.data.objects.new("arch", cm)
            scene.collection.objects.link(c)
            c.hide_render = True
            cutters.append(c)
            b = raw.modifiers.new("arch", "BOOLEAN")
            b.operation = "DIFFERENCE"
            b.object = c
            b.solver = "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    cut = bpy.data.meshes.new_from_object(raw.evaluated_get(dg))
    for c in cutters:
        m = c.data
        bpy.data.objects.remove(c)
        bpy.data.meshes.remove(m)
    bpy.data.objects.remove(raw)
    bpy.data.meshes.remove(me)
    bm = bmesh.new()
    bm.from_mesh(cut)
    bpy.data.meshes.remove(cut)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        f.material_index = 0
    for Q, D, sel in _trim_regions():
        _region(Q, D, sel, bm, 3)
    for Q, D, sel in _glass_regions():
        _region(Q, D, sel, bm, 1)
    if split:
        layer = bm.edges.layers.int.new("panel_cut")
        paths = _cut_paths()
        segs = [_cut_path(bm, P, closed) for P, closed in paths]
        _mark_paths(bm, paths, segs, layer)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build_body():
    m_body, m_glass, m_seam, m_trim = _materials()
    bm = _shell_bmesh(True)
    names, labels = _classify(bm, bm.edges.layers.int["panel_cut"])
    me = bpy.data.meshes.new("body.shell_full")
    bm.to_mesh(me)
    bm.free()
    for m in (m_body, m_glass, m_seam, m_trim):
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50))
    full = _mesh_data(me)
    bpy.data.meshes.remove(me)
    pieces = {n: [_subset(full, np.nonzero(labels == i)[0])] for i, n in enumerate(names) if (labels == i).any()}
    for owner, q in _seam_owned():
        pid = f"exterior.{owner}" if owner else SHELL_ID
        pieces.setdefault(pid, []).append(_piece_data(tube("seam", [Vector(p) for p in q], 0.0045, m_seam, segs=4)))
    mp = _mirror_parts(m_body, m_glass, m_trim)
    for k, left in enumerate((True, False)):
        pieces.setdefault(f"exterior.mirror_{_side_name(left)}", []).extend(_piece_data(o) for o in mp[4 * k:4 * k + 4])
    hp = _handle_parts(m_body)
    for k, o in enumerate(hp):
        pid = f"exterior.handle_{('front', 'rear')[k // 2]}_{_side_name(k % 2 == 0)}"
        pieces.setdefault(pid, []).append(_piece_data(o))
    objs = []
    for pid in [SHELL_ID] + [p for p in PANELS if p in pieces] + [p for p in pieces if p not in PANELS and p != SHELL_ID]:
        o = _make_object(pid, pieces[pid])
        if pid == SHELL_ID:
            o["system"] = "body"
        else:
            o["system"] = "exterior"
            o["panel"] = True
            o["nombre_es"] = PANELS.get(pid, pid)
        objs.append(o)
    return objs


def build_shell():
    objs = build_body()
    for o in objs:
        a = o.data.attributes.get("custom_normal")
        if a:
            o.data.attributes.remove(a)
    o = join(SHELL_ID, objs)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(50))
    o.visible_shadow = False
    o["system"] = "body"
    return o
