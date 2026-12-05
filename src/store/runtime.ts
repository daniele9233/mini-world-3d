/**
 * Values that change every frame. Plain mutable objects, never React state. Systems write, anybody reads.
 */
import { Quaternion, Vector3 } from 'three';
import type { Surface } from '../physics/surfaces';

export const runtime = {
  /** Seconds of game time (stops while paused). */
  time: 0,
  /** Last frame's game delta. */
  dt: 0,
  /** Continuous time of day: 0 golden, 1 blue, 2 night; cross-fades towards the store's target. */
  timeOfDay: 0,
  /** Real time stepping on/off (tests drive the game by hand). */
  realtime: true,
  /** Height of each cinema bar, fraction of the screen (drawn by the post chain). */
  letterbox: 0,

  player: {
    /** Feet, interpolated for rendering. */
    pos: new Vector3(0, 90, 0),
    up: new Vector3(0, 1, 0),
    /** Where the body faces (unit tangent). */
    facing: new Vector3(0, 0, -1),
    quat: new Quaternion(),
    /** Ground velocity, world. */
    vel: new Vector3(),
    speed: 0,
    vUp: 0,
    turnRate: 0,
    grounded: true,
    airTime: 0,
    surface: 'stone' as Surface,
    groundNormal: new Vector3(0, 1, 0),
    /** Where the head looks at, or null for the default (camera direction). */
    lookAt: null as Vector3 | null,
  },

  camera: {
    /** Horizontal view direction at the player (unit tangent), parallel transported. Movement is relative to it. */
    heading: new Vector3(0, 0, -1),
    /** Metres between camera and head: the character fades when it gets too small. */
    distance: 3.4,
    /** 0 = the planet fills the view from space, 1 = on the ground. */
    ground: 0,
  },
};

export type Runtime = typeof runtime;
