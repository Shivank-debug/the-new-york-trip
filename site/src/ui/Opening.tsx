import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { COMMON, FALLBACK, LETTER, OPENING } from '../content';
import { resetStage, useStage } from '../lib/story';
import { ambience, sfx, wake } from '../lib/audio';
import { useTrip } from '../state';

export function EnvelopeOverlay() {
  const { save, go, restart, webgl, next } = useTrip(); const opened = useStage((s) => s.opened); const set = useStage((s) => s.set); const [ask, setAsk] = useState(save.started);
  const open = () => { if (opened) return; wake(); set({ opened: true }); sfx('crack'); setTimeout(() => sfx('paper'), 700); setTimeout(() => sfx('paper'), 1500); setTimeout(() => ambience('night'), 1200); if (!webgl) setTimeout(next, 700); };
  return (
    <div className="stage safe flex flex-col items-center justify-between text-center">
      {!ask && <button className="absolute inset-0 h-full w-full bg-transparent !outline-offset-[-12px]" onClick={open} aria-label={`${OPENING.addressed}. ${OPENING.prompt}`} disabled={opened} />}
      <motion.p initial={{ opacity: 0, y: 8 }} animate={{ opacity: opened ? 0 : 1, y: 0 }} transition={{ delay: opened ? 0 : 0.5, duration: 0.8 }} className="pointer-events-none mt-[9vh] px-4 font-serif text-[clamp(1.35rem,3.4vw,2.1rem)] italic text-cream">{OPENING.hint}</motion.p>
      {!webgl && <EnvelopeStill />}
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: opened ? 0 : 1 }} transition={{ delay: opened ? 0 : 1.1, duration: 0.8 }} className="mb-[7vh]">
        {ask ? <div className="relative flex flex-wrap justify-center gap-3"><button className="btn btn-gold" onClick={() => { wake(); sfx('tap'); resetStage(); go('trip'); }}>{OPENING.resume}</button><button className="btn btn-line" onClick={() => { wake(); sfx('tap'); restart(); setAsk(false); }}>{OPENING.restart}</button></div> : <p className="pointer-events-none text-base tracking-wide text-gold">{OPENING.prompt}</p>}
      </motion.div>
    </div>
  );
}
function EnvelopeStill() {
  return <svg role="img" aria-label={FALLBACK.envelopeAlt} viewBox="0 0 330 220" className="pointer-events-none w-[min(78vw,460px)] drop-shadow-2xl"><rect width="330" height="220" rx="4" fill="#e9dcc0" /><path d="M0 220 150 112q15-10 30 0l150 108Z" fill="#ece0c6" stroke="#cbb98f" /><path d="M0 0 145 122q20 14 40 0L330 0Z" fill="#e2d3b2" stroke="#cbb98f" /><circle cx="165" cy="126" r="31" fill="#6b0f22" /><path d="M165 103l5 18 18 5-18 5-5 18-5-18-18-5 18-5Z" fill="#8c2438" /><text x="165" y="198" textAnchor="middle" fontFamily="Caveat" fontSize="32" fill="#2b2a3f">{OPENING.addressed}</text></svg>;
}

export function LetterScene() {
  const { next, reduced } = useTrip(); const all = [LETTER.greeting, ...LETTER.lines, LETTER.signature]; const [n, setN] = useState(reduced ? all.length : 1); const done = n >= all.length;
  useEffect(() => { if (done) return; const t = setTimeout(() => setN(n + 1), 900 + all[n - 1].length * 34); return () => clearTimeout(t); }); // eslint-disable-line
  return (
    <div className="stage safe flex items-center justify-center overflow-y-auto" onClick={() => !done && setN(all.length)}>
      <motion.article initial={{ opacity: 0, y: 60, scale: 0.92 }} animate={{ opacity: 1, y: 0, scale: 1 }} transition={{ duration: 0.7, ease: [0.2, 0.8, 0.2, 1] }} className="paper relative my-auto w-full max-w-[36rem] rounded-sm px-[clamp(1.4rem,6vw,3.6rem)] py-[clamp(1.6rem,5vh,3.4rem)] font-serif text-[clamp(1.08rem,2.4vw,1.32rem)] leading-[1.55]">
        {all.map((l, i) => <motion.p key={i} initial={false} animate={{ opacity: i < n ? 1 : 0, y: i < n ? 0 : 6 }} transition={{ duration: 0.6 }} aria-hidden={i >= n} className={`mb-[.8em] last:mb-0 ${i === 0 ? 'text-[1.35em]' : ''} ${i === all.length - 1 ? 'mt-3 text-right font-hand text-[1.7em] leading-none' : ''}`}>{l}</motion.p>)}
        <div className="mt-6 flex min-h-12 items-center justify-center font-sans">{done ? <button className="btn bg-wine text-cream hover:bg-[#82223a]" onClick={(e) => { e.stopPropagation(); sfx('paper'); next(); }}>{LETTER.next}</button> : <button className="min-h-12 px-4 text-sm text-ink/70" onClick={() => setN(all.length)}>{LETTER.skip}</button>}</div>
      </motion.article>
    </div>
  );
}
export const Skip = ({ on, label = COMMON.skip }: { on: () => void; label?: string }) => <button className="btn btn-line absolute right-4 bottom-[max(1.2rem,env(safe-area-inset-bottom))] z-30 !min-h-11 !px-5 text-sm" onClick={() => { sfx('tap'); on(); }}>{label}</button>;
