// Economía: dinero, hambre y sed, mochila, compras en locales, autos propios. Todo se guarda en el navegador (localStorage).
const KEY = 'friveka.eco.v1';
const DEF = { money: 3000, hunger: 90, thirst: 90, inv: {}, cars: [], t: 0 };
export const E = Object.assign({}, DEF, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })());
E.inv = E.inv || {}; E.cars = E.cars || [];
let hooks = { toast: () => {}, spec: () => null };
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(E)); } catch (e) {} };
const fmt = (n) => '$' + Math.round(n).toLocaleString('es-AR');
export const ITEMS = {
  agua: { n: 'Agua mineral', e: '💧', p: 250, th: 35 }, gaseosa: { n: 'Gaseosa', e: '🥤', p: 450, th: 25, h: 3 }, jugo: { n: 'Jugo', e: '🧃', p: 350, th: 22, h: 4 },
  galletitas: { n: 'Galletitas', e: '🍪', p: 350, h: 12 }, alfajor: { n: 'Alfajor', e: '🍫', p: 300, h: 10 }, sandwich: { n: 'Sándwich de miga', e: '🥪', p: 900, h: 28 }, fruta: { n: 'Fruta', e: '🍎', p: 250, h: 8, th: 4 }, fideos: { n: 'Fideos con salsa', e: '🍝', p: 1400, h: 45 },
  hamb: { n: 'Hamburguesa', e: '🍔', p: 1300, h: 35 }, papas: { n: 'Papas fritas', e: '🍟', p: 800, h: 20 }, combo: { n: 'Combo (hamburguesa + papas + gaseosa)', e: '🍔', p: 2600, h: 60, th: 25 },
  cafe: { n: 'Café', e: '☕', p: 700, th: 10, h: 2 }, medialuna: { n: 'Medialuna', e: '🥐', p: 450, h: 14 }, tostado: { n: 'Tostado', e: '🥪', p: 1500, h: 32 },
  helado: { n: 'Helado (1/4 kg)', e: '🍨', p: 1600, h: 18, th: 8 }, cucurucho: { n: 'Cucurucho', e: '🍦', p: 900, h: 10, th: 4 },
  pan: { n: 'Pan francés', e: '🥖', p: 600, h: 22 }, factura: { n: 'Facturas x3', e: '🥐', p: 1100, h: 26 }, empanada: { n: 'Empanada', e: '🥟', p: 550, h: 15 },
};
const GRUPOS = {
  almacen: ['agua', 'gaseosa', 'jugo', 'galletitas', 'alfajor', 'sandwich', 'fruta', 'fideos'], fast: ['hamb', 'papas', 'combo', 'gaseosa', 'agua'], cafe: ['cafe', 'medialuna', 'tostado', 'agua', 'jugo'],
  helado: ['helado', 'cucurucho', 'agua'], pan: ['pan', 'factura', 'empanada', 'agua'],
};
const KIND2G = { open25: 'almacen', almacen: 'almacen', despensa: 'almacen', kiosco_mun: 'almacen', tucuman: 'almacen', rodriguez: 'almacen', el_sol: 'almacen', dia: 'almacen', carrefour: 'almacen', laanonima: 'almacen', chango: 'almacen', coto: 'almacen', joshua: 'almacen', mckio: 'almacen',
  mcdonalds: 'fast', burgerking: 'fast', mostaza: 'fast', kfc: 'fast', wendys: 'fast', subway: 'fast', starbucks: 'cafe', cafe_aire: 'cafe', havanna: 'cafe', grido: 'helado', freddo: 'helado', tucu: 'helado', mcpostres: 'helado', panaderia: 'pan' };
const $ = (id) => document.getElementById(id);
function el(tag, id, html, cls) { const e = document.createElement(tag); if (id) e.id = id; if (cls) e.className = cls; if (html != null) e.innerHTML = html; document.body.appendChild(e); return e; }
let bar, dlg, shopBtn, curSpec = null, tick0 = 0;
export function initEcon(h) {
  hooks = h;
  const css = document.createElement('style'); css.textContent = `#eco{position:fixed;left:50%;top:64px;translate:-50% 0;z-index:20;display:flex;flex-direction:row;align-items:flex-start;gap:6px;font:600 13px system-ui,sans-serif;color:#fff;pointer-events:none}#eco .row{pointer-events:auto;background:rgba(12,22,40,.72);border-radius:10px;padding:5px 9px;backdrop-filter:blur(6px)}#eco #ecoB{width:120px}#eco .b{height:7px;border-radius:4px;background:rgba(255,255,255,.2);overflow:hidden;margin-top:3px}#eco .b i{display:block;height:100%;background:#f5a623}#eco .b.t i{background:#3aa0ff}#eco .b.low i{background:#ff4a3a}#eco button{pointer-events:auto;border:0;border-radius:10px;padding:7px 9px;font:700 13px system-ui;background:#2a6df0;color:#fff;cursor:pointer}#ecoDlg{position:fixed;inset:0;z-index:60;background:rgba(5,10,20,.55);display:flex;align-items:center;justify-content:center}#ecoDlg.hidden,#eco .hidden,body.intro #eco{display:none}#ecoDlg .card{background:#fff;color:#12203a;border-radius:16px;min-width:300px;max-width:min(92vw,460px);max-height:84vh;overflow:auto;padding:14px 16px;font:500 15px system-ui}#ecoDlg h3{margin:0 0 8px;font-size:17px}#ecoDlg .it{display:flex;align-items:center;gap:8px;padding:7px 0;border-top:1px solid #e3e9f3}#ecoDlg .it span{flex:1}#ecoDlg .it small{opacity:.65}#ecoDlg button{border:0;border-radius:9px;padding:7px 12px;font:700 14px system-ui;background:#2a6df0;color:#fff;cursor:pointer}#ecoDlg button.g{background:#dde6f4;color:#12203a}body.weak #canvasWrap,body.weak canvas{filter:blur(2px) saturate(.7)}`; document.head.appendChild(css);
  bar = el('div', 'eco', `<div class="row" id="ecoM"></div><div class="row" id="ecoB"><span>🍔</span><div class="b" id="ecoH"><i></i></div><span style="margin-top:4px;display:block">💧</span><div class="b t" id="ecoT"><i></i></div></div><button id="ecoInv">🎒 Mochila (I)</button><button id="ecoShop" class="hidden">🛒 Comprar (B)</button><button id="ecoAct" class="hidden">T</button>`);
  dlg = el('div', 'ecoDlg', '', 'hidden'); dlg.addEventListener('click', e => { if (e.target === dlg) closeDlg(); });
  $('ecoInv').onclick = openInv; $('ecoShop').onclick = openShop; $('ecoAct').onclick = doAct;
  addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; if (e.code === 'KeyI') (dlg.classList.contains('hidden') ? openInv : closeDlg)(); if (e.code === 'KeyB') (dlg.classList.contains('hidden') ? openShop : closeDlg)(); if (e.code === 'KeyT' && dlg.classList.contains('hidden')) doAct(); if (e.code === 'Escape') closeDlg(); });
  render();
}
function render() { if (!bar) return; $('ecoM').textContent = '💰 ' + fmt(E.money); const h = Math.max(0, Math.min(100, E.hunger)), t = Math.max(0, Math.min(100, E.thirst));
  $('ecoH').firstChild.style.width = h + '%'; $('ecoT').firstChild.style.width = t + '%'; $('ecoH').classList.toggle('low', h < 20); $('ecoT').classList.toggle('low', t < 20); }
export function tickEcon(dt) {
  tickJobs(dt);
  E.hunger -= dt * 100 / 2400; E.thirst -= dt * 100 / 1500; E.hunger = Math.max(0, E.hunger); E.thirst = Math.max(0, E.thirst);
  document.body.classList.toggle('weak', E.hunger < 8 || E.thirst < 8);
  tick0 += dt; if (tick0 > 1) { tick0 = 0; render(); const g = curG(); $('ecoShop').classList.toggle('hidden', !(g && dlg.classList.contains('hidden'))); curSpec = null;
    if (E.hunger < 20 && (E.t = (E.t || 0) + 1) % 40 === 1) hooks.toast('🍔 Tenés hambre: comprá algo de comer'); if (E.thirst < 20 && (E.t || 0) % 40 === 11) hooks.toast('💧 Tenés sed: comprá algo de tomar'); if (Math.random() < 0.05) save(); }
}
export const speedMul = () => (E.hunger < 5 || E.thirst < 5 ? 0.5 : E.hunger < 20 || E.thirst < 20 ? 0.75 : 1);
export const pay = (n) => { if (E.money < n) return false; E.money -= n; render(); save(); return true; };
export const earn = (n) => { E.money += n; render(); save(); };
function closeDlg() { dlg.classList.add('hidden'); dlg.innerHTML = ''; }
function open(html) { try { document.exitPointerLock?.(); } catch (e) {} dlg.innerHTML = `<div class="card">${html}</div>`; dlg.classList.remove('hidden'); $('ecoShop').classList.add('hidden'); }
function openShop() { const s = hooks.spec && hooks.spec(), g = curG(); if (!g) { hooks.toast('🛒 Acercate a un empleado de un local de comida o un kiosco para comprar.'); return; }
  open(`<h3>🛒 ${(s.name || 'Local').replace(/</g, '&lt;')}</h3><div>Tu dinero: <b>${fmt(E.money)}</b></div>` + GRUPOS[g].map(id => { const it = ITEMS[id]; return `<div class="it"><span>${it.e} ${it.n}<br><small>${fmt(it.p)} · ${it.h ? '🍔+' + it.h + ' ' : ''}${it.th ? '💧+' + it.th : ''}</small></span><button data-b="${id}">Comprar</button></div>`; }).join('') + `<div style="margin-top:10px"><button class="g" id="ecoX">Cerrar</button></div>`);
  dlg.querySelectorAll('[data-b]').forEach(b => b.onclick = () => { const it = ITEMS[b.dataset.b]; if (!pay(it.p)) { hooks.toast('💸 No te alcanza la plata'); return; } E.inv[b.dataset.b] = (E.inv[b.dataset.b] || 0) + 1; save(); hooks.toast(`${it.e} Compraste ${it.n}`); openShop(); }); $('ecoX').onclick = closeDlg; }
function openInv() { const ids = Object.keys(E.inv).filter(k => E.inv[k] > 0);
  open(`<h3>🎒 Mochila</h3>${E.job ? '<div>💼 Empleo: <b>' + E.job.name.replace(/</g, '&lt;') + '</b></div>' : ''}<div>🍔 Saciedad: ${Math.round(E.hunger)}% · 💧 Sed: ${Math.round(E.thirst)}% · 💰 ${fmt(E.money)}</div>` + (ids.length ? ids.map(id => { const it = ITEMS[id]; return `<div class="it"><span>${it.e} ${it.n} ×${E.inv[id]}</span><button data-u="${id}">${it.th && !it.h ? 'Beber' : 'Consumir'}</button></div>`; }).join('') : '<p>Está vacía. Comprá comida y bebida en los locales.</p>') + `<div style="margin-top:10px"><button class="g" id="ecoX">Cerrar</button></div>`);
  dlg.querySelectorAll('[data-u]').forEach(b => b.onclick = () => { const id = b.dataset.u, it = ITEMS[id]; if (!E.inv[id]) return; E.inv[id]--; E.hunger = Math.min(100, E.hunger + (it.h || 0)); E.thirst = Math.min(100, E.thirst + (it.th || 0)); save(); render(); hooks.toast(`${it.e} ${it.n}`); openInv(); }); $('ecoX').onclick = closeDlg; }
export function ask(title, text, okLabel, cb) { open(`<h3>${title}</h3><p>${text}</p><div style="display:flex;gap:8px"><button id="ecoOk">${okLabel}</button><button class="g" id="ecoX">Cancelar</button></div>`); $('ecoOk').onclick = () => { closeDlg(); cb(); }; $('ecoX').onclick = closeDlg; }
export const addCar = (k, col) => { E.cars.push({ k, col }); save(); };
export const fmtMoney = fmt;

// ---------- empleo y turnos de trabajo ----------
// Hablás con un empleado del local («Pedir empleo»). Con trabajo fijo, en tu local podés «Empezar turno»: llegan clientes (NPC con globos de texto) y hay que atenderlos de verdad.
import { spawnPerson } from './people.js';
const NOWORK = ['paseo', 'shopping'];
const canWork = (s) => !!s && !NOWORK.some(k => String(s.kind).startsWith(k));
const rnd = (n) => Math.floor(Math.random() * n), pick = (a) => a[rnd(a.length)];
const shuf = (a) => a.map(x => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
const esc = (t) => String(t).replace(/</g, '&lt;');
const REC = {
  hamb: { n: 'Hamburguesa', e: '🍔', st: ['🍞 Pan de abajo', '🥩 Carne', '🧀 Queso', '🥬 Lechuga', '🍅 Tomate', '🍞 Pan de arriba'], opt: ['🧀 Queso', '🥬 Lechuga', '🍅 Tomate'], v: 1300 },
  papas: { n: 'Papas fritas', e: '🍟', st: ['🥔 Papas', '🧂 Sal'], opt: ['🧂 Sal'], v: 800 },
  gaseosa: { n: 'Gaseosa', e: '🥤', st: ['🥤 Vaso', '🧊 Hielo', '🍾 Gaseosa'], opt: ['🧊 Hielo'], v: 450 },
  solo: { n: 'Café solo', e: '☕', st: ['☕ Taza', '🫘 Café'], opt: [], v: 700 },
  leche: { n: 'Café con leche', e: '☕', st: ['☕ Taza', '🫘 Café', '🥛 Leche'], opt: ['🥛 Leche'], v: 800 },
  cort: { n: 'Cortado con azúcar', e: '☕', st: ['☕ Taza', '🫘 Café', '🥛 Leche', '🍬 Azúcar'], opt: ['🍬 Azúcar'], v: 850 },
  tostado: { n: 'Tostado', e: '🥪', st: ['🍞 Pan lactal', '🧀 Queso', '🥓 Jamón', '🍞 Pan lactal'], opt: ['🧀 Queso', '🥓 Jamón'], v: 1500 },
};
const ARMAR = { fast: ['hamb', 'papas', 'gaseosa'], cafe: ['solo', 'leche', 'cort', 'tostado'] };
const SPARE = ['🍅 Tomate', '🥒 Pepino', '🧅 Cebolla', '🍳 Huevo', '🌶️ Picante', '🧈 Manteca'];
const SAB = ['🍫 Chocolate', '🍓 Frutilla', '🍮 Dulce de leche', '🍋 Limón', '🥜 Granizado', '🍌 Banana split', '🥥 Coco', '🍦 Vainilla', '🍒 Cereza', '☕ Café'];
const PROD = [['🥛 Leche', 'beb'], ['💧 Agua', 'beb'], ['🧃 Jugo', 'beb'], ['🥤 Gaseosa', 'beb'], ['🍝 Fideos', 'com'], ['🍚 Arroz', 'com'], ['🥫 Atún en lata', 'com'], ['🥖 Pan', 'com'], ['🧀 Queso', 'com'], ['🥚 Huevos', 'com'], ['🍪 Galletitas', 'dul'], ['🍫 Alfajor', 'dul'], ['🍬 Caramelos', 'dul'], ['🧼 Jabón', 'lim'], ['🧴 Lavandina', 'lim'], ['🧻 Papel higiénico', 'lim'], ['🍎 Manzanas', 'fru'], ['🍌 Bananas', 'fru']];
const GENP = [['👕 Remera', 'ropa'], ['👖 Jean', 'ropa'], ['🧦 Medias', 'ropa'], ['👟 Zapatillas', 'calz'], ['🥾 Botas', 'calz'], ['🩴 Ojotas', 'calz'], ['💊 Ibuprofeno', 'med'], ['🩹 Curitas', 'med'], ['🧴 Alcohol en gel', 'med'], ['📚 Libro', 'lib'], ['✏️ Lapicera', 'lib'], ['📓 Cuaderno', 'lib'], ['🔌 Cargador', 'tec'], ['🎧 Auriculares', 'tec'], ['📱 Funda de celular', 'tec'], ['💐 Ramo de flores', 'flor'], ['🌱 Planta', 'flor']];
const CATN = { beb: 'Bebidas', com: 'Almacén', dul: 'Golosinas', lim: 'Limpieza', fru: 'Frutas', ropa: 'Ropa', calz: 'Calzado', med: 'Farmacia', lib: 'Librería', tec: 'Tecnología', flor: 'Flores' };
const CATQ = { beb: 'algo para tomar', dul: 'algo dulce', lim: 'algo para limpiar', fru: 'fruta', com: 'algo para cocinar', ropa: 'algo para vestir', calz: 'calzado', med: 'algo de farmacia', lib: 'algo para escribir o leer', tec: 'algo de tecnología', flor: 'algo para regalar' };
const CVWAIT = 5 * 60 * 1000; const cvOf = (s) => (E.cvs || []).find(c => c.key === s.key);
export function mails() { const now = Date.now(); return (E.cvs || []).filter(c => now >= c.t + CVWAIT).map(c => ({ t: c.t + CVWAIT, name: c.name, ok: c.ok, subj: c.ok ? `¡Quedaste! Respuesta de ${c.name}` : `Respuesta a tu postulación — ${c.name}`, body: c.ok ? `Hola, revisamos tu currículum y nos gustaría que te sumes al equipo de ${c.name}. Pasá por el local y hablá con un compañero para aceptar el puesto. ¡Te esperamos!` : `Hola, gracias por postularte a ${c.name}. Por ahora seguimos con otros candidatos y no vamos a avanzar con tu perfil. ¡Suerte!` })).sort((a, b) => b.t - a.t); }
export const unreadMails = () => (E.cvs || []).filter(c => Date.now() >= c.t + CVWAIT && !c.seen).length;
export function markMailsSeen() { let ch = false; for (const c of E.cvs || []) if (!c.seen && Date.now() >= c.t + CVWAIT) { c.seen = true; ch = true; } if (ch) save(); }
function mailTick() { for (const c of E.cvs || []) if (!c.told && Date.now() >= c.t + CVWAIT) { c.told = true; save(); hooks.toast('📧 Tenés un mail nuevo en FMail (en tu celular).'); const b = document.getElementById('phoneBtn'); if (b) b.classList.add('ping'); } }
const J = { sh: null, hand: null }; let act = null, actT = 0;
const P = () => hooks.player();
const staffNearP = () => { const p = P(), out = []; hooks.staffNear(p.x, p.z, 4.5, out); return out; };
function curG() { const s = hooks.spec && hooks.spec(); if (!s || !staffNearP().length) return null; return KIND2G[s.kind] || null; }
const modeOf = (g) => g === 'fast' || g === 'cafe' ? 'armar' : g === 'helado' ? 'sabores' : 'buscar';
// punto del mundo en coordenadas del local (u a lo ancho, v desde la puerta hacia adentro)
function pt(s, u, v) { const [x0, z0, x1, z1] = s.rect, ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; let x, z; switch (s.door) { case 'N': x = x1 - u; z = z0 + v; break; case 'S': x = x0 + u; z = z1 - v; break; case 'W': x = x0 + v; z = z0 + u; break; default: x = x1 - v; z = z1 - u; } return [x + ox, z + oz]; }
const wid = (s) => (s.door === 'N' || s.door === 'S') ? s.rect[2] - s.rect[0] : s.rect[3] - s.rect[1];
const listOf = (g) => g === 'almacen' || g === 'pan' ? PROD : GENP;
function cats(s, g) { const L = listOf(g), all = [...new Set(L.map(x => x[1]))]; const n = Math.max(2, Math.min(all.length, (s.gond || []).length || all.length)); return all.slice(0, n); }
function gondNear(s) { const g = s.gond || []; if (!g.length) return -1; const p = P(), ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; let best = undefined, bd = 2.2 * 2.2;
  g.forEach((r, i) => { const dx = Math.max(r[0] + ox - p.x, 0, p.x - r[2] - ox), dz = Math.max(r[1] + oz - p.z, 0, p.z - r[3] - oz), d = dx * dx + dz * dz; if (d < bd) { bd = d; best = i; } }); return best; }
function setAct(a) { act = a; const b = $('ecoAct'); if (!b) return; const show = a && dlg.classList.contains('hidden'); b.classList.toggle('hidden', !show); if (show) b.textContent = a.label; }
function computeAct() { const s = hooks.spec && hooks.spec(), sh = J.sh; let a = null;
  if (sh && sh.c && sh.c.state === 'asking' && s && s.key === sh.spec.key) { const c = sh.c, p = P(), o = c.person.o, dc = Math.hypot(p.x - o.x, p.z - o.z);
    if (sh.mode === 'buscar') { if (J.hand && dc <= 4.5) a = { kind: 'deliver', label: `🤝 Entregar ${J.hand[0]} (T)` }; else { const gi = gondNear(s); if (gi !== undefined) a = { kind: 'grab', gi, label: gi >= 0 ? `🧺 Góndola: ${CATN[sh.cats[gi % sh.cats.length]]} (T)` : '🧺 Agarrar producto (T)' }; } }
    else if (dc <= 9) a = { kind: 'prep', label: '👨‍🍳 Preparar pedido (T)' }; }
  if (!a && s && staffNearP().length) a = { kind: 'talk', label: '💬 Hablar con el empleado (T)' };
  setAct(a); }
function tickJobs(dt) { mailTick(); if (J.sh) stepShift(dt); actT -= dt; if (actT > 0) return; actT = 0.3; computeAct(); }
function doAct() { if (!act || !dlg.classList.contains('hidden')) return; if (act.kind === 'talk') openTalk(); else if (act.kind === 'grab') openGond(act.gi); else if (act.kind === 'deliver') deliver(); else if (act.kind === 'prep') drawPrep(); }
function openTalk() { const s = hooks.spec(), g = KIND2G[s.kind], mine = E.job && E.job.key === s.key, nm = esc(s.name || 'Local');
  const cv = cvOf(s); const hello = mine ? '¡Ey, compañero! ¿Arrancamos el turno?' : cv && !E.job ? (Date.now() < cv.t + CVWAIT ? 'Ya recibimos tu currículum. Te avisamos por mail, tené paciencia.' : cv.ok ? '¡Ah, vos! Revisamos tu currículum y quedaste. ¿Arrancás?' : 'Revisamos tu currículum, pero por ahora no. Probá en otro lado.') : E.job ? `Ya laburás en ${esc(E.job.name)}.` : canWork(s) ? '¡Hola! ¿Querés comprar algo? Si buscás trabajo, podés dejarme tu currículum.' : '¡Hola! ¿En qué te ayudo?';
  open(`<h3>🧑 ${nm}</h3><p>«${hello}»</p><div style="display:flex;gap:8px;flex-wrap:wrap">${g ? '<button id="tBuy">🛒 Comprar</button>' : ''}${!E.job && canWork(s) && !cvOf(s) ? '<button id="tHire">📄 Entregar currículum</button>' : ''}${!E.job && cvOf(s) && cvOf(s).ok && Date.now() >= cvOf(s).t + CVWAIT ? '<button id="tTake">✅ Aceptar el empleo</button>' : ''}${mine ? '<button id="tStart">▶ Empezar turno</button>' : ''}${E.job ? '<button class="g" id="tQuit">Renunciar a ' + esc(E.job.name) + '</button>' : ''}<button class="g" id="ecoX">Cerrar</button></div>`);
  $('ecoX').onclick = closeDlg; if ($('tBuy')) $('tBuy').onclick = () => { closeDlg(); openShop(); };
  if ($('tHire')) $('tHire').onclick = () => { E.cvs = E.cvs || []; E.cvs.push({ key: s.key, name: s.name || 'Local', t: Date.now(), ok: Math.random() < 0.4, seen: false }); save(); closeDlg(); hooks.toast('📄 Dejaste tu currículum. La respuesta llega por mail (FMail) en unos 5 minutos. Probá en varios lugares.'); };
  if ($('tTake')) $('tTake').onclick = () => { E.job = { key: s.key, name: s.name || 'Local', kind: s.kind }; save(); closeDlg(); hooks.toast(`✅ ¡Ya trabajás en ${s.name}! Hablá con un compañero y tocá «Empezar turno».`); };
  if ($('tStart')) $('tStart').onclick = () => { closeDlg(); startShift(s, g); };
  if ($('tQuit')) $('tQuit').onclick = () => { E.job = null; save(); if (J.sh) endShift('Renunciaste.'); else closeDlg(); hooks.toast('📄 Renunciaste a tu empleo.'); }; }
function startShift(s, g) { J.hand = null; J.sh = { spec: s, g, mode: modeOf(g), n: 0, N: 5, ok: 0, total: 0, wait: 3, c: null, away: 0, cats: cats(s, g) }; hooks.toast('▶ Turno iniciado: van a llegar clientes. Atendelos.'); }
function stepShift(dt) { const sh = J.sh, s = hooks.spec && hooks.spec();
  if (!s || s.key !== sh.spec.key) { sh.away += dt; if (sh.away > 60) { endShift('Te fuiste del local: se terminó el turno.'); return; } } else sh.away = 0;
  const c = sh.c; if (!c) { if (sh.n >= sh.N) { endShift(); return; } sh.wait -= dt; if (sh.wait <= 0) spawnCust(); return; }
  if (c.state === 'asking') { c.pat -= dt; if (c.pat <= 0) { c.person.say('😠 ¡Me cansé de esperar!', 3); leave(false); } } }
function spawnCust() { const sh = J.sh, s = sh.spec, W = wid(s), u = s.doorU ?? W / 2, [sx, sz] = pt(s, u, -1.8), [ix, iz] = pt(s, u, 2.2);
  const p = spawnPerson(sx, sz), c = { person: p, state: 'coming', pat: 120 }; sh.c = c;
  const sp = []; const cx = pt(s, W / 2, 6); hooks.staffNear(cx[0], cx[1], Math.max(W, 30), sp); const mine = sp.filter(q => { const [x0, z0, x1, z1] = s.rect, ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; return q.x > x0 + ox && q.x < x1 + ox && q.z > z0 + oz && q.z < z1 + oz; });
  let tx, tz; if (mine.length) { mine.sort((a, b) => Math.hypot(a.x - ix, a.z - iz) - Math.hypot(b.x - ix, b.z - iz)); const q = mine[0], dx = ix - q.x, dz = iz - q.z, d = Math.hypot(dx, dz) || 1; tx = q.x + dx / d * 2.8; tz = q.z + dz / d * 2.8; } else [tx, tz] = pt(s, u, 5);
  if (sh.mode === 'armar') { const ids = shuf(ARMAR[sh.g]).slice(0, 1 + rnd(2)); c.its = ids.map(id => { const r = REC[id]; const skip = r.opt.length && rnd(3) === 0 ? pick(r.opt) : null; return { id, skip, all: shuf([...new Set([...r.st, ...SPARE.slice(0, 3)])]) }; }); c.k = 0; c.stack = [];
    c.say = `Hola, quiero ${c.its.map(x => REC[x.id].n.toLowerCase() + (x.skip ? ' sin ' + x.skip.replace(/^\S+ /, '').toLowerCase() : '')).join(' y ')}.`; }
  else if (sh.mode === 'sabores') { const k = 1 + rnd(3); c.want = shuf(SAB).slice(0, k); c.got = []; c.say = `Quiero un ${pick(['cucurucho', 'vasito', 'cuarto kilo'])} de ${c.want.map(x => x.replace(/^\S+ /, '')).join(', ')}.`; }
  else { const L = listOf(sh.g), ok = L.filter(x => sh.cats.includes(x[1])), t = pick(ok); c.target = t; if (rnd(2)) { c.say = `Buenas, ¿tenés ${t[0].replace(/^\S+ /, '').toLowerCase()}?`; c.ok = (x) => x[0] === t[0]; } else { c.say = `Buscaba ${CATQ[t[1]]}, ¿qué me recomendás?`; c.ok = (x) => x[1] === t[1]; } }
  p.goto(ix, iz, () => p.goto(tx, tz, () => { c.state = 'asking'; p.say(c.say, 999); hooks.toast('🧑 Llegó un cliente: acercate y atendelo.'); })); }
function leave(ok) { const sh = J.sh, c = sh && sh.c; if (!c) return; c.state = 'leaving'; const s = sh.spec, u = s.doorU ?? wid(s) / 2, [ix, iz] = pt(s, u, 2.2), [ox, oz] = pt(s, u, -3);
  c.person.goto(ix, iz, () => c.person.goto(ox, oz, () => { c.person.remove(); if (J.sh === sh) { sh.c = null; sh.n++; sh.wait = 4 + rnd(5); if (sh.n >= sh.N) sh.wait = 1.5; } }), 3); }
function result(ok, val) { const sh = J.sh, c = sh.c; closeDlg(); J.hand = null;
  if (ok) { const pay = Math.max(100, Math.round(val / 10) * 10); sh.total += pay; sh.ok++; earn(pay); c.person.say('¡Gracias! 😊', 3); hooks.toast(`✅ Cliente conforme: +${fmt(pay)}`); } else { c.person.say('¡Eso no es lo que pedí! 😠', 3); hooks.toast('❌ Te equivocaste: el cliente se va enojado'); } leave(ok); }
function endShift(msg) { const sh = J.sh; J.sh = null; J.hand = null; if (!sh) return; if (sh.c) { sh.c.person.remove(); } const t = sh.total; open(`<h3>💼 Fin del turno</h3>${msg ? '<p>' + esc(msg) + '</p>' : ''}<p>Atendiste bien a <b>${sh.ok}</b> de ${sh.n} clientes.<br>Ganaste <b>${fmt(t)}</b> en este turno. Tu dinero: ${fmt(E.money)}</p><button id="ecoX">Listo</button>`); $('ecoX').onclick = closeDlg; }
function deliver() { const c = J.sh.c; result(c.ok(J.hand), 500 + rnd(500)); }
function openGond(gi) { const sh = J.sh, cs = sh.cats, cat = gi >= 0 ? cs[gi % cs.length] : null, L = listOf(sh.g).filter(x => cat ? x[1] === cat : cs.includes(x[1]));
  open(`<h3>🧺 ${cat ? 'Góndola: ' + CATN[cat] : 'Productos del local'}</h3><p>Elegí qué llevarle al cliente:</p><div class="wb">${L.map(x => `<button data-i="${esc(x[0])}">${x[0]}</button>`).join('')}</div><button class="g" id="ecoX">Cerrar</button>`);
  $('ecoX').onclick = closeDlg; dlg.querySelectorAll('[data-i]').forEach(b => b.onclick = () => { J.hand = L.find(x => x[0] === b.dataset.i); closeDlg(); hooks.toast(`🧺 Llevás: ${J.hand[0]}. Buscá al cliente y entregáselo.`); }); }
function drawPrep() { const sh = J.sh, c = sh.c; let body = '';
  if (sh.mode === 'armar') { const it = c.its[c.k], r = REC[it.id];
    body = `<p>Armando <b>${r.e} ${r.n}</b> (${c.k + 1}/${c.its.length}). Apilá los ingredientes en el orden correcto, de abajo hacia arriba:</p><div class="wb">${it.all.map(x => `<button data-i="${esc(x)}">${x}</button>`).join('')}</div><p>Pila: <b>${c.stack.length ? c.stack.join(' → ') : '—'}</b></p><div class="wr"><button id="wOk">Entregar ✔</button><button class="g" id="wClr">Tirar y rehacer</button><button class="g" id="ecoX">Cerrar</button></div>`; }
  else { body = `<div class="wb">${SAB.map(x => `<button data-i="${x}" class="${c.got.includes(x) ? 'sel' : ''}">${x}</button>`).join('')}</div><p>En el envase: <b>${c.got.length ? c.got.join(', ') : '—'}</b></p><div class="wr"><button id="wOk">Entregar ✔</button><button class="g" id="wClr">Vaciar</button><button class="g" id="ecoX">Cerrar</button></div>`; }
  open(`<h3>👨‍🍳 ${esc(sh.spec.name || 'Cocina')}</h3><p class="wc">🧑 «${esc(c.say)}»</p>` + body + '<style>.wc{font-size:16px;background:#eef3fb;border-radius:12px;padding:10px}.wb{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.wb button.sel{background:#1c9b4f}.wr{display:flex;gap:8px;flex-wrap:wrap}</style>');
  $('ecoX').onclick = closeDlg; dlg.querySelectorAll('[data-i]').forEach(b => b.onclick = () => { const v = b.dataset.i; if (sh.mode === 'armar') c.stack.push(v); else { const k = c.got.indexOf(v); if (k >= 0) c.got.splice(k, 1); else c.got.push(v); } drawPrep(); });
  $('wClr').onclick = () => { c.stack = []; c.got = []; drawPrep(); };
  $('wOk').onclick = () => { if (sh.mode === 'armar') { const it = c.its[c.k], r = REC[it.id], want = r.st.filter(x => x !== it.skip); const good = want.length === c.stack.length && want.every((x, i) => x === c.stack[i]); if (!good) { result(false, 0); return; } c.k++; c.stack = []; if (c.k < c.its.length) { drawPrep(); return; } result(true, c.its.reduce((a, x) => a + REC[x.id].v, 0) * 0.3); }
    else { const good = c.got.length === c.want.length && c.want.every(x => c.got.includes(x)); result(good, 700 + c.want.length * 250); } }; }
