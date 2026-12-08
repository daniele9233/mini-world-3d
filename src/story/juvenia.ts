/**
 * Roma — Palestra Juvenia (Via Ischia di Castro, since 1970) spatial frame on plateau `riserva_2`.
 * Matches blender/scripts/olw/planet_layout.py (`riserva_2`: bearing = +150 deg, arc = 112 m, yaw = +60 deg, R = 90 m)
 * converted into Three.js Y-up coordinates: (bx, by, bz) -> (bx, bz, -by).
 */
import { Matrix3, Vector3 } from 'three';
import { R, projectOnTangent, upAt } from '../physics/planet';
import type { Seat } from './seats';

const JUV_AZ = (150 * Math.PI) / 180;
const JUV_S = 112;
const JUV_YAW = (60 * Math.PI) / 180;

function bendB(x: number, y: number, z: number): [number, number, number] {
  const d = Math.hypot(x, y);
  if (d < 1e-9) return [0, 0, R + z];
  const th = d / R;
  const k = (Math.sin(th) / d) * (R + z);
  return [x * k, y * k, Math.cos(th) * (R + z)];
}

const JUV_C = (() => {
  const [bx, by, bz] = bendB(JUV_S * Math.cos(JUV_AZ), JUV_S * Math.sin(JUV_AZ), 0);
  const L = Math.hypot(bx, by, bz);
  return [bx / L, by / L, bz / L] as const;
})();

const Q_ROWS = (() => {
  const [cx, cy, cz] = JUV_C;
  const d = Math.hypot(cx, cy);
  const th = Math.atan2(d, cz);
  const ax = -cy / d;
  const ay = cx / d;
  const co = Math.cos(th);
  const si = Math.sin(th);
  return [
    [co + ax * ax * (1 - co), ax * ay * (1 - co), ay * si],
    [ay * ax * (1 - co), co + ay * ay * (1 - co), -ax * si],
    [-ay * si, ax * si, co],
  ] as const;
})();

const Q_MAT = new Matrix3().set(
  Q_ROWS[0][0], Q_ROWS[0][1], Q_ROWS[0][2],
  Q_ROWS[1][0], Q_ROWS[1][1], Q_ROWS[1][2],
  Q_ROWS[2][0], Q_ROWS[2][1], Q_ROWS[2][2],
);
const COS_Y = Math.cos(JUV_YAW);
const SIN_Y = Math.sin(JUV_YAW);

/** Local Juvenia (jx east, jy north, z up in m) -> Three.js world Vector3 on the planet. */
export function juveniaToWorld(jx: number, jy: number, z = 0, out = new Vector3()): Vector3 {
  const lx = jx * COS_Y - jy * SIN_Y;
  const ly = jx * SIN_Y + jy * COS_Y;
  const [px, py, pz] = bendB(lx, ly, z);
  const bx = Q_ROWS[0][0] * px + Q_ROWS[0][1] * py + Q_ROWS[0][2] * pz;
  const by = Q_ROWS[1][0] * px + Q_ROWS[1][1] * py + Q_ROWS[1][2] * pz;
  const bz = Q_ROWS[2][0] * px + Q_ROWS[2][1] * py + Q_ROWS[2][2] * pz;
  return out.set(bx, bz, -by);
}

/** Local Juvenia (jx, jy) -> pole-chart [px, py] in arc metres for player.teleport(px, py, heading, z). */
export function juveniaToPole(jx: number, jy: number): [number, number] {
  const w = juveniaToWorld(jx, jy, 0);
  const L = w.length() || 1;
  const dx = w.x / L;
  const dy = -w.z / L;
  const dz = Math.max(-1, Math.min(1, w.y / L));
  const s = Math.acos(dz) * R;
  const h = Math.hypot(dx, dy);
  const k = h > 1e-9 ? s / h : 0;
  return [dx * k, dy * k];
}

/** Heading in pole chart from local Juvenia point `a` facing toward local Juvenia point `b`. */
export function juveniaHeading(a: [number, number], b: [number, number]): number {
  const pa = juveniaToPole(a[0], a[1]);
  const pb = juveniaToPole(b[0], b[1]);
  return Math.atan2(pb[0] - pa[0], pb[1] - pa[1]);
}

const _tmpB = new Vector3();

/** Three.js world position -> Juvenia local [jx, jy, z] if within Palestra Juvenia's neighbourhood, else null. */
export function worldToJuvenia(pos: Vector3): [number, number, number] | null {
  const L = pos.length();
  if (L < 1) return null;
  _tmpB.set(pos.x / L, -pos.z / L, pos.y / L);
  const e = Q_MAT.elements;
  const qx = e[0] * _tmpB.x + e[1] * _tmpB.y + e[2] * _tmpB.z;
  const qy = e[3] * _tmpB.x + e[4] * _tmpB.y + e[5] * _tmpB.z;
  const qz = Math.max(-1, Math.min(1, e[6] * _tmpB.x + e[7] * _tmpB.y + e[8] * _tmpB.z));
  const arc = Math.acos(qz) * R;
  if (arc > 44) return null;
  const h = Math.hypot(qx, qy);
  const k = h > 1e-9 ? arc / h : 0;
  const lx = qx * k;
  const ly = qy * k;
  const jx = lx * COS_Y + ly * SIN_Y;
  const jy = -lx * SIN_Y + ly * COS_Y;
  return [jx, jy, L - R];
}

/** True when Gioia is walking inside Palestra Juvenia (lobby, reception, bar, corridor, or Sala Pesi). */
export function isInsideJuvenia(pos: Vector3): boolean {
  const r = worldToJuvenia(pos);
  if (!r) return false;
  const [jx, jy] = r;
  return jx >= -24.4 && jx <= -3.4 && jy >= -14.5 && jy <= 14.0;
}

function makeJuveniaSeat(name: string, at: [number, number], lookAt: [number, number], z: number, h: number): Seat {
  const pos = juveniaToWorld(at[0], at[1], z);
  const tgt = juveniaToWorld(lookAt[0], lookAt[1], z);
  const fwd = tgt.sub(pos);
  projectOnTangent(fwd, upAt(pos));
  return { index: 0, name, h, pos, forward: fwd.normalize() };
}

/** Sittable café spots inside the Juvenia Bar lounge. */
export function buildJuveniaSeats(): Seat[] {
  return [
    makeJuveniaSeat('juvenia_bar_tavolo_1', [-17.1, 10.85], [-21.0, 9.75], 0.65, 0.46),
    makeJuveniaSeat('juvenia_bar_tavolo_2', [-13.8, 10.85], [-15.5, 13.2], 0.65, 0.46),
  ];
}
