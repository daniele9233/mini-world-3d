// Frame times on the real GPU, per quality preset, resolution and texture format.
//   node tools/benchmark.mjs [--base http://127.0.0.1:5212] [--seconds 12] [--presets cinematic,high,balanced]
//        [--sizes 1920x1080,2560x1440] [--tex ktx2,jpg] [--uncapped]
// Default: vsync on (the display rate is the ceiling; the percentiles show the headroom). --uncapped measures without
// vsync, but then Chrome queues frames and the times are CPU submit times with periodic stalls: read them with care.
// The adaptive pixel ratio is disabled (?adaptive=0) so every preset is measured at its own resolution.
// Load time = navigation -> game ready (world, character, colliders, shaders compiled). GPU memory = increase of the
// board's used memory (nvidia-smi) while the page is open: only meaningful with nothing else on the GPU.
// The camera follows a scripted walk around the piazza (same path every run) and then the planet overview.
// Writes reports/benchmark.json and reports/benchmark.md.
import { execSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { ROOT, arg, ensureServer, flag, launch, sleep } from './lib.mjs';

const base = arg('--base', 'http://127.0.0.1:5212');
const seconds = Number(arg('--seconds', 12));
const presets = arg('--presets', 'cinematic,high,balanced').split(',');
const sizes = arg('--sizes', '1920x1080,2560x1440').split(',').map((s) => s.split('x').map(Number));
const texs = arg('--tex', 'ktx2,jpg').split(',');

const gpuMem = () => {
  try {
    return Number(execSync('nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits').toString().trim().split('\n')[0]);
  } catch {
    return NaN;
  }
};

const stop = await ensureServer(base);
const results = [];
try {
  for (const tex of texs) {
    for (const [w, h] of sizes) {
      for (const q of presets) {
        const mem0 = gpuMem();
        const { browser, page } = await launch({ width: w, height: h, uncapped: flag('--uncapped') });
        const t0 = Date.now();
        await page.goto(`${base}/?auto=1&hud=0&adaptive=0&q=${q}${tex === 'jpg' ? '&tex=jpg' : ''}`);
        await page.waitForFunction(() => window.__olw && window.__olw.ready === true, null, { timeout: 240000, polling: 100 });
        const load = (Date.now() - t0) / 1000;
        await sleep(2500);
        await page.evaluate(() => {
          const o = window.__olw;
          o.teleport(3.4, -11.5, -0.28);
          o.hold('w');
          setTimeout(() => o.hold('d'), 2500);
          setTimeout(() => o.release('d'), 4200);
          setTimeout(() => o.hold('shift'), 5000);
        });
        await sleep(1500);
        await page.evaluate(() => window.__olw.resetStats());
        await sleep(seconds * 1000);
        const walk = await page.evaluate((n) => window.__olw.stats(n), 4000);
        const mem1 = gpuMem();
        await page.evaluate(() => {
          const o = window.__olw;
          o.release();
          o.setMode('overview');
        });
        await sleep(3500);
        await page.evaluate(() => window.__olw.resetStats());
        await sleep(4000);
        const space = await page.evaluate(() => window.__olw.stats(2000));
        const row = { tex, size: `${w}x${h}`, preset: q, load, gpuMB: mem1 - mem0, heapMB: Math.round(walk.heap / 1e6), walk, space };
        results.push(row);
        console.log(
          `${tex.padEnd(4)} ${row.size} ${q.padEnd(9)} load ${load.toFixed(1)} s, GPU +${row.gpuMB} MB, heap ${row.heapMB} MB | walk ${walk.fps} fps ` +
            `p50 ${walk.p50} p95 ${walk.p95} p99 ${walk.p99} ms, ${walk.drawCalls} draws ${(walk.triangles / 1e6).toFixed(2)} Mtris | overview ${space.fps} fps p95 ${space.p95}`,
        );
        await browser.close();
        await sleep(1500);
      }
    }
  }
} finally {
  stop();
}
mkdirSync(resolve(ROOT, 'reports'), { recursive: true });
const gpu = execSync('nvidia-smi --query-gpu=name,driver_version --format=csv,noheader').toString().trim();
writeFileSync(resolve(ROOT, 'reports/benchmark.json'), JSON.stringify({ date: new Date().toISOString(), gpu, seconds, vsync: !flag('--uncapped'), results }, null, 1));
const md = [
  `# Benchmark`,
  ``,
  `${new Date().toISOString().slice(0, 16)} - ${gpu} - Chrome headless (ANGLE D3D11), vsync ${flag('--uncapped') ? 'off' : 'on (144 Hz cap)'}, fixed pixel ratio, ${seconds} s scripted walk/run in the piazza, then 4 s of planet overview.`,
  `GPU memory: growth of the board's used memory while the page is open (nvidia-smi). Load: navigation to playable (world, character, colliders, compiled shaders).`,
  ``,
  `| textures | resolution | preset | load s | GPU MB | JS heap MB | avg fps | p50 ms | p95 ms | p99 ms | draw calls | triangles | overview fps / p95 ms |`,
  `|---|---|---|---|---|---|---|---|---|---|---|---|---|`,
  ...results.map(
    (r) =>
      `| ${r.tex} | ${r.size} | ${r.preset} | ${r.load.toFixed(1)} | ${r.gpuMB} | ${r.heapMB} | ${r.walk.fps} | ${r.walk.p50} | ${r.walk.p95} | ${r.walk.p99} | ${r.walk.drawCalls} | ${(r.walk.triangles / 1e6).toFixed(2)} M | ${r.space.fps} / ${r.space.p95} |`,
  ),
  ``,
].join('\n');
writeFileSync(resolve(ROOT, 'reports/benchmark.md'), md);
