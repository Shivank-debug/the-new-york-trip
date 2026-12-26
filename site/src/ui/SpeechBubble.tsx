import { useEffect, useRef, useState } from 'react';
import type { Line } from '../content';
import { NAMES } from '../content';
import { heads, useStage } from '../lib/story';
import { useTrip } from '../state';

/** Follows the speaker's head, always kept fully on screen. */
export function SpeechBubble() {
  const line = useStage((s) => s.line); const webgl = useTrip((s) => s.webgl); const el = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!line) return; let id = 0; let px = 0; let py = 0; let gx = 0; let gy = 0; let last = 0; const step = (now = performance.now()) => { const b = el.current; const h = heads[line.who]; if (b) { const w = b.offsetWidth; const t = b.offsetHeight; const W = innerWidth; const x0 = h.on ? h.x : W * ({ him: 0.42, her: 0.66, painter: 0.2 }[line.who]); const y0 = h.on ? h.y : innerHeight * 0.4; const x = Math.min(W - w - 12, Math.max(12, x0 - w / 2)); const bird = line.who === 'him' && useStage.getState().step === 'still' && useStage.getState().cue === 'pigeon' ? innerHeight * 0.1 : 0; const y = Math.max(76, y0 - t - 14 - bird); /* settles beside the speaker; small nods of the head do not move it */ if (!last) { px = gx = x; py = gy = y; } if (Math.hypot(x - gx, y - gy) > 7) { gx = x; gy = y; } const k = 1 - Math.exp(-Math.min(0.05, (now - last) / 1000) * 9); last = now; px += (gx - px) * k; py += (gy - py) * k; b.style.transform = `translate(${px.toFixed(1)}px,${py.toFixed(1)}px)`; b.style.setProperty('--tail', `${Math.min(w - 24, Math.max(24, x0 - px))}px`); b.style.opacity = '1'; } id = requestAnimationFrame(step); }; step(); return () => cancelAnimationFrame(id);
  }, [line, webgl]);
  return <div aria-live="polite" className="pointer-events-none absolute inset-0 z-20">{line && <div ref={el} key={line.text} className="bubble" style={{ opacity: 0 }}><span className="sr-only">{NAMES[line.who]}: </span>{line.text}</div>}</div>;
}

/** Plays a short exchange one line at a time. The returned function jumps to the next line. */
export function useDialogue(lines: Line[] | null, onDone: () => void) {
  const set = useStage((s) => s.set); const [at, setAt] = useState<{ lines: Line[] | null; i: number }>({ lines: null, i: 0 }); const i = at.lines === lines ? at.i : 0; const done = useRef(onDone); done.current = onDone;
  const next = () => { if (lines && i < lines.length) setAt({ lines, i: i + 1 }); };
  useEffect(() => {
    if (!lines) return; if (i >= lines.length) { set({ line: null }); done.current(); return; }
    set({ line: lines[i] }); const t = setTimeout(() => setAt({ lines, i: i + 1 }), 1500 + lines[i].text.split(' ').length * 260); return () => clearTimeout(t);
  }, [lines, i, set]);
  useEffect(() => () => set({ line: null }), [set]);
  return next;
}
