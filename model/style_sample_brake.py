import bpy
import bmesh
import math
import sys
from pathlib import Path

ARGV = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(ARGV[0])
STYLE = ARGV[1] if len(ARGV) > 1 else "tecnico"
OUT.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection


def mat(name, color, metallic=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    return m


M = {
    "rubber": mat("rubber", (0.025, 0.025, 0.028), 0, 0.85),
    "alloy": mat("alloy", (0.72, 0.74, 0.77), 0.9, 0.32),
    "iron": mat("iron", (0.36, 0.37, 0.39), 0.85, 0.48),
    "steel": mat("steel", (0.62, 0.63, 0.65), 0.95, 0.30),
    "caliper": mat("caliper", (0.20, 0.21, 0.23), 0.6, 0.55),
    "friction": mat("friction", (0.10, 0.085, 0.07), 0, 0.9),
    "backing": mat("backing", (0.45, 0.42, 0.30), 0.8, 0.45),
    "axis": mat("axis", (0.75, 0.15, 0.12), 0, 0.6),
}


def finish(o, material, smooth=True):
    col.objects.link(o) if o.name not in col.objects else None
    o.data.materials.append(M[material])
    if smooth:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    return o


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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish(bpy.data.objects.new(name, me), material)


def box(name, center, dims, material, bevel=0.002, rot_y=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    if rot_y:
        me = o.data
        ca, sa = math.cos(rot_y), math.sin(rot_y)
        for v in me.vertices:
            x, y, z = v.co.x, v.co.y, v.co.z
            v.co = (x * ca - z * sa, y, x * sa + z * ca)
    o.data.materials.append(M[material])
    return o


def cyl(name, center, radius, depth, material, verts=32, axis="Y"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=center)
    o = bpy.context.object
    o.name = name
    if axis == "Y":
        o.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == "X":
        o.rotation_euler = (0, math.pi / 2, 0)
    bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(M[material])
    if verts > 8:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    return o


def join(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    return o


def polar(r, ang):
    return r * math.cos(ang), r * math.sin(ang)


tire_profile = [
    (0.178, -0.070), (0.200, -0.086), (0.255, -0.090), (0.280, -0.080), (0.2915, -0.065),
    (0.2915, -0.040), (0.284, -0.038), (0.284, -0.030), (0.2915, -0.028), (0.2915, -0.006),
    (0.284, -0.004), (0.284, 0.004), (0.2915, 0.006), (0.2915, 0.028), (0.284, 0.030),
    (0.284, 0.038), (0.2915, 0.040), (0.2915, 0.065), (0.280, 0.080), (0.255, 0.090),
    (0.200, 0.086), (0.178, 0.070), (0.186, 0.060), (0.186, -0.060),
]
tire = lathe("wheels.front_left.tire", tire_profile, "rubber", 96)

outer = [(0.186, -0.074), (0.178, -0.070), (0.176, -0.058), (0.162, -0.040), (0.156, 0.0),
         (0.162, 0.040), (0.176, 0.058), (0.178, 0.070), (0.186, 0.074)]
barrel = lathe("rim_barrel", outer + [(r - 0.006, y) for r, y in reversed(outer)], "alloy", 96)
face = lathe("rim_center", [(0.028, -0.062), (0.072, -0.058), (0.076, -0.040), (0.028, -0.040)], "alloy")
spokes = []
for k in range(5):
    a = math.pi / 2 + k * 2 * math.pi / 5
    for side in (-1, 1):
        cx, cz = polar(0.115, a)
        off = side * 0.016
        cx += -math.sin(a) * off
        cz += math.cos(a) * off
        spokes.append(box(f"spoke{k}{side}", (0.115, -0.047, off), (0.100, 0.020, 0.014), "alloy", 0.004, rot_y=a))
wheel = join("wheels.front_left.rim", [barrel, face] + spokes)

nuts = []
for k in range(4):
    x, z = polar(0.050, math.pi / 4 + k * math.pi / 2)
    nuts.append(cyl(f"nut{k}", (x, 0, z), 0.0105, 0.022, "steel", verts=6))
nuts = join("wheels.front_left.lug_nuts", nuts)

ring_a = lathe("ring_a", [(0.075, -0.011), (0.128, -0.011), (0.128, -0.004), (0.075, -0.004)], "iron", 96)
ring_b = lathe("ring_b", [(0.075, 0.004), (0.128, 0.004), (0.128, 0.011), (0.075, 0.011)], "iron", 96)
hat = lathe("hat", [(0.076, -0.011), (0.076, -0.046), (0.032, -0.046), (0.032, -0.039), (0.069, -0.039), (0.069, -0.011)], "iron")
vanes = [box(f"vane{k}", (0.1015, 0, 0), (0.047, 0.008, 0.004), "iron", 0, rot_y=k * 2 * math.pi / 30) for k in range(30)]
disc = join("brakes.front_left.disc", [ring_a, ring_b, hat] + vanes)

flange = lathe("flange", [(0.013, 0.0), (0.062, 0.0), (0.062, 0.012), (0.036, 0.012), (0.036, 0.058), (0.013, 0.058)], "steel")
boss = lathe("boss", [(0.013, -0.022), (0.030, -0.022), (0.030, 0.0), (0.013, 0.0)], "steel")
studs = []
for k in range(4):
    x, z = polar(0.050, math.pi / 4 + k * math.pi / 2)
    studs.append(cyl(f"stud{k}", (x, -0.022, z), 0.006, 0.044, "steel", verts=16))
axle_nut = cyl("axle_nut", (0, -0.028, 0), 0.016, 0.012, "steel", verts=6)
hub = join("axles.front_left.wheel_hub_bearing", [flange, boss, axle_nut] + studs)


def pad(name, y_plate, y_fric):
    plate = box(name + "_p", (0.106, y_plate, 0), (0.046, 0.005, 0.105), "backing", 0.002)
    fric = box(name + "_f", (0.106, y_fric, 0), (0.040, 0.010, 0.094), "friction", 0.002)
    ear1 = box(name + "_e1", (0.106, y_plate, 0.058), (0.018, 0.005, 0.014), "backing", 0.001)
    ear2 = box(name + "_e2", (0.106, y_plate, -0.058), (0.018, 0.005, 0.014), "backing", 0.001)
    return join(name, [plate, fric, ear1, ear2])


pad_out = pad("brakes.front_left.pad_outer", -0.0235, -0.016)
pad_in = pad("brakes.front_left.pad_inner", 0.0235, 0.016)

bridge = box("bridge", (0.143, 0.004, 0), (0.022, 0.092, 0.112), "caliper", 0.006)
fingers = box("fingers", (0.108, -0.036, 0), (0.060, 0.012, 0.086), "caliper", 0.004)
housing = box("housing", (0.110, 0.042, 0), (0.060, 0.016, 0.100), "caliper", 0.005)
piston = cyl("piston", (0.106, 0.064, 0), 0.031, 0.040, "caliper", verts=40)
arm1 = box("arm1", (0.118, 0.0, 0.070), (0.070, 0.070, 0.016), "iron", 0.004)
arm2 = box("arm2", (0.118, 0.0, -0.070), (0.070, 0.070, 0.016), "iron", 0.004)
pin1 = cyl("pin1", (0.140, 0.062, 0.060), 0.007, 0.036, "steel", verts=6)
pin2 = cyl("pin2", (0.140, 0.062, -0.060), 0.007, 0.036, "steel", verts=6)
bleeder = cyl("bleeder", (0.120, 0.074, 0.040), 0.004, 0.022, "steel", verts=12, axis="Z")
hose = cyl("hose", (0.106, 0.098, 0), 0.006, 0.030, "rubber", verts=16)
caliper = join("brakes.front_left.caliper", [bridge, fingers, housing, piston, arm1, arm2, pin1, pin2, bleeder, hose])

EXPLODE = {
    nuts: -0.88, tire: -0.64, wheel: -0.64, disc: -0.14, pad_out: -0.06,
    caliper: 0.0, pad_in: 0.03, hub: 0.10,
}
for o, dy in EXPLODE.items():
    o.location.y = dy

axis_line = cyl("_axis", (0, -0.38, 0), 0.0012, 1.35, "axis", verts=8)


def emission(name, color, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs["Emission"], out.inputs["Surface"])
    return m


def xray(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = 1.6
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.03
    mr.inputs["To Max"].default_value = 0.75
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(e.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def override(table):
    for o in scene.objects:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            key = slot.material.name.split(".")[0]
            if key in table:
                slot.material = table[key]


CFG = {
    "tecnico": dict(bg=(0.86, 0.87, 0.89), world=0.4, key=260, floor=(0.80, 0.81, 0.82), floor_rough=0.9,
                    lines=((0.08, 0.09, 0.11), 1.3), view="AgX"),
    "plano": dict(bg=(0.015, 0.06, 0.16), world=1.0, key=0, floor=None, floor_rough=1,
                  lines=((0.78, 0.92, 1.0), 1.5), view="Standard"),
    "rayosx": dict(bg=(0.006, 0.008, 0.014), world=1.0, key=0, floor=None, floor_rough=1,
                   lines=((0.45, 0.80, 1.0), 0.8), view="Standard"),
    "color": dict(bg=(0.95, 0.93, 0.88), world=1.0, key=120, floor=(0.93, 0.91, 0.86), floor_rough=1,
                  lines=((0.10, 0.09, 0.09), 2.4), view="Standard"),
    "realista": dict(bg=(0.03, 0.032, 0.036), world=0.6, key=420, floor=(0.035, 0.037, 0.04), floor_rough=0.28,
                     lines=None, view="AgX"),
}[STYLE]

if STYLE == "plano":
    fill = emission("fill", (0.015, 0.06, 0.16))
    override({k: fill for k in M})
    override({"axis": emission("axis_e", (1.0, 0.75, 0.2))})
elif STYLE == "rayosx":
    cyan = xray("x_cyan", (0.35, 0.75, 1.0))
    override({k: cyan for k in M})
    override({"friction": xray("x_amber", (1.0, 0.6, 0.15)), "backing": xray("x_amber2", (1.0, 0.6, 0.15)),
              "caliper": xray("x_red", (1.0, 0.25, 0.2)), "axis": emission("axis_e", (1.0, 1.0, 1.0), 0.6)})
elif STYLE == "color":
    override({
        "rubber": mat("c_rubber", (0.09, 0.09, 0.10), 0, 1), "alloy": mat("c_alloy", (0.80, 0.83, 0.86), 0, 1),
        "iron": mat("c_iron", (0.95, 0.55, 0.15), 0, 1), "steel": mat("c_steel", (0.30, 0.50, 0.75), 0, 1),
        "caliper": mat("c_caliper", (0.85, 0.15, 0.15), 0, 1), "friction": mat("c_fric", (0.20, 0.18, 0.17), 0, 1),
        "backing": mat("c_back", (0.98, 0.80, 0.20), 0, 1),
    })
elif STYLE == "realista":
    override({"caliper": mat("r_caliper", (0.55, 0.03, 0.03), 0.3, 0.35), "axis": mat("r_axis", (0.3, 0.3, 0.3), 0, 0.5)})
    bpy.data.objects["_axis"].hide_render = True

if CFG["floor"]:
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.2925))
    floor = bpy.context.object
    floor.name = "_floor"
    floor.data.materials.append(mat("floor", CFG["floor"], 0, CFG["floor_rough"]))

world = bpy.data.worlds.new("w")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*CFG["bg"], 1)
bg.inputs["Strength"].default_value = CFG["world"]
scene.world = world

target = bpy.data.objects.new("_t", None)
target.location = (0.02, -0.38, -0.02)
col.objects.link(target)

if CFG["key"]:
    key = bpy.data.lights.new("key", "AREA")
    key.energy = CFG["key"]
    key.size = 2.0
    ko = bpy.data.objects.new("key", key)
    ko.location = (1.8, -2.0, 2.2)
    col.objects.link(ko)
    ko.constraints.new("TRACK_TO").target = target
if STYLE == "realista":
    rim = bpy.data.lights.new("rim", "AREA")
    rim.energy = 300
    rim.size = 1.5
    ro = bpy.data.objects.new("rim", rim)
    ro.location = (-1.5, 1.2, 1.2)
    col.objects.link(ro)
    ro.constraints.new("TRACK_TO").target = target

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = 1.75
cam = bpy.data.objects.new("cam", cam_data)
cam.location = (target.location.x + 2.6, target.location.y - 1.25, target.location.z + 1.3)
col.objects.link(cam)
cam.constraints.new("TRACK_TO").target = target
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 80
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 24
scene.render.resolution_x = 1400
scene.render.resolution_y = 875
scene.view_settings.view_transform = CFG["view"]

if CFG["lines"]:
    scene.render.use_freestyle = True
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(120)
    ls = fs.linesets.new("lines")
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.linestyle.color = CFG["lines"][0]
    ls.linestyle.thickness = CFG["lines"][1]

scene.render.filepath = str(OUT)
bpy.ops.render.render(write_still=True)
