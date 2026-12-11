import bpy
import bmesh
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).parent))
import assemble

built = assemble.build_all(shell=False)
bpy.context.view_layer.update()
items = []
for mod, objs in built.items():
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        tree = BVHTree.FromBMesh(bm)
        cos = [v.co.copy() for v in bm.verts]
        bm.free()
        lo = Vector((min(c.x for c in cos), min(c.y for c in cos), min(c.z for c in cos)))
        hi = Vector((max(c.x for c in cos), max(c.y for c in cos), max(c.z for c in cos)))
        items.append((mod, o.name, tree, lo, hi))

same = "--all" in sys.argv
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
only = [a for a in args if not a.startswith("--")]
rows = []
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        a, b = items[i], items[j]
        if a[0] == b[0] and not same:
            continue
        if only and a[0] not in only and b[0] not in only:
            continue
        if any(a[3][k] > b[4][k] or b[3][k] > a[4][k] for k in range(3)):
            continue
        n = len(a[2].overlap(b[2]))
        if n:
            rows.append((n, a[0], a[1], b[0], b[1]))
for n, ma, na, mb, nb in sorted(rows, reverse=True):
    print(f"OVERLAP {n:5d}  {na} [{ma}]  x  {nb} [{mb}]")
print("PAIRS", len(rows), "OBJECTS", len(items))
