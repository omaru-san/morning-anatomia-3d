import bpy
import bmesh
import json
import math
import re
import sys
from pathlib import Path

argv = sys.argv[sys.argv.index("--") + 1:]
PARTS_JSON = Path(argv[0])
OUT_DIR = Path(argv[1])
OUT_DIR.mkdir(parents=True, exist_ok=True)

L, W, H = 3.595, 1.595, 1.495

SYSTEM_COLORS = {
    "engine": (0.62, 0.65, 0.70),
    "intake": (0.35, 0.75, 0.85),
    "exhaust": (0.80, 0.45, 0.20),
    "fuel": (0.30, 0.78, 0.38),
    "ignition": (1.00, 0.85, 0.25),
    "cooling": (0.20, 0.50, 1.00),
    "lubrication": (0.85, 0.65, 0.15),
    "transmission": (0.60, 0.45, 0.85),
    "axles": (0.55, 0.55, 0.60),
    "suspension_front": (0.25, 0.80, 0.70),
    "suspension_rear": (0.25, 0.80, 0.70),
    "steering": (0.95, 0.55, 0.75),
    "brakes": (0.95, 0.20, 0.20),
    "wheels": (0.10, 0.10, 0.11),
    "electrical": (1.00, 0.62, 0.10),
    "electronics": (1.00, 0.75, 0.20),
    "hvac": (0.45, 0.85, 1.00),
    "lighting": (1.00, 0.95, 0.70),
    "body": (0.70, 0.72, 0.78),
}

SKIP = {"body.hood", "body.doors_locks_hinges", "body.sunroof", "body.seat_belts"}

AXIS_Y = ("wheel_tire", "disc", "hub_bearing", "driveshaft", "steering.rack", "stabilizer_bar",
          "alternator", "compressor", "water_pump", "starter", "clutch", "oil_pump", "muffler",
          "tie_rod_end", "wiper", "high_mount", "torsion_beam")
AXIS_X = ("pipe", "lines", "cables", "harness", "fan", "column", "mdps", "horn", "fog_lamp",
          "booster", "intake_duct", "rail", "hoses", "turn_signal", "parking_sensors")


def collect(node, out):
    if isinstance(node, dict):
        if "id" in node and "posicion_aprox" in node:
            out.append(node)
        else:
            for v in node.values():
                collect(v, out)
    elif isinstance(node, list):
        for v in node:
            collect(v, out)


def axis_for(pid):
    if any(k in pid for k in AXIS_Y):
        return "Y"
    if any(k in pid for k in AXIS_X):
        return "X"
    return "Z"


def material(name, color, emission=0.35, metallic=0.3, rough=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = emission
    return m


def shell_material():
    m = bpy.data.materials.new("body_shell_xray")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (0.55, 0.75, 1.0, 1)
    emis.inputs["Strength"].default_value = 1.1
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.015
    mr.inputs["To Max"].default_value = 0.55
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def add_box(name, loc, dims):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new("bevel", "BEVEL")
    bev.width = min(dims) * 0.12
    bev.segments = 2
    return o


def add_cyl(name, loc, diameter, length, axis):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=diameter / 2, depth=length, location=loc)
    o = bpy.context.object
    o.name = name
    if axis == "Y":
        o.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == "X":
        o.rotation_euler = (0, math.pi / 2, 0)
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.shade_auto_smooth()
    return o


def build_part(p):
    pid = p["id"]
    pos = p["posicion_aprox"]
    loc = (pos["x"] * L, pos["y"] * W, pos["z"] * H)
    forma = str(p.get("forma", "")).lower()
    axis = axis_for(pid)

    count = 1
    mcount = re.match(r"\s*~?(\d)(?:-\d)?\s+(cilindros|cajas|placas|discos|bloques)", forma)
    if mcount:
        count = int(mcount.group(1))

    cyl = re.search(r"ø\s*(\d+)(?:-\d+)?(?:\s*x\s*(\d+))?", forma)
    box = re.search(r"(\d+)\s*x\s*(\d+)(?:\s*x\s*(\d+))?", forma) if not cyl else None

    objs = []
    if "esfera" in forma and cyl:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=int(cyl.group(1)) / 2000, location=loc)
        bpy.ops.object.shade_smooth()
        objs.append(bpy.context.object)
    elif "toro" in forma and cyl:
        bpy.ops.mesh.primitive_torus_add(major_radius=int(cyl.group(1)) / 2000, minor_radius=0.016,
                                         location=loc, rotation=(0, math.radians(65), 0))
        bpy.ops.object.shade_smooth()
        objs.append(bpy.context.object)
    elif cyl:
        d = int(cyl.group(1)) / 1000
        ln = int(cyl.group(2)) / 1000 if cyl.group(2) else (1.6 if axis == "X" and d < 0.04 else max(d * 0.6, 0.03))
        for i in range(count):
            off = (i - (count - 1) / 2) * max(d * 2.4, 0.09)
            l2 = (loc[0], loc[1] + off, loc[2]) if count > 1 else loc
            objs.append(add_cyl(pid, l2, d, ln, axis))
    elif box:
        a, b = int(box.group(1)) / 1000, int(box.group(2)) / 1000
        c = int(box.group(3)) / 1000 if box.group(3) else 0.02
        if "panel" in forma and (pid.startswith("cooling") or pid == "hvac.condenser"):
            dims = (c, a, b)
        elif any(k in pid for k in ("torsion_beam", "subframe", "wiper", "high_mount", "fuel.tank")):
            dims = (b, a, c)
        else:
            dims = (a, b, c)
        for i in range(count):
            off = (i - (count - 1) / 2) * (dims[1] * 1.5)
            l2 = (loc[0], loc[1] + off, loc[2]) if count > 1 else loc
            objs.append(add_box(pid, l2, dims))
    else:
        objs.append(add_box(pid, loc, (0.06, 0.06, 0.06)))

    if len(objs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active if len(objs) > 1 else objs[0]
    o.name = pid
    o["system"] = pid.split(".")[0]
    o["nombre_es"] = p.get("nombre_es", "")
    o["mantencion"] = bool(p.get("mantencion", False))
    return o


def build_shell():
    stations = [
        (0.00, 1.20, 0.30, 0.55, 0.62, 1.05),
        (0.08, 1.50, 0.20, 0.66, 0.72, 1.35),
        (0.45, 1.595, 0.17, 0.80, 0.86, 1.40),
        (0.88, 1.595, 0.16, 0.88, 0.95, 1.38),
        (1.25, 1.595, 0.16, 0.90, 1.28, 1.18),
        (1.60, 1.595, 0.16, 0.90, 1.47, 1.12),
        (2.30, 1.595, 0.16, 0.92, 1.495, 1.12),
        (3.00, 1.595, 0.17, 0.95, 1.46, 1.10),
        (3.35, 1.58, 0.20, 0.96, 1.36, 1.08),
        (3.53, 1.50, 0.25, 0.92, 1.05, 1.15),
        (3.595, 1.25, 0.32, 0.75, 0.82, 1.05),
    ]
    bm = bmesh.new()
    rings = []
    cy = W / 2
    for x, w, zb, belt, top, roofw in stations:
        h, r = w / 2, roofw / 2
        half = [
            (h * 0.80, zb), (h, zb + 0.10), (h, (zb + belt) / 2), (h, belt),
            (r + (h - r) * 0.35, belt + (top - belt) * 0.6), (r, top - 0.03 * min(1, (top - belt) * 5)), (r * 0.5, top),
        ]
        pts = half + [(-y, z) for y, z in reversed(half)]
        rings.append([bm.verts.new((x, cy + y, z)) for y, z in pts])
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.normal_update()
    me = bpy.data.meshes.new("body.shell")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("body.shell", me)
    bpy.context.collection.objects.link(o)
    sub = o.modifiers.new("subsurf", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 3
    for poly in me.polygons:
        poly.use_smooth = True
    o.data.materials.append(shell_material())
    o.visible_shadow = False
    o["system"] = "body"
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

data = json.loads(PARTS_JSON.read_text())
parts = []
collect(data, parts)

mats = {k: material(f"sys_{k}", v, emission=0.05 if k == "wheels" else 0.35) for k, v in SYSTEM_COLORS.items()}
roots = {}
for p in parts:
    if p["id"] in SKIP:
        continue
    o = build_part(p)
    system = o["system"]
    o.data.materials.append(mats.get(system, mats["body"]))
    if system not in roots:
        e = bpy.data.objects.new(system, None)
        scene.collection.objects.link(e)
        roots[system] = e
    o.parent = roots[system]

shell = build_shell()

bpy.ops.mesh.primitive_plane_add(size=40, location=(L / 2, W / 2, 0))
floor = bpy.context.object
floor.name = "_floor"
floor.data.materials.append(material("floor", (0.012, 0.015, 0.02), emission=0, metallic=0, rough=0.35))

world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.016, 0.024, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
scene.world = world

sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 2.5
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(40), math.radians(-20), math.radians(30))
scene.collection.objects.link(so)

target = bpy.data.objects.new("_target", None)
target.location = (L / 2, W / 2, 0.55)
scene.collection.objects.link(target)
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 55
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
tr = cam.constraints.new("TRACK_TO")
tr.target = target
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 24
scene.cycles.max_bounces = 8
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.view_settings.view_transform = "Standard"

views = {
    "front_34": ((-3.1, -3.3, 2.5), (L / 2, W / 2, 0.55), 55),
    "side": ((L / 2, -6.5, 0.9), (L / 2, W / 2, 0.7), 70),
    "top": ((L / 2, W / 2 - 0.01, 8.5), (L / 2, W / 2, 0.0), 70),
    "engine_bay": ((-1.3, -0.9, 1.9), (0.75, W / 2, 0.5), 50),
}
only = argv[2].split(",") if len(argv) > 2 else list(views)
for name in only:
    loc, tgt, lens = views[name]
    cam.location = loc
    target.location = tgt
    cam_data.lens = lens
    scene.render.filepath = str(OUT_DIR / f"blockout_{name}.png")
    bpy.ops.render.render(write_still=True)

floor.hide_render = True
bpy.ops.object.select_all(action="DESELECT")
for o in scene.objects:
    if o.name not in ("_floor", "_target", "cam", "sun"):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT_DIR / "morning_ja_blockout.glb"), use_selection=True,
                          export_extras=True, export_apply=True, export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "morning_ja_blockout.blend"))
print("PARTS_BUILT", len(parts) - len(SKIP))
