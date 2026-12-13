// Personas NPC sueltas (clientes, conductores enojados): caminan, hablan con globos de texto, pelean (FIGHT)
import * as THREE from 'three';
import { makePerson } from './ix/staff.js';
let scene, camera, layer; const P = new Set(); const v3 = new THREE.Vector3();
export function initPeople(sc, cam) { scene = sc; camera = cam; layer = document.createElement('div'); layer.id = 'sbLayer'; document.body.appendChild(layer);
  const css = document.createElement('style'); css.textContent = '#sbLayer{position:fixed;inset:0;pointer-events:none;z-index:15;overflow:hidden}.sb{position:absolute;transform:translate(-50%,-100%);background:#fff;color:#12203a;font:600 14px system-ui,sans-serif;padding:7px 11px;border-radius:14px;max-width:230px;text-align:center;box-shadow:0 4px 14px rgba(0,0,0,.3)}.sb:after{content:"";position:absolute;left:50%;bottom:-7px;margin-left:-7px;border:7px solid transparent;border-bottom:0;border-top-color:#fff}body.editing .sb{display:none}'; document.head.appendChild(css); }
export function spawnPerson(x, z, y = 0.25) { const o = makePerson('Cliente'); o.x = x; o.z = z; o.g.position.set(x, y, z); o.tag.visible = false; scene.add(o.g);
  const p = { o, y, tx: null, tz: null, cb: null, el: null, tt: 0, speed: 2.6, dead: false };
  p.goto = (tx, tz, cb, sp) => { p.tx = tx; p.tz = tz; p.cb = cb || null; p.speed = sp || 2.6; };
  p.say = (text, secs = 4) => { if (!p.el) { p.el = document.createElement('div'); p.el.className = 'sb'; layer.appendChild(p.el); } p.el.textContent = text; p.tt = secs; };
  p.quiet = () => { if (p.el) { p.el.remove(); p.el = null; } };
  p.remove = () => { p.dead = true; p.quiet(); scene.remove(o.g); P.delete(p); };
  P.add(p); return p; }
export function updatePeople(dt, t) {
  for (const p of [...P]) { const o = p.o, f = o.fight;
    if (!f && p.tx !== null) { const dx = p.tx - o.x, dz = p.tz - o.z, d = Math.hypot(dx, dz);
      if (d < 0.15) { p.tx = null; const cb = p.cb; p.cb = null; if (cb) cb(p); } else { const st = Math.min(d, p.speed * dt); o.x += dx / d * st; o.z += dz / d * st; const tg = Math.atan2(-dz, dx); let dh = tg - o.g.rotation.y; dh -= Math.PI * 2 * Math.round(dh / (Math.PI * 2)); o.g.rotation.y += dh * Math.min(1, dt * 8); o.g.position.set(o.x, p.y + Math.abs(Math.sin(t * 9)) * 0.08, o.z); } }
    else if (!f) o.g.position.set(o.x, p.y, o.z);
    if (p.el) { if (p.tt < 900) { p.tt -= dt; if (p.tt <= 0) { p.quiet(); continue; } }
      const wx = f ? f.x : o.x, wz = f ? f.z : o.z; v3.set(wx, o.g.position.y + 2.6, wz).project(camera); const vis = v3.z < 1 && v3.z > -1 && Math.abs(v3.x) < 1.2; p.el.style.display = vis ? '' : 'none'; p.el.style.left = (v3.x * 0.5 + 0.5) * innerWidth + 'px'; p.el.style.top = (-v3.y * 0.5 + 0.5) * innerHeight + 'px'; } }
}
