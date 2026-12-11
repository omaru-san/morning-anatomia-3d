# Núcleo de la app: contrato para módulos

El visor es el único frontend del producto. `app/nucleo.js` es el cascarón que comparten todas las pantallas: navegación entre los cinco destinos, detección del servidor, cliente de la API, modales y hojas, avisos, eventos y enganches con el 3D. Cada pantalla o función nueva es un **módulo ES** que importa el núcleo y se registra al cargarse. No hay paso de build.

```
viewer/
  index.html          cascarón y pantalla «Auto»
  css/app.css         estilos comunes (navegación, modales, controles, avisos)
  css/auto.css        estilos del visor 3D
  js/main.js          arranque: núcleo, visor y módulos
  js/visor.js         el visor 3D (pantalla «Auto»)
  mant.js, mant.css   modo Mantención del visor (enganches Mant.*)
  app/nucleo.js       este contrato
  app/modulos.js      lista de módulos que se cargan
  app/capa-modelo.js  ejemplo: capa de estado desde /vehiculos/1/modelo
  vendor/             three.js 0.160.0 y three-mesh-bvh 0.7.3, con sus licencias
```

## Cómo agregar un módulo

1. Crea `app/<nombre>.js` (o una carpeta `app/<nombre>/` con su `index.js` y su CSS).
2. Agrega la ruta relativa a `app/modulos.js`. Se cargan en orden, después del núcleo; un módulo que falla no tumba la app (el error queda en la consola).
3. Si dos módulos registran la misma pantalla o acción, gana el último registro.
4. Estilos propios: crea un `.css` y cárgalo desde el módulo con `<link>` (ver ejemplo al final). Usa las variables de `css/app.css` (`--panel`, `--accent`, `--tap`, `--st-vencida`…) y las clases comunes: `.btn`, `.btn.primario`, `.btn.peligro`, `.texto`, `.pastilla.<estado>`, `.seg`, `.ctl`, interruptores `input[type=checkbox][role=switch]` y deslizadores `input[type=range]`.

```js
import { nucleo } from './nucleo.js';

nucleo.registrarPantalla('historial', {
  titulo: 'Historial',
  montar(el, params) { el.append(nucleo.h('h1', null, 'Historial')); },
  desmontar() {},
});
```

Reglas: código sin comentarios; textos en español de Chile, directos; objetivos táctiles de al menos 48 px en teléfono (`min-block-size: var(--tap)`); nada de datos personales en este repositorio (patente, VIN, documentos y fotos solo viajan por la API).

## Destinos y navegación

Cinco destinos fijos: `inicio`, `auto`, `registrar` (el «+», no es pantalla), `historial`, `vehiculo`. Barra inferior en teléfono (con safe-area), barra superior en escritorio y riel izquierdo en teléfono horizontal. La URL usa hash: `#/inicio`, `#/historial?id=3`, `#/auto`. Los parámetros del visor van en la búsqueda (`?part=…`, `?sys=…`, `?modo=mant`), antes del hash.

Sin servidor la barra se oculta, la app abre en `auto` y los destinos que requieren servidor redirigen a `auto` con un aviso. Con servidor, la app abre en `inicio` salvo que la URL traiga parámetros del visor.

### `registrarPantalla(id, def)`

`id`: `'inicio' | 'historial' | 'vehiculo'`. `def`:

- `titulo` (texto): título de la pestaña del navegador.
- `montar(el, params)`: se llama cada vez que se entra al destino. `el` es un `<section>` vacío, con scroll propio, que ya respeta la barra de navegación y la safe-area; `params` son los del hash (`#/historial?id=3` → `{ id: '3' }`).
- `desmontar()`: se llama al salir; después el núcleo vacía `el`. Cancela aquí tus fetch (`AbortController`) y temporizadores.
- `requiereServidor` (por defecto `true`).

Si la pantalla ya está visible cuando se registra, se monta de inmediato.

```js
nucleo.registrarPantalla('inicio', {
  titulo: 'Inicio',
  async montar(el) {
    const r = await nucleo.api('GET', '/vehiculos/1/resumen');
    el.append(nucleo.h('p', 'texto', 'Vas en ' + nucleo.formato.km(r.odometro?.km)));
  },
  desmontar() {},
});
```

### `registrarAccionCentral(fn)`

`fn({ destino })` se llama al tocar «+» (destino desde el que se tocó). Normalmente abre una hoja.

```js
nucleo.registrarAccionCentral(() => nucleo.abrirHoja({ titulo: 'Registrar', contenido: miFormulario() }));
```

### `ir(destino, params = {}, opciones = {})` → `Promise`

Cambia de destino. Cierra antes los modales abiertos. `opciones.reemplazar: true` no agrega entrada al historial. `ir('registrar')` ejecuta la acción central.

```js
nucleo.ir('historial', { id: 12 });
```

`nucleo.destino` (solo lectura): destino actual.

El 3D no se destruye al salir de «Auto»: se pausa el dibujo y se reanuda al volver, con la misma pieza y cámara.

## Servidor y API

### `backend(opciones)` → `Promise<{ disponible, version }>`

Consulta `GET api/v1/salud` con un tiempo máximo de 2,5 s y guarda el resultado (las llamadas siguientes reutilizan la misma promesa). `backend({ forzar: true })` vuelve a consultar. Agrega a `<html>` la clase `con-servidor` o `sin-servidor` y emite `servidor:estado` si cambió. `nucleo.servidor` devuelve el último resultado (`disponible` es `null` mientras no se sabe).

La primera versión que responde el servidor queda como la versión cargada. Al volver a la pestaña (y cada cinco minutos con la app a la vista) se consulta de nuevo: si la versión cambió y no hay un modal abierto, la página se recarga sola, una sola vez por versión.

Para probar el modo «solo anatomía» con servidor: `?sinservidor` en la URL o `localStorage['auto.sinServidor'] = '1'`.

```js
const { disponible } = await nucleo.backend();
if (!disponible) return;
```

### `api(metodo, ruta, cuerpo, opciones)` → `Promise<datos>`

`ruta` es relativa a `/api/v1` (se resuelve contra la página, así funciona en la raíz o en una subruta). `cuerpo`: objeto (se envía como JSON), `FormData` o `Blob`; `null`/`undefined` sin cuerpo. `opciones`: `{ timeout = 15000, senal: AbortSignal }`. Devuelve el JSON (o `null` con 204).

Errores: lanza `nucleo.ErrorApi` con `estado` (HTTP, 0 sin red), `codigo` y `message` (texto para el usuario), tomados de `{"detail": {"codigo", "mensaje"}}`. Códigos propios del cliente: `sin_servidor`, `sin_conexion`, `tiempo_agotado`, `cancelado`; para 404/422 sin detalle: `no_encontrado`, `datos_invalidos`; otros: `error`.

```js
try {
  await nucleo.api('POST', '/vehiculos/1/lecturas', { tipo: 'odometro', valor: 98500 });
  nucleo.emitir('datos:cambiaron', { origen: 'lecturas' });
  nucleo.toast('Kilometraje guardado', { tipo: 'ok' });
} catch (e) {
  nucleo.toast(e.message, { tipo: 'error' });
}
```

### `subir(ruta, datos, opciones)` → `Promise<datos>`

Multipart con progreso (usa `XMLHttpRequest`). `datos`: `FormData` u objeto `{ campo: valor | File | Blob | [varios] }`. `opciones`: `{ metodo = 'POST', alProgreso(fraccion 0..1), senal }`. Mismos errores que `api`.

```js
await nucleo.subir('/vehiculos/1/fotos', { archivo, pieza_id: pieza.id }, { alProgreso: (f) => barra.value = f });
```

## Modales, hojas, confirmación y avisos

Basados en `<dialog>` nativo. Se apilan, pero solo se ve el de arriba. Cada uno agrega una entrada al historial: **Atrás del teléfono o del navegador cierra el de arriba**; también se cierran con la ✕, `Esc` y tocando fuera. En teléfono se muestran como hoja desde abajo; en escritorio, el modal va centrado y la hoja como panel lateral angosto (o bajo el botón de `ancla`).

### `abrirModal(opciones)` / `abrirHoja(opciones)` → `handle`

`opciones`:

- `titulo`, `subtitulo` (texto).
- `contenido`: nodo, texto, arreglo, o función `(cuerpo, handle) => nodo | void` que llena `cuerpo`.
- `acciones`: `[{ etiqueta, tipo: 'primaria' | 'secundaria' | 'peligro', fn(handle), valor, autofocus }]` en el pie. Sin `fn`, cierran con `valor`. Con `fn` (puede ser `async`): si devuelve `false` el modal sigue abierto; si lanza un error, se muestra como aviso y sigue abierto.
- `tamano`: `'chico'` (≈420 px), `'mediano'` (≈560 px, por defecto), `'grande'` (≈760 px).
- Solo hoja: `ancla` (elemento junto al cual se abre en escritorio), `modal: false` (no bloquea la página: el modelo sigue tocable; lo usa «Vista»), `transparente: true` (sin oscurecer el fondo).
- `clase`: clase extra para el `<dialog>`. `alCerrar(valor)`.

`handle`: `{ el, cuerpo, pie, cerrar(valor), cerrado: Promise<valor>, titulo(texto), subtitulo(texto) }`. `cerrado` se resuelve con el valor de la acción, o `undefined` si se descartó.

```js
const m = nucleo.abrirModal({
  titulo: 'Cambio de aceite',
  contenido: (c) => c.append(nucleo.h('p', 'texto', 'Cada 15.000 km o 12 meses.')),
  acciones: [
    { etiqueta: 'Cancelar' },
    { etiqueta: 'Ya lo hice', tipo: 'primaria', fn: async () => { await guardar(); } },
  ],
  tamano: 'chico',
});
const valor = await m.cerrado;
```

### `cerrarModales()` → `Promise`

Cierra todos (retrocediendo en el historial lo que corresponda) y resuelve cuando terminó. Úsalo antes de navegar desde dentro de un modal; `ir`, `irAPieza`, `irAPiezas` e `irARuta` ya lo hacen. `hayModales()` y `modalArriba()` informan el estado.

### `confirmar({ titulo, mensaje, aceptar, cancelar, peligro })` → `Promise<boolean>`

También acepta solo el texto: `await nucleo.confirmar('¿Borrar esta mantención?')`. Con `peligro: true` el foco inicial queda en «Cancelar».

```js
if (await nucleo.confirmar({ titulo: '¿Borrar?', mensaje: 'No se puede deshacer.', aceptar: 'Borrar', peligro: true })) borrar();
```

### `toast(mensaje, { tipo, duracion, accion })` → `{ cerrar() }`

Aviso breve arriba de la pantalla (capa superior, sobre los modales). `tipo`: `'info' | 'ok' | 'error'`. `duracion` en ms (4 s, 7 s para errores; `0` lo deja hasta que se cierre). `accion: { etiqueta, fn }` solo como atajo de algo que también existe en la interfaz.

```js
nucleo.toast('Guardado', { tipo: 'ok' });
```

## Eventos

### `emitir(evento, datos)` / `escuchar(evento, fn)` → `off()`

| Evento | Quién lo emite | Datos |
|---|---|---|
| `ruta:cambio` | núcleo | `{ destino, params, anterior }` |
| `servidor:estado` | núcleo | `{ disponible, version }` |
| `visor:listo` | núcleo, cuando el 3D terminó de cargar | `{}` |
| `pieza:seleccionada` | visor, al elegir o soltar una pieza | `{ id, pieza }` (`id: null` al soltar) |
| `capa:cambio` | núcleo, tras `refrescarCapaEstado` | `{ total }` |
| `acciones:cambiaron` | núcleo | `{}` |
| `modal:abierto`, `modal:cerrado` | núcleo | `{ el, titulo }` |
| `datos:cambiaron` | **los módulos**, después de guardar algo en el servidor | `{ origen, ... }` libre |

Al recibir `datos:cambiaron` el núcleo llama `refrescarCapaEstado()`; las pantallas que muestran datos deberían escucharlo y recargar.

```js
const off = nucleo.escuchar('datos:cambiaron', () => recargar());
```

## Enganches con el 3D

### `registrarAccionPieza({ id, etiqueta, icono, orden, principal, visible(pieza), abrir(pieza) })`

Agrega un botón a la fila de acciones de la tarjeta de pieza. `visible` decide si aparece (por defecto siempre); `abrir` normalmente abre un modal. `orden` ubica el botón (por defecto 45). Las acciones propias del visor son: `que-es` (10), `conexiones` (20), `como-funciona` (30), `partes` (40), `mantencion` (50, la ficha de la pauta sin servidor) y `sistema` (90). **Registrar el mismo `id` reemplaza la del visor**: el módulo de mantención con servidor debe registrar `id: 'mantencion'`. `principal: true` resalta el botón. `etiqueta` puede ser una función `(pieza) => texto` para mostrar un dato de esa pieza (por ejemplo `Fotos (3)`); se evalúa cada vez que se arma la tarjeta, así que después de cambiar el dato basta con emitir `acciones:cambiaron`. `quitarAccionPieza(id)` la elimina.

Iconos disponibles (`icono`): `info`, `conexiones`, `play`, `partes`, `llave`, `lista`, `foto`, `editar`, `inicio`, `auto`, `mas`, `historial`, `vehiculo`, `filtros`, `vista`, `encuadrar`, `cerrar`, `atras`.

`pieza` (lo mismo que devuelve `nucleo.pieza(id)`):

```js
{ id, nombre, sistema, sistemaNombre, zona, zonaNombre, queEs, estado, tareas: ['cambio_aceite', ...], tieneModelo }
```

```js
nucleo.registrarAccionPieza({
  id: 'mantencion', etiqueta: 'Mantención', icono: 'llave', orden: 15, principal: true,
  visible: (p) => nucleo.servidor.disponible && p.tareas.length > 0,
  abrir: (p) => abrirFichaMantencion(p),
});
```

### `registrarCapaEstado(fn)` → `quitar()` · `refrescarCapaEstado()` → `Promise<Map>`

`fn()` (puede ser `async`) devuelve un objeto o `Map` `pieza_id → estado`, con estado `vencida | pronto | al_dia | sin_registro` (otros valores se ignoran). Si hay varias capas, por pieza gana la más urgente. La capa alimenta:

- la pastilla de estado en la tarjeta de cada pieza y en los temas de Mantención;
- el modo Mantención del 3D, que pinta cada pieza con su color de estado (rojo, amarillo, verde, violeta), con contorno, y atenúa fuerte el resto;
- el filtro «Estado» de Filtros (se oculta sin servidor o sin capa).

Se refresca sola al registrarla y con `datos:cambiaron`. `estadoDe(id)`, `hayCapa()` y `capa()` (copia del `Map`) la consultan.

```js
nucleo.registrarCapaEstado(async () => {
  const r = await nucleo.api('GET', '/vehiculos/1/modelo');
  return Object.fromEntries(r.piezas.map((p) => [p.pieza_id, p.estado]));
});
```

### `irAPieza(id, { accion })`, `irAPiezas(ids, { titulo })`, `irARuta(ruta)` → `Promise<boolean>`

Cierran los modales, cambian a «Auto» (esperando que cargue el 3D) y encuadran.

- `irAPieza('lubrication.oil_filter', { accion: 'mantencion' })`: elige la pieza y, si se indica, abre esa acción de la tarjeta.
- `irAPiezas(['brakes.front_left.pads', 'brakes.front_right.pads'], { titulo: 'Pastillas de freno' })`: muestra un grupo con nombre; queda en la URL como `?piezas=…`.
- `irARuta('?sys=brakes')` o `irARuta({ mant: 'tema.frenos' })`: cualquier combinación de los parámetros del visor (`part`, `sys`, `fam`, `zona`, `mant`, `etapa`, `modo`, `step`, `piezas`, `desde`).

`pieza(id)` devuelve la ficha corta (o `null` si el 3D aún no carga) y `datos()` el `assets/app.json` completo (sistemas, zonas, piezas, tareas, mant). `await nucleo.listo3D` espera la carga del 3D.

## Formato (es-CL)

`nucleo.formato`:

| Función | Ejemplo |
|---|---|
| `km(n)` | `98500` → `98.500 km`; `null` → `—` |
| `numero(n)` | `1234` → `1.234` |
| `pesos(n)` | `45990` → `$45.990` |
| `fecha(v, { corta })` | `'2026-12-11'` → `11 dic 2026`; con `corta` y del año actual → `11 dic` |
| `fechaHora(v)` | ISO con hora → `11 dic 2026, 14:30` |
| `relativa(v)` | `hace 3 días`, `en 2 meses` |
| `hoyISO()` | `2026-12-11` (fecha local) |
| `estado(e)` | `'al_dia'` → `Al día` |

Las fechas `YYYY-MM-DD` se leen como fecha local (sin correrse un día por la zona horaria).

## Utilidades de DOM

- `h(tag, props, ...hijos)`: crea un elemento. `props` puede ser una clase (texto) o un objeto con `class`, `text`, `on: { click }`, `style`, propiedades (`hidden`, `disabled`, `checked`) y atributos. Los `button` salen con `type="button"`.
- `icono(nombre, clase)`: `<svg>` decorativo (`aria-hidden`).

```js
const b = nucleo.h('button', { class: 'btn primario', on: { click: guardar } }, nucleo.icono('llave'), 'Ya lo hice');
```

## Ejemplo completo

`app/inicio.js`, `app/registrar.js` y `app/historial.js` registran las pantallas y el «+»; `app/fotos.js` registra la acción de pieza «Fotos» (solo con servidor). `app/capa-modelo.js` registra la capa de estado con `/vehiculos/1/modelo`.

Para cargar estilos propios desde un módulo:

```js
const link = document.createElement('link');
link.rel = 'stylesheet';
link.href = new URL('./historial.css', import.meta.url).href;
document.head.append(link);
```

## Cómo probar

Sin servidor (solo anatomía): `cd viewer && python3 -m http.server 8765` y abre `http://localhost:8765/`. La consola muestra un 404 de `api/v1/salud`: es la detección.

Con servidor: el backend de `mi-pc/apps/auto` sirve esta carpeta con `AUTO_WEB=<ruta a viewer>` y la API en el mismo origen.
