import { Component, Suspense, useEffect, useState, type ReactNode } from 'react';
import { useProgress } from '@react-three/drei';
import { COMMON, FLIGHT } from './content';
import type { StopId } from './content';
import { STOP_ORDER, useTrip } from './state';

import { EnvelopeOverlay, LetterScene, Skip } from './ui/Opening';
import { InvitationScene, YesCelebration } from './ui/Invitation';
import { FlightMap } from './ui/FlightMap';
import { BridgeOverlay, CabinOverlay, DescentOverlay, RevealOverlay } from './ui/TripScene';
import { SoundControl, TravelJournal, TripNavigation } from './ui/TripNavigation';
import { BoothOverlay, CafeOverlay, PainterOverlay, ParkOverlay, SkylineOverlay, SquareOverlay } from './ui/Stops';
import { FinalOverlay } from './ui/Final';
import { FallbackScene } from './ui/FallbackScene';
import World, { preloadPeople, preloadStop } from './three/World';

/** if a model cannot be loaded or drawn, the story carries on with pictures */
class Guard extends Component<{ children: ReactNode }, { bad: boolean }> { state = { bad: false }; static getDerivedStateFromError() { return { bad: true }; } componentDidCatch() { useTrip.getState().set({ webgl: false }); } render() { return this.state.bad ? null : this.props.children; } }

/** a soft fade to midnight between scenes, so building the next one is never seen */
function Curtain() { const on = useTrip((s) => s.curtain); return <div aria-hidden className="fixed inset-0 z-20 bg-navy" style={{ opacity: on ? 1 : 0, pointerEvents: on ? 'auto' : 'none', transition: `opacity ${on ? 200 : 420}ms ease` }} />; }
/** only speaks up when a scene is really taking its time, never for quiet loading in the background */
function AssetLoader() { const { active } = useProgress(); const curtain = useTrip((s) => s.curtain); const [late, setLate] = useState(false); useEffect(() => { setLate(false); if (!curtain) return; const t = setTimeout(() => setLate(true), 1100); return () => clearTimeout(t); }, [curtain]); return active && late ? <p role="status" className="shade pointer-events-none fixed inset-x-0 top-1/2 z-40 text-center font-serif text-xl italic text-cream">{COMMON.loading}</p> : null; }

const OVERLAY: Record<StopId, () => ReactNode> = { bridge: BridgeOverlay, park: ParkOverlay, painter: PainterOverlay, square: SquareOverlay, booth: BoothOverlay, cafe: CafeOverlay, skyline: SkylineOverlay };
export default function App() {
  const { phase, webgl, next, stop, visit } = useTrip(); const Overlay = OVERLAY[stop];
  useEffect(() => { if (!webgl) return; if (phase === 'letter' || phase === 'invite' || phase === 'celebrate') preloadPeople(); if (phase === 'reveal' || phase === 'takeoff' || phase === 'map') preloadStop(stop); }, [phase, webgl, stop]);
  // the next stop loads quietly while this one plays (stops further away are let go in World, behind the curtain)
  useEffect(() => { if (!webgl || phase !== 'trip') return; const i = STOP_ORDER.indexOf(stop); const ahead = STOP_ORDER[i + 1] ?? 'final'; const t = setTimeout(() => preloadStop(ahead), 1200); return () => clearTimeout(t); }, [phase, webgl, stop]);
  return (
    <>
      {webgl ? <Guard><Suspense fallback={null}><World /></Suspense></Guard> : <FallbackScene />}
      <main>
        {phase === 'envelope' && <EnvelopeOverlay />}
        {phase === 'letter' && <LetterScene />}
        {phase === 'invite' && <InvitationScene />}
        {phase === 'celebrate' && <YesCelebration />}
        {phase === 'reveal' && <RevealOverlay />}
        {phase === 'takeoff' && <div className="stage"><Skip on={next} label={FLIGHT.skip} /></div>}
        {phase === 'map' && <FlightMap />}
        {phase === 'cabin' && <CabinOverlay />}
        {phase === 'descent' && <DescentOverlay />}
        {phase === 'trip' && <Overlay key={stop + visit} />}
        {phase === 'final' && <FinalOverlay />}
      </main>
      <Curtain />
      {phase === 'trip' && <TripNavigation />}
      <TravelJournal /><SoundControl />
      {webgl && <AssetLoader />}
    </>
  );
}
