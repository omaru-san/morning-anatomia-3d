import { nucleo } from './nucleo.js';
import { cargarEstilos, pastillaEstado, cargando, fallo } from './pieza-mantencion.js';

const { h, icono, formato } = nucleo;
const DIFICULTAD = { basica: 'Fácil', intermedia: 'Intermedia', avanzada: 'Difícil', taller: 'De taller' };
const ORIGEN = { ajuste: 'Cambiado por ti', conservador: 'Lo más exigente entre fuentes', pauta: null, hitos: null };
let temas = null;

function plazoMeses(n) {
  if (n % 12 === 0) return n === 12 ? '1 año' : `${n / 12} años`;
  return n === 1 ? '1 mes' : `${n} meses`;
}
function cadaCuanto(km, meses) {
  const p = [];
  if (km) p.push(formato.km(km));
  if (meses) p.push(plazoMeses(meses));
  if (!p.length) return 'Sin plazo fijo';
  return 'Cada ' + p.join(' o ');
}
const minutos = (n) => (n >= 60 ? `${Math.floor(n / 60)} h${n % 60 ? ' ' + (n % 60) + ' min' : ''}` : `${n} min`);

function fila(etiqueta, valor, extra) {
  return h('div', 'tr-fila', h('dt', null, etiqueta), h('dd', null, valor, extra ? h('small', null, extra) : null));
}
function bloque(titulo, contenido, o = {}) {
  const d = h('details', { class: 'tr-bloque', open: Boolean(o.abierto) },
    h('summary', null, h('span', 'tr-bloque-tit', titulo), o.resumen ? h('span', 'tr-bloque-res', o.resumen) : null),
    h('div', 'tr-bloque-cuerpo', contenido));
  return d;
}
function lista(items, clase) {
  if (!items || !items.length) return null;
  return h('ul', 'tr-lista ' + (clase || ''), items.map((x) => h('li', null, x)));
}
function sub(titulo) { return h('h3', 'tr-sub', titulo); }

function cuando(t) {
  const filas = [];
  filas.push(fila('Cada cuánto', cadaCuanto(t.intervalo_km, t.intervalo_meses), ORIGEN[t.origen_intervalo] || null));
  filas.push(t.ultimo
    ? fila('Última vez', formato.fecha(t.ultimo.fecha), [t.ultimo.odometro_km != null ? 'a los ' + formato.km(t.ultimo.odometro_km) : null, t.ultimo.por_tarea ? 'se dio por hecha con el cambio o ajuste' : null].filter(Boolean).join(' · ') || null)
    : fila('Última vez', 'No hay registro'));
  const toca = [];
  if (t.vence_km != null) toca.push('a los ' + formato.km(t.vence_km));
  if (t.vence_fecha) toca.push('el ' + formato.fecha(t.vence_fecha));
  if (toca.length) {
    const vencida = t.estado === 'vencida';
    const extra = !vencida && t.fecha_estimada ? 'a tu ritmo, cerca del ' + formato.fecha(t.fecha_estimada) : null;
    filas.push(fila(vencida ? 'Tocaba' : 'Próxima', toca.join(' o '), extra));
  } else if (!t.ultimo && t.intervalo_km) {
    filas.push(fila('Próxima', 'Cuando la registres, calculo la siguiente'));
  }
  return [h('dl', 'tr-datos', filas), t.por_que && t.por_que.texto ? h('p', 'tr-nota', t.por_que.texto) : null];
}

function queSeHace(t) {
  const w = t.trabajo;
  const out = [];
  if (w) {
    const quien = w.quien === 'yo' ? 'yo' : w.quien === 'taller' ? 'taller' : 'mixto';
    out.push(h('p', 'tr-quien ' + quien, icono(quien === 'taller' ? 'llave' : 'info'), h('span', null, w.quien_texto || (w.requiere_taller ? 'Requiere taller.' : 'Lo puedes hacer tú.'))));
    const meta = [DIFICULTAD[w.dificultad], w.tiempo_min ? 'unos ' + minutos(w.tiempo_min) : null].filter(Boolean).join(' · ');
    if (meta) out.push(h('p', 'tr-meta', meta));
    if (w.requiere_taller && w.motivo_taller) out.push(h('p', 'tr-nota', w.motivo_taller));
  }
  if (w) {
    if (w.insumos && w.insumos.length) out.push(sub('Qué comprar'), lista(w.insumos));
    if (w.herramientas && w.herramientas.length) out.push(sub('Herramientas'), lista(w.herramientas));
    if (w.precauciones && w.precauciones.length) out.push(sub('Cuidado con'), lista(w.precauciones, 'aviso'));
    const pasos = (w.pasos || []).filter((p) => p.pasos && p.pasos.length);
    if (pasos.length) {
      out.push(sub('Paso a paso'));
      for (const p of pasos) {
        const d = h('details', 'tr-pasos',
          h('summary', null, h('span', null, p.nombre), h('small', null, [DIFICULTAD[p.dificultad], p.tiempo_min ? minutos(p.tiempo_min) : null].filter(Boolean).join(' · '))),
          h('ol', null, p.pasos.map((x) => h('li', null, x))),
          p.fuente ? h('a', { class: 'tr-fuente', href: p.fuente, target: '_blank', rel: 'noopener noreferrer' }, 'De dónde sale') : null);
        out.push(d);
      }
    }
  }
  if (!out.length) out.push(h('p', 'texto', 'Todavía no hay una guía para este trabajo.'));
  return out;
}

function manual(t) {
  const fuentes = t.fuentes || [];
  const grupos = new Map();
  const locales = [];
  for (const f of fuentes) {
    if (f.tipo === 'copia_local') { locales.push(f); continue; }
    const k = f.fuente_id || f.fuente;
    if (!grupos.has(k)) grupos.set(k, []);
    grupos.get(k).push(f);
  }
  const out = [];
  for (const fs of [...grupos.values()].sort((a, b) => Number(b.some((f) => f.coincide)) - Number(a.some((f) => f.coincide)))) {
    const f0 = fs[0];
    const manda = fs.some((f) => f.coincide);
    const items = fs.map((f) => h('li', f.coincide ? 'manda' : null,
      h('span', null, f.dice || cadaCuanto(f.intervalo_km, f.intervalo_meses)),
      h('small', null, [f.uso === 'severo' ? 'Uso severo' : 'Uso normal', f.referencia ? 'pág. ' + f.referencia.replace(/^[A-Z-]+\s+/i, '') : null, f.coincide ? 'es la que se usa' : null].filter(Boolean).join(' · '))));
    out.push(h('section', 'tr-fuente-b' + (manda ? ' manda' : ''),
      h('p', 'tr-fuente-nom', h('b', null, f0.sigla || ''), ' ', f0.fuente || ''),
      h('ul', 'tr-dice', items),
      f0.url ? h('a', { class: 'btn tr-abrir', href: f0.url, target: '_blank', rel: 'noopener noreferrer' }, icono('lista'), 'Abrir el manual') : null));
  }
  for (const f of locales) {
    out.push(h('section', 'tr-fuente-b',
      h('p', 'tr-fuente-nom', h('b', null, f.titulo || 'Tu copia del manual')),
      f.dice ? h('p', 'tr-nota', f.dice) : null,
      f.url ? h('a', { class: 'btn tr-abrir', href: new URL(f.url, document.baseURI).href, target: '_blank', rel: 'noopener' }, icono('lista'), 'Abrir tu copia') : null));
  }
  if (t.notas) out.push(h('p', 'tr-nota', t.notas));
  if (!out.length) out.push(h('p', 'texto', 'No hay fuentes para esta mantención.'));
  return out;
}

function piezas(t) {
  return h('ul', 'tr-piezas', t.piezas.map((p) => {
    const e = nucleo.estadoDe(p.id);
    return h('li', null, h('button', { class: 'tr-pieza', on: { click: () => nucleo.irAPieza(p.id) } },
      e ? h('span', 'dot ' + e, '') : null, h('span', null, p.nombre), icono('auto')));
  }));
}

function historial(t) {
  const out = [];
  const filas = [fila('Veces hecha', t.veces ? (t.veces === 1 ? '1 vez' : t.veces + ' veces') : 'Ninguna registrada')];
  if (t.ultimo_costo) filas.push(fila('Último costo', formato.pesos(t.ultimo_costo.costo), t.ultimo_costo.compartido ? t.ultimo_costo.texto : formato.fecha(t.ultimo_costo.fecha)));
  out.push(h('dl', 'tr-datos', filas));
  if (t.historial && t.historial.length) {
    out.push(h('ul', 'tr-hist', t.historial.map((r) => h('li', null,
      h('button', { class: 'tr-reg', on: { click: () => nucleo.ir('historial', { id: r.servicio_id }) } },
        h('span', null, formato.fecha(r.fecha)), h('small', null, [r.odometro_km != null ? formato.km(r.odometro_km) : null, r.por_tarea ? 'con el cambio o ajuste' : null].filter(Boolean).join(' · ')))))));
  }
  return out;
}

async function temaDe(id) {
  if (!temas) temas = nucleo.api('GET', '/catalogo').then((c) => new Map((c.temas || []).map((x) => [x.id, x]))).catch(() => { temas = null; return new Map(); });
  return (await temas).get(id) || null;
}

function abrir({ tarea_id } = {}) {
  if (!tarea_id) return;
  cargarEstilos();
  let control = null;
  let off = null;
  const abiertos = new Set(['cuando']);
  const m = nucleo.abrirModal({
    titulo: 'Mantención',
    tamano: 'mediano',
    clase: 'pz-dlg tr-dlg',
    alCerrar: () => { if (off) off(); if (control) control.abort(); },
  });
  m.cuerpo.append(cargando());
  temaDe(null);
  async function cargar() {
    if (control) control.abort();
    control = new AbortController();
    try {
      const t = await nucleo.api('GET', '/vehiculos/1/estado/' + encodeURIComponent(tarea_id), null, { senal: control.signal });
      pintar(t, await temaDe(t.tema_id));
    } catch (e) {
      if (e.codigo === 'cancelado') return;
      m.pie.hidden = true;
      m.cuerpo.replaceChildren(fallo(e, cargar));
    }
  }
  function pintar(t, tema) {
    for (const d of m.cuerpo.querySelectorAll('details.tr-bloque')) if (d.open) abiertos.add(d.dataset.id); else abiertos.delete(d.dataset.id);
    const scroll = m.cuerpo.scrollTop;
    m.titulo(t.corto || t.nombre);
    m.subtitulo(t.corto && t.nombre !== t.corto ? t.nombre : '');
    const cab = h('div', 'tr-cab ' + (t.estado || ''), pastillaEstado(t.estado), h('p', 'tr-frase', t.texto || ''));
    const bloques = [
      ['cuando', 'Cuándo toca', cuando(t), cadaCuanto(t.intervalo_km, t.intervalo_meses)],
      ['que', 'Qué se hace', queSeHace(t), t.trabajo ? (t.trabajo.requiere_taller ? 'En taller' : t.trabajo.quien === 'yo' ? 'Lo puedes hacer tú' : 'Tú o el taller') : null],
      ['manual', 'Qué dice el manual', manual(t), (t.fuentes || []).some((f) => f.tipo === 'copia_local') ? 'Con tu copia' : null],
      t.piezas && t.piezas.length ? ['piezas', 'Piezas', piezas(t), String(t.piezas.length)] : null,
      ['historial', 'Historial', historial(t), ((n) => (n ? (n === 1 ? '1 vez' : n + ' veces') : 'Sin registros'))(Math.max(t.veces || 0, (t.historial || []).length))],
    ].filter(Boolean).map(([id, tit, cont, res]) => {
      const d = bloque(tit, cont, { abierto: abiertos.has(id), resumen: res });
      d.dataset.id = id;
      return d;
    });
    m.cuerpo.replaceChildren(...[cab, tema && tema.impacto ? h('p', 'tr-impacto', tema.impacto) : null, h('div', 'tr-bloques', bloques)].filter(Boolean));
    m.cuerpo.scrollTop = scroll;
    const ids = (t.piezas || []).map((p) => p.id);
    m.pie.replaceChildren(...[
      h('button', { class: 'btn primario', on: { click: () => nucleo.emitir('registrar:abrir', { tipo: 'mantencion', tarea_ids: [t.tarea_id] }) } }, 'Ya lo hice'),
      h('button', { class: 'btn', on: { click: () => nucleo.emitir('plan:editar', { tarea_id: t.tarea_id }) } }, 'Cada cuánto'),
      ids.length ? h('button', { class: 'btn', on: { click: () => nucleo.irAPiezas(ids, { titulo: t.corto || t.nombre }) } }, icono('auto'), 'Ver en el auto') : null].filter(Boolean));
    m.pie.hidden = false;
  }
  off = nucleo.escuchar('datos:cambiaron', () => cargar());
  cargar();
  return m;
}

nucleo.escuchar('tarea:abrir', (d) => {
  if (!nucleo.servidor.disponible) { nucleo.toast('Disponible al conectar con el servidor.'); return; }
  abrir(d || {});
});
