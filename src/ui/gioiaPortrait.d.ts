export interface GioiaPortraitController {
  setOverrideTarget(nx: number, ny: number): void;
  clearOverrideTarget(): void;
  triggerSmile(durationMs?: number): void;
  pause(): void;
  resume(): void;
  resize(): void;
  destroy(): void;
}

export interface GioiaPortraitOptions {
  posesUrl: string;
  trackElement?: Window | HTMLElement;
  clickElement?: HTMLElement | null;
  onPoseChange?: ((pose: string) => void) | null;
  onSmile?: ((count: number) => void) | null;
  onReady?: (() => void) | null;
  idlePose?: string;
}

export function mountGioiaPortrait(
  avatarEl: HTMLElement,
  options?: GioiaPortraitOptions,
): GioiaPortraitController;
