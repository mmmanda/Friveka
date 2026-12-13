// Personalización de la interfaz: mostrar/ocultar, mover, tamaño y opacidad de cada elemento
const KEY = 'friveka.ui2';
const WIDGETS = [
  { id: 'loc', sel: '#loc', name: 'Ubicación', grp: 'Pantalla', def: true },
  { id: 'compass', sel: '#compass', name: 'Brújula', grp: 'Pantalla', def: true },
  { id: 'map', sel: '#mapwrap', name: 'Minimapa', grp: 'Pantalla', def: true },
  { id: 'mode', sel: '#mode', name: 'Estado (caminando, corriendo…)', grp: 'Pantalla', def: true },
  { id: 'fs', sel: '#fs', name: 'Botón de pantalla completa', grp: 'Pantalla', def: true },
  { id: 'speedo', sel: '#speedo', name: 'Velocímetro (al conducir)', grp: 'Extras', def: true },
  { id: 'signal', sel: '#signal', name: 'Indicador de guiños', grp: 'Extras', def: true },
  { id: 'phoneBtn', sel: '#phoneBtn', name: 'Botón del celular', grp: 'Pantalla', def: true },
  { id: 'fps', sel: '#sFps', name: 'FPS', grp: 'Extras', def: false },
  { id: 'pos', sel: '#sPos', name: 'Coordenadas y altura', grp: 'Extras', def: false },
  { id: 'spd', sel: '#sSpd', name: 'Velocidad (km/h)', grp: 'Extras', def: false },
  { id: 'clk', sel: '#sClk', name: 'Reloj', grp: 'Extras', def: false },
  { id: 'ecoM', sel: '#ecoM', name: 'Dinero', grp: 'Economía', def: true },
  { id: 'ecoB', sel: '#ecoB', name: 'Barras de hambre y sed', grp: 'Economía', def: true },
  { id: 'ecoInv', sel: '#ecoInv', name: 'Botón Mochila', grp: 'Economía', def: true },
  { id: 'ecoShop', sel: '#ecoShop', name: 'Botón Comprar', grp: 'Economía', def: true },
  { id: 'ecoAct', sel: '#ecoAct', name: 'Botón de acción (hablar, atender…)', grp: 'Economía', def: true },
  { id: 'joy', sel: '#joy', name: 'Joystick', grp: 'Controles táctiles', def: true },
  { id: 'bRun', sel: '#bRun', name: 'Botón Correr', grp: 'Controles táctiles', def: true },
  { id: 'bUp', sel: '#bUp', name: 'Botón Saltar / freno de mano', grp: 'Controles táctiles', def: true },
  { id: 'bDown', sel: '#bDown', name: 'Botón Agacharse', grp: 'Controles táctiles', def: true },
  { id: 'bBrk', sel: '#bBrk', name: 'Pedal de freno', grp: 'Controles táctiles', def: true },
  { id: 'bAcc', sel: '#bAcc', name: 'Pedal de acelerador', grp: 'Controles táctiles', def: true },
  { id: 'bBlkL', sel: '#bBlkL', name: 'Botón guiño izquierdo', grp: 'Controles táctiles', def: true },
  { id: 'bHorn', sel: '#bHorn', name: 'Botón bocina', grp: 'Controles táctiles', def: true },
  { id: 'bBlkR', sel: '#bBlkR', name: 'Botón guiño derecho', grp: 'Controles táctiles', def: true },
  { id: 'bCar', sel: '#bCar', name: 'Botón Subir / Bajar del auto', grp: 'Controles táctiles', def: true }
];
// widgets que pueden ser «emergentes»: solo aparecen cuando la situación lo pide
const CTX = { bCar: s => s.near || s.drive, bBrk: s => s.drive, bAcc: s => s.drive, bBlkL: s => s.drive, bBlkR: s => s.drive, bHorn: s => s.drive, bDown: s => !s.drive, bUp: s => !s.drive, bRun: s => !s.drive, speedo: s => s.drive, signal: s => s.drive, phoneBtn: s => !s.drive };
const AUTO_DEF = { bCar: true };
const blank = () => ({ on: Object.fromEntries(WIDGETS.map(w => [w.id, w.def])), auto: { ...AUTO_DEF }, pf: { walk: { pos: {}, sc: {}, op: {} }, drive: { pos: {}, sc: {}, op: {} } } });
let cfg = blank(); let mode = 'walk'; const P = () => cfg.pf[mode];
try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s) cfg = { ...cfg, ...s, on: { ...cfg.on, ...(s.on || {}) }, auto: { ...AUTO_DEF, ...(s.auto || {}) } }; } catch (e) {}
if (!cfg.pf) { const cp = o => JSON.parse(JSON.stringify(o || {})); cfg.pf = { walk: { pos: cp(cfg.pos), sc: cp(cfg.sc), op: cp(cfg.op) }, drive: { pos: cp(cfg.pos), sc: cp(cfg.sc), op: cp(cfg.op) } }; }
const $ = id => document.getElementById(id);
const el = w => document.querySelector(w.sel);
let editing = false, sel = null, curDrive = false;
function apply() {
  for (const w of WIDGETS) { const e = el(w); if (!e) continue; e.style.display = cfg.on[w.id] ? '' : 'none';
    const p = P().pos[w.id]; e.style.translate = p ? `${p[0]}px ${p[1]}px` : ''; const s = P().sc[w.id]; e.style.scale = s && s !== 1 ? s : ''; const o = P().op[w.id]; e.style.opacity = o && o < 1 ? o : ''; }
  try { localStorage.setItem(KEY, JSON.stringify(cfg)); } catch (e) {}
}
function build() {
  let html = '', grp = '';
  for (const w of WIDGETS) { if (w.grp !== grp) { grp = w.grp; html += `<h4>${grp}</h4>`; } html += `<label class="sw"><input type="checkbox" data-w="${w.id}" ${cfg.on[w.id] ? 'checked' : ''}><i></i><span>${w.name}</span></label>`; if (CTX[w.id]) html += `<label class="sw sub"><input type="checkbox" data-a="${w.id}" ${cfg.auto[w.id] ? 'checked' : ''}><i></i><span>↳ Emergente (solo aparece cuando hace falta)</span></label>`; }
  $('cfgList').innerHTML = html;
}
const SAMPLE = { sFps: '60 FPS', sPos: 'x 0 · z 0 · alt 2 m', sSpd: '0 km/h', sClk: '12:00' };
function select(w) { sel = w; for (const x of WIDGETS) el(x)?.classList.toggle('sel', x === w); $('edName').textContent = w ? w.name : 'Tocá un elemento para moverlo'; if (w) { $('edSc').value = P().sc[w.id] || 1; $('edOp').value = P().op[w.id] || 1; $('edAutoL').style.display = CTX[w.id] ? '' : 'none'; $('edAuto').checked = !!cfg.auto[w.id]; } else $('edAutoL').style.display = 'none'; }
function setEdit(v) {
  if (v) { mode = curDrive ? 'drive' : 'walk'; $('edMode').textContent = mode === 'walk' ? '🚶 Caminando' : '🚗 Conduciendo'; apply(); }
  editing = v; document.body.classList.toggle('editing', v); $('editbar').classList.toggle('hidden', !v);
  for (const w of WIDGETS) { const e = el(w); if (!e) continue; e.classList.toggle('edw', v); if (!v) e.classList.remove('sel'); if (v && SAMPLE[e.id] && !e.textContent) e.textContent = SAMPLE[e.id]; }
  if (v) { $('cfg').classList.add('hidden'); $('touch').classList.remove('hidden'); select(null); try { document.exitPointerLock?.(); } catch (e) {} }
  else { for (const k in SAMPLE) { const e = $(k); if (e && e.textContent === SAMPLE[k]) e.textContent = ''; } $('touch').classList.toggle('hidden', !document.body.classList.contains('touch')); }
}
export function initUI() {
  build(); apply();
  const open = v => { if (editing) return; $('cfg').classList.toggle('hidden', !v); if (v) { try { document.exitPointerLock?.(); } catch (e) {} build(); const intro = document.body.classList.contains('intro'); $('cfgEdit').style.display = intro ? 'none' : ''; $('cfgNote').textContent = intro ? 'Para mover y cambiar el tamaño de los elementos, entrá al juego y tocá el botón de ajustes (o la tecla U).' : 'Arrastrá cada elemento donde quieras y ajustá su tamaño y opacidad.'; } };
  $('cfgBtn').addEventListener('click', () => open(true)); $('cfgClose').addEventListener('click', () => open(false));
  $('cfgIntro')?.addEventListener('click', () => open(true));
  $('cfg').addEventListener('pointerdown', e => { if (e.target === $('cfg')) open(false); });
  $('cfgList').addEventListener('input', e => { const t = e.target; if (t.dataset.w) { cfg.on[t.dataset.w] = t.checked; apply(); } if (t.dataset.a) { cfg.auto[t.dataset.a] = t.checked; apply(); } });
  $('edAuto').addEventListener('change', e => { if (sel) { cfg.auto[sel.id] = e.target.checked; apply(); } });
  $('cfgReset').addEventListener('click', () => { cfg = blank(); build(); apply(); });
  $('cfgEdit').addEventListener('click', () => setEdit(true));
  $('edMode').addEventListener('click', () => { mode = mode === 'walk' ? 'drive' : 'walk'; $('edMode').textContent = mode === 'walk' ? '🚶 Caminando' : '🚗 Conduciendo'; apply(); select(sel); });
  $('edDone').addEventListener('click', () => setEdit(false));
  $('edSc').addEventListener('input', e => { if (sel) { P().sc[sel.id] = +e.target.value; apply(); } });
  $('edOp').addEventListener('input', e => { if (sel) { P().op[sel.id] = +e.target.value; apply(); } });
  $('edHide').addEventListener('click', () => { if (sel) { cfg.on[sel.id] = false; apply(); select(null); } });
  $('edReset').addEventListener('click', () => { if (sel) { delete P().pos[sel.id]; delete P().sc[sel.id]; delete P().op[sel.id]; apply(); select(sel); } });
  // arrastrar elementos
  let drag = null;
  document.addEventListener('pointerdown', e => { if (!editing || e.target.closest('#editbar')) return;
    let hit = null; for (const w of WIDGETS) { const x = el(w); if (x && cfg.on[w.id] && x.contains(e.target) && (!hit || el(hit).contains(x))) hit = w; }
    e.preventDefault(); e.stopPropagation(); if (!hit) { select(null); return; } select(hit); const p = P().pos[hit.id] || [0, 0]; drag = { w: hit, id: e.pointerId, sx: e.clientX, sy: e.clientY, ox: p[0], oy: p[1] }; }, true);
  document.addEventListener('pointermove', e => { if (!drag || e.pointerId !== drag.id) return; P().pos[drag.w.id] = [Math.round(drag.ox + e.clientX - drag.sx), Math.round(drag.oy + e.clientY - drag.sy)]; apply(); }, true);
  const end = e => { if (drag && e.pointerId === drag.id) drag = null; }; document.addEventListener('pointerup', end, true); document.addEventListener('pointercancel', end, true);
  addEventListener('keydown', e => { if (e.code === 'KeyU' && !document.body.classList.contains('intro')) { if (editing) setEdit(false); else open($('cfg').classList.contains('hidden')); } if (e.code === 'Escape') { if (editing) setEdit(false); else open(false); } });
}
let fpsN = 0, fpsT = performance.now(), fps = 0, lx = 0, lz = 0, lt = performance.now(), spd = 0;
export function updateStats(player, frame) {
  if (editing) return;
  const now = performance.now(); const dt = (now - fpsT) / 1000; if (dt > 0.5) { fps = Math.round((frame - fpsN) / dt); fpsN = frame; fpsT = now; }
  if (cfg.on.fps) $('sFps').textContent = fps + ' FPS';
  if (cfg.on.pos) $('sPos').textContent = `x ${player.x | 0} · z ${player.z | 0} · alt ${player.y.toFixed(0)} m`;
  if (cfg.on.spd) { const d = (now - lt) / 1000; if (d > 0.3) { const v = Math.hypot(player.x - lx, player.z - lz) / d; spd += (Math.min(v, 80) - spd) * 0.5; lx = player.x; lz = player.z; lt = now; } $('sSpd').textContent = (spd * 3.6).toFixed(0) + ' km/h'; }
  if (cfg.on.clk) $('sClk').textContent = new Date().toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' });
}

// aparición contextual: state = { near (hay un auto cerca), drive }
export function updateCtx(state) {
  if (!editing && curDrive !== !!state.drive) { curDrive = !!state.drive; mode = curDrive ? 'drive' : 'walk'; apply(); }
  for (const w of WIDGETS) { const f = CTX[w.id]; if (!f) continue; const e = el(w); if (!e) continue; e.classList.toggle('ctxhide', !editing && !!cfg.auto[w.id] && !f(state)); }
}
