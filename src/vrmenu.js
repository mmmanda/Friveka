// Menú dentro de VR: Friveka Maps, guiños, regulación de tránsito y cancelar viaje. Se apunta con el control derecho y se aprieta el gatillo.
import * as THREE from 'three';
export function createMenu(renderer, rig, camera, act) {
  const W = 1024, H = 640, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(1.28, 0.8), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false })); panel.renderOrder = 100; panel.visible = false; rig.add(panel);
  const rays = [0, 1].map(i => { const c = renderer.xr.getController(i); const l = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.006, 3), new THREE.MeshBasicMaterial({ color: 0xffd23f, depthTest: false })); l.position.z = -1.5; l.renderOrder = 101; l.visible = false; c.add(l); c.userData.ray = l; rig.add(c); c.addEventListener('connected', e => { c.userData.hand = e.data.handedness; }); return c; });
  let open = false, page = 'main', cat = 0, pg = 0, btns = [], hover = -1, dirty = true, items = [], total = 0;
  const rc = new THREE.Raycaster(), o = new THREE.Vector3(), d = new THREE.Vector3(), q = new THREE.Quaternion(), eul = new THREE.Euler(0, 0, 0, 'YXZ');
  const PER = 6;
  function build() {
    btns = []; const B = (x, y, w, h, label, fn, on) => btns.push({ x, y, w, h, label, fn, on });
    if (page === 'main') {
      B(40, 120, 450, 120, '📍 Friveka Maps', () => { page = 'maps'; pg = 0; refresh(); });
      B(534, 120, 450, 120, 'Regulación: ' + (act.law() === 'auto' ? 'AUTOMÁTICA' : 'MANUAL'), () => { act.setLaw(act.law() === 'auto' ? 'manual' : 'auto'); }, act.law() === 'auto');
      B(40, 270, 450, 120, '◀ Guiño izquierdo', () => act.blink(-1)); B(534, 270, 450, 120, 'Guiño derecho ▶', () => act.blink(1));
      B(40, 420, 450, 120, act.trip() ? '✖ Cancelar viaje' : '(sin viaje activo)', () => act.cancel()); B(534, 420, 450, 120, 'Cerrar menú', () => toggle(false));
    } else {
      B(40, 100, 200, 80, '← Volver', () => { page = 'main'; });
      B(262, 100, 80, 80, '◀', () => { cat = (cat + act.cats().length - 1) % act.cats().length; pg = 0; refresh(); }); B(942, 100, 42, 80, '', () => {});
      B(660, 100, 80, 80, '▶', () => { cat = (cat + 1) % act.cats().length; pg = 0; refresh(); });
      items.forEach((it, i) => B(40, 200 + i * 64, 944, 58, it.n + '  ·  ' + it.t + '  ·  ' + it.d, () => { act.go(it.ref); toggle(false); }));
      B(40, 590, 300, 40, '▲ Anteriores', () => { if (pg > 0) { pg--; refresh(); } }); B(684, 590, 300, 40, '▼ Más lejos', () => { if ((pg + 1) * PER < total) { pg++; refresh(); } });
    }
  }
  function refresh() { const r = act.list(cat, pg, PER); items = r.items; total = r.total; dirty = true; }
  function draw() {
    build(); g.clearRect(0, 0, W, H); g.fillStyle = 'rgba(11,31,63,.94)'; g.beginPath(); g.roundRect(0, 0, W, H, 36); g.fill(); g.strokeStyle = '#7fb3ff'; g.lineWidth = 4; g.stroke();
    g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.font = 'bold 40px sans-serif'; g.textAlign = 'left'; g.fillText(page === 'main' ? 'Menú · Friveka VR' : 'Friveka Maps', 40, 52);
    if (page === 'maps') { g.textAlign = 'center'; g.font = 'bold 34px sans-serif'; g.fillText(act.cats()[cat] + ' (' + total + ')', 500, 140); }
    btns.forEach((b, i) => { g.fillStyle = i === hover ? '#ffd23f' : b.on ? '#2c8f5a' : '#27406f'; g.beginPath(); g.roundRect(b.x, b.y, b.w, b.h, 18); g.fill(); if (!b.label) return; g.fillStyle = i === hover ? '#13284a' : '#fff'; g.textAlign = 'center'; g.font = (b.h > 100 ? 'bold 38px' : b.h > 50 ? '28px' : '24px') + ' sans-serif'; g.fillText(b.label, b.x + b.w / 2, b.y + b.h / 2, b.w - 20); });
    tex.needsUpdate = true; dirty = false;
  }
  function toggle(v) { open = v ?? !open; panel.visible = open; for (const c of rays) c.userData.ray.visible = open; if (open) { page = 'main'; eul.setFromQuaternion(camera.quaternion); const h = eul.y; panel.position.set(camera.position.x - Math.sin(h) * 1.1, camera.position.y - 0.05, camera.position.z - Math.cos(h) * 1.1); panel.rotation.y = h; dirty = true; hover = -1; } }
  // apunta con el control derecho (o el que haya); devuelve true si consumió el gatillo
  function frame(trigEdge) {
    if (!open) return false; let ray = rays.find(c => c.userData.hand === 'right') || rays[1]; let hit = -1;
    panel.updateMatrixWorld(true); ray.updateMatrixWorld(true); ray.getWorldPosition(o); ray.getWorldQuaternion(q); d.set(0, 0, -1).applyQuaternion(q); rc.set(o, d); const r = rc.intersectObject(panel)[0];
    if (r && r.uv) { const px = r.uv.x * W, py = (1 - r.uv.y) * H; hit = btns.findIndex(b => px >= b.x && px <= b.x + b.w && py >= b.y && py <= b.y + b.h); }
    if (hit !== hover) { hover = hit; dirty = true; }
    if (trigEdge && hit >= 0) { btns[hit].fn(); dirty = true; return true; }
    if (dirty) draw(); return true; }
  return { toggle, frame, isOpen: () => open, rays };
}
