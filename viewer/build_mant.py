import json
import re
from collections import Counter
from fnmatch import fnmatchcase

RANK = {"basica": 0, "intermedia": 1, "avanzada": 2, "taller": 3}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower().translate(str.maketrans("áéíóúñü", "aeiounu"))).strip("_")


def who(m):
    return "taller" if m.get("requiere_taller") or m.get("dificultad") in ("taller", "avanzada") else "yo"


def build(root, maint, parts):
    cfg = json.loads((root / "data" / "maintenance_groups.json").read_text())
    temas = cfg["temas"]
    by_id = {t["id"]: t for t in temas}
    task_tema = {tid: t["id"] for t in temas for tid in t.get("tareas", [])}
    tasks = {t["id"]: t for t in maint["tareas"]}
    warnings = [f"tarea sin tema: {tid}" for tid in tasks if tid not in task_tema]
    warnings += [f"tema {t['id']}: tarea desconocida {tid}" for t in temas for tid in t.get("tareas", []) if tid not in tasks]

    def tema_of(pid, m):
        if m.get("task_id") in task_tema:
            return task_tema[m["task_id"]]
        for t in temas:
            for r in t.get("reglas", []):
                if any(fnmatchcase(pid, g) for g in r["piezas"]) and (not r.get("re") or re.search(r["re"], m["nombre"])):
                    return t["id"]
        return cfg["por_sistema"].get(pid.split(".")[0])

    buckets = {t["id"]: {} for t in temas}
    for pid, p in parts.items():
        for i, m in enumerate(p.get("mantenciones") or []):
            tid = tema_of(pid, m)
            if tid not in buckets:
                warnings.append(f"trabajo sin tema: {pid} / {m['nombre']}")
                continue
            fusion = next((f["nombre"] for f in by_id[tid].get("fusiones", []) if re.search(f["re"], m["nombre"])), None)
            key = ("f", fusion) if fusion else ("t", m["task_id"]) if m.get("task_id") else ("n", m["nombre"])
            buckets[tid].setdefault(key, []).append((pid, i, m))

    out_temas = []
    for t in temas:
        jobs = []
        for (kind, key), rows in buckets[t["id"]].items():
            names = {m["nombre"] for _, _, m in rows}
            task_ids = Counter(m["task_id"] for _, _, m in rows if m.get("task_id"))
            task_id = task_ids.most_common(1)[0][0] if task_ids else None
            nombre = key if kind == "f" else next(iter(names)) if len(names) == 1 else tasks[key]["nombre_es"] if kind == "t" else key
            whos = {who(m) for _, _, m in rows}
            jobs.append({
                "id": slug(nombre), "nombre": nombre, "task_id": task_id,
                "quien": whos.pop() if len(whos) == 1 else "mixto",
                "dificultad": max((m.get("dificultad") for _, _, m in rows), key=lambda d: RANK.get(d, 0)),
                "tiempo_min": max((m.get("tiempo_min") or 0 for _, _, m in rows), default=0) or None,
                "uniforme": len(names) == 1,
                "entradas": [{"pieza": pid, "i": i, "nombre": m["nombre"], "quien": who(m)} for pid, i, m in rows],
            })
        if not jobs:
            warnings.append(f"tema vacío: {t['id']}")
            continue
        out_temas.append({k: t[k] for k in ("id", "corto", "nombre", "sistema", "criticidad", "impacto")} | {"trabajos": jobs})

    plan = {}
    for tid, t in tasks.items():
        variants = t.get("variantes") or []
        alt = next((v for v in variants if v.get("uso", "normal") == "normal" and v.get("intervalo_km")), None)
        row = {"tema": task_tema.get(tid), "corto": cfg.get("tareas_cortas", {}).get(tid) or t["nombre_es"], "accion": t.get("accion"), "km": t.get("intervalo_km"), "meses": t.get("intervalo_meses"),
               "primer_km": t.get("primer_km"), "hitos_km": t.get("hitos_km"), "severo_km": t.get("severo_intervalo_km"),
               "severo_meses": t.get("severo_intervalo_meses"),
               "propietario": next((v.get("nota") for v in variants if v.get("regla") == "propietario"), None)}
        if not row["km"] and not row["hitos_km"] and alt:
            row["alt_km"], row["alt_fuente"] = alt["intervalo_km"], alt.get("fuente")
        plan[tid] = row

    tema_ids = {t["id"] for t in out_temas}
    for mom in cfg["rutina"]["momentos"]:
        for it in mom["items"]:
            if it["tema"] not in tema_ids:
                warnings.append(f"rutina: tema desconocido {it['tema']}")
            missing = [p for p in it.get("piezas", []) if p not in parts]
            if missing:
                warnings.append(f"rutina: piezas desconocidas {missing}")
                it["piezas"] = [p for p in it["piezas"] if p in parts]

    n_jobs = sum(len(t["trabajos"]) for t in out_temas)
    n_rows = sum(len(j["entradas"]) for t in out_temas for j in t["trabajos"])
    print(f"mant: {len(out_temas)} temas, {n_jobs} trabajos (de {n_rows} por pieza), {len(plan)} tareas de pauta")
    for w in warnings:
        print("  AVISO mant:", w)
    return {"niveles": cfg["niveles"], "temas": out_temas, "plan": plan, "rutina": cfg["rutina"],
            "severo": maint.get("condiciones_severas", {}).get("Kia Chile genérico (uso severo)", [])}
