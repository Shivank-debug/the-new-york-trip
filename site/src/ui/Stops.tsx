import { useCallback, useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Camera, Coffee, Coins, Download, Leaf, RotateCcw, Shuffle } from 'lucide-react';
import { BOOTH, CAFE, COMMON, NAMES, PAINTER, PARK, SKYLINE, SQUARE, type Line } from '../content';
import { ambience, sfx } from '../lib/audio';
import { asset } from '../lib/assets';
import { bothPaintings, leafCard, napkin, paintingPng, paintingUrl, picture, postcard, save, stickPainting, stockPhotos, strip, ticket, type Film } from '../lib/keepsakes';
import { pointer, useStage, type Mood } from '../lib/story';
import { fogStrokes } from '../three/Stops';
import { useTrip } from '../state';
import { useDialogue } from './SpeechBubble';
import { Cameo, Dock, Flash, Glow, Pinned, Sheet, SkipHere, Souvenir, StopTitle, useTitle } from './kit';

/** something said in passing, without stopping the game */
function useSay() { const t = useRef(0); const set = useStage((s) => s.set); useEffect(() => () => clearTimeout(t.current), []); return useCallback((l: Line, ms = 2300) => { clearTimeout(t.current); set({ line: l }); t.current = window.setTimeout(() => set({ line: null }), ms); }, [set]); }
const useBed = (k: Parameters<typeof ambience>[0]) => useEffect(() => { ambience(k); return () => ambience(null); }, [k]);

/* ---------------------------------------------------------------- 02 */
export function ParkOverlay() {
  useBed('park'); const { step, set, act } = useStage(); const [title, hide] = useTitle(); const say = useSay(); const n = useRef(0); const last = useRef(0); const [art, setArt] = useState<HTMLCanvasElement | null>(null); const from = useRef<{ x: number; y: number } | null>(null); const T = useRef<number[]>([]); useEffect(() => () => T.current.forEach(clearTimeout), []); useEffect(() => { void leafCard().then(setArt); }, []);
  const adv = useDialogue(step === 'arrive' ? (title ? null : PARK.arrive) : step === 'after' ? PARK.after : null, () => set({ step: step === 'arrive' ? 'play' : 'done' }));
  const toss = (who?: 'him' | 'her') => {
    const now = performance.now(); if (step !== 'play' || n.current >= 4 || now - last.current < 1350) return; last.current = now; const w = who ?? (n.current % 2 ? 'him' : 'her'); sfx('rustle'); act(w); const k = n.current++; T.current.push(window.setTimeout(() => say(PARK.taunts[(w === 'her' ? [1, 3] : [0, 2])[k >> 1] ?? 0], 1900), 750));
    if (n.current === 4) { T.current.push(window.setTimeout(() => { sfx('flap'); act('pigeon'); }, 2300), window.setTimeout(() => { set({ line: null, step: 'after', cue: '' }); }, 4500)); }
  };
  return (
    <div className="stage touch-none" onClick={() => (title ? hide() : adv())} onPointerDown={(e) => { from.current = { x: e.clientX, y: e.clientY }; }} onPointerUp={(e) => { const f = from.current; from.current = null; if (!f || step !== 'play') return; if (Math.hypot(e.clientX - f.x, e.clientY - f.y) > 22) toss(f.x < innerWidth / 2 ? 'him' : 'her'); }}>
      <StopTitle show={title} id="park" text={PARK.text} /><Cameo id="park" spot={[0.12, 0.45]} />
      {step === 'play' && <Dock hint={PARK.hint}><button className="btn btn-gold !min-h-14 !px-7" onClick={() => toss()}><Leaf size={21} aria-hidden />{PARK.button}</button></Dock>}
      {step === 'done' ? <Souvenir id="park" art={art} name={PARK.souvenirName} alt={PARK.art} file={PARK.file} fileLabel={COMMON.save} /> : <SkipHere on={() => set({ step: step === 'arrive' ? 'play' : 'done', cue: '' })} />}
    </div>
  );
}

/* ---------------------------------------------------------------- 03 */
const HOLD = 7200;
export function PainterOverlay() {
  useBed('terrace'); const { step, mood, set, act } = useStage(); const { webgl } = useTrip(); const [title, hide] = useTitle(); const say = useSay(); const [p, setP] = useState(0); const prog = useRef(0); const down = useRef(false); const slips = useRef(0); const [bad, setBad] = useState(''); const [art, setArt] = useState<HTMLCanvasElement | null>(null);
  useEffect(() => { void stickPainting().then((c) => setBad(c.toDataURL('image/jpeg', 0.9))); void picture(paintingUrl(mood)); }, [mood]);
  const adv = useDialogue(step === 'arrive' ? (title ? null : PAINTER.arrive) : step === 'horror' ? PAINTER.horror : step === 'after' ? PAINTER.after : null, () => { if (step === 'arrive') set({ step: 'mood' }); if (step === 'horror') { sfx('swoosh'); set({ step: 'second' }); } if (step === 'after') void bothPaintings(mood).then((c) => { setArt(c); set({ step: 'done' }); }); });
  const finished = () => { down.current = false; set({ holding: false, line: null, cue: '', step: 'first' }); sfx('swoosh'); };
  useEffect(() => { if (step !== 'still') return; let f = 0; let t0 = performance.now(); let scratch = 0; const go = (t: number) => { const d = Math.min(60, t - t0); t0 = t; if (down.current) { const a = prog.current; const b = Math.min(1, a + d / HOLD); prog.current = b; setP(b); scratch += d; if (scratch > 620) { scratch = 0; sfx('brush'); } if (a < 0.3 && b >= 0.3) { act('pigeon'); sfx('flap'); say(PAINTER.pigeon); } if (a < 0.64 && b >= 0.64) { act('leaf'); say(PAINTER.leaf); } if (b >= 1) { finished(); return; } } f = requestAnimationFrame(go); }; f = requestAnimationFrame(go); return () => cancelAnimationFrame(f); }, [step]); // eslint-disable-line
  const press = () => { if (down.current || step !== 'still') return; down.current = true; sfx('tap'); const q = prog.current; set({ holding: true, cue: q >= 0.64 ? 'leaf' : q >= 0.3 ? 'pigeon' : '' }); };
  const release = () => { if (!down.current || step !== 'still') return; down.current = false; set({ holding: false }); act('moved'); sfx('boing'); say(PAINTER.moved[slips.current++ % 3], 1900); };
  return (
    <div className="stage" onClick={() => (title ? hide() : adv())}>
      <StopTitle show={title} id="painter" text={PAINTER.text} />
      {step === 'mood' && <Dock hint={PAINTER.ask}>{(Object.keys(PAINTER.moods) as Mood[]).map((m) => <button key={m} className="btn btn-line" onClick={() => { sfx('tap'); set({ mood: m, step: 'still', cue: '' }); }}>{PAINTER.moods[m]}</button>)}</Dock>}
      {step === 'still' && <Dock><button className="btn btn-gold relative !min-h-16 touch-none overflow-hidden !px-8 select-none" onPointerDown={(e) => { try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* older browsers */ } press(); }} onPointerUp={release} onPointerCancel={release} onContextMenu={(e) => e.preventDefault()} onKeyDown={(e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); press(); } }} onKeyUp={(e) => { if (e.key === ' ' || e.key === 'Enter') release(); }} onBlur={release}><span aria-hidden className="absolute inset-0 origin-left bg-[#fff3d2]" style={{ transform: `scaleX(${p})` }} /><span className="relative">{down.current ? PAINTER.holding : PAINTER.hold}</span></button></Dock>}
      <AnimatePresence>
        {step === 'first' && <Sheet key="1" label={PAINTER.first}><Framed><img src={bad} alt={PAINTER.firstAlt} className="block h-full w-full object-cover" /></Framed><p className="font-serif text-2xl text-cream italic">{PAINTER.first}</p><button autoFocus className="btn btn-gold" onClick={() => { sfx('tap'); set({ step: 'horror' }); }}>{COMMON.continue}</button></Sheet>}
        {step === 'second' && <Sheet key="2" label={PAINTER.second}><Framed><Brushwork mood={mood} /></Framed><p className="font-serif text-2xl text-cream italic">{PAINTER.second}</p><div className="flex flex-wrap justify-center gap-3"><button className="btn btn-gold" onClick={() => { sfx('tap'); set({ step: 'after' }); }}>{COMMON.continue}</button><button className="btn btn-line" onClick={() => { sfx('tap'); void paintingPng(mood).then((c) => save(c, PAINTER.file)); }}><Download size={18} aria-hidden />{PAINTER.save}</button></div></Sheet>}
      </AnimatePresence>
      {step === 'done' ? <Souvenir id="painter" art={art} name={PAINTER.souvenirName} alt={`${PAINTER.firstAlt} ${PAINTER.secondAlt}`} file="new-york-trip-both-paintings.png" fileLabel={COMMON.save} /> : step !== 'first' && step !== 'second' && <SkipHere on={() => { down.current = false; set({ cue: '', holding: false, step: step === 'arrive' ? 'mood' : step === 'mood' || step === 'still' ? 'first' : step === 'horror' ? 'second' : 'done' }); }} />}
      {!webgl && null}
    </div>
  );
}
const Framed = ({ children }: { children: React.ReactNode }) => <motion.div initial={{ rotateY: 88, opacity: 0.4 }} animate={{ rotateY: 0, opacity: 1 }} transition={{ duration: 0.8, ease: [0.2, 0.8, 0.2, 1] }} className="frame aspect-[4/5] w-[min(84vw,30rem,calc((100dvh-13rem)*.8))]">{children}</motion.div>;
/** the portrait goes on in strokes, broad ones first */
function Brushwork({ mood }: { mood: Mood }) {
  const el = useRef<HTMLCanvasElement>(null); const reduced = useTrip((s) => s.reduced);
  useEffect(() => {
    let f = 0; let live = true; void picture(paintingUrl(mood)).then((i) => { const c = el.current; if (!live || !c) return; const W = (c.width = 800); const H = (c.height = 1000); const x = c.getContext('2d')!; const [b, bx] = (() => { const q = document.createElement('canvas'); q.width = W; q.height = H; return [q, q.getContext('2d')!] as const; })(); bx.drawImage(i, 0, 0, W, H); if (reduced) { x.drawImage(b, 0, 0); return; }
      x.fillStyle = '#d9c7a0'; x.fillRect(0, 0, W, H); x.strokeStyle = x.createPattern(b, 'no-repeat')!; x.lineCap = 'round'; const t0 = performance.now(); let hiss = 0; const go = (t: number) => { const k = (t - t0) / 5200; if (k >= 1) { x.globalAlpha = 1; x.drawImage(b, 0, 0); return; } const lw = 74 * (1 - k) ** 1.4 + 9; const n = 5 + Math.round(k * 34); for (let q = 0; q < n; q++) { const px = Math.random() * W; const top = k < 0.45 ? (k / 0.45) * 1.15 : Math.random(); const py = Math.min(H, Math.max(0, (top - Math.random() * 0.22) * H)); const a = Math.random() * 1.2 - 0.6 + (q % 3 ? 0 : 1.5); const l = lw * (1.4 + Math.random() * 2); x.lineWidth = lw * (0.5 + Math.random() * 0.7); x.globalAlpha = 0.85; x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + Math.cos(a) * l * 0.5 + lw * 0.3, py + Math.sin(a) * l * 0.5, px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); } if (k > 0.86) { x.globalAlpha = (k - 0.86) * 1.2; x.drawImage(b, 0, 0); } if (t - hiss > 520) { hiss = t; sfx('brush'); } f = requestAnimationFrame(go); }; f = requestAnimationFrame(go); });
    return () => { live = false; cancelAnimationFrame(f); };
  }, [mood, reduced]); return <canvas ref={el} role="img" aria-label={PAINTER.secondAlt} className="block h-full w-full" />;
}

/* ---------------------------------------------------------------- 04 */
export function SquareOverlay() {
  useBed('square'); const { step, art, set } = useStage(); const { webgl } = useTrip(); const [title, hide] = useTitle(); const say = useSay(); const [card, setCard] = useState<HTMLCanvasElement | null>(null);
  const adv = useDialogue(step === 'arrive' ? (title ? null : SQUARE.arrive) : step === 'after' ? SQUARE.after : step === 'bow' ? SQUARE.bow : null, () => { if (step === 'bow') void finish(); else set({ step: step === 'arrive' ? 'play' : 'bow' }); });
  const finish = async () => { try { if (art) setCard(await ticket(art)); } catch { /* the stock ticket stands in */ } set({ step: 'done' }); };
  useEffect(() => { if (step !== 'live') return; ambience('dance'); sfx('yes'); if (!webgl) set({ art: asset('still-ticket.webp') }); const t = setTimeout(() => { ambience('square'); set({ step: 'after' }); }, 6400); return () => clearTimeout(t); }, [step]); // eslint-disable-line
  const go = () => { if (step !== 'play') return; set({ line: null, cue: '', step: 'live' }); };
  return (
    <div className="stage" onClick={() => (title ? hide() : adv())}>
      <StopTitle show={title} id="square" text={SQUARE.text} /><Cameo id="square" spot={[0.7, 0.16]} />
      {step === 'play' && <>{(['air', 'left', 'right'] as const).map((k, i) => <Pinned key={k} id={k} spot={[[0.36, 0.14], [0.14, 0.3], [0.86, 0.34]][i] as [number, number]} label={SQUARE.boards[k].label} on={() => { sfx('ding'); set({ cue: k }); say(SQUARE.boards[k].line); }}><Glow /></Pinned>)}<Pinned id="live" spot={[0.5, 0.36]} size={96} label={SQUARE.live} on={go}><Glow big /></Pinned><Dock hint={SQUARE.hint} /></>}
      {step === 'done' ? <Souvenir id="square" art={card} name={SQUARE.souvenirName} alt={SQUARE.art} file={SQUARE.file} fileLabel={COMMON.save} /> : <SkipHere on={() => { if (step === 'arrive') set({ step: 'play' }); else void finish(); }} />}
    </div>
  );
}

/* ---------------------------------------------------------------- 05 */
const HATS = ['party_hat', 'foam_crown', 'pigeon']; const POSES = Object.keys(BOOTH.poses); const FACES = Object.keys(BOOTH.faces); const PROPS = Object.keys(BOOTH.props);
export function BoothOverlay() {
  const { step, pose, face, wear, shot, photos, cue, set, act } = useStage(); const { webgl } = useTrip(); useBed(step === 'arrive' || step === 'coin' ? 'rain' : 'booth'); const [title, hide] = useTitle(); const [tab, setTab] = useState<'pose' | 'face' | 'props'>('pose'); const [count, setCount] = useState(0); const [flash, setFlash] = useState(0); const [again, setAgain] = useState<number[]>([]); const [f, setF] = useState<Film>('warm'); const [sheet, setSheet] = useState(''); const art = useRef<HTMLCanvasElement | null>(null); const T = useRef<number[]>([]); useEffect(() => () => T.current.forEach(clearTimeout), []);
  const adv = useDialogue(step === 'arrive' ? (title ? null : BOOTH.arrive) : step === 'seat' ? BOOTH.seat : step === 'after' ? BOOTH.after : null, () => set({ step: step === 'arrive' ? 'coin' : step === 'seat' ? 'pose' : 'done' }));
  const give = (k: string, w: 'her' | 'him' | undefined, from = wear) => { const next = { ...from, [k]: w }; if (w && HATS.includes(k)) for (const h of HATS) if (h !== k && next[h] === w) next[h] = undefined; return next; };
  const surprise = () => { sfx('boing'); const pick = <T,>(a: T[]) => a[Math.floor(Math.random() * a.length)]; let w = {}; for (const k of [...PROPS].sort(() => Math.random() - 0.5).slice(0, 2 + Math.floor(Math.random() * 3))) w = give(k, Math.random() > 0.5 ? 'her' : 'him', w); set({ pose: pick(POSES.filter((q) => q !== pose)), face: Math.random() > 0.5 ? pick(FACES) : '', wear: w }); };
  const shoot = () => { if (step !== 'pose') return; const accident = shot === 2 && !again.includes(2); set({ step: 'count', cue: '', line: null }); [3, 2, 1].forEach((n, i) => T.current.push(window.setTimeout(() => { setCount(n); sfx('tick'); }, i * 780))); T.current.push(window.setTimeout(() => { setCount(0); if (!webgl) { const p = [...useStage.getState().photos]; p[shot] = stockPhotos()[shot]; sfx('shutter'); set({ photos: p, step: 'look', cue: accident ? 'accident' : '' }); } else act(accident ? 'accident' : 'snap'); }, 3 * 780)); };
  useEffect(() => { if (step === 'look') setFlash((n) => n + 1); }, [step, photos]);
  const keep = () => { sfx('tap'); if (shot < 3) set({ shot: shot + 1, step: 'pose', cue: '', pose: POSES[(POSES.indexOf(pose) + 1) % POSES.length], face: '' }); else { sfx('print'); set({ step: 'develop', cue: '' }); } }; const retake = () => { sfx('tap'); setAgain([...again, shot]); set({ step: 'pose', cue: '' }); };
  const wait = step === 'develop'; useEffect(() => { if (!wait) return; let ok = true; void strip([0, 1, 2, 3].map((i) => photos[i] ?? stockPhotos()[i]), f).then((c) => { if (ok) { art.current = c; setSheet(c.toDataURL('image/jpeg', 0.9)); } }); return () => { ok = false; }; }, [wait, f]); // eslint-disable-line
  const chip = (on: boolean) => `min-h-11 shrink-0 rounded-full px-4 text-sm font-semibold ${on ? 'bg-gold text-[#241a0c]' : 'bg-cream/10 text-soft hover:bg-cream/20'}`;
  return (
    <div className="stage" onClick={() => (title ? hide() : adv())}>
      <StopTitle show={title} id="booth" text={BOOTH.text} />
      {step === 'coin' && <Dock><button className="btn btn-gold !min-h-14 !px-7" onClick={() => { sfx('coin'); set({ step: 'seat' }); }}><Coins size={21} aria-hidden />{BOOTH.coin}</button></Dock>}
      {step === 'pose' && (
        <div className="absolute inset-x-0 bottom-0 z-20 mx-auto max-w-3xl px-3 pb-[max(.75rem,env(safe-area-inset-bottom))]" onClick={(e) => e.stopPropagation()}>
          <div className="rounded-2xl bg-navy/90 p-3">
            <div className="flex items-center gap-1" role="tablist" aria-label={BOOTH.text}>{(['pose', 'face', 'props'] as const).map((k) => <button key={k} role="tab" aria-selected={tab === k} className={`min-h-11 rounded-lg px-4 text-sm font-semibold ${tab === k ? 'text-gold underline underline-offset-8' : 'text-soft/75'}`} onClick={() => setTab(k)}>{BOOTH.tabs[k]}</button>)}<span className="ml-auto pr-2 text-sm text-soft/80 tabular-nums">{shot + 1} {BOOTH.of}</span></div>
            <div role="tabpanel" className="flex gap-2 py-2 max-sm:overflow-x-auto sm:flex-wrap" style={{ scrollbarWidth: 'none' }}>
              {tab === 'pose' && POSES.map((k) => <button key={k} aria-pressed={pose === k} className={chip(pose === k)} onClick={() => { sfx('tap'); set({ pose: k }); }}>{BOOTH.poses[k]}</button>)}
              {tab === 'face' && FACES.map((k) => <button key={k} aria-pressed={face === k} className={chip(face === k)} onClick={() => { sfx('tap'); set({ face: face === k ? '' : k }); }}>{BOOTH.faces[k]}</button>)}
              {tab === 'props' && PROPS.map((k) => <button key={k} aria-pressed={!!wear[k]} className={chip(!!wear[k])} onClick={() => { sfx(k === 'pigeon' ? 'coo' : 'tap'); set({ wear: give(k, wear[k] === 'her' ? 'him' : wear[k] === 'him' ? undefined : 'her') }); }}>{BOOTH.props[k]}{wear[k] && `: ${NAMES[wear[k]!]}`}</button>)}
            </div>
            <div className="mt-1 flex gap-2"><button className="btn btn-line flex-1 !px-3" onClick={surprise}><Shuffle size={18} aria-hidden />{BOOTH.surprise}</button><button className="btn btn-gold flex-1 !px-3" onClick={shoot}><Camera size={20} aria-hidden />{BOOTH.shoot}</button></div>
          </div>
        </div>
      )}
      {step === 'count' && count > 0 && <motion.p key={count} role="status" initial={{ scale: 1.5, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} className="shade pointer-events-none absolute inset-x-0 bottom-[12vh] z-20 text-center font-serif text-[8rem] leading-none text-cream">{count}</motion.p>}
      <Flash n={flash} />
      <AnimatePresence>
        {step === 'look' && photos[shot] && <Sheet key="look" label={`${shot + 1} ${BOOTH.of}`}><motion.figure initial={{ y: 60, rotate: 4 }} animate={{ y: 0, rotate: -1.5 }} className="polaroid w-[min(88vw,34rem,calc((100dvh-14rem)*1.2))]"><img src={photos[shot]} alt={`${NAMES.him} and ${NAMES.her}: ${BOOTH.poses[pose]}`} className="block aspect-[13/10] w-full object-cover" /><figcaption className="flex min-h-14 items-center justify-center font-hand text-2xl">{cue === 'accident' ? BOOTH.accident.text : `${shot + 1} ${BOOTH.of}`}</figcaption></motion.figure><div className="flex flex-wrap justify-center gap-3"><button autoFocus className="btn btn-gold" onClick={keep}>{BOOTH.keep}</button>{!again.includes(shot) && <button className="btn btn-line" onClick={retake}><RotateCcw size={18} aria-hidden />{BOOTH.retake}</button>}</div></Sheet>}
        {wait && <Sheet key="dev" label={BOOTH.developing}><div className="relative h-[min(calc(100dvh-13rem),46rem)] overflow-hidden px-8"><div aria-hidden className="absolute inset-x-0 top-0 z-10 mx-auto h-3 rounded-full bg-black shadow-[0_6px_14px_#000c]" />{sheet ? <Strip src={sheet} /> : <p role="status" className="pt-20 font-serif text-xl text-cream italic">{BOOTH.developing}</p>}</div><div className="flex flex-wrap justify-center gap-2" role="group">{(Object.keys(BOOTH.filters) as Film[]).map((k) => <button key={k} aria-pressed={f === k} className={chip(f === k)} onClick={() => { sfx('tap'); setF(k); }}>{BOOTH.filters[k]}</button>)}</div><div className="flex flex-wrap justify-center gap-3"><button className="btn btn-gold" onClick={() => { sfx('tap'); set({ step: 'after' }); }}>{COMMON.continue}</button><button className="btn btn-line" disabled={!sheet} onClick={() => { sfx('tap'); if (art.current) save(art.current, BOOTH.file); }}><Download size={18} aria-hidden />{BOOTH.save}</button></div></Sheet>}
      </AnimatePresence>
      {step === 'done' ? <Souvenir id="booth" art={art.current} name={BOOTH.souvenirName} alt={BOOTH.stripAlt} file={BOOTH.file} fileLabel={COMMON.save} /> : step !== 'look' && step !== 'develop' && step !== 'count' && <div className="lg:[&>button]:!top-5 lg:[&>button]:!right-20 lg:[&>button]:!bottom-auto"><SkipHere on={() => { if (step === 'arrive') set({ step: 'coin' }); else if (step === 'coin' || step === 'seat') set({ step: 'pose' }); else if (step === 'pose') { set({ step: 'develop', cue: '' }); } else set({ step: 'done' }); }} /></div>}
    </div>
  );
}
function Strip({ src }: { src: string }) { const reduced = useTrip((s) => s.reduced); const [on, setOn] = useState(false); useEffect(() => { const t = setTimeout(() => setOn(true), 1500); return () => clearTimeout(t); }, []); return <motion.img src={src} alt={BOOTH.stripAlt} initial={reduced ? { opacity: 0 } : { y: '-101%' }} animate={{ y: 0, opacity: 1 }} transition={{ duration: reduced ? 0.6 : 2.2, ease: 'linear' }} className="film mx-auto h-full w-auto shadow-2xl" style={{ filter: on ? 'none' : 'brightness(.5) contrast(.6) sepia(.8)' }} />; }

/* ---------------------------------------------------------------- 06 */
export function CafeOverlay() {
  useBed('cafe'); const { step, foam, holding, cue, set, act } = useStage(); const { webgl } = useTrip(); const [title, hide] = useTitle(); const say = useSay(); const sips = useRef(0); const busy = useRef(false); const [art, setArt] = useState<HTMLCanvasElement | null>(null); const T = useRef<number[]>([]); useEffect(() => () => { T.current.forEach(clearTimeout); pointer.down = false; }, []); const ASK = useRef([CAFE.ask]);
  const wrap = () => { void napkin(fogStrokes.map((s) => [...s])).then((c) => { setArt(c); set({ step: 'done' }); }); };
  const adv = useDialogue(step === 'arrive' ? (title ? null : CAFE.arrive) : step === 'ask' ? ASK.current : step === 'told' ? CAFE.told : step === 'untold' ? CAFE.untold : null, () => { if (step === 'arrive') set({ step: 'play' }); else if (step === 'ask') set({ step: 'choose' }); else wrap(); });
  const sip = (who: 'him' | 'her') => { if (busy.current) return; busy.current = true; act('sip-' + who); T.current.push(window.setTimeout(() => sfx('sip'), 1000), window.setTimeout(() => { busy.current = false; if (who === 'him') set({ foam: true }); if (useStage.getState().step === 'play') say(CAFE.chat[sips.current++ % 3]); }, 2200)); };
  const on = () => { if (foam) { set({ step: 'ask', line: null, holding: false }); return; } sip('him'); T.current.push(window.setTimeout(() => set({ step: 'ask', line: null, foam: true }), 2700)); };
  const move = (e: React.PointerEvent) => { pointer.x = e.clientX; pointer.y = e.clientY; };
  return (
    <div className={`stage ${step === 'play' ? 'cursor-crosshair touch-none' : ''}`} onClick={() => (title ? hide() : adv())} onPointerDown={(e) => { move(e); pointer.down = step === 'play'; if (pointer.down) sfx('squeak'); }} onPointerMove={move} onPointerUp={() => { pointer.down = false; }} onPointerCancel={() => { pointer.down = false; }} onPointerLeave={() => { pointer.down = false; }}>
      <StopTitle show={title} id="cafe" text={CAFE.text} /><Cameo id="cafe" spot={[0.16, 0.3]} />
      {step === 'play' && <><Pinned id="cup-him" spot={[0.44, 0.62]} label={CAFE.cupHim} on={() => sip('him')}><Glow /></Pinned><Pinned id="cup-her" spot={[0.56, 0.62]} label={CAFE.cupHer} on={() => sip('her')}><Glow /></Pinned><Dock hint={holding || !webgl || cue.startsWith('sip') ? undefined : CAFE.hint}><button className="btn btn-gold !min-h-13" onClick={on}><Coffee size={20} aria-hidden />{holding ? CAFE.drawn : COMMON.continue}</button></Dock></>}
      {step === 'choose' && <Dock hint={CAFE.ask.text}><button className="btn btn-gold" onClick={() => { sfx('tap'); set({ step: 'told' }); }}>{CAFE.tell}</button><button className="btn btn-line" onClick={() => { sfx('tap'); set({ step: 'untold' }); }}>{CAFE.dont}</button></Dock>}
      {step === 'done' ? <Souvenir id="cafe" art={art} name={CAFE.souvenirName} alt={CAFE.art} file={CAFE.file} fileLabel={COMMON.save} /> : <SkipHere on={() => (step === 'arrive' ? set({ step: 'play' }) : wrap())} />}
    </div>
  );
}

/* ---------------------------------------------------------------- 07 */
export function SkylineOverlay() {
  useBed('skyline'); const { step, dusk, photos, set } = useStage(); const { webgl } = useTrip(); const [title, hide] = useTitle(); const [card, setCard] = useState<HTMLCanvasElement | null>(null); const [url, setUrl] = useState(''); const [flash, setFlash] = useState(0); const drag = useRef<{ x: number; d: number } | null>(null);
  const adv = useDialogue(step === 'arrive' ? (title ? null : SKYLINE.arrive) : step === 'ready' ? SKYLINE.ready : step === 'after' ? SKYLINE.after : null, () => set({ step: step === 'arrive' ? 'play' : step === 'ready' ? 'snap' : 'done' }));
  const to = (d: number) => { const v = Math.min(1, Math.max(0, d)); set({ dusk: v }); };
  useEffect(() => { if (step !== 'play' || dusk < 0.97) return; const t = setTimeout(() => { drag.current = null; set({ dusk: 1, step: 'ready' }); }, 900); return () => clearTimeout(t); }, [step, dusk, set]);
  useEffect(() => { if (step === 'shot' && !webgl) { sfx('shutter'); set({ photos: [asset('still-postcard.webp')], step: 'card' }); } if (step === 'card') { setFlash((n) => n + 1); void postcard(photos[0]).then((c) => { setCard(c); setUrl(c.toDataURL('image/jpeg', 0.9)); }); } }, [step]); // eslint-disable-line
  return (
    <div className={`stage ${step === 'play' ? 'cursor-ew-resize touch-none' : ''}`} onClick={() => (title ? hide() : adv())} onPointerDown={(e) => { if (step === 'play') drag.current = { x: e.clientX, d: dusk }; }} onPointerMove={(e) => { const q = drag.current; if (q) to(q.d + (Math.abs(e.clientX - q.x) / Math.min(innerWidth, 900)) * 1.25); }} onPointerUp={() => { drag.current = null; }} onPointerCancel={() => { drag.current = null; }}>
      <StopTitle show={title} id="skyline" text={SKYLINE.text} />
      {step === 'play' && <Dock hint={SKYLINE.hint}><input type="range" min={0} max={100} step={5} value={Math.round(dusk * 100)} aria-label={SKYLINE.slider} className="dusk w-[min(80vw,24rem)]" onChange={(e) => to(+e.target.value / 100)} /></Dock>}
      {step === 'snap' && <Dock><button className="btn btn-gold !min-h-14 !px-7" onClick={() => { set({ step: 'shot', line: null }); }}><Camera size={22} aria-hidden />{SKYLINE.shutter}</button></Dock>}
      <Flash n={flash} />
      <AnimatePresence>{step === 'card' && url && <Sheet key="c" label={SKYLINE.souvenirName}><motion.img initial={{ y: 80, rotate: 5, opacity: 0 }} animate={{ y: 0, rotate: -1.5, opacity: 1 }} src={url} alt={SKYLINE.art} className="w-[min(92vw,46rem,calc((100dvh-10rem)*1.42))] shadow-2xl" /><button autoFocus className="btn btn-gold" onClick={() => { sfx('tap'); set({ step: 'after' }); }}>{COMMON.continue}</button></Sheet>}</AnimatePresence>
      {step === 'done' ? <Souvenir id="skyline" art={card} name={SKYLINE.souvenirName} alt={SKYLINE.art} file={SKYLINE.file} fileLabel={COMMON.save} /> : step !== 'card' && step !== 'shot' && step !== 'snap' && <SkipHere on={() => { if (step === 'arrive') set({ step: 'play' }); else if (step === 'play' || step === 'ready') set({ dusk: 1, step: 'snap' }); else set({ step: 'done' }); }} />}
    </div>
  );
}
