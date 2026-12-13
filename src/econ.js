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
  bar = el('div', 'eco', `<div class="row" id="ecoM"></div><div class="row" id="ecoB"><span>🍔</span><div class="b" id="ecoH"><i></i></div><span style="margin-top:4px;display:block">💧</span><div class="b t" id="ecoT"><i></i></div></div><button id="ecoInv">🎒 Mochila (I)</button><button id="ecoShop" class="hidden">🛒 Comprar (B)</button><button id="ecoWork" class="hidden">💼 Trabajar (T)</button>`);
  dlg = el('div', 'ecoDlg', '', 'hidden'); dlg.addEventListener('click', e => { if (e.target === dlg) closeDlg(); });
  $('ecoInv').onclick = openInv; $('ecoShop').onclick = openShop; $('ecoWork').onclick = openWork;
  addEventListener('keydown', e => { if (e.target.tagName === 'INPUT') return; if (e.code === 'KeyI') (dlg.classList.contains('hidden') ? openInv : closeDlg)(); if (e.code === 'KeyB') (dlg.classList.contains('hidden') ? openShop : closeDlg)(); if (e.code === 'KeyT' && dlg.classList.contains('hidden')) openWork(); if (e.code === 'Escape') closeDlg(); });
  render();
}
function render() { if (!bar) return; $('ecoM').textContent = '💰 ' + fmt(E.money); const h = Math.max(0, Math.min(100, E.hunger)), t = Math.max(0, Math.min(100, E.thirst));
  $('ecoH').firstChild.style.width = h + '%'; $('ecoT').firstChild.style.width = t + '%'; $('ecoH').classList.toggle('low', h < 20); $('ecoT').classList.toggle('low', t < 20); }
export function tickEcon(dt) {
  E.hunger -= dt * 100 / 2400; E.thirst -= dt * 100 / 1500; E.hunger = Math.max(0, E.hunger); E.thirst = Math.max(0, E.thirst);
  document.body.classList.toggle('weak', E.hunger < 8 || E.thirst < 8);
  tick0 += dt; if (tick0 > 1) { tick0 = 0; render(); const tl = hooks.till && hooks.till(); const s = tl && tl.spec; const g = s && KIND2G[s.kind]; const free = dlg.classList.contains('hidden'); $('ecoShop').classList.toggle('hidden', !(g && tl.near && free)); $('ecoWork').classList.toggle('hidden', !(canWork(s) && tl.near && free)); curSpec = g ? s : null;
    if (E.hunger < 20 && (E.t = (E.t || 0) + 1) % 40 === 1) hooks.toast('🍔 Tenés hambre: comprá algo de comer'); if (E.thirst < 20 && (E.t || 0) % 40 === 11) hooks.toast('💧 Tenés sed: comprá algo de tomar'); if (Math.random() < 0.05) save(); }
}
export const speedMul = () => (E.hunger < 5 || E.thirst < 5 ? 0.5 : E.hunger < 20 || E.thirst < 20 ? 0.75 : 1);
export const pay = (n) => { if (E.money < n) return false; E.money -= n; render(); save(); return true; };
export const earn = (n) => { E.money += n; render(); save(); };
function closeDlg() { dlg.classList.add('hidden'); dlg.innerHTML = ''; }
function open(html) { try { document.exitPointerLock?.(); } catch (e) {} dlg.innerHTML = `<div class="card">${html}</div>`; dlg.classList.remove('hidden'); $('ecoShop').classList.add('hidden'); }
function openShop() { const tl = hooks.till && hooks.till(), s = tl && tl.spec, g = s && KIND2G[s.kind]; if (g && !tl.near) { hooks.toast('🛒 Acercate a la caja para comprar'); return; } if (!g) { hooks.toast('🛒 Acá no vendemos comida: buscá un kiosco, almacén, café o local de comidas.'); return; }
  open(`<h3>🛒 ${(s.name || 'Local').replace(/</g, '&lt;')}</h3><div>Tu dinero: <b>${fmt(E.money)}</b></div>` + GRUPOS[g].map(id => { const it = ITEMS[id]; return `<div class="it"><span>${it.e} ${it.n}<br><small>${fmt(it.p)} · ${it.h ? '🍔+' + it.h + ' ' : ''}${it.th ? '💧+' + it.th : ''}</small></span><button data-b="${id}">Comprar</button></div>`; }).join('') + `<div style="margin-top:10px"><button class="g" id="ecoX">Cerrar</button></div>`);
  dlg.querySelectorAll('[data-b]').forEach(b => b.onclick = () => { const it = ITEMS[b.dataset.b]; if (!pay(it.p)) { hooks.toast('💸 No te alcanza la plata'); return; } E.inv[b.dataset.b] = (E.inv[b.dataset.b] || 0) + 1; save(); hooks.toast(`${it.e} Compraste ${it.n}`); openShop(); }); $('ecoX').onclick = closeDlg; }
function openInv() { const ids = Object.keys(E.inv).filter(k => E.inv[k] > 0);
  open(`<h3>🎒 Mochila</h3><div>🍔 Saciedad: ${Math.round(E.hunger)}% · 💧 Sed: ${Math.round(E.thirst)}% · 💰 ${fmt(E.money)}</div>` + (ids.length ? ids.map(id => { const it = ITEMS[id]; return `<div class="it"><span>${it.e} ${it.n} ×${E.inv[id]}</span><button data-u="${id}">${it.th && !it.h ? 'Beber' : 'Consumir'}</button></div>`; }).join('') : '<p>Está vacía. Comprá comida y bebida en los locales.</p>') + `<div style="margin-top:10px"><button class="g" id="ecoX">Cerrar</button></div>`);
  dlg.querySelectorAll('[data-u]').forEach(b => b.onclick = () => { const id = b.dataset.u, it = ITEMS[id]; if (!E.inv[id]) return; E.inv[id]--; E.hunger = Math.min(100, E.hunger + (it.h || 0)); E.thirst = Math.min(100, E.thirst + (it.th || 0)); save(); render(); hooks.toast(`${it.e} ${it.n}`); openInv(); }); $('ecoX').onclick = closeDlg; }
export function ask(title, text, okLabel, cb) { open(`<h3>${title}</h3><p>${text}</p><div style="display:flex;gap:8px"><button id="ecoOk">${okLabel}</button><button class="g" id="ecoX">Cancelar</button></div>`); $('ecoOk').onclick = () => { closeDlg(); cb(); }; $('ecoX').onclick = closeDlg; }
export const addCar = (k, col) => { E.cars.push({ k, col }); save(); };
export const fmtMoney = fmt;

// ---------- trabajar: cada tipo de local tiene su propia tarea ----------
const NOWORK = ['paseo', 'shopping'];
const canWork = (s) => !!s && !NOWORK.some(k => String(s.kind).startsWith(k));
const CLI = ['🧑', '👩', '👴', '👵', '🧔', '👨‍🦱', '👩‍🦰', '🧒'], rnd = (n) => Math.floor(Math.random() * n), pick = (a) => a[rnd(a.length)];
const shuf = (a) => a.map(x => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map(x => x[1]);
const esc = (t) => String(t).replace(/</g, '&lt;');
// 1) ARMAR: hay que apilar los ingredientes en orden (comida rápida, café)
const REC = {
  hamb: { n: 'Hamburguesa', e: '🍔', st: ['🍞 Pan de abajo', '🥩 Carne', '🧀 Queso', '🥬 Lechuga', '🍅 Tomate', '🍞 Pan de arriba'], opt: ['🧀 Queso', '🥬 Lechuga', '🍅 Tomate'], v: 1300 },
  papas: { n: 'Papas fritas', e: '🍟', st: ['🥔 Papas', '🧂 Sal'], opt: ['🧂 Sal'], v: 800 },
  gaseosa: { n: 'Gaseosa', e: '🥤', st: ['🥤 Vaso', '🧊 Hielo', '🍾 Gaseosa'], opt: ['🧊 Hielo'], v: 450 },
  solo: { n: 'Café solo', e: '☕', st: ['☕ Taza', '🫘 Café'], opt: [], v: 700 },
  leche: { n: 'Café con leche', e: '☕', st: ['☕ Taza', '🫘 Café', '🥛 Leche'], opt: ['🥛 Leche'], v: 800 },
  cort: { n: 'Cortado con azúcar', e: '☕', st: ['☕ Taza', '🫘 Café', '🥛 Leche', '🍬 Azúcar'], opt: ['🍬 Azúcar'], v: 850 },
  tostado: { n: 'Tostado', e: '🥪', st: ['🍞 Pan lactal', '🧀 Queso', '🥓 Jamón', '🍞 Pan lactal'], opt: ['🧀 Queso', '🥓 Jamón'], v: 1500 },
  sandw: { n: 'Sándwich', e: '🥪', st: ['🍞 Pan de miga', '🥓 Jamón', '🧀 Queso', '🍞 Pan de miga'], opt: ['🥓 Jamón', '🧀 Queso'], v: 900 },
};
const ARMAR = { fast: ['hamb', 'papas', 'gaseosa'], cafe: ['solo', 'leche', 'cort', 'tostado'] };
const SPARE = ['🍅 Tomate', '🥒 Pepino', '🧅 Cebolla', '🍳 Huevo', '🌶️ Picante', '🧈 Manteca'];
// 2) SABORES: elegir exactamente los gustos que pidió
const SAB = ['🍫 Chocolate', '🍓 Frutilla', '🍮 Dulce de leche', '🍋 Limón', '🥜 Granizado', '🍌 Banana split', '🥥 Coco', '🍦 Vainilla', '🍒 Cereza', '☕ Café'];
// 3) BUSCAR: el cliente pregunta por algo y hay que encontrarlo en las góndolas
const PROD = [['🥛 Leche', 'beb'], ['💧 Agua', 'beb'], ['🧃 Jugo', 'beb'], ['🥤 Gaseosa', 'beb'], ['🍝 Fideos', 'com'], ['🍚 Arroz', 'com'], ['🥫 Atún en lata', 'com'], ['🍪 Galletitas', 'dul'], ['🍫 Alfajor', 'dul'], ['🍬 Caramelos', 'dul'], ['🧼 Jabón', 'lim'], ['🧴 Lavandina', 'lim'], ['🧻 Papel higiénico', 'lim'], ['🥖 Pan', 'com'], ['🍎 Manzanas', 'fru'], ['🍌 Bananas', 'fru'], ['🧀 Queso', 'com'], ['🥚 Huevos', 'com']];
const CATQ = { beb: 'algo para tomar', dul: 'algo dulce', lim: 'algo para limpiar', fru: 'fruta', com: 'algo para cocinar' };
const GENP = [['👕 Remera', 'ropa'], ['👖 Jean', 'ropa'], ['🧦 Medias', 'ropa'], ['👟 Zapatillas', 'calz'], ['🥾 Botas', 'calz'], ['🩴 Ojotas', 'calz'], ['💊 Ibuprofeno', 'med'], ['🩹 Curitas', 'med'], ['🧴 Alcohol en gel', 'med'], ['🤧 Pastillas para la tos', 'med'], ['📚 Libro', 'lib'], ['✏️ Lapicera', 'lib'], ['📓 Cuaderno', 'lib'], ['🔌 Cargador', 'tec'], ['🎧 Auriculares', 'tec'], ['📱 Funda de celular', 'tec'], ['💐 Ramo de flores', 'flor'], ['🌱 Planta', 'flor']];
const GENQ = { ropa: 'algo para vestir', calz: 'calzado', med: 'algo de la farmacia', lib: 'algo para escribir o leer', tec: 'algo de tecnología', flor: 'algo para regalar' };
let sh = null;
function openWork() { const tl = hooks.till && hooks.till(), s = tl && tl.spec; if (!canWork(s)) { hooks.toast('💼 Entrá a un local para trabajar'); return; } if (!tl.near) { hooks.toast('💼 Acercate a la caja o al mostrador para trabajar'); return; }
  const g = KIND2G[s.kind]; const mode = g === 'fast' || g === 'cafe' ? 'armar' : g === 'helado' ? 'sabores' : 'buscar'; sh = { name: s.name || 'Local', g, mode, n: 0, ok: 0, total: 0, N: 5, c: null }; nextCust(); }
function nextCust() { if (sh.n >= sh.N) return endShift(); const face = pick(CLI), m = sh.mode;
  if (m === 'armar') { const ids = shuf(ARMAR[sh.g]).slice(0, 1 + rnd(2)); const its = ids.map(id => { const r = REC[id]; const skip = r.opt.length && rnd(3) === 0 ? pick(r.opt) : null; return { id, skip, all: shuf([...new Set([...r.st, ...SPARE.slice(0, 3)])]) }; }); sh.c = { face, its, k: 0, stack: [] }; }
  else if (m === 'sabores') { const k = 1 + rnd(3); sh.c = { face, want: shuf(SAB).slice(0, k), got: [], cone: pick(['cucurucho', 'vasito', '1/4 kg']) }; }
  else { const list = sh.g === 'almacen' || sh.g === 'pan' ? PROD : GENP, Q = list === PROD ? CATQ : GENQ; const target = pick(list); const ask = rnd(2) ? { txt: `¿Tenés ${target[0].replace(/^\S+ /, '').toLowerCase()}?`, ok: (x) => x[0] === target[0] } : { txt: `Busco ${Q[target[1]]}, ¿qué me recomendás?`, ok: (x) => x[1] === target[1] };
    const near = list.filter(x => x[1] === target[1] && x[0] !== target[0]); const rest = list.filter(x => x[1] !== target[1]); const grid = shuf([target, ...shuf(near).slice(0, 1), ...shuf(rest).slice(0, 8)]); sh.c = { face, ask, grid }; }
  draw(); }
const stepTxt = (r, skip) => r.st.filter((x, i) => x !== skip).join(' → ');
function draw() { const c = sh.c, head = `<h3>💼 ${esc(sh.name)}</h3><div>Cliente ${sh.n + 1} de ${sh.N} · Ganado: <b>${fmt(sh.total)}</b></div>`; let body = '';
  if (sh.mode === 'armar') { const it = c.its[c.k], r = REC[it.id]; const all = it.all;
    body = `<p class="wc">${c.face} «Quiero ${c.its.map(x => REC[x.id].n.toLowerCase() + (x.skip ? ' sin ' + x.skip.replace(/^\S+ /, '').toLowerCase() : '')).join(' y ')}.»</p><p>Armando <b>${r.e} ${r.n}</b> (${c.k + 1}/${c.its.length}). Apilá los ingredientes en el orden correcto, de abajo hacia arriba:</p>` + `<div class="wb">${all.map(x => `<button data-i="${esc(x)}">${x}</button>`).join('')}</div><p>Pila: <b>${c.stack.length ? c.stack.join(' → ') : '—'}</b></p><div class="wr"><button id="wOk">Entregar ✔</button><button class="g" id="wClr">Tirar y rehacer</button><button class="g" id="ecoX">Terminar turno</button></div>`; }
  else if (sh.mode === 'sabores') { const sel = c.got;
    body = `<p class="wc">${c.face} «Quiero un ${c.cone} de ${c.want.map(x => x.replace(/^\S+ /, '')).join(', ')}.»</p><div class="wb">${SAB.map(x => `<button data-i="${x}" class="${sel.includes(x) ? 'sel' : ''}">${x}</button>`).join('')}</div><p>En el cucurucho: <b>${sel.length ? sel.join(', ') : '—'}</b></p><div class="wr"><button id="wOk">Entregar ✔</button><button class="g" id="wClr">Vaciar</button><button class="g" id="ecoX">Terminar turno</button></div>`; }
  else body = `<p class="wc">${c.face} «${c.ask.txt}»</p><p>Buscá en las góndolas lo que pide:</p><div class="wb">${c.grid.map(x => `<button data-i="${esc(x[0])}">${x[0]}</button>`).join('')}</div><div class="wr"><button class="g" id="ecoX">Terminar turno</button></div>`;
  open(head + `<style>.wc{font-size:17px;background:#eef3fb;border-radius:12px;padding:10px}.wb{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.wb button.sel{background:#1c9b4f}.wr{display:flex;gap:8px;flex-wrap:wrap}</style>` + body);
  $('ecoX').onclick = endShift; const clr = $('wClr'), ok = $('wOk');
  dlg.querySelectorAll('[data-i]').forEach(b => b.onclick = () => { const v = b.dataset.i;
    if (sh.mode === 'armar') { c.stack.push(v); draw(); } else if (sh.mode === 'sabores') { const k = c.got.indexOf(v); if (k >= 0) c.got.splice(k, 1); else c.got.push(v); draw(); }
    else { const it = c.grid.find(x => x[0] === v); done(c.ask.ok(it), 500 + rnd(500)); } });
  if (clr) clr.onclick = () => { c.stack = []; c.got = []; draw(); };
  if (ok) ok.onclick = () => { if (sh.mode === 'armar') { const it = c.its[c.k], r = REC[it.id]; const want = r.st.filter((x, i) => !(x === it.skip)); const good = want.length === c.stack.length && want.every((x, i) => x === c.stack[i]);
      if (!good) { done(false, 0); return; } c.k++; c.stack = []; if (c.k < c.its.length) { draw(); return; } done(true, c.its.reduce((a, x) => a + REC[x.id].v, 0) * 0.3); }
    else { const good = c.got.length === c.want.length && c.want.every(x => c.got.includes(x)); done(good, 700 + c.want.length * 250); } }; }
function done(ok, val) { if (ok) { const pay = Math.max(100, Math.round(val / 10) * 10); sh.total += pay; sh.ok++; hooks.toast(`✅ Cliente conforme: +${fmt(pay)}`); } else hooks.toast('❌ Te equivocaste: el cliente se fue enojado'); sh.n++; nextCust(); }
function endShift() { const t = sh ? sh.total : 0, ok = sh ? sh.ok : 0, n = sh ? sh.n : 0; sh = null; if (t > 0) earn(t); open(`<h3>💼 Fin del turno</h3><p>Atendiste bien a <b>${ok}</b> de ${n} clientes.<br>Ganaste <b>${fmt(t)}</b>. Tu dinero: ${fmt(E.money)}</p><button id="ecoX">Listo</button>`); $('ecoX').onclick = closeDlg; }
