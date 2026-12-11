import { nucleo } from '../app/nucleo.js';
import modulos from '../app/modulos.js';

const arranque = nucleo.iniciar();
const visor = import('./visor.js').catch((e) => {
  console.error(e);
  const l = document.getElementById('loading');
  if (l) l.textContent = 'No se pudo cargar el visor: ' + e.message;
});
await arranque;
for (const ruta of modulos) {
  try { await import(new URL(ruta, new URL('../app/', import.meta.url)).href); } catch (e) { console.error('Módulo ' + ruta, e); }
}
await visor;
