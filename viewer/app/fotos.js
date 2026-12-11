import { nucleo } from './nucleo.js';
import { cargarEstilos, cargando, fallo } from './pieza-mantencion.js';

const { h, icono, formato } = nucleo;
const LADO = 2400;
const GRANDE = 1.5 * 1024 * 1024;
const reducido = matchMedia('(prefers-reduced-motion: reduce)');
let cobertura = new Map();
let coberturaPromesa = null;
const miniaturas = new Map();
let piezaActual = null;

const conteo = (id) => { const c = cobertura.get(id); return c ? c.propias + c.referencia : 0; };

function cargarCobertura() {
  coberturaPromesa = (async () => {
    const { disponible } = await nucleo.backend();
    if (!disponible) { cobertura = new Map(); return; }
    try {
      const r = await nucleo.api('GET', '/vehiculos/1/fotos/cobertura');
      cobertura = new Map((r.piezas || []).map((p) => [p.pieza_id, { propias: p.propias || 0, referencia: p.referencia || 0 }]));
    } catch (e) { console.error(e); }
    nucleo.emitir('acciones:cambiaron', {});
  })();
  return coberturaPromesa;
}

function nombreZona(id) {
  const d = nucleo.datos();
  const z = d && (d.zonas || []).find((x) => x.id === id);
  return z ? z.nombre : id;
}
function zonaDePieza(id) {
  if (!id) return null;
  const p = nucleo.pieza(id);
  return p ? p.zona : null;
}
const propia = (f) => f.origen !== 'referencia';
const ordenar = (fotos) => [...fotos].sort((a, b) => Number(propia(b)) - Number(propia(a)) || (propia(a) ? b.id - a.id : (a.orden || 0) - (b.orden || 0) || a.id - b.id));
const urlApi = (u) => new URL(u.replace(/^\//, ''), document.baseURI).href;
function anfitrion(u) {
  try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return 'enlace'; }
}

async function preparar(archivo) {
  let bmp;
  try { bmp = await createImageBitmap(archivo, { imageOrientation: 'from-image' }); } catch { return archivo; }
  const mayor = Math.max(bmp.width, bmp.height);
  if (mayor <= LADO && archivo.size <= GRANDE) { bmp.close(); return archivo; }
  const f = Math.min(1, LADO / mayor);
  const w = Math.round(bmp.width * f), alto = Math.round(bmp.height * f);
  const c = document.createElement('canvas');
  c.width = w; c.height = alto;
  c.getContext('2d').drawImage(bmp, 0, 0, w, alto);
  bmp.close();
  const blob = await new Promise((r) => c.toBlob(r, 'image/jpeg', 0.86));
  if (!blob || blob.size >= archivo.size) return archivo;
  return new File([blob], (archivo.name || 'foto').replace(/\.[^.]+$/, '') + '.jpg', { type: 'image/jpeg' });
}

function camposDe(o) {
  const c = {};
  if (o.pieza_id) {
    c.pieza_id = o.pieza_id;
    const p = nucleo.pieza(o.pieza_id);
    if (p) { if (p.zona) c.zona_id = p.zona; if (p.sistema) c.sistema_id = p.sistema; }
  }
  if (o.zona_id) c.zona_id = o.zona_id;
  if (o.servicio_id) c.servicio_id = o.servicio_id;
  return c;
}
function destinoTexto(o) {
  if (o.pieza_id) { const p = nucleo.pieza(o.pieza_id); return p ? p.nombre : 'esta pieza'; }
  if (o.zona_id) return nombreZona(o.zona_id);
  if (o.servicio_id) return 'esta mantención';
  return 'el auto';
}

function agregar(o = {}) {
  cargarEstilos();
  let subiendo = false;
  const camara = h('input', { type: 'file', accept: 'image/*', capture: 'environment', hidden: true });
  const galeria = h('input', { type: 'file', accept: 'image/*', multiple: true, hidden: true });
  const opciones = () => h('div', 'fz-opciones',
    h('button', { class: 'fz-opcion', on: { click: () => camara.click() } }, icono('foto'), h('span', null, h('b', null, 'Tomar foto'), h('small', null, 'Abre la cámara'))),
    h('button', { class: 'fz-opcion', on: { click: () => galeria.click() } }, icono('partes'), h('span', null, h('b', null, 'Elegir de la galería'), h('small', null, 'Puedes elegir varias'))),
    camara, galeria);
  const m = nucleo.abrirHoja({
    titulo: 'Agregar foto',
    subtitulo: destinoTexto(o),
    tamano: 'chico',
    clase: 'pz-dlg',
    contenido: opciones(),
  });
  m.el.addEventListener('cancel', (e) => { if (subiendo) e.preventDefault(); });
  async function subirTodo(archivos) {
    if (!archivos.length) return;
    subiendo = true;
    const texto = h('p', { id: 'fz-prog-t', class: 'texto', 'aria-live': 'polite' }, 'Preparando foto…');
    const barra = h('progress', { class: 'fz-prog', max: 1, value: 0, 'aria-labelledby': 'fz-prog-t' });
    m.cuerpo.replaceChildren(h('div', 'fz-subida', texto, barra));
    const campos = camposDe(o);
    const subidas = [];
    try {
      for (const [i, archivo] of archivos.entries()) {
        const cual = archivos.length > 1 ? ` ${i + 1} de ${archivos.length}` : '';
        texto.textContent = `Preparando foto${cual}…`;
        const listo = await preparar(archivo);
        const foto = await nucleo.subir('/vehiculos/1/fotos', { ...campos, archivo: listo }, {
          alProgreso: (f) => {
            barra.value = (i + f) / archivos.length;
            texto.textContent = `Subiendo foto${cual}… ${Math.round(f * 100)} %`;
          },
        });
        subidas.push(foto);
      }
      subiendo = false;
      m.cerrar();
      nucleo.toast(subidas.length > 1 ? `${subidas.length} fotos guardadas` : 'Foto guardada', { tipo: 'ok' });
      nucleo.emitir('datos:cambiaron', { origen: 'fotos', foto_id: subidas[subidas.length - 1].id, ...campos });
      if (o.alTerminar) o.alTerminar(subidas);
    } catch (e) {
      subiendo = false;
      if (subidas.length) nucleo.emitir('datos:cambiaron', { origen: 'fotos' });
      m.cuerpo.replaceChildren(h('p', { class: 'pz-fallo', role: 'alert' }, e.message), opciones());
    }
  }
  for (const inp of [camara, galeria]) inp.addEventListener('change', () => { const a = [...inp.files]; inp.value = ''; subirTodo(a); });
  return m;
}

function editar(foto) {
  const titulo = h('input', { type: 'text', id: 'fz-tit', class: 'fz-campo', value: foto.titulo || '', maxlength: 120, autocomplete: 'off', enterkeyhint: 'next' });
  const nota = h('textarea', { id: 'fz-nota', class: 'fz-campo', rows: 4, maxlength: 2000 });
  nota.value = foto.nota || '';
  return nucleo.abrirModal({
    titulo: 'Editar foto',
    tamano: 'chico',
    clase: 'pz-dlg',
    contenido: h('form', { class: 'fz-form', on: { submit: (e) => e.preventDefault() } },
      h('label', { for: 'fz-tit' }, 'Título'), titulo,
      h('label', { for: 'fz-nota' }, 'Nota'), nota),
    acciones: [
      { etiqueta: 'Cancelar' },
      { etiqueta: 'Guardar', tipo: 'primaria', fn: async () => {
        await nucleo.api('PATCH', '/vehiculos/1/fotos/' + foto.id, { titulo: titulo.value.trim(), nota: nota.value.trim() });
        nucleo.toast('Foto actualizada', { tipo: 'ok' });
        nucleo.emitir('datos:cambiaron', { origen: 'fotos', foto_id: foto.id });
      } },
    ],
  });
}

async function borrar(foto) {
  const ref = foto.origen === 'referencia';
  const ok = await nucleo.confirmar({
    titulo: '¿Borrar esta foto?',
    mensaje: ref ? 'Es una foto de referencia. Se borra del servidor; después puedes subir una tuya.' : 'Se borra del servidor y no se puede recuperar.',
    aceptar: 'Borrar', peligro: true,
  });
  if (!ok) return;
  try {
    await nucleo.api('DELETE', '/vehiculos/1/fotos/' + foto.id);
    nucleo.toast('Foto borrada', { tipo: 'ok' });
    nucleo.emitir('datos:cambiaron', { origen: 'fotos', borrada: foto.id });
  } catch (e) { nucleo.toast(e.message, { tipo: 'error' }); }
}

function carrusel(fotos, nombre, inicio, alCambiar) {
  const total = fotos.length;
  const pista = h('div', { class: 'fz-pista', tabindex: '0', role: 'group', 'aria-label': 'Fotos' },
    fotos.map((f, i) => h('figure', { class: 'fz-diapo', role: 'group', 'aria-roledescription': 'foto', 'aria-label': `${i + 1} de ${total}` },
      h('img', { src: urlApi(f.url), alt: f.titulo || `Foto ${i + 1} de ${nombre}`, loading: Math.abs(i - inicio) < 2 ? 'eager' : 'lazy', decoding: 'async', width: f.ancho || null, height: f.alto || null }),
      h('span', 'fz-sello ' + (f.origen === 'referencia' ? 'ref' : 'propia'), f.origen === 'referencia' ? 'Referencia' : 'Tuya'))));
  const anterior = h('button', { class: 'fz-flecha ant', 'aria-label': 'Foto anterior' }, icono('atras'));
  const siguiente = h('button', { class: 'fz-flecha sig', 'aria-label': 'Foto siguiente' }, icono('atras'));
  const estado = h('p', { class: 'sr', role: 'status', 'aria-live': 'polite' });
  const marcas = total > 1 && total <= 15
    ? h('nav', { class: 'fz-marcas', 'aria-label': 'Elegir foto' }, fotos.map((_, i) => h('button', { 'aria-label': `Ir a la foto ${i + 1}`, on: { click: () => ir(i) } })))
    : null;
  const raiz = h('section', { class: 'fz-carrusel', 'aria-roledescription': 'carrusel', 'aria-label': 'Fotos de ' + nombre },
    h('div', 'fz-marco', total > 1 ? h('div', 'fz-ctl', anterior, siguiente) : null, pista), estado, marcas);
  const diapos = [...pista.children];
  let actual = -1, asentado = -1, objetivo = null, cuadro = 0;
  const cercano = () => {
    const centro = pista.scrollLeft + pista.clientWidth / 2;
    let mejor = 0, dist = Infinity;
    diapos.forEach((d, i) => { const x = Math.abs(d.offsetLeft + d.offsetWidth / 2 - centro); if (x < dist) { dist = x; mejor = i; } });
    return mejor;
  };
  function mostrar(i) {
    if (i === actual) return;
    actual = i;
    if (marcas) marcas.querySelectorAll('button').forEach((b, j) => b.setAttribute('aria-current', j === i ? 'true' : 'false'));
    alCambiar(i);
  }
  function asentar() {
    objetivo = null;
    const i = cercano();
    mostrar(i);
    const foco = document.activeElement;
    anterior.disabled = i === 0;
    siguiente.disabled = i === total - 1;
    if (foco === anterior && anterior.disabled) siguiente.focus();
    if (foco === siguiente && siguiente.disabled) anterior.focus();
    if (asentado !== -1 && asentado !== i) estado.textContent = `Foto ${i + 1} de ${total}`;
    asentado = i;
  }
  function ir(i, instantaneo = false) {
    const j = Math.max(0, Math.min(total - 1, i));
    objetivo = j;
    mostrar(j);
    pista.scrollTo({ left: diapos[j].offsetLeft, behavior: instantaneo || reducido.matches ? 'instant' : 'smooth' });
    if (instantaneo) asentar();
  }
  anterior.addEventListener('click', () => ir((objetivo ?? cercano()) - 1));
  siguiente.addEventListener('click', () => ir((objetivo ?? cercano()) + 1));
  pista.addEventListener('scroll', () => {
    if (objetivo !== null || cuadro) return;
    cuadro = requestAnimationFrame(() => { cuadro = 0; mostrar(cercano()); });
  }, { passive: true });
  if ('onscrollend' in window) pista.addEventListener('scrollend', asentar);
  else { let t; pista.addEventListener('scroll', () => { clearTimeout(t); t = setTimeout(asentar, 120); }, { passive: true }); }
  raiz.iniciar = () => ir(Math.min(Math.max(0, inicio), total - 1), true);
  return raiz;
}

function infoFoto(f, i, total, conPieza) {
  const ref = f.origen === 'referencia';
  const nota = f.nota ? h('p', { class: 'fz-nota', tabindex: '0', on: { click: (e) => e.currentTarget.classList.toggle('abierta') } }, f.nota) : null;
  let origen;
  if (ref) {
    const partes = [];
    if (f.autor) partes.push(f.autor);
    if (f.licencia) partes.push(f.licencia);
    origen = h('p', 'fz-origen ref', 'Foto de referencia · ',
      f.fuente_url ? h('a', { href: f.fuente_url, target: '_blank', rel: 'noopener noreferrer' }, anfitrion(f.fuente_url)) : 'sin fuente',
      partes.length ? h('span', null, ' · ' + partes.join(' · ')) : null);
  } else {
    origen = h('p', 'fz-origen', 'Tu foto · ' + formato.fecha(f.tomada_en || f.creado_en));
  }
  return [
    h('div', 'fz-pos', h('span', null, `${i + 1} de ${total}`), conPieza && f.pieza_id && nucleo.pieza(f.pieza_id)
      ? h('button', { class: 'fz-pieza', on: { click: () => nucleo.irAPieza(f.pieza_id) } }, nucleo.pieza(f.pieza_id).nombre, icono('auto')) : null),
    h('h2', 'fz-titulo' + (f.titulo ? '' : ' vacio'), f.titulo || 'Sin título'),
    nota,
    origen,
    h('div', 'fz-acc',
      h('button', { class: 'btn', on: { click: () => editar(f) } }, icono('editar'), 'Editar'),
      h('button', { class: 'btn fz-borrar', on: { click: () => borrar(f) } }, icono('cerrar'), 'Borrar')),
  ];
}

function abrir(o = {}) {
  if (!nucleo.servidor.disponible) { nucleo.toast('Disponible al conectar con el servidor.'); return null; }
  cargarEstilos();
  const nombre = destinoTexto(o);
  const titulo = o.pieza_id ? 'Fotos' : o.zona_id ? 'Fotos: ' + nombre : o.servicio_id ? 'Fotos de la mantención' : 'Fotos';
  let control = null, off = null, irA = o.foto_id || null, indice = o.indice || 0, fotos = [];
  const m = nucleo.abrirModal({
    titulo,
    subtitulo: o.pieza_id ? nombre : '',
    tamano: 'grande',
    clase: 'pz-dlg fz-dlg',
    alCerrar: () => { if (off) off(); if (control) control.abort(); },
    acciones: [{ etiqueta: 'Agregar foto', tipo: 'primaria', fn: () => { agregar({ ...o, alTerminar: (s) => { irA = s[s.length - 1].id; } }); return false; } }],
  });
  m.cuerpo.append(cargando('Cargando fotos…'));
  async function cargar() {
    if (control) control.abort();
    control = new AbortController();
    const q = new URLSearchParams();
    for (const k of ['pieza_id', 'servicio_id']) if (o[k]) q.set(k, o[k]);
    try {
      const r = await nucleo.api('GET', '/vehiculos/1/fotos?' + q, null, { senal: control.signal });
      fotos = ordenar(o.zona_id ? (r || []).filter((f) => f.zona_id === o.zona_id || zonaDePieza(f.pieza_id) === o.zona_id) : r || []);
      pintar();
    } catch (e) {
      if (e.codigo === 'cancelado') return;
      m.cuerpo.replaceChildren(fallo(e, cargar));
    }
  }
  function pintar() {
    if (irA) { const k = fotos.findIndex((f) => f.id === irA); if (k >= 0) indice = k; irA = null; }
    indice = Math.min(indice, Math.max(0, fotos.length - 1));
    const extra = [];
    if (o.pieza_id) {
      const p = nucleo.pieza(o.pieza_id);
      if (p && p.zona) extra.push(h('button', { class: 'pz-enlace', on: { click: () => abrir({ zona_id: p.zona }) } }, 'Ver fotos de la zona: ' + p.zonaNombre));
    }
    if (!fotos.length) {
      m.cuerpo.replaceChildren(h('div', 'fz-vacio', icono('foto', 'fz-vacio-ico'),
        h('p', null, o.pieza_id ? 'Aún no hay fotos de esta pieza.' : 'Aún no hay fotos aquí.'),
        h('p', 'texto', 'Saca una foto para ubicarla cuando abras el capó o vayas al taller.')), ...extra);
      return;
    }
    const info = h('div', { class: 'fz-info' });
    const car = carrusel(fotos, nombre, indice, (i) => { indice = i; info.replaceChildren(...infoFoto(fotos[i], i, fotos.length, !o.pieza_id).filter(Boolean)); });
    m.cuerpo.replaceChildren(car, info, ...extra);
    requestAnimationFrame(() => car.iniciar());
  }
  off = nucleo.escuchar('datos:cambiaron', (d) => { if (!d || d.origen === 'fotos') cargar(); });
  cargar();
  return m;
}

function pintarMiniatura() {
  const cuerpo = document.getElementById('t-cuerpo');
  const b = cuerpo && cuerpo.querySelector('button[data-accion="fotos"]');
  if (!b || !piezaActual) return;
  const url = miniaturas.get(piezaActual);
  const img = b.querySelector('img.fz-mini');
  if (!url) { if (img) img.remove(); const s = b.querySelector('svg'); if (s) s.style.display = ''; return; }
  if (img && img.dataset.src === url) return;
  const nuevo = h('img', { class: 'fz-mini', src: url, alt: '', width: 28, height: 28, decoding: 'async', 'data-src': url });
  if (img) img.replaceWith(nuevo);
  else { const s = b.querySelector('svg'); if (s) s.style.display = 'none'; b.prepend(nuevo); }
}
async function pedirMiniatura(id) {
  if (!id || miniaturas.has(id) || !conteo(id)) { pintarMiniatura(); return; }
  miniaturas.set(id, null);
  try {
    const r = await nucleo.api('GET', '/vehiculos/1/fotos?pieza_id=' + encodeURIComponent(id));
    const f = ordenar(r || [])[0];
    miniaturas.set(id, f ? urlApi(f.miniatura_url) : null);
  } catch { miniaturas.delete(id); }
  if (piezaActual === id) pintarMiniatura();
}

nucleo.registrarAccionPieza({
  id: 'fotos',
  etiqueta: (p) => { const n = p ? conteo(p.id) : 0; return n ? `Fotos (${n})` : 'Fotos'; },
  icono: 'foto',
  orden: 27,
  visible: () => Boolean(nucleo.servidor.disponible),
  abrir: (p) => abrir({ pieza_id: p.id }),
});

nucleo.escuchar('fotos:abrir', (d) => abrir(d || {}));
nucleo.escuchar('fotos:agregar', (d) => { if (!nucleo.servidor.disponible) { nucleo.toast('Disponible al conectar con el servidor.'); return; } agregar(d || {}); });
nucleo.escuchar('pieza:seleccionada', (d) => { piezaActual = d && d.id; if (piezaActual && nucleo.servidor.disponible) pedirMiniatura(piezaActual); });
nucleo.escuchar('datos:cambiaron', (d) => { if (!d || d.origen === 'fotos') { miniaturas.clear(); cargarCobertura().then(() => pedirMiniatura(piezaActual)); } });
nucleo.escuchar('servidor:estado', () => cargarCobertura());

const t = document.getElementById('t-cuerpo');
if (t) new MutationObserver(() => pintarMiniatura()).observe(t, { childList: true });
cargarCobertura();
