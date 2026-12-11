# Ola 2 de la migración a TA: instrucciones comunes

El auto real es un Kia Morning/Picanto TA facelift 2017 (motor Kappa 1.25 MPI G4LA, caja manual de 5), no un JA. `model/layout.py` y `model/parts/engine.py` ya están migrados y son la referencia: nadie más los edita. `model/parts/wheel_brake.py` también está listo (165/60R14, freno trasero de tambor). La carrocería (`body_v2.py`) la está rehaciendo otro agente.

Lee, en este orden: `model/README.md` (contrato y herramientas; su descripción del vano aún es la del JA: manda `layout.py`), `model/MIGRACION_TA.md` (qué cambió en layout y qué debe hacer cada módulo), `model/layout.py` completo, `research/ta.md` y `research/correcciones_ta.json` (ubicaciones reales), y las fotos de `research/ref_ta/` y `research/ref_vano/` que te sirvan (ábrelas con Read).

Reglas:
- Editas solo tu módulo en `model/parts/`. No edites `layout.py`, `lib/geo.py`, `engine.py`, `wheel_brake.py`, `body_v2.py` ni los módulos de otros. Si necesitas que cambie una interfaz de layout, no la cambies: resuelve en tu lado y anótalo en el informe.
- Toma todas las posiciones de `layout` (constantes, `ENVELOPES`, `INTERFACES`, `bounds()`, `mirror()`); no dejes coordenadas fijas heredadas del JA.
- Si chocas con otro módulo, cede el de menor prioridad según `layout.PRIORITY`.
- Si agregas o quitas piezas, actualiza `research/parts.json` con el mismo esquema, y corrige las referencias en `data/maintenance.json` y `data/knowledge/*.json`; valida con `python3 data/validate.py` y `python3 data/validate_knowledge.py` (0 errores en total).
- Actualiza también en `research/parts.json` la `ubicacion` y `posicion_aprox` de las piezas que muevas.
- Verifica con `blender --background --python model/preview.py -- <tu_modulo> focus,focus_top,focus_side,context` (mira los PNG) y `blender --background --python model/check_overlaps.py -- <tu_modulo>`. Otros módulos se están moviendo al mismo tiempo: vuelve a correr el chequeo al final y deja solo contactos intencionales (roscas, bridas, correas sobre poleas, estrías).
- Archivos temporales en tu propia subcarpeta de `/private/tmp/claude-501/s/011423777144/scratchpad/`.
- Código sin comentarios. Español en nombres visibles.
- Informe final de menos de 15 líneas: qué moviste o rehiciste, piezas agregadas o quitadas, choques que quedan y con quién, y supuestos sin fuente.
