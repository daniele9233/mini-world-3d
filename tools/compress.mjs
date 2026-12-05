// Meshopt compression of the world GLBs (in place, skips files already compressed).
// Positions 16 bit, normals 8 bit, baked colours untouched (already u8), UVs kept float (they are in metres).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, quantize, reorder } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import fs from 'node:fs';
import path from 'node:path';

await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const dir = process.argv[2] ?? 'public/world';
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.glb') && !f.endsWith('_inst.glb') && f !== 'colliders.glb')) {
  const p = path.join(dir, f), before = fs.statSync(p).size, doc = await io.read(p);
  if (doc.getRoot().listExtensionsUsed().some(e => e.extensionName === 'EXT_meshopt_compression')) { console.log(f, 'already compressed', (before / 1e6).toFixed(1), 'MB'); continue; }
  // meshopt() would also quantize TEXCOORD (our UVs are metres, not 0..1): do the steps by hand
  await doc.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ pattern: /^(POSITION|NORMAL)$/, patternTargets: /^(POSITION|NORMAL)$/, quantizePosition: 16, quantizeNormal: 8 }));
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
  await io.write(p, doc); console.log(f, (before / 1e6).toFixed(1), '->', (fs.statSync(p).size / 1e6).toFixed(1), 'MB');
}
