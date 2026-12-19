/**
 * How the heavy files of public/ travel. The originals never change: `tools/leggero.ts` prepares these packets (on the
 * fly in development, inside dist/ in the build) and `scarica.ts` opens them.
 *  - models and baked worlds (.glb, .bin): `<url>z`, the same file in gzip, byte for byte once opened;
 *  - textures (.ktx2): `<url>a` + `<url>b`, the same file cut before its full-size level. The first part is about a
 *    quarter of the weight and already is a whole texture at half size; with the second one it is the original again.
 */
const IN_GZIP = /^\/(world|models)\/.+\.(glb|bin)$/;
const IN_DUE = /^\/textures\/[^/]+\.ktx2$/;

export const inGzip = (url: string): boolean => IN_GZIP.test(url);
export const inDue = (url: string): boolean => IN_DUE.test(url);

/** KTX2 header (little endian): width 20, height 24, level count 40, level index from 80 (offset, length, raw length). */
const LARGHEZZA = 20, ALTEZZA = 24, LIVELLI = 40, INDICE = 80, VOCE = 24;

/** Where the full-size level begins; the length of the file when it cannot be cut (one level, or not at the end). */
export function taglio(file: Uint8Array): number {
  const v = new DataView(file.buffer, file.byteOffset, file.byteLength);
  if (v.getUint32(LIVELLI, true) < 2) return file.byteLength;
  const da = Number(v.getBigUint64(INDICE, true)), lungo = Number(v.getBigUint64(INDICE + 8, true));
  return da + lungo === file.byteLength ? da : file.byteLength;
}

/** Whether these bytes are a first part (the full-size level is announced but not there). */
export const tagliata = (parte: Uint8Array): boolean => Number(new DataView(parte.buffer, parte.byteOffset, parte.byteLength).getBigUint64(INDICE, true)) >= parte.byteLength;

/** The first part as a texture of its own: same bytes, with the full-size level taken out of the header. */
export function mezzaTexture(parte: Uint8Array): Uint8Array<ArrayBuffer> {
  const out = new Uint8Array(parte), v = new DataView(out.buffer);
  const livelli = v.getUint32(LIVELLI, true);
  v.setUint32(LARGHEZZA, Math.max(1, v.getUint32(LARGHEZZA, true) >> 1), true);
  v.setUint32(ALTEZZA, Math.max(1, v.getUint32(ALTEZZA, true) >> 1), true);
  v.setUint32(LIVELLI, livelli - 1, true);
  out.copyWithin(INDICE, INDICE + VOCE, INDICE + livelli * VOCE);
  return out;
}
