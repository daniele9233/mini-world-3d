/** Small Rapier rig used by the controller tests: planet + props placed in a tangent frame. */
import RAPIER from '@dimforge/rapier3d-compat';
import { IcosahedronGeometry, Matrix4, Quaternion, Vector3 } from 'three';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { FIXED_DT } from '../../src/physics/config';
import { PlanetController, type MoveIntent } from '../../src/physics/controller';
import {
  R,
  localToWorld,
  projectOnTangent,
  tangentFrame,
  tangentQuaternion,
  transportHeading,
} from '../../src/physics/planet';

let ready = false;
export async function initRapier(): Promise<void> {
  if (!ready) await RAPIER.init();
  ready = true;
}

export function makeWorld(ground: 'ball' | 'mesh' | 'none' = 'ball'): RAPIER.World {
  const world = new RAPIER.World({ x: 0, y: 0, z: 0 });
  if (ground === 'ball') world.createCollider(RAPIER.ColliderDesc.ball(R));
  if (ground === 'mesh') {
    // Subdivided icosphere: about 4 m triangles, like an exported terrain.
    const g = mergeVertices(new IcosahedronGeometry(R, 40).deleteAttribute('uv').deleteAttribute('normal'), 1e-3);
    world.createCollider(
      RAPIER.ColliderDesc.trimesh(
        new Float32Array(g.getAttribute('position').array),
        new Uint32Array(g.getIndex()!.array),
      ),
    );
  }
  return world;
}

const BOX_INDEX = [
  0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5,
];

/** Axis aligned box in the tangent frame at local (x, y); `yaw` turns it about up. Centre height z. */
export function addBox(
  world: RAPIER.World,
  x: number,
  y: number,
  z: number,
  size: [number, number, number],
  yaw = 0,
  tilt = 0,
  kind: 'hull' | 'mesh' = 'hull',
): RAPIER.Collider {
  const p = localToWorld(x, y, z);
  const q = tangentQuaternion(p)
    .multiply(new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), yaw))
    .multiply(new Quaternion().setFromAxisAngle(new Vector3(1, 0, 0), tilt));
  const m = new Matrix4().compose(p, q, new Vector3(1, 1, 1));
  const pts: number[] = [];
  const v = new Vector3();
  for (let i = 0; i < 8; i++) {
    v.set(
      (i & 1 ? 0.5 : -0.5) * size[0],
      (i & 2 ? 0.5 : -0.5) * size[2],
      (i & 4 ? 0.5 : -0.5) * size[1],
    ).applyMatrix4(m);
    pts.push(v.x, v.y, v.z);
  }
  const f = new Float32Array(pts);
  const desc =
    kind === 'hull'
      ? RAPIER.ColliderDesc.convexHull(f)!
      : RAPIER.ColliderDesc.trimesh(f, new Uint32Array(BOX_INDEX));
  return world.createCollider(desc);
}

interface StepOptions {
  run?: boolean;
  jump?: boolean;
  right?: number;
}

export class Runner {
  readonly c: PlanetController;
  readonly heading = new Vector3();
  readonly intent: MoveIntent = { wish: new Vector3(), run: false, jump: false, backpedal: false };
  readonly lastUp = new Vector3();
  private readonly side = new Vector3();
  time = 0;

  constructor(
    readonly world: RAPIER.World,
    x = 0,
    y = 0,
    heading = 0,
    safety: number | null = null,
  ) {
    world.step();
    this.c = new PlanetController(RAPIER, world);
    this.c.safety = safety;
    const p = localToWorld(x, y, 0);
    const f = tangentFrame(p);
    this.heading.copy(f.north).multiplyScalar(Math.cos(heading)).addScaledVector(f.east, Math.sin(heading));
    this.c.teleport(p, this.heading);
    this.lastUp.copy(this.c.up);
  }

  /** One fixed step; `forward` -1..1 along the carried heading, which is parallel transported like the camera's. */
  step(forward: number, opts: StepOptions = {}): void {
    const c = this.c;
    this.intent.wish.copy(this.heading).multiplyScalar(forward);
    if (opts.right) this.intent.wish.addScaledVector(this.side.crossVectors(this.heading, c.up), opts.right);
    if (this.intent.wish.length() > 1) this.intent.wish.normalize();
    this.intent.run = !!opts.run;
    this.intent.jump = !!opts.jump;
    c.step(FIXED_DT, this.intent);
    transportHeading(this.heading, this.lastUp, c.up);
    this.lastUp.copy(c.up);
    projectOnTangent(this.heading, c.up).normalize();
    this.time += FIXED_DT;
  }

  run(seconds: number, forward: number, opts: StepOptions = {}, each?: () => void): void {
    const n = Math.round(seconds / FIXED_DT);
    for (let i = 0; i < n; i++) {
      this.step(forward, opts);
      each?.();
    }
  }

  get altitude(): number {
    return this.c.pos.length() - R;
  }
}

export { RAPIER };
