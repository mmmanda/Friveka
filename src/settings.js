// Ajustes del juego (persisten en el dispositivo)
const KEY = 'friveka.set';
export const S = { law: 'manual', steer: 'wheel', mapRoute: true, route3d: true, mapNames: true, music: 0.45, fx: 0.8, banUntil: 0 };
try { Object.assign(S, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) {}
export function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
