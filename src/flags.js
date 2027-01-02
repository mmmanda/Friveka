// Banderas dibujadas por código (canvas 2D) para los countryballs y la bandera de Friveka
import * as THREE from 'three';
const H = (g, w, h, cols, f = null) => { cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, h * i / cols.length, w, h / cols.length + 1); }); };
const V = (g, w, h, cols) => { cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(w * i / cols.length, 0, w / cols.length + 1, h); }); };
const circ = (g, x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
const star = (g, x, y, r, c, n = 5, k = 0.382, rot = -Math.PI / 2) => { g.fillStyle = c; g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = rot + i * Math.PI / n, rr = i % 2 ? r * k : r; g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); };
const sun = (g, x, y, r, c) => { circ(g, x, y, r * 0.6, c); g.strokeStyle = c; g.lineWidth = r * 0.12; for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8; g.beginPath(); g.moveTo(x + Math.cos(a) * r * 0.7, y + Math.sin(a) * r * 0.7); g.lineTo(x + Math.cos(a) * r * (i % 2 ? 0.95 : 1.1), y + Math.sin(a) * r * (i % 2 ? 0.95 : 1.1)); g.stroke(); } };
const cross = (g, w, h, x, c, t, bg) => { g.fillStyle = c; g.fillRect(0, h / 2 - t / 2, w, t); g.fillRect(x - t / 2, 0, t, h); };
export const FRIVEKA = (g, w, h) => { H(g, w, h, ['#1f5fd6', '#ffffff', '#1f5fd6']); circ(g, w / 2, h / 2, h * 0.27, '#ffd23f'); g.fillStyle = '#0b1f3f'; g.font = `900 ${h * 0.42}px system-ui,Arial,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('F', w / 2, h / 2 + h * 0.03); };
// [nombre, dibujo]
export const FLAGS = [
  ['Argentina', (g, w, h) => { H(g, w, h, ['#74acdf', '#fff', '#74acdf']); sun(g, w / 2, h / 2, h * 0.17, '#f6b40e'); }],
  ['Brasil', (g, w, h) => { g.fillStyle = '#009c3b'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffdf00'; g.beginPath(); g.moveTo(w / 2, h * 0.1); g.lineTo(w * 0.9, h / 2); g.lineTo(w / 2, h * 0.9); g.lineTo(w * 0.1, h / 2); g.fill(); circ(g, w / 2, h / 2, h * 0.24, '#002776'); g.strokeStyle = '#fff'; g.lineWidth = h * 0.04; g.beginPath(); g.arc(w / 2, h * 0.62, h * 0.3, Math.PI * 1.2, Math.PI * 1.8); g.stroke(); }],
  ['Chile', (g, w, h) => { H(g, w, h / 1, ['#fff', '#d52b1e']); g.fillStyle = '#0039a6'; g.fillRect(0, 0, w * 0.33, h / 2); star(g, w * 0.165, h / 4, h * 0.14, '#fff'); }],
  ['Uruguay', (g, w, h) => { for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? '#0038a8' : '#fff'; g.fillRect(0, h * i / 9, w, h / 9 + 1); } g.fillStyle = '#fff'; g.fillRect(0, 0, w * 0.38, h * 5 / 9); sun(g, w * 0.19, h * 0.28, h * 0.2, '#fcd116'); }],
  ['Paraguay', (g, w, h) => { H(g, w, h, ['#d52b1e', '#fff', '#0038a8']); circ(g, w / 2, h / 2, h * 0.12, '#2a8a3a'); }],
  ['Bolivia', (g, w, h) => { H(g, w, h, ['#d52b1e', '#f9e300', '#007934']); }],
  ['Perú', (g, w, h) => { V(g, w, h, ['#d91023', '#fff', '#d91023']); circ(g, w / 2, h / 2, h * 0.1, '#9b7a3a'); }],
  ['Colombia', (g, w, h) => { g.fillStyle = '#fcd116'; g.fillRect(0, 0, w, h / 2); g.fillStyle = '#003893'; g.fillRect(0, h / 2, w, h / 4); g.fillStyle = '#ce1126'; g.fillRect(0, h * 0.75, w, h / 4); }],
  ['México', (g, w, h) => { V(g, w, h, ['#006847', '#fff', '#ce1126']); circ(g, w / 2, h / 2, h * 0.14, '#8a6a2a'); }],
  ['Estados Unidos', (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#fff' : '#b22234'; g.fillRect(0, h * i / 13, w, h / 13 + 1); } g.fillStyle = '#3c3b6e'; g.fillRect(0, 0, w * 0.45, h * 7 / 13); g.fillStyle = '#fff'; for (let i = 0; i < 4; i++) for (let j = 0; j < 5; j++) circ(g, w * (0.06 + j * 0.08), h * (0.06 + i * 0.11), h * 0.022, '#fff'); }],
  ['Canadá', (g, w, h) => { V(g, w, h, ['#d52b1e', '#fff', '#fff', '#d52b1e']); g.fillStyle = '#fff'; g.fillRect(w * 0.25, 0, w * 0.5, h); star(g, w / 2, h / 2, h * 0.3, '#d52b1e', 8, 0.6); }],
  ['Reino Unido', (g, w, h) => { g.fillStyle = '#012169'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = h * 0.2; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h); g.moveTo(w, 0); g.lineTo(0, h); g.stroke(); g.strokeStyle = '#c8102e'; g.lineWidth = h * 0.07; g.stroke(); cross(g, w, h, w / 2, '#fff', h * 0.34); cross(g, w, h, w / 2, '#c8102e', h * 0.2); }],
  ['Francia', (g, w, h) => V(g, w, h, ['#0055a4', '#fff', '#ef4135'])],
  ['Alemania', (g, w, h) => H(g, w, h, ['#000', '#dd0000', '#ffce00'])],
  ['Italia', (g, w, h) => V(g, w, h, ['#009246', '#fff', '#ce2b37'])],
  ['España', (g, w, h) => { g.fillStyle = '#aa151b'; g.fillRect(0, 0, w, h); g.fillStyle = '#f1bf00'; g.fillRect(0, h / 4, w, h / 2); }],
  ['Portugal', (g, w, h) => { g.fillStyle = '#ff0000'; g.fillRect(0, 0, w, h); g.fillStyle = '#006600'; g.fillRect(0, 0, w * 0.4, h); circ(g, w * 0.4, h / 2, h * 0.17, '#ffe000'); }],
  ['Países Bajos', (g, w, h) => H(g, w, h, ['#ae1c28', '#fff', '#21468b'])],
  ['Suecia', (g, w, h) => { g.fillStyle = '#006aa7'; g.fillRect(0, 0, w, h); cross(g, w, h, w * 0.36, '#fecc00', h * 0.18); }],
  ['Polonia', (g, w, h) => H(g, w, h, ['#fff', '#dc143c'])],
  ['Ucrania', (g, w, h) => H(g, w, h, ['#0057b7', '#ffd700'])],
  ['Rusia', (g, w, h) => H(g, w, h, ['#fff', '#0039a6', '#d52b1e'])],
  ['Turquía', (g, w, h) => { g.fillStyle = '#e30a17'; g.fillRect(0, 0, w, h); circ(g, w * 0.38, h / 2, h * 0.26, '#fff'); circ(g, w * 0.44, h / 2, h * 0.21, '#e30a17'); star(g, w * 0.55, h / 2, h * 0.12, '#fff'); }],
  ['Egipto', (g, w, h) => { H(g, w, h, ['#ce1126', '#fff', '#000']); circ(g, w / 2, h / 2, h * 0.1, '#c09300'); }],
  ['Nigeria', (g, w, h) => V(g, w, h, ['#008751', '#fff', '#008751'])],
  ['Sudáfrica', (g, w, h) => { H(g, w, h, ['#de3831', '#002395']); g.fillStyle = '#fff'; g.fillRect(0, h * 0.4, w, h * 0.2); g.fillStyle = '#007749'; g.fillRect(0, h * 0.43, w, h * 0.14); g.beginPath(); g.moveTo(0, 0); g.lineTo(w * 0.45, h / 2); g.lineTo(0, h); g.fillStyle = '#000'; g.fill(); }],
  ['China', (g, w, h) => { g.fillStyle = '#de2910'; g.fillRect(0, 0, w, h); star(g, w * 0.2, h * 0.3, h * 0.2, '#ffde00'); for (const [x, y] of [[.38, .12], [.45, .24], [.45, .4], [.38, .52]]) star(g, w * x, h * y, h * 0.06, '#ffde00'); }],
  ['Japón', (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); circ(g, w / 2, h / 2, h * 0.3, '#bc002d'); }],
  ['Corea del Sur', (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); circ(g, w / 2, h / 2, h * 0.24, '#cd2e3a'); g.fillStyle = '#0047a0'; g.beginPath(); g.arc(w / 2, h / 2, h * 0.24, 0, Math.PI); g.fill(); g.fillStyle = '#000'; for (const [x, y] of [[.2, .22], [.8, .78], [.8, .22], [.2, .78]]) g.fillRect(w * x - 12, h * y - 14, 24, 28); }],
  ['India', (g, w, h) => { H(g, w, h, ['#ff9933', '#fff', '#138808']); g.strokeStyle = '#000080'; g.lineWidth = h * 0.02; g.beginPath(); g.arc(w / 2, h / 2, h * 0.14, 0, 7); g.stroke(); circ(g, w / 2, h / 2, h * 0.02, '#000080'); }],
  ['Australia', (g, w, h) => { g.fillStyle = '#00008b'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.lineWidth = h * 0.08; g.strokeRect(0, 0, w * 0.5, h * 0.5); cross(g, w * 0.5, h * 0.5, w * 0.25, '#c8102e', h * 0.07); for (const [x, y] of [[.25, .75], [.7, .2], [.8, .5], [.6, .85], [.9, .75]]) star(g, w * x, h * y, h * 0.07, '#fff', 7, 0.5); }],
  ['Grecia', (g, w, h) => { for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? '#fff' : '#0d5eaf'; g.fillRect(0, h * i / 9, w, h / 9 + 1); } g.fillStyle = '#0d5eaf'; g.fillRect(0, 0, w * 0.34, h * 5 / 9); cross(g, w * 0.34, h * 5 / 9, w * 0.17, '#fff', h * 0.12); }],
  ['Israel', (g, w, h) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); g.fillStyle = '#0038b8'; g.fillRect(0, h * 0.1, w, h * 0.12); g.fillRect(0, h * 0.78, w, h * 0.12); star(g, w / 2, h / 2, h * 0.2, '#0038b8', 3, 1); star(g, w / 2, h / 2, h * 0.2, '#0038b8', 3, 1, Math.PI / 2); }],
  ['Cuba', (g, w, h) => { for (let i = 0; i < 5; i++) { g.fillStyle = i % 2 ? '#fff' : '#002a8f'; g.fillRect(0, h * i / 5, w, h / 5 + 1); } g.fillStyle = '#cf142b'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w * 0.45, h / 2); g.lineTo(0, h); g.fill(); star(g, w * 0.14, h / 2, h * 0.14, '#fff'); }],
  ['Venezuela', (g, w, h) => { H(g, w, h, ['#ffcc00', '#00247d', '#cf142b']); for (let i = 0; i < 8; i++) { const a = Math.PI * (1.1 + i * 0.1); star(g, w / 2 + Math.cos(a) * h * 0.38, h / 2 + 0.04 * h + Math.sin(a) * h * 0.38, h * 0.03, '#fff'); } }],
  ['Ecuador', (g, w, h) => { g.fillStyle = '#ffdd00'; g.fillRect(0, 0, w, h / 2); g.fillStyle = '#034ea2'; g.fillRect(0, h / 2, w, h / 4); g.fillStyle = '#ed1c24'; g.fillRect(0, h * 0.75, w, h / 4); circ(g, w / 2, h / 2, h * 0.1, '#7a5a2a'); }]
];
/* banderas de todos los países, no reconocidos y provincias: texturas en assets/flags (se cargan al usarlas) */
if (typeof fetch === 'function') fetch('./assets/flags/index.json').then(r => r.json()).then(a => { for (const [id, n] of a) FLAGS.push([n, null, id]); }).catch(() => {});
const texCache = new Map();
export function flagTexture(i) { // textura envolvente 1024x512: bandera completa de fondo y repetida al frente de la esfera
  if (texCache.has(i)) return texCache.get(i);
  if (i >= 0 && !FLAGS[i][1]) { const t = new THREE.TextureLoader().load(`./assets/flags/${FLAGS[i][2]}.jpg`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; texCache.set(i, t); return t; }
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  const d = i < 0 ? FRIVEKA : FLAGS[i][1];
  g.save(); g.translate(0, 0); d(g, 1024, 512); g.restore();
  g.save(); g.translate(192, 0); g.beginPath(); g.rect(0, 0, 640, 512); g.clip(); d(g, 640, 512); g.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; texCache.set(i, t); return t;
}
export function flatFlagTexture(i = -1) { if (i < 0) { const t = new THREE.TextureLoader().load('./assets/bandera-friveka.png'); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; } if (!FLAGS[i][1]) { const t = new THREE.TextureLoader().load(`./assets/flags/${FLAGS[i][2]}.jpg`); t.colorSpace = THREE.SRGBColorSpace; return t; } const c = document.createElement('canvas'); c.width = 768; c.height = 512; const g = c.getContext('2d'); FLAGS[i][1](g, 768, 512); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
