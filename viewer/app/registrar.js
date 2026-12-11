import { nucleo } from './nucleo.js';

const { h, icono, formato } = nucleo;
const V = '/vehiculos/1';
const LADO = 2400;
const GRANDE = 1.5 * 1024 * 1024;
let nId = 0;

export function estilos() {
  if (document.querySelector('link[data-a-estilos]')) return;
  document.head.append(h('link', { rel: 'stylesheet', href: new URL('./inicio.css', import.meta.url).href, 'data-a-estilos': '' }));
}
estilos();

export const digitos = (v) => {
  const d = String(v ?? '').replace(/\D/g, '').slice(0, 9);
  return d ? Number(d) : null;
};
export const urlApi = (u) => (u && u.startsWith('/') ? new URL(u.slice(1), document.baseURI).href : u);
const normal = (t) => String(t ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export function nombres(lista) {
  const c = new Map();
  for (const t of lista) c.set(t.corto, (c.get(t.corto) || 0) + 1);
  return (t) => (!t.corto || c.get(t.corto) > 1 ? t.nombre : t.corto);
}

export function fichaTarea(t, nombre, ...extra) {
  return h('button', { class: 'a-ficha', 'data-estado': t.estado, on: { click: () => nucleo.emitir('tarea:abrir', { tarea_id: t.tarea_id }) } },
    h('span', { class: 'a-punto', 'aria-hidden': 'true' }),
    h('span', 'a-ficha-txt',
      h('strong', null, nombre),
      h('span', null, formato.estado(t.estado) ? h('span', 'sr', formato.estado(t.estado) + '. ') : null, t.texto || '')),
    extra);
}

export function cargando(texto = 'Cargando…') {
  return h('div', { class: 'a-cargando', role: 'status' }, h('span', 'a-esq'), h('span', 'a-esq'), h('span', 'sr', texto));
}

export function errorCaja(e, reintentar) {
  return h('div', { class: 'a-vacio', role: 'alert' },
    h('p', null, (e && e.message) || 'Algo salió mal.'),
    reintentar ? h('button', { class: 'btn', on: { click: reintentar } }, 'Reintentar') : null);
}

export function campo(etiqueta, control, o = {}) {
  const input = o.input || control;
  const id = 'a-c' + (++nId);
  input.id = id;
  const partes = [h('label', { for: id }, etiqueta), control];
  if (o.ayuda !== undefined) {
    const a = h('p', { class: 'a-ayuda', id: id + '-a' }, o.ayuda);
    input.setAttribute('aria-describedby', id + '-a');
    partes.push(a);
  }
  return h('div', 'a-campo', partes);
}

export function entradaNumero(valor, unidad, prefijo) {
  const input = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', enterkeyhint: 'done', value: valor != null ? formato.numero(valor) : '' });
  input.addEventListener('input', () => {
    const n = digitos(input.value);
    input.value = n == null ? '' : formato.numero(n);
    input.removeAttribute('aria-invalid');
  });
  const caja = h('div', prefijo ? 'a-prefijo' : 'a-sufijo', input, h('span', { 'aria-hidden': 'true' }, unidad));
  return { input, caja };
}

function alertaRetrocede(mensaje, forzar, corregir) {
  return h('div', { class: 'a-alerta', role: 'alert' },
    h('p', null, mensaje),
    h('div', 'a-botones',
      h('button', { class: 'btn', on: { click: corregir } }, 'Corregir'),
      h('button', { class: 'btn primario', on: { click: forzar } }, 'Guardar igual')));
}

function ponerPie(m, ...nodos) {
  m.pie.replaceChildren(...nodos.filter(Boolean));
  m.pie.hidden = false;
}

async function cambiar(m, fn) {
  m.cerrar();
  await m.cerrado;
  fn();
}

export async function guardarKm(valor, forzar) {
  const cuerpo = { tipo: 'odometro', valor };
  if (forzar) cuerpo.forzar = true;
  const r = await nucleo.api('POST', V + '/lecturas', cuerpo);
  nucleo.toast('Kilometraje guardado: ' + formato.km(valor), { tipo: 'ok' });
  nucleo.emitir('datos:cambiaron', { origen: 'lecturas' });
  return r;
}

export function formKm({ boton, alGuardar }) {
  const fid = 'a-f' + (++nId);
  const { input, caja } = entradaNumero(null, 'km');
  input.required = true;
  const nodo = campo('¿Cuántos km marca el tablero?', caja, { input, ayuda: 'Mira el cuentakilómetros del tablero.' });
  const ayuda = nodo.querySelector('.a-ayuda');
  const alerta = h('div', 'a-zona-alerta');
  const form = h('form', { id: fid, class: 'a-form', novalidate: true }, nodo, alerta);
  const guardar = boton || h('button', { type: 'submit', class: 'btn primario' }, 'Guardar');
  guardar.setAttribute('form', fid);
  async function enviar(forzar) {
    alerta.replaceChildren();
    const valor = digitos(input.value);
    if (valor == null) {
      input.setAttribute('aria-invalid', 'true');
      alerta.append(h('p', { class: 'a-error', role: 'alert' }, 'Escribe el kilometraje.'));
      input.focus();
      return;
    }
    guardar.disabled = true;
    try {
      await guardarKm(valor, forzar);
      if (alGuardar) alGuardar(valor);
    } catch (e) {
      if (e.codigo === 'odometro_retrocede') {
        alerta.append(alertaRetrocede(e.message, () => enviar(true), () => { alerta.replaceChildren(); input.focus(); input.select(); }));
      } else alerta.append(h('p', { class: 'a-error', role: 'alert' }, e.message));
    } finally { guardar.disabled = false; }
  }
  form.addEventListener('submit', (e) => { e.preventDefault(); enviar(false); });
  return { form, input, ayuda, guardar };
}

export function abrirKm() {
  let m = null;
  const f = formKm({ alGuardar: () => m && m.cerrar() });
  m = nucleo.abrirModal({ titulo: 'Kilometraje', tamano: 'chico', contenido: f.form });
  ponerPie(m, f.guardar);
  nucleo.api('GET', V + '/resumen').then((r) => {
    if (r && r.odometro) f.ayuda.textContent = 'La última vez anotaste ' + formato.km(r.odometro.km) + ' (' + formato.relativa(r.odometro.tomada_en) + ').';
  }).catch(() => {});
  requestAnimationFrame(() => f.input.focus());
  return m;
}

function opcion(ico, titulo, texto, fn) {
  return h('button', { class: 'reg-opcion', on: { click: fn } },
    h('span', 'reg-opcion-ico', icono(ico)),
    h('span', 'reg-opcion-txt', h('strong', null, titulo), h('span', null, texto)));
}

export function abrirOpciones() {
  const ancla = document.querySelector('#nav-principal .nav-central');
  const m = nucleo.abrirHoja({
    titulo: 'Registrar',
    tamano: 'chico',
    ancla,
    contenido: h('div', 'reg-opciones',
      opcion('auto', 'Kilometraje', 'Lo que marca el tablero hoy', () => cambiar(m, abrirKm)),
      opcion('llave', 'Mantención hecha', 'Lo que le hicieron o le hiciste al auto', () => cambiar(m, () => abrirMantencion()))),
  });
  return m;
}

async function reducir(archivo) {
  const nombre = (archivo.name || 'foto').replace(/\.[^.]+$/, '') + '.jpg';
  let bmp;
  try { bmp = await createImageBitmap(archivo, { imageOrientation: 'from-image' }); } catch { return archivo; }
  const mayor = Math.max(bmp.width, bmp.height);
  if (mayor <= LADO && archivo.size <= GRANDE) { bmp.close(); return archivo; }
  const f = Math.min(1, LADO / mayor);
  const w = Math.round(bmp.width * f);
  const al = Math.round(bmp.height * f);
  let blob = null;
  if (typeof OffscreenCanvas === 'function') {
    const c = new OffscreenCanvas(w, al);
    c.getContext('2d').drawImage(bmp, 0, 0, w, al);
    blob = await c.convertToBlob({ type: 'image/jpeg', quality: 0.86 });
  } else {
    const c = document.createElement('canvas');
    c.width = w; c.height = al;
    c.getContext('2d').drawImage(bmp, 0, 0, w, al);
    blob = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.86));
  }
  bmp.close();
  if (!blob || blob.size >= archivo.size) return archivo;
  return new File([blob], nombre, { type: 'image/jpeg' });
}

export async function subirFotos(archivos, campos, alProgreso) {
  let fallaron = 0;
  for (const [i, a] of archivos.entries()) {
    alProgreso(i / archivos.length, i, archivos.length);
    try {
      const archivo = await reducir(a);
      await nucleo.subir(V + '/fotos', { archivo, ...campos }, { alProgreso: (p) => alProgreso((i + p) / archivos.length, i, archivos.length) });
    } catch { fallaron++; }
  }
  alProgreso(1, archivos.length, archivos.length);
  return fallaron;
}

export async function abrirMantencion(o = {}) {
  const servicio = o.servicio || null;
  const elegidas = new Set(o.tarea_ids || []);
  const libres = [];
  const fotos = [];
  if (servicio) {
    for (const it of servicio.items || []) {
      if (it.tarea_id) elegidas.add(it.tarea_id);
      else libres.push(it.descripcion || it.nombre);
    }
  }
  const m = nucleo.abrirModal({
    titulo: servicio ? 'Editar mantención' : 'Mantención hecha',
    subtitulo: 'Paso 1 de 2: qué se hizo',
    tamano: 'mediano',
    clase: 'reg-dlg',
    contenido: cargando('Cargando trabajos…'),
  });
  let grupos, resumen, pieza;
  try {
    [grupos, resumen, pieza] = await Promise.all([
      nucleo.api('GET', V + '/plan/grupos?por=tipo'),
      servicio ? null : nucleo.api('GET', V + '/resumen').catch(() => null),
      o.pieza_id ? nucleo.api('GET', V + '/piezas/' + encodeURIComponent(o.pieza_id)).catch(() => null) : null,
    ]);
  } catch (e) {
    m.cuerpo.replaceChildren(errorCaja(e, () => cambiar(m, () => abrirMantencion(o))));
    return m;
  }
  const todas = new Map();
  for (const g of grupos.grupos || []) for (const t of g.tareas || []) if (!todas.has(t.tarea_id)) todas.set(t.tarea_id, t);
  const nombre = nombres([...todas.values()]);
  const dePieza = ((pieza && pieza.tareas) || []).filter((t) => todas.has(t.tarea_id)).map((t) => t.tarea_id);
  if (dePieza.length === 1 && !elegidas.size) elegidas.add(dePieza[0]);

  const casillas = new Map();
  const bloques = [];
  const estadoTxt = h('span', { class: 'reg-estado', 'aria-live': 'polite' });
  const siguiente = h('button', { class: 'btn primario', on: { click: () => irPaso2() } }, 'Siguiente');

  function contar() {
    const n = elegidas.size + libres.length;
    estadoTxt.textContent = n ? (n === 1 ? '1 trabajo elegido' : n + ' trabajos elegidos') : 'Elige al menos uno';
    for (const b of bloques) {
      const k = b.ids.filter((id) => elegidas.has(id)).length;
      b.cuenta.textContent = k ? String(k) : '';
    }
  }
  function fila(t, extra) {
    const c = h('input', { type: 'checkbox', name: 'tarea', value: t.tarea_id, checked: elegidas.has(t.tarea_id) });
    if (!casillas.has(t.tarea_id)) casillas.set(t.tarea_id, []);
    casillas.get(t.tarea_id).push(c);
    c.addEventListener('change', () => {
      if (c.checked) elegidas.add(t.tarea_id); else elegidas.delete(t.tarea_id);
      for (const x of casillas.get(t.tarea_id)) x.checked = c.checked;
      contar();
    });
    const l = h('label', 'reg-fila', c, h('span', 'reg-fila-txt', nombre(t)),
      t.estado === 'vencida' || t.estado === 'pronto' ? h('span', 'pastilla ' + t.estado, formato.estado(t.estado)) : null);
    l.dataset.q = normal(t.corto + ' ' + t.nombre + ' ' + extra);
    return l;
  }
  function bloque(titulo, lista, abierto) {
    const cuenta = h('span', 'reg-cuenta');
    const filas = lista.map((t) => fila(t, titulo));
    const d = h('details', { class: 'reg-grupo', open: abierto || lista.some((t) => elegidas.has(t.tarea_id)) },
      h('summary', null, h('span', 'reg-grupo-nom', titulo), cuenta),
      h('div', 'reg-filas', filas));
    const b = { el: d, ids: lista.map((t) => t.tarea_id), cuenta, filas };
    bloques.push(b);
    return d;
  }
  const nodosBloques = [];
  if (dePieza.length) nodosBloques.push(bloque(pieza.nombre || 'Esta pieza', dePieza.map((id) => todas.get(id)), true));
  for (const g of grupos.grupos || []) nodosBloques.push(bloque(g.nombre, g.tareas || [], false));

  const buscador = h('input', {
    type: 'search', name: 'buscar', placeholder: 'Buscar: aceite, frenos, ampolleta…', 'aria-label': 'Buscar trabajo',
    autocomplete: 'off', autocorrect: 'off', autocapitalize: 'none', spellcheck: 'false', enterkeyhint: 'search',
  });
  const sinResultados = h('p', { class: 'a-ayuda', hidden: true }, 'No encontré ese trabajo. Agrégalo abajo como trabajo libre.');
  buscador.addEventListener('input', () => {
    const q = normal(buscador.value.trim());
    let alguno = false;
    for (const b of bloques) {
      let n = 0;
      for (const f of b.filas) { const ve = !q || f.dataset.q.includes(q); f.hidden = !ve; if (ve) n++; }
      b.el.hidden = n === 0;
      b.el.open = q ? n > 0 : b.ids.some((id) => elegidas.has(id)) || b === bloques[0] && dePieza.length > 0;
      alguno ||= n > 0;
    }
    sinResultados.hidden = alguno;
  });
  buscador.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.isComposing) e.preventDefault(); });

  const listaLibres = h('ul', 'reg-chips');
  const entradaLibre = h('input', { type: 'text', name: 'libre', placeholder: 'Ej.: cambio de plumillas', enterkeyhint: 'done', autocomplete: 'off', maxlength: '200' });
  function pintarLibres() {
    listaLibres.replaceChildren(...libres.map((texto, i) => h('li', 'reg-chip', h('span', null, texto),
      h('button', { class: 'reg-chip-x', 'aria-label': 'Quitar ' + texto, on: { click: () => { libres.splice(i, 1); pintarLibres(); contar(); } } }, icono('cerrar')))));
  }
  function agregarLibre() {
    const t = entradaLibre.value.trim();
    if (!t) { entradaLibre.focus(); return; }
    libres.push(t);
    entradaLibre.value = '';
    pintarLibres();
    contar();
  }
  entradaLibre.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); agregarLibre(); } });
  const bloqueLibre = h('div', 'reg-libre',
    campo('Trabajo libre', h('div', 'reg-libre-fila', entradaLibre, h('button', { class: 'btn', on: { click: agregarLibre } }, 'Agregar')),
      { input: entradaLibre, ayuda: 'Para algo que no está en la lista.' }),
    listaLibres);
  pintarLibres();

  const paso1 = h('div', 'reg-paso', h('search', 'reg-buscar', buscador), sinResultados, nodosBloques, bloqueLibre);

  const fid = 'a-f' + (++nId);
  const hoy = formato.hoyISO();
  const fechaInput = h('input', { type: 'date', name: 'fecha', value: servicio ? servicio.fecha : hoy, max: hoy, required: true });
  const kmBase = servicio ? servicio.odometro_km : resumen && resumen.odometro ? resumen.odometro.km : null;
  const km = entradaNumero(kmBase, 'km');
  const lugarInput = h('input', { type: 'text', name: 'lugar', autocomplete: 'off', enterkeyhint: 'next', maxlength: '120', value: (servicio && servicio.lugar) || '' });
  const costo = entradaNumero(servicio ? servicio.costo : null, '$', true);
  const notaInput = h('textarea', { name: 'nota', rows: 2 });
  notaInput.value = (servicio && servicio.nota) || '';
  const miniaturas = h('ul', 'a-miniaturas');
  function pintarFotos() {
    miniaturas.replaceChildren(...fotos.map((f, i) => h('li', null,
      h('img', { src: f.url, alt: 'Foto ' + (i + 1) }),
      h('button', { class: 'a-quitar', 'aria-label': 'Quitar foto ' + (i + 1), on: { click: () => { URL.revokeObjectURL(f.url); fotos.splice(i, 1); pintarFotos(); } } }, icono('cerrar')))));
  }
  function elegirFotos(camara) {
    const inp = h('input', { type: 'file', accept: 'image/*', multiple: !camara, capture: camara ? 'environment' : null, hidden: true });
    inp.addEventListener('change', () => {
      for (const a of inp.files) fotos.push({ archivo: a, url: URL.createObjectURL(a) });
      pintarFotos();
      inp.remove();
    });
    inp.addEventListener('cancel', () => inp.remove());
    m.el.append(inp);
    inp.click();
  }
  const bloqueFotos = h('div', 'a-campo',
    h('span', 'a-etq', 'Fotos (opcional)'),
    h('div', 'a-botones',
      h('button', { class: 'btn', on: { click: () => elegirFotos(true) } }, icono('foto'), 'Tomar foto'),
      h('button', { class: 'btn', on: { click: () => elegirFotos(false) } }, 'Galería')),
    miniaturas);
  const alerta = h('div', 'a-zona-alerta');
  const progreso = h('progress', { max: 1, value: 0, hidden: true, 'aria-label': 'Subiendo fotos' });
  const progresoTxt = h('p', { class: 'a-ayuda', hidden: true, 'aria-live': 'polite' });
  const elegidosTxt = h('p', 'reg-elegidos');
  const form = h('form', { id: fid, class: 'a-form reg-paso', novalidate: true },
    elegidosTxt,
    h('div', 'a-dos',
      campo('Fecha', fechaInput),
      campo('Kilometraje', km.caja, { input: km.input })),
    campo('Lugar (opcional)', lugarInput, { ayuda: 'Taller, lubricentro o «en casa».' }),
    campo('Costo (opcional)', costo.caja, { input: costo.input }),
    campo('Nota (opcional)', notaInput),
    bloqueFotos, alerta, progresoTxt, progreso);
  const guardar = h('button', { type: 'submit', form: fid, class: 'btn primario' }, servicio ? 'Guardar cambios' : 'Guardar mantención');
  const atras = h('button', { class: 'btn', on: { click: () => irPaso1() } }, 'Atrás');

  function irPaso1() {
    m.subtitulo('Paso 1 de 2: qué se hizo');
    m.cuerpo.replaceChildren(paso1);
    ponerPie(m, estadoTxt, siguiente);
    contar();
  }
  function irPaso2() {
    if (!elegidas.size && !libres.length) {
      estadoTxt.textContent = 'Elige al menos un trabajo';
      const primero = paso1.querySelector('.reg-grupo:not([hidden]) summary');
      if (primero) primero.focus();
      return;
    }
    const lista = [...elegidas].map((id) => (todas.has(id) ? nombre(todas.get(id)) : id)).concat(libres);
    elegidosTxt.replaceChildren(h('span', 'a-etq', lista.length === 1 ? 'Trabajo' : lista.length + ' trabajos'), h('span', null, lista.join(', ')));
    m.subtitulo('Paso 2 de 2: cuándo y dónde');
    m.cuerpo.replaceChildren(form);
    m.cuerpo.scrollTop = 0;
    ponerPie(m, atras, guardar);
    if (matchMedia('(pointer: fine)').matches) fechaInput.focus({ preventScroll: true });
  }

  async function enviar(forzar) {
    alerta.replaceChildren();
    const fecha = fechaInput.value;
    if (!fecha) {
      fechaInput.setAttribute('aria-invalid', 'true');
      alerta.append(h('p', { class: 'a-error', role: 'alert' }, 'Elige la fecha.'));
      fechaInput.focus();
      return;
    }
    fechaInput.removeAttribute('aria-invalid');
    const items = [...[...elegidas].map((tarea_id) => ({ tarea_id })), ...libres.map((descripcion) => ({ descripcion }))];
    const datos = { fecha, items };
    const odo = digitos(km.input.value);
    const plata = digitos(costo.input.value);
    const lugar = lugarInput.value.trim();
    const nota = notaInput.value.trim();
    if (servicio) {
      datos.odometro_km = odo;
      datos.costo = plata;
      datos.lugar = lugar;
      datos.nota = nota;
    } else {
      if (odo != null) datos.odometro_km = odo;
      if (plata != null) datos.costo = plata;
      if (lugar) datos.lugar = lugar;
      if (nota) datos.nota = nota;
    }
    if (forzar) datos.forzar = true;
    guardar.disabled = true;
    atras.disabled = true;
    let s;
    try {
      s = servicio
        ? await nucleo.api('PATCH', V + '/servicios/' + servicio.id, datos)
        : await nucleo.api('POST', V + '/servicios', datos);
    } catch (e) {
      guardar.disabled = false;
      atras.disabled = false;
      if (e.codigo === 'odometro_retrocede') {
        alerta.append(alertaRetrocede(e.message, () => enviar(true), () => { alerta.replaceChildren(); km.input.focus(); km.input.select(); }));
      } else alerta.append(h('p', { class: 'a-error', role: 'alert' }, e.message));
      alerta.scrollIntoView({ block: 'nearest' });
      return;
    }
    let fallaron = 0;
    if (fotos.length) {
      progreso.hidden = false;
      progresoTxt.hidden = false;
      const campos = { servicio_id: s.id };
      if (o.pieza_id) campos.pieza_id = o.pieza_id;
      fallaron = await subirFotos(fotos.map((f) => f.archivo), campos, (p, i, n) => {
        progreso.value = p;
        progresoTxt.textContent = n > 1 ? 'Subiendo foto ' + Math.min(i + 1, n) + ' de ' + n + '…' : 'Subiendo foto…';
      });
    }
    for (const f of fotos) URL.revokeObjectURL(f.url);
    m.cerrar(s);
    const txt = servicio ? 'Cambios guardados' : 'Mantención guardada';
    if (fallaron) nucleo.toast(txt + ', pero ' + (fallaron === 1 ? 'una foto no se pudo subir' : fallaron + ' fotos no se pudieron subir'), { tipo: 'error' });
    else nucleo.toast(txt, { tipo: 'ok' });
    nucleo.emitir('datos:cambiaron', { origen: 'servicios', servicio_id: s.id });
  }
  form.addEventListener('submit', (e) => { e.preventDefault(); enviar(false); });

  irPaso1();
  if (servicio && (elegidas.size || libres.length) && o.paso !== 1) irPaso2();
  else if (elegidas.size) {
    const c = (casillas.get([...elegidas][0]) || [])[0];
    if (c) requestAnimationFrame(() => c.closest('label').scrollIntoView({ block: 'center' }));
  }
  return m;
}

function abrirSegun(d = {}) {
  if (!nucleo.servidor.disponible) { nucleo.toast('Disponible al conectar con el servidor.'); return; }
  if (d.tipo === 'km') return abrirKm();
  if (d.tipo === 'mantencion') return abrirMantencion({ tarea_ids: d.tarea_ids, pieza_id: d.pieza_id });
  return abrirOpciones();
}

nucleo.escuchar('registrar:abrir', abrirSegun);
nucleo.registrarAccionCentral(() => abrirOpciones());
