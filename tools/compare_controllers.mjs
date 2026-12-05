// Ecctrl vs own controller, measured on the same planet with a virtual clock.
// node tools/compare_controllers.mjs [--port 5212]  -> reports/controllers.json + table
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (n, d) => (process.argv.includes(n) ? process.argv[process.argv.indexOf(n) + 1] : d);
const port = Number(arg('--port', 5212));
const url = `http://127.0.0.1:${port}/tests/harness/ecctrl.html`;

const alive = () => fetch(url).then((r) => r.ok, () => false);
let server = null;
if (!(await alive())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(port), '--host', '127.0.0.1'], {
    cwd: ROOT,
    env: { ...process.env, CI: 'true', OLW_TEST: '1' },
    stdio: 'ignore',
  });
  for (let i = 0; i < 100 && !(await alive()); i++) await new Promise((r) => setTimeout(r, 200));
}

const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
page.on('pageerror', (e) => console.log('[pageerror]', e.message.slice(0, 300)));
page.on('console', (m) => m.type() === 'error' && console.log('[console]', m.text().slice(0, 300)));
await page.goto(url);
await page.waitForFunction('window.__idle === true', null, { timeout: 60000 });

const configs = [
  { label: 'own 60 Hz', controller: 'own', hz: 60, jitter: 0, timeStep: 1 / 60 },
  { label: 'own 144 Hz', controller: 'own', hz: 144, jitter: 0, timeStep: 1 / 60 },
  { label: 'own 30 Hz', controller: 'own', hz: 30, jitter: 0, timeStep: 1 / 60 },
  { label: 'own 75 Hz +-30%', controller: 'own', hz: 75, jitter: 0.3, timeStep: 1 / 60 },
  { label: 'ecctrl 60 Hz vary', controller: 'ecctrl', hz: 60, jitter: 0, timeStep: 'vary' },
  { label: 'ecctrl 144 Hz vary', controller: 'ecctrl', hz: 144, jitter: 0, timeStep: 'vary' },
  { label: 'ecctrl 30 Hz vary', controller: 'ecctrl', hz: 30, jitter: 0, timeStep: 'vary' },
  { label: 'ecctrl 75 Hz +-30% vary', controller: 'ecctrl', hz: 75, jitter: 0.3, timeStep: 'vary' },
  { label: 'ecctrl 60 Hz fixed 1/60', controller: 'ecctrl', hz: 60, jitter: 0, timeStep: 1 / 60 },
  { label: 'ecctrl 144 Hz fixed 1/60', controller: 'ecctrl', hz: 144, jitter: 0, timeStep: 1 / 60 },
  { label: 'ecctrl 30 Hz fixed 1/60', controller: 'ecctrl', hz: 30, jitter: 0, timeStep: 1 / 60 },
];
const only = arg('--only', '');
const results = {};
for (const { label, ...c } of configs) {
  if (only && !label.includes(only)) continue;
  await page.evaluate((c) => window.__mount(c), c);
  await page.waitForFunction('window.__ready === true', null, { timeout: 30000 });
  await page.waitForTimeout(200);
  results[label] = {};
  for (const s of ['walk', 'jump', 'curb', 'wall', 'slope', 'lap']) {
    const t0 = Date.now();
    try {
      results[label][s] = await page.evaluate(([s, c]) => window.__run(s, c), [s, c]);
    } catch (e) {
      results[label][s] = { error: e.message.slice(0, 120) };
    }
    results[label][s].ms = Date.now() - t0;
  }
  console.log('==', label);
  for (const [s, r] of Object.entries(results[label])) {
    console.log('  ', s.padEnd(6), Object.entries(r).map(([k, v]) => `${k}=${typeof v === 'number' ? +v.toFixed(4) : v}`).join('  '));
  }
}
mkdirSync(resolve(ROOT, 'reports'), { recursive: true });
writeFileSync(resolve(ROOT, 'reports/controllers.json'), JSON.stringify(results, null, 1));
await browser.close();
server?.kill();
process.exit(0);
