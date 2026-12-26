import * as THREE from 'three';
/** Small textures drawn in code, made once and kept. */
const cache = new Map<string, THREE.CanvasTexture>();
export function drawn(key: string, w: number, h: number, paint: (c: CanvasRenderingContext2D) => void, srgb = true) {
  let t = cache.get(key); if (t) return t; const e = document.createElement('canvas'); e.width = w; e.height = h; paint(e.getContext('2d')!); t = new THREE.CanvasTexture(e); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; cache.set(key, t); return t;
}
export function rand(seed: number) { let s = seed; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }
export const blobTexture = () => drawn('blob', 128, 128, (c) => { const g = c.createRadialGradient(64, 64, 4, 64, 64, 62); g.addColorStop(0, 'rgba(12,8,6,.85)'); g.addColorStop(0.45, 'rgba(12,8,6,.38)'); g.addColorStop(1, 'rgba(12,8,6,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
export const dotTexture = () => drawn('dot', 64, 64, (c) => { const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64); });
export const cloudTexture = (n: number) => drawn('cloud' + n, 512, 320, (c) => {
  const r = rand(91 + n * 17); for (let i = 0; i < 150; i++) { const a = r() * 6.283; const d = Math.sqrt(r()); const x = 256 + Math.cos(a) * d * 165; const y = 190 + Math.sin(a) * d * (a > Math.PI ? 105 : 42); const q = 24 + r() * 52 * (1 - d * 0.45); const l = 225 + 30 * (1 - y / 320) - (y > 200 ? 26 : 0); const g = c.createRadialGradient(x, y - q * 0.2, 0, x, y, q); g.addColorStop(0, `rgba(${l + 8},${l},${l - 6},.34)`); g.addColorStop(1, `rgba(${l},${l - 5},${l - 8},0)`); c.fillStyle = g; c.fillRect(0, 0, 512, 320); }
  const e = document.createElement('canvas'); e.width = 512; e.height = 320; e.getContext('2d')!.drawImage(c.canvas, 0, 0); c.clearRect(0, 0, 512, 320); c.filter = 'blur(5px)'; c.drawImage(e, 0, 0); c.filter = 'none';
});
export const paperTexture = (key: string, base: string, extra?: (c: CanvasRenderingContext2D) => void, w = 1024, h = 700) => drawn(key, w, h, (c) => {
  c.fillStyle = base; c.fillRect(0, 0, w, h); const r = rand(7); c.lineWidth = 1;
  for (let i = 0; i < 9000; i++) { const x = r() * w; const y = r() * h; const a = r() * 6.283; const l = 3 + r() * 12; c.strokeStyle = r() > 0.5 ? 'rgba(255,252,240,.13)' : 'rgba(120,88,48,.07)'; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); }
  extra?.(c);
});
