import bpy
import bmesh
import math
import re

_MATS = {}


def mat(name, color, metallic=0.0, rough=0.5):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    _MATS[name] = m
    return m


def xray(name, color, strength=0.9, lo=0.0, hi=0.38, blend=0.16):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = lo
    mr.inputs["To Max"].default_value = hi
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(e.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    _MATS[name] = m
    return m


MATERIALS = {
    "rubber": ((0.025, 0.025, 0.028), 0.0, 0.85),
    "alloy": ((0.72, 0.74, 0.77), 0.9, 0.32),
    "iron": ((0.36, 0.37, 0.39), 0.85, 0.48),
    "steel": ((0.62, 0.63, 0.65), 0.95, 0.30),
    "caliper": ((0.20, 0.21, 0.23), 0.6, 0.55),
    "friction": ((0.10, 0.085, 0.07), 0.0, 0.9),
    "backing": ((0.45, 0.42, 0.30), 0.8, 0.45),
}


def M(key):
    color, metallic, rough = MATERIALS[key]
    return mat(key, color, metallic, rough)


def _to_obj(name, bm, material):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35))
    me.materials.append(M(material) if isinstance(material, str) else material)
    return bpy.data.objects.new(name, me)


def lathe(name, profile, material, segs=72):
    bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        rings.append([bm.verts.new((r * math.cos(a), y, r * math.sin(a))) for r, y in profile])
    n = len(profile)
    for i in range(segs):
        i2 = (i + 1) % segs
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((rings[i][j], rings[i][j2], rings[i2][j2], rings[i2][j]))
    return _to_obj(name, bm, material)


def box(name, center, dims, material, bevel=0.002, rot_y=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x *= dims[0]
        v.co.y *= dims[1]
        v.co.z *= dims[2]
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(dims) * 0.45), segments=2,
                        profile=0.5, affect="EDGES")
    ca, sa = math.cos(rot_y), math.sin(rot_y)
    for v in bm.verts:
        x, y, z = v.co.x + center[0], v.co.y + center[1], v.co.z + center[2]
        v.co = (x * ca - z * sa, y, x * sa + z * ca)
    return _to_obj(name, bm, material)


def cyl(name, center, radius, depth, material, verts=32, axis="Y"):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius, radius2=radius, depth=depth)
    for v in bm.verts:
        x, y, z = v.co
        if axis == "Y":
            x, y, z = x, -z, y
        elif axis == "X":
            x, y, z = z, y, -x
        v.co = (x + center[0], y + center[1], z + center[2])
    return _to_obj(name, bm, material)


SUB_UV = "sub"


def sub_key(name):
    base = re.sub(r"\.\d{3}$", "", name)
    base = re.sub(r"[_ ]?\d+$", "", base)
    return base or name


def join(name, objs, collection=None):
    bm = bmesh.new()
    mats = []
    keys, counts, spans = [], {}, []
    for o in objs:
        remap = []
        for m in o.data.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        start = len(bm.faces)
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[start:]:
            f.material_index = remap[f.material_index]
        k = sub_key(o.name)
        if k not in counts:
            keys.append(k)
            counts[k] = 0
        counts[k] += 1
        spans.append((start, len(bm.faces), keys.index(k)))
    if len(keys) > 1:
        uv = bm.loops.layers.uv.get(SUB_UV) or bm.loops.layers.uv.new(SUB_UV)
        bm.faces.ensure_lookup_table()
        for a, b, i in spans:
            for f in bm.faces[a:b]:
                for loop in f.loops:
                    loop[uv].uv = (i, 0.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for o in objs:
        old = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(old)
    out = bpy.data.objects.new(name, me)
    if len(keys) > 1:
        out["sub_names"] = "|".join(keys)
        out["sub_counts"] = "|".join(str(counts[k]) for k in keys)
    (collection or bpy.context.scene.collection).objects.link(out)
    return out


def shift(o, dx=0.0, dy=0.0, dz=0.0):
    for v in o.data.vertices:
        v.co.x += dx
        v.co.y += dy
        v.co.z += dz
    return o


def mirror_y(o):
    for v in o.data.vertices:
        v.co.y = -v.co.y
    o.data.flip_normals()
    return o


def rot180_axle(o):
    for v in o.data.vertices:
        v.co.x = -v.co.x
        v.co.z = -v.co.z
    return o


def polar(r, ang):
    return r * math.cos(ang), r * math.sin(ang)


from mathutils import Vector

MATERIALS.update({
    "aluminium": ((0.74, 0.75, 0.77), 0.9, 0.40),
    "cast_aluminium": ((0.60, 0.61, 0.63), 0.8, 0.60),
    "plastic_black": ((0.035, 0.035, 0.04), 0.0, 0.55),
    "plastic_grey": ((0.30, 0.31, 0.33), 0.0, 0.60),
    "plastic_white": ((0.86, 0.86, 0.82), 0.0, 0.45),
    "hose": ((0.05, 0.05, 0.055), 0.0, 0.75),
    "copper": ((0.80, 0.45, 0.25), 0.9, 0.35),
    "brass": ((0.78, 0.62, 0.28), 0.9, 0.35),
    "exhaust_steel": ((0.48, 0.44, 0.40), 0.8, 0.55),
    "zinc": ((0.70, 0.72, 0.70), 0.8, 0.45),
    "paint_black": ((0.04, 0.04, 0.045), 0.3, 0.45),
    "lamp_clear": ((0.92, 0.94, 0.96), 0.0, 0.10),
    "lamp_amber": ((1.00, 0.55, 0.05), 0.0, 0.25),
    "lamp_red": ((0.80, 0.04, 0.04), 0.0, 0.25),
    "pcb": ((0.05, 0.30, 0.12), 0.0, 0.50),
    "wire_red": ((0.75, 0.06, 0.05), 0.0, 0.60),
    "wire_black": ((0.03, 0.03, 0.03), 0.0, 0.60),
    "wire_loom": ((0.10, 0.10, 0.11), 0.0, 0.80),
    "fabric": ((0.12, 0.12, 0.13), 0.0, 0.95),
    "filter_paper": ((0.88, 0.80, 0.55), 0.0, 0.90),
})


def sphere(name, center, radius, material, segs=24):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=radius)
    for v in bm.verts:
        v.co = (v.co.x + center[0], v.co.y + center[1], v.co.z + center[2])
    return _to_obj(name, bm, material)


def curve(points, samples=8):
    pts = [Vector(p) for p in points]
    if len(pts) < 3:
        return pts
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(samples):
            t = s / samples
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def tube(name, points, radius, material, segs=12, caps=True):
    pts = [Vector(p) for p in points]
    n = len(pts)
    tangents = []
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        tangents.append((b - a).normalized())
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((1, 0, 0))
    normal = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
    bm = bmesh.new()
    rings = []
    for i in range(n):
        t = tangents[i]
        normal = (normal - t * normal.dot(t)).normalized()
        binormal = t.cross(normal)
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        rings.append([bm.verts.new(pts[i] + r * (math.cos(2 * math.pi * k / segs) * normal
                                                 + math.sin(2 * math.pi * k / segs) * binormal))
                      for k in range(segs)])
    for i in range(n - 1):
        for k in range(segs):
            k2 = (k + 1) % segs
            bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    if caps:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return _to_obj(name, bm, material)


def part(part_id, pieces, nombre_es=None):
    o = join(part_id, pieces)
    o["system"] = part_id.split(".")[0]
    if nombre_es:
        o["nombre_es"] = nombre_es
    return o
