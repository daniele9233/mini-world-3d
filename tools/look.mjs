// node tools/look.mjs out_dir [name ...] [--time t] [--size WxH] [--q extra] [--cams file.json]  (camera: [pos, look, fov, up?] in pole-chart metres)  -> screenshots of the look page (dev server on 5215 started on demand)
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const a = process.argv.slice(2), opt = (k, d) => { const i = a.indexOf(k); if (i < 0) return d; const v = a[i + 1]; a.splice(i, 2); return v; };
const time = opt('--time', '0'), [W, H] = opt('--size', '1600x900').split('x').map(Number), extra = opt('--q', '');
const camFile = opt('--cams', ''), out = a.shift(), cams = JSON.parse(fs.readFileSync(camFile ? camFile : new URL('./cams.json', import.meta.url))), names = a.length ? a : Object.keys(cams); fs.mkdirSync(out, { recursive: true });
const up = async () => { try { return (await fetch('http://127.0.0.1:5215/')).ok; } catch { return false; } };
let srv;
if (!(await up())) { srv = spawn('node', ['node_modules/vite/bin/vite.js', '--config', 'vite.look.config.ts'], { cwd: new URL('..', import.meta.url), env: { ...process.env, CI: 'true' }, stdio: 'ignore' }); for (let i = 0; i < 60 && !(await up()); i++) await new Promise(r => setTimeout(r, 500)); }
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
const p = await b.newPage({ viewport: { width: W, height: H } });
p.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log(m.type(), m.text().slice(0, 1500)); }); p.on('pageerror', e => console.log('PAGEERROR', e.message.slice(0, 800))); p.on('response', r => { if (r.status() >= 400) console.log('HTTP', r.status(), r.url()); });
const t0 = Date.now(); await p.goto(`http://127.0.0.1:5215/?time=${time}${extra}`);
try { await p.waitForFunction('window.__ready', null, { timeout: 120000 }); } catch { console.log('TIMEOUT'); }
console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's');
for (const n of names.slice(0, 3)) { const c = cams[n]; if (c) { await p.evaluate(([q, l, f, u]) => window.__look.pose(q, l, f, u), c); await p.waitForTimeout(600); } }   // warm-up: compile every program first
for (const n of names) {
  const c = cams[n]; if (!c) { console.log('no cam', n); continue; }
  await p.evaluate(([q, l, f, u]) => window.__look.pose(q, l, f, u), c); await p.waitForTimeout(900);
  const fps = await p.evaluate(() => new Promise(r => { const d = []; let last = performance.now(); const t = last; const f = () => { const now = performance.now(); d.push(now - last); last = now; now - t > 1500 ? r(d.slice(2)) : requestAnimationFrame(f); }; requestAnimationFrame(f); })).then(d => { d.sort((a, b) => a - b); const avg = d.reduce((a, b) => a + b, 0) / d.length; return `${(1000 / avg).toFixed(0)} (p95 ${d[Math.floor(d.length * .95)].toFixed(1)} ms)`; });
  const info = await p.evaluate(() => window.__look.info()); await p.screenshot({ path: `${out}/${n}_t${time}.jpg`, type: 'jpeg', quality: 90 });
  console.log(n, 'fps', fps, 'calls', info.calls, 'tris', (info.triangles / 1e6).toFixed(2) + 'M');
}
await b.close(); if (srv) srv.kill();
