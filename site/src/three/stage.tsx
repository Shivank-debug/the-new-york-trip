import { useEffect, useMemo, useRef, useState } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { Environment, Lightformer, useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import bodies from '../lib/bodies.json';
import { plateUrl, props2Url, type Who } from '../lib/assets';
import { usePlateTexture } from '../lib/plates';
import { anchors, useStage } from '../lib/story';
import { useTrip } from '../state';
import { rand } from './textures';

export const ez = (t: number, a: number, b: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
export const useNarrow = () => { const { size } = useThree(); return size.width / size.height < 0.9; };

/* ---------- painted backgrounds: every layer is projected back into the scene from the Blender camera that rendered it */
export type Eye = { p: [number, number, number]; pitch: number; fov: number };
export const EYE: Eye = { p: [0, 1.56, 5.6], pitch: 3, fov: 60 };
function matrixOf(e: Eye) { const c = new THREE.PerspectiveCamera(e.fov, 16 / 9, 0.05, 400); c.position.set(...e.p); c.rotation.x = THREE.MathUtils.degToRad(e.pitch); c.updateMatrixWorld(); c.updateProjectionMatrix(); return new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); }
const VERT = 'uniform mat4 pm;varying vec4 q;void main(){vec4 w=modelMatrix*vec4(position,1.);q=pm*w;gl_Position=projectionMatrix*viewMatrix*w;}';
export function usePlate(name: string, eye: Eye = EYE, solid = false) {
  const map = usePlateTexture(plateUrl(name));
  const m = useMemo(() => { return new THREE.ShaderMaterial({ uniforms: { map: { value: map }, pm: { value: matrixOf(eye) } }, side: THREE.DoubleSide, depthTest: false, depthWrite: false, toneMapped: false, transparent: false, blending: solid ? THREE.NoBlending : THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, vertexShader: VERT, fragmentShader: 'uniform sampler2D map;varying vec4 q;void main(){vec2 u=clamp(q.xy/q.w*.5+.5,.0005,.9995);gl_FragColor=texture2D(map,u);\n#include <colorspace_fragment>\n}' }); }, [map]); // eslint-disable-line
  useEffect(() => () => m.dispose(), [m]); return m;
}
/** a wall facing us (z) or the ground (from z0 to z1) */
export function Wall({ m, z, w = 130, h = 90, order }: { m: THREE.Material; z: number; w?: number; h?: number; order: number }) { return <mesh material={m} position={[0, 0, z]} renderOrder={order} frustumCulled={false}><planeGeometry args={[w, h]} /></mesh>; }
export function Ground({ m, z0, z1 = 5, w = 60, order }: { m: THREE.Material; z0: number; z1?: number; w?: number; order: number }) { return <mesh material={m} position={[0, 0, (z0 + z1) / 2]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={order} frustumCulled={false}><planeGeometry args={[w, z1 - z0, 1, 24]} /></mesh>; }
export function Layered({ stop, mid }: { stop: 'park' | 'terrace' | 'square'; mid: number }) {
  const far = usePlate(stop + '-far', EYE, true); const md = usePlate(stop + '-mid'); const gr = usePlate(stop + '-ground');
  return <><Wall m={far} z={-90} w={420} h={260} order={-10} /><Wall m={gr} z={mid - 0.1} order={-9} /><Ground m={gr} z0={mid} order={-8} /><Wall m={md} z={mid} order={-7} /></>;
}
export function Fore({ stop, z = 3.2 }: { stop: 'park' | 'terrace'; z?: number }) { const m = usePlate(stop + '-fore'); return <Wall m={m} z={z} w={12} h={9} order={60} />; }
/** an unseen shape that hides whatever passes behind it (a lamp post that is part of the background) */
export function Hide({ position, args }: { position: [number, number, number]; args: [number, number, number] }) { return <mesh position={position} renderOrder={-1}><boxGeometry args={args} /><meshBasicMaterial colorWrite={false} /></mesh>; }
export function Catcher({ opacity = 0.42, color = '#1b0f08', size = [14, 10] }: { opacity?: number; color?: string; size?: [number, number] }) { const low = useTrip((s) => s.quality === 'low'); return low ? null : <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.002, 0]} receiveShadow><planeGeometry args={size} /><shadowMaterial color={color} opacity={opacity} /></mesh>; }

export function StopLight({ bg = '#3a3f4d', key1 = '#ffd9ab', fill = '#cfdcff', rim = '#ffc98c', floor = '#8a6b4c', k = 1, a = 2.4, b = 1.3, c = 2.6 }: { bg?: string; key1?: string; fill?: string; rim?: string; floor?: string; k?: number; a?: number; b?: number; c?: number }) {
  return (
    <Environment resolution={128} frames={1} environmentIntensity={k}>
      <color attach="background" args={[bg]} />
      <Lightformer form="rect" intensity={a} color={key1} position={[-4, 3, 3]} scale={[4, 5, 1]} target={[0, 1, 0]} />
      <Lightformer form="rect" intensity={b} color={fill} position={[5, 2, 2]} scale={[3, 5, 1]} target={[0, 1, 0]} />
      <Lightformer form="rect" intensity={c} color={rim} position={[0, 4, -5]} scale={[7, 2, 1]} target={[0, 1, 0]} />
      <Lightformer form="rect" intensity={0.5} color={floor} position={[0, -3, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[9, 9, 1]} />
    </Environment>
  );
}
export function SunLight({ position, color, intensity, box = 5 }: { position: [number, number, number]; color: string; intensity: number; box?: number }) { const low = useTrip((s) => s.quality === 'low'); return <directionalLight position={position} color={color} intensity={intensity} castShadow={!low} shadow-mapSize={[2048, 2048]} shadow-bias={-0.0003} shadow-normalBias={0.02}><orthographicCamera attach="shadow-camera" args={[-box, box, box, -box, 1, 40]} /></directionalLight>; }

/* ---------- things people hold and wear */
export function useProp2(name: string) { const { scene } = useGLTF(props2Url(), false, true); return useMemo(() => { const o = scene.getObjectByName(name)!.clone(true); o.position.set(0, 0, 0); o.traverse((m) => { (m as THREE.Mesh).castShadow = true; m.receiveShadow = true; }); return o; }, [scene, name]); }
export function Prop2({ name, ...p }: { name: string } & Record<string, unknown>) { const o = useProp2(name); return <group {...p}><primitive object={o} /></group>; }
export const BODY = { him: bodies.shivank, her: bodies.krishna, painter: bodies.painter } as Record<Who, typeof bodies.shivank>;

/** keeps its children fixed to somebody's head or neck; `at` is measured in the standing person's own space */
export function Worn({ on, who, bone = 'head', at, scale = 1, tilt = 0, children }: { on: THREE.Object3D | null; who: Who; bone?: 'head' | 'neck_01'; at: [number, number, number]; scale?: number; tilt?: number; children: React.ReactNode }) {
  const g = useRef<THREE.Group>(null!); const b = useMemo(() => on?.getObjectByName(bone) ?? null, [on, bone]); const [x, y, z] = at;
  const local = useMemo(() => new THREE.Matrix4().fromArray(BODY[who][`m_${bone}`]).invert().multiply(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, 0, 0)), new THREE.Vector3(scale, scale, scale))), [who, bone, x, y, z, scale, tilt]);
  useFrame(() => { g.current.visible = !!b; if (!b) return; b.updateWorldMatrix(true, false); g.current.matrix.multiplyMatrices(b.matrixWorld, local); g.current.matrixWorldNeedsUpdate = true; });
  return <group ref={g} matrixAutoUpdate={false}>{children}</group>;
}
const V = () => new THREE.Vector3();
/** something in a hand: a brush points out of the fist, a palette or cup lies level */
export function InHand({ on, side, mode, children }: { on: THREE.Object3D | null; side: 'l' | 'r'; mode: 'brush' | 'level'; children: React.ReactNode }) {
  const g = useRef<THREE.Group>(null!); const v = useMemo(() => [V(), V(), V(), V(), V()], []); const B = useMemo(() => (on ? ['thumb_03_', 'index_03_', 'hand_', 'middle_01_', 'middle_03_'].map((n) => on.getObjectByName(n + side)) : []), [on, side]); const m = useMemo(() => new THREE.Matrix4(), []);
  useFrame(() => {
    const ok = B.length === 5 && B.every(Boolean); g.current.visible = ok; if (!ok) return; B.forEach((b, i) => b!.getWorldPosition(v[i]));
    if (mode === 'brush') { g.current.position.lerpVectors(v[0], v[1], 0.5); const d = v[3].sub(v[2]).normalize(); d.y += 0.12; g.current.quaternion.setFromRotationMatrix(m.lookAt(d, ZERO, UP)); }
    else { g.current.position.lerpVectors(v[2], v[4], 0.72); g.current.position.y += 0.03; const d = v[3].sub(v[2]); g.current.rotation.set(0, Math.atan2(d.x, d.z), 0); }
  });
  return <group ref={g}>{children}</group>;
}
const ZERO = new THREE.Vector3(); const UP = new THREE.Vector3(0, 1, 0);

/** tells the page where a point in the scene is, so a real button can sit on it */
export function Anchor({ id, at }: { id: string; at: [number, number, number] }) {
  const v = useMemo(() => new THREE.Vector3(), []); const { camera, size } = useThree(); useEffect(() => () => { if (anchors[id]) anchors[id].on = false; }, [id]);
  useFrame(() => { v.set(...at).project(camera); const a = (anchors[id] ??= { x: 0, y: 0, on: false }); { a.x = (v.x * 0.5 + 0.5) * size.width; a.y = (-v.y * 0.5 + 0.5) * size.height; a.on = v.z < 1; } }); return null;
}
/** true for `dur` seconds after a cue is given */
export function useCue(dur = 1.9) { const beat = useStage((s) => s.beat); const cue = useStage((s) => s.cue); const [on, setOn] = useState(''); useEffect(() => { if (!beat) return; setOn(cue); const t = setTimeout(() => setOn(''), dur * 1000); return () => clearTimeout(t); }, [beat]); /* eslint-disable-line */ return { on, beat }; }

/* ---------- weather */
export function Rain({ n = 420, box = [9, 6, 7], z = 0, slant = 0.5, opacity = 0.34 }: { n?: number; box?: [number, number, number]; z?: number; slant?: number; opacity?: number }) {
  const low = useTrip((s) => s.quality === 'low'); const reduced = useTrip((s) => s.reduced); const m = low ? n >> 1 : n; const geo = useRef<THREE.BufferGeometry>(null!);
  const D = useMemo(() => { const r = rand(71); const p = new Float32Array(m * 3); const s = new Float32Array(m); for (let i = 0; i < m; i++) { p[i * 3] = (r() - 0.5) * box[0]; p[i * 3 + 1] = r() * box[1]; p[i * 3 + 2] = (r() - 0.5) * box[2] + z; s[i] = 6.5 + r() * 3; } return { p, s, a: new Float32Array(m * 6) }; }, []); // eslint-disable-line
  useFrame((_, d) => { const dt = Math.min(d, 0.05) * (reduced ? 0.35 : 1); for (let i = 0; i < m; i++) { let y = D.p[i * 3 + 1] - D.s[i] * dt; if (y < 0) y += box[1]; D.p[i * 3 + 1] = y; const x = D.p[i * 3] - y * slant * 0.12; const q = D.p[i * 3 + 2]; const l = D.s[i] * 0.021; D.a.set([x, y, q, x - l * slant * 0.12, y + l, q], i * 6); } geo.current.attributes.position.needsUpdate = true; });
  return <lineSegments frustumCulled={false} renderOrder={20}><bufferGeometry ref={geo}><bufferAttribute attach="attributes-position" args={[D.a, 3]} /></bufferGeometry><lineBasicMaterial color="#cfdcf2" transparent opacity={opacity} depthWrite={false} toneMapped={false} /></lineSegments>;
}

/* ---------- autumn leaves: a few always drifting, and a pocketful to throw */
export function mapleShape() { const h: [number, number][] = [[0, -0.95], [0.05, -0.32], [0.42, -0.42], [0.36, -0.24], [0.86, 0.06], [0.72, 0.14], [0.8, 0.44], [0.55, 0.36], [0.48, 0.48], [0.24, 0.26], [0.32, 0.74], [0.17, 0.66], [0, 1.0]]; const s = new THREE.Shape(); s.moveTo(...h[0]); for (const p of h.slice(1)) s.lineTo(...p); for (const p of [...h].reverse().slice(1, -1)) s.lineTo(-p[0], p[1]); s.closePath(); return s; }
export const LEAVES = ['#c7381a', '#e0701c', '#eea42a', '#a32714', '#d9571a', '#f0bd45'];
const queue: { from: THREE.Vector3; to: THREE.Vector3; n: number }[] = [];
export const throwLeaves = (from: [number, number, number], to: [number, number, number], n = 26) => { queue.push({ from: new THREE.Vector3(...from), to: new THREE.Vector3(...to), n }); };
export function Leaves({ drift = 46, pool = 190, size = 0.052, box = [7, 3.6, 6] }: { drift?: number; pool?: number; size?: number; box?: [number, number, number] }) {
  const low = useTrip((s) => s.quality === 'low'); const reduced = useTrip((s) => s.reduced); const nd = Math.round(drift * (low ? 0.5 : 1) * (reduced ? 0.4 : 1)); const np = low ? pool >> 1 : pool; const N = nd + np; const mesh = useRef<THREE.InstancedMesh>(null!); const next = useRef(0);
  const geo = useMemo(() => { const g = new THREE.ShapeGeometry(mapleShape()); const p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, -0.18 * Math.abs(p.getX(i)) + 0.12 * p.getY(i) ** 2); g.computeVertexNormals(); return g; }, []);
  const P = useMemo(() => { const r = rand(19); return Array.from({ length: N }, (_, i) => ({ p: new THREE.Vector3((r() - 0.5) * box[0], r() * box[1], (r() - 0.5) * box[2]), v: new THREE.Vector3(0.12 + r() * 0.2, -0.32 - r() * 0.25, 0.05), e: new THREE.Euler(r() * 6, r() * 6, r() * 6), w: new THREE.Vector3((r() - 0.5) * 5, (r() - 0.5) * 5, (r() - 0.5) * 5), s: size * (0.7 + r() * 0.6), ph: r() * 6, live: i < nd, down: false })); }, [N]); // eslint-disable-line
  useEffect(() => { const c = new THREE.Color(); const r = rand(5); for (let i = 0; i < N; i++) mesh.current.setColorAt(i, c.set(LEAVES[Math.floor(r() * LEAVES.length)])); mesh.current.instanceColor!.needsUpdate = true; queue.length = 0; }, [N]);
  const o = useMemo(() => new THREE.Object3D(), []); const t = useRef(0);
  useFrame((_, raw) => {
    const d = Math.min(raw, 0.04); t.current += d;
    while (queue.length) { const q = queue.shift()!; for (let k = 0; k < q.n; k++) { const L = P[nd + (next.current++ % np)]; L.live = true; L.down = false; L.p.copy(q.from).add(tmp.set((Math.random() - 0.5) * 0.3, (Math.random() - 0.5) * 0.18, (Math.random() - 0.5) * 0.3)); L.v.copy(q.to).sub(q.from).multiplyScalar(1.5 + Math.random() * 0.7); L.v.x += (Math.random() - 0.5) * 1.1; L.v.y += 1.5 + Math.random() * 1.6; L.v.z += (Math.random() - 0.5) * 1.1; } }
    for (let i = 0; i < N; i++) { const L = P[i]; if (!L.live) { o.scale.setScalar(0); o.updateMatrix(); mesh.current.setMatrixAt(i, o.matrix); continue; }
      if (!L.down) { const term = -0.5; L.v.multiplyScalar(1 - 1.9 * d * (i < nd ? 0 : 1)); if (i >= nd) L.v.y += (term - L.v.y) * d * 2.2; L.p.addScaledVector(L.v, d); L.p.x += Math.sin(t.current * 1.7 + L.ph) * 0.35 * d; L.e.x += L.w.x * d; L.e.y += L.w.y * d; L.e.z += L.w.z * d; if (L.p.y < 0.012) { if (i < nd) { L.p.set((Math.random() - 0.5) * box[0], box[1], (Math.random() - 0.5) * box[2]); } else { L.p.y = 0.012 + Math.random() * 0.01; L.down = true; L.e.set(-Math.PI / 2 + (Math.random() - 0.5) * 0.3, 0, L.ph); } } }
      o.position.copy(L.p); o.rotation.copy(L.e); o.scale.setScalar(L.s); o.updateMatrix(); mesh.current.setMatrixAt(i, o.matrix); }
    mesh.current.instanceMatrix.needsUpdate = true;
  });
  return <instancedMesh ref={mesh} args={[geo, undefined, N]} castShadow={false} frustumCulled={false}><meshStandardMaterial side={THREE.DoubleSide} roughness={0.7} envMapIntensity={1.3} emissive="#5a2408" emissiveIntensity={0.35} /></instancedMesh>;
}
const tmp = new THREE.Vector3();

/** a real photograph of the live 3D scene */
export function capture(gl: THREE.WebGLRenderer, scene: THREE.Scene, size: { width: number; height: number }, cam: THREE.PerspectiveCamera, W: number, H: number) {
  cam.aspect = W / H; cam.near = 0.05; cam.far = 400; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); const ratio = gl.getPixelRatio(); gl.setPixelRatio(1); gl.setSize(W, H, false); gl.render(scene, cam); const c = document.createElement('canvas'); c.width = W; c.height = H; c.getContext('2d')!.drawImage(gl.domElement, 0, 0); gl.setPixelRatio(ratio); gl.setSize(size.width, size.height, false); return c;
}
