// Real-time gameplay capture of the canvas (MediaRecorder on canvas.captureStream, VP9 at high bitrate).
//   node tools/capture_video.mjs [--base http://127.0.0.1:5212] [--seconds 20] [--size 1920x1080] [--q high]
//        [--script title|walk|memory] [--out renders/engine/capture_<script>.webm]
// title: title screen, Inizia, fly-in, a walk; walk: spawn and a walk around the fountain; memory: walk to the memory and live it.
import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { ROOT, arg, ensureServer, launch, openGame, sleep } from './lib.mjs';

const base = arg('--base', 'http://127.0.0.1:5212');
const seconds = Number(arg('--seconds', 20));
const [w, h] = arg('--size', '1920x1080').split('x').map(Number);
const q = arg('--q', 'high');
const script = arg('--script', 'walk');
const out = resolve(ROOT, arg('--out', `renders/engine/capture_${script}.webm`));

const stop = await ensureServer(base);
const { browser, page } = await launch({ width: w, height: h });
try {
  await openGame(page, base, script === 'title' ? `hud=1&q=${q}` : `auto=1&hud=1&q=${q}`);
  await sleep(2000);
  await page.evaluate(() => {
    const canvas = document.querySelector('canvas');
    const stream = canvas.captureStream(60);
    const mime = ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'].find((m) => MediaRecorder.isTypeSupported(m));
    const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 40_000_000 });
    const chunks = [];
    rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
    window.__rec = { rec, chunks, done: new Promise((r) => (rec.onstop = r)) };
    rec.start(1000);
  });
  const o = (fn, ...a) => page.evaluate(([fn, a]) => window.__olw[fn](...a), [fn, a]);
  if (script === 'title') {
    await sleep(3000);
    await page.getByRole('button', { name: 'Inizia' }).click();
    await sleep(7500);
    await page.keyboard.down('KeyW');
    await sleep(Math.max(0, seconds * 1000 - 10500));
    await page.keyboard.up('KeyW');
  } else if (script === 'memory') {
    await o('teleport', 3.4, -11.5, -0.28);
    await page.keyboard.down('KeyW');
    await sleep(4300);
    await page.keyboard.up('KeyW');
    await sleep(600);
    await page.keyboard.press('KeyE');
    await sleep(Math.max(4000, seconds * 1000 - 9000));
    await page.keyboard.press('KeyE');
    await sleep(3500);
  } else {
    await o('teleport', 3.4, -11.5, -0.28);
    const plan = [
      ['KeyW', 2600],
      ['KeyD', 1600],
      ['ShiftLeft+KeyW', 2400],
      ['KeyA', 1800],
      ['KeyW', 1500],
      ['Space', 300],
      ['KeyS', 1600],
    ];
    let t = 0;
    while (t < seconds * 1000 - 1500) {
      for (const [keys, ms] of plan) {
        const k = keys.split('+');
        for (const x of k) await page.keyboard.down(x);
        await sleep(ms);
        for (const x of k) await page.keyboard.up(x);
        t += ms;
        if (t >= seconds * 1000 - 1500) break;
      }
    }
    await sleep(1500);
  }
  const data = await page.evaluate(async () => {
    const r = window.__rec;
    r.rec.stop();
    await r.done;
    const blob = new Blob(r.chunks, { type: r.rec.mimeType });
    const buf = new Uint8Array(await blob.arrayBuffer());
    let s = '';
    for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode(...buf.subarray(i, i + 0x8000));
    return btoa(s);
  });
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, Buffer.from(data, 'base64'));
  const st = await page.evaluate(() => window.__olw.stats(600));
  console.log('wrote', out, `${(Buffer.byteLength(data, 'base64') / 1e6).toFixed(1)} MB`, `${st.fps} fps p95 ${st.p95} ms`);
} finally {
  await browser.close();
  stop();
}
