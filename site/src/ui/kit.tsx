import { useEffect, useRef, useState, type ReactNode } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Download } from 'lucide-react';
import { CAMEO, COMMON, BRIDGE, STOPS, type StopId } from '../content';
import { sfx } from '../lib/audio';
import { save, small, stock } from '../lib/keepsakes';
import { anchors, useStage } from '../lib/story';
import { useTrip } from '../state';
import { SpeechBubble } from './SpeechBubble';

export const LOW = 'max-lg:!pb-[max(5.6rem,calc(env(safe-area-inset-bottom)+4.9rem))]';
/** name of the stop, then its line of text, then out of the way */
export function useTitle() { const step = useStage((s) => s.step); const [title, setTitle] = useState(true); useEffect(() => { if (step !== 'arrive') { setTitle(false); return; } const t = setTimeout(() => setTitle(false), 6000); return () => clearTimeout(t); }, [step]); return [title && step === 'arrive', () => setTitle(false)] as const; }
export function StopTitle({ show, id, text }: { show: boolean; id: StopId; text: string }) {
  return (
    <>
      <div aria-hidden className="pointer-events-none absolute inset-0" style={{ background: 'radial-gradient(120% 100% at 50% 45%, #0000 58%, #0a0a1466 100%)' }} />
      <AnimatePresence>{show && <motion.div key="g" aria-hidden exit={{ opacity: 0 }} className="pointer-events-none absolute inset-x-0 top-0 h-[48vh] bg-gradient-to-b from-[#120d12b8] to-transparent" />}
        {show && <motion.div key="t" initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.7 }} className="shade pointer-events-none absolute inset-x-0 top-[max(4.6rem,11vh)] mx-auto max-w-2xl px-6 text-center"><h1 className="text-[clamp(2.3rem,7vw,4.4rem)] leading-none text-soft">{STOPS.find((s) => s.id === id)!.name}</h1><p className="mx-auto mt-4 max-w-[34rem] text-[clamp(1.02rem,2.2vw,1.2rem)] leading-relaxed text-soft">{text}</p></motion.div>}</AnimatePresence>
      <SpeechBubble />
    </>
  );
}
export const SkipHere = ({ on }: { on: () => void }) => <button className="btn btn-line absolute z-20 !min-h-11 !px-5 text-sm max-lg:top-[max(.9rem,env(safe-area-inset-top))] max-lg:left-4 lg:right-4 lg:bottom-6" onClick={(e) => { e.stopPropagation(); sfx('tap'); useStage.getState().set({ line: null }); on(); }}>{COMMON.skip}</button>;
/** one place for the main action of a stop */
export function Dock({ hint, children }: { hint?: string; children?: ReactNode }) { return <div className={`safe pointer-events-none absolute inset-x-0 bottom-0 z-20 flex flex-col items-center gap-3 ${LOW}`}>{hint && <motion.p initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="rounded-full bg-navy/80 px-5 py-2 text-center text-[.95rem] text-soft">{hint}</motion.p>}{children && <div className="pointer-events-auto flex flex-wrap items-center justify-center gap-3" onClick={(e) => e.stopPropagation()} onPointerDown={(e) => e.stopPropagation()}>{children}</div>}</div>; }
export function Flash({ n }: { n: number }) { const reduced = useTrip((s) => s.reduced); return n > 0 ? <motion.div key={n} aria-hidden className="pointer-events-none absolute inset-0 z-30 bg-soft" initial={{ opacity: reduced ? 0.3 : 0.75 }} animate={{ opacity: 0 }} transition={{ duration: reduced ? 1.1 : 0.7 }} /> : null; }
/** ignores a press that began before the sheet opened, such as the end of a long hold */
export function Sheet({ children, label }: { children: ReactNode; label: string }) { const box = useRef<HTMLDivElement>(null); const fresh = useRef(false); useEffect(() => { if (!box.current?.contains(document.activeElement)) box.current?.focus(); }, []); return <motion.div ref={box} onPointerDownCapture={() => { fresh.current = true; }} onClickCapture={(e) => { if (e.detail > 0 && !fresh.current) { e.stopPropagation(); e.preventDefault(); } }} tabIndex={-1} role="dialog" aria-label={label} className="absolute inset-0 z-40 flex flex-col items-center justify-center gap-5 bg-navy/70 px-4 py-[max(1rem,env(safe-area-inset-top))] !outline-none" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={(e) => e.stopPropagation()} onPointerDown={(e) => e.stopPropagation()}>{children}</motion.div>; }

/** a button pinned to something in the 3D scene, kept on screen */
export function Pinned({ id, spot, size = 56, clamp = true, children, ...p }: { id: string; spot: [number, number]; size?: number; clamp?: boolean; children: ReactNode; label: string; on: () => void; className?: string }) {
  const el = useRef<HTMLButtonElement>(null);
  useEffect(() => { let f = 0; const go = () => { const b = el.current; const a = anchors[id]; if (b) { let x = a?.on ? a.x : innerWidth * spot[0]; let y = a?.on ? a.y : innerHeight * spot[1]; const m = size / 2 + 8; const off = x < 0 || x > innerWidth || y < 0 || y > innerHeight; if (clamp) { x = Math.min(innerWidth - m, Math.max(m, x)); y = Math.min(innerHeight - m - 80, Math.max(m + 56, y)); } b.style.transform = `translate(${x - size / 2}px,${y - size / 2}px)`; b.style.visibility = !clamp && off ? 'hidden' : 'visible'; } f = requestAnimationFrame(go); }; go(); return () => cancelAnimationFrame(f); }, [id, size, clamp]); // eslint-disable-line
  return <button ref={el} aria-label={p.label} title={p.label} style={{ width: size, height: size }} className={`absolute top-0 left-0 z-[15] grid place-items-center ${p.className ?? ''}`} onPointerDown={(e) => e.stopPropagation()} onClick={(e) => { e.stopPropagation(); p.on(); }}>{children}</button>;
}
export const Glow = ({ big = false }: { big?: boolean }) => <span aria-hidden className={`pin ${big ? 'pin-big' : ''}`} />;

/** the NO button got onto the plane as well */
export function Cameo({ id, spot }: { id: StopId; spot: [number, number] }) {
  const { save: s, found, reduced } = useTrip(); const hello = useStage((q) => q.step === 'arrive'); const had = useRef(s.found.includes(id)); const [say, setSay] = useState(''); const [gone, setGone] = useState(false); if (had.current || gone || hello) return null;
  const hit = () => { if (say) return; sfx('boing'); setSay(CAMEO.caught[Math.min(2, s.found.length)]); found(id); setTimeout(() => setGone(true), 2400); };
  return <Pinned id="cameo" spot={spot} size={64} clamp={false} label={CAMEO.label} on={hit}><motion.span animate={say ? (reduced ? { opacity: [1, 1, 0] } : { y: [0, -34, -10, -60], rotate: [0, -20, 16, 200], scale: [1, 1.25, 1.1, 0.2], opacity: [1, 1, 1, 0] }) : reduced ? {} : { rotate: [-7, 7, -7], y: [0, -3, 0] }} transition={say ? { duration: 2.3, times: reduced ? [0, 0.8, 1] : [0, 0.15, 0.7, 1] } : { duration: 1.1, repeat: Infinity }} className="rounded-full border border-cream/60 bg-navy/90 px-3 py-1 text-xs font-semibold whitespace-nowrap text-soft shadow-lg">{CAMEO.text}</motion.span>{say && <span role="status" className="absolute top-full rounded-lg bg-soft px-3 py-1 text-sm whitespace-nowrap text-ink">{say}</span>}</Pinned>;
}

/** stamps the passport, puts the souvenir in the journal and offers the way on */
export function Souvenir({ id, art, name, alt, file, fileLabel }: { id: StopId; art: HTMLCanvasElement | string | null; name: string; alt: string; file: string; fileLabel: string }) {
  const { stamp, onward } = useTrip(); const [url, setUrl] = useState(''); const full = useRef<HTMLCanvasElement | string | null>(null);
  useEffect(() => { let ok = true; sfx('stamp'); stamp(id); void (async () => { try { const a = art ?? (await stock(id)); full.current = a; const u = await small(a, id === 'booth' ? 1300 : 620); if (ok) { setUrl(u); stamp(id, u); } } catch { /* the stamp is still theirs */ } })(); return () => { ok = false; }; }, []); // eslint-disable-line
  const get = async () => { sfx('tap'); const a = full.current; if (!a) return; if (typeof a !== 'string') return save(a, file); const { picture } = await import('../lib/keepsakes'); const i = await picture(a); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d')!.drawImage(i, 0, 0); save(c, file); };
  return (
    <motion.section aria-label={BRIDGE.souvenir} initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} onClick={(e) => e.stopPropagation()} className="absolute inset-x-4 bottom-[max(5.4rem,calc(env(safe-area-inset-bottom)+4.8rem))] z-30 mx-auto flex max-w-md items-center gap-4 rounded-2xl bg-navy/90 p-4 text-soft lg:right-8 lg:bottom-8 lg:left-auto">
      {url ? <img src={url} alt={alt} className="max-h-36 w-24 -rotate-3 object-contain" /> : <span className="h-28 w-24" />}
      <div className="min-w-0 flex-1"><p className="text-sm text-gold">{BRIDGE.souvenir}</p><p className="font-serif text-xl leading-tight">{name}</p><div className="mt-3 flex flex-wrap gap-2"><button className="btn btn-gold !min-h-11 !px-5 text-sm" onClick={() => { sfx('tap'); onward(); }}>{COMMON.continue}</button><button className="btn btn-line !min-h-11 !px-4 text-sm" onClick={() => void get()}><Download size={17} aria-hidden />{fileLabel}</button></div></div>
    </motion.section>
  );
}
