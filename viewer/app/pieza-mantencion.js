import { nucleo } from './nucleo.js';

const { h, icono, formato } = nucleo;

export function cargarEstilos() {
  if (document.getElementById('css-pieza')) return;
  const link = document.createElement('link');
  link.id = 'css-pieza';
  link.rel = 'stylesheet';
  link.href = new URL('./pieza.css', import.meta.url).href;
  document.head.append(link);
}

export function pastillaEstado(estado) {
  const texto = estado === 'sin_intervalo' ? 'Sin plazo fijo' : formato.estado(estado);
  if (!texto) return null;
  return h('span', { class: 'pastilla ' + estado, 'aria-label': 'Estado: ' + texto }, texto);
}

export function cargando(texto = 'Cargando…') {
  return h('p', { class: 'pz-cargando', role: 'status' }, h('span', 'pz-giro', ''), texto);
}

export function fallo(e, reintentar) {
  return h('div', { class: 'pz-fallo', role: 'alert' },
    h('p', null, e && e.message ? e.message : 'No pude cargar esto.'),
    reintentar ? h('button', { class: 'btn', on: { click: reintentar } }, 'Reintentar') : null);
}

function ficha(t, pieza) {
  const acciones = h('div', 'pz-ficha-acc',
    h('button', { class: 'btn primario', on: { click: () => nucleo.emitir('registrar:abrir', { tipo: 'mantencion', tarea_ids: [t.tarea_id], pieza_id: pieza.id }) } }, 'Ya lo hice'),
    h('button', { class: 'btn', on: { click: () => nucleo.emitir('tarea:abrir', { tarea_id: t.tarea_id }) } }, 'Detalle'),
    h('button', { class: 'btn', on: { click: () => nucleo.emitir('plan:editar', { tarea_id: t.tarea_id }) } }, 'Cada cuánto'));
  return h('li', 'pz-ficha ' + (t.estado || ''),
    h('div', 'pz-ficha-cab', h('h2', 'pz-ficha-nom', t.corto || t.nombre), pastillaEstado(t.estado)),
    t.texto ? h('p', 'pz-ficha-frase', t.texto) : null,
    acciones);
}

function abrir(pieza) {
  cargarEstilos();
  let control = null;
  let off = null;
  const m = nucleo.abrirModal({
    titulo: 'Mantención',
    subtitulo: pieza.nombre,
    tamano: 'chico',
    clase: 'pz-dlg',
    alCerrar: () => { if (off) off(); if (control) control.abort(); },
  });
  async function cargar() {
    if (control) control.abort();
    control = new AbortController();
    if (!m.cuerpo.children.length) m.cuerpo.append(cargando());
    try {
      const r = await nucleo.api('GET', '/vehiculos/1/piezas/' + encodeURIComponent(pieza.id), null, { senal: control.signal });
      pintar(r);
    } catch (e) {
      if (e.codigo === 'cancelado') return;
      m.cuerpo.replaceChildren(fallo(e, cargar));
    }
  }
  function pintar(r) {
    const tareas = r.tareas || [];
    if (!tareas.length) {
      m.cuerpo.replaceChildren(
        h('p', 'texto', 'Esta pieza no tiene mantenciones en la pauta. Si le hiciste algo, igual puedes anotarlo.'),
        h('button', { class: 'btn primario pz-ancho', on: { click: () => nucleo.emitir('registrar:abrir', { tipo: 'mantencion', tarea_ids: [], pieza_id: pieza.id }) } },
          icono('llave'), 'Registrar un trabajo en esta pieza'));
      return;
    }
    const lista = h('ul', 'pz-fichas', tareas.map((t) => ficha(t, pieza)));
    m.cuerpo.replaceChildren(lista,
      h('button', { class: 'pz-enlace', on: { click: () => nucleo.emitir('registrar:abrir', { tipo: 'mantencion', tarea_ids: [], pieza_id: pieza.id }) } },
        'Anotar otro trabajo en esta pieza'));
  }
  off = nucleo.escuchar('datos:cambiaron', () => cargar());
  cargar();
  return m;
}

nucleo.registrarAccionPieza({
  id: 'mantencion',
  etiqueta: (p) => (p && p.tareas && p.tareas.length ? `Mantención (${p.tareas.length})` : 'Mantención'),
  icono: 'llave',
  orden: 25,
  principal: true,
  visible: () => Boolean(nucleo.servidor.disponible),
  abrir: (p) => abrir(p),
});

nucleo.escuchar('servidor:estado', () => nucleo.emitir('acciones:cambiaron', {}));
