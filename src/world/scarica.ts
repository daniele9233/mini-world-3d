// Downloads the heavy files of public/ in the form they travel in (see pacchetti.ts).
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { inGzip } from './pacchetti';

type Avanza = (f: number) => void;
const PROVE = 3;

async function una(url: string, avanza?: Avanza): Promise<ArrayBuffer | null> {
  const gz = inGzip(url), r = await fetch(gz ? `${url}z` : url);
  // Vite answers a missing path with index.html
  if (r.status === 404 || (r.headers.get('content-type') ?? '').includes('text/html')) { void r.body?.cancel(); return null; }
  if (!r.ok || !r.body) throw new Error(`${url}: ${r.status}`);
  const totale = Number(r.headers.get('content-length') ?? 0); let arrivati = 0;
  let flusso: ReadableStream<Uint8Array<ArrayBuffer>> = r.body;
  if (avanza && totale) flusso = flusso.pipeThrough(new TransformStream<Uint8Array<ArrayBuffer>, Uint8Array<ArrayBuffer>>({ transform(c, k) { arrivati += c.byteLength; avanza(Math.min(1, arrivati / totale)); k.enqueue(c); } }));
  if (gz) flusso = flusso.pipeThrough(new DecompressionStream('gzip'));
  return new Response(flusso).arrayBuffer();
}

/** The original file, or null when it does not exist. A dropped connection is tried again. */
export async function scarica(url: string, avanza?: Avanza): Promise<ArrayBuffer | null> {
  for (let n = 1; ; n++) {
    try { return await una(url, avanza); } catch (e) { if (n >= PROVE) throw e; await new Promise(ok => setTimeout(ok, 600 * n)); }
  }
}

let lettore: GLTFLoader | null = null;
/** One loader for every GLB; geometry is unpacked in workers so that pages in front of the world stay smooth. */
export function lettoreGltf(): GLTFLoader {
  if (!lettore) { MeshoptDecoder.useWorkers?.(2); lettore = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); }
  return lettore;
}

/** A GLB of the world: throws when it is missing. */
export async function scaricaGltf(url: string, avanza?: Avanza) {
  const b = await scarica(url, avanza); if (!b) throw new Error(`${url} not found`);
  return lettoreGltf().parseAsync(b, url.slice(0, url.lastIndexOf('/') + 1));
}
