/** Loading progress of the parts of the game, combined into one number for the loading screen. */
import { useGame } from '../store/game';

const parts: Record<string, { weight: number; progress: number; done: boolean }> = {
  world: { weight: 0.72, progress: 0, done: false },
  gioia: { weight: 0.18, progress: 0, done: false },
  physics: { weight: 0.06, progress: 0, done: false },
  story: { weight: 0.04, progress: 0, done: false },
};

let last = -1;
function publish(): void {
  let p = 0;
  for (const k in parts) p += parts[k]!.weight * (parts[k]!.done ? 1 : parts[k]!.progress);
  // The screen does not need more than 1% resolution.
  const r = Math.round(p * 100) / 100;
  if (r !== last) {
    last = r;
    useGame.setState({ loadProgress: r });
  }
}

export function setProgress(part: keyof typeof parts | string, f: number): void {
  const p = parts[part];
  if (!p) return;
  p.progress = Math.min(1, Math.max(p.progress, f));
  publish();
}

export function setDone(part: string): void {
  const p = parts[part];
  if (!p) return;
  p.done = true;
  p.progress = 1;
  publish();
}

export function allDone(): boolean {
  return Object.values(parts).every((p) => p.done);
}

export function pending(): string[] {
  return Object.entries(parts)
    .filter(([, p]) => !p.done)
    .map(([k]) => k);
}
