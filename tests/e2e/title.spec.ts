import { expect, test } from '@playwright/test';
import { boot, state, watch } from './helpers';

test('loads without console errors or external requests, title, Inizia, fly-in to the piazza', async ({ page }) => {
  const seen = watch(page);
  await boot(page, 'hud=1&intro=0');
  await expect(page.locator('.loading')).toHaveClass(/hidden/);
  await expect(page.getByRole('button', { name: 'Inizia', exact: true })).toBeVisible();
  let s = await state(page);
  expect(s.phase).toBe('title');
  expect(s.activeCamera).toBe('overview');
  expect(s.colliders).toContain('glb');
  const g = s as unknown as { fountainFallback: boolean; colliderNames: string[] };
  expect(g.fountainFallback).toBe(false);
  expect(g.colliderNames).toEqual(expect.arrayContaining(['col_grass_terrain', 'col_water_sea', 'hull_stone_fountain_basin']));
  expect(s.character?.clips.length).toBeGreaterThan(0);

  await page.getByRole('button', { name: 'Inizia', exact: true }).click();
  s = await state(page);
  expect(s.phase).toBe('flyin');
  // During the flight the camera is never inside anything and never under the ground.
  let minClear = Infinity;
  let minAlt = Infinity;
  for (let i = 0; i < 40 && (await state(page)).phase === 'flyin'; i++) {
    const c = (await state(page)).camera;
    minClear = Math.min(minClear, c.clearance);
    minAlt = Math.min(minAlt, c.local[2]!);
    await page.waitForTimeout(200);
  }
  await expect.poll(async () => (await state(page)).phase, { timeout: 15_000 }).toBe('play');
  s = await state(page);
  expect(minClear).toBeGreaterThan(0.05);
  expect(minAlt).toBeGreaterThan(0.5);
  expect(s.camera.distance).toBeLessThan(5);
  await page.waitForTimeout(800);
  await page.screenshot({ path: 'screenshots/tests/arrival.jpg', type: 'jpeg', quality: 85 });
  expect(seen.errors, seen.errors.join('\n')).toEqual([]);
  expect(seen.external).toEqual([]);
});

test('the fly-in can be skipped with a key', async ({ page }) => {
  await boot(page, 'hud=1&intro=0');
  await page.getByRole('button', { name: 'Inizia', exact: true }).click();
  await page.waitForTimeout(700);
  await page.keyboard.press('KeyX');
  await expect.poll(async () => (await state(page)).phase, { timeout: 5_000 }).toBe('play');
  const s = await state(page);
  expect(s.flying).toBe(false);
});
