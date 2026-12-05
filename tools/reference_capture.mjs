// Captures technical-reference screenshots of messenger.abeto.co (never reused as art).
import { chromium } from 'playwright';
const out = process.argv[2];
const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
const net = []; p.on('response', async r => { try { const h = r.headers(); net.push({ u: r.url().replace('https://messenger.abeto.co', ''), t: h['content-type'], n: +(h['content-length'] || 0) }); } catch {} });
const t0 = Date.now(); await p.goto('https://messenger.abeto.co/', { waitUntil: 'domcontentloaded' });
for (let i = 0; i < 8; i++) { await p.waitForTimeout(2500); await p.screenshot({ path: `${out}/m_load_${i}.jpg`, quality: 70, type: 'jpeg' }); }
console.log('text', (await p.evaluate(() => document.body.innerText)).slice(0, 400));
await p.mouse.click(800, 450); await p.waitForTimeout(3500); await p.screenshot({ path: `${out}/m_a.jpg`, quality: 75, type: 'jpeg' });
await p.mouse.click(800, 620); await p.waitForTimeout(3500); await p.screenshot({ path: `${out}/m_b.jpg`, quality: 75, type: 'jpeg' });
const key = async (k, ms) => { await p.keyboard.down(k); await p.waitForTimeout(ms); await p.keyboard.up(k); };
await key('ArrowUp', 2500); await p.screenshot({ path: `${out}/m_c.jpg`, quality: 75, type: 'jpeg' });
await key('ArrowLeft', 900); await key('ArrowUp', 3000); await p.screenshot({ path: `${out}/m_d.jpg`, quality: 75, type: 'jpeg' });
await p.mouse.move(800, 450); await p.mouse.down(); await p.mouse.move(1150, 480, { steps: 20 }); await p.mouse.up(); await p.waitForTimeout(800); await p.screenshot({ path: `${out}/m_e.jpg`, quality: 75, type: 'jpeg' });
await key('ArrowUp', 5000); await p.screenshot({ path: `${out}/m_f.jpg`, quality: 75, type: 'jpeg' });
const fps = await p.evaluate(() => new Promise(r => { let n = 0; const t = performance.now(); const f = () => { n++; if (performance.now() - t > 3000) r(n / 3); else requestAnimationFrame(f); }; requestAnimationFrame(f); }));
console.log('fps', fps, 'canvas', await p.evaluate(() => [...document.querySelectorAll('canvas')].map(c => [c.width, c.height])), 'ms', Date.now() - t0);
const by = {}; for (const n of net) { const e = (n.u.split('?')[0].match(/\.(\w+)$/) || [, 'other'])[1]; (by[e] ??= [0, 0]); by[e][0]++; by[e][1] += n.n; } console.log(JSON.stringify(by));
console.log(net.sort((a, b) => b.n - a.n).slice(0, 25).map(n => (n.n / 1024 | 0) + 'KB ' + n.u.slice(0, 90)).join('\n'));
await b.close();
