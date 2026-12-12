// Sonido procedural (WebAudio): música ambiente + efectos, sin archivos externos
import { S } from './settings.js';
let ctx = null, master, musicG, fxG, lp, noiseBuf, eng = null, sirenN = null, musicOn = false, nextT = 0, step = 0, timer = 0;
export function init() {
  if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; ctx = new AC();
  lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 20000; master = ctx.createGain(); master.gain.value = 0.9; lp.connect(master); master.connect(ctx.destination);
  musicG = ctx.createGain(); fxG = ctx.createGain(); musicG.connect(lp); fxG.connect(lp); setVol();
  noiseBuf = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  startMusic();
}
export function setVol() { if (!ctx) return; musicG.gain.value = S.music * 0.35; fxG.gain.value = S.fx; }
const env = (g, t, a, d, v) => { g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(0.0001, t + a + d); };
function tone(type, f, t, a, d, v, dest, f2) { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + a + d); env(g, t, a, d, v); o.connect(g); g.connect(dest); o.start(t); o.stop(t + a + d + 0.05); }
function noise(t, d, v, freq, dest, q = 1, type = 'lowpass') { const s = ctx.createBufferSource(); s.buffer = noiseBuf; const f = ctx.createBiquadFilter(); f.type = type; f.frequency.value = freq; f.Q.value = q; const g = ctx.createGain(); env(g, t, 0.005, d, v); s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + d + 0.05); }
// --- música: acordes suaves + arpegio pentatónico ---
const CH = [[0, 4, 7, 11], [-3, 0, 4, 7], [-7, -3, 0, 4], [-5, -1, 2, 5]], ROOT = 130.81, PENT = [0, 2, 4, 7, 9, 12, 14];
const mf = (semi, oct = 0) => ROOT * Math.pow(2, (semi + 12 * oct) / 12);
function schedule() { if (!ctx || !musicOn) return; const beat = 0.62;
  while (nextT < ctx.currentTime + 0.6) { const bar = Math.floor(step / 8) % 4, b = step % 8, ch = CH[bar];
    if (b === 0) for (const n of ch) tone('sine', mf(n), nextT, 0.9, 4.2, 0.14, musicG);
    if (b === 0) tone('triangle', mf(ch[0], -1), nextT, 0.05, 2.4, 0.25, musicG);
    if (Math.random() < 0.7) tone('triangle', mf(ch[(step * 3) % 4] + (b % 2 ? 12 : 0), 1), nextT, 0.02, 1.1, 0.12, musicG);
    if (b % 4 === 2 && Math.random() < 0.5) tone('sine', mf(PENT[Math.floor(Math.random() * PENT.length)], 1), nextT + beat * 0.25, 0.02, 1.6, 0.1, musicG);
    if (b % 2 === 1) noise(nextT, 0.05, 0.03, 7000, musicG, 1, 'highpass');
    nextT += beat; step++; } }
function startMusic() { if (musicOn) return; musicOn = true; nextT = ctx.currentTime + 0.1; timer = setInterval(schedule, 150); }
// --- efectos ---
export const sfx = {
  tick(hi) { if (!ctx) return; tone('square', hi ? 1500 : 1100, ctx.currentTime, 0.002, 0.03, 0.12, fxG); },
  horn() { if (!ctx) return; const t = ctx.currentTime; tone('sawtooth', 392, t, 0.02, 0.45, 0.22, fxG); tone('sawtooth', 494, t, 0.02, 0.45, 0.2, fxG); },
  crash(k = 1) { if (!ctx) return; const t = ctx.currentTime; noise(t, 0.5, 0.9 * k, 1800, fxG); tone('sine', 90, t, 0.005, 0.4, 0.9 * k, fxG, 40); tone('square', 300, t, 0.002, 0.12, 0.3 * k, fxG, 80); },
  splash() { if (!ctx) return; const t = ctx.currentTime; noise(t, 0.55, 0.5, 900, fxG, 0.7); noise(t + 0.05, 0.4, 0.25, 3000, fxG, 1, 'bandpass'); },
  step(run) { if (!ctx) return; const t = ctx.currentTime; noise(t, 0.07, run ? 0.28 : 0.18, 500 + Math.random() * 300, fxG); },
  beep(f = 880) { if (!ctx) return; tone('sine', f, ctx.currentTime, 0.01, 0.18, 0.2, fxG); },
  alert() { if (!ctx) return; const t = ctx.currentTime; tone('square', 880, t, 0.005, 0.12, 0.16, fxG); tone('square', 660, t + 0.15, 0.005, 0.12, 0.16, fxG); tone('square', 880, t + 0.3, 0.005, 0.15, 0.16, fxG); },
  bust() { if (!ctx) return; const t = ctx.currentTime; for (let i = 0; i < 4; i++) tone('sawtooth', 440 - i * 60, t + i * 0.18, 0.01, 0.2, 0.18, fxG); },
  arrive() { if (!ctx) return; const t = ctx.currentTime; tone('sine', 660, t, 0.01, 0.3, 0.2, fxG); tone('sine', 880, t + 0.15, 0.01, 0.4, 0.2, fxG); }
};
// motor continuo
export function engine(on, speed = 0, thr = 0) {
  if (!ctx) return;
  if (on && !eng) { const o1 = ctx.createOscillator(), o2 = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter(); o1.type = 'sawtooth'; o2.type = 'square'; f.type = 'lowpass'; f.frequency.value = 500; g.gain.value = 0; o1.connect(f); o2.connect(f); f.connect(g); g.connect(fxG); o1.start(); o2.start(); eng = { o1, o2, g, f }; }
  if (!on && eng) { eng.g.gain.setTargetAtTime(0, ctx.currentTime, 0.1); const e = eng; eng = null; setTimeout(() => { e.o1.stop(); e.o2.stop(); }, 400); return; }
  if (eng) { const t = ctx.currentTime, k = Math.min(1, Math.abs(speed) / 34); const fr = 38 + k * 130 + Math.abs(thr) * 14; eng.o1.frequency.setTargetAtTime(fr, t, 0.08); eng.o2.frequency.setTargetAtTime(fr * 0.5, t, 0.08); eng.f.frequency.setTargetAtTime(350 + k * 1400, t, 0.1); eng.g.gain.setTargetAtTime(0.09 + Math.abs(thr) * 0.05 + k * 0.06, t, 0.1); }
}
// sirena (vol 0..1 según distancia)
export function siren(vol) {
  if (!ctx) return;
  if (vol > 0.02 && !sirenN) { const o = ctx.createOscillator(), l = ctx.createOscillator(), lg = ctx.createGain(), g = ctx.createGain(); o.type = 'sawtooth'; o.frequency.value = 900; l.frequency.value = 1.4; lg.gain.value = 350; l.connect(lg); lg.connect(o.frequency); o.connect(g); g.gain.value = 0; g.connect(fxG); o.start(); l.start(); sirenN = { o, l, g }; }
  if (sirenN) { sirenN.g.gain.setTargetAtTime(Math.max(0, vol) * 0.14, ctx.currentTime, 0.1); if (vol <= 0.02) { const s = sirenN; sirenN = null; setTimeout(() => { s.o.stop(); s.l.stop(); }, 300); } }
}
export function muffle(on) { if (ctx) lp.frequency.setTargetAtTime(on ? 500 : 20000, ctx.currentTime, 0.15); }
