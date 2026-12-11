import bpy
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import assemble
import layout

argv = sys.argv[sys.argv.index("--") + 1:]
OUT_DIR = Path(argv[0])
VIEWS = argv[1].split(",") if len(argv) > 1 else None
OUT_DIR.mkdir(parents=True, exist_ok=True)

built = assemble.build_all()
shell = built["body"][0]
scene = bpy.context.scene
assemble.add_floor()
cam, target = assemble.setup_scene()
scene.cycles.samples = 72
scene.render.resolution_x = 1600
scene.render.resolution_y = 900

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

L, W = layout.L, layout.W
views = {
    "iso": ((-4.0, -4.6, 3.6), (L / 2, W / 2, 0.60), 5.0),
    "iso_rear": ((7.6, 5.4, 3.6), (L / 2, W / 2, 0.60), 5.0),
    "side": ((L / 2, -8.0, 0.75), (L / 2, W / 2, 0.75), 4.3),
    "top": ((L / 2, W / 2 - 0.001, 9.0), (L / 2, W / 2, 0.0), 4.3),
    "engine_bay": ((-1.6, -1.6, 2.6), (0.60, W / 2, 0.50), 2.0),
}
for name in VIEWS or views:
    loc, tgt, scale = views[name]
    cam.location = loc
    target.location = tgt
    cam.data.ortho_scale = scale
    scene.render.filepath = str(OUT_DIR / f"car_{name}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "morning_ta.blend"))
for mod, objs in built.items():
    print("BUILT", mod, len(objs))
