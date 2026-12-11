import { nucleo } from './nucleo.js';
import { h, icono, VID, cargando, errorCaja, enlace } from './vehiculo-comun.js';
import { abrirFormDoc } from './vehiculo-documentos.js';

const mayuscula = (t) => (t ? t.charAt(0).toUpperCase() + t.slice(1) : '');
function primeraFrase(t) {
  if (!t) return '';
  const m = t.match(/^(.+?[.!?])(\s|$)/);
  return m ? m[1] : t;
}

function detalleFuente(f) {
  const capitulos = Object.entries(f.urls_capitulos || {})
    .map(([n, u]) => enlace(u, 'Capítulo ' + n + ' (PDF)', 'veh-enlace')).filter(Boolean);
  nucleo.abrirModal({
    titulo: mayuscula(f.nombre),
    subtitulo: f.principal ? 'La que manda' : 'Fuente secundaria',
    tamano: 'chico',
    contenido: [
      h('p', 'texto', f.titulo),
      h('h3', 'veh-h3', 'Qué cubre'),
      h('p', 'texto', f.alcance),
      capitulos.length ? h('h3', 'veh-h3', 'Por capítulo') : null,
      capitulos.length ? h('ul', { class: 'veh-enlaces', role: 'list' }, capitulos.map((a) => h('li', null, a))) : null,
      enlace(f.url, 'Abrir la fuente', 'btn primario veh-ancho'),
    ].filter(Boolean),
  });
}

function tarjeta(f) {
  const abrir = enlace(f.url, 'Abrir', 'btn secundario veh-abrir');
  if (abrir) abrir.setAttribute('aria-label', 'Abrir ' + mayuscula(f.nombre) + ' (pestaña nueva)');
  return h('li', 'veh-fuente' + (f.principal ? ' principal' : ''),
    h('button', { class: 'veh-fuente-cab', on: { click: () => detalleFuente(f) } },
      h('span', 'veh-fila-tt',
        f.principal ? h('span', 'veh-etiqueta', 'Principal') : null,
        h('strong', null, mayuscula(f.nombre)),
        h('span', 'veh-fila-linea', primeraFrase(f.alcance)))),
    abrir);
}

export async function pintarFuentes(cuerpo, ctx) {
  cuerpo.replaceChildren(cargando());
  let r;
  try { r = await nucleo.api('GET', VID + '/fuentes', null, { senal: ctx.senal }); } catch (e) {
    if (e.codigo === 'cancelado') return;
    cuerpo.replaceChildren(errorCaja(e, () => pintarFuentes(cuerpo, ctx)));
    return;
  }
  if (!ctx.viva()) return;
  const fuentes = [...(r.fuentes || [])].sort((a, b) => (b.principal ? 1 : 0) - (a.principal ? 1 : 0));
  const copias = r.copias_locales || [];
  const cargar = h('button', { class: 'btn secundario veh-ancho', on: { click: () => abrirFormDoc({ tipo: 'manual', alGuardar: ctx.recargar }) } },
    icono('mas'), copias.length ? 'Cargar otra copia (PDF)' : 'Cargar mi manual (PDF)');
  const copiasEl = copias.length
    ? h('ul', { class: 'veh-lista', role: 'list' }, copias.map((c) => {
      const a = enlace(c.url, 'Abrir', 'btn primario');
      if (a) a.classList.add('veh-abrir');
      return h('li', 'veh-fuente principal',
        h('div', 'veh-fuente-cab estatica', h('span', 'veh-fila-tt', h('strong', null, c.titulo || 'Tu manual'), h('span', 'veh-fila-linea', c.dice))),
        a);
    }))
    : h('p', 'veh-suave', 'Si tienes el manual en PDF, súbelo y lo abres desde aquí.');
  cuerpo.replaceChildren(
    h('p', 'veh-suave veh-intro', 'De aquí salen los valores recomendados de cada mantención.'),
    h('section', { class: 'veh-bloque', 'aria-labelledby': 'vf-fu' },
      h('h2', { class: 'veh-h2', id: 'vf-fu' }, 'Fuentes de la pauta'),
      h('ul', { class: 'veh-lista', role: 'list' }, fuentes.map(tarjeta))),
    h('section', { class: 'veh-bloque', 'aria-labelledby': 'vf-co' },
      h('h2', { class: 'veh-h2', id: 'vf-co' }, 'Tu copia'),
      copiasEl, cargar),
    h('div', 'veh-pie-acciones',
      h('button', { class: 'btn primario veh-ancho', on: { click: () => ctx.navegar({ s: 'ajustes' }) } }, icono('llave'), 'Ver qué dice de cada mantención')));
}
