import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
REQUIRED = ("id", "nombre_es", "accion", "part_ids", "sistema", "intervalo_km", "intervalo_meses", "fuente", "notas")


def collect(node, out):
    if isinstance(node, dict):
        if "id" in node and "posicion_aprox" in node:
            out[node["id"]] = node
        else:
            for v in node.values():
                collect(v, out)
    elif isinstance(node, list):
        for v in node:
            collect(v, out)
    return out


def main():
    errors = []
    try:
        data = json.loads((HERE / "maintenance.json").read_text())
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: no carga maintenance.json: {e}")
        return 1
    parts = collect(json.loads((ROOT / "research" / "parts.json").read_text()), {})
    systems = {k.split(".")[0] for k in parts} | {"varios"}

    if "vehiculo" not in data:
        errors.append("falta el bloque vehiculo")
    tasks = data.get("tareas", [])
    seen = set()
    covered = set()
    for t in tasks:
        tid = t.get("id")
        for f in REQUIRED:
            if f not in t:
                errors.append(f"{tid}: falta el campo {f}")
        if tid in seen:
            errors.append(f"{tid}: id duplicado")
        seen.add(tid)
        if not t.get("part_ids"):
            errors.append(f"{tid}: part_ids vacío")
        for pid in t.get("part_ids", []):
            if pid not in parts:
                errors.append(f"{tid}: part_id inexistente {pid}")
            covered.add(pid)
        if t.get("sistema") not in systems:
            errors.append(f"{tid}: sistema desconocido {t.get('sistema')}")
        for v in t.get("variantes", []):
            if v.get("fuente") not in data.get("fuentes", {}):
                errors.append(f"{tid}: fuente de variante desconocida {v.get('fuente')}")

    uncovered = sorted(k for k, p in parts.items() if p.get("mantencion") and k not in covered)
    conflicts = [t["id"] for t in tasks if t.get("conflicto")]

    print(f"tareas: {len(tasks)}")
    print(f"piezas cubiertas: {len(covered)} de {len(parts)}")
    print(f"tareas con conflicto entre fuentes ({len(conflicts)}): {', '.join(conflicts)}")
    print(f"piezas con mantencion=true sin tarea ({len(uncovered)}):")
    for k in uncovered:
        print(f"  {k}  ({parts[k].get('nombre_es')})")
    for e in errors:
        print(f"ERROR: {e}")
    print("OK" if not errors else f"{len(errors)} errores")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
