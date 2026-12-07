/**
 * Roma — Pizzeria La Mangiatoia (Via dei Due Ponti, dal 1967) spatial frame on plateau `riserva_1`.
 * Matches blender/scripts/olw/planet_layout.py (`riserva_1`: bearing = +95 deg, arc = 112 m, yaw = +5 deg, R = 90 m)
 * converted into Three.js Y-up coordinates: (bx, by, bz) -> (bx, bz, -by).
 */
import { Matrix3, Vector3 } from 'three';
import { R, projectOnTangent, upAt } from '../physics/planet';
import type { Seat } from './seats';

const ROMA_AZ = (95 * Math.PI) / 180;
const ROMA_S = 112;
const ROMA_YAW = (5 * Math.PI) / 180;

function bendB(x: number, y: number, z: number): [number, number, number] {
  const d = Math.hypot(x, y);
  if (d < 1e-9) return [0, 0, R + z];
  const th = d / R;
  const k = (Math.sin(th) / d) * (R + z);
  return [x * k, y * k, Math.cos(th) * (R + z)];
}

const ROMA_C = (() => {
  const [bx, by, bz] = bendB(ROMA_S * Math.cos(ROMA_AZ), ROMA_S * Math.sin(ROMA_AZ), 0);
  const L = Math.hypot(bx, by, bz);
  return [bx / L, by / L, bz / L] as const;
})();

const Q_ROWS = (() => {
  const [cx, cy, cz] = ROMA_C;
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
const COS_Y = Math.cos(ROMA_YAW);
const SIN_Y = Math.sin(ROMA_YAW);

/** Local Roma / La Mangiatoia (rx east, ry inward north, z up in m) -> Three.js world Vector3 on the planet. */
export function romaToWorld(rx: number, ry: number, z = 0, out = new Vector3()): Vector3 {
  const lx = rx * COS_Y - ry * SIN_Y;
  const ly = rx * SIN_Y + ry * COS_Y;
  const [px, py, pz] = bendB(lx, ly, z);
  const bx = Q_ROWS[0][0] * px + Q_ROWS[0][1] * py + Q_ROWS[0][2] * pz;
  const by = Q_ROWS[1][0] * px + Q_ROWS[1][1] * py + Q_ROWS[1][2] * pz;
  const bz = Q_ROWS[2][0] * px + Q_ROWS[2][1] * py + Q_ROWS[2][2] * pz;
  return out.set(bx, bz, -by);
}

/** Local Roma (rx, ry) -> pole-chart [px, py] in arc metres for player.teleport(px, py, heading, z). */
export function romaToPole(rx: number, ry: number): [number, number] {
  const w = romaToWorld(rx, ry, 0);
  const L = w.length() || 1;
  const dx = w.x / L;
  const dy = -w.z / L;
  const dz = Math.max(-1, Math.min(1, w.y / L));
  const s = Math.acos(dz) * R;
  const h = Math.hypot(dx, dy);
  const k = h > 1e-9 ? s / h : 0;
  return [dx * k, dy * k];
}

/** Heading in pole chart from local Roma point `a` facing toward local Roma point `b`. */
export function romaHeading(a: [number, number], b: [number, number]): number {
  const pa = romaToPole(a[0], a[1]);
  const pb = romaToPole(b[0], b[1]);
  return Math.atan2(pb[0] - pa[0], pb[1] - pa[1]);
}

const _tmpB = new Vector3();

/** Three.js world position -> Roma local [rx, ry, z] if within La Mangiatoia's neighbourhood, else null. */
export function worldToRoma(pos: Vector3): [number, number, number] | null {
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
  const rx = lx * COS_Y + ly * SIN_Y;
  const ry = -lx * SIN_Y + ly * COS_Y;
  return [rx, ry, L - R];
}

/** True when Gioia is walking inside La Mangiatoia's covered tunnel, indoor dining hall, or outdoor veranda. */
export function isInsideMangiatoia(pos: Vector3): boolean {
  const r = worldToRoma(pos);
  if (!r) return false;
  const [rx, ry] = r;
  // Entrance tunnel (-2.2..2.2, -10.2..-3.0), indoor dining hall (-4.8..16.0, -3.2..7.2), right-side veranda (2.4..16.0, -10.6..-2.8)
  if (ry >= -10.2 && ry < -3.0 && Math.abs(rx) <= 2.2) return true;
  if (ry >= -3.2 && ry <= 7.2 && rx >= -4.8 && rx <= 16.0) return true;
  if (ry >= -10.6 && ry <= -2.8 && rx >= 2.4 && rx <= 16.0) return true;
  return false;
}

function makeRomaSeat(name: string, at: [number, number], lookAt: [number, number], z: number, h: number): Seat {
  const pos = romaToWorld(at[0], at[1], z);
  const tgt = romaToWorld(lookAt[0], lookAt[1], z);
  const fwd = tgt.sub(pos);
  projectOnTangent(fwd, upAt(pos));
  return { index: 0, name, h, pos, forward: fwd.normalize() };
}

/** Seating spots inside La Mangiatoia's big dining hall (Sala Grande) and right-side outdoor golden veranda. */
export function buildRomaSeats(): Seat[] {
  return [
    makeRomaSeat('roma_sala_forno', [4.5, 2.47], [5.0, 3.2], 0.08, 0.45),
    makeRomaSeat('roma_sala_grande', [9.3, 3.07], [9.6, 3.8], 0.08, 0.45),
    makeRomaSeat('roma_veranda_ovest', [4.92, -5.94], [5.2, -5.2], 0.08, 0.46),
    makeRomaSeat('roma_veranda_est', [12.32, -5.94], [12.6, -5.2], 0.08, 0.46),
  ];
}
