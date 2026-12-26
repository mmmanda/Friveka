// Economía: dinero, hambre y sed, mochila, compras en locales, autos propios. Todo se guarda en el navegador (localStorage).
const KEY = 'friveka.eco.v1';
const DEF = { money: 3000, hunger: 90, thirst: 90, inv: {}, cars: [], t: 0 };
export const E = Object.assign({}, DEF, (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })());
E.inv = E.inv || {}; E.cars = E.cars || [];
let goalEl = null;
const noEmoji = s => (s || '').replace(/[\p{Extended_Pictographic}\uFE0F\u200D]/gu, '').replace(/\s{2,}/g, ' ').trim();
export const goalText = () => noEmoji(_goal());
const _goal = () => { if (window.__tutText) return window.__tutText; const now = Date.now(); if (J.sh) return '🎯 Atendé al cliente (T)'; if (E.job) return `🎯 Empleo: ${E.job.name} · empezá turno`; if (unreadMails()) return '📧 Mail nuevo (📱 FMail)'; if ((E.cvs || []).some(c => now < c.t + CVWAIT) || (E.apps || []).some(a => !a.done)) return '⏳ Esperando respuesta (📱 FMail)'; return '🎯 Conseguí empleo (local o 📱 Chrome)'; };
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
import * as THREE from 'three';
import { spawnPerson } from './people.js';
import { brandOfKind, brandById } from './web.js';
let bar, dlg, shopBtn, curSpec = null, tick0 = 0;
export function initEcon(h) {
  hooks = h;
  const css = document.createElement('style'); css.textContent = `#eco{position:fixed;left:50%;top:44px;translate:-50% 0;z-index:20;display:flex;flex-direction:row;align-items:center;gap:5px;font:600 11px system-ui,sans-serif;color:#fff;pointer-events:none}#eco .row{pointer-events:auto;background:rgba(12,22,40,.55);border-radius:999px;padding:3px 8px;backdrop-filter:blur(6px);display:flex;align-items:center;gap:4px}#eco .ei{width:13px;height:13px;flex:none}#eco #ecoB{width:auto;gap:3px}#eco #ecoB .b{width:34px}#eco .b{height:3px;border-radius:2px;background:rgba(255,255,255,.2);overflow:hidden;margin:0 4px 0 0}#eco .b i{display:block;height:100%;background:#f5a623}#eco .b.t i{background:#3aa0ff}#eco .b.low i{background:#ff4a3a}#eco button{pointer-events:auto;border:0;border-radius:999px;padding:4px 7px;font:700 11px system-ui;background:rgba(42,109,240,.75);color:#fff;cursor:pointer;display:flex;align-items:center}#eco #ecoAct{padding:6px 11px}#ecoDlg{position:fixed;inset:0;z-index:60;background:rgba(5,10,20,.55);display:flex;align-items:center;justify-content:center}#ecoDlg.hidden,#eco .hidden,body.intro #eco{display:none}#ecoDlg .card{background:#fff;color:#12203a;border-radius:16px;min-width:300px;max-width:min(92vw,460px);max-height:84vh;overflow:auto;padding:14px 16px;font:500 15px system-ui}#ecoDlg h3{margin:0 0 8px;font-size:17px}#ecoDlg .it{display:flex;align-items:center;gap:8px;padding:7px 0;border-top:1px solid #e3e9f3}#ecoDlg .it span{flex:1}#ecoDlg .it small{opacity:.65}#ecoDlg button{border:0;border-radius:9px;padding:7px 12px;font:700 14px system-ui;background:#2a6df0;color:#fff;cursor:pointer}#ecoDlg button.g{background:#dde6f4;color:#12203a}body.weak #canvasWrap,body.weak canvas{filter:blur(2px) saturate(.7)}`; document.head.appendChild(css);
  bar = el('div', 'eco', `<div class="row" id="ecoM"></div><div class="row" id="ecoB"><svg class="ei"><use href="#i-food"/></svg><div class="b" id="ecoH"><i></i></div><svg class="ei"><use href="#i-drop"/></svg><div class="b t" id="ecoT"><i></i></div></div><button id="ecoInv" title="Mochila (I)"><svg class="ei"><use href="#i-bag"/></svg></button><button id="ecoShop" class="hidden" title="Comprar (B)"><svg class="ei"><use href="#i-coin"/></svg></button><button id="ecoAct" class="hidden">T</button>`);
  goalEl = el('div', 'ecoGoal', '', ''); goalEl.onclick = () => goalEl.classList.toggle('open'); { const st = document.createElement('style'); st.textContent = '#ecoGoal{position:fixed;left:50%;top:74px;translate:-50% 0;z-index:19;width:26px;height:26px;padding:0;border-radius:50%;white-space:nowrap;overflow:hidden;text-indent:-999px;background-image:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27%3E%3Ccircle cx=%2712%27 cy=%2712%27 r=%278%27 fill=%27none%27 stroke=%27%23ffe9a8%27 stroke-width=%272%27/%3E%3Ccircle cx=%2712%27 cy=%2712%27 r=%273.5%27 fill=%27%23ffe9a8%27/%3E%3C/svg%3E");background-size:16px;background-position:center;background-repeat:no-repeat;pointer-events:auto;background-color:rgba(12,22,40,.72);color:#ffe9a8;font:600 10.5px system-ui,sans-serif;text-align:center}#ecoGoal.open{width:auto;height:auto;text-indent:0;background-image:none;padding:4px 10px;border-radius:12px;white-space:normal;max-width:min(300px,80vw)}#ecoGoal:empty{display:none}body.intro #ecoGoal{display:none}'; document.head.appendChild(st); }
  dlg = el('div', 'ecoDlg', '', 'hidden'); dlg.addEventListener('click', e => { if (e.target === dlg) closeDlg(); });
  $('ecoInv').onclick = openInv; $('ecoShop').onclick = openShop; $('ecoAct').onclick = doAct;
  addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; if (document.body.classList.contains('driving') && (e.code === 'KeyB')) return; if (e.code === 'KeyI') (dlg.classList.contains('hidden') ? openInv : closeDlg)(); if (e.code === 'KeyB') (dlg.classList.contains('hidden') ? openShop : closeDlg)(); if (e.code === 'KeyT' && dlg.classList.contains('hidden')) doAct(); if (e.code === 'Escape') closeDlg(); });
  render();
}
function render() { if (!bar) return; $('ecoM').innerHTML = '<svg class="ei"><use href="#i-coin"/></svg>' + fmt(E.money); const h = Math.max(0, Math.min(100, E.hunger)), t = Math.max(0, Math.min(100, E.thirst));
  $('ecoH').firstChild.style.width = h + '%'; $('ecoT').firstChild.style.width = t + '%'; $('ecoH').classList.toggle('low', h < 20); $('ecoT').classList.toggle('low', t < 20); }
export function tickEcon(dt) {
  tickJobs(dt); if (E.infr > 0) { E.infrD = (E.infrD || 0) + dt; if (E.infrD > 600) { E.infrD = 0; E.infr--; save(); } }
  E.hunger -= dt * 100 / 2400; E.thirst -= dt * 100 / 1500; E.hunger = Math.max(0, E.hunger); E.thirst = Math.max(0, E.thirst);
  document.body.classList.toggle('weak', E.hunger < 8 || E.thirst < 8);
  tick0 += dt; if (tick0 > 1) { tick0 = 0; render(); if (goalEl) goalEl.textContent = goalText(); const g = curG(); $('ecoShop').classList.toggle('hidden', !(g && dlg.classList.contains('hidden'))); curSpec = null;
    E.t = (E.t || 0) + 1; if (E.hunger < 20 && E.t % 40 === 1) hooks.toast('🍔 Tenés hambre: comprá algo de comer'); if (E.thirst < 20 && E.t % 40 === 11) hooks.toast('💧 Tenés sed: comprá algo de tomar'); if (Math.random() < 0.05) save(); }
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
// Cada lugar tiene su propio trabajo: ARMAR (cocinas: ingredientes por separado), BUSCAR/GUIAR (góndolas), SERVIR (derivar a la ventanilla correcta), ENSEÑAR (escuela).
// Para trabajar hay que tener empleo: currículum en el local (40%) o postulación web de la cadena (60%, si te rechazan queda vedada toda la cadena).
const CVWAIT = 5 * 60 * 1000, CVP = 0.4, WEBP = 0.6;
const NOWORK = [];
const canWork = (s) => !!s && !NOWORK.some(k => String(s.kind).startsWith(k));
const rnd = (n) => Math.floor(Math.random() * n), pick = (a) => a[rnd(a.length)];
const shuf = (a) => a.map(x => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
const esc = (t) => String(t).replace(/</g, '&lt;');
const cvOf = (s) => (E.cvs || []).find(c => c.key === s.key);
const brandOf = (s) => brandOfKind(s.kind);
// ---- correo (FMail) ----
export function mails() { const now = Date.now(); const a = (E.cvs || []).filter(c => now >= c.t + CVWAIT).map(c => ({ t: c.t + CVWAIT, ok: c.ok, subj: c.ok ? `¡Quedaste! Respuesta de ${c.name}` : `Respuesta a tu postulación — ${c.name}`, body: c.ok ? `Hola, revisamos tu currículum y nos gustaría que te sumes al equipo de ${c.name}. Pasá por el local y hablá con un compañero para aceptar el puesto. ¡Te esperamos!` : `Hola, gracias por postularte a ${c.name}. Por ahora seguimos con otros candidatos. ¡Suerte!` }));
  return [...a, ...(E.inbox || [])].sort((x, y) => y.t - x.t); }
export const unreadMails = () => (E.cvs || []).filter(c => Date.now() >= c.t + CVWAIT && !c.seen).length + (E.inbox || []).filter(m => !m.seen).length;
export function markMailsSeen() { let ch = false; for (const c of E.cvs || []) if (!c.seen && Date.now() >= c.t + CVWAIT) { c.seen = true; ch = true; } for (const m of E.inbox || []) if (!m.seen) { m.seen = true; ch = true; } if (ch) save(); }
function post(subj, body, ok, go) { (E.inbox = E.inbox || []).push({ t: Date.now(), subj, body, ok, go: go || null, seen: false }); save(); hooks.toast('📧 Tenés un mail nuevo en FMail (en tu celular).'); const b = document.getElementById('phoneBtn'); if (b) b.classList.add('ping'); }
function assignLocal(b, why) { const L = (hooks.allSpecs ? hooks.allSpecs(b.kinds) : []).filter(x => x.key !== (E.job && E.job.key)); if (!L.length) return null; const q = pick(L); E.job = { key: q.key, name: q.name || b.n, kind: q.kind, brand: b.id }; save();
  post(`${b.n}: tu local de hoy`, `${why} Tu local asignado para este día de trabajo es «${q.name || b.n}». Presentate con un compañero y tocá «Empezar turno».`, true, { n: q.name || b.n, x: q.x, z: q.z }); return q; }
function mailTick() { const now = Date.now();
  for (const c of E.cvs || []) if (!c.told && now >= c.t + CVWAIT) { c.told = true; save(); hooks.toast('📧 Tenés un mail nuevo en FMail (en tu celular).'); const b = document.getElementById('phoneBtn'); if (b) b.classList.add('ping'); }
  for (const a of E.apps || []) if (!a.done && now >= a.t + CVWAIT) { a.done = true; const b = brandById(a.brand); if (!b) continue; if (a.ok) { if (!assignLocal(b, `¡Felicitaciones! Tu postulación a ${b.n} fue aceptada.`)) post(`${b.n}: postulación aceptada`, 'Quedaste, pero no tenemos locales disponibles por ahora.', true); } else if (!(E.job && E.job.brand === b.id)) { (E.banned = E.banned || {})[b.id] = Date.now() + 20 * 60000; post(`${b.n}: postulación rechazada`, `Hola, gracias por postularte a ${b.n}. Tu perfil no fue seleccionado y no vamos a poder contratarte en ninguno de nuestros locales de la provincia.`, false); } save(); }
  if (E.drv && !E.drv.done && now >= E.drv.t + CVWAIT) { E.drv.done = true; const ok = (E.infr || 0) < 10; E.drv.ok = ok; post(ok ? 'Uber: ¡ya sos conductor!' : 'Uber: solicitud rechazada', ok ? 'Revisamos tu historial: está todo en orden. Abrí la app de Uber y tocá «Conectarse» para recibir viajes. Cuidá tus infracciones: perder la calificación puede costarte la cuenta.' : `Revisamos tu historial de manejo (${E.infr} infracciones) y no cumplís los requisitos para ser conductor. Manejá mejor y volvé a intentarlo.`, ok); save(); } }
// postulación por web (Chrome del celular)
const isBan = id => { const v = E.banned && E.banned[id]; if (!v) return false; if (v === true) { E.banned[id] = Date.now() + 20 * 60000; save(); return true; } if (v <= Date.now()) { delete E.banned[id]; save(); return false; } return true; };
export function brandState(id) { const b = brandById(id); return { banned: !!(isBan(id)), applied: !!(E.apps || []).find(a => a.brand === id && !a.done), working: !!(E.job && E.job.brand === id) }; }
export function applyBrand(id) { const st = brandState(id); if (st.banned || st.applied || st.working || E.job) return false; (E.apps = E.apps || []).push({ brand: id, t: Date.now(), ok: Math.random() < WEBP, done: false }); save(); hooks.toast('📨 Postulación enviada. La respuesta llega por FMail en unos 5 minutos.'); return true; }
export function applyUber() { if (E.drv && !E.drv.done) return 'wait'; if (E.drv && E.drv.ok) return 'ok'; E.drv = { t: Date.now(), done: false, ok: false }; save(); hooks.toast('📨 Solicitud enviada a Uber. Te responden por FMail en unos 5 minutos.'); return 'sent'; }
export const uberDriverOk = () => !!(E.drv && E.drv.ok);
export const saveEco = () => save();
export const addInfraction = () => { E.infr = (E.infr || 0) + 1; save(); };

// ---- catálogos por tipo de local ----
const SUPER = { beb: ['🥛 Leche', '💧 Agua', '🧃 Jugo', '🥤 Gaseosa'], com: ['🍝 Fideos', '🍚 Arroz', '🥫 Atún en lata', '🧀 Queso', '🥚 Huevos'], dul: ['🍪 Galletitas', '🍫 Alfajor', '🍬 Caramelos'], lim: ['🧼 Jabón', '🧴 Lavandina', '🧻 Papel higiénico'], fru: ['🍎 Manzanas', '🍌 Bananas', '🍋 Limones'], cong: ['🍕 Pizza congelada', '🥟 Empanadas congeladas', '🍟 Papas congeladas'] };
const SUPERN = { beb: 'Bebidas', com: 'Almacén', dul: 'Golosinas', lim: 'Limpieza', fru: 'Frutas y verduras', cong: 'Congelados' };
const SUPERQ = { beb: 'Buscaba algo para tomar, ¿qué tenés?', com: 'Necesito algo para cocinar, ¿qué me recomendás?', dul: 'Quiero algo dulce, ¿dónde hay?', lim: 'Busco algo para limpiar la casa.', fru: 'Quiero llevar fruta, ¿me ayudás?', cong: 'Busco algo congelado.' };
const FARMA = { ana: ['💊 Ibuprofeno', '💊 Paracetamol'], tos: ['🍯 Jarabe para la tos', '🍬 Pastillas para la garganta'], pa: ['🩹 Curitas', '🧴 Alcohol en gel', '🩺 Vendas'], hig: ['🧼 Jabón', '🪥 Cepillo de dientes', '🧴 Shampoo'] };
const FARMAN = { ana: 'Analgésicos', tos: 'Resfrío y tos', pa: 'Primeros auxilios', hig: 'Higiene' };
const FARMAQ = { ana: 'Me duele la cabeza, ¿qué me das?', tos: 'Tengo tos, ¿qué me recomendás?', pa: 'Me corté el dedo, necesito algo', hig: 'Necesito algo de higiene personal' };
const ROPA = { rem: ['👕 Remera', '👕 Musculosa', '👚 Camisa'], pan: ['👖 Jean', '🩳 Short', '👖 Pantalón de vestir'], cal: ['👟 Zapatillas', '🥾 Botas', '🩴 Ojotas'], abr: ['🧥 Campera', '🧶 Buzo', '🧣 Bufanda'] };
const ROPAN = { rem: 'Remeras', pan: 'Pantalones', cal: 'Calzado', abr: 'Abrigos' };
const ELEC = { cel: ['📱 Celular', '🔌 Cargador', '🎧 Auriculares'], tv: ['📺 Televisor', '📡 Antena', '🎮 Consola'], hog: ['🧺 Lavarropas', '❄ Aire acondicionado', '🍳 Microondas'], aud: ['🔊 Parlante', '🎸 Guitarra', '🎹 Teclado'] };
const ELECN = { cel: 'Celulares', tv: 'TV y juegos', hog: 'Electrodomésticos', aud: 'Audio' };
const LIBRO = { lib: ['📚 Novela', '📖 Cuento infantil', '📘 Diccionario'], uti: ['✏️ Lapicera', '📓 Cuaderno', '📏 Regla'], ofi: ['📎 Clips', '🗂 Carpeta', '🖨 Resma de hojas'] };
const LIBRON = { lib: 'Libros', uti: 'Útiles', ofi: 'Oficina' };
const PAN = { pan: ['🥖 Pan francés', '🍞 Pan lactal', '🥯 Pan de salvado'], fac: ['🥐 Medialuna', '🍩 Bolita de fraile', '🥧 Vigilante'], sal: ['🥟 Empanada', '🍕 Prepizza', '🧀 Chipá'] };
const PANN = { pan: 'Panes', fac: 'Facturas', sal: 'Salados' };
const OPT = { arm: ['👓 Armazón clásico', '👓 Armazón deportivo', '👓 Armazón infantil'], sol: ['🕶 Lentes de sol', '🕶 Aviador'], cui: ['🧴 Líquido para lentes', '🧽 Paño de limpieza'] };
const OPTN = { arm: 'Armazones', sol: 'Lentes de sol', cui: 'Cuidado' };
const VIV = { pla: ['🌱 Plantín de tomate', '🌵 Cactus', '🌿 Helecho'], mac: ['🪴 Maceta chica', '🪴 Maceta grande'], tie: ['🟫 Tierra fértil', '🧪 Fertilizante', '💧 Regadera'] };
const VIVN = { pla: 'Plantas', mac: 'Macetas', tie: 'Tierra e insumos' };
const mk = (D, N, Q) => ({ mode: 'fetch', D, N, Q: Q || {} });
const FETCH = { optica: mk(OPT, OPTN), vivero: mk(VIV, VIVN), super: mk(SUPER, SUPERN, SUPERQ), farma: mk(FARMA, FARMAN, FARMAQ), ropa: mk(ROPA, ROPAN), electro: mk(ELEC, ELECN), libro: mk(LIBRO, LIBRON), pan: mk(PAN, PANN) };
const KIND_FETCH = { open25: 'super', almacen: 'super', despensa: 'super', kiosco_mun: 'super', tucuman: 'super', rodriguez: 'super', el_sol: 'super', dia: 'super', carrefour: 'super', laanonima: 'super', chango: 'super', coto: 'super', joshua: 'super', mckio: 'super', farmacity: 'farma', zapatillas: 'ropa', marathon: 'ropa', moda: 'ropa', calzados: 'ropa', fravega: 'electro', musimundo: 'electro', electro: 'electro', libreria: 'libro', panaderia: 'pan', optica: 'optica', vivero: 'vivero' };
// ARMAR: ingredientes en estaciones de cocina; el pedido trae variantes («sin queso», «con azúcar»)
const REC = {
  hamb: { n: 'hamburguesa', st: ['🍞 Pan de abajo', '🥩 Carne', '🧀 Queso', '🥬 Lechuga', '🍅 Tomate', '🍞 Pan de arriba'], opt: ['🧀 Queso', '🥬 Lechuga', '🍅 Tomate'], v: 1300 },
  papas: { n: 'papas fritas', st: ['🥔 Papas', '🧂 Sal'], opt: ['🧂 Sal'], v: 800 }, gaseosa: { n: 'gaseosa', st: ['🥤 Vaso', '🧊 Hielo', '🍾 Gaseosa'], opt: ['🧊 Hielo'], v: 450 },
  pollo: { n: 'combo de pollo', st: ['🍗 Pollo frito', '🥔 Papas', '🥫 Salsa'], opt: ['🥫 Salsa'], v: 1900 }, sandw: { n: 'sándwich', st: ['🍞 Pan de miga', '🥓 Jamón', '🧀 Queso', '🥬 Lechuga'], opt: ['🥬 Lechuga', '🧀 Queso'], v: 1100 },
  solo: { n: 'café solo', st: ['☕ Taza', '🫘 Café'], opt: [], add: ['🍬 Azúcar'], v: 700 }, leche: { n: 'café con leche', st: ['☕ Taza', '🫘 Café', '🥛 Leche'], opt: [], add: ['🍬 Azúcar'], v: 800 }, cort: { n: 'cortado', st: ['☕ Taza', '🫘 Café', '🥛 Leche'], opt: [], add: ['🍬 Azúcar'], v: 850 }, tostado: { n: 'tostado', st: ['🍞 Pan lactal', '🧀 Queso', '🥓 Jamón'], opt: ['🧀 Queso', '🥓 Jamón'], v: 1500 }, medialuna: { n: 'medialuna', st: ['🥐 Medialuna'], opt: [], v: 450 },
  cuc: { n: 'cucurucho', st: ['🍦 Cucurucho'], opt: [], flav: true, v: 900 }, vaso: { n: 'vasito', st: ['🥣 Vasito'], opt: [], flav: true, v: 900 }, cuarto: { n: 'cuarto kilo', st: ['📦 Envase de 1/4'], opt: [], flav: true, v: 1600 },
};
const SAB = ['🍫 Chocolate', '🍓 Frutilla', '🍮 Dulce de leche', '🍋 Limón', '🥜 Granizado', '🍌 Banana split', '🥥 Coco', '🍦 Vainilla', '🍒 Cereza', '☕ Café'];
const BUILD = {
  fast: { recs: ['hamb', 'papas', 'gaseosa'], st: [['pan', '🍞 Panera', ['🍞 Pan de abajo', '🍞 Pan de arriba', '🍞 Pan de miga']], ['pla', '🔥 Plancha', ['🥩 Carne', '🍗 Pollo frito', '🥓 Jamón']], ['hel', '🧊 Heladera', ['🧀 Queso', '🥬 Lechuga', '🍅 Tomate', '🥒 Pepino', '🧅 Cebolla']], ['fre', '🍟 Freidora', ['🥔 Papas']], ['sal', '🧂 Aderezos', ['🧂 Sal', '🥫 Salsa', '🥫 Ketchup']], ['dis', '🥤 Dispenser', ['🥤 Vaso', '🧊 Hielo', '🍾 Gaseosa']], ['tac', '🗑 Tacho', []]] },
  cafe: { recs: ['solo', 'leche', 'cort', 'tostado', 'medialuna'], st: [['caf', '☕ Cafetera', ['☕ Taza', '🫘 Café']], ['lec', '🥛 Heladera', ['🥛 Leche', '🧀 Queso', '🥓 Jamón']], ['azu', '🍬 Azúcar', ['🍬 Azúcar', '🍯 Edulcorante']], ['vit', '🥐 Vitrina', ['🥐 Medialuna', '🍞 Pan lactal', '🍰 Torta']], ['tac', '🗑 Tacho', []]] },
  helado: { recs: ['cuc', 'vaso', 'cuarto'], st: [['env', '🍦 Envases', ['🍦 Cucurucho', '🥣 Vasito', '📦 Envase de 1/4']], ['vit', '🍨 Vitrina de sabores', SAB], ['tac', '🗑 Tacho', []]] },
};
const KIND_BUILD = { mcdonalds: 'fast', burgerking: 'fast', kfc: 'fast', mostaza: 'fast', wendys: 'fast', subway: 'fast', starbucks: 'cafe', cafe_aire: 'cafe', havanna: 'cafe', grido: 'helado', freddo: 'helado', tucu: 'helado', mcpostres: 'helado' };
// SERVIR: el cliente cuenta lo que necesita y hay que llevarlo a la ventanilla/sector correcto (o contestarle, en la escuela)
const SERVE = {
  banco: { st: [['dep', '💵 Caja de depósitos'], ['ext', '🏧 Extracciones'], ['pre', '📑 Préstamos'], ['cuen', '🪪 Apertura de cuentas']], needs: [['Quiero depositar mi sueldo.', 'dep'], ['Necesito sacar plata.', 'ext'], ['Quisiera pedir un préstamo.', 'pre'], ['Quiero abrir una cuenta.', 'cuen']] },
  municipalidad: { st: [['tra', '🚗 Tránsito'], ['com', '🏪 Habilitaciones'], ['reg', '📜 Registro civil'], ['imp', '🧾 Impuestos']], needs: [['Vengo a renovar mi licencia de conducir.', 'tra'], ['Quiero habilitar mi negocio.', 'com'], ['Necesito una partida de nacimiento.', 'reg'], ['Tengo que pagar la patente.', 'imp']] },
  salud: { st: [['gua', '🚑 Guardia'], ['ped', '🧸 Pediatría'], ['lab', '🧪 Laboratorio'], ['far', '💊 Farmacia']], needs: [['¡Me duele muchísimo el pecho!', 'gua'], ['Mi hijo tiene fiebre desde ayer.', 'ped'], ['Vengo a hacerme un análisis de sangre.', 'lab'], ['Vengo a retirar mi medicación.', 'far']] },
  kinder: { st: [['coc', '🍽 Comedor'], ['jue', '🧩 Juegos'], ['cam', '🛏 Siesta'], ['ban', '🚽 Baño']], needs: [['¡Tengo hambre!', 'coc'], ['¿Podemos jugar con los bloques?', 'jue'], ['Tengo sueño…', 'cam'], ['Seño, tengo que ir al baño.', 'ban']] },
  biblioteca: { st: [['avn', '🗺 Aventuras'], ['cie', '🔬 Ciencias'], ['inf', '🧸 Infantil'], ['his', '🏛 Historia']], needs: [['Busco un libro de aventuras.', 'avn'], ['Necesito algo sobre el sistema solar.', 'cie'], ['Es para un nene de 5 años, algo con dibujos.', 'inf'], ['Busco la historia de Friveka.', 'his']] },
  cef: { st: [['nat', '🏊 Pileta'], ['fut', '⚽ Cancha'], ['gim', '🏋 Gimnasio'], ['ins', '📝 Inscripciones']], needs: [['Quiero aprender a nadar.', 'nat'], ['Vengo al partido de fútbol.', 'fut'], ['Quiero entrenar con pesas.', 'gim'], ['Quiero anotarme en una actividad.', 'ins']] },
  ypf: { st: [['naf', '⛽ Surtidor de nafta'], ['gas', '🛢 Surtidor de gasoil'], ['aire', '💨 Aire y agua'], ['tie', '🏪 Tienda']], needs: [['Cargame nafta súper, por favor.', 'naf'], ['Mi camioneta anda a gasoil.', 'gas'], ['Necesito inflar las gomas.', 'aire'], ['Quiero comprar un café.', 'tie']] },
  cine: { st: [['bol', '🎟 Boletería'], ['can', '🍿 Candy bar'], ['sal', '🎬 Sala 1'], ['ban', '🚻 Baños']], needs: [['Quiero dos entradas.', 'bol'], ['Quiero pochoclo grande.', 'can'], ['Ya tengo entrada, ¿dónde es la sala?', 'sal'], ['¿Dónde están los baños?', 'ban']] },
  paseo: { st: [['ent', '🚪 Entrada'], ['com', '🍔 Patio de comidas'], ['ban', '🚻 Baños'], ['est', '🅿 Estacionamiento']], needs: [['¿Dónde puedo comer algo?', 'com'], ['¿Por dónde están los baños?', 'ban'], ['Dejé el auto mal estacionado, ¿dónde queda la cochera?', 'est'], ['Me perdí, ¿por dónde se sale?', 'ent']] },
  centro_atencion: { st: [['rec', '📬 Reclamos'], ['con', '❓ Consultas'], ['pag', '💳 Pagos'], ['tra', '🗂 Trámites']], needs: [['Vengo a hacer un reclamo.', 'rec'], ['Tengo una consulta.', 'con'], ['Vengo a pagar una factura.', 'pag'], ['Necesito iniciar un trámite.', 'tra']] },
};
SERVE.hospital = SERVE.salud; SERVE.teatro = SERVE.cine; SERVE.bomberos = { st: [['cam', '🚒 Autobomba'], ['rad', '📻 Sala de radio'], ['amb', '🚑 Ambulancia'], ['cap', '🎓 Capacitación']], needs: [['¡Hay un incendio en mi cocina!', 'cam'], ['Quiero avisar de un accidente.', 'rad'], ['Mi vecino se descompensó.', 'amb'], ['Quiero hacer el curso de primeros auxilios.', 'cap']] };
SERVE.universidad = { st: [['sec', '📋 Secretaría'], ['aul', '🎓 Aulas'], ['bib', '📚 Biblioteca'], ['bec', '💰 Becas']], needs: [['Quiero inscribirme a una carrera.', 'sec'], ['¿Dónde cursa Cálculo I?', 'aul'], ['Necesito sacar un libro de la facultad.', 'bib'], ['Quiero consultar por una beca.', 'bec']] };
SERVE.shopping = SERVE.paseo; SERVE.comunitario = SERVE.centro_atencion; SERVE.ypffull = SERVE.ypf;
const QUIZ = [['Seño, ¿cuánto es 7 × 8?', ['54', '56', '64'], 1], ['¿Cuál es la capital de Friveka?', ['Laguna Grande', 'Ciudad de Friveka', 'Valle Hondo'], 1], ['¿Cuánto es 100 ÷ 4?', ['20', '25', '40'], 1], ['¿De qué color es el cielo despejado?', ['Verde', 'Rojo', 'Azul'], 2], ['¿Cuántos lados tiene un triángulo?', ['3', '4', '5'], 0], ['¿Qué animal hace «muuu»?', ['La vaca', 'El perro', 'El gato'], 0], ['¿Cuánto es 9 + 6?', ['14', '15', '16'], 1], ['¿Cuántos días tiene una semana?', ['5', '6', '7'], 2]];
const kindDef = (k) => KIND_BUILD[k] ? { mode: 'build', def: BUILD[KIND_BUILD[k]] } : KIND_FETCH[k] ? { mode: 'fetch', def: FETCH[KIND_FETCH[k]] } : k === 'escuela' ? { mode: 'quiz' } : k === 'comisaria' ? { mode: 'patrol' } : SERVE[k] ? { mode: 'serve', def: SERVE[k] } : null;

const J = { sh: null, hand: null, tray: [] }; let act = null, actT = 0;
const P = () => hooks.player();
const staffNearP = () => { const p = P(), out = []; hooks.staffNear(p.x, p.z, 4.5, out); return out; };
function curG() { const s = hooks.spec && hooks.spec(); if (!s || !staffNearP().length) return null; return KIND2G[s.kind] || null; }
function pt(s, u, v) { const [x0, z0, x1, z1] = s.rect, ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; let x, z; switch (s.door) { case 'N': x = x1 - u; z = z0 + v; break; case 'S': x = x0 + u; z = z1 - v; break; case 'W': x = x0 + v; z = z0 + u; break; default: x = x1 - v; z = z1 - u; } return [x + ox, z + oz]; }
const wid = (s) => (s.door === 'N' || s.door === 'S') ? s.rect[2] - s.rect[0] : s.rect[3] - s.rect[1], dep = (s) => (s.door === 'N' || s.door === 'S') ? s.rect[3] - s.rect[1] : s.rect[2] - s.rect[0];
function labelSprite(text, col) { const c = document.createElement('canvas'); c.width = 384; c.height = 80; const g = c.getContext('2d'); g.fillStyle = col || 'rgba(11,31,63,.88)'; g.beginPath(); g.roundRect(4, 6, 376, 68, 22); g.fill(); g.fillStyle = '#fff'; g.font = '700 34px system-ui,Arial,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 192, 42); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthWrite: false, transparent: true })); sp.scale.set(3.2, 0.67, 1); return sp; }
function staffOf(s) { const [x0, z0, x1, z1] = s.rect, ox = s.tile[0] * 4000, oz = s.tile[1] * 4000, c = pt(s, wid(s) / 2, dep(s) / 2), out = []; hooks.staffNear(c[0], c[1], Math.max(wid(s), dep(s)), out); return out.filter(q => q.x > x0 + ox && q.x < x1 + ox && q.z > z0 + oz && q.z < z1 + oz); }
// ---- estaciones físicas del turno ----
function mkStations(sh) { const s = sh.spec, d = sh.def, grp = new THREE.Group(), st = []; hooks.scene.add(grp); sh.marks = grp; const Wd = wid(s), Dp = dep(s);
  const add = (id, name, x, z, items, big) => { const m = new THREE.Mesh(new THREE.BoxGeometry(big ? 1.6 : 1.0, 0.95, 0.8), new THREE.MeshStandardMaterial({ color: 0xe8edf5, roughness: 0.6 })); m.position.set(x, 0.25 + 0.48, z); grp.add(m); const lb = labelSprite(name); lb.position.set(x, 2.15, z); grp.add(lb); st.push({ id, name, x, z, items }); };
  if (sh.mode === 'build') { const n = d.st.length; // ingredientes contra la pared del fondo, bien lejos del cliente (que espera adelante) y del personal
    const gap = (Wd - 3.6) / Math.max(1, n - 1), rows = gap < 1.5 && n > 3 ? 2 : 1, ncol = Math.ceil(n / rows), g2 = (Wd - 3.6) / Math.max(1, ncol - 1);
    d.st.forEach(([id, name, items], i) => { const col = i % ncol, row = Math.floor(i / ncol), u = ncol === 1 ? Wd / 2 : 1.8 + g2 * (rows === 2 && row === 1 ? col + 0.5 : col) * (ncol > 1 && rows === 2 && row === 1 ? (ncol - 1) / ncol : 1), v = Math.max(3, Dp - 1.3 - row * 2.1); const [x, z] = pt(s, Math.max(1.2, Math.min(Wd - 1.2, u)), v); add(id, name, x, z, items); }); }
  else if (sh.mode === 'serve') { const n = d.st.length; d.st.forEach(([id, name], i) => { const [x, z] = pt(s, Wd * (i + 1) / (n + 1), Math.max(6, Math.min(Dp - 3, Dp * 0.5))); add(id, name, x, z, null, true); }); }
  else if (sh.mode === 'fetch') { const gs = s.gond || [], ox = s.tile[0] * 4000, oz = s.tile[1] * 4000; sh.cats.forEach((cat, i) => { const name = '📦 ' + sh.def.N[cat]; if (gs.length) { const r = gs[i % gs.length]; const lb = labelSprite(name, 'rgba(170,40,40,.9)'); lb.position.set((r[0] + r[2]) / 2 + ox, 3.0, (r[1] + r[3]) / 2 + oz); grp.add(lb); st.push({ id: cat, name, x: (r[0] + r[2]) / 2 + ox, z: (r[1] + r[3]) / 2 + oz, items: sh.def.D[cat], phys: r, ox, oz }); } else { const [x, z] = pt(s, Wd * (i + 1) / (sh.cats.length + 1), Math.max(6, Math.min(Dp - 3, Dp * 0.5))); add(cat, name, x, z, sh.def.D[cat], true); } }); }
  sh.st = st; }
function nearStation(sh) { const p = P(); let best = null, bd = 1e9; for (const q of sh.st || []) { let d; if (q.phys) { const r = q.phys, dx = Math.max(r[0] + q.ox - p.x, 0, p.x - r[2] - q.ox), dz = Math.max(r[1] + q.oz - p.z, 0, p.z - r[3] - q.oz); d = Math.hypot(dx, dz); } else d = Math.hypot(q.x - p.x, q.z - p.z); if (d < 2.4 && d < bd) { bd = d; best = q; } } return best; }
function setAct(a) { act = a; const b = $('ecoAct'); if (!b) return; const show = a && dlg.classList.contains('hidden'); b.classList.toggle('hidden', !show); if (show) b.textContent = a.label; }
function computeAct() { const s = hooks.spec && hooks.spec(), sh = J.sh; let a = hooks.extraAct && hooks.extraAct();
  if (!a && sh && s && s.key === sh.spec.key) { const c = sh.c, p = P(), q = nearStation(sh), dc = c ? Math.hypot(p.x - c.person.o.x, p.z - c.person.o.z) : 99;
    if (c && c.state === 'asking') {
      if (sh.mode === 'build') { if (J.tray.length && dc <= 5 && (!q || dc <= 2.4)) a = { kind: 'deliver', label: `🤝 Entregar bandeja (${J.tray.length}) (T)` }; else if (q) a = { kind: 'station', q, label: q.items && q.items.length ? `${q.name} (T)` : `${q.name}: tirar bandeja (T)` }; }
      else if (sh.mode === 'fetch') { if (c.type === 'guide') { if (q && q.id === c.cat && dc <= 7) a = { kind: 'show', q, label: `👉 Mostrarle ${q.name} (T)` }; } else if (J.hand && dc <= 5 && (!q || dc <= 2.4)) a = { kind: 'deliver', label: `🤝 Entregar ${J.hand} (T)` }; else if (q) a = { kind: 'station', q, label: `${q.name} (T)` }; }
      else if (sh.mode === 'serve') { if (q) a = { kind: 'station', q, label: `${q.name}: derivar al cliente (T)` }; }
      else if (sh.mode === 'quiz' && dc <= 4) a = { kind: 'answer', label: '🙋 Responderle (T)' }; } }
  if (!a && s && staffNearP().length) a = { kind: 'talk', label: '💬 Hablar con el empleado (T)' };
  setAct(a); }
function tickJobs(dt) { mailTick(); if (J.sh) stepShift(dt); actT -= dt; if (actT > 0) return; actT = 0.3; computeAct(); }
function doAct() { if (!act || !dlg.classList.contains('hidden')) return; const k = act.kind; if (act.run) act.run(); else if (k === 'talk') openTalk(); else if (k === 'station') useStation(act.q); else if (k === 'deliver') deliver(); else if (k === 'show') result(true, 600 + rnd(300), '¡Ahí está, gracias!'); else if (k === 'answer') openQuiz(); }
// ---- hablar / empleo ----
function openTalk() { const s = hooks.spec(), g = KIND2G[s.kind], mine = E.job && E.job.key === s.key, nm = esc(s.name || 'Local'), br = brandOf(s), banned = br && isBan(br.id), cv = cvOf(s), def = kindDef(s.kind);
  const hello = mine ? '¡Ey, compañero! ¿Arrancamos el turno?' : banned ? `Lo siento: ${br.n} rechazó tu postulación y no podemos contratarte en ningún local por ahora (podés volver a postularte en unos 20 minutos).` : E.job ? `Ya laburás en ${esc(E.job.name)}.` : cv ? (Date.now() < cv.t + CVWAIT ? 'Ya recibimos tu currículum. Te avisamos por mail, tené paciencia.' : cv.ok ? '¡Ah, vos! Revisamos tu currículum y quedaste. ¿Arrancás?' : 'Revisamos tu currículum, pero por ahora no. Probá en otro lado.') : br && br.d.endsWith('.fri') === false ? `Acá se entra por la web de ${br.n} (${br.d}). Podés dejar un currículum, pero tenés menos chances.` : '¡Hola! ¿En qué te ayudo? Si buscás trabajo podés dejar tu currículum.';
  open(`<h3>🧑 ${nm}</h3><p>«${hello}»</p><div style="display:flex;gap:8px;flex-wrap:wrap">${g ? '<button id="tBuy">🛒 Comprar</button>' : ''}${!E.job && !banned && def && !cv ? '<button id="tHire">📄 Entregar currículum (40%)</button>' : ''}${!E.job && !banned && cv && cv.ok && Date.now() >= cv.t + CVWAIT ? '<button id="tTake">✅ Aceptar el empleo</button>' : ''}${mine ? '<button id="tStart">▶ Empezar turno</button>' : ''}${E.job ? '<button class="g" id="tQuit">Renunciar a ' + esc(E.job.name) + '</button>' : ''}<button class="g" id="ecoX">Cerrar</button></div>`);
  $('ecoX').onclick = closeDlg; if ($('tBuy')) $('tBuy').onclick = () => { closeDlg(); openShop(); };
  if ($('tHire')) $('tHire').onclick = () => { E.cvs = E.cvs || []; E.cvs.push({ key: s.key, name: s.name || 'Local', t: Date.now(), ok: Math.random() < CVP, seen: false }); save(); closeDlg(); hooks.toast('📄 Dejaste tu currículum. La respuesta llega por FMail en unos 5 minutos. Probá en varios lugares.'); };
  if ($('tTake')) $('tTake').onclick = () => { E.job = { key: s.key, name: s.name || 'Local', kind: s.kind, brand: br ? br.id : undefined }; E.cvs = (E.cvs || []).filter(c => c.key !== s.key); save(); closeDlg(); hooks.toast(`✅ ¡Ya trabajás en ${s.name}! Tocá «Empezar turno» cuando quieras.`); };
  if ($('tStart')) $('tStart').onclick = () => { closeDlg(); startShift(s); };
  if ($('tQuit')) $('tQuit').onclick = () => { E.job = null; save(); endShift('Renunciaste.', true); hooks.toast('📄 Renunciaste a tu empleo.'); }; }
// ---- turno ----
function startShift(s) { if (J.sh) { hooks.toast('Ya estás en un turno.'); return; } const kd = kindDef(s.kind); if (!kd) { hooks.toast('💼 Este lugar todavía no tiene turnos de trabajo.'); return; }
  if (kd.mode === 'patrol') { if (hooks.patrolStart) hooks.patrolStart(); return; }
  J.hand = null; J.tray = []; const sh = { spec: s, mode: kd.mode, def: kd.def, n: 0, N: 5 + Math.floor((level() - 1) / 2), ok: 0, total: 0, wait: 3, c: null, away: 0, br: brandOf(s) };
  if (sh.mode === 'fetch') { const all = Object.keys(sh.def.D), n = Math.max(2, Math.min(all.length, (s.gond || []).length || all.length)); sh.cats = all.slice(0, n); }
  J.sh = sh; if (sh.mode !== 'quiz') mkStations(sh); hooks.toast(sh.mode === 'build' ? '▶ Turno: recorré las estaciones de la cocina y armá cada pedido.' : sh.mode === 'fetch' ? '▶ Turno: buscá lo que pidan en las góndolas (están rotuladas).' : sh.mode === 'serve' ? '▶ Turno: derivá a cada persona al sector correcto.' : '▶ Turno: atendé a los alumnos.'); }
function stepShift(dt) { const sh = J.sh, s = hooks.spec && hooks.spec();
  if (!s || s.key !== sh.spec.key) { sh.away += dt; if (sh.away > 60) { endShift('Te fuiste del local: se terminó el turno.'); return; } } else sh.away = 0;
  const c = sh.c; if (!c) { if (sh.n >= sh.N) { endShift(); return; } sh.wait -= dt; if (sh.wait <= 0) spawnCust(); return; }
  if (c.state === 'asking') { c.pat -= dt; if (c.type === 'guide') c.follow(dt); if (c.pat <= 0) { c.person.say('😠 ¡Me cansé de esperar!', 3); leave(false); } } }
function spawnCust() { const sh = J.sh, s = sh.spec, W = wid(s), u = s.doorU ?? W / 2, [sx, sz] = pt(s, u, -1.8), [ix, iz] = pt(s, u, 2.2);
  const p = spawnPerson(sx, sz), c = { person: p, state: 'coming', pat: 130, type: 'bring' }; sh.c = c; let tx, tz;
  if (sh.mode === 'build') { const sf = staffOf(s)[0]; if (sf) { const dx = ix - sf.x, dz = iz - sf.z, d = Math.hypot(dx, dz) || 1; tx = sf.x + dx / d * 3.6; tz = sf.z + dz / d * 3.6; } else [tx, tz] = pt(s, u, 5);
    const recs = shuf(sh.def.recs).slice(0, 1 + rnd(2)); c.its = recs.map(id => { const r = REC[id], skip = r.opt.length && rnd(3) === 0 ? pick(r.opt) : null, add = !skip && r.add && rnd(2) === 0 ? pick(r.add) : null, fl = r.flav ? pick(SAB) : null; return { id, skip, add, fl, need: r.st.filter(x => x !== skip).concat(add ? [add] : []).concat(fl ? [fl] : []) }; }); c.say = 'Hola, quiero ' + c.its.map(x => REC[x.id].n + (x.skip ? ' sin ' + x.skip.replace(/^\S+ /, '').toLowerCase() : '') + (x.add ? ' con ' + x.add.replace(/^\S+ /, '').toLowerCase() : '') + (x.fl ? ' de ' + x.fl.replace(/^\S+ /, '').toLowerCase() : '')).join(' y ') + '.'; }
  else if (sh.mode === 'fetch') { [tx, tz] = pt(s, u, Math.min(dep(s) - 3, 5)); const cat = pick(sh.cats), item = pick(sh.def.D[cat]), nm = item.replace(/^\S+ /, '').toLowerCase(); c.cat = cat; c.item = item;
    if (sh.def === FETCH.super && rnd(2)) { c.type = 'guide'; c.say = `Disculpá, ¿dónde encuentro ${nm}? No lo veo.`; c.follow = (dt) => { c.ft = (c.ft || 0) - dt; if (c.ft > 0) return; c.ft = 0.5; const pl = P(), o = c.person.o, d = Math.hypot(pl.x - o.x, pl.z - o.z); if (d > 3.2) c.person.goto(pl.x - (pl.x - o.x) / d * 2.4, pl.z - (pl.z - o.z) / d * 2.4, null, 3.2); }; }
    else { const q = sh.def.Q[cat]; c.say = rnd(2) || !q ? `Buenas, ¿tenés ${nm}?` : q; c.ok = (x) => x === item || (c.say === q && sh.def.D[cat].includes(x)); } }
  else if (sh.mode === 'serve') { [tx, tz] = pt(s, W / 2, 5); const n = pick(sh.def.needs); c.say = n[0]; c.need = n[1]; }
  else { [tx, tz] = pt(s, W / 2, Math.min(dep(s) - 3, 6)); c.q = pick(QUIZ.filter(x => x !== sh.lastQ)); sh.lastQ = c.q; c.say = c.q[0]; }
  p.goto(ix, iz, () => p.goto(tx, tz, () => { c.state = 'asking'; p.say(c.say, 999); hooks.toast(sh.mode === 'quiz' ? '🧒 Un alumno levantó la mano: acercate.' : '🧑 Llegó alguien: escuchá lo que necesita.'); })); }
function leave() { const sh = J.sh, c = sh && sh.c; if (!c || c.state === 'leaving') return; c.state = 'leaving'; const s = sh.spec, u = s.doorU ?? wid(s) / 2, [ix, iz] = pt(s, u, 2.2), [ox, oz] = pt(s, u, -3);
  c.person.goto(ix, iz, () => c.person.goto(ox, oz, () => { c.person.remove(); if (J.sh === sh) { sh.c = null; sh.n++; sh.wait = 4 + rnd(5); if (sh.n >= sh.N) sh.wait = 1.5; } }), 3); }
const RANKS = ['Novato', 'Empleado', 'Experimentado', 'Veterano', 'Encargado', 'Supervisor', 'Gerente', 'Director'];
export const level = () => Math.min(8, 1 + Math.floor((E.xp || 0) / 10)); const rankName = () => RANKS[level() - 1], wageK = () => 1 + 0.08 * (level() - 1);
function result(ok, val, thanks) { const sh = J.sh, c = sh.c; if (!c || c.state !== 'asking') return; closeDlg(); J.hand = null; J.tray = [];
  if (ok) { const pay = Math.max(100, Math.round(val * (sh.br ? 1.15 : 1) * wageK() / 10) * 10); sh.total += pay; sh.ok++; E.xp = (E.xp || 0) + 1; earn(pay); c.person.say(thanks || '¡Gracias! 😊', 3); hooks.toast(`✅ Bien atendido: +${fmt(pay)}`); } else { c.person.say('¡Eso no es lo que pedí! 😠', 3); { const fine = Math.min(150, Math.floor(E.money)); if (fine > 0) { E.money -= fine; sh.fines = (sh.fines || 0) + fine; } hooks.toast(`❌ Te equivocaste: se va enojado (reclamo: -${fmt(fine)})`); } } leave(); }
function endShift(msg, quit) { const sh = J.sh; J.sh = null; J.hand = null; J.tray = []; if (!sh) return; if (sh.c) sh.c.person.remove(); if (sh.marks) { hooks.scene.remove(sh.marks); sh.marks.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); } }); } const t = sh.total; let nxt = ''; let prog = ''; const lv0 = level();
  if (!quit && sh.n >= sh.N) { const good = sh.ok / sh.n >= 0.8; E.streak = good ? (E.streak || 0) + 1 : 0; if (good) { const bonus = Math.round(t * (0.05 * Math.min(E.streak, 5) + (sh.ok === sh.n ? 0.2 : 0)) / 10) * 10; if (bonus > 0) { earn(bonus); prog += `<p>🔥 Racha de ${E.streak} turno${E.streak > 1 ? 's' : ''} buenos${sh.ok === sh.n ? ' + turno perfecto' : ''}: <b>+${fmt(bonus)}</b> de bonus.</p>`; } } else prog += '<p>Racha de turnos buenos reiniciada (necesitás atender bien al 80%).</p>'; save(); }
  prog += `<p>⭐ Rango: <b>${rankName()}</b> (nivel ${lv0}, sueldo +${Math.round((wageK() - 1) * 100)}%). ${lv0 < 8 ? `Te faltan ${10 - ((E.xp || 0) % 10)} atenciones buenas para subir.` : 'Rango máximo.'}</p>${sh.fines ? `<p>Reclamos descontados: ${fmt(sh.fines)}</p>` : ''}`;
  if (!quit && sh.n >= sh.N && E.job && E.job.brand) { const b = brandById(E.job.brand); const q = b && assignLocal(b, 'Terminaste tu turno de hoy. ¡Gracias!'); if (q) nxt = `<p>📧 Te mandamos por FMail el local de tu próximo día de trabajo: <b>${esc(q.name || b.n)}</b>.</p>`; }
  open(`<h3>💼 Fin del turno</h3>${msg ? '<p>' + esc(msg) + '</p>' : ''}<p>Atendiste bien a <b>${sh.ok}</b> de ${sh.n} personas.<br>Ganaste <b>${fmt(t)}</b> en este turno. Tu dinero: ${fmt(E.money)}</p>${prog}${nxt}<button id="ecoX">Listo</button>`); $('ecoX').onclick = closeDlg; }
const nm0 = x => x.replace(/^\S+ /, '');
function orderText(it) { const r = REC[it.id]; return r.n + (it.skip ? ' sin ' + nm0(it.skip).toLowerCase() : '') + (it.add ? ' con ' + nm0(it.add).toLowerCase() : '') + (it.fl ? ' de ' + nm0(it.fl).toLowerCase() : ''); }
// comanda: lo que pidió el cliente y, por cada pedido, los ingredientes exactos (tildados los que ya están en la bandeja)
function comandaHtml(sh) { const c = sh.c; if (!c || !c.its) return ''; const pool = J.tray.slice();
  return '<div class="cmd"><b>Comanda</b>' + c.its.map(it => '<div class="cm1"><u>' + esc(orderText(it)) + '</u><br>' + it.need.map(n => { const i = pool.indexOf(n), ok = i >= 0; if (ok) pool.splice(i, 1); return `<span class="${ok ? 'ok' : 'no'}">${ok ? '✔' : '○'} ${esc(n)}</span>`; }).join(' · ') + '</div>').join('') + (pool.length ? '<div class="cm1 ex">Sobra en la bandeja: ' + pool.map(esc).join(', ') + '</div>' : '') + '</div>'; }
// libro de recetas del local: cómo se prepara cada cosa de la carta
function recetarioHtml(sh) { return '<details class="rcb"><summary>📖 Recetario del local</summary>' + sh.def.recs.map(id => { const r = REC[id]; return `<div class="cm1"><u>${esc(r.n)}</u>: ${r.st.map(esc).join(' + ')}${r.opt.length ? '<br><i>«sin …» = sacar ese ingrediente: ' + r.opt.map(esc).join(', ') + '</i>' : ''}${r.add ? '<br><i>«con …» = agregar: ' + r.add.map(esc).join(', ') + '</i>' : ''}${r.flav ? '<br><i>+ el sabor que pida</i>' : ''}</div>`; }).join('') + '</details>'; }
const CMDCSS = '<style>.cmd,.rcb{background:#fffbe8;border:1px solid #e0d28a;border-radius:8px;padding:6px 9px;margin:6px 0;font-size:13px;color:#333;text-align:left}.cm1{margin:3px 0}.cm1 .ok{color:#1b7a2f}.cm1 .no{color:#8a6d00}.cm1.ex{color:#a33}.rcb summary{cursor:pointer;font-weight:700}</style>';
function deliver() { const sh = J.sh, c = sh && sh.c; if (!c) return; if (sh.mode === 'build') { const nd = c.its.flatMap(x => x.need), pool = J.tray.slice(), falta = []; for (const n of nd) { const i = pool.indexOf(n); if (i >= 0) pool.splice(i, 1); else falta.push(n); } const ok = !falta.length && !pool.length; if (!ok) { const a = []; if (falta.length) a.push('faltó ' + falta.map(nm0).join(', ').toLowerCase()); if (pool.length) a.push('sobró ' + pool.map(nm0).join(', ').toLowerCase()); hooks.toast('🧾 ' + a.join(' y ') + '. Mirá la comanda.'); } result(ok, c.its.reduce((a, x) => a + REC[x.id].v, 0) * 0.3); } else result(c.ok(J.hand), 500 + rnd(500)); }
function useStation(q) { const sh = J.sh; if (!sh) return;
  if (sh.mode === 'serve') { const c = sh.c; if (!c) return; result(q.id === c.need, 600 + rnd(300), '¡Gracias por la ayuda!'); return; }
  if (sh.mode === 'build' && !(q.items && q.items.length)) { J.tray = []; hooks.toast('🗑 Tiraste la bandeja.'); return; }
  open(`<h3>${esc(q.name)}</h3>${sh.mode === 'build' ? CMDCSS + comandaHtml(sh) : ''}<p>${sh.mode === 'build' ? 'Agarrá el ingrediente (de a uno). Bandeja: <b>' + (J.tray.join(', ') || 'vacía') + '</b>' : 'Elegí el producto que vas a llevar:'}</p><div class="wb">${q.items.map(x => `<button data-i="${esc(x)}">${x}</button>`).join('')}</div>${sh.mode === 'build' ? recetarioHtml(sh) : ''}<button class="g" id="ecoX">Cerrar</button><style>.wb{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}</style>`);
  $('ecoX').onclick = closeDlg; dlg.querySelectorAll('[data-i]').forEach(b => b.onclick = () => { const v = b.dataset.i; closeDlg(); if (sh.mode === 'build') { if (J.tray.length >= 10) { hooks.toast('Bandeja llena.'); return; } J.tray.push(v); hooks.toast(`🧺 Agarraste ${v}. Bandeja: ${J.tray.length}`); } else { J.hand = v; hooks.toast(`🧺 Llevás: ${v}. Buscá al cliente y entregáselo.`); } }); }
function openQuiz() { const c = J.sh && J.sh.c; if (!c || !c.q) return; const q = c.q; open(`<h3>🧒 ${esc(q[0])}</h3><div class="wb">${q[1].map((x, i) => `<button data-i="${i}">${esc(x)}</button>`).join('')}</div><style>.wb{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}</style>`); dlg.querySelectorAll('[data-i]').forEach(b => b.onclick = () => result(+b.dataset.i === q[2], 700, '¡Gracias, seño!')); }

export function applyBrandWeb(id) { const st = brandState(id); if (st.banned || st.working || st.applied) return null; if (E.job) return { ok: false, busy: true }; const b = brandById(id); if (!b) return null; const ok = Math.random() < WEBP; let local = null;
  if (ok) { local = assignLocal(b, `¡Felicitaciones! Tu postulación web a ${b.n} fue aceptada.`); if (!local) post(`${b.n}: postulación aceptada`, 'Quedaste, pero no tenemos locales disponibles por ahora.', true); } else { (E.banned = E.banned || {})[b.id] = Date.now() + 20 * 60000; post(`${b.n}: postulación rechazada`, `Tu perfil no fue seleccionado y no vamos a poder contratarte en ninguno de nuestros locales de la provincia.`, false); }
  save(); return { ok, local: local && E.job ? E.job.name : null }; }
export function resetAll() { window.__noSave = true; try { localStorage.removeItem(KEY); localStorage.removeItem('friveka.world.v1'); localStorage.removeItem('friveka.tut'); localStorage.removeItem('friveka.home.v1'); } catch (e) {} location.reload(); }

export function applyUberNow() { const ok = (E.infr || 0) < 10; E.drv = { t: Date.now(), done: true, ok }; save(); return ok; }
// depuración / pruebas automáticas
if (typeof window !== 'undefined') window.__econ = { E, J: () => J, nearStation: () => J.sh && nearStation(J.sh), computeAct, doAct, act: () => act, REC: () => REC };
