import { nucleo } from './nucleo.js';
import { estilos, abrirMantencion, urlApi, errorCaja, cargando } from './registrar.js';

const { h, icono, formato } = nucleo;
const V = '/vehiculos/1';
const fMes = new Intl.DateTimeFormat('es-CL', { month: 'long', year: 'numeric' });

const lineaServicio = (s) => [formato.fecha(s.fecha, { corta: true }), s.odometro_km != null ? formato.km(s.odometro_km) : null].filter(Boolean).join(' · ');

function dato(titulo, valor) {
  return [h('dt', null, titulo), h('dd', null, valor)];
}

export function abrirServicio(id, previo) {
  const m = nucleo.abrirModal({
    titulo: (previo && previo.titulo) || 'Mantención',
    subtitulo: previo ? lineaServicio(previo) : '',
    tamano: 'chico',
    contenido: cargando(),
  });
  let s = null;
  async function borrar() {
    const ok = await nucleo.confirmar({ titulo: '¿Borrar esta mantención?', mensaje: 'Lo que le toca al auto se vuelve a calcular. Las fotos quedan guardadas.', aceptar: 'Borrar', peligro: true });
    if (!ok) return;
    try {
      await nucleo.api('DELETE', V + '/servicios/' + s.id);
      m.cerrar();
      nucleo.toast('Mantención borrada', { tipo: 'ok' });
      nucleo.emitir('datos:cambiaron', { origen: 'servicios', servicio_id: s.id });
    } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); }
  }
  async function editar() {
    m.cerrar();
    await m.cerrado;
    abrirMantencion({ servicio: s });
  }
  function pintar() {
    m.titulo(s.titulo || 'Mantención');
    m.subtitulo(formato.fecha(s.fecha) + (s.odometro_km != null ? ' · ' + formato.km(s.odometro_km) : ''));
    const trabajos = h('ul', 'a-lista his-trabajos', (s.items || []).map((it) => h('li', null, it.tarea_id
      ? h('button', { class: 'his-trabajo', on: { click: () => nucleo.emitir('tarea:abrir', { tarea_id: it.tarea_id }) } }, icono('llave'), h('span', null, it.nombre))
      : h('span', 'his-trabajo libre', icono('llave'), h('span', null, it.descripcion || it.nombre)))));
    const incluye = (s.incluye || []).length
      ? h('ul', 'a-lista his-trabajos', s.incluye.map((it) => h('li', null,
        h('button', { class: 'his-trabajo', on: { click: () => nucleo.emitir('tarea:abrir', { tarea_id: it.tarea_id }) } }, icono('llave'), h('span', null, it.nombre)))))
      : null;
    const datos = h('dl', 'a-datos',
      s.lugar ? dato('Lugar', s.lugar) : null,
      s.costo != null ? dato('Costo', formato.pesos(s.costo)) : null,
      s.nota ? dato('Nota', s.nota) : null);
    const fotos = s.fotos || [];
    const bloqueFotos = h('div', 'his-fotos',
      h('h2', 'a-sub', 'Fotos'),
      fotos.length
        ? h('ul', 'a-miniaturas', fotos.map((f, i) => h('li', null, h('button', {
          class: 'a-mini', 'aria-label': 'Ver foto ' + (i + 1),
          on: { click: () => nucleo.emitir('fotos:abrir', { servicio_id: s.id, indice: i }) },
        }, h('img', { src: urlApi(f.miniatura_url || f.url), alt: '', loading: 'lazy', width: 120, height: 120 })))))
        : null,
      h('button', { class: 'a-enlace', on: { click: () => nucleo.emitir('fotos:agregar', { servicio_id: s.id }) } }, icono('foto'), 'Agregar foto'));
    m.cuerpo.replaceChildren(...[h('h2', 'a-sub', 'Trabajos'), trabajos, incluye ? h('h2', 'a-sub', 'Con esto también queda hecho') : null, incluye, datos.children.length ? datos : null, bloqueFotos].filter(Boolean));
    m.pie.replaceChildren(
      h('button', { class: 'btn peligro', on: { click: borrar } }, 'Borrar'),
      h('button', { class: 'btn primario', on: { click: editar } }, icono('editar'), 'Editar'));
    m.pie.hidden = false;
  }
  async function cargar() {
    try {
      s = await nucleo.api('GET', V + '/servicios/' + id);
      pintar();
    } catch (e) {
      if (!s) m.cuerpo.replaceChildren(errorCaja(e, cargar));
    }
  }
  const off = nucleo.escuchar('datos:cambiaron', (d) => { if (d && d.origen !== 'servicios') cargar(); });
  m.cerrado.then(off);
  cargar();
  return m;
}

function abrirLectura(l) {
  const fuente = l.fuente === 'telemetria' ? 'Leído por el auto' + (l.dispositivo ? ' (' + l.dispositivo + ')' : '') : 'Anotado a mano';
  return nucleo.abrirModal({
    titulo: formato.km(l.valor),
    subtitulo: formato.fechaHora(l.tomada_en),
    tamano: 'chico',
    contenido: h('dl', 'a-datos', dato('Origen', fuente), l.nota ? dato('Nota', l.nota) : null),
    acciones: [
      { etiqueta: 'Cerrar' },
      {
        etiqueta: 'Borrar', tipo: 'peligro', fn: async (m) => {
          const ok = await nucleo.confirmar({ titulo: '¿Borrar este kilometraje?', mensaje: 'Se borra el registro de ' + formato.km(l.valor) + '.', aceptar: 'Borrar', peligro: true });
          if (!ok) return false;
          await nucleo.api('DELETE', V + '/lecturas/' + l.id);
          nucleo.toast('Kilometraje borrado', { tipo: 'ok' });
          nucleo.emitir('datos:cambiaron', { origen: 'lecturas' });
          return true;
        },
      },
    ],
  });
}

function nombreMes(clave) {
  const [a, mm] = clave.split('-').map(Number);
  const t = fMes.format(new Date(a, mm - 1, 1));
  return t.charAt(0).toUpperCase() + t.slice(1);
}

function resumenAnio(items) {
  const anio = new Date().getFullYear();
  const del = items.filter((x) => x.tipo === 'servicio' && String(x.fecha).startsWith(String(anio)));
  if (!del.length) return 'En ' + anio + ' aún no registras mantenciones.';
  const conCosto = del.filter((x) => x.costo != null);
  const total = conCosto.reduce((a, x) => a + x.costo, 0);
  return 'En ' + anio + ': ' + (del.length === 1 ? '1 mantención' : del.length + ' mantenciones') + (conCosto.length ? ' · ' + formato.pesos(total) : '');
}

function filaItem(x) {
  if (x.tipo === 'servicio') {
    return h('li', 'servicio', h('button', { class: 'a-ficha his-fila', on: { click: () => abrirServicio(x.id, x) } },
      h('span', 'his-ico', icono('llave')),
      h('span', 'a-ficha-txt', h('strong', null, x.titulo || 'Mantención'), h('span', null, lineaServicio(x)))));
  }
  return h('li', 'lectura', h('button', { class: 'a-ficha his-fila lectura', on: { click: () => abrirLectura(x) } },
    h('span', 'a-ficha-txt', h('strong', null, formato.km(x.valor)), h('span', null, 'Kilometraje · ' + formato.fecha(x.fecha || x.tomada_en, { corta: true })))));
}

let ctl = null;
let off = null;

nucleo.registrarPantalla('historial', {
  titulo: 'Historial',
  montar(el, params) {
    estilos();
    let limite = 200;
    const resumen = h('p', 'his-resumen', ' ');
    const lista = h('div', 'his-lista', cargando('Cargando historial…'));
    el.append(h('div', 'a-pant his', h('header', 'his-cab', h('h1', null, 'Historial'), resumen), lista));
    async function cargar() {
      if (ctl) ctl.abort();
      ctl = new AbortController();
      let items;
      try {
        items = await nucleo.api('GET', V + '/historial?limite=' + limite, null, { senal: ctl.signal });
      } catch (e) {
        if (e.codigo === 'cancelado') return;
        lista.replaceChildren(errorCaja(e, cargar));
        return;
      }
      items = items.filter((x) => x.tipo === 'servicio' || x.tipo_lectura === 'odometro');
      resumen.textContent = resumenAnio(items);
      if (!items.length) {
        lista.replaceChildren(h('div', 'a-vacio',
          h('p', null, h('strong', null, 'Aún no hay nada')),
          h('p', null, 'Aquí aparecen las mantenciones y los kilometrajes que anotes.'),
          h('button', { class: 'btn primario', on: { click: () => nucleo.ir('registrar') } }, icono('mas'), 'Registrar')));
        return;
      }
      const porMes = Map.groupBy ? Map.groupBy(items, (x) => String(x.fecha || x.tomada_en).slice(0, 7)) : null;
      const grupos = porMes || items.reduce((mp, x) => { const k = String(x.fecha || x.tomada_en).slice(0, 7); if (!mp.has(k)) mp.set(k, []); mp.get(k).push(x); return mp; }, new Map());
      const nodos = [...grupos].map(([clave, xs], i) => h('section', { class: 'his-mes', 'aria-labelledby': 'his-m' + i },
        h('h2', { id: 'his-m' + i }, nombreMes(clave)),
        h('ol', 'his-linea', xs.map(filaItem))));
      if (items.length >= limite && limite < 1000) {
        nodos.push(h('button', { class: 'btn his-mas', on: { click: () => { limite = 1000; cargar(); } } }, 'Ver más antiguos'));
      }
      lista.replaceChildren(...nodos);
    }
    off = nucleo.escuchar('datos:cambiaron', cargar);
    cargar();
    if (params && params.id) abrirServicio(Number(params.id));
  },
  desmontar() {
    if (ctl) ctl.abort();
    ctl = null;
    if (off) off();
    off = null;
  },
});
