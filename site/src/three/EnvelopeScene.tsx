import { useEffect, useMemo, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { OPENING } from '../content';
import { useStage } from '../lib/story';
import { useTrip } from '../state';
import { Motes, Shot, StudioLight } from './bits';
import { paperTexture } from './textures';

const W = 3.3; const H = 2.2;
const shape = (p: number[][]) => { const s = new THREE.Shape(); p.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y))); return s; };
/** triangle with a softly rounded tip, like a real envelope flap */
function flapShape(depth: number) { const s = new THREE.Shape(); const w = W / 2; s.moveTo(-w, 0); s.lineTo(-0.2, -depth + 0.1); s.quadraticCurveTo(0, -depth - 0.06, 0.2, -depth + 0.1); s.lineTo(w, 0); s.closePath(); return s; }
function uvFit(g: THREE.BufferGeometry, dy = 0) { const p = g.attributes.position; const u = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { u[i * 2] = p.getX(i) / W + 0.5; u[i * 2 + 1] = (p.getY(i) + dy) / H + 0.5; } g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); return g; }
const ez = (t: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };

/** wax: an uneven blob, split along a jagged line so it can really crack */
function sealShape(side: 1 | -1 | 0) {
  const N = 160; const edge = (a: number) => 0.345 + 0.013 * Math.sin(a * 5 + 0.6) + 0.011 * Math.sin(a * 8 + 2) + 0.007 * Math.sin(a * 13 + 4); const at = (i: number) => { const a = Math.PI / 2 - (i / N) * Math.PI * 2; const q = edge(a); return [Math.cos(a) * q, Math.sin(a) * q]; };
  const zig: number[][] = [[0.0, 0.24], [0.035, 0.15], [-0.03, 0.06], [0.03, -0.03], [-0.035, -0.13], [0.02, -0.23]]; const P: number[][] = [];
  if (!side) for (let i = 0; i < N; i++) P.push(at(i)); else if (side > 0) { for (let i = 0; i <= N / 2; i++) P.push(at(i)); P.push(...[...zig].reverse()); } else { for (let i = N / 2; i <= N; i++) P.push(at(i)); P.push(...zig); }
  const g = new THREE.ExtrudeGeometry(shape(P), { depth: 0.035, bevelEnabled: true, bevelThickness: 0.04, bevelSize: side ? 0.012 : 0.034, bevelOffset: side ? -0.01 : -0.012, bevelSegments: side ? 3 : 8 }); const p = g.attributes.position; const u = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { u[i * 2] = p.getX(i) / 0.8 + 0.5; u[i * 2 + 1] = p.getY(i) / 0.8 + 0.5; } g.setAttribute('uv', new THREE.BufferAttribute(u, 2)); return g;
}
/** the pressed picture in the wax: a ring, a compass star and a small aeroplane */
function sealBump(c: CanvasRenderingContext2D) {
  c.fillStyle = '#808080'; c.fillRect(0, 0, 512, 512); c.translate(256, 256); c.filter = 'blur(2px)'; c.lineWidth = 9; c.strokeStyle = '#1c1c1c'; c.beginPath(); c.arc(0, 0, 158, 0, 7); c.stroke(); c.fillStyle = '#5e5e5e'; c.beginPath(); c.arc(0, 0, 152, 0, 7); c.fill();
  for (const [n, a, l, w] of [[4, Math.PI / 4, 84, 15], [4, 0, 138, 22]]) for (let i = 0; i < n; i++) { c.save(); c.rotate(a + (i * Math.PI) / 2); c.fillStyle = '#b8b8b8'; c.beginPath(); c.moveTo(0, -l); c.lineTo(w, -w); c.lineTo(0, 0); c.fill(); c.fillStyle = '#8e8e8e'; c.beginPath(); c.moveTo(0, -l); c.lineTo(-w, -w); c.lineTo(0, 0); c.fill(); c.restore(); }
  c.fillStyle = '#5e5e5e'; c.beginPath(); c.arc(0, 0, 56, 0, 7); c.fill(); c.rotate(0.75); c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(0, -46); c.quadraticCurveTo(9, -34, 8, -14); c.lineTo(46, 12); c.lineTo(46, 21); c.lineTo(8, 9); c.lineTo(6, 32); c.lineTo(18, 41); c.lineTo(18, 47); c.lineTo(0, 42); c.lineTo(-18, 47); c.lineTo(-18, 41); c.lineTo(-6, 32); c.lineTo(-8, 9); c.lineTo(-46, 21); c.lineTo(-46, 12); c.lineTo(-8, -14); c.quadraticCurveTo(-9, -34, 0, -46); c.fill();
}
function bump() { const e = document.createElement('canvas'); e.width = e.height = 512; sealBump(e.getContext('2d')!); return new THREE.CanvasTexture(e); }

/** outline of the closed flap in texture pixels */
const V = (c: CanvasRenderingContext2D, d = 0) => { c.beginPath(); c.moveTo(0, d); c.lineTo(450, 382 + d); c.quadraticCurveTo(512, 432 + d, 574, 382 + d); c.lineTo(1024, d); };
function pocket(c: CanvasRenderingContext2D, name: boolean) {
  c.save(); c.lineJoin = 'round'; c.shadowColor = 'rgba(70,44,16,.75)'; c.shadowBlur = 26; c.shadowOffsetY = 9; c.fillStyle = '#cdb88d'; V(c); c.closePath(); c.fill(); c.restore();
  c.save(); c.shadowColor = 'rgba(80,52,20,.5)'; c.shadowBlur = 9; c.shadowOffsetY = -3; c.fillStyle = '#eadcbd'; c.beginPath(); c.moveTo(0, 700); c.lineTo(474, 346); c.quadraticCurveTo(512, 320, 550, 346); c.lineTo(1024, 700); c.fill(); c.restore(); c.save(); V(c); c.closePath(); c.clip(); c.fillStyle = '#cdb88d'; c.fillRect(0, 0, 1024, 700); c.restore();
  if (!name) return; c.fillStyle = '#29283c'; c.font = '600 112px Caveat, cursive'; c.textAlign = 'center'; c.save(); c.translate(512, 640); c.rotate(-0.025); c.fillText(OPENING.addressed, 0, 0); c.restore();
}
function flapFace(c: CanvasRenderingContext2D) { const g = c.createLinearGradient(0, 0, 0, 430); g.addColorStop(0, 'rgba(120,86,40,.20)'); g.addColorStop(0.12, 'rgba(255,250,235,.16)'); g.addColorStop(1, 'rgba(255,250,235,.10)'); c.fillStyle = g; c.fillRect(0, 0, 1024, 700); c.lineWidth = 5; c.strokeStyle = 'rgba(255,253,244,.85)'; V(c, -4); c.stroke(); c.lineWidth = 2; c.strokeStyle = 'rgba(130,96,48,.55)'; V(c, 0); c.stroke(); }

export function EnvelopeScene() {
  const opened = useStage((s) => s.opened); const reduced = useTrip((s) => s.reduced); const next = useTrip((s) => s.next); const root = useRef<THREE.Group>(null!); const flap = useRef<THREE.Group>(null!); const letter = useRef<THREE.Mesh>(null!); const a = useRef<THREE.Mesh>(null!); const b = useRef<THREE.Mesh>(null!); const whole = useRef<THREE.Mesh>(null!); const t = useRef(0); const done = useRef(false);
  const [font, setFont] = useState(false); useEffect(() => { let on = true; document.fonts.load('600 90px Caveat', OPENING.addressed).finally(() => on && setFont(true)); return () => { on = false; }; }, []);
  const g = useMemo(() => { const w = W / 2; const h = H / 2; return { back: uvFit(new THREE.ShapeGeometry(shape([[-w, -h], [w, -h], [w, h], [-w, h]]))), left: uvFit(new THREE.ShapeGeometry(shape([[-w, h], [0.12, -0.1], [-w, -h]]))), right: uvFit(new THREE.ShapeGeometry(shape([[w, h], [w, -h], [-0.12, -0.1]]))), low: uvFit(new THREE.ShapeGeometry(shape([[-w, -h], [w, -h], [0.12, 0.02], [0, 0.07], [-0.12, 0.02]]))), flap: uvFit(new THREE.ShapeGeometry(flapShape(1.3), 24), H / 2), s0: sealShape(0), s1: sealShape(1), s2: sealShape(-1) }; }, []);
  const tex = useMemo(() => ({
    outer: paperTexture('env', '#e9dcc0'), inner: paperTexture('envin', '#22365c', (c) => { c.strokeStyle = 'rgba(217,184,120,.5)'; c.lineWidth = 2; for (let x = 0; x < 1024; x += 64) for (let y = 0; y < 700; y += 64) { c.beginPath(); c.moveTo(x + 32, y + 18); c.lineTo(x + 36, y + 28); c.lineTo(x + 46, y + 32); c.lineTo(x + 36, y + 36); c.lineTo(x + 32, y + 46); c.lineTo(x + 28, y + 36); c.lineTo(x + 18, y + 32); c.lineTo(x + 28, y + 28); c.closePath(); c.stroke(); } }),
    name: paperTexture(font ? 'envname' : 'envlow', '#ecdfc3', (c) => pocket(c, font)), flap: paperTexture('envflap', '#ecdfc3', flapFace),
    letter: paperTexture('sheet', '#f7efdf'), bump: bump(),
  }), [font]);
  useEffect(() => () => Object.values(g).forEach((x) => x.dispose()), [g]);
  useFrame(({ clock, pointer }, d) => {
    const dt = Math.min(d, 0.05); const e = clock.elapsedTime; if (opened) t.current += dt * (reduced ? 2 : 1); const q = t.current;
    root.current.rotation.set(-0.10 + Math.sin(e * 0.7) * 0.025 - pointer.y * 0.05, Math.sin(e * 0.5) * 0.06 + pointer.x * 0.09, Math.sin(e * 0.43) * 0.015 - 0.02); root.current.position.y = Math.sin(e * 0.9) * 0.05 - ez(q, 1.3, 2.6) * 0.75;
    const cr = ez(q, 0.12, 0.3); const fall = Math.max(0, q - 0.35); a.current.position.set(0.02 * cr + fall * 0.55, -0.2 - fall * fall * 3.4, 0.1 + cr * 0.03 + fall * 0.35); a.current.rotation.set(fall * 2, fall, -cr * 0.07 - fall * 1.6); b.current.position.set(-0.02 * cr - fall * 0.5, -0.2 - fall * fall * 3.1, 0.1 + cr * 0.03 + fall * 0.3); b.current.rotation.set(fall * 1.5, -fall, cr * 0.07 + fall * 1.4);
    whole.current.visible = q < 0.12; a.current.visible = b.current.visible = q >= 0.12 && fall < 1.3; flap.current.rotation.x = -Math.PI * 0.985 * ez(q, 0.55, 1.35); flap.current.position.z = 0.05 - 0.06 * ez(q, 0.8, 1.35);
    letter.current.position.set(0, -0.02 + 1.75 * ez(q, 1.35, 2.35), 0.012 + 0.5 * ez(q, 2.2, 2.9)); if (q > 3.0 && !done.current) { done.current = true; next(); }
  });
  const paper = (map: THREE.Texture, side: THREE.Side = THREE.FrontSide) => <meshStandardMaterial map={map} roughness={0.85} side={side} envMapIntensity={0.7} />;
  return (
    <>
      <color attach="background" args={['#0b1428']} /><StudioLight intensity={0.55} />
      <spotLight position={[2.5, 4, 5]} angle={0.55} penumbra={1} intensity={110} color="#ffe2b8" castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0004} shadow-normalBias={0.01} />
      <pointLight position={[-4, -1, 2]} intensity={10} color="#6f8fd6" />
      <Shot ease={3} f={(_, asp) => { const z = Math.max(5.6, 5.7 / asp); const q = t.current; const k = ez(q, 1.5, 3); return { p: [0, 0.12 + k * 0.55, z - k * z * 0.5], l: [0, 0.02 + k * 0.75, 0], fov: 38 }; }} />
      <Motes n={reduced ? 60 : 200} box={[12, 8, 7]} color="#ffdf9e" size={0.035} /><Motes n={160} box={[26, 16, 1]} color="#cfdcff" size={0.07} drift={0.02} opacity={0.6} />
      <group ref={root}>
        <mesh geometry={g.back} position={[0, 0, -0.012]} receiveShadow>{paper(tex.inner)}</mesh><mesh geometry={g.back} position={[0, 0, -0.02]} rotation={[0, Math.PI, 0]}>{paper(tex.outer)}</mesh>
        <mesh ref={letter} castShadow receiveShadow><planeGeometry args={[W * 0.93, H * 0.9]} />{paper(tex.letter, THREE.DoubleSide)}</mesh>
        <mesh geometry={g.left} position={[0, 0, 0.022]} castShadow receiveShadow>{paper(tex.name)}</mesh><mesh geometry={g.right} position={[0, 0, 0.022]} castShadow receiveShadow>{paper(tex.name)}</mesh><mesh geometry={g.low} position={[0, 0, 0.034]} castShadow receiveShadow>{paper(tex.name)}</mesh>
        <group ref={flap} position={[0, H / 2, 0.05]}><mesh geometry={g.flap} castShadow receiveShadow>{paper(tex.flap)}</mesh><mesh geometry={g.flap} position={[0, 0, -0.004]}><meshStandardMaterial map={tex.inner} roughness={0.8} side={THREE.BackSide} /></mesh></group>
        {[a, b, whole].map((r, i) => <mesh key={i} ref={r} geometry={[g.s1, g.s2, g.s0][i]} position={[0, -0.2, 0.1]} castShadow><meshPhysicalMaterial color="#6b0f22" roughness={0.34} clearcoat={0.6} clearcoatRoughness={0.25} bumpMap={tex.bump} bumpScale={9} envMapIntensity={1.2} /></mesh>)}
      </group>
    </>
  );
}
