// Menú dentro de VR: celular completo (Maps, Uber, Chrome, FMail), diálogos de trabajo, mochila y controles.
// Se apunta con cualquiera de los dos controles y se aprieta el gatillo. Las pantallas del juego (HTML) se copian a este panel.
import * as THREE from 'three';
export function createMenu(renderer, rig, camera, act, scene, buzz) {
  const W = 1024, H = 768, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.05), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, side: THREE.DoubleSide })); panel.renderOrder = 100; panel.visible = false; scene.add(panel);
  const dot = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffffff, depthTest: false })); dot.renderOrder = 102; dot.visible = false; scene.add(dot);
  const rays = [0, 1].map(i => { const c = renderer.xr.getController(i); const l = new THREE.Mesh(new THREE.BoxGeometry(0.004, 0.004, 4), new THREE.MeshBasicMaterial({ color: 0xffd23f, depthTest: false })); l.position.z = -2; l.renderOrder = 101; l.visible = false; c.add(l); c.userData.ray = l; rig.add(c); c.addEventListener('connected', e => { c.userData.hand = e.data.handedness; }); return c; });
  let open = false, page = 'main', cat = 0, pg = 0, btns = [], hover = -1, dirty = true, items = [], total = 0, scroll = 0, maxScroll = 0, root = null, rootSeen = {}, lastDom = '', domT = 0, dEnt = [];
  const rc = new THREE.Raycaster(), o = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), HQ = new THREE.Quaternion(), hp = new THREE.Vector3();
  const PER = 7, $ = id => document.getElementById(id);
  const roots = () => [$('ecoDlg'), $('phone')].filter(Boolean);
  const vis = e => e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  function head() { const xc = renderer.xr.getCamera(); const c = (xc.cameras && xc.cameras[0]) || xc; c.matrixWorld.decompose(P, HQ, S); return P; }
  // ---- copiar pantallas HTML ----
  function ext(el, out) {
    for (const n of el.childNodes) {
      if (n.nodeType === 3) { const s = n.textContent.replace(/\s+/g, ' ').trim(); if (s) out.push({ t: 't', s }); continue; }
      if (n.nodeType !== 1 || out.length > 140) continue; const tag = n.tagName; if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'svg' || tag === 'CANVAS' || tag === 'IMG' || !vis(n)) continue;
      if (tag === 'INPUT' || tag === 'TEXTAREA') { if (n.id === 'chUrl') out.push({ t: 'b', s: '✎ ' + (n.value || 'Elegir sitio web…'), el: n, site: true }); continue; }
      if (tag === 'BUTTON' || (n.dataset && (n.dataset.go !== undefined || n.dataset.ap !== undefined))) { const s = (n.innerText || '').replace(/\s+/g, ' ').trim() || n.getAttribute('aria-label') || '•'; out.push({ t: 'b', s, el: n }); continue; }
      ext(n, out);
    }
  }
  function wrap(s, w, font) { g.font = font; const words = s.split(' '), L = []; let cur = ''; for (const wd of words) { const t = cur ? cur + ' ' + wd : wd; if (g.measureText(t).width > w && cur) { L.push(cur); cur = wd; } else cur = t; } if (cur) L.push(cur); return L; }
  function domEntries() { const out = []; if (root) ext(root, out); return out; }
  function build() {
    btns = []; const B = (x, y, w, h, label, fn, on) => btns.push({ x, y, w, h, label, fn, on });
    if (page === 'main') {
      const fly = act.isFly && act.isFly(), al = act.actLabel ? act.actLabel() : '';
      const L = [
        [al ? '⚡ ' + al : '⚡ (nada para hacer acá)', () => { act.action(); }, !!al], ['📱 Celular', () => { act.phone(true); }],
        ['🎒 Mochila', () => act.inv()], ['🛒 Comprar', () => act.shop()],
        ['📍 Friveka Maps (lista)', () => { page = 'maps'; pg = 0; refresh(); }], ['Regulación: ' + (act.law() === 'auto' ? 'AUTOMÁTICA' : 'MANUAL'), () => act.setLaw(act.law() === 'auto' ? 'manual' : 'auto'), act.law() === 'auto'],
        ['◀ Guiño izquierdo', () => act.blink(-1)], ['Guiño derecho ▶', () => act.blink(1)],
        [act.trip() ? '✖ Cancelar viaje' : '(sin viaje activo)', () => act.cancel()], [fly ? '🛬 Dejar de volar' : '🕊 Volar', () => act.fly()],
      ];
      L.forEach(([t, fn, on], i) => B(24 + (i % 2) * 492, 84 + Math.floor(i / 2) * 104, 480, 94, t, fn, on));
      B(24, 84 + 5 * 104 + 6, 976, 70, 'Cerrar menú', () => toggle(false));
    } else if (page === 'maps' || page === 'sites') {
      B(24, 12, 200, 64, '← Menú', () => { page = 'main'; });
      if (page === 'maps') {
        B(250, 12, 80, 64, '◀', () => { cat = (cat + act.cats().length - 1) % act.cats().length; pg = 0; refresh(); }); B(690, 12, 80, 64, '▶', () => { cat = (cat + 1) % act.cats().length; pg = 0; refresh(); });
        items.forEach((it, i) => B(24, 92 + i * 76, 976, 68, it.n + '  ·  ' + it.t + '  ·  ' + it.d, () => { act.go(it.ref); toggle(false); }));
        B(24, 92 + PER * 76 + 4, 480, 60, '▲ Anteriores', () => { if (pg > 0) { pg--; refresh(); } }); B(520, 92 + PER * 76 + 4, 480, 60, '▼ Más lejos', () => { if ((pg + 1) * PER < total) { pg++; refresh(); } });
      } else { const S2 = act.sites(), per = 8; S2.slice(pg * per, pg * per + per).forEach((s, i) => B(24, 92 + i * 76, 976, 68, '🌐 ' + s, () => { act.site(s); page = 'dom'; })); B(24, 92 + per * 76 + 4, 480, 60, '▲', () => { if (pg > 0) pg--; }); B(520, 92 + per * 76 + 4, 480, 60, '▼', () => { if ((pg + 1) * per < S2.length) pg++; }); }
    } else { // dom
      B(24, 8, 190, 60, '← Menú', () => { page = 'main'; }); B(228, 8, 190, 60, '✕ Cerrar', () => { act.closeDom(root); toggle(false); }); B(780, 8, 100, 60, '▲', () => { scroll = Math.max(0, scroll - 280); }); B(894, 8, 106, 60, '▼', () => { scroll = Math.min(maxScroll, scroll + 280); });
      let y = 84 - scroll; const ents = domEntries(); dEnt = [];
      for (const e of ents) {
        if (e.t === 't') { const L = wrap(e.s, 960, '27px sans-serif'); dEnt.push({ y, h: L.length * 34, L }); y += L.length * 34 + 6; }
        else { const L = wrap(e.s, 900, 'bold 28px sans-serif').slice(0, 2), h = Math.max(66, L.length * 34 + 22); dEnt.push({ y, h, L, b: true }); if (y + h > 80 && y < H) B(24, y, 976, h, L.join(' '), () => { if (e.site) { page = 'sites'; pg = 0; } else e.el.click(); }); y += h + 8; }
      }
      maxScroll = Math.max(0, y + scroll - H + 20);
    }
  }
  function refresh() { const r = act.list(cat, pg, PER); items = r.items; total = r.total; dirty = true; }
  function draw() {
    build(); g.clearRect(0, 0, W, H); g.fillStyle = 'rgba(11,31,63,.95)'; g.beginPath(); g.roundRect(0, 0, W, H, 36); g.fill(); g.strokeStyle = '#7fb3ff'; g.lineWidth = 4; g.stroke();
    g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.textAlign = 'left';
    if (page === 'main') { g.font = 'bold 36px sans-serif'; g.fillText('Menú · Friveka VR', 30, 44); }
    if (page === 'maps') { g.textAlign = 'center'; g.font = 'bold 30px sans-serif'; g.fillText(act.cats()[cat] + ' (' + total + ')', 510, 44); }
    if (page === 'dom') { g.save(); g.beginPath(); g.rect(0, 76, W, H - 84); g.clip(); g.font = '27px sans-serif'; g.textAlign = 'left'; g.fillStyle = '#dfe9ff'; for (const e of dEnt) if (!e.b) e.L.forEach((l, i) => g.fillText(l, 32, e.y + 17 + i * 34)); g.restore(); }
    btns.forEach((b, i) => { if (page === 'dom' && b.y > 70 && (b.y + b.h < 80 || b.y > H - 4)) return; g.fillStyle = i === hover ? '#ffd23f' : b.on ? '#2c8f5a' : '#27406f'; g.beginPath(); g.roundRect(b.x, b.y, b.w, b.h, 18); g.fill(); if (!b.label) return; g.fillStyle = i === hover ? '#13284a' : '#fff'; g.textAlign = 'center'; g.font = (b.h > 80 ? 'bold 32px' : 'bold 27px') + ' sans-serif'; g.fillText(b.label, b.x + b.w / 2, b.y + b.h / 2, b.w - 24); });
    tex.needsUpdate = true; dirty = false;
  }
  function toggle(v, p) { open = v ?? !open; panel.visible = open; for (const c of rays) c.userData.ray.visible = open; dot.visible = false;
    if (open) { page = p || 'main'; scroll = 0; const hd = head(); const dr = new THREE.Vector3(0, 0, -1).applyQuaternion(HQ); dr.y = 0; if (dr.lengthSq() < 1e-4) dr.set(0, 0, -1); dr.normalize(); panel.position.set(hd.x + dr.x * 1.05, hd.y - 0.08, hd.z + dr.z * 1.05); panel.lookAt(hd.x, hd.y - 0.08, hd.z); dirty = true; hover = -1; if (page === 'maps') refresh(); } }
  // apunta con ambos controles; devuelve true si el menú consumió el gatillo
  function frame(tL, tR, ry, dt) {
    // aparece solo cuando se abre un diálogo o el celular
    let cur = null; for (const r of roots()) { const v = vis(r); if (v && !rootSeen[r.id]) { cur = r; } rootSeen[r.id] = v; }
    if (cur && !(open && page === 'dom')) { root = cur; toggle(true, 'dom'); }
    if (open && page === 'dom') { if (!root || !vis(root)) { const a = roots().find(vis); if (a) root = a; else { toggle(false); return false; } } if (ry) { scroll = Math.max(0, Math.min(maxScroll, scroll + ry * dt * 700)); dirty = true; } domT -= dt; if (domT <= 0) { domT = 0.35; dirty = true; } }
    if (!open) return false;
    panel.updateMatrixWorld(true); let hit = -1, hitRay = -1, pt = null; const hits = [];
    rays.forEach((ray, ri) => { ray.updateMatrixWorld(true); ray.getWorldPosition(o); ray.getWorldQuaternion(q); d.set(0, 0, -1).applyQuaternion(q); rc.set(o, d); const r = rc.intersectObject(panel)[0]; let h = -1; if (r && r.uv) { const px = r.uv.x * W, py = (1 - r.uv.y) * H; h = btns.findIndex(b => px >= b.x - 8 && px <= b.x + b.w + 8 && py >= b.y - 6 && py <= b.y + b.h + 6 && (page !== 'dom' || b.y < 76 || (py > 78))); hits[ri] = { h, p: r.point.clone() }; if (hitRay < 0 || h >= 0 && hit < 0) { hitRay = ri; hit = h; pt = r.point; } } else hits[ri] = { h: -1 }; });
    if (pt) { dot.position.copy(pt); dot.visible = true; } else dot.visible = false;
    if (hit !== hover) { hover = hit; dirty = true; if (hit >= 0 && buzz) buzz(hitRay === 0 ? 0 : 1, 25); }
    const tr = rays.map((r, i) => r.userData.hand === 'left' ? tL : r.userData.hand === 'right' ? tR : (i ? tR : tL)); for (let ri = 0; ri < 2; ri++) { if (!tr[ri]) continue; const hh = (hits[ri] && hits[ri].h >= 0) ? hits[ri].h : -1; const use = hh >= 0 ? hh : -1; if (use >= 0) { const b = btns[use]; if (buzz) buzz(ri, 60); b.fn(); dirty = true; domT = 0.05; return true; } }
    if (dirty) draw(); return true; }
  return { toggle, frame, isOpen: () => open, rays };
}
