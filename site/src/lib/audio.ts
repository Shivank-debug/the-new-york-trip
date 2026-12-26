/** All sound is synthesised here in the browser: nothing recorded, nothing licensed. Starts only after the first tap. */
import { useTrip } from '../state';
import { bar, room, string } from './piano';
let ctx: AudioContext | null = null; let out: GainNode; let bed: { stop: () => void } | null = null; let noiseBuf: AudioBuffer;
export function wake() {
  if (!ctx) {
    try { ctx = new AudioContext(); } catch { return; }
    out = ctx.createGain(); out.connect(ctx.destination); out.gain.value = useTrip.getState().muted ? 0 : 0.8;
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    useTrip.subscribe((s) => { if (ctx) out.gain.setTargetAtTime(s.muted ? 0 : 0.8, ctx.currentTime, 0.05); });
    document.addEventListener('visibilitychange', () => { if (ctx) void (document.hidden ? ctx.suspend() : ctx.resume()); });
  }
  if (ctx.state === 'suspended') void ctx.resume();
}
function noise(t: number, dur: number, type: BiquadFilterType, f0: number, f1: number, vol: number, q = 1) {
  if (!ctx) return; const s = ctx.createBufferSource(); s.buffer = noiseBuf; s.loop = true; const f = ctx.createBiquadFilter(); f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur);
  const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + Math.min(0.02, dur / 4)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); s.connect(f).connect(g).connect(out); s.start(t, Math.random() * 2); s.stop(t + dur + 0.05);
}
function tone(t: number, f: number, dur: number, vol: number, type: OscillatorType = 'triangle', f1 = f) {
  if (!ctx) return; const o = ctx.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); o.connect(g).connect(out); o.start(t); o.stop(t + dur + 0.05);
}
const SFX = {
  tap: (t: number) => tone(t, 620, 0.09, 0.09, 'sine', 780),
  crack: (t: number) => { noise(t, 0.09, 'bandpass', 2600, 900, 0.5, 2); noise(t + 0.05, 0.14, 'lowpass', 1400, 300, 0.3); },
  paper: (t: number) => { noise(t, 0.35, 'bandpass', 2400, 5200, 0.10, 0.8); noise(t + 0.2, 0.3, 'bandpass', 4200, 1800, 0.07, 0.8); },
  boing: (t: number) => tone(t, 240, 0.28, 0.16, 'sine', 620),
  swoosh: (t: number) => noise(t, 0.4, 'bandpass', 500, 2600, 0.16, 1.2),
  shutter: (t: number) => { noise(t, 0.03, 'highpass', 3000, 5000, 0.5); noise(t + 0.09, 0.05, 'bandpass', 1800, 900, 0.4, 2); },
  flap: (t: number) => { for (let i = 0; i < 7; i++) noise(t + i * 0.075, 0.06, 'bandpass', 700, 350, 0.28, 1); },
  coo: (t: number) => { for (let i = 0; i < 3; i++) tone(t + i * 0.2, 330 - i * 14, 0.17, 0.09, 'sine', 290); },
  stamp: (t: number) => { tone(t, 120, 0.13, 0.4, 'sine', 55); noise(t, 0.06, 'lowpass', 900, 200, 0.4); },
  print: (t: number) => { for (let i = 0; i < 9; i++) noise(t + i * 0.09, 0.05, 'bandpass', 1500 + (i % 3) * 300, 1200, 0.10, 4); },
  yes: (t: number) => [67, 71, 74, 79, 83].forEach((n, i) => { if (ctx) string(ctx, out, t + i * 0.11, n, 0.12, 1.4); }),
  clap: (t: number) => { noise(t, 0.09, 'bandpass', 1500, 1100, 0.7, 1.2); },
  ding: (t: number) => { tone(t, 880, 0.9, 0.10, 'sine'); tone(t + 0.22, 698, 1.1, 0.10, 'sine'); },
  rustle: (t: number) => { for (let i = 0; i < 5; i++) noise(t + i * 0.06, 0.12, 'bandpass', 3200 + i * 300, 2200, 0.13, 0.9); },
  brush: (t: number) => { noise(t, 0.26, 'bandpass', 1700, 2700, 0.05, 1.4); noise(t + 0.3, 0.2, 'bandpass', 2500, 1600, 0.04, 1.4); },
  tick: (t: number) => tone(t, 990, 0.12, 0.12, 'sine'),
  coin: (t: number) => { tone(t, 2350, 0.16, 0.10, 'sine'); tone(t + 0.07, 3100, 0.4, 0.08, 'sine'); noise(t + 0.42, 0.08, 'bandpass', 900, 500, 0.4, 2); },
  sip: (t: number) => { noise(t, 0.4, 'bandpass', 900, 2400, 0.07, 5); },
  squeak: (t: number) => tone(t, 1350, 0.12, 0.03, 'sine', 1750),
  takeoff: (t: number) => { noise(t, 4.2, 'lowpass', 180, 1500, 0.30); },
};
export function sfx(n: keyof typeof SFX) { if (ctx && !useTrip.getState().muted) SFX[n](ctx.currentTime + 0.005); }

type Bed = 'night' | 'cabin' | 'bridge' | 'dance' | 'park' | 'terrace' | 'square' | 'rain' | 'booth' | 'cafe' | 'skyline';
/** the piano: begins once, softly, and plays on through the whole trip */
let music: GainNode | null = null;
function piano() {
  if (!ctx || music) return; const c = ctx; music = c.createGain(); music.gain.value = 0; music.gain.setTargetAtTime(MUSIC, c.currentTime + 0.3, 1.6); music.connect(out); const r = room(c, music); let i = 0; let at = c.currentTime + 0.8;
  const go = () => { if (at < c.currentTime) at = c.currentTime + 0.2; while (at < c.currentTime + 3) at = bar(c, r, at, i++); setTimeout(go, 700); }; go();
}
const MUSIC = 1.6;
/** the quiet sound of each place, under the piano; the NO button's dance gets a light little tune of its own */
export function ambience(kind: Bed | null) {
  bed?.stop(); bed = null; if (!ctx) return; const c = ctx; if (kind) piano(); music?.gain.setTargetAtTime(kind === 'dance' ? 0 : MUSIC, c.currentTime, kind === 'dance' ? 0.15 : 1.2); if (!kind) return;
  const g = c.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(kind === 'dance' ? 1 : 0.4, c.currentTime, 0.8); g.connect(out); let timer = 0; const nodes: AudioScheduledSourceNode[] = [];
  const hiss = (type: BiquadFilterType, f: number, v: number, lfo = 0) => { const s = c.createBufferSource(); s.buffer = noiseBuf; s.loop = true; const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; const h = c.createGain(); h.gain.value = v; if (lfo) { const o = c.createOscillator(); o.frequency.value = lfo; const a = c.createGain(); a.gain.value = v * 0.5; o.connect(a).connect(h.gain); o.start(); nodes.push(o); } s.connect(b).connect(h).connect(g); s.start(); nodes.push(s); };
  if (kind === 'cabin') hiss('lowpass', 260, 0.16);
  if (kind === 'bridge') { hiss('lowpass', 420, 0.05, 0.13); hiss('bandpass', 1100, 0.010, 0.21); }
  if (kind === 'park') { hiss('bandpass', 2600, 0.010, 0.17); hiss('lowpass', 380, 0.03, 0.09); }
  if (kind === 'terrace') { hiss('bandpass', 1500, 0.028, 0.31); hiss('highpass', 3500, 0.008); }
  if (kind === 'square') { hiss('lowpass', 300, 0.09, 0.11); hiss('bandpass', 2800, 0.016, 0.07); }
  if (kind === 'rain') { hiss('bandpass', 3000, 0.045, 0.09); hiss('lowpass', 300, 0.05); }
  if (kind === 'booth') { hiss('bandpass', 900, 0.018, 0.09); hiss('lowpass', 160, 0.06); }
  if (kind === 'cafe') { hiss('bandpass', 1300, 0.020, 0.08); hiss('lowpass', 420, 0.035, 0.23); }
  if (kind === 'skyline') hiss('lowpass', 340, 0.045, 0.10);
  if (kind === 'dance') {
    g.gain.cancelScheduledValues(0); g.gain.value = 1; let i = 0; let at = c.currentTime + 0.05; const T = [67, 71, 74, 71, 72, 76, 74, 71]; const L = [43, 0, 50, 0, 48, 0, 50, 0];
    const go = () => { while (at < c.currentTime + 0.8) { string(c, g, at, T[i % 8], 0.085, 0.2); if (L[i % 8]) string(c, g, at, L[i % 8], 0.1, 0.3); at += 0.27; i++; } timer = window.setTimeout(go, 250); }; go();
  }
  bed = { stop: () => { clearTimeout(timer); g.gain.setTargetAtTime(0, c.currentTime, 0.25); setTimeout(() => { nodes.forEach((n) => n.stop()); g.disconnect(); }, 1500); } };
}
