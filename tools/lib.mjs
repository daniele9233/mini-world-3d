// Shared by the tools: dev server on demand, Chrome with the real GPU, waiting for the game.
import { spawn } from 'node:child_process';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const GPU_ARGS = ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'];

export function arg(name, fallback) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}
export const flag = (name) => process.argv.includes(name);

const alive = (url) => fetch(url).then((r) => r.ok, () => false);

/** Start `vite` on the port of `base` unless something already answers there. Returns a stop function. */
export async function ensureServer(base) {
  if (await alive(base)) return () => {};
  const port = new URL(base).port;
  const child = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', port, '--host', '127.0.0.1', '--strictPort'], {
    cwd: ROOT,
    env: { ...process.env, CI: 'true', OLW_TEST: '1' },
    stdio: 'ignore',
  });
  for (let i = 0; i < 150 && !(await alive(base)); i++) await new Promise((r) => setTimeout(r, 200));
  if (!(await alive(base))) throw new Error(`dev server did not start on ${base}`);
  return () => child.kill();
}

export async function launch({ width = 1920, height = 1080, uncapped = false, audio = false } = {}) {
  const args = [...GPU_ARGS];
  if (uncapped) args.push('--disable-gpu-vsync', '--disable-frame-rate-limit');
  if (!audio) args.push('--mute-audio');
  args.push('--autoplay-policy=no-user-gesture-required');
  const browser = await chromium.launch({ channel: 'chrome', headless: true, args });
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  page.on('pageerror', (e) => console.log('[pageerror]', e.message.slice(0, 400)));
  page.on('console', (m) => {
    if (m.type() === 'error' || (m.type() === 'warning' && process.env.OLW_VERBOSE)) console.log(`[${m.type()}]`, m.text().slice(0, 400));
  });
  return { browser, context, page };
}

/** Open the game and wait until it is playable (or on the title). */
export async function openGame(page, base, query = 'auto=1&hud=0', timeout = 180000) {
  await page.goto(`${base}/?${query}`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => window.__olw && window.__olw.ready === true, null, { timeout, polling: 250 });
  await page.waitForFunction(() => window.__olw.complete !== false, null, { timeout, polling: 250 });
  const renderer = await page.evaluate(() => {
    const c = document.createElement('canvas').getContext('webgl2');
    const ext = c?.getExtension('WEBGL_debug_renderer_info');
    return ext ? c.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown';
  });
  return renderer;
}

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
