import { create } from 'zustand';
import type { Line } from '../content';
import type { Who } from './assets';
/** Shared moment-to-moment stage directions: DOM screens write them, 3D scenes act them out. */
export type BridgeStep = 'arrive' | 'ready' | 'shot1' | 'talk1' | 'ready2' | 'shot2' | 'talk2' | 'done';
export type Mood = 'classic' | 'dramatic' | 'silly';
export type Wear = Record<string, 'her' | 'him' | undefined>;
type Fields = {
  line: Line | null; opened: boolean; five: number; bridge: BridgeStep; photos: string[];
  /** where the current stop is up to */ step: string;
  /** an extra moment inside a step: who throws, which cup, which event */ cue: string; beat: number;
  mood: Mood; pose: string; face: string; wear: Wear; shot: number; dusk: number; foam: boolean; art: string; holding: boolean;
};
const START: Fields = { line: null, opened: false, five: 0, bridge: 'arrive', photos: [], step: 'arrive', cue: '', beat: 0, mood: 'classic', pose: 'boothPeace', face: '', wear: {}, shot: 0, dusk: 0, foam: false, art: '', holding: false };
type Stage = Fields & { set: (p: Partial<Fields>) => void; act: (cue: string) => void };
export const useStage = create<Stage>((set, get) => ({ ...START, set: (p) => set(p), act: (cue) => set({ cue, beat: get().beat + 1 }) }));
export const resetStage = () => useStage.setState({ ...START });
/** where each head is on screen (CSS pixels), written every frame by CharacterRig */
export type Spot = { x: number; y: number; on: boolean };
export const heads: Record<Who, Spot> = { him: { x: 0, y: 0, on: false }, her: { x: 0, y: 0, on: false }, painter: { x: 0, y: 0, on: false } };
/** other places in the 3D scene that a DOM button follows */
export const anchors: Record<string, Spot> = {};
/** the pointer, for scenes that react to a drag (screen pixels) */
export const pointer = { x: 0, y: 0, down: false, dx: 0, dy: 0 };
if (import.meta.env.DEV || import.meta.env.VITE_DEBUG) (window as unknown as { stage: unknown }).stage = useStage;
