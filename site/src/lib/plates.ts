import { useLoader } from '@react-three/fiber';
import * as THREE from 'three';

/**
 * The painted backgrounds are big pictures. They are unpacked away from the main thread (createImageBitmap),
 * sent to the graphics card one at a time, and kept until the trip has moved on.
 */
const kept = new Map<string, THREE.Texture>();
const oldSafari = /^((?!chrome|android).)*safari/i.test(navigator.userAgent);        // its bitmap options are unreliable
const finish = (t: THREE.Texture, url: string) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; kept.set(url, t); return t; };
class PlateLoader extends THREE.Loader<THREE.Texture> {
  load(url: string, done: (t: THREE.Texture) => void, _?: unknown, fail?: (e: unknown) => void) {
    if (oldSafari || !('createImageBitmap' in window)) { new THREE.TextureLoader(this.manager).load(url, (t) => { const go = () => done(finish(t, url)); (t.image as HTMLImageElement).decode().then(go, go); }, undefined, fail); return; }
    this.manager.itemStart(url);
    fetch(url).then((r) => { if (!r.ok) throw new Error(`Could not load ${url}`); return r.blob(); })
      .then((b) => createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
      .then((i) => { const t = new THREE.Texture(i); t.flipY = false; done(finish(t, url)); this.manager.itemEnd(url); })
      .catch((e) => { fail?.(e); this.manager.itemError(url); this.manager.itemEnd(url); });
  }
}
export const usePlateTexture = (url: string) => useLoader(PlateLoader, url);
export const preloadPlate = (url: string) => { useLoader.preload(PlateLoader, url); };
export function forgetPlate(url: string) { const t = kept.get(url); if (!t) return; useLoader.clear(PlateLoader, url); kept.delete(url); t.dispose(); (t.image as ImageBitmap).close?.(); }
export const plateReady = (url: string) => kept.get(url);
