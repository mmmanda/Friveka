// Reglas de propiedad/territorio (preparadas para la expansión). Cada regla es una opción: se cambia el valor y listo.
// Elegí valores por defecto razonables; el dueño del proyecto puede cambiarlos acá.
export const RULES = {
  // 1) Abandono: un inmueble sin visitas del dueño por N días reales vuelve a estar disponible (con aviso por FMail 3 días antes).
  abandonDays: 30,
  // 2) Acaparamiento: máximo de propiedades por persona (el departamento asignado no cuenta).
  maxProps: 3,
  // 3) Locales del canon (cadenas de la Capital): no se pueden comprar; solo se trabaja en ellos. 'locked' | 'buyable'
  canonLocals: 'locked',
  // 4) Desempate: si dos personas quieren el mismo inmueble a la vez. 'first' (el primero que paga) | 'lottery' (sorteo entre los interesados) | 'highest' (mayor oferta)
  tiebreak: 'first'
};
const KEY = 'friveka.props.v1';
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
const save = d => { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} };
export const owned = () => Object.entries(load()).filter(([, v]) => v.owner === 'me').map(([id, v]) => ({ id, ...v }));
export function canBuy(id, isCanon, now = Date.now()) {
  const d = load(), v = d[id];
  if (isCanon && RULES.canonLocals === 'locked') return { ok: false, why: 'Los locales de las cadenas no están a la venta.' };
  if (v && v.owner && now - v.last < RULES.abandonDays * 86400000) return { ok: false, why: 'Ya tiene dueño.' };
  if (owned().length >= RULES.maxProps) return { ok: false, why: `Ya tenés ${RULES.maxProps} propiedades (el máximo).` };
  return { ok: true };
}
export function buy(id, name) { const d = load(); d[id] = { owner: 'me', name, last: Date.now() }; save(d); }
export function touch(id) { const d = load(); if (d[id] && d[id].owner === 'me') { d[id].last = Date.now(); save(d); } }
// desempate entre interesados [{who, offer, t}]
export function resolve(list) { if (!list.length) return null; if (RULES.tiebreak === 'lottery') return list[Math.floor(Math.random() * list.length)]; if (RULES.tiebreak === 'highest') return list.slice().sort((a, b) => b.offer - a.offer || a.t - b.t)[0]; return list.slice().sort((a, b) => a.t - b.t)[0]; }
