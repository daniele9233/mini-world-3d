/** URL switches: ?auto=1 (skip the title) &time=0..2 &q=cinematic|high|balanced &hud=0 */
import { isQuality, type QualityName } from './quality';

export interface UrlParams {
  auto: boolean;
  time: number | null;
  quality: QualityName | null;
  hud: boolean;
}

export function urlParams(search = globalThis.location?.search ?? ''): UrlParams {
  const q = new URLSearchParams(search);
  const t = q.get('time');
  const named = { golden: 0, blue: 1, night: 2 }[t ?? ''];
  const n = t === null ? NaN : (named ?? Number(t));
  const quality = q.get('q');
  return {
    auto: q.get('auto') === '1',
    time: Number.isFinite(n) ? Math.min(2, Math.max(0, n)) : null,
    quality: isQuality(quality) ? quality : null,
    hud: q.get('hud') !== '0',
  };
}
