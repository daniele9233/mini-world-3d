/**
 * Corralejo spatial frame, zone arrival labels, coastal audio weights, seating spots, and quick-travel places.
 * Matches blender/scripts/olw/planet_layout.py (CORR_AZ = -75 deg, CORR_S = 140 m, yaw = -165 deg, R = 90 m)
 * converted into Three.js Y-up coordinates: (bx, by, bz) -> (bx, bz, -by).
 */
import { Matrix3, Vector3 } from 'three';
import { R, projectOnTangent, upAt } from '../physics/planet';
import { romaHeading, romaToPole, worldToRoma } from './roma';
import { juveniaHeading, juveniaToPole, worldToJuvenia } from './juvenia';
import { PDR_Z_0, pdrHeading, pdrToPole, worldToPortaDiRoma } from './portaDiRoma';
import { CDM_HOME_DOOR, CDM_Z_SW, cdmHeading, cdmToPole, worldToCampoDiMare } from './campoDiMare';
import type { Seat } from './seats';

const CORR_AZ = (-75 * Math.PI) / 180;
const CORR_S = 140;
const CORR_YAW = (-165 * Math.PI) / 180;

// Blender-frame helpers matching planet_layout.Frame
function bendB(x: number, y: number, z: number): [number, number, number] {
  const d = Math.hypot(x, y);
  if (d < 1e-9) return [0, 0, R + z];
  const th = d / R;
  const k = (Math.sin(th) / d) * (R + z);
  return [x * k, y * k, Math.cos(th) * (R + z)];
}

const CORR_C = (() => {
  const [bx, by, bz] = bendB(CORR_S * Math.cos(CORR_AZ), CORR_S * Math.sin(CORR_AZ), 0);
  const L = Math.hypot(bx, by, bz);
  return [bx / L, by / L, bz / L] as const;
})();

const Q_ROWS = (() => {
  const [cx, cy, cz] = CORR_C;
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
const COS_Y = Math.cos(CORR_YAW);
const SIN_Y = Math.sin(CORR_YAW);

/** Local Corralejo (cx east, cy north, z up in m) -> Three.js world Vector3 on the planet sphere. */
export function corrToWorld(cx: number, cy: number, z = 0, out = new Vector3()): Vector3 {
  const rx = cx * COS_Y - cy * SIN_Y;
  const ry = cx * SIN_Y + cy * COS_Y;
  const [px, py, pz] = bendB(rx, ry, z);
  const bx = Q_ROWS[0][0] * px + Q_ROWS[0][1] * py + Q_ROWS[0][2] * pz;
  const by = Q_ROWS[1][0] * px + Q_ROWS[1][1] * py + Q_ROWS[1][2] * pz;
  const bz = Q_ROWS[2][0] * px + Q_ROWS[2][1] * py + Q_ROWS[2][2] * pz;
  return out.set(bx, bz, -by);
}

/** Local Corralejo (cx, cy) -> pole-chart [px, py] in arc metres for player.teleport(px, py, heading, z). */
export function corrToPole(cx: number, cy: number): [number, number] {
  const w = corrToWorld(cx, cy, 0);
  // Three.js (wx, wy, wz) -> Blender unit direction (wx, -wz, wy) / |w|
  const L = w.length() || 1;
  const dx = w.x / L;
  const dy = -w.z / L;
  const dz = Math.max(-1, Math.min(1, w.y / L));
  const s = Math.acos(dz) * R;
  const h = Math.hypot(dx, dy);
  const k = h > 1e-9 ? s / h : 0;
  return [dx * k, dy * k];
}

/** Heading in pole chart from local Corralejo point `a` facing toward local Corralejo point `b`. */
export function corrHeading(a: [number, number], b: [number, number]): number {
  const pa = corrToPole(a[0], a[1]);
  const pb = corrToPole(b[0], b[1]);
  return Math.atan2(pb[0] - pa[0], pb[1] - pa[1]);
}

const _tmpB = new Vector3();

/** Three.js world position -> Corralejo local [cx, cy, z] if within Corralejo's hemisphere, else null. */
export function worldToCorr(pos: Vector3): [number, number, number] | null {
  const L = pos.length();
  if (L < 1) return null;
  // Three.js (x, y, z) -> Blender unit dir (x, -z, y) / L
  _tmpB.set(pos.x / L, -pos.z / L, pos.y / L);
  // inverse of Q is Q^T
  const e = Q_MAT.elements; // column-major
  const qx = e[0] * _tmpB.x + e[1] * _tmpB.y + e[2] * _tmpB.z;
  const qy = e[3] * _tmpB.x + e[4] * _tmpB.y + e[5] * _tmpB.z;
  const qz = Math.max(-1, Math.min(1, e[6] * _tmpB.x + e[7] * _tmpB.y + e[8] * _tmpB.z));
  const arc = Math.acos(qz) * R;
  if (arc > 95) return null;
  const h = Math.hypot(qx, qy);
  const k = h > 1e-9 ? arc / h : 0;
  const lx = qx * k;
  const ly = qy * k;
  // inverse yaw
  const cx = lx * COS_Y + ly * SIN_Y;
  const cy = -lx * SIN_Y + ly * COS_Y;
  return [cx, cy, L - R];
}

/** Corralejo and its dunes in local metres: the arrival banners and Gioia's Corralejo outfit both use this box. */
export const CORR_BOX = { x0: -64, x1: 48, y0: -72, y1: 78 } as const;

/** Named area at a Three.js world position, for soft arrival banners when walking around the planet. */
export function zoneNameAt(pos: Vector3): string | null {
  // North pole = approved Piazza
  const L = pos.length();
  if (L > 1) {
    const poleArc = Math.acos(Math.max(-1, Math.min(1, pos.y / L))) * R;
    if (poleArc < 36) return 'La piazza';
  }
  const r = worldToRoma(pos);
  if (r) {
    const [rx, ry] = r;
    if (rx >= -23 && rx <= 23 && ry >= -23 && ry <= 23) return 'Pizzeria La Mangiatoia · Roma';
  }
  const j = worldToJuvenia(pos);
  if (j) {
    const [jx, jy] = j;
    if (jx >= -26 && jx <= 26 && jy >= -26 && jy <= 26) return 'Palestra Juvenia · Roma';
  }
  const pdr = worldToPortaDiRoma(pos);
  if (pdr) {
    const [px, py, pz] = pdr;
    if (px >= -26 && px <= 26 && py >= -26 && py <= 26) {
      if (pz > 5.8) return 'Porta di Roma · Ingresso Nord (Piano 1)';
      if (pz < 1.6 && px < -11.4) return 'Porta di Roma · Piazzale IKEA (Piano −1)';
      return 'Galleria Porta di Roma · Piazzale Decathlon';
    }
  }
  const cdm = worldToCampoDiMare(pos);
  if (cdm) {
    const name = campoDiMareZone(cdm[0], cdm[1]);
    if (name) return name;
  }
  const c = worldToCorr(pos);
  if (!c) return null;
  const [cx, cy] = c;
  if (cx < CORR_BOX.x0 || cx > CORR_BOX.x1 || cy < CORR_BOX.y0 || cy > CORR_BOX.y1) return null;
  if (cy < 2.2) return 'Dune di Corralejo';
  if (cy > 46.2 || (cx > 23.0 && cy >= 4.5 && cy <= 46.5)) return 'Av. Marítima · Spiaggetta';
  if (cx > -2.5 && cx <= 23.0 && cy >= 28.0 && cy <= 46.2) return 'Tapas Oscar · Calle Iglesia';
  if (cx >= -22.2 && cx <= 23.0 && cy >= 2.2 && cy <= 46.2) return 'Piazza ALE-HOP · Av. del Carmen';
  return 'Corralejo';
}

/** Campo di Mare zones along their walk to the sea (local metres of roma_campo_di_mare.py). */
function campoDiMareZone(x: number, y: number): string | null {
  const inIsthmus = y >= -76 && y < -56 && Math.abs(x) <= 8;
  if (!inIsthmus && (x < -52 || x > 58 || y < -56 || y > 92)) return null;
  if (inIsthmus) return 'Campo di Mare';
  if (y > 58.8) return 'Spiaggia di Campo di Mare';
  if (y > 42.6) return 'Lungomare · Campo di Mare';
  if (x >= 20.0 && x <= 37.0 && y >= -16.0) return 'Viale Adriatico';
  if (y >= -11.5 && y <= -3.0) return 'Via degli Eucalipti';
  if (x <= -39.4 && y > -37.4 && y < -11.0) return 'Via delle Peonie';
  if (y <= -33.6 && x <= 22.0) {
    const d = Math.hypot(x - CDM_HOME_DOOR[0], y - CDM_HOME_DOOR[1]);
    return d < 9 ? 'Casa nostra · Via delle Gerbere' : 'Via delle Gerbere';
  }
  return 'Campo di Mare';
}

export type WorldRegion = 'piazza' | 'roma' | 'corralejo';

/** Current macro-region of the miniature planet, used by the compact flight menu. */
export function regionAt(pos: Vector3): WorldRegion | null {
  const L = pos.length();
  if (L > 1) {
    const poleArc = Math.acos(Math.max(-1, Math.min(1, pos.y / L))) * R;
    if (poleArc < 44) return 'piazza';
  }
  if (worldToRoma(pos) || worldToJuvenia(pos) || worldToPortaDiRoma(pos) || worldToCampoDiMare(pos)) return 'roma';
  if (worldToCorr(pos)) return 'corralejo';
  return null;
}

/** Smooth 0..1 audio weights for Corralejo coastal surf & dune trade-winds (strictly 0 in the Piazza). */
export function corralejoAudioWeights(pos: Vector3): { corralejo: number; dunes: number; coast: number } {
  const c = worldToCorr(pos);
  if (!c) return { corralejo: 0, dunes: 0, coast: 0 };
  const [cx, cy] = c;
  const distCenter = Math.hypot(cx + 4, cy - 8);
  const corralejo = Math.max(0, Math.min(1, 1 - (distCenter - 58) / 28));
  if (corralejo <= 0.001) return { corralejo: 0, dunes: 0, coast: 0 };
  // Dunes trade wind peaks over the dune field (cy < 4)
  const dunes = corralejo * Math.max(0, Math.min(1, (8 - cy) / 22));
  // Atlantic surf peaks near the east dune shoreline (cx > 12, cy < 6) and Av. Maritima seafront (cy > 40 or cx > 18)
  const nearNorth = Math.max(0, Math.min(1, (cy - 34) / 18));
  const nearEast = Math.max(0, Math.min(1, (cx - 10) / 22));
  const coast = corralejo * Math.max(nearNorth, nearEast, dunes * 0.65);
  return { corralejo, dunes, coast };
}

function makeSeat(name: string, at: [number, number], lookAt: [number, number], z: number, h: number): Seat {
  const pos = corrToWorld(at[0], at[1], z);
  const tgt = corrToWorld(lookAt[0], lookAt[1], z);
  const fwd = tgt.sub(pos);
  projectOnTangent(fwd, upAt(pos));
  return { index: 0, name, h, pos, forward: fwd.normalize() };
}

/** Corralejo seating spots (merged alongside approved Piazza seats in seats.load()). */
export function buildCorralejoSeats(): Seat[] {
  return [
    makeSeat('corralejo_anello_loro', [15.45, -20.15], [24.0, -21.0], 1.72, 0.42),
    makeSeat('corralejo_cresta_dune', [20.2, -30.5], [34.0, -24.0], 2.75, 0.40),
    makeSeat('corralejo_spiaggetta', [1.8, 51.42], [1.8, 60.0], 0.01, 0.45),
    makeSeat('corralejo_tapas_oscar', [4.5, 38.6], [4.5, 42.0], 0.01, 0.46),
  ];
}

export interface PlaceTarget {
  id: string;
  region: WorldRegion;
  label: string;
  subtitle: string;
  pole: [number, number];
  heading: number;
  z: number;
}

/** Destinations reachable by airplane flight (✈ Vola menu) and Pause -> Luoghi. */
export const WORLD_PLACES: PlaceTarget[] = [
  {
    id: 'piazza',
    region: 'piazza',
    label: 'La piazza',
    subtitle: 'Il punto di partenza',
    pole: [3.4, -11.5],
    heading: -0.276,
    z: 0,
  },
  {
    id: 'roma',
    region: 'roma',
    label: 'La Mangiatoia',
    subtitle: 'Roma · Via dei Due Ponti',
    pole: romaToPole(0.0, -11.4),
    heading: romaHeading([0.0, -11.4], [0.0, -2.0]),
    z: 0.09,
  },
  {
    id: 'juvenia',
    region: 'roma',
    label: 'Palestra Juvenia',
    subtitle: 'Roma · Via Ischia di Castro',
    pole: juveniaToPole(3.8, -11.6),
    heading: juveniaHeading([3.8, -11.6], [-2.0, -11.6]),
    z: 0.04,
  },
  {
    id: 'porta_di_roma',
    region: 'roma',
    label: 'Porta di Roma',
    subtitle: 'Roma · Galleria Commerciale',
    pole: pdrToPole(1.5, -10.0),
    heading: pdrHeading([1.5, -10.0], [7.0, 9.0]),
    z: PDR_Z_0,
  },
  {
    id: 'campo_di_mare',
    region: 'roma',
    label: 'Casa nostra',
    subtitle: 'Campo di Mare · Via delle Gerbere',
    pole: cdmToPole(CDM_HOME_DOOR[0], -38.4),
    heading: cdmHeading([CDM_HOME_DOOR[0], -38.4], CDM_HOME_DOOR),
    z: 0,
  },
  {
    id: 'campo_di_mare_mare',
    region: 'roma',
    label: 'Il mare di Campo di Mare',
    subtitle: 'Lungomare · Spiaggia',
    pole: cdmToPole(28.0, 55.6),
    heading: cdmHeading([28.0, 55.6], [28.0, 80.0]),
    z: CDM_Z_SW,
  },
  {
    id: 'carmen',
    region: 'corralejo',
    label: 'Piazza ALE-HOP',
    subtitle: 'Corralejo · Av. del Carmen',
    pole: corrToPole(-2.4, 15.8),
    heading: corrHeading([-2.4, 15.8], [2.0, 25.0]),
    z: 0.04,
  },
  {
    id: 'maritima',
    region: 'corralejo',
    label: 'Av. Marítima · Spiaggetta',
    subtitle: 'Corralejo · Fuerteventura',
    pole: corrToPole(-6.0, 49.6),
    heading: corrHeading([-6.0, 49.6], [-5.6, 56.0]),
    z: 0.04,
  },
  {
    id: 'tapas',
    region: 'corralejo',
    label: 'Tapas Oscar',
    subtitle: 'Corralejo · Calle Iglesia',
    pole: corrToPole(3.8, 35.6),
    heading: corrHeading([3.8, 35.6], [4.5, 40.3]),
    z: 0.04,
  },
  {
    id: 'dune',
    region: 'corralejo',
    label: 'Dune di Corralejo',
    subtitle: 'Fuerteventura',
    pole: corrToPole(13.2, -23.6),
    heading: corrHeading([13.2, -23.6], [15.0, -21.0]),
    z: 2.3,
  },
];
