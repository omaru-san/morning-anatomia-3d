# Modelo 3D — Kia Morning TA 2017 (EX 1.2 manual)

Modelo generado por scripts de Blender (5.2, headless). Cada pieza es un objeto con el `id` de `research/parts.json`.

## Sistema de coordenadas (metros, global)

- `x`: 0 en la punta del parachoques delantero, crece hacia atrás (largo 3.595).
- `y`: 0 en el costado izquierdo (conductor, volante a la izquierda), crece hacia el copiloto (ancho 1.595).
- `z`: 0 en el suelo, hacia arriba (alto 1.490).
- Ejes: delantero `x=0.700`, trasero `x=3.085`; centros de rueda en `y=0.0895` y `y=1.5055`, radio de neumático 0.277.
- Motor transversal: admisión por delante del bloque, escape y catalizador por detrás; caja al lado izquierdo; distribución y correa de accesorios en el extremo derecho. Los valores vigentes están siempre en `layout.py`.

`layout.py` da las constantes, `pos(id)` (posición de `parts.json` en metros), `info(id)`, `parts(sistema)`, `hood_z(x)` (altura del capó) y `ENVELOPES` (caja envolvente acordada de bloque, caja de cambios, radiador, batería y estanque). Las posiciones de `parts.json` son aproximadas (muchas de confianza baja): úsalas como punto de partida y corrígelas con criterio mecánico para que las piezas conecten entre sí y no se atraviesen.

## Contrato de un módulo de piezas

Archivo `model/parts/<nombre>.py` con una función `build()` que devuelve la lista de objetos creados.

- Un objeto por `id` de `parts.json`, con ese nombre exacto. Se crea con `part(id, [piezas], nombre_es)` de `lib/geo.py`, que une las piezas y lo enlaza a la escena.
- Geometría en coordenadas globales (el objeto queda con origen en 0,0,0).
- Primitivas de `lib/geo.py`: `box`, `cyl`, `lathe` (perfil de revolución alrededor del eje Y local), `sphere`, `tube(puntos, radio)`, `curve(puntos)` (suaviza un recorrido), `shift`, `mirror_y`, `polar`. Ver `parts/wheel_brake.py` como ejemplo.
- Materiales: claves de `MATERIALS` en `lib/geo.py`, o `mat("nombre_unico", color, metallic, rough)` para uno propio.
- No uses `bpy.ops` salvo que sea imprescindible; no cambies la escena, cámara ni luces.

## Estilo

Técnico semi-realista: cada pieza con su forma y proporciones reales reconocibles (como una ilustración de manual de taller), materiales simples, sin texturas ni tornillería menor. Nada de cajas genéricas: un filtro de aceite se ve como filtro de aceite, un alternador como alternador. Presupuesto orientativo: 300–4.000 triángulos por pieza según su importancia.

## Vista previa

```
blender --background --python model/preview.py -- <modulo>[,<modulo>] [vistas]
```

Escribe en `model/out/preview/<modulo>_<vista>.png`. Vistas: `focus`, `focus_back`, `focus_top`, `focus_side`, `focus_front`, `focus_under` (solo las piezas del módulo más las ruedas, encuadre automático) y `context` (auto completo con carrocería translúcida). Imprime la caja envolvente y dimensiones/triángulos por pieza.

## Auto completo

```
blender --background --python model/build_car.py -- model/out [vistas]
```

## Integración

`layout.INTERFACES` tiene las coordenadas de acople acordadas (eje del cigüeñal, caras del bloque, plano de la correa y poleas, lumbreras, eje del diferencial, ojos de los brazos de dirección, etc.) y `layout.PRIORITY` el orden de prioridad: cuando dos piezas de módulos distintos chocan, cede el módulo que está más abajo en la lista.

```
blender --background --python model/check_overlaps.py -- <modulo>
```

Lista los pares de piezas de módulos distintos cuyas mallas se cruzan (solo los que involucran al módulo indicado). Los contactos buscados (una pieza apoyada o atornillada en otra) son aceptables; lo que no debe quedar son volúmenes metidos uno dentro de otro. `preview.py` acepta varios módulos separados por coma para verlos juntos.

## Animación del motor

El motor trae la mecánica interior como objetos separados, posados en un ángulo de cigüeñal fijo (`model_crank_deg`, 60°). Sus propiedades personalizadas salen como `extras` en el GLB (`export_glb.py` usa `export_extras=True`). Ángulos en grados; distancias en metros y en coordenadas globales del modelo (en el GLB, y arriba). El giro positivo es el sentido real del motor: horario visto desde la polea (eje `(0, -1, 0)`, regla de la mano derecha).

Ángulo de ciclo de un cilindro: `ciclo = (θ - crank_phase_deg) mod 720`, con θ el ángulo del cigüeñal y `ciclo = 0` el punto muerto superior de compresión. Orden de encendido 1-3-4-2: `crank_phase_deg` vale 0, 540, 180 y 360 para los cilindros 1, 2, 3 y 4.

| Objeto | Propiedades | Uso |
|---|---|---|
| `engine.crankshaft` | `axis_origin`, `axis_dir`, `model_crank_deg`, `firing_order` | Rotar en θ - `model_crank_deg` alrededor del eje. Incluye polea, amortiguador, piñón de la cadena y engranaje de la bomba. |
| `engine.piston_1..4` | `cylinder`, `crank_phase_deg`, `stroke`, `rod_length`, `cylinder_axis_dir`, `crank_axis_origin`, `crank_axis_dir`, `model_crank_deg` | Con φ = θ - `crank_phase_deg` y r = `stroke`/2, el pasador está a `r·cos φ + √(L² - (r·sin φ)²)` del eje del cigüeñal sobre `cylinder_axis_dir`; trasladar el pistón la diferencia con el valor en `model_crank_deg`. |
| `engine.connecting_rod_1..4` | las mismas del pistón | Ojo chico sigue al pasador del pistón; ojo grande a la muñequilla `eje + r·(-sin φ, cos φ)` en el plano x-z (x hacia atrás, z arriba); rotar la biela en el plano x-z para unir ambos. |
| `engine.camshaft_intake`, `engine.camshaft_exhaust` | `axis_origin`, `axis_dir`, `ratio` (0.5), `cam`, `model_crank_deg` | Rotar `ratio`·(θ - `model_crank_deg`) alrededor de su eje. Incluyen piñón, variador CVVT y rueda del sensor CMP. |
| `engine.valves_intake_1..4`, `engine.valves_exhaust_1..4` | `cylinder`, `cam`, `lift`, `open_deg`, `close_deg`, `crank_phase_deg`, `valve_axis_dir`, `model_crank_deg`, `model_lift` | Con `ciclo` del cilindro, alzada = `lift`·sin²(π·(ciclo - open_deg)/(close_deg - open_deg)) entre `open_deg` y `close_deg` (módulo 720), 0 fuera. Trasladar válvulas, retenes, resortes (escalar su largo) y taqués `alzada - model_lift` sobre `valve_axis_dir`. |
| `engine.cylinder_liners`, `lubrication.oil_galleries`, `lubrication.oil_pickup` | — | Fijos. |
| `lubrication.oil_level` | `volume_l` (3.5 total), `pan_volume_l` (3.0 en el cárter), `surface_z` | Material translúcido; volumen en reposo. |

`open_deg` y `close_deg` son ángulos de ciclo: admisión 350–580 y escape 140–370 (supuestos, sin fuente). Las levas están dibujadas con ese mismo perfil, así que el taqué toca la leva en todo el giro.

Carcasa: bloque, culata, tapa de válvulas, cárter y tapa de distribución son cascarones (paredes de 4–5 mm, abiertos donde se unen), con tabiques de bancada, apoyos de levas y asientos de válvula, así que no tapan ni cortan las piezas interiores; por fuera se ven igual que antes.

## Interior del habitáculo

`parts/interior.py` arma asientos, tablero, consola, guantera, tapices de puerta, alzavidrios, espejo retrovisor, alfombras, techo interior, manillas de techo, bandeja cubreequipaje y piso del maletero; las chapas de puerta salen de `parts/body_misc.py`, y la luz de techo y la consola de techo con las luces de lectura, de `parts/lighting.py`. El tablero deja la cápsula del botón de balizas y la consola el panel del encendedor: sus posiciones son `layout.INTERIOR["dash"]["hazard"]` y `layout.INTERIOR["console"]["lighter"]`, que lee `parts/controls.py`. Lo que se sabe del interior real está en `research/interior_ta.md`. Todas sus medidas están en `layout.INTERIOR`. Las cubiertas (tablero, tapices, alfombra, techo interior y cuerpo de la consola) usan un material translúcido para no tapar la mecánica: `layout.INTERIOR["cover_alpha"]` fija su opacidad (1.0 las deja opacas) y `layout.INTERIOR["headliner"]["alpha"]` la del techo interior.

Las láminas se apoyan en la superficie de la carrocería (`body_v2.side_points`, `body_v2.top_points`), así que siguen su forma. `check_overlaps.py` no compara contra la carrocería: al mover una pieza del interior hay que revisar también que no atraviese los paneles exteriores.
