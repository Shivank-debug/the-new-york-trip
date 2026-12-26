import { useEffect, useMemo, useRef, useState } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { useFBO } from '@react-three/drei';
import * as THREE from 'three';
import { SQUARE } from '../content';
import { plateUrl } from '../lib/assets';
import { usePlateTexture } from '../lib/plates';
import { sfx } from '../lib/audio';
import { pointer, useStage } from '../lib/story';
import { useTrip } from '../state';
import { CharacterRig } from './CharacterRig';
import { Clouds, Motes, Pigeon, Prop, Shot } from './bits';
import { Anchor, BODY, Catcher, EYE, Fore, Ground, Hide, InHand, Layered, Leaves, Prop2, Rain, StopLight, SunLight, Wall, Worn, capture, ez, mapleShape, throwLeaves, useCue, useNarrow, usePlate, type Eye } from './stage';
import { drawn } from './textures';

type P3 = [number, number, number];
const useLine = () => useStage((s) => s.line?.who);
const said = (who: string | undefined, me: string, a = 'talk', b = 'idle') => (who === me ? a : b);

/* ---------------------------------------------------------------- 02 */
export function CentralPark() {
  const step = useStage((s) => s.step); const who = useLine(); const n = useNarrow(); const reduced = useTrip((s) => s.reduced); const { on, beat } = useCue(1.9); const x = n ? 0.5 : 0.78; const fight = step === 'play'; const g = fight || step === 'after'; const at = useRef<{ t: number; who: string } | null>(null);
  useEffect(() => { if (!beat || !on) return; at.current = { t: 0.58, who: on }; }, [beat, on]);
  useFrame((_, d) => { const a = at.current; if (!a) return; a.t -= Math.min(d, 0.05); if (a.t > 0) return; at.current = null; sfx('swoosh'); const him = a.who === 'him'; const s = him ? -1 : 1; if (a.who === 'pigeon') throwLeaves([0.3, 1.9, 0.7], [0, 1.2, 1.2], 12); else throwLeaves([s * (x - 0.28), him ? 1.35 : 1.2, 1.35], [-s * x, him ? 1.35 : 1.6, 1.1], 30); });
  const act = (me: 'him' | 'her') => (on === me ? 'toss' : on && on !== 'pigeon' ? 'cover' : step === 'after' && who !== me && me === 'her' ? 'laugh' : said(who, me));
  return (
    <>
      <Layered stop="park" mid={-26} /><StopLight bg="#66727a" key1="#ffe6bd" fill="#c9dcff" rim="#ffd28a" floor="#a0703c" k={1.2} />
      <SunLight position={[-8.9, 9.8, -7]} color="#ffe2b0" intensity={6} /><directionalLight position={[2.5, 3.4, 7]} intensity={2} color="#fff0dc" /><Catcher opacity={0.4} color="#1a120a" /><Motes n={40} box={[7, 3.4, 7]} color="#ffe2a8" size={0.024} />
      <Shot key={g ? 'b' : 'a'} f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.35) * 0.05; if (g) return { p: [s, 1.5, n ? 5.0 : 4.75], l: [0, 1.22, 0.4], fov: Math.min(n ? 50 : 46, 90 / a) }; const k = step === 'done' ? 1 : ez(t, 0, 6.5); return { p: [s, 1.56, 5.35], l: [0, 1.9 - 0.6 * k, 0], fov: Math.min(54 - 3 * k, 96 / a) }; }} />
      {g ? <>
        <CharacterRig key="h2" who="him" position={[-x, 0, 1.1]} turn={0.95} clip={act('him')} replay={on === 'him' || on === 'her' ? beat : 0} face={on === 'her' ? { surprise: 0.6, blink: 0.5 } : on === 'him' ? { laugh: 0.7 } : { smile: 0.6, browOne: 0.4 }} />
        <CharacterRig key="k2" who="her" position={[x, 0, 1.1]} turn={-0.95} clip={act('her')} replay={on === 'him' || on === 'her' ? beat : 0} face={on === 'him' ? { surprise: 0.6, blink: 0.4 } : on === 'her' ? { laugh: 0.8 } : { smile: 0.9 }} />
        <Pigeon position={on === 'pigeon' ? [0.1, 1.95, 0.7] : [0.02, 0, 0.1]} turn={0.2} flying={on === 'pigeon'} />
      </> : <>
        <CharacterRig key="h1" who="him" position={[-0.46, 0, step === 'done' ? 1.4 : -5.7]} walkTo={step === 'done' ? undefined : 1.4} clip={said(who, 'him')} headTurn={0.28} face={{ smile: 0.6 }} />
        <CharacterRig key="k1" who="her" position={[0.46, 0, step === 'done' ? 1.45 : -5.5]} walkTo={step === 'done' ? undefined : 1.45} clip={said(who, 'her')} headTurn={-0.26} face={{ smile: 0.75 }} />
        <Pigeon position={[n ? 0.0 : 1.35, 0, n ? 2.0 : 1.0]} turn={-0.4} />
      </>}
      <Leaves /><Fore stop="park" /><Anchor id="cameo" at={n ? [-1.75, 3.7, -7] : [-4.4, 1.25, -7]} />
    </>
  );
}

/* ---------------------------------------------------------------- 03 */
export function PainterStop() {
  const { step, cue, holding, mood } = useStage(); const who = useLine(); const n = useNarrow(); const reduced = useTrip((s) => s.reduced); const [him, setHim] = useState<THREE.Object3D | null>(null); const [him0, setP] = useState<THREE.Object3D | null>(null); const beat = useStage((s) => s.beat);
  const A: P3 = n ? [-0.42, 0, -0.75] : [-0.78, 0, -0.62]; const E: P3 = n ? [-0.92, 0, 0.2] : [-1.4, 0, 0.34]; const back = Math.atan2(A[0] - E[0], A[2] - E[2]); const sit = step === 'still'; const moved = cue === 'moved'; const bird = sit && (cue === 'pigeon' || cue === 'leaf'); const B = BODY.him;
  const pc = step === 'still' ? (moved ? 'gasp' : holding ? 'work' : 'measure') : step === 'horror' ? (who === 'painter' ? 'flourish' : 'idle') : step === 'after' || step === 'done' ? 'bow' : step === 'first' || step === 'second' ? 'flourish' : who === 'painter' ? 'talk' : 'idle';
  const seat = (me: 'him' | 'her') => (sit ? (moved ? 'sitLaugh' : cue === 'leaf' && me === 'her' ? 'sitSneeze' : cue === 'pigeon' && me === 'him' ? 'tryStill' : 'painting') : step === 'horror' ? (who === me ? 'sitTalk' : 'sitShock') : step === 'after' ? (who === me ? 'sitTalk' : 'sitLaugh') : who === me ? 'sitTalk' : 'sitIdle');
  const hx: P3 = n ? [0.2, 0, 0.45] : [0.36, 0, 0.35]; const kx: P3 = n ? [0.72, 0, 0.45] : [1.05, 0, 0.35]; const tr = n ? -0.1 : -0.3;
  return (
    <>
      <Layered stop="terrace" mid={-24} /><StopLight bg="#6d6a66" key1="#ffe0b4" fill="#cfdcf5" rim="#ffcf8c" floor="#9c5a40" k={1.15} />
      <SunLight position={[9.8, 6.4, -7.7]} color="#ffcc8c" intensity={5.5} /><directionalLight position={[-2.5, 3.4, 7]} intensity={2} color="#fff0dc" /><Catcher opacity={0.42} /><Motes n={50} box={[7, 3.4, 7]} color="#ffd79a" size={0.026} />
      <Shot f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.3) * 0.05; const k = ez(t, 0, 5); return n ? { p: [s, 1.45, 5.25 - 0.2 * k], l: [0, 1.62 - 0.55 * k, 0], fov: Math.min(54, 26 / a) } : { p: [s - 0.1, 1.46, 5.2 - 0.75 * k], l: [-0.15, 1.8 - 0.72 * k, 0], fov: Math.min(47, 84 / a) }; }} />
      <CharacterRig who="painter" position={A} turn={back + Math.PI} clip={pc} replay={pc === 'gasp' || pc === 'flourish' ? beat + (step === 'second' ? 1000 : 0) : 0} headTurn={who === 'painter' || pc !== 'work' ? 0.6 : 0.1} onReady={setP} face={moved ? { surprise: 0.8 } : step === 'after' || step === 'second' ? { smile: 0.8 } : { serious: 0.35, browOne: 0.4 }} />
      <InHand on={him0} side="r" mode="brush"><Prop2 name="brush" scale={1.25} /></InHand><InHand on={him0} side="l" mode="level"><Prop2 name="palette" /></InHand>
      <group position={E} rotation={[0, back, 0]}><Prop2 name="easel" /><Prop2 name="canvas_back" /></group>
      <Prop2 name="stool" position={[hx[0] - 0.02, 0, hx[2] - 0.12]} /><Prop2 name="stool" position={[kx[0] - 0.02, 0, kx[2] - 0.12]} />
      <CharacterRig who="him" position={hx} turn={tr} clip={seat('him')} headTurn={step === 'arrive' ? -0.25 : 0} onReady={setHim} face={sit ? (cue === 'pigeon' ? { lookU: 0.9, browUp: 0.7 } : moved ? { laugh: 0.6 } : mood === 'silly' ? { surprise: 0.5 } : mood === 'dramatic' ? { serious: 0.8 } : { smile: 0.4 }) : step === 'horror' ? { surprise: 0.4, browOne: 0.7 } : { smile: 0.5 }} />
      <CharacterRig who="her" position={kx} turn={tr} clip={seat('her')} face={sit ? (cue === 'leaf' ? { serious: 0.4, blink: 0.4, browUp: 0.6 } : moved ? { laugh: 0.8 } : mood === 'silly' ? { laugh: 0.6 } : mood === 'dramatic' ? { serious: 0.8 } : { smile: 0.7 }) : step === 'horror' ? { ee: 0.6, browUp: 0.8 } : { smile: 0.7 }} />
      {bird ? <Worn on={him} who="him" at={[0, B.top - 0.03, B.ear[2] + 0.005]}><Prop name="pigeon" /></Worn> : <Pigeon position={n ? [0.42, 0, 1.4] : [1.75, 0, 0.6]} turn={-0.5} />}
      {cue === 'leaf' && sit && <Tickle at={kx} turn={tr} />}<Leaves drift={16} pool={2} /><Fore stop="terrace" />
    </>
  );
}
/** the leaf that finds Krishna's nose */
function Tickle({ at, turn }: { at: P3; turn: number }) { const g = useRef<THREE.Group>(null!); const t = useRef(0); const map = useMemo(() => new THREE.Color('#d9571a'), []); useFrame((_, d) => { t.current += Math.min(d, 0.05); const k = ez(t.current, 0, 1.3); const w = Math.sin(t.current * 5) * 0.02; const r = 0.19; g.current.position.set(at[0] + Math.sin(turn) * r + (1 - k) * 0.5 + w, 1.06 + (1 - k) * 0.7 + Math.sin(t.current * 7) * 0.008, at[2] + Math.cos(turn) * r); g.current.rotation.set(0.3 + w * 8, t.current * 1.2 * (1 - k), 0.6 + w * 10); }); return <group ref={g} scale={0.04}><mesh><shapeGeometry args={[leafShape()]} /><meshStandardMaterial color={map} side={THREE.DoubleSide} emissive="#5a2408" emissiveIntensity={0.4} /></mesh></group>; }
let LS: THREE.Shape | null = null; const leafShape = () => (LS ??= mapleShape());

/* ---------------------------------------------------------------- 04 */
function LiveScreen() {
  const step = useStage((s) => s.step); const low = useTrip((s) => s.quality === 'low'); const on = step === 'live' || step === 'after' || step === 'bow' || step === 'done'; const fbo = useFBO(low ? 384 : 768, low ? 221 : 442, { samples: low ? 0 : 4 }); const { gl, scene } = useThree(); const m = useRef<THREE.Mesh>(null!); const cam = useMemo(() => new THREE.PerspectiveCamera(36, 8 / 4.6, 0.05, 400), []); const f = useRef(0);
  const idle = drawn('live-idle', 800, 460, (c) => { c.fillStyle = '#101a33'; c.fillRect(0, 0, 800, 460); c.fillStyle = '#ffd36b'; c.textAlign = 'center'; c.font = '700 92px Impact, sans-serif'; c.fillText(SQUARE.liveIdle[0], 400, 190); c.fillStyle = '#fff'; c.font = '700 104px Impact, sans-serif'; c.fillText(SQUARE.liveIdle[1], 400, 320); c.strokeStyle = '#ffd36b'; c.lineWidth = 10; c.strokeRect(18, 18, 764, 424); });
  const bar = drawn('live-bar', 800, 60, (c) => { c.fillStyle = '#c1121f'; c.fillRect(0, 0, 800, 60); c.fillStyle = '#fff'; c.font = '700 38px "Inter Variable", sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(SQUARE.liveOn, 400, 32); });
  const mat = useMemo(() => new THREE.ShaderMaterial({ toneMapped: false, depthTest: false, uniforms: { map: { value: fbo.texture }, t: { value: 0 } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D map;uniform float t;varying vec2 u;void main(){vec3 c=texture2D(map,u).rgb;c=c/(c+.55)*1.35;vec2 g=fract(u*vec2(200.,115.));float d=smoothstep(.75,.25,length(g-.5));c*=.72+.42*d;c*=.96+.05*sin(u.y*60.+t*3.);gl_FragColor=vec4(c,1.);\n#include <colorspace_fragment>\n}' }), [fbo]);
  useFrame(({ clock }) => { if (!on) return; mat.uniforms.t.value = clock.elapsedTime; if (f.current++ % (low ? 3 : 2)) return; cam.position.set(Math.sin(clock.elapsedTime * 0.5) * 0.35, 1.25, 4.4); cam.lookAt(0, 1.02, 1); cam.updateMatrixWorld(); m.current.visible = false; const old = gl.getRenderTarget(); gl.setRenderTarget(fbo); gl.clear(); gl.render(scene, cam); gl.setRenderTarget(old); m.current.visible = true; });
  return <group position={[0, 8.15, -16.28]}><mesh ref={m} renderOrder={-5}><planeGeometry args={[8, 4.6]} />{on ? <primitive object={mat} attach="material" /> : <meshBasicMaterial map={idle} toneMapped={false} depthTest={false} />}</mesh>{on && <mesh position={[0, -2.0, 0]} renderOrder={-4}><planeGeometry args={[8, 0.6]} /><meshBasicMaterial map={bar} toneMapped={false} depthTest={false} /></mesh>}</group>;
}
function Cab({ z, dir, delay }: { z: number; dir: 1 | -1; delay: number }) { const g = useRef<THREE.Group>(null!); useFrame(({ clock }) => { const u = ((clock.elapsedTime + delay) % 9) / 9; g.current.position.x = dir * (-16 + u * 32); }); useEffect(() => { const seen = new Set<THREE.Material>(); g.current.traverse((o) => { const k = o as THREE.Mesh; if (!k.isMesh) return; const m = (k.material as THREE.MeshStandardMaterial).clone(); m.color.multiplyScalar(0.42); m.envMapIntensity = 0.5; k.material = m; seen.add(m); }); return () => seen.forEach((m) => m.dispose()); }, []); return <group ref={g} position={[0, 0, z]} rotation={[0, dir > 0 ? Math.PI / 2 : -Math.PI / 2, 0]}><Prop2 name="taxi" /></group>; }
export function TimesSquare() {
  const { step, cue } = useStage(); const who = useLine(); const n = useNarrow(); const reduced = useTrip((s) => s.reduced); const live = step === 'live'; const star = live || step === 'after' || step === 'done' || step === 'bow' || step === 'play'; const x = n ? 0.42 : 0.5;
  return (
    <>
      <Layered stop="square" mid={-30} /><LiveScreen /><StopLight bg="#2a3040" key1="#ff9fb0" fill="#7fb4ff" rim="#ffcf9a" floor="#3b4660" k={1.35} a={2.6} b={2.6} c={3.2} />
      <SunLight position={[1.5, 9, -7]} color="#ffd9b0" intensity={2.4} /><directionalLight position={[0, 4, 8]} intensity={2.4} color="#dfe8ff" /><Catcher opacity={0.4} color="#05070c" />
      {[-5.2, 5.2].map((q) => <Hide key={q} position={[q, 2.4, -5.9]} args={[0.12, 4.8, 0.12]} />)}<Hide position={[4.35, 1.08, -6.05]} args={[0.36, 2.2, 0.3]} />{!reduced && <><Cab z={-7.8} dir={1} delay={0} /><Cab z={-9.7} dir={-1} delay={5} /></>}
      <group position={[4.35, 2.2, -6]}><Clouds n={7} box={[-0.3, 0.9, 0, 2.6, -0.2, 0.2]} speed={[0.12, 0.5, 0]} size={[0.8, 1.6]} color="#cdd6e6" opacity={0.2} /></group>
      <Rain n={step === 'arrive' ? 150 : 420} key={step === 'arrive' ? 'r1' : 'r2'} />
      <Shot f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.32) * 0.05; const k = step === 'arrive' ? ez(t, 0, 6) : 1; return { p: [s, 1.52, 5.4], l: [0, 2.9 - 0.75 * k, 0], fov: Math.min(n ? 58 : 54, 98 / a) }; }} />
      <CharacterRig who="him" position={[-x, 0, star ? 1.2 : -4.2]} walkTo={star ? undefined : 1.2} clip={live ? 'sillyDance' : step === 'play' && cue ? 'lookAround' : said(who, 'him')} headTurn={live ? 0 : 0.2} face={live ? { laugh: 0.7 } : { smile: 0.5 }} />
      <CharacterRig who="her" position={[x, 0, star ? 1.25 : -4.0]} walkTo={star ? undefined : 1.25} clip={live ? 'sillyDance' : said(who, 'her', step === 'bow' ? 'wave' : 'talk', step === 'bow' ? 'wave' : 'idle')} headTurn={live ? 0 : -0.2} face={live ? { laugh: 0.9 } : { smile: 0.8 }} />
      <Pigeon position={live ? [0, 0, 2.0] : [n ? 0 : 1.5, 0, n ? 2.1 : 1.0]} turn={live ? Math.PI * 0.1 : -0.4} />
      <Anchor id="live" at={[0, 8.15, -16.3]} /><Anchor id="air" at={[-1.6, 12.6, -16.4]} /><Anchor id="left" at={n ? [-5.2, 7.0, -14] : [-9.1, 10.2, -12.5]} /><Anchor id="right" at={n ? [5.2, 7.0, -14] : [9.3, 7.4, -7.2]} /><Anchor id="cameo" at={[2.9, 11.6, -16.2]} />
      <Ticket />
    </>
  );
}
/** a still of the billboard moment for the souvenir ticket */
function Ticket() { const step = useStage((s) => s.step); const set = useStage((s) => s.set); const { gl, scene, size } = useThree(); const t = useRef(0); const done = useRef(false); useFrame((_, d) => { if (step !== 'live' || done.current) return; t.current += Math.min(d, 0.05); if (t.current < 1.6) return; done.current = true; const c = new THREE.PerspectiveCamera(34); c.position.set(0, 1.25, 4.4); c.lookAt(0, 0.98, 1); set({ art: capture(gl, scene, size, c, 900, 620).toDataURL('image/jpeg', 0.88) }); }); return null; }

/* ---------------------------------------------------------------- 05 */
const INSIDE: Eye = { p: [0, 1.13, 1.62], pitch: -1, fov: 54 };
export function PhotoBooth() { const step = useStage((s) => s.step); return step === 'arrive' || step === 'coin' ? <BoothStreet /> : <BoothInside />; }
function BoothStreet() {
  const m = usePlate('booth-all', EYE, true); const who = useLine(); const n = useNarrow(); const reduced = useTrip((s) => s.reduced); const x = n ? -0.6 : -1.25;
  return (
    <>
      <Wall m={m} z={-3.6} order={-10} /><Ground m={m} z0={-1.85} order={-9} /><StopLight bg="#232937" key1="#8fa9d8" fill="#ffb273" rim="#ffb06a" floor="#2c3342" k={1.25} a={2} b={3} c={3} />
      <SunLight position={[4, 5, -3]} color="#ffb873" intensity={3} /><directionalLight position={[-1, 4, 8]} intensity={1.7} color="#cfdcf5" /><Catcher opacity={0.4} color="#05070c" /><Rain n={480} />
      <Shot f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.3) * 0.04; const k = ez(t, 0, 5); return { p: [s, 1.55, 5.4 - 0.5 * k], l: [0, 1.75 - 0.4 * k, -1], fov: Math.min(n ? 52 : 50, 94 / a) }; }} />
      <CharacterRig who="him" position={[x, 0, 0.2]} turn={0.45} clip={said(who, 'him', 'talk', 'shiver')} face={{ smile: 0.3, browUp: 0.3 }} /><CharacterRig who="her" position={[x + (n ? 0.66 : 0.78), 0, 0.35]} turn={-0.15} clip={said(who, 'her', 'point', 'shiver')} face={{ smile: 0.85 }} />
      <Pigeon position={[n ? 0.75 : 1.5, 0, 0.6]} turn={-0.5} />{!n && <Anchor id="cameo" at={[3.45, 1.05, -3.1]} />}{n && <Anchor id="cameo" at={[1.35, 2.75, -2.1]} />}
    </>
  );
}
type W = 'her' | 'him';
function Dress({ on, who, name }: { on: THREE.Object3D | null; who: W; name: string }) {
  const b = BODY[who]; const k = who === 'her'; const e = b.eyes as P3;
  if (name === 'sunglasses') return <Worn on={on} who={who} at={[0, e[1] - 0.002, e[2] + 0.004]} scale={k ? 0.98 : 1.03}><Prop2 name="sunglasses" /></Worn>;
  if (name === 'party_hat') return <Worn on={on} who={who} at={[k ? 0.02 : 0.015, b.top - (k ? 0.012 : 0.02), b.ear[2] + 0.02]} scale={1.1} tilt={-0.05}><Prop2 name="party_hat" /></Worn>;
  if (name === 'foam_crown') return <Worn on={on} who={who} at={[0, e[1] + (k ? 0.088 : 0.082), b.ear[2] + 0.008]} scale={k ? 1.16 : 1.0} tilt={-0.12}><Prop2 name="foam_crown" /></Worn>;
  if (name === 'moustache') return <Worn on={on} who={who} at={[0, b.lip[1] + 0.017, b.lip[2] + 0.006]}><Prop2 name="moustache" /></Worn>;
  if (name === 'bow_tie') return <Worn on={on} who={who} bone="neck_01" at={[0, b.neck[1] - (k ? 0.012 : 0.07), k ? 0.092 : 0.122]} scale={k ? 0.92 : 1.05} tilt={-0.15}><Prop2 name="bow_tie" /></Worn>;
  if (name === 'pigeon') return <Worn on={on} who={who} at={[0, b.top - (k ? 0.0 : 0.03), b.ear[2]]}><Prop name="pigeon" /></Worn>;
  return null;
}
function BoothInside() {
  const m = usePlate('boothin-all', INSIDE, true); const { step, pose, face, wear, cue } = useStage(); const who = useLine(); const n = useNarrow(); const [him, setHim] = useState<THREE.Object3D | null>(null); const [her, setHer] = useState<THREE.Object3D | null>(null); const posing = step === 'pose' || step === 'count' || step === 'look';
  const F: Record<string, Record<string, number>> = { boothPeace: { smile: 0.9 }, boothFolded: { serious: 0.7, browOne: 0.5 }, boothBunny: { smile: 0.8 }, boothStar: { serious: 0.5, browOne: 0.9 }, boothShocked: { surprise: 1 }, boothLaugh: { laugh: 1 } }; const f: Record<string, number> = cue === 'accident' ? { surprise: 0.95 } : face ? { [face]: 0.95 } : F[pose] ?? { smile: 0.7 };
  return (
    <>
      <Wall m={m} z={-0.55} w={8} h={7} order={-10} /><StopLight bg="#4a3f33" key1="#ffe3bd" fill="#ffd7a8" rim="#9fc4c0" floor="#7a2a24" k={1.1} a={2.6} b={2.2} c={1.4} /><SunLight position={[0.6, 3.6, 5]} color="#ffe6c4" intensity={2.6} box={2} />
      <Shot f={(_, a) => (n ? { p: [0, 1.13, 2.75], l: [0.01, 0.86, -0.1], fov: THREE.MathUtils.radToDeg(2 * Math.atan(0.68 / a / 2.75)) } : { p: [0, 1.13, 1.55], l: [0, 1.04, -0.2], fov: Math.min(50, 92 / a) })} />
      <CharacterRig who="him" position={[-0.27, 0, -0.06]} turn={0.08} clip={posing ? (cue === 'accident' ? 'sitShock' : pose) : said(who, 'him', 'sitTalk', 'sitIdle')} onReady={setHim} face={posing ? { ...f, ...(pose === 'boothBunny' && !face ? { browOne: 0.8 } : {}) } : { smile: 0.5 }} />
      <CharacterRig who="her" position={[0.29, 0, 0]} turn={-0.08} clip={posing ? (cue === 'accident' ? 'sitShock' : pose) : said(who, 'her', 'sitTalk', 'peek')} onReady={setHer} face={posing ? f : { smile: 0.7 }} />
      {posing && Object.entries(wear).map(([k, v]) => v && <Dress key={k + v} on={v === 'him' ? him : her} who={v} name={k} />)}
      {cue === 'accident' && <Crash />}<BoothCamera />
    </>
  );
}
/** shot three does not go to plan */
function Crash() { const t = useRef(0); const [p, setP] = useState<P3>([0.75, 1.75, 0.55]); useEffect(() => { sfx('flap'); }, []); useFrame((_, d) => { const a = t.current; t.current += Math.min(d, 0.05); if (a < 0.05 && t.current >= 0.05) setP([0.03, 1.14, 0.62]); }); return <Pigeon position={p} turn={0.35} flying scale={1.1} />; }
function BoothCamera() {
  const { step, beat, cue } = useStage(); const { gl, scene, size } = useThree(); const due = useRef(-1); useEffect(() => { due.current = step === 'count' && cue === 'snap' ? 0.02 : step === 'count' && cue === 'accident' ? 0.75 : -1; }, [beat, step, cue]);
  useFrame((_, d) => { if (due.current < 0) return; due.current -= Math.min(d, 0.05); if (due.current > 0) return; due.current = -1; const s = useStage.getState(); const c = new THREE.PerspectiveCamera(44); c.position.set(0, 1.16, 1.5); c.lookAt(0, 1.1, -0.1); sfx('shutter'); const url = capture(gl, scene, size, c, 1040, 800).toDataURL('image/jpeg', 0.92); const p = [...s.photos]; p[s.shot] = url; s.set({ photos: p, step: 'look', cue: s.cue === 'accident' ? 'accident' : '' }); }); return null;
}

/* ---------------------------------------------------------------- 06 */
const CAFE_EYE: Eye = { p: [0, 1.3, 3.9], pitch: 1, fov: 56 }; const WIN = { x: 1.6, y0: 0.9, y1: 2.72, z: -1.5 };
export const fogCanvas = () => { if (!FOG) { FOG = document.createElement('canvas'); FOG.width = 1024; FOG.height = 582; } return FOG; }; let FOG: HTMLCanvasElement | null = null; export const fogStrokes: [number, number][][] = [];
function fillFog() { const c = fogCanvas().getContext('2d')!; c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, 1024, 582); const g = c.createLinearGradient(0, 0, 0, 582); g.addColorStop(0, 'rgba(190,204,222,.40)'); g.addColorStop(1, 'rgba(205,216,230,.72)'); c.fillStyle = g; c.fillRect(0, 0, 1024, 582); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(232,240,250,${Math.random() * 0.1})`; c.beginPath(); c.arc(Math.random() * 1024, Math.random() * 582, 1 + Math.random() * 5, 0, 7); c.fill(); } fogStrokes.length = 0; }
function Fog() {
  const tex = useMemo(() => { fillFog(); const t = new THREE.CanvasTexture(fogCanvas()); t.colorSpace = THREE.SRGBColorSpace; return t; }, []); const { camera, size } = useThree(); const last = useRef<[number, number] | null>(null); const ray = useMemo(() => new THREE.Raycaster(), []); const pl = useMemo(() => new THREE.Plane(new THREE.Vector3(0, 0, 1), -WIN.z), []); const hit = useMemo(() => new THREE.Vector3(), []); const v2 = useMemo(() => new THREE.Vector2(), []); useEffect(() => () => tex.dispose(), [tex]);
  useFrame(() => {
    if (!pointer.down || useStage.getState().step !== 'play') { last.current = null; return; } ray.setFromCamera(v2.set((pointer.x / size.width) * 2 - 1, 1 - (pointer.y / size.height) * 2), camera); if (!ray.ray.intersectPlane(pl, hit)) return; const u = (hit.x + WIN.x) / (2 * WIN.x); const v = (WIN.y1 - hit.y) / (WIN.y1 - WIN.y0); if (u < 0 || u > 1 || v < 0 || v > 1) { last.current = null; return; }
    const p: [number, number] = [u * 1024, v * 582]; const c = fogCanvas().getContext('2d')!; c.globalCompositeOperation = 'destination-out'; c.lineCap = c.lineJoin = 'round'; c.lineWidth = 20; c.strokeStyle = 'rgba(0,0,0,.92)'; c.shadowColor = '#000'; c.shadowBlur = 5; c.beginPath(); const l = last.current ?? p; c.moveTo(...l); c.lineTo(p[0] + 0.01, p[1]); c.stroke(); c.globalCompositeOperation = 'source-over'; if (!last.current) fogStrokes.push([p]); else fogStrokes[fogStrokes.length - 1]?.push(p); last.current = p; tex.needsUpdate = true; if (!useStage.getState().holding) useStage.getState().set({ holding: true });
  });
  return <mesh position={[0, (WIN.y0 + WIN.y1) / 2, WIN.z]} renderOrder={-6}><planeGeometry args={[WIN.x * 2, WIN.y1 - WIN.y0]} /><meshBasicMaterial map={tex} transparent toneMapped={false} depthWrite={false} /></mesh>;
}
/** a cup that waits on its saucer and travels with the hand during a sip */
function Cup({ on, at, sip, spin }: { on: THREE.Object3D | null; at: P3; sip: boolean; spin: number }) {
  const g = useRef<THREE.Group>(null!); const t = useRef(9); const v = useMemo(() => [new THREE.Vector3(), new THREE.Vector3()], []); const B = useMemo(() => (on ? ['hand_r', 'index_02_r', 'middle_02_r'].map((q) => on.getObjectByName(q)) : []), [on]); useEffect(() => { if (sip) t.current = 0; }, [sip]);
  useFrame((_, d) => { t.current += Math.min(d, 0.05); const k = ez(t.current, 0.3, 0.75) * (1 - ez(t.current, 1.85, 2.4)); g.current.position.set(at[0], at[1] + 0.012, at[2]); g.current.rotation.set(0, spin, 0); if (k > 0 && B[1] && B[2]) { B[1].getWorldPosition(v[0]); B[2].getWorldPosition(v[1]); v[0].lerp(v[1], 0.5); v[0].y -= 0.035; g.current.position.lerp(v[0], k); g.current.rotation.z = -Math.sign(at[0]) * -0.5 * ez(t.current, 0.9, 1.2) * (1 - ez(t.current, 1.5, 1.8)); } });
  return <><Prop2 name="saucer" position={at} rotation={[0, spin, 0]} /><group ref={g}><Prop2 name="cup" /></group></>;
}
export function CafeBreak() {
  const m = usePlate('cafe-all', CAFE_EYE, true); const { step, cue, foam } = useStage(); const who = useLine(); const n = useNarrow(); const reduced = useTrip((s) => s.reduced); const [him, setHim] = useState<THREE.Object3D | null>(null); const [her, setHer] = useState<THREE.Object3D | null>(null); const { on, beat } = useCue(2.6); const x = n ? 0.6 : 0.78; const near = step === 'ask' || step === 'choose' || step === 'told' || step === 'untold'; const T = 0.747; const r = n ? 0.16 : 0.2; const turn = n ? 0.85 : 1.05;
  const act = (me: 'him' | 'her') => (on === 'sip-' + me ? 'sip' : (step === 'told' || step === 'untold') && me === 'her' && who !== 'her' ? 'sitLaugh' : said(who, me, 'sitTalk', 'sitIdle')); const b = BODY.him;
  return (
    <>
      <Wall m={m} z={-1.55} w={18} h={12} order={-10} /><Ground m={m} z0={-1.55} z1={3.8} w={14} order={-9} /><Fog /><group position={[0, 0.93, -1.53]}><Rain n={190} box={[3.1, 1.74, 0.03]} opacity={0.4} slant={0.25} /></group><StopLight bg="#4a3222" key1="#ffc88c" fill="#ffb878" rim="#a9c2ee" floor="#6b3a1d" k={1.15} a={2.2} b={2.2} c={2} />
      <SunLight position={[-1.3, 5.5, 1.6]} color="#ffbe7a" intensity={3.6} box={3} /><directionalLight position={[0.5, 2.6, 6]} intensity={1.5} color="#ffdcb4" /><Catcher opacity={0.45} size={[8, 5]} /><Motes n={24} box={[4, 2.4, 3]} color="#ffcf90" size={0.014} opacity={0.5} />
      <Shot key={near ? 'near' : 'wide'} ease={near ? 3 : 0} f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.28) * 0.03; const k = ez(t, 3.5, 7); if (near) return n ? { p: [-0.25 + s, 1.3, 3.1], l: [-0.22, 1.02, 0], fov: Math.min(50, 21 / a) } : { p: [-0.1 + s, 1.3, 2.75], l: [-0.12, 1.08, 0], fov: Math.min(35, 62 / a) }; return n ? { p: [s, 1.34, 3.8], l: [0, 0.86 + 0.32 * k, 0], fov: Math.min(55, 25.5 / a) } : { p: [s, 1.36, 3.2 - 0.25 * k], l: [0, 1.06 + 0.08 * k, 0], fov: Math.min(47, 84 / a) }; }} />
      <Prop2 name="cafe_chair" position={[-x - 0.04, 0, 0]} rotation={[0, turn, 0]} /><Prop2 name="cafe_chair" position={[x + 0.04, 0, 0]} rotation={[0, -turn, 0]} /><Prop2 name="cafe_table" position={[0, 0, 0.06]} scale={[n ? 0.86 : 1, 1, n ? 0.86 : 1]} />
      <CharacterRig who="him" position={[-x, 0, 0.02]} turn={turn} clip={act('him')} replay={on === 'sip-him' ? beat : 0} onReady={setHim} headTurn={near ? -0.62 : 0.12} face={step === 'untold' ? { browUp: 0.7, smile: 0.4 } : { smile: 0.55 }} />
      <CharacterRig who="her" position={[x, 0, 0.02]} turn={-turn} clip={act('her')} replay={on === 'sip-her' ? beat : 0} onReady={setHer} headTurn={-0.12} face={step === 'ask' || step === 'choose' ? { smile: 0.9, browOne: 0.7, lookR: 0.4 } : step === 'told' || step === 'untold' ? { laugh: 0.7 } : { smile: 0.8 }} />
      <Cup on={him} at={[-r, T, 0.16]} sip={cue === 'sip-him' && !!on} spin={2.4} /><Cup on={her} at={[r, T, 0.16]} sip={cue === 'sip-her' && !!on} spin={0.8} />
      {foam && <Worn on={him} who="him" at={[0, b.lip[1] + 0.021, b.lip[2] + 0.004]}><Foam /></Worn>}
      <Pigeon position={[n ? 0.36 : 0.3, 0.89, -1.33]} turn={-0.35} scale={1.05} />
      <Anchor id="cup-him" at={[-r, T + 0.05, 0.16]} /><Anchor id="cup-her" at={[r, T + 0.05, 0.16]} /><Anchor id="cameo" at={n ? [-0.55, 2.38, -1.5] : [2.2, 1.28, -1.35]} />
    </>
  );
}
function Foam() { return <group>{Array.from({ length: 26 }, (_, i) => { const u = (i / 25) * 2 - 1; const x = u * 0.034; return [x, 0.0032 * Math.sin(i * 2.4) - u * u * 0.008 + (Math.abs(u) < 0.12 ? -0.001 : 0.001), -u * u * 0.013 + 0.0012 * Math.cos(i * 1.7), 0.0062 * (1 - u * u * 0.4) + 0.0012 * Math.sin(i * 5)] as const; }).map(([x, y, z, r], i) => <mesh key={i} position={[x, y, z]} scale={[1, 0.85, 0.75]}><sphereGeometry args={[r, 12, 8]} /><meshStandardMaterial color="#fff6e6" roughness={0.9} /></mesh>)}</group>; }

/* ---------------------------------------------------------------- 07 */
function useSky() {
  const a0 = usePlateTexture(plateUrl('skyline-sunset-all')); const a1 = usePlateTexture(plateUrl('skyline-dusk-all')); const a2 = usePlateTexture(plateUrl('skyline-night-all')); const base = usePlate('skyline-sunset-all', EYE, true); const m = useMemo(() => { const c = base.clone(); c.uniforms = { a: { value: a0 }, b: { value: a1 }, c: { value: a2 }, k: { value: 0 }, t: { value: 0 }, pm: base.uniforms.pm };
    c.fragmentShader = 'uniform sampler2D a,b,c;uniform float k,t;varying vec4 q;void main(){vec2 u=clamp(q.xy/q.w*.5+.5,.0005,.9995);vec3 x=texture2D(a,u).rgb,y=texture2D(b,u).rgb,z=texture2D(c,u).rgb;float e=clamp(k*2.,0.,1.),f=clamp(k*2.-1.,0.,1.);float lit=dot(z,vec3(.33));vec3 o=mix(mix(x,y,e),z,f);o+=z*step(.12,lit)*smoothstep(.25,.7,k)*(1.-f)*.35;gl_FragColor=vec4(o,1.);\n#include <colorspace_fragment>\n}'; return c; }, [a0, a1, a2, base]); useEffect(() => () => m.dispose(), [m]); return m;
}
export function Skyline() {
  const m = useSky(); const step = useStage((s) => s.step); const who = useLine(); const n = useNarrow(); const reduced = useTrip((s) => s.reduced); const k = useRef(0); const sun = useRef<THREE.DirectionalLight>(null!); const lamp = useRef<THREE.PointLight>(null!); const lamp2 = useRef<THREE.PointLight>(null!); const fill = useRef<THREE.DirectionalLight>(null!); const { scene, gl, size } = useThree(); const set = useStage((s) => s.set); const shot = useRef(-1); const x = n ? 0.4 : 0.5;
  useEffect(() => { if (step === 'shot') shot.current = 0.7; }, [step]);
  useFrame((_, d) => {
    const want = useStage.getState().dusk; k.current += (want - k.current) * Math.min(1, d * 5); const q = k.current; m.uniforms.k.value = q; sun.current.intensity = 5 * (1 - ez(q, 0, 0.5)); lamp.current.intensity = lamp2.current.intensity = 5 * ez(q, 0.3, 0.9); fill.current.intensity = 1.9 + 0.5 * q; fill.current.color.setRGB(1 - 0.35 * q, 0.86 - 0.14 * q, 0.78 + 0.22 * q); scene.environmentIntensity = 1.2 - 0.15 * q;
    if (shot.current > 0) { shot.current -= Math.min(d, 0.05); if (shot.current <= 0) { sfx('shutter'); const c = new THREE.PerspectiveCamera(42); c.position.set(-0.22, 1.5, 2.5); c.lookAt(-0.22, 1.55, -1); set({ photos: [capture(gl, scene, size, c, 1500, 1000).toDataURL('image/jpeg', 0.92)], step: 'card' }); } }
  });
  const pose = step === 'shot' || step === 'card';
  return (
    <>
      <Wall m={m} z={-2.1} w={18} h={14} order={-10} /><Ground m={m} z0={-2.1} order={-9} /><StopLight bg="#6b5a66" key1="#ffd0a0" fill="#c8c4f0" rim="#ff9a55" floor="#7a5a50" k={1.2} />
      <directionalLight ref={sun} position={[4.7, 1.6, -8.8]} color="#ff9348" intensity={5} /><directionalLight ref={fill} position={[-1.5, 3.4, 7]} /><pointLight ref={lamp} position={[-1.85, 1.75, -1.7]} color="#ffb468" distance={6} /><pointLight ref={lamp2} position={[1.85, 1.75, -1.7]} color="#ffb468" distance={6} />
      <Shot f={(t, a) => { const s = reduced ? 0 : Math.sin(t * 0.28) * 0.05; const e = ez(t, 0, 6); return { p: [s, 1.56, 5.0 - 0.9 * e], l: [0, 2.35 - 0.8 * e, -2], fov: Math.min(n ? 54 : 50, 94 / a) }; }} />
      <CharacterRig who="him" position={[pose ? -0.98 : -x, 0, 0]} turn={pose ? 0.05 : 0.2} clip={pose ? 'photobomb' : step === 'play' ? 'deckIdle' : said(who, 'him')} hold={pose ? 1.4 : undefined} headTurn={step === 'play' ? 0.3 : 0.1} face={pose ? { laugh: 0.6, browUp: 0.7 } : { smile: 0.6 }} />
      <CharacterRig who="her" position={[pose ? 0.42 : x, 0, 0.05]} turn={pose ? -0.05 : -0.2} clip={pose ? 'wave' : step === 'play' ? 'deckIdle' : said(who, 'her')} hold={pose ? 1.1 : undefined} headTurn={step === 'play' ? -0.3 : -0.1} face={pose ? { laugh: 0.8 } : { smile: 0.8 }} />
      <Pigeon position={pose ? [1.28, 1.03, -2.0] : [n ? -0.95 : 1.2, 1.03, -2.05]} turn={-0.2} />
    </>
  );
}
