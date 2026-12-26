// Interiores: carga los edificios con interior y los construye por tesela
import * as THREE from 'three';
import { B, Store } from './core.js';
import * as SH from './shops.js';
import * as FD from './food.js';
import * as SC from './school.js';
import * as CV from './civic.js';
import * as ML from './mall.js';
import * as BR from './brands.js';
import * as S3 from './s3.js';
import { Grupo } from '../models.js';
import { buildStaff, staffGroup, staffUpdate as staffAnim } from './staff.js';
export { staffNear } from './staff.js';

const BY_ID = new Map(), BY_TILE = new Map(); let LOADED = false;
export async function loadInteriors(url = './data/interiors.json') {
  try { const list = await (await fetch(url)).json(); for (const s of list) { BY_ID.set(s.id, s); const k = s.tile[0] + '_' + s.tile[1]; (BY_TILE.get(k) || BY_TILE.set(k, []).get(k)).push(s); } LOADED = true; } catch (e) { console.warn('interiores', e); }
}
// ¿el punto está cerca de una caja/mostrador del local? (si el local no tiene ninguna registrada, vale estar adentro)
export function tillAt(x, z) { const s = specAt(x, z); if (!s) return null; const t = s.tills || [], ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; if (!t.length) return { spec: s, near: true };
  for (const r of t) { const dx = Math.max(r[0] + ox - x, 0, x - r[2] - ox), dz = Math.max(r[1] + oz - z, 0, z - r[3] - oz); if (dx * dx + dz * dz < 9) return { spec: s, near: true }; } return { spec: s, near: false }; }
export function allSpecs(kinds) { const out = []; for (const sp of BY_ID.values()) { if (!kinds.includes(sp.kind) || !sp.rect) continue; const r = sp.rect, ox = sp.tile[0] * 4000, oz = sp.tile[1] * 4000; out.push({ key: sp.key, name: sp.name, kind: sp.kind, x: (r[0] + r[2]) / 2 + ox, z: (r[1] + r[3]) / 2 + oz }); } return out; }
export function inMall(i, j, flat) { const L = BY_TILE.get(i + '_' + j); if (!L || !flat.length) return false; let cx = 0, cz = 0; const n = flat.length / 2; for (let k = 0; k < n; k++) { cx += flat[2 * k]; cz += flat[2 * k + 1]; } cx /= n; cz /= n;
  for (const s of L) if ((s.kind === 'paseo' || String(s.kind).startsWith('shopping')) && cx > s.rect[0] && cx < s.rect[2] && cz > s.rect[1] && cz < s.rect[3]) return true; return false; }
export const isCustom = (id) => BY_ID.has(id);
const KINDS = {
  open25: (b) => SH.open25(b), almacen: (b, s) => SH.almacen(b, s.name, s.roads), mckio: (b, s) => s.mall ? ML.local(b, s) : SH.mckio(b), tucuman: (b) => SH.tucuman(b),
  laanonima: (b) => SH.laanonima(b), carrefour: (b, s) => s.mall ? ML.local(b, s) : SH.carrefour(b),
  mostaza: (b) => FD.fastfood(b, 'mostaza'), kfc: (b, s) => s.mall ? ML.local(b, s) : FD.fastfood(b, 'kfc'), mcdonalds: (b, s) => s.mall ? ML.local(b, s) : FD.fastfood(b, 'mcdonalds'), starbucks: (b, s) => s.mall ? ML.local(b, s) : FD.fastfood(b, 'starbucks'),
  municipalidad: (b, s) => ML.local(b, s), centro_atencion: (b, s) => ML.local(b, s), zapatillas: (b, s) => ML.local(b, s),
  escuela: (b, s) => SC.escuela(b, s), kinder: (b, s) => SC.kinder(b, s), comunitario: (b, s) => CV.comunitario(b, s), biblioteca: (b, s) => CV.biblioteca(b, s), salud: (b, s) => CV.salud(b, s),
  comisaria: (b, s) => CV.comisaria(b, s), kiosco_mun: (b, s) => CV.kioscoMun(b, s), cef: (b, s) => CV.cef(b, s), paseo: (b, s) => ML.paseo(b, s), rodriguez: (b, s) => CV.rodriguez(b, s),
};
for (const k of BR.BRAND_KINDS) if (k !== 'mcpostres') KINDS[k] = (b, s) => s.mall ? ML.local(b, s) : BR.brand(b, s);
import * as CINE from './cine.js';
import * as INST from './inst.js';
for (const k of ['bomberos','hospital','teatro','universidad','reciclaje','vivero','capilla','palacio','optica','patio']) KINDS[k] = (b, s) => { INST[k](b, s); if (s.mall && ML.LOGOS[k]) ML.plate(b, s.doorU ?? b.W / 2, k, s.n ?? 0); };
KINDS.cine = (b, s) => CINE.cine(b, s);
KINDS.ypf = (b, s) => S3.ypf(b, s); KINDS.terminal = (b, s) => S3.terminal(b, s); KINDS.plaza = (b, s) => S3.plaza(b, s);
KINDS.mcpostres = (b, s) => BR.mcpostres(b, s); KINDS.shopping = (b, s) => BR.shopping(b, s, KINDS); KINDS.void = () => {};
const EXT = {}; export function register(kind, fn) { KINDS[kind] = fn; }
function generic(b) { b.solid(0, 0, b.W, b.D, 0, 6, 0xcccccc); }
// ---- Interiores por demanda: solo se construyen los edificios cercanos al jugador (el resto es una caja liviana) ----
const NEAR = 190, FAR = 300; const CTRL = new Set(); let acc = 0;
const PH = { plaza: 0.3, ypf: 6.5, terminal: 9.5, paseo: 12.4, shopping: 7.6, mostaza: 7.4, carrefour: 8, laanonima: 7, tucuman: 6, escuela: 4.5, kinder: 4, cef: 12, salud: 5, comisaria: 5 };
const proxyMat = new THREE.MeshStandardMaterial({ color: 0xd9d5cb, roughness: 0.9 });
function placeholder(s) { const [x0, z0, x1, z1] = s.rect; const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, PH[s.kind] || 5, z1 - z0), proxyMat); m.position.set((x0 + x1) / 2, (PH[s.kind] || 5) / 2, (z0 + z1) / 2); return m; }
function buildSlot(sl, i, j, cols) {
  const s = sl.s, store = new Store(), g = new THREE.Group(), staff = []; const b = new B(s, store);
  try { (KINDS[s.kind] || generic)(b, s); } catch (e) { console.warn('interior', s.key, e); }
  try { buildStaff(b, s, staff); for (const q of b.sub || []) buildStaff(q.b, q.s, staff); } catch (e) { console.warn('staff', s.key, e); }
  store.meshes(g); if (staff.length) g.add(staffGroup(staff, i, j));
  if (store.mod.length) { const mg = new Grupo({ env: 1, max: 90, cap: store.mod.length + 4 }); for (const [id, x, y, z, ry, col, k] of store.mod) mg.add(id, x + i * 4000, y, z + j * 4000, ry, col, k); sl.mg = mg; }
  sl.g = g; sl.cols = store.cols; for (const c of store.cols) cols.push(c); sl.ph.visible = false; return g;
}
function dropSlot(sl, cols) {
  if (!sl.g) return; if (sl.mg) { sl.mg.quitar(); sl.mg = null; } sl.g.parent?.remove(sl.g); sl.g.traverse(o => { if (o.isMesh) o.geometry.dispose(); });
  const set = new Set(sl.cols); for (let k = cols.length - 1; k >= 0; k--) if (set.has(cols[k])) cols.splice(k, 1);
  sl.g = null; sl.cols = null; sl.ph.visible = !sl.s.kind.startsWith('void');
}
// devuelve { group }: las colisiones van entrando y saliendo del arreglo `cols` de la tesela
export function buildTileInteriors(i, j, cols) {
  const list = BY_TILE.get(i + '_' + j); if (!list) return null; const group = new THREE.Group(), slots = [];
  for (const s of list) { const ph = placeholder(s); ph.visible = s.kind !== 'void'; group.add(ph); slots.push({ s, ph, g: null, cols: null }); }
  const ox = i * 4000, oz = j * 4000;
  const ctrl = { group, update(px, pz, force) {
    if (!group.parent) { for (const sl of slots) dropSlot(sl, cols); CTRL.delete(ctrl); return; }
    const lx = px - ox, lz = pz - oz; let built = 0;
    let best = null, bd = NEAR;
    for (const sl of slots) { const [x0, z0, x1, z1] = sl.s.rect, dx = Math.max(x0 - lx, 0, lx - x1), dz = Math.max(z0 - lz, 0, lz - z1), d = Math.hypot(dx, dz);
      if (!sl.g && d < bd) { if (force) { group.add(buildSlot(sl, i, j, cols)); } else { best = sl; bd = d; } } else if (sl.g && d > FAR) dropSlot(sl, cols); }
    if (best) group.add(buildSlot(best, i, j, cols)); } };
  CTRL.add(ctrl); return ctrl;
}
export function staffUpdate(dt, px, pz, t) { staffAnim(dt, px, pz, t); acc += dt; if (acc > 0.2) { acc = 0; for (const c of CTRL) c.update(px, pz); } }
export function forceInteriors(px, pz) { for (const c of CTRL) c.update(px, pz, true); } // (pruebas / teletransporte)

// interior (spec) que contiene el punto, el más chico (un local dentro de un Paseo gana sobre el Paseo)
export function specAt(x, z) { let best = null, ba = 1e18; const ci = Math.floor(x / 4000), cj = Math.floor(z / 4000);
  for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) for (const s of BY_TILE.get(i + '_' + j) || []) { if (s.kind === 'void') continue; const r = s.rect, ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; if (x < r[0] + ox || x > r[2] + ox || z < r[1] + oz || z > r[3] + oz) continue; const a = (r[2] - r[0]) * (r[3] - r[1]); if (a < ba) { ba = a; best = s; } }
  return best; }
