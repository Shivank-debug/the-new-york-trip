import { Suspense, useState } from 'react';
import { Canvas } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { characterUrl, plateUrl, props2Url, propsUrl } from '../lib/assets';
import { forgetPlate, preloadPlate } from '../lib/plates';
import { STOP_ORDER, useTrip } from '../state';
import { Backstage, Ready } from './Backstage';
import type { StopId } from '../content';
import { BrooklynBridge } from './BrooklynBridge';
import { CafeBreak, CentralPark, PainterStop, PhotoBooth, Skyline, TimesSquare } from './Stops';
import { Rooftop } from './Rooftop';
import { EnvelopeScene } from './EnvelopeScene';
import { CabinScene, DescentScene, NightScene, RevealScene, TakeoffScene } from './JourneyScenes';

/** fetched while the letter is being read, so the envelope itself opens on very little data */
export function preloadPeople() { useGLTF.preload(characterUrl('him'), false, true); useGLTF.preload(characterUrl('her'), false, true); useGLTF.preload(propsUrl(), false, true); }
const PLATES: Record<StopId | 'final', string[]> = { bridge: ['bridge-far', 'bridge-mid', 'bridge-deck'], park: ['park-far', 'park-mid', 'park-ground', 'park-fore'], painter: ['terrace-far', 'terrace-mid', 'terrace-ground', 'terrace-fore'], square: ['square-far', 'square-mid', 'square-ground'], booth: ['booth-all', 'boothin-all'], cafe: ['cafe-all'], skyline: ['skyline-sunset-all', 'skyline-dusk-all', 'skyline-night-all'], final: ['roof-all'] };
/** one stop ahead, never more */
export function preloadStop(id: StopId | 'final') { for (const l of PLATES[id]) preloadPlate(plateUrl(l)); if (id !== 'bridge') useGLTF.preload(props2Url(), false, true); if (id === 'painter') useGLTF.preload(characterUrl('painter'), false, true); }
/** give the memory of a stop we have left back to the phone */
function forgetStop(id: StopId) { for (const l of PLATES[id]) forgetPlate(plateUrl(l)); }
const SCENES: Record<StopId, () => React.ReactNode> = { bridge: BrooklynBridge, park: CentralPark, painter: PainterStop, square: TimesSquare, booth: PhotoBooth, cafe: CafeBreak, skyline: Skyline };

/** The single canvas that stays alive for the whole story. Only the current scene is mounted inside it. */
export default function World() {
  const phase = useTrip((s) => s.phase); const stop = useTrip((s) => s.stop); const visit = useTrip((s) => s.visit); const Scene = SCENES[stop]; const quality = useTrip((s) => s.quality); const set = useTrip((s) => s.set); const [dpr, setDpr] = useState(quality === 'low' ? 1 : Math.min(1.75, window.devicePixelRatio)); const [key, setKey] = useState(0);
  return (
    <Canvas key={key} className="!fixed !inset-0" dpr={dpr} shadows={quality === 'high'} gl={{ antialias: true, powerPreference: 'high-performance', toneMapping: THREE.AgXToneMapping, toneMappingExposure: 1.7 }} camera={{ fov: 40, position: [0, 0, 6] }} aria-hidden="true"
      onCreated={({ gl }) => { const c = gl.domElement; let lost = 0; c.addEventListener('webglcontextlost', (e) => { e.preventDefault(); lost = window.setTimeout(() => set({ webgl: false }), 4000); }); c.addEventListener('webglcontextrestored', () => { clearTimeout(lost); setKey((k) => k + 1); }); }}>
      <Backstage onSlow={() => setDpr((d) => Math.max(0.8, d * 0.82))} />
      <Suspense fallback={<color attach="background" args={['#0b1428']} />}>
        {phase === 'envelope' && <EnvelopeScene />}
        {(phase === 'letter' || phase === 'invite' || phase === 'celebrate' || phase === 'map') && <NightScene />}
        {phase === 'reveal' && <RevealScene />}
        {phase === 'takeoff' && <TakeoffScene />}
        {phase === 'cabin' && <CabinScene />}
        {phase === 'descent' && <DescentScene />}
        {phase === 'trip' && <Scene key={stop + visit} />}
        {phase === 'final' && <Rooftop />}
        <Ready key={'ready-' + (phase === 'trip' ? stop + visit : phase)} plates={(phase === 'trip' ? PLATES[stop] : phase === 'final' ? PLATES.final : phase === 'descent' ? ['bridge-far'] : []).map(plateUrl)} tidy={() => { if (phase !== 'trip') return; const i = STOP_ORDER.indexOf(stop); STOP_ORDER.forEach((s, j) => { if (Math.abs(j - i) > 1) forgetStop(s); }); }} />
      </Suspense>
    </Canvas>
  );
}
