import { useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { BookOpen, Download, Plane } from 'lucide-react';
import { BOOTH, FINAL, STOPS, type StopId } from '../content';
import { ambience, sfx } from '../lib/audio';
import { save as keep, small, stock, stockPhotos, strip } from '../lib/keepsakes';
import { useTrip } from '../state';
import { SpeechBubble, useDialogue } from './SpeechBubble';
import { SkipHere } from './kit';

/** Every souvenir, with a stand-in for any stop that was skipped. */
export function useKeepsakes() {
  const own = useTrip((s) => s.save.souvenirs); const [extra, setExtra] = useState<Record<string, string>>({});
  useEffect(() => { let ok = true; void (async () => { for (const s of STOPS) if (!own[s.id]) try { const u = await small(await stock(s.id)); if (ok) setExtra((e) => ({ ...e, [s.id]: u })); } catch { /* the page simply stays blank */ } })(); return () => { ok = false; }; }, []); // eslint-disable-line
  return (id: StopId) => own[id] ?? extra[id];
}
export function FinalOverlay() {
  const { set, travel, save, reduced } = useTrip(); const [step, setStep] = useState<'look' | 'talk' | 'book' | 'words'>('look'); const [page, setPage] = useState(0); const art = useKeepsakes(); useEffect(() => { ambience('night'); return () => ambience(null); }, []);
  useEffect(() => { if (step !== 'look') return; const t = setTimeout(() => setStep('talk'), 2600); return () => clearTimeout(t); }, [step]);
  const adv = useDialogue(step === 'talk' ? FINAL.lines : null, () => setStep('book'));
  useEffect(() => { if (step !== 'book') return; const t = setTimeout(() => { if (page >= STOPS.length) setStep('words'); else { sfx('paper'); setPage(page + 1); } }, page ? 1050 : 1500); return () => clearTimeout(t); }, [step, page]);
  const getStrip = async () => { sfx('print'); const s = save.souvenirs.booth; if (s) { const { picture } = await import('../lib/keepsakes'); const i = await picture(s); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d')!.drawImage(i, 0, 0); keep(c, BOOTH.file); } else keep(await strip(stockPhotos(), 'warm'), BOOTH.file); };
  const P = (d: number) => ({ initial: { opacity: 0, y: 14 }, animate: { opacity: 1, y: 0 }, transition: { delay: d, duration: 1 } });
  return (
    <div className="stage" onClick={() => adv()}>
      <SpeechBubble />
      <AnimatePresence>
        {step === 'book' && <motion.div key="b" initial={{ opacity: 0, y: 40 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="absolute inset-x-0 top-[8vh] mx-auto w-[min(74vw,20rem,38dvh)]" style={{ perspective: 1400 }}><div className="paper relative aspect-[4/5] rounded-r-md">{[...STOPS].reverse().map((s, r) => { const i = STOPS.length - 1 - r; const gone = i < page; return <motion.div key={s.id} aria-hidden={i !== page} className="paper absolute inset-0 flex origin-left flex-col items-center justify-center gap-3 rounded-r-md p-5" style={{ backfaceVisibility: 'hidden' }} animate={reduced ? { opacity: gone ? 0 : 1 } : { rotateY: gone ? -178 : 0 }} transition={{ duration: 0.8, ease: 'easeInOut' }}>{art(s.id) && <img src={art(s.id)} alt="" className="max-h-[74%] max-w-full -rotate-2 object-contain shadow-lg" />}<p className="font-hand text-2xl">{s.name}</p></motion.div>; })}</div></motion.div>}
        {step === 'words' && (
          <motion.div key="w" className="absolute inset-0 flex flex-col items-center overflow-y-auto px-5 text-center" initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
            <div aria-hidden className="pointer-events-none fixed inset-0 bg-gradient-to-b from-navy/85 via-navy/0 via-40% to-navy/80" />
            <div className="shade relative pt-[max(4.4rem,8vh)]"><motion.h1 {...P(0.3)} className="mx-auto max-w-[24em] text-[clamp(1.45rem,3.4vw,2.35rem)] leading-snug text-soft">{FINAL.text}</motion.h1><motion.p {...P(2.6)} className="mt-4 font-serif text-[clamp(1.1rem,2.3vw,1.45rem)] text-cream italic">{FINAL.seat}</motion.p></div>
            <div className="relative mt-auto pt-[34vh] pb-[max(1.3rem,env(safe-area-inset-bottom))]"><motion.p {...P(4.4)} className="shade font-serif text-3xl text-gold">{FINAL.accepted}</motion.p><motion.div {...P(5.2)} className="mt-4 flex flex-wrap justify-center gap-3" onClick={(e) => e.stopPropagation()}><button className="btn btn-gold" onClick={() => { sfx('paper'); set({ journal: true }); }}><BookOpen size={19} aria-hidden />{FINAL.journal}</button><button className="btn btn-line" onClick={() => void getStrip()}><Download size={18} aria-hidden />{FINAL.strip}</button><button className="btn btn-line" onClick={() => { sfx('swoosh'); travel('bridge'); }}><Plane size={18} aria-hidden />{FINAL.again}</button></motion.div><motion.p {...P(6)} className="shade mt-5 text-sm text-soft/90">{FINAL.credit}</motion.p></div>
          </motion.div>
        )}
      </AnimatePresence>
      {step !== 'words' && <SkipHere on={() => setStep('words')} />}
    </div>
  );
}
