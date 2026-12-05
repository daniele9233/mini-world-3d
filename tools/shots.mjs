// Named screenshots from a JSON list of shots.
//   node tools/shots.mjs tools/shots.json [--base http://127.0.0.1:5212] [--out screenshots/shots] [--size 1920x1080] [--q high]
// Shot: { name, time?: 0..2, quality?, player?: [x, y, heading], pose?: { pos: [x,y,z], look: [x,y,z], fov? },
//         mode?: 'third'|'overview'|'cinematic', query?: 'url params', wait?: seconds, ui?: bool, js?: 'code run in the page' }
import { mkdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { ROOT, arg, ensureServer, launch, openGame, sleep } from './lib.mjs';

const list = JSON.parse(readFileSync(resolve(process.argv[2] ?? 'tools/shots.json'), 'utf8'));
const base = arg('--base', 'http://127.0.0.1:5212');
const out = resolve(ROOT, arg('--out', 'screenshots/shots'));
const [w, h] = arg('--size', '1920x1080').split('x').map(Number);
const quality = arg('--q', 'high');
mkdirSync(out, { recursive: true });

const stop = await ensureServer(base);
const { browser, page } = await launch({ width: w, height: h });
let query = '';
try {
  for (const s of list) {
    // A shot without query/ui/quality stays on the page of the previous one (sequences: memory, pause...).
    const q = s.query ?? (query && s.ui === undefined && s.quality === undefined ? query : `auto=1&hud=${s.ui ? 1 : 0}&q=${s.quality ?? quality}`);
    if (q !== query) {
      const gpu = await openGame(page, base, q);
      if (!query) console.log('GPU:', gpu);
      query = q;
      await sleep(1500);
    }
    await page.evaluate((s) => {
      const o = window.__olw;
      o.setCameraPose();
      if (s.time !== undefined) o.setTime(s.time);
      if (s.player) o.teleport(s.player[0], s.player[1], s.player[2] ?? 0, s.player[3]);
      if (s.mode) o.setMode(s.mode);
      if (s.pose) o.setCameraPose(s.pose.pos, s.pose.look, s.pose.fov ?? 46);
    }, s);
    if (s.js) await page.evaluate(s.js);
    await sleep((s.wait ?? 1.5) * 1000);
    const file = resolve(out, `${s.name}.jpg`);
    await page.screenshot({ path: file, type: 'jpeg', quality: 90 });
    const st = await page.evaluate(() => window.__olw.stats(120));
    const g = await page.evaluate(() => window.__olw.getState());
    console.log(s.name.padEnd(22), file, `${st.fps} fps p95 ${st.p95} ms draws ${st.drawCalls} tris ${st.triangles}`, `[${g.phase}${g.cardOpen ? ' card' : ''} ${g.activeCamera}]`);
  }
} finally {
  await browser.close();
  stop();
}
