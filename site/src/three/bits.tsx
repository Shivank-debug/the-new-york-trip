import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { Environment, Lightformer, useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { propsUrl } from '../lib/assets';
import { cloudTexture, dotTexture, rand } from './textures';
import { useTrip } from '../state';

/** Moves the one shared camera. `f` returns position, look-at and vertical fov for a given time and screen shape. */
export function Shot({ f, ease = 0 }: { f: (t: number, aspect: number) => { p: number[]; l: number[]; fov: number }; ease?: number }) {
  const { camera, size } = useThree(); const t = useRef(0); const l = useMemo(() => new THREE.Vector3(), []); const first = useRef(true);
  useFrame((_, dt) => {
    t.current += Math.min(dt, 0.05); const c = camera as THREE.PerspectiveCamera; const a = size.width / size.height; const s = f(t.current, a); const k = first.current || !ease ? 1 : 1 - Math.exp(-ease * Math.min(dt, 0.05)); first.current = false;
    c.position.lerp(tmp.set(s.p[0], s.p[1], s.p[2]), k); l.lerp(tmp.set(s.l[0], s.l[1], s.l[2]), k); const fv = c.fov + (s.fov - c.fov) * k; if (Math.abs(fv - c.fov) > 1e-3) { c.fov = fv; } c.near = 0.05; c.far = 400; c.updateProjectionMatrix(); c.lookAt(l); c.updateMatrixWorld();
  }, -1);
  return null;
}
const tmp = new THREE.Vector3();

export function StudioLight({ warm = 1, intensity = 1 }: { warm?: number; intensity?: number }) {
  return (
    <Environment resolution={128} frames={1} environmentIntensity={intensity}>
      <color attach="background" args={['#3a3f4d']} />
      <Lightformer form="rect" intensity={2.4} color={warm ? '#ffd9ab' : '#dfe8ff'} position={[-4, 3, 3]} scale={[4, 5, 1]} target={[0, 1, 0]} />
      <Lightformer form="rect" intensity={1.3} color="#cfdcff" position={[5, 2, 2]} scale={[3, 5, 1]} target={[0, 1, 0]} />
      <Lightformer form="rect" intensity={2.6} color="#ffc98c" position={[0, 4, -5]} scale={[7, 2, 1]} target={[0, 1, 0]} />
      <Lightformer form="rect" intensity={0.5} color="#8a6b4c" position={[0, -3, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[9, 9, 1]} />
    </Environment>
  );
}

export function useProp(name: string) {
  const { scene } = useGLTF(propsUrl(), false, true);
  return useMemo(() => { const o = scene.getObjectByName(name)!.clone(true); o.position.set(0, 0, 0); o.traverse((m) => { (m as THREE.Mesh).castShadow = true; }); return o; }, [scene, name]);
}
export function Prop({ name, ...p }: { name: string } & Record<string, unknown>) { const o = useProp(name); return <group {...p}><primitive object={o} /></group>; }

/** The pigeon. Confident at all times. */
export function Pigeon({ position, turn = 0, flying = false, scale = 1.15 }: { position: [number, number, number]; turn?: number; flying?: boolean; scale?: number }) {
  const o = useProp('pigeon'); const g = useRef<THREE.Group>(null!); const t = useRef(0); const target = useMemo(() => new THREE.Vector3(...position), [position[0], position[1], position[2]]); // eslint-disable-line
  const parts = useMemo(() => { const f = (n: string) => { const q = o.getObjectByName(n)!; return { q, p: q.position.clone() }; }; return { l: f('pigeon_wing_l'), r: f('pigeon_wing_r'), h: f('pigeon_head'), feet: f('pigeon_feet') }; }, [o]);
  useEffect(() => { g.current.position.copy(target); }, []); // eslint-disable-line
  useFrame((_, d) => {
    const dt = Math.min(d, 0.05); t.current += dt; const far = g.current.position.distanceTo(target); const air = flying || far > 0.12; g.current.position.lerp(target, 1 - Math.exp(-3.2 * dt)); poseWings(parts, air, t.current);
    const step = (t.current * 1.7) % 1; parts.h.q.position.z = parts.h.p.z + (air ? 0 : Math.sin(step * Math.PI) * 0.014); parts.h.q.rotation.y = air ? 0 : Math.sin(t.current * 0.9) > 0.55 ? 0.7 : Math.sin(t.current * 0.9) < -0.6 ? -0.6 : 0; if (!air) g.current.position.y = target.y;
  });
  return <group ref={g} rotation={[0, turn, 0]} scale={scale}><primitive object={o} /></group>;
}
type WP = { l: { q: THREE.Object3D }; r: { q: THREE.Object3D }; feet: { q: THREE.Object3D; p: THREE.Vector3 } };
function poseWings(p: WP, air: boolean, t: number) {
  const f = air ? Math.sin(t * 34) : 0; p.l.q.rotation.order = p.r.q.rotation.order = 'ZYX'; p.l.q.rotation.set(0, air ? -1.15 : 0, air ? 0.5 + f * 0.75 : 0); p.r.q.rotation.set(0, air ? 1.15 : 0, air ? -0.5 - f * 0.75 : 0); p.l.q.scale.setScalar(air ? 1.35 : 1); p.r.q.scale.setScalar(air ? 1.35 : 1); p.feet.q.position.y = p.feet.p.y + (air ? 0.02 : 0);
}

export function Clouds({ n = 16, box, speed = [0, 0, 0], size = [6, 11], color = '#fff', opacity = 0.9, seed = 5 }: { n?: number; box: [number, number, number, number, number, number]; speed?: number[]; size?: [number, number]; color?: string; opacity?: number; seed?: number }) {
  const g = useRef<THREE.Group>(null!); const low = useTrip((s) => s.quality === 'low'); const m = low ? Math.ceil(n * 0.6) : n;
  const L = useMemo(() => { const r = rand(seed); return Array.from({ length: m }, (_, i) => ({ p: [box[0] + r() * (box[1] - box[0]), box[2] + r() * (box[3] - box[2]), box[4] + r() * (box[5] - box[4])] as [number, number, number], s: size[0] + r() * (size[1] - size[0]), k: i % 4, f: r() > 0.5 ? 1 : -1 })); }, []); // eslint-disable-line
  useFrame((_, d) => { const dt = Math.min(d, 0.05); for (const c of g.current.children) for (let a = 0; a < 3; a++) { if (!speed[a]) continue; const lo = box[a * 2]; const hi = box[a * 2 + 1]; let q = c.position.getComponent(a) + speed[a] * dt; if (q > hi) q -= hi - lo; if (q < lo) q += hi - lo; c.position.setComponent(a, q); } });
  return <group ref={g}>{L.map((c, i) => <sprite key={i} position={c.p} scale={[c.s * c.f, c.s * 0.62, 1]}><spriteMaterial map={cloudTexture(c.k)} color={color} transparent opacity={opacity} depthWrite={false} toneMapped={false} fog={false} /></sprite>)}</group>;
}

/** floating dust, tiny stars, morning motes */
export function Motes({ n, box, color, size, drift = 0.05, opacity = 0.8 }: { n: number; box: [number, number, number]; color: string; size: number; drift?: number; opacity?: number }) {
  const pts = useRef<THREE.Points>(null!); const geo = useMemo(() => { const r = rand(33); const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = (r() - 0.5) * box[0]; a[i * 3 + 1] = (r() - 0.5) * box[1]; a[i * 3 + 2] = (r() - 0.5) * box[2]; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3)); return g; }, []); // eslint-disable-line
  useEffect(() => () => geo.dispose(), [geo]);
  useFrame(({ clock }) => { const t = clock.elapsedTime * drift; pts.current.position.set(Math.sin(t) * 0.4, Math.sin(t * 1.7) * 0.3, 0); pts.current.rotation.z = Math.sin(t * 0.6) * 0.03; });
  return <points ref={pts} geometry={geo}><pointsMaterial map={dotTexture()} color={color} size={size} transparent opacity={opacity} depthWrite={false} blending={THREE.AdditiveBlending} toneMapped={false} /></points>;
}

export function Sky({ stops }: { stops: [string, string, string] }) {
  const m = useMemo(() => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: false, uniforms: { a: { value: new THREE.Color(stops[0]) }, b: { value: new THREE.Color(stops[1]) }, c: { value: new THREE.Color(stops[2]) } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;uniform vec3 a,b,c;void main(){float h=normalize(d).y;vec3 k=mix(a,b,smoothstep(-.05,.22,h));k=mix(k,c,smoothstep(.15,.75,h));gl_FragColor=vec4(k,1.);\n#include <colorspace_fragment>\n}' }), []); // eslint-disable-line
  useEffect(() => () => m.dispose(), [m]);
  return <mesh material={m} renderOrder={-10}><sphereGeometry args={[180, 24, 16]} /></mesh>;
}
