import { useEffect } from 'react';
import { FALLBACK, NAMES, STOPS } from '../content';
import { asset } from '../lib/assets';
import { useStage } from '../lib/story';
import { useTrip } from '../state';
/** Without WebGL the same story plays over Blender stills. */
const STILL: Partial<Record<string, string>> = { reveal: 'still-reveal.webp', takeoff: 'still-sky.webp', cabin: 'still-reveal.webp', descent: 'still-sky.webp', final: 'still-final.webp' };
export function FallbackScene() {
  const { phase, next, stop } = useTrip(); const dusk = useStage((s) => s.dusk); const inside = useStage((s) => stop === 'booth' && s.step !== 'arrive' && s.step !== 'coin'); const five = useStage((s) => s.five); const f = phase === 'trip' ? (inside ? 'still-boothin.webp' : `still-${stop}.webp`) : STILL[phase];
  useEffect(() => { if (phase !== 'takeoff' && phase !== 'descent') return; const t = setTimeout(next, 3400); return () => clearTimeout(t); }, [phase, next, five]);
  const note = phase === 'envelope' && <p className="absolute top-6 left-5 max-w-[60vw] text-sm text-soft/80">{FALLBACK.note}</p>;
  const alt = phase !== 'trip' ? '' : stop === 'bridge' ? FALLBACK.bridgeAlt : `${NAMES.him} and ${NAMES.her}: ${STOPS.find((s) => s.id === stop)!.name}`;
  return <div className="fixed inset-0 bg-navy">{f && <Still f={f} alt={alt} tall={phase === 'trip' || phase === 'final'} />}{phase === 'trip' && stop === 'skyline' && <Still f="still-night.webp" alt="" tall opacity={dusk} />}{note}</div>;
}
/** upright screens get their own framing, so nobody is cropped out */
function Still({ f, alt, tall, opacity = 1 }: { f: string; alt: string; tall: boolean; opacity?: number }) { return <picture>{tall && <source media="(max-aspect-ratio: 9/10)" srcSet={asset(f.replace('.webp', '-tall.webp'))} />}<img src={asset(f)} alt={alt} className="absolute inset-0 h-full w-full object-cover" style={{ opacity }} /></picture>; }
