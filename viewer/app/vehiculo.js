import { nucleo } from './nucleo.js';
import { h, icono, VID, plural } from './vehiculo-comun.js';
import { pintarDatos } from './vehiculo-datos.js';
import { pintarDocumentos, abrirTipoDocumento, resumenDocumentos } from './vehiculo-documentos.js';
import { pintarFuentes } from './vehiculo-fuentes.js';
import { pintarAjustes, pintarGrupo, abrirCadaCuanto } from './vehiculo-ajustes.js';

const link = document.createElement('link');
link.rel = 'stylesheet';
link.href = new URL('./vehiculo.css', import.meta.url).href;
document.head.append(link);

const SECCIONES = {
  datos: { titulo: 'Datos del auto', icono: 'auto', pintar: pintarDatos },
  documentos: { titulo: 'Documentos', icono: 'vehiculo', pintar: pintarDocumentos },
  fuentes: { titulo: 'Manual y fuentes', icono: 'lista', pintar: pintarFuentes },
  ajustes: { titulo: 'Ajustes', icono: 'llave', pintar: pintarAjustes },
};
const POR = ['tipo', 'intervalo', 'sistema'];

let raiz = null;
let control = null;
let offDatos = null;
let actual = {};
let pendiente = null;
let sucio = false;

function limpiar(p) {
  const r = {};
  if (p.s && SECCIONES[p.s]) r.s = p.s;
  if (r.s === 'ajustes') {
    if (p.por && POR.includes(p.por) && p.por !== 'tipo') r.por = p.por;
    if (p.g && /^[a-z0-9_]{1,60}$/.test(p.g)) r.g = p.g;
  }
  return r;
}
const profundidad = (p) => (!p.s ? 0 : p.g ? 2 : 1);
function hashDe(p) {
  const q = new URLSearchParams(limpiar(p)).toString();
  return '#/vehiculo' + (q ? '?' + q : '');
}
function padreDe(p) {
  if (p.g) return { titulo: 'Ajustes', params: { s: 'ajustes', por: p.por } };
  if (p.s) return { titulo: 'Vehículo', params: {} };
  return null;
}

function navegar(p, o = {}) {
  const limpio = limpiar(p);
  const url = location.pathname + location.search + hashDe(limpio);
  const st = { ...(history.state || {}), dest: 'vehiculo', capa: 0, veh: profundidad(limpio), vehPaso: !o.reemplazar };
  if (o.reemplazar) history.replaceState({ ...st, vehPaso: Boolean(history.state && history.state.vehPaso) }, '', url);
  else history.pushState(st, '', url);
  if (o.soloUrl) actual = limpio; else pintar(limpio, { enfocar: true });
}

function atras() {
  const padre = padreDe(actual);
  if (!padre) return;
  const st = history.state || {};
  if (st.vehPaso && (st.veh || 0) === profundidad(actual)) { history.back(); return; }
  navegar(padre.params, { reemplazar: true });
}

function cabecera(p, titulo) {
  const padre = padreDe(p);
  const h1 = h('h1', { class: 'veh-titulo', tabindex: '-1' }, titulo);
  if (!padre) return { el: h('header', 'veh-cab raiz', h1), h1 };
  const migas = h('nav', { class: 'veh-migas', 'aria-label': 'Migas' }, h('ol', null,
    h('li', null, h('a', { href: hashDe({}), on: { click: (e) => { e.preventDefault(); navegar({}); } } }, 'Vehículo')),
    p.g ? h('li', null, h('a', { href: hashDe({ s: 'ajustes', por: p.por }), on: { click: (e) => { e.preventDefault(); if (padre.params.s === 'ajustes') atras(); else navegar(padre.params); } } }, 'Ajustes')) : null,
    h('li', null, h('a', { href: hashDe(p), 'aria-current': 'page', class: 'veh-miga-actual', on: { click: (e) => e.preventDefault() } }, titulo))));
  const volver = h('button', { class: 'veh-atras', 'aria-label': 'Volver a ' + padre.titulo, on: { click: atras } }, icono('atras'), h('span', null, padre.titulo));
  const el = h('header', 'veh-cab', volver, migas, h1);
  return { el, h1, migas };
}

function pintar(p, o = {}) {
  if (!raiz) return;
  if (control) control.abort();
  control = new AbortController();
  actual = p;
  sucio = false;
  const senal = control.signal;
  const sec = SECCIONES[p.s];
  const cuerpo = h('div', 'veh-cuerpo');
  const cab = cabecera(p, sec ? sec.titulo : 'Vehículo');
  const ctx = {
    params: p,
    senal,
    navegar,
    titulo(t) {
      cab.h1.textContent = t;
      const ultima = cab.migas && cab.migas.querySelector('.veh-miga-actual');
      if (ultima) ultima.textContent = t;
    },
    recargar: () => { if (actual === p) pintar(p); },
    viva: () => !senal.aborted,
  };
  const y = o.conservar ? raiz.scrollTop : 0;
  const alto = o.conservar ? raiz.scrollHeight : 0;
  if (o.conservar) cuerpo.style.minHeight = alto + 'px';
  raiz.replaceChildren(h('div', 'veh', cab.el, cuerpo));
  raiz.scrollTop = y;
  if (o.enfocar) cab.h1.focus({ preventScroll: true });
  const tarea = !sec ? pintarMenu(cuerpo, ctx) : p.g ? pintarGrupo(cuerpo, ctx) : sec.pintar(cuerpo, ctx);
  Promise.resolve(tarea).then(() => {
    if (o.conservar && !senal.aborted) { cuerpo.style.minHeight = ''; raiz.scrollTop = y; }
    if (!pendiente || senal.aborted) return;
    const x = pendiente;
    pendiente = null;
    if (x.s === 'documentos' && x.id) abrirTipoDocumento(x.id, ctx);
    if (x.s === 'ajustes' && x.id) abrirCadaCuanto(x.id);
  }).catch((e) => { if (e && e.codigo !== 'cancelado') console.error(e); });
}

function entradaMenu(id, linea) {
  const sec = SECCIONES[id];
  return h('li', null, h('button', { class: 'veh-menu-item', on: { click: () => navegar({ s: id }) } },
    h('span', 'veh-menu-ico', icono(sec.icono)),
    h('span', 'veh-menu-tt', h('strong', null, sec.titulo), linea),
    h('span', { class: 'veh-flecha', 'aria-hidden': 'true' })));
}

async function pintarMenu(cuerpo, ctx) {
  const lineas = {};
  for (const id of Object.keys(SECCIONES)) lineas[id] = h('span', 'veh-menu-linea', '…');
  cuerpo.append(h('ul', { class: 'veh-menu', role: 'list' }, Object.keys(SECCIONES).map((id) => entradaMenu(id, lineas[id]))));
  const o = { senal: ctx.senal };
  const poner = (id, prom, fn) => prom.then((r) => { if (ctx.viva()) lineas[id].textContent = fn(r); })
    .catch((e) => { if (ctx.viva() && e.codigo !== 'cancelado') lineas[id].textContent = 'No se pudo cargar'; });
  const veh = nucleo.api('GET', VID, null, o);
  poner('datos', veh, (v) => {
    const f = v.ficha || {};
    const auto = [f.marca, f.modelo, f.version].filter(Boolean).join(' ');
    const anio = f.anio || v.anio;
    if (!auto && !f.patente) return 'Completa patente, modelo y más';
    return [auto || null, anio ? String(anio) : null].filter(Boolean).join(' · ');
  });
  poner('documentos', nucleo.api('GET', VID + '/documentos/estado', null, o), resumenDocumentos);
  poner('fuentes', nucleo.api('GET', VID + '/fuentes', null, o), (r) => {
    const f = r.fuentes || [];
    const p = f.find((x) => x.principal) || f[0];
    const base = p ? p.nombre.charAt(0).toUpperCase() + p.nombre.slice(1) : 'Fuentes de la pauta';
    if ((r.copias_locales || []).length) return base + ' · tu copia cargada';
    return f.length > 1 ? `${base} y ${f.length - 1} más` : base;
  });
  poner('ajustes', Promise.all([veh, nucleo.api('GET', VID + '/plan', null, o)]), ([v, plan]) => {
    const n = (plan || []).filter((t) => t.ajustado).length;
    return (v.uso === 'severo' ? 'Uso exigente' : 'Uso normal') + ' · ' + (n ? plural(n, 'tarea ajustada', 'tareas ajustadas') : 'todo según la pauta');
  });
}

function montar(el, params) {
  desmontar();
  raiz = el;
  offDatos = nucleo.escuchar('datos:cambiaron', () => {
    if (!raiz) return;
    if (nucleo.hayModales()) sucio = true; else pintar(actual, { conservar: true });
  });
  pintar(limpiar(params || {}));
}

function desmontar() {
  if (control) control.abort();
  control = null;
  if (offDatos) offDatos();
  offDatos = null;
  raiz = null;
}

nucleo.registrarPantalla('vehiculo', { titulo: 'Vehículo', montar, desmontar });

nucleo.escuchar('modal:cerrado', () => setTimeout(() => {
  if (raiz && sucio && !nucleo.hayModales()) { sucio = false; pintar(actual, { conservar: true }); }
}, 0));

nucleo.escuchar('vehiculo:abrir', async (d = {}) => {
  const { disponible } = await nucleo.backend();
  if (!disponible) { nucleo.toast('Disponible al conectar con el servidor.'); return; }
  const s = SECCIONES[d.seccion] ? d.seccion : null;
  const p = s ? { s } : {};
  if (d.id != null) pendiente = { s, id: d.id };
  if (nucleo.destino === 'vehiculo' && raiz) {
    await nucleo.cerrarModales();
    navegar(p);
  } else {
    await nucleo.ir('vehiculo', limpiar(p));
  }
});

nucleo.escuchar('plan:editar', async (d = {}) => {
  if (!d.tarea_id) return;
  const { disponible } = await nucleo.backend();
  if (!disponible) { nucleo.toast('Disponible al conectar con el servidor.'); return; }
  abrirCadaCuanto(d.tarea_id);
});

