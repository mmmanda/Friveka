// Modelos 3D de Friveka: cada objeto existe una sola vez (con 3 niveles de detalle) y se dibuja por instancias en toda la ciudad.
// Los objetos se agregan en grupos (una cuadra, un local, un piso). En cada actualización se eligen los visibles y su nivel según la distancia.
import * as THREE from 'three';
import { Q, QI } from './quality.js';
import { propMaterial, vidrioMaterial, ambienteInterior } from './propmat.js';
const BASE = './assets/models/', V = new URL(import.meta.url).search; // misma versión que el código para no mezclar cachés
const BAJO = QI === 0, REL = QI >= 1 && QI <= 3, DET = [0.42, 0.75, 1.1, 1.6, 0.6][QI] ?? 1; // cuánto se acerca el cambio de nivel
export const MO = { meta: null, sets: {}, listo: false, tris: 0, dib: 0, inst: 0 };
const grupos = new Set(), pools = new Map(), piezas = [], idPieza = new Map(), solos = new Set(); let escena = null, rend = null, sucio = true, sucioD = true;
export const medidas = id => (MO.meta && MO.meta.m[id] ? MO.meta.m[id].d : [1, 1, 1]);
export const existe = id => !!(MO.meta && MO.meta.m[id]);

export async function iniciarModelos(scene, renderer) { escena = scene; rend = renderer; MO.meta = await (await fetch(BASE + 'modelos.json' + V)).json(); return MO.meta; }
const texturas = new THREE.TextureLoader();
const tex = (u, srgb) => texturas.loadAsync(BASE + u + V).then(t => { t.anisotropy = Math.min(8, Q.aniso); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t; });
// carga un conjunto (geometría + atlas). Se puede llamar muchas veces: solo baja una.
export function pedir(conj) { const S = MO.meta && MO.meta.sets[conj]; if (!S) return Promise.resolve(null); if (MO.sets[conj]) return MO.sets[conj].p; const o = MO.sets[conj] = { listo: false, mats: [] };
  o.p = (async () => { const bin = fetch(BASE + conj + '.bin' + V).then(r => r.arrayBuffer()); const pag = [];
    for (let k = 0; k < S.pag; k++) { const n = conj + k; pag.push(Promise.all([tex(n + (QI >= 2 && QI <= 3 ? '_c.webp' : '_c2.webp'), true), REL ? tex(n + '_n.jpg') : null, REL ? tex(n + '_o.webp') : null])); }
    o.bin = await bin; for (const p of pag) { const [color, normal, orm] = await p; o.mats.push({ t: { color, normal, orm }, m: {} }); } o.listo = true; sucio = sucioD = true; for (const s of solos) s.armar(); return o; })().catch(e => { console.warn('modelos', conj, e); delete MO.sets[conj]; return null; });
  return o.p; }
const vid = {};
function material(conj, p, env, doble, vidrio) { const c = MO.sets[conj]; const amb = env && !BAJO ? ambienteInterior(rend) : null;
  if (vidrio) return vid[env] || (vid[env] = vidrioMaterial({ interior: !!env, env: amb }));
  const q = c.mats[p], k = env + (doble ? 'd' : ''); return q.m[k] || (q.m[k] = propMaterial(q.t, { interior: !!env, env: amb, envK: .7, doble, simple: BAJO })); }

// ---------- geometría ----------
function geometria(conj, d, z, vidrio) { // d = datos del modelo, z = rango en el paquete
  if (z.g) return z.g; const b = MO.sets[conj].bin, n = z.n, g = new THREE.BufferGeometry(); const q = new Int16Array(b, z.o, n * 4), P = new Float32Array(n * 3), e = d.e / 32767; for (let i = 0; i < n; i++) { P[3 * i] = q[4 * i] * e + d.c[0]; P[3 * i + 1] = q[4 * i + 1] * e + d.c[1]; P[3 * i + 2] = q[4 * i + 2] * e + d.c[2]; }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); let o = z.o + n * 8; g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(b, o, n * 4), 4, true)); o += n * 4;
  if (vidrio) g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4), 4, true)); else g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(b, o, n * 2), 2, true));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, z.i, z.m), 1)); return (z.g = g); }
// una pieza = (modelo, parte). Los modelos con partes móviles (puertas) se agregan parte por parte.
function pieza(id, parte) { const k = id + '|' + parte; let i = idPieza.get(k); if (i !== undefined) return i; const d = MO.meta.m[id], z = d && d.z[parte]; if (!z) { idPieza.set(k, -1); return -1; }
  const r = d.r; i = piezas.length; piezas.push({ id, parte, d, z, r, l0: ((2.2 + r * 3.2) * DET) ** 2, l1: ((5 + r * 9) * DET) ** 2, max: Math.min(700, 24 + r * 95) * (BAJO ? .75 : 1) }); idPieza.set(k, i); return i; }
class Pool { constructor(p, lod, env, din) { this.p = p; this.n = 0; this.cap = 0; this.ms = []; this.din = din; const d = p.d; this.def = [];
    const z = p.z[lod], v = p.z['v' + lod]; if (z) this.def.push([geometria(d.s, d, z), material(d.s, d.p, env, d.doble), lod < 2]); if (v) this.def.push([geometria(d.s, d, v, true), material(d.s, d.p, env, false, true), false]); this.tri = this.def.reduce((a, q) => a + q[0].index.count / 3, 0); this.crecer(din ? 8 : 16); }
  crecer(c) { const M = new Float32Array(c * 16), C = new Float32Array(c * 3); if (this.M) { M.set(this.M); C.set(this.C); } this.M = M; this.C = C; this.cap = c; const vis = this.ms.length ? this.ms[0].visible : false; for (const m of this.ms) { escena.remove(m); m.dispose(); } this.ms = [];
    const im = new THREE.InstancedBufferAttribute(M, 16), ic = new THREE.InstancedBufferAttribute(C, 3); im.setUsage(THREE.DynamicDrawUsage); ic.setUsage(THREE.DynamicDrawUsage); this.im = im; this.ic = ic;
    for (const [g, mat, som] of this.def) { const m = new THREE.InstancedMesh(g, mat, 0); m.instanceMatrix = im; if (g.attributes.uv) m.instanceColor = ic; m.count = 0; m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = som; m.receiveShadow = !!g.attributes.uv; m.renderOrder = g.attributes.uv ? 31 : 41; m.visible = vis; escena.add(m); this.ms.push(m); } }
  cerrar() { const n = this.n; for (const m of this.ms) { m.count = n; m.visible = n > 0; } if (!n) return; MO.tris += n * this.tri; MO.dib += this.ms.length; MO.inst += n; this.im.clearUpdateRanges(); this.im.addUpdateRange(0, n * 16); this.im.needsUpdate = true; this.ic.clearUpdateRanges(); this.ic.addUpdateRange(0, n * 3); this.ic.needsUpdate = true; } }
function pool(i, lod, env, din) { const k = i * 16 + lod * 4 + env * 2 + din; let q = pools.get(k); if (!q) pools.set(k, q = new Pool(piezas[i], lod, env, din)); return q; }

// ---------- grupos de objetos ----------
const col = new THREE.Color();
export class Grupo {
  // env: 0 exterior, 1 interior · din: se mueve en cada cuadro · max: distancia a la que deja de dibujarse
  constructor(o = {}) { this.env = o.env ? 1 : 0; this.din = o.din ? 1 : 0; this.max = o.max || 1e9; this.vis = true; this.n = 0; this.cap = 0; this.lodMin = o.lodMin || 0; this.sin = new Set(); this.reservar(o.cap || 32); this.c = [0, 0, 0]; this.r = 0; this.mal = true; grupos.add(this); this.toca(); }
  toca() { if (this.din) sucioD = true; else sucio = true; }
  reservar(c) { const M = new Float32Array(c * 16), C = new Float32Array(c * 3), p = new Int16Array(c); if (this.cap) { M.set(this.M); C.set(this.C); p.set(this.p); } this.M = M; this.C = C; this.p = p; this.cap = c; }
  // agrega un objeto apoyado en (x,y,z) con giro ry; devuelve su índice (o el del primero si tiene partes)
  add(id, x, y, z, ry = 0, color = null, s = 1, parte = null) { if (!MO.meta || !MO.meta.m[id]) return -1; const ps = parte ? [parte] : Object.keys(MO.meta.m[id].z); let i0 = -1;
    for (const q of ps) { const pi = pieza(id, q); if (pi < 0) continue; if (this.n >= this.cap) this.reservar(this.cap * 2); const i = this.n++; if (i0 < 0) i0 = i; this.p[i] = pi; this.color(i, color); this.poner(i, x, y, z, ry, s); }
    pedir(MO.meta.m[id].s); this.mal = true; return i0; }
  color(i, c) { if (c === null || c === undefined) { this.C[3 * i] = this.C[3 * i + 1] = this.C[3 * i + 2] = 1; } else { col.set(c); this.C[3 * i] = col.r; this.C[3 * i + 1] = col.g; this.C[3 * i + 2] = col.b; } this.toca(); }
  poner(i, x, y, z, ry = 0, s = 1) { const c = Math.cos(ry) * s, n = Math.sin(ry) * s, M = this.M, o = i * 16; M[o] = c; M[o + 1] = 0; M[o + 2] = -n; M[o + 3] = 0; M[o + 4] = 0; M[o + 5] = s; M[o + 6] = 0; M[o + 7] = 0; M[o + 8] = n; M[o + 9] = 0; M[o + 10] = c; M[o + 11] = 0; M[o + 12] = x; M[o + 13] = y; M[o + 14] = z; M[o + 15] = 1; this.mal = true; this.toca(); }
  matriz(i, m) { this.M.set(m.elements, i * 16); this.mal = true; this.toca(); }
  ocultar(i, si = true) { if (si) this.sin.add(i); else this.sin.delete(i); this.toca(); }
  esfera() { this.mal = false; if (!this.n) { this.r = 0; return; } let a = 1e9, b = 1e9, c = 1e9, d = -1e9, e = -1e9, f = -1e9; const M = this.M; for (let i = 0; i < this.n; i++) { const o = i * 16, r = piezas[this.p[i]].r, x = M[o + 12], y = M[o + 13], z = M[o + 14]; a = Math.min(a, x - r); d = Math.max(d, x + r); b = Math.min(b, y - r); e = Math.max(e, y + r); c = Math.min(c, z - r); f = Math.max(f, z + r); }
    this.c[0] = (a + d) / 2; this.c[1] = (b + e) / 2; this.c[2] = (c + f) / 2; this.r = Math.hypot(d - a, e - b, f - c) / 2; }
  mostrar(v) { if (this.vis !== v) { this.vis = v; this.toca(); } }
  vaciar() { this.n = 0; this.sin.clear(); this.mal = true; this.toca(); }
  quitar() { grupos.delete(this); this.toca(); }
}
// objeto suelto que sigue a un THREE.Group (auto propio, patrullero…): tres mallas y se ve la del nivel que corresponde
export function objeto(id, color = 0xffffff, o = {}) { const g = new THREE.Group(); g.userData.modelo = id; const s = { g, id, ms: null, lod: -1, env: o.env ? 1 : 0, color: new THREE.Color(color), partes: o.partes };
  s.armar = () => { const d = MO.meta && MO.meta.m[id], S = d && MO.sets[d.s]; if (s.ms || !S || !S.listo) return; s.ms = [[], [], []]; for (const parte of s.partes || Object.keys(d.z)) for (let l = 0; l < 3; l++) for (const v of [false, true]) { const z = d.z[parte][(v ? 'v' : '') + l]; if (!z) continue; const m = new THREE.InstancedMesh(geometria(d.s, d, z, v), material(d.s, d.p, s.env, d.doble, v), 1); m.setMatrixAt(0, new THREE.Matrix4()); if (!v) m.setColorAt(0, s.color); m.castShadow = !v && l < 2; m.receiveShadow = !v; m.renderOrder = v ? 41 : 31; m.visible = false; m.frustumCulled = false; g.add(m); s.ms[l].push(m); } s.r = d.r; };
  g.userData.color = c => { s.color.set(c); if (s.ms) for (const l of s.ms) for (const m of l) if (m.instanceColor) { m.setColorAt(0, s.color); m.instanceColor.needsUpdate = true; } }; g.userData.quitar = () => solos.delete(s);
  if (MO.meta && MO.meta.m[id]) pedir(MO.meta.m[id].s); solos.add(s); s.armar(); return g; }

// ---------- selección por cuadro ----------
const fr = new THREE.Frustum(), pm = new THREE.Matrix4(), ult = { x: 1e9, y: 0, z: 0, d: new THREE.Vector3(), f: 0 }, dir = new THREE.Vector3(), wp = new THREE.Vector3(); let nCuadro = 0;
const listo = p => { const S = MO.sets[p.d.s]; return S && S.listo; };
function junta(din, cx, cy, cz, mg) { const pl = fr.planes; for (const q of pools.values()) if (q.din === din) q.n = 0;
  for (const g of grupos) { if (g.din !== din || !g.vis || !g.n) continue; if (g.mal) g.esfera(); const gx = g.c[0], gy = g.c[1], gz = g.c[2], dg = Math.hypot(gx - cx, gy - cy, gz - cz) - g.r; if (dg > g.max) continue; let fuera = false, dentro = true; for (let k = 0; k < 6; k++) { const p = pl[k], d = p.normal.x * gx + p.normal.y * gy + p.normal.z * gz + p.constant; if (d < -g.r - mg) { fuera = true; break; } if (d < g.r) dentro = false; } if (fuera) continue;
    const M = g.M, C = g.C, P = g.p, sin = g.sin.size ? g.sin : null;
    for (let i = 0; i < g.n; i++) { const pi = P[i], p = piezas[pi], o = i * 16, x = M[o + 12], y = M[o + 13], z = M[o + 14], dx = x - cx, dy = y - cy, dz = z - cz, d2 = dx * dx + dy * dy + dz * dz; if (d2 > p.max * p.max || (sin && sin.has(i)) || !listo(p)) continue;
      if (!dentro) { let f = false; for (let k = 0; k < 6; k++) { const q = pl[k]; if (q.normal.x * x + q.normal.y * y + q.normal.z * z + q.constant < -p.r - mg) { f = true; break; } } if (f) continue; }
      const lod = Math.max(g.lodMin, d2 < p.l0 ? 0 : d2 < p.l1 ? 1 : 2); const q = pool(pi, lod, g.env, din); if (q.n >= q.cap) q.crecer(q.cap * 2); const a = q.n * 16, A = q.M; for (let k = 0; k < 16; k++) A[a + k] = M[o + k]; const b = q.n * 3, B = q.C; B[b] = C[3 * i]; B[b + 1] = C[3 * i + 1]; B[b + 2] = C[3 * i + 2]; q.n++; } }
  for (const q of pools.values()) if (q.din === din) q.cerrar(); }
export function actualizarModelos(camera) { if (!MO.meta) return; nCuadro++; camera.updateMatrixWorld(); const e = camera.matrixWorld.elements, cx = e[12], cy = e[13], cz = e[14]; dir.set(-e[8], -e[9], -e[10]); const mov = Math.hypot(cx - ult.x, cy - ult.y, cz - ult.z), giro = dir.dot(ult.d) < .9945; // ~6°
  let hayD = false; for (const g of grupos) if (g.din && g.vis && g.n) { hayD = true; break; }
  const fijo = sucio || mov > 1.5 || giro; if (!fijo && !hayD && !sucioD) { if (nCuadro % 6 === 0) solosLod(cx, cy, cz); return; }
  pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); fr.setFromProjectionMatrix(pm);
  if (fijo) { MO.tris = MO.dib = MO.inst = 0; sucio = false; ult.x = cx; ult.y = cy; ult.z = cz; ult.d.copy(dir); junta(0, cx, cy, cz, 5); }
  if (hayD || sucioD) { sucioD = false; junta(1, cx, cy, cz, 1); } if (nCuadro % 6 === 0) solosLod(cx, cy, cz); }
function solosLod(cx, cy, cz) { for (const s of solos) { if (!s.ms) { s.armar(); if (!s.ms) continue; } if (!s.g.parent) continue; wp.setFromMatrixPosition(s.g.matrixWorld); const d = Math.hypot(wp.x - cx, wp.y - cy, wp.z - cz), l = d > 420 ? 3 : d < (3 + s.r * 4) * DET ? 0 : d < (7 + s.r * 11) * DET ? 1 : 2; if (l === s.lod) continue; s.lod = l; s.ms.forEach((L, k) => { for (const m of L) m.visible = k === l; }); } }
if (typeof window !== 'undefined') window.__mo = { MO, grupos, pools, piezas };
