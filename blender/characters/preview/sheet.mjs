// node sheet.mjs job.json   -> renders contact sheets with three.js in headless Chrome (same loader/mixer as the engine)
// job: {glb, jobs:[{out, clip, times | n, loop, views, tw, th, size, speed, seat, label...}]}
import http from 'http';
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
const OLW = 'D:/3dGioia/storyboard/our-little-world';
const req = createRequire(OLW + '/package.json');
const { chromium } = req('playwright');
const sharp = req('sharp');
const J = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary', '.json': 'application/json', '.mjs': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = u.startsWith('/three/') ? OLW + '/node_modules' + u : u === '/model.glb' ? J.glb : OLW + '/blender/characters/preview' + u;
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});
await new Promise(k => srv.listen(0, '127.0.0.1', k));
const port = srv.address().port;
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
const p = await b.newPage({ viewport: { width: 1200, height: 800 } });
p.on('console', m => { if (m.type() === 'error' || J.verbose) console.log('[page]', m.text().slice(0, 600)); });
p.on('pageerror', e => console.log('[err]', e.message));
await p.goto(`http://127.0.0.1:${port}/sheet.html`);
await p.waitForFunction('window.ready===true');
const clips = await p.evaluate(() => window.load('/model.glb'));
if (J.list) console.log(JSON.stringify(clips));
const dur = Object.fromEntries(clips);
for (const o of J.jobs) {
  if (!o.times) {
    const d = dur[o.clip], n = o.n || 10, t0 = o.t0 ?? 0, t1 = o.t1 ?? d;
    o.times = [...Array(n)].map((_, i) => t0 + (t1 - t0) * i / (o.loop ? n : n - 1));
  }
  o.tw ??= 190; o.th ??= 300;
  await p.evaluate(o => window.sheet(o), o);
  const url = await p.evaluate(() => document.getElementById('c').toDataURL('image/png'));
  const buf = Buffer.from(url.split(',')[1], 'base64');
  const W = o.tw * (o.cols || o.times.length), lab = (o.label ?? o.clip ?? 'rest');
  const tt = o.cols ? '' : o.times.map((t, i) => `<text x="${i * o.tw + o.tw - 50}" y="13" font-family="Arial" font-size="12" fill="#fd8">${t.toFixed(3)}</text>`).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="18"><rect width="100%" height="100%" fill="#222"/><text x="4" y="13" font-family="Arial" font-size="12" fill="#fff">${lab}</text>${tt}</svg>`;
  const md = await sharp(buf).metadata();
  const ext = await sharp(buf).extend({ top: 18, background: '#222' }).png().toBuffer();
  const fin = sharp(ext).composite([{ input: Buffer.from(svg), top: 0, left: 0 }]);
  fs.mkdirSync(path.dirname(o.out), { recursive: true });
  if (o.out.endsWith('.jpg')) await fin.flatten({ background: '#222' }).jpeg({ quality: 88 }).toFile(o.out); else await fin.toFile(o.out);
  console.log('wrote', o.out, md.width + 'x' + md.height);
}
await b.close();
srv.close();
