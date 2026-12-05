// Texture sets -> KTX2 (UASTC + Zstandard, mipmaps). Colour maps are perceptual (sRGB), normal / roughness / mask maps linear.
//   node tools/ktx2.mjs [src_dir=assets/textures/web] [out_dir=public/textures]
import { encodeToKTX2 } from 'ktx2-encoder';
import sharp from 'sharp';
import fs from 'node:fs';
import path from 'node:path';

const src = process.argv[2] ?? 'assets/textures/web', out = process.argv[3] ?? 'public/textures';
fs.mkdirSync(out, { recursive: true });
const imageDecoder = async (buf) => { const { data, info } = await sharp(buf).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data: new Uint8Array(data), width: info.width, height: info.height }; };
const files = fs.readdirSync(src).filter(f => /\.(jpg|png)$/.test(f));
let before = 0, after = 0;
const t0 = Date.now();
for (const f of files) {
  const p = path.join(src, f), o = path.join(out, f.replace(/\.(jpg|png)$/, '.ktx2'));
  if (fs.existsSync(o) && fs.statSync(o).mtimeMs > fs.statSync(p).mtimeMs) { after += fs.statSync(o).size; before += fs.statSync(p).size; continue; }
  const colour = /_c\.(jpg|png)$/.test(f), normal = /_n\.png$/.test(f);
  const data = await encodeToKTX2(new Uint8Array(fs.readFileSync(p)), { isUASTC: true, generateMipmap: true, needSupercompression: true, isPerceptual: colour, isNormalMap: normal, uastcLDRQualityLevel: 2, enableRDO: !normal, rdoQualityLevel: 1.0, imageDecoder });
  fs.writeFileSync(o, data); before += fs.statSync(p).size; after += data.byteLength;
  console.log(f, (fs.statSync(p).size / 1024 | 0) + 'KB ->', (data.byteLength / 1024 | 0) + 'KB');
}
console.log('total', (before / 1e6).toFixed(1), 'MB ->', (after / 1e6).toFixed(1), 'MB in', ((Date.now() - t0) / 1000).toFixed(0), 's');
