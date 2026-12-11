import { nucleo } from './nucleo.js';
import { estilos, nombres, fichaTarea, cargando, errorCaja, formKm } from './registrar.js';
import { abrirServicio } from './historial.js';

const { h, icono, formato } = nucleo;
const V = '/vehiculos/1';
const MAX_ATENCION = 4;
const ORDEN = ['vencida', 'pronto', 'sin_registro', 'al_dia', 'sin_intervalo'];
const GRUPO = { vencida: 'Vencidas', pronto: 'Pronto', sin_registro: 'Sin registro todavía', al_dia: 'Al día', sin_intervalo: 'Sin pauta fija' };
const fMes = new Intl.DateTimeFormat('es-CL', { month: 'short', year: 'numeric' });

const fechaMes = (v) => {
  if (!v) return null;
  const [a, m] = String(v).split('-').map(Number);
  return fMes.format(new Date(a, m - 1, 1));
};

function cabecera(titulo, accion) {
  return h('header', 'a-cab', h('h2', null, titulo), accion || null);
}

function cuandoVisita(v) {
  if (v.n === 1 && v.vencidas) return 'Ahora · ' + formato.km(v.en_km);
  const partes = ['A los ' + formato.km(v.en_km)];
  if (v.fecha_estimada) partes.push(fechaMes(v.fecha_estimada) + ' aprox.');
  else if (v.cuando && !/km$/.test(v.cuando)) partes.push(v.cuando);
  return partes.join(' · ');
}

async function enLotes(ids, fn, n = 6) {
  const r = new Map();
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, ids.length) }, async () => {
    while (i < ids.length) {
      const id = ids[i++];
      try { r.set(id, await fn(id)); } catch {}
    }
  }));
  return r;
}

function piezasDe(tareaIds, detalles) {
  const ids = new Set();
  const datos = nucleo.datos();
  const cat = datos && Array.isArray(datos.tareas) ? new Map(datos.tareas.map((t) => [t.id, t])) : null;
  for (const id of tareaIds) {
    const d = detalles && detalles.get(id);
    const lista = cat && cat.has(id) ? cat.get(id).part_ids || [] : d && d.piezas ? d.piezas.map((p) => p.id) : [];
    for (const p of lista) ids.add(p);
  }
  return [...ids];
}

function abrirVisita(v, preparar) {
  const nombre = nombres(v.tareas);
  const marcas = new Map();
  const fichas = v.tareas.map((t) => {
    const marca = h('span', { class: 'a-tag', hidden: true }, 'Taller');
    marcas.set(t.tarea_id, marca);
    return h('li', null, fichaTarea(t, nombre(t), marca));
  });
  const tallerTxt = h('p', { class: 'a-ayuda', 'aria-live': 'polite' }, v.requieren_taller ? 'Viendo cuáles requieren taller…' : 'Todo esto lo puedes hacer tú o en un lubricentro.');
  const contenido = [
    h('p', 'ini-visita-det', v.detalle),
    h('h2', 'a-sub', 'Trabajos'),
    h('ul', 'a-lista', fichas),
    tallerTxt,
  ];
  const prep = v.n === 1 ? preparar || [] : [];
  if (prep.length) {
    contenido.push(h('h2', 'a-sub', 'Para tener a mano'),
      h('div', 'ini-prep', prep.map((p) => {
        const cosas = [...(p.insumos || [])];
        const items = cosas.length ? cosas : p.fluido ? [p.fluido.texto] : [];
        return h('details', 'ini-prep-item',
          h('summary', null, h('span', null, p.corto), h('span', 'ini-prep-n', items.length === 1 ? '1 cosa' : items.length + ' cosas')),
          p.fluido ? h('p', 'a-ayuda', p.fluido.nombre + ': ' + p.fluido.cantidad) : null,
          h('ul', null, items.map((x) => h('li', null, x))));
      })));
  }
  const ids = v.tareas.map((t) => t.tarea_id);
  const detalles = enLotes(ids, (id) => nucleo.api('GET', V + '/estado/' + encodeURIComponent(id)));
  const m = nucleo.abrirModal({
    titulo: v.titulo,
    subtitulo: cuandoVisita(v),
    tamano: 'mediano',
    contenido,
    acciones: [
      {
        etiqueta: 'Ver en el auto', tipo: 'primaria', fn: async () => {
          const piezas = piezasDe(ids, nucleo.datos() ? null : await detalles);
          if (!piezas.length) { nucleo.toast('No encontré piezas para mostrar.'); return false; }
          nucleo.irAPiezas(piezas, { titulo: v.titulo });
          return true;
        },
      },
    ],
  });
  if (m.pie.firstChild) m.pie.firstChild.prepend(icono('auto'));
  detalles.then((mapa) => {
    const taller = [];
    for (const [id, d] of mapa) {
      if (d && d.trabajo && d.trabajo.requiere_taller) {
        marcas.get(id).hidden = false;
        taller.push(id);
      }
    }
    if (!v.requieren_taller && !taller.length) return;
    tallerTxt.textContent = taller.length
      ? (taller.length === 1 ? '1 trabajo requiere taller.' : taller.length + ' trabajos requieren taller.')
      : 'Nada de esto requiere taller.';
  });
  return m;
}

function abrirTodo() {
  const m = nucleo.abrirModal({ titulo: 'Todas las mantenciones', tamano: 'mediano', contenido: cargando() });
  async function cargar() {
    try {
      const r = await nucleo.api('GET', V + '/estado');
      const tareas = r.tareas || [];
      const nombre = nombres(tareas);
      const nodos = ORDEN.map((e) => {
        const xs = tareas.filter((t) => t.estado === e);
        if (!xs.length) return null;
        return h('details', { class: 'ini-todo-grupo', 'data-estado': e, open: e === 'vencida' || e === 'pronto' },
          h('summary', null, h('span', { class: 'a-punto', 'data-estado': e, 'aria-hidden': 'true' }), h('span', null, GRUPO[e]), h('span', 'ini-prep-n', String(xs.length))),
          h('ul', 'a-lista', xs.map((t) => h('li', null, fichaTarea(t, nombre(t))))));
      });
      m.subtitulo(r.odometro_km != null ? 'Con ' + formato.km(r.odometro_km) : '');
      m.cuerpo.replaceChildren(...nodos.filter(Boolean));
    } catch (e) { m.cuerpo.replaceChildren(errorCaja(e, cargar)); }
  }
  cargar();
  return m;
}

function irADocumentos() {
  nucleo.emitir('vehiculo:abrir', { seccion: 'documentos' });
  setTimeout(() => { if (nucleo.destino !== 'vehiculo') nucleo.ir('vehiculo', { seccion: 'documentos' }); }, 250);
}

function bloqueKm(r) {
  const o = r.odometro;
  return h('section', { class: 'a-caja ini-km', 'aria-labelledby': 'ini-km-t' },
    h('div', 'ini-km-datos',
      h('h2', { id: 'ini-km-t', class: 'ini-etq' }, 'Kilometraje'),
      h('p', 'ini-km-num', formato.numero(o.km), h('span', null, 'km')),
      h('p', 'ini-km-cuando', 'Última lectura: ' + formato.fecha(o.tomada_en, { corta: true }) + ' (' + formato.relativa(o.tomada_en) + ')')),
    h('button', { class: 'btn primario', on: { click: () => nucleo.emitir('registrar:abrir', { tipo: 'km' }) } }, 'Actualizar km'));
}

function bienvenida(r) {
  const f = formKm({ boton: h('button', { type: 'submit', class: 'btn primario' }, 'Empezar') });
  return h('section', { class: 'a-caja ini-bienvenida', 'aria-labelledby': 'ini-bv-t' },
    icono('auto', 'ini-bv-ico'),
    h('h1', { id: 'ini-bv-t' }, 'Partamos por el kilometraje'),
    h('p', 'texto', 'Anota cuántos km marca hoy el tablero de ' + ((r.vehiculo && r.vehiculo.nombre) || 'tu auto') + ' y te digo qué le toca.'),
    f.form, f.guardar);
}

function bloqueAtencion(r) {
  const at = r.atencion || [];
  const nombre = nombres(at);
  const total = Object.values(r.conteos || {}).reduce((a, b) => a + b, 0);
  const verTodo = h('button', { class: 'a-enlace', on: { click: abrirTodo } }, 'Ver todo' + (total ? ' (' + total + ')' : ''));
  if (!at.length) {
    return h('section', { class: 'a-caja', 'aria-labelledby': 'ini-at-t' },
      h('header', 'a-cab', h('h2', { id: 'ini-at-t' }, 'Requiere atención'), verTodo),
      h('p', 'ini-ok', h('span', { class: 'a-punto', 'data-estado': 'al_dia', 'aria-hidden': 'true' }), 'Nada vencido ni por vencer.'));
  }
  return h('section', { class: 'a-caja', 'aria-labelledby': 'ini-at-t' },
    h('header', 'a-cab', h('h2', { id: 'ini-at-t' }, 'Requiere atención', h('span', 'a-cuenta', String(at.length))), verTodo),
    h('ul', 'a-lista', at.slice(0, MAX_ATENCION).map((t) => h('li', null, fichaTarea(t, nombre(t))))),
    at.length > MAX_ATENCION ? h('button', { class: 'a-enlace ini-mas', on: { click: abrirTodo } }, 'y ' + (at.length - MAX_ATENCION) + ' más') : null);
}

function bloqueProximo(p) {
  const sec = h('section', { class: 'a-caja', 'aria-labelledby': 'ini-px-t' }, cabecera('Prepárate para'));
  sec.firstChild.firstChild.id = 'ini-px-t';
  if (p instanceof Error) { sec.append(errorCaja(p)); return sec; }
  const vs = (p && p.visitas) || [];
  if (!vs.length) {
    sec.append(h('p', 'texto', (p && p.mensaje) || 'Nada en el horizonte por ahora.'));
    return sec;
  }
  const [v, ...resto] = vs;
  sec.append(h('button', { class: 'ini-visita', 'data-vencida': v.vencidas ? '' : null, on: { click: () => abrirVisita(v, p.preparar) } },
    h('strong', null, v.titulo),
    h('span', 'ini-visita-cuando', cuandoVisita(v)),
    h('span', 'ini-visita-det', v.detalle)));
  if (resto.length) {
    sec.append(h('ul', 'ini-sig', resto.map((x) => h('li', null, h('button', { on: { click: () => abrirVisita(x, p.preparar) } },
      h('span', 'ini-sig-tit', x.titulo), h('span', 'ini-sig-cuando', x.cuando))))));
  }
  return sec;
}

function bloqueDocumentos(d) {
  if (!d || d instanceof Error) return null;
  const malos = (d.documentos || []).filter((x) => x.obligatorio && ['vencido', 'por_vencer', 'faltante'].includes(x.estado));
  if (!malos.length) return null;
  const n = (e) => malos.filter((x) => x.estado === e).length;
  let texto;
  if (malos.length === 1) {
    const x = malos[0];
    texto = x.nombre + ': ' + (x.estado === 'vencido' ? 'vencido' : x.estado === 'por_vencer' ? 'por vencer' : 'falta cargarlo');
  } else {
    texto = 'Documentos: ' + [
      n('vencido') ? n('vencido') + (n('vencido') === 1 ? ' vencido' : ' vencidos') : null,
      n('por_vencer') ? n('por_vencer') + ' por vencer' : null,
      n('faltante') ? n('faltante') + ' por cargar' : null,
    ].filter(Boolean).join(' · ');
  }
  const nivel = n('vencido') ? 'vencida' : n('por_vencer') ? 'pronto' : 'sin_registro';
  return h('button', { class: 'ini-aviso', 'data-estado': nivel, on: { click: irADocumentos } },
    icono('vehiculo'), h('span', null, texto));
}

function bloqueUltimas(s) {
  const sec = h('section', { class: 'a-caja', 'aria-labelledby': 'ini-ul-t' },
    h('header', 'a-cab', h('h2', { id: 'ini-ul-t' }, 'Últimas mantenciones'),
      h('button', { class: 'a-enlace', on: { click: () => nucleo.ir('historial') } }, 'Ver historial')));
  if (s instanceof Error) { sec.append(errorCaja(s)); return sec; }
  const xs = (s || []).slice(0, 3);
  if (!xs.length) {
    sec.append(h('p', 'texto', 'Aún no registras mantenciones.'),
      h('button', { class: 'btn', on: { click: () => nucleo.emitir('registrar:abrir', { tipo: 'mantencion' }) } }, icono('mas'), 'Registrar una'));
    return sec;
  }
  sec.append(h('ul', 'a-lista', xs.map((x) => h('li', null, h('button', { class: 'a-ficha', on: { click: () => abrirServicio(x.id, x) } },
    h('span', 'his-ico', icono('llave')),
    h('span', 'a-ficha-txt', h('strong', null, x.titulo || 'Mantención'),
      h('span', null, [formato.fecha(x.fecha, { corta: true }), x.odometro_km != null ? formato.km(x.odometro_km) : null].filter(Boolean).join(' · '))))))));
  return sec;
}

let ctl = null;
let off = null;

nucleo.registrarPantalla('inicio', {
  titulo: 'Inicio',
  montar(el) {
    estilos();
    const raiz = h('div', 'ini', h('h1', 'sr', 'Inicio'), cargando('Cargando el resumen…'));
    el.append(raiz);
    let primera = true;
    async function cargar() {
      if (ctl) ctl.abort();
      ctl = new AbortController();
      const senal = ctl.signal;
      const pedir = (ruta) => nucleo.api('GET', V + ruta, null, { senal }).catch((e) => (e.codigo === 'cancelado' ? Promise.reject(e) : e));
      let r, p, d, s;
      try {
        [r, p, d, s] = await Promise.all([pedir('/resumen'), pedir('/proximo'), pedir('/documentos/estado'), pedir('/servicios')]);
      } catch { return; }
      if (r instanceof Error) {
        if (primera) raiz.replaceChildren(h('h1', 'sr', 'Inicio'), errorCaja(r, cargar));
        else nucleo.toast(r.message, { tipo: 'error' });
        return;
      }
      primera = false;
      if (!r.odometro) {
        raiz.replaceChildren(h('h1', 'sr', 'Inicio'), h('div', 'ini-col ini-solo', bienvenida(r), bloqueDocumentos(d)));
        return;
      }
      raiz.replaceChildren(h('h1', 'sr', 'Inicio'),
        h('div', 'ini-col', bloqueKm(r), bloqueAtencion(r)),
        h('div', 'ini-col', bloqueProximo(p), bloqueDocumentos(d), bloqueUltimas(s)));
    }
    off = nucleo.escuchar('datos:cambiaron', cargar);
    cargar();
  },
  desmontar() {
    if (ctl) ctl.abort();
    ctl = null;
    if (off) off();
    off = null;
  },
});
