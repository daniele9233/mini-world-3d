/**
 * Footprints of the piazza blockout (local metres, x east, y north), in clockwise order: the building is on the left
 * of each segment. Used for the fallback colliders until `public/world/colliders.glb` exists, and by the placeholder
 * world. The final world must not import this file.
 */
export interface Front {
  a: readonly [number, number];
  b: readonly [number, number];
  height: number;
}

export const BUILDING_DEPTH = 9;

export const FRONTS: readonly Front[] = [
  { a: [-12.5, -9], b: [-13.5, 1], height: 9.5 },
  { a: [-13.6, 3.6], b: [-11, 10.5], height: 11 },
  { a: [-11, 10.5], b: [-4.6, 12.6], height: 8.5 },
  { a: [-0.6, 13], b: [6.2, 12.2], height: 10 },
  { a: [6.2, 12.2], b: [11.6, 8.8], height: 8 },
  { a: [11.6, 8.8], b: [13.4, 2.4], height: 11.5 },
  { a: [13.6, 0.2], b: [12.4, -8.4], height: 9 },
  { a: [12.4, -8.4], b: [6.4, -12.4], height: 10.5 },
  { a: [1.4, -13.2], b: [-5.4, -12.9], height: 7.5 },
  { a: [-5.4, -12.9], b: [-12.5, -9], height: 9 },
];

export const FOUNTAIN = { x: 0, y: 0.5, radius: 2.9, rim: 0.48, water: 2.5 } as const;
export const CAFE = { x: 12.4, y: -4 } as const;
export const SPAWN = { x: 3.4, y: -11.5, heading: -0.283 } as const;

/** Corners of a building in local metres, counter-clockwise from above: a, b, b + depth, a + depth. */
export function footprint(f: Front, depth = BUILDING_DEPTH): [number, number][] {
  const dx = f.b[0] - f.a[0];
  const dy = f.b[1] - f.a[1];
  const l = Math.hypot(dx, dy);
  const nx = (-dy / l) * depth;
  const ny = (dx / l) * depth;
  return [
    [f.a[0], f.a[1]],
    [f.b[0], f.b[1]],
    [f.b[0] + nx, f.b[1] + ny],
    [f.a[0] + nx, f.a[1] + ny],
  ];
}
