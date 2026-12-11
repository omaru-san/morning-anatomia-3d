import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
parts = {}
systems = []
for s in json.loads((ROOT / "research" / "parts.json").read_text())["sistemas"]:
    systems.append(s["id"])
    for p in s["piezas"]:
        parts[p["id"]] = s["id"]
tasks = {t["id"]: t for t in json.loads((ROOT / "data" / "maintenance.json").read_text())["tareas"]}

ZONAS = {"vano_motor", "bajo_el_auto", "rueda_delantera", "rueda_trasera", "habitaculo", "maletero",
         "exterior_delantero", "exterior_trasero", "techo"}
RELS = {"alimenta", "recibe_de", "accionada_por", "acciona", "montada_en", "sostiene", "controla",
        "controlada_por", "mide", "protege", "conecta_con"}
FLUJOS = {"aire", "combustible", "refrigerante", "aceite", "electricidad", "fuerza", "gases", "liquido_frenos",
          "refrigerante_ac", "senal", None}
DIF = {"basica", "intermedia", "avanzada", "taller"}

errors, covered = [], set()
V2 = "--v2" in sys.argv
only = [a for a in sys.argv[1:] if a != "--v2"]
ESTADOS = {"siempre", "contacto", "arranque", "motor_en_marcha", "motor_caliente", "en_movimiento", "al_frenar",
           "al_girar", "al_embragar", "a_demanda", "segun_condicion"}


def check_simple(tag, sv, known, is_system):
    if not isinstance(sv, dict):
        errors.append(f"{tag}: falta simple")
        return
    q = sv.get("que_es", "")
    if not q or len(q.split()) > 25:
        errors.append(f"{tag}: simple.que_es vacío o de más de 25 palabras")
    cf = sv.get("cuando_funciona") or {}
    if cf.get("estado") not in ESTADOS or not cf.get("texto"):
        errors.append(f"{tag}: simple.cuando_funciona inválido")
    nec = sv.get("necesita", [])
    key = "sistema" if is_system else "id"
    pool = set(systems) if is_system else known
    if not 1 <= len(nec) <= (5 if is_system else 4):
        errors.append(f"{tag}: simple.necesita con {len(nec)} elementos")
    for n in nec:
        if n.get(key) not in pool or not n.get("por_que"):
            errors.append(f"{tag}: simple.necesita inválido {n.get(key)}")
    if is_system:
        if not sv.get("como_funciona"):
            errors.append(f"{tag}: falta simple.como_funciona")
        con = sv.get("conecta_con", [])
        if not 2 <= len(con) <= 6:
            errors.append(f"{tag}: simple.conecta_con con {len(con)} elementos")
        for c in con:
            if c.get("sistema") not in systems or not c.get("como"):
                errors.append(f"{tag}: simple.conecta_con inválido {c.get('sistema')}")
    else:
        sf = sv.get("si_falla") or {}
        if not 1 <= len(sf.get("notaras", [])) <= 3:
            errors.append(f"{tag}: si_falla.notaras debe tener 1–3")
        if sf.get("puedo_seguir") not in {"si", "con_cuidado", "no"} or not sf.get("que_hacer"):
            errors.append(f"{tag}: si_falla incompleto")

for sysid in systems:
    if only and sysid not in only:
        continue
    f = ROOT / "data" / "knowledge" / f"{sysid}.json"
    if not f.exists():
        errors.append(f"{sysid}: falta el archivo")
        continue
    try:
        d = json.loads(f.read_text())
    except Exception as e:
        errors.append(f"{sysid}: JSON inválido: {e}")
        continue
    new_ids = {k for k, v in d.get("piezas", {}).items() if v.get("nueva")}
    known = set(parts) | new_ids
    if V2:
        check_simple(sysid, d.get("simple"), known, True)
    cf = d.get("como_funciona", {})
    if not cf.get("resumen"):
        errors.append(f"{sysid}: falta como_funciona.resumen")
    pasos = cf.get("pasos", [])
    if not 4 <= len(pasos) <= 9:
        errors.append(f"{sysid}: {len(pasos)} pasos (deben ser 4–9)")
    for i, p in enumerate(pasos):
        if not p.get("titulo") or not p.get("texto") or not p.get("part_ids"):
            errors.append(f"{sysid}: paso {i} incompleto")
        if p.get("flujo") not in FLUJOS:
            errors.append(f"{sysid}: paso {i} flujo inválido {p.get('flujo')}")
        for pid in p.get("part_ids", []):
            if pid not in known:
                errors.append(f"{sysid}: paso {i} id inexistente {pid}")
    for pid, v in d.get("piezas", {}).items():
        covered.add(pid)
        if V2:
            check_simple(pid, v.get("simple"), known, False)
        if pid not in known:
            errors.append(f"{sysid}: pieza inexistente {pid}")
        for k in ("funcion", "como_funciona"):
            if not v.get(k):
                errors.append(f"{pid}: falta {k}")
        if v.get("zona") not in ZONAS:
            errors.append(f"{pid}: zona inválida {v.get('zona')}")
        rel = v.get("relacionadas", [])
        if not 2 <= len(rel) <= 6:
            errors.append(f"{pid}: {len(rel)} relacionadas (2–6)")
        for r in rel:
            if r.get("id") not in known:
                errors.append(f"{pid}: relacionada inexistente {r.get('id')}")
            if r.get("relacion") not in RELS:
                errors.append(f"{pid}: relación inválida {r.get('relacion')}")
        seen = set()
        for m in v.get("mantenciones", []):
            if m.get("task_id") is not None and m["task_id"] not in tasks:
                errors.append(f"{pid}: task_id inexistente {m['task_id']}")
            seen.add(m.get("task_id"))
            if m.get("dificultad") not in DIF:
                errors.append(f"{pid}: dificultad inválida {m.get('dificultad')}")
            if not isinstance(m.get("requiere_taller"), bool):
                errors.append(f"{pid}: requiere_taller debe ser booleano")
            if m.get("requiere_taller") and not m.get("motivo_taller"):
                errors.append(f"{pid}: falta motivo_taller")
            for k in ("nombre", "herramientas", "pasos_resumen"):
                if k not in m:
                    errors.append(f"{pid}: mantención sin {k}")
        for tid, t in tasks.items():
            if pid in t.get("part_ids", []) and tid not in seen:
                errors.append(f"{pid}: falta la mantención de la tarea {tid}")
    for pid, s in parts.items():
        if s == sysid and pid not in d.get("piezas", {}):
            errors.append(f"{sysid}: falta la pieza {pid}")

for e in errors:
    print("ERROR", e)
print("PIEZAS_CUBIERTAS", len(covered), "ERRORES", len(errors))
sys.exit(1 if errors else 0)
