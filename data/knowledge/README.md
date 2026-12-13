# Conocimiento por sistema

Un archivo `data/knowledge/<sistema>.json` por cada sistema de `research/parts.json`. Lo consume el visor (`viewer/`) para explicar cómo funciona cada sistema y cada pieza, cómo se relacionan y qué se necesita para mantenerlas. Texto en español de Chile, para el dueño del auto que no es mecánico: frases cortas, sin jerga sin explicar.

```json
{
  "sistema": "cooling",
  "como_funciona": {
    "resumen": "2–4 frases: para qué existe el sistema y la idea central de cómo trabaja.",
    "pasos": [
      {
        "titulo": "La bomba impulsa el refrigerante",
        "texto": "1–3 frases de lo que pasa en este paso.",
        "part_ids": ["cooling.water_pump", "engine.block"],
        "flujo": "refrigerante"
      }
    ]
  },
  "piezas": {
    "cooling.water_pump": {
      "funcion": "1–2 frases: qué hace.",
      "como_funciona": "2–4 frases: cómo lo hace.",
      "zona": "vano_motor",
      "relacionadas": [
        {"id": "engine.drive_belt", "relacion": "accionada_por", "nota": "La correa de accesorios la hace girar."}
      ],
      "sintomas_falla": ["Fuga de refrigerante bajo el lado derecho del motor", "Temperatura alta"],
      "mantenciones": [
        {
          "task_id": "sistema_refrigeracion_inspeccion",
          "nombre": "Inspección del sistema de refrigeración",
          "dificultad": "basica",
          "tiempo_min": 15,
          "herramientas": ["Linterna", "Guantes"],
          "insumos": [],
          "requiere_taller": false,
          "motivo_taller": null,
          "precauciones": ["Nunca abrir la tapa del radiador con el motor caliente."],
          "pasos_resumen": ["Con el motor frío, revisar…"],
          "fuente": "conocimiento general"
        }
      ]
    }
  }
}
```

Reglas:

- `pasos`: entre 4 y 9, en el orden real del recorrido (aire, combustible, refrigerante, aceite, electricidad, fuerza, gases de escape, líquido de frenos…). Cada paso nombra las piezas que intervienen con sus `part_ids`, en el orden en que el flujo las recorre; pueden ser piezas de otros sistemas. `flujo` es uno de: `aire`, `combustible`, `refrigerante`, `aceite`, `electricidad`, `fuerza`, `gases`, `liquido_frenos`, `refrigerante_ac`, `senal`, o `null` si el paso no es un recorrido.
- `zona`: `vano_motor`, `bajo_el_auto`, `rueda_delantera`, `rueda_trasera`, `habitaculo`, `maletero`, `exterior_delantero`, `exterior_trasero`, `techo`.
- `relacion`: `alimenta`, `recibe_de`, `accionada_por`, `acciona`, `montada_en`, `sostiene`, `controla`, `controlada_por`, `mide`, `protege`, `conecta_con`. Entre 2 y 6 relacionadas por pieza, solo ids que existen en `research/parts.json`. Una pieza eléctrica nombra su fusible y su relé específicos (`fuses.*`, con nombre y amperaje en la `nota`) en vez de la caja de fusibles genérica; si depende de varios, prioriza el que la deja sin funcionar del todo.
- `mantenciones`: una entrada por cada tarea de `data/maintenance.json` que incluya la pieza en sus `part_ids` (con ese `task_id`), más las que correspondan aunque no estén en la pauta (con `task_id: null`), por ejemplo cambiar una ampolleta o una pieza de desgaste. Si la pieza no tiene mantención razonable para el dueño, lista vacía.
- `dificultad`: `basica` (sin herramientas o con las del auto), `intermedia` (herramientas comunes y algo de práctica), `avanzada` (herramientas específicas, riesgo si se hace mal), `taller` (no hacer en casa).
- `requiere_taller: true` cuando hace falta equipo o herramienta especial (elevador, escáner, recuperadora de gas de A/C, prensa, alineadora, purgado de ABS, herramienta de sincronización), o hay riesgo de seguridad (airbags, frenos, combustible a presión, resortes comprimidos). `motivo_taller` lo explica en una frase.
- `herramientas`: nombres concretos con medida cuando se conoce con seguridad (por ejemplo "Dado de bujías de 16 mm", "Llave de filtro de aceite tipo copa"). Si la medida no está confirmada para este auto, pon la herramienta sin medida. No inventes torques ni medidas: inclúyelos solo si salen de una fuente y cita la fuente en `fuente`.
- Si agregas una pieza que no existe en `parts.json` (porque la investigación de fidelidad dice que el auto la tiene), márcala con `"nueva": true`.

Validar con `python3 data/validate_knowledge.py`.

## Versión 2: lenguaje directo, cuándo funciona y qué necesita

El dueño quiere entender rápido qué le pasa al auto, sin lenguaje científico. Estos campos se agregan a lo anterior (no se borra nada). Frases cortas, de conversación, sin siglas sin explicar.

En la raíz de cada archivo de sistema:

```json
"simple": {
  "que_es": "El motor es la máquina que quema bencina para hacer girar las ruedas.",
  "como_funciona": "Mezcla aire con bencina, la enciende con una chispa y esa pequeña explosión empuja piezas que giran. Lo hace miles de veces por minuto.",
  "cuando_funciona": {"estado": "motor_en_marcha", "texto": "Arranca cuando giras la llave hasta el fondo y sigue andando hasta que la cortas."},
  "necesita": [{"sistema": "fuel", "por_que": "Sin bencina no hay nada que quemar."}],
  "conecta_con": [{"sistema": "cooling", "como": "El refrigerante le saca el calor para que no se funda."}]
}
```

En cada pieza:

```json
"simple": {
  "que_es": "La batería guarda la electricidad para hacer partir el auto.",
  "cuando_funciona": {"estado": "siempre", "texto": "Siempre tiene carga; trabaja más fuerte al dar el arranque."},
  "necesita": [{"id": "electrical.alternator", "por_que": "El alternador la recarga mientras el motor anda."}],
  "si_falla": {
    "notaras": ["El auto no parte o parte lento", "Luces débiles"],
    "puedo_seguir": "no",
    "que_hacer": "Hacer puente con otro auto y medir la batería; si tiene más de 4 años, cambiarla."
  }
}
```

Reglas:

- `que_es`: una sola frase, máximo 25 palabras, que entienda alguien que nunca abrió un capó. `como_funciona` de sistema: máximo 3 frases.
- `estado` (cuándo entra en funcionamiento), uno de: `siempre` (aunque el auto esté apagado), `contacto` (llave en ON, sin arrancar), `arranque` (solo al dar el arranque), `motor_en_marcha`, `motor_caliente` (cuando el motor alcanza temperatura), `en_movimiento` (cuando el auto rueda), `al_frenar`, `al_girar` (al mover el volante), `al_embragar` (al pisar el embrague o pasar cambios), `a_demanda` (cuando el conductor lo enciende o lo usa), `segun_condicion` (solo ante una condición: lluvia, choque, calor, etc.). `texto`: una frase que lo explique en este auto (llave física, sin botón de encendido).
- `necesita` (prerrequisitos: sin esto no funciona): de sistema, 1–5 sistemas (ids de `research/parts.json`); de pieza, 1–4 piezas (ids existentes, de cualquier sistema). `por_que`: una frase corta.
- `conecta_con` (solo sistemas): 2–6 sistemas con los que intercambia algo, incluidos los de `necesita`; `como`: una frase corta que diga qué se pasan.
- `si_falla.notaras`: 1–3 señales que el conductor percibe (ruido, olor, luz en el tablero, cómo se siente al manejar), 8 palabras o menos cada una. `puedo_seguir`: `si` (no urge), `con_cuidado` (se puede llegar a destino o al taller, revisarlo pronto), `no` (detenerse o no partir). `que_hacer`: una frase, lo primero que debe hacer el dueño.

Validar con `python3 data/validate_knowledge.py --v2 <sistemas>`.

## Subpiezas (`data/subpiezas.json`)

Cada pieza del modelo está hecha de subpiezas con nombre de código (las primitivas que el módulo de Blender pasa a `part()` o `join()`). La exportación (`model/export_glb.py`) guarda en el GLB a qué subpieza pertenece cada triángulo y regenera `data/subpiezas.json`. Las repeticiones con el mismo nombre (`stud`, `stud_2`, `stud.001`…) se agrupan en una sola subpieza.

```json
{
 "engine.block": {
  "subpiezas": [
   {"id": "ex_stud", "mallas": 8, "centroide": [0.61, 0.93, 0.52], "nombre_es": "Ex stud", "que_es": ""}
  ]
 }
}
```

- `id`, `mallas` y `centroide` (metros, coordenadas globales del modelo) los escribe la exportación; no se editan a mano.
- `nombre_es`: nombre en español para el dueño, en singular, sin el número de repeticiones (el visor agrega "×8" a partir de `mallas`). Ejemplo: `ex_stud` → "Espárrago del escape". Mientras nadie lo complete, la exportación pone el nombre de código legible ("Ex stud").
- `que_es`: una frase de 15 palabras o menos que diga qué es o para qué sirve; vacía si no aporta.
- Al volver a exportar se conservan `nombre_es`, `que_es` y cualquier otro campo agregado a mano para cada `id` que siga existiendo; las subpiezas que desaparecen del modelo se descartan.
- Después de editar, correr `python3 viewer/build_data.py` para pasarlo a `viewer/assets/app.json`.

Campos opcionales (los conserva la exportación como cualquier campo agregado a mano):

- `grupo`: identificador (snake_case) que comparten las subpiezas de una misma pieza del modelo que en el auto son una sola cosa real, porque el modelo la arma con varias primitivas (paredes, caras, segmentos, rebordes). Todas las del grupo llevan el mismo `nombre_es` y `que_es`. El visor muestra una sola fila por grupo y no suma sus `mallas`.
- `cantidad`: cuántas hay de verdad en el auto; va en las subpiezas con `grupo` (por ejemplo `spoke` y `spoke_face` → "Rayo de la llanta", `cantidad: 8`). En un grupo sin `cantidad` el visor no muestra "×N". Sin `grupo`, el visor sigue usando `mallas`.
- `oculta_en_lista: true`: detalle de forma del modelo sin función propia; el visor puede omitirlo de la lista.

### Tabla de nombres (`data/subpiezas_nombres.json`)

Los textos escritos a mano se mantienen en una tabla aparte para reaplicarlos tras una reexportación:

```json
{
 "dudas": ["engine.block :: bolt — …"],
 "piezas": {
  "wheels.*.wheel_tire": {
   "spoke": {"nombre_es": "Rayo de la llanta", "que_es": "Brazo que une el centro con el aro.", "grupo": "rayo", "cantidad": 8}
  }
 }
}
```

- Las claves de `piezas` son ids de `research/parts.json` o patrones con `*` (`brakes.front_*.caliper`). Un id exacto gana sobre un patrón; entre patrones, gana el más específico.
- Dentro de cada pieza, la clave es el `id` de la subpieza (nombre de código ya normalizado por la exportación).
- `dudas`: entradas que conviene revisar con más información.

Aplicar (relee `subpiezas.json` y solo toca `nombre_es`, `que_es`, `grupo`, `cantidad` y `oculta_en_lista`, por id de pieza y de subpieza):

```bash
python3 data/aplicar_subpiezas_nombres.py --verificar
```

`--simular` muestra los cambios sin guardar. `--verificar` cuenta las subpiezas que siguen con el nombre de código o sin `que_es` (sale con error si hay alguna), revisa largos y lista las dudas. Si una reexportación agrega subpiezas nuevas, aparecen como "sin regla": agregarlas a la tabla y volver a correr el comando.
