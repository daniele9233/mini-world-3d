/**
 * Changing outfit while she walks: the new Gioia takes the step where the old one is, so the swap does not restart the
 * walk cycle or snap from idle to walking.
 */
import { AnimationClip, Bone, Group, VectorKeyframeTrack } from 'three';
import { describe, expect, it } from 'vitest';
import { Animator, type Motion } from '../../src/characters/animator';
import type { ClipInfo, ClipName } from '../../src/characters/clips';

function rig(): { root: Group; clips: Partial<Record<ClipName, ClipInfo>> } {
  const root = new Group();
  const hips = new Bone();
  hips.name = 'Hips';
  root.add(hips);
  const info = (name: ClipName, duration: number, speed: number): ClipInfo => ({
    name,
    duration,
    loop: true,
    speed,
    left: 0,
    right: 0.5,
    clip: new AnimationClip(name, duration, [new VectorKeyframeTrack('Hips.position', [0, duration], [0, 0, 0, 0, 1, 0])]),
  });
  return { root, clips: { Idle: info('Idle', 3, 0), Walk: info('Walk', 1.1, 1.45), Run: info('Run', 0.7, 4.2) } };
}

const walking: Motion = { speed: 1.6, backpedal: false, grounded: true, airTime: 0, jumped: false, landed: 0, turnRate: 0 };
const weight = (a: Animator, n: ClipName) => a.mixer.existingAction(a.clips[n]!.clip)!.getEffectiveWeight();

describe('Animator.copyFrom', () => {
  it('continues the step of the animator it replaces', () => {
    const a = rig();
    const old = new Animator(a.root, a.clips);
    for (let i = 0; i < 50; i++) old.update(1 / 60, walking);
    const b = rig();
    const next = new Animator(b.root, b.clips);
    next.copyFrom(old);
    old.update(1 / 60, walking);
    next.update(1 / 60, walking);
    expect(next.phase).toBeCloseTo(old.phase, 9);
    expect(weight(next, 'Walk')).toBeCloseTo(weight(old, 'Walk'), 9);
    expect(weight(next, 'Idle')).toBeCloseTo(weight(old, 'Idle'), 9);
  });
});
