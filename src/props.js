import { Grupo, existe, objeto } from './models.js';
import * as THREE from 'three';
import { makeBalls } from './balls.js';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
import { inPoly } from './city.js';
import { Q } from './quality.js';

const paint = (g, c) => { g = g.index ? g.toNonIndexed() : g; const k = new THREE.Color(c), a = []; for (let i = 0; i < g.attributes.position.count; i++) a.push(k.r, k.g, k.b); g.setAttribute('color', new THREE.Float32BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
const merge = l => mergeGeometries(l.map(g => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; }));
const hash01 = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };

// ---------- modelos ----------
const TD = Q.props < 0.5 ? 0 : 1, CS = Q.props < 0.5 ? 5 : 8;
const treeGeos = [
  merge([paint(new THREE.CylinderGeometry(0.1, 0.17, 2.8, 6).translate(0, 1.4, 0), 0x6b4a2f), paint(new THREE.IcosahedronGeometry(2.0, TD).scale(1, 1.1, 1).translate(0, 4.2, 0), 0x4a9a50), paint(new THREE.IcosahedronGeometry(1.4, TD).translate(1.0, 3.5, 0.5), 0x3f8a46), paint(new THREE.IcosahedronGeometry(1.3, TD).translate(-0.9, 3.7, -0.6), 0x55a55a)]),
  merge([paint(new THREE.CylinderGeometry(0.1, 0.15, 2.0, 6).translate(0, 1.0, 0), 0x5b3e28), paint(new THREE.ConeGeometry(1.9, 3.4, CS).translate(0, 3.3, 0), 0x2f6e3d), paint(new THREE.ConeGeometry(1.4, 2.8, CS).translate(0, 5.0, 0), 0x3a7f47), paint(new THREE.ConeGeometry(0.9, 2.2, CS).translate(0, 6.5, 0), 0x468e52)]),
  merge([paint(new THREE.CylinderGeometry(0.08, 0.12, 2.2, 6).translate(0, 1.1, 0), 0x7a5a3a), paint(new THREE.IcosahedronGeometry(1.5, TD).scale(1.2, 0.9, 1.2).translate(0, 3.3, 0), 0xb8c060)])
];
const lampGeo = merge([paint(new THREE.CylinderGeometry(0.05, 0.08, 6.2, 6).translate(0, 3.1, 0), 0x4c5158), paint(new THREE.BoxGeometry(1.2, 0.08, 0.1).translate(0.55, 6.1, 0), 0x4c5158), paint(new THREE.BoxGeometry(0.55, 0.14, 0.3).translate(1.1, 6.02, 0), 0xfff1b8)]);
const poleGeo = paint(new THREE.CylinderGeometry(0.045, 0.06, 1, 6).translate(0, 0.5, 0), 0x6b7078);
const housingGeo = paint(new THREE.BoxGeometry(0.34, 1.0, 0.3), 0x1d2024);
const lensGeo = new THREE.CircleGeometry(0.1, 14);
const propMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85 });
const lensMat = new THREE.MeshBasicMaterial({ toneMapped: false, side: THREE.DoubleSide });
const carBodyMat = new THREE.MeshStandardMaterial({ roughness: 0.24, metalness: 0.55, envMapIntensity: 1.3 });
const carDetMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0.25 });

function ext(points, depth, bevel = 0.07) { const sh = new THREE.Shape(); points.forEach(([x, y], i) => i ? sh.lineTo(x, y) : sh.moveTo(x, y)); const g = new THREE.ExtrudeGeometry(sh, { depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 2, curveSegments: 4 }); g.translate(0, 0, -depth / 2); return g; }
function carModel(kind) {
  const P = {
    sedan: { body: [[-2.25, 0.34], [-2.3, 0.82], [-1.6, 0.92], [-1.15, 1.34], [0.2, 1.46], [0.95, 1.0], [2.2, 0.9], [2.3, 0.52], [2.2, 0.34]], glass: [[-1.05, 1.0], [-0.9, 1.33], [0.18, 1.41], [0.82, 1.0]], len: 2.3 },
    hatch: { body: [[-2.0, 0.34], [-2.05, 1.1], [-1.75, 1.44], [0.1, 1.5], [0.85, 1.0], [2.0, 0.9], [2.1, 0.52], [2.0, 0.34]], glass: [[-1.7, 1.0], [-1.62, 1.4], [0.06, 1.45], [0.76, 1.0]], len: 2.1 },
    suv: { body: [[-2.3, 0.4], [-2.35, 1.35], [-2.0, 1.62], [0.3, 1.68], [1.0, 1.2], [2.25, 1.0], [2.35, 0.55], [2.25, 0.4]], glass: [[-1.95, 1.18], [-1.9, 1.58], [0.26, 1.63], [0.9, 1.18]], len: 2.35 }
  }[kind]; const W = 1.78, L = P.len;
  const body = ext(P.body, W, 0.08);
  const glass = paint(ext(P.glass, W + 0.03, 0.01), 0x14202c);
  const wheels = []; for (const [x, z] of [[L * 0.6, 0.86], [L * 0.6, -0.86], [-L * 0.6, 0.86], [-L * 0.6, -0.86]]) { wheels.push(paint(new THREE.CylinderGeometry(0.34, 0.34, 0.26, 14).rotateX(Math.PI / 2).translate(x, 0.34, z), 0x15171a), paint(new THREE.CylinderGeometry(0.21, 0.21, 0.27, 10).rotateX(Math.PI / 2).translate(x, 0.34, z), 0xbcc0c6)); }
  const lights = [paint(new THREE.BoxGeometry(0.06, 0.16, 0.34).translate(L + 0.1, 0.72, 0.55), 0xfff4cf), paint(new THREE.BoxGeometry(0.06, 0.16, 0.34).translate(L + 0.1, 0.72, -0.55), 0xfff4cf), paint(new THREE.BoxGeometry(0.06, 0.14, 0.34).translate(-L - 0.07, 0.78, 0.55), 0xd32424), paint(new THREE.BoxGeometry(0.06, 0.14, 0.34).translate(-L - 0.07, 0.78, -0.55), 0xd32424),
    paint(new THREE.BoxGeometry(0.05, 0.14, 0.5).translate(L + 0.11, 0.46, 0), 0xe9e9e9), paint(new THREE.BoxGeometry(0.05, 0.14, 0.5).translate(-L - 0.08, 0.5, 0), 0xe9e9e9), paint(new THREE.BoxGeometry(0.3, 0.16, W + 0.06).translate(L - 0.05, 0.42, 0), 0x2b2d31), paint(new THREE.BoxGeometry(0.3, 0.16, W + 0.06).translate(-L + 0.05, 0.42, 0), 0x2b2d31)];
  return { body: merge([body.index ? body.toNonIndexed() : body]), det: merge([glass, ...wheels, ...lights]), len: L };
}
const CARS = ['sedan', 'hatch', 'suv'].map(carModel);
export const CAR_LEN = CARS.map(c => c.len);
const blkMat = new THREE.MeshBasicMaterial({ color: 0xff7a00, toneMapped: false });
const blkGeo = new THREE.BoxGeometry(0.07, 0.16, 0.36);
// autos nuevos: placa fina pegada a la punta de cada faro o piloto del modelo (no una caja flotante)
const blkGeoN = new THREE.BoxGeometry(0.03, 0.06, 0.2), NLEN = [2.42, 2.22, 2.47], NYF = [0.72, 0.8, 0.95], NYR = [0.93, 1.05, 1.16];
const blkPosN = (k, sx, side) => [sx * (NLEN[k] - (sx > 0 ? 0.07 : 0.06)), sx > 0 ? NYF[k] : NYR[k], side * 0.71];
export function makeCar(k, col) { const g = new THREE.Group(); const bm = carBodyMat.clone(); bm.color.set(col); const nm = ['auto_sedan', 'auto_hatch', 'auto_suv'][k]; if (existe(nm)) { const o = objeto(nm, col, { partes: ['base'] }); g.add(o); /* el modelo ya apunta a +X, igual que el auto viejo */ g.userData.nuevo = o; } else { const b = new THREE.Mesh(CARS[k].body, bm), d = new THREE.Mesh(CARS[k].det, carDetMat); b.castShadow = d.castShadow = true; g.add(b, d); }
  const L = CARS[k].len, blk = { L: [], R: [] }; if (g.userData.nuevo) { for (const [key, part] of [['L', 'giroL'], ['R', 'giroR']]) { const m = objeto(nm, col, { partes: [part] }); m.visible = false; g.add(m); blk[key].push(m); } } else for (const [side, key] of [[-1, 'L'], [1, 'R']]) for (const sx of [1, -1]) { const m = new THREE.Mesh(g.userData.nuevo ? blkGeoN : blkGeo, blkMat); if (g.userData.nuevo) m.position.set(...blkPosN(k, sx, side)); else m.position.set(sx * (L + 0.1), 0.7, side * 0.8); m.visible = false; g.add(m); blk[key].push(m); } g.userData.blk = blk; return g; }
const CAR_COLS = [0xc43b3b, 0x2f5fb0, 0xe8e8e8, 0x2c2f33, 0xb9bcc0, 0xe4c13b, 0x3b8a55, 0x7a4b9a, 0xf2f2f2, 0x8a1f1f, 0x1f3a6b];

// ---------- carteles de calle (atlas de nombres) ----------
import { plateInfo } from './addr.js';
const PG = 1024, SW = 256, SHt = 64, PER = (PG / SW) * (PG / SHt), SHi = 48, IPER = 4 * Math.floor(PG / SHi);
const ipages = [], infoSlot = new Map();
function infoFor(l1, l2) { const key = l1 + '\n' + l2; let s = infoSlot.get(key); if (s) return s; let p = ipages[ipages.length - 1]; if (!p || p.next >= IPER) { const c = document.createElement('canvas'); c.width = c.height = PG; const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; p = { c, g: c.getContext('2d'), tex, next: 0, mat: new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4, metalness: 0.25 }), dirty: false }; ipages.push(p); }
  const i = p.next++, x = (i % 4) * SW, y = Math.floor(i / 4) * SHi, g = p.g; g.fillStyle = '#0f4c97'; g.fillRect(x, y, SW, SHi); g.strokeStyle = '#fff'; g.lineWidth = 2; g.strokeRect(x + 2, y + 2, SW - 4, SHi - 4); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
  let sz = 24; do { g.font = `700 ${sz}px "Segoe UI",Roboto,Arial,sans-serif`; sz -= 2; } while (g.measureText(l1).width > SW - 16 && sz > 10); g.fillText(l1, x + SW / 2, y + 15);
  sz = 14; do { g.font = `600 ${sz}px "Segoe UI",Roboto,Arial,sans-serif`; sz -= 1; } while (g.measureText(l2).width > SW - 14 && sz > 8); g.fillStyle = '#cfe3ff'; g.fillText(l2, x + SW / 2, y + 36); p.dirty = true; s = { p, i }; infoSlot.set(key, s); return s; }
const uvInfo = (i) => { const x = (i % 4) * SW, y = Math.floor(i / 4) * SHi; return [x / PG, 1 - (y + SHi) / PG, (x + SW) / PG, 1 - y / PG]; };
const pages = [], nameSlot = new Map();
function newPage() {
  const c = document.createElement('canvas'); c.width = c.height = PG; const g = c.getContext('2d');
  const arrow = (i, dir) => { const x = (i % 4) * SW, y = Math.floor(i / 4) * SHt; g.fillStyle = '#0f4c97'; g.fillRect(x, y, 64, 64); g.fillStyle = '#fff'; g.beginPath(); const cx = x + 32, cy = y + 32; if (dir > 0) { g.moveTo(cx + 22, cy); g.lineTo(cx, cy - 20); g.lineTo(cx, cy - 8); g.lineTo(cx - 22, cy - 8); g.lineTo(cx - 22, cy + 8); g.lineTo(cx, cy + 8); g.lineTo(cx, cy + 20); } else { g.moveTo(cx - 22, cy); g.lineTo(cx, cy - 20); g.lineTo(cx, cy - 8); g.lineTo(cx + 22, cy - 8); g.lineTo(cx + 22, cy + 8); g.lineTo(cx, cy + 8); g.lineTo(cx, cy + 20); } g.fill(); };
  arrow(0, 1); arrow(1, -1); g.fillStyle = '#5d6b7c'; g.fillRect(3 * SW, 0, 64, 64);
  { const x = 2 * SW + 0, y = 0; g.fillStyle = '#0f4c97'; g.fillRect(x, y, 64, 64); g.fillStyle = '#fff';
    g.beginPath(); g.moveTo(x + 54, y + 20); g.lineTo(x + 40, y + 8); g.lineTo(x + 40, y + 16); g.lineTo(x + 10, y + 16); g.lineTo(x + 10, y + 24); g.lineTo(x + 40, y + 24); g.lineTo(x + 40, y + 32); g.fill();
    g.beginPath(); g.moveTo(x + 10, y + 44); g.lineTo(x + 24, y + 32); g.lineTo(x + 24, y + 40); g.lineTo(x + 54, y + 40); g.lineTo(x + 54, y + 48); g.lineTo(x + 24, y + 48); g.lineTo(x + 24, y + 56); g.fill(); }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const p = { c, g, tex, next: 4, mat: new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4, metalness: 0.25, side: THREE.FrontSide }), dirty: false }; pages.push(p); return p;
}
function slotFor(name) {
  let s = nameSlot.get(name); if (s) return s; let p = pages[pages.length - 1] || newPage(); if (p.next >= PER) p = newPage();
  const i = p.next++, x = (i % 4) * SW, y = Math.floor(i / 4) * SHt, g = p.g;
  g.fillStyle = '#0f4c97'; g.fillRect(x, y, SW, SHt); g.strokeStyle = '#fff'; g.lineWidth = 3; g.strokeRect(x + 3, y + 3, SW - 6, SHt - 6);
  let size = 34; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
  const t = name.toUpperCase(); do { g.font = `700 ${size}px "Segoe UI",Roboto,Arial,sans-serif`; size -= 2; } while (g.measureText(t).width > SW - 22 && size > 12);
  g.fillText(t, x + SW / 2, y + SHt / 2 + 1); p.dirty = true; s = { p, i }; nameSlot.set(name, s); return s;
}
const uvRect = (i, w, h) => { const x = (i % 4) * SW, y = Math.floor(i / 4) * SHt; return [x / PG, 1 - (y + h) / PG, (x + w) / PG, 1 - y / PG]; };
const K = 1.5;
function plate(acc, p, c, u, y, name, ow, tow, gx, gz, cls) { // cartel tipo bandera: poste en un borde; sale hacia el sentido de la calle; flecha del lado del sentido
  const s = slotFor(name); const A = acc.get(s.p) || acc.set(s.p, { P: [], N: [], U: [], I: [], n: 0 }).get(s.p);
  let nx = -u[1], nz = u[0]; if ((tow[0] - c[0]) * nx + (tow[1] - c[1]) * nz < 0) { nx = -nx; nz = -nz; }
  const rx = nz, rz = -nx; // derecha del lector
  if (gx !== undefined && window.__dbgPl) window.__dbgPl.push([gx, gz, nx, nz, name, ow, u[0], u[1]]);
  const sd = ow * (u[0] * rx + u[1] * rz);
  const o = 0.08; const q = (x0, x1, rect, hh, back) => { const [ua, va, ub, vb] = rect; const f = back ? -1 : 1, oo = back ? o - 0.012 : o;
    const pt = (xx, yy) => [c[0] + rx * xx + nx * oo, yy, c[1] + rz * xx + nz * oo];
    A.P.push(...pt(x0, y - hh), ...pt(x1, y - hh), ...pt(x1, y + hh), ...pt(x0, y + hh)); for (let i = 0; i < 4; i++) A.N.push(nx * f, 0, nz * f);
    if (back) A.U.push(ub, va, ua, va, ua, vb, ub, vb); else A.U.push(ua, va, ub, va, ub, vb, ua, vb); // por detrás el texto también se lee (espejado respecto del frente)
    const v = A.n; if (back) A.I.push(v, v + 2, v + 1, v, v + 3, v + 2); else A.I.push(v, v + 1, v + 2, v, v + 2, v + 3); A.n += 4; };
  const W = 1.3 * K, H = 0.2 * K, AW = 0.4 * K, left = ow !== 0 && sd < 0;
  const a0 = left ? -(W + AW) : 0, n0 = left ? -W : 0, n1 = left ? 0 : W, e0 = left ? -(W + AW) : W, e1 = left ? -W : W + AW;
  q(n0, n1, uvRect(s.i, SW, SHt), H); q(e0, e1, uvRect(ow === 0 ? 2 : sd > 0 ? 0 : 1, 64, 64), H);
  q(n0, n1, uvRect(s.i, SW, SHt), H, true); q(e0, e1, uvRect(ow === 0 ? 2 : sd > 0 ? 1 : 0, 64, 64), H, true);
  // fila de numeración y lugar (barrio / sector): números de la cuadra anterior y siguiente
  if (gx !== undefined) { const inf = plateInfo(name, gx, gz, u[0], u[1], cls); if (inf.nums || inf.place) { const parts = inf.nums.split('|'), l1 = parts.length > 1 ? `◄ ${parts[0]}   ${parts[1]} ►` : inf.nums; const l1b = parts.length > 1 ? `◄ ${parts[1]}   ${parts[0]} ►` : l1; const isF = infoFor(l1, inf.place), isB = infoFor(l1b, inf.place); // por detrás la numeración se lee al revés (izquierda/derecha se invierten)
    const hh = 0.19 * K / 1.5 * 1.5; const yy = y - H - hh - 0.01;
    for (const back of [false, true]) { const is = back ? isB : isF, rect = uvInfo(is.i); let Ai = acc.get(is.p); if (!Ai) { Ai = { P: [], N: [], U: [], I: [], n: 0 }; acc.set(is.p, Ai); } const f = back ? -1 : 1, oo = back ? o - 0.012 : o; const pt = (xx, y2) => [c[0] + rx * xx + nx * oo, y2, c[1] + rz * xx + nz * oo]; const [ua, va, ub, vb] = rect;
      Ai.P.push(...pt(n0, yy - hh), ...pt(n1, yy - hh), ...pt(n1, yy + hh), ...pt(n0, yy + hh)); for (let i = 0; i < 4; i++) Ai.N.push(nx * f, 0, nz * f);
      if (back) Ai.U.push(ub, va, ua, va, ua, vb, ub, vb); else Ai.U.push(ua, va, ub, va, ub, vb, ua, vb); const v = Ai.n; if (back) Ai.I.push(v, v + 2, v + 1, v, v + 3, v + 2); else Ai.I.push(v, v + 1, v + 2, v, v + 2, v + 3); Ai.n += 4; } } }
}

// ---------- semáforos ----------
export const signals = { heads: [] }; // cada tesela agrega { lens:[R,Y,G], info:[{off,group,idx,st}] }
const LC = { r: [new THREE.Color(1, .16, .12), new THREE.Color(.17, .04, .04)], y: [new THREE.Color(1, .8, .12), new THREE.Color(.2, .16, .03)], g: [new THREE.Color(.15, 1, .32), new THREE.Color(.03, .17, .07)] };
export const LIGHTS = new Map(); // semáforos del mundo (para los autos con conductor): clave de tesela -> [{x,z,fx,fz,off,group}]
export const sigClock = { t: 0 };
export function stOf(t, off, group) { const tt = ((t + off + (group ? 14 : 0)) % 28 + 28) % 28; return tt < 10 ? 2 : tt < 12 ? 1 : 0; }
export function updateSignals(propsList, t) {
  for (const pr of propsList) { const S = pr.userData.sig; if (!S) continue; let ch = false;
    for (const h of S.info) { const st = stOf(t, h.off, h.group); if (st !== h.st) { h.st = st; S.lens[0].setColorAt(h.idx, LC.r[st === 0 ? 0 : 1]); S.lens[1].setColorAt(h.idx, LC.y[st === 1 ? 0 : 1]); S.lens[2].setColorAt(h.idx, LC.g[st === 2 ? 0 : 1]); ch = true; } }
    if (ch) for (const l of S.lens) l.instanceColor.needsUpdate = true; }
}

// ---------- construcción ----------
const PROP_CLS = new Set(['residential', 'tertiary', 'secondary', 'primary', 'living_street', 'pedestrian']);
const MOVE_CLS = new Set(['residential', 'tertiary', 'secondary', 'primary', 'unclassified']);
const crossMat = new THREE.MeshStandardMaterial({ color: 0xf6f4ea, roughness: 0.8, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });

export function buildProps(data, ox, oz, quality = 1) {
  const trees = [], lamps = [], parked = [], moving = [], paths = []; const GS = 40, grid = new Map();
  const put = (gx, gy, o) => { const k = gx + ',' + gy; (grid.get(k) || grid.set(k, []).get(k)).push(o); };
  for (const [cls, w, , flat] of data.r) { if (cls === 'river') continue; for (let i = 0; i < flat.length - 2; i += 2) { const a = [flat[i], flat[i + 1], flat[i + 2], flat[i + 3], w / 2]; for (let gx = Math.floor((Math.min(a[0], a[2]) - 5) / GS); gx <= Math.floor((Math.max(a[0], a[2]) + 5) / GS); gx++) for (let gy = Math.floor((Math.min(a[1], a[3]) - 5) / GS); gy <= Math.floor((Math.max(a[1], a[3]) + 5) / GS); gy++) put(gx, gy, a); } }
  for (const b of data.b) { const f = b[3]; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (let i = 0; i < f.length; i += 2) { x0 = Math.min(x0, f[i]); x1 = Math.max(x1, f[i]); y0 = Math.min(y0, f[i + 1]); y1 = Math.max(y1, f[i + 1]); }
    for (let gx = Math.floor((x0 - 2) / GS); gx <= Math.floor((x1 + 2) / GS); gx++) for (let gy = Math.floor((y0 - 2) / GS); gy <= Math.floor((y1 + 2) / GS); gy++) put(gx, gy, [f, x0 - 2, x1 + 2, y0 - 2, y1 + 2]); }
  const free = (x, z, rm, bm) => { const list = grid.get(Math.floor(x / GS) + ',' + Math.floor(z / GS)); if (!list) return true;
    for (const o of list) { if (typeof o[0] === 'number') { const [ax, az, bx, bz, hw] = o, dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)) : 0; if (Math.hypot(x - ax - u * dx, z - az - u * dz) < hw + rm) return false; }
      else { const [f, x0, x1, y0, y1] = o; if (x >= x0 && x <= x1 && z >= y0 && z <= y1 && inPoly(x, z, f, bm)) return false; } } return true; };
  const onRoad = (x, z) => { const list = grid.get(Math.floor(x / GS) + ',' + Math.floor(z / GS)); if (!list) return false; for (const o of list) { if (typeof o[0] !== 'number') continue; const [ax, az, bx, bz, hw] = o, dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz; const u = L ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)) : 0; if (Math.hypot(x - ax - u * dx, z - az - u * dz) < hw - 0.3) return true; } return false; };
  // árboles, faroles, autos
  for (const [cls, w, , flat, ow] of data.r) {
    if (!PROP_CLS.has(cls) && !MOVE_CLS.has(cls)) continue; const off = w / 2 + 2.9; let acc = 0, sd = 1, n = 0, accC = 0, len = 0;
    for (let i = 0; i < flat.length - 2; i += 2) len += Math.hypot(flat[i + 2] - flat[i], flat[i + 3] - flat[i + 1]);
    if (PROP_CLS.has(cls)) for (let i = 0; i < flat.length - 2; i += 2) {
      const x0 = flat[i], z0 = flat[i + 1], dx = flat[i + 2] - x0, dz = flat[i + 3] - z0, L = Math.hypot(dx, dz); if (L < 1) continue; const nx = -dz / L, nz = dx / L, ang = Math.atan2(dx, dz);
      let s = (26 - (acc % 26)) % 26; if (acc === 0) s = 8;
      for (; s < L; s += 26) { const px = x0 + dx * s / L, pz = z0 + dz * s / L; const qx = px + nx * off * sd, qz = pz + nz * off * sd; if (free(qx, qz, 2.6, 1.5)) { const isL = n % 3 === 0; if (isL) { if (Q.lamps) lamps.push([qx, qz, Math.atan2(nx * sd, nz * sd)]); } else if (quality > 0.5 || n % 2 === 0) trees.push([qx, qz, Math.atan2(nx * sd, nz * sd)]); } n++; sd = -sd; }
      if (w >= 6) for (let c = (20 - (accC % 20)) % 20; c < L; c += 20) { const h = hash01(x0 + dx * c / L, z0 + dz * c / L); if (h > 0.28 * quality) continue; const side = h > 0.14 * quality ? 1 : -1; const px = x0 + dx * c / L + nx * (w / 2 - 1.1) * side, pz = z0 + dz * c / L + nz * (w / 2 - 1.1) * side; parked.push({ x: px, z: pz, h: ang + Math.PI / 2, col: CAR_COLS[Math.floor(h * 997) % CAR_COLS.length], k: Math.floor(h * 331) % 3, mv: false }); }
      acc += L; accC += L;
    }
    // autos en movimiento
    if (MOVE_CLS.has(cls) && len > 30 && w >= 6 && quality > 0) { const cum = [0]; for (let i = 0; i < flat.length - 2; i += 2) cum.push(cum[cum.length - 1] + Math.hypot(flat[i + 2] - flat[i], flat[i + 3] - flat[i + 1]));
      const nC = Math.min(5, Math.max(1, Math.floor(len / 85 * quality))); const path = { pts: flat, cum, len, w, ow }; paths.push(path);
      for (let k = 0; k < nC; k++) { const h = hash01(flat[0] + k * 13.7, flat[1] + len); const dir = ow > 0 ? 1 : ow < 0 ? -1 : (k % 2 ? 1 : -1); const sp = (cls === 'residential' || cls === 'unclassified' ? 6 : 9) + 4 * h; moving.push({ path, s: (k + 0.3 + 0.4 * h) / nC * len, dir, v: sp, v0: sp, col: CAR_COLS[Math.floor(h * 991) % CAR_COLS.length], k: Math.floor(h * 777) % 3, mv: true, x: 0, z: 0, h: 0, wait: 0 }); }
    }
  }
  const out = new THREE.Group(), dummy = new THREE.Object3D(), tc = new THREE.Color();
  const sigPoles = [], plates = new Map(), heads = [], crossQuads = { P: [], I: [], n: 0 }, poles2 = [];
  // intersecciones: carteles, semáforos y sendas
  for (const [x, z, st] of (data.x || [])) {
    const [s1, s2] = st; const d1 = [s1[1], s1[2]], d2 = [s2[1], s2[2]], w1 = s1[4], w2 = s2[4]; const sin = Math.abs(d1[0] * d2[1] - d1[1] * d2[0]); if (sin < 0.3) continue;
    const major = w1 + w2 >= 16 && Math.min(w1, w2) >= 7; const phase = hash01(x, z) * 28;
    // sendas peatonales
    if (Math.min(w1, w2) >= 6) for (const [s, d, wOther, w, sdr] of [[s1, d1, w2, w1, d2], [s2, d2, w1, w2, d1]]) for (const a of [1, -1]) {
      const t = (wOther / 2) / sin + 3.2; const cx = x + a * d[0] * t, cz = z + a * d[1] * t; const nrm = [-d[1], d[0]]; const m = Math.floor((w - 1.4) / 1.2 / 2);
      if (!onRoad(cx, cz)) continue;
      for (let k = -m; k <= m; k++) { const px = cx + nrm[0] * k * 1.2, pz = cz + nrm[1] * k * 1.2; const hl = 1.6, hw = 0.3; const q = [[-hl, -hw], [hl, -hw], [hl, hw], [-hl, hw]].map(([l, ww]) => [px + d[0] * l + nrm[0] * ww, 0.14, pz + d[1] * l + nrm[1] * ww]); for (const p of q) crossQuads.P.push(...p); const v = crossQuads.n; crossQuads.I.push(v, v + 1, v + 2, v, v + 2, v + 3); crossQuads.n += 4; }
    }
    // poste de carteles en una esquina libre
    const corners = []; for (const a of [1, -1]) for (const b of [1, -1]) corners.push([a, b, x + a * d1[0] * ((w2 / 2 + 1.7) / sin) + b * d2[0] * ((w1 / 2 + 1.3) / sin), z + a * d1[1] * ((w2 / 2 + 1.7) / sin) + b * d2[1] * ((w1 / 2 + 1.3) / sin)]);
    const r0 = Math.floor(hash01(z, x) * 4); for (let q = 0; q < 4; q++) { const [a, b, cx, cz] = corners[(r0 + q) % 4]; if (!free(cx, cz, 0.9, 0.7)) continue; poles2.push([cx, cz, 4.4]);
      const away = [2 * cx - x, 2 * cz - z]; plate(plates, null, [cx, cz], d1, 3.95, s1[0], s1[3], away, cx + ox, cz + oz); plate(plates, null, [cx, cz], d2, 2.95, s2[0], s2[3], away, cx + ox, cz + oz); break; }
    // semáforos en las esquinas libres
    if (major) for (const [a, b, cx, cz] of corners) { if (!free(cx, cz, 0.9, 0.7)) continue; sigPoles.push([cx, cz, 4.3]);
      for (const [grp, f] of [[0, [a * d1[0], a * d1[1]]], [1, [b * d2[0], b * d2[1]]]]) { heads.push({ x: cx + f[0] * 0.24, z: cz + f[1] * 0.24, ry: Math.atan2(f[0], f[1]), off: phase, group: grp }); } }
  }
  LIGHTS.set(ox + ',' + oz, heads.map(h => ({ x: h.x + ox, z: h.z + oz, fx: Math.sin(h.ry), fz: Math.cos(h.ry), off: h.off, group: h.group })));
  // carteles a mitad de cuadra: calles con nombre que quedan lejos de un cruce (pueblos con pocos cruces mapeados)
  { const xs = (data.x || []).map(q => [q[0], q[1]]);
    for (const [cls, w, name, flat, ow] of data.r) { if (!name || !(PROP_CLS.has(cls) || cls === 'unclassified') || w < 5) continue; let acc = 0, next = 25;
      for (let i = 0; i < flat.length - 2; i += 2) { const x0 = flat[i], z0 = flat[i + 1], dx = flat[i + 2] - x0, dz = flat[i + 3] - z0, L = Math.hypot(dx, dz); if (L < 1) continue; const ux = dx / L, uz = dz / L;
        while (next < acc + L) { const sd = next - acc, px = x0 + ux * sd, pz = z0 + uz * sd; next += 130;
          if (xs.some(q => (q[0] - px) ** 2 + (q[1] - pz) ** 2 < 70 * 70)) continue;
          const cx = px - uz * (w / 2 + 1.7), cz = pz + ux * (w / 2 + 1.7); if (!free(cx, cz, 0.9, 0.7)) continue;
          poles2.push([cx, cz, 4.3]); plate(plates, null, [cx, cz], [ux, uz], 3.95, name, ow, [px, pz], cx + ox, cz + oz, cls); }
        acc += L; } } }
  // postes
  const mkI = (geo, mat, list, fn, shadow = true, color = false) => { if (!list.length) return null; const im = new THREE.InstancedMesh(geo, mat, list.length); list.forEach((p, k) => { fn(p, k); dummy.updateMatrix(); im.setMatrixAt(k, dummy.matrix); if (color) im.setColorAt(k, p.c || tc); }); im.castShadow = shadow; im.frustumCulled = false; out.add(im); return im; };
  const mkIC = (geo, mat, list, fn, shadow = true, color = false) => { const cells = new Map(); for (const p of list) { const x = Array.isArray(p) ? p[0] : p.x, z = Array.isArray(p) ? p[1] : p.z, k = Math.floor(x / 250) + ',' + Math.floor(z / 250); let l = cells.get(k); if (!l) cells.set(k, l = []); l.push(p); } for (const l of cells.values()) { const im = mkI(geo, mat, l, fn, shadow, color); if (im) { im.frustumCulled = true; im.computeBoundingSphere(); im.userData.chunk = true; } } };
  // árboles y faroles: modelos nuevos (instancias con niveles de detalle); si no cargaron, geometría vieja
  const qs = []; out.userData.quitar = () => qs.forEach(f => f());
  const nuevos = existe('farol') && existe('arbol_bajo'); let gr = null;
  if (nuevos) { gr = new Grupo({ max: 700, cap: trees.length + lamps.length + 8 }); const AR = ['arbol_frondoso', 'arbol_pino', 'arbol_bajo']; const hs = (a, b) => (Math.abs(Math.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1);
    for (const t of trees) { const k = Math.floor(Math.abs(Math.sin(t[0] * 1.7 + t[1] * 2.3)) * 3) % 3; gr.add(AR[k], t[0] + ox, 0, t[1] + oz, hs(t[0], t[1]) * 6.28, null, 0.85 + 0.3 * hs(t[1], t[0])); }
    for (const l of lamps) gr.add('farol', l[0] + ox, 0, l[1] + oz, l[2]); qs.push(() => gr.quitar()); }
  const byT = [[], [], []]; if (!nuevos) trees.forEach(t => byT[Math.floor(Math.abs(Math.sin(t[0] * 1.7 + t[1] * 2.3)) * 3) % 3].push(t));
  byT.forEach((l, i) => mkIC(treeGeos[i], propMat, l, (p) => { dummy.position.set(p[0] + ox, 0, p[1] + oz); dummy.rotation.set(0, p[0] * 7.1, 0); const s = 0.75 + 0.6 * ((Math.abs(p[0] * 13.7 + p[1] * 3.1) % 10) / 10); dummy.scale.set(s, s * (0.9 + (Math.abs(p[0]) % 3) * 0.1), s); }, true, true));
  // colores de copas (tinte por instancia)
  out.children.forEach(im => { if (im.instanceColor) for (let k = 0; k < im.count; k++) { tc.setHSL(0.27 + hash01(k, im.count) * 0.07, 0.38 + hash01(im.count, k) * 0.12, 0.5 + hash01(k * 3, 7) * 0.15); im.setColorAt(k, tc); } });
  if (!nuevos) mkIC(lampGeo, propMat, lamps, p => { dummy.position.set(p[0] + ox, 0, p[1] + oz); dummy.rotation.set(0, p[2], 0); dummy.scale.set(1, 1, 1); });
  mkIC(poleGeo, propMat, poles2, p => { dummy.position.set(p[0] + ox, 0, p[1] + oz); dummy.rotation.set(0, 0, 0); dummy.scale.set(1, p[2], 1); });
  mkIC(poleGeo, propMat, sigPoles, p => { dummy.position.set(p[0] + ox, 0, p[1] + oz); dummy.rotation.set(0, 0, 0); dummy.scale.set(1.2, p[2], 1.2); });
  // cabezales de semáforo
  if (heads.length) {
    mkI(housingGeo, propMat, heads, p => { dummy.position.set(p.x + ox, 3.75, p.z + oz); dummy.rotation.set(0, p.ry, 0); dummy.scale.set(1, 1, 1); });
    const lens = [0.3, 0, -0.3].map(dy => { const im = new THREE.InstancedMesh(lensGeo, lensMat, heads.length); heads.forEach((p, k) => { dummy.position.set(p.x + ox + Math.sin(p.ry) * 0.16, 3.75 + dy, p.z + oz + Math.cos(p.ry) * 0.16); dummy.rotation.set(0, p.ry, 0); dummy.scale.set(1, 1, 1); dummy.updateMatrix(); im.setMatrixAt(k, dummy.matrix); im.setColorAt(k, LC.r[1]); }); im.frustumCulled = false; out.add(im); return im; });
    out.userData.sig = { lens, info: heads.map((h, k) => ({ off: h.off, group: h.group, idx: k, st: -1 })) };
  }
  // carteles
  for (const [pg, A] of plates) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(A.P.map((v, i) => v + (i % 3 === 0 ? ox : i % 3 === 2 ? oz : 0)), 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(A.N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(A.U, 2)); g.setIndex(A.I); const m = new THREE.Mesh(g, pg.mat); m.castShadow = false; m.frustumCulled = false; out.add(m); }
  for (const p of pages.concat(ipages)) if (p.dirty) { p.tex.needsUpdate = true; p.dirty = false; }
  // sendas
  if (crossQuads.n) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(crossQuads.P.map((v, i) => v + (i % 3 === 0 ? ox : i % 3 === 2 ? oz : 0)), 3)); g.setIndex(crossQuads.I); g.computeVertexNormals(); const m = new THREE.Mesh(g, crossMat); m.renderOrder = 22; m.receiveShadow = true; m.frustumCulled = false; out.add(m); }
  // autos (estacionados + en movimiento) con instancias compartidas
  const all = [...parked, ...moving]; const ims = [];
  const nCars = existe('auto_sedan') && existe('auto_hatch') && existe('auto_suv'), CID = ['auto_sedan', 'auto_hatch', 'auto_suv'], rm = new THREE.Matrix4(), RY = new THREE.Matrix4(); let cg = null;
  for (let k = 0; k < 3; k++) { const list = all.filter(c => c.k === k); if (!list.length) continue; const body = nCars ? null : new THREE.InstancedMesh(CARS[k].body, carBodyMat, list.length), det = nCars ? null : new THREE.InstancedMesh(CARS[k].det, carDetMat, list.length);
    if (nCars) { // autos con los modelos nuevos (niveles de detalle); el resto del código sigue moviéndolos por matriz
      if (!cg) { cg = new Grupo({ din: 1, max: 700, cap: all.length + 4 }); qs.push(() => cg.quitar()); }
      const gis = list.map(c => { const i0 = cg.add(CID[k], 0, 0, 0, 0, c.col); cg.ocultar(i0 + 1); cg.ocultar(i0 + 2); c.gi = i0; return i0; }), ad = { setMatrixAt: (i, m) => { rm.multiplyMatrices(m, RY); const g0 = gis[i]; cg.matriz(g0, rm); cg.matriz(g0 + 1, rm); cg.matriz(g0 + 2, rm); }, instanceMatrix: { needsUpdate: false } };
      list.forEach((c, i) => { c.i = i; c.im = [ad, ad]; }); list.forEach(c => { c.len = CARS[k].len; }); continue; }
    list.forEach((c, i) => { c.i = i; c.im = [body, det]; tc.set(c.col); body.setColorAt(i, tc); }); body.castShadow = det.castShadow = true; body.frustumCulled = det.frustumCulled = false; out.add(body, det); ims.push(body, det);
    list.forEach(c => { c.len = CARS[k].len; }); }
  const endOpts = (P, endI) => { P.eo = P.eo || [null, null]; if (P.eo[endI]) return P.eo[endI]; const pts = P.pts, ex = endI ? pts[pts.length - 2] : pts[0], ez = endI ? pts[pts.length - 1] : pts[1]; const res = [];
    for (const Q of paths) { if (Q === P) continue; const q = Q.pts; for (let i = 0; i < q.length - 2; i += 2) { const ax = q[i], az = q[i + 1], dx = q[i + 2] - ax, dz = q[i + 3] - az, L2 = dx * dx + dz * dz; if (!L2) continue; const u = Math.max(0, Math.min(1, ((ex - ax) * dx + (ez - az) * dz) / L2)); if (Math.hypot(ex - ax - u * dx, ez - az - u * dz) < 2.5) { const s = Q.cum[i / 2] + u * Math.sqrt(L2); for (const dir of Q.ow > 0 ? [1] : Q.ow < 0 ? [-1] : [1, -1]) if (dir > 0 ? s < Q.len - 3 : s > 3) res.push({ Q, s, dir }); break; } } }
    return P.eo[endI] = res; };
  const blinkIM = new THREE.InstancedMesh(nCars ? blkGeoN : blkGeo, blkMat, Math.max(1, all.length * 4)); blinkIM.frustumCulled = false; const tmM = new THREE.Matrix4(), tlM = new THREE.Matrix4(); let bt = 0;
  all.forEach((c, i) => { c.bi = i * 4; }); for (let i = 0; i < all.length * 4; i++) blinkIM.setMatrixAt(i, tmM.makeScale(0.0001, 0.0001, 0.0001)); out.add(blinkIM);
  const setBlink = (c, on) => { if (nCars && cg) { cg.ocultar(c.gi + 1, !(on && c.blk === -1)); cg.ocultar(c.gi + 2, !(on && c.blk === 1)); return; } if (!on) { for (let i = 0; i < 4; i++) blinkIM.setMatrixAt(c.bi + i, tmM.makeScale(0.0001, 0.0001, 0.0001)); return; }
    dummy.position.set(c.x, 0, c.z); dummy.rotation.set(0, c.h, 0); dummy.scale.set(1, 1, 1); dummy.updateMatrix(); let k = 0;
    for (const side of [-1, 1]) for (const sx of [1, -1]) { if (side === c.blk) { if (nCars) tlM.makeTranslation(...blkPosN(c.k, sx, side)); else tlM.makeTranslation(sx * (c.len + 0.1), 0.7, side * 0.8); tmM.multiplyMatrices(dummy.matrix, tlM); } else tmM.makeScale(0.0001, 0.0001, 0.0001); blinkIM.setMatrixAt(c.bi + k++, tmM); } };
  const setM = c => { dummy.position.set(c.x, 0, c.z); dummy.rotation.set(0, c.h, 0); dummy.scale.setScalar(c.gone ? 0.0001 : 1); dummy.updateMatrix(); c.im[0].setMatrixAt(c.i, dummy.matrix); c.im[1].setMatrixAt(c.i, dummy.matrix); };
  for (const c of parked) { c.x += ox; c.z += oz; setM(c); }
  const locate = c => { const P = c.path, pts = P.pts; let i = 0; while (i < P.cum.length - 2 && P.cum[i + 1] < c.s) i++; const seg = P.cum[i + 1] - P.cum[i] || 1, u = (c.s - P.cum[i]) / seg; const dx = pts[2 * i + 2] - pts[2 * i], dz = pts[2 * i + 3] - pts[2 * i + 1], L = Math.hypot(dx, dz) || 1; const hx = dx / L * c.dir, hz = dz / L * c.dir; const lane = P.w / 4 + 0.15;
    c.x = pts[2 * i] + dx * u - hz * lane + ox; c.z = pts[2 * i + 1] + dz * u + hx * lane + oz; c.h = Math.atan2(hx, hz) - Math.PI / 2 + Math.PI; c.hx = hx; c.hz = hz; };
  for (const c of moving) { locate(c); c.h = Math.atan2(c.hx, c.hz) - Math.PI / 2; setM(c); } 
  for (const c of parked) { c.hx = Math.sin(c.h - Math.PI / 2 + Math.PI) * 0; }
  out.userData.cars = all; out.userData.trees = trees.map(p => [p[0] + ox, p[1] + oz]);
  out.userData.take = c => { c.gone = true; setM(c); for (const im of c.im) im.instanceMatrix.needsUpdate = true; };
  const BL = makeBalls(data, ox, oz, quality, PROP_CLS); if (BL) out.add(BL.group); out.userData.balls = BL ? BL.balls : []; let bT = 0;
  const myHeads = LIGHTS.get(ox + ',' + oz);
  out.userData.update = (dt, px, pz) => { bT += dt; if (BL) BL.update(dt, px, pz, bT); if (!moving.length) return;
    bt += dt; const bon = Math.floor(bt * 2.5) % 2 === 0; let bch = false;
    for (const c of moving) { if (c.gone) continue; const P = c.path;
      if (c.stun > 0) { c.stun -= dt; c.v = 0; continue; }
      { const rem = c.dir > 0 ? P.len - c.s : c.s; if (rem < 32 && !c.plan) { const opts = endOpts(P, c.dir > 0 ? 1 : 0); c.plan = opts.length ? opts[Math.floor(hash01(c.s + c.x, c.z + 3.3) * opts.length) % opts.length] : { none: true };
          if (c.plan.Q) { const Q = c.plan.Q, q = Q.pts; let i = 0; while (i < Q.cum.length - 2 && Q.cum[i + 1] < c.plan.s) i++; const tx = (q[2 * i + 2] - q[2 * i]) * c.plan.dir, tz = (q[2 * i + 3] - q[2 * i + 1]) * c.plan.dir, tl = Math.hypot(tx, tz) || 1; const cr = c.hx * tx / tl * 0 + (c.hx * tz - c.hz * tx) / tl; c.blk = cr < -0.35 ? -1 : cr > 0.35 ? 1 : 0; } }
        if (rem >= 32 && c.plan) { c.plan = null; c.blk = 0; } }
      // distancia al jugador y frenado
      const dxp = px - c.x, dzp = pz - c.z, dp = Math.hypot(dxp, dzp); let target = c.v0;
      if (dp < 9) { const ahead = dxp * c.hx + dzp * c.hz, lat = Math.abs(-dxp * c.hz + dzp * c.hx); if (ahead > 0 && lat < 2.4) target = Math.min(target, Math.max(0, (ahead - 4.2) * 1.2)); }
      if (myHeads && !window.__noSig) { let bd = 0; const cand = []; for (const h of myHeads) { const ddx = h.x - c.x, ddz = h.z - c.z; if (ddx * ddx + ddz * ddz > 400) continue; const dt2 = c.hx * h.fx + c.hz * h.fz; if (dt2 > -0.6) continue; const ahead = ddx * c.hx + ddz * c.hz, lat = Math.abs(-ddx * c.hz + ddz * c.hx); if (ahead < 1.2 || ahead > 17 || lat > 10) continue; cand.push([h, ahead, dt2]); if (dt2 < bd) bd = dt2; }
        for (const [h, ahead, dt2] of cand) { if (dt2 > bd + 0.12) continue; const st = stOf(sigClock.t, h.off, h.group); if (st === 0 || (st === 1 && ahead > 9)) target = Math.min(target, Math.max(0, ahead - 4.5) * 1.1); } }
      for (const o of moving) { if (o === c || o.gone || o.path !== P || o.dir !== c.dir) continue; const gap = (o.s - c.s) * c.dir - 4.9; if (gap > -2 && gap < 9) target = Math.min(target, Math.max(0, gap) * 1.2); }
      c.v += (target - c.v) * Math.min(1, dt * 3); c.s += c.dir * c.v * dt;
      if (c.s > P.len || c.s < 0) { const endI = c.s > P.len ? 1 : 0; c.s = endI ? P.len : 0; const opts = endOpts(P, endI);
        if (opts.length) { const ox0 = c.x, oz0 = c.z, h0 = c.ha; const o = c.plan && c.plan.Q ? c.plan : opts[Math.floor(hash01(c.s + c.x, c.z + opts.length) * opts.length) % opts.length]; c.plan = null; c.blk = 0; c.path = o.Q; c.s = o.s; c.dir = o.dir; c.v *= 0.55; locate(c); c.bx = ox0 - c.x; c.bz = oz0 - c.z; continue; }
        c.v = 0; c.wait += dt; if (dp > 90 || c.wait > 8) { c.s = c.dir > 0 ? 0 : P.len; c.wait = 0; c.v = c.v0 * .5; } }
      locate(c); if (c.bx) { const k = Math.exp(-dt * 2.2); c.bx *= k; c.bz *= k; if (Math.abs(c.bx) + Math.abs(c.bz) < 0.02) c.bx = c.bz = 0; c.x += c.bx; c.z += c.bz; }
      const th = Math.atan2(c.hx, c.hz) - Math.PI / 2; if (c.ha === undefined) c.ha = th; let dh = th - c.ha; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); c.ha += dh * Math.min(1, dt * 6); c.h = c.ha; setM(c);
      if (c.blk) { setBlink(c, bon); c.bon = true; bch = true; } else if (c.bon) { setBlink(c, false); c.bon = false; bch = true; } }
    if (bch) blinkIM.instanceMatrix.needsUpdate = true;
    for (const im of ims) im.instanceMatrix.needsUpdate = true; };
  return out;
}
