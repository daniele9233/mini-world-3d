import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const [fa, fb] = process.argv.slice(2); const a = await io.read(fa), b = await io.read(fb);
const ma = a.getRoot().listMeshes(), mb = b.getRoot().listMeshes(); console.log(ma.length, mb.length);
for (const A0 of ma.slice(0, 3)) {
  const name = A0.getName(), A = A0.listPrimitives()[0], B = mb.find(m => m.getName() === name)?.listPrimitives()[0];
  for (const s of A.listSemantics()) { const x = A.getAttribute(s), y = B.getAttribute(s); const xa = Array.from(x.getArray().slice(0, 6)).map(v => +v.toFixed(3)), ya = Array.from(y.getArray().slice(0, 6)).map(v => +v.toFixed(3)); console.log(name, s, x.getCount(), y.getCount(), JSON.stringify(xa), JSON.stringify(ya), y.getComponentType(), y.getNormalized()); }
}
