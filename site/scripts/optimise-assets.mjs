/** Raw Blender exports -> small web files.   npm run assets
 *  characters: meshopt + WebP, a full and a low-power version.  pictures: WebP at two sizes. */
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, textureCompress, meshopt, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
import { existsSync, mkdirSync, statSync } from 'node:fs';
const SRC = new URL('../../blender/web/out/', import.meta.url); const OUT = new URL('../public/assets/', import.meta.url);
const p = (u, f) => decodeURIComponent(new URL(f, u).pathname).replace(/^\/([A-Za-z]:)/, '$1'); mkdirSync(p(OUT, '.'), { recursive: true });
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const kb = (f) => Math.round(statSync(f).size / 1024) + ' KB';
async function glb(src, out, size, low) {
  if (!existsSync(p(SRC, src))) return;
  const d = await io.read(p(SRC, src));
  if (low) for (const m of d.getRoot().listMaterials()) m.setNormalTexture(null);
  await d.transform(dedup(), weld(), resample(), prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size, size], quality: low ? 78 : 82, slots: /^(?!normal)/ }), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [size / 2, size / 2], quality: 90, slots: /normal/ }), meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
  await io.write(p(OUT, out), d); console.log(out, kb(p(OUT, out)));
}
const only = process.argv.slice(2); const want = (n) => !only.length || only.some((o) => n.startsWith(o));                 // npm run assets -- park terrace
for (const k of ['shivank', 'krishna', 'painter'].filter(want)) { await glb(k + '_raw.glb', k + '.glb', 2048); await glb(k + '_raw.glb', k + '-low.glb', 768, true); }
for (const k of ['props', 'props2'].filter(want)) { // props keep plain numbers: their moving parts (wings, head) are turned in code around their own pivots
  const d = await io.read(p(SRC, k + '_raw.glb')); await d.transform(dedup(), weld(), prune()); await io.write(p(OUT, k + '.glb'), d); console.log(k + '.glb', kb(p(OUT, k + '.glb')));
}
const PLATES = { bridge: ['far', 'mid', 'deck'], park: ['far', 'mid', 'ground', 'fore'], terrace: ['far', 'mid', 'ground', 'fore'], square: ['far', 'mid', 'ground'], booth: ['all'], boothin: ['all'], cafe: ['all'], 'skyline-sunset': ['all'], 'skyline-dusk': ['all'], 'skyline-night': ['all'], roof: ['all'] };
for (const [stop, layers] of Object.entries(PLATES)) if (want(stop)) for (const l of layers) for (const [suffix, w] of [['', 3200], ['-low', 1600]]) {
  const f = p(SRC, `${stop}_${l}_final.png`); if (!existsSync(f)) continue; const o = p(OUT, `${stop}-${l}${suffix}.webp`);
  await sharp(f).resize(stop === 'boothin' ? w * 0.6 : w).webp({ quality: l === 'far' || l === 'all' ? 82 : 78, alphaQuality: 88, effort: 6 }).toFile(o); console.log(o.split('/').pop(), kb(o));
}
for (const m of ['classic', 'dramatic', 'silly']) if (want('painting')) { const f = p(SRC, `painting_${m}.png`); if (existsSync(f)) await sharp(f).webp({ quality: 88 }).toFile(p(OUT, `painting-${m}.webp`)); }
