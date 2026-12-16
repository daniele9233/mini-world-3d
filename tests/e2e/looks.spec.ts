import { expect, test, type Page } from '@playwright/test';
import { advance, boot, manual, olw, state, watch } from './helpers';

/**
 * One Gioia per place (Daniele, 15/12): the v2 everywhere, the Nuova 4 (yellow top) in Corralejo and on the dunes.
 * Flying, she changes while hidden in the plane; arriving in sight (walking, teleports), with a short dotted dissolve.
 * The Nuova 4 is public/models/gioia_corralejo.glb.
 */
test.describe.configure({ mode: 'serial' });

type Character = { source: string; look: string; swapping: boolean; loaded: string[] };
let page: Page;
let seen: ReturnType<typeof watch>;

const character = async () => (await state(page)).character as unknown as Character;

async function fly(id: string) {
  await olw(page, 'flyTo', id);
  await page.waitForFunction(() => (window as unknown as { __olw: { getState(): { flying: boolean } } }).__olw.getState().flying, null, { timeout: 10_000 }).catch(() => undefined);
  await olw(page, 'skip');
  await page.waitForFunction(
    () => {
      const s = (window as unknown as { __olw: { getState(): { phase: string; flying: boolean; player: { locked: boolean } } } }).__olw.getState();
      return s.phase === 'play' && !s.flying && !s.player.locked;
    },
    null,
    { timeout: 60_000, polling: 200 },
  );
}

test.beforeAll(async ({ browser }) => {
  page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  seen = watch(page);
  await boot(page);
});

test.afterAll(async () => {
  expect(seen.errors, seen.errors.join('\n')).toEqual([]);
  await page.close();
});

test('the v2 in the piazza, the Nuova 4 after flying to Corralejo, the v2 again after flying back', async () => {
  expect((await character()).look).toBe('v2');
  expect((await character()).source).toBe('/models/gioia.glb');
  // The Nuova 4 loads in the background after the loading screen.
  await expect.poll(async () => (await character()).loaded, { timeout: 60_000 }).toContain('corralejo');

  await fly('carmen');
  await expect.poll(async () => (await character()).look, { timeout: 30_000 }).toBe('corralejo');
  const c = await character();
  expect(c.source).toBe('/models/gioia_corralejo.glb');
  expect(c.swapping).toBe(false);

  await fly('piazza');
  // The outfit follows on the frame after she lands.
  await expect.poll(async () => (await character()).look, { timeout: 5_000 }).toBe('v2');
  expect((await character()).source).toBe('/models/gioia.glb');
});

test('the white tank top in Campo di Mare after flying home, the v2 again after flying back', async () => {
  await expect.poll(async () => (await character()).loaded, { timeout: 60_000 }).toContain('campodimare');
  await fly('campo_di_mare');
  await expect.poll(async () => (await character()).look, { timeout: 30_000 }).toBe('campodimare');
  expect((await character()).source).toBe('/models/gioia_campodimare.glb');
  await fly('piazza');
  await expect.poll(async () => (await character()).look, { timeout: 5_000 }).toBe('v2');
});

test('a teleport changes her at once (the camera cuts); a step across the edge in sight dissolves in half a second', async () => {
  // On the white road that comes into the dunes from the south (Corralejo local x 0); the edge of Corralejo is at y -72.
  const go = async (cy: number) => {
    const [x, y, h] = await page.evaluate(async (y) => {
      // Vite serves the source: the browser imports the same pure functions the game uses.
      const url = '/src/story/corralejo.ts';
      const C = (await import(/* @vite-ignore */ url)) as typeof import('../../src/story/corralejo');
      return [...C.corrToPole(0, y), C.corrHeading([0, y], [0, y + 20])];
    }, cy);
    await olw(page, 'teleport', x, y, h, 0.5);
    await advance(page, 0.1);
    return character();
  };
  await manual(page, true);
  expect((await go(-60)).look).toBe('corralejo'); // a teleport into the dunes: at once
  expect((await character()).swapping).toBe(false);
  expect((await go(-77.5)).look).toBe('v2'); // out beyond the 4 m margin
  expect((await go(-74)).look).toBe('v2'); // outside the box: still the v2
  const step = await go(-71.6); // 2.4 m in sight, across the edge
  expect(step.look).toBe('corralejo');
  expect(step.swapping).toBe(true);
  await advance(page, 0.3);
  expect((await character()).swapping).toBe(true);
  await advance(page, 0.15);
  expect((await character()).swapping).toBe(false);
  expect((await go(-74)).look).toBe('corralejo'); // within the margin she keeps it
  await manual(page, false);
});
