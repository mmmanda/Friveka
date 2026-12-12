// Comercios chicos y medianos: OPEN 25HS!, almacenes, McKio, Tucumán Kiosco, La Anónima, Carrefour
import { shell } from './shell.js';
import * as SG from './signs.js';
import { labelMat } from './core.js';

const CANDY = [0xe8412f, 0xf2c230, 0x2e6fd6, 0x39a85a, 0xf08a1e, 0xd94fa3, 0x7a46c9, 0xf5f0e2];
const CANS = [0xd22a2a, 0x1f4fb3, 0x2c9e50, 0xf2b01a, 0xe8e8e8, 0x8a3fb5];
const FRIDGE = 0x8fb6d9;

function fridgeWall(b, v0, v1, uSide, H = 2.2) { // heladeras contra una pared lateral (uSide: 0 izq, 1 der)
  const u0 = uSide ? b.W - 0.3 - 0.9 : 0.3, u1 = uSide ? b.W - 0.3 : 1.2; b.solid(u0, v0, u1, v1, 0.25, H, 0xdfe6ec);
  const uf = uSide ? u0 - 0.04 : u1 + 0.04; const n = Math.floor((v1 - v0) / 0.9);
  for (let k = 0; k < n; k++) { const a = v0 + k * 0.9 + 0.05, e = a + 0.8; b.box(uf - 0.02, a, uf + 0.02, e, 0.4, H - 0.15, 0x7fa9cf, { }); for (let r = 0; r < 4; r++) b.box(uSide ? uf - 0.12 : uf + 0.0, a + 0.05, uSide ? uf : uf + 0.12, e - 0.05, 0.5 + r * 0.45, 0.5 + r * 0.45 + 0.32, CANS[Math.floor(b.R('f' + k + r + uSide) * CANS.length)]); }
}
function mural(b, u0, u1, v, y0, y1, face = 'out') {
  const m = labelMat('muralOpen', 1024, 256, (g, w, h) => {
    const cs = ['#2f63c5', '#e8791f', '#f2c230', '#d63a2c', '#3aa35c']; for (let i = 0; i < 12; i++) { g.fillStyle = cs[(i * 7 + 2) % 5]; g.fillRect((i % 6) * (w / 6), Math.floor(i / 6) * (h / 2), w / 6 + 1, h / 2 + 1); }
    g.fillStyle = 'rgba(255,255,255,.9)'; g.fillRect(w * 0.3, h * 0.28, w * 0.4, h * 0.42); g.fillStyle = '#222'; g.font = 'bold 54px Arial'; g.textAlign = 'center'; g.fillText('BIENVENIDOS', w / 2, h * 0.5); g.fillStyle = '#e3202a'; g.font = 'bold 40px Arial'; g.fillText('CAJA', w / 2, h * 0.64);
  });
  b.sign(face, v, u0, u1, y0, y1, 'muralOpen', m);
}
function register(b, u, v, col = 0x222428) { b.solid(u - 0.4, v - 0.3, u + 0.4, v + 0.3, 0.95, 1.05, col); b.box(u - 0.15, v - 0.1, u + 0.15, v + 0.1, 1.05, 1.45, 0x2a2c30); b.box(u - 0.14, v - 0.12, u + 0.14, v - 0.1, 1.15, 1.4, 0x4a90d9); }

// ---------- OPEN 25HS! ----------
export function open25(b) {
  const W = b.W, D = b.D;
  const S = shell(b, { H: 3.8, wall: 0xf0f0ee, trim: 0x55585d, fascia: { h: 2.2, col: 0x3b3e43 }, floor: 'tile', fsill: 0.2, fhead: 2.9, fpitch: 3.6, fwid: 3.0, sideWin: false, doorW: 2.2, doorU: W * 0.5 });
  const sw = Math.min(W - 1.2, 4 * 1.9); const su = (W - sw) / 2; b.sign('out', -0.15, su, su + sw, 4.15 + 0.0, 4.15 + sw / 4 + 0.0, 'open25', SG.open25());
  // medallón elevado y marco del cartel
  b.box(su - 0.1, -0.16, su + sw + 0.1, -0.05, 4.1, 4.1 + sw / 4 + 0.1, 0xf0f0f0);
  b.sign('out', -0.22, su, su + sw, 4.15, 4.15 + sw / 4, 'open25', SG.open25());
  // interior
  mural(b, 0.4, W - 0.4, D - 0.32, 0.3, 3.6);
  fridgeWall(b, 3, D - 3.2, 0); fridgeWall(b, 3, D - 3.2, 1);
  b.shelfRow(2.4, W - 2.4, D - 1.1, 0.6, 2.0, 0xe9e5dc, CANDY);
  // isla central de golosinas + caja
  const iu0 = W * 0.22, iu1 = W * 0.78, iv0 = D * 0.42, iv1 = D * 0.42 + 1.8;
  b.solid(iu0, iv0, iu1, iv1, 0.25, 1.0, 0x20408f); b.box(iu0 - 0.05, iv0 - 0.05, iu1 + 0.05, iv1 + 0.05, 1.0, 1.08, 0xe9eef5);
  for (let k = 0; k < Math.floor((iu1 - iu0) / 0.45); k++) for (let r = 0; r < 3; r++) b.box(iu0 + 0.1 + k * 0.45, iv0 + 0.1 + r * 0.55, iu0 + 0.45 + k * 0.45 - 0.05, iv0 + 0.1 + r * 0.55 + 0.45, 1.08, 1.08 + 0.15 + b.R('c' + k + r) * 0.3, CANDY[Math.floor(b.R('cc' + k + r) * CANDY.length)]);
  register(b, W * 0.5, iv1 + 0.45);
  // góndolas de snacks entre la isla y el fondo
  b.shelfRow(2.6, W / 2 - 1.2, D * 0.72, 0.5, 1.7, 0xe9e5dc, CANDY); b.shelfRow(W / 2 + 1.2, W - 2.6, D * 0.72, 0.5, 1.7, 0xe9e5dc, CANDY);
  b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, S.H, 3.4, 3.2);
  b.sign('in', S.iv0 + 0.02, W / 2 - 2.5, W / 2 + 2.5, 2.8, 3.4, 'neon', SG.textSign('OPEN 25HS!', '#e3202a', '#fff', { w: 512, h: 128 }));
}

// ---------- almacén de barrio ----------
export function almacen(b, name, inner) {
  const W = b.W, D = b.D; const big = D > 60;
  const S = shell(b, { H: 4.2, wall: 0xede2cc, trim: 0x7a6a56, fascia: { h: 1.8, col: 0x2f6b4f }, floor: 'check', floorCol: [1, 0.96, 0.9], awning: 0x2f6b4f, fpitch: 4.2, fwid: 3, doorW: 2.4 });
  const sw = Math.min(W - 1, 9), su = (W - sw) / 2; b.sign('out', -0.15, su, su + sw, 4.6, 6.1, 'al:' + name, SG.textSign(name.toUpperCase(), '#2f6b4f', '#fff6d8', { w: 1024, h: 170, border: '#e6c66a' }));
  const rows = Math.max(2, Math.floor((D - 10) / 4.2));
  for (let r = 0; r < rows; r++) b.shelfRow(2.2 + (r % 2 ? 0.8 : 0), W - 2.2 - (r % 2 ? 0 : 0.8), 5.5 + r * 4.2, 0.6, 1.8, 0xd9cdb4, CANDY);
  fridgeWall(b, 4, Math.min(D - 3.2, 4 + 14), 0); fridgeWall(b, 4, Math.min(D - 3.2, 4 + 14), 1);
  b.solid(S.iu0 + 0.2, 1.4, 4.8, 2.4, 0.25, 1.0, 0x6a4a2c); register(b, 2.6, 1.9);
  b.shelfRow(0.8, W - 0.8, D - 1.0, 0.6, 2.2, 0xcdbf9f, CANDY);
  b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, S.H, 3.6, 3.6);
  if (inner && inner.length) { /* Paseo Rodríguez: calle peatonal interior */ }
}

// ---------- McKio ----------
export function mckio(b, mall = false) {
  const W = b.W, D = b.D; const S = shell(b, { H: 3.8, wall: 0xdedad2, trim: 0x2b2d31, fascia: { h: 1.9, col: 0xe8402a }, floor: 'checkR', fpitch: 3.2, fwid: 2.6, doorW: 2.0, doorU: mall ? W / 2 : W * 0.62, sideWin: false });
  const sw = Math.min(W - 0.6, 4 * 1.7); if (!mall) b.sign('out', -0.15, (W - sw) / 2, (W + sw) / 2, 4.2, 4.2 + sw / 4, 'mckio', SG.mckio());
  b.solid(S.iu0 + 0.2, 2.2, 5.5, 3.0, 0.25, 1.1, 0x38342f); register(b, 3.2, 2.6);
  b.shelfRow(1, W - 1, D - 1, 0.5, 2.1, 0xdad5c8, CANDY);
  for (let r = 0; r < 2; r++) b.shelfRow(2, W - 7, 6 + r * 3.5, 0.5, 1.7, 0xdad5c8, CANDY);
  fridgeWall(b, 3, D - 3, 1);
  b.solid(0.5, 1.5, 1.8, 2.6, 0.25, 2.1, 0x62d1c6); b.box(0.55, 1.55, 1.75, 2.55, 1.0, 1.9, 0xf0d2e6); // máquina de peluches
  b.lights(S.iu0 + 1, S.iv0 + 1, S.iu1 - 1, S.iv1 - 1, S.H, 3.2, 3.2);
}

// ---------- Tucumán Kiosco (grande) ----------
export function tucuman(b) {
  const W = b.W, D = b.D; const S = shell(b, { H: 5.0, wall: 0xf4f2ee, trim: 0x2b2478, fascia: { h: 3.2, col: 0xf7f7f4 }, floor: 'tile', fpitch: 6, fwid: 4.4, doorW: 3.6, doors: [W * 0.3, W * 0.7], awning: 0x2b2478 });
  const sw = Math.min(W - 2, 4 * 3.0 * 1.2); const sh = 3.0; b.sign('out', -0.2, (W - sw) / 2, (W + sw) / 2, 5.5, 5.5 + sh, 'tucuman', SG.tucuman());
  // pasillos de golosinas
  for (let r = 0; r < Math.floor((D - 14) / 5); r++) { b.shelfRow(4, W / 2 - 4, 12 + r * 5, 0.7, 2.0, 0xece4d4, CANDY); b.shelfRow(W / 2 + 4, W - 4, 12 + r * 5, 0.7, 2.0, 0xece4d4, CANDY); }
  b.shelfRow(1, W - 1, D - 1, 0.7, 2.6, 0xece4d4, CANDY);
  fridgeWall(b, 8, D - 6, 0, 2.4); fridgeWall(b, 8, D - 6, 1, 2.4);
  for (let k = 0; k < 4; k++) { b.solid(8 + k * ((W - 16) / 4), 3.0, 8 + k * ((W - 16) / 4) + 5, 4.0, 0.25, 1.05, 0x2b2478); register(b, 10.5 + k * ((W - 16) / 4), 3.5); }
  b.sign('in', S.iv0 + 0.03, W * 0.35, W * 0.65, 3.0, 4.2, 'superoferta', SG.textSign('SUPER OFERTA', '#d93a2b', '#fff', { w: 512, h: 160 }));
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, S.H, 5, 4);
}

// ---------- supermercados ----------
function checkouts(b, v, n, u0, u1) { const st = (u1 - u0) / n; for (let k = 0; k < n; k++) { const u = u0 + st * (k + 0.5); b.solid(u - 0.45, v, u + 0.45, v + 2.4, 0.25, 0.9, 0x2d3036); b.box(u - 0.45, v + 2.4, u + 0.45, v + 2.9, 0.25, 0.8, 0x59616b); b.box(u - 0.25, v + 0.3, u + 0.25, v + 0.6, 0.9, 1.4, 0x25272b); } }
function carts(b, u, v, n) { for (let k = 0; k < n; k++) b.box(u + k * 0.3, v, u + k * 0.3 + 0.55, v + 1.0, 0.2, 0.95, 0xc3c7cc); }
export function laanonima(b) {
  const W = b.W, D = b.D;
  const S = shell(b, { H: 6.0, wall: 0xf1f3f5, trim: 0x1d47a3, floor: 'tile', floorCol: [0.96, 0.97, 1], fascia: { h: 0.9, col: 0x1d47a3 }, roof: 0xdfe3e7, doorW: 3.2, doorU: W * 0.5, fsill: 0.5, fhead: 3.4, fpitch: 5, fwid: 4, sideWin: false, doors: [W * 0.35, W * 0.65] });
  b.box(0, -3.4, W, 0.3, 5.4, 5.6, 0xdfe3e7); b.box(0, -3.4, W, -3.2, 3.2, 5.6, 0xf1f3f5); // marquesina de entrada
  b.sign('out', -3.42, (W - 9.7) / 2, (W + 9.7) / 2, 3.5, 5.4, 'laan', SG.laanonima()); b.box(W - 0.5, -3.4, W, -0.0, 0, 5.6, 0x1d47a3);
  carts(b, 2, -2.5, 4); carts(b, W - 4, -2.5, 4);
  for (let r = 0; r < Math.floor((D - 14) / 4.5); r++) b.shelfRow(2.5, W - 2.5, 9 + r * 4.5, 0.8, 2.2, 0xd6dce2, CANDY);
  b.shelfRow(0.6, W - 0.6, D - 1.2, 0.8, 2.6, 0xd6dce2, CANDY);
  checkouts(b, 2.2, Math.max(2, Math.floor((W - 6) / 4)), 2, W - 2);
  b.lights(S.iu0 + 1.5, S.iv0 + 1.5, S.iu1 - 1.5, S.iv1 - 1.5, S.H, 4, 4);
}
export function carrefour(b, mall = false) {
  const W = b.W, D = b.D;
  const S = shell(b, { H: 7.0, wall: 0xf4f3f0, trim: 0x6a4630, floor: 'tile', fascia: { h: 1.2, col: 0xf4f3f0 }, roof: 0xe6e8ea, doorW: 3.6, doors: mall ? [W / 2] : [W * 0.3, W * 0.7], fsill: 0.4, fhead: 3.6, fpitch: 5.5, fwid: 4.2, sideWin: false });
  // franja marrón y blanca (como la referencia) y letras sobre la cubierta
  b.box(-0.06, -0.14, W + 0.06, 0.3, 3.8, 5.6, 0x9a6140); b.box(-0.06, -0.15, W + 0.06, 0.3, 5.6, 7.0, 0xf7f6f4);
  const sw = Math.min(W - 2, 9); if (!mall) b.sign('out', -0.2, (W - sw) / 2, (W + sw) / 2, 7.9, 7.9 + sw / 5.1, 'carrefour', SG.carrefour());
  if (!mall) for (let k = 0; k < 4; k++) { b.box(2 + k * ((W - 4) / 3) - 0.1, -0.1, 2 + k * ((W - 4) / 3) + 0.1, 0.1, 7.35, 10.2, 0xd8dade); } // mástiles
  if (!mall) { b.box(1, -2.5, W - 1, 0.3, 6.6, 6.75, 0xe6e8ea); carts(b, 3, -2, 5); } // cubierta de acceso
  for (let r = 0; r < Math.floor((D - 18) / 5); r++) b.shelfRow(3, W - 3, 12 + r * 5, 0.9, 2.4, 0xd8dce1, CANDY);
  b.shelfRow(0.8, W - 0.8, D - 1.3, 0.9, 3.0, 0xd8dce1, CANDY);
  checkouts(b, 2.4, Math.max(3, Math.floor((W - 6) / 4)), 3, W - 3);
  // góndolas frutas y verduras
  for (let k = 0; k < 5; k++) { b.solid(4 + k * 3.4, 7.0, 6.4 + k * 3.4, 8.2, 0.25, 0.9, 0x8a5a2f); for (let q = 0; q < 6; q++) b.box(4.1 + k * 3.4 + q * 0.38, 7.1, 4.4 + k * 3.4 + q * 0.38, 8.1, 0.9, 1.15, [0xd22a2a, 0x39a85a, 0xf2b01a, 0xe8791f, 0x8a3fb5][(k + q) % 5]); }
  b.lights(S.iu0 + 2, S.iv0 + 2, S.iu1 - 2, S.iv1 - 2, S.H, 5, 4);
}
