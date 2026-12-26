import { useCallback, useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Camera, Download } from 'lucide-react';
import { BRIDGE, COMMON, FALLBACK, FLIGHT, YES } from '../content';
import { ambience, sfx } from '../lib/audio';
import { asset } from '../lib/assets';
import { small, stock } from '../lib/keepsakes';
import { useStage, type BridgeStep } from '../lib/story';
import { useTrip } from '../state';
import { Skip } from './Opening';
import { SpeechBubble, useDialogue } from './SpeechBubble';

export function RevealOverlay() {
  const next = useTrip((s) => s.next); const { five, set } = useStage(); const [on, setOn] = useState(false); useEffect(() => { const t = setTimeout(() => setOn(true), 2900); return () => clearTimeout(t); }, []);
  return <div className="stage safe flex items-end justify-center"><button className="absolute inset-0 h-full w-full !outline-offset-[-12px]" aria-label="High-five again" onClick={() => on && set({ five: five + 1 })} /><motion.button initial={false} animate={{ opacity: on ? 1 : 0 }} disabled={!on} className="btn btn-gold relative mb-[4vh]" onClick={() => { sfx('tap'); next(); }}>{YES.board}</motion.button></div>;
}
export function CabinOverlay() {
  const next = useTrip((s) => s.next); const adv = useDialogue(FLIGHT.cabin, next); useEffect(() => { ambience('cabin'); sfx('ding'); return () => ambience('night'); }, []);
  return <div className="stage" onClick={adv}><SpeechBubble /><Skip on={next} label={FLIGHT.skip} /></div>;
}
export function DescentOverlay() { const next = useTrip((s) => s.next); return <div className="stage"><motion.h1 initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 2.6, duration: 1.2 }} className="shade absolute inset-x-0 top-[16vh] px-5 text-center text-[clamp(2rem,6vw,3.8rem)] text-soft">{FLIGHT.descent}</motion.h1><Skip on={next} label={FLIGHT.skip} /></div>; }

export function BridgeOverlay() {
  const step = useStage((s) => s.bridge); const photos = useStage((s) => s.photos); const set = useStage((s) => s.set); const { onward, stamp, webgl, reduced } = useTrip(); const kept = (p?: string) => { stamp('bridge'); if (p) void small(p).then((u) => stamp('bridge', u)); else void stock('bridge').then((a) => small(a)).then((u) => stamp('bridge', u)); }; const [title, setTitle] = useState(true); const [flash, setFlash] = useState(0); const [show, setShow] = useState(-1);
  const go = useCallback((b: BridgeStep) => set({ bridge: b }), [set]);
  useEffect(() => { ambience('bridge'); return () => ambience(null); }, []);
  useEffect(() => { if (step !== 'arrive') { setTitle(false); return; } const t = setTimeout(() => setTitle(false), 6600); return () => clearTimeout(t); }, [step]);
  const lines = step === 'arrive' ? (title ? null : BRIDGE.arrive) : step === 'ready' ? BRIDGE.ready : step === 'talk1' ? BRIDGE.afterPigeon : step === 'talk2' ? BRIDGE.afterBomb : null;
  const adv = useDialogue(lines, () => { if (step === 'arrive') go('ready'); if (step === 'talk1') go('ready2'); if (step === 'talk2') { go('done'); sfx('stamp'); kept(useStage.getState().photos[1]); } });
  // a photograph has just been taken (or stands in for one in the picture-book version)
  useEffect(() => { if (webgl || (step !== 'shot1' && step !== 'shot2')) return; const n = step === 'shot1' ? 0 : 1; sfx('shutter'); set({ photos: [...useStage.getState().photos.slice(0, n), asset(`still-photo${n + 1}.webp`)] }); }, [step, webgl, set]);
  useEffect(() => { if (!photos.length || (step !== 'shot1' && step !== 'shot2')) return; const n = photos.length - 1; if ((step === 'shot1' ? 0 : 1) !== n) return; setFlash((f) => f + 1); const a = setTimeout(() => { setShow(n); if (n === 0) sfx('coo'); }, 380); return () => clearTimeout(a); }, [photos]); // eslint-disable-line
  const keep = () => { setShow(-1); sfx('tap'); go(step === 'shot1' ? 'talk1' : 'talk2'); };
  const save = () => { const a = document.createElement('a'); a.href = photos[1]; a.download = `new-york-trip-brooklyn-bridge.${photos[1].startsWith('data:') ? 'jpg' : 'webp'}`; a.click(); sfx('tap'); };
  const canShoot = step === 'ready' || step === 'ready2';
  return (
    <div className="stage" onClick={() => (title ? setTitle(false) : adv())}>
      <div aria-hidden className="pointer-events-none absolute inset-0" style={{ background: 'radial-gradient(120% 100% at 50% 45%, #0000 55%, #1a0d0670 100%)' }} />
      {title && <div aria-hidden className="pointer-events-none absolute inset-x-0 top-0 h-[46vh] bg-gradient-to-b from-[#24140cb0] to-transparent" />}
      <AnimatePresence>{title && step === 'arrive' && <motion.div key="t" initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.7 }} className="shade absolute inset-x-0 top-[max(4.6rem,11vh)] mx-auto max-w-2xl px-6 text-center"><h1 className="text-[clamp(2.3rem,7vw,4.4rem)] leading-none text-soft">{BRIDGE.title}</h1><p className="mx-auto mt-4 max-w-[34rem] text-[clamp(1.02rem,2.2vw,1.2rem)] leading-relaxed text-soft">{BRIDGE.text}</p></motion.div>}</AnimatePresence>
      <SpeechBubble />
      {canShoot && <div className="safe absolute inset-x-0 bottom-0 z-20 flex justify-center max-lg:!pb-[max(5.4rem,calc(env(safe-area-inset-bottom)+4.6rem))]"><button className="btn btn-gold !min-h-14 !px-7" onClick={(e) => { e.stopPropagation(); set({ line: null }); go(step === 'ready' ? 'shot1' : 'shot2'); }}><Camera size={22} aria-hidden />{BRIDGE.shutter}</button></div>}
      {flash > 0 && <motion.div key={flash} aria-hidden className="pointer-events-none absolute inset-0 z-30 bg-soft" initial={{ opacity: reduced ? 0.35 : 0.8 }} animate={{ opacity: 0 }} transition={{ duration: reduced ? 1 : 0.7 }} />}
      <AnimatePresence>
        {show >= 0 && photos[show] && (
          <motion.div key={show} className="absolute inset-0 z-40 flex items-center justify-center bg-navy/55 p-5" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={(e) => e.stopPropagation()}>
            <motion.figure initial={reduced ? {} : { y: 120, rotate: 9 }} animate={{ y: 0, rotate: show ? 2 : -3 }} transition={{ type: 'spring', stiffness: 120, damping: 15 }} className="polaroid w-[min(86vw,30rem,calc(62dvh))]"><Developing src={photos[show]} alt={show ? FALLBACK.photo2Alt : FALLBACK.photo1Alt} /><figcaption className="flex min-h-20 items-center justify-center text-center font-hand text-[1.7rem] leading-none">{show ? BRIDGE.polaroid2 : BRIDGE.polaroid1}</figcaption></motion.figure>
            <button autoFocus className="btn btn-gold absolute bottom-[max(1.4rem,env(safe-area-inset-bottom))] left-1/2 -translate-x-1/2" onClick={keep}>{COMMON.continue}</button>
          </motion.div>
        )}
        {step === 'done' && (
          <motion.div key="s" initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} onClick={(e) => e.stopPropagation()} className="absolute inset-x-4 bottom-[max(5.4rem,calc(env(safe-area-inset-bottom)+4.8rem))] z-30 mx-auto flex max-w-md items-center gap-4 rounded-2xl bg-navy/90 p-4 text-soft lg:right-8 lg:bottom-8 lg:left-auto">
            {photos[1] && <img src={photos[1]} alt={FALLBACK.photo2Alt} className="w-28 -rotate-3 border-4 border-b-[14px] border-[#fbf7ee]" />}
            <div className="flex-1"><p className="text-sm text-gold">{BRIDGE.souvenir}</p><p className="font-serif text-xl leading-tight">{BRIDGE.souvenirName}</p><div className="mt-3 flex flex-wrap gap-2"><button className="btn btn-gold !min-h-11 !px-5 text-sm" onClick={() => { sfx('tap'); onward(); }}>{COMMON.continue}</button>{photos[1] && <button className="btn btn-line !min-h-11 !px-4 text-sm" onClick={save}><Download size={17} aria-hidden />{BRIDGE.save}</button>}</div></div>
          </motion.div>
        )}
      </AnimatePresence>
      {(step === 'arrive' || step === 'talk1' || step === 'talk2') && <button className="btn btn-line absolute z-20 !min-h-11 !px-5 text-sm max-lg:top-[max(.9rem,env(safe-area-inset-top))] max-lg:left-4 lg:right-4 lg:bottom-6" onClick={(e) => { e.stopPropagation(); useStage.getState().set({ line: null }); if (step === 'arrive') go('ready'); else if (step === 'talk1') go('ready2'); else { go('done'); sfx('stamp'); kept(photos[1]); } }}>{COMMON.skip}</button>}
    </div>
  );
}
function Developing({ src, alt }: { src: string; alt: string }) { const [on, setOn] = useState(false); useEffect(() => { const t = setTimeout(() => setOn(true), 350); return () => clearTimeout(t); }, []); return <img src={src} alt={alt} className="film block aspect-[5/4] w-full object-cover" style={{ filter: on ? 'sepia(.12) saturate(1.06) contrast(1.02)' : 'sepia(1) saturate(.2) brightness(.32) contrast(.7)' }} />; }

