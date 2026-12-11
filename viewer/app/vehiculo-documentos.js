import { nucleo } from './nucleo.js';
import { h, icono, formato, VID, cargando, errorCaja, campo, marcarError, entradaKm, soloDigitos, avisarCambio,
  elegirArchivo, MAX_ARCHIVO, tamanoArchivo, enlace, urlSegura, plural, fr } from './vehiculo-comun.js';

const ESTADO_DOC = {
  vigente: { txt: 'Vigente', clase: 'al_dia' },
  por_vencer: { txt: 'Por vencer', clase: 'pronto' },
  vencido: { txt: 'Vencido', clase: 'vencida' },
  faltante: { txt: 'Falta', clase: 'falta' },
  sin_fecha: { txt: 'Sin fecha', clase: 'neutra' },
  cargado: { txt: 'Cargado', clase: 'neutra' },
};
const PESO = { vencido: 0, faltante: 1, por_vencer: 2, sin_fecha: 3, vigente: 4 };

let tiposCache = null;
async function tipos(senal) {
  if (tiposCache) return tiposCache;
  const r = await nucleo.api('GET', '/documentos/tipos', null, { senal });
  tiposCache = r;
  return r;
}

export function pastillaDoc(estado) {
  const e = ESTADO_DOC[estado];
  return e ? h('span', 'pastilla veh-pdoc ' + e.clase, e.txt) : null;
}

export function resumenDocumentos(r) {
  const c = (r && r.conteos) || {};
  const partes = [];
  if (c.vencido) partes.push(plural(c.vencido, 'vencido', 'vencidos'));
  if (c.por_vencer) partes.push(c.por_vencer + ' por vencer');
  if (c.faltante) partes.push(c.faltante === 1 ? 'falta 1' : `faltan ${c.faltante}`);
  return partes.length ? partes.join(' · ') : 'Todo al día para circular';
}

function estadoDeDoc(doc, tipo) {
  if (!doc) return null;
  const e = doc.vigencia && doc.vigencia.estado;
  if (tipo && tipo.vencimiento && tipo.vencimiento.regla === 'no_vence') return 'cargado';
  return e || 'cargado';
}

async function cargarTodo(senal) {
  const [t, est, docs] = await Promise.all([
    tipos(senal),
    nucleo.api('GET', VID + '/documentos/estado', null, { senal }),
    nucleo.api('GET', VID + '/documentos', null, { senal }),
  ]);
  const porTipo = new Map();
  for (const d of docs || []) {
    if (!porTipo.has(d.tipo)) porTipo.set(d.tipo, []);
    porTipo.get(d.tipo).push(d);
  }
  const estPorTipo = new Map((est.documentos || []).map((x) => [x.tipo, x]));
  return { tipos: t, estado: est, porTipo, estPorTipo };
}

function filaTipo(tipo, datos, abrir) {
  const est = datos.estPorTipo.get(tipo.id);
  const docs = datos.porTipo.get(tipo.id) || [];
  let estado = null;
  let frase = '';
  if (est) { estado = est.estado; frase = est.texto; }
  else if (docs.length) { estado = estadoDeDoc(docs[0], tipo); frase = docs[0].vigencia ? docs[0].vigencia.texto : ''; }
  else if (tipo.obligatorio && !tipo.del_vehiculo) frase = 'Es tuya, no del auto. Agrégala si quieres el aviso.';
  else frase = 'Sin cargar';
  return h('li', null, h('button', { class: 'veh-fila', on: { click: () => abrir(tipo.id) } },
    h('span', 'veh-fila-tt', h('strong', null, tipo.nombre), h('span', 'veh-fila-linea', fr(frase))),
    pastillaDoc(estado),
    h('span', { class: 'veh-flecha', 'aria-hidden': 'true' })));
}

export async function pintarDocumentos(cuerpo, ctx) {
  cuerpo.replaceChildren(cargando());
  let datos;
  try { datos = await cargarTodo(ctx.senal); } catch (e) {
    if (e.codigo === 'cancelado') return;
    cuerpo.replaceChildren(errorCaja(e, () => pintarDocumentos(cuerpo, ctx)));
    return;
  }
  if (!ctx.viva()) return;
  const lista = datos.tipos.tipos || [];
  const obligatorios = lista.filter((t) => t.obligatorio)
    .sort((a, b) => (a.del_vehiculo === b.del_vehiculo ? 0 : a.del_vehiculo ? -1 : 1));
  const opcionales = lista.filter((t) => !t.obligatorio);
  const abrir = (id) => abrirTipoDocumento(id, ctx);
  cuerpo.replaceChildren(
    h('section', { class: 'veh-bloque', 'aria-labelledby': 'vdoc-ob' },
      h('h2', { class: 'veh-h2', id: 'vdoc-ob' }, 'Para circular'),
      h('p', 'veh-suave', resumenDocumentos(datos.estado)),
      h('ul', { class: 'veh-lista', role: 'list' }, obligatorios.map((t) => filaTipo(t, datos, abrir)))),
    h('section', { class: 'veh-bloque', 'aria-labelledby': 'vdoc-op' },
      h('h2', { class: 'veh-h2', id: 'vdoc-op' }, 'Otros papeles'),
      h('ul', { class: 'veh-lista', role: 'list' }, opcionales.map((t) => filaTipo(t, datos, abrir)))));
}

function dlDoc(doc) {
  const v = doc.vigencia || {};
  let vence = null;
  if (v.vence) {
    vence = formato.fecha(v.vence);
    if (v.es_estimacion || v.vence_origen === 'estimado') vence += ' (estimado)';
    else if (v.vence_origen === 'calculado') vence += ' (según la regla)';
  }
  const filas = [
    ['Título', doc.titulo],
    ['Emisor', doc.emisor],
    ['Número', doc.numero],
    ['Emitido', doc.fecha_emision ? formato.fecha(doc.fecha_emision) : null],
    ['Vence', vence],
    ['Monto', doc.monto != null ? formato.pesos(doc.monto) : null],
    ...Object.entries(doc.datos || {}),
    ['Notas', doc.notas],
  ].filter(([, t]) => t);
  return h('dl', 'veh-dl compacta', filas.map(([k, t]) => h('div', 'veh-dl-fila', h('dt', null, k), h('dd', null, t))));
}

const CARAS = [['archivo', 'Frente'], ['reverso', 'Reverso']];

function caraDoc(doc, cara, nombre, progreso, refrescar) {
  const a = doc[cara];
  if (!a) {
    return h('div', 'veh-cara vacia',
      h('button', { class: 'veh-cara-mas', on: { click: () => cambiarArchivo(doc, cara, progreso, refrescar) } }, icono('mas'), 'Agregar ' + nombre.toLowerCase()));
  }
  const href = urlSegura(a.url);
  const ficha = () => h('span', 'veh-cara-pdf', (a.tipo === 'application/pdf' ? 'PDF' : 'Archivo') + ' · ' + tamanoArchivo(a.bytes));
  let vista;
  if (/^image\//.test(a.tipo || '')) {
    vista = h('img', { src: `${href}?v=${encodeURIComponent(doc.actualizado_en || '')}`, alt: `${nombre} del documento`, loading: 'lazy', decoding: 'async' });
    vista.addEventListener('error', () => vista.replaceWith(ficha()), { once: true });
  } else vista = ficha();
  return h('figure', 'veh-cara',
    h('a', { class: 'veh-cara-ver', href, target: '_blank', rel: 'noopener noreferrer', 'aria-label': `Ver ${nombre.toLowerCase()} en grande` }, vista),
    h('figcaption', null, h('strong', null, nombre),
      h('button', { class: 'veh-mini', on: { click: () => cambiarArchivo(doc, cara, progreso, refrescar) } }, 'Reemplazar'),
      h('button', { class: 'veh-mini', on: { click: () => quitarArchivo(doc, cara, nombre, refrescar) } }, 'Quitar')));
}

function bloqueDoc(doc, tipo, refrescar) {
  const progreso = h('progress', { class: 'veh-progreso', max: 1, hidden: true, 'aria-label': 'Subiendo archivo' });
  const acciones = h('div', 'veh-acciones',
    h('button', { class: 'btn secundario', on: { click: () => abrirFormDoc({ tipo, doc, alGuardar: refrescar }) } }, icono('editar'), 'Editar datos'),
    h('button', { class: 'btn peligro', on: { click: () => borrarDoc(doc, tipo, refrescar) } }, 'Borrar'));
  return h('div', 'veh-doc', pastillaDoc(estadoDeDoc(doc, tipo)),
    doc.vigencia && doc.vigencia.texto ? h('p', 'veh-doc-frase', fr(doc.vigencia.texto)) : null,
    h('div', 'veh-caras', CARAS.map(([cara, nombre]) => caraDoc(doc, cara, nombre, progreso, refrescar))),
    progreso, dlDoc(doc), acciones);
}

function elegirOrigen() {
  return new Promise((resolver) => {
    let elegido = null;
    const m = nucleo.abrirHoja({
      titulo: 'Adjuntar PDF o foto',
      tamano: 'chico',
      contenido: h('div', 'veh-origenes',
        h('button', { class: 'btn secundario veh-ancho', on: { click: () => { elegido = elegirArchivo({ camara: true }); m.cerrar(); } } }, icono('foto'), 'Tomar foto'),
        h('button', { class: 'btn secundario veh-ancho', on: { click: () => { elegido = elegirArchivo(); m.cerrar(); } } }, icono('vehiculo'), 'Elegir archivo')),
      alCerrar: () => resolver(elegido ? elegido : Promise.resolve(null)),
    });
  });
}

function validarArchivo(f) {
  if (!f) return 'Elige un archivo.';
  if (f.size > MAX_ARCHIVO) return 'El archivo pesa más de 25 MB.';
  const okTipo = /^(application\/pdf|image\/)/.test(f.type || '') || /\.(pdf|jpe?g|png|webp|heic|heif)$/i.test(f.name || '');
  if (!okTipo) return 'Solo PDF o fotos (JPG, PNG, WEBP o HEIC).';
  return null;
}

async function quitarArchivo(doc, cara, nombre, refrescar) {
  const ok = await nucleo.confirmar({
    titulo: `¿Quitar el ${nombre.toLowerCase()}?`,
    mensaje: 'Se borra el archivo; los datos del documento quedan.',
    aceptar: 'Quitar',
    peligro: true,
  });
  if (!ok) return;
  try {
    await nucleo.api('DELETE', `${VID}/documentos/${doc.id}/${cara}`);
    avisarCambio('documentos', { documento_id: doc.id });
    refrescar();
  } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); }
}

async function cambiarArchivo(doc, cara, progreso, refrescar) {
  const archivo = await elegirOrigen();
  if (!archivo) return;
  const malo = validarArchivo(archivo);
  if (malo) { nucleo.toast(malo, { tipo: 'error' }); return; }
  progreso.hidden = false;
  progreso.value = 0;
  try {
    await nucleo.subir(`${VID}/documentos/${doc.id}/${cara}`, { archivo }, { metodo: 'PUT', alProgreso: (f) => { progreso.value = f; } });
    nucleo.toast('Archivo guardado', { tipo: 'ok' });
    avisarCambio('documentos', { documento_id: doc.id });
    refrescar();
  } catch (e) {
    progreso.hidden = true;
    nucleo.toast(e.message, { tipo: 'error' });
  }
}

async function borrarDoc(doc, tipo, refrescar) {
  const ok = await nucleo.confirmar({
    titulo: '¿Borrar este documento?',
    mensaje: `Se borra ${doc.titulo || tipo.nombre}${doc.archivo || doc.reverso ? ' y sus archivos' : ''}. No se puede deshacer.`,
    aceptar: 'Borrar',
    peligro: true,
  });
  if (!ok) return;
  try {
    await nucleo.api('DELETE', `${VID}/documentos/${doc.id}`);
    nucleo.toast('Documento borrado', { tipo: 'ok' });
    avisarCambio('documentos', { documento_id: doc.id });
    refrescar();
  } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); }
}

export async function abrirTipoDocumento(tipoId, ctx) {
  let t;
  try { t = await tipos(); } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); return; }
  const id = /^\d+$/.test(String(tipoId)) ? null : tipoId;
  let tipo = id ? (t.tipos || []).find((x) => x.id === id) : null;
  if (!tipo && /^\d+$/.test(String(tipoId))) {
    try {
      const d = await nucleo.api('GET', `${VID}/documentos/${tipoId}`);
      tipo = (t.tipos || []).find((x) => x.id === d.tipo);
    } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); return; }
  }
  if (!tipo) return;
  let handle = null;
  const refrescar = () => { if (handle) llenar(handle); };
  async function llenar(m) {
    m.cuerpo.replaceChildren(cargando());
    m.pie.replaceChildren();
    let est, docs;
    try {
      [est, docs] = await Promise.all([
        nucleo.api('GET', VID + '/documentos/estado'),
        nucleo.api('GET', `${VID}/documentos?tipo=${encodeURIComponent(tipo.id)}`),
      ]);
    } catch (e) { m.cuerpo.replaceChildren(errorCaja(e, () => llenar(m))); return; }
    const fila = (est.documentos || []).find((x) => x.tipo === tipo.id);
    const partes = [];
    if (fila && !fila.cargado) partes.push(h('div', 'veh-doc falta', pastillaDoc(fila.estado), h('p', 'veh-doc-frase', fr(fila.texto))));
    if (docs.length) partes.push(bloqueDoc(docs[0], tipo, refrescar));
    else if (!fila) partes.push(h('p', 'veh-suave', 'Aún no lo cargas.'));
    if (docs.length > 1) {
      partes.push(h('h3', 'veh-h3', 'Anteriores'),
        h('ul', { class: 'veh-lista', role: 'list' }, docs.slice(1).map((d) => h('li', null,
          h('button', { class: 'veh-fila chica', on: { click: () => abrirDocSuelto(d, tipo, refrescar) } },
            h('span', 'veh-fila-tt', h('strong', null, d.titulo || tipo.nombre), h('span', 'veh-fila-linea', d.vigencia ? fr(d.vigencia.texto) : '')),
            h('span', { class: 'veh-flecha', 'aria-hidden': 'true' }))))));
    }
    partes.push(h('h3', 'veh-h3', 'Para qué sirve'), h('p', 'texto', tipo.para_que));
    partes.push(h('h3', 'veh-h3', 'Cómo se renueva'), h('p', 'texto', tipo.renovacion));
    if (tipo.vencimiento && tipo.vencimiento.texto && tipo.vencimiento.regla !== 'no_vence') partes.push(h('p', 'texto veh-suave', tipo.vencimiento.texto));
    if ((tipo.id === 'revision_tecnica' || tipo.id === 'certificado_gases') && est.revision_tecnica && est.revision_tecnica.texto) {
      partes.push(h('p', 'veh-nota', est.revision_tecnica.texto));
    }
    const fuentes = (tipo.fuentes || []).map((f) => enlace(f.url, f.titulo, 'veh-enlace')).filter(Boolean);
    if (fuentes.length) partes.push(h('h3', 'veh-h3', 'Más información'), h('ul', { class: 'veh-enlaces', role: 'list' }, fuentes.map((a) => h('li', null, a))));
    m.cuerpo.replaceChildren(...partes);
    const agregar = h('button', { class: 'btn ' + (docs.length ? 'secundario' : 'primario'), on: { click: () => abrirFormDoc({ tipo, alGuardar: refrescar, sugerido: fila }) } },
      icono('mas'), docs.length ? 'Agregar uno nuevo' : 'Agregar');
    m.pie.replaceChildren(agregar);
    m.pie.hidden = false;
  }
  handle = nucleo.abrirModal({
    titulo: tipo.nombre,
    subtitulo: tipo.obligatorio ? (tipo.del_vehiculo ? 'Obligatorio para circular' : 'Obligatorio, del conductor') : 'Opcional',
    tamano: 'mediano',
    contenido: () => {},
  });
  llenar(handle);
  return handle;
}

function abrirDocSuelto(doc, tipo, refrescarPadre) {
  const m = nucleo.abrirModal({
    titulo: doc.titulo || tipo.nombre,
    subtitulo: tipo.nombre,
    tamano: 'chico',
    contenido: bloqueDoc(doc, tipo, () => { m.cerrar(); refrescarPadre(); }),
  });
}

function finDeMes(a, m) { return new Date(a, m, 0); }
function iso(d) { return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; }
function fechaDe(s) { const [a, m, d] = s.split('-').map(Number); return new Date(a, m - 1, d); }

function sugerencia(tipo, emision, fila, est) {
  const v = tipo.vencimiento || {};
  if (v.regla === 'fecha_fija' && v.mes && v.dia) {
    const base = emision ? fechaDe(emision) : new Date();
    let d = new Date(base.getFullYear(), v.mes - 1, v.dia);
    if (d < new Date(base.getFullYear(), base.getMonth(), base.getDate())) d = new Date(base.getFullYear() + 1, v.mes - 1, v.dia);
    return { fecha: iso(d), estimacion: false };
  }
  if (v.regla === 'digito_patente' || v.regla === 'como_revision') {
    const mes = est && est.revision_tecnica && est.revision_tecnica.mes;
    if (mes && emision) {
      const e = fechaDe(emision);
      const anio = e.getFullYear() + (mes <= e.getMonth() + 1 ? 1 : 0);
      return { fecha: iso(finDeMes(anio, mes)), estimacion: true };
    }
    if (fila && fila.vence) return { fecha: fila.vence, estimacion: true };
    return { fecha: null, estimacion: true, sinPatente: !(est && est.revision_tecnica && est.revision_tecnica.patente_cargada) };
  }
  return null;
}

export async function abrirFormDoc({ tipo, doc = null, alGuardar, sugerido = null }) {
  if (typeof tipo === 'string') {
    try { tipo = ((await tipos()).tipos || []).find((x) => x.id === tipo); } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); return; }
    if (!tipo) return;
  }
  const regla = (tipo.vencimiento && tipo.vencimiento.regla) || 'fecha_documento';
  let est = null;
  if (regla === 'digito_patente' || regla === 'como_revision') {
    try { est = await nucleo.api('GET', VID + '/documentos/estado'); } catch { est = null; }
  }
  const hoy = formato.hoyISO();
  const emision = h('input', { type: 'date', class: 'veh-entrada', name: 'fecha_emision', value: doc ? doc.fecha_emision || '' : '', max: hoy });
  const vence = h('input', { type: 'date', class: 'veh-entrada', name: 'fecha_vencimiento', value: doc ? doc.fecha_vencimiento || '' : '' });
  const pista = h('p', { class: 'veh-campo-ayuda', id: 'vdf-vence-pista', 'aria-live': 'polite' });
  const titulo = h('input', { type: 'text', class: 'veh-entrada', name: 'titulo', maxlength: 120, autocomplete: 'off', value: doc ? doc.titulo || '' : '' });
  const emisor = h('input', { type: 'text', class: 'veh-entrada', name: 'emisor', maxlength: 120, autocomplete: 'off', value: doc ? doc.emisor || '' : '' });
  const numero = h('input', { type: 'text', class: 'veh-entrada', name: 'numero', maxlength: 60, autocomplete: 'off', autocorrect: 'off', spellcheck: false, value: doc ? doc.numero || '' : '' });
  const monto = entradaKm(doc ? doc.monto : null);
  monto.name = 'monto';
  const notas = h('textarea', { class: 'veh-entrada', name: 'notas', rows: 2 }, doc ? doc.notas || '' : '');

  function pintarPista() {
    pista.replaceChildren();
    if (regla === 'no_vence') return;
    if (vence.value) { pista.textContent = 'Manda esta fecha.'; return; }
    const s = sugerencia(tipo, emision.value || null, sugerido, est);
    if (!s) { pista.textContent = 'Anota la fecha que dice el documento.'; return; }
    if (!s.fecha) {
      pista.textContent = s.sinPatente ? 'Agrega la patente en Datos del auto para estimar el mes.' : 'Anota la fecha que dice el certificado.';
      return;
    }
    const usar = h('button', { class: 'veh-mini', on: { click: () => { vence.value = s.fecha; pintarPista(); } } }, 'Usar esta fecha');
    pista.append(
      s.estimacion
        ? `Si la dejas vacía: ${formato.fecha(s.fecha)}, una estimación según tu patente. Manda la fecha del certificado. `
        : `Si la dejas vacía: ${formato.fecha(s.fecha)}, según la regla. `,
      usar);
  }
  emision.addEventListener('input', pintarPista);
  vence.addEventListener('input', pintarPista);

  const campoEmision = campo({ etiqueta: 'Fecha de emisión', control: emision, id: 'vdf-emision' });
  const campoVence = regla === 'no_vence' ? null : campo({ etiqueta: 'Fecha de vencimiento', control: vence, id: 'vdf-vence' });
  if (campoVence) {
    vence.setAttribute('aria-describedby', 'vdf-vence-pista vdf-vence-err');
    campoVence.insertBefore(pista, campoVence.querySelector('.veh-campo-error'));
  }

  const archivos = { archivo: null, reverso: null };
  const progreso = h('progress', { class: 'veh-progreso', max: 1, value: 0, hidden: true, 'aria-label': 'Subiendo archivos' });
  const errorArchivo = h('p', { class: 'veh-campo-error', hidden: true, role: 'alert' });
  const ranura = (cara, nombre) => {
    const info = h('p', { class: 'veh-archivo', hidden: true });
    const poner = (f) => {
      archivos[cara] = f;
      errorArchivo.hidden = true;
      info.replaceChildren();
      info.hidden = !f;
      if (f) info.append(h('span', null, `${f.name || 'Foto'} · ${tamanoArchivo(f.size)}`),
        h('button', { class: 'veh-mini', on: { click: () => poner(null) } }, 'Quitar'));
    };
    const tomar = async (camara) => {
      const f = await elegirArchivo({ camara });
      if (!f) return;
      const malo = validarArchivo(f);
      if (malo) { errorArchivo.textContent = malo; errorArchivo.hidden = false; return; }
      poner(f);
    };
    return h('div', 'veh-ranura', h('strong', null, nombre),
      h('div', 'veh-acciones dos',
        h('button', { class: 'btn secundario', 'aria-label': `Tomar foto del ${nombre.toLowerCase()}`, on: { click: () => tomar(true) } }, icono('foto'), 'Tomar foto'),
        h('button', { class: 'btn secundario', 'aria-label': `Elegir archivo del ${nombre.toLowerCase()}`, on: { click: () => tomar(false) } }, icono('vehiculo'), 'Elegir archivo')),
      info);
  };
  const bloqueArchivo = doc ? null : h('fieldset', 'veh-fs',
    h('legend', null, 'Fotos o PDF, por ambos lados (opcional)'),
    CARAS.map(([cara, nombre]) => ranura(cara, nombre)), errorArchivo, progreso);

  const datosTxt = h('textarea', { class: 'veh-entrada', name: 'datos', rows: 4, autocomplete: 'off', spellcheck: false },
    Object.entries((doc && doc.datos) || {}).map(([k, v]) => `${k}: ${v}`).join('\n'));
  const leerDatos = () => {
    const salida = {};
    for (const linea of datosTxt.value.split('\n')) {
      const i = linea.indexOf(':');
      if (i < 1) continue;
      const k = linea.slice(0, i).trim();
      const v = linea.slice(i + 1).trim();
      if (k && v) salida[k] = v;
    }
    return salida;
  };

  const mas = h('details', { class: 'veh-mas', open: Boolean(doc && (doc.titulo || doc.emisor || doc.numero || doc.monto != null || doc.notas || Object.keys(doc.datos || {}).length)) },
    h('summary', null, 'Más datos (opcional)'),
    campo({ etiqueta: 'Título', control: titulo, id: 'vdf-titulo', ayuda: 'Por ejemplo «Permiso 2027».' }),
    campo({ etiqueta: 'Emisor', control: emisor, id: 'vdf-emisor', ayuda: 'Quién lo emitió: municipalidad, aseguradora, planta…' }),
    campo({ etiqueta: 'Número', control: numero, id: 'vdf-numero' }),
    campo({ etiqueta: 'Monto pagado ($)', control: monto, id: 'vdf-monto' }),
    campo({ etiqueta: 'Otros datos del documento', control: datosTxt, id: 'vdf-datos', ayuda: 'Uno por línea, como «Color: Blanco».' }),
    campo({ etiqueta: 'Notas', control: notas, id: 'vdf-notas' }));

  const form = h('form', { class: 'veh-form', novalidate: true }, campoEmision, campoVence, bloqueArchivo, mas);
  form.addEventListener('submit', (e) => { e.preventDefault(); m.pie.querySelector('.btn.primario').click(); });
  pintarPista();

  const m = nucleo.abrirModal({
    titulo: doc ? 'Editar datos' : 'Agregar: ' + tipo.nombre,
    subtitulo: doc ? tipo.nombre : null,
    tamano: 'mediano',
    contenido: form,
    acciones: [
      { etiqueta: 'Cancelar' },
      { etiqueta: 'Guardar', tipo: 'primaria', fn: () => guardar() },
    ],
  });

  async function guardar() {
    marcarError(campoEmision, null);
    if (campoVence) marcarError(campoVence, null);
    if (emision.value && vence.value && vence.value < emision.value) {
      marcarError(campoVence, 'El vencimiento no puede ser antes de la emisión.');
      vence.focus();
      return false;
    }
    const valores = {
      fecha_emision: emision.value || null,
      fecha_vencimiento: campoVence ? vence.value || null : null,
      titulo: titulo.value.trim() || null,
      emisor: emisor.value.trim() || null,
      numero: numero.value.trim() || null,
      monto: soloDigitos(monto.value),
      notas: notas.value.trim() || null,
    };
    if (doc) {
      const cambios = {};
      for (const [k, v] of Object.entries(valores)) {
        if ((doc[k] ?? null) === v) continue;
        cambios[k] = v == null && ['titulo', 'emisor', 'numero', 'notas'].includes(k) ? '' : v;
      }
      const leidos = leerDatos();
      if (JSON.stringify(leidos) !== JSON.stringify(doc.datos || {})) cambios.datos = leidos;
      if (!Object.keys(cambios).length) return true;
      await nucleo.api('PATCH', `${VID}/documentos/${doc.id}`, cambios);
      nucleo.toast('Documento guardado', { tipo: 'ok' });
    } else {
      const datos = { tipo: tipo.id };
      for (const [k, v] of Object.entries(valores)) if (v != null) datos[k] = v;
      const leidos = leerDatos();
      if (Object.keys(leidos).length) datos.datos = JSON.stringify(leidos);
      const conArchivo = Boolean(archivos.archivo || archivos.reverso);
      for (const [cara] of CARAS) if (archivos[cara]) datos[cara] = archivos[cara];
      if (conArchivo) { progreso.hidden = false; progreso.value = 0; }
      try {
        await nucleo.subir(`${VID}/documentos`, datos, { alProgreso: conArchivo ? (f) => { progreso.value = f; } : null });
      } catch (e) { progreso.hidden = true; throw e; }
      nucleo.toast(tipo.nombre + ' guardado', { tipo: 'ok' });
    }
    avisarCambio('documentos', { tipo: tipo.id });
    if (alGuardar) alGuardar();
    return true;
  }
  return m;
}

