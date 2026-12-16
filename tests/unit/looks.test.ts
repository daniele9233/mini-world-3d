/**
 * One Gioia per place (Daniele, 15/12): the approved v2 everywhere, the yellow-top Nuova 4 in Corralejo and on the dunes
 * (the box of zoneNameAt), with a margin so that she does not change back and forth on the edge.
 */
import { describe, expect, it } from 'vitest';
import { lookAt } from '../../src/characters/looks';
import { CORR_BOX, corrToWorld } from '../../src/story/corralejo';

describe('which Gioia where', () => {
  it('wears the yellow top in Corralejo (Piazza ALE-HOP)', () => {
    expect(lookAt(corrToWorld(-2.4, 15.8, 0), 'v2')).toBe('corralejo');
  });
  it('keeps the outfit she has within 4 m outside the edge', () => {
    expect(lookAt(corrToWorld(0, CORR_BOX.y1 + 2, 0), 'corralejo')).toBe('corralejo');
    expect(lookAt(corrToWorld(0, CORR_BOX.y1 + 2, 0), 'v2')).toBe('v2');
    expect(lookAt(corrToWorld(CORR_BOX.x0 - 3.5, 0, 0), 'corralejo')).toBe('corralejo');
  });
});
