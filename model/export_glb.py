import bpy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import assemble

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(argv[0])
DRACO = len(argv) > 1 and argv[1] == "draco"
OUT.parent.mkdir(parents=True, exist_ok=True)

built = assemble.build_all()
replaced = {}
for mat in list(bpy.data.materials):
    if not mat.use_nodes:
        continue
    nodes = mat.node_tree.nodes
    if any(n.type == "BSDF_PRINCIPLED" for n in nodes):
        continue
    color = (0.55, 0.75, 1.0, 1.0)
    for n in nodes:
        if n.type == "EMISSION":
            color = tuple(n.inputs["Color"].default_value)
    new = bpy.data.materials.new(mat.name + "_gl")
    new.use_nodes = True
    b = new.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Alpha"].default_value = 0.15
    b.inputs["Roughness"].default_value = 0.3
    new["xray"] = True
    replaced[mat.name] = new
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    for slot in o.material_slots:
        if slot.material and slot.material.name in replaced:
            slot.material = replaced[slot.material.name]

SUBS = Path(__file__).resolve().parent.parent / "data" / "subpiezas.json"


def readable(code):
    t = code.replace("_", " ").strip()
    return t[:1].upper() + t[1:]


def write_subs(built):
    old = json.loads(SUBS.read_text()) if SUBS.exists() else {}
    out = {}
    for objs in built.values():
        for o in objs:
            if o.type != "MESH" or "sub_names" not in o:
                continue
            names = o["sub_names"].split("|")
            counts = [int(c) for c in o["sub_counts"].split("|")]
            uv = o.data.uv_layers.get("sub")
            acc = [[0.0, 0.0, 0.0, 0] for _ in names]
            if uv:
                mw = o.matrix_world
                for loop in o.data.loops:
                    i = int(round(uv.data[loop.index].uv[0]))
                    if 0 <= i < len(acc):
                        co = mw @ o.data.vertices[loop.vertex_index].co
                        a = acc[i]
                        a[0] += co.x; a[1] += co.y; a[2] += co.z; a[3] += 1
            prev = {s["id"]: s for s in old.get(o.name, {}).get("subpiezas", [])}
            subs = []
            for i, (n, c) in enumerate(zip(names, counts)):
                a = acc[i]
                k = max(a[3], 1)
                s = {"id": n, "mallas": c, "centroide": [round(a[0] / k, 4), round(a[1] / k, 4), round(a[2] / k, 4)],
                     "nombre_es": readable(n), "que_es": ""}
                p = prev.get(n)
                if p:
                    for f in ("nombre_es", "que_es"):
                        if p.get(f):
                            s[f] = p[f]
                    for f, v in p.items():
                        s.setdefault(f, v)
                subs.append(s)
            out[o.name] = {"subpiezas": subs}
    SUBS.write_text(json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=1) + "\n")
    return len(out), sum(len(v["subpiezas"]) for v in out.values())


bpy.context.view_layer.update()
n_parts, n_subs = write_subs(built)
bpy.ops.object.select_all(action="DESELECT")
count = 0
for mod, objs in built.items():
    for o in objs:
        o["module"] = mod
        o["part_id"] = o.name
        o.select_set(True)
        count += 1
kw = dict(filepath=str(OUT), use_selection=True, export_extras=True, export_apply=True, export_yup=True,
          export_materials="EXPORT", export_cameras=False, export_lights=False)
if DRACO:
    kw.update(export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)
bpy.ops.export_scene.gltf(**kw)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for objs in built.values() for o in objs)
print("EXPORTED", count, "objects", tris, "tris", OUT.stat().st_size, "bytes", n_parts, "parts with", n_subs, "subparts")
