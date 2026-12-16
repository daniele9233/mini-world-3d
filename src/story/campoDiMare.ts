/**
 * Campo di Mare (Marina di Cerveteri), the neighbourhood of Daniele and Gioia: spatial frame of the area.
 * Matches blender/scripts/olw/planet_layout.py (`CDM`: bearing = +95 deg, arc = 210 m, yaw = +5 deg, R = 90 m)
 * converted into Three.js Y-up coordinates: (bx, by, bz) -> (bx, bz, -by). Local x east, y towards the sea.
 */
import { Matrix3, Vector3 } from 'three';
import { R } from '../physics/planet';

const CDM_AZ = (95 * Math.PI) / 180;
const CDM_S = 210;
const CDM_YAW = (5 * Math.PI) / 180;

/** Their front door on Via delle Gerbere and the top of the seafront promenade (local metres, as roma_campo_di_mare.py). */
export const CDM_HOME_DOOR: [number, number] = [-18.16, -34.0];
export const CDM_Z_SW = 0.14;

function bendB(x: number, y: number, z: number): [number, number, number] {
  const d = Math.hypot(x, y);
  if (d < 1e-9) return [0, 0, R + z];
  const th = d / R;
  const k = (Math.sin(th) / d) * (R + z);
  return [x * k, y * k, Math.cos(th) * (R + z)];
}

const CDM_C = (() => {
  const [bx, by, bz] = bendB(CDM_S * Math.cos(CDM_AZ), CDM_S * Math.sin(CDM_AZ), 0);
  const L = Math.hypot(bx, by, bz);
  return [bx / L, by / L, bz / L] as const;
})();

const Q_ROWS = (() => {
  const [cx, cy, cz] = CDM_C;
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
const COS_Y = Math.cos(CDM_YAW);
const SIN_Y = Math.sin(CDM_YAW);

/** Local Campo di Mare (px east, py north, z up in m) -> Three.js world Vector3 on the planet. */
export function cdmToWorld(px: number, py: number, z = 0, out = new Vector3()): Vector3 {
  const lx = px * COS_Y - py * SIN_Y;
  const ly = px * SIN_Y + py * COS_Y;
  const [bx0, by0, bz0] = bendB(lx, ly, z);
  const bx = Q_ROWS[0][0] * bx0 + Q_ROWS[0][1] * by0 + Q_ROWS[0][2] * bz0;
  const by = Q_ROWS[1][0] * bx0 + Q_ROWS[1][1] * by0 + Q_ROWS[1][2] * bz0;
  const bz = Q_ROWS[2][0] * bx0 + Q_ROWS[2][1] * by0 + Q_ROWS[2][2] * bz0;
  return out.set(bx, bz, -by);
}

/** Local Campo di Mare (px, py) -> pole-chart [cx, cy] in arc metres for player.teleport(). */
export function cdmToPole(px: number, py: number): [number, number] {
  const w = cdmToWorld(px, py, 0);
  const L = w.length() || 1;
  const dx = w.x / L;
  const dy = -w.z / L;
  const dz = Math.max(-1, Math.min(1, w.y / L));
  const s = Math.acos(dz) * R;
  const h = Math.hypot(dx, dy);
  const k = h > 1e-9 ? s / h : 0;
  return [dx * k, dy * k];
}

/** Heading in pole chart from local Campo di Mare point `a` facing toward point `b`. */
export function cdmHeading(a: [number, number], b: [number, number]): number {
  const pa = cdmToPole(a[0], a[1]);
  const pb = cdmToPole(b[0], b[1]);
  return Math.atan2(pb[0] - pa[0], pb[1] - pa[1]);
}

const _tmpB = new Vector3();

/** Arc metres from the area origin within which a position belongs to Campo di Mare (Corralejo starts at 93.9 m). */
export const CDM_NEAR = 92;

/** Three.js world position -> Campo di Mare local [px, py, z, arc from the origin], at any distance (null only at the centre). */
export function cdmLocal(pos: Vector3): [number, number, number, number] | null {
  const L = pos.length();
  if (L < 1) return null;
  _tmpB.set(pos.x / L, -pos.z / L, pos.y / L);
  const e = Q_MAT.elements;
  const qx = e[0] * _tmpB.x + e[1] * _tmpB.y + e[2] * _tmpB.z;
  const qy = e[3] * _tmpB.x + e[4] * _tmpB.y + e[5] * _tmpB.z;
  const qz = Math.max(-1, Math.min(1, e[6] * _tmpB.x + e[7] * _tmpB.y + e[8] * _tmpB.z));
  const arc = Math.acos(qz) * R;
  const h = Math.hypot(qx, qy);
  const k = h > 1e-9 ? arc / h : 0;
  const lx = qx * k;
  const ly = qy * k;
  return [lx * COS_Y + ly * SIN_Y, -lx * SIN_Y + ly * COS_Y, L - R, arc];
}

/** Three.js world position -> Campo di Mare local [px, py, z] if within the neighbourhood, else null. */
export function worldToCampoDiMare(pos: Vector3): [number, number, number] | null {
  const c = cdmLocal(pos);
  return c && c[3] <= CDM_NEAR ? [c[0], c[1], c[2]] : null;
}
