import { useStage } from '../lib/story';
import { useTrip } from '../state';
import { CharacterRig } from './CharacterRig';
import { Pigeon, Shot } from './bits';
import { Ground, StopLight, Wall, ez, useNarrow, usePlate, EYE } from './stage';

/** One bench, one pizza, two friends, and somebody small in the gap between them. */
export function Rooftop() {
  const m = usePlate('roof-all', EYE, true); const who = useStage((s) => s.line?.who); const n = useNarrow(); const reduced = useTrip((s) => s.reduced);
  return (
    <>
      <Wall m={m} z={-2.7} w={20} h={16} order={-10} /><Ground m={m} z0={-2.7} order={-9} /><StopLight bg="#1b2032" key1="#ffc182" fill="#a9b8ec" rim="#ffbe78" floor="#4a3428" k={1.35} a={2.2} b={1.7} c={2.4} />
      <directionalLight position={[-2.5, 4.2, 5.5]} intensity={2.8} color="#ffcf9c" /><directionalLight position={[3, 5, -8]} intensity={1.5} color="#b9c8ff" />
      <Shot f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.25) * 0.05; const k = ez(t, 0, 7); return { p: [s, 1.5, 5.2 - (n ? 0.2 : 0.5) * k], l: [0, 2.3 - 0.5 * k, -1], fov: Math.min(n ? 55 : 52, 94 / a) }; }} />
      <CharacterRig who="him" position={[-0.56, 0, 0.0]} turn={0.12} clip={who === 'him' ? 'sitTalk' : 'sitIdle'} headTurn={0.2} face={{ smile: 0.7 }} />
      <CharacterRig who="her" position={[0.56, 0, 0.0]} turn={-0.12} clip={who === 'her' ? 'sitTalk' : 'sitIdle'} headTurn={-0.2} face={{ smile: 0.85 }} />
      <Pigeon position={[0, 0.455, 0.0]} turn={0.15} scale={1.05} />
    </>
  );
}
