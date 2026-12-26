import { useEffect, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { plateReady } from '../lib/plates';
import { useTrip } from '../state';

/** while a new scene is being built the last picture simply stays up */
const held = { on: false };
const frame = () => new Promise<number>((r) => requestAnimationFrame(r));
const wait = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

/** Draws every frame, and lowers the sharpness a little if (and only if) the device is steadily slow. One-off hitches are ignored, so the picture never resizes for nothing. */
export function Backstage({ onSlow }: { onSlow: () => void }) {
  const s = useRef({ quiet: 0, d: [] as number[], slow: 0, due: false }); const curtain = useTrip((q) => q.curtain);
  useEffect(() => { s.current.quiet = 2.5; s.current.d.length = 0; if (curtain && s.current.due) { s.current.due = false; onSlow(); } }, [curtain]); // eslint-disable-line
  useFrame((q, d) => {
    if (!held.on) q.gl.render(q.scene, q.camera);
    const w = s.current; if (held.on || curtain || d > 0.25) { w.d.length = 0; return; } if (w.quiet > 0) { w.quiet -= d; return; }
    w.d.push(d); if (w.d.length < 90) return; const mid = w.d.sort((a, b) => a - b)[45]; w.d = []; w.slow = mid > 1 / 42 ? w.slow + 1 : 0; if (w.slow < 2) return; w.slow = 0; if (mid > 1 / 28) onSlow(); else w.due = true;
  }, 1);
  return null;
}

/** Sits at the end of a scene: prepares its lighting programs and pictures out of sight, waits for a steady rhythm, then raises the curtain. */
export function Ready({ plates, tidy }: { plates: string[]; tidy: () => void }) {
  const { gl, scene, camera } = useThree();
  useEffect(() => {
    let ok = true; held.on = true;
    void (async () => {
      try { await Promise.race([gl.compileAsync(scene, camera), wait(3000)]); } catch { /* it will be prepared as it is drawn */ }
      if (!ok) return; tidy();
      for (const u of plates) { if (!ok) return; const t = plateReady(u); if (t) { gl.initTexture(t); await frame(); } }
      if (!ok) return; held.on = false; await frame(); await frame();
      const g = gl.getContext(); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, new Uint8Array(4));        // waits until the graphics card has truly finished
      const t0 = performance.now(); let last = await frame(); let good = 0;
      while (ok && good < 4 && performance.now() - t0 < 900) { const n = await frame(); good = n - last < 34 ? good + 1 : 0; last = n; }
      if (ok) useTrip.getState().lift();
    })();
    return () => { ok = false; held.on = false; };
  }, []); // eslint-disable-line
  return null;
}
