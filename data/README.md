# Datos de mantención

`maintenance.json` sale de `research/maintenance.md` (intervalos) y `research/ta.md` (ficha del TA). Validar con `python3 data/validate.py`.

- `vehiculo`: motor, transmisión, chasis, neumáticos, fluidos y capacidades, eléctrico, ampolletas y `pendientes`. `null` = no confirmado en la fuente.
- `fuentes`: las tres fuentes (`manual del propietario TA`, la principal; `pauta Kia Chile JA (generación siguiente, mismo motor)`, secundaria; `Kia Chile genérico (uso severo)`) con título, URL y alcance.
- `condiciones_severas`: letras A-L del manual TA y la lista de Kia Chile.
- `tareas[]`:
  - `id` estable, `nombre_es`, `accion` (`inspeccionar`, `reemplazar`, `ajustar`, `rotar`), `part_ids` (ids de `research/parts.json`), `sistema` (prefijo del id, o `varios`).
  - `intervalo_km`, `intervalo_meses`, `primer_km`, `primer_meses`, `hitos_km`: uso normal, lo que ocurra primero. Solo se llenan si las fuentes aplicables al TA (manual TA y Kia Chile genérico) concuerdan; si no, quedan en `null` y `conflicto` es `true`. La pauta del JA no cuenta para `conflicto`; solo llena el intervalo cuando el manual TA no da kilometraje (niveles, embrague, alineación, emisiones), y `notas` lo dice.
  - `severo_intervalo_km`, `severo_intervalo_meses`: igual para uso severo; `severo_regla: "mas_frecuente"` cuando el manual solo dice "más frecuente".
  - `variantes[]`: lo que dice cada fuente, sin elegir: `fuente`, `uso` (`normal`/`severo`), `accion` (`ninguna` = la fuente dice que no requiere servicio), intervalos, `regla` (`propietario` = control del dueño sin kilometraje), `condiciones`, `nota`.
  - `fuente` (fuentes presentes), `notas`, `datos_nulos` (qué quedó en `null` y por qué).

## Agrupación para el modo Mantención

`maintenance_groups.json` ordena los trabajos de `data/knowledge/*.json` (uno por pieza) en temas para el visor. Lo lee `viewer/build_mant.py`, que `viewer/build_data.py` llama para escribir la clave `mant` de `viewer/assets/app.json`; el visor la muestra con `viewer/mant.js`.

- `niveles[]`: los cuatro niveles de criticidad (1 seguridad, 2 avería cara, 3 rendimiento, 4 comodidad).
- `temas[]`: `id`, `corto` (nombre de una o dos palabras para las fichas), `nombre`, `sistema`, `criticidad`, `impacto` (qué pasa si se descuida), `tareas` (ids de `maintenance.json`; cada tarea va en un solo tema), `reglas` (`piezas`: patrones de id con `*`; `re` opcional sobre el nombre del trabajo) y `fusiones` (`nombre` + `re`: junta trabajos repetidos por pieza, como «Cambiar una ampolleta»).
- `tareas_cortas`: nombre de una o dos palabras de cada tarea de la pauta, para las fichas del plan por kilometraje.
- Un trabajo se asigna así: por su `task_id`; si no tiene, por la primera regla que calce en el orden del archivo; si ninguna calza, por `por_sistema`.
- `rutina.momentos[]`: control del propietario según el manual (al cargar bencina, cada mes, dos veces al año, una vez al año), cada ítem con su `tema` y `piezas`.

`python3 viewer/build_data.py` avisa con `AVISO mant:` si una tarea o un trabajo queda sin tema.
