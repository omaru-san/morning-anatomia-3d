const VIEWS = [['prioridad', 'Prioridad'], ['km', 'Kilometraje'], ['sistema', 'Sistema'], ['rutina', 'Rutina']];
const LEGACY = { yo: 'prioridad', taller: 'prioridad', pauta: 'km', extra: 'prioridad' };
const ACCIONES = [['reemplazar', 'Cambiar'], ['ajustar', 'Ajustar'], ['rotar', 'Rotar'], ['inspeccionar', 'Revisar']];
const CYCLE = 120000;

let api, M, temaById, taskById, taskJob;
let lastView = 'prioridad';
let focusJob = null;
const store = {
  get filtro() { return localStorage.getItem('mantFiltro') === 'yo' ? 'yo' : 'todo'; },
  set filtro(v) { localStorage.setItem('mantFiltro', v); },
  get km() { const n = Number(localStorage.getItem('mantKm')); return Number.isFinite(n) && n > 0 ? n : null; },
  set km(v) { if (v) localStorage.setItem('mantKm', String(v)); else localStorage.removeItem('mantKm'); },
  get severo() { return localStorage.getItem('mantSevero') === '1'; },
  set severo(v) { localStorage.setItem('mantSevero', v ? '1' : '0'); },
};

function init(a) {
  api = a;
  M = a.data.mant || { niveles: [], temas: [], plan: {}, rutina: { momentos: [] }, severo: [] };
  temaById = new Map(M.temas.map((t) => [t.id, t]));
  taskById = new Map(a.data.tareas.map((t) => [t.id, t]));
  taskJob = new Map();
  for (const t of M.temas) for (const j of t.trabajos) if (j.task_id && !taskJob.has(j.task_id)) taskJob.set(j.task_id, { tema: t, job: j });
  if (a.legacy === 'yo') store.filtro = 'yo';
}

const norm = (id) => LEGACY[id] || id;
const viewOf = (id) => String(norm(id)).split('.')[0];
const home = () => lastView;
function valid(id) {
  const [v, arg] = String(norm(id)).split('.');
  if (v === 'tema') return temaById.has(arg);
  if (v === 'km') return arg == null || (Number(arg) > 0 && Number(arg) % 7500 === 0);
  return VIEWS.some(([k]) => k === v) && arg == null;
}

const step = () => (store.severo ? 7500 : 15000);
const nivel = (n) => M.niveles.find((x) => x.id === n) || { id: n, nombre: '', corto: '', texto: '' };
const passJob = (j) => store.filtro !== 'yo' || j.quien !== 'taller';
const jobsOf = (t) => t.trabajos.filter((j) => passJob(j));
const temasShown = () => M.temas.filter((t) => jobsOf(t).length);
const piecesOf = (jobs) => [...new Set(jobs.flatMap((j) => j.entradas.map((e) => e.pieza)))].filter(api.has);
const fmt = (n) => api.fmtKm(n);

function eff(tid) {
  const p = M.plan[tid] || {};
  const sev = store.severo && p.severo_km;
  const km = sev ? p.severo_km : p.km || p.alt_km || null;
  const meses = sev ? p.severo_meses : p.meses;
  return { km, meses, first: sev ? km : p.primer_km || km, hitos: !sev && !p.km ? p.hitos_km : null, alt: !sev && !p.km && p.alt_km ? p.alt_fuente : null, p };
}
function dueAt(tid, K) {
  const e = eff(tid);
  if (e.hitos) return e.hitos.includes(((K - 1) % CYCLE) + 1);
  if (!e.km) return false;
  if (K < e.first) return false;
  const n = Math.floor((K - e.first) / e.km);
  return e.first + n * e.km > K - step();
}
function intervalText(tid) {
  const e = eff(tid);
  if (e.hitos) return 'a los ' + e.hitos.map((h) => h / 1000).join(', ') + ' mil km';
  const bits = [];
  if (e.km) bits.push(fmt(e.km));
  if (e.meses) bits.push(e.meses >= 24 && e.meses % 12 === 0 ? e.meses / 12 + ' años' : e.meses + ' meses');
  if (!bits.length) return 'según estado';
  const txt = 'cada ' + bits.join(' o ');
  return e.first > e.km ? `${txt}, desde los ${fmt(e.first)}` : txt;
}
const scheduled = (tid) => { const e = eff(tid); return Boolean(e.km || e.hitos); };
const tasksShown = () => api.data.tareas.filter((t) => taskJob.has(t.id) && passJob(taskJob.get(t.id).job));
const byLevel = (a, b) => taskJob.get(a.id).tema.criticidad - taskJob.get(b.id).tema.criticidad || (eff(a.id).km || 1e9) - (eff(b.id).km || 1e9);
function visitOf(id) {
  const arg = Number(String(id).split('.')[1]);
  if (arg > 0) return arg;
  const s = step();
  return Math.max(s, Math.ceil((store.km || 1) / s) * s);
}
const dueTasks = (K) => tasksShown().filter((t) => dueAt(t.id, K)).sort(byLevel);
const ORDEN = ['vencida', 'pronto', 'al_dia', 'sin_registro'];
function peor(ids) {
  let best = null;
  for (const id of ids) {
    const e = api.estado ? api.estado(id) : null;
    if (e && (best == null || ORDEN.indexOf(e) < ORDEN.indexOf(best))) best = e;
  }
  return best;
}
const estTema = (t) => peor(piecesOf(t.trabajos));
function stDot(e) {
  const d = api.el('span', 'dot ' + e);
  d.setAttribute('aria-hidden', 'true');
  return d;
}

function group(rawId) {
  const id = norm(rawId);
  const [v, arg] = String(id).split('.');
  let nombre = 'Mantención', ids = [];
  if (v === 'tema') {
    const t = temaById.get(arg);
    nombre = t.nombre;
    ids = piecesOf(t.trabajos);
  } else if (v === 'km') {
    nombre = 'Plan por kilometraje';
    ids = piecesOf(dueTasks(visitOf(id)).map((t) => taskJob.get(t.id).job));
  } else if (v === 'rutina') {
    nombre = 'Rutina del dueño';
    ids = [...new Set(M.rutina.momentos.flatMap((m) => m.items.flatMap((i) => i.piezas || [])))].filter(api.has);
  } else {
    nombre = v === 'sistema' ? 'Mantención por sistema' : 'Mantención por prioridad';
    ids = piecesOf(temasShown().flatMap(jobsOf));
  }
  if (v !== 'tema') lastView = v;
  return { kind: 'maint', id, nombre, ids };
}

function chips(add, g) {
  const cur = g && g.kind === 'maint' ? viewOf(g.id) : null;
  for (const [k, name] of VIEWS) add(name, cur === k || (cur === 'tema' && lastView === k), () => api.open(k));
}

function check(text, checked, onChange) {
  const lab = api.el('label', 'mt-check');
  const cb = api.el('input');
  cb.type = 'checkbox';
  cb.checked = checked;
  cb.addEventListener('change', () => onChange(cb.checked));
  lab.append(cb, api.el('span', null, text));
  return lab;
}
const soloYo = (id) => check('Solo lo que puedo hacer yo', store.filtro === 'yo', (on) => { store.filtro = on ? 'yo' : 'todo'; api.open(id, true); });
function head(text, n, count) {
  const h = api.el('div', 'mt-head' + (n ? ' l' + n : ''));
  h.append(api.el('b', null, text));
  if (count != null) h.append(api.el('span', null, String(count)));
  if (n) h.title = nivel(n).texto;
  return h;
}
function chip(t, label, onClick) {
  const b = api.btn(label || t.corto || t.nombre, onClick || (() => api.open('tema.' + t.id)), 'mt-chip l' + t.criticidad);
  const e = estTema(t);
  if (e) b.prepend(stDot(e));
  b.title = t.impacto;
  b.setAttribute('aria-label', `${label || t.nombre}. ${nivel(t.criticidad).nombre}`);
  return b;
}
function grid(chips) {
  const g = api.el('div', 'mt-chips');
  g.append(...chips);
  return g;
}
function legend() {
  const l = api.el('div', 'mt-legend');
  for (const lv of M.niveles) {
    const item = api.el('span', 'l' + lv.id, lv.corto);
    item.title = lv.texto;
    l.append(item);
  }
  return l;
}

function renderPrioridad(body, g) {
  const temas = temasShown();
  api.setSub('De lo más crítico a lo menos. Toca un tema para ver qué hacer.');
  for (const lv of M.niveles) {
    const rows = temas.filter((t) => t.criticidad === lv.id);
    if (rows.length) body.append(head(`${lv.id}. ${lv.nombre}`, lv.id), grid(rows.map((t) => chip(t))));
  }
  body.append(soloYo(g.id));
}

function renderSistema(body, g) {
  const temas = temasShown();
  api.setSub('Los mismos temas, por parte del auto. El color indica la prioridad.');
  for (const f of api.data.familias) {
    const rows = temas.filter((t) => f.sistemas.includes(t.sistema)).sort((a, b) => a.criticidad - b.criticidad);
    if (rows.length) body.append(head(f.nombre), grid(rows.map((t) => chip(t))));
  }
  body.append(legend(), soloYo(g.id));
}

function shortInterval(tid) {
  const e = eff(tid);
  if (e.hitos) return e.hitos.map((h) => h / 1000).join(' y ') + ' mil km';
  return e.km ? 'cada ' + fmt(e.km) : '';
}
function taskRow(t) {
  const { tema, job } = taskJob.get(t.id);
  const row = api.btn('', () => { focusJob = job.id; api.open('tema.' + tema.id); }, 'row mt-row');
  const left = api.el('span', 'mt-main');
  left.append(levelDot(tema.criticidad), api.el('span', null, t.nombre));
  const e = peor(job.entradas.map((x) => x.pieza));
  if (e) left.append(stDot(e));
  row.append(left, api.el('span', 'tag', shortInterval(t.id)));
  return row;
}
function levelDot(n) {
  const d = api.el('span', 'mt-dot l' + n);
  d.setAttribute('aria-hidden', 'true');
  return d;
}

function renderKm(body, g) {
  const K = visitOf(g.id), s = step(), odo = store.km;
  const form = api.el('form', 'mt-odo');
  const lab = api.el('label', null, 'Mi auto va en');
  const input = api.el('input');
  input.type = 'text';
  input.inputMode = 'numeric';
  input.placeholder = '98.500';
  input.value = odo ? odo.toLocaleString('es-CL') : '';
  input.id = 'mt-km';
  lab.htmlFor = 'mt-km';
  const ok = api.el('button', null, 'OK');
  ok.type = 'submit';
  form.append(lab, input, api.el('span', null, 'km'), ok);
  form.addEventListener('submit', (ev) => {
    ev.preventDefault();
    const n = Number(input.value.replace(/\D/g, ''));
    store.km = n > 0 && n < 2000000 ? n : null;
    api.open('km', true);
  });

  const nav = api.el('div', 'mt-visit');
  const prev = api.btn('‹', () => api.open('km.' + (K - s), true));
  prev.disabled = K - s < s;
  prev.setAttribute('aria-label', 'Visita anterior: ' + fmt(K - s));
  const next = api.btn('›', () => api.open('km.' + (K + s), true));
  next.setAttribute('aria-label', 'Visita siguiente: ' + fmt(K + s));
  const mid = api.el('div', 'mt-now');
  const diff = odo ? K - odo : null;
  mid.append(api.el('small', null, 'Visita de los'), api.el('b', null, fmt(K)));
  if (diff != null) mid.append(api.el('span', diff < 0 ? 'late' : null, diff === 0 ? 'Te toca ahora' : diff > 0 ? `Faltan ${fmt(diff)}` : `Pasó hace ${fmt(-diff)}`));
  nav.append(prev, mid, next);
  body.append(form, nav);

  const due = dueTasks(K);
  const mine = due.filter((t) => taskJob.get(t.id).job.quien !== 'taller').length;
  api.setSub(due.length ? `${due.length} trabajos en esta visita · ${mine} puedes hacerlos tú` : 'Nada programado en esta visita');
  for (const [accion, verbo] of ACCIONES) {
    const tasks = due.filter((t) => (M.plan[t.id].accion || 'inspeccionar') === accion);
    if (!tasks.length) continue;
    const chips = tasks.map((t) => {
      const { tema, job } = taskJob.get(t.id);
      return chip(tema, M.plan[t.id].corto, () => { focusJob = job.id; api.open('tema.' + tema.id); });
    });
    body.append(head(verbo, null, chips.length), grid(chips));
  }
  body.append(legend());

  const sev = check('Uso exigente: intervalos más cortos', store.severo, (on) => { store.severo = on; api.open('km', true); });
  body.append(api.more('Ajustes', soloYo(g.id), sev, M.severo.length ? api.txt('Cuenta como uso exigente: ' + M.severo.join(' · ').toLowerCase() + '.', 'text mt-note') : null,
    api.txt('Vale lo que ocurra primero entre kilómetros y tiempo. La pauta del manual llega a 120.000 km; después se repite.', 'text mt-note')));

  const buckets = new Map();
  for (const t of tasksShown().sort(byLevel)) {
    const key = scheduled(t.id) ? intervalText(t.id) : 'sin kilometraje fijo: se revisan seguido';
    if (!buckets.has(key)) buckets.set(key, { km: eff(t.id).km || (eff(t.id).hitos || [1e9])[0], rows: [] });
    buckets.get(key).rows.push(t);
  }
  const all = [];
  for (const [key, b] of [...buckets].sort((a, b) => a[1].km - b[1].km)) {
    all.push(api.lbl(key[0].toUpperCase() + key.slice(1)));
    for (const t of b.rows) all.push(taskRow(t));
  }
  body.append(api.more('Toda la pauta, por intervalo', ...all));
}

function renderRutina(body) {
  api.setSub('Miradas de pocos minutos que haces tú, sin herramientas.');
  for (const m of M.rutina.momentos) {
    body.append(head(m.nombre));
    for (const it of m.items) {
      const t = temaById.get(it.tema);
      const ids = (it.piezas || []).filter(api.has);
      const row = api.btn('', () => (ids.length === 1 ? api.selectPart(ids[0], { tab: 'mant' }) : api.open('tema.' + it.tema)), 'row mt-row');
      if (ids[0]) row.dataset.pid = ids[0];
      const left = api.el('span', 'mt-main');
      left.append(levelDot(t ? t.criticidad : 4), api.el('span', null, it.texto));
      row.append(left);
      body.append(row);
    }
  }
  body.append(legend());
  if (M.rutina.fuente) body.append(api.el('div', 'mt-src', 'Fuente: ' + M.rutina.fuente));
}

function jobBlock(j) {
  const d = api.el('details', 'mt-job');
  d.dataset.job = j.id;
  const sum = api.el('summary');
  sum.append(api.el('span', null, j.nombre));
  const side = [j.task_id ? shortInterval(j.task_id) : '', j.quien === 'mixto' ? 'parte en taller' : ''].filter(Boolean).join(' · ');
  if (side) sum.append(api.el('span', 'tag', side));
  d.append(sum);
  const inner = api.el('div');
  d.append(inner);
  let filled = false;
  d.addEventListener('toggle', () => {
    if (!d.open || filled) return;
    filled = true;
    const entries = j.entradas.filter((e) => api.has(e.pieza));
    if (entries.length > 1) {
      inner.append(api.lbl(j.uniforme ? 'En qué piezas' : 'Elige la pieza'));
      const box = api.el('div', 'mt-pieces');
      for (const e of entries) {
        const b = api.btn('', () => api.selectPart(e.pieza, { tab: 'mant' }));
        b.dataset.pid = e.pieza;
        const st = api.estado ? api.estado(e.pieza) : null;
        if (st) b.append(stDot(st));
        b.append(api.info(e.pieza).nombre);
        if (!j.uniforme && j.quien === 'mixto') b.append(api.el('small', 'mt-' + e.quien, e.quien === 'yo' ? 'tú' : 'taller'));
        box.append(b);
      }
      inner.append(box);
    }
    const e0 = entries[0];
    const m = e0 && api.maintOf(e0.pieza)[e0.i];
    if (m && (j.uniforme || entries.length === 1)) {
      inner.append(api.renderMaint(m));
      if (entries.length === 1) inner.append(api.btn(`Ver en el auto: ${api.info(e0.pieza).nombre} ›`, () => api.selectPart(e0.pieza, { tab: 'mant' }), 'secondary'));
    }
  });
  return d;
}

function renderTema(body, g) {
  const t = temaById.get(String(g.id).split('.')[1]);
  api.setSub(api.sysOf(t.sistema).nombre);
  const why = api.el('div', 'mt-impact l' + t.criticidad);
  why.append(api.el('b', null, nivel(t.criticidad).nombre), api.el('span', null, t.impacto));
  body.append(why);
  const est = estTema(t);
  if (est) {
    const p = api.el('p', 'mt-estado');
    p.append(api.el('span', 'pastilla ' + est, { vencida: 'Vencida', pronto: 'Pronto', al_dia: 'Al día', sin_registro: 'Sin registro' }[est]));
    body.append(p);
  }
  const order = (a, b) => ((a.task_id && eff(a.task_id).km) || 1e9) - ((b.task_id && eff(b.task_id).km) || 1e9);
  const mine = t.trabajos.filter((j) => j.quien !== 'taller').sort(order);
  const shop = t.trabajos.filter((j) => j.quien === 'taller').sort(order);
  if (mine.length) body.append(head('Lo haces tú', null, mine.length), ...mine.map(jobBlock));
  if (shop.length) body.append(head('En taller', null, shop.length), ...shop.map(jobBlock));
  const target = focusJob || (t.trabajos.length === 1 ? t.trabajos[0].id : null);
  focusJob = null;
  if (target) {
    const d = body.querySelector(`details[data-job="${CSS.escape(target)}"]`);
    if (d) { d.open = true; requestAnimationFrame(() => d.scrollIntoView({ block: 'nearest' })); }
  }
}

function render(body, g) {
  const v = viewOf(g.id);
  if (v === 'tema') return renderTema(body, g);
  if (v === 'km') return renderKm(body, g);
  if (v === 'rutina') return renderRutina(body, g);
  if (v === 'sistema') return renderSistema(body, g);
  return renderPrioridad(body, g);
}

function resumen(g) {
  const v = viewOf(g.id);
  const temaItem = (t, label, fn) => ({ label: label || t.corto || t.nombre, estado: estTema(t), fn: fn || (() => api.open('tema.' + t.id)) });
  if (v === 'tema') {
    const t = temaById.get(String(g.id).split('.')[1]);
    const ids = piecesOf(t.trabajos);
    const tuyos = t.trabajos.filter((j) => j.quien !== 'taller').length;
    return { sub: `${api.sysOf(t.sistema).nombre} · ${nivel(t.criticidad).nombre}`, linea: t.impacto, ids,
      accion: `Qué hacer (${t.trabajos.length})`, titulo: tuyos ? `${tuyos} de ${t.trabajos.length} los puedes hacer tú` : 'Sus piezas',
      items: ids.map((id) => ({ label: api.info(id).nombre, pid: id, estado: api.estado ? api.estado(id) : null, fn: () => api.selectPart(id, { tab: 'mant' }) })) };
  }
  if (v === 'km') {
    const K = visitOf(g.id), odo = store.km, due = dueTasks(K);
    const diff = odo ? K - odo : null;
    return { sub: `Visita de los ${fmt(K)}` + (diff == null ? '' : diff === 0 ? ' · te toca ahora' : diff > 0 ? ` · faltan ${fmt(diff)}` : ` · pasó hace ${fmt(-diff)}`),
      linea: due.length ? `${due.length} trabajos en esta visita.` : 'Nada programado en esta visita.', accion: 'Ver la visita y la pauta', titulo: 'En esta visita',
      items: due.map((t) => { const { tema, job } = taskJob.get(t.id); return temaItem(tema, M.plan[t.id].corto || t.nombre, () => { focusJob = job.id; api.open('tema.' + tema.id); }); }) };
  }
  if (v === 'rutina') {
    const temas = [...new Set(M.rutina.momentos.flatMap((m) => m.items.map((i) => i.tema)))].map((id) => temaById.get(id)).filter(Boolean);
    return { sub: 'Miradas de pocos minutos que haces tú', linea: M.rutina.momentos.map((m) => m.nombre).join(' · '), accion: 'Ver la rutina', titulo: null,
      items: temas.map((t) => temaItem(t)) };
  }
  const temas = temasShown().sort((a, b) => a.criticidad - b.criticidad);
  return { sub: v === 'sistema' ? 'Los temas por parte del auto' : 'De lo más crítico a lo menos', linea: null, accion: 'Ver todos los temas', titulo: null,
    items: temas.map((t) => temaItem(t)) };
}

export const Mant = { init, home, valid, group, chips, render, resumen };
