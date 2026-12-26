import { useEffect, useMemo, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { RoundedBox } from '@react-three/drei';
import * as THREE from 'three';
import { plateUrl } from '../lib/assets';
import { usePlateTexture } from '../lib/plates';
import { sfx } from '../lib/audio';
import { useStage } from '../lib/story';
import { useTrip } from '../state';
import { CharacterRig } from './CharacterRig';
import { Clouds, Motes, Prop, Shot, Sky, StudioLight } from './bits';
import { cloudTexture, dotTexture, drawn } from './textures';
const ez = (t: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };

/** quiet starlit backdrop behind the letter, the question and the celebration */
export function NightScene() {
  return <><color attach="background" args={['#0b1428']} /><Shot f={(t) => ({ p: [Math.sin(t * 0.1) * 0.3, 0, 6], l: [0, 0, 0], fov: 40 })} /><Motes n={220} box={[18, 11, 6]} color="#ffdf9e" size={0.04} /><Motes n={220} box={[28, 18, 1]} color="#cfdcff" size={0.07} drift={0.02} opacity={0.6} /></>;
}

/** first full look at both of them, cabin bags and a high-five (tap to repeat it) */
export function RevealScene() {
  const five = useStage((s) => s.five); const [clip, setClip] = useState('idle'); const reduced = useTrip((s) => s.reduced);
  useEffect(() => { const a = setTimeout(() => { setClip('highFive'); }, five ? 0 : 1700); const c = setTimeout(() => sfx('clap'), (five ? 0 : 1700) + 620); const b = setTimeout(() => setClip('idle'), (five ? 0 : 1700) + 1300); return () => { clearTimeout(a); clearTimeout(b); clearTimeout(c); }; }, [five]);
  const face: Record<string, number> = clip === 'highFive' ? { laugh: 0.75, browUp: 0.4 } : { smile: 0.75 };
  return (
    <>
      <color attach="background" args={['#101b33']} /><fog attach="fog" args={['#101b33', 7, 15]} /><StudioLight intensity={0.85} />
      <spotLight position={[1.6, 3.9, 4.6]} angle={0.5} penumbra={0.9} intensity={165} color="#fff0dc" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0003} shadow-normalBias={0.02} /><spotLight position={[-3, 3.4, -3]} angle={0.7} penumbra={1} intensity={110} color="#d9b878" />
      <Shot f={(t, a) => { const k = reduced ? 1 : ez(t, 0, 2.6); const d = a < 1 ? Math.max(5.9, 3.5 / Math.max(a, 0.5)) : 4.6; return { p: [Math.sin((1 - k) * 0.5) * d, 1.15 + (1 - k) * 0.25, d * (1.18 - 0.18 * k)], l: [0, a < 1 ? 0.82 : 0.95, 0], fov: 33 }; }} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><circleGeometry args={[14, 48]} /><meshStandardMaterial color="#1b2947" roughness={0.8} /></mesh>
      <CharacterRig who="him" position={[-0.455, 0, 0]} clip={clip} face={face} replay={five} headTurn={clip === 'idle' ? 0.14 : 0} /><CharacterRig who="her" position={[0.455, 0, 0]} clip={clip} face={face} replay={five} headTurn={clip === 'idle' ? -0.14 : 0} />
      <Prop name="bag_navy" position={[-1.04, 0, 0.06]} rotation={[0, 0.3, 0]} /><Prop name="bag_wine" position={[1.0, 0, 0.1]} rotation={[0, -0.35, 0]} scale={0.94} />
      <Motes n={90} box={[7, 4, 4]} color="#ffdf9e" size={0.025} />
    </>
  );
}

const runway = () => drawn('runway', 256, 2048, (c) => { c.fillStyle = '#2c2d33'; c.fillRect(0, 0, 256, 2048); for (let i = 0; i < 9000; i++) { c.fillStyle = Math.random() > 0.5 ? '#ffffff08' : '#0000001c'; c.fillRect(Math.random() * 256, Math.random() * 2048, 2, 7); } c.fillStyle = '#e9e0cc'; for (let y = 0; y < 2048; y += 256) c.fillRect(124, y, 8, 140); c.fillRect(12, 0, 4, 2048); c.fillRect(240, 0, 4, 2048); });
export function TakeoffScene() {
  const p = useRef<THREE.Group>(null!); const t = useRef(0); const next = useTrip((s) => s.next); const done = useRef(false); const map = useMemo(() => { const m = runway(); m.wrapS = m.wrapT = THREE.RepeatWrapping; m.repeat.set(1, 6); return m; }, []);
  useEffect(() => { sfx('takeoff'); }, []); const pos = (q: number) => { const z = 26 - 1.9 * q * q; const u = Math.max(0, q - 2.3); return [0, 0.42 + u * u * 1.15, z]; };
  useFrame((_, d) => { t.current += Math.min(d, 0.05); const q = t.current; const [x, y, z] = pos(q); p.current.position.set(x, y, z); p.current.rotation.x = 0.2 * ez(q, 1.9, 2.8); if (q > 5.3 && !done.current) { done.current = true; next(); } });
  const lights = useMemo(() => { const a: number[] = []; for (let z = 40; z > -120; z -= 3) a.push(-3.3, 0.06, z, 3.3, 0.06, z); return new Float32Array(a); }, []);
  return (
    <>
      <Sky stops={['#f3b47c', '#8d7fa3', '#1c2f5c']} /><fog attach="fog" args={['#c99a86', 30, 130]} /><StudioLight intensity={0.8} /><directionalLight position={[-6, 3, -6]} intensity={3} color="#ffc48a" />
      <Shot f={(t2, a) => { const [, y, z] = pos(t2); const s = a < 1 ? 2.1 : 1; return { p: [4.6 * s - t2 * 0.3, 1.0 + y * 0.35, z - 5.2 * s + t2 * 1.4], l: [0, y + 0.1, z - 0.4], fov: 42 }; }} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, -40]}><planeGeometry args={[400, 260]} /><meshStandardMaterial color="#3d4a36" roughness={1} /></mesh><mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -40]}><planeGeometry args={[7, 170]} /><meshStandardMaterial map={map} roughness={0.75} /></mesh>
      <points><bufferGeometry><bufferAttribute attach="attributes-position" args={[lights, 3]} /></bufferGeometry><pointsMaterial map={dotTexture()} transparent depthWrite={false} color="#ffd98f" size={0.34} toneMapped={false} /></points>
      <group ref={p}><Prop name="airliner" rotation={[0, Math.PI, 0]} /></group><Clouds n={14} box={[-60, 60, 12, 30, -110, -60]} size={[24, 46]} color="#ffd2ad" opacity={0.75} />
    </>
  );
}

/** two seats by the window */
function windowWall() { const s = new THREE.Shape(); s.moveTo(-3, -0.2); s.lineTo(3, -0.2); s.lineTo(3, 2.6); s.lineTo(-3, 2.6); s.closePath(); for (const x of [-1.62, -0.86, -0.1, 0.66, 1.42]) { const h = new THREE.Path(); const w = 0.15; const t = 0.225; const y = 1.12; const r = 0.13; h.moveTo(x - w + r, y - t); h.lineTo(x + w - r, y - t); h.quadraticCurveTo(x + w, y - t, x + w, y - t + r); h.lineTo(x + w, y + t - r); h.quadraticCurveTo(x + w, y + t, x + w - r, y + t); h.lineTo(x - w + r, y + t); h.quadraticCurveTo(x - w, y + t, x - w, y + t - r); h.lineTo(x - w, y - t + r); h.quadraticCurveTo(x - w, y - t, x - w + r, y - t); s.holes.push(h); } return new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: true, bevelSize: 0.028, bevelThickness: 0.03, bevelOffset: -0.028, bevelSegments: 4 }); }
function Seat({ x, z = 0 }: { x: number; z?: number }) {
  const m = <meshStandardMaterial color="#1c2c50" roughness={0.75} />;
  return <group position={[x, 0, z]}><RoundedBox args={[0.5, 0.15, 0.54]} radius={0.05} position={[0, 0.365, -0.18]} castShadow receiveShadow>{m}</RoundedBox><RoundedBox args={[0.5, 0.86, 0.14]} radius={0.06} position={[0, 0.80, -0.50]} rotation={[-0.09, 0, 0]} castShadow receiveShadow>{m}</RoundedBox><RoundedBox args={[0.36, 0.22, 0.12]} radius={0.05} position={[0, 1.24, -0.53]} rotation={[-0.09, 0, 0]} castShadow><meshStandardMaterial color="#e9dcc0" roughness={0.9} /></RoundedBox><RoundedBox args={[0.46, 0.3, 0.42]} radius={0.03} position={[0, 0.15, -0.2]}><meshStandardMaterial color="#3a3d45" roughness={0.6} /></RoundedBox>{[-0.28, 0.28].map((s) => <RoundedBox key={s} args={[0.05, 0.05, 0.42]} radius={0.02} position={[s, 0.6, -0.24]} castShadow><meshStandardMaterial color="#8d7347" roughness={0.5} /></RoundedBox>)}</group>;
}
export function CabinScene() {
  const line = useStage((s) => s.line); const wall = useMemo(windowWall, []); useEffect(() => () => wall.dispose(), [wall]);
  return (
    <>
      <color attach="background" args={['#cfc4b2']} /><StudioLight intensity={1.25} warm={0} /><pointLight position={[0.9, 1.75, 1.6]} intensity={5} color="#ffe9cc" /><pointLight position={[-0.4, 1.7, 1.3]} intensity={2.5} color="#fff4e2" />
      <directionalLight position={[-4, 3.2, 1.6]} intensity={3.4} color="#ffe6c0" castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} shadow-normalBias={0.02}><orthographicCamera attach="shadow-camera" args={[-2, 2, 2, -2, 0.1, 9]} /></directionalLight>
      <Shot f={(t, a) => (a < 1 ? { p: [0.62 + Math.sin(t * 0.3) * 0.03, 1.38, 2.75], l: [-0.26, 0.96, -0.1], fov: 46 } : { p: [0.95 + Math.sin(t * 0.3) * 0.04, 1.36, 1.95], l: [-0.28, 0.93, -0.15], fov: 42 })} />
      <mesh geometry={wall} position={[-0.86, 0, 0]} rotation={[0, Math.PI / 2, 0]} castShadow receiveShadow><meshStandardMaterial color="#e7dfd0" roughness={0.7} /></mesh>
      <mesh position={[-3.4, 1.4, 0]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[16, 9]} /><meshBasicMaterial map={drawn('winsky', 8, 256, (c) => { const g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#4f86c6'); g.addColorStop(0.5, '#a9cbe8'); g.addColorStop(0.62, '#f3e3cc'); g.addColorStop(1, '#fff6e8'); c.fillStyle = g; c.fillRect(0, 0, 8, 256); })} toneMapped={false} /></mesh>
      <Clouds n={14} box={[-3.1, -2.2, 0.2, 1.05, -5, 5]} size={[1.4, 2.6]} speed={[0, 0, -0.45]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[9, 9]} /><meshStandardMaterial color="#26324f" roughness={0.95} /></mesh><mesh position={[0, 1.3, -2.1]}><planeGeometry args={[9, 3]} /><meshStandardMaterial color="#cfc4b2" roughness={0.9} /></mesh><RoundedBox args={[1.5, 0.34, 4.4]} radius={0.1} position={[-0.35, 2.2, -0.9]}><meshStandardMaterial color="#ddd3c2" roughness={0.6} /></RoundedBox>
      {[-0.46, 0.14, 1.35].map((x) => <Seat key={x} x={x} />)}{[-0.46, 0.14, 1.35].map((x) => <Seat key={'b' + x} x={x} z={-0.98} />)}
      <CharacterRig who="her" position={[-0.46, 0, 0.32]} clip="sitIdle" headTurn={line?.who === 'him' ? 0.25 : -0.55} face={{ smile: 0.8, browUp: 0.35 }} /><CharacterRig who="him" position={[0.14, 0, 0.36]} clip="sitIdle" headTurn={-0.5} face={line?.who === 'him' ? { serious: 0.4, browOne: 0.7 } : { smile: 0.15, browUp: 0.7, lookL: 0.4 }} />
    </>
  );
}

/** down through cloud until the skyline opens up */
export function DescentScene() {
  const far = usePlateTexture(plateUrl('bridge-far')); const t = useRef(0); const g = useRef<THREE.Group>(null!); const pl = useRef<THREE.Group>(null!); const next = useTrip((s) => s.next); const done = useRef(false);
  const C = useMemo(() => Array.from({ length: 26 }, (_, i) => ({ x: ((i * 7.3) % 17) - 8.5, y: ((i * 4.7) % 9) - 4.5, z: -i * 1.15, s: 7 + ((i * 3.1) % 5), k: i % 4 })), []);
  useFrame((_, d) => { t.current += Math.min(d, 0.05); const q = t.current; g.current.children.forEach((o, i) => { const c = C[i]; o.position.set(c.x * (1 + q * 0.12), c.y + q * 0.35, c.z + q * 7.2); ((o as THREE.Sprite).material).opacity = 0.95 * ez(-o.position.z, -5.5, -1); }); pl.current.position.set(-5 + q * 1.9, 2.1 - q * 0.26, -9); if (q > 5.6 && !done.current) { done.current = true; next(); } });
  return (
    <>
      <color attach="background" args={['#ecd9c2']} /><StudioLight /><directionalLight position={[-5, 3, -4]} intensity={2.5} color="#ffd09a" />
      <Shot f={(q) => ({ p: [0, 0.6 - q * 0.05, 6 - q * 0.12], l: [0, 0.4 - q * 0.04, 0], fov: 46 })} />
      <mesh position={[0, -0.6, -26]}><planeGeometry args={[60, 33.75]} /><meshBasicMaterial map={far} toneMapped={false} /></mesh>
      <group ref={pl} rotation={[-0.06, 1.35, 0.05]} scale={0.62}><Prop name="airliner" /></group>
      <group ref={g}>{C.map((c, i) => <sprite key={i} scale={[c.s, c.s * 0.62, 1]}><spriteMaterial map={cloudTexture(c.k)} transparent depthWrite={false} toneMapped={false} /></sprite>)}</group>
    </>
  );
}
