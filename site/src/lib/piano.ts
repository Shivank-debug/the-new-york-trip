/** A slow, warm piano piece, original to this trip. Soft hammers, long notes, plenty of silence. It carries on from stop to stop and never restarts. */
const BEAT = 1.16;                                  // seconds: about 52 beats a minute
type Bar = { left: number[]; tune?: [beat: number, note: number, beats: number][] };
const G = [43, 50, 59, 62]; const D_F = [42, 50, 57, 62]; const EM = [40, 47, 55, 62]; const C = [48, 55, 59, 64]; const AM = [45, 52, 55, 60]; const D = [50, 57, 62, 66]; const G_B = [47, 55, 62, 67]; const SUS = [50, 57, 62, 67];
const A: Bar[] = [
  { left: G, tune: [[0, 71, 2], [2, 74, 2]] }, { left: D_F, tune: [[0, 69, 4]] }, { left: EM, tune: [[0, 67, 2], [2, 71, 2]] }, { left: C, tune: [[0, 67, 4]] },
  { left: AM, tune: [[0, 72, 2], [2, 69, 2]] }, { left: D, tune: [[0, 69, 2], [2, 74, 2]] }, { left: C, tune: [[0, 71, 2], [2, 67, 2]] }, { left: G, tune: [[0, 67, 4]] },
];
const B: Bar[] = [
  { left: EM, tune: [[0, 76, 2], [2, 74, 2]] }, { left: C, tune: [[0, 71, 4]] }, { left: G_B, tune: [[0, 74, 2], [2, 71, 2]] }, { left: D, tune: [[0, 69, 4]] },
  { left: C, tune: [[0, 67, 1], [1, 69, 1], [2, 71, 2]] }, { left: AM, tune: [[0, 72, 2], [2, 69, 2]] }, { left: SUS, tune: [[0, 67, 2], [2, 66, 2]] }, { left: G, tune: [[0, 67, 4]] },
];
const quiet = (q: Bar[]): Bar[] => q.map(({ left }) => ({ left }));
const PIECE: Bar[] = [...quiet(A.slice(0, 2)), ...A, ...B, ...quiet(A), ...B];

/** one felt-covered string: a few pure partials, the higher ones fading first */
export function string(c: BaseAudioContext, to: AudioNode, at: number, midi: number, vol: number, len: number) {
  const f = 440 * 2 ** ((midi - 69) / 12); const pan = c.createStereoPanner(); pan.pan.value = Math.max(-0.35, Math.min(0.35, (midi - 62) / 50)); const soft = c.createBiquadFilter(); soft.type = 'lowpass'; soft.frequency.value = Math.min(2400, 700 + f * 2.2); soft.Q.value = 0.3; soft.connect(pan).connect(to);
  const ring = Math.min(5.5, len + 1.6);
  for (const [k, v, life] of [[1, 1, 1], [2.001, 0.26, 0.6], [3.004, 0.09, 0.36], [4.009, 0.03, 0.22]]) {
    const o = c.createOscillator(); o.frequency.value = f * k; const g = c.createGain(); const d = ring * life; g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol * v, at + 0.022); g.gain.setTargetAtTime(vol * v * 0.42, at + 0.022, 0.32 * life); g.gain.setTargetAtTime(0, at + d * 0.45, d * 0.2); o.connect(g).connect(soft); o.start(at); o.stop(at + d * 1.7);
  }
}
/** a small, warm room */
export function room(c: BaseAudioContext, to: AudioNode) {
  const n = Math.floor(c.sampleRate * 2.8); const b = c.createBuffer(2, n, c.sampleRate); for (let q = 0; q < 2; q++) { const d = b.getChannelData(q); let low = 0; for (let i = 0; i < n; i++) { low += ((Math.random() * 2 - 1) - low) * 0.16; d[i] = low * Math.min(1, i / 900) * Math.exp((-5.2 * i) / n); } }
  const input = c.createGain(); const wet = c.createConvolver(); wet.buffer = b; const w = c.createGain(); w.gain.value = 0.5; input.connect(to); input.connect(wet).connect(w).connect(to); return input;
}
/** writes the notes of one bar; the tiny unevenness is what stops it sounding like a machine */
export function bar(c: BaseAudioContext, to: AudioNode, at: number, i: number) {
  const { left, tune } = PIECE[i % PIECE.length]; const loose = () => Math.random() * 0.022; const touch = () => 0.9 + Math.random() * 0.2;
  left.forEach((n, k) => string(c, to, at + k * BEAT * (k === 3 ? 0.98 : 1) + loose(), n, (k ? 0.05 : 0.075) * touch(), k ? 2.6 : 4));
  tune?.forEach(([b, n, len]) => string(c, to, at + b * BEAT + 0.012 + loose(), n, 0.095 * touch(), len * BEAT));
  return at + 4 * BEAT;
}
