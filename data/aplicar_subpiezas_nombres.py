import argparse
import fnmatch
import json
import os
import sys
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parent
SUBS = DATA / "subpiezas.json"
TABLA = DATA / "subpiezas_nombres.json"
CAMPOS = ("nombre_es", "que_es", "grupo", "cantidad", "oculta_en_lista")


def especificidad(patron):
    return (len(patron.replace("*", "")), -patron.count("*"))


def reglas_para(pid, piezas):
    if pid in piezas:
        return piezas[pid]
    candidatos = [p for p in piezas if "*" in p and fnmatch.fnmatchcase(pid, p)]
    if not candidatos:
        return None
    return piezas[max(candidatos, key=especificidad)]


def legible(code):
    t = code.replace("_", " ").strip()
    return t[:1].upper() + t[1:]


def aplicar(subs, piezas):
    cambios, sin_regla = 0, []
    for pid, info in subs.items():
        reglas = reglas_para(pid, piezas)
        for s in info.get("subpiezas", []):
            r = (reglas or {}).get(s["id"])
            if r is None:
                sin_regla.append((pid, s["id"]))
                continue
            for campo in CAMPOS:
                if campo in r:
                    if s.get(campo) != r[campo]:
                        s[campo] = r[campo]
                        cambios += 1
                elif campo not in ("nombre_es", "que_es") and campo in s:
                    del s[campo]
                    cambios += 1
    return cambios, sin_regla


def escribir(path, data):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".subpiezas.", suffix=".json")
    with os.fdopen(fd, "w") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, path)


def verificar(subs, piezas, dudas):
    total = 0
    sin_es = []
    for pid, info in subs.items():
        for s in info.get("subpiezas", []):
            total += 1
            n = s.get("nombre_es", "")
            if not n or n == legible(s["id"]) or not s.get("que_es"):
                sin_es.append(f"{pid} :: {s['id']} -> {n!r}")
    largas = []
    for patron, reglas in piezas.items():
        for code, r in reglas.items():
            q = len(r.get("que_es", "").split())
            if q > 15 or len(r.get("nombre_es", "").split()) > 6:
                largas.append(f"{patron} :: {code}")
    print(f"subpiezas: {total}  sin nombre en español o sin que_es: {len(sin_es)}")
    for x in sin_es:
        print("  ", x)
    if largas:
        print(f"entradas fuera de largo (nombre > 6 palabras o que_es > 15): {len(largas)}")
        for x in largas:
            print("  ", x)
    if dudas:
        print("dudas registradas en la tabla:")
        for d in dudas:
            print("  ", d)
    return not sin_es


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--simular", action="store_true")
    a = ap.parse_args()
    tabla = json.loads(TABLA.read_text())
    piezas = tabla["piezas"]
    subs = json.loads(SUBS.read_text())
    cambios, sin_regla = aplicar(subs, piezas)
    if cambios and not a.simular:
        escribir(SUBS, subs)
    print(f"campos actualizados: {cambios}" + (" (simulado)" if a.simular else ""))
    if sin_regla:
        print(f"subpiezas sin regla en la tabla: {len(sin_regla)}")
        for pid, code in sin_regla:
            print(f"   {pid} :: {code}")
    if a.verificar:
        ok = verificar(subs, piezas, tabla.get("dudas", []))
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
