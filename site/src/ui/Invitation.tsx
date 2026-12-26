import { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { INVITE, YES } from '../content';
import { ambience, sfx } from '../lib/audio';
import { useTrip } from '../state';
import { DancingNoButton } from './DancingNoButton';

export function InvitationScene() {
  const next = useTrip((s) => s.next); const yes = useRef<HTMLButtonElement>(null); const text = useRef<HTMLDivElement>(null); const [msg, setMsg] = useState<string | null>(null);
  const go = () => { sfx('yes'); ambience('night'); next(); };
  return (
    <div className="stage safe flex flex-col items-center justify-center pb-[22vh] text-center">
      <div ref={text} className="flex flex-col items-center">
        <p aria-live="polite" className="mb-4 min-h-8 text-[1.05rem] text-gold">{msg}</p>
        <motion.h1 initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.9 }} className="max-w-[15ch] text-[clamp(2.2rem,7.2vw,4.7rem)] leading-[1.06] text-cream">{INVITE.question}</motion.h1>
      </div>
      <button ref={yes} onClick={go} className="btn btn-gold yes relative z-30 mt-10 !min-h-14 !px-8 text-lg">{INVITE.yes}</button>
      <DancingNoButton yes={yes} text={text} onSay={setMsg} />
    </div>
  );
}

/** gold confetti, paper planes and tiny boarding passes */
function Confetti() {
  const ref = useRef<HTMLCanvasElement>(null); const reduced = useTrip((s) => s.reduced);
  useEffect(() => {
    const e = ref.current!; const c = e.getContext('2d')!; const D = Math.min(2, devicePixelRatio); const W = (e.width = innerWidth * D); const H = (e.height = innerHeight * D); if (reduced) return;
    const P = Array.from({ length: Math.min(190, innerWidth / 4 + 90) }, (_, i) => ({ x: W * (0.5 + (Math.random() - 0.5) * 0.2), y: H * 0.62, vx: (Math.random() - 0.5) * W * 1.15, vy: -H * (0.55 + Math.random() * 0.95), r: Math.random() * 6, w: (Math.random() - 0.5) * 9, k: i % 11 === 0 ? 'plane' : i % 13 === 0 ? 'pass' : 'bit', s: (5 + Math.random() * 6) * D, c: ['#d9b878', '#f0d9a6', '#b98f47', '#fffaf0', '#8c2438'][i % 5] }));
    let id = 0; let t0 = 0; const f = (t: number) => { const dt = Math.min(0.033, (t - (t0 || t)) / 1000); t0 = t; c.clearRect(0, 0, W, H); let live = false; for (const p of P) { p.vy += H * 1.05 * dt; p.vx *= 1 - 1.3 * dt; p.vy *= 1 - 0.9 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.w * dt; if (p.y > H + 60) continue; live = true; c.save(); c.translate(p.x, p.y); c.fillStyle = p.c; if (p.k === 'plane') { c.rotate(Math.atan2(p.vy, p.vx)); const s = p.s * 2.6; c.fillStyle = '#fffaf0'; c.beginPath(); c.moveTo(s, 0); c.lineTo(-s, -s * 0.6); c.lineTo(-s * 0.55, 0); c.fill(); c.fillStyle = '#d8cbb0'; c.beginPath(); c.moveTo(s, 0); c.lineTo(-s, s * 0.6); c.lineTo(-s * 0.55, 0); c.fill(); } else if (p.k === 'pass') { c.rotate(p.r); const s = p.s * 2.2; c.fillStyle = '#f6eddc'; c.fillRect(-s, -s * 0.45, s * 2, s * 0.9); c.fillStyle = '#6d1a2c'; c.fillRect(-s, -s * 0.45, s * 0.4, s * 0.9); } else { c.rotate(p.r); c.scale(1, Math.cos(p.r * 1.7)); c.fillRect(-p.s / 2, -p.s / 3, p.s, p.s * 0.66); } c.restore(); } if (live) id = requestAnimationFrame(f); };
    const w = setTimeout(() => (id = requestAnimationFrame(f)), 500); return () => { clearTimeout(w); cancelAnimationFrame(id); };
  }, [reduced]);
  return <canvas ref={ref} aria-hidden className="pointer-events-none absolute inset-0 h-full w-full" />;
}

function BoardingPass({ name, seat, note, delay }: { name: string; seat: string; note: string; delay: number }) {
  const reduced = useTrip((s) => s.reduced);
  return (
    <motion.div className="w-full overflow-hidden" initial={reduced ? { opacity: 0 } : { height: 0 }} animate={reduced ? { opacity: 1 } : { height: 'auto' }} transition={{ delay, duration: reduced ? 0.3 : 0.95, ease: 'linear' }}>
      <div className="paper mb-3 flex text-left !shadow-none">
        <div className="flex-1 p-4 sm:p-5"><p className="flex justify-between font-sans text-xs font-semibold text-wine"><span>{YES.passFlight}</span><span>{YES.passGate}</span></p><p className="mt-2 font-serif text-xl leading-tight sm:text-2xl">{name} — SEAT {seat}</p><p className="font-sans text-sm font-semibold text-ink/80">{note}</p><p className="mt-2 font-sans text-sm text-ink/80">{YES.passFrom} → {YES.passTo}</p></div>
        <div className="flex w-[4.6rem] flex-col items-center justify-center border-l-2 border-dashed border-ink/25 bg-wine text-cream"><span className="font-serif text-3xl">{seat}</span><span aria-hidden className="mt-2 h-7 w-10" style={{ background: 'repeating-linear-gradient(90deg,#f6eddc 0 2px,#0000 2px 4px,#f6eddc 4px 5px,#0000 5px 8px)' }} /></div>
      </div>
    </motion.div>
  );
}
export function YesCelebration() {
  const next = useTrip((s) => s.next); const [k, setK] = useState(0);
  useEffect(() => { const a = setTimeout(() => setK(1), 500); const b = setTimeout(() => setK(2), 2500); const c = setTimeout(() => sfx('print'), 3000); const d = setTimeout(() => sfx('print'), 4100); const e = setTimeout(() => setK(3), 5300); return () => [a, b, c, d, e].forEach(clearTimeout); }, []);
  return (
    <div className="stage safe flex flex-col items-center justify-center overflow-y-auto text-center">
      <Confetti />
      <AnimatePresence mode="popLayout">
        {k === 1 && <motion.h1 key="a" initial={{ scale: 0.6, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ opacity: 0, y: -30 }} transition={{ type: 'spring', stiffness: 240, damping: 15 }} className="text-[clamp(2.4rem,8vw,5.2rem)] leading-[1.05] text-gold">{YES.shout}</motion.h1>}
        {k >= 2 && <motion.div key="b" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="relative z-10 flex w-full max-w-md flex-col items-center"><h1 className="mb-7 text-[clamp(1.6rem,4.6vw,2.5rem)] leading-tight text-cream">{YES.settle}</h1><div className="mb-3 h-2 w-[104%] rounded-full bg-[#060b17] shadow-[0_1px_0_#ffffff26]" aria-hidden />{YES.passes.map((p, i) => <BoardingPass key={p.seat} {...p} delay={0.5 + i * 1.1} />)}<motion.button initial={false} animate={{ opacity: k >= 3 ? 1 : 0 }} disabled={k < 3} className="btn btn-gold mt-4" onClick={() => { sfx('tap'); next(); }}>{YES.board}</motion.button></motion.div>}
      </AnimatePresence>
    </div>
  );
}
