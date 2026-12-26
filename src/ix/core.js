// Motor de interiores: edificios con cáscara (muros con ventanas y puerta), techo, piso y muebles.
// Se diseña en coordenadas canónicas: u = ancho (a la derecha mirando desde afuera), v = profundidad (0 = fachada con la puerta).
import { existe } from '../models.js';
import * as THREE from 'three';

export function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; }
export const rgb = (h) => [((h >> 16) & 255) / 255, ((h >> 8) & 255) / 255, (h & 255) / 255];
const shade = (c, k) => [Math.min(1, c[0] * k), Math.min(1, c[1] * k), Math.min(1, c[2] * k)];

// ---------- texturas ----------
const cv = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); return c; };
const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; };
const TEXFN = {
  tile: () => cv(128, 128, (g, w, h) => { g.fillStyle = '#e6e3dc'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b9b5ab'; g.lineWidth = 3; g.strokeRect(1, 1, w - 2, h - 2); g.fillStyle = 'rgba(0,0,0,.04)'; for (let i = 0; i < 60; i++) g.fillRect(Math.random() * w, Math.random() * h, 3, 3); }),
  tileDark: () => cv(128, 128, (g, w, h) => { g.fillStyle = '#6c7078'; g.fillRect(0, 0, w, h); g.strokeStyle = '#4d5057'; g.lineWidth = 3; g.strokeRect(1, 1, w - 2, h - 2); }),
  wood: () => cv(128, 128, (g, w, h) => { for (let i = 0; i < 4; i++) { g.fillStyle = ['#b98a58', '#c2955f', '#b08051', '#bd8e5b'][i]; g.fillRect(0, i * 32, w, 32); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, i * 32, w, 2); for (let k = 0; k < 12; k++) { g.fillStyle = 'rgba(80,40,10,.12)'; g.fillRect(Math.random() * w, i * 32 + 3 + Math.random() * 26, 20 + Math.random() * 30, 1); } g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect((i * 53) % w, i * 32, 2, 32); } }),
  check: () => cv(64, 64, (g) => { g.fillStyle = '#f1efe9'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#1b1b1d'; g.fillRect(0, 0, 32, 32); g.fillRect(32, 32, 32, 32); }),
  checkR: () => cv(64, 64, (g) => { g.fillStyle = '#f3ece0'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#c93c2e'; g.fillRect(0, 0, 32, 32); g.fillRect(32, 32, 32, 32); }),
  carpet: () => cv(64, 64, (g, w, h) => { g.fillStyle = '#4b5f86'; g.fillRect(0, 0, w, h); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(${Math.random() > .5 ? '255,255,255' : '0,0,0'},.08)`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); } }),
  court: () => cv(128, 128, (g, w, h) => { g.fillStyle = '#c98f56'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { g.fillStyle = y % 32 ? 'rgba(255,255,255,.05)' : 'rgba(0,0,0,.05)'; g.fillRect(0, y, w, 16); } }),
  asphalt: () => cv(64, 64, (g, w, h) => { g.fillStyle = '#5c5f65'; g.fillRect(0, 0, w, h); for (let i = 0; i < 200; i++) { const v = 70 + Math.random() * 80 | 0; g.fillStyle = `rgba(${v},${v},${v},.35)`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); } }),
  pave: () => cv(128, 128, (g, w, h) => { g.fillStyle = '#cfc7b8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a59d8d'; g.lineWidth = 2; for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 32) g.strokeRect(x + (y / 32 % 2) * 16, y, 32, 32); }),
  brick: () => cv(128, 128, (g, w, h) => { g.fillStyle = '#a65a43'; g.fillRect(0, 0, w, h); g.fillStyle = '#d6c8b4'; for (let y = 0; y < h; y += 16) { g.fillRect(0, y, w, 2); for (let x = (y / 16 % 2) * 16; x < w; x += 32) g.fillRect(x, y, 2, 16); } }),
  grass: () => cv(64, 64, (g, w, h) => { g.fillStyle = '#6fae5c'; g.fillRect(0, 0, w, h); for (let i = 0; i < 200; i++) { g.fillStyle = `rgba(${40 + Math.random() * 40 | 0},${110 + Math.random() * 60 | 0},50,.4)`; g.fillRect(Math.random() * w, Math.random() * h, 2, 3); } }),
  metal: () => cv(64, 64, (g, w, h) => { g.fillStyle = '#e8ecef'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 8) { g.fillStyle = 'rgba(0,0,0,.10)'; g.fillRect(x, 0, 2, h); } }),
  ceil: () => cv(64, 64, (g, w, h) => { g.fillStyle = '#f2f1ee'; g.fillRect(0, 0, w, h); g.strokeStyle = '#d8d6d0'; g.lineWidth = 2; g.strokeRect(0, 0, w, h); }),
};
// tamaño de baldosa en metros por textura
const TILEM = { tile: 1.2, tileDark: 1.2, wood: 2, check: 1.6, checkR: 1.6, carpet: 3, court: 3, asphalt: 3, pave: 2, brick: 2, grass: 3, metal: 2, ceil: 2.4 };
const TEXCACHE = {}, MATS = {};
export function matFor(key) {
  if (MATS[key]) return MATS[key];
  let m;
  if (key === 'flat') m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0, emissive: 0x222222, emissiveIntensity: 0.55 });
  else if (key === 'shiny') m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.28, metalness: 0.15, emissive: 0x222222, emissiveIntensity: 0.5 });
  else if (key === 'glass') m = new THREE.MeshStandardMaterial({ color: 0x9fd0ee, transparent: true, opacity: 0.32, roughness: 0.05, metalness: 0.2, side: THREE.DoubleSide, depthWrite: false });
  else if (key === 'light') m = new THREE.MeshBasicMaterial({ vertexColors: true });
  else if (TEXFN[key]) { const t = TEXCACHE[key] || (TEXCACHE[key] = tex(TEXFN[key](), true)); m = new THREE.MeshStandardMaterial({ map: t, vertexColors: true, roughness: 0.8, emissive: 0x333333, emissiveIntensity: 0.5, side: key === 'ceil' ? THREE.DoubleSide : THREE.FrontSide }); }
  else m = new THREE.MeshBasicMaterial({ color: 0xff00ff });
  return (MATS[key] = m);
}
// carteles: texturas de canvas por clave (con dibujo propio)
const LABELS = {};
export function labelMat(key, w, h, draw, opts = {}) {
  if (LABELS[key]) return LABELS[key];
  const c = cv(w, h, draw); const t = tex(c, false);
  const m = new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide, transparent: !!opts.alpha, alphaTest: opts.alpha ? 0.35 : 0, toneMapped: true });
  return (LABELS[key] = m);
}

// ---------- acumuladores de geometría ----------
class Acc { constructor() { this.P = []; this.N = []; this.C = []; this.U = []; this.I = []; this.n = 0; } }
export class Store {
  constructor() { this.m = new Map(); this.mats = new Map(); this.cols = []; this.stairs = []; this.slabs = []; this.mod = []; }
  acc(key, mat) { let a = this.m.get(key); if (!a) { a = new Acc(); this.m.set(key, a); if (mat) this.mats.set(key, mat); } return a; }
  meshes(grp) {
    for (const [k, a] of this.m) {
      if (!a.n) continue; const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(a.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(a.N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(a.C, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(a.U, 2)); g.setIndex(a.I);
      const mesh = new THREE.Mesh(g, this.mats.get(k) || matFor(k)); mesh.castShadow = k !== 'glass' && k !== 'light'; mesh.receiveShadow = true; mesh.renderOrder = k === 'glass' ? 40 : 31; grp.add(mesh);
    }
  }
}
function qd(A, p, n, c, uv) { // el orden de vértices se corrige solo para que la cara mire hacia n
  for (let k = 0; k < 4; k++) { A.P.push(p[k][0], p[k][1], p[k][2]); A.N.push(n[0], n[1], n[2]); A.C.push(c[0], c[1], c[2]); A.U.push(uv[2 * k], uv[2 * k + 1]); }
  const ax = p[1][0] - p[0][0], ay = p[1][1] - p[0][1], az = p[1][2] - p[0][2], bx = p[2][0] - p[0][0], by = p[2][1] - p[0][1], bz = p[2][2] - p[0][2];
  const cx = ay * bz - az * by, cy = az * bx - ax * bz, cz = ax * by - ay * bx; const v = A.n;
  if (cx * n[0] + cy * n[1] + cz * n[2] > 0) A.I.push(v, v + 1, v + 2, v, v + 2, v + 3); else A.I.push(v, v + 2, v + 1, v, v + 3, v + 2); A.n += 4;
}

// ---------- contexto de un edificio ----------
export class B {
  constructor(spec, store) {
    this.s = spec; spec.tills = []; spec.gond = []; this.S = store; const [x0, z0, x1, z1] = spec.rect; this.x0 = x0; this.z0 = z0; this.x1 = x1; this.z1 = z1; this.door = spec.door;
    const horiz = spec.door === 'N' || spec.door === 'S'; this.W = horiz ? x1 - x0 : z1 - z0; this.D = horiz ? z1 - z0 : x1 - x0; this.seed = spec.key;
    this.R = (k) => hash(this.seed + k);
  }
  // canónico -> mundo (coordenadas locales de la tesela)
  X(u, v) { switch (this.door) { case 'N': return this.x1 - u; case 'S': return this.x0 + u; case 'W': return this.x0 + v; default: return this.x1 - v; } }
  Z(u, v) { switch (this.door) { case 'N': return this.z0 + v; case 'S': return this.z1 - v; case 'W': return this.z0 + u; default: return this.z1 - u; } }
  // caja alineada (en canónicas) -> AABB en el mundo
  box(u0, v0, u1, v1, y0, y1, col, o = {}) {
    const xa = this.X(u0, v0), xb = this.X(u1, v1), za = this.Z(u0, v0), zb = this.Z(u1, v1);
    this.wbox(Math.min(xa, xb), Math.min(za, zb), Math.max(xa, xb), Math.max(za, zb), y0, y1, col, o);
  }
  wbox(xa, za, xb, zb, y0, y1, col, o = {}) {
    const key = o.mat || 'flat'; const A = this.S.acc(key, o.matObj); const c = typeof col === 'number' ? rgb(col) : col; const sc = o.uv || TILEM[key] || 2;
    const top = shade(c, 1.08), side = shade(c, 0.92), side2 = shade(c, 0.8);
    const p = (x, y, z) => [x, y, z];
    const dx = xb - xa, dz = zb - za, dy = y1 - y0;
    const faces = [ // +y
      [[p(xa, y1, za), p(xb, y1, za), p(xb, y1, zb), p(xa, y1, zb)], [0, 1, 0], top, [xa / sc, za / sc, xb / sc, za / sc, xb / sc, zb / sc, xa / sc, zb / sc], true],
      [[p(xa, y0, za), p(xa, y1, za), p(xb, y1, za), p(xb, y0, za)], [0, 0, -1], side, [za / sc, y0 / sc, za / sc, y1 / sc, xb / sc, y1 / sc, xb / sc, y0 / sc], false],
      [[p(xb, y0, zb), p(xb, y1, zb), p(xa, y1, zb), p(xa, y0, zb)], [0, 0, 1], side, [0, 0, 0, dy / sc, dx / sc, dy / sc, dx / sc, 0], false],
      [[p(xa, y0, zb), p(xa, y1, zb), p(xa, y1, za), p(xa, y0, za)], [-1, 0, 0], side2, [0, 0, 0, dy / sc, dz / sc, dy / sc, dz / sc, 0], false],
      [[p(xb, y0, za), p(xb, y1, za), p(xb, y1, zb), p(xb, y0, zb)], [1, 0, 0], side2, [0, 0, 0, dy / sc, dz / sc, dy / sc, dz / sc, 0], false],
    ];
    // las normales/orden: usamos winding consistente comprobado visualmente (flip por cara)
    if (!o.hide) {
    qd(A, faces[0][0], faces[0][1], faces[0][2], faces[0][3]);
    qd(A, faces[1][0], faces[1][1], faces[1][2], faces[1][3]);
    qd(A, faces[2][0], faces[2][1], faces[2][2], faces[2][3]);
    qd(A, faces[3][0], faces[3][1], faces[3][2], faces[3][3]);
    qd(A, faces[4][0], faces[4][1], faces[4][2], faces[4][3]);
    }
    if (o.bottom && !o.hide) qd(A, [p(xa, y0, za), p(xb, y0, za), p(xb, y0, zb), p(xa, y0, zb)], [0, -1, 0], side2, [xa / sc, za / sc, xb / sc, za / sc, xb / sc, zb / sc, xa / sc, zb / sc]);
    if (o.solid) this.S.cols.push([Math.min(xa, xb), Math.max(xa, xb), Math.min(za, zb), Math.max(za, zb), [xa, za, xb, za, xb, zb, xa, zb], y1, y0 > 0.5 ? y0 : 0]);
  }
  // caja registradora / mostrador de atención (para comprar y trabajar)
  till(u0, v0, u1, v1) { const xa = this.X(u0, v0), xb = this.X(u1, v1), za = this.Z(u0, v0), zb = this.Z(u1, v1); this.s.tills.push([Math.min(xa, xb), Math.min(za, zb), Math.max(xa, xb), Math.max(za, zb)]); }
  // caja con colisión
  solid(u0, v0, u1, v1, y0, y1, col, o = {}) { const lw = Math.abs(u1 - u0), ld = Math.abs(v1 - v0); if (y1 >= 0.95 && y1 <= 1.25 && y0 < 0.6 && Math.min(lw, ld) <= 1.7 && Math.max(lw, ld) >= 1.2) this.till(u0, v0, u1, v1); this.box(u0, v0, u1, v1, y0, y1, col, { ...o, solid: true }); }
  // piso o techo (quad horizontal) con textura
  flat(u0, v0, u1, v1, y, mat, col = [1, 1, 1], o = {}) {
    const xa = this.X(u0, v0), xb = this.X(u1, v1), za = this.Z(u0, v0), zb = this.Z(u1, v1); const x0 = Math.min(xa, xb), x1 = Math.max(xa, xb), z0 = Math.min(za, zb), z1 = Math.max(za, zb);
    const A = this.S.acc(mat, o.matObj); const sc = o.uv || TILEM[mat] || 2; const c = typeof col === 'number' ? rgb(col) : col;
    qd(A, [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], [0, o.down ? -1 : 1, 0], c, [x0 / sc, z0 / sc, x1 / sc, z0 / sc, x1 / sc, z1 / sc, x0 / sc, z1 / sc]);
  }
  // panel vertical con cartel/vidrio. face = hacia dónde mira la cara visible: out (−v: fachada exterior o pared del fondo vista desde adentro) | in (+v: cara interior de la fachada) | sideR (+u) | sideL (−u). c = coord. constante; a0<a1
  sign(face, c, a0, a1, y0, y1, matKey, matObj) {
    const A = this.S.acc(matKey, matObj); let P;
    if (face === 'out') P = [[a0, c], [a1, c]]; else if (face === 'in') P = [[a1, c], [a0, c]]; else if (face === 'sideR') P = [[c, a0], [c, a1]]; else P = [[c, a1], [c, a0]];
    const ax = this.X(P[0][0], P[0][1]), az = this.Z(P[0][0], P[0][1]), bx = this.X(P[1][0], P[1][1]), bz = this.Z(P[1][0], P[1][1]);
    qd(A, [[ax, y0, az], [bx, y0, bz], [bx, y1, bz], [ax, y1, az]], [0, 0, 1], [1, 1, 1], [0, 0, 1, 0, 1, 1, 0, 1]);
  }
  glass(face, c, a0, a1, y0, y1) { this.sign(face, c, a0, a1, y0, y1, 'glass'); }
  // muro a lo largo de u (v constante) o de v (u constante) con aberturas
  // axis 'u': recorre u0..u1 en v=c, espesor t. aberturas: [a,b,y0,y1,'glass'|'door']
  wall(axis, c, a0, a1, H, t, col, ops = [], o = {}) {
    const sorted = [...ops].sort((p, q) => p[0] - q[0]); let cur = a0;
    const seg = (s, e, y0, y1, solidCol, mat) => { if (e - s < 0.02 || y1 - y0 < 0.02) return; if (axis === 'u') this.box(s, c - t / 2, e, c + t / 2, y0, y1, col, { solid: solidCol, mat }); else this.box(c - t / 2, s, c + t / 2, e, y0, y1, col, { solid: solidCol, mat }); };
    for (const [a, b, y0, y1, kind] of sorted) {
      seg(cur, a, 0, H, !o.nocol); // pilar
      if (kind === 'door') { seg(a, b, y1, H, false); if (!o.nocol) { /* hueco sin colisión */ } }
      else { seg(a, b, 0, y0, !o.nocol); seg(a, b, y1, H, false); if (!o.nocol) this.colGap(axis, c, t, a, b, y0, y1); if (kind === 'glass') { if (axis === 'u') { this.glass('out', c, a, b, y0, y1); } else { this.glass('sideR', c, a, b, y0, y1); } } }
      cur = b;
    }
    seg(cur, a1, 0, H, !o.nocol);
  }
  colGap(axis, c, t, a, b, y0, y1) { // la parte de ventana también bloquea el paso
    let xa, za, xb, zb; if (axis === 'u') { xa = this.X(a, c - t / 2); za = this.Z(a, c - t / 2); xb = this.X(b, c + t / 2); zb = this.Z(b, c + t / 2); } else { xa = this.X(c - t / 2, a); za = this.Z(c - t / 2, a); xb = this.X(c + t / 2, b); zb = this.Z(c + t / 2, b); }
    const x0 = Math.min(xa, xb), x1 = Math.max(xa, xb), z0 = Math.min(za, zb), z1 = Math.max(za, zb); this.S.cols.push([x0, x1, z0, z1, [x0, z0, x1, z0, x1, z1, x0, z1], y1, 0]);
  }
  // luces de techo (paneles brillantes)
  lights(u0, v0, u1, v1, y, stepU, stepV, sz = 1.2) {
    const A = this.S.acc('light'); for (let u = u0 + stepU / 2; u < u1; u += stepU) for (let v = v0 + stepV / 2; v < v1; v += stepV) {
      const xa = this.X(u - sz / 2, v - sz / 4), xb = this.X(u + sz / 2, v + sz / 4), za = this.Z(u - sz / 2, v - sz / 4), zb = this.Z(u + sz / 2, v + sz / 4);
      const x0 = Math.min(xa, xb), x1 = Math.max(xa, xb), z0 = Math.min(za, zb), z1 = Math.max(za, zb);
      qd(A, [[x0, y - 0.02, z0], [x1, y - 0.02, z0], [x1, y - 0.02, z1], [x0, y - 0.02, z1]], [0, -1, 0], [1, 0.98, 0.9], [0, 0, 1, 0, 1, 1, 0, 1]);
    }
  }
  // mesa con sillas, estante, góndola, heladera: ayudas comunes
  shelfRow(u0, u1, v, depth, h, col, items, o = {}) { // góndola con productos de colores
    { const xa = this.X(u0, v - depth / 2), xb = this.X(u1, v + depth / 2), za = this.Z(u0, v - depth / 2), zb = this.Z(u1, v + depth / 2); this.s.gond.push([Math.min(xa, xb), Math.min(za, zb), Math.max(xa, xb), Math.max(za, zb)]); }
    if (h >= 1.6 && existe('gondola')) { // góndola con el modelo nuevo: la caja queda solo como colisión
      this.solid(u0, v - depth / 2, u1, v + depth / 2, 0, h, col, { ...o, hide: true }); const m = Math.max(1, Math.round((u1 - u0) / 1.0)), w = (u1 - u0) / m; for (let k = 0; k < m; k++) this.mdl('gondola', u0 + (k + 0.5) * w, v, 0, 0, null, Math.min(1, w / 1.0)); return; }
    this.solid(u0, v - depth / 2, u1, v + depth / 2, 0, h, col, o);
    const n = Math.max(1, Math.floor((u1 - u0) / 0.5)); const A = this.S.acc('flat');
    for (let lvl = 0; lvl < 4; lvl++) for (let k = 0; k < n; k++) { const pc = items[Math.floor(this.R('i' + u0 + v + lvl + k) * items.length)]; const uu = u0 + 0.05 + k * ((u1 - u0 - 0.1) / n); const y = 0.25 + lvl * (h - 0.3) / 4; this.box(uu, v - depth / 2 - 0.07, uu + (u1 - u0 - 0.1) / n - 0.05, v - depth / 2 + 0.01, y, y + (h - 0.4) / 4 - 0.06, pc); this.box(uu, v + depth / 2 - 0.01, uu + (u1 - u0 - 0.1) / n - 0.05, v + depth / 2 + 0.07, y, y + (h - 0.4) / 4 - 0.06, items[Math.floor(this.R('j' + u0 + v + lvl + k) * items.length)]); }
  }
  table(u, v, w, d, h, top, legc, chairs = 0, chairc = 0x555a60) {
    this.box(u - w / 2, v - d / 2, u + w / 2, v + d / 2, h - 0.06, h, top); this.box(u - 0.06, v - 0.06, u + 0.06, v + 0.06, 0, h - 0.06, legc);
    if (chairs) { const pos = [[-w / 2 - 0.35, 0], [w / 2 + 0.35, 0], [0, -d / 2 - 0.35], [0, d / 2 + 0.35]]; const fc = [Math.PI / 2, -Math.PI / 2, 0, Math.PI]; for (let k = 0; k < Math.min(4, chairs); k++) this.chair(u + pos[k][0], v + pos[k][1], chairc, 0.46, fc[k]); }
  }
  // modelo 3D nuevo apoyado en (u,v) de las coordenadas canónicas; th gira desde +v hacia +u (0 = mira a +v). Devuelve false si el modelo no está disponible.
  mdl(id, u, v, y = 0, th = 0, col = null, k = 1) { if (!existe(id)) return false; const ax = this.X(u + Math.sin(th), v + Math.cos(th)) - this.X(u, v), az = this.Z(u + Math.sin(th), v + Math.cos(th)) - this.Z(u, v); this.S.mod.push([id, this.X(u, v), y, this.Z(u, v), Math.atan2(ax, az), col, k]); return true; }
  chair(u, v, col, h = 0.46, th = 0) { if (this.mdl('silla', u, v, h - 0.46, th, col)) return; this.box(u - 0.2, v - 0.2, u + 0.2, v + 0.2, h - 0.05, h, col); this.box(u - 0.2, v - 0.2, u + 0.2, v - 0.16, h, h + 0.42, col); this.box(u - 0.17, v - 0.17, u - 0.13, v - 0.13, 0, h - 0.05, 0x333333); this.box(u + 0.13, v + 0.13, u + 0.17, v + 0.17, 0, h - 0.05, 0x333333); }
}

// recorte de contenido a un rectángulo de fachada: ventanas repartidas
export function winOps(a0, a1, y0, y1, pitch, wid, skip = []) {
  const ops = []; const n = Math.max(1, Math.floor((a1 - a0) / pitch)); const step = (a1 - a0) / n;
  for (let i = 0; i < n; i++) { const c = a0 + step * (i + 0.5); const s = c - wid / 2, e = c + wid / 2; if (skip.some(([p, q]) => e > p - 0.4 && s < q + 0.4)) continue; ops.push([s, e, y0, y1, 'glass']); }
  return ops;
}
