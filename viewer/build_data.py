import json
from pathlib import Path

import build_mant

ROOT = Path(__file__).resolve().parent.parent
parts_src = json.loads((ROOT / "research" / "parts.json").read_text())
maint = json.loads((ROOT / "data" / "maintenance.json").read_text())

FAMILIAS = [
    ("motor", "Motor", ["engine", "lubrication", "ignition", "intake", "fuel", "exhaust", "cooling"]),
    ("transmision", "Transmisión", ["transmission", "axles"]),
    ("chasis", "Chasis y frenos", ["suspension_front", "suspension_rear", "steering", "brakes", "wheels"]),
    ("electrico", "Eléctrico", ["electrical", "fuses", "electronics", "lighting"]),
    ("confort", "Carrocería y clima", ["exterior", "body", "hvac"]),
]
ZONAS = [
    ("vano_motor", "Vano motor"), ("bajo_el_auto", "Bajo el auto"), ("rueda_delantera", "Ruedas delanteras"),
    ("rueda_trasera", "Ruedas traseras"), ("habitaculo", "Habitáculo"), ("maletero", "Maletero"),
    ("exterior_delantero", "Frente"), ("exterior_trasero", "Parte trasera"), ("techo", "Techo"),
]
family_of = {s: f for f, _, ss in FAMILIAS for s in ss}
EXTRA_NAMES = {"exterior": "Carrocería exterior"}

systems, parts, info = [], {}, {}
for s in parts_src["sistemas"]:
    systems.append({"id": s["id"], "nombre": s["nombre_es"], "familia": family_of.get(s["id"], "confort")})
    for p in s["piezas"]:
        parts[p["id"]] = {"nombre": p.get("nombre_es", p["id"]), "descripcion": p.get("descripcion", ""),
                          "ubicacion": p.get("ubicacion", ""), "sistema": s["id"]}

known = {s["id"] for s in systems}
for f in sorted((ROOT / "data" / "knowledge").glob("*.json")):
    if f.stem not in known:
        k = json.loads(f.read_text())
        systems.append({"id": f.stem, "nombre": k.get("nombre") or EXTRA_NAMES.get(f.stem, f.stem),
                        "familia": family_of.get(f.stem, "confort")})
if "exterior" not in {s["id"] for s in systems}:
    systems.append({"id": "exterior", "nombre": EXTRA_NAMES["exterior"], "familia": "confort"})

missing = []
for s in systems:
    f = ROOT / "data" / "knowledge" / f"{s['id']}.json"
    if not f.exists():
        missing.append(s["id"])
        continue
    k = json.loads(f.read_text())
    info[s["id"]] = k.get("como_funciona", {})
    if k.get("simple"):
        s["simple"] = k["simple"]
    for pid, v in k.get("piezas", {}).items():
        base = parts.setdefault(pid, {"nombre": v.get("nombre") or v.get("nombre_es") or pid, "descripcion": "",
                                      "ubicacion": "", "sistema": s["id"], "nueva": True})
        for key in ("funcion", "como_funciona", "zona", "relacionadas", "sintomas_falla", "mantenciones", "simple"):
            if v.get(key):
                base[key] = v[key]

sys_ids = {s["id"] for s in systems}
needed_by = {}
for s in systems:
    for n in (s.get("simple") or {}).get("necesita") or []:
        if n.get("sistema") in sys_ids and n["sistema"] != s["id"]:
            needed_by.setdefault(n["sistema"], []).append({"sistema": s["id"], "por_que": n.get("por_que", "")})
for s in systems:
    if s["id"] in needed_by:
        s["lo_necesitan"] = needed_by[s["id"]]
part_needed_by = {}
for pid, v in parts.items():
    for n in (v.get("simple") or {}).get("necesita") or []:
        if n.get("id") in parts and n["id"] != pid:
            part_needed_by.setdefault(n["id"], []).append({"id": pid, "por_que": n.get("por_que", "")})
for pid, rows in part_needed_by.items():
    parts[pid]["lo_necesitan"] = rows

tasks = []
for t in maint["tareas"]:
    rows = []
    for v in t.get("variantes") or []:
        rows.append({"fuente": v.get("fuente"), "uso": v.get("uso", "normal"), "accion": v.get("accion"),
                     "km": v.get("intervalo_km"), "meses": v.get("intervalo_meses"), "nota": v.get("nota")})
    if not rows:
        fuente = t.get("fuente")
        rows.append({"fuente": ", ".join(fuente) if isinstance(fuente, list) else fuente, "uso": "normal",
                     "accion": t.get("accion"), "km": t.get("intervalo_km"), "meses": t.get("intervalo_meses"),
                     "nota": t.get("notas")})
        if t.get("severo_intervalo_km") or t.get("severo_intervalo_meses"):
            rows.append({"fuente": rows[0]["fuente"], "uso": "severo", "accion": t.get("accion"),
                         "km": t.get("severo_intervalo_km"), "meses": t.get("severo_intervalo_meses"), "nota": None})
    tasks.append({"id": t["id"], "nombre": t["nombre_es"], "accion": t.get("accion"),
                  "part_ids": t.get("part_ids", []), "conflicto": bool(t.get("conflicto")), "intervalos": rows})

out = {"sistemas": systems, "familias": [{"id": f, "nombre": n, "sistemas": ss} for f, n, ss in FAMILIAS],
       "zonas": [{"id": z, "nombre": n} for z, n in ZONAS], "info": info, "piezas": parts, "tareas": tasks}
subs_path = ROOT / "data" / "subpiezas.json"
out["subpiezas"] = {pid: [{"id": s["id"], "n": s.get("mallas", 1), "nombre": s.get("nombre_es") or s["id"], "que_es": s.get("que_es") or "",
                           "grupo": s.get("grupo") or "", "cantidad": s.get("cantidad") or 0, "oculta": bool(s.get("oculta_en_lista"))}
                          for s in v.get("subpiezas", [])]
                    for pid, v in (json.loads(subs_path.read_text()) if subs_path.exists() else {}).items()}
out["mant"] = build_mant.build(ROOT, maint, parts)
dest = ROOT / "viewer" / "assets" / "app.json"
dest.write_text(json.dumps(out, ensure_ascii=False))
with_simple = sum(1 for v in parts.values() if v.get("simple"))
sys_simple = sum(1 for s in systems if s.get("simple"))
print("parts", len(parts), "tasks", len(tasks), "sin conocimiento:", missing, dest.stat().st_size, "bytes")
print("simple: sistemas", sys_simple, "/", len(systems), "piezas", with_simple, "/", len(parts))
