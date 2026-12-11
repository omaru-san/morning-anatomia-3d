import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { computeBoundsTree, disposeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';
import { Mant } from '../mant.js';
import { nucleo } from '../app/nucleo.js';

THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree;
THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree;
THREE.Mesh.prototype.raycast = acceleratedRaycast;

const $ = (id) => document.getElementById(id);
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const params = new URLSearchParams(location.search);
const canvas = $('view');
let activo = true, pedido = false, arrancado = false, ultima = 0;
function pedir() { if (!activo || pedido || !arrancado) return; pedido = true; requestAnimationFrame(frame); }
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
const coarse = matchMedia('(pointer: coarse)').matches;
renderer.setPixelRatio(Math.min(devicePixelRatio, coarse ? 1.5 : 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0e13);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.add(new THREE.HemisphereLight(0xdfeaff, 0x1a1f28, 0.6));
const key = new THREE.DirectionalLight(0xffffff, 1.6);
key.position.set(-3, 5, 4);
scene.add(key);

const UP = new THREE.Vector3(0, 1, 0);
const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, -50, 100);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.12;
controls.zoomSpeed = 1.4;
controls.minZoom = 0.5;
controls.maxZoom = 80;
controls.zoomToCursor = true;

const VIEW = 2.6;
const lineMats = [];
const wideQuery = matchMedia('(min-width: 900px) and (min-height: 560px), (orientation: landscape) and (max-height: 559px)');
const wide = () => wideQuery.matches;
function resize() {
  const w = innerWidth, h = innerHeight, a = w / h;
  renderer.setSize(w, h, false);
  camera.left = -VIEW * a; camera.right = VIEW * a; camera.top = VIEW; camera.bottom = -VIEW;
  camera.updateProjectionMatrix();
  for (const m of lineMats) m.resolution.set(w, h);
  pedir();
}
resize();

function xrayMaterial(color, strength) {
  return new THREE.ShaderMaterial({
    uniforms: { uColor: { value: color }, uOpacity: { value: 1 }, uStrength: { value: strength } },
    vertexShader: 'varying vec3 vN; void main(){ vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 uColor; uniform float uOpacity; uniform float uStrength; varying vec3 vN; void main(){ float f = 1.0 - abs(normalize(vN).z); float a = mix(0.02, 0.55, pow(f, 1.6)) * uStrength * uOpacity; gl_FragColor = vec4(uColor, a); }',
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
}
const ghost = new THREE.MeshBasicMaterial({ color: 0x6f86a6, transparent: true, opacity: 0.06, depthWrite: false });
const soft = new THREE.MeshBasicMaterial({ color: 0x5cc8ff, transparent: true, opacity: 0.26, depthWrite: false });
const ctxMat = new THREE.MeshBasicMaterial({ color: 0x9fc0e6, transparent: true, opacity: 0.16, depthWrite: false });
const COL = { need: 0xffa630, by: 0x4fdc8c, carry: 0x3fbf9f, sel: 0x5cc8ff };
function tint(color, opacity, depthWrite) {
  return new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.35, roughness: 0.6, metalness: 0,
    transparent: opacity < 1, opacity, depthWrite: Boolean(depthWrite) });
}
function stencilSel(m) {
  m.transparent = true;
  m.depthWrite = true;
  m.stencilWrite = true;
  m.stencilRef = 1;
  m.stencilFunc = THREE.AlwaysStencilFunc;
  m.stencilZPass = THREE.ReplaceStencilOp;
  m.polygonOffset = true;
  m.polygonOffsetFactor = -2;
  m.polygonOffsetUnits = -2;
  return m;
}
const TINT = {
  need: tint(COL.need, 0.32), by: tint(COL.by, 0.28), needPart: tint(COL.need, 0.6, true), byPart: tint(COL.by, 0.55, true),
  carry: tint(COL.carry, 0.45), sel: stencilSel(tint(COL.sel, 0.9, true)),
  needFaint: tint(COL.need, 0.12), byFaint: tint(COL.by, 0.1),
};
const openMat = new THREE.MeshBasicMaterial({ color: 0xb8c4d4, transparent: true, opacity: 0.14, depthWrite: false });
const openSel = tint(COL.sel, 0.26);
const xsel = new THREE.MeshBasicMaterial({ color: COL.sel, transparent: true, opacity: 0.55, depthWrite: false, depthFunc: THREE.GreaterDepth,
  stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc, stencilZPass: THREE.KeepStencilOp });
const outlineMats = [];
function outlineMaterial(color, px) {
  const m = new THREE.ShaderMaterial({
    uniforms: { uColor: { value: new THREE.Color(color) }, uThick: { value: 0.004 }, uOpacity: { value: 0.95 } },
    vertexShader: 'uniform float uThick; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vec3 n = normalize(mat3(modelMatrix) * normal); w.xyz += n * uThick; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform vec3 uColor; uniform float uOpacity; void main(){ gl_FragColor = vec4(uColor, uOpacity); }',
    side: THREE.BackSide, transparent: true, depthWrite: false,
  });
  m.userData.px = px;
  outlineMats.push(m);
  return m;
}
const ST_MARCA = ['vencida', 'pronto', 'al_dia'];
const ST_LINE = { vencida: outlineMaterial(0xff4d5e, 1.6), pronto: outlineMaterial(0xffc53d, 1.6), al_dia: outlineMaterial(0x3ee08f, 1.6) };
const OUTLINE = { need: outlineMaterial(COL.need, 2.5), by: outlineMaterial(COL.by, 2.5), hover: outlineMaterial(0xffffff, 3.5) };
const hoverFill = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.3, depthWrite: false,
  polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
const PANEL_COLORS = [0x4f9fe0, 0xe0834f, 0x5cc8a0, 0xd9c75a, 0xb07ee0, 0xe05f7d, 0x7fb2ff, 0x9fd86a, 0xe0a6d0, 0x6fd6e0];
const panelMats = new Map();

const FLOW = {
  aire: ['Aire', 0x9fd8ff], combustible: ['Combustible', 0xffb347], refrigerante: ['Refrigerante', 0x4fe0c0],
  aceite: ['Aceite', 0xe0b040], electricidad: ['Electricidad', 0xffe14d], fuerza: ['Fuerza', 0xff7a59],
  gases: ['Gases de escape', 0xc0c4cc], liquido_frenos: ['Líquido de frenos', 0xff5c8a],
  refrigerante_ac: ['Gas del aire acondicionado', 0x7fb2ff], senal: ['Señal eléctrica', 0xc48bff],
};
const DIFF = { basica: ['Básica', 'ok'], intermedia: ['Intermedia', 'mid'], avanzada: ['Avanzada', 'bad'], taller: ['Solo taller', 'bad'] };
const REL = {
  alimenta: 'Alimenta a', recibe_de: 'Recibe de', accionada_por: 'Accionada por', acciona: 'Acciona',
  montada_en: 'Montada en', sostiene: 'Sostiene', controla: 'Controla', controlada_por: 'Controlada por',
  mide: 'Mide', protege: 'Protege', conecta_con: 'Conectada con',
};
const NEED_REL = new Set(['recibe_de', 'accionada_por', 'controlada_por']);
const NEED_LIKE = new Set(['recibe_de', 'accionada_por', 'controlada_por', 'montada_en']);
const ESTADO = {
  siempre: ['Siempre', '∞'], contacto: ['Con la llave en contacto', '1'], arranque: ['Al dar arranque', '2'],
  motor_en_marcha: ['Con el motor andando', '3'], motor_caliente: ['Con el motor caliente', '3'],
  en_movimiento: ['Con el auto en movimiento', '4'], al_frenar: ['Al frenar', '5'], al_girar: ['Al girar el volante', '5'],
  al_embragar: ['Al pisar el embrague', '4'], a_demanda: ['Cuando lo enciendes', '5'], segun_condicion: ['Solo si pasa algo', '!'],
};
const SYS_ESTADO = {
  engine: 'motor_en_marcha', intake: 'motor_en_marcha', exhaust: 'motor_en_marcha', fuel: 'motor_en_marcha',
  ignition: 'motor_en_marcha', cooling: 'motor_en_marcha', lubrication: 'motor_en_marcha', transmission: 'en_movimiento',
  axles: 'en_movimiento', suspension_front: 'en_movimiento', suspension_rear: 'en_movimiento', steering: 'al_girar',
  brakes: 'al_frenar', wheels: 'en_movimiento', electrical: 'siempre', electronics: 'contacto', hvac: 'a_demanda',
  lighting: 'a_demanda', body: 'siempre', exterior: 'siempre',
};
const PUEDO = {
  si: ['Sí, puedes seguir', 'ok', 'No urge: revísalo en la próxima mantención.', 'Sigue'],
  con_cuidado: ['Con cuidado', 'mid', 'Puedes llegar a destino o al taller, pero revísalo pronto.', 'Cuidado'],
  no: ['No, detente', 'bad', 'Detente en un lugar seguro o no partas: hay riesgo para ti o para el motor.', 'Detente'],
};
const STAGES = [
  { nombre: 'Auto apagado', corto: 'Apagado', estados: ['siempre'],
    texto: 'Sin la llave puesta. Solo trabaja lo que tiene que estar siempre listo, como la batería, que guarda la carga para partir.' },
  { nombre: 'Llave en contacto', corto: 'Contacto', estados: ['contacto'],
    texto: 'Giras la llave a ON sin hacer partir el motor: se encienden las luces del tablero y el computador del motor despierta y revisa todo.' },
  { nombre: 'Arranque', corto: 'Arranque', estados: ['arranque'],
    texto: 'Giras la llave hasta el fondo: el motor de arranque hace girar el motor hasta que parte solo. Dura uno o dos segundos.' },
  { nombre: 'Motor andando', corto: 'Motor andando', estados: ['motor_en_marcha', 'motor_caliente'],
    texto: 'Sueltas la llave y el motor sigue solo: quema bencina, el alternador carga la batería y circulan el aceite y el refrigerante. Algunas piezas esperan a que el motor se caliente.' },
  { nombre: 'En movimiento', corto: 'En movimiento', estados: ['en_movimiento', 'al_embragar'],
    texto: 'Pisas el embrague, pasas un cambio y el auto avanza: la caja, los ejes, las ruedas y la suspensión entran a trabajar.' },
  { nombre: 'Al frenar, girar y usar', corto: 'Frenar, girar, usar', estados: ['al_frenar', 'al_girar', 'a_demanda', 'segun_condicion'],
    texto: 'Lo que trabaja solo cuando haces algo o cuando pasa algo: frenar, girar el volante, encender luces o el aire, o un choque que activa los airbags.' },
];
const PANEL_WORDS = {
  hood: ['Capó', 'm'], bonnet: ['Capó', 'm'], door: ['Puerta', 'f'], fender: ['Tapabarro', 'm'], bumper: ['Parachoques', 'm'],
  roof: ['Techo', 'm'], tailgate: ['Portalón', 'm'], hatch: ['Portalón', 'm'], quarter: ['Costado trasero', 'm'],
  mirror: ['Espejo', 'm'], grille: ['Parrilla', 'f'], sill: ['Zócalo', 'm'], rocker: ['Zócalo', 'm'], pillar: ['Pilar', 'm'],
  windshield: ['Parabrisas', 'm'], window: ['Vidrio', 'm'], glass: ['Vidrio', 'm'], spoiler: ['Alerón', 'm'],
  cowl: ['Rejilla del parabrisas', 'f'], panel: ['Panel', 'm'], handle: ['Manilla', 'f'], skirt: ['Faldón', 'm'],
};
const MODS = {
  front: ['delantero', 'delantera'], rear: ['trasero', 'trasera'], left: ['izquierdo', 'izquierda'],
  right: ['derecho', 'derecha'], upper: ['superior', 'superior'], lower: ['inferior', 'inferior'],
};
const CAM_VIEWS = {
  frente: new THREE.Vector3(-1, 0.12, 0), costado: new THREE.Vector3(0, 0.1, 1), atras: new THREE.Vector3(1, 0.12, 0),
  arriba: new THREE.Vector3(0.04, 1, 0), abajo: new THREE.Vector3(0.04, -1, 0),
};
for (const v of Object.values(CAM_VIEWS)) v.normalize();

const parts = new Map();
const xrayMats = [];
const roots = [];
let data, home, sceneBox, carCenter, allIds = [];
const state = { mode: 'sistemas', group: null, part: null, trail: [], tab: 'ficha', step: null, playing: false, stepClock: 0 };
const VIS_DEF = { carroceria: true, rx: true, opCarroceria: 50, opResto: 30, need: true, by: true, intNeed: 70, intBy: 70, lineas: 60, etiquetas: true };
function leerVista() {
  try { const v = JSON.parse(localStorage.getItem('visor.vista') || 'null'); if (v && typeof v === 'object') return v; } catch {}
  const o = {};
  if (localStorage.getItem('verNecesita') === '0') o.need = false;
  if (localStorage.getItem('verLoNecesitan') === '0') o.by = false;
  if (localStorage.getItem('verRayosX') === '0') o.rx = false;
  return o;
}
let vis = { ...VIS_DEF, ...leerVista() };
const guardarVista = () => localStorage.setItem('visor.vista', JSON.stringify(vis));
const show = { get need() { return vis.need; }, get by() { return vis.by; }, get rx() { return vis.rx; } };
let exploded = 0;
const sheetOpen = () => Boolean(state.part || state.group);

const loader = new GLTFLoader();
const draco = new DRACOLoader();
draco.setDecoderPath(new URL('../vendor/three-0.160.0/addons/libs/draco/gltf/', import.meta.url).href);
draco.setDecoderConfig({ type: 'wasm' });
loader.setDRACOLoader(draco);

const [gltf, json] = await Promise.all([
  loader.loadAsync('assets/morning_ta.glb', (e) => {
    if (e.total) $('loading').textContent = `Cargando modelo… ${Math.round(100 * e.loaded / e.total)} %`;
  }),
  fetch('assets/app.json').then((r) => r.json()),
]).catch((err) => { $('loading').textContent = 'No se pudo cargar el modelo: ' + err.message; throw err; });
data = json;

function panelInfo(id) {
  const toks = (id.split('.')[1] || id).split(/[_.]/);
  let noun = null, gender = 'm';
  for (const t of toks) if (PANEL_WORDS[t]) { noun = t; gender = PANEL_WORDS[t][1]; break; }
  const words = [];
  for (const t of toks) {
    if (t === noun) continue;
    if (MODS[t]) words.push(MODS[t][gender === 'f' ? 1 : 0]);
    else if (!PANEL_WORDS[t] && !/^\d+$/.test(t) && t !== 'panel') words.push(t);
  }
  const base = noun ? PANEL_WORDS[noun][0] : 'Panel';
  return { type: noun || toks[0], nombre: [base, ...words].join(' ') };
}

const info = (id) => data.piezas[id] || {
  nombre: (parts.get(id) && parts.get(id).nombre) || (id.startsWith('exterior.') ? panelInfo(id).nombre : id),
  descripcion: '', ubicacion: '', sistema: id.split('.')[0],
};
const sysOf = (id) => data.sistemas.find((s) => s.id === id) || { id, nombre: id === 'exterior' ? 'Carrocería exterior' : id, familia: 'confort' };
const famOf = (id) => data.familias.find((f) => f.id === id);
const zoneName = (id) => (data.zonas.find((z) => z.id === id) || { nombre: id }).nombre;
const known = (id) => Boolean(id && (data.piezas[id] || parts.has(id)));
const knownSys = (id) => data.sistemas.some((s) => s.id === id);

function addModel(root) {
  if (!root.parent) scene.add(root);
  root.updateMatrixWorld(true);
  roots.push(root);
  root.traverse((o) => {
    const id = o.userData.part_id;
    if (!id || parts.has(id)) return;
    const meshes = [];
    o.traverse((m) => { if (m.isMesh) meshes.push(m); });
    const isShell = id === 'body.shell';
    const isPanel = o.userData.panel === true || id.startsWith('exterior.');
    for (const m of meshes) {
      if (m.material.userData && m.material.userData.xray) {
        const mat = xrayMaterial(m.material.color.clone(), isShell ? 1 : 1.4);
        xrayMats.push(mat);
        m.material = mat;
        m.renderOrder = 10;
      }
      m.userData.base = m.material;
      m.userData.ro = m.renderOrder;
      m.userData.pid = id;
      if (!isShell) m.geometry.computeBoundsTree();
    }
    const box = new THREE.Box3().setFromObject(o);
    const size = box.getSize(new THREE.Vector3());
    const pinv = new THREE.Matrix3().setFromMatrix4(o.parent ? o.parent.matrixWorld : new THREE.Matrix4()).invert();
    const nombre = o.userData.nombre || o.userData.nombre_es || null;
    parts.set(id, { id, object: o, meshes, isShell, isPanel, nombre, panelType: isPanel ? panelInfo(id).type : null, box,
      center: box.getCenter(new THREE.Vector3()), size, half: size.clone().multiplyScalar(0.5), rad: size.length() / 2, vol: size.x * size.y * size.z,
      pinv, basePos: o.position.clone(), offset: new THREE.Vector3(), goal: new THREE.Vector3(), dir: new THREE.Vector3(), mode: 0 });
  });
  sceneBox = new THREE.Box3();
  for (const r of roots) sceneBox.expandByObject(r);
  carCenter = sceneBox.getCenter(new THREE.Vector3());
  allIds = [...new Set([...Object.keys(data.piezas), ...parts.keys()])].filter((id) => id !== 'body.shell');
  estadoCache.clear();
}
const estadoCache = new Map();
addModel(gltf.scene);
const hasPanels = () => [...parts.values()].some((p) => p.isPanel);

const isoDir = new THREE.Vector3(-1, 0.9, 1.2).normalize();
home = { dir: isoDir.clone() };
controls.target.copy(carCenter);
camera.position.copy(carCenter).addScaledVector(isoDir, 20);

const tasksByPart = new Map();
for (const t of data.tareas) for (const id of t.part_ids) {
  if (!tasksByPart.has(id)) tasksByPart.set(id, []);
  tasksByPart.get(id).push(t);
}
const taskById = new Map(data.tareas.map((t) => [t.id, t]));

function maintOf(id) {
  const p = info(id);
  const out = [];
  const seen = new Set();
  for (const m of p.mantenciones || []) {
    out.push({ ...m, task: m.task_id ? taskById.get(m.task_id) : null });
    if (m.task_id) seen.add(m.task_id);
  }
  for (const t of tasksByPart.get(id) || []) if (!seen.has(t.id)) out.push({ nombre: t.nombre, task: t });
  return out;
}
const needsShop = (m) => Boolean(m.requiere_taller) || m.dificultad === 'taller';
const hard = (m) => needsShop(m) || m.dificultad === 'avanzada';

function estadoOf(id) {
  if (estadoCache.has(id)) return estadoCache.get(id);
  const p = info(id);
  const own = p.simple && p.simple.cuando_funciona && p.simple.cuando_funciona.estado;
  const sys = sysOf(p.sistema).simple;
  const e = (ESTADO[own] && own) || (sys && sys.cuando_funciona && ESTADO[sys.cuando_funciona.estado] && sys.cuando_funciona.estado) || SYS_ESTADO[p.sistema] || 'siempre';
  estadoCache.set(id, e);
  return e;
}
function stageSets(k) {
  const active = new Set();
  for (let i = 0; i <= k; i++) for (const e of STAGES[i].estados) if (e !== 'arranque' || i === k) active.add(e);
  const fresh = new Set(STAGES[k].estados);
  return { active, fresh };
}

function makeGroup(kind, id) {
  if (kind === 'family') {
    const f = famOf(id);
    return { kind, id, nombre: f.nombre, ids: allIds.filter((p) => f.sistemas.includes(info(p).sistema)) };
  }
  if (kind === 'system') return { kind, id, nombre: sysOf(id).nombre, ids: allIds.filter((p) => info(p).sistema === id) };
  if (kind === 'zone') return { kind, id, nombre: zoneName(id), ids: allIds.filter((p) => info(p).zona === id) };
  if (kind === 'stage') {
    const k = Math.max(0, Math.min(STAGES.length - 1, Number(id) || 0));
    const { active, fresh } = stageSets(k);
    const ids = allIds.filter((p) => active.has(estadoOf(p)) && !(parts.get(p) || {}).isPanel);
    return { kind, id: k, nombre: `${k + 1}. ${STAGES[k].nombre}`, ids, fresh: new Set(ids.filter((p) => fresh.has(estadoOf(p)))) };
  }
  if (kind === 'set') return { kind, id, nombre: setNames.get(id) || 'Selección', ids: String(id).split(',').filter(known) };
  return Mant.group(id);
}

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}
function btn(label, onClick, cls) {
  const b = el('button', cls, label);
  b.type = 'button';
  b.addEventListener('click', onClick);
  return b;
}
const byName = (a, b) => info(a).nombre.localeCompare(info(b).nombre, 'es');
const fmtKm = (n) => n.toLocaleString('es-CL') + ' km';
const clip = (s, n) => (s && s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s || '');
function fmtInterval(r) {
  const bits = [];
  if (r.km) bits.push(fmtKm(r.km));
  if (r.meses) bits.push(r.meses + ' meses');
  return bits.length ? 'cada ' + bits.join(' o ') : 'sin intervalo definido';
}
function mainInterval(t) {
  const normal = t.intervalos.filter((r) => r.uso === 'normal');
  return normal.find((r) => (r.fuente || '').includes('manual del propietario TA')) || normal[0] || t.intervalos[0];
}

function partLinks(id) {
  const p = info(id), sp = p.simple || {};
  const need = [], by = [], seen = new Set([id]);
  const add = (list, nid, why) => { if (!nid || seen.has(nid) || !known(nid)) return; seen.add(nid); list.push({ id: nid, why: why || '' }); };
  for (const n of sp.necesita || []) add(need, n.id, n.por_que);
  for (const n of p.lo_necesitan || []) add(by, n.id, n.por_que);
  for (const r of p.relacionadas || []) add(NEED_LIKE.has(r.relacion) ? need : by, r.id, [REL[r.relacion] || r.relacion, r.nota].filter(Boolean).join(': '));
  return { need, by };
}
function sysLinks(sid) {
  const s = sysOf(sid), sp = s.simple || {};
  const ok = (x) => x && x !== sid && knownSys(x);
  const need = [], by = [], seen = new Set([sid]);
  const add = (list, x, why) => { if (!ok(x) || seen.has(x)) return; seen.add(x); list.push({ sistema: x, why: why || '' }); };
  for (const n of sp.necesita || []) add(need, n.sistema, n.por_que);
  const byWhy = new Map((s.lo_necesitan || []).map((n) => [n.sistema, n.por_que]));
  for (const c of sp.conecta_con || []) add(by, c.sistema, c.como || byWhy.get(c.sistema));
  for (const [x, w] of byWhy) add(by, x, w);
  if (!need.length && !by.length) {
    const out = new Map();
    for (const id of allIds) {
      if (info(id).sistema !== sid) continue;
      for (const r of info(id).relacionadas || []) {
        const o = info(r.id).sistema;
        if (!data.piezas[r.id] || !ok(o)) continue;
        const e = out.get(o) || { need: false, why: `${info(id).nombre} y ${info(r.id).nombre.toLowerCase()}` };
        if (NEED_LIKE.has(r.relacion)) e.need = true;
        out.set(o, e);
      }
    }
    for (const [o, e] of out) add(e.need ? need : by, o, e.why);
  }
  return { need, by, needSet: new Set(need.map((n) => n.sistema)), bySet: new Set(by.map((n) => n.sistema)) };
}

const famSnap = (f) => ({ mode: 'sistemas', group: { kind: 'family', id: f }, part: null, trail: [], step: null, tab: 'ficha' });
const sysSnap = (sid) => ({ mode: 'sistemas', group: { kind: 'system', id: sid }, part: null, trail: [], step: null, tab: 'ficha' });
const H = nucleo.h, ICO = nucleo.icono;
const tarjeta = $('tarjeta'), tCuerpo = $('t-cuerpo');
const MODOS = [['sistemas', 'Sistemas'], ['zonas', 'Zonas'], ['encendido', 'Cuándo funciona'], ['mant', 'Mantención']];
const modoNombre = (m) => (MODOS.find((x) => x[0] === m) || MODOS[0])[1];
const setNames = new Map();
let filtroEstado = new Set();
try { filtroEstado = new Set(JSON.parse(localStorage.getItem('visor.filtroEstado') || '[]').filter((e) => nucleo.ESTADOS.includes(e))); } catch {}
const guardarFiltroEstado = () => localStorage.setItem('visor.filtroEstado', JSON.stringify([...filtroEstado]));
const modoEstado = () => Boolean(state.group && state.group.kind === 'maint' && nucleo.hayCapa() && !state.part && state.step == null);
const BASE_OP = new Map();
for (const m of [ghost, soft, ctxMat, ...Object.values(TINT)]) BASE_OP.set(m, { op: m.opacity, em: m.emissiveIntensity });
let ultimoAll = true;
function setOp(m, f, max = 1) {
  const b = BASE_OP.get(m);
  if (!b) return;
  m.opacity = Math.min(max, b.op * f);
  m.transparent = m.opacity < 0.999 || m === TINT.sel;
  if (b.em != null) m.emissiveIntensity = Math.min(1, b.em * Math.max(0.5, f));
}
function aplicarMateriales() {
  const fr = vis.opResto / 30;
  setOp(ghost, fr, 0.6);
  setOp(ctxMat, Math.max(0.35, fr), 0.7);
  setOp(soft, Math.max(0.5, fr), 0.8);
  const fn = vis.intNeed / 70, fb = vis.intBy / 70;
  for (const k of ['need', 'needPart', 'needFaint']) setOp(TINT[k], fn);
  for (const k of ['by', 'byPart', 'byFaint']) setOp(TINT[k], fb);
  OUTLINE.need.uniforms.uOpacity.value = Math.min(1, 0.95 * fn);
  OUTLINE.by.uniforms.uOpacity.value = Math.min(1, 0.95 * fb);
  const lw = 3 * vis.lineas / 60;
  if (linkMats.need) { linkMats.need.opacity = Math.min(1, 0.95 * fn); linkMats.need.linewidth = lw; }
  if (linkMats.by) { linkMats.by.opacity = Math.min(1, 0.95 * fb); linkMats.by.linewidth = lw; }
  links.visible = vis.lineas > 0;
  aplicarCarroceria();
  labelLayer.hidden = !vis.etiquetas;
  pedir();
}
function aplicarCarroceria() {
  const fc = vis.opCarroceria / 50 * (modoEstado() ? 0.5 : 1);
  for (const m of xrayMats) m.uniforms.uOpacity.value = (ultimoAll ? 1 : 0.35) * fc;
  if (hasPanels() && !panelMode()) for (const p of parts.values()) if (p.isPanel) for (const m of p.meshes) if (m.material.uniforms) m.material.uniforms.uOpacity.value = (ultimoAll ? 0.8 : 0.25) * fc;
}

function pastilla(e) {
  const s = el('span', 'pastilla ' + e, nucleo.formato.estado(e));
  s.setAttribute('aria-label', 'Estado de mantención: ' + nucleo.formato.estado(e));
  return s;
}
function estadoGrupo(ids) {
  let best = null;
  for (const id of ids) {
    const e = nucleo.estadoDe(id);
    if (e && (best == null || nucleo.ESTADOS.indexOf(e) < nucleo.ESTADOS.indexOf(best))) best = e;
  }
  return best;
}
function piezaInfo(id) {
  if (!known(id)) return null;
  const p = info(id);
  return { id, nombre: p.nombre, sistema: p.sistema, sistemaNombre: sysOf(p.sistema).nombre, zona: p.zona || null,
    zonaNombre: p.zona ? zoneName(p.zona) : null, queEs: (p.simple || {}).que_es || p.funcion || '', estado: nucleo.estadoDe(id),
    tareas: (tasksByPart.get(id) || []).map((t) => t.id), tieneModelo: parts.has(id) };
}

function setHead(titulo, sub) {
  $('t-titulo').textContent = titulo;
  $('t-sub').textContent = sub || '';
  $('t-sub').hidden = !sub;
}
function accionesUI(lista) {
  const row = el('div', 'acciones');
  row.setAttribute('role', 'group');
  row.setAttribute('aria-label', 'Acciones');
  for (const a of lista) {
    const b = btn('', a.fn, a.prin ? 'prin' : null);
    b.append(ICO(a.icono || 'info'), el('span', null, a.etiqueta));
    if (a.id) b.dataset.accion = a.id;
    row.append(b);
  }
  return row;
}
function tira(titulo, items) {
  if (!items.length) return [];
  const t = el('div', 'tira');
  for (const it of items) {
    const b = btn('', it.fn);
    if (it.pid) b.dataset.pid = it.pid;
    if (it.dot) b.append(el('span', 'dot ' + it.dot));
    b.append(el('span', null, it.label));
    if (it.small) b.append(el('small', null, it.small));
    if (it.pressed != null) b.setAttribute('aria-pressed', String(it.pressed));
    if (it.sub != null) b.dataset.sub = String(it.sub);
    t.append(b);
  }
  return [titulo ? el('p', 'tira-tit', titulo) : null, t].filter(Boolean);
}
const pieceItems = (ids) => [...ids].sort(byName).map((id) => ({ label: info(id).nombre, pid: id, dot: nucleo.estadoDe(id) || null, fn: () => selectPart(id) }));

function renderCard() {
  const abierta = Boolean(state.part || state.group || state.step != null);
  $('hint').hidden = abierta;
  tarjeta.hidden = !abierta;
  tCuerpo.replaceChildren();
  ENG.ui = null;
  if (abierta) {
    if (state.step != null) cardStep();
    else if (state.part) cardPart();
    else cardGroup();
    const ec = engineCtx();
    if (ec && !enPartes() && (state.step == null || STEP_STROKE[state.step] != null || STEP_SPIN.includes(state.step))) tCuerpo.append(engineControls(state.step != null));
    tCuerpo.scrollTop = 0;
  }
  renderMigas();
  $('btn-filtros').querySelector('.marca-filtro').hidden = !(filtroEstado.size && state.mode === 'mant' && nucleo.hayCapa());
  layoutUI();
}

const enPartes = () => Boolean(state.part && exploded > 0 && parts.has(state.part) && subList(state.part).filter((u) => !u.hidden).length >= 2);
function cambiarDespiece(n) {
  if (state.step != null) { stopSteps(); refresh(); updateEntry(); }
  setExploded(n);
  if (exploded === 1 && state.part && parts.has(state.part) && !subsOf(parts.get(state.part))) {
    nucleo.toast('Esta pieza es de una sola pieza: el despiece separa las piezas que se conectan con ella.');
  }
  if (!exploded) subSel = null;
  applyVisual(); refitExplode(); updateEntry(); renderCard();
}

function cardPart() {
  const id = state.part, f = partFacts(id), p = f.p;
  setHead(p.nombre, [sysOf(p.sistema).nombre, p.zona ? zoneName(p.zona) : null].filter(Boolean).join(' · '));
  if (f.que) tCuerpo.append(el('p', 't-linea', f.que));
  const meta = el('div', 't-meta');
  const e = nucleo.estadoDe(id);
  if (e) meta.append(pastilla(e));
  if (!parts.has(id)) meta.append(el('span', 'badge', 'Aún sin modelo 3D'));
  if (meta.children.length) tCuerpo.append(meta);
  if (enPartes()) { tCuerpo.append(...partesUI(id)); return; }
  tCuerpo.append(accionesUI(accionesParte(id)));
}
function accionesParte(id) {
  const L = partLinks(id);
  const where = findStep(id);
  const ms = maintOf(id);
  const nSubs = subList(id).filter((u) => !u.hidden).length;
  const lista = [
    { id: 'que-es', orden: 10, etiqueta: 'Qué es', icono: 'info', fn: () => modalQueEs(id) },
    L.need.length || L.by.length ? { id: 'conexiones', orden: 20, etiqueta: `Conexiones (${L.need.length + L.by.length})`, icono: 'conexiones', fn: () => modalConexiones(id) } : null,
    where ? { id: 'como-funciona', orden: 30, etiqueta: 'Cómo funciona', icono: 'play', fn: () => startSteps(where.i, true, where.sys) } : null,
    nSubs >= 2 && parts.has(id) ? { id: 'partes', orden: 40, etiqueta: `Sus partes (${nSubs})`, icono: 'partes', fn: () => cambiarDespiece(1) } : null,
    ms.length ? { id: 'mantencion', orden: 50, etiqueta: `Mantención (${ms.length})`, icono: 'llave', fn: () => modalMantPieza(id) } : null,
    { id: 'sistema', orden: 90, etiqueta: 'Su sistema', icono: 'lista', fn: () => selectGroup('system', info(id).sistema) },
  ].filter(Boolean);
  const pi = piezaInfo(id);
  for (const a of nucleo.accionesPara(pi)) {
    const i = lista.findIndex((x) => x.id === a.id);
    const item = { id: a.id, orden: a.orden, etiqueta: a.etiqueta, icono: a.icono, prin: a.principal, fn: () => a.abrir(piezaInfo(id)) };
    if (i >= 0) lista[i] = item; else lista.push(item);
  }
  return lista.sort((a, b) => a.orden - b.orden);
}
function partesUI(id) {
  const list = subList(id).filter((u) => !u.hidden);
  const out = tira(`Sus partes (${list.length}) · toca una`, list.map((s) => ({ label: subLabel(s), sub: s.i, pressed: subSel === s.i, fn: () => pickSub(s.i) })));
  out[1].classList.add('tira-sub');
  const u = list.find((x) => x.i === subSel);
  const que = el('p', 'sub-que', u ? subLabel(u) + (u.que ? ': ' + u.que : '') : 'Toca una parte para destacarla en el modelo.');
  que.setAttribute('aria-live', 'polite');
  const player = el('div', 'player');
  const mas = btn(exploded >= 2 ? 'Separar menos' : 'Separar más', () => cambiarDespiece(exploded >= 2 ? 1 : 2));
  const listo = btn('Juntar', () => cambiarDespiece(0));
  player.append(mas, listo);
  return [...out, que, player];
}

function cardGroup() {
  const g = state.group;
  if (g.kind === 'family') {
    const f = famOf(g.id);
    const shown = f.sistemas.filter((s) => allIds.some((p) => info(p).sistema === s));
    setHead(g.nombre, `${shown.length} sistemas · ${g.ids.length} piezas`);
    const items = shown.map((s) => ({ label: sysOf(s).nombre, small: String(allIds.filter((p) => info(p).sistema === s).length), fn: () => selectGroup('system', s) }));
    if (f.sistemas.includes('exterior') && hasPanels()) items.unshift({ label: 'Nombres de la carrocería', fn: () => selectGroup('system', 'exterior') });
    tCuerpo.append(...tira('Sus sistemas', items));
    return;
  }
  if (g.kind === 'system') return cardSystem();
  if (g.kind === 'stage') return cardStage();
  if (g.kind === 'maint') return cardMant();
  const nSys = new Set(g.ids.map((id) => info(id).sistema)).size;
  setHead(g.nombre, `${g.ids.length} piezas` + (g.kind === 'zone' ? ` · ${nSys} sistemas` : ''));
  tCuerpo.append(accionesUI([{ id: 'piezas', etiqueta: `Piezas (${g.ids.length})`, icono: 'lista', fn: () => modalPiezas(g) }]));
  tCuerpo.append(...tira(null, pieceItems(g.ids)));
}
function cardSystem() {
  const g = state.group, s = sysOf(g.id), sp = s.simple || {}, k = data.info[g.id] || {};
  const fam = famOf(s.familia);
  setHead(g.nombre, [fam ? fam.nombre : null, g.ids.length + ' piezas'].filter(Boolean).join(' · '));
  const que = sp.que_es || k.resumen || '';
  if (que) tCuerpo.append(el('p', 't-linea', que));
  const L = sysLinks(g.id);
  const acc = [{ id: 'que-es', etiqueta: 'Qué es', icono: 'info', fn: () => modalSistema(g.id) }];
  if (L.need.length || L.by.length) acc.push({ id: 'conexiones', etiqueta: `Conexiones (${L.need.length + L.by.length})`, icono: 'conexiones', fn: () => modalConexionesSys(g.id) });
  if (k.pasos && k.pasos.length) acc.push({ id: 'como-funciona', etiqueta: `Cómo funciona (${k.pasos.length} pasos)`, icono: 'play', prin: true, fn: () => startSteps(0, true, g.id) });
  if (g.ids.length) acc.push({ id: 'piezas', etiqueta: `Piezas (${g.ids.length})`, icono: 'lista', fn: () => modalPiezas(g) });
  tCuerpo.append(accionesUI(acc));
  const items = pieceItems(g.ids);
  if (g.id === 'body' && hasPanels()) items.unshift({ label: 'Nombres de la carrocería', fn: () => selectGroup('system', 'exterior') });
  tCuerpo.append(...tira(null, items));
  if (g.id === 'exterior' && !g.ids.length) tCuerpo.append(txt('Todavía no hay paneles de carrocería en el modelo 3D.'));
}
function cardStage() {
  const g = state.group, st = STAGES[g.id];
  setHead(g.nombre, `${g.fresh.size} empiezan aquí · ${g.ids.length} funcionando`);
  tCuerpo.append(el('p', 't-linea', st.texto));
  const player = el('div', 'player');
  const prev = btn('‹ Anterior', () => selectGroup('stage', g.id - 1));
  prev.disabled = g.id === 0;
  prev.setAttribute('aria-label', 'Etapa anterior');
  const next = btn('Siguiente ›', () => selectGroup('stage', g.id + 1));
  next.disabled = g.id === STAGES.length - 1;
  next.setAttribute('aria-label', 'Etapa siguiente');
  const todo = btn('Qué funciona', () => modalStage(g));
  player.append(prev, todo, next);
  tCuerpo.append(player);
  tCuerpo.append(...tira('Empiezan aquí', pieceItems([...g.fresh])));
}
function cardMant() {
  const g = state.group;
  const r = Mant.resumen(g, { estado: (ids) => estadoGrupo(ids) });
  setHead(g.nombre, r.sub);
  if (r.linea) tCuerpo.append(el('p', 't-linea', r.linea));
  const e = r.ids ? estadoGrupo(r.ids) : null;
  if (e) { const m = el('div', 't-meta'); m.append(pastilla(e)); tCuerpo.append(m); }
  tCuerpo.append(accionesUI([{ id: 'detalle', etiqueta: r.accion || 'Ver lista', icono: 'lista', prin: true, fn: () => modalMant(g) }]));
  tCuerpo.append(...tira(r.titulo || null, r.items.map((it) => ({ label: it.label, dot: it.estado || null, pid: it.pid, small: it.small, fn: it.fn }))));
}
function cardStep() {
  const pasos = stepsNow(), s = pasos[state.step];
  setHead('Cómo funciona: ' + state.group.nombre.toLowerCase(), `Paso ${state.step + 1} de ${pasos.length}`);
  const t = el('p', 't-linea', s.titulo);
  t.style.fontWeight = '650';
  t.style.color = 'var(--text)';
  const pt = el('p', 'paso-txt', s.texto);
  pt.setAttribute('aria-live', 'polite');
  pt.addEventListener('click', () => pt.classList.toggle('abierto'));
  tCuerpo.append(t, pt);
  if (s.flujo && FLOW[s.flujo]) {
    const tag = el('div', 'flujo');
    const dot = el('span', 'dot');
    dot.style.background = '#' + FLOW[s.flujo][1].toString(16).padStart(6, '0');
    tag.append(dot, 'Recorrido: ' + FLOW[s.flujo][0].toLowerCase());
    tCuerpo.append(tag);
  }
  const player = el('div', 'player');
  const prev = btn('‹', () => gotoStep(state.step - 1));
  prev.disabled = state.step === 0;
  prev.setAttribute('aria-label', 'Paso anterior');
  const play = btn(state.playing ? 'Pausar' : 'Reproducir', () => { state.playing = !state.playing; state.stepClock = 0; renderCard(); pedir(); });
  const next = btn('›', () => gotoStep(state.step + 1));
  next.disabled = state.step === pasos.length - 1;
  next.setAttribute('aria-label', 'Paso siguiente');
  const salir = btn('Salir', back);
  player.append(prev, play, next, salir);
  tCuerpo.append(player);
  tCuerpo.append(...tira(null, s.part_ids.filter(known).map((id) => ({ label: info(id).nombre, pid: id, fn: () => selectPart(id) }))));
}

function renderMigas() {
  const ol = el('ol');
  const g = state.group;
  const items = [];
  const ctx = g ? { mode: state.mode, group: { kind: g.kind, id: g.id }, part: null, trail: [], step: null, tab: 'ficha' } : null;
  const modo = state.part && !g ? 'sistemas' : state.mode;
  if (g && g.kind === 'system') {
    const f = sysOf(g.id).familia;
    if (famOf(f)) items.push([famOf(f).nombre, famSnap(f)]);
    items.push([g.nombre, ctx]);
  } else if (g && g.kind === 'maint' && String(g.id).startsWith('tema.')) {
    items.push([Mant.group(Mant.home()).nombre, { mode: 'mant', group: { kind: 'maint', id: Mant.home() }, part: null, trail: [], step: null, tab: 'ficha' }]);
    items.push([g.nombre, ctx]);
  } else if (g) items.push([g.nombre, ctx]);
  else if (state.part) {
    const s = sysOf(info(state.part).sistema);
    if (famOf(s.familia)) items.push([famOf(s.familia).nombre, famSnap(s.familia)]);
    items.push([s.nombre, sysSnap(s.id)]);
  }
  if (state.part) {
    const base = ctx || { mode: state.mode, group: null, part: null, trail: [], step: null, tab: 'ficha' };
    state.trail.forEach((t, i) => items.push([info(t).nombre, { ...base, part: t, trail: state.trail.slice(0, i) }]));
    items.push([info(state.part).nombre, null]);
  } else if (state.step != null) items.push(['Paso ' + (state.step + 1), null]);
  else if (items.length) items[items.length - 1][1] = null;
  const m = el('li');
  const mb = btn(modoNombre(modo), () => abrirFiltros(mb), 'modo');
  mb.setAttribute('aria-label', 'Modo: ' + modoNombre(modo) + '. Cambiar en Filtros');
  m.append(mb);
  ol.append(m);
  if (!items.length) {
    const li = el('li');
    const cur = el('span', null, 'Todo el auto');
    cur.setAttribute('aria-current', 'location');
    li.append(cur);
    ol.append(li);
  }
  for (const [label, target] of items) {
    const li = el('li');
    if (!target) { const cur = el('span', null, label); cur.setAttribute('aria-current', 'location'); li.append(cur); }
    else { const b = btn(label, () => goToLevel(target)); if (target.part) b.dataset.pid = target.part; li.append(b); }
    ol.append(li);
  }
  const mg = $('migas');
  mg.replaceChildren(ol);
  requestAnimationFrame(() => { mg.scrollLeft = mg.scrollWidth; });
  $('ctx-atras').hidden = !sheetOpen() && state.step == null;
}

function modalQueEs(id) {
  const f = partFacts(id), p = f.p;
  nucleo.abrirModal({
    titulo: p.nombre, subtitulo: [sysOf(p.sistema).nombre, p.zona ? zoneName(p.zona) : null].filter(Boolean).join(' · '), tamano: 'chico',
    contenido: (c) => {
      c.append(txt(f.que || 'Sin descripción todavía.', 'lead'));
      const w = whenBox(f.cuando, true);
      if (w) c.append(w);
      if (f.puedo || f.notaras.length) {
        const v = verdictBox(f.puedo);
        if (f.notaras.length) v.append(el('div', 'q', 'Si falla notarás'), bullets(f.notaras));
        c.append(v);
      }
      if (f.hacer) c.append(lbl('Qué hacer'), el('div', 'todo', f.hacer));
      const belongs = el('div', 'links');
      belongs.append(btn('Sistema: ' + sysOf(p.sistema).nombre, () => selectGroup('system', p.sistema)));
      if (p.zona) belongs.append(btn('Zona: ' + zoneName(p.zona), () => selectGroup('zone', p.zona)));
      c.append(more('Más detalle',
        f.cuando.texto ? txt('Cuándo funciona: ' + f.cuando.texto) : null,
        f.como ? [lbl('Cómo funciona'), txt(f.como)] : [],
        p.ubicacion ? [lbl('Dónde está'), txt(p.ubicacion)] : [],
        f.otras.length > f.notaras.length ? [lbl('Otras señales de falla'), bullets(f.otras.slice(f.notaras.length))] : [],
        lbl('Pertenece a'), belongs));
    },
  });
}
function modalConexiones(id) {
  const f = partFacts(id), p = f.p, L = f.links;
  nucleo.abrirModal({
    titulo: 'Conexiones: ' + p.nombre, tamano: 'mediano',
    contenido: (c) => {
      c.append(mapChain(L.need.map((n) => [info(n.id).nombre, n.id, n.why]), p.nombre, ESTADO[f.cuando.estado] ? ESTADO[f.cuando.estado][0] : '',
        L.by.map((n) => [info(n.id).nombre, n.id, n.why]), 'La necesitan', 'part'));
      if (L.need.length) c.append(lbl('Para funcionar necesita'), ...L.need.map((n) => linkRow(n, 'need')));
      if (L.by.length) c.append(lbl('La necesitan o se conectan con ella'), ...L.by.map((n) => linkRow(n, 'by')));
      c.append(el('p', 'texto', 'En el modelo: naranjo lo que necesita, verde lo que la necesita. Su intensidad se ajusta en Vista.'));
    },
  });
}
function modalMantPieza(id) {
  const ms = maintOf(id), e = nucleo.estadoDe(id);
  nucleo.abrirModal({
    titulo: 'Mantención: ' + info(id).nombre, tamano: 'mediano',
    contenido: (c) => {
      if (e) { const m = el('div', 't-meta'); m.append(pastilla(e)); c.append(m); }
      if (!ms.length) c.append(txt('Sin mantención programada ni trabajos habituales para esta pieza.'));
      for (const m of ms) c.append(renderMaint(m));
    },
  });
}
function modalSistema(sid) {
  const s = sysOf(sid), sp = s.simple || {}, k = data.info[sid] || {};
  const que = sp.que_es || k.resumen || '';
  const como = sp.como_funciona || (sp.que_es ? k.resumen : '') || '';
  const cuando = sp.cuando_funciona && ESTADO[sp.cuando_funciona.estado] ? sp.cuando_funciona : { estado: SYS_ESTADO[sid], texto: '' };
  nucleo.abrirModal({
    titulo: s.nombre, subtitulo: famOf(s.familia) ? famOf(s.familia).nombre : '', tamano: 'chico',
    contenido: (c) => {
      c.append(txt(que, 'lead') || '', txt(como) || '', whenBox(cuando, false) || '');
      if (k.pasos && k.pasos.length) c.append(btn(`▶ Ver cómo funciona (${k.pasos.length} pasos)`, () => startSteps(0, true, sid), 'secondary'));
    },
  });
}
function modalConexionesSys(sid) {
  const s = sysOf(sid), L = sysLinks(sid);
  const cuando = (s.simple || {}).cuando_funciona;
  const est = cuando && ESTADO[cuando.estado] ? cuando.estado : SYS_ESTADO[sid];
  nucleo.abrirModal({
    titulo: 'Conexiones: ' + s.nombre, tamano: 'mediano',
    contenido: (c) => {
      c.append(mapChain(L.need.map((n) => [sysOf(n.sistema).nombre, n.sistema, n.why]), s.nombre, ESTADO[est] ? ESTADO[est][0] : '',
        L.by.map((n) => [sysOf(n.sistema).nombre, n.sistema, n.why]), 'Lo necesitan', 'system'));
      if (L.need.length) c.append(lbl('Para funcionar necesita'), ...L.need.map((n) => sysRow(n.sistema, n.why, 'need')));
      if (L.by.length) c.append(lbl('Lo necesitan o se conectan con él'), ...L.by.map((n) => sysRow(n.sistema, n.why, 'by')));
    },
  });
}
function modalPiezas(g) {
  nucleo.abrirModal({
    titulo: g.nombre, subtitulo: g.ids.length + ' piezas', tamano: 'mediano',
    contenido: (c) => {
      const bySys = new Map();
      for (const id of g.ids) { const s = info(id).sistema; if (!bySys.has(s)) bySys.set(s, []); bySys.get(s).push(id); }
      for (const [s, ids] of bySys) {
        if (bySys.size > 1) c.append(lbl(sysOf(s).nombre));
        for (const id of ids.sort(byName)) c.append(partRow(id));
      }
    },
  });
}
function modalStage(g) {
  const st = STAGES[g.id];
  nucleo.abrirModal({
    titulo: g.nombre, subtitulo: `${g.fresh.size} empiezan aquí · ${g.ids.length} funcionando`, tamano: 'mediano',
    contenido: (c) => {
      c.append(txt(st.texto));
      const order = data.sistemas.map((s) => s.id);
      const bySys = new Map();
      for (const id of g.ids) { const s = info(id).sistema; if (!bySys.has(s)) bySys.set(s, []); bySys.get(s).push(id); }
      const keys = [...bySys.keys()].sort((a, b) => {
        const fa = bySys.get(a).some((x) => g.fresh.has(x)) ? 0 : 1, fb = bySys.get(b).some((x) => g.fresh.has(x)) ? 0 : 1;
        return fa - fb || order.indexOf(a) - order.indexOf(b);
      });
      for (const s of keys) {
        const ids = bySys.get(s).sort((a, b) => (g.fresh.has(a) ? 0 : 1) - (g.fresh.has(b) ? 0 : 1) || byName(a, b));
        const n = ids.filter((x) => g.fresh.has(x)).length;
        c.append(lbl(`${sysOf(s).nombre}${n ? ` · ${n} nueva${n === 1 ? '' : 's'}` : ''}`));
        for (const id of ids) {
          const tag = el('span', 'tag');
          const d = el('span', 'dot');
          d.style.background = g.fresh.has(id) ? 'var(--accent)' : 'var(--carry)';
          tag.append(d, g.fresh.has(id) ? 'Empieza aquí' : 'Ya venía');
          if (!g.fresh.has(id)) tag.style.color = 'var(--carry)';
          c.append(partRow(id, ESTADO[estadoOf(id)][0], tag));
        }
      }
    },
  });
}
let mantModal = null;
function modalMant(g) {
  mantModal = nucleo.abrirModal({ titulo: g.nombre, tamano: 'mediano', clase: 'dlg-mant' });
  Mant.render(mantModal.cuerpo, g);
  mantModal.cerrado.then(() => { mantModal = null; if (pendienteEntrada) { pendienteEntrada = false; updateEntry(); } });
}
let pendienteEntrada = false;
function mantOpen(id, replace) {
  if (replace && mantModal && state.group && state.group.kind === 'maint') {
    state.group = makeGroup('maint', id);
    applyVisual();
    renderCard();
    mantModal.cuerpo.replaceChildren();
    mantModal.titulo(state.group.nombre);
    Mant.render(mantModal.cuerpo, state.group);
    pendienteEntrada = true;
    return;
  }
  go({ mode: 'mant', group: { kind: 'maint', id }, part: null, trail: [], step: null, tab: 'ficha' }, { replace: Boolean(replace) });
}

const sinTildes = (t) => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
let indiceBusca = null;
function indiceBuscar() {
  if (indiceBusca) return indiceBusca;
  indiceBusca = [];
  for (const s of data.sistemas) indiceBusca.push({ tipo: 'sistema', id: s.id, nombre: s.nombre, sub: 'Sistema', n: sinTildes(s.nombre), x: '' });
  for (const id of Object.keys(data.piezas)) {
    if (!known(id)) continue;
    const p = info(id);
    indiceBusca.push({ tipo: 'pieza', id, nombre: p.nombre, sub: [sysOf(p.sistema).nombre, p.zona ? zoneName(p.zona) : null].filter(Boolean).join(' · '),
      n: sinTildes(p.nombre), x: sinTildes([p.descripcion, p.funcion, (p.simple || {}).que_es, p.ubicacion, sysOf(p.sistema).nombre].join(' ')) });
  }
  return indiceBusca;
}
function buscarEn(texto) {
  const pals = sinTildes(texto).split(/\s+/).filter(Boolean);
  if (!pals.length) return [];
  const res = [];
  for (const it of indiceBuscar()) {
    let pts = 0, rel = false;
    for (const w of pals) {
      const i = it.n.indexOf(w);
      if (i === 0) pts += 4;
      else if (i > 0) pts += it.n[i - 1] === ' ' ? 3 : 2;
      else if (it.x.includes(w)) { pts += 1; rel = true; }
      else { pts = -1; break; }
    }
    if (pts > 0) res.push({ it, rel, pts: pts + (it.tipo === 'sistema' ? 0.5 : 0) });
  }
  return res.sort((a, b) => a.rel - b.rel || b.pts - a.pts || a.it.nombre.localeCompare(b.it.nombre, 'es'));
}
function abrirBuscar(ancla) {
  const campo = el('input', 'b-campo');
  campo.type = 'search';
  campo.placeholder = 'Filtro, batería, frenos…';
  campo.setAttribute('aria-label', 'Buscar una pieza o un sistema');
  campo.autocomplete = 'off';
  campo.enterKeyHint = 'search';
  const cuenta = el('p', 'b-cuenta');
  cuenta.setAttribute('aria-live', 'polite');
  const lista = el('div', 'b-lista');
  nucleo.abrirHoja({ titulo: 'Buscar', tamano: 'chico', ancla: ancla || $('btn-buscar'), clase: 'dlg-buscar', contenido: (c) => { c.append(campo, cuenta, lista); } });
  const elegir = (it) => { if (it.tipo === 'sistema') selectGroup('system', it.id); else selectPart(it.id); };
  const pintar = () => {
    const t = campo.value.trim();
    const res = buscarEn(t);
    lista.replaceChildren();
    cuenta.textContent = !t ? 'Escribe el nombre de una pieza o de un sistema.' : !res.length ? 'Nada con ese nombre.' : res.length === 1 ? '1 resultado' : `${res.length} resultados`;
    let sep = false;
    for (const { it, rel } of res.slice(0, 60)) {
      if (rel && !sep) { sep = true; lista.append(el('p', 'f-tit', 'Relacionadas')); }
      const b = btn('', () => elegir(it));
      const e = it.tipo === 'pieza' ? nucleo.estadoDe(it.id) : null;
      const tx = el('span', 'b-tx');
      tx.append(el('strong', null, it.nombre), el('small', null, it.sub));
      b.append(tx);
      if (e) b.append(el('span', 'dot ' + e));
      lista.append(b);
    }
  };
  campo.addEventListener('input', pintar);
  campo.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') { const r = buscarEn(campo.value.trim()); if (r.length) { ev.preventDefault(); elegir(r[0].it); } } });
  pintar();
  campo.focus();
}

function abrirFiltros(ancla) {
  let fModo = state.mode;
  let fFam = state.group && state.group.kind === 'family' ? state.group.id : state.group && state.group.kind === 'system' ? sysOf(state.group.id).familia : null;
  const hoja = nucleo.abrirHoja({ titulo: 'Filtros', tamano: 'mediano', ancla: ancla || $('btn-filtros'), contenido: (c) => pintar(c) });
  function pintar(c) {
    c.replaceChildren();
    const seg = el('div', 'seg dos');
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'Forma de explorar');
    for (const [k, name] of MODOS) {
      const b = btn(name, () => { fModo = k; pintar(c); });
      b.setAttribute('aria-pressed', String(fModo === k));
      seg.append(b);
    }
    c.append(el('p', 'f-tit', 'Modo'), seg);
    const g = state.group;
    const opc = (titulo, items) => {
      const box = el('div', 'f-opc');
      for (const it of items) {
        const b = btn('', it.fn, it.cls);
        if (it.dot) b.append(el('span', 'dot ' + it.dot));
        b.append(el('span', null, it.label));
        if (it.small != null) b.append(el('small', null, String(it.small)));
        b.setAttribute('aria-pressed', String(Boolean(it.on)));
        box.append(b);
      }
      c.append(el('p', 'f-tit', titulo), box);
    };
    const todo = (fn) => ({ label: 'Todo el auto', cls: 'todo-auto', on: !g && state.mode === fModo, fn });
    if (fModo === 'sistemas') {
      opc('Familia', [todo(() => go({ mode: 'sistemas', group: null, part: null, trail: [], step: null, tab: 'ficha' })),
        ...data.familias.map((f) => ({ label: f.nombre, on: fFam === f.id, fn: () => { fFam = fFam === f.id ? null : f.id; pintar(c); } }))]);
      if (fFam) {
        const f = famOf(fFam);
        const hasParts = (s) => allIds.some((p) => info(p).sistema === s);
        opc('Sistema', [{ label: 'Toda la familia', cls: 'todo-auto', on: g && g.kind === 'family' && g.id === fFam, fn: () => selectGroup('family', fFam) },
          ...f.sistemas.filter(hasParts).map((s) => ({ label: sysOf(s).nombre, small: allIds.filter((p) => info(p).sistema === s).length, on: g && g.kind === 'system' && g.id === s, fn: () => selectGroup('system', s) }))]);
      }
    } else if (fModo === 'zonas') {
      opc('Zona', [todo(() => go({ mode: 'zonas', group: null, part: null, trail: [], step: null, tab: 'ficha' })),
        ...data.zonas.filter((z) => allIds.some((p) => info(p).zona === z.id)).map((z) => ({ label: z.nombre, on: g && g.kind === 'zone' && g.id === z.id, fn: () => selectGroup('zone', z.id) }))]);
    } else if (fModo === 'encendido') {
      opc('Etapa', STAGES.map((s, i) => ({ label: `${i + 1}. ${s.corto}`, on: g && g.kind === 'stage' && g.id === i, fn: () => selectGroup('stage', i) })));
    } else {
      const vistas = [];
      Mant.chips((label, on, fn) => vistas.push({ label, on: on && state.mode === 'mant', fn }), g);
      opc('Vista de mantención', vistas);
      if (nucleo.servidor.disponible && nucleo.hayCapa()) {
        const base = g && g.kind === 'maint' ? g.ids : makeGroup('maint', Mant.home()).ids;
        const n = {};
        for (const id of base) { const e = nucleo.estadoDe(id); if (e) n[e] = (n[e] || 0) + 1; }
        opc('Estado', nucleo.ESTADOS.map((e) => ({ label: { vencida: 'Vencidas', pronto: 'Pronto', al_dia: 'Al día', sin_registro: 'Sin registro' }[e], small: n[e] || 0, dot: e, on: filtroEstado.has(e),
          fn: () => {
            if (filtroEstado.has(e)) filtroEstado.delete(e); else filtroEstado.add(e);
            guardarFiltroEstado();
            if (state.mode !== 'mant' || !state.group || state.group.kind !== 'maint') selectGroup('maint', Mant.home());
            else { applyVisual(); renderCard(); pintar(c); }
          } })));
        c.append(el('p', 'texto', 'Se pintan en el auto con su color. Sin ninguno marcado se ven todos.'));
      }
    }
  }
  return hoja;
}

const pct = (v) => Math.round(v) + ' %';
function abrirVista(ancla) {
  const hoja = nucleo.abrirHoja({ titulo: 'Vista', tamano: 'chico', modal: false, ancla: ancla || $('btn-vista'), clase: 'dlg-vista', contenido: (c) => pintar(c),
    acciones: [{ etiqueta: 'Restablecer', fn: () => { vis = { ...VIS_DEF }; guardarVista(); setExploded(0); subSel = null; aplicarMateriales(); applyVisual(); refitExplode(); renderCard(); pintar(hoja.cuerpo); return false; } }] });
  function cambio(k, v, visual) {
    vis[k] = v;
    guardarVista();
    aplicarMateriales();
    if (visual) applyVisual();
  }
  function sw(texto, k, nota) {
    const id = 'vis-' + k;
    const fila = el('div', 'v-fila');
    const lab = el('label');
    lab.htmlFor = id;
    lab.append(texto);
    const i = H('input', { type: 'checkbox', id, role: 'switch', checked: Boolean(vis[k]) });
    i.addEventListener('change', () => { cambio(k, i.checked, true); pintar(hoja.cuerpo); });
    fila.append(lab, i);
    if (nota) fila.title = nota;
    return fila;
  }
  function rango(texto, k, min, max, deshab, hijo) {
    const id = 'vis-' + k;
    const fila = el('div', 'v-fila rango' + (hijo ? ' hijo' : ''));
    const lab = el('label', null, texto);
    lab.htmlFor = id;
    const val = el('span', 'v-val', pct(vis[k]));
    lab.append(val);
    const r = H('input', { type: 'range', id, min: String(min), max: String(max), step: '1', value: String(vis[k]) });
    r.disabled = Boolean(deshab);
    const sync = () => { r.style.setProperty('--control-value', r.value); r.style.setProperty('--attr-min', String(min)); r.style.setProperty('--attr-max', String(max)); val.textContent = pct(Number(r.value)); r.setAttribute('aria-valuetext', pct(Number(r.value))); };
    sync();
    r.addEventListener('input', () => { sync(); cambio(k, Number(r.value), false); });
    fila.append(lab, r);
    return fila;
  }
  function pintar(c) {
    c.replaceChildren();
    c.append(el('p', 'f-tit', 'Carrocería y resto'));
    c.append(sw('Carrocería', 'carroceria'));
    c.append(rango('Cuánto se ve', 'opCarroceria', 0, 100, !vis.carroceria, true));
    c.append(sw('Rayos X: ver el resto', 'rx'));
    c.append(rango('Cuánto se ve', 'opResto', 0, 100, !vis.rx, true));
    c.append(el('p', 'f-tit', 'Conexiones'));
    const n1 = sw('', 'need');
    n1.querySelector('label').append(el('span', 'sw need'), 'Necesita (naranjo)');
    c.append(n1, rango('Intensidad', 'intNeed', 10, 100, !vis.need, true));
    const n2 = sw('', 'by');
    n2.querySelector('label').append(el('span', 'sw by'), 'La necesitan (verde)');
    c.append(n2, rango('Intensidad', 'intBy', 10, 100, !vis.by, true));
    c.append(rango('Grosor de líneas', 'lineas', 0, 100));
    c.append(el('p', 'f-tit', 'Más'));
    c.append(sw('Nombres sobre el modelo', 'etiquetas'));
    const seg = el('div', 'seg');
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'Despiece');
    ['Juntas', 'Separadas', 'Muy separadas'].forEach((t, i) => {
      const b = btn(t, () => { cambiarDespiece(i); pintar(c); });
      b.setAttribute('aria-pressed', String(exploded === i));
      seg.append(b);
    });
    c.append(el('p', 'f-tit', 'Despiece'), seg);
    const cams = el('div', 'f-opc');
    for (const [k, t] of [['frente', 'Frente'], ['costado', 'Costado'], ['atras', 'Atrás'], ['arriba', 'Arriba'], ['abajo', 'Abajo']]) cams.append(btn(t, () => quickView(k)));
    cams.append(btn('Vista inicial', () => focusOn(sceneBox, { fill: 0.9, angle: home.dir })));
    c.append(el('p', 'f-tit', 'Cámara'), cams);
  }
  return hoja;
}

function renderLegend(kind) {
  const lg = $('leyenda');
  lg.replaceChildren();
  frCache = null;
  if (!kind) { lg.hidden = true; return; }
  const sw = (cls, label, off) => { const r = el('span', 'lg' + (off ? ' off' : '')); r.append(el('span', 'sw ' + cls), label); lg.append(r); };
  if (kind === 'stage') { sw('sel', 'Empieza aquí'); sw('carry', 'Ya venía'); }
  else if (kind === 'estado') {
    const n = {};
    for (const id of state.group.ids) { const e = nucleo.estadoDe(id); if (e) n[e] = (n[e] || 0) + 1; }
    for (const e of ST_MARCA) if (n[e]) sw(e, `${nucleo.formato.estado(e)} ${n[e]}`, filtroEstado.size && !filtroEstado.has(e));
  } else {
    sw('need', 'Necesita', !show.need);
    sw('by', kind === 'system' ? 'Lo necesitan' : 'La necesitan', !show.by);
  }
  lg.hidden = !lg.children.length;
}

let frCache = null;
function freeRect() {
  if (frCache) return frCache;
  const W = innerWidth, H2 = innerHeight;
  let l = 0, r = W, t = 0, b = H2;
  const nv = $('nav-principal');
  if (nv && !nv.hidden) {
    const rc = nv.getBoundingClientRect();
    if (rc.width >= W - 1) { if (rc.top <= 1) t = rc.bottom; else b = rc.top; } else l = rc.right;
  }
  t = Math.max(t, $('ctx').getBoundingClientRect().bottom + 4);
  const lg = $('leyenda');
  if (!lg.hidden) t = Math.max(t, lg.getBoundingClientRect().bottom + 4);
  const ab = $('abajo').getBoundingClientRect();
  if (wide()) {
    if (!tarjeta.hidden) r = Math.min(r, ab.left - 8);
    const cam = $('cam');
    if (getComputedStyle(cam).display !== 'none') l = Math.max(l, cam.getBoundingClientRect().right + 8);
  } else b = Math.min(b, ab.top - 4);
  if (b - t < 80) b = Math.min(H2, t + 80);
  if (r - l < 120) { l = 0; r = W; }
  frCache = { l, r, t, b };
  return frCache;
}
function layoutUI() { frCache = null; pedir(); }

function puedoOf(id) {
  const f = ((info(id).simple || {}).si_falla || {}).puedo_seguir;
  return PUEDO[f] ? f : null;
}
function partRow(id, extra, tag) {
  const row = btn('', () => selectPart(id), 'row');
  row.dataset.pid = id;
  const left = el('span');
  const pp = parts.get(id);
  if (pp && pp.isPanel) {
    const d = el('span', 'dot');
    d.style.background = '#' + panelMat(pp.panelType).color.getHexString();
    left.append(d);
  }
  left.append(info(id).nombre);
  const sub = extra || (!parts.has(id) && !data.piezas[id] ? null : clip((info(id).simple || {}).que_es || info(id).funcion, 80));
  if (sub) left.append(el('small', null, sub));
  if (!parts.has(id)) left.append(el('small', null, 'Aún sin modelo 3D'));
  row.append(left);
  if (tag) row.append(tag);
  else {
    const f = puedoOf(id);
    if (f) {
      const t = el('span', 'tag ' + PUEDO[f][1]);
      t.append(el('span', 'dot ' + PUEDO[f][1]), 'Si falla: ' + PUEDO[f][3].toLowerCase());
      row.append(t);
    }
  }
  return row;
}
function sysRow(sid, why, role) {
  const row = btn('', () => selectGroup('system', sid), 'row');
  const left = el('span');
  const name = el('span');
  name.append(el('span', 'dot ' + role), sysOf(sid).nombre);
  left.append(name);
  if (why) left.append(el('small', null, why));
  row.append(left, el('span', 'tag', 'Ver ›'));
  return row;
}
function linkRow(item, role) {
  const row = btn('', () => selectPart(item.id), 'row');
  row.dataset.pid = item.id;
  const left = el('span');
  const name = el('span');
  name.append(el('span', 'dot ' + role), info(item.id).nombre);
  left.append(name);
  const other = info(item.id).sistema !== info(state.part || item.id).sistema;
  const why = [item.why, other ? 'Sistema: ' + sysOf(info(item.id).sistema).nombre.toLowerCase() : null].filter(Boolean).join(' · ');
  if (why) left.append(el('small', null, why));
  row.append(left);
  return row;
}
function whenBox(cuando, compact) {
  const e = cuando && ESTADO[cuando.estado] ? cuando.estado : null;
  if (!e) return null;
  const box = el('div', 'when' + (compact ? ' compact' : ''));
  const ico = el('span', 'ico');
  ico.innerHTML = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>';
  box.append(ico);
  const t = el('span');
  t.append(el('b', null, ESTADO[e][0]));
  if (!compact && cuando.texto) t.append(el('small', null, cuando.texto));
  box.append(t);
  box.setAttribute('aria-label', 'Cuándo funciona: ' + ESTADO[e][0] + (cuando.texto ? '. ' + cuando.texto : ''));
  return box;
}
function verdictBox(puedo) {
  const v = PUEDO[puedo];
  const box = el('div', 'verdict ' + (v ? v[1] : 'none'));
  box.append(el('div', 'q', '¿Puedo seguir manejando si falla?'));
  box.append(el('div', 'v', v ? v[0] : 'Sin dato'));
  box.append(el('div', 'why', v ? v[2] : 'Si notas algo raro, consulta en un taller antes de un viaje largo.'));
  return box;
}
function bullets(items) {
  const ul = el('ul', 'list');
  for (const s of items) ul.append(el('li', null, s));
  return ul;
}
function qa(title, open, ...content) {
  const d = el('details', 'qa');
  d.name = 'preguntas';
  d.open = Boolean(open);
  d.append(el('summary', null, title));
  const inner = el('div');
  for (const c of content.flat()) if (c) inner.append(c);
  d.append(inner);
  return d;
}
function more(title, ...content) {
  const d = el('details', 'more');
  d.append(el('summary', null, title));
  const inner = el('div');
  for (const c of content.flat()) if (c) inner.append(c);
  d.append(inner);
  return d;
}
const lbl = (t) => el('p', 'label', t);
const txt = (t, cls) => (t ? el('p', cls || 'text', t) : null);

function partFacts(id) {
  const p = info(id), sp = p.simple || {}, fail = sp.si_falla || {};
  const old = p.sintomas_falla || [];
  return {
    p, que: sp.que_es || p.funcion || p.descripcion || '', como: p.como_funciona || (sp.que_es ? p.funcion : '') || '',
    cuando: sp.cuando_funciona && ESTADO[sp.cuando_funciona.estado] ? sp.cuando_funciona : { estado: estadoOf(id), texto: '' },
    notaras: (fail.notaras && fail.notaras.length ? fail.notaras : old).slice(0, 3), otras: old,
    puedo: PUEDO[fail.puedo_seguir] ? fail.puedo_seguir : null,
    hacer: fail.que_hacer || (old.length ? 'Si notas algo de esto, haz revisar esta pieza en un taller.' : ''),
    links: partLinks(id),
  };
}

function mapChain(left, me, meSub, right, rightTitle, kind) {
  const map = el('div', 'map');
  const col = (title, items, role) => {
    const c = el('div', 'col');
    c.append(el('small', null, title));
    if (!items.length) c.append(el('div', 'empty', '—'));
    for (const [name, key, why] of items.slice(0, 5)) {
      const b = btn(name, (e) => (kind === 'part' ? selectPart(key, { from: e.currentTarget }) : selectGroup('system', key)), 'chip ' + role);
      if (kind === 'part') b.dataset.pid = key; else b.dataset.sys = key;
      if (why) { b.title = why; b.setAttribute('aria-label', `${name}: ${why}`); }
      c.append(b);
    }
    if (items.length > 5) c.append(el('div', 'empty', `y ${items.length - 5} más`));
    return c;
  };
  const center = el('div', 'me', me);
  if (meSub) center.append(el('small', null, meSub));
  map.append(col('Necesita', left, 'need'), el('span', 'arrow', '→'), center, el('span', 'arrow', '→'), col(rightTitle, right, 'by'));
  return map;
}

function renderMaint(m) {
  const box = el('div', 'card');
  box.append(el('h3', null, m.nombre));
  if (m.task) {
    const main = mainInterval(m.task);
    box.append(el('div', 'main', fmtInterval(main)));
    box.append(el('div', 'src', [main.accion, main.fuente].filter(Boolean).join(' · ')));
    if (m.task.conflicto) box.append(el('div', 'conf', 'Las fuentes dan intervalos distintos'));
  } else box.append(el('div', 'main', 'Cuando haga falta'));
  const badges = el('div', 'badges');
  if (m.dificultad && DIFF[m.dificultad]) {
    badges.append(el('span', 'badge ' + DIFF[m.dificultad][1], 'Dificultad: ' + DIFF[m.dificultad][0].toLowerCase()));
    badges.append(el('span', 'badge ' + (needsShop(m) ? 'bad' : 'ok'), needsShop(m) ? 'Llevar a taller' : 'Se puede hacer en casa'));
  }
  if (m.tiempo_min) badges.append(el('span', 'badge', '≈ ' + m.tiempo_min + ' min'));
  if (badges.children.length) box.append(badges);
  if (needsShop(m) && m.motivo_taller) box.append(el('p', 'taller', m.motivo_taller));
  const section = (title, items, ordered, open) => {
    if (!items || !items.length) return;
    const d = el('details');
    d.open = Boolean(open);
    d.append(el('summary', null, `${title} (${items.length})`));
    const list = el(ordered ? 'ol' : 'ul');
    for (const it of items) list.append(el('li', null, it));
    d.append(list);
    box.append(d);
  };
  section('Herramientas', m.herramientas, false, true);
  section('Insumos y repuestos', m.insumos);
  section('Precauciones', m.precauciones);
  section('Pasos', m.pasos_resumen, true);
  if (m.task) {
    const main = mainInterval(m.task);
    const rest = m.task.intervalos.filter((r) => r !== main);
    section('Otras fuentes y uso severo', rest.map((r) => `${r.uso === 'severo' ? 'Uso severo' : 'Uso normal'}: ${fmtInterval(r)} — ${r.fuente || ''}${r.nota ? ' (' + r.nota + ')' : ''}`));
  }
  if (m.fuente) box.append(el('div', 'src', 'Fuente: ' + m.fuente));
  return box;
}

function findStep(id) {
  const own = info(id).sistema;
  for (const sys of [own, ...Object.keys(data.info).filter((s) => s !== own)]) {
    const i = ((data.info[sys] || {}).pasos || []).findIndex((p) => p.part_ids.includes(id));
    if (i >= 0) return { sys, i };
  }
  return null;
}
const stepsNow = () => (state.group && state.group.kind === 'system' ? (data.info[state.group.id] || {}).pasos || [] : []);

const flow = { group: new THREE.Group(), curve: null, points: null, n: 0, t: 0 };
scene.add(flow.group);
function clearFlow() {
  for (const c of [...flow.group.children]) { flow.group.remove(c); c.geometry.dispose(); c.material.dispose(); }
  flow.curve = null; flow.points = null;
}
function buildFlow(step) {
  clearFlow();
  const pts = [];
  for (const id of step.part_ids) {
    if (!parts.has(id)) continue;
    const c = parts.get(id).center.clone().add(parts.get(id).goal);
    if (!pts.length || pts[pts.length - 1].distanceTo(c) > 0.005) pts.push(c.clone());
  }
  if (pts.length < 2 || !step.flujo) return;
  const color = (FLOW[step.flujo] || FLOW.senal)[1];
  flow.curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
  const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(flow.curve.getPoints(Math.max(24, pts.length * 16))),
    new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.55, depthTest: false }));
  line.renderOrder = 50;
  flow.n = Math.max(5, Math.min(60, Math.round(flow.curve.getLength() / 0.04)));
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(flow.n * 3), 3));
  flow.points = new THREE.Points(geo, new THREE.PointsMaterial({ color, size: 7, sizeAttenuation: false, depthTest: false, transparent: true }));
  flow.points.renderOrder = 51;
  flow.points.frustumCulled = false;
  flow.group.add(line, flow.points);
  flow.t = 0;
  updateFlow(0);
}
const tmp = new THREE.Vector3();
function updateFlow(dt) {
  if (!flow.points) return;
  if (!reduceMotion) flow.t = (flow.t + dt * 1.2) % 1;
  const pos = flow.points.geometry.attributes.position;
  for (let i = 0; i < flow.n; i++) {
    flow.curve.getPointAt((i + flow.t) / flow.n, tmp);
    pos.setXYZ(i, tmp.x, tmp.y, tmp.z);
  }
  pos.needsUpdate = true;
}

function startSteps(i, autoplay, sid) {
  const sys = sid || state.group.id;
  if (exploded) setExploded(0);
  return Promise.resolve(go({ mode: 'sistemas', group: { kind: 'system', id: sys }, part: null, trail: [], step: i, tab: 'ficha' })).then(() => {
    state.playing = Boolean(autoplay) && !reduceMotion;
    renderCard();
    pedir();
  });
}
function gotoStep(i) {
  const pasos = stepsNow();
  if (!pasos.length) return;
  state.step = Math.max(0, Math.min(pasos.length - 1, i));
  state.stepClock = 0;
  buildFlow(pasos[state.step]);
  refresh();
  frameSnap({});
  updateEntry();
}
function stopSteps() { state.step = null; state.playing = false; clearFlow(); }

const links = new THREE.Group();
scene.add(links);
let linkItems = [];
function clearLinks() {
  for (const c of [...links.children]) { links.remove(c); c.geometry.dispose(); }
  lineMats.length = 0;
}
const linkMats = {};
function linkMat(role) {
  if (!linkMats[role]) {
    linkMats[role] = new LineMaterial({ color: COL[role], linewidth: 3, transparent: true, opacity: 0.95, depthTest: false });
  }
  linkMats[role].opacity = Math.min(1, 0.95 * (role === 'need' ? vis.intNeed : vis.intBy) / 70);
  linkMats[role].linewidth = 3 * vis.lineas / 60;
  linkMats[role].resolution.set(innerWidth, innerHeight);
  lineMats.push(linkMats[role]);
  return linkMats[role];
}
const posOf = (id) => { const p = parts.get(id); return p.center.clone().add(p.goal); };
const tmpM = new THREE.Matrix4(), tmpA = new THREE.Vector3();
const shiftOf = (p) => p.goal.clone().sub(p.offset);
function surfacePoint(id, toward) {
  const p = parts.get(id);
  if (!p) return null;
  let best = null, bd = Infinity;
  const at = toward.clone().sub(shiftOf(p));
  for (const m of p.meshes) {
    const bt = m.geometry.boundsTree;
    if (!bt) continue;
    tmpA.copy(at).applyMatrix4(tmpM.copy(m.matrixWorld).invert());
    const r = bt.closestPointToPoint(tmpA, {});
    if (!r || !r.point) continue;
    const local = r.point.clone();
    const d = local.clone().applyMatrix4(m.matrixWorld).distanceToSquared(at);
    if (d < bd) { bd = d; best = { mesh: m, local }; }
  }
  return best;
}
const anchorWorld = (a) => a.local.clone().applyMatrix4(a.mesh.matrixWorld);
const anchorGoal = (a) => anchorWorld(a).add(shiftOf(parts.get(a.mesh.userData.pid)));
function buildLinks(items) {
  linkItems = [];
  if (!state.part || !parts.has(state.part)) { clearLinks(); return []; }
  const selC = posOf(state.part);
  const out = [];
  for (const { id, role } of items) {
    const q = parts.get(id);
    if (!q || q.isShell || id === state.part) continue;
    const a = surfacePoint(id, selC);
    if (!a) continue;
    const b = surfacePoint(state.part, anchorGoal(a));
    if (!b) continue;
    const a2 = surfacePoint(id, anchorGoal(b)) || a;
    const it = { id, role, from: a2, to: b, stub: null };
    const pa = anchorGoal(a2);
    if (pa.distanceTo(anchorGoal(b)) < 0.05) {
      const out2 = pa.clone().sub(selC);
      out2.y = Math.max(out2.y, 0) + 0.3 * out2.length();
      it.stub = out2.lengthSq() > 1e-8 ? out2.normalize().multiplyScalar(0.12) : UP.clone().multiplyScalar(0.12);
    }
    linkItems.push(it);
    out.push({ text: info(id).nombre, cls: role, pid: id, get: () => (it.stub ? anchorWorld(it.from).add(it.stub) : anchorWorld(it.from)), pri: role === 'need' ? 2 : 1 });
  }
  drawLinks();
  return out;
}
function drawLinks() {
  clearLinks();
  for (const it of linkItems) {
    const to = anchorWorld(it.from);
    const from = it.stub ? to.clone().add(it.stub) : anchorWorld(it.from);
    const end = it.stub ? to : anchorWorld(it.to);
    const d = from.distanceTo(end);
    if (d < 0.005) continue;
    const mid = it.stub ? from.clone().lerp(end, 0.5) : from.clone().lerp(end, 0.5).addScaledVector(UP, Math.min(0.3, d * 0.3));
    const pts = [];
    for (const v of new THREE.QuadraticBezierCurve3(from, mid, end).getPoints(24)) pts.push(v.x, v.y, v.z);
    const geo = new LineGeometry();
    geo.setPositions(pts);
    const line = new Line2(geo, linkMat(it.role));
    line.computeLineDistances();
    line.renderOrder = 260;
    links.add(line);
  }
}

const labelLayer = $('labels');
const svgNS = 'http://www.w3.org/2000/svg';
const leaders = document.createElementNS(svgNS, 'svg');
leaders.setAttribute('class', 'leaders');
const leaderPath = document.createElementNS(svgNS, 'path');
leaders.append(leaderPath);
let labelItems = [];
function setLabels(items) {
  labelLayer.replaceChildren(leaders);
  labelItems = items.sort((a, b) => b.pri - a.pri).map((it) => {
    const e = el('button', 'lbl ' + (it.cls || ''), it.text);
    e.type = 'button';
    e.tabIndex = -1;
    if (it.color) e.style.borderColor = it.color;
    if (it.pid) { e.dataset.pid = it.pid; e.addEventListener('click', () => selectPart(it.pid)); }
    if (it.act) e.addEventListener('click', it.act);
    labelLayer.append(e);
    return { ...it, el: e, w: 0, h: 0 };
  });
  syncHot();
  pedir();
}
const pv = new THREE.Vector3();
function screenRectOf(box) {
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (let i = 0; i < 8; i++) {
    pv.set(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).project(camera);
    const x = (pv.x + 1) / 2 * innerWidth, y = (1 - pv.y) / 2 * innerHeight;
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}
function placeLabels() {
  if (!labelItems.length) { if (leaderPath.getAttribute('d')) leaderPath.setAttribute('d', ''); return; }
  const W = innerWidth, H = innerHeight, fr = freeRect(), placed = [], dir = curDir();
  let obstacle = null;
  if (state.part && parts.has(state.part)) { const p = parts.get(state.part); obstacle = screenRectOf(p.box.clone().translate(p.offset)); }
  const clash = (x, y, w, h, useObs) => {
    for (const r of placed) if (x < r.x + r.w + 4 && x + w + 4 > r.x && y < r.y + r.h + 3 && y + h + 3 > r.y) return true;
    if (useObs && obstacle) { const r = obstacle; if (x < r.x + r.w && x + w > r.x && y < r.y + r.h && y + h > r.y) return true; }
    return false;
  };
  let d = '';
  for (const it of labelItems) {
    if (!it.w) { it.w = it.el.offsetWidth; it.h = it.el.offsetHeight; }
    if (it.normal && it.normal.dot(dir) < 0.08) { it.el.style.visibility = 'hidden'; continue; }
    pv.copy(it.get()).project(camera);
    const cx = (pv.x + 1) / 2 * W, cy = (1 - pv.y) / 2 * H;
    if (cx < fr.l || cx > fr.r || cy < fr.t || cy > fr.b) { it.el.style.visibility = 'hidden'; continue; }
    let x = Math.round(Math.max(fr.l + 4, Math.min(fr.r - it.w - 4, cx - it.w / 2))), y = Math.round(cy - it.h - 10);
    if (y < fr.t + 2) y = Math.round(cy + 10);
    let lead = false;
    let mid = (fr.l + fr.r) / 2;
    if (it.ref) { pv.copy(it.ref()).project(camera); mid = (pv.x + 1) / 2 * W; }
    if (it.lead || clash(x, y, it.w, it.h, true)) {
      const sx = Math.round(cx < mid ? Math.max(fr.l + 6, Math.min(cx - it.w - 40, mid - it.w - 60)) : Math.min(fr.r - it.w - 6, Math.max(cx + 40, mid + 60)));
      let found = false;
      for (let k = 0; k < 40 && !found; k++) {
        const yy = Math.round(cy - it.h / 2 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (it.h + 4));
        if (yy < fr.t + 2 || yy + it.h > fr.b - 2) continue;
        if (!clash(sx, yy, it.w, it.h, false)) { x = sx; y = yy; found = true; }
      }
      if (!found) { it.el.style.visibility = 'hidden'; continue; }
      lead = true;
    }
    placed.push({ x, y, w: it.w, h: it.h });
    it.el.style.transform = `translate(${x}px, ${y}px)`;
    it.el.style.visibility = 'visible';
    if (lead) d += `M${cx.toFixed(1)} ${cy.toFixed(1)}L${(x + it.w / 2 < cx ? x + it.w : x).toFixed(1)} ${(y + it.h / 2).toFixed(1)}`;
  }
  leaderPath.setAttribute('d', d);
}

function panelMat(type) {
  if (!panelMats.has(type)) {
    const color = PANEL_COLORS[panelMats.size % PANEL_COLORS.length];
    panelMats.set(type, new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, side: THREE.DoubleSide }));
  }
  return panelMats.get(type);
}
const panelMode = () => hasPanels() && Boolean((state.group && state.group.kind === 'system' && state.group.id === 'exterior' && state.step == null)
  || (state.part && (parts.get(state.part) || {}).isPanel));
function hiMat(m) {
  if (!m.userData.hi) {
    const b = m.userData.base;
    if (b.isShaderMaterial || !b.clone) m.userData.hi = TINT.sel;
    else {
      const c = b.clone();
      if (c.emissive) { c.emissive.setHex(0x2a9fd6); c.emissiveIntensity = 0.4; }
      m.userData.hi = stencilSel(c);
    }
  }
  return m.userData.hi;
}
const overlays = [];
function clearOverlays(kind) {
  for (let i = overlays.length - 1; i >= 0; i--) {
    const o = overlays[i];
    if (kind && o.userData.kind !== kind) continue;
    if (o.parent) o.parent.remove(o);
    overlays.splice(i, 1);
  }
}
function addOverlay(id, mat, kind, order) {
  const p = parts.get(id);
  if (!p) return;
  for (const m of p.meshes) {
    const o = new THREE.Mesh(m.geometry, mat);
    o.userData.kind = kind;
    o.renderOrder = order;
    o.raycast = () => {};
    m.add(o);
    overlays.push(o);
  }
}

let pickList = [];
function applyVisual() {
  const role = new Map();
  const g = state.group;
  const items = [];
  let legend = null;
  if (state.step != null) {
    for (const id of g.ids) role.set(id, 'dim');
    for (const id of stepsNow()[state.step].part_ids) role.set(id, 'lit');
  } else if (state.part) {
    if (g) for (const id of g.ids) role.set(id, 'ctx');
    for (const t of state.trail) role.set(t, 'ctx');
    const L = partLinks(state.part);
    let need = L.need, by = L.by;
    if ((parts.get(state.part) || {}).isPanel) {
      const top = [...need.map((n) => ({ ...n, r: 'need' })), ...by.map((n) => ({ ...n, r: 'by' }))].filter((n) => parts.has(n.id)).slice(0, 3);
      need = top.filter((n) => n.r === 'need');
      by = top.filter((n) => n.r === 'by');
    }
    const solo = (exploded === 1 && subList(state.part).length > 1) || (ENG.on && engineCtx() === 'part');
    if (show.need) for (const n of need) { role.set(n.id, solo ? 'ctx' : 'need'); if (!solo) items.push({ id: n.id, role: 'need' }); }
    if (show.by) for (const n of by) { role.set(n.id, solo ? 'ctx' : 'by'); if (!solo) items.push({ id: n.id, role: 'by' }); }
    role.set(state.part, 'hi');
    legend = L.need.length || L.by.length ? 'part' : null;
  } else if (g && g.kind === 'system') {
    const L = sysLinks(g.id);
    for (const id of allIds) {
      const s = info(id).sistema;
      if (show.need && L.needSet.has(s)) role.set(id, 'need');
      else if (show.by && L.bySet.has(s)) role.set(id, 'by');
    }
    for (const id of g.ids) role.set(id, 'lit');
    legend = L.needSet.size || L.bySet.size ? 'system' : null;
  } else if (g && g.kind === 'stage') {
    for (const id of g.ids) role.set(id, g.fresh.has(id) ? 'hi' : 'carry');
    legend = 'stage';
  } else if (modoEstado()) {
    for (const id of g.ids) if (!filtroEstado.size || filtroEstado.has(nucleo.estadoDe(id))) role.set(id, 'lit');
    legend = 'estado';
  } else if (g) for (const id of g.ids) role.set(id, 'lit');
  const all = !state.part && !g;
  const pm = panelMode();
  const anyPanels = hasPanels();
  const partView = Boolean(state.part);
  const labels = [];
  clearOverlays();
  for (const p of parts.values()) {
    const r = all ? 'lit' : role.get(p.id) || 'ghost';
    p.role = r;
    if (p.isShell) { p.object.visible = vis.carroceria && !pm && (all || show.rx); p.mode = 3; continue; }
    if (p.isPanel) {
      p.object.visible = pm || (vis.carroceria && (all || show.rx));
      p.mode = pm ? 0 : 3;
      for (const m of p.meshes) {
        m.renderOrder = pm && r === 'hi' ? 150 : m.userData.ro;
        m.material = !pm ? m.userData.base : r === 'hi' ? TINT.sel : r === 'need' ? TINT.needPart : r === 'by' ? TINT.byPart : panelMat(p.panelType);
      }
      if (pm && !state.part) {
        labels.push({ text: info(p.id).nombre, cls: 'panel', color: '#' + panelMat(p.panelType).color.getHexString(), pid: p.id,
          normal: panelNormal(p), pri: p.box.getSize(tmp).length(), get: () => panelAnchor(p) });
      }
      continue;
    }
    p.mode = r === 'ghost' ? 2 : r === 'lit' || r === 'hi' ? 0 : 1;
    p.object.visible = all || show.rx || !(r === 'ghost' || r === 'ctx' || r === 'dim');
    for (const m of p.meshes) {
      m.renderOrder = r === 'hi' ? 150 : m.userData.ro;
      m.material = r === 'lit' ? m.userData.base : r === 'hi' ? hiMat(m) : r === 'dim' ? soft : r === 'ctx' ? ctxMat
        : r === 'need' ? (partView ? TINT.needPart : exploded || ENG.on ? TINT.needFaint : TINT.need)
        : r === 'by' ? (partView ? TINT.byPart : exploded || ENG.on ? TINT.byFaint : TINT.by)
        : r === 'carry' ? TINT.carry : ghost;
    }
  }
  if (legend === 'estado') for (const [id, r] of role) { const e = nucleo.estadoDe(id); if (r === 'lit' && ST_LINE[e] && parts.has(id)) addOverlay(id, ST_LINE[e], 'line', 120); }
  if (state.part && parts.has(state.part)) addOverlay(state.part, xsel, 'xsel', 200);
  if (partView) for (const it of items) addOverlay(it.id, OUTLINE[it.role], 'line', 120);
  if (hoverId && parts.has(hoverId) && !(openPart && openPart.open && openPart.id === hoverId)) { addOverlay(hoverId, OUTLINE.hover, 'hover', 130); addOverlay(hoverId, hoverFill, 'hover', 131); }
  hoverKey = hoverId;
  ultimoAll = all;
  aplicarCarroceria();
  updateExplode(items);
  openContainers(all);
  const subLabels = paintSubs();
  const linkLabels = buildLinks(items.slice(0, 12));
  setLabels([...labels, ...subLabels, ...linkLabels]);
  engineSync();
  renderLegend(legend);
  pickList = [];
  for (const p of parts.values()) if (p.mode <= 1 && p.object.visible) pickList.push(...(p.open ? p.subMeshes : p.meshes));
  pedir();
}
const readable = (code) => { const t = code.replace(/_/g, ' ').trim(); return t.charAt(0).toUpperCase() + t.slice(1); };
function subList(id) {
  const p = parts.get(id);
  const names = p ? String(p.object.userData.sub_names || '').split('|').filter(Boolean) : [];
  if (names.length < 2) return [];
  const counts = String(p.object.userData.sub_counts || '').split('|').map(Number);
  const meta = new Map(((data.subpiezas || {})[id] || []).map((m) => [m.id, m]));
  const units = [], byKey = new Map(), unitOf = [];
  names.forEach((code, k) => {
    const m = meta.get(code) || {};
    const named = m.nombre && m.nombre !== code && m.nombre !== readable(code);
    const nombre = named ? m.nombre : readable(code);
    const key = m.grupo ? 'g:' + m.grupo : named ? 'n:' + nombre : 'c:' + code;
    let u = byKey.get(key);
    if (!u) {
      u = { i: units.length, codes: [], n: 0, fixed: m.grupo ? (m.cantidad || 1) : 0, nombre: m.grupo && !named ? readable(m.grupo) : nombre, que: '', hidden: true };
      byKey.set(key, u);
      units.push(u);
    }
    u.codes.push(code);
    u.n = u.fixed || u.n + (counts[k] || m.n || 1);
    if (!u.que && m.que_es) u.que = m.que_es;
    if (!m.oculta) u.hidden = false;
    unitOf[k] = u.i;
  });
  units.unitOf = unitOf;
  return units;
}
const subLabel = (s) => s.nombre + (s.n > 1 ? ' ×' + s.n : '');
let openPart = null, subSel = null, hoverSub = null;
function subsOf(p) {
  if (p.subs !== undefined) return p.subs;
  const list = subList(p.id);
  p.subs = null;
  if (list.filter((u) => !u.hidden).length < 2) return null;
  p.object.updateMatrixWorld(true);
  const subs = list.map((s) => ({ ...s, id: p.id + '#' + s.i, isPanel: false, ents: [], box: new THREE.Box3(),
    offset: new THREE.Vector3(), goal: new THREE.Vector3(), dir: new THREE.Vector3() }));
  p.subMeshes = [];
  for (const m of p.meshes) {
    const g0 = m.geometry, uv = g0.attributes.uv;
    if (!uv) continue;
    const idx = g0.index ? g0.index.array : null;
    const count = idx ? g0.index.count : g0.attributes.position.count;
    const buckets = subs.map(() => []);
    for (let t = 0; t < count; t += 3) {
      const a = idx ? idx[t] : t, b = idx ? idx[t + 1] : t + 1, c = idx ? idx[t + 2] : t + 2;
      const k = buckets[list.unitOf[Math.round(uv.getX(a))]];
      if (k) k.push(a, b, c);
    }
    const pinv = new THREE.Matrix3().setFromMatrix4(m.parent.matrixWorld).invert();
    buckets.forEach((arr, k) => {
      if (!arr.length) return;
      const g = new THREE.BufferGeometry();
      for (const name of ['position', 'normal']) if (g0.attributes[name]) g.setAttribute(name, g0.attributes[name]);
      g.setIndex(arr);
      g.computeBoundingBox();
      g.computeBoundingSphere();
      g.computeBoundsTree();
      const sm = new THREE.Mesh(g, m.material);
      sm.position.copy(m.position); sm.quaternion.copy(m.quaternion); sm.scale.copy(m.scale);
      sm.visible = false;
      sm.userData = { pid: p.id, sub: k, base: m.userData.base, ro: m.userData.ro };
      m.parent.add(sm);
      sm.updateMatrixWorld(true);
      subs[k].box.union(g.boundingBox.clone().applyMatrix4(sm.matrixWorld));
      subs[k].ents.push({ sm, m, pinv });
      p.subMeshes.push(sm);
    });
  }
  const live = subs.filter((s) => s.ents.length);
  if (live.filter((s) => !s.hidden).length < 2) { for (const sm of p.subMeshes) sm.parent.remove(sm); p.subMeshes = []; return null; }
  for (const s of live) {
    s.box.translate(p.offset.clone().negate());
    s.center = s.box.getCenter(new THREE.Vector3());
    s.size = s.box.getSize(new THREE.Vector3());
    s.half = s.size.clone().multiplyScalar(0.5);
    s.rad = s.size.length() / 2;
    s.vol = Math.max(1e-9, s.size.x * s.size.y * s.size.z);
    s.tip = s.center.clone();
    let bd = Infinity;
    for (const e of s.ents) {
      const inv = e.sm.matrixWorld.clone().invert();
      const r = e.sm.geometry.boundsTree.closestPointToPoint(s.center.clone().add(p.offset).applyMatrix4(inv), {});
      if (!r || !r.point) continue;
      const w = r.point.clone().applyMatrix4(e.sm.matrixWorld).sub(p.offset);
      const d = w.distanceToSquared(s.center);
      if (d < bd) { bd = d; s.tip = w; }
    }
  }
  p.subs = live;
  return live;
}
function setOpen(p, on) {
  p.open = on;
  p.closing = false;
  for (const m of p.meshes) m.visible = !on;
  for (const sm of p.subMeshes || []) sm.visible = on;
}
function paintSubs() {
  const p = openPart;
  if (!p || !p.open) return [];
  const hiSel = (p.role === 'hi');
  for (const s of p.subs) for (const e of s.ents) {
    e.sm.material = subSel === s.i ? TINT.sel : hiSel ? e.sm.userData.base : e.m.material;
    e.sm.renderOrder = subSel === s.i ? 150 : e.sm.userData.ro;
  }
  if (p.closing) return [];
  const shown = p.subs.filter((s) => !s.hidden);
  const top = [...shown].sort((a, b) => b.vol - a.vol).slice(0, exploded >= 2 ? 4 : 6);
  const sel = shown.find((s) => s.i === subSel);
  if (sel && !top.includes(sel)) top.push(sel);
  const ref = () => p.center.clone().add(p.offset);
  return top.map((s) => ({ text: subLabel(s), cls: 'sub' + (s.i === subSel ? ' on' : ''), pri: s.i === subSel ? 3 : 0.5 + s.rad,
    act: () => pickSub(s.i), ref, lead: true, get: () => s.tip.clone().add(p.offset).add(s.offset) }));
}
function pickSub(i) {
  const p = state.part && parts.get(state.part);
  if (!p) return;
  if (!exploded) { setExploded(1); renderCard(); }
  subSel = subSel === i ? null : i;
  applyVisual();
  for (const b of document.querySelectorAll('.tira-sub button')) b.setAttribute('aria-pressed', String(Number(b.dataset.sub) === subSel));
  const s = p.subs && p.subs.find((x) => x.i === subSel);
  const u = subList(p.id).find((x) => x.i === subSel);
  for (const q of document.querySelectorAll('.sub-que')) q.textContent = u ? subLabel(u) + (u.que ? ': ' + u.que : '') : '';
  if (s) {
    const core = padBox(s.box.clone().translate(p.goal).translate(s.goal), 0.15);
    focusOn(core, { fill: 0.6, angle: curDir(), ids: [p.id], core });
  } else framePart(p.id, curDir());
}
const INNER = {
  'transmission.gearbox': /^transmission\.(flywheel|clutch_disc|pressure_plate|release_bearing|input_shaft|output_shaft|reverse_idler|differential|gear)/,
  'engine.block': /^(engine\.(crank|piston|connecting_rod|camshaft_(intake|exhaust)|valves_|cylinder_liner|internal)|lubrication\.oil_galler)/,
  'lubrication.oil_pan': /^lubrication\.(oil_pickup|oil_level|oil_strainer)/,
};
const CONTAINERS = Object.keys(INNER);
const openSet = new Set(), innerSet = new Set();
function internalsOf(cid) {
  const out = [];
  for (const q of parts.values()) {
    if (q.id === cid || q.isShell) continue;
    if (info(q.id).dentro_de === cid || (INNER[cid] && INNER[cid].test(q.id))) out.push(q);
  }
  return out;
}
function openContainers(all) {
  openSet.clear(); innerSet.clear();
  for (const cid of CONTAINERS) {
    const c = parts.get(cid);
    if (!c) continue;
    const r = c.role;
    const open = state.part === cid || (exploded && (all || r === 'lit' || r === 'hi'));
    const inner = open ? internalsOf(cid) : [];
    if (!inner.length) continue;
    openSet.add(cid);
    for (const m of c.meshes) m.material = r === 'hi' ? openSel : openMat;
    for (const q of inner) {
      innerSet.add(q.id);
      if (q.role === 'ghost' || q.role === 'ctx' || q.role === 'dim') {
        q.role = 'lit'; q.mode = 0; q.object.visible = true;
        for (const m of q.meshes) { m.material = m.userData.base; m.renderOrder = m.userData.ro; }
      }
    }
  }
}
function outwardNormal(c) {
  const sz = sceneBox.getSize(new THREE.Vector3());
  const y0 = sceneBox.min.y + sz.y * 0.3, b = sz.y * 0.7;
  return new THREE.Vector3((c.x - carCenter.x) / (sz.x * sz.x / 4), (c.y - y0) / (b * b), (c.z - carCenter.z) / (sz.z * sz.z / 4)).normalize();
}
function panelNormal(p) {
  if (!p.normal) p.normal = outwardNormal(p.center);
  return p.normal;
}
function panelAnchor(p) {
  return p.center.clone().add(p.offset).addScaledVector(panelNormal(p), 0.05);
}
function panelDir(p) {
  const n = panelNormal(p);
  const t = Math.abs(n.z) > Math.abs(n.x) ? new THREE.Vector3(-1, 0, 0) : new THREE.Vector3(0, 0, n.z < -0.05 ? -1 : 1);
  const d = n.clone().addScaledVector(UP, 0.35).addScaledVector(t, 0.5).normalize();
  if (d.y < 0.3) { d.y = 0.3; d.normalize(); }
  return d;
}
const EXP_GAIN = [0, 1, 1.8];
const axisDir = (d) => {
  const v = new THREE.Vector3(d.x * Math.abs(d.x), d.y * Math.abs(d.y), d.z * Math.abs(d.z));
  return v.lengthSq() > 1e-12 ? v.normalize() : UP.clone();
};
const mirrorId = (id) => id.replace(/left|right/g, (m) => (m === 'left' ? 'right' : 'left'));
function clearance(p, a, dir) {
  let t = Infinity;
  for (const k of ['x', 'y', 'z']) {
    const dk = dir[k];
    if (Math.abs(dk) < 0.05) continue;
    const gap = p.half[k] + a.half[k] - Math.sign(dk) * (p.center[k] + p.goal[k] - a.center[k] - a.goal[k]);
    t = Math.min(t, Math.max(0, gap) / Math.abs(dk));
  }
  return t === Infinity ? 0 : t;
}
const overlaps = (p, q, k) => {
  for (const ax of ['x', 'y', 'z']) {
    const d = Math.abs(p.center[ax] + p.goal[ax] - q.center[ax] - q.goal[ax]);
    if (d >= (p.half[ax] + q.half[ax]) * k) return false;
  }
  return true;
};
function isThin(p) {
  const s = p.size.toArray().sort((a, b) => b - a);
  return s[0] > 6 * s[1];
}
function isLong(p, span) {
  const s = p.size.toArray().sort((a, b) => b - a);
  return s[0] > 0.6 * span || s[0] > 6 * s[1];
}
function spread(list, anchor, gain, radial, side = 0, sub = false) {
  if (!list.length) return;
  const box = new THREE.Box3();
  for (const p of list) box.union(p.box);
  const span = Math.max(...box.getSize(new THREE.Vector3()).toArray()) || 1;
  const gc = box.getCenter(new THREE.Vector3());
  if (anchor === undefined) {
    const solid = list.filter((p) => !p.isPanel && !isLong(p, span)).sort((a, b) => b.vol - a.vol);
    anchor = solid.length && (solid.length === 1 || solid[0].vol > 2 * solid[1].vol || side) ? solid[0] : null;
  }
  const ac = anchor ? anchor.center : gc;
  const moved = [];
  for (const p of list) {
    p.goal.set(0, 0, 0);
    if (p === anchor) continue;
    if (p.isPanel) {
      p.dir.copy(panelNormal(p));
      p.goal.copy(p.dir).multiplyScalar(gain * (0.12 + 0.3 * p.rad));
      continue;
    }
    let d = p.center.clone().sub(ac);
    if (d.length() < 0.03 * span) d = p.center.clone().sub(gc);
    if (d.length() < 0.03 * span) d = (side ? new THREE.Vector3(0, 0, side) : UP.clone()).multiplyScalar(0.03 * span);
    const dl = d.length();
    p.dir.copy(radial ? d.normalize() : axisDir(d));
    if (side && p.dir.z * side < 0) p.dir.z = -p.dir.z;
    if (sub && anchor && p.box.containsPoint(anchor.center) && anchor.box.containsPoint(p.center) && p.vol > 0.7 * anchor.vol) continue;
    if (!radial && list.length > 2 && (sub ? isThin(p) : isLong(p, span))) {
      p.goal.copy(p.dir).multiplyScalar(gain * Math.min(0.06, 0.15 * dl));
      continue;
    }
    const base = anchor ? Math.min(1.2 * span, clearance(p, anchor, p.dir)) : 0;
    p.goal.copy(p.dir).multiplyScalar(Math.min(1, gain) * base + gain * (0.3 * dl + 0.04 + 0.2 * p.rad));
    moved.push(p);
  }
  const cap = (sub ? 0.9 : 1.6) * span * Math.max(1, gain);
  for (const p of moved) if (p.goal.length() > cap) p.goal.setLength(cap);
  moved.sort((a, b) => a.goal.length() - b.goal.length());
  const fixed = anchor ? [anchor] : [];
  for (let it = 0; it < 4; it++) {
    let changed = false;
    for (let i = 0; i < moved.length; i++) {
      const q = moved[i];
      let c = 0;
      for (const p of [...fixed, ...moved.slice(0, i)]) if (overlaps(p, q, 0.85)) c = Math.max(c, clearance(q, p, q.dir));
      c = Math.min(c * 0.85, Math.max(0, cap - q.goal.length()));
      if (c > 1e-3) { q.goal.addScaledVector(q.dir, c); changed = true; }
    }
    if (!changed) break;
  }
  const inList = new Set(list);
  for (const p of list) {
    if (!/left|right/.test(p.id)) continue;
    const q = parts.get(mirrorId(p.id));
    if (!q || !inList.has(q) || p.id > q.id || p === anchor || q === anchor) continue;
    const x = (p.goal.x + q.goal.x) / 2, y = (p.goal.y + q.goal.y) / 2, z = (p.goal.z - q.goal.z) / 2;
    p.goal.set(x, y, z);
    q.goal.set(x, y, -z);
  }
  for (const cid of CONTAINERS) {
    const c = parts.get(cid);
    if (!c || !inList.has(c)) continue;
    for (const q of internalsOf(cid)) q.goal.copy(c.goal).addScaledVector(q.center.clone().sub(c.center), 0.35 * gain);
  }
}
const cornerOf = (id) => { const m = id.match(/\.(front_left|front_right|rear_left|rear_right|left|right)\./); return m ? m[1] : null; };
function explodeSet(list, gain) {
  const corners = new Map(), rest = [];
  for (const p of list) {
    const k = !p.isPanel && cornerOf(p.id);
    if (!k) { rest.push(p); continue; }
    if (!corners.has(k)) corners.set(k, []);
    corners.get(k).push(p);
  }
  for (const [k, g] of corners) if (g.length < 2) { rest.push(...g); corners.delete(k); }
  spread(rest, undefined, gain, false);
  for (const g of corners.values()) {
    const c = new THREE.Vector3();
    for (const p of g) c.add(p.center);
    c.divideScalar(g.length);
    spread(g, undefined, gain * 0.8, false, Math.sign(c.z - carCenter.z) || 1);
  }
}
function closePart(p, now) {
  for (const s of p.subs || []) s.goal.set(0, 0, 0);
  if (now) { for (const s of p.subs || []) { s.offset.set(0, 0, 0); placeSubs(p); } setOpen(p, false); }
  else p.closing = true;
  if (openPart === p && now) openPart = null;
}
function placeSubs(p) {
  for (const s of p.subs) for (const e of s.ents) e.sm.position.copy(e.m.position).add(tmpL.copy(s.offset).applyMatrix3(e.pinv));
}
function updateExplode(items = []) {
  for (const p of parts.values()) p.goal.set(0, 0, 0);
  const gain = EXP_GAIN[exploded] || 0;
  const keep = gain && state.step == null && state.part && openPart && openPart.id === state.part;
  if (openPart && !keep) {
    if (openPart.id !== state.part) { closePart(openPart, true); subSel = null; } else closePart(openPart, false);
  }
  if (!gain || state.step != null) return;
  const usable = (id) => parts.has(id) && !parts.get(id).isShell;
  if (state.part && usable(state.part)) {
    const sel = parts.get(state.part);
    const subs = subsOf(sel);
    let anchor = sel;
    if (subs) {
      sel.closing = false;
      if (openPart !== sel) { if (openPart) closePart(openPart, true); openPart = sel; setOpen(sel, true); }
      const shown = subs.filter((s) => !s.hidden);
      const big = [...shown].sort((a, b) => b.vol - a.vol)[0];
      for (const s of subs) s.goal.set(0, 0, 0);
      spread(shown, big, exploded >= 2 ? 1.4 : 1, false, 0, true);
      const u = new THREE.Box3();
      for (const s of subs) u.union(s.box.clone().translate(s.goal));
      const size = u.getSize(new THREE.Vector3());
      anchor = { id: sel.id, center: u.getCenter(new THREE.Vector3()), size, half: size.clone().multiplyScalar(0.5), rad: size.length() / 2,
        vol: size.x * size.y * size.z, box: u, goal: new THREE.Vector3(), dir: new THREE.Vector3(), isPanel: sel.isPanel };
      if (exploded < 2) return;
    }
    const near = items.map((it) => it.id).filter(usable).map((id) => parts.get(id));
    const inner = CONTAINERS.includes(state.part) ? internalsOf(state.part) : [];
    spread([anchor, ...new Set([...near, ...(subs ? [] : inner)])].filter((p) => !p.isPanel || sel.isPanel), anchor, gain, true);
    return;
  }
  if (state.group) {
    explodeSet([...new Set(state.group.ids)].filter(usable).map((id) => parts.get(id)), gain);
    return;
  }
  const bySys = new Map();
  for (const p of parts.values()) {
    if (p.isShell) continue;
    const k = p.isPanel ? 'exterior' : info(p.id).sistema || p.id.split('.')[0];
    if (!bySys.has(k)) bySys.set(k, []);
    bySys.get(k).push(p);
  }
  for (const [k, list] of bySys) {
    if (k === 'exterior') { spread(list, null, gain * 1.2, false); continue; }
    explodeSet(list, gain * 0.4);
    const c = new THREE.Vector3();
    for (const p of list) c.add(p.center);
    c.divideScalar(list.length).sub(carCenter);
    const off = axisDir(c).multiplyScalar(gain * (0.3 * c.length() + 0.06));
    for (const p of list) p.goal.add(off);
  }
}
function threeQuarter(d) {
  const v = d.clone();
  const h = Math.hypot(v.x, v.z);
  if (h > 1e-6 && Math.min(Math.abs(v.x), Math.abs(v.z)) / h > 0.35 && v.y > 0.25) return v;
  const side = Math.abs(v.x) > Math.abs(v.z) ? new THREE.Vector3(0, 0, v.z < 0 ? -1 : 1) : new THREE.Vector3(v.x < 0 ? -1 : 1, 0, 0);
  v.y = 0;
  if (v.lengthSq() < 1e-6) v.set(-1, 0, 0);
  return v.normalize().addScaledVector(side, 0.75).normalize().setY(0.55).normalize();
}
const ENG = { list: null, theta: 60, playing: false, slow: false, target: null, on: false, auto: false, shown: -1, step: null, ui: null };
const CARCASS = ['engine.block', 'engine.valve_cover', 'lubrication.oil_pan'];
const STROKES = [
  { nombre: 'Admisión', mid: 450, texto: 'el pistón baja y la válvula de admisión abierta deja entrar aire con bencina.' },
  { nombre: 'Compresión', mid: 630, texto: 'las válvulas se cierran y el pistón sube apretando la mezcla.' },
  { nombre: 'Explosión', mid: 90, texto: 'la chispa de la bujía quema la mezcla y empuja el pistón hacia abajo.' },
  { nombre: 'Escape', mid: 270, texto: 'el pistón vuelve a subir y empuja los gases quemados por la válvula de escape.' },
];
const STEP_STROKE = [0, 1, 2, 3];
const STEP_SPIN = [4, 5, 7];
const RAD = Math.PI / 180;
const cycleOf = (t) => ((t % 720) + 720) % 720;
const strokeAt = (t) => { const c = cycleOf(t); return c < 180 ? 2 : c < 360 ? 3 : c < 540 ? 0 : 1; };
const b2t = (a) => new THREE.Vector3(a[0], a[2], -a[1]);
function engineList() {
  if (ENG.list) return ENG.list;
  ENG.list = [];
  for (const p of parts.values()) {
    const u = p.object.userData || {};
    let kind = null;
    if (u.rod_length && u.crank_axis_origin) kind = /connecting_rod/.test(p.id) ? 'rod' : 'piston';
    else if (u.valve_axis_dir && u.lift != null) kind = 'valve';
    else if (u.axis_origin && u.axis_dir) kind = 'spin';
    if (!kind) continue;
    p.object.updateMatrix();
    const e = { p, kind, u, base: p.object.matrix.clone(), m0: u.model_crank_deg ?? 60 };
    if (kind === 'spin') { e.o = b2t(u.axis_origin); e.ax = b2t(u.axis_dir).normalize(); e.ratio = u.ratio ?? 1; }
    if (kind === 'rod' || kind === 'piston') {
      e.o = b2t(u.crank_axis_origin); e.cyl = b2t(u.cylinder_axis_dir).normalize();
      e.w = b2t(u.crank_axis_dir).normalize().cross(e.cyl).normalize();
      e.r = u.stroke / 2; e.L = u.rod_length; e.ph = u.crank_phase_deg || 0;
    }
    if (kind === 'valve') e.dir = b2t(u.valve_axis_dir).normalize();
    ENG.list.push(e);
  }
  return ENG.list;
}
const strokeLen = (e, f) => e.r * Math.cos(f) + Math.sqrt(e.L * e.L - (e.r * Math.sin(f)) ** 2);
const pinOf = (e, t) => e.o.clone().addScaledVector(e.cyl, strokeLen(e, (t - e.ph) * RAD));
const crankPinOf = (e, t) => { const f = (t - e.ph) * RAD; return e.o.clone().addScaledVector(e.cyl, e.r * Math.cos(f)).addScaledVector(e.w, e.r * Math.sin(f)); };
function liftOf(u, t) {
  const span = u.close_deg - u.open_deg;
  let x = cycleOf(t - (u.crank_phase_deg || 0)) - u.open_deg;
  if (x < 0) x += 720;
  return x <= span ? u.lift * Math.sin(Math.PI * x / span) ** 2 : 0;
}
const engM = [new THREE.Matrix4(), new THREE.Matrix4()], engQ = new THREE.Quaternion();
function poseMatrix(e, t) {
  const M = new THREE.Matrix4();
  if (e.kind === 'spin') {
    M.makeTranslation(e.o.x, e.o.y, e.o.z).multiply(engM[0].makeRotationAxis(e.ax, e.ratio * (t - e.m0) * RAD))
      .multiply(engM[1].makeTranslation(-e.o.x, -e.o.y, -e.o.z));
  } else if (e.kind === 'piston') {
    const d = pinOf(e, t).sub(pinOf(e, e.m0));
    M.makeTranslation(d.x, d.y, d.z);
  } else if (e.kind === 'rod') {
    const P0 = pinOf(e, e.m0), B0 = crankPinOf(e, e.m0), P = pinOf(e, t), B = crankPinOf(e, t);
    engQ.setFromUnitVectors(P0.sub(B0).normalize(), P.sub(B).normalize());
    M.makeTranslation(B.x, B.y, B.z).multiply(engM[0].makeRotationFromQuaternion(engQ)).multiply(engM[1].makeTranslation(-B0.x, -B0.y, -B0.z));
  } else {
    const d = liftOf(e.u, t) - (e.u.model_lift || 0);
    M.makeTranslation(e.dir.x * d, e.dir.y * d, e.dir.z * d);
  }
  return M.multiply(e.base);
}
function setTheta(t) {
  ENG.theta = t;
  for (const e of engineList()) poseMatrix(e, t).decompose(e.p.object.position, e.p.object.quaternion, e.p.object.scale);
}
function engineCtx() {
  if (!engineList().length) return null;
  const g = state.group;
  if (state.part) return state.part === 'engine.block' || engineList().some((e) => e.p.id === state.part) ? 'part' : null;
  if (g && g.kind === 'system' && g.id === 'engine') return 'sys';
  if (g && g.kind === 'stage' && STAGES[g.id].estados.some((x) => x === 'motor_en_marcha' || x === 'arranque')) return 'stage';
  return null;
}
function engineStop() {
  ENG.on = false; ENG.playing = false; ENG.target = null; ENG.auto = false; ENG.step = null;
  setTheta(ENG.list.length ? ENG.list[0].m0 : 60);
}
function goStroke(k) {
  const mid = STROKES[k].mid;
  let t = ENG.theta - cycleOf(ENG.theta) + mid;
  while (t <= ENG.theta + 1e-6) t += 720;
  ENG.playing = false;
  if (reduceMotion) { setTheta(t); ENG.target = null; } else ENG.target = t;
}
function engineSync() {
  const ctx = engineCtx();
  if (!ctx || exploded) { if (ENG.on) engineStop(); return; }
  if (ctx === 'stage') {
    if (!ENG.on && !reduceMotion) { ENG.on = true; ENG.playing = true; ENG.auto = true; }
    return;
  }
  if (ENG.auto) { ENG.auto = false; ENG.playing = false; }
  const step = state.step != null ? state.step : null;
  if (step !== ENG.step) {
    ENG.step = step;
    if (step != null && STEP_STROKE[step] != null) { ENG.on = true; goStroke(STEP_STROKE[step]); }
    else if (step != null && STEP_SPIN.includes(step)) { ENG.on = true; ENG.target = null; ENG.playing = !reduceMotion; ENG.slow = true; }
    else if (step != null && ENG.on) engineStop();
  }
  if (!ENG.on) return;
  for (const id of CARCASS) {
    const c = parts.get(id);
    if (!c) continue;
    c.object.visible = true;
    for (const m of c.meshes) { m.material = openMat; m.renderOrder = 20; }
  }
  for (const e of engineList()) {
    const q = e.p;
    if (q.role === 'ghost' || q.role === 'ctx' || q.role === 'dim') {
      q.role = 'lit'; q.mode = 0; q.object.visible = true;
      for (const m of q.meshes) { m.material = m.userData.base; m.renderOrder = m.userData.ro; }
    }
  }
  if (state.step == null || STEP_STROKE[state.step] != null) {
    for (const id of ['engine.piston_1', 'engine.connecting_rod_1']) {
      const q = parts.get(id);
      if (q) for (const m of q.meshes) { m.material = hiMat(m); m.renderOrder = 150; }
    }
  }
}
function engineStatus() {
  const k = strokeAt(ENG.theta);
  if (!ENG.ui) return;
  const { st, play, slow } = ENG.ui;
  if (k !== ENG.shown || !st.firstChild) {
    ENG.shown = k;
    st.replaceChildren(el('b', null, 'Cilindro 1 · ' + STROKES[k].nombre), ': ' + STROKES[k].texto);
  }
  if (!play.isConnected) { pedir(); return; }
  play.textContent = ENG.playing ? '⏸ Pausar' : '▶ Girar';
  play.setAttribute('aria-label', ENG.playing ? 'Pausar el giro del motor' : 'Hacer girar el motor');
  slow.setAttribute('aria-pressed', String(ENG.slow));
  pedir();
}
function refitEngine() {
  const b = new THREE.Box3();
  for (const id of CARCASS) if (parts.has(id)) b.union(parts.get(id).box);
  if (!b.isEmpty()) focusOn(b, { fill: 0.8, angle: threeQuarter(curDir()), ids: ['engine.block'] });
}
function engineControls(soloEstado) {
  const box = el('div', 'engctl');
  box.setAttribute('role', 'group');
  box.setAttribute('aria-label', 'El motor por dentro');
  box.append(el('div', 'eng-t', 'El motor por dentro'));
  const row = el('div', 'player');
  const play = btn('', () => {
    const was = ENG.on && !exploded;
    if (exploded) { setExploded(0); subSel = null; }
    ENG.on = true; ENG.target = null; ENG.playing = !ENG.playing;
    if (!was) { applyVisual(); refitEngine(); }
    engineStatus();
  });
  if (reduceMotion) { play.disabled = true; play.title = 'Giro automático desactivado por tu preferencia de menos movimiento'; }
  const slow = btn('Lento', () => { ENG.slow = !ENG.slow; engineStatus(); });
  const next = btn('Tiempo ›', () => {
    const was = ENG.on && !exploded;
    if (exploded) { setExploded(0); subSel = null; }
    ENG.on = true;
    goStroke((strokeAt(ENG.target != null ? ENG.target : ENG.theta) + 1) % 4);
    if (!was) { applyVisual(); refitEngine(); }
    engineStatus();
  });
  next.setAttribute('aria-label', 'Avanzar al siguiente tiempo del cilindro 1');
  row.append(play, slow, next);
  const st = el('p', 'text eng-st');
  st.setAttribute('aria-live', 'polite');
  if (soloEstado) box.append(st); else box.append(row, st);
  ENG.ui = { st, play, slow };
  ENG.shown = -1;
  engineStatus();
  if (!ENG.on) { st.textContent = 'Se ve a través de la carcasa: el cigüeñal gira, los pistones suben y bajan y las válvulas se abren.'; ENG.shown = -1; }
  return box;
}
function refitExplode() {
  if (state.step != null) return;
  if (state.part) { if (parts.has(state.part)) framePart(state.part, openPart && openPart.open ? threeQuarter(curDir()) : curDir()); return; }
  const ids = state.group ? state.group.ids.filter((x) => parts.has(x)) : [];
  if (ids.length && state.group.kind !== 'stage') focusOn(boxOf(ids), { fill: 0.88, angle: 'keep', ids });
  else focusOn(exploded ? boxOf([...parts.keys()]) : sceneBox, { fill: 0.9, angle: curDir() });
}
function refresh() { applyVisual(); renderCard(); }

let tween = null;
const curDir = () => camera.position.clone().sub(controls.target).normalize();
function basis(dir) {
  const right = new THREE.Vector3().crossVectors(UP, dir);
  if (right.lengthSq() < 1e-8) right.set(0, 0, -1);
  right.normalize();
  return { right, up: new THREE.Vector3().crossVectors(dir, right).normalize() };
}
function solveView(box, dir, fill, zoomOverride, pts) {
  const { right, up } = basis(dir);
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  const take = (v) => {
    const x = v.dot(right), y = v.dot(up);
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  };
  if (pts && pts.length) for (const v of pts) take(v);
  else for (let i = 0; i < 8; i++) take(tmp.set(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z));
  const fr = freeRect(), H = innerHeight;
  let zoom = zoomOverride != null ? zoomOverride
    : Math.min((fr.r - fr.l) * fill / Math.max(x1 - x0, 1e-3), (fr.b - fr.t) * fill / Math.max(y1 - y0, 1e-3)) * 2 * VIEW / H;
  zoom = THREE.MathUtils.clamp(zoom, controls.minZoom, controls.maxZoom);
  const ppw = H * zoom / (2 * VIEW);
  const ox = ((fr.l + fr.r) / 2 - innerWidth / 2) / ppw, oy = (H / 2 - (fr.t + fr.b) / 2) / ppw;
  const depth = box.getCenter(new THREE.Vector3()).dot(dir);
  const target = new THREE.Vector3().addScaledVector(right, (x0 + x1) / 2 - ox).addScaledVector(up, (y0 + y1) / 2 - oy).addScaledVector(dir, depth);
  return { target, dir: dir.clone().normalize(), zoom };
}
const sph = (d) => new THREE.Spherical().setFromVector3(d);
function goTo(view, instant) {
  pedir();
  if (reduceMotion || instant) {
    tween = null;
    controls.target.copy(view.target);
    camera.position.copy(view.target).addScaledVector(view.dir, 20);
    camera.zoom = view.zoom;
    camera.updateProjectionMatrix();
    return;
  }
  const a = sph(curDir()), b = sph(view.dir);
  let dt = b.theta - a.theta;
  dt = Math.atan2(Math.sin(dt), Math.cos(dt));
  const turn = Math.abs(dt) + Math.abs(b.phi - a.phi);
  tween = { t: 0, dur: 0.55 + Math.min(0.5, turn * 0.25), from: { target: controls.target.clone(), phi: a.phi, theta: a.theta, zoom: camera.zoom },
    to: { target: view.target, phi: b.phi, theta: a.theta + dt, zoom: view.zoom }, dir: view.dir };
}
let focus = { box: null, fill: 0.9 };
function cornersOf(ids) {
  const out = [];
  for (const id of ids) {
    const p = parts.get(id);
    if (!p || p.isShell) continue;
    const b = p.box.clone().translate(p.goal);
    for (let i = 0; i < 8; i++) out.push(new THREE.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z));
  }
  return out.length ? out : null;
}
function focusOn(box, opts = {}) {
  const pts = opts.ids && opts.ids.length > 1 ? cornersOf(opts.ids) : null;
  focus = { box: box.clone(), fill: opts.fill || 0.85, ids: opts.ids || null, core: opts.core || null, pts };
  let dir = tween ? tween.dir.clone() : curDir();
  const big = box.getSize(new THREE.Vector3()).length() > 0.6 * sceneBox.getSize(new THREE.Vector3()).length();
  if (opts.angle === 'best' && big) dir = home.dir.clone();
  else if ((opts.angle === 'best' || opts.angle === 'keep') && opts.ids) dir = bestDir(opts.ids, opts.core || box, opts.angle);
  else if (opts.angle && opts.angle.isVector3) dir = opts.angle.clone().normalize();
  goTo(solveView(box, dir, focus.fill, null, pts), opts.instant);
}
function reframe() {
  if (!focus.box) return;
  const dir = tween ? tween.dir : curDir();
  const v = solveView(focus.box, dir, focus.fill, null, focus.pts);
  if (tween) { tween.to.target = v.target; tween.to.zoom = v.zoom; } else goTo(v);
}
function zoomBy(f) {
  const z = THREE.MathUtils.clamp((tween ? tween.to.zoom : camera.zoom) * f, controls.minZoom, controls.maxZoom);
  const dir = tween ? tween.dir : curDir();
  if (state.part || state.group) { goTo(solveView(focus.core || focus.box || sceneBox, dir, 1, z, focus.core ? null : focus.pts)); return; }
  const fr = freeRect();
  const ndc = new THREE.Vector3(((fr.l + fr.r) / 2 / innerWidth) * 2 - 1, -((fr.t + fr.b) / 2 / innerHeight) * 2 + 1, 0).unproject(camera);
  goTo(solveView(new THREE.Box3(ndc.clone(), ndc.clone()), dir, 1, z));
}

const CANDS = (() => {
  const out = [];
  for (const [el, n, off] of [[0.3, 8, 0], [0.85, 8, 0.5], [-0.6, 6, 0.25]]) {
    for (let i = 0; i < n; i++) {
      const az = (i + off) * 2 * Math.PI / n;
      out.push(new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)));
    }
  }
  out.push(new THREE.Vector3(0.06, 1, 0).normalize(), new THREE.Vector3(0.06, -1, 0).normalize());
  return out;
})();
const angleRay = new THREE.Raycaster();
angleRay.firstHitOnly = true;
function samplePoints(ids, n) {
  const meshes = [];
  for (const id of ids) { const p = parts.get(id); if (p && !p.isShell) meshes.push(...p.meshes); }
  const pts = [];
  if (!meshes.length) return pts;
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let k = 0; k < n; k++) {
    const m = meshes[Math.floor(rnd() * meshes.length)];
    const pos = m.geometry.attributes.position;
    pts.push(new THREE.Vector3().fromBufferAttribute(pos, Math.floor(rnd() * pos.count)).applyMatrix4(m.matrixWorld));
  }
  return pts;
}
let lastAngleMs = 0;
function bestDir(ids, box, mode) {
  const t0 = performance.now();
  const sel = new Set(ids);
  const center = box.getCenter(new THREE.Vector3());
  const samples = [center, ...samplePoints(ids, 13)];
  const occ = [];
  for (const p of parts.values()) if (!p.isShell && !sel.has(p.id) && p.object.visible && (!p.isPanel || p.mode === 0)) occ.push(...p.meshes);
  const freeFrom = (c) => {
    let free = 0;
    for (const s of samples) {
      angleRay.set(tmp.copy(s).addScaledVector(c, 0.004), c);
      angleRay.far = 6;
      const hits = angleRay.intersectObjects(occ, false);
      if (!hits.length) free += 1;
      else if (hits.every((h) => { const r = (parts.get(h.object.userData.pid) || {}).role; return r === 'ghost' || r === 'ctx' || r === 'dim'; })) free += 0.55;
    }
    return free / samples.length;
  };
  const cur = curDir();
  if (mode === 'keep') {
    if (freeFrom(cur) > 0.05) { lastAngleMs = performance.now() - t0; return cur; }
    let near = null, nd = Infinity;
    for (const c of CANDS) {
      if (freeFrom(c) < 0.5) continue;
      const a = c.angleTo(cur);
      if (a < nd) { nd = a; near = c; }
    }
    if (near) { lastAngleMs = performance.now() - t0; return near.clone(); }
  }
  const outward = center.clone().sub(carCenter);
  outward.y *= 0.6;
  if (outward.length() > 0.05) outward.normalize(); else outward.set(0, 0, 0);
  const size = sceneBox.getSize(new THREE.Vector3());
  const low = center.y < sceneBox.min.y + size.y * 0.2;
  let best = null, bestScore = -Infinity;
  for (const c of CANDS) {
    let score = freeFrom(c) + 0.3 * c.dot(outward) + 0.12 * c.dot(cur);
    if (c.y < -0.3) score += low ? 0.15 : -0.6;
    if (c.y > 0.95) score -= 0.08;
    if (score > bestScore) { bestScore = score; best = c; }
  }
  lastAngleMs = performance.now() - t0;
  return best.clone();
}
function boxOf(ids) {
  const b = new THREE.Box3();
  for (const id of ids) if (parts.has(id) && !parts.get(id).isShell) b.union(parts.get(id).box.clone().translate(parts.get(id).goal));
  return b.isEmpty() ? sceneBox.clone() : b;
}
function padBox(b, min) {
  const s = b.getSize(new THREE.Vector3()).length();
  return s < min ? b.clone().expandByScalar((min - s) / 2) : b;
}

const nav = { stack: [], i: -1 };
const snap = () => ({ mode: state.mode, group: state.group ? { kind: state.group.kind, id: state.group.id } : null, part: state.part,
  trail: [...state.trail], step: state.step, tab: state.tab });
const keyOf = (s) => JSON.stringify([s.group, s.part, s.trail, s.step]);
function camNow() {
  return tween ? { target: tween.to.target.clone(), dir: tween.dir.clone(), zoom: tween.to.zoom }
    : { target: controls.target.clone(), dir: curDir(), zoom: camera.zoom };
}
const memory = new Map();
function saveView() {
  if (nav.i < 0) return;
  memory.set(keyOf(snap()), { cam: camNow(), focus: { ...focus }, exploded });
}
function setExploded(n) {
  exploded = Math.max(0, Math.min(2, Number(n) || 0));
}
function enterLevel(s, how) {
  const antes = state.part;
  const mem = how.fresh ? null : memory.get(keyOf(s));
  if (mem) setExploded(mem.exploded);
  applySnap(s);
  refresh();
  if (mem) {
    if (mem.focus && mem.focus.box) focus = { ...mem.focus };
    goTo(mem.cam);
  } else frameSnap(how);
  if (state.part !== antes) nucleo.emitir('pieza:seleccionada', { id: state.part, pieza: state.part ? piezaInfo(state.part) : null });
}
function queryFor(s) {
  const q = new URLSearchParams();
  const g = s.group;
  if (g) q.set({ family: 'fam', system: 'sys', zone: 'zona', maint: 'mant', stage: 'etapa', set: 'piezas' }[g.kind], g.kind === 'stage' ? g.id + 1 : g.id);
  else if (s.mode !== 'sistemas') q.set('modo', s.mode);
  if (s.trail.length) q.set('desde', s.trail.join(','));
  if (s.part) q.set('part', s.part);
  if (s.tab === 'mant') q.set('tab', 'mant');
  if (s.step != null) q.set('step', s.step + 1);
  const str = q.toString().replace(/%2C/g, ',');
  return str ? '?' + str : '';
}
function updateEntry() {
  const e = nav.stack[nav.i];
  if (!e) return;
  e.snap = snap();
  nucleo._historia.reemplazar({ nav: nav.i }, queryFor(e.snap));
}
function applySnap(s) {
  stopSteps();
  state.mode = s.mode || 'sistemas';
  state.group = s.group ? makeGroup(s.group.kind, s.group.id) : null;
  state.part = s.part || null;
  state.trail = [...(s.trail || [])];
  state.tab = s.tab || 'ficha';
  const pasos = stepsNow();
  if (s.step != null && pasos.length && !state.part) {
    state.step = Math.max(0, Math.min(pasos.length - 1, s.step));
    state.stepClock = 0;
    buildFlow(pasos[state.step]);
  }
}
function morph(fn) { return fn(); }
function go(s, how = {}) {
  if (nucleo.hayModales() && !how.inicio) return nucleo.cerrarModales().then(() => go(s, { ...how, from: null }));
  saveView();
  morph(() => {
    enterLevel(s, how);
    const e = { snap: snap() };
    if (how.replace || nav.i < 0) {
      nav.i = Math.max(0, nav.i);
      nav.stack[nav.i] = e;
      nucleo._historia.reemplazar({ nav: nav.i }, queryFor(e.snap));
    } else {
      nav.stack.length = nav.i + 1;
      nav.stack.push(e);
      nav.i = nav.stack.length - 1;
      nucleo._historia.empujar({ nav: nav.i }, queryFor(e.snap));
    }
  }, how.from);
  return Promise.resolve();
}
function alVolver(st) {
  const k = st && st.nav != null ? st.nav : null;
  if (k != null && k === nav.i && nav.stack[k]) return;
  saveView();
  const e = k != null ? nav.stack[k] : null;
  if (!e) { nav.stack = []; nav.i = -1; go(snapFromURL(new URLSearchParams(location.search)), { replace: true, inicio: true }); return; }
  nav.i = k;
  enterLevel(e.snap, {});
}
function hierarchicalBack() {
  const s = snap();
  if (s.step != null) return go({ ...s, step: null });
  if (s.part) {
    if (s.trail.length) return go({ ...s, part: s.trail[s.trail.length - 1], trail: s.trail.slice(0, -1), tab: 'ficha' });
    return go({ ...s, part: null, trail: [], tab: 'ficha' });
  }
  const g = s.group;
  if (g && g.kind === 'system' && famOf(sysOf(g.id).familia)) return go(famSnap(sysOf(g.id).familia));
  if (g) return go({ ...s, mode: s.mode === 'encendido' ? 'sistemas' : s.mode, group: null });
}
function goBack() {
  if (nav.i > 0 && history.state && history.state.v && history.state.nav === nav.i) history.back(); else hierarchicalBack();
}
const back = goBack;
function goToLevel(target) { return go(target); }
const modeFor = (kind) => ({ family: 'sistemas', system: 'sistemas', zone: 'zonas', maint: 'mant', stage: 'encendido', set: 'sistemas' }[kind]);
function selectGroup(kind, id) {
  go({ mode: kind ? modeFor(kind) : state.mode === 'encendido' ? 'sistemas' : state.mode, group: kind ? { kind, id } : null,
    part: null, trail: [], step: null, tab: 'ficha' });
}
function selectPart(id, o = {}) {
  if (!known(id)) return;
  const g = state.group ? { kind: state.group.kind, id: state.group.id } : null;
  let trail = [], angle = g ? 'keep' : 'best';
  if (state.part && state.part !== id) {
    const k = state.trail.indexOf(id);
    trail = k >= 0 ? state.trail.slice(0, k) : [...state.trail, state.part];
    angle = 'keep';
  } else if (state.part === id) trail = [...state.trail];
  const r = go({ mode: state.mode, group: g, part: id, trail, step: null, tab: 'ficha' }, { angle, from: o.from });
  if (o.tab === 'mant' || o.accion) Promise.resolve(r).then(() => abrirAccion(id, o.accion || 'mantencion'));
  return r;
}
function abrirAccion(id, accion) {
  const a = accionesParte(id).find((x) => x.id === accion);
  if (a) a.fn();
  return Boolean(a);
}
function irAPieza(id, o = {}) {
  if (!known(id)) return Promise.resolve(false);
  return Promise.resolve(go({ mode: 'sistemas', group: null, part: id, trail: [], step: null, tab: 'ficha' }, { angle: 'best' }))
    .then(() => { if (o.accion) abrirAccion(id, o.accion); return true; });
}
function irAPiezas(ids, o = {}) {
  const ok = [...new Set(ids || [])].filter(known);
  if (!ok.length) return Promise.resolve(false);
  if (ok.length === 1 && !o.titulo) return irAPieza(ok[0], o);
  const key = ok.join(',');
  if (o.titulo) setNames.set(key, o.titulo);
  return Promise.resolve(go({ mode: 'sistemas', group: { kind: 'set', id: key }, part: null, trail: [], step: null, tab: 'ficha' })).then(() => true);
}
function irARuta(ruta) {
  const q = typeof ruta === 'string' ? new URLSearchParams(ruta.replace(/^[^?]*\?/, '')) : new URLSearchParams(ruta || {});
  return Promise.resolve(go(snapFromURL(q))).then(() => true);
}
function frameSnap(how = {}) {
  const g = state.group;
  if (state.step != null) {
    const ids = stepsNow()[state.step].part_ids.filter((x) => parts.has(x));
    if (ids.length) focusOn(padBox(boxOf(ids), 0.3), { fill: 0.75 });
    return;
  }
  if (state.part) { if (parts.has(state.part)) framePart(state.part, how.angle || 'best'); return; }
  if (!g) return focusOn(sceneBox, { fill: 0.9, angle: how.angle && how.angle.isVector3 ? how.angle : undefined });
  const ids = g.ids.filter((x) => parts.has(x));
  if (!ids.length) return focusOn(sceneBox, { fill: 0.9 });
  if (g.kind === 'system' || g.kind === 'zone') focusOn(boxOf(ids), { fill: 0.88, angle: 'best', ids });
  else if (g.kind === 'stage') focusOn(sceneBox, { fill: 0.9 });
  else focusOn(boxOf(ids), { fill: 0.88, ids });
}
function framePart(id, angle) {
  const p = parts.get(id);
  const pb = p.box.clone().translate(p.goal);
  if (p.open && !p.closing) for (const s of p.subs) pb.union(s.box.clone().translate(p.goal).translate(s.goal));
  const core = padBox(pb, 0.3);
  const box = core.clone();
  const c = core.getCenter(new THREE.Vector3());
  for (const it of linkItems) {
    const w = anchorGoal(it.from);
    if (w.distanceTo(c) < 1.6 + parts.get(it.id).goal.length()) box.expandByPoint(it.stub ? w.clone().add(it.stub) : w);
  }
  const a = angle === 'best' && p.isPanel ? panelDir(p) : angle;
  focusOn(box, { fill: box.equals(core) ? 0.6 : 0.82, angle: a, ids: [id], core });
}
function snapFromURL(q) {
  const s = { mode: 'sistemas', group: null, part: null, trail: [], step: null, tab: 'ficha' };
  const m = MODE_PARAM[(q.get('modo') || '').toLowerCase()];
  if (m) s.mode = m;
  if (q.get('etapa') || m === 'encendido') s.group = { kind: 'stage', id: Math.max(0, Math.min(STAGES.length - 1, Number(q.get('etapa') || 1) - 1)) };
  if (q.get('fam') && famOf(q.get('fam'))) s.group = { kind: 'family', id: q.get('fam') };
  if (q.get('sys') && (knownSys(q.get('sys')) || q.get('sys') === 'exterior')) s.group = { kind: 'system', id: q.get('sys') };
  if (q.get('zona') && data.zonas.some((z) => z.id === q.get('zona'))) s.group = { kind: 'zone', id: q.get('zona') };
  if (q.get('mant') && Mant.valid(q.get('mant'))) s.group = { kind: 'maint', id: q.get('mant') };
  else if (m === 'mant' && !s.group) s.group = { kind: 'maint', id: Mant.home() };
  if (q.get('piezas')) { const ids = q.get('piezas').split(',').filter(known); if (ids.length) s.group = { kind: 'set', id: ids.join(',') }; }
  if (s.group) s.mode = modeFor(s.group.kind);
  if (q.get('part') && known(q.get('part'))) s.part = q.get('part');
  if (s.part && q.get('desde')) s.trail = q.get('desde').split(',').filter((x) => known(x) && x !== s.part);
  if (q.get('tab') === 'mant') s.tab = 'mant';
  if (q.get('step') && s.group && s.group.kind === 'system' && !s.part) s.step = Number(q.get('step')) - 1;
  return s;
}

$('t-cerrar').append(ICO('cerrar'));
$('ctx-atras').append(ICO('atras'));
$('btn-filtros').prepend(ICO('filtros'));
$('btn-buscar').append(ICO('buscar'));
$('btn-buscar').addEventListener('click', (e) => abrirBuscar(e.currentTarget));
$('btn-vista').prepend(ICO('vista'));
$('btn-encuadrar').append(ICO('encuadrar'));
$('cam-in').append(ICO('mas'));
$('cam-out').innerHTML = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg>';
const NIVELES = ['min', 'med', 'max'];
const asa = $('t-asa');
const ASA_FORMA = { min: 'M4 9L22 3L40 9', med: 'M4 3L22 9L40 3', max: 'M4 3L22 9L40 3' };
let nivelFin = 0;
function pintarNivel(n) {
  tarjeta.dataset.nivel = n;
  asa.innerHTML = '<svg viewBox="0 0 44 12" aria-hidden="true"><path d="' + ASA_FORMA[n] + '"/></svg>';
  asa.setAttribute('aria-expanded', String(n !== 'min'));
  asa.setAttribute('aria-label', n === 'min' ? 'Desplegar la ficha' : 'Plegar la ficha');
  try { localStorage.setItem('visor.tarjetaNivel', n === 'min' ? 'min' : 'med'); } catch {}
}
function soltarNivel() {
  clearTimeout(nivelFin);
  tarjeta.classList.remove('moviendo');
  tarjeta.style.height = '';
  tarjeta.style.transition = '';
}
function altosNivel() {
  const antes = tarjeta.dataset.nivel, alto = tarjeta.style.height, mov = tarjeta.classList.contains('moviendo');
  tarjeta.classList.remove('moviendo');
  tarjeta.style.height = '';
  const r = {};
  for (const n of NIVELES) { tarjeta.dataset.nivel = n; r[n] = tarjeta.offsetHeight; }
  if (r.max - r.med < 24) r.max = r.med;
  tarjeta.dataset.nivel = antes;
  tarjeta.style.height = alto;
  tarjeta.classList.toggle('moviendo', mov);
  return r;
}
function ponerNivel(n, altos) {
  const desde = tarjeta.offsetHeight;
  altos = altos || altosNivel();
  if (n === 'max' && altos.max === altos.med) n = 'med';
  soltarNivel();
  pintarNivel(n);
  if (reduceMotion || wide() || Math.abs(desde - altos[n]) < 2) return;
  tarjeta.classList.add('moviendo');
  tarjeta.style.height = desde + 'px';
  tarjeta.offsetHeight;
  tarjeta.style.transition = 'height .24s cubic-bezier(.2, .8, .2, 1)';
  tarjeta.style.height = altos[n] + 'px';
  nivelFin = setTimeout(soltarNivel, 280);
}
pintarNivel(localStorage.getItem('visor.tarjetaNivel') === 'min' ? 'min' : 'med');
asa.addEventListener('click', (e) => { if (e.detail === 0) ponerNivel(tarjeta.dataset.nivel === 'med' ? 'min' : 'med'); });
let arrastre = null;
function asaBaja(e) {
  if (wide() || e.button > 0 || e.target.closest('#t-cerrar')) return;
  soltarNivel();
  const altos = altosNivel();
  arrastre = { id: e.pointerId, y: e.clientY, alto: tarjeta.offsetHeight, altos, movido: false, enAsa: e.currentTarget === asa };
  e.currentTarget.setPointerCapture(e.pointerId);
}
function asaMueve(e) {
  if (!arrastre || e.pointerId !== arrastre.id) return;
  const dy = e.clientY - arrastre.y;
  if (!arrastre.movido && Math.abs(dy) < 6) return;
  arrastre.movido = true;
  tarjeta.classList.add('moviendo');
  tarjeta.style.height = Math.max(arrastre.altos.min, Math.min(arrastre.altos.max, arrastre.alto - dy)) + 'px';
}
function asaSube(e) {
  if (!arrastre || e.pointerId !== arrastre.id) return;
  const a = arrastre, dy = e.clientY - a.y, actual = tarjeta.dataset.nivel;
  arrastre = null;
  if (e.type === 'pointercancel') return ponerNivel(actual, a.altos);
  if (!a.movido) { if (a.enAsa) ponerNivel(actual === 'med' ? 'min' : 'med', a.altos); return; }
  const alto = tarjeta.offsetHeight;
  let n = NIVELES.reduce((m, x) => (Math.abs(a.altos[x] - alto) < Math.abs(a.altos[m] - alto) ? x : m), actual);
  if (n === actual && Math.abs(dy) > 40) n = NIVELES[Math.max(0, Math.min(2, NIVELES.indexOf(actual) + (dy < 0 ? 1 : -1)))];
  ponerNivel(n, a.altos);
}
for (const x of [asa, tarjeta.querySelector('header')]) {
  x.addEventListener('pointerdown', asaBaja);
  x.addEventListener('pointermove', asaMueve);
  x.addEventListener('pointerup', asaSube);
  x.addEventListener('pointercancel', asaSube);
}
$('t-cerrar').addEventListener('click', () => {
  const s = snap();
  if (s.step != null) return go({ ...s, step: null });
  if (s.part) return go({ ...s, part: null, trail: [], tab: 'ficha' });
  return go({ mode: state.mode === 'encendido' ? 'sistemas' : state.mode, group: null, part: null, trail: [], step: null, tab: 'ficha' });
});
$('ctx-atras').addEventListener('click', goBack);
$('btn-filtros').addEventListener('click', (e) => abrirFiltros(e.currentTarget));
$('btn-vista').addEventListener('click', (e) => abrirVista(e.currentTarget));
$('leyenda').addEventListener('click', () => abrirVista($('btn-vista')));
$('btn-encuadrar').addEventListener('click', () => {
  if (state.part && parts.has(state.part)) return framePart(state.part, 'best');
  const ids = state.group ? state.group.ids.filter((x) => parts.has(x)) : [];
  if (ids.length && state.group.kind !== 'stage') focusOn(boxOf(ids), { fill: 0.85, angle: 'best', ids });
  else focusOn(sceneBox, { fill: 0.9 });
});
$('cam-in').addEventListener('click', () => zoomBy(1.6));
$('cam-out').addEventListener('click', () => zoomBy(1 / 1.6));
function quickView(name) {
  const sel = Boolean(focus.box && (state.part || state.group));
  focusOn(sel ? focus.box : sceneBox, { fill: sel ? focus.fill : 0.9, angle: CAM_VIEWS[name], core: sel ? focus.core : null });
}
addEventListener('keydown', (e) => {
  if (e.key !== 'Escape' || e.defaultPrevented || nucleo.hayModales() || nucleo.destino !== 'auto') return;
  if (sheetOpen() || state.step != null) goBack();
});

const raycaster = new THREE.Raycaster();
raycaster.firstHitOnly = true;
function rayAt(x, y) {
  raycaster.setFromCamera(new THREE.Vector2((x / innerWidth) * 2 - 1, -(y / innerHeight) * 2 + 1), camera);
  return raycaster.intersectObjects(pickList, false);
}
function pickAt(x, y, radio = 0) {
  let hits = rayAt(x, y);
  for (const r of radio ? [radio * 0.5, radio] : []) {
    if (hits.length) break;
    for (let k = 0; k < 8; k++) {
      const hs = rayAt(x + Math.cos(k * Math.PI / 4) * r, y + Math.sin(k * Math.PI / 4) * r);
      if (hs.length && (!hits.length || hs[0].distance < hits[0].distance)) hits = hs;
    }
  }
  let hit = hits[0];
  if (hit && openSet.has(hit.object.userData.pid)) hit = hits.find((h) => innerSet.has(h.object.userData.pid)) || hit;
  hoverSub = hit && hit.object.userData.sub != null ? hit.object.userData.sub : null;
  return hit ? hit.object.userData.pid : null;
}
let hoverId = null;
const hoverTag = $('hovertag');
function syncHot() {
  for (const e of document.querySelectorAll('.hot')) e.classList.remove('hot');
  if (hoverId) for (const e of document.querySelectorAll(`[data-pid="${CSS.escape(hoverId)}"]`)) e.classList.add('hot');
}
let hoverKey = null;
function addSubOverlay(s, mat, order) {
  for (const e of s.ents) {
    const o = new THREE.Mesh(e.sm.geometry, mat);
    o.userData.kind = 'hover';
    o.renderOrder = order;
    o.raycast = () => {};
    e.sm.add(o);
    overlays.push(o);
  }
}
function setHover(id, src, x, y, touch) {
  const open = id && openPart && openPart.open && openPart.id === id && src === 'model' ? openPart.subs.find((s) => s.i === hoverSub) : null;
  const key = id ? id + (open ? '#' + open.i : '') : null;
  if (key !== hoverKey) {
    hoverKey = key;
    clearOverlays('hover');
    if (open) { addSubOverlay(open, OUTLINE.hover, 130); addSubOverlay(open, hoverFill, 131); }
    else if (id && parts.has(id) && !(openPart && openPart.open && openPart.id === id)) { addOverlay(id, OUTLINE.hover, 'hover', 130); addOverlay(id, hoverFill, 'hover', 131); }
  }
  if (id !== hoverId) {
    hoverId = id;
    syncHot();
  }
  if (id && src === 'model') {
    const hs = hoverSub != null && openPart && openPart.id === id && openPart.subs ? openPart.subs.find((s) => s.i === hoverSub) : null;
    hoverTag.textContent = hs ? subLabel(hs) : info(id).nombre;
    hoverTag.classList.toggle('touch', Boolean(touch));
    hoverTag.hidden = false;
    const w = hoverTag.offsetWidth, h = hoverTag.offsetHeight;
    const tx = Math.max(4, Math.min(innerWidth - w - 4, x - w / 2)), ty = Math.max(4, y - h - (touch ? 70 : 18));
    hoverTag.style.transform = `translate(${Math.round(tx)}px, ${Math.round(ty)}px)`;
  } else hoverTag.hidden = true;
  pedir();
}
for (const root of [tarjeta, $('migas'), labelLayer]) {
  root.addEventListener('pointerover', (e) => {
    if (e.pointerType !== 'mouse') return;
    const t = e.target.closest('[data-pid]');
    setHover(t ? t.dataset.pid : null, 'dom');
  });
  root.addEventListener('pointerout', (e) => {
    if (e.pointerType !== 'mouse') return;
    if (!e.relatedTarget || !e.relatedTarget.closest || !e.relatedTarget.closest('[data-pid]')) setHover(null, 'dom');
  });
}
let mouse = null, down = null, press = null;
function cancelPress() {
  if (!press) return;
  clearTimeout(press.timer);
  if (press.exploring) { controls.enabled = true; setHover(null); }
  press = null;
}
function startExplore() {
  if (!press) return;
  press.exploring = true;
  controls.enabled = false;
  if (navigator.vibrate) navigator.vibrate(8);
  localStorage.setItem('pistaExplorar', '1');
  setHover(pickAt(press.x, press.y), 'model', press.x, press.y, true);
}
canvas.addEventListener('pointerdown', (e) => {
  ultima = performance.now();
  pedir();
  down = { x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId };
  tween = null;
  if (e.pointerType === 'mouse') return;
  if (press) { cancelPress(); down = null; return; }
  press = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, exploring: false, timer: setTimeout(startExplore, 380) };
});
canvas.addEventListener('pointermove', (e) => {
  if (e.pointerType === 'mouse') {
    if (e.buttons) { mouse = null; if (hoverId) setHover(null); return; }
    mouse = { x: e.clientX, y: e.clientY };
    pedir();
    return;
  }
  if (!press || e.pointerId !== press.id) return;
  if (!press.exploring) {
    if (Math.hypot(e.clientX - press.x0, e.clientY - press.y0) > 10) clearTimeout(press.timer);
    return;
  }
  press.x = e.clientX; press.y = e.clientY;
  setHover(pickAt(press.x, press.y), 'model', press.x, press.y, true);
});
canvas.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') { mouse = null; setHover(null); } });
canvas.addEventListener('pointercancel', cancelPress);
canvas.addEventListener('pointerup', (e) => {
  if (press && e.pointerId === press.id) {
    const exploring = press.exploring, id = hoverId;
    cancelPress();
    if (exploring) { down = null; if (id) selectPart(id); return; }
  }
  if (!down || e.pointerId !== down.id) return;
  const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y);
  const quick = performance.now() - down.t < 500;
  down = null;
  if (moved > (e.pointerType === 'mouse' ? 6 : 12) || !quick) return;
  const id = pickAt(e.clientX, e.clientY, e.pointerType === 'mouse' ? 0 : 16);
  if (id) {
    const g = state.group;
    const p = parts.get(id);
    if (g && g.kind === 'system' && !state.part && state.step == null && info(id).sistema !== g.id && p && p.mode === 1) {
      return selectGroup('system', info(id).sistema);
    }
    selectPart(id);
  } else if (state.part) goBack();
});
const clock = new THREE.Clock();
const tmpL = new THREE.Vector3();
let linksStale = false;
let roTimer = 0;
const ro = new ResizeObserver(() => {
  frCache = null;
  cancelAnimationFrame(roTimer);
  roTimer = requestAnimationFrame(() => { if (activo && arrancado) reframe(); pedir(); });
});
for (const x of [tarjeta, $('ctx'), $('leyenda'), $('abajo')]) ro.observe(x);
addEventListener('resize', () => { resize(); layoutUI(); reframe(); for (const it of labelItems) it.w = 0; });
controls.addEventListener('change', pedir);
function pausar() { activo = false; }
function reanudar() {
  if (activo && pedido) return;
  activo = true;
  resize();
  frCache = null;
  clock.getDelta();
  for (const it of labelItems) it.w = 0;
  pedir();
}

Mant.init({ data, el, btn, lbl, txt, more, clip, info, sysOf, maintOf, renderMaint, selectPart, fmtKm, has: known, legacy: params.get('mant'),
  estado: (id) => nucleo.estadoDe(id),
  setSub: (t) => { if (mantModal) mantModal.subtitulo(t); },
  open: mantOpen });
const MODE_PARAM = { sistemas: 'sistemas', zonas: 'zonas', encendido: 'encendido', cuando: 'encendido', mantencion: 'mant', mant: 'mant' };
nucleo.escuchar('capa:cambio', () => { applyVisual(); renderCard(); });
nucleo.escuchar('acciones:cambiaron', () => { if (state.part) renderCard(); });
nucleo.escuchar('servidor:estado', () => renderCard());
aplicarMateriales();
refresh();
focusOn(sceneBox, { fill: 0.9, instant: true });
$('loading').remove();
arrancado = true;
const inicial = snapFromURL(params);
go(inicial, { replace: true, fresh: true, inicio: true });
if (params.get('vista') && CAM_VIEWS[params.get('vista')]) quickView(params.get('vista'));
if (inicial.part && inicial.tab === 'mant') abrirAccion(inicial.part, 'mantencion');
if (coarse && !localStorage.getItem('pistaExplorar') && nucleo.destino === 'auto') {
  nucleo.toast('Consejo: mantén el dedo sobre el auto para ver el nombre de cada pieza; suéltalo sobre una para elegirla.', { duracion: 8000 });
}

function frame() {
  pedido = false;
  if (!activo) return;
  const raw = clock.getDelta();
  const dt = Math.min(raw, 0.05);
  if (tween) {
    tween.t = Math.min(1, tween.t + Math.min(raw, 0.25) / tween.dur);
    const k = tween.t < 0.5 ? 4 * tween.t ** 3 : 1 - Math.pow(-2 * tween.t + 2, 3) / 2;
    controls.target.lerpVectors(tween.from.target, tween.to.target, k);
    const s = new THREE.Spherical(20, THREE.MathUtils.lerp(tween.from.phi, tween.to.phi, k), THREE.MathUtils.lerp(tween.from.theta, tween.to.theta, k));
    camera.position.setFromSpherical(s).add(controls.target);
    camera.zoom = tween.from.zoom + (tween.to.zoom - tween.from.zoom) * k;
    camera.updateProjectionMatrix();
    if (tween.t >= 1) tween = null;
  }
  let moving = false;
  for (const p of parts.values()) {
    if (p.offset.distanceToSquared(p.goal) > 1e-8) {
      moving = true;
      if (reduceMotion || p.offset.distanceToSquared(p.goal) < 1e-6) p.offset.copy(p.goal); else p.offset.lerp(p.goal, 1 - Math.exp(-dt * 7));
      p.object.position.copy(p.basePos).add(tmpL.copy(p.offset).applyMatrix3(p.pinv));
    }
  }
  if (ENG.on && (ENG.playing || ENG.target != null)) {
    let t = ENG.theta + (ENG.slow ? 60 : 240) * dt;
    if (ENG.target != null && t >= ENG.target) { t = ENG.target; ENG.target = null; }
    setTheta(t);
    engineStatus();
  }
  if (openPart && openPart.subs) {
    let sm = false;
    for (const s of openPart.subs) {
      if (s.offset.distanceToSquared(s.goal) > 1e-8) {
        sm = true;
        if (reduceMotion || s.offset.distanceToSquared(s.goal) < 1e-6) s.offset.copy(s.goal); else s.offset.lerp(s.goal, 1 - Math.exp(-dt * 7));
      }
    }
    placeSubs(openPart);
    if (sm) moving = true;
    else if (openPart.closing) { setOpen(openPart, false); openPart = null; applyVisual(); }
  }
  if (moving) { linksStale = true; if (linkItems.length) { scene.updateMatrixWorld(); drawLinks(); } }
  else if (linksStale) { linksStale = false; scene.updateMatrixWorld(); if (linkItems.length) drawLinks(); }
  if (mouse) { const m = mouse; mouse = null; setHover(pickAt(m.x, m.y), 'model', m.x, m.y, false); }
  const thick = 2 * VIEW / (innerHeight * camera.zoom);
  for (const m of outlineMats) m.uniforms.uThick.value = m.userData.px * thick;
  const pulse = reduceMotion ? 0.5 : 0.5 + 0.5 * Math.sin(clock.elapsedTime * 6);
  OUTLINE.hover.uniforms.uOpacity.value = 0.6 + 0.35 * pulse;
  hoverFill.opacity = 0.18 + 0.22 * pulse;
  if (state.step != null) {
    updateFlow(dt);
    if (state.playing) {
      state.stepClock += dt;
      if (state.stepClock > 6) {
        if (state.step < stepsNow().length - 1) gotoStep(state.step + 1);
        else { state.playing = false; renderCard(); }
      }
    }
  }
  const cambio = controls.update();
  placeLabels();
  renderer.render(scene, camera);
  if (tween || moving || cambio || linksStale || hoverKey || (ENG.on && (ENG.playing || ENG.target != null))
    || (state.step != null && (state.playing || (flow.points && !reduceMotion))) || performance.now() - ultima < 400) pedir();
}
nucleo._conectarVisor({ pausar, reanudar, alVolver, irAPieza, irAPiezas, irARuta, pieza: piezaInfo, datos: () => data });
pedir();
window.__viewer = { ENG, setTheta, engineList, pinOf, crankPinOf, get openPart() { return openPart; },
  parts, selectPart, selectGroup, state, addModel: (root) => { addModel(root); refresh(); focusOn(sceneBox, { fill: 0.9 }); }, THREE, scene, camera, controls,
  freeRect, focusInfo: () => ({ focus, lastAngleMs }), nav, memory, goBack, camNow, show, get vis() { return vis; }, pickAt, setHover,
  linkInfo: () => linkItems.map((it) => ({ id: it.id, role: it.role, from: anchorWorld(it.from).toArray(), to: anchorWorld(it.to).toArray() })),
  get activo() { return activo; }, ready: true,
};
