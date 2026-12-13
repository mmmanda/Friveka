// Carteles "BIENVENIDO A …" en las entradas de los pueblos / la ciudad (sobre las rutas que llegan, un poco antes de entrar)
import * as THREE from 'three';
import { segments, sectorAt, isRoute } from './addr.js';
import * as SG from './ix/signs.js';

function board(title, sub, logoCanvas) {
  const W = 1024, H = 420, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  g.fillStyle = '#0b4f9c'; g.fillRect(0, 0, W, H); g.strokeStyle = '#fff'; g.lineWidth = 12; g.strokeRect(14, 14, W - 28, H - 28);
  if (logoCanvas) g.drawImage(logoCanvas, 48, 60, 240 * 400 / 480 + 20, 300);
  g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; const cx = logoCanvas ? 640 : W / 2;
  g.font = '700 56px "Segoe UI",Arial,sans-serif'; g.fillText('BIENVENIDO A', cx, 100);
  let sz = 96; do { g.font = `800 ${sz}px "Segoe UI",Arial,sans-serif`; sz -= 4; } while (g.measureText(title).width > (logoCanvas ? 640 : 900) && sz > 30); g.fillText(title, cx, 205);
  g.fillStyle = '#f6cf3a'; g.fillRect(cx - 260, 270, 520, 6); g.fillStyle = '#cfe3ff'; g.font = '600 40px "Segoe UI",Arial,sans-serif'; g.fillText(sub, cx, 325);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
const postMat = new THREE.MeshStandardMaterial({ color: 0x8b8f96, roughness: 0.6, metalness: 0.4 });
import { sectorDist } from './addr.js';
const townDist = (x, z) => sectorDist(x, z);
export function buildWelcome(scene, town = { name: 'CIUDAD DE FRIVEKA', sub: 'Departamento Capital', logo: SG.municipal, dist: townDist }) {
  const segs = segments().filter(s => isRoute(s[4], s[5]) && s[5] !== 'service'), found = [], d2 = town.dist || (() => 1e9);
  for (const s of segs) { const da = d2(s[0], s[1]), db = d2(s[2], s[3]); let ax = s[0], az = s[1], bx = s[2], bz = s[3], dn = da, df = db; if (db < da) { [ax, az, bx, bz] = [bx, bz, ax, az]; dn = db; df = da; }
    if (!(dn <= 25 && df > 25)) continue; // (a) = extremo del lado del pueblo, (b) = hacia afuera
    const L = Math.hypot(bx - ax, bz - az) || 1, dx = (ax - bx) / L, dz = (az - bz) / L; // sentido de entrada
    const cx = ax, cz = az; if (found.some(f => Math.hypot(f.cx - cx, f.cz - cz) < 45 && f.dx * dx + f.dz * dz > 0.7)) continue; found.push({ cx, cz, dx, dz, w: s[6] || 8, name: s[4] }); }
  const logoMat = town.logo && town.logo(); const logo = logoMat && logoMat.map && logoMat.map.image;
  const tex = board(town.name, town.sub, logo), group = new THREE.Group(); const bw = 8, bh = 3.4;
  const mat = new THREE.MeshBasicMaterial({ map: tex, side: THREE.FrontSide });
  for (const f of found) { const back = 70, off = (f.w || 8) / 2 + 3.5; const px = f.cx - f.dx * back + (-f.dz) * off, pz = f.cz - f.dz * back + f.dx * off;
    const g = new THREE.Group(); g.position.set(px, 0, pz); g.rotation.y = Math.atan2(-f.dx, -f.dz);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), mat); m.position.y = 3.0 + bh / 2; g.add(m);
    for (const sx of [-bw / 2 + 0.6, bw / 2 - 0.6]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 3.6, 8), postMat); p.position.set(sx, 1.8, -0.1); g.add(p); }
    const bk = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), new THREE.MeshStandardMaterial({ color: 0x2c3138 })); bk.position.set(0, 3.0 + bh / 2, -0.04); bk.rotation.y = Math.PI; g.add(bk); group.add(g); }
  scene.add(group); window.__welcomePos = found; return found.length;
}
