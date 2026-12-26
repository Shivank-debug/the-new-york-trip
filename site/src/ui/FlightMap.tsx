import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { FLIGHT } from '../content';
import { useTrip } from '../state';
import { Skip } from './Opening';

/** hand-simplified coastlines (longitude, latitude), drawn as a dot map */
const LAND: number[][] = [
  [-168, 66, -156, 71, -125, 70, -95, 72, -82, 68, -95, 60, -92, 57, -82, 55, -79, 51, -78, 58, -70, 61, -64, 59, -56, 52, -66, 49, -60, 46, -70, 43, -70, 41, -74, 40, -76, 35, -81, 31, -80, 25, -83, 29, -90, 30, -97, 27, -97, 21, -91, 18, -87, 21, -88, 16, -83, 14, -83, 9, -79, 9, -85, 11, -95, 16, -105, 20, -112, 30, -117, 33, -124, 40, -124, 48, -135, 58, -150, 60, -165, 55],
  [-45, 60, -53, 67, -58, 75, -70, 78, -35, 83, -20, 80, -22, 70, -40, 65], [-78, 8, -72, 12, -60, 10, -50, 1, -35, -6, -39, -15, -48, -27, -58, -38, -66, -46, -70, -54, -74, -50, -71, -30, -70, -18, -81, -5],
  [-17, 15, -16, 22, -10, 30, -6, 36, 10, 37, 11, 33, 20, 31, 32, 31, 35, 27, 43, 12, 51, 12, 42, -2, 40, -15, 35, -24, 28, -33, 18, -34, 12, -17, 13, -5, 9, 4, -5, 5, -12, 8],
  [-9, 37, -9, 43, -1, 43, -4, 48, 2, 51, 8, 54, 9, 57, 12, 54, 20, 54, 24, 58, 30, 60, 22, 60, 25, 65, 18, 61, 17, 57, 13, 55, 6, 58, 6, 62, 15, 69, 28, 71, 42, 67, 45, 68, 68, 69, 75, 72, 105, 77, 140, 73, 180, 69, 162, 58, 156, 51, 155, 60, 140, 54, 140, 46, 130, 42, 127, 35, 122, 39, 118, 38, 122, 30, 115, 22, 108, 21, 109, 12, 104, 9, 101, 13, 103, 2, 98, 8, 97, 17, 91, 22, 87, 21, 80, 15, 78, 8, 73, 18, 70, 21, 66, 25, 57, 26, 50, 30, 56, 25, 60, 22, 52, 16, 43, 13, 35, 28, 35, 36, 27, 37, 26, 40, 23, 37, 19, 42, 13, 45, 18, 40, 16, 38, 10, 44, 3, 43, -1, 37, -6, 36],
  [-5, 50, 1, 51, 0, 53, -2, 56, -3, 58, -6, 58, -5, 55, -3, 53], [-10, 52, -6, 52, -6, 55, -9, 54], [-24, 65, -18, 63.4, -14, 65, -15, 66.3, -22, 66.3], [80, 6, 82, 7, 80, 9.6], [-84, 22, -75, 20, -80, 23.3],
];
const SEA: number[][] = [[28, 41, 41, 41, 38, 45, 31, 46.5], [47, 45, 52, 46, 54, 37, 49, 37]];
const inside = (p: number[], x: number, y: number) => { let c = false; for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) if (p[i + 1] > y !== p[j + 1] > y && x < ((p[j] - p[i]) * (y - p[i + 1])) / (p[j + 1] - p[i + 1]) + p[i]) c = !c; return c; };
const A = [77.1, 28.6]; const B = [-73.9, 40.7]; const R = Math.PI / 180;
/** the real shortest route over the globe, which is why it curves north */
const ROUTE = (() => { const v = ([lo, la]: number[]) => [Math.cos(la * R) * Math.cos(lo * R), Math.cos(la * R) * Math.sin(lo * R), Math.sin(la * R)]; const a = v(A); const b = v(B); const w = Math.acos(a[0] * b[0] + a[1] * b[1] + a[2] * b[2]); return Array.from({ length: 201 }, (_, i) => { const t = i / 200; const p = a.map((q, k) => (Math.sin((1 - t) * w) * q + Math.sin(t * w) * b[k]) / Math.sin(w)); return [Math.atan2(p[1], p[0]) / R, Math.asin(p[2]) / R]; }); })();
const merc = (la: number) => (Math.log(Math.tan(Math.PI / 4 + (la * R) / 2)) / R) * 0.8;

export function FlightMap() {
  const ref = useRef<HTMLCanvasElement>(null); const { next, reduced } = useTrip();
  useEffect(() => {
    const e = ref.current!; const c = e.getContext('2d')!; const dots: number[][] = []; for (let la = -40; la < 80; la += 2.1) for (let lo = -168 + (Math.round(la / 2.1) % 2) * 1.05; lo < 150; lo += 2.1) if (LAND.some((p) => inside(p, lo, la)) && !SEA.some((p) => inside(p, lo, la))) dots.push([lo, -merc(la)]);
    const P = ROUTE.map(([x, y]) => [x, -merc(y)]); let id = 0; let t = 0; let last = 0; const T = reduced ? 3 : 5.6;
    const f = (now: number) => {
      const dt = Math.min(0.05, (now - (last || now)) / 1000); last = now; t += dt; const D = Math.min(2, devicePixelRatio); const W = innerWidth; const H = innerHeight; if (e.width !== Math.round(W * D)) { e.width = Math.round(W * D); e.height = Math.round(H * D); } c.setTransform(D, 0, 0, D, 0, 0); c.clearRect(0, 0, W, H);
      const u0 = Math.min(1, Math.max(0, (t - 0.7) / (T - 1.4))); const u = u0 * u0 * (3 - 2 * u0); const i = Math.min(199, Math.floor(u * 200)); const k = u * 200 - i; const x = P[i][0] + (P[i + 1][0] - P[i][0]) * k; const y = P[i][1] + (P[i + 1][1] - P[i][1]) * k; const wide = W / H > 1.25; const s = wide ? Math.min(W / 215, H / 100) : H / 118; const cx = wide ? 2 : x * 0.86; const cy = wide ? -46 : -44 + (y + 44) * 0.25; const X = (q: number) => (q - cx) * s + W / 2; const Y = (q: number) => (q - cy) * s + H * 0.54;
      c.fillStyle = '#5a6c96'; const r = s * 0.62; for (const [a, b] of dots) { const px = X(a); const py = Y(b); if (px < -5 || px > W + 5 || py < -5 || py > H + 5) continue; c.beginPath(); c.arc(px, py, r, 0, 6.3); c.fill(); }
      c.setLineDash([2, 9]); c.lineCap = 'round'; c.lineWidth = 2; c.strokeStyle = '#d9b87870'; c.beginPath(); P.forEach(([a, b], n) => (n ? c.lineTo(X(a), Y(b)) : c.moveTo(X(a), Y(b)))); c.stroke(); c.setLineDash([]); c.lineWidth = 3; c.strokeStyle = '#d9b878'; c.beginPath(); for (let n = 0; n <= i; n++) c.lineTo(X(P[n][0]), Y(P[n][1])); c.lineTo(X(x), Y(y)); c.stroke();
      c.textAlign = 'center'; c.font = '600 16px "Inter Variable",sans-serif'; for (const [q, n, on] of [[P[0], FLIGHT.from, true], [P[200], FLIGHT.to, u > 0.93]] as [number[], string, boolean][]) { c.fillStyle = on ? '#f0d9a6' : '#d9b878aa'; c.beginPath(); c.arc(X(q[0]), Y(q[1]), 6, 0, 6.3); c.fill(); if (on) { c.strokeStyle = '#d9b87880'; c.lineWidth = 2; c.beginPath(); c.arc(X(q[0]), Y(q[1]), 6 + ((t * 14) % 18), 0, 6.3); c.stroke(); } const tw = c.measureText(n).width / 2 + 10; const tx = Math.min(W - tw, Math.max(tw, X(q[0]))); if (X(q[0]) > -40 && X(q[0]) < W + 40) { c.lineWidth = 4; c.strokeStyle = '#0b1428'; c.strokeText(n, tx, Y(q[1]) + 32); c.fillStyle = '#fffaf0'; c.fillText(n, tx, Y(q[1]) + 32); } }
      c.save(); c.translate(X(x), Y(y)); c.rotate(Math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])); const z = 1.15; c.scale(z, z); c.fillStyle = '#fffaf0'; c.shadowColor = '#000a'; c.shadowBlur = 10; c.shadowOffsetY = 6; c.beginPath(); c.moveTo(22, 0); c.quadraticCurveTo(18, -4, 9, -4); c.lineTo(-4, -20); c.lineTo(-9, -20); c.lineTo(-3, -4); c.lineTo(-14, -3); c.lineTo(-19, -9); c.lineTo(-22, -9); c.lineTo(-19, 0); c.lineTo(-22, 9); c.lineTo(-19, 9); c.lineTo(-14, 3); c.lineTo(-3, 4); c.lineTo(-9, 20); c.lineTo(-4, 20); c.lineTo(9, 4); c.quadraticCurveTo(18, 4, 22, 0); c.fill(); c.restore();
      if (t < T + 0.6) id = requestAnimationFrame(f); else next();
    }; id = requestAnimationFrame(f); return () => cancelAnimationFrame(id);
  }, [next, reduced]);
  return <div className="stage"><canvas ref={ref} role="img" aria-label={`${FLIGHT.from} → ${FLIGHT.to}`} className="absolute inset-0 h-full w-full" /><motion.h1 initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4, duration: 0.8 }} className="shade absolute inset-x-0 top-[max(4.6rem,10vh)] px-5 text-center text-[clamp(1.7rem,5vw,3.1rem)] text-cream">{FLIGHT.mapTitle}</motion.h1><Skip on={next} label={FLIGHT.skip} /></div>;
}
