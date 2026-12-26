import { create } from 'zustand';

/** The whole story is one line of phases; `trip` then moves between stops. */
import { resetStage } from './lib/story';
import type { StopId } from './content';

export type Phase = 'envelope' | 'letter' | 'invite' | 'celebrate' | 'reveal' | 'takeoff' | 'map' | 'cabin' | 'descent' | 'trip' | 'final';
const ORDER: Phase[] = ['envelope', 'letter', 'invite', 'celebrate', 'reveal', 'takeoff', 'map', 'cabin', 'descent', 'trip', 'final'];

type Save = { v: 1; started: boolean; stamps: string[]; souvenirs: Record<string, string>; found: string[]; stop: StopId };
export const STOP_ORDER: StopId[] = ['bridge', 'park', 'painter', 'square', 'booth', 'cafe', 'skyline'];
const EMPTY: Save = { v: 1, started: false, stamps: [], souvenirs: {}, found: [], stop: 'bridge' };
const KEY = 'ny-trip';
let memory: Save = EMPTY;          // used when storage is blocked
function read(): Save {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? 'null') as Save | null;
    if (s && s.v === 1 && Array.isArray(s.stamps)) return { ...EMPTY, ...s, stop: STOP_ORDER.includes(s.stop) ? s.stop : 'bridge' };
  } catch { /* private mode or blocked storage: the trip still works, it just isn't remembered */ }
  return memory;
}
function write(s: Save) {
  memory = s;
  try { localStorage.setItem(KEY, JSON.stringify(s)); } catch { /* as above */ }
}

export type Quality = 'high' | 'low';
type State = {
  phase: Phase; stop: StopId; visit: number; save: Save; muted: boolean; reduced: boolean; webgl: boolean; quality: Quality; journal: boolean;
  /** closed while one scene is swapped for another */ curtain: boolean; /** where we are heading while it is closed */ going: StopId | null; lift: () => void;
  next: () => void; go: (p: Phase) => void; stamp: (id: StopId, souvenir?: string) => void; travel: (id: StopId) => void; onward: () => void; found: (id: string) => void; restart: () => void;
  set: (p: Partial<Pick<State, 'muted' | 'webgl' | 'quality' | 'journal' | 'reduced'>>) => void;
};

const memoryStop = () => read().stop;
function hasWebGL() {
  try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; }
}
const q = new URLSearchParams(location.search);
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const weak = (navigator.hardwareConcurrency ?? 8) <= 4 || ((navigator as { deviceMemory?: number }).deviceMemory ?? 8) <= 3;

/** Every change of scene goes through here. Quick presses only move the destination: nothing is built until the curtain is closed, and then only the last one asked for. */
const BIG = new Set<Phase>(['reveal', 'takeoff', 'cabin', 'descent', 'trip', 'final']);
let pending: string | null = null; let timer = 0; let safety = 0;
function cancel() { clearTimeout(timer); clearTimeout(safety); pending = null; }
function change(to: string, going: StopId | null, now: () => void) {
  const shut = useTrip.getState().curtain; cancel(); pending = to; useTrip.setState({ curtain: true, going });
  timer = window.setTimeout(() => { pending = null; now(); useTrip.setState({ going: null }); if (!useTrip.getState().webgl) timer = window.setTimeout(() => useTrip.getState().lift(), 60); safety = window.setTimeout(() => useTrip.getState().lift(), 12000); }, shut ? 260 : 230);
}

export const useTrip = create<State>((set, get) => ({
  phase: 'envelope', stop: memoryStop(), visit: 0, save: read(), muted: false, reduced: motion.matches,
  webgl: !q.has('nogl') && hasWebGL(), quality: weak || q.has('low') ? 'low' : 'high', journal: false, curtain: false, going: null,
  lift: () => { if (!pending) set({ curtain: false }); },
  next: () => get().go(ORDER[Math.min(ORDER.indexOf(get().phase) + 1, ORDER.length - 1)]),
  go: (phase) => {
    if (phase === pending) return;
    const now = () => { if (phase === 'trip' && !get().save.started) { const save = { ...get().save, started: true }; write(save); set({ save }); } set({ phase, journal: false }); };
    if (BIG.has(phase)) change(phase, null, now); else { cancel(); now(); set({ curtain: false }); }
  },
  stamp: (id, photo) => {
    const old = get().save; const save = { ...old, stamps: old.stamps.includes(id) ? old.stamps : [...old.stamps, id], souvenirs: photo ? { ...old.souvenirs, [id]: photo } : old.souvenirs };
    write(save); set({ save });
  },
  /** straight to any stop, from the list, the journal, a swipe or the arrow keys */
  travel: (stop) => { set({ journal: false }); change(stop, stop, () => { resetStage(); const save = { ...get().save, started: true, stop }; write(save); set({ save, stop, phase: 'trip', visit: get().visit + 1 }); }); },
  onward: () => { if (pending === 'final') return; const i = STOP_ORDER.indexOf(get().going ?? get().stop); if (i < STOP_ORDER.length - 1) get().travel(STOP_ORDER[i + 1]); else change('final', null, () => { resetStage(); set({ phase: 'final', journal: false }); }); },
  found: (id) => { const old = get().save; if (old.found.includes(id)) return; const save = { ...old, found: [...old.found, id] }; write(save); set({ save }); },
  restart: () => { cancel(); resetStage(); write(EMPTY); set({ save: EMPTY, phase: 'envelope', stop: 'bridge', journal: false, curtain: false, going: null }); },
  set: (p) => set(p),
}));
motion.addEventListener('change', (e) => useTrip.getState().set({ reduced: e.matches }));
if (import.meta.env.DEV || import.meta.env.VITE_DEBUG) (window as unknown as { trip: unknown }).trip = useTrip;
