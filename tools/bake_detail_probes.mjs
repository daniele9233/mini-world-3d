// Extract a light field from the existing Cycles bakes, without rewriting any source mesh.
// Run from the project root before Blender's build_details.py.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { mkdirSync, writeFileSync } from 'node:fs';
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const cache = 'blender/scenes/cache';
mkdirSync(cache,{recursive:true});
for (const id of ['corralejo_p4','corralejo_p5','corralejo_p6','roma_mangiatoia','roma_juvenia']) {
  const doc = await io.read('public/world/'+id+'.glb');
  const samples = [];
  for(const node of doc.getRoot().listNodes()) {
    const m=node.getWorldMatrix();
    for (const prim of node.getMesh()?.listPrimitives() ?? []) {
      const [p,a,b,c]=['POSITION','_BA','_BB','_BC'].map(k=>prim.getAttribute(k));
      if (!p || !a || !b || !c) continue;
      // Positions in Blender axes. Indirect illumination varies slowly compared with the geometry.
      for(let i=0;i<p.getCount();i+=5) {
        const [x,y,z]=p.getElement(i,[]);
        const at=j=>m[j]*x+m[j+4]*y+m[j+8]*z+m[j+12];
        samples.push(at(0),-at(2),at(1),...a.getElement(i,[]),...b.getElement(i,[]).slice(0,3),...c.getElement(i,[]).slice(0,3));
      }
    }
  }
  console.log(id,samples.length/13);
  writeFileSync(cache+'/'+id+'.probes',new Float32Array(samples));
}
