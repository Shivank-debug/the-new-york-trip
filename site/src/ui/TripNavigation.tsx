import { useEffect, useRef } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { BookOpen, Check, ChevronLeft, ChevronRight, Volume2, VolumeX, X } from 'lucide-react';
import { BOOTH, BRIDGE, CAFE, CAMEO, COMMON, JOURNAL, PAINTER, PARK, SKYLINE, SQUARE, STOPS, type StopId } from '../content';
import { sfx, wake } from '../lib/audio';
import { useStage } from '../lib/story';
import { STOP_ORDER, useTrip } from '../state';

const NAME: Record<StopId, string> = { bridge: BRIDGE.souvenirName, park: PARK.souvenirName, painter: PAINTER.souvenirName, square: SQUARE.souvenirName, booth: BOOTH.souvenirName, cafe: CAFE.souvenirName, skyline: SKYLINE.souvenirName };
export function SoundControl() {
  const { muted, set } = useTrip(); const label = muted ? COMMON.unmute : COMMON.mute;
  return <button className="fixed top-[max(.8rem,env(safe-area-inset-top))] right-[max(.8rem,env(safe-area-inset-right))] z-50 grid h-12 w-12 place-items-center rounded-full bg-navy/70 text-cream hover:bg-navy-2" aria-label={label} title={label} onClick={() => { wake(); set({ muted: !muted }); }}>{muted ? <VolumeX size={21} aria-hidden /> : <Volume2 size={21} aria-hidden />}</button>;
}

export function TripNavigation() {
  const { save, set, stop: at, going, travel, onward } = useTrip(); const stop = going ?? at; const busy = useStage((s) => s.bridge === 'shot1' || s.bridge === 'shot2' || (stop === 'booth' && ['pose', 'count', 'look', 'develop'].includes(s.step))); const i = STOP_ORDER.indexOf(stop); const from = useRef<number | null>(null); const swiped = useRef(false);
  const open = () => { if (swiped.current) { swiped.current = false; return; } sfx('paper'); set({ journal: true }); }; const go = (d: number) => { if (d < 0 && i === 0) return; sfx('swoosh'); if (d > 0) onward(); else travel(STOP_ORDER[i - 1]); };
  // left and right arrows change stop, unless they already mean something where the focus is
  useEffect(() => { const k = (e: KeyboardEvent) => { if ((e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') || e.altKey || e.ctrlKey || e.metaKey || useTrip.getState().journal || (e.target as HTMLElement).closest?.('input,[role=tablist]')) return; go(e.key === 'ArrowRight' ? 1 : -1); }; addEventListener('keydown', k); return () => removeEventListener('keydown', k); }); // eslint-disable-line
  if (busy) return null; const arrow = 'pointer-events-auto grid h-13 w-12 shrink-0 place-items-center text-soft hover:text-gold disabled:opacity-30';
  return (
    <nav aria-label={JOURNAL.title} className="pointer-events-none fixed z-30 max-lg:inset-x-0 max-lg:bottom-0 max-lg:px-3 max-lg:pb-[max(.75rem,env(safe-area-inset-bottom))] lg:top-1/2 lg:left-5 lg:-translate-y-1/2">
      <div className="pointer-events-auto flex touch-none items-center rounded-2xl bg-navy/85 text-soft lg:hidden" onPointerDown={(e) => { from.current = e.clientX; swiped.current = false; }} onPointerUp={(e) => { const d = e.clientX - (from.current ?? e.clientX); from.current = null; if (Math.abs(d) > 44) { swiped.current = true; setTimeout(() => (swiped.current = false), 80); go(d < 0 ? 1 : -1); } }}>
        <button className={arrow} aria-label={JOURNAL.previous} disabled={i === 0} onClick={() => !swiped.current && go(-1)}><ChevronLeft aria-hidden /></button>
        <button onClick={open} aria-label={JOURNAL.open} className="flex min-h-13 min-w-0 flex-1 items-center justify-center gap-3"><BookOpen size={19} aria-hidden className="shrink-0 text-gold" /><span className="truncate font-serif text-lg">{STOPS[i].name}</span><span className="flex gap-1 max-[340px]:hidden" aria-hidden>{STOPS.map((s) => <i key={s.id} className={`h-1.5 rounded-full ${s.id === stop ? 'w-4 bg-gold' : save.stamps.includes(s.id) ? 'w-1.5 bg-gold/70' : 'w-1.5 bg-cream/35'}`} />)}</span></button>
        <button className={arrow} aria-label={JOURNAL.forward} onClick={() => !swiped.current && go(1)}><ChevronRight aria-hidden /></button>
      </div>
      <div className="pointer-events-auto hidden flex-col gap-1 rounded-2xl bg-navy/80 p-3 text-soft lg:flex"><button onClick={open} className="mb-1 flex min-h-11 items-center gap-2 rounded-lg px-3 font-serif text-lg hover:bg-navy-2"><BookOpen size={18} aria-hidden className="text-gold" />{JOURNAL.title}</button><ol>{STOPS.map((s) => <li key={s.id}><button aria-current={s.id === stop ? 'step' : undefined} onClick={() => { sfx('swoosh'); travel(s.id); }} className={`flex min-h-10 w-full items-center gap-3 rounded-lg px-3 text-left text-sm hover:bg-navy-2 ${s.id === stop ? 'font-semibold text-gold' : 'text-soft/85'}`}><span className="tabular-nums">{s.no}</span>{s.name}{save.stamps.includes(s.id) && <Check size={15} aria-label={JOURNAL.collected} className="ml-auto" />}</button></li>)}</ol><div className="mt-1 flex justify-between border-t border-cream/15 pt-1"><button className={arrow} aria-label={JOURNAL.previous} disabled={i === 0} onClick={() => go(-1)}><ChevronLeft aria-hidden /></button><button className={arrow} aria-label={JOURNAL.forward} onClick={() => go(1)}><ChevronRight aria-hidden /></button></div></div>
    </nav>
  );
}

const Bird = () => <svg aria-hidden viewBox="0 0 64 56" className="h-14 w-16"><path d="M8 34C8 20 22 14 34 18c3-9 16-10 17 1l6 3-6 3c1 14-10 21-24 20L4 48Z" fill="#8a93a0" /><path d="M16 34c8-9 20-9 26-2-6 10-18 12-26 2Z" fill="#5d6673" /><path d="M36 21q7 6 14 3l-1 6q-8 3-14-3Z" fill="#4f8a78" /><circle cx="45" cy="17" r="2.2" fill="#d2551e" /><path d="M26 45v8M33 45v8" stroke="#c4594e" strokeWidth="2.4" /></svg>;
export function TravelJournal() {
  const { journal, set, save, stop, phase, travel, reduced } = useTrip(); const box = useRef<HTMLDivElement>(null); const close = () => set({ journal: false }); const all = save.found.length >= 3;
  useEffect(() => { if (!journal) return; const back = document.activeElement as HTMLElement | null; box.current?.focus(); const k = (e: KeyboardEvent) => { if (e.key === 'Escape') close(); if (e.key === 'Tab') { const f = [...box.current!.querySelectorAll<HTMLElement>('button')]; const a = f[0]; const z = f[f.length - 1]; if (e.shiftKey && (document.activeElement === a || document.activeElement === box.current)) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } } }; addEventListener('keydown', k); return () => { removeEventListener('keydown', k); back?.focus(); }; }, [journal]); // eslint-disable-line
  return (
    <AnimatePresence>
      {journal && (
        <motion.div className="fixed inset-0 z-[60] flex items-end justify-center bg-navy/70 lg:items-center" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={close}>
          <motion.div ref={box} tabIndex={-1} role="dialog" aria-modal="true" aria-label={JOURNAL.title} initial={{ y: 80 }} animate={{ y: 0 }} exit={{ y: 80 }} transition={{ type: 'spring', stiffness: 260, damping: 28 }} onClick={(e) => e.stopPropagation()} className="paper max-h-[88dvh] w-full max-w-4xl overflow-y-auto rounded-t-2xl p-6 !outline-none sm:p-9 lg:rounded-md">
            <div className="mb-3 flex items-center justify-between"><h2 className="text-3xl">{JOURNAL.title}</h2><button onClick={close} aria-label={JOURNAL.close} className="grid h-12 w-12 place-items-center rounded-full hover:bg-ink/10"><X aria-hidden /></button></div>
            <ol className="grid gap-x-10 sm:grid-cols-2">
              {STOPS.map((s, i) => { const got = save.stamps.includes(s.id); const pic = save.souvenirs[s.id]; return (
                <li key={s.id} className="flex items-center gap-4 border-b border-ink/15 py-4">
                  {got && pic ? <img src={pic} alt={NAME[s.id]} className={`max-h-32 w-28 shrink-0 object-contain drop-shadow-md ${i % 2 ? 'rotate-2' : '-rotate-3'}`} /> : <span className="grid h-[4.6rem] w-28 shrink-0 place-items-center border-2 border-dashed border-ink/25 font-serif text-2xl text-ink/55">{s.no}</span>}
                  <div className="min-w-0 flex-1"><p className="font-serif text-xl leading-tight">{s.name}</p><p className="text-sm text-ink/75">{got ? NAME[s.id] : JOURNAL.empty}</p><button aria-label={`${JOURNAL.visit}: ${s.name}`} aria-current={phase === 'trip' && s.id === stop ? 'step' : undefined} className="mt-1 min-h-11 pr-4 text-sm font-semibold text-wine underline underline-offset-4" onClick={() => { sfx('swoosh'); travel(s.id); }}>{JOURNAL.visit}</button></div>
                </li>); })}
              <li className="flex items-center gap-4 py-4"><div className="flex w-28 shrink-0 items-end justify-center gap-1" aria-hidden>{all ? <><motion.span animate={reduced ? {} : { rotate: [-14, 14, -14], y: [0, -8, 0, -8, 0] }} transition={{ duration: 1, repeat: Infinity }} className="rounded-full bg-navy px-2 py-1 text-xs font-semibold text-soft">{CAMEO.text}</motion.span><motion.span animate={reduced ? {} : { rotate: [10, -10, 10], y: [0, -6, 0, -6, 0] }} transition={{ duration: 1, repeat: Infinity }}><Bird /></motion.span></> : [0, 1, 2].map((n) => <span key={n} className={`rounded-full px-2 py-1 text-[.65rem] font-semibold ${n < save.found.length ? 'bg-navy text-soft' : 'border border-dashed border-ink/35 text-ink/45'}`}>{n < save.found.length ? 'NO' : '?'}</span>)}</div><div className="min-w-0 flex-1"><p className="font-serif text-xl leading-tight">{JOURNAL.secret}: {Math.min(3, save.found.length)}/3</p><p className="text-sm text-ink/75">{all ? JOURNAL.secretDone : JOURNAL.secretHint}</p></div></li>
            </ol>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
