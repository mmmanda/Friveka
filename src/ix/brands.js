// Sector 2: DIA, Wendy's, Grido, Farmacity, Marathon, McDonald's Postres, Almacenes Joshua González y locales del Shopping
import { shell } from './shell.js';
import { B } from './core.js';
import * as SG from './signs.js';

const IT = [0xd22a2a, 0xf2b01a, 0x39a85a, 0x2e6fd6, 0xe8791f, 0xfafafa, 0x8a3fb5], BW = [0xffffff, 0x111111], BOOKS = [0xc0392b, 0x2e6fd6, 0xf2c230, 0x2c9e50, 0x8e44ad, 0xe8791f, 0xe9e1d0];
const T = (t, bg, fg, sub) => () => SG.textSign(t, bg, fg, { w: 1024, h: sub ? 300 : 220, sub, subFg: fg });

function aisles(b, S, o = {}) {
  const W = b.W, D = b.D, du = W / 2, rows = Math.max(0, Math.floor((D - 14) / 5));
  for (let r = 0; r < rows; r++) b.shelfRow(3, W - 3, 9 + r * 5, 0.9, 2.2, o.shelf ?? 0xd8dce1, o.items ?? IT);
  b.shelfRow(0.8, W - 0.8, D - 1.2, 0.9, 2.8, o.shelf ?? 0xd8dce1, o.items ?? IT);
  for (let u = W - 4; u > du + 3.5 && u > 3; u -= 4.4) { b.till(u - 0.8, 3, u + 0.8, 4.4); b.solid(u - 0.8, 3, u + 0.8, 4.4, 0.25, 1.0, o.counter ?? 0x34363c); b.box(u - 0.8, 3, u + 0.8, 4.4, 1.0, 1.06, 0xe8e8e6); }
}
function food(b, S, o = {}) {
  const W = b.W, D = b.D, du = W / 2, cv = Math.max(7, Math.min(D - 6, Math.min(D * 0.55, 26)));
  b.till(2.5, cv, W - 2.5, cv + 1); b.solid(2.5, cv, W - 2.5, cv + 1, 0.25, 1.05, o.counter ?? 0xbfc3c8); b.box(2.4, cv - 0.05, W - 2.4, cv + 1.05, 1.05, 1.12, 0xeeeeee);
  for (let u = 5; u < W - 4; u += 5) b.box(u - 0.35, cv + 0.4, u + 0.35, cv + 0.7, 1.12, 1.5, 0x25272b);
  b.solid(2.5, D - 1.8, W - 2.5, D - 0.4, 0.25, 1.1, 0xb9bec4);
  const nu = Math.min(14, Math.max(1, Math.floor((W - 4) / 3.6))), nv = Math.min(5, Math.max(1, Math.floor((cv - 4) / 3.6)));
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const u = 2 + (W - 4) / nu * (i + 0.5), v = 3.4 + (cv - 5.2) / nv * (j + 0.5); if (j === 0 && Math.abs(u - du) < 2.4) continue; b.table(u, v, 1.0, 0.8, 0.75, o.top ?? 0xe9e5dc, 0x303236, 4, o.chair ?? 0xd3202b); b.solid(u - 0.5, v - 0.4, u + 0.5, v + 0.4, 0, 0.75, o.top ?? 0xe9e5dc); }
}
function pharma(b, S) {
  const W = b.W, D = b.D; for (let v = 8; v < D - 8; v += 4.5) { b.shelfRow(2, W * 0.4, v, 0.7, 2.0, 0xf2f4f5, [0xffffff, 0x2e9a3f, 0x8fd1a0, 0xe2312d]); b.shelfRow(W * 0.6, W - 2, v, 0.7, 2.0, 0xf2f4f5, [0xffffff, 0x2e9a3f, 0x8fd1a0, 0xe2312d]); }
  b.solid(2, D - 5, W - 2, D - 4, 0.25, 1.1, 0xe9eceb); b.box(2, D - 5, W - 2, D - 4, 1.1, 1.16, 0x2e9a3f); b.shelfRow(0.8, W - 0.8, D - 1.2, 0.8, 2.6, 0xf2f4f5, [0xffffff, 0x2e9a3f, 0xe2312d]);
  b.box(W / 2 - 0.2, D - 0.5, W / 2 + 0.2, D - 0.35, 1.6, 3.2, 0x2e9a3f); b.box(W / 2 - 1.1, D - 0.5, W / 2 + 1.1, D - 0.35, 2.2, 2.6, 0x2e9a3f);
}
function apparel(b, S, o = {}) {
  const W = b.W, D = b.D, cols = o.cols ?? IT;
  for (const u of [0.5, W - 1.3]) for (let v = 3; v < D - 5; v += 1.6) { b.solid(u, v, u + 0.8, v + 1.4, 0.25, 2.0, 0xf3f3f1); for (let y = 0.5; y < 1.9; y += 0.45) b.box(u + (u < 2 ? 0.8 : -0.12), v + 0.1, u + (u < 2 ? 0.92 : 0), v + 1.3, y, y + 0.3, cols[Math.floor(b.R('a' + u + v + y) * cols.length)]); }
  for (let v = 7; v < D - 9; v += 6) b.solid(W / 2 - 2, v, W / 2 + 2, v + 1.2, 0.25, 0.8, 0x2a2b2f);
  b.solid(2, D - 3, W - 2, D - 2, 0.25, 1.1, 0x222222); for (let k = 0; k < 3; k++) b.solid(2 + k * 2.2, D - 0.2 - 2.0, 3.6 + k * 2.2, D - 0.2, 0.25, 2.4, 0xd9d6cc);
}
function electro(b, S) {
  const W = b.W, D = b.D; for (let u = 1.5; u < W - 3; u += 3.2) { b.box(u, D - 0.5, u + 2.8, D - 0.3, 1.0, 2.8, 0x111214); b.box(u + 0.1, D - 0.55, u + 2.7, D - 0.5, 1.1, 2.7, 0x4aa3ff); }
  for (let v = 8; v < D - 9; v += 5) b.shelfRow(3, W - 3, v, 0.9, 1.6, 0xdfe2e6, [0xffffff, 0x333333, 0xc8102e, 0x2e6fd6]);
  b.solid(2, 3, 6, 4.2, 0.25, 1.0, 0x34363c);
}
function books(b, S) { const W = b.W, D = b.D; for (let v = 6; v < D - 4; v += 4) b.shelfRow(2, W - 2, v, 0.5, 2.6, 0x7a5a3a, BOOKS); b.solid(W - 6, 3, W - 2, 4.2, 0.25, 1.0, 0x34363c); }
function bank(b, S) { const W = b.W, D = b.D; b.solid(2, D - 8, W - 2, D - 7.4, 0.25, 1.15, 0x0f6b73); b.glass('out', D - 7.5, 2, W - 2, 1.15, 2.4); for (let u = 4; u < W - 3; u += 3.6) b.box(u - 0.4, D - 7.2, u + 0.4, D - 6.7, 1.15, 1.5, 0x25272b); for (let k = 0; k < 3; k++) b.solid(1 + k * 1.6, D - 1.2, 2.3 + k * 1.6, D - 0.4, 0.25, 2.0, 0x24262b); for (let r = 0; r < 2; r++) for (let u = 4; u < W - 3; u += 1.1) b.chair(u, 5 + r * 3, 0x0f6b73); }
const FOODCFG = { counter: 0xbfc3c8 };

const C = {
  dia: { H: 4.6, wall: 0xcfd2d6, trim: 0x55585f, fh: 2.8, fcol: 0xbfc2c8, int: (b, S) => aisles(b, S, { shelf: 0xe9e9ea, counter: 0xc8102e }), mat: SG.dia, asp: 4 / 3, sw: 3.4 },
  wendys: { H: 4.4, wall: 0x2a2b2f, trim: 0x1d1d20, fh: 0, int: (b, S) => food(b, S, { counter: 0x3a3b3f, chair: 0xd8202f }), mat: SG.wendys, asp: 4, sw: 0 },
  grido: { H: 4.4, wall: 0x3b3e44, trim: 0x2a2c31, fh: 3.0, fcol: 0x1d3f9b, floor: 'tile', int: (b, S) => food(b, S, { counter: 0x1d3f9b, chair: 0x1d3f9b }), mat: SG.grido, asp: 1024 / 420, sw: 5.4 },
  farmacity: { H: 4.4, wall: 0xf4f6f6, trim: 0xe88a3a, fh: 2.0, fcol: 0xffffff, int: pharma, mat: SG.farmacity, asp: 4, sw: 7.2 },
  marathon: { H: 4.6, wall: 0x2a2a2e, trim: 0xc8102e, fh: 2.4, fcol: 0x17171a, floor: 'tileDark', int: (b, S) => apparel(b, S, { cols: [0xc8102e, 0x1a4f9c, 0xf4f4f4, 0x111111] }), mat: SG.marathon, asp: 1024 / 200, sw: 8 },
  joshua: { H: 4.6, wall: 0xffffff, trim: 0x000000, fh: 5.2, fcol: 0xffffff, floor: 'check', int: (b, S) => { aisles(b, S, { shelf: 0xffffff, items: BW, counter: 0x111111 }); b.sign('out', b.D - 0.35, b.W / 2 - 1.5, b.W / 2 + 1.5, 0.8, 4.0, 'mascota5', SG.mascota5()); }, mat: SG.joshua, asp: 1024 / 300, sw: 16 },
  cafe_aire: { H: 4.2, wall: 0xf0e6d2, trim: 0x5a3a24, fh: 1.8, fcol: 0x6b4a2f, floor: 'wood', int: (b, S) => food(b, S, { counter: 0x6b4a2f, top: 0x6b4a2f, chair: 0x8a5f3c }), mat: T('Café del Aire', '#6b4a2f', '#fff4dc', 'CAFETERÍA'), asp: 1024 / 300, sw: 5 },
  el_sol: { H: 4.4, wall: 0xf7edc0, trim: 0xb23a1e, fh: 1.8, fcol: 0xf2b01a, int: (b, S) => aisles(b, S), mat: T('Autoservicio El Sol', '#f2b01a', '#7a1f12'), asp: 1024 / 220, sw: 7 },
  despensa: { H: 4.2, wall: 0xe4f0e2, trim: 0x2f7a3f, fh: 1.8, fcol: 0x2f7a3f, int: (b, S) => aisles(b, S), mat: T('Despensa Grande', '#2f7a3f', '#ffffff'), asp: 1024 / 220, sw: 6 },
  libreria: { H: 4.2, wall: 0xf1e7c9, trim: 0x1c2f5c, fh: 1.8, fcol: 0x1c2f5c, floor: 'wood', int: books, mat: T('Librería La Esquina', '#1c2f5c', '#f1e7c9'), asp: 1024 / 220, sw: 6.5 },
  banco: { H: 4.4, wall: 0xe6f0f0, trim: 0x0f6b73, fh: 2.0, fcol: 0x0f6b73, int: bank, mat: T('Banco Provincia de Friveka', '#0f6b73', '#ffffff'), asp: 1024 / 220, sw: 7 },
  panaderia: { H: 4.2, wall: 0xf3dfb8, trim: 0x8a5a2a, fh: 1.8, fcol: 0xb8742a, floor: 'wood', int: (b, S) => food(b, S, { counter: 0xb8742a, top: 0xf6e8c8, chair: 0xb8742a }), mat: T('Panadería El Pueblo', '#b8742a', '#fff1d0'), asp: 1024 / 220, sw: 6.5 },
  calzados: { H: 4.2, wall: 0xf0e6e6, trim: 0x7a1f2b, fh: 1.8, fcol: 0x7a1f2b, int: (b, S) => apparel(b, S, { cols: [0xe63946, 0xffd400, 0x2e6fd6, 0x111111, 0xffffff] }), mat: T('Calzados Friveka', '#7a1f2b', '#ffffff'), asp: 1024 / 220, sw: 5.5 },
  moda: { H: 4.2, wall: 0xf4f0e6, trim: 0x222222, fh: 1.8, fcol: 0x222222, int: (b, S) => apparel(b, S), mat: T('Moda Brandan', '#222222', '#f4d36b'), asp: 1024 / 220, sw: 5.5 },
  electro: { H: 4.4, wall: 0xeceff2, trim: 0xc8102e, fh: 1.8, fcol: 0xc8102e, int: electro, mat: T('Electro Hogar Friveka', '#c8102e', '#ffffff'), asp: 1024 / 220, sw: 7 },
  burgerking: { H: 4.8, wall: 0xc9c0b2, trim: 0x57534e, fh: 1.9, fcol: 0x57534e, floor: 'tile', int: (b, S) => food(b, S, { counter: 0x5a3220, chair: 0xf5821f, top: 0xf0e0c8 }), mat: SG.burgerking, asp: 1, sw: 1.7 },
  subway: { H: 4.4, wall: 0xf2f4f2, trim: 0x009743, fh: 1.7, fcol: 0x009743, floor: 'tile', int: (b, S) => food(b, S, { counter: 0xf4f4f0, chair: 0x009743, top: 0xf4f4f0 }), mat: SG.subway, asp: 4, sw: 6.4 },
  havanna: { H: 4.4, wall: 0xf6f2ea, trim: 0x111111, fh: 2.1, fcol: 0xf6f2ea, floor: 'wood', int: (b, S) => { food(b, S, { counter: 0x2a1f18, top: 0xf6f2ea, chair: 0xd5321f }); b.shelfRow(0.8, b.W - 0.8, b.D - 1.2, 0.6, 2.2, 0x3a2a20, [0xf2b138, 0xd5321f, 0xf6f2ea]); }, mat: SG.havanna, asp: 4, sw: 8 },
  musimundo: { H: 4.6, wall: 0xf1f1f1, trim: 0xe3001b, fh: 2.1, fcol: 0xffffff, int: electro, mat: SG.musimundo, asp: 4, sw: 8 },
  tucu: { H: 4.3, wall: 0xcdf1f4, trim: 0x19b5c5, fh: 2.0, fcol: 0x19b5c5, floor: 'tile', int: (b, S) => { food(b, S, { counter: 0xff4f9a, top: 0xffffff, chair: 0x19b5c5 }); const cols = [0xff4f9a, 0xfff6c2, 0x7a4a2a, 0x6fd1a8, 0xf2a03a]; for (let u = 3; u < b.W - 3; u += 1.1) b.box(u, b.D - 2.6, u + 0.9, b.D - 1.8, 1.1, 1.5, cols[Math.floor(b.R('t' + u) * cols.length)]); }, mat: SG.tucu, asp: 1024 / 320, sw: 5.2 },
  freddo: { H: 4.4, wall: 0xcfd3d6, trim: 0x2a2d31, fh: 3.0, fcol: 0x6cc4ea, floor: 'wood', int: (b, S) => { food(b, S, { counter: 0x3a2a22, top: 0xf2efe9, chair: 0x2a2d31 }); const cols = [0xf2c9a0, 0x7a4a2a, 0xfff2b8, 0xe84a7a, 0x6fd1a8, 0xf4f4f0]; for (let u = 3; u < b.W - 3; u += 1.2) b.box(u, b.D - 2.6, u + 1.0, b.D - 1.8, 1.1, 1.5, cols[Math.floor(b.R('f' + u) * cols.length)]); }, mat: SG.freddo, asp: 1024 / 420, sw: 5.6 },
  fravega: { H: 4.8, wall: 0xf1f0f4, trim: 0x6d2fb0, fh: 2.3, fcol: 0xf4f3f6, floor: 'tile', int: electro, mat: SG.fravega, asp: 4, sw: 8.4 },
  chango: { H: 8.5, wall: 0xdde2e8, trim: 0x1c5fd0, fh: 3.4, fcol: 0x1c5fd0, int: (b, S) => aisles(b, S, { shelf: 0xe4e7ec, counter: 0x1c5fd0 }), mat: SG.chango, asp: 1024 / 360, sw: 15 },
  coto: { H: 7.5, wall: 0xe4d98c, trim: 0x1c3f94, fh: 3.2, fcol: 0xe8dd9a, int: (b, S) => aisles(b, S, { shelf: 0xe9e4cf, counter: 0xd2232a }), mat: SG.coto, asp: 1024 / 300, sw: 22 },
  ypffull: { H: 4.6, wall: 0x3a2f27, trim: 0x17181b, fh: 2.2, fcol: 0x17181b, floor: 'wood', int: (b, S) => { food(b, S, { counter: 0x6a4a30, top: 0xd9b98a, chair: 0x2f8f55 }); for (let u = 3; u < b.W - 2; u += 3.4) b.box(u, Math.min(b.D - 3, 10), u + 0.5, Math.min(b.D - 3, 10) + 0.5, 2.8, 4.4, [0x2fa05a, 0xf2a03a, 0xe85a3a][Math.floor(u / 3.4) % 3]); }, mat: SG.ypfFullNew, asp: 4, sw: 6 },
};
export const BRAND_KINDS = new Set([...Object.keys(C), 'mcpostres']);

export function brand(b, s) {
  const k = s.kind, c = C[k], W = b.W, D = b.D, mall = !!s.mall, du = s.doorU ?? W / 2;
  const S = shell(b, { H: c.H, wall: c.wall, trim: c.trim, floor: c.floor ?? 'tile', fascia: c.fh ? { h: c.fh, col: c.fcol } : undefined, fsill: 0.2, fhead: 3.3, fpitch: 5, fwid: 4, doorW: 2.6, doorU: du, sideWin: false, roof: 0xcfd2d6, parapet: 0.5 });
  b.lights(S.iu0 + 1.5, S.iv0 + 1.5, S.iu1 - 1.5, S.iv1 - 1.5, S.H, 3.8, 3.6);
  c.int(b, S);
  if (mall) return S; // dentro del Paseo: solo placa chica + número (ver mall.js)
  const H = c.H;
  if (c.sw && c.fh) { const sw = Math.min(W - 1.4, c.sw), sh = sw / c.asp, y0 = H + 0.4 + Math.max(0, (c.fh - 0.1 - sh) / 2); b.sign('out', -0.15, du - sw / 2, du + sw / 2, y0, y0 + sh, 'sg_' + k, c.mat()); }
  if (k === 'dia') { b.box(-0.08, -0.15, W + 0.08, 0.3, H - 0.5, H + 0.15, 0xd6252b); b.box(-0.1, -0.2, 0.9, 0.4, 0, H + 0.3, 0x3a3c44); b.box(W - 0.9, -0.2, W + 0.1, 0.4, 0, H + 0.3, 0x3a3c44); b.sign('out', -0.18, W - 2.4, W - 0.1, H + 0.6, H + 1.6, 'dia_s', SG.dia()); }
  else if (k === 'wendys') { b.box(W * 0.52, -0.25, W, 0.3, 0.3, H + 3.8, 0xd8202f); const sw = Math.min(W * 0.46 - 0.6, 7.5); b.sign('out', -0.28, W * 0.52 + 0.4, W * 0.52 + 0.4 + sw, H + 1.6, H + 1.6 + sw / 4, 'sg_wendys', SG.wendys()); b.box(0, -2.4, W * 0.52, 0.3, H - 0.6, H - 0.35, 0x2a2a2d); b.box(0, -0.12, W * 0.22, 0.35, 0.3, 1.0, 0x8b5a3c); }
  else if (k === 'grido') { b.box(-0.1, -0.25, 1.0, 0.4, 0, H + 0.35 + 3.0, 0x4a4d52); b.box(W - 1.0, -0.25, W + 0.1, 0.4, 0, H + 0.35 + 3.0, 0x4a4d52); }
  else if (k === 'farmacity') { b.box(-0.05, -0.13, W + 0.05, 0.3, 1.0, 1.15, 0xe88a3a); b.box(W - 1.6, -1.2, W - 0.9, -0.15, 2.6, 4.3, 0x2e9a3f); b.box(W - 1.4, -1.22, W - 1.1, -1.2, 3.0, 3.9, 0xffffff); b.box(W - 1.55, -1.22, W - 0.95, -1.2, 3.3, 3.6, 0xffffff); }
  else if (k === 'joshua') { b.box(-0.05, -0.13, W + 0.05, 0.3, 0.3, 0.7, 0x000000); b.box(-0.05, -0.13, W + 0.05, 0.3, H - 0.4, H - 0.2, 0x000000); b.box(-0.05, -0.13, 0.3, 0.3, 0.3, H + 3.0, 0x000000); b.box(W - 0.3, -0.13, W + 0.05, 0.3, 0.3, H + 3.0, 0x000000); }
  else if (k === 'burgerking') { b.box(du - 3.4, -0.2, du + 3.4, 0.3, 0, H + 0.35, 0x5a3220); b.sign('out', -0.22, du - 1.3, du + 1.3, H - 1.9, H + 0.7, 'bk_door', SG.burgerking()); b.box(W - 1.2, -3.3, W - 0.8, -2.9, 0, 9.5, 0x4a4d52); b.sign('out', -3.32, W - 3.0, W + 0.9, 9.5, 13.4, 'bk_pole', SG.burgerking()); b.sign('in', -2.88, W - 3.0, W + 0.9, 9.5, 13.4, 'bk_pole', SG.burgerking());
    for (const [i, col] of [[0, 0xf5821f], [1, 0xf4efe6], [2, 0xe8402a]]) b.box(W * 0.45 + i * 2.6, -0.08, W * 0.45 + i * 2.6 + 2.4, 0.3, 1.0, 3.8, col); }
  else if (k === 'chango') { b.box(du - 12, -0.35, du + 12, 0.4, H - 0.2, H + 6.8, 0x1c5fd0); b.box(du - 12, -0.4, du + 12, 0.4, H + 6.7, H + 7.2, 0x0d3e96); b.sign('out', -0.38, du - 9, du + 9, H + 1.4, H + 1.4 + 18 * 360 / 1024, 'chango_big', SG.chango()); b.box(1.5, -0.3, 14, 0.4, 0.4, H - 0.3, 0xe8402a); }
  else if (k === 'coto') { b.box(0, -0.3, W, 0.4, H - 0.2, H + 0.8, 0x1c3f94); b.box(W - 5, -4.4, W - 3.8, -3.2, 0, 17, 0x3a3d44); b.sign('out', -4.42, W - 5.4, W - 3.4, 6, 18.5, 'coto_pyl', SG.cotoPylon()); b.sign('in', -3.18, W - 5.4, W - 3.4, 6, 18.5, 'coto_pyl', SG.cotoPylon()); }
  else if (k === 'ypffull') { b.box(-0.2, -5.2, W + 0.2, 0.3, H - 0.1, H + 0.35, 0xc9a24a); b.box(-0.2, -5.25, W + 0.2, -5.0, H - 0.2, H + 0.1, 0x2d6cff); b.box(1, -5.0, 1.4, -4.6, 0, H, 0xb08a3a); b.box(W - 1.4, -5.0, W - 1.0, -4.6, 0, H, 0xb08a3a); }
  else if (k === 'freddo') { b.box(-0.1, -1.4, W + 0.1, 0.3, 3.4, 3.7, 0xf4f4f2); }
  else if (k === 'fravega') { b.box(-0.08, -0.15, W + 0.08, 0.3, 3.3, 3.6, 0x6d2fb0); }
  return S;
}

// McDonald's Postres: quiosco macizo en la pared del Paseo, solo una ventanita hacia afuera (extremo v=D)
export function mcpostres(b, s) {
  const W = b.W, D = b.D, H = 4, t = 0.3;
  b.flat(0, 0, W, D, 0.25, 'tile'); b.flat(0, 0, W, D, H, 'ceil', [1, 1, 1], { down: true }); b.box(0, 0, W, D, H, H + 0.35, 0xd8d8d8);
  b.wall('u', t / 2, 0, W, H, t, 0xf2f2f2); b.wall('v', t / 2, 0, D, H, t, 0xf2f2f2); b.wall('v', W - t / 2, 0, D, H, t, 0xf2f2f2);
  b.wall('u', D - t / 2, 0, W, H, t, 0xffffff, [[1.4, W - 1.4, 1.0, 2.5, 'glass']]);
  b.lights(1, D - 12, W - 1, D - 1, H, 3, 3);
  b.solid(0.6, D - 3.4, W - 0.6, D - 2.4, 0.25, 1.05, 0xffffff); b.box(0.6, D - 3.4, W - 0.6, D - 2.4, 1.05, 1.1, 0xeeeeee);
  b.box(2, D - 2.2, 4.4, D - 1.2, 0.25, 1.7, 0x2b2b2e); b.box(W - 4.4, D - 2.2, W - 2, D - 1.2, 0.25, 1.7, 0x2b2b2e);
  // exterior (lado v=D, mira hacia afuera): ventana con mostrador, cartel "postres" y arcos
  b.solid(0.4, D, W - 0.4, D + 0.8, 0, 1.0, 0xffffff); b.box(0.3, D, W - 0.3, D + 0.9, 1.0, 1.06, 0xf5f5f5);
  b.box(0.2, D + 0.0, W - 0.2, D + 0.4, 2.6, 4.3, 0xffffff);
  b.sign('in', D + 0.42, 0.6, 0.6 + 6.4 * 0 + (W - 1.2) * 0.55, 2.7, 2.7 + (W - 1.2) * 0.55 / 3.2, 'mcp_t', SG.mcpostres()); b.sign('in', D + 0.42, W - 0.6 - 3.0, W - 0.6, 2.7, 4.2, 'mcp_a', SG.mcd());
  b.box(0.2, D - 0.02, 0.8, D + 0.2, 0.3, 4.3, 0xf2c230); b.box(W - 0.8, D - 0.02, W - 0.2, D + 0.2, 0.3, 4.3, 0xf2c230);
}

// Shopping Sergio Brandan: galería peatonal con 13 locales (subedificios) y una entrada por el sur
export function shopping(b, s, KINDS) {
  const W = b.W, D = b.D, H = 7.2, t = 0.4, ue = s.ue ?? W / 2, wc = 0xe6e2d8; b.sub = [];
  b.flat(0, 0, W, D, 0.22, 'tile', [1.05, 1.03, 1.0]); b.flat(0, 0, W, D, H, 'ceil', [1, 1, 1], { down: true }); b.box(0, 0, W, D, H, H + 0.4, 0xc8cbd0);
  const nr = s.subs.filter(q => q.door === 'S'), sr = s.subs.filter(q => q.door === 'N'), gv0 = nr.length ? s.rect[3] - Math.max(...nr.map(q => q.rect[3])) : 41, gv1 = sr.length ? s.rect[3] - Math.min(...sr.map(q => q.rect[1])) : 28;  for (let u = 6; u < W - 8; u += 14) b.box(u, gv0 + 1.5, u + 8, gv1 - 1.5, H - 0.05, H, 0xcfeaff);
  b.lights(2, 2, W - 2, D - 2, H, 12, 9, 1.6);
  b.wall('u', t / 2, 0, W, H, t, wc, [[ue - 3, ue + 3, 0, 3.3, 'door'], [ue - 11, ue - 3, 0.4, 3.3, 'glass'], [ue + 3, ue + 11, 0.4, 3.3, 'glass']]); b.wall('u', D - t / 2, 0, W, H, t, wc); b.wall('v', t / 2, 0, D, H, t, wc); b.wall('v', W - t / 2, 0, D, H, t, wc);
  b.box(0, -0.06, W, 0.1, 3.6, 4.2, 0x1c2f5c);
  b.sign('out', -0.12, ue - 7, ue + 7, 4.4, 4.4 + 14 * 300 / 1024, 'shop_sg' + (s.tag || ''), SG.textSign('SHOPPING SERGIO BRANDAN', '#1c2f5c', '#fff', { w: 1024, h: 300, sub: s.tag || 'CAPITAL SUR', subFg: '#f2c230' }));
  for (const sub of s.subs) { const spec = { key: 'shop_' + sub.id, id: sub.id, kind: sub.kind, name: sub.name, rect: sub.rect, door: sub.door, tile: s.tile }; const sb = new B(spec, b.S); try { (KINDS[sub.kind] || (() => {}))(sb, spec); } catch (e) { console.warn('shop', sub.id, e); } b.sub.push({ b: sb, s: spec }); }
}
