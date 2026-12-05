/**
 * Optional asset loading. Files of other departments (models, colliders, story images) may not exist yet: a missing
 * file is `null`, never an exception and never a red line in the console.
 *
 * In development Vite answers missing paths with index.html, in production the list of shipped files is baked in by
 * vite.config.ts (`__OLW_FILES__`), so no request is made for something that is not there.
 */
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

declare const __OLW_FILES__: string[] | null;

const FILES: ReadonlySet<string> | null =
  typeof __OLW_FILES__ !== 'undefined' && __OLW_FILES__ ? new Set(__OLW_FILES__) : null;

const loader = /* @__PURE__ */ (() => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder))();

const path = (url: string) => import.meta.env.BASE_URL.replace(/\/$/, '') + url;

/** Fetch a file that may be missing. `onProgress` gets 0..1. */
export async function fetchOptional(url: string, onProgress?: (f: number) => void): Promise<ArrayBuffer | null> {
  if (FILES && !FILES.has(url)) return null;
  const res = await fetch(path(url)).catch(() => null);
  if (!res || !res.ok) return null;
  if ((res.headers.get('content-type') ?? '').includes('text/html')) {
    void res.body?.cancel();
    return null;
  }
  const total = Number(res.headers.get('content-length') ?? 0);
  if (!onProgress || !res.body || !total) return res.arrayBuffer();
  const chunks: Uint8Array[] = [];
  let at = 0;
  const reader = res.body.getReader();
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
    at += value.length;
    // A compressed transfer can be longer than its content-length.
    onProgress(Math.min(1, at / total));
  }
  const out = new Uint8Array(at);
  let o = 0;
  for (const c of chunks) {
    out.set(c, o);
    o += c.length;
  }
  return out.buffer;
}

export async function fetchJson(url: string): Promise<unknown> {
  const buf = await fetchOptional(url);
  if (!buf) return null;
  try {
    return JSON.parse(new TextDecoder().decode(buf)) as unknown;
  } catch {
    console.warn(`[olw] ${url} is not valid JSON`);
    return null;
  }
}

/** GLB or null if the file does not exist. */
export async function loadGltf(url: string, onProgress?: (f: number) => void): Promise<GLTF | null> {
  const buf = await fetchOptional(url, onProgress);
  if (!buf || buf.byteLength < 20) return null;
  if (new DataView(buf).getUint32(0, true) !== 0x46546c67) return null;
  return loader.parseAsync(buf, path(url.slice(0, url.lastIndexOf('/') + 1)));
}

/** Whether an image of the story exists (checked by loading it). */
export function imageExists(url: string): Promise<boolean> {
  if (FILES && !FILES.has(url)) return Promise.resolve(false);
  return fetch(path(url), { method: 'HEAD' }).then(
    (r) => r.ok && !(r.headers.get('content-type') ?? '').includes('text/html'),
    () => false,
  );
}

export const assetUrl = path;
