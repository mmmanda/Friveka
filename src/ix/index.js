// Interiores: carga los edificios con interior y los construye por tesela
import * as THREE from 'three';
import { B, Store } from './core.js';
import * as SH from './shops.js';
import * as FD from './food.js';
import * as SC from './school.js';
import * as CV from './civic.js';
import * as ML from './mall.js';
import * as BR from './brands.js';
import { buildStaff, staffGroup, staffUpdate } from './staff.js';
export { staffUpdate };

const BY_ID = new Map(), BY_TILE = new Map(); let LOADED = false;
export async function loadInteriors(url = './data/interiors.json') {
  try { const list = await (await fetch(url)).json(); for (const s of list) { BY_ID.set(s.id, s); const k = s.tile[0] + '_' + s.tile[1]; (BY_TILE.get(k) || BY_TILE.set(k, []).get(k)).push(s); } LOADED = true; } catch (e) { console.warn('interiores', e); }
}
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
KINDS.mcpostres = (b, s) => BR.mcpostres(b, s); KINDS.shopping = (b, s) => BR.shopping(b, s, KINDS); KINDS.void = () => {};
const EXT = {}; export function register(kind, fn) { KINDS[kind] = fn; }
function generic(b) { b.solid(0, 0, b.W, b.D, 0, 6, 0xcccccc); }
// construye los interiores de la tesela i,j; devuelve { group, cols }
export function buildTileInteriors(i, j) {
  const list = BY_TILE.get(i + '_' + j); if (!list) return null; const store = new Store(); const grp = new THREE.Group(); const staff = [];
  for (const s of list) { const b = new B(s, store); try { (KINDS[s.kind] || generic)(b, s); } catch (e) { console.warn('interior', s.key, e); } try { buildStaff(b, s, staff); for (const q of b.sub || []) buildStaff(q.b, q.s, staff); } catch (e) { console.warn('staff', s.key, e); } }
  store.meshes(grp); if (staff.length) grp.add(staffGroup(staff, i, j)); return { group: grp, cols: store.cols, stairs: store.stairs };
}
