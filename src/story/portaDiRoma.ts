/**
 * Roma — Galleria Commerciale Porta di Roma spatial frame on plateau `riserva_3`.
 * Matches blender/scripts/olw/planet_layout.py (`riserva_3`: bearing = +200 deg, arc = 112 m, yaw = +110 deg, R = 90 m)
 * converted into Three.js Y-up coordinates: (bx, by, bz) -> (bx, bz, -by).
 */
import { Matrix3, Vector3 } from 'three';
import { R, projectOnTangent, upAt } from '../physics/planet';
import type { Seat } from './seats';

const PDR_AZ = (200 * Math.PI) / 180;
const PDR_S = 112;
const PDR_YAW = (110 * Math.PI) / 180;

export const PDR_Z_M1 = 0.14;
export const PDR_Z_0 = 3.14;
export const PDR_Z_P1 = 7.24;

function bendB(x: number, y: number, z: number): [number, number, number] {
  const d = Math.hypot(x, y);
  if (d < 1e-9) return [0, 0, R + z];
  const th = d / R;
  const k = (Math.sin(th) / d) * (R + z);
  return [x * k, y * k, Math.cos(th) * (R + z)];
}

const PDR_C = (() => {
  const [bx, by, bz] = bendB(PDR_S * Math.cos(PDR_AZ), PDR_S * Math.sin(PDR_AZ), 0);
  const L = Math.hypot(bx, by, bz);
  return [bx / L, by / L, bz / L] as const;
})();

const Q_ROWS = (() => {
  const [cx, cy, cz] = PDR_C;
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
const COS_Y = Math.cos(PDR_YAW);
const SIN_Y = Math.sin(PDR_YAW);

/** Local Porta di Roma (px east, py north, z up in m) -> Three.js world Vector3 on the planet. */
export function pdrToWorld(px: number, py: number, z = 0, out = new Vector3()): Vector3 {
  const lx = px * COS_Y - py * SIN_Y;
  const ly = px * SIN_Y + py * COS_Y;
  const [bx0, by0, bz0] = bendB(lx, ly, z);
  const bx = Q_ROWS[0][0] * bx0 + Q_ROWS[0][1] * by0 + Q_ROWS[0][2] * bz0;
  const by = Q_ROWS[1][0] * bx0 + Q_ROWS[1][1] * by0 + Q_ROWS[1][2] * bz0;
  const bz = Q_ROWS[2][0] * bx0 + Q_ROWS[2][1] * by0 + Q_ROWS[2][2] * bz0;
  return out.set(bx, bz, -by);
}

/** Local Porta di Roma (px, py) -> pole-chart [cx, cy] in arc metres for player.teleport(). */
export function pdrToPole(px: number, py: number): [number, number] {
  const w = pdrToWorld(px, py, 0);
  const L = w.length() || 1;
  const dx = w.x / L;
  const dy = -w.z / L;
  const dz = Math.max(-1, Math.min(1, w.y / L));
  const s = Math.acos(dz) * R;
  const h = Math.hypot(dx, dy);
  const k = h > 1e-9 ? s / h : 0;
  return [dx * k, dy * k];
}

/** Heading in pole chart from local Porta di Roma point `a` facing toward point `b`. */
export function pdrHeading(a: [number, number], b: [number, number]): number {
  const pa = pdrToPole(a[0], a[1]);
  const pb = pdrToPole(b[0], b[1]);
  return Math.atan2(pb[0] - pa[0], pb[1] - pa[1]);
}

const _tmpB = new Vector3();

/** Three.js world position -> Porta di Roma local [px, py, z] if within neighbourhood, else null. */
export function worldToPortaDiRoma(pos: Vector3): [number, number, number] | null {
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
  const px = lx * COS_Y + ly * SIN_Y;
  const py = -lx * SIN_Y + ly * COS_Y;
  return [px, py, L - R];
}

function makePdrSeat(name: string, at: [number, number], lookAt: [number, number], z: number, h: number): Seat {
  const pos = pdrToWorld(at[0], at[1], z);
  const tgt = pdrToWorld(lookAt[0], lookAt[1], z);
  const fwd = tgt.sub(pos);
  projectOnTangent(fwd, upAt(pos));
  return { index: 0, name, h, pos, forward: fwd.normalize() };
}

/** Sittable slatted benches across all three terraced plazas of Galleria Commerciale Porta di Roma. */
export function buildPortaDiRomaSeats(): Seat[] {
  return [
    makePdrSeat('pdr_p1_bufala_1', [20.95, 1.5], [16.5, 1.5], PDR_Z_P1, 0.45),
    makePdrSeat('pdr_p1_bufala_2', [20.95, 4.2], [16.5, 4.2], PDR_Z_P1, 0.45),
    makePdrSeat('pdr_p1_bufala_3', [20.95, 6.9], [16.5, 6.9], PDR_Z_P1, 0.45),
    makePdrSeat('pdr_p0_leroy_1', [-4.6, -13.9], [-4.6, -6.0], PDR_Z_0, 0.45),
    makePdrSeat('pdr_p0_leroy_2', [-7.2, -13.9], [-7.2, -6.0], PDR_Z_0, 0.45),
    makePdrSeat('pdr_p0_sud', [2.25, 11.4], [6.1, 11.4], PDR_Z_0, 0.45),
    makePdrSeat('pdr_m1_ikea', [-14.8, 5.8], [-19.0, 5.8], PDR_Z_M1, 0.45),
  ];
}
