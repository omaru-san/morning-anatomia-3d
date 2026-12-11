import { nucleo } from './nucleo.js';
import { h, icono, formato, VID, cargando, errorCaja, campo, marcarError, entradaKm, soloDigitos, avisarCambio,
  cadaCuanto, plural, enlace } from './vehiculo-comun.js';

const AGRUPACIONES = [
  { id: 'tipo', txt: 'Por tipo' },
  { id: 'intervalo', txt: 'Por cada cuánto' },
  { id: 'sistema', txt: 'Por sistema' },
];
const USOS = [
  { id: 'normal', txt: 'Normal', linea: 'Ciudad y carretera, sin exigencias especiales.', cambia: 'Se usa la pauta normal del fabricante.' },
  { id: 'severo', txt: 'Exigente', linea: 'Tacos a diario, viajes cortos, polvo, cerros o carga.', cambia: 'Aceite, filtros y varias revisiones se adelantan (pauta de uso severo).' },
];
const ORIGEN = { pauta: 'Pauta del fabricante', conservador: 'Lo más exigente entre fuentes', ajuste: 'Tu ajuste', hitos: 'Por hitos' };

const grupos = (por, senal) => nucleo.api('GET', `${VID}/plan/grupos?por=${encodeURIComponent(por)}`, null, { senal });

function pastillaEstado(e) {
  const t = nucleo.formato.estado(e);
  return t ? h('span', 'pastilla ' + e, t) : null;
}

function lineaResumen(r) {
  const partes = [plural(r.tareas, 'tarea', 'tareas')];
  if (r.ajustadas) partes.push(plural(r.ajustadas, 'ajustada', 'ajustadas'));
  return partes.join(' · ');
}

function formUso(v) {
  const nombre = h('input', { type: 'text', class: 'veh-entrada', name: 'nombre', maxlength: 80, required: true, autocomplete: 'off', enterkeyhint: 'done', value: v.nombre || '' });
  const campoNombre = campo({ etiqueta: 'Nombre del auto', control: nombre, id: 'va-nombre' });
  nombre.addEventListener('input', () => marcarError(campoNombre, null));
  const radios = USOS.map((u) => h('label', 'veh-opcion corta',
    h('input', { type: 'radio', name: 'uso', value: u.id, checked: (v.uso || 'normal') === u.id }),
    h('strong', null, u.txt)));
  const linea = h('p', { class: 'veh-campo-ayuda', id: 'va-uso-linea', 'aria-live': 'polite' });
  const pintarLinea = () => {
    const sel = USOS.find((u) => u.id === (form.elements.uso.value || 'normal')) || USOS[0];
    linea.textContent = sel.linea + ' ' + sel.cambia;
  };
  const guardar = h('button', { type: 'submit', class: 'btn primario' }, 'Guardar');
  const form = h('form', { class: 'veh-form veh-bloque', novalidate: true, 'aria-labelledby': 'va-auto' },
    h('h2', { class: 'veh-h2', id: 'va-auto' }, 'Tu auto'),
    campoNombre,
    h('fieldset', { class: 'veh-fs plano', 'aria-describedby': 'va-uso-linea' }, h('legend', null, 'Cómo lo uso'), h('div', 'veh-opciones dos', radios), linea),
    h('div', 'veh-pie-acciones', guardar));
  form.addEventListener('change', pintarLinea);
  pintarLinea();
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const datos = {};
    const n = nombre.value.trim();
    if (!n) { marcarError(campoNombre, 'Ponle un nombre.'); nombre.focus(); return; }
    if (n !== v.nombre) datos.nombre = n;
    const uso = form.elements.uso.value;
    if (uso && uso !== v.uso) datos.uso = uso;
    if (!Object.keys(datos).length) { nucleo.toast('No hay cambios'); return; }
    guardar.disabled = true;
    try {
      await nucleo.api('PATCH', VID, datos);
      nucleo.toast(datos.uso ? 'Guardado: el plan se recalculó' : 'Guardado', { tipo: 'ok' });
      avisarCambio('vehiculo', { seccion: 'ajustes' });
    } catch (err) {
      nucleo.toast(err.message, { tipo: 'error' });
    } finally { guardar.disabled = false; }
  });
  return form;
}

function tarjetaGrupo(g, abrir) {
  return h('li', null, h('button', { class: 'veh-grupo', on: { click: () => abrir(g) } },
    h('span', 'veh-fila-tt', h('strong', null, g.nombre), h('span', 'veh-fila-linea', lineaResumen(g.resumen))),
    pastillaEstado(g.resumen.estado),
    h('span', { class: 'veh-flecha', 'aria-hidden': 'true' })));
}

export async function pintarAjustes(cuerpo, ctx) {
  cuerpo.replaceChildren(cargando());
  let por = ctx.params.por || 'tipo';
  let v;
  try { v = await nucleo.api('GET', VID, null, { senal: ctx.senal }); } catch (e) {
    if (e.codigo === 'cancelado') return;
    cuerpo.replaceChildren(errorCaja(e, () => pintarAjustes(cuerpo, ctx)));
    return;
  }
  if (!ctx.viva()) return;
  const lista = h('div', 'veh-grupos');
  const botones = AGRUPACIONES.map((a) => h('button', { 'aria-pressed': String(a.id === por), on: { click: () => cambiar(a.id) } }, a.txt));
  const seg = h('div', { class: 'seg veh-seg', role: 'group', 'aria-label': 'Agrupar' }, botones);
  async function cargarGrupos() {
    lista.replaceChildren(cargando());
    try {
      const r = await grupos(por, ctx.senal);
      if (!ctx.viva()) return;
      const abrir = (g) => ctx.navegar({ s: 'ajustes', por, g: g.id });
      lista.replaceChildren(h('ul', { class: 'veh-lista veh-lista-grupos', role: 'list' }, (r.grupos || []).map((g) => tarjetaGrupo(g, abrir))));
    } catch (e) {
      if (e.codigo !== 'cancelado') lista.replaceChildren(errorCaja(e, cargarGrupos));
    }
  }
  function cambiar(id) {
    if (id === por) return;
    por = id;
    botones.forEach((b, i) => b.setAttribute('aria-pressed', String(AGRUPACIONES[i].id === por)));
    ctx.navegar({ s: 'ajustes', por }, { reemplazar: true, soloUrl: true });
    cargarGrupos();
  }
  cuerpo.replaceChildren(
    formUso(v),
    h('section', { class: 'veh-bloque', 'aria-labelledby': 'va-plan' },
      h('h2', { class: 'veh-h2', id: 'va-plan' }, 'Cada cuánto se hace cada cosa'),
      h('p', 'veh-suave', 'Viene de la pauta del fabricante. Cámbialo solo si tu mecánico te recomienda otra cosa.'),
      seg, lista));
  await cargarGrupos();
}

function fichaTarea(t) {
  const marca = t.activa === false ? h('span', 'veh-marca', 'Desactivada') : t.ajustado ? h('span', 'veh-marca', 'Ajustada') : null;
  return h('li', null, h('button', { class: 'veh-fila', on: { click: () => abrirCadaCuanto(t.tarea_id) } },
    h('span', 'veh-fila-tt', h('strong', null, t.corto || t.nombre), h('span', 'veh-fila-linea', cadaCuanto(t.intervalo_km, t.intervalo_meses))),
    marca,
    h('span', { class: 'veh-flecha', 'aria-hidden': 'true' })));
}

export async function pintarGrupo(cuerpo, ctx) {
  const por = ctx.params.por || 'tipo';
  cuerpo.replaceChildren(cargando());
  let r;
  try { r = await grupos(por, ctx.senal); } catch (e) {
    if (e.codigo === 'cancelado') return;
    cuerpo.replaceChildren(errorCaja(e, () => pintarGrupo(cuerpo, ctx)));
    return;
  }
  if (!ctx.viva()) return;
  const g = (r.grupos || []).find((x) => x.id === ctx.params.g);
  if (!g) {
    nucleo.toast('Ese grupo cambió: las tareas se movieron según su nuevo intervalo.');
    ctx.navegar({ s: 'ajustes', por }, { reemplazar: true });
    return;
  }
  ctx.titulo(g.nombre);
  const acciones = h('div', 'veh-acciones',
    h('button', { class: 'btn secundario', on: { click: () => abrirAjusteGrupo(g, por) } }, icono('editar'), 'Ajustar todo el grupo'),
    g.resumen.ajustadas ? h('button', { class: 'btn secundario', on: { click: () => volverGrupo(g, por) } }, 'Volver el grupo a la pauta') : null);
  const subs = (g.subgrupos || []).filter((s) => (s.tareas || []).length);
  const tareas = subs.length > 1
    ? subs.map((s) => h('section', { class: 'veh-sub', 'aria-label': s.nombre }, h('h3', 'veh-h3', s.nombre),
      h('ul', { class: 'veh-lista', role: 'list' }, s.tareas.map(fichaTarea))))
    : [h('ul', { class: 'veh-lista', role: 'list' }, (g.tareas || []).map(fichaTarea))];
  cuerpo.replaceChildren(
    h('div', 'veh-grupo-cab',
      g.texto ? h('p', 'texto', g.texto) : null,
      h('p', 'veh-grupo-res', h('span', null, lineaResumen(g.resumen)), pastillaEstado(g.resumen.estado))),
    acciones,
    ...tareas);
}

function stepper({ etiqueta, id, valor, pasos, minimo, sufijo, esKm }) {
  const input = esKm ? entradaKm(valor) : h('input', { type: 'text', inputmode: 'numeric', class: 'veh-entrada', autocomplete: 'off', maxlength: 3, value: valor != null ? String(valor) : '' });
  input.classList.add('veh-num');
  if (!esKm) input.addEventListener('input', () => { const n = soloDigitos(input.value); input.value = n == null ? '' : String(n); });
  const leer = () => soloDigitos(input.value);
  const poner = (n) => {
    input.value = n == null ? '' : esKm ? formato.numero(n) : String(n);
    input.dispatchEvent(new Event('change'));
  };
  const mover = (d) => {
    const actual = leer();
    const base = actual == null ? (d > 0 ? 0 : minimo) : actual;
    poner(Math.max(minimo, base + d));
  };
  const boton = (d) => h('button', { class: 'veh-paso', 'aria-label': `${d > 0 ? 'Sumar' : 'Restar'} ${formato.numero(Math.abs(d))} ${sufijo}`, on: { click: () => mover(d) } },
    (d > 0 ? '+' : '−') + formato.numero(Math.abs(d)));
  const menos = pasos.filter((p) => p < 0).map(boton);
  const mas = pasos.filter((p) => p > 0).map(boton);
  const caja = h('div', 'veh-paso-caja', input, h('span', { class: 'veh-sufijo', 'aria-hidden': 'true' }, sufijo));
  const control = esKm
    ? h('div', 'veh-stepper km', caja, h('div', 'veh-pasos', menos, mas))
    : h('div', 'veh-stepper meses', menos, caja, mas);
  const env = campo({ etiqueta, control, id });
  return { env, input, leer };
}

function bloqueFuentes(det) {
  const items = (det.fuentes || []).map((f) => {
    if (f.tipo === 'copia_local') {
      return h('li', 'veh-fte', h('strong', null, f.titulo || 'Tu copia del manual'), h('p', null, f.dice), enlace(f.url, 'Abrir tu copia', 'veh-enlace'));
    }
    const tags = [f.uso === 'severo' ? 'uso exigente' : 'uso normal'];
    return h('li', 'veh-fte' + (f.coincide ? ' manda' : ''),
      h('div', 'veh-fte-cab', h('strong', null, f.sigla || f.fuente), h('span', 'veh-suave', tags.join(' · ')),
        f.coincide ? h('span', 'pastilla veh-pdoc acento', 'La que manda') : null),
      h('p', null, f.dice),
      f.referencia ? h('p', 'veh-suave', 'Dónde: ' + f.referencia) : null,
      enlace(f.url, 'Ver en la fuente', 'veh-enlace'));
  });
  if (!items.length) return null;
  return h('details', 'veh-mas', h('summary', null, `Qué dice cada fuente (${items.length})`), h('ul', { class: 'veh-ftes', role: 'list' }, items));
}

export function abrirCadaCuanto(tareaId) {
  const m = nucleo.abrirModal({ titulo: 'Cada cuánto', tamano: 'mediano', contenido: cargando() });
  let det = null;
  let km, meses;
  (async () => {
    try { det = await nucleo.api('GET', `${VID}/estado/${encodeURIComponent(tareaId)}`); } catch (e) {
      m.cuerpo.replaceChildren(errorCaja(e));
      return;
    }
    const plan = det.plan || det;
    m.titulo(plan.corto || plan.nombre || 'Cada cuánto');
    if (plan.corto && plan.nombre && plan.corto !== plan.nombre) m.subtitulo(plan.nombre);
    km = stepper({ etiqueta: 'Kilómetros', id: 'vcc-km', valor: plan.intervalo_km, pasos: [-1000, -500, 500, 1000], minimo: 500, sufijo: 'km', esKm: true });
    meses = stepper({ etiqueta: 'Meses', id: 'vcc-meses', valor: plan.intervalo_meses, pasos: [-1, 1], minimo: 1, sufijo: 'meses' });
    const vigente = h('p', { class: 'veh-vigente', 'aria-live': 'polite' }, cadaCuanto(plan.intervalo_km, plan.intervalo_meses));
    const refrescarVigente = () => { vigente.textContent = cadaCuanto(km.leer(), meses.leer()); };
    for (const s of [km, meses]) {
      s.input.addEventListener('input', () => { marcarError(s.env, null); refrescarVigente(); });
      s.input.addEventListener('change', () => { marcarError(s.env, null); refrescarVigente(); });
    }
    const origen = (det.por_que && det.por_que.origen) || plan.origen_intervalo;
    const form = h('form', { class: 'veh-form', novalidate: true },
      vigente,
      h('div', 'veh-steppers', km.env, meses.env),
      h('p', 'veh-campo-ayuda', 'Lo que llegue primero.'));
    form.addEventListener('submit', (e) => { e.preventDefault(); m.pie.querySelector('.btn.primario').click(); });
    m.cuerpo.replaceChildren(form,
      h('h3', 'veh-h3', 'De dónde sale'),
      h('p', 'veh-origen', origen && ORIGEN[origen] ? h('span', 'pastilla veh-pdoc ' + (origen === 'ajuste' ? 'acento' : 'neutra'), ORIGEN[origen]) : null),
      det.por_que && det.por_que.texto ? h('p', 'texto', det.por_que.texto) : null,
      bloqueFuentes(det));
    const acciones = [];
    if (plan.ajustado) acciones.push(h('button', { class: 'btn secundario', on: { click: (e) => volverTarea(plan, e.currentTarget) } }, 'Volver a la pauta'));
    acciones.push(h('button', { class: 'btn primario', on: { click: (e) => guardar(plan, e.currentTarget) } }, 'Guardar'));
    m.pie.replaceChildren(...acciones);
    m.pie.hidden = false;
  })();

  async function guardar(plan, boton) {
    const k = km.leer();
    const me = meses.leer();
    if (k == null && me == null) { marcarError(km.env, 'Pon los km, los meses o ambos.'); km.input.focus(); return; }
    if (k != null && k < 500) { marcarError(km.env, 'Mínimo 500 km.'); km.input.focus(); return; }
    if (me != null && (me < 1 || me > 240)) { marcarError(meses.env, 'Entre 1 y 240 meses.'); meses.input.focus(); return; }
    if (k === (plan.intervalo_km ?? null) && me === (plan.intervalo_meses ?? null)) { m.cerrar(); return; }
    const cuerpo = {};
    if (k != null) cuerpo.intervalo_km = k;
    if (me != null) cuerpo.intervalo_meses = me;
    boton.disabled = true;
    try {
      const r = await nucleo.api('PUT', `${VID}/plan/${encodeURIComponent(plan.tarea_id)}`, cuerpo);
      nucleo.toast('Guardado: ' + cadaCuanto(r.intervalo_km, r.intervalo_meses).toLowerCase(), { tipo: 'ok' });
      avisarCambio('plan', { tarea_id: plan.tarea_id });
      m.cerrar(true);
    } catch (e) {
      boton.disabled = false;
      nucleo.toast(e.message, { tipo: 'error' });
    }
  }

  async function volverTarea(plan, boton) {
    boton.disabled = true;
    try {
      await nucleo.api('DELETE', `${VID}/plan/${encodeURIComponent(plan.tarea_id)}`);
      nucleo.toast('Volvió a la pauta', { tipo: 'ok' });
      avisarCambio('plan', { tarea_id: plan.tarea_id });
      m.cerrar(true);
    } catch (e) {
      boton.disabled = false;
      nucleo.toast(e.message, { tipo: 'error' });
    }
  }
  return m;
}

const FACTORES = {
  mas: [{ f: 0.75, txt: 'Un 25 % antes' }, { f: 0.5, txt: 'A la mitad' }],
  menos: [{ f: 1.25, txt: 'Un 25 % después' }, { f: 1.5, txt: 'Un 50 % después' }],
};

function abrirAjusteGrupo(g, por) {
  let modo = 'mas';
  const modos = [{ id: 'mas', txt: 'Más seguido' }, { id: 'menos', txt: 'Menos seguido' }, { id: 'fijar', txt: 'Fijar' }];
  const segBotones = modos.map((x) => h('button', { 'aria-pressed': String(x.id === modo), on: { click: () => cambiarModo(x.id) } }, x.txt));
  const seg = h('div', { class: 'seg', role: 'group', 'aria-label': 'Cómo ajustar' }, segBotones);
  const zonaFactor = h('fieldset', 'veh-fs plano');
  const km = stepper({ etiqueta: 'Kilómetros', id: 'vag-km', valor: null, pasos: [-1000, -500, 500, 1000], minimo: 500, sufijo: 'km', esKm: true });
  const meses = stepper({ etiqueta: 'Meses', id: 'vag-meses', valor: null, pasos: [-1, 1], minimo: 1, sufijo: 'meses' });
  const zonaFijar = h('div', 'veh-steppers', km.env, meses.env,
    h('p', 'veh-campo-ayuda', 'Todas las tareas del grupo quedan con este intervalo. Lo que dejes vacío queda como estaba.'));
  const ayudaFactor = h('p', 'veh-campo-ayuda', 'Se calcula desde la pauta: los km se redondean a 500 y los meses a enteros. Las tareas sin pauta fija no cambian.');
  function pintarFactor() {
    zonaFactor.replaceChildren(h('legend', null, modo === 'mas' ? 'Cuánto antes' : 'Cuánto después'),
      h('div', 'veh-opciones', FACTORES[modo].map((x, i) => h('label', 'veh-opcion',
        h('input', { type: 'radio', name: 'vag-factor', value: String(x.f), checked: i === 0 }),
        h('span', null, h('strong', null, x.txt))))), ayudaFactor);
  }
  function cambiarModo(id) {
    modo = id;
    segBotones.forEach((b, i) => b.setAttribute('aria-pressed', String(modos[i].id === modo)));
    zonaFactor.hidden = modo === 'fijar';
    zonaFijar.hidden = modo !== 'fijar';
    if (modo !== 'fijar') pintarFactor();
  }
  zonaFijar.hidden = true;
  pintarFactor();
  const form = h('form', { class: 'veh-form', novalidate: true }, seg, zonaFactor, zonaFijar);
  form.addEventListener('submit', (e) => e.preventDefault());
  const m = nucleo.abrirModal({
    titulo: 'Ajustar todo el grupo',
    subtitulo: g.nombre,
    tamano: 'mediano',
    contenido: form,
    acciones: [{ etiqueta: 'Cancelar' }, { etiqueta: 'Aplicar', tipo: 'primaria', fn: () => aplicar() }],
  });

  async function aplicar() {
    let cuerpo;
    let n;
    if (modo === 'fijar') {
      const k = km.leer();
      const me = meses.leer();
      if (k == null && me == null) { marcarError(km.env, 'Pon los km, los meses o ambos.'); km.input.focus(); return false; }
      if (k != null && k < 500) { marcarError(km.env, 'Mínimo 500 km.'); km.input.focus(); return false; }
      cuerpo = {};
      if (k != null) cuerpo.intervalo_km = k;
      if (me != null) cuerpo.intervalo_meses = me;
      n = g.resumen.tareas;
    } else {
      const sel = form.querySelector('input[name="vag-factor"]:checked');
      cuerpo = { factor: Number(sel ? sel.value : FACTORES[modo][0].f) };
      n = (g.tareas || []).filter((t) => t.intervalo_km || t.intervalo_meses).length || g.resumen.tareas;
    }
    const ok = await nucleo.confirmar({
      titulo: `¿Cambiar ${plural(n, 'tarea', 'tareas')}?`,
      mensaje: `Cambia ${n === 1 ? 'la tarea' : `las ${n} tareas`} de «${g.nombre}». Puedes volver a la pauta cuando quieras.`,
      aceptar: 'Cambiar',
    });
    if (!ok) return false;
    const r = await nucleo.api('PUT', `${VID}/plan/grupos/${encodeURIComponent(por)}/${encodeURIComponent(g.id)}`, cuerpo);
    const c = (r.cambiadas || []).length;
    const om = (r.omitidas || []).length;
    nucleo.toast(plural(c, 'tarea ajustada', 'tareas ajustadas') + (om ? ` · ${om} sin pauta fija quedaron igual` : ''), { tipo: 'ok' });
    avisarCambio('plan', { grupo: g.id, por });
    return true;
  }
}

async function volverGrupo(g, por) {
  const n = g.resumen.ajustadas;
  const ok = await nucleo.confirmar({
    titulo: '¿Volver el grupo a la pauta?',
    mensaje: `${n === 1 ? 'Vuelve 1 tarea ajustada' : `Vuelven ${n} tareas ajustadas`} de «${g.nombre}» a lo que dice el fabricante.`,
    aceptar: 'Volver a la pauta',
  });
  if (!ok) return;
  try {
    const r = await nucleo.api('DELETE', `${VID}/plan/grupos/${encodeURIComponent(por)}/${encodeURIComponent(g.id)}`);
    nucleo.toast(plural((r.cambiadas || []).length, 'tarea volvió', 'tareas volvieron') + ' a la pauta', { tipo: 'ok' });
    avisarCambio('plan', { grupo: g.id, por });
  } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); }
}
