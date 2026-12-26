import { useEffect, useMemo, useRef, useState } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { plateUrl } from '../lib/assets';
import { usePlateTexture } from '../lib/plates';
import { sfx } from '../lib/audio';
import { useStage } from '../lib/story';
import { useTrip } from '../state';
import { CharacterRig } from './CharacterRig';
import { Motes, Pigeon, Prop, Shot, StudioLight } from './bits';

/** The Blender camera that rendered the backgrounds (see blender/web/bridge.py). Each layer is projected back onto simple geometry from here. */
function plateCamera() { const c = new THREE.PerspectiveCamera(60, 16 / 9, 0.05, 400); c.position.set(0, 1.56, 5.6); c.rotation.x = THREE.MathUtils.degToRad(3); c.updateMatrixWorld(); c.updateProjectionMatrix(); return new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); }
function usePlate(layer: 'far' | 'mid' | 'deck') {
  const map = usePlateTexture(plateUrl('bridge-' + layer));
  const m = useMemo(() => { 
    return new THREE.ShaderMaterial({ uniforms: { map: { value: map }, pm: { value: plateCamera() } }, side: THREE.DoubleSide, depthTest: false, depthWrite: false, toneMapped: false, transparent: false, blending: layer === 'far' ? THREE.NoBlending : THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      vertexShader: 'uniform mat4 pm;varying vec4 q;void main(){vec4 w=modelMatrix*vec4(position,1.);q=pm*w;gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: 'uniform sampler2D map;varying vec4 q;void main(){vec2 u=clamp(q.xy/q.w*.5+.5,.0005,.9995);gl_FragColor=texture2D(map,u);\n#include <colorspace_fragment>\n}' }); }, [map, layer]);
  useEffect(() => () => m.dispose(), [m]); return m;
}
function Backdrop() {
  const far = usePlate('far'); const mid = usePlate('mid'); const deck = usePlate('deck');
  return (
    <>
      <mesh material={far} position={[0, 0, -90]} renderOrder={-9} frustumCulled={false}><planeGeometry args={[420, 260]} /></mesh>
      <mesh material={mid} position={[0, 0, -24]} renderOrder={-8} frustumCulled={false}><planeGeometry args={[130, 90]} /></mesh>
      <mesh material={deck} position={[0, 0, -23.9]} renderOrder={-7.5} frustumCulled={false}><planeGeometry args={[130, 90]} /></mesh>
      <mesh material={deck} position={[0, 0, -37]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={-7} frustumCulled={false}><planeGeometry args={[5.98, 82, 1, 60]} /></mesh>
      {[-2.95, 2.95].map((x) => <mesh key={x} material={deck} position={[x, 1.95, -37]} rotation={[0, Math.PI / 2, 0]} renderOrder={-6} frustumCulled={false}><planeGeometry args={[82, 3.92, 60, 1]} /></mesh>)}
    </>
  );
}
/** a few gulls, far off over the river */
function Gulls() {
  const g = useRef<THREE.Group>(null!); const geo = useMemo(() => { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, -1, 0.35, 0.1, -0.35, 0.22, -0.2, 0, 0, 0, 0.35, 0.22, -0.2, 1, 0.35, 0.1], 3)); return b; }, []);
  useFrame(({ clock }) => { const t = clock.elapsedTime; g.current.children.forEach((o, i) => { const u = ((t * 0.02 + i * 0.27) % 1.2) - 0.1; o.position.set(-26 + u * 52, 8 + i * 1.6 + Math.sin(t * 0.6 + i * 2), -40 - i * 3); o.scale.set(0.5, 0.5 * Math.sin(t * (3.4 + i * 0.3) + i), 0.5); }); });
  return <group ref={g}>{[0, 1, 2, 3].map((i) => <mesh key={i} geometry={geo} renderOrder={-5}><meshBasicMaterial color="#5b4a3c" side={THREE.DoubleSide} toneMapped={false} /></mesh>)}</group>;
}

/** the camera in Shivank's hands: sits exactly between his two palms */
function HeldCamera({ who, show }: { who: THREE.Object3D | null; show: boolean }) {
  const g = useRef<THREE.Group>(null!); const a = useMemo(() => new THREE.Vector3(), []); const b = useMemo(() => new THREE.Vector3(), []); const q = useMemo(() => new THREE.Quaternion(), []);
  const B = useMemo(() => (who ? ['middle_01_l', 'middle_01_r', 'head'].map((n) => who.getObjectByName(n)) : []), [who]);
  useFrame(() => { g.current.visible = show && B.length === 3 && B.every(Boolean); if (!g.current.visible) return; B[0]!.getWorldPosition(a); B[1]!.getWorldPosition(b); a.lerp(b, 0.5); who!.getWorldQuaternion(q); g.current.quaternion.copy(q); g.current.position.copy(a).y += 0.015; });
  return <group ref={g} name="held-camera" visible={false}><Prop name="camera" /></group>;
}

const SHOOT: Record<'him' | 'her', { p: (n: boolean) => [number, number, number]; turn: number }> = { him: { p: (n) => [n ? -0.42 : -0.95, 0, 1.75], turn: 2.52 }, her: { p: (n) => [n ? 0.28 : 0.42, 0, 0], turn: -0.36 } };

const BOMB: [number, number, number] = [-0.74, 0, 0.35];

export function BrooklynBridge() {
  const step = useStage((s) => s.bridge); const line = useStage((s) => s.line); const { size } = useThree(); const narrow = size.width / size.height < 0.9; const shooting = step !== 'arrive' && step !== 'done';
  const [him, setHim] = useState<THREE.Object3D | null>(null); const low = useTrip((s) => s.quality === 'low'); const reduced = useTrip((s) => s.reduced);
  const bird = step === 'shot1' ? 'air' : step === 'arrive' ? 'far' : 'deck';
  const clipHim = !shooting ? (line?.who === 'him' ? 'talk' : 'idle') : step === 'shot2' ? 'photobomb' : step === 'ready' || step === 'ready2' || step === 'shot1' ? 'takePhoto' : line?.who === 'him' ? 'talk' : 'idle';
  const clipHer = !shooting ? (line?.who === 'her' ? 'talk' : 'idle') : step === 'ready' ? 'wave' : step === 'shot1' ? 'startled' : step === 'ready2' ? 'hairFlip' : step === 'shot2' ? 'laugh' : line?.who === 'her' ? 'talk' : 'idle';
  const P = SHOOT; const him0 = P.him.p(narrow);
  return (
    <>
      <Backdrop /><Gulls /><StudioLight intensity={1.35} />
      <directionalLight position={[-6.66, 4.4, -13.1]} intensity={7} color="#ffc58a" castShadow={!low} shadow-mapSize={[2048, 2048]} shadow-bias={-0.0003} shadow-normalBias={0.02}><orthographicCamera attach="shadow-camera" args={[-5, 5, 6, -6, 1, 26]} /></directionalLight>
      <directionalLight position={[2.5, 3.2, 7]} intensity={2.1} color="#ffe9cf" />
      {!low && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.002, -1]} receiveShadow><planeGeometry args={[5.4, 14]} /><shadowMaterial color="#1b0f08" opacity={0.42} /></mesh>}
      <Motes n={70} box={[7, 3.4, 7]} color="#ffd79a" size={0.028} />
      <Shot key={shooting ? 'b' : 'a'} f={(t, a) => {
        const s = reduced ? 0 : 1; const sway = Math.sin(t * 0.35) * 0.05 * s;
        if (shooting) return narrow ? { p: [0.05 + sway, 1.5, 4.75], l: [-0.02, 1.12, 0], fov: 50 } : { p: [0.1 + sway, 1.48, 4.1], l: [-0.05, 1.12, 0], fov: Math.min(48, 88 / a) };
        const k = step === 'done' ? 1 : ez(t, 0, 6.5); return { p: [sway, 1.56 + (1 - k) * 0.06 * s, 5.35], l: [0, 1.95 - 0.62 * k, 0], fov: Math.min(54 - 3 * k, 96 / a) };
      }} />
      {shooting ? (
        <>
          <CharacterRig key="h2" who="him" position={step === 'shot2' ? BOMB : him0} turn={step === 'shot2' ? -0.1 : P.him.turn} clip={clipHim} hold={step === 'ready' || step === 'ready2' ? 0.95 : undefined} onReady={setHim} face={step === 'shot2' ? { laugh: 0.7, browUp: 0.8 } : step === 'talk2' ? { smile: 0.9, browOne: 0.6 } : { smile: 0.4 }} />
          <CharacterRig key="k2" who="her" position={P.her.p(narrow)} turn={P.her.turn} clip={clipHer} face={step === 'shot1' ? { surprise: 0.9 } : step === 'shot2' ? { laugh: 0.8 } : step === 'ready' ? { smile: 0.95 } : { smile: 0.55, browOne: 0.3 }} />
          <HeldCamera who={him} show={clipHim === 'takePhoto'} />
          <Pigeon position={bird === 'air' ? [0.02, 1.42, 1.0] : [narrow ? 0.62 : 1.05, 0, 0.75]} turn={bird === 'air' ? -0.5 : -0.7} flying={bird === 'air'} />
        </>
      ) : (
        <>
          <CharacterRig key="h1" who="him" position={[-0.46, 0, step === 'done' ? 1.4 : -5.7]} walkTo={step === 'done' ? undefined : 1.4} clip={clipHim} headTurn={0.28} face={{ smile: 0.6 }} />
          <CharacterRig key="k1" who="her" position={[0.46, 0, step === 'done' ? 1.45 : -5.5]} walkTo={step === 'done' ? undefined : 1.45} clip={clipHer} headTurn={-0.26} face={{ smile: 0.75 }} />
          <Pigeon position={step === 'done' ? [0.0, 0, 1.75] : [1.35, 0, 1.0]} turn={-0.4} />
        </>
      )}
      <Developer />
    </>
  );
}
const ez = (t: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };

/** Takes the two real photographs: a separate camera renders the live 3D characters, then the main view carries on. */
function Developer() {
  const step = useStage((s) => s.bridge); const set = useStage((s) => s.set); const { gl, scene, size } = useThree(); const due = useRef<{ n: number; at: number } | null>(null); const t = useRef(0);
  useEffect(() => { if (step === 'shot1' || step === 'shot2') { due.current = { n: step === 'shot1' ? 0 : 1, at: t.current + (step === 'shot1' ? 0.95 : 1.15) }; } if (step === 'shot1') sfx('flap'); }, [step]);
  useFrame((_, d) => {
    t.current += Math.min(d, 0.05); const q = due.current; if (!q || t.current < q.at) return; due.current = null; sfx('shutter');
    const url = photograph(gl, scene, size, q.n); set({ photos: [...useStage.getState().photos.slice(0, q.n), url] });
  });
  return null;
}
function photograph(gl: THREE.WebGLRenderer, scene: THREE.Scene, size: { width: number; height: number }, n: number) {
  const W = 1200; const H = 960; const cam = new THREE.PerspectiveCamera(n ? 40 : 44, W / H, 0.05, 400); if (n) { cam.position.set(-0.1, 1.42, 2.3); cam.lookAt(-0.06, 1.3, 0); } else { cam.position.set(-0.3, 1.52, 1.62); cam.lookAt(0.26, 1.34, 0); } cam.updateMatrixWorld();
  const him = scene.getObjectByName('him'); const ratio = gl.getPixelRatio(); const held = scene.getObjectByName('held-camera'); if (held) held.visible = false; if (him) him.visible = n === 1; gl.setPixelRatio(1); gl.setSize(W, H, false); gl.render(scene, cam);
  const c = document.createElement('canvas'); c.width = W; c.height = H; c.getContext('2d')!.drawImage(gl.domElement, 0, 0); if (him) him.visible = true; gl.setPixelRatio(ratio); gl.setSize(size.width, size.height, false); return c.toDataURL('image/jpeg', 0.86);
}
