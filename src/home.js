// Departamento del usuario dentro de un edificio de verdad: hall con recepción, ascensor que funciona, escaleras, pasillos con
// departamentos con llave y puertas que se abren y se cierran. El edificio se elige entre los del mapa, y el interior mide lo que
// mide por fuera (mismos pisos, mismo frente). Todo es continuo: no hay teletransportes, se camina y se usa la puerta.
import * as THREE from 'three';
import { isCustom, inMall } from './ix/index.js';
import { Grupo, existe } from './models.js';
import { bldInfo } from './city.js';
const KEY = 'friveka.home.v3', FH = 3.4, EYE = 1.7, TH = 0.2, CD = 2.2, RAD = 0.3;
try { const sv = JSON.parse(localStorage.getItem(KEY)); if (sv && sv.cut) window.__homeCut = sv.cut; } catch (e) {}
const hash = s => { let h = 2166136261; for (const c of s) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967295; };
const ease = t => t * t * (3 - 2 * t), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
const angLerp = (a, b, t) => { let d = ((b - a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; return a + d * t; };

// ---------- texturas y materiales (todo procedural, chico) ----------
const canvasTex = (w, h, f, rep = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const noise = (g, w, h, n, a, c = '0,0,0') => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${c},${Math.random() * a})`; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 2, 1 + Math.random() * 2); } };
let MT = null;
function mats() { if (MT) return MT; const std = (o) => new THREE.MeshStandardMaterial(Object.assign({ roughness: 0.85, metalness: 0 }, o));
  const marble = canvasTex(256, 256, (g, w, h) => { for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { g.fillStyle = (x + y) % 2 ? '#d9d4c8' : '#efeae0'; g.fillRect(x * 128, y * 128, 128, 128); } g.strokeStyle = 'rgba(90,80,70,.5)'; g.lineWidth = 3; g.strokeRect(1, 1, w - 2, h - 2); g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 256); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke(); noise(g, w, h, 500, 0.08); });
  const carpet = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#6b2f36'; g.fillRect(0, 0, w, h); noise(g, w, h, 1800, 0.35, '255,230,220'); noise(g, w, h, 1200, 0.3); g.fillStyle = 'rgba(220,190,120,.55)'; g.fillRect(0, 0, w, 6); g.fillRect(0, h - 6, w, 6); });
  const wood = canvasTex(256, 256, (g, w, h) => { for (let i = 0; i < 8; i++) { const l = 150 + Math.floor(Math.random() * 30); g.fillStyle = `rgb(${l},${Math.floor(l * 0.72)},${Math.floor(l * 0.48)})`; g.fillRect(0, i * 32, w, 32); g.fillStyle = 'rgba(60,35,15,.55)'; g.fillRect(0, i * 32, w, 2); const o = Math.random() * 256; g.fillRect(o, i * 32, 2, 32); } noise(g, w, h, 900, 0.15); });
  const plaster = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#ece6d8'; g.fillRect(0, 0, w, h); noise(g, w, h, 160, 0.06); });
  const warm = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#d8c7a6'; g.fillRect(0, 0, w, h); noise(g, w, h, 160, 0.07); });
  const conc = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#b9b4a8'; g.fillRect(0, 0, w, h); noise(g, w, h, 300, 0.12); });
  const steel = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#9ea4aa'; g.fillRect(0, 0, w, h); for (let i = 0; i < 64; i += 2) { g.fillStyle = `rgba(255,255,255,${0.05 + Math.random() * 0.1})`; g.fillRect(i, 0, 1, h); } });
  MT = { marble: std({ map: marble, roughness: 0.35 }), carpet: std({ map: carpet, roughness: 1 }), wood: std({ map: wood, roughness: 0.6 }), plaster: std({ map: plaster }), warm: std({ map: warm }), conc: std({ map: conc }), ceil: std({ color: 0xf4f1ea, roughness: 1 }),
    stair: std({ color: 0xa8a49c, roughness: 0.85 }), steel: std({ map: steel, roughness: 0.4, metalness: 0.6 }), door: std({ color: 0x7a4a28, roughness: 0.6 }), frame: std({ color: 0x4a3020, roughness: 0.6 }), rail: std({ color: 0x2c2f33, roughness: 0.5, metalness: 0.4 }), brass: std({ color: 0xc9a24a, roughness: 0.35, metalness: 0.8 }),
    glass: new THREE.MeshStandardMaterial({ color: 0xa9d4ea, transparent: true, opacity: 0.22, roughness: 0.1, metalness: 0.1, depthWrite: false }), lamp: new THREE.MeshBasicMaterial({ color: 0xfff6dc }), dark: std({ color: 0x23262a, roughness: 0.7 }) };
  for (const m of Object.values(MT)) m.side = THREE.FrontSide; return MT; }
const labelTex = (txt, w, h, bg, fg, fs) => canvasTex(w, h, (g) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = `bold ${fs}px system-ui,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, h / 2 + 2); }, false);

// ---------- geometría fusionada por material ----------
class MB { constructor(mat) { this.mat = mat; this.P = []; this.N = []; this.U = []; this.I = []; }
  box(x0, x1, y0, y1, z0, z1, s = 2) { if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return; const F = [[1, 0, 0, [x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], [-1, 0, 0, [x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], [0, 1, 0, [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], [0, -1, 0, [x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], [0, 0, 1, [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], [0, 0, -1, [x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]]];
    for (const [nx, ny, nz, ...q] of F) { const b = this.P.length / 3; for (const p of q) { this.P.push(p[0], p[1], p[2]); this.N.push(nx, ny, nz); this.U.push(nx ? p[2] / s : p[0] / s, ny ? p[2] / s : p[1] / s); } this.I.push(b, b + 1, b + 2, b, b + 2, b + 3); } }
  mesh() { if (!this.P.length) return null; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.U, 2)); g.setIndex(this.I); const m = new THREE.Mesh(g, this.mat); m.frustumCulled = false; return m; } }
const rectSub = (r, holes) => { let out = [r]; for (const h of holes) { const n = []; for (const q of out) { if (h[1] <= q[0] || h[0] >= q[1] || h[3] <= q[2] || h[2] >= q[3]) { n.push(q); continue; } if (h[0] > q[0]) n.push([q[0], h[0], q[2], q[3]]); if (h[1] < q[1]) n.push([h[1], q[1], q[2], q[3]]); const a = Math.max(q[0], h[0]), b = Math.min(q[1], h[1]); if (h[2] > q[2]) n.push([a, b, q[2], h[2]]); if (h[3] < q[3]) n.push([a, b, h[3], q[3]]); } out = n; } return out; };

export function createHome(G) {
  const H = { home: null, inside: false, active: false, busy: false, door: null, back: null, built: false, fl: 0 };
  try { H.home = JSON.parse(localStorage.getItem(KEY)); } catch (e) { H.home = null; }
  const inPoly = (f, x, z) => { let c = false; const n = f.length / 2; for (let a = 0, b = n - 1; a < n; b = a++) { const x1 = f[2 * a], z1 = f[2 * a + 1], x2 = f[2 * b], z2 = f[2 * b + 1]; if ((z1 > z) !== (z2 > z) && x < (x2 - x1) * (z - z1) / (z2 - z1) + x1) c = !c; } return c; };

  // ---------- elección del edificio ----------
  function assign() {
    const t = G.tiles.get('0_0'); if (!t) return; const sx = 965 - t.i * G.T, sz = 380 - t.j * G.T; const all = [];
    for (const [id, h, type, flat] of t.data.b) { if (isCustom(id) || inMall(0, 0, flat) || type === 'house' || type === 'warehouse' || type === 'hangar' || type === 'train_station' || type === 'hospital') continue; const n = flat.length / 2; if (n < 3 || n > 16) continue;
      const info = bldInfo(id, h, type, flat); if (info.withShop || info.pisos < 3) continue; let cx = 0, cz = 0; for (let i = 0; i < n; i++) { cx += flat[2 * i]; cz += flat[2 * i + 1]; } cx /= n; cz /= n; const d0 = (cx - sx) ** 2 + (cz - sz) ** 2; if (d0 < 50 * 50 || d0 > 2500 * 2500) continue;
      let best = null;
      for (let i = 0; i < n; i++) { const j = (i + 1) % n, ax = flat[2 * i], az = flat[2 * i + 1], bx = flat[2 * j], bz = flat[2 * j + 1]; const L = Math.hypot(bx - ax, bz - az); if (L < 14) continue; const mx = (ax + bx) / 2, mz = (az + bz) / 2; let nx = (bz - az) / L, nz = -(bx - ax) / L;
        if (inPoly(flat, mx + nx * 0.6, mz + nz * 0.6)) { nx = -nx; nz = -nz; } if (inPoly(flat, mx + nx * 0.6, mz + nz * 0.6) || !inPoly(flat, mx - nx * 0.6, mz - nz * 0.6)) continue;
        const Ax = -nx, Az = -nz, Ux = Az, Uz = -Ax;
        for (let W = Math.min(20, 2 * Math.floor((L - 1.2) / 2)); W >= 12; W -= 2) { let ok = null; for (let D = 16; D >= 14; D--) { let good = true; for (let a = 0; a <= 5 && good; a++) for (let b = 0; b <= 5; b++) { const u = -W / 2 + 0.4 + (W - 0.8) * a / 5, v = 0.5 + (D - 1) * b / 5; if (!inPoly(flat, mx + Ux * u + Ax * v, mz + Uz * u + Az * v)) { good = false; break; } } if (good) { ok = D; break; } } if (ok) { if (!best || W * ok > best.W * best.D) best = { id, d: d0, mx, mz, nx, nz, W, D: ok, nf: clamp(info.pisos, 3, 9) }; break; } } }
      if (best) all.push(best); }
    all.sort((a, b) => a.d - b.d); if (!all.length) return; const b = all[Math.floor(Math.random() * Math.min(25, all.length))];
    const nA = b.W >= 19 ? 3 : 2, nUn = nA + 2, fl = 1 + Math.floor(Math.random() * (b.nf - 1)), ui = Math.floor(Math.random() * nUn);
    H.home = { id: b.id, ti: t.i, tj: t.j, ox: +(b.mx + t.i * G.T).toFixed(2), oz: +(b.mz + t.j * G.T).toFixed(2), nx: b.nx, nz: b.nz, W: b.W, D: b.D, nf: b.nf, fl, ui, cut: { id: b.id, dx: +b.mx.toFixed(2), dz: +b.mz.toFixed(2) }, label: `Depto ${fl}${'ABCDE'[ui]}` };
    try { localStorage.setItem(KEY, JSON.stringify(H.home)); } catch (e) {} window.__homeCut = H.home.cut; if (G.rebuildTile) G.rebuildTile('0_0'); G.toast(`Te asignaron el ${H.home.label}. Buscá el cartel verde en la vereda del edificio.`);
  }
  // ---------- marco local: u a lo ancho del frente, v hacia adentro, y hacia arriba ----------
  let th = 0, cs = 1, sn = 0, O = [0, 0]; const L = { W: 16, D: 16, hw: 8, Fd: 6.9, vb: 9.1, nA: 2, nf: 4, units: [] };
  function frame() { const h = H.home; th = Math.atan2(-h.nx, -h.nz); cs = Math.cos(th); sn = Math.sin(th); O = [h.ox, h.oz]; }
  const toW = (u, v) => [O[0] + u * cs + v * sn, O[1] - u * sn + v * cs];
  const toL = (x, z) => { const dx = x - O[0], dz = z - O[1]; return [dx * cs - dz * sn, dx * sn + dz * cs]; };
  function plan() { const h = H.home; L.W = h.W; L.D = h.D; L.hw = h.W / 2; L.nf = h.nf; L.Fd = Math.round((L.D - CD) / 2 * 2) / 2; L.vb = L.Fd + CD; L.nA = h.W >= 19 ? 3 : 2; L.units = []; const wA = L.W / L.nA;
    for (let k = 0; k < L.nA; k++) L.units.push({ k, front: true, u0: -L.hw + k * wA, u1: -L.hw + (k + 1) * wA, v0: 0.2, v1: L.Fd - TH / 2 }); L.units.push({ k: L.nA, front: false, u0: -L.hw, u1: -2.5, v0: L.vb + TH / 2, v1: L.D - 0.2 }); L.units.push({ k: L.nA + 1, front: false, u0: 2.5, u1: L.hw, v0: L.vb + TH / 2, v1: L.D - 0.2 });
    for (const q of L.units) { q.uc = (q.u0 + q.u1) / 2; q.wallV = q.front ? L.Fd : L.vb; q.side = q.front ? -1 : 1; q.name = 'ABCDE'[q.k]; } }
  const EC = () => [-1.35, L.vb + 1.2]; // centro de la cabina
  // ---------- colisiones (cajas en el marco local) ----------
  let AB = []; const doors = []; const EL = { y: 0, cur: 0, target: 0, state: 'idle', open: 0, idleT: 0, v: 0, from: 0 }; let ELdoors = [], cabin = null, panelEl = null, entr = null;
  let abF = 0; const abox = (x0, x1, z0, z1, f = 'a') => { if (abF >= 2 || (abF === 1 && f !== 'u')) return; AB.push({ x0, x1, z0, z1, f }); };
  function floorOf(y) { return clamp(Math.round((y - EYE) / FH), 0, L.nf - 1); }
  // ---------- armado ----------
  const FG = []; let R = null, mg = null, lamp = null;
  const inShaft = (u, v) => u > -2.5 && u < -0.2 && v > L.vb && v < L.vb + 2.4;
  const inStairs = (u, v) => u > 0 && u < 2.3 && v > L.vb + 0.1 && v < L.vb + 3.92;
  function build() { if (H.built || !H.home) return; H.built = true; frame(); plan(); const M = mats(); R = new THREE.Group(); R.position.set(O[0], 0, O[1]); R.rotation.y = th; G.scene.add(R);
    if (!H.mg && existe('cama')) H.mg = mg = new Grupo({ env: 1, max: 60, cap: 24 }); for (let f = 0; f < L.nf; f++) FG.push(buildFloor(f, M)); abF = 0; buildElevator(M); R.add(new THREE.HemisphereLight(0xffffff, 0x8a7a66, 0.55)); lamp = new THREE.PointLight(0xfff0d8, 22, 14, 1.4); R.add(lamp); furnish(); marker(); showFloors(); }
  function slab(mb, y, rect, holes) { const t = y < 0.01 ? y + 0.06 : y; for (const r of rectSub(rect, holes)) mb.box(r[0], r[1], y - 0.02, t, r[2], r[3], 2); }
  function buildFloor(f, M) { abF = f; const g = new THREE.Group(), y0 = f * FH, y1 = y0 + FH, hw = L.hw, mb = {}; const B = k => mb[k] || (mb[k] = new MB(M[k])); const ground = f === 0;
    // losas: cara de arriba con el material de cada zona, cuerpo blanco abajo (cielorraso del piso de abajo)
    const holes = ground ? [] : [[0, 2.3, L.vb + 0.1, L.vb + 3.92], [-2.5, -0.2, L.vb, L.vb + 2.4]]; const body = rectSub([-hw, hw, 0, L.D], holes); for (const r of body) B('ceil').box(r[0], r[1], y0 - 0.3, y0 - 0.02, r[2], r[3], 2);
    if (ground) { slab(B('marble'), y0, [-hw, hw, 0, L.vb], []); slab(B('wood'), y0, [-hw, -2.5, L.vb, L.D], []); slab(B('wood'), y0, [2.5, hw, L.vb, L.D], []); slab(B('conc'), y0, [-2.5, 2.5, L.vb, L.D], []); }
    else { slab(B('wood'), y0, [-hw, hw, 0, L.Fd], []); slab(B('carpet'), y0, [-hw, hw, L.Fd, L.vb], []); slab(B('wood'), y0, [-hw, -2.5, L.vb, L.D], []); slab(B('wood'), y0, [2.5, hw, L.vb, L.D], []); slab(B('conc'), y0, [-2.5, 2.5, L.vb, L.D], holes); }
    if (f === L.nf - 1) B('ceil').box(-hw, hw, y1 - 0.0, y1 + 0.3, 0, L.D, 2);
    // paredes (y relativo al piso f)
    const wallX = (mat, v, a, b, holesH, tag = 'a', col = true, th_ = TH) => { const hs = holesH.slice().sort((p, q) => p.c - q.c); let x = a; const seg = (p, q) => { if (q - p < 1e-3) return; B(mat).box(p, q, y0, y1, v - th_ / 2, v + th_ / 2, 2); if (col) abox(p, q, v - th_ / 2, v + th_ / 2, tag); };
      for (const h of hs) { seg(x, h.c - h.w / 2); const lo = h.sill || 0, hi = lo + h.h; if (lo > 0) { B(mat).box(h.c - h.w / 2, h.c + h.w / 2, y0, y0 + lo, v - th_ / 2, v + th_ / 2, 2); if (h.solid) abox(h.c - h.w / 2, h.c + h.w / 2, v - th_ / 2, v + th_ / 2, tag); } B(mat).box(h.c - h.w / 2, h.c + h.w / 2, y0 + hi, y1, v - th_ / 2, v + th_ / 2, 2); if (h.solid && lo <= 0) abox(h.c - h.w / 2, h.c + h.w / 2, v - th_ / 2, v + th_ / 2, tag); x = h.c + h.w / 2; } seg(x, b); };
    const wallZ = (mat, u, a, b, tag = 'a', th_ = TH) => { B(mat).box(u - th_ / 2, u + th_ / 2, y0, y1, a, b, 2); abox(u - th_ / 2, u + th_ / 2, a, b, tag); };
    const first = f === 0, tag = first ? 'g' : 'u';
    // frente con ventanas (y entrada en planta baja), laterales y fondo
    const wins = []; const nw = Math.max(3, Math.floor((L.W - 1) / 3.2)); for (let k = 0; k < nw; k++) { const c = -hw + (k + 0.5) * L.W / nw; if (first && Math.abs(c) < 2.2) continue; wins.push({ c, w: 1.5, h: 1.3, sill: 0.9, solid: true }); }
    const fh = wins.slice(); if (first) fh.push({ c: 0, w: 2.2, h: 2.6, sill: 0 });
    wallX('warm', TH / 2, -hw, hw, fh, tag); wallZ('plaster', -hw, 0, L.D); wallZ('plaster', hw, 0, L.D); wallX('plaster', L.D, -hw, hw, [], 'a');
    for (const w of wins) { const wy = y0 + w.sill; mb.glass = mb.glass || new MB(M.glass); mb.glass.box(w.c - w.w / 2 + 0.03, w.c + w.w / 2 - 0.03, wy + 0.03, wy + w.h - 0.03, TH / 2 - 0.01, TH / 2 + 0.01, 2); const fr = B('frame'), t = 0.05, z0 = TH / 2 - 0.05, z1 = TH / 2 + 0.05; fr.box(w.c - w.w / 2, w.c + w.w / 2, wy, wy + t, z0, z1); fr.box(w.c - w.w / 2, w.c + w.w / 2, wy + w.h - t, wy + w.h, z0, z1); fr.box(w.c - w.w / 2, w.c - w.w / 2 + t, wy, wy + w.h, z0, z1); fr.box(w.c + w.w / 2 - t, w.c + w.w / 2, wy, wy + w.h, z0, z1); fr.box(w.c - t / 2, w.c + t / 2, wy, wy + w.h, z0, z1); B('plaster').box(w.c - w.w / 2 - 0.1, w.c + w.w / 2 + 0.1, wy - 0.05, wy, 0, TH + 0.1); }
    // núcleo: ascensor y escaleras (iguales en todos los pisos)
    const vb = L.vb; wallZ('conc', -2.5, vb, vb + 4.1); wallZ('conc', -0.1, vb, vb + 4.1); wallZ('conc', 2.5, vb, vb + 4.1); wallX('conc', vb + 2.4, -2.5, -0.2, []); wallX('conc', vb + 4.1, -0.2, 2.5, []);
    B('rail').box(1.1, 1.2, y0, y0 + 2.7, vb + 0.1, vb + 2.62); abox(1.1, 1.2, vb + 0.1, vb + 2.62, 'a'); if (!first) { B('rail').box(0, 2.3, y0, y0 + 1.0, vb + 3.9, vb + 3.95); }
    // fila de atrás: tabiques entre el núcleo y los departamentos del fondo
    wallZ('plaster', 2.5, vb + 4.1, L.D); wallZ('plaster', -2.5, vb + 4.1, L.D);
    // pasillo
    const dh = q => ({ c: q.uc, w: 1.1, h: 2.15, sill: 0 });
    if (first) { // hall: sin pared adelante; solo los departamentos del fondo
      wallX('warm', vb, -hw, 0, [dh(L.units[L.nA]), { c: -1.35, w: 1.1, h: 2.2, sill: 0 }], tag); wallX('warm', vb, 2.3, hw, [dh(L.units[L.nA + 1])], tag);
    } else { wallX('warm', L.Fd, -hw, hw, L.units.filter(q => q.front).map(dh), tag); wallX('warm', vb, -hw, 0, [dh(L.units[L.nA]), { c: -1.35, w: 1.1, h: 2.2, sill: 0 }], tag); wallX('warm', vb, 2.3, hw, [dh(L.units[L.nA + 1])], tag);
      for (let k = 1; k < L.nA; k++) wallZ('plaster', -hw + k * L.W / L.nA, 0, L.Fd, 'u'); }
    // marcos de puerta y cartelitos
    for (const q of L.units) { if (first && q.front) continue; const fr = B('frame'), w = 1.1, y = y0, vv = q.wallV, a = vv - 0.14, b = vv + 0.14; fr.box(q.uc - w / 2 - 0.06, q.uc - w / 2, y, y + 2.2, a, b); fr.box(q.uc + w / 2, q.uc + w / 2 + 0.06, y, y + 2.2, a, b); fr.box(q.uc - w / 2 - 0.06, q.uc + w / 2 + 0.06, y + 2.15, y + 2.22, a, b);
      const unitName = (first ? 'PB' : f) + q.name; const pl = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.2), new THREE.MeshBasicMaterial({ map: labelTex(unitName, 128, 76, '#1d3b5c', '#fff', 46) })); const cu = q.uc + 0.85, cv = vv + (q.front ? 0.12 : -0.12); pl.position.set(cu, y0 + 1.55, cv); pl.rotation.y = q.front ? 0 : Math.PI; g.add(pl); q.plate = pl;
      const d = makeDoor(M, g, y0, f, q); doors.push(d); }
    // luces del techo y señal de piso
    const lm = B('lamp'); for (let k = 0; k < 3; k++) lm.box(-hw + (k + 0.5) * L.W / 3 - 0.4, -hw + (k + 0.5) * L.W / 3 + 0.4, y1 - 0.06, y1, (first ? L.vb / 2 : L.Fd + CD / 2) - 0.12, (first ? L.vb / 2 : L.Fd + CD / 2) + 0.12);
    const sg = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshBasicMaterial({ map: labelTex(first ? 'PB' : String(f), 128, 128, '#0f2a4a', '#ffd34d', 70) })); sg.position.set(-0.45, y0 + 2.5, vb - 0.12); sg.rotation.y = Math.PI; g.add(sg);
    const cb = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.22, 0.05), new THREE.MeshStandardMaterial({ color: 0xd8dde0, metalness: 0.5, roughness: 0.4, emissive: 0x201000 })); cb.position.set(-0.55, y0 + 1.2, vb - 0.1); g.add(cb);
    if (f < L.nf - 1) { const s0 = vb + 0.1, sc = B('stair'), dz = 2.52 / 10; for (let i = 0; i < 10; i++) { const a = s0 + i * dz, b2 = a + dz; sc.box(0.02, 1.1, y0, y0 + (i + 0.5) * 0.17, a, b2, 1); sc.box(1.2, 2.28, y0 + 1.7 - 0.2, y0 + FH - (i + 0.5) * 0.17, a, b2, 1); }
      sc.box(0.02, 2.28, y0 + 1.5, y0 + 1.7, s0 + 2.52, s0 + 3.82, 1); }
    for (const k in mb) { const m = mb[k].mesh(); if (m) g.add(m); }
    if (first) lobby(g, M, y0); // recepción y buzones
    // puertas del ascensor (por piso)
    const lv = []; for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.55, 2.15, 0.05), M.steel); m.position.set(-1.35 + s * 0.275, y0 + 1.075, vb); m.userData.x0 = -1.35 + s * 0.275; m.userData.s = s; g.add(m); lv.push(m); } ELdoors[f] = lv; abox(-1.9, -0.8, vb - 0.1, vb + 0.1, 'e');
    g.userData.f = f; R.add(g); return g; }
  function makeDoor(M, g, y0, f, q) { const pivot = new THREE.Object3D(), hs = 1, dirU = -hs, hu = q.uc + 0.5 * hs; pivot.position.set(hu, y0, q.wallV); const leaf = new THREE.Mesh(new THREE.BoxGeometry(0.97, 2.1, 0.05), M.door); leaf.position.set(0.485, 1.05, 0); g.add(pivot); pivot.add(leaf);
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), M.brass); knob.position.set(0.85, 1.0, -q.side * 0.05); const k2 = knob.clone(); k2.position.z = q.side * 0.05; pivot.add(knob, k2);
    const mine = H.home && f === H.home.fl && q.k === H.home.ui; const base = dirU > 0 ? 0 : Math.PI, d = { pivot, base, delta: -dirU * q.side * Math.PI / 2 * 1.1, q, f, mine, o: 0, t: 0, a: { x0: q.uc - 0.55, x1: q.uc + 0.55, z0: q.wallV - 0.06, z1: q.wallV + 0.06 }, kind: 'apto' }; pivot.rotation.y = base; return d; }
  function lobby(g, M, y0) { const hw = L.hw, mk = (id, u, v, ry, y = 0) => { if (mg && existe(id)) { const w = toW(u, v); mg.add(id, w[0], y0 + y, w[1], ry + th); } }; const rec = new THREE.Group(); // recepción: mostrador de madera con tapa y detrás un tablero con las llaves
    const mb = new MB(M.wood), mc = new MB(M.frame), tp = new MB(M.dark); const ru = -hw + 2.2, rv = 3.0; mb.box(ru - 1.8, ru + 1.8, 0, 1.05, rv - 0.4, rv + 0.4); mc.box(ru - 1.9, ru + 1.9, 1.05, 1.1, rv - 0.5, rv + 0.5); tp.box(ru - 1.7, ru + 1.7, 0, 0.04, rv - 0.4, rv - 0.35); abox(ru - 1.9, ru + 1.9, rv - 0.5, rv + 0.5, 'g'); for (const m of [mb, mc]) { const me = m.mesh(); if (me) rec.add(me); }
    const board = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.1), new THREE.MeshBasicMaterial({ map: canvasTex(256, 112, (c) => { c.fillStyle = '#3b2a1a'; c.fillRect(0, 0, 256, 112); c.fillStyle = '#c9a24a'; for (let i = 0; i < 10; i++) for (let j = 0; j < 3; j++) { c.fillRect(14 + i * 24, 14 + j * 30, 5, 14); c.fillRect(12 + i * 24, 30 + j * 30, 9, 5); } c.fillStyle = '#e8e0cf'; c.font = 'bold 15px system-ui'; c.textAlign = 'center'; c.fillText('RECEPCION', 128, 106); }, false) })); board.position.set(-hw + 0.12, y0 + 1.9, rv); board.rotation.y = Math.PI / 2; board.scale.set(1.2, 0.5, 1); rec.add(board); g.add(rec);
    mk('banco_espera', hw - 2.0, 1.2, 0); mk('banco_espera', -hw + 2.2, 1.2, 0); mk('maceta', hw - 0.7, 0.9, 0); mk('maceta', -hw + 0.7, 0.9, 0); mk('buzones', hw - 0.12, 4.4, -Math.PI / 2, 1.2); mk('buzones', hw - 0.12, 5.4, -Math.PI / 2, 1.2); mk('maceta', 3.4, L.vb - 0.7, 0);
    const bd = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.8), new THREE.MeshBasicMaterial({ map: canvasTex(256, 170, (c) => { c.fillStyle = '#12304f'; c.fillRect(0, 0, 256, 170); c.fillStyle = '#fff'; c.font = 'bold 20px system-ui'; c.textAlign = 'left'; c.fillText('DIRECTORIO', 14, 28); c.font = '15px system-ui'; for (let i = 0; i < Math.min(6, L.nf - 1); i++) c.fillText(`Piso ${i + 1}: ${L.units.map(q => (i + 1) + q.name).join('  ')}`, 14, 56 + i * 20); }, false) })); bd.position.set(-hw + 0.12, y0 + 1.6, 6.6); bd.rotation.y = Math.PI / 2; g.add(bd); }
  function furnish() { if (!existe('cama')) return; const h = H.home, q = L.units[h.ui], y0 = h.fl * FH; const w = q.u1 - q.u0, d = Math.abs(q.v1 - q.v0), front = q.front; mg = H.mg;
    const put = (id, a, b, fa, fb, y = 0) => { const u = q.u0 + a, v = front ? q.v1 - b : q.v0 + b, fu = fa, fv = front ? -fb : fb, w2 = toW(u, v); mg.add(id, w2[0], y0 + y, w2[1], Math.atan2(fu, fv) + th); };
    put('cama', 1.0, d - 1.15, 0, -1); put('mesa_luz', 1.95, d - 0.35, 0, -1); put('placard', w - 1.2, d - 0.35, 0, -1); put('sofa', w / 2 + 0.2, d - 3.0, 0, 1); put('mesa_ratona', w / 2 + 0.2, d - 2.0, 0, 1); put('mueble_tv', w / 2 + 0.2, d - 0.3, 0, -1);
    let fa, fb; if (w >= 7) { put('mesada_cocina', w - 1.0, 0.4, 0, 1); put('heladera_hogar', w - 2.1, 0.45, 0, 1); fa = w - 2.1; fb = 1.3; } else { put('mesada_cocina', 1.0, 0.4, 0, 1); put('heladera_hogar', 0.45, 1.35, 1, 0); fa = 1.5; fb = 1.5; } put('lampara_techo', w / 2, d / 2, 0, 1, FH - 0.7); H.unit = { a: (a, b) => [q.u0 + a, front ? q.v1 - b : q.v0 + b], d, w, front, y0 };
    H.fridgeL = H.unit.a(fa, fb); const [bu, bv] = H.unit.a(1.0, d - 1.15); H.bedL = [bu, bv]; H.bedHead = [0, front ? -1 : 1]; }
  function buildElevator(M) { const y0 = 0, vb = L.vb, [cu, cv] = EC(); cabin = new THREE.Group(); cabin.position.set(cu, 0, cv); const mb = new MB(M.steel), mf = new MB(M.dark), ml = new MB(M.lamp), wd = new MB(M.wood); const W2 = 0.95, D2 = 1.0;
    mb.box(-W2, -W2 + 0.05, 0.05, 2.3, -D2, D2); mb.box(W2 - 0.05, W2, 0.05, 2.3, -D2, D2); mb.box(-W2, W2, 0.05, 2.3, D2 - 0.05, D2); mb.box(-W2, -0.55, 0.05, 2.3, -D2, -D2 + 0.05); mb.box(0.55, W2, 0.05, 2.3, -D2, -D2 + 0.05); mb.box(-W2, W2, 0.0, 0.05, -D2, D2); mf.box(-W2, W2, 0.05, 0.06, -D2, D2); ml.box(-0.4, 0.4, 2.26, 2.3, -0.4, 0.4); mb.box(-W2, W2, 2.3, 2.34, -D2, D2); wd.box(-W2 + 0.05, W2 - 0.05, 0.85, 0.92, D2 - 0.09, D2 - 0.05);
    for (const m of [mb, mf, ml, wd]) { const me = m.mesh(); if (me) cabin.add(me); }
    const mir = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.9), new THREE.MeshStandardMaterial({ color: 0xd9eef6, metalness: 1, roughness: 0.08 })); mir.position.set(0, 1.45, D2 - 0.055); mir.rotation.y = Math.PI; cabin.add(mir);
    cabin.userData.disp = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.16), new THREE.MeshBasicMaterial({ map: labelTex('PB', 96, 52, '#101418', '#ff7a1a', 36) })); cabin.userData.disp.position.set(0, 2.1, -D2 + 0.06); cabin.add(cabin.userData.disp);
    // puertas de la cabina
    const cd = []; for (const s of [-1, 1]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.55, 2.15, 0.05), M.steel); m.position.set(s * 0.275, 1.1, -D2 - 0.05 + 0.0); m.userData.s = s; cabin.add(m); cd.push(m); } cabin.userData.doors = cd; cabin.userData.matD = new THREE.MeshBasicMaterial({ map: null });
    cabin.rotation.y = 0; R.add(cabin); EL.y = 0; }
  function setDisp(txt) { const m = cabin.userData.disp.material; m.map = labelTex(txt, 96, 52, '#101418', '#ff7a1a', 36); m.needsUpdate = true; }
  function marker() { if (H.door) return; const g = new THREE.Group(); const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: labelTex(H.home.label, 256, 64, '#1f7a3a', '#fff', 36), depthWrite: false })); sp.scale.set(3, 0.75, 1); sp.position.y = 3.6; g.add(sp);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 30, 8), new THREE.MeshBasicMaterial({ color: 0x38d96b, transparent: true, opacity: 0.4 })); beam.position.y = 15; g.add(beam); const w = toW(0, -1.6); g.position.set(w[0], 0, w[1]); G.scene.add(g); H.door = g;
    // puerta de entrada: dos hojas de vidrio con marco, se abren hacia adentro
    const M = mats(); entr = { o: 0, t: 0, leaves: [] }; const e = new THREE.Group(); e.position.y = 0; R.add(e);
    for (const s of [-1, 1]) { const pv = new THREE.Object3D(); pv.position.set(s * 1.05, 0, 0.12); const lf = new THREE.Group(), fm = new THREE.MeshStandardMaterial({ color: 0x2b2f33, metalness: 0.6, roughness: 0.4 }); const gl = new THREE.Mesh(new THREE.BoxGeometry(0.98, 2.4, 0.02), M.glass); gl.position.set(-s * 0.5, 1.25, 0); lf.add(gl); for (const [x, y, ww, hh] of [[-s * 0.5, 0.03, 1, 0.07], [-s * 0.5, 2.43, 1, 0.07], [-s * 0.03, 1.25, 0.06, 2.5], [-s * 0.97, 1.25, 0.06, 2.5]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(ww, hh, 0.06), fm); b.position.set(x, y, 0); lf.add(b); } const hd = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.5, 0.05), M.brass); hd.position.set(-s * 0.85, 1.1, 0); lf.add(hd); pv.add(lf); e.add(pv); entr.leaves.push({ pv, s }); }
    const jm = new MB(M.frame); jm.box(-1.2, -1.1, 0, 2.7, 0, 0.3); jm.box(1.1, 1.2, 0, 2.7, 0, 0.3); jm.box(-1.2, 1.2, 2.6, 2.7, 0, 0.3); const me = jm.mesh(); if (me) e.add(me); abox(-1.1, 1.1, 0.0, 0.25, 'ent'); }
  let shown = -9; function showFloors() { const f = H.fl; shown = f; FG.forEach((g, i) => { g.visible = (H.inside || i === 0) && (Math.abs(i - f) <= 1 || (EL.state === 'moving' && Math.abs(i - EL.y / FH) < 1.6)); }); }

  // ---------- movimiento y suelo ----------
  const doorOpen = d => d.o > 0.55;
  function blockedAt(u, v, f) { for (const b of AB) { if (b.f === 'g' && f !== 0) continue; if (b.f === 'u' && f === 0) continue; if (b.f === 'e') { if (EL.state === 'idle' && EL.open > 0.7 && EL.cur === f) continue; } if (b.f === 'ent') { if (entr && entr.o > 0.55) continue; }
      if (u > b.x0 - RAD && u < b.x1 + RAD && v > b.z0 - RAD && v < b.z1 + RAD) return true; }
    for (const d of doors) if (d.f === f && !doorOpen(d) && u > d.a.x0 - RAD && u < d.a.x1 + RAD && v > d.a.z0 - RAD && v < d.a.z1 + RAD) return true; return false; }
  // fuera del edificio (con la puerta abierta) solo vale no atravesar la pared del frente: sin cajas, entra por el hueco
  H.walk = (mx, mz) => { const p = G.player; if (!H.built) return; let [u, v] = toL(p.x, p.z); const mu = mx * cs - mz * sn, mv = mx * sn + mz * cs, f = H.fl;
    const n = Math.max(1, Math.ceil(Math.hypot(mu, mv) / 0.15)), su = mu / n, sv = mv / n; for (let k = 0; k < n; k++) { if (!blockedAt(u + su, v, f)) u += su; if (!blockedAt(u, v + sv, f)) v += sv; } const w = toW(u, v); p.x = w[0]; p.z = w[1]; };
  const stairY = (u, v, g) => { const b = g * FH, s0 = L.vb + 0.1; if (u > 0 && u < 1.1 && v > s0 && v < s0 + 2.52) return b + (v - s0) / 2.52 * 1.7; if (u > 1.2 && u < 2.3 && v > s0 && v < s0 + 2.52) return b + FH - (v - s0) / 2.52 * 1.7; if (u > 0 && u < 2.3 && v >= s0 + 2.52 && v < s0 + 3.82) return b + 1.7; return null; };
  function groundAt(u, v, feet) { let best = -1e9; const take = y => { if (y <= feet + 0.5 && y > best) best = y; };
    if (v >= -0.3 && v <= L.D && Math.abs(u) <= L.hw) { for (let k = 0; k < L.nf; k++) { if (k > 0 && (inStairs(u, v) || inShaft(u, v) || (u > 0 && u < 2.3 && v >= L.vb + 0.1 && v < L.vb + 3.92))) continue; take(k * FH); } for (let g = 0; g < L.nf - 1; g++) { const y = stairY(u, v, g); if (y !== null) take(y); } }
    else take(0);
    if (u > -2.4 && u < -0.3 && v > L.vb - 0.02 && v < L.vb + 2.3) take(EL.y); return best < -1e8 ? feet : best; }
  H.eyeY = (dt) => { const p = G.player; if (H.busy) return p.y; const [u, v] = toL(p.x, p.z); const feet = p.y - EYE, g = groundAt(u, v, feet + 0.05); const rid = u > -2.4 && u < -0.3 && v > L.vb - 0.02 && v < L.vb + 2.3 && Math.abs(EL.y - feet) < 0.6; let target = g + EYE; if (p.crouch) target -= 0.7; const k = rid ? 1 : Math.min(1, dt * 14); p.y = lerp(p.y, target, k); H.fl = floorOf(rid ? EL.y + EYE : p.y); return p.y; };

  // ---------- interacciones ----------
  const near = (u, v, a, b, r) => Math.hypot(u - a, v - b) < r;
  function nearestDoor(u, v) { let best = null, bd = 1.9; for (const d of doors) { if (d.f !== H.fl) continue; const dd = Math.hypot(u - d.q.uc, v - d.q.wallV); if (dd < bd) { bd = dd; best = d; } } return best; }
  H.prompt = () => { if (!H.home || !H.built || H.busy) return ''; const p = G.player, [u, v] = toL(p.x, p.z); const out = v < 0 && Math.abs(u) < 3.2 && v > -3.2; if (out || (Math.abs(u) < 3 && v >= 0 && v < 3)) { if (entr && entr.o < 0.5) return 'E · abrir la puerta del edificio'; if (entr && entr.o >= 0.5) return 'E · cerrar la puerta del edificio'; }
    if (!H.inside) return ''; const f = H.fl;
    if (H.unit && f === H.home.fl) { if (near(u, v, H.bedL[0], H.bedL[1], 2.0)) return 'E · acostarte a dormir'; if (near(u, v, H.fridgeL[0], H.fridgeL[1], 1.7)) return 'E · abrir la heladera'; }
    const d = nearestDoor(u, v); if (d) { if (doorOpen(d)) return 'E · cerrar la puerta'; if (d.mine) return 'E · abrir con tu llave'; return 'E · golpear la puerta (' + (f ? f : 'PB') + d.q.name + ')'; }
    // ascensor
    const [cu, cv] = EC(); if (EL.state === 'idle' && EL.open > 0.5 && EL.cur === f && Math.abs(u - cu) < 0.9 && Math.abs(v - cv) < 1.0) return 'E · elegir el piso';
    if (Math.abs(u + 1.35) < 1.6 && v > L.vb - 2.2 && v < L.vb + 0.2) return EL.cur === f && EL.open > 0.5 ? '' : 'E · llamar al ascensor'; return ''; };
  H.interact = () => { if (!H.home || !H.built) return false; if (H.busy) return true; const p = G.player, [u, v] = toL(p.x, p.z); const pr = H.prompt(); if (!pr) return false;
    if (/del edificio/.test(pr)) { entr.t = entr.t > 0.5 ? 0 : 1; return true; } if (/acostarte/.test(pr)) { sleep(); return true; } if (/heladera/.test(pr)) { G.heladera(); return true; }
    if (/tu llave/.test(pr)) { const d = nearestDoor(u, v); d.t = 1; G.toast('Abriste con tu llave.'); return true; } if (/cerrar la puerta/.test(pr)) { const d = nearestDoor(u, v); d.t = 0; return true; } if (/golpear/.test(pr)) { G.toast('Nadie atiende. No es tu departamento.'); return true; }
    if (/llamar/.test(pr)) { call(H.fl); return true; } if (/elegir/.test(pr)) { panel(); return true; } return false; };
  // ---------- ascensor ----------
  function call(f) { if (EL.state === 'idle') { if (EL.cur === f) { EL.open = Math.max(EL.open, 0.01); EL.idleT = 0; EL.openWant = 1; return; } EL.target = f; EL.state = 'closing'; EL.from = EL.cur; } else EL.next = f; }
  function panel() { if (!panelEl) { panelEl = document.createElement('div'); panelEl.style.cssText = 'position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);background:rgba(16,20,26,.94);border:1px solid #3a4452;border-radius:14px;padding:14px;z-index:9000;display:none;font-family:system-ui,sans-serif;color:#fff;min-width:200px'; document.body.appendChild(panelEl); }
    const n = L.nf; let h = '<div style="text-align:center;font-weight:700;margin-bottom:8px;letter-spacing:.06em">ASCENSOR</div><div style="display:grid;grid-template-columns:repeat(3,56px);gap:8px;justify-content:center">'; for (let k = n - 1; k >= 0; k--) h += `<button data-p="${k}" style="height:48px;border-radius:10px;border:1px solid #55606e;background:${k === EL.cur ? '#c98512' : '#222a33'};color:#fff;font-size:18px;font-weight:700">${k ? k : 'PB'}</button>`; h += '</div><div style="text-align:center;margin-top:10px"><button data-x="1" style="padding:8px 18px;border-radius:10px;border:1px solid #55606e;background:#2a323c;color:#fff">Cerrar</button></div>';
    panelEl.innerHTML = h; panelEl.style.display = 'block'; try { document.exitPointerLock?.(); } catch (e) {} panelEl.querySelectorAll('button').forEach(b => b.onclick = () => { panelEl.style.display = 'none'; if (b.dataset.p !== undefined) { const k = +b.dataset.p; if (k !== EL.cur) { EL.target = k; EL.state = 'closing'; EL.from = EL.cur; } } }); }
  const zoneBusy = () => { const p = G.player, [u, v] = toL(p.x, p.z); return u > -1.95 && u < -0.75 && v > L.vb - 0.7 && v < L.vb + 0.4 && Math.abs(p.y - EYE - EL.cur * FH) < 0.6; };
  function updEl(dt) { const e = EL; cabin.position.y = e.y; const dsp = cabin.userData.doors;
    if (e.state === 'idle') { if (e.openWant === 1) { e.open = Math.min(1, e.open + dt * 1.1); e.idleT = 0; if (e.open >= 1) e.openWant = 0; } else if (e.open > 0) { e.idleT += dt; const p = G.player, [u, v] = toL(p.x, p.z), inside = Math.abs(u + 1.35) < 1.2 && v > L.vb - 1.0 && v < L.vb + 2.3; if (e.idleT > 9 && !inside && !zoneBusy()) e.open = Math.max(0, e.open - dt); } }
    else if (e.state === 'closing') { if (e.open > 0) { if (!zoneBusy()) e.open = Math.max(0, e.open - dt * 1.1); } if (e.open <= 0) { e.state = 'moving'; e.v = 0; e.trav = 0; e.dist0 = Math.abs(e.target * FH - e.y); } }
    else if (e.state === 'moving') { const ty = e.target * FH, dist = ty - e.y, ad = Math.abs(dist); const sp = Math.min(2.8, 0.5 + ad * 1.3, 0.5 + e.trav * 1.6); const st = Math.min(ad, sp * dt); e.y += Math.sign(dist) * st; e.trav += st; setDisp(String(Math.round(e.y / FH) || 'PB')); if (ad < 0.005) { e.y = ty; e.cur = e.target; e.state = 'opening'; setDisp(e.cur ? String(e.cur) : 'PB'); try { beep(); } catch (er) {} } }
    else if (e.state === 'opening') { e.open = Math.min(1, e.open + dt * 1.0); if (e.open >= 1) { e.state = 'idle'; e.idleT = 0; if (e.next !== undefined) { const nx = e.next; e.next = undefined; if (nx !== e.cur) setTimeout(() => call(nx), 600); } } }
    const f0 = e.state === 'moving' ? -1 : e.cur; for (let f = 0; f < L.nf; f++) for (const m of ELdoors[f]) m.position.x = m.userData.x0 + m.userData.s * (f === f0 ? e.open * 0.52 : 0);
    for (const m of dsp) m.position.x = m.userData.s * (0.275 + (e.state === 'moving' ? 0 : e.open * 0.52)); if (e.state === 'moving') showFloors(); }
  let actx = null; function beep() { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; actx = actx || new A(); const o = actx.createOscillator(), g = actx.createGain(); o.frequency.value = 880; g.gain.value = 0.06; o.connect(g); g.connect(actx.destination); o.start(); g.gain.exponentialRampToValueAtTime(0.0001, actx.currentTime + 0.5); o.stop(actx.currentTime + 0.5); }

  // ---------- dormir de verdad: acostarse, taparse, cerrar los ojos de a poco y despertar en la cama ----------
  let S = null, lidT = null, lidB = null;
  function lids() { if (lidT) return; const mk = top => { const d = document.createElement('div'); d.style.cssText = `position:fixed;left:0;right:0;${top ? 'top' : 'bottom'}:0;height:0;background:linear-gradient(${top ? '180deg' : '0deg'},#000 78%,rgba(0,0,0,0));z-index:7000;pointer-events:none`; document.body.appendChild(d); return d; }; lidT = mk(true); lidB = mk(false); }
  let sheetEl = null; const setSheet = k => { if (!sheetEl) { sheetEl = document.createElement('div'); sheetEl.style.cssText = 'position:fixed;left:-6%;right:-6%;bottom:0;height:0;background:linear-gradient(180deg,#eef1f7,#cfd7e6 55%,#b9c4da);border-radius:50% 50% 0 0/26px 26px 0 0;z-index:6900;pointer-events:none;box-shadow:0 -8px 22px rgba(0,0,0,.28)'; document.body.appendChild(sheetEl); } sheetEl.style.height = (k * 36) + '%'; };
  const setLids = k => { lids(); const h = k * 54; lidT.style.height = h + '%'; lidB.style.height = h + '%'; };
  function sleep() { if (S) return; const p = G.player, [u, v] = toL(p.x, p.z), [bu, bv] = H.bedL, hd = H.bedHead; let su = u - bu, sv = v - bv; const along = su * hd[0] + sv * hd[1]; // lado de la cama desde el que te acostás
    const nl = [-hd[1], hd[0]], side = (u - bu) * nl[0] + (v - bv) * nl[1] >= 0 ? 1 : -1; const stand = [bu + nl[0] * side * 0.95 + hd[0] * 0.1, bv + nl[1] * side * 0.95 + hd[1] * 0.1], lie = [bu + hd[0] * 0.6, bv + hd[1] * 0.6];
    const toBed = w => Math.atan2(-(w[0] - 0), -(w[1] - 0)); const yawTo = (a, b) => { const A = toW(a[0], a[1]), B = toW(b[0], b[1]); return Math.atan2(-(B[0] - A[0]), -(B[1] - A[1])); };
    S = { t: 0, p0: [u, v], y0: p.y, yaw0: p.yaw, stand, lie, bed: [bu, bv], yawStand: yawTo(stand, [bu, bv]), yawLie: yawTo(lie, [bu - hd[0] * 3, bv - hd[1] * 3]), sunk: false }; H.busy = true; }
  function updSleep(dt) { const p = G.player, s = S; s.t += dt; const t = s.t, base = H.home.fl * FH, W = (a) => toW(a[0], a[1]);
    const setP = (a) => { const w = W(a); p.x = w[0]; p.z = w[1]; };
    if (t < 1.4) { const k = ease(t / 1.4); setP([lerp(s.p0[0], s.stand[0], k), lerp(s.p0[1], s.stand[1], k)]); p.yaw = angLerp(s.yaw0, s.yawStand, k); p.pitch = lerp(p.pitch, -0.35, k); p.y = lerp(s.y0, base + 1.55, k); }
    else if (t < 3.6) { const k = ease((t - 1.4) / 2.2); setP([lerp(s.stand[0], s.lie[0], k), lerp(s.stand[1], s.lie[1], k)]); p.yaw = angLerp(s.yawStand, s.yawLie, k); p.pitch = lerp(-0.35, 1.25, k); p.y = lerp(base + 1.55, base + 0.85, k) + Math.sin(k * Math.PI) * 0.15; }
    else if (t < 6.4) { const k = (t - 3.6) / 2.8; setSheet(ease(clamp((t - 3.6) / 1.6, 0, 1))); p.pitch = 1.25 + Math.sin(t * 1.4) * 0.01; p.y = base + 0.85 + Math.sin(t * 1.3) * 0.006; setLids(ease(clamp(k * 1.05, 0, 1))); G.canvasBlur?.(0); }
    else if (t < 8.2) { setLids(1); if (!s.sunk) { s.sunk = true; G.ECO.hunger = Math.max(0, G.ECO.hunger - 8); G.ECO.thirst = Math.max(0, G.ECO.thirst - 6); G.save(); } }
    else if (t < 11.4) { const k = (t - 8.2) / 3.2; setLids(1 - ease(clamp(k * 1.1, 0, 1))); G.canvasBlur?.(1 - ease(k)); p.pitch = 1.25; p.y = base + 0.85 + Math.sin(t * 1.3) * 0.006; }
    else if (t < 13.4) { const k = ease((t - 11.4) / 2.0); setSheet(1 - k); setLids(0); G.canvasBlur?.(0); p.pitch = lerp(1.25, 0.05, k); p.y = lerp(base + 0.85, base + 1.3, k); p.yaw = angLerp(s.yawLie, s.yawStand + 0.8, k); }
    else if (t < 15.4) { const k = ease((t - 13.4) / 2.0); setP([lerp(s.lie[0], s.stand[0], k), lerp(s.lie[1], s.stand[1], k)]); p.y = lerp(base + 1.3, base + EYE, k); p.yaw = angLerp(s.yawStand + 0.8, s.yawStand, k); p.pitch = lerp(0.05, -0.2, k); }
    else { S = null; H.busy = false; setLids(0); setSheet(0); G.canvasBlur?.(0); G.toast('Dormiste hasta la mañana. Partida guardada.'); } }

  // ---------- por cuadro ----------
  H.update = dt => { if (!H.home) { if (G.started()) assign(); return; } if (!G.started()) return; if (!H.built) { const w = Math.hypot(G.player.x - H.home.ox, G.player.z - H.home.oz); if (w < 160 || H.forceBuild) build(); else return; }
    const p = G.player, [u, v] = toL(p.x, p.z); 
    const was = H.inside; H.inside = Math.abs(u) < L.hw + 0.1 && v > 0.1 && v < L.D + 0.1; const nearOut = entr && entr.o > 0.5 && v < 0.1 && v > -3.5 && Math.abs(u) < 3.2; H.active = H.inside || !!nearOut; window.__inApt = H.active; 
    { const w = toW(0, -2.8); H.back = { x: w[0], z: w[1], yaw: p.yaw }; }
    if (entr) { entr.o = lerp(entr.o, entr.t, Math.min(1, dt * 3.2)); if (Math.abs(entr.o - entr.t) < 0.01) entr.o = entr.t; for (const l of entr.leaves) l.pv.rotation.y = l.s * entr.o * 1.75; }
    for (const d of doors) { d.o = lerp(d.o, d.t, Math.min(1, dt * 3.4)); if (Math.abs(d.o - d.t) < 0.01) d.o = d.t; d.pivot.rotation.y = d.base + d.delta * d.o; }
    if (cabin) updEl(dt); if (H.inside && !S) { if (!H.active) H.fl = floorOf(p.y); } else if (!H.inside) H.fl = 0; if (H.fl !== shown) showFloors(); if (S) updSleep(dt);
    if (lamp) { const w = toL(p.x, p.z); lamp.position.set(w[0], (H.fl * FH) + 2.6, clamp(w[1], 0.5, L.D)); }
    if (R) R.visible = Math.hypot(p.x - O[0], p.z - O[1]) < 220; if (mg) mg.vis = R ? R.visible : false;
    if (H.door) H.door.visible = !H.inside; };
  // el tutorial inicial te deja adentro de tu departamento (cerrado, con tu llave): es el comienzo del juego, no una mudanza
  H.enter = () => { if (!H.home) return; H.forceBuild = true; build(); const q = L.units[H.home.ui], p = G.player, f = H.home.fl; const [a, b] = H.unit ? H.unit.a(q.u1 - q.u0 - 1.4, 1.8) : [q.uc, q.wallV]; const w = toW(a, b); p.x = w[0]; p.z = w[1]; p.y = f * FH + EYE; p.pitch = 0; const d = doors.find(x => x.f === f && x.mine); const fu = q.uc - a, fv = q.wallV - b, ww = toW(q.uc, q.wallV); p.yaw = Math.atan2(-(ww[0] - w[0]), -(ww[1] - w[1])); H.fl = f; H.inside = true; showFloors(); G.toast(`Estás en tu ${H.home.label}.`); };
  H.exit = () => {}; H.nearDoor = () => false; H.dbg = { FG, R: () => R, yawL: a => { const du = Math.sin(a * Math.PI / 180), dv = Math.cos(a * Math.PI / 180), dx = du * cs + dv * sn, dz = -du * sn + dv * cs; return Math.atan2(-dx, -dz); }, toW, toL, L, EL, call, doors, AB, entr: () => entr, groundAt };
  return H;
}
