import * as THREE from 'three';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import * as TEX from './tex.js';
import { Q } from './quality.js';
import { isCustom, inMall, buildTileInteriors } from './ix/index.js';

export const T = 4000;
const std = (o = {}) => new THREE.MeshStandardMaterial({ roughness: 0.9, metalness: 0, ...o });
const asph = TEX.asphalt(), side = TEX.sidewalk(), gnoise = TEX.grayNoise(), furr = TEX.furrows(), roofT = TEX.roofTex();
const FLAT = { res: [0xa5bd84, 0.02], farm: [0xd2cb86, 0.02], grass: [0x8dba6c, 0.03], ind: [0xb4aea6, 0.03], com: [0xc2b6a2, 0.03], cem: [0x86a981, 0.04], park: [0x68ac62, 0.04], pitch: [0x4fa257, 0.05], lot: [0x7d828a, 0.05], apron: [0x9ea2a7, 0.05], water: [0x2f78b5, 0.06], wood: [0x3f8148, 0.04] };
const flatMats = {};
for (const k in FLAT) flatMats[k] = std({ color: FLAT[k][0], map: k === 'farm' ? furr : (k === 'water' ? null : gnoise), side: THREE.DoubleSide, depthWrite: false, roughness: k === 'water' ? 0.08 : 0.95, metalness: k === 'water' ? 0.15 : 0, envMapIntensity: k === 'water' ? 1.6 : 1 });
const ROAD_COL = { motorway: 0xb9bcc2, trunk: 0xb9bcc2, primary: 0xc2c5cb, secondary: 0xcacdd3, tertiary: 0xd0d3d9, residential: 0xdadde3, unclassified: 0xe0e3e8, living_street: 0xe4e7ec, service: 0xe9ecf0, pedestrian: 0xe8dcc4, footway: 0xe3d9c6, path: 0xc8b89a, track: 0xb8a37f, runway: 0x8d9097, taxiway: 0xa4a7ad, river: 0x2f78b5 };
const roadMats = {};
for (const k in ROAD_COL) roadMats[k] = k === 'river' ? std({ color: 0x2f78b5, roughness: .08, metalness: .15, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false }) : std({ color: ROAD_COL[k], map: ['pedestrian', 'footway'].includes(k) ? side : asph, side: THREE.DoubleSide, depthWrite: false, roughness: .95 });
const sideMat = std({ map: side, side: THREE.DoubleSide }), curbMat = std({ color: 0xb4b0a6, side: THREE.DoubleSide });
const lineW = new THREE.MeshStandardMaterial({ color: 0xf3f1e6, roughness: .8, side: THREE.DoubleSide, depthWrite: false }), lineY = new THREE.MeshStandardMaterial({ color: 0xf0c533, roughness: .8, side: THREE.DoubleSide, depthWrite: false });
if (Q.bump) { for (const k in roadMats) { const m = roadMats[k]; if (m.map) { m.bumpMap = m.map; m.bumpScale = 1.6; m.roughness = .78; m.envMapIntensity = 1.25; } } sideMat.bumpMap = side; sideMat.bumpScale = 1.2; }
const SIDEWALK = new Set(['residential', 'tertiary', 'secondary', 'primary', 'living_street', 'unclassified']);
const PROP_CLS = new Set(['residential', 'tertiary', 'secondary', 'primary', 'living_street', 'pedestrian']);
const wallMats = TEX.facade.map(f => std({ map: f(), vertexColors: true, roughness: .85 }));
const shopMats = TEX.shop.map(f => std({ map: f(), vertexColors: true, roughness: .7 }));
const roofMat = std({ map: roofT, vertexColors: true, roughness: .95 }), trimMat = std({ vertexColors: true, roughness: .8 });
function wallMats0() { for (const m of [...wallMats, ...shopMats]) { m.bumpMap = m.map; m.bumpScale = 1.4; } shopMats.forEach(m => { m.roughness = .35; m.envMapIntensity = 1.4; }); roofMat.bumpMap = roofMat.map; roofMat.bumpScale = 1; }
const sandMat = std({ color: 0xd9c89c, map: gnoise, side: THREE.DoubleSide }), dirtMat = std({ color: 0x8c7658, side: THREE.DoubleSide }), uwMat = std({ vertexColors: true, roughness: .9 });
const aoMat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false, side: THREE.DoubleSide });
if (Q.bump) wallMats0();
const BCOL = { yes: [0xf1e6d2, 0xe3d3b4, 0xd9dfe4, 0xefd2ba, 0xf5efe2], house: [0xf3e2c8, 0xe6cfae, 0xd6b99a], retail: [0xe6c9a0, 0xd3dce3, 0xf0d9b0, 0xe4e0d6], hospital: [0xfafbfc], warehouse: [0xd0d6dc], hangar: [0xc9d0d6], train_station: [0xd99a7a, 0xe3b08f], school: [0xf0cc86] };

function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; }
// datos de un edificio tal como lo arma buildTile (altura real, pisos y si tiene local en planta baja); lo usa el departamento del jugador
export function bldInfo(id, h, type, flat) { const n = flat.length / 2; let area = 0; for (let i = 0; i < n; i++) { const k = (i + 1) % n; area += flat[2 * i] * flat[2 * k + 1] - flat[2 * k] * flat[2 * i + 1]; }
  const hh = Math.max(h * (1 + Math.min(Math.sqrt(Math.abs(area) / 2) / 70, 2.2)), 3), industrial = type === 'warehouse' || type === 'hangar'; const withShop = !industrial && type !== 'house' && type !== 'hospital' && hh >= 5 && hash(id + 'p') > 0.25;
  return { hh, withShop, pisos: Math.max(1, Math.round(hh / 3.4)) }; }
class Acc { constructor() { this.P = []; this.N = []; this.C = []; this.U = []; this.I = []; this.n = 0; } mesh(mat, shadow = true) { if (!this.n) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.U, 2)); g.setIndex(this.I); const m = new THREE.Mesh(g, mat); m.castShadow = shadow; m.receiveShadow = true; return m; } }
function quad(A, p, nrm, cols, uvs, flip) { // p: 4 puntos [x,y,z], nrm [x,y,z]
  for (let k = 0; k < 4; k++) { A.P.push(...p[k]); A.N.push(...nrm); A.C.push(...cols[k]); A.U.push(uvs[2 * k], uvs[2 * k + 1]); }
  const v = A.n; if (flip) A.I.push(v, v + 2, v + 1, v, v + 3, v + 2); else A.I.push(v, v + 1, v + 2, v, v + 2, v + 3); A.n += 4;
}
function box(A, cx, cz, y0, sx, sz, h, col, rot) {
  const c = Math.cos(rot), s = Math.sin(rot); const pt = (dx, dz) => [cx + dx * c - dz * s, cz + dx * s + dz * c]; const hx = sx / 2, hz = sz / 2;
  const q = [pt(-hx, -hz), pt(hx, -hz), pt(hx, hz), pt(-hx, hz)]; const cs = [col, col, col, col];
  for (let i = 0; i < 4; i++) { const a = q[i], b = q[(i + 1) % 4]; const nx = (b[1] - a[1]), nz = -(b[0] - a[0]); const L = Math.hypot(nx, nz) || 1;
    quad(A, [[a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y0 + h, b[1]], [a[0], y0 + h, a[1]]], [nx / L, 0, nz / L], cs, [0, 0, 1, 0, 1, 1, 0, 1], false); }
  quad(A, [[q[0][0], y0 + h, q[0][1]], [q[3][0], y0 + h, q[3][1]], [q[2][0], y0 + h, q[2][1]], [q[1][0], y0 + h, q[1][1]]], [0, 1, 0], cs, [0, 0, 0, 1, 1, 1, 1, 0], false);
}
export function inPoly(x, z, f, margin = 0) {
  const n = f.length / 2; let c = false, j = n - 1, near = false;
  for (let i = 0; i < n; i++) { const xi = f[2 * i], zi = f[2 * i + 1], xj = f[2 * j], zj = f[2 * j + 1];
    if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c;
    if (margin) { const dx = xj - xi, dz = zj - zi, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((x - xi) * dx + (z - zi) * dz) / L)) : 0; if (Math.hypot(x - xi - u * dx, z - zi - u * dz) < margin) near = true; }
    j = i; }
  return c || near;
}
// cinta a lo largo de una polilínea, con desplazamiento lateral
function ribbon(pts, w, y, off = 0, uvs = 8) {
  const n = pts.length / 2, pos = [], idx = [], uv = [], hw = w / 2; const nx = new Float32Array(n), nz = new Float32Array(n);
  for (let i = 0; i < n - 1; i++) { const dx = pts[2 * i + 2] - pts[2 * i], dz = pts[2 * i + 3] - pts[2 * i + 1], L = Math.hypot(dx, dz) || 1; const ax = -dz / L, az = dx / L; nx[i] += ax; nz[i] += az; nx[i + 1] += ax; nz[i + 1] += az; }
  for (let i = 0; i < n; i++) {
    const l = Math.hypot(nx[i], nz[i]) || 1, ux = nx[i] / l, uz = nz[i] / l; const m = Math.min(1 / Math.max(l / (i > 0 && i < n - 1 ? 2 : 1), 0.5), 2);
    const cx = pts[2 * i] + ux * off * m, cz = pts[2 * i + 1] + uz * off * m;
    const x1 = cx + ux * hw * m, z1 = cz + uz * hw * m, x2 = cx - ux * hw * m, z2 = cz - uz * hw * m;
    pos.push(x1, y, z1, x2, y, z2); uv.push(x1 / uvs, z1 / uvs, x2 / uvs, z2 / uvs); if (i < n - 1) { const a = 2 * i; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
  return { pos, idx, uv };
}
function wall(pts, off, y0, y1) { // pared vertical a lo largo de una polilínea con desplazamiento lateral (cordón)
  const a = ribbon(pts, 0.001, y0, off), b = ribbon(pts, 0.001, y1, off); const pos = [], idx = [], uv = []; const n = a.pos.length / 6;
  for (let i = 0; i < n; i++) { pos.push(a.pos[6 * i], y0, a.pos[6 * i + 2], b.pos[6 * i], y1, b.pos[6 * i + 2]); uv.push(0, 0, 0, 0); if (i < n - 1) { const k = 2 * i; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  return { pos, idx, uv };
}
function dashes(pts, len, gap, w, y) {
  const out = []; let acc = 0, on = true, rem = len; const cur = [];
  for (let i = 0; i < pts.length - 2; i += 2) { const x0 = pts[i], z0 = pts[i + 1], dx = pts[i + 2] - x0, dz = pts[i + 3] - z0, L = Math.hypot(dx, dz); if (L < 0.01) continue; let s = 0;
    while (s < L) { const step = Math.min(rem, L - s); if (on) { const a = s, b = s + step; const seg = [x0 + dx * a / L, z0 + dz * a / L, x0 + dx * b / L, z0 + dz * b / L]; if (step > 0.3) out.push(ribbon(seg, w, y)); } s += step; rem -= step; if (rem <= 1e-6) { on = !on; rem = on ? len : gap; } } }
  return out;
}
// rejilla de ejes de calle del tesela (para cortar veredas en las esquinas)
function roadGrid(roads) {
  const G = 40, grid = new Map();
  let rid = 0; for (const [cls, w, , flat] of roads) { rid++; if (cls === 'river' || cls === 'footway' || cls === 'path' || cls === 'track') continue;
    for (let i = 0; i < flat.length - 2; i += 2) { const ax = flat[i], az = flat[i + 1], bx = flat[i + 2], bz = flat[i + 3], L = Math.hypot(bx - ax, bz - az) || 1; const s = { id: rid, ax, az, bx, bz, hw: w / 2, tx: (bx - ax) / L, tz: (bz - az) / L };
      const r = w / 2 + 4; for (let gx = Math.floor((Math.min(ax, bx) - r) / G); gx <= Math.floor((Math.max(ax, bx) + r) / G); gx++) for (let gy = Math.floor((Math.min(az, bz) - r) / G); gy <= Math.floor((Math.max(az, bz) + r) / G); gy++) { const k = gx + ',' + gy; (grid.get(k) || grid.set(k, []).get(k)).push(s); } } }
  return { G, grid, cw: [] };
}
function blockedAt(rg, x, z, tx, tz, id, par) { if (!par && rg.cw.length) for (const c of rg.cw) { const ex = x - c.x, ez = z - c.z; if (ex * ex + ez * ez > c.r2) continue; const a = ex * c.dx + ez * c.dz, b = ex * -c.dz + ez * c.dx; if (Math.abs(a) < c.hl && Math.abs(b) < c.hw) return true; }  // x,z: punto de la vereda/línea; bloquea si cae dentro de la calzada de OTRA calle
  const list = rg.grid.get(Math.floor(x / rg.G) + ',' + Math.floor(z / rg.G)); if (!list) return false;
  for (const s of list) { if (s.id === id) continue; const parl = !par && Math.abs(tx * s.tx + tz * s.tz) > 0.8; const dx = s.bx - s.ax, dz = s.bz - s.az, L = dx * dx + dz * dz; const u = L ? ((x - s.ax) * dx + (z - s.az) * dz) / L : 0; if (u < 0 || u > 1) continue; if (Math.hypot(x - s.ax - u * dx, z - s.az - u * dz) < s.hw + (par ? -0.2 : parl ? -0.3 : 0.35)) return true; }
  return false;
}
function onRoadRG(rg, x, z) {
  const list = rg.grid.get(Math.floor(x / rg.G) + ',' + Math.floor(z / rg.G)); if (!list) return false;
  for (const s of list) { const dx = s.bx - s.ax, dz = s.bz - s.az, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((x - s.ax) * dx + (z - s.az) * dz) / L)) : 0; if (Math.hypot(x - s.ax - u * dx, z - s.az - u * dz) < s.hw - 0.3) return true; }
  return false;
}
function onOtherRoad(rg, x, z, nx, nz) { // el punto cae sobre la calzada de una calle que NO pasa por el cruce (p. ej. la otra calzada de una avenida de doble carril)
  const list = rg.grid.get(Math.floor(x / rg.G) + ',' + Math.floor(z / rg.G)); if (!list) return false;
  const cl = (u) => Math.max(0, Math.min(1, u));
  for (const s of list) { const dx = s.bx - s.ax, dz = s.bz - s.az, L = dx * dx + dz * dz; const u = L ? cl(((x - s.ax) * dx + (z - s.az) * dz) / L) : 0; if (Math.hypot(x - s.ax - u * dx, z - s.az - u * dz) >= s.hw - 0.5) continue;
    const u1 = L ? cl(((nx - s.ax) * dx + (nz - s.az) * dz) / L) : 0; if (Math.hypot(nx - s.ax - u1 * dx, nz - s.az - u1 * dz) < 1.5) continue; return true; }
  return false;
}
function cutPieces(flat, w, rg, id, off, par = false) { // trozos de vereda (a distancia off del eje) que no pisan otras calzadas
  const out = []; let cur = []; const step = par ? 2 : 1.2;
  const push = (x, z, tx, tz) => { if (blockedAt(rg, x - tz * off, z + tx * off, tx, tz, id, par)) { if (cur.length >= 4) out.push(cur); cur = []; } else cur.push(x, z); };
  for (let i = 0; i < flat.length - 2; i += 2) { const x0 = flat[i], z0 = flat[i + 1], dx = flat[i + 2] - x0, dz = flat[i + 3] - z0, L = Math.hypot(dx, dz); if (L < 0.01) continue; const tx = dx / L, tz = dz / L; const n = Math.max(1, Math.ceil(L / step)); for (let k = 0; k < n; k++) push(x0 + dx * k / n, z0 + dz * k / n, tx, tz); if (i === flat.length - 4) push(flat[i + 2], flat[i + 3], tx, tz); }
  if (cur.length >= 4) out.push(cur); return out;
}
const CELL = 300;
class CA { constructor() { this.m = new Map(); } at(x, z) { const k = Math.floor(x / CELL) + ',' + Math.floor(z / CELL); let a = this.m.get(k); if (!a) { a = new Acc(); this.m.set(k, a); } return a; }
  meshes(mat, order, grp) { for (const a of this.m.values()) { const m = a.mesh(mat); if (m) { m.renderOrder = order; m.matrixAutoUpdate = false; m.geometry.computeBoundingSphere(); grp.add(m); } } } }
function mkGeo(parts) { let off = 0; const P = [], I = [], U = []; for (const p of parts) { for (const v of p.pos) P.push(v); for (const k of p.idx) I.push(k + off); for (const v of p.uv) U.push(v); off += p.pos.length / 3; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g; }
function add(grp, parts, mat, order, shadow = false) { if (!parts.length) return; const cells = new Map(); for (const p of parts) { const k = Math.floor(p.pos[0] / 450) + ',' + Math.floor(p.pos[2] / 450); let l = cells.get(k); if (!l) cells.set(k, l = []); l.push(p); } for (const l of cells.values()) { const m = new THREE.Mesh(mkGeo(l), mat); m.receiveShadow = true; m.castShadow = shadow; m.renderOrder = order; m.matrixAutoUpdate = false; m.geometry.computeBoundingSphere(); grp.add(m); } }

export function augmentX(data) { // cruces geométricos entre calles sin nodo compartido (p. ej. calzadas separadas por mediana)
  if (data._ax) return; data._ax = true; const X = data.x || (data.x = []);
  const R = data.r.map((r, id) => ({ r, id })).filter(o => SIDEWALK.has(o.r[0]) && o.r[1] >= 6);
  const G = 60, grid = new Map(), segs = [];
  for (const { r, id } of R) { const f = r[3]; for (let i = 0; i < f.length - 2; i += 2) { const sg = { id, r, ax: f[i], az: f[i + 1], bx: f[i + 2], bz: f[i + 3] }; segs.push(sg);
    for (let gx = Math.floor(Math.min(sg.ax, sg.bx) / G); gx <= Math.floor(Math.max(sg.ax, sg.bx) / G); gx++) for (let gy = Math.floor(Math.min(sg.az, sg.bz) / G); gy <= Math.floor(Math.max(sg.az, sg.bz) / G); gy++) { const k = gx + ',' + gy; (grid.get(k) || grid.set(k, []).get(k)).push(sg); } } }
  const xg = new Map(); for (const q of X) { const k = Math.floor(q[0] / 30) + ',' + Math.floor(q[1] / 30); (xg.get(k) || xg.set(k, []).get(k)).push(q); }
  const near = (x, z) => { for (let gx = Math.floor(x / 30) - 1; gx <= Math.floor(x / 30) + 1; gx++) for (let gy = Math.floor(z / 30) - 1; gy <= Math.floor(z / 30) + 1; gy++) for (const q of xg.get(gx + ',' + gy) || []) if (Math.hypot(q[0] - x, q[1] - z) < 14) return true; return false; };
  const seen = new Set();
  for (const a of segs) for (let gx = Math.floor(Math.min(a.ax, a.bx) / G); gx <= Math.floor(Math.max(a.ax, a.bx) / G); gx++) for (let gy = Math.floor(Math.min(a.az, a.bz) / G); gy <= Math.floor(Math.max(a.az, a.bz) / G); gy++) for (const b of grid.get(gx + ',' + gy) || []) {
    if (b.id <= a.id) continue; const k = a.id + '_' + b.id + '_' + (a.ax | 0) + '_' + (b.ax | 0) + '_' + (a.az | 0) + '_' + (b.az | 0); if (seen.has(k)) continue;
    const dx1 = a.bx - a.ax, dz1 = a.bz - a.az, dx2 = b.bx - b.ax, dz2 = b.bz - b.az, den = dx1 * dz2 - dz1 * dx2; if (Math.abs(den) < 1e-6) continue;
    const t = ((b.ax - a.ax) * dz2 - (b.az - a.az) * dx2) / den, u = ((b.ax - a.ax) * dz1 - (b.az - a.az) * dx1) / den; if (t <= 0.001 || t >= 0.999 || u <= 0.001 || u >= 0.999) continue;
    const L1 = Math.hypot(dx1, dz1), L2 = Math.hypot(dx2, dz2); const sn = Math.abs(dx1 * dz2 - dz1 * dx2) / (L1 * L2); if (sn < 0.3) continue;
    const x = a.ax + dx1 * t, z = a.az + dz1 * t; if (near(x, z)) continue; seen.add(k);
    const ent = [x, z, [[a.r[2], dx1 / L1, dz1 / L1, a.r[4] || 0, a.r[1], a.r[0]], [b.r[2], dx2 / L2, dz2 / L2, b.r[4] || 0, b.r[1], b.r[0]]]]; X.push(ent); const kk = Math.floor(x / 30) + ',' + Math.floor(z / 30); (xg.get(kk) || xg.set(kk, []).get(kk)).push(ent); }
}
export function buildTile(data) {
  augmentX(data);
  const grp = new THREE.Group(); const cols = [];
  // áreas
  const byKind = {};
  for (const [, kind, flat] of data.a) { const n = flat.length / 2; const c = []; for (let i = 0; i < n; i++) c.push(new THREE.Vector2(flat[2 * i], flat[2 * i + 1])); const faces = THREE.ShapeUtils.triangulateShape(c, []); if (!faces.length) continue;
    const y = FLAT[kind][1], pos = [], uv = []; for (const v of c) { pos.push(v.x, y, v.y); uv.push(v.x / (kind === 'farm' ? 24 : 14), v.y / (kind === 'farm' ? 24 : 14)); } (byKind[kind] ||= []).push({ pos, idx: faces.flat(), uv }); }
  let order = 1; for (const k in byKind) add(grp, byKind[k], flatMats[k], order++);
  // fondo de lagos y ríos (para explorar bajo el agua)
  { const bed = [], walls = [], UW = new Acc(); const lowQ = Q.props < 0.5;
    for (const [, kind, flat] of data.a) { if (kind !== 'water') continue; const n = flat.length / 2; const c = []; for (let i = 0; i < n; i++) c.push(new THREE.Vector2(flat[2 * i], flat[2 * i + 1])); const faces = THREE.ShapeUtils.triangulateShape(c, []); if (!faces.length) continue;
      const pos = [], uv = []; for (const v of c) { pos.push(v.x, -3.2, v.y); uv.push(v.x / 9, v.y / 9); } bed.push({ pos, idx: faces.flat(), uv }); walls.push(wall([...flat, flat[0], flat[1]], 0, -3.2, 0.05));
      if (lowQ) continue; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (const v of c) { a0 = Math.min(a0, v.x); a1 = Math.max(a1, v.x); b0 = Math.min(b0, v.y); b1 = Math.max(b1, v.y); }
      for (let x = a0 + 6; x < a1; x += 13) for (let z = b0 + 6; z < b1; z += 13) { const h = hash(x.toFixed(0) + ',' + z.toFixed(0)), px = x + (h - .5) * 8, pz = z + (hash(h + 'q') - .5) * 8; if (!inPoly(px, pz, flat, 0)) continue;
        if (h < 0.55) { for (let k = 0; k < 3; k++) box(UW, px + k * 0.5, pz + (k % 2) * 0.4, -3.2, 0.22, 0.22, 1.3 + hash(h + 'k' + k) * 2.4, [0.12, 0.45 + 0.2 * h, 0.22], k); } else box(UW, px, pz, -3.2, 1 + h * 2, 1 + h * 1.6, 0.5 + h * 1.1, [0.42, 0.42, 0.46], h * 5); } }
    for (const [cls, w, , flat] of data.r) { if (cls !== 'river') continue; bed.push(ribbon(flat, w, -2.0)); walls.push(wall(flat, w / 2, -2.0, 0.1), wall(flat, -w / 2, -2.0, 0.1));
      if (!lowQ) for (let i = 0; i < flat.length - 2; i += 2) { const mx = (flat[i] + flat[i + 2]) / 2, mz = (flat[i + 1] + flat[i + 3]) / 2, h = hash(mx.toFixed(0) + 'r' + mz.toFixed(0)); if (h < 0.6) box(UW, mx + (h - .3) * w * .5, mz, -2.0, 0.2, 0.2, 1 + h * 2, [0.12, 0.5, 0.25], h * 4); } }
    add(grp, bed, sandMat, 0.5); add(grp, walls, dirtMat, 0.5); const um = UW.mesh(uwMat, false); if (um) { um.renderOrder = 0.6; grp.add(um); } }
  // calles
  const byRoad = {}, walks = [], curbs = [], lineWs = [], lineYs = [];
  const rg = roadGrid(data.r);
  // pasos peatonales (mismas posiciones que props.js): las veredas se cortan para que no los tapen
  for (const [x, z, st] of (data.x || [])) { const [s1, s2] = st, d1 = [s1[1], s1[2]], d2 = [s2[1], s2[2]], w1 = s1[4], w2 = s2[4], sin = Math.abs(d1[0] * d2[1] - d1[1] * d2[0]); if (sin < 0.3 || Math.min(w1, w2) < 6) continue;
    for (const [d, wOther, w] of [[d1, w2, w1], [d2, w1, w2]]) for (const a of [1, -1]) { const t = (wOther / 2) / sin + 3.2, cx = x + a * d[0] * t, cz = z + a * d[1] * t, m = Math.floor((w - 1.4) / 1.2 / 2), hl = 1.6 + 0.9, hw = m * 1.2 + 0.3 + 0.9; if (!onRoadRG(rg, cx, cz)) continue; rg.cw.push({ x: cx, z: cz, dx: d[0], dz: d[1], hl, hw, r2: (hl + hw) ** 2 }); } }
  let rid = 0; for (const [cls, w, name, flat] of data.r) { rid++;
    if (/^Estacionamiento/i.test(name || '')) { // playa de estacionamiento: asfalto ancho con cocheras marcadas, sin veredas
      (byRoad.service ||= []).push(ribbon(flat, 17, 0.09)); (byRoad[cls] ||= []).push(ribbon(flat, w, 0.1));
      for (let i = 0; i < flat.length - 2; i += 2) { const ax = flat[i], az = flat[i + 1], bx = flat[i + 2], bz = flat[i + 3], L = Math.hypot(bx - ax, bz - az); if (L < 3) continue; const tx = (bx - ax) / L, tz = (bz - az) / L, nx = -tz, nz = tx;
        for (let s = 1.3; s < L; s += 2.6) { const px = ax + tx * s, pz = az + tz * s; for (const sg of [-1, 1]) lineWs.push(ribbon([px + nx * sg * 2.7, pz + nz * sg * 2.7, px + nx * sg * 8.2, pz + nz * sg * 8.2], 0.14, 0.12)); } }
      continue; }
    (byRoad[cls] ||= []).push(ribbon(flat, w, 0.1));
    if (SIDEWALK.has(cls) && !/^Ruta (Provincial|Nacional)/i.test(name || '')) { for (const sgn of [-1, 1]) for (const piece of cutPieces(flat, w, rg, rid, sgn * (w / 2 + 1.25))) { walks.push(ribbon(piece, 2.5, 0.2, sgn * (w / 2 + 1.25), 4.8)); curbs.push(wall(piece, sgn * (w / 2), 0.08, 0.2)); } }
    if (cls === 'runway') lineWs.push(...dashes(flat, 30, 20, 1.4, 0.13));
    else if (w >= 10 && cls !== 'river') { for (const off of [0.25, -0.25]) for (const pc of cutPieces(flat, w, rg, rid, off, true)) lineYs.push(ribbon(pc, 0.18, 0.13, off)); }
    else if (w >= 6 && w < 10 && SIDEWALK.has(cls)) { for (const pc of cutPieces(flat, w, rg, rid, 0, true)) lineWs.push(...dashes(pc, 3, 5, 0.16, 0.13)); }
    if (w >= 8 && cls !== 'runway' && cls !== 'river') { for (const off of [w / 2 - 0.5, -(w / 2 - 0.5)]) for (const pc of cutPieces(flat, w, rg, rid, off, true)) lineWs.push(ribbon(pc, 0.14, 0.13, off)); }
  }
  // veredas de esquina (rellenan el hueco que dejan los cortes de las veredas)
  for (const [x, z, st] of (data.x || [])) {
    const [s1, s2] = st, d1 = [s1[1], s1[2]], d2 = [s2[1], s2[2]], w1 = s1[4], w2 = s2[4]; const sn = Math.abs(d1[0] * d2[1] - d1[1] * d2[0]); if (sn < 0.3) continue;
    const u0 = w2 / (2 * sn), v0 = w1 / (2 * sn), Lu = 3.4 / sn, Lv = 3.4 / sn;
    for (const a of [1, -1]) for (const b of [1, -1]) {
      if (!onRoadRG(rg, x + a * d1[0] * (u0 + Lu * 0.6), z + a * d1[1] * (u0 + Lu * 0.6)) || !onRoadRG(rg, x + b * d2[0] * (v0 + Lv * 0.6), z + b * d2[1] * (v0 + Lv * 0.6))) continue;
      const pt = (u, v) => [x + a * d1[0] * u + b * d2[0] * v, z + a * d1[1] * u + b * d2[1] * v];
      const p0 = pt(u0, v0), p1 = pt(u0 + Lu, v0), p2 = pt(u0 + Lu, v0 + Lv), p3 = pt(u0, v0 + Lv);
      { const cx = (p0[0] + p2[0]) / 2, cz = (p0[1] + p2[1]) / 2; if ([p0, p1, p2, p3, [cx, cz]].some(q => onOtherRoad(rg, q[0], q[1], x, z))) continue; }
      walks.push({ pos: [p0[0], 0.2, p0[1], p1[0], 0.2, p1[1], p2[0], 0.2, p2[1], p3[0], 0.2, p3[1]], idx: [0, 1, 2, 0, 2, 3], uv: [p0[0] / 4.8, p0[1] / 4.8, p1[0] / 4.8, p1[1] / 4.8, p2[0] / 4.8, p2[1] / 4.8, p3[0] / 4.8, p3[1] / 4.8] });
      curbs.push(wall([p0[0], p0[1], p1[0], p1[1]], 0, 0.08, 0.2), wall([p0[0], p0[1], p3[0], p3[1]], 0, 0.08, 0.2));
    }
  }
  const roadOrder = { river: 9, track: 10, path: 10, footway: 10, service: 11, unclassified: 12, living_street: 12, residential: 13, tertiary: 14, secondary: 15, primary: 16, trunk: 17, motorway: 18, pedestrian: 12, runway: 18, taxiway: 17 };
  for (const k in byRoad) add(grp, byRoad[k], roadMats[k] || roadMats.residential, roadOrder[k] || 12);
  add(grp, lineWs, lineW, 19); add(grp, lineYs, lineY, 19);
  add(grp, walks, sideMat, 20, false); add(grp, curbs, curbMat, 20, false);
  // edificios
  const WA = wallMats.map(() => new CA()), SH = shopMats.map(() => new CA()), ROOF = new CA(), TRIM = new CA(); const aoParts = [];
  const col = new THREE.Color();
  for (const [id, h, type, flat] of data.b) {
    if (isCustom(id) || inMall(data.i | 0, data.j | 0, flat)) continue; const n = flat.length / 2; if (n < 3) continue; const c = []; for (let i = 0; i < n; i++) c.push(new THREE.Vector2(flat[2 * i], flat[2 * i + 1]));
    let area = 0; for (let i = 0; i < n; i++) { const a = c[i], b = c[(i + 1) % n]; area += a.x * b.y - b.x * a.y; } if (Math.abs(area) < 4) continue;
    const pal = BCOL[type] || BCOL.yes, hs = hash(id); col.set(pal[Math.floor(hs * pal.length) % pal.length]); const sh = 0.94 + 0.12 * hash(id + 'x'); const wr = col.r * sh, wg = col.g * sh, wb = col.b * sh;
    const hh = Math.max(h * (1 + Math.min(Math.sqrt(Math.abs(area) / 2) / 70, 2.2)), 3);
    { let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (const v of c) { if (v.x < a0) a0 = v.x; if (v.x > a1) a1 = v.x; if (v.y < b0) b0 = v.y; if (v.y > b1) b1 = v.y; } cols.push([a0 - 0.6, a1 + 0.6, b0 - 0.6, b1 + 0.6, flat, hh]); }
    // estilo
    const industrial = type === 'warehouse' || type === 'hangar'; const styleIdx = industrial ? 4 : type === 'hospital' ? 2 : type === 'house' ? 3 : [0, 1, 2, 0, 3][Math.floor(hash(id + 's') * 5) % 5];
    const withShop = !industrial && type !== 'house' && type !== 'hospital' && hh >= 5 && hash(id + 'p') > 0.25; const shopH = withShop ? Math.min(4.2, hh) : 0; const shopI = Math.floor(hash(id + 'q') * 4) % 4;
    const bcx = (cols[cols.length - 1][0] + cols[cols.length - 1][1]) / 2, bcz = (cols[cols.length - 1][2] + cols[cols.length - 1][3]) / 2; const WAcc = WA[styleIdx].at(bcx, bcz), SAcc = SH[shopI].at(bcx, bcz), RF = ROOF.at(bcx, bcz), TR = TRIM.at(bcx, bcz);
    for (let i = 0; i < n; i++) {
      const a = c[i], b = c[(i + 1) % n]; const dx = b.x - a.x, dz = b.y - a.y, L = Math.hypot(dx, dz); if (L < 0.2) continue; let nx = dz / L, nz = -dx / L; if (area < 0) { nx = -nx; nz = -nz; }
      const flip = ((-dz * 1) * nx + (dx * 1) * nz) < 0; const ur = Math.max(1, Math.round(L / 4));
      const aoLow = [wr * .7, wg * .7, wb * .7], aoHi = [wr, wg, wb];
      if (shopH) { const sc = [[0.8, 0.8, 0.8], [0.8, 0.8, 0.8], [1, 1, 1], [1, 1, 1]]; quad(SAcc, [[a.x, 0, a.y], [b.x, 0, b.y], [b.x, shopH, b.y], [a.x, shopH, a.y]], [nx, 0, nz], sc, [0, 0, ur, 0, ur, 1, 0, 1], flip); }
      if (hh > shopH + 0.1) { const y0 = shopH, vr0 = shopH ? 0 : 0, vr = Math.max(1, Math.round((hh - shopH) / 3.4));
        let tc = -1; const HC = window.__homeCut; if (HC && HC.id === id && !shopH) { const t = ((HC.dx - a.x) * dx + (HC.dz - a.y) * dz) / (L * L); if (t > 0.02 && t < 0.98 && Math.hypot(a.x + dx * t - HC.dx, a.y + dz * t - HC.dz) < 0.4) tc = t; }
        if (tc < 0) quad(WAcc, [[a.x, y0, a.y], [b.x, y0, b.y], [b.x, hh, b.y], [a.x, hh, a.y]], [nx, 0, nz], shopH ? [aoHi, aoHi, aoHi, aoHi] : [aoLow, aoLow, aoHi, aoHi], [0, vr0, ur, vr0, ur, vr + vr0, 0, vr + vr0], flip);
        else { // hueco de la puerta de entrada (2,2 m x 2,6 m): se arma la pared en tres partes con la misma textura
          const t0 = Math.max(0.01, tc - 1.1 / L), t1 = Math.min(0.99, tc + 1.1 / L), DH = 2.6, vy = y => vr0 + (y - y0) / (hh - y0) * vr, P = (t, y) => [a.x + dx * t, y, a.y + dz * t];
          const part = (ta, tb, ya, yb) => quad(WAcc, [P(ta, ya), P(tb, ya), P(tb, yb), P(ta, yb)], [nx, 0, nz], [ya > y0 ? aoHi : aoLow, ya > y0 ? aoHi : aoLow, aoHi, aoHi], [ur * ta, vy(ya), ur * tb, vy(ya), ur * tb, vy(yb), ur * ta, vy(yb)], flip);
          part(0, t0, y0, hh); part(t1, 1, y0, hh); part(t0, t1, DH, hh); } }
      if (withShop && hh >= 7) { const o = 0.3, k = [Math.min(1, wr * 1.05 + .05), Math.min(1, wg * 1.05 + .05), Math.min(1, wb * 1.05 + .05)]; quad(TR, [[a.x + nx * o, hh - 0.5, a.y + nz * o], [b.x + nx * o, hh - 0.5, b.y + nz * o], [b.x + nx * o, hh + 0.25, b.y + nz * o], [a.x + nx * o, hh + 0.25, a.y + nz * o]], [nx, 0, nz], [k, k, k, k], [0, 0, 1, 0, 1, 1, 0, 1], flip); }
    }
    // techo
    const faces = THREE.ShapeUtils.triangulateShape(c, []); const rc = [wr * .55 + .12, wg * .55 + .12, wb * .55 + .12]; const v0 = RF.n;
    for (const v of c) { RF.P.push(v.x, hh, v.y); RF.N.push(0, 1, 0); RF.C.push(...rc); RF.U.push(v.x / 8, v.y / 8); } RF.n += n;
    for (const f of faces) { const a = c[f[0]], b = c[f[1]], d = c[f[2]]; const up = (b.x - a.x) * (d.y - a.y) - (b.y - a.y) * (d.x - a.x); if (up < 0) RF.I.push(v0 + f[0], v0 + f[1], v0 + f[2]); else RF.I.push(v0 + f[0], v0 + f[2], v0 + f[1]); }
    // cosas en el techo
    if (hh >= 6 && Math.abs(area) / 2 > 150) { let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (const v of c) { a0 = Math.min(a0, v.x); a1 = Math.max(a1, v.x); b0 = Math.min(b0, v.y); b1 = Math.max(b1, v.y); }
      const cnt = 1 + Math.floor(hash(id + 'r') * 3); for (let k = 0; k < cnt; k++) { const rx = a0 + (a1 - a0) * (0.15 + 0.7 * hash(id + 'x' + k)), rz = b0 + (b1 - b0) * (0.15 + 0.7 * hash(id + 'z' + k)); if (!inPoly(rx, rz, flat, 3)) continue; const sx = 1.4 + 2 * hash(id + 'a' + k), sz = 1.2 + 2 * hash(id + 'b' + k), hgt = 0.9 + 1.6 * hash(id + 'c' + k); const g = 0.55 + 0.25 * hash(id + 'd' + k); box(TR, rx, rz, hh, sx, sz, hgt, [g, g, g * 1.04], hash(id + 'e' + k) * 3); } }
    // sombra de contacto
    { let cx = 0, cz = 0; for (const v of c) { cx += v.x; cz += v.y; } cx /= n; cz /= n; const pts = c.map(v => { const dx = v.x - cx, dz = v.y - cz, L = Math.hypot(dx, dz) || 1; return new THREE.Vector2(v.x + dx / L * 2.2, v.y + dz / L * 2.2); }); const fs = THREE.ShapeUtils.triangulateShape(pts, []); if (fs.length) { const pos = []; for (const v of pts) pos.push(v.x, 0.06, v.y); aoParts.push({ pos, idx: fs.flat(), uv: pts.flatMap(() => [0, 0]) }); } }
  }
  WA.forEach((A, i) => A.meshes(wallMats[i], 30, grp)); SH.forEach((A, i) => A.meshes(shopMats[i], 30, grp));
  ROOF.meshes(roofMat, 30, grp); TRIM.meshes(trimMat, 30, grp);
  if (aoParts.length) { const m = new THREE.Mesh(mkGeo(aoParts), aoMat); m.renderOrder = 21; grp.add(m); }
  { const ix = buildTileInteriors(data.i | 0, data.j | 0, cols); if (ix) grp.add(ix.group); }
  grp.userData.cols = cols; return grp;
}

