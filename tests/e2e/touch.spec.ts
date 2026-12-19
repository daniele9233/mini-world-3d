import { expect, test, type Browser, type CDPSession, type Page } from '@playwright/test';
import { advance, boot, manual, olw, state, watch } from './helpers';

/**
 * On a phone (touch screen, portrait): the joystick walks Gioia, one finger on the world turns the camera,
 * the jump button makes her jump. Touches go through the browser's own touch input (CDP), as on a real phone.
 */

test.describe.configure({ mode: 'serial' });

let page: Page;
let cdp: CDPSession;
let seen: ReturnType<typeof watch>;

async function phone(browser: Browser): Promise<Page> {
  const ctx = await browser.newContext({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 1,
    isMobile: true,
    hasTouch: true,
  });
  return ctx.newPage();
}

type Pt = { x: number; y: number };
const touch = (type: 'touchStart' | 'touchMove' | 'touchEnd', pts: Pt[]) =>
  cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((p) => ({ x: p.x, y: p.y, id: 1 })) });

async function centre(sel: string): Promise<Pt & { r: number }> {
  const b = await page.locator(sel).boundingBox();
  if (!b) throw new Error(`${sel} not on screen`);
  return { x: b.x + b.width / 2, y: b.y + b.height / 2, r: b.width / 2 };
}

test.beforeAll(async ({ browser }) => {
  page = await phone(browser);
  seen = watch(page);
  cdp = await page.context().newCDPSession(page);
  await boot(page, 'auto=1');
  await page.evaluate(() => localStorage.clear());
  await expect.poll(async () => (await state(page)).phase, { timeout: 30_000 }).toBe('play');
  await manual(page, true);
});

test.afterAll(async () => {
  expect(seen.errors, seen.errors.join('\n')).toEqual([]);
  await page.context().close();
});

test('the joystick is on screen and walks her forward, then she stops when the thumb lifts', async () => {
  await expect(page.locator('.stick')).toBeVisible();
  await expect(page.locator('.touch-buttons button')).toHaveCount(2);
  await olw(page, 'teleport', 0, -8, 0);
  await advance(page, 0.4);
  const a = (await state(page)).player.local;
  const c = await centre('.stick');
  await touch('touchStart', [c]);
  await touch('touchMove', [{ x: c.x, y: c.y - c.r * 0.7 }]);
  await advance(page, 0.1);
  const s = await state(page);
  expect(s.input.move.y).toBeGreaterThan(0.5);
  expect(Math.abs(s.input.move.x)).toBeLessThan(0.2);
  await advance(page, 1.8);
  const b = (await state(page)).player.local;
  expect(Math.hypot(b[0]! - a[0]!, b[1]! - a[1]!)).toBeGreaterThan(1.1);
  expect(b[1]! - a[1]!).toBeGreaterThan(0.8);
  await page.screenshot({ path: 'screenshots/tests/touch_walk.jpg', type: 'jpeg', quality: 80 });
  await touch('touchEnd', []);
  await advance(page, 0.1);
  expect((await state(page)).input.move).toEqual({ x: 0, y: 0 });
  await advance(page, 1);
  const d = (await state(page)).player.local;
  await advance(page, 1);
  const e = (await state(page)).player.local;
  expect(Math.hypot(e[0]! - d[0]!, e[1]! - d[1]!)).toBeLessThan(0.05);
});

test('pushing the stick to the edge makes her run', async () => {
  const c = await centre('.stick');
  await touch('touchStart', [c]);
  await touch('touchMove', [{ x: c.x + c.r * 1.4, y: c.y }]);
  await advance(page, 0.1);
  const s = await state(page);
  expect(s.input.run).toBe(true);
  expect(s.input.move.x).toBeGreaterThan(0.9);
  await touch('touchEnd', []);
  await advance(page, 0.2);
});

test('one finger on the world turns the camera', async () => {
  await advance(page, 1);
  const h0 = (await state(page)).camera.heading;
  const x = 260;
  const y = 380;
  await touch('touchStart', [{ x, y }]);
  for (let i = 1; i <= 8; i++) await touch('touchMove', [{ x: x - i * 15, y }]);
  await touch('touchEnd', []);
  await advance(page, 0.6);
  const h1 = (await state(page)).camera.heading;
  const turn = Math.abs(Math.atan2(Math.sin(h1 - h0), Math.cos(h1 - h0)));
  expect(turn).toBeGreaterThan(0.15);
});

test('the jump button makes her jump', async () => {
  await olw(page, 'teleport', 0, -8, 0);
  await advance(page, 0.6);
  const z0 = (await state(page)).player.altitude;
  const jump = page.locator('.touch-buttons button', { hasText: 'salta' });
  await jump.tap();
  let top = z0;
  for (let i = 0; i < 12; i++) {
    await advance(page, 0.05);
    top = Math.max(top, (await state(page)).player.altitude);
  }
  expect(top - z0).toBeGreaterThan(0.2);
});

test('the top bar fits the phone screen and the travel menu opens inside it', async () => {
  const w = page.viewportSize()!.width;
  for (const b of await page.locator('.view-bar button').all()) {
    const r = await b.boundingBox();
    expect(r, await b.innerText()).not.toBeNull();
    expect(r!.x).toBeGreaterThanOrEqual(0);
    expect(r!.x + r!.width).toBeLessThanOrEqual(w);
  }
  await page.locator('.view-pill--fly', { hasText: 'Vola' }).tap();
  const m = await page.locator('.flight-menu').boundingBox();
  expect(m).not.toBeNull();
  expect(m!.x).toBeGreaterThanOrEqual(0);
  expect(m!.x + m!.width).toBeLessThanOrEqual(w);
  await page.screenshot({ path: 'screenshots/tests/touch_menu.jpg', type: 'jpeg', quality: 80 });
  await page.locator('.flight-menu__close').tap();
});

test('the tea page at the start scrolls with a finger', async ({ browser }) => {
  const p = await phone(browser);
  const s = await p.context().newCDPSession(p);
  await p.goto('/');
  // First the loading page (everything is downloaded), then the tea page, already complete and readable.
  await expect(p.locator('.te-carica')).toBeVisible();
  await expect(p.locator('.te-carica')).toHaveClass(/via/, { timeout: 150_000 });
  await expect(p.locator('.te-hero h1')).toHaveText(/Il tè\s*di Bimbi/);
  await p.waitForTimeout(900);
  await expect(p.locator('.te-titolo')).toHaveCSS('opacity', '1');
  await p.screenshot({ path: 'screenshots/tests/touch_te0.jpg', type: 'jpeg', quality: 80 });
  const bar = () => p.locator('.te-bar b').evaluate((el) => new DOMMatrix(getComputedStyle(el).transform).a);
  expect(await bar()).toBeLessThan(0.01);
  const swipe = async () => {
    await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 195, y: 700, id: 1 }] });
    for (let i = 1; i <= 10; i++)
      await s.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: 195, y: 700 - i * 50, id: 1 }] });
    await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  };
  await swipe();
  await expect.poll(bar, { timeout: 5_000 }).toBeGreaterThan(0.05);
  await p.waitForTimeout(1500);
  await p.screenshot({ path: 'screenshots/tests/touch_te.jpg', type: 'jpeg', quality: 80 });
  await p.context().close();
});
