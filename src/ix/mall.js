// Paseo Libertad (Sector 1): galería techada con UNA entrada al sur, 8 locales pegados con puerta única hacia el pasillo central.
import * as SG from './signs.js';
import { labelMat } from './core.js';
import { shell } from './shell.js';
import * as SH from './shops.js';
import * as FD from './food.js';

// nombre, número de local y logo (material, relación de aspecto ancho/alto)
const dobles = () => SG.textSign('DobleM', '#111214', '#ffd400', { w: 768, h: 256, sub: 'ZAPATILLAS', subFg: '#fff' });
const cda = () => SG.textSign('CENTRO DE ATENCIÓN', '#8c1a1f', '#fff', { w: 1024, h: 256 });
export const LOGOS = {
  kfc: { n: 1, name: 'KFC', mat: SG.kfc, asp: 1 }, zapatillas: { n: 2, name: 'Zapatillas DobleM', mat: dobles, asp: 3 }, mcdonalds: { n: 3, name: "McDonald's", mat: SG.mcd, asp: 1 },
  mckio: { n: 4, name: 'McKio', mat: SG.mckio, asp: 4 }, starbucks: { n: 5, name: 'Starbucks', mat: SG.starbucks, asp: 1 }, centro_atencion: { n: 6, name: 'Centro de Atención', mat: cda, asp: 4 },
  municipalidad: { n: 7, name: 'Municipalidad de Friveka', mat: SG.municipal, asp: 400 / 480 }, carrefour: { n: 8, name: 'Carrefour', mat: SG.carrefour, asp: 5.1 },
};

// placa sobre la puerta: logo claro + "LOCAL n" (pequeña, hacia el pasillo)
function plate(b, du, kind) {
  const L = LOGOS[kind], hL = 1.5, wL = Math.min(6.5, L.asp * hL), Wp = wL + 0.4, u0 = du - Wp / 2;
  b.box(u0, -0.42, u0 + Wp, -0.04, 2.9, 4.7, 0x1c1f26);
  b.sign('out', -0.45, u0 + 0.2, u0 + 0.2 + wL, 3.05, 3.05 + hL, 'pl_' + kind, L.mat());
  // número de local: chico, al lado de la puerta
  const nu = du + (kind === 'carrefour' ? 2.6 : 2.0);
  b.sign('out', -0.06, nu, nu + 0.9, 1.5, 1.85, 'lc' + L.n, SG.textSign('LOCAL ' + L.n, '#2a2d34', '#f2f2f2', { w: 256, h: 112 }));
}
const PROMOS = { kfc: ['2x1 EN BALDE', 'Martes y jueves'], zapatillas: ['2da UNIDAD -50%', 'Zapatillas seleccionadas'], mcdonalds: ['COMBO FAMILIAR -30%', 'Toda la semana'], mckio: ['3 SNACKS x $1000', 'Llevando el combo'], starbucks: ['CAFÉ + MEDIALUNA', 'De regalo hasta las 11 hs'], centro_atencion: ['TRÁMITES SIN FILA', 'Sacá turno en el local'], municipalidad: ['TASAS -15%', 'Pagando en término'], carrefour: ['10% OFF MIÉRCOLES', 'Con tarjeta Friveka'] };
const PCOL = { kfc: '#d3202b', zapatillas: '#111214', mcdonalds: '#c8102e', mckio: '#e8402a', starbucks: '#00704a', centro_atencion: '#8c1a1f', municipalidad: '#12284f', carrefour: '#1a4f9c' };
function promo(b, kind, u, v) {
  const [t, sub] = PROMOS[kind]; const m = SG.textSign(t, PCOL[kind], '#ffffff', { w: 512, h: 384, sub, subFg: '#ffe9a8' });
  b.solid(u - 0.06, v - 0.06, u + 0.06, v + 0.06, 0.25, 1.0, 0x2d2f33); b.box(u - 0.8, v - 0.05, u + 0.8, v + 0.05, 1.0, 2.2, 0x1f2023);
  b.sign('out', v - 0.06, u - 0.75, u + 0.75, 1.05, 2.15, 'pr_' + kind, m); b.sign('in', v + 0.06, u - 0.75, u + 0.75, 1.05, 2.15, 'pr_' + kind, m);
}

// ---- locales ----
export function local(b, s) {
  const k = s.kind, W = b.W, D = b.D;
  if (k === 'kfc' || k === 'mcdonalds' || k === 'starbucks') FD.fastfood(b, k, true);
  else if (k === 'mckio') SH.mckio(b, true);
  else if (k === 'carrefour') SH.carrefour(b, true);
  else {
    const cfg = { municipalidad: { wall: 0xe9e6de, trim: 0x12284f, floor: 'tile' }, centro_atencion: { wall: 0xe8e1d8, trim: 0x8c1a1f, floor: 'tile' }, zapatillas: { wall: 0xf1f1ef, trim: 0x111214, floor: 'wood' } }[k];
    const S = shell(b, { H: 4.6, wall: cfg.wall, trim: cfg.trim, floor: cfg.floor, doorW: 2.6, doorU: W / 2, fsill: 0.2, fhead: 3.4, fpitch: 5, fwid: 4.2, sideWin: false, roof: 0xcfd2d6, parapet: 0.4 });
    b.lights(S.iu0 + 1.5, S.iv0 + 1.5, S.iu1 - 1.5, S.iv1 - 1.5, S.H, 3.8, 3.6);
    if (k === 'zapatillas') {
      for (const u of [0.4, W - 1.2]) for (let v = 3; v < D - 3; v += 1.3) { b.solid(u, v, u + 0.8, v + 1.1, 0.25, 2.2, 0xf4f4f2); for (let y = 0.6; y < 2.1; y += 0.5) b.box(u + (u < 2 ? 0.8 : -0.15), v + 0.15, u + (u < 2 ? 0.95 : 0), v + 0.95, y, y + 0.22, [0xe63946, 0xffd400, 0x2e6fd6, 0x111111, 0xffffff][Math.floor(b.R('z' + u + v + y) * 5)]); }
      for (let v = 6; v < D - 6; v += 6) { b.solid(W / 2 - 1.2, v, W / 2 + 1.2, v + 1.2, 0.25, 0.7, 0x2a2b2f); b.box(W / 2 - 1, v + 0.2, W / 2 + 1, v + 1.0, 0.7, 0.9, 0xffd400); }
      b.solid(W / 2 - 3, D - 3, W / 2 + 3, D - 2, 0.25, 1.1, 0x111214);
    } else {
      const chair = k === 'municipalidad' ? 0x12284f : 0x8c1a1f;
      b.solid(2, D - 4, W - 2, D - 3, 0.25, 1.1, k === 'municipalidad' ? 0x2a4a80 : 0xb34a4a);
      for (let u = 3.5; u < W - 3; u += 4) { b.box(u - 0.5, D - 3, u + 0.5, D - 2.4, 1.1, 1.6, 0x25272b); }
      for (let r = 0; r < 3; r++) for (let u = 2.5; u < W - 2.5; u += 1.0) b.chair(u, 7 + r * 3.2, chair);
      b.solid(W - 2.4, 3, W - 1.4, 4, 0.25, 1.6, 0x25272b);
      b.sign('out', D - 0.45, W / 2 - 3, W / 2 + 3, 2.2, 3.8, 'in_' + k, LOGOS[k].mat());
    }
  }
  plate(b, s.doorU ?? W / 2, k);
}

// ---- cartel de directorio (todos los logos y su número de local) ----
function directory() {
  return labelMat('paseoDir', 1536, 512, (g, w, h) => {
    g.fillStyle = '#16181d'; g.fillRect(0, 0, w, h); g.fillStyle = '#c1272d'; g.fillRect(0, 0, w, 84);
    g.fillStyle = '#fff'; g.font = 'bold 54px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('DIRECTORIO · PASEO LIBERTAD', w / 2, 44);
    const order = Object.values(LOGOS).sort((a, b) => a.n - b.n);
    order.forEach((L, i) => {
      const col = i % 4, row = Math.floor(i / 4), cw = w / 4, ch = (h - 84) / 2, x = col * cw, y = 84 + row * ch;
      g.fillStyle = '#f4f2ec'; g.fillRect(x + 10, y + 10, cw - 20, ch - 20);
      const img = L.mat().map.image, bw = 230, bh = 130, sc = Math.min(bw / img.width, bh / img.height); const dw = img.width * sc, dh = img.height * sc;
      g.drawImage(img, x + cw / 2 + 20 - dw / 2, y + 24 + (bh - dh) / 2, dw, dh);
      g.fillStyle = '#c1272d'; g.beginPath(); g.arc(x + 70, y + 100, 46, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = 'bold 60px Arial'; g.fillText(String(L.n), x + 70, y + 102);
      g.fillStyle = '#16181d'; g.font = 'bold 30px Arial'; g.fillText('LOCAL ' + L.n + ' · ' + L.name, x + cw / 2, y + ch - 42, cw - 30);
    });
  });
}

// ---- el edificio del Paseo ----
export function paseo(b, s) {
  const W = b.W, D = b.D, H = 12, t = 0.4; const EW = s.cut ? s.cut[0] - b.x0 : W, CV = s.cut ? b.z1 - s.cut[1] : 0;
  const ue = 151, wallc = 0xdcd8cf, red = 0xb2232a;
  const parts = CV ? [[0, 0, EW, CV], [0, CV, W, D]] : [[0, 0, W, D]];
  // piso y cielorraso del hall (los locales traen su propio piso)
  b.flat(117.5, 0, 184, D, 0.25, 'tile', [1.06, 1.04, 1.0]); b.flat(144, 0, 158, D - 14, 0.26, 'tile', [1.25, 0.82, 0.82]);
  for (const [a, c, d, e] of parts) { b.flat(a, c, d, e, H, 'ceil', [1, 1, 1], { down: true }); b.box(a, c, d, e, H, H + 0.4, 0xc8cbd0); }
  b.box(0, 0, EW, 0.5, H + 0.4, H + 1.0, wallc);
  for (let v = 10; v < D - 10; v += 20) b.box(125, v, 177, v + 6, H - 0.05, H, 0xcfeaff); // claraboyas
  b.lights(122, 4, 180, D - 2, H, 14, 9, 2);
  // muros exteriores macizos (sin puertas salvo la única entrada sur)
  const mid = [[ue - 7, ue + 7, 0, 5.6, 'door'], [ue - 21, ue - 7, 0.4, 5.6, 'glass'], [ue + 7, ue + 21, 0.4, 5.6, 'glass']];
  b.wall('u', t / 2, 0, EW, H, t, wallc, mid); b.wall('u', D - t / 2, 0, W, H, t, wallc);
  b.wall('v', t / 2, 0, D, H, t, wallc);
  if (CV) { b.wall('v', EW - t / 2, 0, CV, H, t, wallc); b.wall('u', CV, EW - t, W, H, t, wallc); b.wall('v', W - t / 2, CV, D, H, t, wallc); } else b.wall('v', W - t / 2, 0, D, H, t, wallc);
  b.box(0, -0.06, EW, 0.1, 6.0, 7.2, red); b.box(-0.06, 0, 0.1, D, 6.0, 7.2, red); b.box(0, D - 0.1, W, D + 0.06, 6.0, 7.2, red);
  if (CV) { b.box(EW - 0.1, 0, EW + 0.06, CV, 6.0, 7.2, red); b.box(EW, CV - 0.06, W, CV + 0.1, 6.0, 7.2, red); b.box(W - 0.1, CV, W + 0.06, D, 6.0, 7.2, red); }
  // entrada: marquesina roja y cartel grande Paseo LIBERTAD (afuera)
  b.box(ue - 12, -3.2, ue + 12, 0.2, 5.8, 6.2, red); b.solid(ue - 12, -3.2, ue - 11.4, -2.6, 0.1, 5.8, 0xe8e6e0); b.solid(ue + 11.4, -3.2, ue + 12, -2.6, 0.1, 5.8, 0xe8e6e0);
  b.sign('out', -0.12, ue - 7.5, ue + 7.5, 6.6, 6.6 + 15 * 420 / 1024, 'paseoSign', SG.paseo());
  // explanada y estacionamiento frente a la entrada
  b.flat(-2, -26, EW + 2, 0, 0.07, 'pave', [1, 1, 1]);
  // carteles gigantes afuera: postes con los logos
  const poles = [['kfc', 12], ['mcdonalds', 40], ['starbucks', 68], ['carrefour', 100], ['mckio', 126], ['zapatillas', 180], ['centro_atencion', 204], ['municipalidad', 228]];
  for (const [k, u] of poles) { const L = LOGOS[k], hh = 4.6, ww = Math.min(8, L.asp * hh), v = -14; b.solid(u - 0.25, v - 0.25, u + 0.25, v + 0.25, 0.07, 7.2, 0x2d2f33); b.box(u - ww / 2 - 0.2, v - 0.3, u + ww / 2 + 0.2, v + 0.3, 7.2, 7.2 + hh + 0.4, 0x1f2023); b.sign('out', v - 0.32, u - ww / 2, u + ww / 2, 7.4, 7.4 + hh, 'pl_' + k, L.mat()); b.sign('in', v + 0.32, u - ww / 2, u + ww / 2, 7.4, 7.4 + hh, 'pl_' + k, L.mat()); }
  // mobiliario del pasillo, dejando libre el carril central (u 144–158)
  const doors = { w: [2466 - 2434.2, 2466 - 2371.0, 2466 - 2297.7], e: [2466 - 2383.5, 2466 - 2407.2, 2466 - 2430.7, 2466 - 2454.2, 2466 - 2313.8] };
  const near = (arr, v) => arr.some(d => Math.abs(d - v) < 4.5);
  b.solid(146, 55, 156, 65, 0.25, 0.9, 0xc9c3b6); b.flat(147, 56, 155, 64, 0.95, 'tile', [0.4, 0.7, 1.1]); b.solid(150.4, 59.4, 151.6, 60.6, 0.95, 3.4, 0xd8d2c4);
  for (let v = 14; v < D - 30; v += 16) {
    if (!near(doors.w, v)) { b.solid(122, v, 125, v + 3, 0.25, 0.7, 0x6a4a2c); b.box(122.2, v + 0.2, 124.8, v + 2.8, 0.7, 2.2, 0x3f8a52); }
    if (!near(doors.e, v + 8)) { b.solid(176, v + 8, 179, v + 11, 0.25, 0.7, 0x6a4a2c); b.box(176.2, v + 8.2, 178.8, v + 10.8, 0.7, 2.2, 0x3f8a52); }
    if (!near(doors.w, v + 8)) b.solid(131, v + 8, 133, v + 11, 0.25, 0.5, 0x9a6a3a);
    if (!near(doors.e, v)) b.solid(169, v, 171, v + 3, 0.25, 0.5, 0x9a6a3a);
  }
  for (let v = 100; v < 140; v += 8) for (const u of [133, 167]) b.table(u, v, 1.0, 0.9, 0.75, 0xe9e5dc, 0x303236, 4, 0xd3202b);
  // carteles promocionales chicos (de a dos caras) cerca de cada local
  for (const [k, v] of [['kfc', 2466 - 2434.2 + 7], ['mcdonalds', 2466 - 2371 + 7], ['starbucks', 2466 - 2297.7 + 7]]) promo(b, k, 128, v);
  for (const [k, v] of [['zapatillas', 2466 - 2454.2 + 6], ['mckio', 2466 - 2430.7 + 6], ['centro_atencion', 2466 - 2407.2 + 6], ['municipalidad', 2466 - 2383.5 + 6], ['carrefour', 2466 - 2313.8 + 7]]) promo(b, k, 174, v);
  // directorio con todos los logos y su número de local, al fondo del pasillo
  b.sign('out', D - t - 0.05, 139, 163, 3.0, 11.0, 'paseoDir', directory());
  b.box(138.5, D - t - 0.03, 163.5, D - t, 2.8, 11.2, 0x16181d);
}
