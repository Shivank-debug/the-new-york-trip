import { useCallback, useEffect, useRef, useState, type RefObject } from 'react';
import { AnimatePresence, motion, useAnimate } from 'framer-motion';
import { INVITE } from '../content';
import { ambience, sfx } from '../lib/audio';
import { useTrip } from '../state';

const MARGIN = 16;
type P2 = { x: number; y: number };
/** The NO button. It never covers YES, never leaves the screen, and works from the keyboard without running away. */
export function DancingNoButton({ yes, text, onSay }: { yes: RefObject<HTMLButtonElement | null>; text: RefObject<HTMLElement | null>; onSay: (m: string | null) => void }) {
  const reduced = useTrip((s) => s.reduced); const [ref, animate] = useAnimate<HTMLButtonElement>(); const pos = useRef({ x: 0, y: 0 }); const count = useRef(0); const busy = useRef(false); const alive = useRef(true); const [show, setShow] = useState(false); const [tired, setTired] = useState(false); const clear = useRef(0);

  const zone = useCallback(() => { const b = ref.current!; const w = b.offsetWidth; const h = b.offsetHeight; const vv = window.visualViewport; const W = vv?.width ?? innerWidth; const H = vv?.height ?? innerHeight; const css = getComputedStyle(document.documentElement); const inset = (n: string) => parseFloat(css.getPropertyValue(n)) || 0; return { w, h, x0: MARGIN, y0: MARGIN + 56, x1: W - w - MARGIN, y1: H - h - MARGIN - inset('--sab'), W, H }; }, [ref]);
  const clash = useCallback((x: number, y: number, pad = 18) => { const r = yes.current!.getBoundingClientRect(); const z = zone(); return x < r.right + pad && x + z.w > r.left - pad && y < r.bottom + pad && y + z.h > r.top - pad; }, [yes, zone]);
  const safe = useCallback((x: number, y: number) => { const z = zone(); x = Math.min(z.x1, Math.max(z.x0, x)); y = Math.min(z.y1, Math.max(z.y0, y)); if (clash(x, y)) { const r = yes.current!.getBoundingClientRect(); const below = r.bottom + 20; y = below <= z.y1 ? below : Math.max(z.y0, r.top - z.h - 20); } return { x, y }; }, [zone, clash, yes]);
  const home = useCallback(() => { const r = yes.current!.getBoundingClientRect(); const z = zone(); return innerWidth >= 640 ? safe(r.right + 22, r.top + (r.height - z.h) / 2) : safe((z.W - z.w) / 2, r.bottom + 24); }, [yes, zone, safe]);
  /** straight-line hops must not pass over YES: go round it when needed */
  const hop = useCallback(async (to: { x: number; y: number }, dur: number) => { const p = safe(to.x, to.y); const from = pos.current; pos.current = p; if (reduced) { await animate(ref.current!, { opacity: 0 }, { duration: 0.12 }); await animate(ref.current!, p, { duration: 0 }); await animate(ref.current!, { opacity: 1 }, { duration: 0.2 }); return; } const free = (m: P2, n: P2) => { for (let i = 0; i <= 24; i++) if (clash(m.x + ((n.x - m.x) * i) / 24, m.y + ((n.y - m.y) * i) / 24, 8)) return false; return true; };
    if (!free(from, p)) { const r = yes.current!.getBoundingClientRect(); const z = zone(); const L = r.left - z.w - 20; const Rr = r.right + 20; const U = r.top - z.h - 20; const D = r.bottom + 20; const corners = [{ x: L, y: D }, { x: Rr, y: D }, { x: L, y: U }, { x: Rr, y: U }].filter((q) => q.x >= z.x0 && q.x <= z.x1 && q.y >= z.y0 && q.y <= z.y1); const one = corners.find((q) => free(from, q) && free(q, p)); const two = one ? [one] : corners.flatMap((q) => corners.filter((w) => w !== q && free(from, q) && free(q, w) && free(w, p)).map((w) => [q, w]))[0]; if (two) for (const q of two) await animate(ref.current!, q, { duration: dur * 0.5, ease: 'easeInOut' }); else { await animate(ref.current!, { opacity: 0 }, { duration: 0.1 }); await animate(ref.current!, p, { duration: 0 }); await animate(ref.current!, { opacity: 1 }, { duration: 0.15 }); return; } }
    await animate(ref.current!, { x: p.x, y: p.y }, { duration: dur, ease: [0.2, 0.9, 0.3, 1] }); }, [animate, ref, reduced, safe, clash, zone, yes]);

  useEffect(() => { alive.current = true; const place = () => { const p = tired ? safe(1e4, 1e4) : home(); pos.current = p; void animate(ref.current!, p, { duration: 0 }); setShow(true); }; const id = requestAnimationFrame(place); addEventListener('resize', place); return () => { alive.current = false; cancelAnimationFrame(id); removeEventListener('resize', place); }; }, [home, safe, animate, ref, tired]);
  useEffect(() => () => clearTimeout(clear.current), []);

  const say = (list: readonly string[]) => { let i = Math.floor(Math.random() * list.length); if (list[i] === msgRef.current) i = (i + 1) % list.length; msgRef.current = list[i]; onSay(list[i]); clearTimeout(clear.current); clear.current = window.setTimeout(() => onSay(null), 2600); };
  const msgRef = useRef<string>('');

  async function react(from: 'mouse' | 'touch' | 'key', at?: { x: number; y: number }) {
    if (busy.current || !ref.current) return; busy.current = true; const b = ref.current;
    if (tired) { say(INVITE.tired); sfx('tap'); if (!reduced) await animate(b, { rotate: [0, -7, 6, 0], scaleY: [1, 0.86, 1] }, { duration: 0.7 }); busy.current = false; return; }
    const n = ++count.current; say(INVITE.replies); const z = zone(); const still = from === 'key';
    if (n === 1) { sfx('swoosh'); if (!still) { const c = pos.current.x + z.w / 2; const away = (at?.x ?? c) >= c ? -1 : 1; let x = pos.current.x + away * 96; if (x < z.x0 || x > z.x1 || clash(x, pos.current.y)) x = pos.current.x - away * 96; await hop({ x, y: pos.current.y + (clash(x, pos.current.y) ? 70 : 0) }, 0.4); } else await wobble(b); }
    else if (n === 2) { sfx('boing'); if (!still) await hop(away2(z), 0.55); else await wobble(b); }
    else if (n === 3) { ambience('dance'); await floor(still); await dance(b, 2); if (alive.current) ambience('night'); }
    else if (n === 4) { sfx('swoosh'); if (!still) await hop(away2(z), 0.4); await meltdown(b); }
    else { await video(b, still); }
    busy.current = false;
  }
  const away2 = (z: ReturnType<typeof zone>) => { let best = { x: z.x0, y: z.y1 }; let d = -1; for (let i = 0; i < 24; i++) { const c = { x: z.x0 + Math.random() * (z.x1 - z.x0), y: z.y0 + Math.random() * (z.y1 - z.y0) }; const r = text.current?.getBoundingClientRect(); if (clash(c.x, c.y, 26) || (r && c.x < r.right && c.x + z.w > r.left && c.y < r.bottom && c.y + z.h > r.top)) continue; const q = Math.hypot(c.x - pos.current.x, c.y - pos.current.y); if (q > d) { d = q; best = c; } } return best; };
  const wobble = (b: Element) => (reduced ? animate(b, { opacity: [1, 0.5, 1] }, { duration: 0.4 }) : animate(b, { rotate: [0, -8, 8, -4, 0] }, { duration: 0.5 }));
  /** find a clear patch of floor for a routine */
  const floor = async (still: boolean) => { if (still && count.current < 5) return; const z = zone(); const r = yes.current!.getBoundingClientRect(); const y = r.bottom + 60 + z.h < z.H - 20 ? Math.min(z.y1 - 6, r.bottom + 78) : z.y1; await hop({ x: (z.W - z.w) / 2, y }, 0.45); };
  async function dance(b: Element, bars: number) {
    if (reduced) { await animate(b, { opacity: [1, 0.6, 1, 0.6, 1] }, { duration: 1.4 }); return; } const z = zone(); const c = pos.current; const reach = Math.min(78, c.x - z.x0, z.x1 - c.x); const L = clash(c.x - reach, c.y - 14, 2) ? 0 : reach; const R = clash(c.x + reach, c.y - 14, 2) ? 0 : reach;
    for (let i = 0; i < bars && alive.current; i++) await animate(b, { x: [c.x, c.x - L, c.x - L * 0.5, c.x + R * 0.5, c.x + R, c.x], y: [c.y, c.y - 10, c.y, c.y - 10, c.y, c.y], rotate: [0, -14, 8, -8, 14, 0], scaleY: [1, 0.8, 1.14, 0.8, 1.14, 1], scaleX: [1, 1.14, 0.92, 1.14, 0.92, 1] }, { duration: 1.44, ease: 'easeInOut' });
  }
  async function meltdown(b: Element) { if (reduced) return void (await animate(b, { opacity: [1, 0.3, 1, 0.3, 1] }, { duration: 1.6 })); sfx('boing'); await animate(b, { rotate: [0, 360, 720], scale: [1, 0.55, 1] }, { duration: 1 }); await animate(b, { scale: [1, 0.45, 1.16, 0.7, 1.1, 1], rotate: [0, -12, 12, -16, 10, 0] }, { duration: 1.1 }); await animate(b, { skewX: [0, 16, -16, 12, -8, 0], scaleY: [1, 0.7, 1.15, 0.85, 1.05, 1] }, { duration: 0.9 }); }
  const [stage, setStage] = useState(false);
  async function video(b: Element, still: boolean) {
    await floor(still); setStage(true); ambience('dance'); const go = async (k: Parameters<typeof animate>[1], d: number) => { if (alive.current) await animate(b, k as never, { duration: d, ease: 'easeInOut' }); };
    if (reduced) { await go({ opacity: [1, 0.55, 1, 0.55, 1] }, 3); } else {
      const c = pos.current; await dance(b, 1); await go({ y: [c.y, c.y - 12, c.y, c.y - 12, c.y], scaleY: [1, 1.2, 0.72, 1.2, 1], scaleX: [1, 0.9, 1.18, 0.9, 1] }, 0.96); await go({ rotate: [0, 360, 720, 1080], scale: [1, 0.86, 1.08, 1] }, 1.3); await dance(b, 1); await go({ rotate: [0, -20], scale: [1, 1.1], skewX: [0, -12] }, 0.2); await new Promise((r) => setTimeout(r, 750)); await go({ rotate: [-20, 0], scale: [1.1, 1], skewX: [-12, 0] }, 0.25);
      await go({ rotateX: [0, 62, 62, 0], y: [c.y, c.y + 5, c.y + 5, c.y] }, 1.5);
    }
    if (!alive.current) return; ambience('night'); setStage(false); onSay(null); await hop({ x: 1e4, y: 1e4 }, 0.9); if (!reduced) void animate(b, { rotate: 5, scaleY: 0.92 }, { duration: 0.5 }); setTired(true); say(INVITE.tired);
  }
  const spot = pos.current;
  return (
    <>
      <AnimatePresence>{stage && <motion.div aria-hidden className="pointer-events-none fixed inset-0 z-10" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} style={{ background: `radial-gradient(ellipse 170px 95px at ${spot.x + 60}px ${spot.y + 26}px, #ffe7b03d 0 60%, #04081299 100%)` }} />}</AnimatePresence>
      <AnimatePresence>{stage && <motion.p className="shade pointer-events-none fixed inset-x-0 top-[max(4.2rem,9vh)] z-20 px-4 text-center font-serif text-2xl italic text-gold" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>{INVITE.finale}</motion.p>}</AnimatePresence>
      <button ref={ref} type="button" className="btn btn-line fixed top-0 left-0 z-20 !px-6" style={{ opacity: show ? 1 : 0, transformPerspective: 500 } as React.CSSProperties}
        onPointerEnter={(e) => { if (e.pointerType === 'mouse' && !tired) void react('mouse', { x: e.clientX, y: e.clientY }); }}
        onClick={(e) => { if (e.detail === 0) void react('key'); else void react(matchMedia('(hover: hover)').matches ? 'mouse' : 'touch', { x: e.clientX, y: e.clientY }); }}>{INVITE.no}</button>
    </>
  );
}
