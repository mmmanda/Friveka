// Carteles y logos dibujados con canvas (réplicas estilizadas de las referencias: assets/ref/*)
import { labelMat } from './core.js';

const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const star = (g, cx, cy, R, r, n = 5, rot = -Math.PI / 2) => { g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = rot + i * Math.PI / n, d = i % 2 ? r : R; g.lineTo(cx + Math.cos(a) * d, cy + Math.sin(a) * d); } g.closePath(); };
function fit(g, text, font, maxW, size) { // achica la letra hasta que entre
  let s = size; do { g.font = font.replace('{s}', s + 'px'); if (g.measureText(text).width <= maxW) break; s -= 2; } while (s > 10); return s;
}

export function textSign(text, bg, fg, { w = 1024, h = 256, font = 'bold {s} Arial, sans-serif', sub = '', subFg, border, italic = false } = {}) {
  return labelMat('t:' + text + bg + fg + sub, w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h); if (border) { g.strokeStyle = border; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); }
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; const f = (italic ? 'italic ' : '') + font; const sz = fit(g, text, f, w * 0.92, sub ? h * 0.5 : h * 0.62); g.font = f.replace('{s}', sz + 'px'); g.fillText(text, w / 2, sub ? h * 0.42 : h / 2);
    if (sub) { g.fillStyle = subFg || fg; const s2 = fit(g, sub, 'bold {s} Arial', w * 0.9, h * 0.22); g.font = 'bold ' + s2 + 'px Arial'; g.fillText(sub, w / 2, h * 0.8); }
  });
}
export const open25 = () => labelMat('open25', 1024, 256, (g, w, h) => {
  g.fillStyle = '#e3202a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f2f2f2'; g.fillRect(0, 0, w, 10); g.fillRect(0, h - 10, w, 10);
  g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = 'italic 900 120px Arial Black, Arial';
  const wO = g.measureText('OPEN').width, wH = g.measureText('HS').width; const R = 104; const total = wO + 30 + R * 2 + 30 + wH + 60; let x = (w - total) / 2;
  g.fillText('OPEN', x, h * 0.5); x += wO + 30; const cx = x + R;
  g.fillStyle = '#ffd400'; g.beginPath(); g.arc(cx, h * 0.5, R + 12, 0, 7); g.fill(); g.fillStyle = '#1b4fb8'; g.beginPath(); g.arc(cx, h * 0.5, R, 0, 7); g.fill();
  g.fillStyle = '#ffd400'; for (let i = 0; i < 9; i++) { const a = Math.PI * 0.2 + i * (Math.PI * 0.6 / 8); star(g, cx + Math.cos(a) * (R - 16), h * 0.5 + Math.sin(a) * (R - 16), 10, 4.5); g.fill(); }
  g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = 'italic 900 90px Arial Black, Arial'; g.fillText('25', cx, h * 0.44);
  x += R * 2 + 30; g.textAlign = 'left'; g.font = 'italic 900 120px Arial Black, Arial'; g.fillStyle = '#fff'; g.fillText('HS', x, h * 0.5); x += wH + 12; g.fillStyle = '#ffd400'; g.fillText('!', x, h * 0.5);
  g.fillStyle = '#fff'; g.font = 'bold 30px Arial'; g.textAlign = 'right'; g.fillText('DRUGSTORES', w - 30, h * 0.9);
});
export const laanonima = () => labelMat('laanonima', 1024, 200, (g, w, h) => {
  g.fillStyle = '#f4f6f8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d47a3'; rr(g, 40, 30, 130, 140, 10); g.fill(); g.fillStyle = '#fff'; g.font = 'italic 900 100px Arial Black, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('LA', 105, 100);
  g.fillStyle = '#2a58bd'; g.textAlign = 'left'; g.font = 'italic 900 128px Arial Black, Arial'; g.fillText('LA ANÓNIMA', 200, 104);
});
export const tucuman = () => labelMat('tucuman', 1024, 300, (g, w, h) => {
  g.fillStyle = '#f7f7f4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c9c9c4'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
  // mascota (golosina amarilla con cara)
  g.save(); g.translate(120, 150); g.rotate(-0.15); g.fillStyle = '#f2c230'; g.beginPath(); g.moveTo(-60, -80); g.lineTo(60, -70); g.lineTo(50, 60); g.lineTo(-50, 70); g.closePath(); g.fill(); g.strokeStyle = '#8a6a10'; g.lineWidth = 5; g.stroke();
  g.fillStyle = '#d93a2b'; g.font = '900 64px Arial Black'; g.textAlign = 'center'; g.fillText('Tk', 0, 30); g.fillStyle = '#222'; g.beginPath(); g.arc(-18, -28, 6, 0, 7); g.arc(18, -28, 6, 0, 7); g.fill(); g.restore();
  g.fillStyle = '#2b2478'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = '900 120px Arial Black, Arial'; g.fillText('TUCUMAN', 250, 96); g.font = '900 100px Arial Black, Arial'; g.fillText('KIOSCO', 380, 196);
  g.fillStyle = '#2b2478'; g.font = 'italic 36px Georgia, serif'; g.textAlign = 'right'; g.fillText('Una Dulce Costumbre', w - 50, 268);
});
export const mostaza = () => labelMat('mostaza', 1024, 220, (g, w, h) => { g.fillStyle = '#d6232a'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '900 170px Arial Black, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Mostaza', w / 2, h / 2 + 6); });
export const mostazaPole = () => labelMat('mostazaPole', 256, 320, (g) => { g.fillStyle = '#1a1a1c'; g.fillRect(0, 0, 256, 320); g.fillStyle = '#d6232a'; g.beginPath(); g.arc(128, 120, 100, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 130px Arial Black'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('M', 128, 122); g.font = 'bold 44px Arial'; g.fillText('Auto24', 128, 270); }, {});
export const kfc = () => labelMat('kfc', 400, 400, (g) => {
  g.fillStyle = '#fff'; g.fillRect(0, 0, 400, 400); g.fillStyle = '#d3202b'; for (let i = 0; i < 5; i++) g.fillRect(i * 80, 0, 40, 400);
  g.fillStyle = '#fff'; rr(g, 40, 20, 320, 280, 20); g.fill(); g.fillStyle = '#d3202b'; g.fillRect(40, 20, 320, 22);
  // coronel estilizado
  g.fillStyle = '#f5f5f5'; g.beginPath(); g.arc(200, 150, 80, 0, 7); g.fill(); g.strokeStyle = '#222'; g.lineWidth = 5; g.stroke(); g.fillStyle = '#222'; g.fillRect(140, 115, 50, 12); g.fillRect(210, 115, 50, 12); g.fillRect(165, 190, 70, 16);
  g.fillStyle = '#d3202b'; g.beginPath(); g.moveTo(170, 232); g.lineTo(230, 232); g.lineTo(200, 262); g.closePath(); g.fill();
  g.fillStyle = '#fff'; g.fillRect(0, 310, 400, 90); g.fillStyle = '#d3202b'; g.fillRect(20, 320, 360, 70); g.fillStyle = '#fff'; g.font = '900 56px Arial Black'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('KFC', 200, 355);
});
export const kfcWide = () => labelMat('kfcWide', 512, 128, (g, w, h) => { g.fillStyle = '#2d2f34'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '900 90px Arial Black'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('KFC', w / 2, h / 2 + 4); });
export const mcd = () => labelMat('mcd', 512, 512, (g) => { // arcos dorados
  g.fillStyle = '#d4202b'; g.fillRect(0, 380, 512, 132); g.fillStyle = '#ffbc0d'; g.lineCap = 'round'; g.lineWidth = 62; g.strokeStyle = '#ffbc0d'; g.beginPath(); g.moveTo(96, 400); g.bezierCurveTo(70, 80, 250, 60, 256, 330); g.bezierCurveTo(262, 60, 442, 80, 416, 400); g.stroke();
  g.fillStyle = '#fff'; g.font = 'bold 56px Arial'; g.textAlign = 'center'; g.fillText("McDonald's", 256, 460);
}, {});
export const mcdArch = () => labelMat('mcdArch', 256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.strokeStyle = '#ffbc0d'; g.lineCap = 'round'; g.lineWidth = 36; g.beginPath(); g.moveTo(40, 220); g.bezierCurveTo(26, 30, 120, 24, 128, 170); g.bezierCurveTo(136, 24, 230, 30, 216, 220); g.stroke(); }, { alpha: true });
export const mcdName = () => labelMat('mcdName', 1024, 200, (g, w, h) => { g.fillStyle = '#2b2b2e'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'bold 130px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText("McDonald's", w / 2, h / 2 + 6); });
export const mccafe = () => labelMat('mccafe', 256, 128, (g, w, h) => { g.fillStyle = '#d4202b'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'italic bold 60px Georgia'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('McCafé', w / 2, h / 2); });
export const starbucks = () => labelMat('starbucks', 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); g.fillStyle = '#00704a'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(256, 256, 150, 0, 7); g.fill(); g.fillStyle = '#00704a'; g.beginPath(); g.arc(256, 256, 138, 0, 7); g.fill();
  g.fillStyle = '#fff'; g.beginPath(); g.arc(256, 256, 112, 0, 7); g.fill(); g.fillStyle = '#00704a'; g.font = 'bold 36px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < 18; i++) { const a = -Math.PI * 1.1 + i * 0.205, r = 196; g.save(); g.translate(256 + Math.cos(a) * r, 256 + Math.sin(a) * r); g.rotate(a + Math.PI / 2); g.fillStyle = '#fff'; g.fillText('STARBUCKS COFFEE'[i] || '·', 0, 0); g.restore(); }
  g.fillStyle = '#00704a'; g.beginPath(); g.arc(256, 230, 46, 0, 7); g.fill(); g.fillRect(190, 270, 132, 40); star(g, 256, 140, 22, 9); g.fill();
}, { alpha: true });
export const driveThru = () => labelMat('drive', 512, 128, (g, w, h) => { g.fillStyle = '#26282c'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'bold 54px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('DRIVE THRU  ➤', w / 2, h / 2); });
export const mckio = () => labelMat('mckio', 1024, 256, (g, w, h) => {
  g.fillStyle = '#e8402a'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b2f8a'; g.font = '900 150px Arial Black'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Mc', 180, 128); g.fillStyle = '#f7d21a'; g.fillText('K', 400, 128); g.fillStyle = '#1b2f8a'; g.fillText('io', 590, 128);
  g.save(); g.translate(540, 110); g.fillStyle = '#f7d21a'; g.fillRect(-20, -60, 50, 100); g.restore();
  g.fillStyle = '#fff'; g.font = 'bold 26px Arial'; g.textAlign = 'left'; g.fillText('SALDO VIRTUAL · FOTOCOPIAS · IMPRESIONES · GASEOSA', 30, 36); g.fillText('ART. ALMACÉN · GOLOSINAS · CIGARRILLOS', 30, 224);
});
export const carrefour = () => labelMat('carrefour', 1024, 200, (g, w, h) => {
  g.fillStyle = '#f6f7f9'; g.fillRect(0, 0, w, h); g.fillStyle = '#e1001a'; g.beginPath(); g.moveTo(40, 100); g.lineTo(130, 30); g.lineTo(130, 170); g.closePath(); g.fill();
  g.strokeStyle = '#0b3d91'; g.lineWidth = 34; g.beginPath(); g.arc(210, 100, 62, 0.6, Math.PI * 2 - 0.6, false); g.stroke(); g.fillStyle = '#0b3d91'; g.beginPath(); g.moveTo(265, 40); g.lineTo(330, 100); g.lineTo(265, 160); g.closePath(); g.fill();
  g.fillStyle = '#0b3d91'; g.font = 'bold 130px Arial'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('Carrefour', 350, 106);
});
export const paseo = () => labelMat('paseo', 1024, 420, (g, w, h) => {
  g.fillStyle = '#8c1a1f'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.font = 'italic 300px Georgia, serif'; g.textBaseline = 'alphabetic'; g.fillText('Paseo', w / 2, 270);
  g.font = '60px Georgia, serif'; g.letterSpacing = '24px'; g.fillText('LIBERTAD', w / 2 + 12, 340); g.letterSpacing = '0px'; g.font = 'italic 52px Georgia'; g.fillText('Friveka', w / 2, 400);
  g.strokeStyle = '#f2b81d'; g.lineWidth = 16; g.beginPath(); g.moveTo(200, 70); g.bezierCurveTo(130, 20, 100, 90, 190, 110); g.bezierCurveTo(250, 50, 300, 30, 280, 100); g.stroke();
});
export const logoGrad = (txt, c1, c2) => textSign(txt, c1, c2);
// póster/mural genérico
export const mural = (key, draw, w = 512, h = 256) => labelMat('m:' + key, w, h, draw);

// Logo de la Municipalidad de Ciudad de Friveka (escudo celeste/verde/azul marino con sol y "F")
export const municipal = () => labelMat('municipal', 400, 480, (g) => {
  g.clearRect(0, 0, 400, 480); const sh = (o) => { g.beginPath(); g.moveTo(200, 20 - o); g.lineTo(370 + o, 70 - o); g.lineTo(370 + o, 230); g.bezierCurveTo(370 + o, 340, 290, 410, 200, 455 + o); g.bezierCurveTo(110, 410, 30 - o, 340, 30 - o, 230); g.lineTo(30 - o, 70 - o); g.closePath(); };
  sh(12); g.fillStyle = '#12284f'; g.fill(); sh(0); g.save(); g.clip(); g.fillStyle = '#74c3ec'; g.fillRect(0, 0, 400, 480); g.fillStyle = '#3f9a57'; g.beginPath(); g.moveTo(-20, 300); g.quadraticCurveTo(200, 190, 420, 300); g.lineTo(420, 500); g.lineTo(-20, 500); g.fill();
  g.fillStyle = '#12284f'; g.beginPath(); g.moveTo(-20, 360); g.quadraticCurveTo(200, 270, 420, 360); g.lineTo(420, 500); g.lineTo(-20, 500); g.fill(); g.fillStyle = '#f6cf3a'; g.beginPath(); g.arc(200, 120, 34, 0, 7); g.fill(); g.restore();
  sh(0); g.strokeStyle = '#f6cf3a'; g.lineWidth = 6; g.stroke(); g.fillStyle = '#fff'; g.strokeStyle = '#12284f'; g.lineWidth = 5; g.font = 'italic 700 190px Georgia, serif'; g.textAlign = 'center'; g.strokeText('F', 200, 330); g.fillText('F', 200, 330);
  g.fillStyle = '#f6cf3a'; g.fillRect(60, 388, 280, 34); g.fillStyle = '#12284f'; g.font = 'bold 22px Arial'; g.fillText('MUNICIPALIDAD', 200, 412);
}, { alpha: true });

// ---------- Sector 2: marcas nuevas (réplicas estilizadas de assets/ref/*) ----------
export const dia = () => labelMat('dia', 400, 300, (g, w, h) => { g.fillStyle = '#d6252b'; rr(g, 4, 4, w - 8, h - 8, 18); g.fill(); g.fillStyle = '#fff'; g.font = '700 190px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Dia', w / 2, h / 2 + 6); });
export const wendys = () => labelMat('wendys', 1024, 256, (g, w, h) => { g.fillStyle = '#e2203d'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = 'italic 900 150px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText("Wendy's", w / 2 - 70, h / 2 + 8);
  const cx = w - 140, cy = h / 2; g.fillStyle = '#f4b183'; g.beginPath(); g.arc(cx, cy, 62, 0, 7); g.fill(); g.fillStyle = '#d8402a'; g.beginPath(); g.arc(cx, cy - 18, 64, Math.PI, 0); g.fill(); for (const s of [-1, 1]) { g.beginPath(); g.arc(cx + s * 66, cy + 20, 18, 0, 7); g.fill(); } g.fillStyle = '#fff'; g.fillRect(cx - 52, cy + 52, 104, 18); g.fillStyle = '#222'; for (const s of [-1, 1]) { g.beginPath(); g.arc(cx + s * 22, cy + 4, 6, 0, 7); g.fill(); } g.strokeStyle = '#7a2d1a'; g.lineWidth = 5; g.beginPath(); g.arc(cx, cy + 14, 22, 0.2, 2.9); g.stroke(); g.strokeStyle = '#fff'; g.lineWidth = 8; g.beginPath(); g.arc(cx, cy, 90, 0, 7); g.stroke(); });
export const grido = () => labelMat('grido', 1024, 420, (g, w, h) => { g.fillStyle = '#1d3f9b'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '900 230px "Arial Rounded MT Bold", Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('grido', w / 2, h * 0.4); g.strokeStyle = '#e2273a'; g.lineWidth = 30; g.lineCap = 'round'; g.beginPath(); g.moveTo(w * 0.2, h * 0.7); g.quadraticCurveTo(w / 2, h * 1.05, w * 0.8, h * 0.62); g.stroke(); });
export const farmacity = () => labelMat('farmacity', 1024, 256, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#2e9a3f'; rr(g, 30, 50, 150, 150, 26); g.fill(); g.fillStyle = '#fff'; g.fillRect(90, 70, 30, 110); g.fillRect(50, 110, 110, 30); g.fillStyle = '#e2312d'; g.font = 'italic bold 150px Arial, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('farmacity', 210, h / 2 + 6, 780); });
export const marathon = () => labelMat('marathon', 1024, 200, (g, w, h) => { g.fillStyle = '#17171a'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f4f4'; g.font = '700 160px "Arial Narrow", Impact, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('MARATHON', w / 2, h / 2 + 6, 960); });
export const mcpostres = () => labelMat('mcpostres', 512, 160, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); const c = ['#2a7fd4', '#e8559a', '#f08a1c', '#3aa85a', '#8e44ad', '#2a7fd4', '#e8559a']; g.font = 'bold 110px Arial Rounded MT Bold, Arial, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle'; let x = 30; 'postres'.split('').forEach((ch, i) => { g.fillStyle = c[i]; g.fillText(ch, x, h / 2 + 4); x += g.measureText(ch).width; }); });
// mascota "5" de Almacenes Joshua González (cartoon blanco y negro)
function five(g, cx, cy, s) { g.save(); g.translate(cx, cy); g.scale(s, s); g.lineJoin = 'round'; g.lineCap = 'round';
  g.lineWidth = 34; g.strokeStyle = '#000'; g.beginPath(); g.moveTo(60, -100); g.lineTo(-40, -100); g.lineTo(-52, -10); g.bezierCurveTo(10, -50, 80, -20, 80, 40); g.bezierCurveTo(80, 100, 10, 120, -50, 90); g.stroke();
  g.lineWidth = 16; g.strokeStyle = '#fff'; g.beginPath(); g.moveTo(60, -100); g.lineTo(-40, -100); g.lineTo(-52, -10); g.bezierCurveTo(10, -50, 80, -20, 80, 40); g.bezierCurveTo(80, 100, 10, 120, -50, 90); g.stroke();
  g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 6; for (const x of [10, 52]) { g.beginPath(); g.arc(x, 18, 15, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#000'; g.beginPath(); g.arc(x + 3, 20, 6, 0, 7); g.fill(); g.fillStyle = '#fff'; }
  g.strokeStyle = '#000'; g.lineWidth = 6; g.beginPath(); g.arc(32, 52, 18, 0.2, 2.9); g.stroke(); g.restore(); }
export const joshua = () => labelMat('joshua', 1024, 300, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.strokeStyle = '#000'; g.lineWidth = 14; g.strokeRect(10, 10, w - 20, h - 20); five(g, 150, h / 2, 0.8);
  g.fillStyle = '#000'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = 'bold 70px Arial Rounded MT Bold, Arial, sans-serif'; g.fillText('ALMACENES', 290, h * 0.3, 690); g.font = '900 100px Arial Rounded MT Bold, Arial Black, sans-serif'; g.fillText('JOSHUA', 290, h * 0.58, 700); g.fillText('GONZÁLEZ', 290, h * 0.84, 700); });
export const mascota5 = () => labelMat('mascota5', 256, 300, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); five(g, w / 2, h / 2, 1.05); });

// ---------- Sector 3: marcas nuevas (réplicas estilizadas de assets/ref/*) ----------
export const burgerking = () => labelMat('burgerking', 512, 512, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#f5821f'; g.beginPath(); g.ellipse(256, 256, 236, 120, 0, Math.PI, 0); g.fill(); g.fillStyle = '#ec3a1d'; g.fillRect(40, 244, 432, 26); g.fillStyle = '#f5821f'; g.beginPath(); g.roundRect(20, 278, 472, 130, [0, 0, 70, 70]); g.fill();
  g.fillStyle = '#502314'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 104px Arial Rounded MT Bold, Arial, sans-serif'; g.fillText('BURGER', 256, 175); g.fillText('KING', 256, 346); });
export const subway = () => labelMat('subway', 1024, 256, (g, w, h) => { g.fillStyle = '#009743'; g.fillRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'italic 900 170px Arial, sans-serif'; g.lineJoin = 'round'; g.lineWidth = 14; g.strokeStyle = '#009743'; g.strokeText('SUBWAY', 560, 135); g.fillStyle = '#ffc600'; g.fillText('SUBWAY', 560, 135);
  g.fillStyle = '#ffc600'; g.beginPath(); g.moveTo(40, 40); g.lineTo(130, 40); g.lineTo(130, 20); g.lineTo(180, 60); g.lineTo(130, 100); g.lineTo(130, 80); g.lineTo(40, 80); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(185, 216); g.lineTo(95, 216); g.lineTo(95, 236); g.lineTo(45, 196); g.lineTo(95, 156); g.lineTo(95, 176); g.lineTo(185, 176); g.fill(); });
export const subwayS = () => labelMat('subwayS', 256, 320, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#009743'; g.beginPath(); g.moveTo(40, 50); g.lineTo(150, 50); g.lineTo(150, 10); g.lineTo(230, 80); g.lineTo(150, 150); g.lineTo(150, 110); g.lineTo(60, 110); g.lineTo(60, 140); g.lineTo(220, 140); g.lineTo(220, 190); g.lineTo(106, 190); g.fill();
  g.fillStyle = '#ffc600'; g.beginPath(); g.moveTo(216, 270); g.lineTo(106, 270); g.lineTo(106, 310); g.lineTo(26, 240); g.lineTo(106, 170); g.lineTo(106, 210); g.lineTo(196, 210); g.lineTo(196, 180); g.lineTo(36, 180); g.lineTo(36, 130); g.lineTo(150, 130); g.fill(); });
export const havanna = () => labelMat('havanna', 1024, 256, (g, w, h) => { g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 190px Georgia, serif'; g.lineJoin = 'round'; g.lineWidth = 16; g.strokeStyle = '#f2b138'; g.strokeText('HAVANNA', w / 2, h / 2 + 6); g.fillStyle = '#d5321f'; g.fillText('HAVANNA', w / 2, h / 2 + 6); });
export const havannaSeal = () => labelMat('havannaSeal', 256, 256, (g) => { g.fillStyle = '#f2b138'; g.beginPath(); g.arc(128, 128, 118, 0, 7); g.fill(); g.strokeStyle = '#d5321f'; g.lineWidth = 10; g.stroke(); g.fillStyle = '#d5321f'; g.font = '900 150px Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('H', 128, 136); });
export const musimundo = () => labelMat('musimundo', 1024, 256, (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#e3001b'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'italic 800 170px Arial, sans-serif'; g.fillText('musimundo', w / 2 + 40, h / 2 + 4); g.beginPath(); g.arc(90, h / 2, 56, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(90, h / 2, 26, 0, 7); g.fill(); g.fillStyle = '#e3001b'; g.beginPath(); g.arc(90, h / 2, 10, 0, 7); g.fill(); });
export const tucu = () => labelMat('tucu', 1024, 320, (g, w, h) => { g.fillStyle = '#19b5c5'; g.fillRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 210px "Arial Rounded MT Bold", Arial, sans-serif'; g.lineJoin = 'round'; g.lineWidth = 18; g.strokeStyle = '#fff'; g.strokeText('Tucu', 560, 140); g.fillStyle = '#ff4f9a'; g.fillText('Tucu', 560, 140);
  g.fillStyle = '#fff'; g.font = 'bold 62px Arial'; g.fillText('HELADERÍA', 560, 268); g.fillStyle = '#f2c27a'; g.beginPath(); g.moveTo(90, 150); g.lineTo(190, 150); g.lineTo(140, 290); g.fill(); g.fillStyle = '#ff4f9a'; g.beginPath(); g.arc(140, 110, 56, 0, 7); g.fill(); g.fillStyle = '#fff6c2'; g.beginPath(); g.arc(140, 60, 40, 0, 7); g.fill(); });
export const ypf = () => labelMat('ypf', 1024, 256, (g, w, h) => { g.fillStyle = '#0b3d91'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '900 190px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('YPF', w / 2, h / 2 + 6); g.fillStyle = '#ffd200'; g.fillRect(0, h - 26, w, 26); });
export const ypfFull = () => labelMat('ypfFull', 1024, 256, (g, w, h) => { g.fillStyle = '#0b3d91'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd200'; g.font = '900 150px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('YPF FULL', w / 2, h / 2 + 4); });
export const ypfPylon = () => labelMat('ypfPylon', 256, 512, (g, w, h) => { g.fillStyle = '#0b3d91'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '900 100px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('YPF', w / 2, 90); g.fillStyle = '#ffd200'; g.fillRect(0, 160, w, 20); g.fillStyle = '#fff'; g.font = 'bold 44px Arial'; g.fillText('NAFTA', w / 2, 240); g.fillText('DIÉSEL', w / 2, 310); g.fillStyle = '#ffd200'; g.fillText('FULL', w / 2, 400); });
export const terminalSign = () => labelMat('terminalSign', 1024, 300, (g, w, h) => { g.fillStyle = '#12284f'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 120px Arial, sans-serif'; g.fillText('TERMINAL', w / 2, 100); g.fillStyle = '#f6cf3a'; g.font = 'bold 60px Arial'; g.fillText('DE ÓMNIBUS · CIUDAD DE FRIVEKA', w / 2, 220); });
// ---------- Marcas nuevas (réplicas estilizadas de assets/ref/freddo, chango, coto, fravega, ypffull) ----------
export const freddo = () => labelMat('freddo', 1024, 420, (g, w, h) => { g.fillStyle = '#6cc4ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2d31'; g.beginPath(); g.ellipse(w / 2, h / 2, 330, 150, 0, 0, 7); g.fill(); g.fillStyle = '#f4f4f2'; g.beginPath(); g.ellipse(w / 2, h / 2, 306, 128, 0, 0, 7); g.fill(); g.strokeStyle = '#2a2d31'; g.lineWidth = 8; g.beginPath(); g.ellipse(w / 2, h / 2, 292, 116, 0, 0, 7); g.stroke();
  g.fillStyle = '#2a2d31'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 138px Georgia, "Times New Roman", serif'; g.fillText('freddo', w / 2, h / 2 + 8); });
export const chango = () => labelMat('chango', 1024, 360, (g, w, h) => { g.fillStyle = '#1c5fd0'; g.fillRect(0, 0, w, h); g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  g.font = '800 70px Arial, sans-serif'; g.fillStyle = '#fff'; g.fillText('HIPER', w / 2 + 130, 70); g.font = '900 150px "Arial Rounded MT Bold", Arial, sans-serif'; g.lineWidth = 12; g.strokeStyle = '#0d3e96'; g.strokeText('Chango', 300, 218); g.fillStyle = '#fff'; g.fillText('Chango', 300, 218);
  g.font = '900 210px "Arial Rounded MT Bold", Arial, sans-serif'; g.strokeText('Mâs', 800, 232); g.fillStyle = '#ffd400'; g.fillText('Mâs', 800, 232); });
export const coto = () => labelMat('coto', 1024, 300, (g, w, h) => { g.fillStyle = '#e8dd9a'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c3f94'; g.fillRect(0, h - 30, w, 14); g.textAlign = 'center'; g.textBaseline = 'middle';
  ['C', 'O', 'T', 'O'].forEach((ch, i) => { const x = 60 + i * 235; g.fillStyle = '#fff'; g.beginPath(); g.roundRect(x - 8, 28, 222, 232, 22); g.fill(); g.fillStyle = '#d2232a'; g.beginPath(); g.roundRect(x, 36, 206, 216, 16); g.fill(); g.fillStyle = '#fff'; g.font = '900 200px Arial, sans-serif'; g.fillText(ch, x + 103, 148); }); });
export const cotoPylon = () => labelMat('cotoPylon', 160, 640, (g, w, h) => { g.fillStyle = '#d2232a'; g.fillRect(0, 0, w, h * 0.3); g.fillStyle = '#1c3f94'; g.fillRect(0, h * 0.3, w, h * 0.7); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 96px Arial, sans-serif'; ['C', 'O', 'T', 'O'].forEach((ch, i) => g.fillText(ch, w / 2, 70 + i * 135)); });
export const fravega = () => labelMat('fravega', 1024, 256, (g, w, h) => { g.fillStyle = '#f4f3f6'; g.fillRect(0, 0, w, h);
  const bm = (x, y, s, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + 70 * s, y - 40 * s, x + 150 * s, y - 20 * s, x + 190 * s, y + 20 * s); g.bezierCurveTo(x + 120 * s, y + 5 * s, x + 60 * s, y + 25 * s, x, y); g.fill(); };
  bm(60, 130, 1.1, '#6d2fb0'); bm(115, 150, 1.0, '#a548d8'); g.fillStyle = '#4a2c6a'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = '800 92px Arial, sans-serif'; g.fillText('FRÁVEGA', 320, h / 2 + 4); });
export const ypfFullNew = () => labelMat('ypfFullNew', 1024, 256, (g, w, h) => { g.fillStyle = '#17181b'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '300 150px "Trebuchet MS", Arial, sans-serif'; g.fillText('F  U  L  L', w / 2, h / 2 - 6); g.fillStyle = '#2d8bff'; g.fillRect(180, h - 36, w - 360, 8); });
export const cineLogo = () => labelMat('cineLogo', 1024, 420, (g, w, h) => { g.fillStyle = '#8f0f17'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4ecd6'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'italic 600 190px Georgia, serif'; g.fillText('Cine', w / 2, 150); g.font = '600 62px Georgia, serif'; g.fillText('L I B E R T A D', w / 2, 290); g.font = 'italic 38px Georgia, serif'; g.fillText('Friveka', w / 2, 350); g.strokeStyle = '#e0b84c'; g.lineWidth = 6; g.strokeRect(24, 24, w - 48, h - 48); });
