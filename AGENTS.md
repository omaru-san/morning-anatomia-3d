# Guía para agentes

Instrucciones para agentes de código que trabajen en este repositorio. El contexto general está en [README.md](README.md).

## Qué es

Anatomía 3D interactiva de un Kia Morning (Picanto) TA facelift, año 2017: motor Kappa 1.25 MPI (G4LA), caja manual de 5, embrague de cable, acelerador electrónico, volante a la izquierda, frenos de disco adelante y tambor atrás, techo corredizo. No es la generación JA. El interior del habitáculo se modela con formas simples (`model/parts/interior.py`): asientos, tablero, consola, guantera, tapices de puerta, alzavidrios, chapas, espejo retrovisor, alfombras y techo interior. Las cubiertas (tablero, tapices, alfombra, techo interior y consola) salen translúcidas para no tapar la mecánica; su opacidad es `layout.INTERIOR["cover_alpha"]`. Cada fusible y relé de las dos cajas es una pieza propia (sistema `fuses`; el contrato es `research/fusibles_ta.json`), para poder seguir un circuito desde la batería hasta el equipo.

El usuario final no es mecánico. Todo texto que vea debe ser directo y sin tecnicismos innecesarios, en español de Chile (bencina, ampolleta, parachoques, maleta, tapabarros, capó, palier, maza, pastillas, balatas).

## Mapa del repositorio

- `model/layout.py`: única fuente de medidas, envolventes e interfaces entre módulos. Coordenadas en metros: `x` desde la punta del parachoques delantero hacia atrás, `y` desde el costado izquierdo, `z` desde el suelo.
- `model/parts/<módulo>.py`: cada módulo expone `build()` y crea un objeto por pieza con `part(id, piezas, nombre_es)` de `model/lib/geo.py`. El nombre de cada primitiva dentro de una pieza es el nombre de su parte interna en el visor.
- `model/assemble.py`, `build_car.py`, `check_overlaps.py`, `preview.py`, `export_glb.py`: armado, revisión de choques, vistas previas y exportación.
- `research/parts.json`: lista de sistemas y piezas. Los identificadores son `sistema.pieza` y deben coincidir en el modelo, los datos y el visor.
- `data/knowledge/<sistema>.json`: fichas por sistema y por pieza. El contrato, incluida la versión 2 (bloque `simple`) y el esquema de partes internas, está en `data/knowledge/README.md`.
- `data/maintenance.json`, `data/maintenance_groups.json`: pauta de mantención y su agrupación.
- `data/subpiezas.json`: generado por la exportación; los nombres en español se mantienen en `data/subpiezas_nombres.json` y se reaplican con un script.
- `viewer/`: la app web, módulos ES sin build. `index.html` es el cascarón y la pantalla «Auto»; `css/app.css` (común) y `css/auto.css` (visor); `js/main.js` arranca el núcleo, el visor y los módulos; `js/visor.js` es el visor 3D. `viewer/mant.js` y `viewer/mant.css` son el modo de mantención y se enganchan mediante llamadas `Mant.*`.
- `viewer/app/`: `nucleo.js` (navegación de cinco destinos, detección del servidor, cliente de la API, modales, avisos, eventos y enganches con el 3D) y los módulos de pantallas, listados en `modulos.js`. El contrato está en `viewer/app/README.md`; una pantalla nueva es un módulo que se registra ahí, sin tocar el visor.
- `viewer/vendor/`: three.js 0.160.0 y three-mesh-bvh 0.7.3 con su licencia, versión fija. No se usa CDN; todas las rutas son relativas.
- `viewer/assets/`: `morning_ta.glb` y `app.json`. Ambos son generados; no se editan a mano.
- `model/out/`: salidas locales (renders y archivos `.blend`). No se versiona.

## Comandos

```
blender --background --python model/preview.py -- <módulo>[,<módulo>] [vistas]
blender --background --python model/build_car.py -- model/out
blender --background --python model/check_overlaps.py [-- <módulo>]
blender --background --python model/export_glb.py -- viewer/assets/morning_ta.glb draco
python3 data/aplicar_subpiezas_nombres.py --verificar
python3 viewer/build_data.py
python3 data/validate.py
python3 data/validate_knowledge.py --v2
cd viewer && python3 -m http.server 8765
```

Eso es el modo «solo anatomía». Con el servidor de mantención (`AUTO_WEB` apuntando a `viewer/`), la app lo detecta con `api/v1/salud`. Para forzar el modo sin servidor: `?sinservidor`.

La app que el dueño usa en el teléfono **no sale de este repo**: corre en su servidor de casa (jaiserver) desde el repo [omaru-san/jaiserver](https://github.com/omaru-san/jaiserver), carpeta `apps/auto`, que tiene su propio visor (más adelantado que `viewer/`) y solo trae de aquí `viewer/assets/app.json` y `viewer/assets/morning_ta.glb`. Un push a este repo no cambia nada de lo que el dueño ve.

## Reglas de trabajo

- **Medidas:** ninguna posición se escribe a mano dentro de un módulo; todo sale de `layout.py`. Si un cambio necesita mover una interfaz, cámbiala en `layout.py` y revisa cada módulo que la lee.
- **Choques:** después de tocar geometría, corre `check_overlaps.py` y compara con la lista anterior. Los contactos intencionales (un sensor en su alojamiento, una correa en su polea) se aceptan; las interpenetraciones nuevas se corrigen.
- **Mira lo que generas:** renderiza una vista previa y ábrela antes de dar por bueno un cambio de forma.
- **Piezas nuevas:** agrégalas en `research/parts.json`, en el módulo del modelo y en la ficha de `data/knowledge/`, con sus relaciones en ambos sentidos. Los dos validadores deben terminar con 0 errores.
- **Piezas móviles:** llevan propiedades personalizadas que se exportan al GLB (`axis_origin`, `axis_dir`, `ratio`, y las del motor descritas en la sección "Animación del motor" de `model/README.md`). El visor hace girar cualquier objeto que las tenga.
- **Fuentes:** lo que venga de una fuente se cita en `research/`; lo estimado se declara como supuesto. No presentes una estimación como dato.
- **Visor y app:** ediciones puntuales; `index.html` queda como cascarón (sin script en línea fuera del importmap) y la lógica va en `js/` o en módulos de `app/`. Pantallas y funciones nuevas usan el contrato de `viewer/app/README.md` en vez de editar `js/visor.js`. No renombres las funciones que recibe `Mant.init` ni los enganches `Mant.*` sin actualizar ambos lados. Nada de CDN: dependencias nuevas a `vendor/` con versión y licencia. Diseña primero para teléfono: objetivos de al menos 48 px, detalle en modales cortos, Atrás coherente (cierra modales) y respeto de `prefers-reduced-motion`.
- **Datos generados:** después de exportar el GLB, reaplica los nombres de las partes internas y regenera `app.json`.
- **Comentarios:** el código se sube sin comentarios. El porqué va en el mensaje del commit o en la documentación.
- **Enlaces:** cualquier referencia a un documento, issue o pull request se escribe como hipervínculo con su título.

## Qué no debe entrar al repositorio

- Datos personales del dueño o del vehículo: número de chasis (VIN), patente, fotos propias del auto.
- Figuras o páginas de manuales del fabricante y otras imágenes sin licencia libre. Se pueden usar como referencia local en `research/ref_vano/` y `model/ref/`, que están ignoradas.
- Salidas de `model/out/`, cachés y archivos `.blend1`.

Tampoco envíes esos datos personales a servicios externos al investigar; el nombre de la versión y el código de modelo bastan para buscar.

## Llevarlo a la app del servidor

Un cambio a `viewer/assets/` (modelo, datos de piezas o pauta) no está terminado con el push: el dueño espera verlo en su app. Después del push, en la misma tarea:

1. Si tienes un clon de [omaru-san/jaiserver](https://github.com/omaru-san/jaiserver): sigue su `AGENTS.md` y, en `apps/auto/README.md`, «Catálogo e interfaz». Es `python3 catalogo/importar.py <este repo>`, revisar lo que cita piezas por id, pruebas, versión nueva, commit y `bin/deploy auto`.
2. Si no lo tienes o no puedes desplegar: no lo des por terminado. Termina tu respuesta diciendo, con estas palabras o parecidas, «Esto todavía no está en tu app: falta importarlo en jaiserver y desplegar `auto`», y deja el commit listo para eso.

Un cambio a otros archivos de `viewer/` (código del visor) no llega solo: se pasa a mano a `apps/auto/web/`, que ya no es una copia. Dilo igual.

## Verificación antes de entregar

1. `python3 data/validate.py` y `python3 data/validate_knowledge.py --v2` sin errores.
2. Si cambió el modelo: armado completo sin errores, revisión de choques y exportación del GLB.
3. Si cambió el visor: cargarlo en tamaño de teléfono y de escritorio, sin errores de consola.
4. Decir con claridad qué quedó sin probar, por ejemplo los gestos en un teléfono real.
5. Decir si el cambio ya está en la app del dueño (ver «Llevarlo a la app del servidor»).
