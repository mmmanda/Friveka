// Niveles de calidad (se leen al iniciar; cambiarlos recarga la página)
const COARSE = matchMedia('(pointer:coarse)').matches || 'ontouchstart' in window;
export const LEVELS = [
  { name: 'Bajo', pr: 0.8, aa: false, shadow: 0, R: 1, props: 0.3, lamps: false, aniso: 2, bump: false, fogK: 2.2 },
  { name: 'Medio', pr: 1, aa: false, shadow: 1024, R: 2, props: 0.6, lamps: true, aniso: 4, bump: false, fogK: 1.2 },
  { name: 'Alto', pr: COARSE ? 1.5 : 2, aa: true, shadow: 2048, R: 2, props: 1, lamps: true, aniso: 8, bump: false, fogK: 1 },
  { name: 'Máximo', pr: 2.5, aa: true, shadow: 4096, R: 2, props: 1.3, lamps: true, aniso: 16, bump: true, fogK: 0.85 }
];
let saved = null; try { saved = localStorage.getItem('friveka.q'); } catch (e) {}
LEVELS.push({ name: 'VR Quest 3', pr: 1, aa: true, shadow: 0, R: 1, props: 0.45, lamps: false, aniso: 4, bump: false, fogK: 1.5 });
export const QI = window.FRIVEKA_VR ? LEVELS.length - 1 : saved !== null && LEVELS[+saved] ? +saved : (COARSE ? 1 : 2);
export const Q = LEVELS[QI];
export function setQuality(i) { try { localStorage.setItem('friveka.q', i); } catch (e) {} location.reload(); }
