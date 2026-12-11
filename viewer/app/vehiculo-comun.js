import { nucleo } from './nucleo.js';

export const { h, icono, formato } = nucleo;
export const VID = '/vehiculos/1';

export function urlSegura(u) {
  if (!u || typeof u !== 'string') return null;
  if (u.startsWith('/api/v1/')) return new URL('api/v1/' + u.slice(8), document.baseURI).href;
  try {
    const x = new URL(u);
    return x.protocol === 'https:' || x.protocol === 'http:' ? x.href : null;
  } catch { return null; }
}

export function enlace(u, texto, clase = 'btn secundario') {
  const href = urlSegura(u);
  if (!href) return null;
  return h('a', { class: clase + (clase.includes('btn') ? ' veh-a' : ''), href, target: '_blank', rel: 'noopener noreferrer' }, texto);
}

export const soloDigitos = (t) => {
  const s = String(t ?? '').replace(/\D/g, '');
  return s ? Number(s) : null;
};

export function textoMeses(m) {
  if (!m) return '';
  if (m % 12 === 0) return m === 12 ? '1 año' : `${m / 12} años`;
  return m === 1 ? '1 mes' : `${m} meses`;
}

export function cadaCuanto(km, meses) {
  const partes = [];
  if (km) partes.push(formato.km(km));
  if (meses) partes.push(textoMeses(meses));
  return partes.length ? 'Cada ' + partes.join(' o ') : 'Sin pauta fija';
}

export const fr = (t) => (t ? String(t).replace(/(\d{2})-(\d{2})-(\d{4})/g, '$1\u2011$2\u2011$3') : t);

export const plural = (n, uno, varios) => `${formato.numero(n)} ${n === 1 ? uno : varios}`;

export function cargando(texto = 'Cargando…') {
  return h('p', { class: 'veh-cargando', role: 'status' }, h('span', { class: 'veh-giro', 'aria-hidden': 'true' }), texto);
}

export function errorCaja(e, reintentar) {
  return h('div', { class: 'veh-error', role: 'alert' },
    h('p', null, e && e.message ? e.message : 'No se pudo cargar.'),
    reintentar ? h('button', { class: 'btn secundario', on: { click: reintentar } }, 'Reintentar') : null);
}

export function campo({ etiqueta, control, ayuda, id }) {
  const error = h('p', { class: 'veh-campo-error', id: id + '-err', hidden: true });
  const ayudaEl = ayuda ? h('p', { class: 'veh-campo-ayuda', id: id + '-ayuda' }, ayuda) : null;
  const objetivo = control.matches('input, select, textarea') ? control : control.querySelector('input, select, textarea');
  objetivo.id = id;
  objetivo.setAttribute('aria-describedby', [ayudaEl ? id + '-ayuda' : null, id + '-err'].filter(Boolean).join(' '));
  return h('div', 'veh-campo', h('label', { for: id }, etiqueta), control, ayudaEl, error);
}

export function marcarError(envoltura, mensaje) {
  const error = envoltura.querySelector('.veh-campo-error');
  const ctl = envoltura.querySelector('input, select, textarea');
  if (mensaje) {
    error.textContent = mensaje;
    error.hidden = false;
    if (ctl) ctl.setAttribute('aria-invalid', 'true');
  } else {
    error.hidden = true;
    error.textContent = '';
    if (ctl) ctl.removeAttribute('aria-invalid');
  }
}

export function entradaKm(valor, opciones = {}) {
  const input = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', enterkeyhint: opciones.enter || 'next',
    class: 'veh-entrada', value: valor != null ? formato.numero(valor) : '', placeholder: opciones.placeholder || '' });
  input.addEventListener('input', () => {
    const n = soloDigitos(input.value);
    input.value = n == null ? '' : formato.numero(n);
  });
  return input;
}

export function elegirArchivo({ camara = false } = {}) {
  return new Promise((resolver) => {
    const input = h('input', { type: 'file', accept: camara ? 'image/*' : 'application/pdf,image/*', hidden: true });
    if (camara) input.setAttribute('capture', 'environment');
    let listo = false;
    const fin = (f) => { if (listo) return; listo = true; input.remove(); resolver(f); };
    input.addEventListener('change', () => fin(input.files && input.files[0] ? input.files[0] : null));
    input.addEventListener('cancel', () => fin(null));
    document.body.append(input);
    input.click();
  });
}

export const MAX_ARCHIVO = 25 * 1024 * 1024;

export function tamanoArchivo(bytes) {
  if (bytes == null) return '';
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024 * 1024) return Math.round(bytes / 1024) + ' KB';
  return (bytes / 1024 / 1024).toLocaleString('es-CL', { maximumFractionDigits: 1 }) + ' MB';
}

export function avisarCambio(origen, extra = {}) {
  nucleo.emitir('datos:cambiaron', { origen, ...extra });
}
