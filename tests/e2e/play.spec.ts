import { expect, test, type Page } from '@playwright/test';
import { advance, boot, dist2, manual, olw, state, watch } from './helpers';

test.describe.configure({ mode: 'serial' });

let page: Page;
let seen: ReturnType<typeof watch>;

test.beforeAll(async ({ browser }) => {
  page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  seen = watch(page);
  await boot(page);
  await page.evaluate(() => localStorage.clear());
  await manual(page, true);
});

test.afterAll(async () => {
  expect(seen.errors, seen.errors.join('\n')).toEqual([]);
  await page.close();
});

const SPAWN: [number, number, number] = [3.4, -11.5, -0.276];

async function at(x: number, y: number, heading: number) {
  await olw(page, 'teleport', x, y, heading);
  await advance(page, 0.4);
}

test('WASD and arrows move relative to the camera, diagonals are normalised', async () => {
  for (const [key, dx, dy] of [
    ['KeyW', 0, 1],
    ['ArrowUp', 0, 1],
    ['KeyS', 0, -1],
    ['ArrowDown', 0, -1],
    ['KeyA', -1, 0],
    ['ArrowLeft', -1, 0],
    ['KeyD', 1, 0],
    ['ArrowRight', 1, 0],
  ] as const) {
    await at(0, -8, 0); // facing north, camera behind
    const a = (await state(page)).player.local;
    await page.keyboard.down(key);
    // A quarter turn from standing is a 0.6 s stepping turn, then she walks.
    await advance(page, 1.8);
    await page.keyboard.up(key);
    const b = (await state(page)).player.local;
    const mx = b[0]! - a[0]!;
    const my = b[1]! - a[1]!;
    expect(Math.hypot(mx, my), key).toBeGreaterThan(1.1);
    if (dx) expect(Math.sign(mx), key).toBe(dx);
    if (dy) expect(Math.sign(my), key).toBe(dy);
  }
  await at(0, -8, 0);
  await page.keyboard.down('KeyW');
  await page.keyboard.down('KeyD');
  await advance(page, 1.5);
  const s = await state(page);
  expect(s.input.move.x ** 2 + s.input.move.y ** 2).toBeCloseTo(1, 5);
  expect(s.player.speed).toBeLessThan(1.7);
  await page.keyboard.up('KeyW');
  await page.keyboard.up('KeyD');
});

test('running is faster than walking, speeds as tuned', async () => {
  await at(-6.5, -9, 0);
  await page.keyboard.down('KeyW');
  await advance(page, 1.2);
  const walk = (await state(page)).player.speed;
  await page.keyboard.down('ShiftLeft');
  await advance(page, 1.5);
  const run = (await state(page)).player.speed;
  await page.keyboard.up('ShiftLeft');
  await page.keyboard.up('KeyW');
  expect(walk).toBeGreaterThan(1.4);
  expect(walk).toBeLessThan(1.9);
  expect(run).toBeGreaterThan(4.2);
  expect(run).toBeLessThan(4.6);
});

test('jump: about 0.9 m, lands on the ground', async () => {
  await at(-6, -4, 0);
  let top = 0;
  await page.keyboard.press('Space');
  for (let i = 0; i < 20; i++) {
    await advance(page, 0.05);
    top = Math.max(top, (await state(page)).player.altitude);
  }
  await advance(page, 1);
  const s = await state(page);
  expect(top).toBeGreaterThan(0.75);
  expect(top).toBeLessThan(1.05);
  expect(s.player.grounded).toBe(true);
  expect(Math.abs(s.player.altitude)).toBeLessThan(0.05);
});

test('cannot walk into a building or into the fountain', async () => {
  // South front, between (1.4, -13.2) and (-5.4, -12.9): run south into it.
  await at(-2, -11, Math.PI);
  await page.keyboard.down('KeyW');
  await page.keyboard.down('ShiftLeft');
  await advance(page, 3);
  let s = await state(page);
  await page.keyboard.up('ShiftLeft');
  await page.keyboard.up('KeyW');
  expect(s.player.local[1]).toBeGreaterThan(-13.05 + 0.2);
  expect(s.camera.clearance).toBeGreaterThan(0.05);
  // The fountain at (0, 0.5): two climbable steps (0.13 and 0.268 m), then the basin rim (0.768 m) stops her.
  await at(0.3, -6, 0);
  await page.keyboard.down('KeyW');
  await advance(page, 4);
  s = await state(page);
  await page.keyboard.up('KeyW');
  expect(dist2(s.player.local, [0, 0.5])).toBeGreaterThan(1.92 + 0.2);
  expect(dist2(s.player.local, [0, 0.5])).toBeLessThan(2.47);
  expect(s.player.altitude).toBeGreaterThan(0.2);
  expect(s.player.altitude).toBeLessThan(0.32);
});

test('camera modes cycle with C, zoom with the wheel', async () => {
  await at(...SPAWN);
  const d0 = (await state(page)).camera.distance;
  await page.mouse.move(640, 360);
  await page.mouse.wheel(0, 600);
  await page.waitForTimeout(150);
  await advance(page, 1.5);
  const d1 = (await state(page)).camera.distance;
  expect(d1).toBeGreaterThan(d0 + 0.8);
  await page.mouse.wheel(0, -1200);
  await page.waitForTimeout(150);
  await advance(page, 1.5);
  expect((await state(page)).camera.distance).toBeLessThan(d1 - 1);

  await page.keyboard.press('KeyC');
  await advance(page, 3.5);
  let s = await state(page);
  expect(s.activeCamera).toBe('overview');
  expect(s.camera.local[2]).toBeGreaterThan(60);
  await page.keyboard.press('KeyC');
  await advance(page, 4);
  s = await state(page);
  expect(s.activeCamera).toBe('cinematic');
  expect(s.letterbox).toBeGreaterThan(0.05);
  await page.keyboard.press('KeyC');
  await advance(page, 2.5);
  s = await state(page);
  expect(s.activeCamera).toBe('third');
  expect(s.camera.distance).toBeLessThan(5);
});

test('other keys: mute, perf overlay, pause and resume, emotes do not break anything', async () => {
  await at(...SPAWN);
  const m0 = (await state(page)).muted;
  await page.keyboard.press('KeyM');
  await advance(page, 0.1);
  expect((await state(page)).muted).toBe(!m0);
  await page.keyboard.press('KeyM');
  await page.keyboard.press('F3');
  await advance(page, 0.1);
  await expect(page.locator('.perf')).toBeVisible();
  await page.keyboard.press('F3');
  for (const [k, playing] of [
    ['Digit1', 'Wave'],
    ['Digit2', 'Happy'],
    ['Digit4', 'IdleLook'],
  ] as const) {
    await page.keyboard.press(k);
    await advance(page, 0.3);
    const c = (await state(page)).character!;
    if (c.clips.includes(playing)) expect(c.playing).toBe(playing);
    await advance(page, 2.5);
  }
  // Near a bench, 3 walks her onto the seat; a movement key makes her stand up.
  await at(3.92, -0.92, -1.9);
  await page.keyboard.press('Digit3');
  await advance(page, 4);
  let s = await state(page);
  if (s.character!.clips.includes('SitDown')) {
    expect(s.character!.sitting).toBe('yes');
    expect(s.player.locked).toBe(true);
    expect(dist2(s.player.local, [4.77, -1.32])).toBeLessThan(0.08);
    expect(s.prompt).toBe('stand');
    await page.keyboard.down('KeyW');
    await advance(page, 2);
    await page.keyboard.up('KeyW');
  }
  await advance(page, 1);
  s = await state(page);
  expect(s.character!.sitting).toBe('no');
  expect(s.player.locked).toBe(false);
  // The fountain rim with E: she climbs the steps and sits on the rim (seat height 0.5 m).
  await at(3.0, 1.2, -1.75);
  expect((await state(page)).prompt).toBe('seat:0');
  await page.keyboard.press('KeyE');
  await advance(page, 4);
  s = await state(page);
  if (s.character!.clips.includes('SitDown')) {
    expect(s.character!.sitting).toBe('yes');
    expect(dist2(s.player.local, [2.33, 0.97])).toBeLessThan(0.08);
    expect(s.player.altitude).toBeGreaterThan(0.2);
    await page.keyboard.press('KeyE');
    await advance(page, 2);
    expect((await state(page)).character!.sitting).toBe('no');
  }
  await page.keyboard.press('Escape');
  await advance(page, 0.1);
  expect((await state(page)).phase).toBe('pause');
  await expect(page.getByRole('button', { name: 'Riprendi' })).toBeVisible();
  const before = (await state(page)).player.local;
  await page.keyboard.down('KeyW');
  await advance(page, 1);
  await page.keyboard.up('KeyW');
  expect(dist2((await state(page)).player.local, before)).toBeLessThan(1e-3);
  await page.keyboard.press('Escape');
  await advance(page, 0.1);
  expect((await state(page)).phase).toBe('play');
});

test('losing focus releases every key', async () => {
  await at(0, -8, 0);
  await page.keyboard.down('KeyW');
  await page.keyboard.down('ShiftLeft');
  await advance(page, 0.3);
  expect((await state(page)).input.move.y).toBe(1);
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  await advance(page, 0.6);
  const s = await state(page);
  expect(s.input.move.y).toBe(0);
  expect(s.input.run).toBe(false);
  expect(s.player.speed).toBeLessThan(0.05);
  await page.keyboard.up('KeyW');
  await page.keyboard.up('ShiftLeft');
});

test('a memory: prompt, E, camera and card, close, saved, next unlocked, reset', async () => {
  await at(1.7, -4.5, -0.25);
  let s = await state(page);
  expect(s.prompt).toBe('ricordo-01');
  await page.keyboard.press('KeyE');
  await advance(page, 0.2);
  s = await state(page);
  expect(s.phase).toBe('memory');
  expect(s.player.locked).toBe(true);
  await advance(page, 6);
  s = await state(page);
  expect(s.cardOpen).toBe(true);
  expect(s.activeCamera).toBe('cinematic');
  expect(s.letterbox).toBeGreaterThan(0.08);
  await manual(page, false);
  await expect(page.locator('.card.on')).toBeVisible();
  await expect(page.locator('.card__title')).toHaveText('Titolo del ricordo');
  await page.waitForTimeout(1500);
  await page.screenshot({ path: 'screenshots/tests/memory_card.jpg', type: 'jpeg', quality: 85 });
  await manual(page, true);
  await page.keyboard.press('KeyE');
  await advance(page, 3);
  s = await state(page);
  expect(s.phase).toBe('play');
  expect(s.cardOpen).toBe(false);
  expect(s.activeCamera).toBe('third');
  expect(s.player.locked).toBe(false);
  expect(s.progress.seen).toContain('ricordo-01');
  expect(s.progress.unlocked).toContain('ricordo-02');
  const saved = await page.evaluate(() => localStorage.getItem('olw.progress.v1'));
  expect(JSON.parse(saved!)).toMatchObject({ v: 1, seen: ['ricordo-01'], unlocked: ['ricordo-02'] });

  // Reset from the settings.
  await page.keyboard.press('Escape');
  await advance(page, 0.1);
  await page.getByRole('button', { name: 'Impostazioni' }).click();
  await page.getByRole('button', { name: 'Azzera i progressi' }).click();
  await page.getByRole('button', { name: 'Sì, azzera' }).click();
  s = await state(page);
  expect(s.progress.seen).toEqual([]);
  expect(await page.evaluate(() => localStorage.getItem('olw.progress.v1'))).toBeNull();
  await page.getByRole('button', { name: 'Indietro' }).click();
  await page.getByRole('button', { name: 'Riprendi' }).click();
  expect((await state(page)).phase).toBe('play');
});

test('time of day from the settings cross-fades', async () => {
  await page.keyboard.press('Escape');
  await advance(page, 0.1);
  await page.getByRole('button', { name: 'Impostazioni' }).click();
  await page.getByRole('button', { name: 'Notte' }).click();
  let s = await state(page);
  expect(s.timeOfDay).toBe(2);
  await page.getByRole('button', { name: 'Indietro' }).click();
  await page.getByRole('button', { name: 'Riprendi' }).click();
  await advance(page, 1);
  s = await state(page);
  expect(s.timeNow).toBeGreaterThan(0.05);
  expect(s.timeNow).toBeLessThan(2);
  await advance(page, 8);
  expect((await state(page)).timeNow).toBe(2);
  await olw(page, 'setTime', 1);
  expect((await state(page)).timeNow).toBe(1);
  await olw(page, 'setTime', 0);
});

test('resize keeps the canvas full screen', async () => {
  await manual(page, false);
  await page.setViewportSize({ width: 900, height: 600 });
  await page.waitForTimeout(600);
  let st = await olw<{ size: number[] }>(page, 'stats');
  expect(st.size).toEqual([900, 600]);
  await page.setViewportSize({ width: 1280, height: 720 });
  await page.waitForTimeout(600);
  st = await olw<{ size: number[] }>(page, 'stats');
  expect(st.size).toEqual([1280, 720]);
  await manual(page, true);
});
