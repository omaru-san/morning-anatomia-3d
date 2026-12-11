import bpy
import importlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from lib.geo import mat
import layout

CORE = {"body", "body_v2", "wheel_brake", "__init__"}


def available_modules():
    return sorted(p.stem for p in (HERE / "parts").glob("*.py") if p.stem not in CORE)


def build_all(modules=None, shell=True, wheels=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    if shell:
        try:
            from parts.body_v2 import build_body
            built["body"] = build_body()
        except ImportError:
            from parts.body import build_shell
            built["body"] = [build_shell()]
    if wheels:
        from parts.wheel_brake import build_corner
        objs = []
        for corner, ax, right, front in (
            ("front_left", layout.FRONT_AXLE_X, False, True), ("front_right", layout.FRONT_AXLE_X, True, True),
            ("rear_left", layout.REAR_AXLE_X, False, False), ("rear_right", layout.REAR_AXLE_X, True, False),
        ):
            y = layout.WHEEL_Y_RIGHT if right else layout.WHEEL_Y_LEFT
            objs += build_corner(corner, (ax, y, layout.TIRE_R), right, front)
        built["wheel_brake"] = objs
    for name in (available_modules() if modules is None else modules):
        mod = importlib.import_module(f"parts.{name}")
        objs = list(mod.build())
        for o in objs:
            if "system" not in o:
                o["system"] = o.name.split(".")[0]
        built[name] = objs
    return built


def setup_scene(light_bg=False):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    c = (0.55, 0.56, 0.58) if light_bg else (0.03, 0.035, 0.045)
    bg.inputs["Color"].default_value = (*c, 1)
    scene.world = world
    target = bpy.data.objects.new("_target", None)
    scene.collection.objects.link(target)
    for name, loc, energy in (("key", (-2.5, -3.5, 3.5), 380), ("fill", (5.5, -3.0, 2.0), 160), ("back", (2.0, 4.5, 3.0), 220)):
        light = bpy.data.lights.new(name, "AREA")
        light.energy = energy
        light.size = 3.0
        lo = bpy.data.objects.new(name, light)
        lo.location = loc
        scene.collection.objects.link(lo)
        lo.constraints.new("TRACK_TO").target = target
    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    cam.constraints.new("TRACK_TO").target = target
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 32
    scene.view_settings.view_transform = "AgX"
    return cam, target


def add_floor():
    bpy.ops.mesh.primitive_plane_add(size=40, location=(layout.L / 2, layout.W / 2, 0))
    floor = bpy.context.object
    floor.name = "_floor"
    floor.data.materials.append(mat("floor", (0.012, 0.014, 0.018), 0, 0.4))
    return floor
