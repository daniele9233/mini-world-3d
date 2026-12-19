import type { ConsoleMessage, Page } from '@playwright/test';

export interface OlwState {
  phase: string;
  cameraMode: string;
  activeCamera: string;
  flying: boolean;
  timeOfDay: number;
  timeNow: number;
  quality: string;
  dpr: number;
  muted: boolean;
  progress: { seen: string[]; unlocked: string[] };
  memory: string | null;
  cardOpen: boolean;
  prompt: string | null;
  letterbox: number;
  player: { local: number[]; world: number[]; heading: number; speed: number; grounded: boolean; surface: string; altitude: number; locked: boolean };
  camera: { local: number[]; fov: number; distance: number; clearance: number; heading: number };
  character: { source: string; clips: string[]; playing: string | null; sitting: string } | null;
  memories: { id: string; placed: boolean; available: boolean }[];
  colliders: string;
  input: { move: { x: number; y: number }; run: boolean };
}

/** Console errors and failed requests, collected for the whole page life. */
export function watch(page: Page): { errors: string[]; external: string[] } {
  const out = { errors: [] as string[], external: [] as string[] };
  page.on('console', (m: ConsoleMessage) => {
    if (m.type() === 'error') out.errors.push(m.text());
  });
  page.on('pageerror', (e) => out.errors.push(`pageerror: ${e.message}`));
  page.on('request', (r) => {
    const u = new URL(r.url());
    if (!['127.0.0.1', 'localhost'].includes(u.hostname) && !['data:', 'blob:'].includes(u.protocol)) out.external.push(r.url());
  });
  return out;
}

/** Opens the game and waits for the whole world: the far towns arrive after `ready`, and their memory must not look like a leak. */
export async function boot(page: Page, query = 'auto=1&hud=0'): Promise<void> {
  await page.goto(`/?${query}`);
  await page.waitForFunction(() => (window as unknown as { __olw?: { complete: boolean } }).__olw?.complete === true, null, {
    timeout: 180_000,
    polling: 250,
  });
}

export const state = (page: Page): Promise<OlwState> =>
  page.evaluate(() => (window as unknown as { __olw: { getState(): OlwState } }).__olw.getState());

export const olw = <T>(page: Page, fn: string, ...args: unknown[]): Promise<T> =>
  page.evaluate(([fn, args]) => {
    const o = (window as unknown as { __olw: Record<string, (...a: unknown[]) => unknown> }).__olw;
    return o[fn as string]!(...(args as unknown[])) as T;
  }, [fn, args] as const);

/** Game time, deterministic: real-time updates off, the game advanced by hand. */
export async function manual(page: Page, on: boolean): Promise<void> {
  await olw(page, 'setRealtime', !on);
}

export async function advance(page: Page, seconds: number, dt = 1 / 60): Promise<void> {
  await olw(page, 'advance', seconds, dt);
}

export const dist2 = (a: number[], b: number[]) => Math.hypot(a[0]! - b[0]!, a[1]! - b[1]!);
