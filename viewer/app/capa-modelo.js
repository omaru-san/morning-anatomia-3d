import { nucleo } from './nucleo.js';

let ultimo = null;
let enCurso = null;

async function pedir() {
  const { disponible } = await nucleo.backend();
  if (!disponible) { ultimo = null; return null; }
  const r = await nucleo.api('GET', '/vehiculos/1/modelo');
  ultimo = r && Array.isArray(r.piezas) ? r : { piezas: [] };
  return ultimo;
}

async function estados() {
  if (!enCurso) enCurso = pedir().finally(() => { enCurso = null; });
  const r = await enCurso;
  if (!r) return {};
  const m = new Map();
  for (const p of r.piezas) if (nucleo.ESTADOS.includes(p.estado)) m.set(p.pieza_id, p.estado);
  return m;
}

export const modeloPieza = (id) => (ultimo ? ultimo.piezas.find((p) => p.pieza_id === id) || null : null);
export const modelo = () => ultimo;

nucleo.registrarCapaEstado(estados);
nucleo.escuchar('servidor:estado', () => nucleo.refrescarCapaEstado());
