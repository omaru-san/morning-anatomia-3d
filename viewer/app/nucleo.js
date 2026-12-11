const VERSION = '1';
const DESTINOS = [
  { id: 'inicio', etiqueta: 'Inicio', icono: 'inicio' },
  { id: 'auto', etiqueta: 'Auto', icono: 'auto' },
  { id: 'registrar', etiqueta: 'Registrar', icono: 'mas', central: true },
  { id: 'historial', etiqueta: 'Historial', icono: 'historial' },
  { id: 'vehiculo', etiqueta: 'Vehículo', icono: 'vehiculo' },
];
const ICONOS = {
  inicio: '<path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/><path d="M10 20v-5h4v5"/>',
  auto: '<path d="M3 15l2-5c.5-1.3 1.6-2 3-2h6c1.4 0 2.4.7 3.2 1.8L19 12h1.5c.8 0 1.5.7 1.5 1.5V16h-2"/><path d="M3 15v1h2M9 16h6"/><circle cx="7" cy="16.5" r="2"/><circle cx="17" cy="16.5" r="2"/>',
  mas: '<path d="M12 5v14M5 12h14"/>',
  historial: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  vehiculo: '<rect x="4" y="3.5" width="16" height="17" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
  cerrar: '<path d="M6 6l12 12M18 6L6 18"/>',
  atras: '<path d="M15 5l-7 7 7 7"/>',
  filtros: '<path d="M4 6h16M7 12h10M10 18h4"/>',
  buscar: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  vista: '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z"/><circle cx="12" cy="12" r="3"/>',
  encuadrar: '<circle cx="12" cy="12" r="3"/><path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
  conexiones: '<circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="6" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M7.3 11l9.4-4M7.3 13l9.4 4"/>',
  play: '<path d="M7 5l12 7-12 7z"/>',
  partes: '<rect x="3.5" y="3.5" width="7" height="7" rx="1"/><rect x="13.5" y="3.5" width="7" height="7" rx="1"/><rect x="3.5" y="13.5" width="7" height="7" rx="1"/><rect x="13.5" y="13.5" width="7" height="7" rx="1"/>',
  llave: '<path d="M14.5 6.5a4 4 0 0 0-5.3 5.3L4 17v3h3l5.2-5.2a4 4 0 0 0 5.3-5.3l-2.6 2.6-2.4-.6-.6-2.4z"/>',
  lista: '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
  foto: '<rect x="3" y="6" width="18" height="14" rx="2"/><circle cx="12" cy="13" r="3.5"/><path d="M8 6l1.5-2.5h5L16 6"/>',
  editar: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
};
const ESTADOS = ['vencida', 'pronto', 'al_dia', 'sin_registro'];
const NOMBRE_ESTADO = { vencida: 'Vencida', pronto: 'Pronto', al_dia: 'Al día', sin_registro: 'Sin registro' };

const oyentes = new Map();
const pantallas = new Map();
const accionesPieza = new Map();
const capas = [];
let accionCentral = null;
let visor = null;
let actual = null;
let montada = null;
let saludPromesa = null;
let servidor = { disponible: null, version: null };
let versionCargada = null;
let capaEstado = new Map();
let capaPromesa = null;
const pila = [];
const esperasCierre = [];
let ignorarPop = 0;
let listoResolver;
const listo3D = new Promise((r) => { listoResolver = r; });

function emitir(evento, datos) {
  for (const fn of [...(oyentes.get(evento) || [])]) {
    try { fn(datos); } catch (e) { console.error(e); }
  }
}
function escuchar(evento, fn) {
  if (!oyentes.has(evento)) oyentes.set(evento, new Set());
  oyentes.get(evento).add(fn);
  return () => oyentes.get(evento).delete(fn);
}

function h(tag, props, ...hijos) {
  const e = document.createElement(tag);
  if (typeof props === 'string') e.className = props;
  else if (props) {
    for (const [k, v] of Object.entries(props)) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k === 'on') for (const [ev, fn] of Object.entries(v)) e.addEventListener(ev, fn);
      else if (k === 'style' && typeof v === 'object') Object.assign(e.style, v);
      else if (k in e && k !== 'list' && typeof v !== 'string') e[k] = v;
      else e.setAttribute(k, v === true ? '' : v);
    }
  }
  for (const c of hijos.flat(Infinity)) if (c != null && c !== false) e.append(c);
  if (tag === 'button' && !e.hasAttribute('type')) e.type = 'button';
  return e;
}
function icono(nombre, clase) {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', '0 0 24 24');
  s.setAttribute('aria-hidden', 'true');
  s.setAttribute('class', 'ico' + (clase ? ' ' + clase : ''));
  s.innerHTML = ICONOS[nombre] || ICONOS.info;
  return s;
}

const rutaApi = (ruta) => new URL('api/v1' + (ruta.startsWith('/') ? ruta : '/' + ruta), document.baseURI).href;

class ErrorApi extends Error {
  constructor(estado, codigo, mensaje, detalle) {
    super(mensaje);
    this.name = 'ErrorApi';
    this.estado = estado;
    this.codigo = codigo;
    this.detalle = detalle;
  }
}
function errorDe(estado, cuerpo) {
  const d = cuerpo && cuerpo.detail;
  if (d && typeof d === 'object' && !Array.isArray(d) && d.codigo) return new ErrorApi(estado, d.codigo, d.mensaje || 'Algo salió mal.', d);
  if (estado === 404) return new ErrorApi(estado, 'no_encontrado', 'No encontré lo que buscas.', d);
  if (estado === 422) return new ErrorApi(estado, 'datos_invalidos', 'Revisa los datos.', d);
  return new ErrorApi(estado, 'error', 'Algo salió mal. Intenta de nuevo.', d);
}
async function leerCuerpo(r) {
  if (r.status === 204) return null;
  const tipo = r.headers.get('content-type') || '';
  if (tipo.includes('json')) return r.json();
  const t = await r.text();
  return t || null;
}
const forzadoSinServidor = () => new URLSearchParams(location.search).has('sinservidor') || localStorage.getItem('auto.sinServidor') === '1';

async function recargarSiHayVersionNueva() {
  if (!versionCargada || document.hidden) return;
  const r = await backend({ forzar: true });
  if (!r.version || r.version === versionCargada) return;
  if (hayModales()) return;
  if (sessionStorage.getItem('auto.recargadaPara') === r.version) return;
  sessionStorage.setItem('auto.recargadaPara', r.version);
  location.reload();
}

function backend(opciones = {}) {
  if (saludPromesa && !opciones.forzar) return saludPromesa;
  saludPromesa = (async () => {
    let r = { disponible: false, version: null };
    if (!forzadoSinServidor()) {
      const ctl = new AbortController();
      const t = setTimeout(() => ctl.abort(), opciones.timeout || 2500);
      try {
        const res = await fetch(rutaApi('/salud'), { signal: ctl.signal, headers: { Accept: 'application/json' }, cache: 'no-store' });
        const cuerpo = res.ok && (res.headers.get('content-type') || '').includes('json') ? await res.json() : null;
        if (cuerpo && cuerpo.ok) r = { disponible: true, version: cuerpo.version || null };
      } catch { r = { disponible: false, version: null }; }
      clearTimeout(t);
    }
    const cambio = r.disponible !== servidor.disponible;
    servidor = r;
    if (r.version && !versionCargada) versionCargada = r.version;
    document.documentElement.classList.toggle('con-servidor', r.disponible);
    document.documentElement.classList.toggle('sin-servidor', !r.disponible);
    pintarNav();
    if (cambio) emitir('servidor:estado', { ...r });
    return { ...r };
  })();
  return saludPromesa;
}

async function api(metodo, ruta, cuerpo, opciones = {}) {
  if (servidor.disponible === false) throw new ErrorApi(0, 'sin_servidor', 'Disponible al conectar con el servidor.');
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), opciones.timeout || 15000);
  if (opciones.senal) opciones.senal.addEventListener('abort', () => ctl.abort(), { once: true });
  const init = { method: metodo.toUpperCase(), headers: { Accept: 'application/json' }, signal: ctl.signal, cache: 'no-store' };
  if (cuerpo instanceof FormData || cuerpo instanceof Blob) init.body = cuerpo;
  else if (cuerpo !== undefined && cuerpo !== null) { init.body = JSON.stringify(cuerpo); init.headers['Content-Type'] = 'application/json'; }
  let res;
  try {
    res = await fetch(rutaApi(ruta), init);
  } catch (e) {
    clearTimeout(t);
    if (opciones.senal && opciones.senal.aborted) throw new ErrorApi(0, 'cancelado', 'Se canceló.');
    if (ctl.signal.aborted) throw new ErrorApi(0, 'tiempo_agotado', 'El servidor tardó demasiado en responder.');
    throw new ErrorApi(0, 'sin_conexion', 'No pude conectar con el servidor.');
  }
  clearTimeout(t);
  const datos = await leerCuerpo(res).catch(() => null);
  if (!res.ok) throw errorDe(res.status, datos);
  return datos;
}

function subir(ruta, datos, opciones = {}) {
  if (servidor.disponible === false) return Promise.reject(new ErrorApi(0, 'sin_servidor', 'Disponible al conectar con el servidor.'));
  let fd = datos;
  if (!(datos instanceof FormData)) {
    fd = new FormData();
    for (const [k, v] of Object.entries(datos || {})) {
      if (v == null) continue;
      if (Array.isArray(v)) for (const x of v) fd.append(k, x);
      else fd.append(k, v instanceof Blob ? v : String(v));
    }
  }
  return new Promise((resolver, rechazar) => {
    const x = new XMLHttpRequest();
    x.open((opciones.metodo || 'POST').toUpperCase(), rutaApi(ruta));
    x.setRequestHeader('Accept', 'application/json');
    x.responseType = 'text';
    if (opciones.alProgreso) x.upload.addEventListener('progress', (e) => { if (e.lengthComputable) opciones.alProgreso(e.loaded / e.total); });
    if (opciones.senal) opciones.senal.addEventListener('abort', () => x.abort(), { once: true });
    x.addEventListener('load', () => {
      let cuerpo = null;
      try { cuerpo = x.responseText ? JSON.parse(x.responseText) : null; } catch { cuerpo = x.responseText; }
      if (x.status >= 200 && x.status < 300) { if (opciones.alProgreso) opciones.alProgreso(1); resolver(cuerpo); }
      else rechazar(errorDe(x.status, cuerpo));
    });
    x.addEventListener('error', () => rechazar(new ErrorApi(0, 'sin_conexion', 'No pude conectar con el servidor.')));
    x.addEventListener('abort', () => rechazar(new ErrorApi(0, 'cancelado', 'Se canceló.')));
    x.send(fd);
  });
}

const fechaLocal = (v) => {
  if (v instanceof Date) return v;
  if (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v)) { const [a, m, d] = v.split('-').map(Number); return new Date(a, m - 1, d); }
  return new Date(v);
};
const fFecha = new Intl.DateTimeFormat('es-CL', { day: 'numeric', month: 'short', year: 'numeric' });
const fFechaCorta = new Intl.DateTimeFormat('es-CL', { day: 'numeric', month: 'short' });
const fFechaHora = new Intl.DateTimeFormat('es-CL', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
const fPesos = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP', maximumFractionDigits: 0 });
const fNum = new Intl.NumberFormat('es-CL');
const fRel = new Intl.RelativeTimeFormat('es-CL', { numeric: 'auto' });
const formato = {
  km: (n) => (n == null || Number.isNaN(Number(n)) ? '—' : fNum.format(Math.round(Number(n))) + ' km'),
  numero: (n) => (n == null ? '—' : fNum.format(n)),
  pesos: (n) => (n == null ? '—' : fPesos.format(n)),
  fecha: (v, o = {}) => {
    if (!v) return '—';
    const d = fechaLocal(v);
    if (Number.isNaN(d.getTime())) return '—';
    return (o.corta && d.getFullYear() === new Date().getFullYear() ? fFechaCorta : fFecha).format(d);
  },
  fechaHora: (v) => (v ? fFechaHora.format(fechaLocal(v)) : '—'),
  relativa: (v) => {
    if (!v) return '—';
    const d = fechaLocal(v), hoy = new Date();
    hoy.setHours(0, 0, 0, 0);
    const x = new Date(d); x.setHours(0, 0, 0, 0);
    const dias = Math.round((x - hoy) / 86400000);
    if (Math.abs(dias) < 45) return fRel.format(dias, 'day');
    if (Math.abs(dias) < 550) return fRel.format(Math.round(dias / 30.4), 'month');
    return fRel.format(Math.round(dias / 365), 'year');
  },
  hoyISO: () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; },
  estado: (e) => NOMBRE_ESTADO[e] || '',
};

function leerRuta() {
  const m = location.hash.match(/^#\/([a-z]+)(?:\?(.*))?$/);
  const params = Object.fromEntries(new URLSearchParams(m && m[2] ? m[2] : ''));
  return { destino: m ? m[1] : null, params };
}
const visorEnURL = () => /[?&](part|sys|fam|zona|mant|etapa|modo|step|piezas|vista)=/.test(location.search);
function destinoInicial() {
  const { destino } = leerRuta();
  if (destino && DESTINOS.some((d) => d.id === destino && !d.central)) return destino;
  if (visorEnURL()) return 'auto';
  return servidor.disponible ? 'inicio' : 'auto';
}
const requiere = (id) => id !== 'auto' && (!pantallas.has(id) || pantallas.get(id).requiereServidor !== false);
const permitido = (id) => !requiere(id) || servidor.disponible;
function hashDe(destino, params) {
  if (destino === 'auto') return '#/auto';
  const q = new URLSearchParams(params || {}).toString();
  return '#/' + destino + (q ? '?' + q : '');
}

function contenedor(id) {
  let el = document.querySelector(`#pantallas > [data-destino="${id}"]`);
  if (!el) {
    el = h('section', { class: 'pantalla pantalla-modulo', 'data-destino': id, hidden: true, tabindex: '-1' });
    document.getElementById('pantallas').append(el);
  }
  return el;
}
function genericaProvisional(id) {
  const d = DESTINOS.find((x) => x.id === id);
  return {
    titulo: d ? d.etiqueta : id,
    montar(el) {
      el.append(h('div', 'prov', icono(d ? d.icono : 'info', 'prov-ico'), h('h1', null, d ? d.etiqueta : id),
        h('p', null, 'Disponible al conectar con el servidor.'),
        h('button', { class: 'btn primario', on: { click: () => ir('auto') } }, 'Ver el auto en 3D')));
    },
    desmontar() {},
  };
}
function mostrar(destino, params) {
  if (montada && montada.id !== destino) {
    try { montada.def.desmontar && montada.def.desmontar(); } catch (e) { console.error(e); }
    montada.el.hidden = true;
    montada.el.replaceChildren();
    montada = null;
  }
  const previo = actual;
  actual = destino;
  for (const s of document.querySelectorAll('#pantallas > .pantalla')) s.hidden = s.dataset.destino !== destino;
  if (destino === 'auto') {
    if (visor) visor.reanudar();
    document.title = 'Morning 2017 · Auto';
  } else {
    if (visor && previo === 'auto') visor.pausar();
    const def = pantallas.get(destino) || genericaProvisional(destino);
    const el = contenedor(destino);
    el.hidden = false;
    el.replaceChildren();
    montada = { id: destino, def, el };
    document.title = 'Morning 2017 · ' + (def.titulo || (DESTINOS.find((d) => d.id === destino) || {}).etiqueta || destino);
    try { def.montar(el, params || {}); } catch (e) { console.error(e); el.append(h('p', 'prov', 'No se pudo mostrar esta pantalla.')); }
  }
  pintarNav();
  emitir('ruta:cambio', { destino, params: params || {}, anterior: previo });
}
async function ir(destino, params = {}, opciones = {}) {
  if (destino === 'registrar') return accionCentralAhora();
  if (!DESTINOS.some((d) => d.id === destino)) return;
  if (!permitido(destino)) { toast('Disponible al conectar con el servidor.'); return; }
  await cerrarModales();
  const url = location.pathname + location.search + hashDe(destino, params);
  const estado = { ...(history.state || {}), dest: destino, capa: 0, v: 0 };
  if (destino === actual && !opciones.reemplazar) {
    history.replaceState(estado, '', url);
    if (destino !== 'auto') mostrar(destino, params);
    return;
  }
  if (opciones.reemplazar) history.replaceState(estado, '', url); else history.pushState(estado, '', url);
  mostrar(destino, params);
}
function accionCentralAhora() {
  if (!servidor.disponible) { toast('Disponible al conectar con el servidor.'); return; }
  if (accionCentral) { try { accionCentral({ destino: actual }); } catch (e) { console.error(e); } return; }
  abrirHoja({ titulo: 'Registrar', contenido: h('p', 'texto', 'Disponible al conectar con el servidor.'), tamano: 'chico' });
}

let navEl = null;
function pintarNav() {
  if (!navEl) return;
  const conNav = Boolean(servidor.disponible);
  document.documentElement.classList.toggle('con-nav', conNav);
  navEl.hidden = !conNav;
  for (const a of navEl.querySelectorAll('[data-destino]')) {
    const id = a.dataset.destino;
    if (id === actual) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  }
}
function crearNav() {
  navEl = document.getElementById('nav-principal');
  if (!navEl) return;
  const ul = h('ul');
  for (const d of DESTINOS) {
    const hijo = d.central
      ? h('button', { class: 'nav-central', 'data-destino': d.id, 'aria-label': d.etiqueta, title: d.etiqueta, on: { click: () => accionCentralAhora() } }, icono(d.icono), h('span', 'nav-txt', d.etiqueta))
      : h('a', { href: hashDe(d.id), 'data-destino': d.id, on: { click: (e) => { e.preventDefault(); ir(d.id); } } }, icono(d.icono), h('span', 'nav-txt', d.etiqueta));
    ul.append(h('li', d.central ? 'li-central' : null, hijo));
  }
  navEl.replaceChildren(h('span', 'marca', 'Morning 2017'), ul);
  pintarNav();
}

function onPop(ev) {
  if (ignorarPop > 0) { ignorarPop--; return; }
  const st = ev.state || {};
  const capa = st.capa || 0;
  if (pila.length > capa) {
    while (pila.length > capa) cerrarArriba(true);
    if (!pila.length) while (esperasCierre.length) esperasCierre.shift()();
    return;
  }
  if (capa > pila.length) history.replaceState({ ...st, capa: pila.length }, '');
  const { destino, params } = leerRuta();
  let d = destino && DESTINOS.some((x) => x.id === destino && !x.central) ? destino : (visorEnURL() || !servidor.disponible ? 'auto' : 'inicio');
  if (!permitido(d)) d = 'auto';
  if (d !== actual || d !== 'auto') mostrar(d, params);
  if (d === 'auto' && visor) visor.alVolver(st);
}

let idModal = 0;
function contenidoEn(cuerpo, contenido, handle) {
  if (contenido == null) return;
  if (typeof contenido === 'function') { const r = contenido(cuerpo, handle); if (r instanceof Node) cuerpo.append(r); return; }
  if (contenido instanceof Node) { cuerpo.append(contenido); return; }
  if (Array.isArray(contenido)) { for (const c of contenido) contenidoEn(cuerpo, c, handle); return; }
  cuerpo.append(h('p', 'texto', String(contenido)));
}
function crearDialogo(o, tipo) {
  idModal += 1;
  const tituloId = 'dlg-t-' + idModal;
  const modal = o.modal !== false;
  const clases = ['dlg', tipo, 'tam-' + (o.tamano || 'mediano')];
  if (o.transparente) clases.push('transparente');
  if (!modal) clases.push('no-modal');
  if (o.clase) clases.push(o.clase);
  const el = h('dialog', { class: clases.join(' '), 'aria-labelledby': tituloId });
  if (modal) el.setAttribute('closedby', 'any');
  const titulo = h('h1', { id: tituloId, class: 'dlg-titulo' }, o.titulo || '');
  const sub = h('p', 'dlg-sub', o.subtitulo || '');
  sub.hidden = !o.subtitulo;
  const x = h('button', { class: 'dlg-x', 'aria-label': 'Cerrar' }, icono('cerrar'));
  const cabeza = h('header', 'dlg-cab', h('div', 'dlg-tt', titulo, sub), x);
  const cuerpo = h('div', 'dlg-cuerpo');
  const pie = h('footer', 'dlg-pie');
  el.append(cabeza, cuerpo, pie);
  let resolver;
  const handle = {
    el, cuerpo, pie, modal,
    cerrado: new Promise((r) => { resolver = r; }),
    valor: undefined,
    titulo(t) { titulo.textContent = t; },
    subtitulo(t) { sub.textContent = t || ''; sub.hidden = !t; },
    cerrar(valor) { cerrarHandle(handle, valor); },
    _resolver: (v) => resolver(v),
  };
  x.addEventListener('click', () => handle.cerrar());
  for (const a of o.acciones || []) {
    const b = h('button', { class: 'btn ' + (a.tipo === 'primaria' ? 'primario' : a.tipo === 'peligro' ? 'peligro' : 'secundario') }, a.etiqueta);
    if (a.autofocus) b.autofocus = true;
    b.addEventListener('click', async () => {
      if (!a.fn) return handle.cerrar(a.valor ?? a.etiqueta);
      b.disabled = true;
      try {
        const r = await a.fn(handle);
        if (r !== false) handle.cerrar(a.valor ?? r ?? a.etiqueta);
      } catch (e) {
        toast(e && e.message ? e.message : 'Algo salió mal.', { tipo: 'error' });
      } finally { b.disabled = false; }
    });
    pie.append(b);
  }
  pie.hidden = !pie.children.length;
  el.addEventListener('close', () => {
    if (handle._cerrando) return;
    handle._cerrando = true;
    const i = pila.indexOf(handle);
    if (i < 0) return;
    const n = pila.length - i;
    for (let k = pila.length - 1; k >= i; k--) quitar(pila[k], k === i ? handle.valor : undefined);
    pila.length = i;
    reponerArriba();
    const enHistoria = Math.min(n, (history.state && history.state.capa) || 0);
    if (enHistoria > 0) { ignorarPop++; history.go(-enHistoria); }
    if (!pila.length) while (esperasCierre.length) esperasCierre.shift()();
  });
  if (o.alCerrar) handle.cerrado.then(o.alCerrar);
  contenidoEn(cuerpo, o.contenido, handle);
  return handle;
}
function quitar(handle, valor) {
  handle._cerrando = true;
  if (handle.el.open) handle.el.close();
  handle.el.remove();
  handle._resolver(valor);
  emitir('modal:cerrado', { el: handle.el });
}
function reponerArriba() {
  const top = pila[pila.length - 1];
  if (!top) return;
  top.el.classList.remove('oculto');
  if (!top.el.open) { if (top.modal) top.el.showModal(); else top.el.show(); }
}
function cerrarArriba() {
  const handle = pila.pop();
  if (!handle) return;
  quitar(handle, handle.valor);
  reponerArriba();
}
function cerrarHandle(handle, valor) {
  const i = pila.indexOf(handle);
  if (i < 0) return;
  handle.valor = valor;
  for (let k = i + 1; k < pila.length; k++) pila[k].valor = undefined;
  const n = pila.length - i;
  const enHistoria = (history.state && history.state.capa) || 0;
  if (enHistoria >= n) { history.go(-n); return; }
  for (let k = pila.length - 1; k >= i; k--) quitar(pila[k], k === i ? valor : undefined);
  pila.length = i;
  reponerArriba();
  if (!pila.length) while (esperasCierre.length) esperasCierre.shift()();
}
function abrir(o, tipo) {
  const handle = crearDialogo(o, tipo);
  const prev = pila[pila.length - 1];
  if (prev) prev.el.classList.add('oculto');
  document.body.append(handle.el);
  pila.push(handle);
  history.pushState({ ...(history.state || {}), capa: pila.length }, '');
  if (handle.modal) handle.el.showModal(); else handle.el.show();
  if (o.ancla && tipo === 'hoja') posicionarAnclada(handle.el, o.ancla);
  if (!handle.modal) {
    const enfocable = handle.el.querySelector('[autofocus]') || handle.el.querySelector('.dlg-x');
    if (enfocable) enfocable.focus({ preventScroll: true });
  }
  emitir('modal:abierto', { el: handle.el, titulo: o.titulo });
  return handle;
}
function posicionarAnclada(el, ancla) {
  const ancho = matchMedia('(min-width: 900px) and (min-height: 560px)').matches;
  if (!ancho || !ancla || !ancla.getBoundingClientRect) return;
  const r = ancla.getBoundingClientRect();
  el.classList.add('anclada');
  const w = Math.min(360, innerWidth - 24);
  el.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.right - w)) + 'px';
  el.style.top = Math.round(r.bottom + 8) + 'px';
  el.style.width = w + 'px';
  el.style.maxHeight = `calc(100dvh - ${Math.round(r.bottom + 24)}px)`;
}
const abrirModal = (o = {}) => abrir(o, 'modal');
const abrirHoja = (o = {}) => abrir(o, 'hoja');
function cerrarModales() {
  if (!pila.length) return Promise.resolve();
  return new Promise((resolver) => {
    esperasCierre.push(resolver);
    const n = pila.length;
    const enHistoria = (history.state && history.state.capa) || 0;
    for (const p of pila) p.valor = undefined;
    if (enHistoria >= n) history.go(-n);
    else {
      for (let k = pila.length - 1; k >= 0; k--) quitar(pila[k]);
      pila.length = 0;
      while (esperasCierre.length) esperasCierre.shift()();
    }
  });
}
const hayModales = () => pila.length > 0;
const modalArriba = () => pila[pila.length - 1] || null;

function confirmar(o = {}) {
  const opts = typeof o === 'string' ? { mensaje: o } : o;
  return new Promise((resolver) => {
    let ok = false;
    const m = abrirModal({
      titulo: opts.titulo || '¿Seguro?',
      contenido: opts.mensaje ? h('p', 'texto', opts.mensaje) : null,
      tamano: 'chico',
      acciones: [
        { etiqueta: opts.cancelar || 'Cancelar', autofocus: Boolean(opts.peligro), valor: false },
        { etiqueta: opts.aceptar || 'Aceptar', tipo: opts.peligro ? 'peligro' : 'primaria', fn: () => { ok = true; } },
      ],
    });
    m.cerrado.then(() => resolver(ok));
  });
}

let zonaToasts = null;
function toast(mensaje, o = {}) {
  if (!zonaToasts) {
    zonaToasts = h('div', { id: 'toasts', role: 'region', 'aria-label': 'Avisos', popover: 'manual' });
    document.body.append(zonaToasts);
  }
  const t = h('div', 'toast ' + (o.tipo || 'info'));
  t.append(h('span', 'toast-txt', mensaje));
  if (o.accion) t.append(h('button', { class: 'toast-acc', on: { click: () => { quitarToast(); o.accion.fn(); } } }, o.accion.etiqueta));
  const x = h('button', { class: 'toast-x', 'aria-label': 'Cerrar aviso', on: { click: () => quitarToast() } }, icono('cerrar'));
  t.append(x);
  zonaToasts.append(t);
  while (zonaToasts.children.length > 3) zonaToasts.firstChild.remove();
  try { zonaToasts.hidePopover(); zonaToasts.showPopover(); } catch {}
  if (typeof document.ariaNotify === 'function') document.ariaNotify(mensaje);
  else { t.setAttribute('role', 'status'); }
  let timer = 0;
  function quitarToast() {
    clearTimeout(timer);
    t.remove();
    if (!zonaToasts.children.length) try { zonaToasts.hidePopover(); } catch {}
  }
  const programar = () => { timer = setTimeout(() => { if (t.contains(document.activeElement)) programar(); else quitarToast(); }, o.duracion || (o.tipo === 'error' ? 7000 : 4000)); };
  if (o.duracion !== 0) programar();
  return { cerrar: quitarToast };
}

function registrarPantalla(id, def) {
  if (!['inicio', 'historial', 'vehiculo'].includes(id)) throw new Error('Destino desconocido: ' + id);
  pantallas.set(id, { requiereServidor: true, ...def });
  if (actual === id) mostrar(id, leerRuta().params);
  pintarNav();
}
function registrarAccionCentral(fn) { accionCentral = fn; }
function registrarAccionPieza(def) {
  if (!def || !def.id || !def.abrir) throw new Error('registrarAccionPieza necesita id y abrir');
  accionesPieza.set(def.id, { orden: 45, icono: 'info', visible: () => true, ...def });
  emitir('acciones:cambiaron', {});
}
function quitarAccionPieza(id) { accionesPieza.delete(id); emitir('acciones:cambiaron', {}); }
function accionesPara(pieza) {
  return [...accionesPieza.values()].filter((a) => { try { return a.visible(pieza) !== false; } catch { return false; } })
    .map((a) => (typeof a.etiqueta === 'function' ? { ...a, etiqueta: String(a.etiqueta(pieza) || '') } : a))
    .sort((a, b) => a.orden - b.orden);
}

const RANGO = Object.fromEntries(ESTADOS.map((e, i) => [e, i]));
function registrarCapaEstado(fn) {
  capas.push(fn);
  refrescarCapaEstado();
  return () => { const i = capas.indexOf(fn); if (i >= 0) capas.splice(i, 1); refrescarCapaEstado(); };
}
function refrescarCapaEstado() {
  capaPromesa = (async () => {
    const nueva = new Map();
    for (const fn of capas) {
      try {
        const r = await fn();
        const entradas = r instanceof Map ? [...r.entries()] : Object.entries(r || {});
        for (const [id, e] of entradas) {
          if (!(e in RANGO)) continue;
          if (!nueva.has(id) || RANGO[e] < RANGO[nueva.get(id)]) nueva.set(id, e);
        }
      } catch (e) { console.error(e); }
    }
    capaEstado = nueva;
    emitir('capa:cambio', { total: nueva.size });
    return nueva;
  })();
  return capaPromesa;
}
const estadoDe = (id) => capaEstado.get(id) || null;
const hayCapa = () => capaEstado.size > 0;
const capa = () => new Map(capaEstado);

async function enAuto(fn) {
  await cerrarModales();
  if (actual !== 'auto') await ir('auto');
  await listo3D;
  return fn();
}
const irAPieza = (id, o = {}) => enAuto(() => visor.irAPieza(id, o));
const irAPiezas = (ids, o = {}) => enAuto(() => visor.irAPiezas(ids, o));
const irARuta = (ruta) => enAuto(() => visor.irARuta(ruta));

function _conectarVisor(v) {
  visor = v;
  if (actual !== 'auto') visor.pausar();
  listoResolver(v);
  emitir('visor:listo', {});
}
const _historia = {
  empujar(estado, query) {
    history.pushState({ ...estado, dest: 'auto', capa: 0, v: 1 }, '', location.pathname + query + '#/auto');
  },
  reemplazar(estado, query) {
    const st = history.state || {};
    const enAutoAhora = actual === 'auto';
    history.replaceState({ ...st, ...estado, dest: actual || st.dest, capa: st.capa || 0 }, '',
      location.pathname + query + (enAutoAhora ? '#/auto' : location.hash));
  },
};

async function iniciar() {
  crearNav();
  addEventListener('popstate', onPop);
  addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const top = modalArriba();
    if (top && !top.modal) { e.preventDefault(); top.cerrar(); }
  });
  escuchar('datos:cambiaron', () => refrescarCapaEstado());
  document.addEventListener('visibilitychange', () => {
    if (!visor) return;
    if (document.hidden) visor.pausar(); else if (actual === 'auto') visor.reanudar();
  });
  document.addEventListener('visibilitychange', recargarSiHayVersionNueva);
  addEventListener('pageshow', (e) => { if (e.persisted) recargarSiHayVersionNueva(); });
  setInterval(recargarSiHayVersionNueva, 5 * 60 * 1000);
  if (history.state && history.state.capa) history.replaceState({ ...history.state, capa: 0 }, '');
  const { destino } = leerRuta();
  const pide = destino && destino !== 'auto';
  if (pide || !visorEnURL()) await backend();
  else backend();
  let d = destinoInicial();
  if (!permitido(d)) { d = 'auto'; toast('Disponible al conectar con el servidor.'); }
  history.replaceState({ ...(history.state || {}), dest: d, capa: 0 }, '', location.pathname + location.search + hashDe(d, leerRuta().params));
  mostrar(d, leerRuta().params);
}

export const nucleo = {
  version: VERSION,
  ESTADOS,
  iniciar,
  backend,
  get servidor() { return { ...servidor }; },
  api,
  subir,
  ErrorApi,
  registrarPantalla,
  registrarAccionCentral,
  registrarAccionPieza,
  quitarAccionPieza,
  accionesPara,
  ir,
  get destino() { return actual; },
  abrirModal,
  abrirHoja,
  cerrarModales,
  hayModales,
  modalArriba,
  confirmar,
  toast,
  emitir,
  escuchar,
  registrarCapaEstado,
  refrescarCapaEstado,
  estadoDe,
  hayCapa,
  capa,
  irAPieza,
  irAPiezas,
  irARuta,
  pieza: (id) => (visor ? visor.pieza(id) : null),
  datos: () => (visor ? visor.datos() : null),
  listo3D,
  formato,
  h,
  icono,
  _conectarVisor,
  _historia,
};
export default nucleo;
