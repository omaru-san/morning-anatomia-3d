import bpy
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import assemble

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VIEWS = argv[0].split(",") if argv and argv[0] else ["side", "front", "rear", "top", "iso", "iso_rear"]
MODE = argv[1] if len(argv) > 1 else "xray"
WITH_LIGHTS = len(argv) > 2 and argv[2] == "lights"
OUT_DIR = Path(__file__).parent / "out" / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
t0 = time.time()
from parts import body_v2 as B
from parts.body_v2 import build_shell, L, W
shell = build_shell()
print(f"SHELL built in {time.time() - t0:.1f}s tris={sum(len(p.vertices) - 2 for p in shell.data.polygons)}")

from parts.wheel_brake import build_corner, TIRE_R as WB_TIRE_R
k = B.TIRE_R / WB_TIRE_R
for corner, ax, right, front in (
    ("front_left", B.FRONT_AXLE_X, False, True), ("front_right", B.FRONT_AXLE_X, True, True),
    ("rear_left", B.REAR_AXLE_X, False, False), ("rear_right", B.REAR_AXLE_X, True, False),
):
    y = B.CY + B.TRACK / 2 if right else B.CY - B.TRACK / 2
    for o in build_corner(corner, (ax, y, B.TIRE_R), right, front):
        for v in o.data.vertices:
            v.co.x = ax + (v.co.x - ax) * k
            v.co.z = B.TIRE_R + (v.co.z - B.TIRE_R) * k

lights = []
if WITH_LIGHTS:
    from parts import lighting
    lights = lighting.build()
    for o in lights:
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        d = o.dimensions
        print(f"PART {o.name} dim=({d.x:.3f},{d.y:.3f},{d.z:.3f}) tris={tris}")

if MODE == "solid":
    paint = bpy.data.materials.new("paint")
    paint.use_nodes = True
    b = paint.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.62, 0.64, 0.68, 1)
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Metallic"].default_value = 0.3
    cols = {"shell_body": paint}
    for name, c in (("shell_glass", (0.03, 0.04, 0.06)), ("shell_seam", (0.05, 0.05, 0.05)),
                    ("shell_trim", (0.08, 0.08, 0.09))):
        m = bpy.data.materials.new(name + "_solid")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.2
        cols[name] = m
    for i, m in enumerate(shell.data.materials):
        if m.name in cols:
            shell.data.materials[i] = cols[m.name]
    shell.visible_shadow = True

scene = bpy.context.scene
cam, target = assemble.setup_scene(light_bg=(MODE == "solid"))
scene.cycles.samples = 24 if MODE == "solid" else 48
if MODE != "solid":
    assemble.add_floor()
    scene.render.use_freestyle = True
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(120)
    ls = fs.linesets.new("lines")
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_material_boundary = True
    ls.linestyle.color = (0.60, 0.82, 1.0)
    ls.linestyle.thickness = 1.2

views = {
    "side": ((L / 2, -8.0, 0.75), (L / 2, W / 2, 0.75), 4.3),
    "side_right": ((L / 2, W + 8.0, 0.75), (L / 2, W / 2, 0.75), 4.3),
    "front": ((-8.0, W / 2, 0.78), (0.0, W / 2, 0.78), 2.9),
    "rear": ((L + 8.0, W / 2, 0.78), (L, W / 2, 0.78), 2.9),
    "top": ((L / 2, W / 2 - 0.001, 9.0), (L / 2, W / 2, 0.0), 4.3),
    "iso": ((-4.0, -4.6, 2.6), (L / 2, W / 2, 0.70), 4.6),
    "iso_rear": ((7.6, 5.4, 2.6), (L / 2, W / 2, 0.70), 4.6),
    "front34": ((-4.5, -3.2, 1.6), (0.6, W / 2, 0.65), 2.6),
    "rear34": ((8.0, -3.0, 1.6), (3.0, W / 2, 0.75), 2.6),
    "engine_bay": ((-1.6, -1.6, 2.6), (0.60, W / 2, 0.50), 2.0),
    "mirror": ((-2.0, -2.6, 1.8), (1.18, 0.0, 1.0), 0.6),
    "head": ((-3.0, -2.6, 1.5), (0.25, 0.35, 0.75), 1.0),
    "tail": ((6.5, -2.2, 1.4), (3.45, 0.35, 0.90), 1.0),
}
photo = {
    "photo_side": ((1.906, 8.0, 0.997), (90.0, 0.0, 180.0), 479.2 * (8.0 - 1.55)),
    "photo_front": ((-3.868, W / 2 + 0.105, 0.962), (90.0 - math.degrees(0.0327), 0.0, -90.0), 3476.0),
    "photo_rear": ((L + 20.51, W / 2 - 0.0073, 0.655), (90.0 + math.degrees(0.0092), 0.0, 90.0), 14179.0),
    "photo_34f": ((-4.2, -2.3, 1.30), (1.35, 0.75, 0.60), 2900.0, 1239),
    "photo_34r": ((7.9, 3.9, 1.55), (1.95, 0.80, 0.62), 2900.0, 1197),
}
for name in VIEWS:
    if name in photo:
        loc, rot, fpx = photo[name][:3]
        height = photo[name][3] if len(photo[name]) > 3 else 1440
        if len(photo[name]) > 3:
            from mathutils import Vector
            rot = tuple(math.degrees(a) for a in (Vector(rot) - Vector(loc)).to_track_quat("-Z", "Y").to_euler())
        for c in cam.constraints:
            c.mute = True
        cam.data.type = "PERSP"
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.sensor_width = 36.0
        cam.data.lens = fpx * 36.0 / 1920.0
        cam.location = loc
        cam.rotation_euler = tuple(math.radians(a) for a in rot)
        scene.render.resolution_x, scene.render.resolution_y = 1920, height
        scene.render.film_transparent = True
    else:
        for c in cam.constraints:
            c.mute = False
        cam.data.type = "ORTHO"
        loc, tgt, scale = views[name]
        cam.location = loc
        target.location = tgt
        cam.data.ortho_scale = scale
        scene.render.resolution_x, scene.render.resolution_y = 1600, 900
        scene.render.film_transparent = False
    scene.render.filepath = str(OUT_DIR / f"body_v2_{MODE}_{name}.png")
    bpy.ops.render.render(write_still=True)
