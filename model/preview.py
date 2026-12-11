import bpy
import sys
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
import assemble
import layout

argv = sys.argv[sys.argv.index("--") + 1:]
MODULES = argv[0].split(",")
VIEWS = argv[1].split(",") if len(argv) > 1 else ["focus", "focus_back", "context"]
OUT_DIR = Path(__file__).parent / "out" / "preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

built = assemble.build_all(MODULES)
shell = built["body"][0]
mine = [o for m in MODULES for o in built[m]]
cam, target = assemble.setup_scene(light_bg=True)
scene = bpy.context.scene
scene.cycles.samples = 32
scene.render.resolution_x = 1280
scene.render.resolution_y = 800

pts = [o.matrix_world @ Vector(c) for o in mine for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center, span = (lo + hi) / 2, max((hi - lo).length, 0.2)

dirs = {
    "focus": Vector((-1.0, -1.2, 0.9)), "focus_back": Vector((1.0, 1.2, 0.9)),
    "focus_top": Vector((0.001, -0.001, 1.0)), "focus_side": Vector((0.0, -1.0, 0.05)),
    "focus_front": Vector((-1.0, 0.0, 0.05)), "focus_under": Vector((-0.6, -0.8, -1.0)),
}
tag = "_".join(MODULES)
for view in VIEWS:
    if view == "context":
        shell.hide_render = False
        cam.location = (-4.0, -4.6, 3.6)
        target.location = (layout.L / 2, layout.W / 2, 0.6)
        cam.data.ortho_scale = 5.0
    else:
        shell.hide_render = True
        target.location = center
        cam.location = center + dirs[view].normalized() * 8
        cam.data.ortho_scale = span * 1.15
    scene.render.filepath = str(OUT_DIR / f"{tag}_{view}.png")
    bpy.ops.render.render(write_still=True)

print(f"BBOX lo=({lo.x:.3f},{lo.y:.3f},{lo.z:.3f}) hi=({hi.x:.3f},{hi.y:.3f},{hi.z:.3f})")
for o in mine:
    d = o.dimensions
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"PART {o.name} dim=({d.x:.3f},{d.y:.3f},{d.z:.3f}) tris={tris}")
