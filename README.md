# Morning: anatomía 3D

Modelo 3D interactivo de un Kia Morning (Picanto) TA 2017, motor Kappa 1.25 MPI y caja manual de 5 marchas, pensado para que alguien que no es mecánico entienda cómo es su auto por dentro: qué es cada pieza, para qué sirve, qué necesita para funcionar y qué pasa si falla.

El proyecto tiene tres partes: un modelo procedural hecho con scripts de Blender, los datos de cada pieza y sistema, y un visor web para explorarlo. El visor web es el frontend del producto: funciona solo (anatomía) o junto al servidor de mantención, que agrega inicio, historial, registro y el estado de cada pieza sobre el modelo.

![El motor por dentro, en el paso de la explosión](docs/visor-motor.png)

![Una pieza abierta en sus partes](docs/visor-despiece.png)

## Qué hace el visor

- **Sistemas y piezas:** 5 familias, 21 sistemas y 371 piezas, cada una con una ficha corta y directa.
- **Conexiones:** al elegir una pieza se tiñen las que necesita y las que la necesitan, con líneas hasta cada una.
- **Despiece:** separa un sistema en sus piezas, o abre una pieza en sus partes internas con sus nombres.
- **Motor por dentro:** cigüeñal, pistones, bielas y válvulas se mueven con su cinemática real, paso a paso por los cuatro tiempos.
- **Cuándo funciona:** una línea de tiempo desde el contacto hasta el auto en movimiento muestra qué se activa en cada etapa.
- **Zonas y mantención:** el auto por zonas, y la pauta de mantención por prioridad, kilometraje y sistema.
- **Uso en teléfono:** barra de navegación al pulgar, tarjetas cortas con el detalle en modales pequeños, filtros y opciones de vista en hojas, Atrás coherente (también cierra modales) y encuadre automático de lo seleccionado.

## Cómo verlo

Hace falta solo Python 3 y un navegador. No usa CDN: three.js y three-mesh-bvh vienen en `viewer/vendor/` con versión fija y su licencia, y todas las rutas son relativas, así que funciona en la raíz o en una subruta.

Solo anatomía, sin servidor:

```
cd viewer
python3 -m http.server 8765
```

Luego abre `http://localhost:8765`. Para verlo desde el teléfono en la misma red, agrega `--bind 0.0.0.0` y entra con la IP del computador. La consola muestra un 404 de `api/v1/salud`: es la detección del servidor.

Con servidor: el backend de mantención puede servir esta carpeta (variable `AUTO_WEB` apuntando a `viewer/`) junto a la API en `/api/v1`, y la app lo detecta sola. La app del dueño no sale de aquí: corre en [omaru-san/jaiserver](https://github.com/omaru-san/jaiserver) (`apps/auto`), que trae de este repo solo `viewer/assets/app.json` y `morning_ta.glb`. Ver «Llevarlo a la app del servidor» en [AGENTS.md](AGENTS.md).

## Estructura

| Carpeta | Contenido |
|---|---|
| `model/` | Scripts de Blender que generan el auto: `layout.py` (medidas base), `parts/` (un módulo por grupo de piezas), `lib/geo.py` (primitivas), y los scripts de armado, revisión de choques y exportación. Ver [model/README.md](model/README.md). |
| `data/` | Pauta de mantención, fichas de conocimiento por sistema (`knowledge/`), nombres de las partes internas y validadores. Ver [data/README.md](data/README.md) y [data/knowledge/README.md](data/knowledge/README.md). |
| `research/` | Investigación del vehículo: ficha técnica, lista de piezas (`parts.json`), correcciones de fidelidad y fotos de referencia con licencia libre. |
| `viewer/` | La app web, sin build: `index.html` (cascarón y pantalla del auto), `css/`, `js/main.js` (arranque) y `js/visor.js` (el visor 3D), `app/` (núcleo y módulos de pantallas; contrato en [viewer/app/README.md](viewer/app/README.md)), el modo de mantención (`mant.js`, `mant.css`), `vendor/` (three.js y three-mesh-bvh) y los generadores de datos. En `assets/` están el modelo exportado (`morning_ta.glb`) y los datos (`app.json`). |

## Regenerar el modelo

Requiere [Blender](https://www.blender.org/) 5.2 o superior, disponible como `blender` en la terminal.

```
blender --background --python model/build_car.py -- model/out
blender --background --python model/check_overlaps.py
blender --background --python model/export_glb.py -- viewer/assets/morning_ta.glb draco
python3 data/aplicar_subpiezas_nombres.py --verificar
python3 viewer/build_data.py
```

Para validar los datos:

```
python3 data/validate.py
python3 data/validate_knowledge.py --v2
```

![Corte de la caja de cambios generado por el modelo](docs/modelo-caja.png)

## Fidelidad

El modelo es una ilustración técnica, no un plano de fábrica. Las medidas generales, la disposición del vano motor y la pauta de mantención salen de la ficha técnica y del manual del propietario del modelo. Muchas posiciones y tamaños interiores son estimaciones: recorridos de cañerías y cables, engranajes de la caja, diámetros del volante motor y tiempos de las válvulas, entre otros. Lo que tiene fuente y lo que no está detallado en `research/fidelidad.md`, `research/ta.md` y `research/correcciones_ta.json`.

No uses este proyecto como guía de reparación: para intervenir el auto, consulta el manual de servicio y a un mecánico.

## Otros autos

Los identificadores de pieza siguen el formato `sistema.pieza` y el visor solo necesita un archivo GLB más sus datos, así que la estructura sirve para otro vehículo cambiando `model/layout.py`, los módulos de `model/parts/` y los archivos de `research/` y `data/`.

## Créditos y licencias

- Las fotos de `research/ref_ta/` vienen de Wikimedia Commons; autores y licencias están en [research/ref_ta/README.md](research/ref_ta/README.md).
- Las figuras de manuales del fabricante usadas como referencia durante el modelado no se incluyen en el repositorio.
- El visor usa [three.js](https://threejs.org/) y [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh).
- Kia, Morning y Picanto son marcas de sus dueños; este proyecto es personal y no tiene relación con el fabricante.
- El repositorio todavía no declara una licencia para el código ni para los datos.
