// Paseo Libertad (Sector 1): galería techada con UNA entrada al sur, 8 locales pegados con puerta única hacia el pasillo central.
import * as SG from './signs.js';
import { labelMat } from './core.js';
import { shell } from './shell.js';
import * as SH from './shops.js';
import * as FD from './food.js';
import * as BR from './brands.js';

// nombre, número de local y logo (material, relación de aspecto ancho/alto)
const dobles = () => SG.textSign('DobleM', '#111214', '#ffd400', { w: 768, h: 256, sub: 'ZAPATILLAS', subFg: '#fff' });
const cda = () => SG.textSign('CENTRO DE ATENCIÓN', '#8c1a1f', '#fff', { w: 1024, h: 256 });
export const LOGOS = {
  kfc: { n: 1, name: 'KFC', mat: SG.kfc, asp: 1 }, zapatillas: { n: 2, name: 'Zapatillas DobleM', mat: dobles, asp: 3 }, mcdonalds: { n: 3, name: "McDonald's", mat: SG.mcd, asp: 1 },
  mckio: { n: 4, name: 'McKio', mat: SG.mckio, asp: 4 }, starbucks: { n: 5, name: 'Starbucks', mat: SG.starbucks, asp: 1 }, centro_atencion: { n: 6, name: 'Centro de Atención', mat: cda, asp: 4 },
  wendys: { n: 0, name: "Wendy's", mat: SG.wendys, asp: 4 }, grido: { n: 0, name: 'Grido', mat: SG.grido, asp: 1024 / 420 }, farmacity: { n: 0, name: 'Farmacity', mat: SG.farmacity, asp: 4 }, marathon: { n: 0, name: 'Marathon', mat: SG.marathon, asp: 1024 / 200 },
  dia: { n: 0, name: 'Día', mat: SG.dia, asp: 4 / 3 }, mostaza: { n: 0, name: 'Mostaza', mat: SG.mostaza, asp: 1024 / 220 }, subway: { n: 0, name: 'Subway', mat: SG.subway, asp: 4 }, havanna: { n: 0, name: 'Havanna', mat: SG.havanna, asp: 4 }, musimundo: { n: 0, name: 'Musimundo', mat: SG.musimundo, asp: 4 }, tucu: { n: 0, name: 'Heladería Tucu', mat: SG.tucu, asp: 1024 / 320 },
  freddo: { n: 0, name: 'Freddo', mat: SG.freddo, asp: 1024 / 420 }, fravega: { n: 0, name: 'Frávega', mat: SG.fravega, asp: 4 }, chango: { n: 0, name: 'ChangoMâs', mat: SG.chango, asp: 1024 / 360 }, coto: { n: 0, name: 'Coto', mat: SG.coto, asp: 1024 / 300 }, cine: { n: 0, name: 'Cine Libertad', mat: SG.cineLogo, asp: 1024 / 420 },
  municipalidad: { n: 7, name: 'Municipalidad de Friveka', mat: SG.municipal, asp: 400 / 480 }, carrefour: { n: 8, name: 'Carrefour', mat: SG.carrefour, asp: 5.1 },
};

for (const [k, nm, bg, fg] of [['burgerking', 'BURGER KING', '#d62300', '#f5c542'], ['libreria', 'Librería El Lapacho', '#2d6a3a', '#ffffff'], ['optica', 'Óptica Friveka', '#0f6a8a', '#ffffff'], ['calzados', 'Calzados Friveka', '#222222', '#f2c230'], ['cafe_aire', 'Café del Aire', '#4a7fb5', '#ffffff']]) if (!LOGOS[k]) LOGOS[k] = { n: 0, name: nm, mat: () => SG.textSign(nm, bg, fg, { w: 1024, h: 256 }), asp: 4 };
// placa sobre la puerta: logo claro + "LOCAL n" (pequeña, hacia el pasillo)
export function plate(b, du, kind, n) {
  const L = LOGOS[kind], hL = 1.5, wL = Math.min(6.5, L.asp * hL), Wp = wL + 0.4, u0 = du - Wp / 2;
  b.box(u0, -0.42, u0 + Wp, -0.04, 2.9, 4.7, 0x1c1f26);
  b.sign('out', -0.45, u0 + 0.2, u0 + 0.2 + wL, 3.05, 3.05 + hL, 'pl_' + kind, L.mat());
  // número de local: chico, al lado de la puerta
  const nu = du + (kind === 'carrefour' ? 2.6 : 2.0);
  b.sign('out', -0.06, nu, nu + 0.9, 1.5, 1.85, 'lc' + n, SG.textSign('LOCAL ' + n, '#2a2d34', '#f2f2f2', { w: 256, h: 112 }));
}
const PROMOS = { kfc: ['2x1 EN BALDE', 'Martes y jueves'], zapatillas: ['2da UNIDAD -50%', 'Zapatillas seleccionadas'], mcdonalds: ['COMBO FAMILIAR -30%', 'Toda la semana'], mckio: ['3 SNACKS x $1000', 'Llevando el combo'], starbucks: ['CAFÉ + MEDIALUNA', 'De regalo hasta las 11 hs'], centro_atencion: ['TRÁMITES SIN FILA', 'Sacá turno en el local'], municipalidad: ['TASAS -15%', 'Pagando en término'], carrefour: ['10% OFF MIÉRCOLES', 'Con tarjeta Friveka'], wendys: ['COMBO TRIPLE -25%', 'Solo esta semana'], grido: ['KILO DE HELADO -20%', 'Jueves y viernes'], farmacity: ['3x2 EN PERFUMERÍA', 'Y 15% con la tarjeta'], marathon: ['2da UNIDAD -40%', 'Ropa deportiva'] };
const PCOL = { kfc: '#d3202b', zapatillas: '#111214', mcdonalds: '#c8102e', mckio: '#e8402a', starbucks: '#00704a', centro_atencion: '#8c1a1f', municipalidad: '#12284f', carrefour: '#1a4f9c', wendys: '#e2203d', grido: '#1d3f9b', farmacity: '#2e9a3f', marathon: '#17171a' };
function promo(b, kind, u, v) {
  const [t, sub] = PROMOS[kind]; const m = SG.textSign(t, PCOL[kind], '#ffffff', { w: 512, h: 384, sub, subFg: '#ffe9a8' });
  b.solid(u - 0.06, v - 0.06, u + 0.06, v + 0.06, 0.25, 1.0, 0x2d2f33); b.box(u - 0.8, v - 0.05, u + 0.8, v + 0.05, 1.0, 2.2, 0x1f2023);
  b.sign('out', v - 0.06, u - 0.75, u + 0.75, 1.05, 2.15, 'pr_' + kind, m); b.sign('in', v + 0.06, u - 0.75, u + 0.75, 1.05, 2.15, 'pr_' + kind, m);
}

// ---- locales ----
export function local(b, s) {
  const k = s.kind, W = b.W, D = b.D;
  if (k === 'kfc' || k === 'mcdonalds' || k === 'starbucks' || k === 'mostaza') FD.fastfood(b, k, true);
  else if (k === 'mckio') SH.mckio(b, true);
  else if (k === 'carrefour') SH.carrefour(b, true);
  else if (BR.BRAND_KINDS.has(k)) BR.brand(b, s);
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
  plate(b, s.doorU ?? W / 2, k, s.n ?? LOGOS[k].n);
}

// ---- cartel de directorio (todos los logos y su número de local) ----
function directory(key, locals) {
  return labelMat('paseoDir' + key, 1536, 512, (g, w, h) => {
    g.fillStyle = '#16181d'; g.fillRect(0, 0, w, h); g.fillStyle = '#c1272d'; g.fillRect(0, 0, w, 84);
    g.fillStyle = '#fff'; g.font = 'bold 54px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('DIRECTORIO · PASEO LIBERTAD', w / 2, 44);
    const order = locals.map(([k, n]) => ({ ...LOGOS[k], n })).sort((a, b) => a.n - b.n);
    order.forEach((L, i) => {
      const col = i % 4, row = Math.floor(i / 4), cw = w / 4, ch = (h - 84) / Math.ceil(order.length / 4), x = col * cw, y = 84 + row * ch;
      g.fillStyle = '#f4f2ec'; g.fillRect(x + 10, y + 10, cw - 20, ch - 20);
      const img = L.mat().map.image, bw = 230, bh = 130, sc = Math.min(bw / img.width, bh / img.height); const dw = img.width * sc, dh = img.height * sc;
      g.drawImage(img, x + cw / 2 + 20 - dw / 2, y + 24 + (bh - dh) / 2, dw, dh);
      g.fillStyle = '#c1272d'; g.beginPath(); g.arc(x + 70, y + 100, 46, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = 'bold 60px Arial'; g.fillText(String(L.n), x + 70, y + 102);
      g.fillStyle = '#16181d'; g.font = 'bold 30px Arial'; g.fillText('LOCAL ' + L.n + ' · ' + L.name, x + cw / 2, y + ch - 42, cw - 30);
    });
  });
}

// ---- el edificio del Paseo (Sector 1 y 2): una sola entrada al sur, locales pegados con puerta hacia el pasillo ----
export function paseo(b, s) {
  const W = b.W, D = b.D, H = 12, t = 0.4, EW = s.cut ? s.cut[0] - b.x0 : W, CV = s.cut ? b.z1 - s.cut[1] : 0, gap = s.gap || null;
  const stores = s.stores || [], west = stores.filter(q => q[4] === 'E'), east = stores.filter(q => q[4] === 'W');
  const c0 = Math.max(...west.map(q => q[2])) - b.x0, c1 = Math.min(...east.map(q => q[0])) - b.x0, ue = (c0 + c1) / 2, wallc = 0xdcd8cf, red = 0xb2232a;
  const parts = CV ? [[0, 0, EW, CV], [0, CV, W, D]] : [[0, 0, W, D]];
  b.flat(c0, 0, c1, D, 0.25, 'tile', [1.06, 1.04, 1.0]); b.flat(ue - 7, 0, ue + 7, D - 14, 0.26, 'tile', [1.25, 0.82, 0.82]);
  for (const [a, c, d, e] of parts) { b.flat(a, c, d, e, H, 'ceil', [1, 1, 1], { down: true }); b.box(a, c, d, e, H, H + 0.4, 0xc8cbd0); }
  for (let v = 10; v < D - 10; v += 20) b.box(c0 + 7, v, c1 - 7, v + 6, H - 0.05, H, 0xcfeaff);
  b.lights(c0 + 4, 4, c1 - 4, D - 2, H, 14, 9, 2);
  const mid = [[ue - 7, ue + 7, 0, 5.6, 'door'], [ue - 21, ue - 7, 0.4, 5.6, 'glass'], [ue + 7, ue + 21, 0.4, 5.6, 'glass']];
  b.wall('u', t / 2, 0, EW, H, t, wallc, mid); b.wall('u', D - t / 2, 0, W, H, t, wallc); b.wall('v', t / 2, 0, D, H, t, wallc);
  if (CV) { b.wall('v', EW - t / 2, 0, CV, H, t, wallc); b.wall('u', CV, EW - t, W, H, t, wallc); b.wall('v', W - t / 2, CV, D, H, t, wallc); }
  else if (gap) b.wall('v', W - t / 2, gap[1], D, H, t, wallc); else b.wall('v', W - t / 2, 0, D, H, t, wallc);
  b.box(0, -0.06, EW, 0.1, 6.0, 7.2, red); b.box(-0.06, 0, 0.1, D, 6.0, 7.2, red); b.box(0, D - 0.1, W, D + 0.06, 6.0, 7.2, red);
  if (CV) { b.box(EW - 0.1, 0, EW + 0.06, CV, 6.0, 7.2, red); b.box(EW, CV - 0.06, W, CV + 0.1, 6.0, 7.2, red); b.box(W - 0.1, CV, W + 0.06, D, 6.0, 7.2, red); } else b.box(W - 0.1, gap ? gap[1] : 0, W + 0.06, D, 6.0, 7.2, red);
  b.box(ue - 12, -3.2, ue + 12, 0.2, 5.8, 6.2, red); b.solid(ue - 12, -3.2, ue - 11.4, -2.6, 0.1, 5.8, 0xe8e6e0); b.solid(ue + 11.4, -3.2, ue + 12, -2.6, 0.1, 5.8, 0xe8e6e0);
  b.sign('out', -0.12, ue - 7.5, ue + 7.5, 6.6, 6.6 + 15 * 420 / 1024, 'paseoSign', SG.paseo());
  b.flat(-2, -26, EW + 2, 0, 0.07, 'pave', [1, 1, 1]);
  // postes con los logos (carteles gigantes: afuera)
  const slots = []; for (let u = 12; u < ue - 15; u += 22) slots.push(u); for (let u = ue + 25; u < EW - 6; u += 22) slots.push(u);
  (s.locals || []).forEach(([k], i) => { const u = slots[i]; if (u === undefined) return; const L = LOGOS[k], hh = 4.6, ww = Math.min(8, L.asp * hh), v = -14; b.solid(u - 0.25, v - 0.25, u + 0.25, v + 0.25, 0.07, 7.2, 0x2d2f33); b.box(u - ww / 2 - 0.2, v - 0.3, u + ww / 2 + 0.2, v + 0.3, 7.2, 7.2 + hh + 0.4, 0x1f2023); b.sign('out', v - 0.32, u - ww / 2, u + ww / 2, 7.4, 7.4 + hh, 'pl_' + k, L.mat()); b.sign('in', v + 0.32, u - ww / 2, u + ww / 2, 7.4, 7.4 + hh, 'pl_' + k, L.mat()); });
  // mobiliario (carril central libre)
  const dv = (q) => b.z1 - (q[1] + q[3]) / 2, near = (arr, v) => arr.some(q => Math.abs(dv(q) - v) < 4.5), fv = (D > 200 ? 55 : 45);
  b.solid(ue - 5, fv, ue + 5, fv + 10, 0.25, 0.9, 0xc9c3b6); b.flat(ue - 4, fv + 1, ue + 4, fv + 9, 0.95, 'tile', [0.4, 0.7, 1.1]); b.solid(ue - 0.6, fv + 4.4, ue + 0.6, fv + 5.6, 0.95, 3.4, 0xd8d2c4);
  for (let v = 14; v < D - 30; v += 16) {
    if (!near(west, v)) { b.solid(c0 + 4, v, c0 + 7, v + 3, 0.25, 0.7, 0x6a4a2c); b.box(c0 + 4.2, v + 0.2, c0 + 6.8, v + 2.8, 0.7, 2.2, 0x3f8a52); }
    if (!near(east, v + 8)) { b.solid(c1 - 8, v + 8, c1 - 5, v + 11, 0.25, 0.7, 0x6a4a2c); b.box(c1 - 7.8, v + 8.2, c1 - 5.2, v + 10.8, 0.7, 2.2, 0x3f8a52); }
    if (!near(west, v + 8)) b.solid(c0 + 13, v + 8, c0 + 15, v + 11, 0.25, 0.5, 0x9a6a3a);
    if (!near(east, v)) b.solid(c1 - 15, v, c1 - 13, v + 3, 0.25, 0.5, 0x9a6a3a);
  }
  for (let v = 100; v < 140; v += 8) for (const u of [c0 + 15, c1 - 17]) b.table(u, v, 1.0, 0.9, 0.75, 0xe9e5dc, 0x303236, 4, 0xd3202b);
  // carteles de promoción
  for (const q of stores) { const k = q[5]; if (!PROMOS[k]) continue; promo(b, k, q[4] === 'E' ? c0 + 10 : c1 - 10, dv(q) + 6); }
  // directorio al fondo del pasillo
  b.sign('out', D - t - 0.05, ue - 12, ue + 12, 3.0, 11.0, 'paseoDir' + s.key, directory(s.key, s.locals || []));
  b.box(ue - 12.5, D - t - 0.03, ue + 12.5, D - t, 2.8, 11.2, 0x16181d);
}
