import { nucleo } from './nucleo.js';
import { h, icono, formato, VID, cargando, errorCaja, campo, marcarError, entradaKm, soloDigitos, avisarCambio } from './vehiculo-comun.js';

const GRUPOS = [
  { id: 'ident', titulo: 'Identificación', campos: [
    { k: 'patente', e: 'Patente', max: 20, mayus: true },
    { k: 'vin', e: 'VIN (número de chasis)', max: 40, mayus: true },
    { k: 'numero_motor', e: 'N.º de motor', max: 40, mayus: true },
  ] },
  { id: 'auto', titulo: 'El auto', campos: [
    { k: 'marca', e: 'Marca', max: 60 },
    { k: 'modelo', e: 'Modelo', max: 80 },
    { k: 'version', e: 'Versión', max: 80 },
    { k: 'anio', e: 'Año', tipo: 'anio' },
    { k: 'tipo_vehiculo', e: 'Tipo', max: 40, lista: ['Automóvil', 'Station wagon', 'Camioneta', 'SUV', 'Furgón'] },
    { k: 'color', e: 'Color', max: 40 },
    { k: 'combustible', e: 'Combustible', max: 40, lista: ['Bencina', 'Diésel', 'Híbrido', 'Eléctrico', 'Gas (GLP)'] },
  ] },
  { id: 'compra', titulo: 'Compra', campos: [
    { k: 'fecha_compra', e: 'Fecha de compra', tipo: 'fecha' },
    { k: 'km_compra', e: 'Kilometraje al comprarlo', tipo: 'km' },
  ] },
  { id: 'notas', titulo: 'Notas', campos: [{ k: 'notas', e: 'Notas', tipo: 'area' }] },
];

function valorLegible(c, v) {
  if (v == null || v === '') return null;
  if (c.tipo === 'fecha') return formato.fecha(v);
  if (c.tipo === 'km') return formato.km(v);
  return String(v);
}

function fichaDe(v) {
  const f = { ...(v.ficha || {}) };
  if (f.anio == null && v.anio != null) f.anio = v.anio;
  return f;
}

export async function pintarDatos(cuerpo, ctx) {
  cuerpo.replaceChildren(cargando());
  let v;
  try { v = await nucleo.api('GET', VID, null, { senal: ctx.senal }); } catch (e) {
    if (e.codigo === 'cancelado') return;
    cuerpo.replaceChildren(errorCaja(e, () => pintarDatos(cuerpo, ctx)));
    return;
  }
  if (!ctx.viva()) return;
  const f = fichaDe(v);
  const editar = h('button', { class: 'btn primario veh-ancho', on: { click: () => abrirEdicion(v, ctx) } }, icono('editar'), 'Editar datos');
  const bloques = [];
  for (const g of GRUPOS) {
    const filas = g.campos.map((c) => [c, valorLegible(c, f[c.k])]).filter(([, t]) => t);
    if (!filas.length) continue;
    bloques.push(h('section', { class: 'veh-bloque', 'aria-labelledby': 'vd-' + g.id },
      h('h2', { class: 'veh-h2', id: 'vd-' + g.id }, g.titulo),
      h('dl', 'veh-dl', filas.map(([c, t]) => h('div', c.tipo === 'area' ? 'veh-dl-fila largo' : 'veh-dl-fila', h('dt', null, c.e), h('dd', null, t))))));
  }
  if (!bloques.length) {
    cuerpo.replaceChildren(h('div', 'veh-vacio',
      h('p', null, 'Aún no hay datos del auto.'),
      h('p', 'veh-suave', 'Agrega la patente para saber en qué mes te toca la revisión técnica.'),
      editar));
    return;
  }
  cuerpo.replaceChildren(h('p', 'veh-suave veh-intro', 'Se guardan solo en tu servidor.'), ...bloques, h('div', 'veh-pie-acciones', editar));
}

function control(c, valor) {
  if (c.tipo === 'area') return h('textarea', { class: 'veh-entrada', name: c.k, rows: 3 }, valor || '');
  if (c.tipo === 'fecha') return h('input', { class: 'veh-entrada', type: 'date', name: c.k, value: valor || '', max: formato.hoyISO() });
  if (c.tipo === 'km') { const i = entradaKm(valor); i.name = c.k; return i; }
  if (c.tipo === 'anio') return h('input', { class: 'veh-entrada', type: 'text', inputmode: 'numeric', name: c.k, maxlength: 4, autocomplete: 'off', value: valor != null ? String(valor) : '' });
  const i = h('input', { class: 'veh-entrada', type: 'text', name: c.k, maxlength: c.max, autocomplete: 'off', value: valor || '' });
  if (c.mayus) { i.setAttribute('autocapitalize', 'characters'); i.setAttribute('autocorrect', 'off'); i.spellcheck = false; }
  if (c.lista) {
    const id = 'vd-lista-' + c.k;
    i.setAttribute('list', id);
    return h('div', null, i, h('datalist', { id }, c.lista.map((x) => h('option', { value: x }))));
  }
  return i;
}

function abrirEdicion(v, ctx) {
  const f = fichaDe(v);
  const campos = new Map();
  const form = h('form', { class: 'veh-form', novalidate: true });
  for (const g of GRUPOS) {
    const fs = h('fieldset', 'veh-fs', h('legend', null, g.titulo));
    for (const c of g.campos) {
      const env = campo({ etiqueta: c.e, control: control(c, f[c.k]), id: 'vd-' + c.k });
      const input = env.querySelector('input, textarea');
      input.addEventListener('input', () => marcarError(env, null));
      campos.set(c.k, { c, env, input });
      fs.append(env);
    }
    form.append(fs);
  }
  form.addEventListener('submit', (e) => { e.preventDefault(); guardarBtn(); });
  let guardarBtn = () => {};
  const m = nucleo.abrirModal({
    titulo: 'Editar datos del auto',
    tamano: 'mediano',
    contenido: form,
    acciones: [
      { etiqueta: 'Cancelar' },
      { etiqueta: 'Guardar', tipo: 'primaria', fn: () => guardar() },
    ],
  });
  guardarBtn = () => m.pie.querySelector('.btn.primario').click();

  async function guardar() {
    const cuerpo = {};
    let primero = null;
    for (const { c, env, input } of campos.values()) {
      const antes = f[c.k] ?? null;
      let nuevo;
      if (c.tipo === 'km') nuevo = soloDigitos(input.value);
      else if (c.tipo === 'anio') {
        nuevo = soloDigitos(input.value);
        if (nuevo != null && (nuevo < 1950 || nuevo > 2100)) { marcarError(env, 'Pon un año entre 1950 y 2100.'); primero = primero || input; continue; }
      } else if (c.tipo === 'fecha') nuevo = input.value || null;
      else {
        nuevo = input.value.trim();
        if (c.mayus) nuevo = nuevo.toUpperCase();
        if (!nuevo) nuevo = null;
      }
      if ((antes ?? null) === (nuevo ?? null)) continue;
      if (nuevo == null) cuerpo[c.k] = c.tipo === 'km' || c.tipo === 'anio' || c.tipo === 'fecha' ? null : '';
      else cuerpo[c.k] = nuevo;
    }
    if (primero) { primero.focus(); return false; }
    if (!Object.keys(cuerpo).length) return true;
    try {
      await nucleo.api('PATCH', VID, cuerpo);
    } catch (e) {
      const malos = (e.detalle && e.detalle.campos) || [];
      for (const k of malos) if (campos.has(k)) marcarError(campos.get(k).env, 'Revisa este dato.');
      if (malos.length && campos.has(malos[0])) campos.get(malos[0]).input.focus();
      throw e;
    }
    nucleo.toast('Datos guardados', { tipo: 'ok' });
    avisarCambio('vehiculo', { seccion: 'datos' });
    return true;
  }
}
