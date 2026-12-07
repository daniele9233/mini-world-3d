// Captures the new behind-plane chase-cam flight, toggleable globe-cam, live indoor third-person camera
// inside La Mangiatoia (even when 'Ampia' is active!), and the animated Via dei Due Ponti street with palazzi & cars.
import fs from 'node:fs';
import path from 'node:path';
import { launch } from './lib.mjs';

const base = process.argv[2] ?? 'http://127.0.0.1:5210';
const outDir = process.argv[3] ?? 'shots_roma';
fs.mkdirSync(outDir, { recursive: true });

const { browser, page } = await launch(`${base}/?auto=1`, { wait: false });
await page.goto(`${base}/?auto=1`);
await page.waitForFunction(() => window.__olw?.ready, { timeout: 25000 });
await page.waitForTimeout(800);

// 1. Start from Corralejo, launch flight to Roma, capture NEW default behind-the-plane chase-cam (day & blue hour!)
await page.evaluate(() => {
  window.__olw.setTime(0, true);
  window.__olw.setView('far'); // Ampia active!
  window.__olw.teleport(28.5, -150.5, 2.8, 0.06);
});
await page.waitForTimeout(400);
await page.evaluate(() => {
  window.__olw.flyTo('roma');
  window.__olw.setFlightProgress(0.45, 'chase');
});
await page.waitForTimeout(450);
await page.screenshot({ path: path.join(outDir, 'flight_chase_giorno.jpg'), type: 'jpeg', quality: 92 });
console.log('saved flight_chase_giorno.jpg');

await page.evaluate(() => {
  window.__olw.setTime(1, true);
  window.__olw.setFlightProgress(0.56, 'chase');
});
await page.waitForTimeout(450);
await page.screenshot({ path: path.join(outDir, 'flight_chase_blu.jpg'), type: 'jpeg', quality: 92 });
console.log('saved flight_chase_blu.jpg');

// 2. Verify toggleable panoramic globe-cam (kept in memory!)
await page.evaluate(() => {
  window.__olw.setFlightProgress(0.56, 'globe');
});
await page.waitForTimeout(400);
await page.screenshot({ path: path.join(outDir, 'flight_globe_blu.jpg'), type: 'jpeg', quality: 92 });
console.log('saved flight_globe_blu.jpg');

// 3. Land at La Mangiatoia, keep 'Ampia' ('far') view active, and test LIVE third-person camera walking INSIDE!
await page.evaluate(() => {
  window.__olw.setTime(0, true);
  window.__olw.skip();
});
await page.waitForTimeout(600);
// Live street shot with animated traffic + palazzi + parked cars
await page.screenshot({ path: path.join(outDir, 'street_animated_live.jpg'), type: 'jpeg', quality: 92 });
console.log('saved street_animated_live.jpg');

// Close-up of sculpted parked cars + animated street traffic on Via dei Due Ponti
await page.evaluate(async () => {
  const r = await import('/src/story/roma.ts');
  const p = r.romaToPole(-6.2, -12.6);
  const h = r.romaHeading([-6.2, -12.6], [3.5, -16.8]);
  window.__olw.teleport(p[0], p[1], h, 0.08);
});
await page.waitForTimeout(550);
await page.screenshot({ path: path.join(outDir, 'street_cars_closeup.jpg'), type: 'jpeg', quality: 92 });
console.log('saved street_cars_closeup.jpg');

// Teleport Gioia inside the entry hall turning RIGHT toward La Sala Grande (with Ampia 'far' still active -> verify auto indoor camera!)
await page.evaluate(async () => {
  const r = await import('/src/story/roma.ts');
  const p = r.romaToPole(-0.6, 0.2);
  const h = r.romaHeading([-0.6, 0.2], [11.0, 1.8]);
  window.__olw.teleport(p[0], p[1], h, 0.09);
});
await page.waitForTimeout(600);
await page.screenshot({ path: path.join(outDir, 'indoor_sala_live.jpg'), type: 'jpeg', quality: 92 });
console.log('saved indoor_sala_live.jpg');
const st = await page.evaluate(() => ({ state: window.__olw.getState(), stats: window.__olw.stats(60) }));
console.log('indoor sala camera dist:', st.state.camera.distance, 'fov:', st.state.camera.fov, 'fps:', st.stats.fps);

// Teleport Gioia halfway down La Sala Grande and out RIGHT (-Y) into the golden-canopy veranda looking back at the open doorway!
await page.evaluate(async () => {
  const r = await import('/src/story/roma.ts');
  const p = r.romaToPole(9.0, -6.8);
  const h = r.romaHeading([9.0, -6.8], [9.0, -1.5]);
  window.__olw.teleport(p[0], p[1], h, 0.09);
});
await page.waitForTimeout(600);
await page.screenshot({ path: path.join(outDir, 'indoor_veranda_live.jpg'), type: 'jpeg', quality: 92 });
console.log('saved indoor_veranda_live.jpg');

await browser.close();
