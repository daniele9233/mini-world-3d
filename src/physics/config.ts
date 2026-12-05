/** Physics and movement tuning. Metres, seconds, m/s. */

/** Fixed simulation step. Rendering interpolates between steps, so the frame rate never changes the physics. */
export const FIXED_DT = 1 / 120;
/** A frame longer than this drops time instead of spiralling. */
export const MAX_FRAME_DT = 0.1;

/** Constant radial gravity towards the planet centre (stronger than Earth: a 0.9 m jump that does not float). */
export const GRAVITY = 14;

export const BODY = {
  /** Capsule radius. */
  radius: 0.26,
  /** Total height of the character. */
  height: 1.68,
  /** Highest step, curb or stair riser climbed without jumping. */
  step: 0.22,
  /** The capsule floats this much above the feet: anything lower is handled by the ground probe, never by a wall hit. */
  hover: 0.25,
  /** Ground further below than this is a fall, not a step down. */
  snap: 0.3,
  /** Distance kept from walls. */
  skin: 0.015,
  /** Steepest walkable slope. */
  maxSlope: (50 * Math.PI) / 180,
  /** Radius of the ground probe: it rolls over curbs like a wheel, which turns steps into smooth ramps. */
  probe: 0.2,
} as const;

export const MOVE = {
  walk: 1.68,
  run: 4.4,
  backpedal: 1.1,
  /** Response (1/s) and limits (m/s^2) of the velocity on the ground. */
  response: 13,
  accel: 12,
  accelRun: 14,
  decel: 10.5,
  /** Response in the air. */
  airResponse: 1.6,
  /** Jump apex 0.9 m: v = sqrt(2 g h). */
  jump: Math.sqrt(2 * GRAVITY * 0.9),
  fallGravity: 1.18,
  maxFall: 24,
  coyote: 0.1,
  jumpBuffer: 0.14,
  /** Body turn: response (1/s) and top rate (rad/s). */
  turn: 15,
  turnMax: 12.5,
} as const;
