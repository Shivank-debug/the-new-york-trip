import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { characterUrl, type Who } from '../lib/assets';
import { heads, useStage } from '../lib/story';
import { blobTexture } from './textures';

export type { Who };
const MORPHS = ['blink', 'smile', 'laugh', 'surprise', 'browUp', 'serious', 'browOne', 'aa', 'oh', 'ee', 'pucker', 'lookL', 'lookR', 'lookD', 'lookU'];
const LOOPS = new Set(['idle', 'walk', 'jog', 'sitIdle', 'talk', 'shiver', 'sillyDance', 'painting', 'boothPeace', 'boothFolded', 'boothBunny', 'boothStar', 'boothShocked', 'boothLaugh', 'work', 'sitTalk', 'deckIdle']);
export const WALK_SPEED = 1.15;                       // metres per second, the speed the walk clip was authored at: feet stay planted

type Props = {
  who: Who; position: [number, number, number]; turn?: number; clip?: string; face?: Record<string, number>;
  /** play a one-shot clip only up to this second, then hold */ hold?: number;
  /** walk forward to this z, then switch to `clip` */ walkTo?: number; onArrive?: () => void; replay?: number;
  headTurn?: number; onReady?: (o: THREE.Object3D) => void; children?: React.ReactNode;
};

export function CharacterRig({ who, position, turn = 0, clip = 'idle', face, hold, walkTo, onArrive, replay = 0, headTurn = 0, onReady }: Props) {
  const { scene, animations } = useGLTF(characterUrl(who), false, true);
  const group = useRef<THREE.Group>(null!); const st = useRef({ now: '', arrived: false, t: Math.random() * 3, blink: 2, w: {} as Record<string, number>, head: 0, turned: false });
  const rest = useMemo(() => new THREE.Quaternion(), []);
  const mixer = useMemo(() => new THREE.AnimationMixer(scene), [scene]);
  const parts = useMemo(() => {
    const twins: [THREE.Object3D, THREE.Object3D][] = []; const m: THREE.Mesh[] = []; let head: THREE.Object3D | null = null;
    scene.traverse((o) => {
      if (o.name === 'head' && (o as THREE.Bone).isBone) head = o;
      const k = o as THREE.SkinnedMesh; if (!k.isMesh) return; k.frustumCulled = false; k.castShadow = true; k.receiveShadow = true; if (k.morphTargetDictionary) m.push(k);
      const mat = k.material as THREE.MeshStandardMaterial;
      if (mat.map && /hair|beard/i.test(mat.name + k.name)) {
        // hair is drawn twice: a solid core that writes depth, then a soft blended pass that feathers its edges
        if (k.userData.soft) return;
        mat.map.anisotropy = 8; const core = new THREE.MeshPhysicalMaterial({ map: mat.map, roughness: 0.9, specularIntensity: 0.25, envMapIntensity: 0.8, side: THREE.DoubleSide, alphaTest: 0.5, transparent: false }); core.name = mat.name; k.material = core; k.userData.soft = true;
        const soft = core.clone(); soft.alphaTest = 0.03; soft.transparent = true; soft.depthWrite = false; const twin = new THREE.SkinnedMesh(k.geometry, soft); twin.name = 'soft_' + k.name; twin.bind(k.skeleton, k.bindMatrix); twin.position.copy(k.position); twin.quaternion.copy(k.quaternion); twin.scale.copy(k.scale); twin.morphTargetDictionary = k.morphTargetDictionary; twin.morphTargetInfluences = k.morphTargetInfluences; twin.frustumCulled = false; twin.renderOrder = 2; twin.receiveShadow = true; twin.userData.soft = true; twins.push([k, twin]);
      }
      if (/cloth|skin/i.test(mat.name) && mat.map) mat.map.anisotropy = 8;
    });
    for (const [k, t] of twins) k.parent!.add(t);
    return { m, head: head as THREE.Object3D | null };
  }, [scene]);
  const { camera, size } = useThree(); const v = useMemo(() => new THREE.Vector3(), []); const px = position[0]; const py = position[1]; const pz = position[2];
  useEffect(() => { group.current.position.set(px, py, pz); st.current.arrived = false; }, [px, py, pz]);
  useEffect(() => { st.current.now = ''; onReady?.(scene); return () => { mixer.stopAllAction(); heads[who].on = false; }; }, [scene, mixer]); // eslint-disable-line
  const seen = useRef(replay); const again = useRef(false); useEffect(() => { if (replay && replay !== seen.current) again.current = true; seen.current = replay; }, [replay]);

  // Every clip fades by its own weight and the weights always add up to one, so changing your mind half-way through a movement never snaps.
  const live = useRef<{ a: THREE.AnimationAction; name: string; w: number; to: number }[]>([]); const twins = useRef(new Map<string, THREE.AnimationClip>());
  useEffect(() => { live.current = []; }, [mixer]);
  const play = (name: string, restart = false) => {
    const c = THREE.AnimationClip.findByName(animations, name); if (!c) return; const L = live.current; const first = L.length === 0; const loop = LOOPS.has(name);
    let twin = twins.current.get(name); if (!twin) { twin = c.clone(); twin.name = name + '~'; twins.current.set(name, twin); }
    for (const e of L) e.to = 0; st.current.now = name;
    const going = loop && !restart ? L.find((e) => e.name === name) : undefined; if (going) { going.to = 1; return; }
    const pick = [mixer.clipAction(c), mixer.clipAction(twin)].map((a) => ({ a, w: L.find((e) => e.a === a)?.w ?? 0 })).sort((p, q) => p.w - q.w)[0];
    pick.a.reset(); pick.a.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, Infinity); pick.a.clampWhenFinished = true; if (who === 'her' && name === 'idle') pick.a.time = 1.3; pick.a.play();
    const old = L.find((e) => e.a === pick.a); if (old) old.to = 1; else L.push({ a: pick.a, name, w: first ? 1 : 0, to: 1 });
  };
  const blend = (dt: number) => {
    const L = live.current; let sum = 0; for (const e of L) { e.w += Math.max(-dt / 0.3, Math.min(dt / 0.3, e.to - e.w)); sum += soft(e.w); }
    for (const e of L) e.a.setEffectiveWeight(sum ? soft(e.w) / sum : e.to); live.current = L.filter((e) => { if (e.w > 0 || e.to) return true; e.a.stop(); return false; });
  };
  useFrame((_, raw) => {
    const dt = Math.min(raw, 0.05); const s = st.current; const g = group.current; s.t += dt;
    const walking = walkTo !== undefined && !s.arrived; const want = walking ? 'walk' : clip; if (s.now !== want) play(want); else if (again.current) play(want, true); again.current = false;
    const cur = live.current.find((e) => e.to)?.a; if (cur && hold !== undefined && s.now === clip && cur.time >= hold) cur.paused = true; else if (cur && cur.paused && hold === undefined) cur.paused = false;
    if (parts.head && s.turned) parts.head.quaternion.copy(rest); blend(dt); mixer.update(dt);      // undo last frame's head turn: a clip that holds still does not rewrite the bone
    const ww = live.current.reduce((q, e) => (e.name === 'walk' ? q + e.a.getEffectiveWeight() : q), 0);
    if (ww && walkTo !== undefined) { const d = WALK_SPEED * dt * ww; g.position.x += Math.sin(turn) * d; g.position.z += Math.cos(turn) * d; }
    if (walking && g.position.z >= walkTo - 0.18) { s.arrived = true; onArrive?.(); }
    // face: expression + blinking + a moving mouth while speaking
    const speaking = useStage.getState().line?.who === who; const target: Record<string, number> = { ...(face ?? { smile: 0.25 }) };
    s.blink -= dt; if (s.blink < 0) s.blink = 2 + Math.random() * 3.2; const b = s.blink < 0.16 ? Math.sin((s.blink / 0.16) * Math.PI) : 0;
    if (speaking) { const q = s.t * 9; target.aa = Math.max(0, Math.sin(q)) * 0.55; target.oh = Math.max(0, Math.sin(q * 0.63 + 1)) * 0.4; target.ee = Math.max(0, Math.sin(q * 0.41 + 2)) * 0.35; target.laugh = Math.min(target.laugh ?? 0, 0.3); }
    for (const n of MORPHS) { const w = (s.w[n] ??= 0); s.w[n] = w + ((target[n] ?? 0) - w) * Math.min(1, dt * (speaking ? 18 : 9)); }
    for (const m of parts.m) for (const n of MORPHS) { const i = m.morphTargetDictionary![n]; if (i !== undefined) m.morphTargetInfluences![i] = n === 'blink' ? Math.max(s.w[n], b) : s.w[n]; }
    if (parts.head) {
      s.head += (headTurn - s.head) * Math.min(1, dt * 4); rest.copy(parts.head.quaternion); s.turned = Math.abs(s.head) > 0.001; if (s.turned) parts.head.rotateOnWorldAxis(UP, s.head);
      parts.head.getWorldPosition(v); v.y += 0.27; v.project(camera); const h = heads[who]; h.x = (v.x * 0.5 + 0.5) * size.width; h.y = (-v.y * 0.5 + 0.5) * size.height; h.on = v.z < 1;
    }
  });
  return (
    <group ref={group} name={who} rotation={[0, turn, 0]}>
      <primitive object={scene} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} renderOrder={1}><planeGeometry args={[0.95, 0.75]} /><meshBasicMaterial map={blobTexture()} transparent depthWrite={false} opacity={0.6} toneMapped={false} /></mesh>
    </group>
  );
}
const UP = new THREE.Vector3(0, 1, 0);
const soft = (x: number) => x * x * (3 - 2 * x);
