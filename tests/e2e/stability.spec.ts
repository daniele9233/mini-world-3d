import { expect, test } from '@playwright/test';
import { advance, boot, manual, olw, state, watch } from './helpers';

const R = 90;

test('a full great circle around the planet in accelerated time: over the hills and through the sea', async ({ page }) => {
  const seen = watch(page);
  await boot(page);
  await manual(page, true);
  // 56 m north of the piazza, heading east: the circle meets no houses (in Corralejo it crosses the harbour beach);
  // hills up to 7 m and shin-deep sea. It started at 70 until 10/12/2026, when Corralejo's north front moved onto that circle.
  await olw(page, 'teleport', 0, 56, Math.PI / 2);
  await advance(page, 0.5);
  await page.keyboard.down('KeyW');
  await page.keyboard.down('ShiftLeft');
  let minAlt = Infinity;
  let maxAlt = -Infinity;
  let air = 0;
  let dist = 0;
  let prev = (await state(page)).player.world;
  let slow = 0;
  for (let t = 0; t < 176 && dist < 2 * Math.PI * R; t += 2) {
    await advance(page, 2);
    const s = await state(page);
    minAlt = Math.min(minAlt, s.player.altitude);
    maxAlt = Math.max(maxAlt, s.player.altitude);
    if (!s.player.grounded) air++;
    if (s.player.speed < 3) slow++;
    const p = s.player.world;
    dist += Math.hypot(p[0]! - prev[0]!, p[1]! - prev[1]!, p[2]! - prev[2]!);
    prev = p;
    for (const v of p) expect(Number.isFinite(v)).toBe(true);
  }
  await page.keyboard.up('ShiftLeft');
  await page.keyboard.up('KeyW');
  console.log(`lap ${dist.toFixed(1)} m, altitude ${minAlt.toFixed(2)}..${maxAlt.toFixed(2)}, slow samples ${slow}, airborne samples ${air}`);
  // Chord sum of 2 s samples slightly underestimates the arc: 99% of the circumference is a full lap.
  expect(dist).toBeGreaterThan(2 * Math.PI * R * 0.99);
  expect(minAlt).toBeGreaterThan(-2.2);
  expect(maxAlt).toBeLessThan(9);
  expect(air).toBeLessThan(3);
  expect(seen.errors).toEqual([]);
});

test('long session (30 minutes of accelerated play): stable, no NaN, no leaks', async ({ page }) => {
  test.setTimeout(400_000);
  const seen = watch(page);
  await boot(page);
  await manual(page, true);
  await olw(page, 'teleport', 3.4, -11.5, -0.28);
  const heap0 = await page.evaluate(() => (performance as unknown as { memory?: { usedJSHeapSize: number } }).memory?.usedJSHeapSize ?? 0);
  const keys = ['KeyW', 'KeyA', 'KeyS', 'KeyD'];
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let minute = 0; minute < 30; minute++) {
    for (let k = 0; k < 6; k++) {
      const key = keys[Math.floor(rnd() * 4)]!;
      await page.keyboard.down(key);
      if (rnd() < 0.5) await page.keyboard.down('ShiftLeft');
      if (rnd() < 0.3) await page.keyboard.press('Space');
      await advance(page, 10);
      await page.keyboard.up(key);
      await page.keyboard.up('ShiftLeft');
    }
    const s = await state(page);
    for (const v of [...s.player.world, ...s.camera.local, s.player.speed]) expect(Number.isFinite(v)).toBe(true);
    // Out of town she can climb the hills (up to 8 m) or wade in the sea (floor 2.05 m down).
    expect(s.player.altitude).toBeGreaterThan(-2.2);
    expect(s.player.altitude).toBeLessThan(9);
    expect(s.camera.clearance).toBeGreaterThan(0.02);
    // Keep her in town: back to the spawn every few minutes.
    if (minute % 5 === 4) await olw(page, 'teleport', 3.4, -11.5, -0.28);
  }
  await manual(page, false);
  await page.waitForTimeout(3000);
  const st = await olw<{ fps: number; p95: number; geometries: number; textures: number }>(page, 'stats', 120);
  const heap1 = await page.evaluate(() => {
    (window as unknown as { gc?: () => void }).gc?.();
    return (performance as unknown as { memory?: { usedJSHeapSize: number } }).memory?.usedJSHeapSize ?? 0;
  });
  console.log('long session', JSON.stringify(st), 'heap MB', (heap0 / 1e6).toFixed(1), '->', (heap1 / 1e6).toFixed(1));
  expect(st.fps).toBeGreaterThan(20);
  if (heap0 && heap1) expect(heap1 - heap0).toBeLessThan(80e6);
  expect(seen.errors).toEqual([]);
});
