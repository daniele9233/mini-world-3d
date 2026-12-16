# -*- coding: utf-8 -*-
"""Campo di Mare (Marina di Cerveteri, Lazio): the neighbourhood where Daniele and Gioia live, from Daniele's Street View
photos of 16/12/2026 (the photos stay outside the repository). Their walk to the sea: from their condominium on Via delle
Gerbere along Via delle Peonie, then Via degli Eucalipti, at its end left into Viale Adriatico and, at the end of it, the
Lungomare and the beach.

Compressed like Corralejo (about 1:5, Daniele: «adatta le misure») and authored flat in `planet_layout.CDM`
(x east, y towards the sea, z up); `build_campo_di_mare.py` bends it onto the R = 90 m planet. The planet is open sea
here, so the area brings its own ground, coast and shallow water, and a white road south to the La Mangiatoia plateau.

The look follows the photos: three-storey condominiums in orange brick with white string courses, white balconies
with notched pillars and dark wooden railings, white roller blinds, hip roofs with a wide eave; carports with yellow posts and green shade nets
along Via delle Gerbere; single-storey cream villas behind low walls on the streets to the sea; two-lane Viale Adriatico
with its roundabouts, red cycle lane, oleanders and pines; the seafront of the second round of photos (16/12 afternoon): a verge
with round bushes, the cycle path, the wide light-concrete promenade with young fan palms in round beds, block seats and tall
double lamps, a wooden fence and dry grass towards the dark sand of the Lazio coast, a round wooden kiosk, the beach
establishment with its dark sand parking, cane fence, red building and thatched kiosk. Their balcony (first floor, right
of the front) has the dark slat railing of photo 22. No signs with text, no house numbers."""
import math
import numpy as np
from .core import *
from .core import TAU
from . import (
    town as TN,
    roma_vehicles as RV,
    roma_mangiatoia as RM,
    plants_trees2 as PT2,
    plants_shrubs as PSH,
    plants_canarie as PCAN,
    plants_pots as PLP,
    props_pots as PP,
    props_bike as PB,
    plants_core as PC,
)
from .props_util import light, rng_, rbox, rod, revolve, smooth, smin
from .lungomare import col_mesh, col_box, add_plant, keep_faces, rect_grid, tint_noise
from .planet_layout import SEA

WATER_Z = SEA + .035
Z_SW = .14                      # top of the raised sidewalks, cycle path and promenade
FH = 3.0                        # storey height of the condominiums

# ------------------------------------------------------------------ plan (local metres)
LAND = (-50.0, 56.0, -54.0, 70.0, 9.0)      # x0, x1, y0, y1, corner radius: the land of the area (under the beach too)
ISTH = (-7.0, 7.0, -79.0, -50.0, 2.0)       # the strip south to the La Mangiatoia plateau (its north edge is y = -78)
GER = (-44.3, 14.0, -42.6, -37.4)           # Via delle Gerbere (carriageway)
PEO = (-44.3, -39.7, -37.4, -11.0)          # Via delle Peonie
LIL = (-39.7, 9.4, -25.0, -21.4)            # inner lane between the two rows of condominiums
EUC = (-44.3, 20.6, -11.0, -5.0)            # Via degli Eucalipti
ADR_X0, ADR_X1 = 23.6, 32.4                 # Viale Adriatico carriageway; red cycle lane 32.4..34.2
R1 = (28.0, -8.0, 7.6, 3.0)                 # roundabouts: centre x, y, asphalt radius, island radius
R2 = (28.0, 16.0, 6.6, 2.4)
R3 = (28.0, 46.0, 5.2, 2.2)
MIM = (-40.0, 21.6, 13.4, 18.6)             # street west of R2
MEL = (34.4, 54.0, 13.4, 18.6)              # street east of R2
GIA = (-40.0, 23.6, 27.4, 32.6)             # street west of Viale Adriatico, before the sea
EST = (35.4, 46.0, -11.0, -5.0)             # short arm east of R1 to a parking lot
LUN = (-49.5, 55.5, 44.8, 51.2)             # Lungomare road
PROM_Y0, PROM_Y1 = 53.6, 58.6               # light-concrete promenade (photos 23-24); verge with round bushes 51.2..52.2, cycle path 52.3..53.5
PROM_X1 = 35.4                              # east of it the beach establishment with its dark sand parking (photos 27-28)
HOME = (-23.0, -12.0, -34.0, -25.5)         # their condominium (x0, x1, y0, y1), front on Via delle Gerbere
HOME_DOOR_X = HOME[0] + .44 * (HOME[1] - HOME[0])   # the door under the column of big windows (photo 20)
BOARD_X = (-12.0, 28.0, 49.3)               # boardwalks over the dune (the last one from the beach establishment)
EST_SHIFT = 4.2                             # the beach is wider in front of the establishment (x > 36)
BEACH_Y = np.array([58.6, 59.8, 61.0, 63.0, 65.0, 66.7, 68.5, 72.0, 80.0, 88.0, 96.0])   # dry grass strip, then dark sand down to the sea 8 m
BEACH_Z = np.array([0.0, -.10, -.32, -.74, -1.18, -1.58, -2.05, -2.8, -3.4, -3.8, -4.2])   # from the promenade: the planet hides what is farther

# ------------------------------------------------------------------ palette
ASPH = hexc('#4b4d51', .20)
ASPH_RED = hexc('#9a4436', .18)
KERB = hexc('#dcd6ca', .16)
SW_T = hexc('#b9b4aa', .22)
RENDER_W = hexc('#f1efe9', .10)
COPING = hexc('#b9b7b0', .14)
LATTICE = hexc('#8a6440', .22)
WOOD_DARK = hexc('#4e3322', .25)            # railings and handrails of the balconies (photo 22)
BRICK_T = hexc('#ffe2bc', .10)              # BRICKWARM tint: the orange brick of the photos
CONC = hexc('#a7a196', .30)                 # light concrete of the promenade and its block seats
FENCE_W = hexc('#7d6649', .30)              # weathered wood of the fences
YELLOW_POST = hexc('#d8b02c', .22)
NET_GREEN = hexc('#24452f', .10)
POLE = hexc('#8e9397', .18)
LAMP_T = hexc('#fff0cc', 1.45)
SAND_DRY = hexc('#6d6153')                  # dark volcanic sand of the Lazio coast (photos 27-28)
CREAM = hexc('#eee2c6', .12)

ST_CONDO = dict(wallmat='BRICKWARM', plaster=BRICK_T, damage=.06, trim=hexc('#e9e3d6', .10), band=hexc('#efe9df', .06),
                frame=hexc('#ebe8e0', .10), door=hexc('#6a3828', .25), shutter=hexc('#e9e8e2', .08), rollo_t=hexc('#ecebe5', .08),
                sur='stone', sh=None, rail='plain', plinth=.42, plinth_mat='STONE', plinth_t=hexc('#d6cfbf', .22),
                strings=(2.95, 5.95), string_mat='STONE', string_t=hexc('#f1ede5', .05), string_sides=(0, 1, 2, 3),
                step_mat='STONE', step_t=hexc('#d5cdbd', .2), door_sur='stone', sill_mat='STONE')
ST_VILLA = dict(wallmat='PLASTER', plaster=hexc('#efe2c6', .10), damage=.08, trim=hexc('#efe8da', .08), band=hexc('#f1e9d8', .05),
                frame=hexc('#e7e2d6', .12), door=hexc('#5b3a26', .25), shutter=hexc('#5d4632', .25), rollo_t=hexc('#e9e6de', .08),
                sur='plaster', sh=None, rail='plain', plinth=.32, plinth_mat='STONE', plinth_t=hexc('#cfc6b2', .25), strings=(),
                step_mat='STONE', sill_mat='STONE')


# ------------------------------------------------------------------ fields
def _sd_box(X, Y, x0, x1, y0, y1, r=0.0):
    """Signed distance to a rounded rectangle (positive outside)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; bx, by = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx = np.abs(X - cx) - bx; qy = np.abs(Y - cy) - by
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def land_sd(X, Y):
    return smin(_sd_box(X, Y, *LAND), _sd_box(X, Y, *ISTH), 3.0)

def land_z(X, Y):
    X = np.asarray(X, float); Y = np.asarray(Y, float); d = land_sd(X, Y)
    n = fbm(np.stack([X * .21, Y * .21, np.full_like(X, 7.0)], -1).reshape(-1, 3), 3, 41).reshape(X.shape)
    z = -.02 - 4.7 * smooth(0.0, 11.0, d + .8 * n)
    return z - .05 * smooth(-76.5, -78.4, Y) * (np.abs(X) < 9)          # tuck under the Mangiatoia plateau ground

def beach_z(X, Y):
    X = np.asarray(X, float); Y = np.asarray(Y, float); zp = np.interp(Y - EST_SHIFT * smooth(34.0, 38.0, X), BEACH_Y, BEACH_Z); zl = land_z(X, Y)
    n = fbm(np.stack([X * .35, Y * .35, np.full_like(X, 3.0)], -1).reshape(-1, 3), 3, 43).reshape(X.shape)
    zp = zp + (.05 * n) * smooth(59.0, 60.5, Y) * smooth(65.0, 62.0, Y) + .02 * n
    Ys = Y - EST_SHIFT * smooth(34.0, 38.0, X)                    # a gently wavy waterline: small bays and points of the swash
    zp = zp + (.07 * np.sin(X * .23 + 1.3) + .04 * np.sin(X * .61 + .4)) * smooth(63.5, 65.8, Ys) * smooth(71.0, 68.5, Ys)
    dx = np.maximum(np.maximum(LAND[0] - X, X - LAND[1]), 0.0)
    zb = np.minimum(zp, .55 - 5.0 * smooth(0.0, 10.0, dx)); w = smooth(58.6, 60.2, Y)          # meets the land lattice at y = 58.6
    return zl * (1 - w) + zb * w

SPOT_SPIAGGIA_Z = float(beach_z(np.array([28.0]), np.array([63.4]))[0])

def _soft(X, Y, r, f=1.6): return smooth(f, -f, _sd_box(X, Y, *r))

GARDENS = [(-39.6, 9.0, -37.4, -11.0), (-8.0, 19.0, -3.2, 12.6), (-40.0, 21.4, 18.8, 27.2), (-5.0, 21.4, 32.8, 42.8), (36.4, 56.0, 18.8, 42.8)]

def _ground_t(P):
    x, y = P[:, 0], P[:, 1]; n1 = fbm(P * [.12, .12, 0] + 3, 4, 31); n2 = fbm(P * [.5, .5, 0], 3, 32)
    gm = np.max([_soft(x, y, r) for r in GARDENS], 0)
    c = np.array(hexc('#a69c64')[:3])[None] * (1 - gm)[:, None] + np.array(hexc('#7b8552')[:3])[None] * gm[:, None]
    c = c * (.90 + .14 * n1 + .05 * n2)[:, None]
    bare = np.clip(.20 + .38 * n2 - .28 * gm, 0, .8)
    return np.c_[np.clip(c, 0, 1), bare]

def _sand_t(P):
    z = P[:, 2]; n1 = fbm(P * [.4, .4, 0], 4, 51); n2 = fbm(P * [1.7, 1.7, 0] + 5, 3, 52)
    c = np.array(SAND_DRY[:3])[None] * (.93 + .08 * n1 + .04 * n2)[:, None]
    dune = smooth(58.8, 59.6, P[:, 1]) * smooth(61.5, 60.2, P[:, 1])            # the strip of dry grass is a little lighter
    c = c * (1 + .14 * dune)[:, None]
    wet = smooth(SEA + .42, SEA + .03, z)
    c = c * (1 - .18 * wet)[:, None]
    return np.c_[np.clip(c, 0, 1), np.clip(wet, 0, 1)]


# ------------------------------------------------------------------ small builders
def _asph(sk, r, z=.015, tint=ASPH, seed=0, step=1.0, mat='ASPHALT'):
    x0, x1, y0, y1 = r
    g = rect_grid(x0, x1, y0, y1, z, mat, lambda P: tint_noise(tint, P, .10, .22, seed, .14), step)
    T_ = g.T[0]; T_[:, 3] = np.clip(.10 + .30 * fbm(g.V[0] * [.6, .6, 0] + seed, 3, seed + 3), 0, .6); sk.g.merge(g)

def _disc(sk, cx, cy, r0, r1, z, mat, tint, seed=0, na=48, nr=None):
    nr = nr or max(2, int((r1 - r0) / .8) + 1); rr = np.linspace(r0, r1, nr); aa = np.linspace(0, TAU, na + 1)
    R_, A_ = np.meshgrid(rr, aa, indexing='ij'); P = np.stack([cx + R_ * np.cos(A_), cy + R_ * np.sin(A_), np.full_like(R_, z)], -1)
    t = tint_noise(tint, P.reshape(-1, 3), .08, .25, seed, tint[3] if len(tint) > 3 else .15).reshape(P.shape[:2] + (4,))
    sk.g.merge(grid(P, mat, t, P[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))

def _kerb_line(g, a, b, rng, h=.17, w=.15, z0=-.03, seg=1.0, tint=KERB):
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a))
    if L < .05: return
    n = max(1, int(round(L / seg))); d = (b - a) / L; ang = math.atan2(d[1], d[0])
    for i in range(n):
        p = a + (b - a) * (i + .5) / n
        g.merge(box(L / n - .01, w, h, 'STONE', jitter(rng, tint, .03, .006), .012), T(p[0], p[1], z0 + h / 2) @ Rz(ang))

def _kerb_ring(g, cx, cy, r, rng, h=.32, w=.18, z0=-.02, tint=KERB):
    n = max(12, int(TAU * r / .9)); a = np.linspace(0, TAU, n + 1)
    for i in range(n):
        p0 = (cx + r * math.cos(a[i]), cy + r * math.sin(a[i])); p1 = (cx + r * math.cos(a[i + 1]), cy + r * math.sin(a[i + 1]))
        _kerb_line(g, p0, p1, rng, h, w, z0, 9, tint)

def _sidewalk(sk, r, rng, name, kerbs='', z=Z_SW, tint=SW_T):
    """Raised sidewalk: base block, paved top, kerbs on the sides in `kerbs` (any of 'x0 x1 y0 y1'), collider."""
    x0, x1, y0, y1 = r; w, d = x1 - x0, y1 - y0
    sk.g.merge(rbox(w, d, z + .02, .01, 'STONE', hexc('#b4afa5', .3), ((x0 + x1) / 2, (y0 + y1) / 2, (z - .02) / 2 - .005), sub=(max(1, int(w / 1.5)), max(1, int(d / 1.5)), 1)))
    sk.g.merge(rect_grid(x0 + .02, x1 - .02, y0 + .02, y1 - .02, z, 'SLABS', lambda P: tint_noise(tint, P, .07, .3, len(name), .18), .9))
    for k in kerbs.split():
        if k == 'x0': _kerb_line(sk.g, (x0, y0), (x0, y1), rng, z + .03)
        if k == 'x1': _kerb_line(sk.g, (x1, y0), (x1, y1), rng, z + .03)
        if k == 'y0': _kerb_line(sk.g, (x0, y0), (x1, y0), rng, z + .03)
        if k == 'y1': _kerb_line(sk.g, (x0, y1), (x1, y1), rng, z + .03)
    col_mesh(sk, f'col_stone_cdm_sw_{name}', rect_grid(x0, x1, y0, y1, z, 'STONE', lambda P: np.tile([1, 1, 1, 0.0], (len(P), 1)), 2.0))

def _lines(sk, a, b, dash=(3.0, 3.0), w=.12, z=.03, tint=hexc('#e6e3da', .2)):
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; ang = math.atan2(d[1], d[0]); s = 0.0
    while s < L - .1:
        e = min(L, s + dash[0]); p = a + d * (s + e) / 2
        sk.g.merge(box(e - s, w, .006, 'WHITEWASH', tint), T(p[0], p[1], z) @ Rz(ang)); s = e + dash[1]

def _zebra(sk, cx, cy, length, along_x, n=7, w=.5):
    for k in range(n):
        o = (k - (n - 1) / 2) * w * 2
        if along_x: sk.g.merge(box(w, length, .008, 'WHITEWASH', hexc('#ecebe4', .16)), T(cx + o, cy, .03))
        else: sk.g.merge(box(length, w, .008, 'WHITEWASH', hexc('#ecebe4', .16)), T(cx, cy + o, .03))

def _lamp(sk, x, y, z, yaw, name, h=7.8, arms=1, reach=1.6, power=160.0):
    """Street lamp: grey pole, curved arm(s) towards +x of its frame, flat head with a warm lens."""
    g = Geo(); m = T(x, y, z) @ Rz(yaw)
    g.merge(rod([[0, 0, 0], [0, 0, .95]], .115, 'PAINTMETAL', POLE, 12)); g.merge(rod([[0, 0, .9], [0, 0, h]], .07, 'PAINTMETAL', POLE, 10))
    for s in ((1,) if arms == 1 else (-1, 1)):
        g.merge(rod(catmull(np.array([[0, 0, h - .55], [s * reach * .35, 0, h - .05], [s * reach, 0, h + .12]]), 5), .034, 'PAINTMETAL', POLE, 8))
        g.merge(rbox(.66, .28, .11, .035, 'PAINTMETAL', hexc('#5d6266', .2), (s * (reach + .22), 0, h + .10)))
        g.merge(box(.52, .2, .02, 'LAMP', LAMP_T), T(s * (reach + .22), 0, h + .035))
        sk.lights.append(light(tuple(apply(m, [[s * (reach + .22), 0, h - .25]])[0]), power, hexc('#ffdcaa')[:3], .30))
    sk.g.merge(g, m); col_box(sk, f'hull_stone_cdm_nocam_lamp_{name}', (x, y, z + 1.3), (.32, .32, 2.6))

def _sign(sk, x, y, z, yaw, kind):
    """Road sign without text: 'round' blue roundabout disc, 'right' keep-right, 'noentry' red with a white bar."""
    g = Geo(); g.merge(rod([[0, 0, 0], [0, 0, 2.3]], .03, 'METAL', hexc('#a7adb3', .14), 8))
    face = Geo(); col_ = hexc('#1f56a8', .1) if kind != 'noentry' else hexc('#c4242a', .1)
    face.merge(disc(.31, 'PAINTMETAL', hexc('#e9e9e4', .1), 24, 0, False)); face.merge(disc(.28, 'PAINTMETAL', col_, 24, .004, False))
    if kind == 'noentry': face.merge(box(.36, .08, .006, 'PAINTMETAL', hexc('#f2f2ee', .05)), T(0, 0, .008))
    elif kind == 'right': face.merge(box(.3, .055, .006, 'PAINTMETAL', hexc('#f2f2ee', .05)), T(0, 0, .008) @ Rz(-.8))
    else:
        for k in range(3): a = k * TAU / 3; face.merge(box(.13, .045, .006, 'PAINTMETAL', hexc('#f2f2ee', .05)), T(.15 * math.cos(a), .15 * math.sin(a), .008) @ Rz(a + math.pi / 2))
    g.merge(face, T(0, -.04, 2.05) @ Rx(-math.pi / 2)); g.merge(face, T(0, .04, 2.05) @ Rx(math.pi / 2))
    sk.g.merge(g, T(x, y, z) @ Rz(yaw))

def _pine(sk, x, y, seed, h, z=0.0):
    add_plant(sk, PT2.stone_pine(seed=seed, h=h), T(x, y, z)); col_box(sk, f'hull_wood_cdm_nocam_pine_{seed}', (x, y, z + 1.5), (.7, .7, 3.0))

def _car(sk, x, y, yaw_deg, col, kind, seed, z=.02):
    sk.g.merge(RV.roman_car(body_hex=col, kind=kind, seed=seed), T(x, y, z) @ Rz(math.radians(yaw_deg)))
    col_box(sk, f'hull_stone_cdm_nocam_car_{seed}', (x, y, z + .72), (4.15, 1.85, 1.45), math.radians(yaw_deg))

def _hedge(sk, x0, x1, y0, y1, z0, z1, rng, seed):
    """Laurel / oleander-like hedge, split in pieces of 10 m at most (leaf budget and collider)."""
    along_x = (x1 - x0) >= (y1 - y0); L = (x1 - x0) if along_x else (y1 - y0); n = max(1, int(math.ceil(L / 10.0)))
    for k in range(n):
        if along_x: a, b, c, d = x0 + L * k / n, x0 + L * (k + 1) / n, y0, y1
        else: a, b, c, d = x0, x1, y0 + L * k / n, y0 + L * (k + 1) / n
        RM._laurel_hedge_block(sk, a, b, c, d, z0, z1, rng, seed=seed + k, wall_h=0.0, dense=1.0)
        col_box(sk, f'hull_stone_cdm_hedge_{seed}_{k}', ((a + b) / 2, (c + d) / 2, (z0 + z1) / 2), (b - a, d - c, z1 - z0))

def _wall(sk, a, b, h, rng, name, t=.24, tint=RENDER_W, mat='RENDER', cap=True, z0=0.0):
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; ang = math.atan2(d[1], d[0]); c = (a + b) / 2
    sk.g.merge(rbox(L, t, h, .02, mat, tint, (0, 0, h / 2 - .03), sub=(max(1, int(L / 1.2)), 1, max(1, int(h / .8)))), T(c[0], c[1], z0) @ Rz(ang))
    if cap: sk.g.merge(rbox(L + .04, t + .06, .05, .012, 'STONEFINE', COPING, (0, 0, h - .005)), T(c[0], c[1], z0) @ Rz(ang))
    col_box(sk, f'hull_stone_cdm_wall_{name}', (c[0], c[1], z0 + h / 2), (L, t + .04, h + .02), ang)


# ------------------------------------------------------------------ the condominiums of the photos
def _railing(g, a, b, z0, kind, rng):
    """Dark wooden railing between two points of a balcony (facade frame), from z0 + .12 to z0 + .86.
    'grid' = square lattice in a frame (photo 20), 'slats' = vertical slats on two rails (their balcony, photo 22)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a))
    if L < .12: return
    d = (b - a) / L; ang = math.atan2(d[1], d[0]); m = T(a[0], a[1], z0) @ Rz(ang); lt = jitter(rng, WOOD_DARK if kind == 'slats' else LATTICE, .05, .01); r = Geo()
    if kind == 'slats':
        for zz in (.22, .78): r.merge(box(L, .045, .06, 'WOOD', lt, .006), T(L / 2, 0, zz))
        for u in np.arange(.06, L - .03, .115): r.merge(box(.06, .028, .74, 'WOOD', lt, .005), T(u, .03, .49))
    else:
        for zz in (.14, .84): r.merge(box(L, .05, .05, 'WOOD', lt, .006), T(L / 2, 0, zz))
        for u in (.025, L - .025): r.merge(box(.05, .05, .70, 'WOOD', lt, .006), T(u, 0, .49))
        for u in np.arange(.13, L - .06, .115): r.merge(box(.026, .03, .66, 'WOOD', lt), T(u, 0, .49))
        for zz in np.arange(.26, .80, .115): r.merge(box(L - .05, .03, .026, 'WOOD', lt), T(L / 2, .012, zz))
    g.merge(r, m)

def _post(g, x, y, z, along_x, ph, t, tint):
    """Notched white pillar of the parapets (photo 22): wide foot and head, narrow waist."""
    for (h0, h1, ww) in ((0.0, .28, .38), (.28, .66, .24), (.66, ph, .38)):
        g.merge(rbox(ww if along_x else t, t if along_x else ww, h1 - h0, .012, 'RENDER', tint, (x, y, z + (h0 + h1) / 2)))

def _balcony(sk, M, xc, w, d, z, rng, seed, kind='grid', flowers=True):
    """Balcony of the photos: white slab with a deep edge, white notched pillars at the corners and every ~1.5 m with dark
    wooden railings between them, a thin wooden handrail on top. Facade frame: x along the wall, outside = -y, z = top of the slab."""
    g = Geo(); slab = .2; ph = .96; t = .16; W_ = jitter(rng, RENDER_W, .02, .005); yf = -d + t / 2
    g.merge(rbox(w, d, slab, .02, 'RENDER', W_, (xc, -d / 2 + .02, z - slab / 2), sub=(max(2, int(w / .8)), 2, 1)))
    g.merge(rbox(w + .04, .06, .26, .01, 'RENDER', W_, (xc, -d - .01, z - .13)))
    n = max(1, int(round((w - .4) / 1.6))); xs = np.linspace(xc - w / 2 + .19, xc + w / 2 - .19, n + 1)
    for x in xs: _post(g, x, yf, z, True, ph, t, W_)
    for s in (-1, 1): _post(g, xc + s * (w / 2 - t / 2), -.2, z, False, ph, t, W_)
    g.merge(rbox(w - .1, t * .8, .12, .01, 'RENDER', W_, (xc, yf, z + .06)))
    for x0_, x1_ in zip(xs[:-1], xs[1:]): _railing(g, (x0_ + .19, yf), (x1_ - .19, yf), z, kind, rng)
    for s in (-1, 1):
        xx = xc + s * (w / 2 - t / 2); g.merge(rbox(t * .8, d - .5, .12, .01, 'RENDER', W_, (xx, -(d + .2) / 2, z + .06)))
        _railing(g, (xx, -.39), (xx, yf + .09), z, kind, rng)
    hr = WOOD_DARK
    g.merge(box(w + .02, .07, .05, 'WOOD', hr, .01), T(xc, yf, z + ph + .03))
    for s in (-1, 1): g.merge(box(.07, d - .1, .05, 'WOOD', hr, .01), T(xc + s * (w / 2 - t / 2), -(d - .1) / 2, z + ph + .03))
    sk.g.merge(g, M)
    if flowers:
        L_ = min(.9, w * .3); xb_ = xc + (w / 2 - L_ / 2 - .45) * (1 if rng.random() < .5 else -1)
        sk.g.merge(rbox(L_ + .06, .2, .18, .02, 'TERRACOTTA', hexc('#9a5a3e', .25), (xb_, yf + .2, z + ph - .12)), M)
        cols = [['#c42632', '#e04a5c'], ['#e86b8a', '#f2efe8'], ['#c42632'], ['#d84558', '#f2a0b4']][int(rng.integers(4))]
        add_plant(sk, PLP.geranium_box(L_, seed, cols, density=.9, cascade=.5), M @ T(xb_, yf + .2, z + ph - .03))

def _front(W, floors, home, rng):
    """Front of a condominium (photo 20): the entrance in the middle under a column of big windows, a corner balcony on the left
    and a long balcony on the right on every upper floor, white roller blinds. Returns elements and balconies (xc, w, d, z, kind)."""
    lit = lambda: float(rng.choice([0, 0, 0, .45, .6]))
    rol = lambda: 'rollo' if rng.random() < .6 else None
    E = [dict(t='small', x=.08 * W, w=.6, h=.9, z=1.4, sh=rol(), lit=lit()),
         dict(t='win', x=.22 * W, w=1.0, h=1.25, z=1.0, sh='rollo', lit=lit()),
         dict(t='door', x=.44 * W, w=1.45, h=2.45, style='wood', panels=3, door=hexc('#8a3a26', .22) if home else jitter(rng, hexc('#7a3a28', .25), .06, .01)),
         dict(t='win', x=.66 * W, w=1.1, h=1.2, z=1.0, sh=None, lit=lit()),
         dict(t='win', x=.86 * W, w=.8, h=2.1, z=.05, sh='rollo', lit=lit())]
    bals = []
    for fl in range(1, floors):
        z = fl * FH
        E += [dict(t='win', x=.11 * W, w=.9, h=2.2, z=z + .04, sh='rollo', lit=lit()),
              dict(t='win', x=.44 * W, w=1.25, h=1.45, z=z + .85, sh=None, lit=lit()),
              dict(t='win', x=.60 * W, w=1.2, h=2.2, z=z + .04, sh=rol(), lit=lit()),
              dict(t='win', x=.79 * W, w=.75, h=2.2, z=z + .04, sh='rollo', lit=lit())]
        bals += [(.12 * W, .21 * W, 1.05, z, 'grid'), (.685 * W, .35 * W, 1.15, z, 'slats' if home and fl == 1 else 'grid')]
    return E, bals

def _plain_side(L, floors, rng, n=2, door=False):
    E = []
    for fl in range(floors):
        for k in range(n):
            E.append(dict(t='win', x=(k + .5) / n * L, w=.95, h=1.3, z=fl * FH + (1.0 if fl == 0 else .95), sh='rollo' if rng.random() < .5 else None, lit=float(rng.choice([0, 0, .5]))))
    return E

def _back(W, floors, rng):
    E = []; bals = []
    for fl in range(floors):
        z = fl * FH
        E += [dict(t='win', x=.2 * W, w=1.0, h=1.3, z=z + (1.0 if fl == 0 else .95), sh='rollo' if rng.random() < .5 else None),
              dict(t='win', x=.5 * W, w=1.0, h=2.2, z=z + .05, sh='rollo' if rng.random() < .5 else None, lit=float(rng.choice([0, .5]))),
              dict(t='win', x=.8 * W, w=1.0, h=1.3, z=z + (1.0 if fl == 0 else .95), sh='rollo' if rng.random() < .5 else None)]
        if fl: bals.append((.5 * W, 2.6, 1.0, z, 'grid'))
    return E, bals

def _darken_new(sk, counts, k=(.80, .70, .64)):
    for name, n0 in counts.items():
        inst = sk.inst.get(name)
        if inst is None: continue
        for i in range(n0, len(inst.t)):
            c = inst.t[i]; inst.t[i] = (c[0] * k[0], c[1] * k[1], c[2] * k[2], c[3])

def _condo(sk, name, x0, x1, y0, y1, rng, seed, floors=3, home=False, style=None):
    """Three-storey condominium facing -y (front edge = y0)."""
    W, D = x1 - x0, y1 - y0; H = floors * FH; s = dict(ST_CONDO); s.update(style or {}); s['strings'] = tuple(FH * k - .05 for k in range(1, floors))
    E0, bals0 = _front(W, floors, home, rng); E2, bals2 = _back(W, floors, rng)
    fac = {0: E0, 1: _plain_side(D, floors, rng), 2: E2, 3: _plain_side(D, floors, rng)}
    counts = {k: len(sk.inst[k]) if k in sk.inst else 0 for k in ('roof_tile', 'roof_ridge')}
    fr = TN.building(sk, name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], H, s, fac, rng,
                     roof=dict(type='hip', pitch=20, ov=1.0, ovb=1.0, eave='plain', moss=.04), chimneys=[(.56, .5, {})], seed=seed, wob=.006)
    _darken_new(sk, counts)
    for (xc, w, d, z, kind) in bals0: _balcony(sk, fr[0][0], xc, w, d, z, rng, seed * 10 + int(xc * 3) + int(z), kind=kind, flowers=not (home and kind == 'slats'))
    for (xc, w, d, z, kind) in bals2: _balcony(sk, fr[2][0], xc, w, d, z, rng, seed * 10 + 7 + int(z), kind=kind, flowers=rng.random() < .5)
    if home:                                               # their balcony (photo 22): air conditioner over the French window, a small table
        M0 = fr[0][0]; xa = .60 * W
        sk.g.merge(rbox(.82, .3, .56, .03, 'PAINTMETAL', hexc('#e6e6e0', .1), (xa - .2, -.17, FH + 2.62)), M0)
        sk.g.merge(disc(.19, 'IRON', hexc('#5a5e62', .2), 16, 0, True), M0 @ T(xa - .08, -.325, FH + 2.62) @ Rx(math.pi / 2))
        sk.g.merge(revolve([(0, .7), (.34, .7), (.34, .74), (0, .74)], 'PAINTMETAL', hexc('#efeee8', .1), 16), M0 @ T(.80 * W, -.62, FH))
        sk.g.merge(rod([[0, 0, 0], [0, 0, .7]], .025, 'PAINTMETAL', hexc('#efeee8', .1), 6), M0 @ T(.80 * W, -.62, FH))
    for side in (1, 3):                                    # split air conditioners on the side walls
        if rng.random() < .7:
            M, w = fr[side]; xa = w * float(rng.uniform(.2, .8)); za = FH * int(rng.integers(1, floors)) + 2.1
            sk.g.merge(rbox(.82, .3, .56, .03, 'PAINTMETAL', hexc('#e6e6e0', .1), (xa, -.17, za)), M)
            sk.g.merge(disc(.19, 'IRON', hexc('#5a5e62', .2), 16, 0, True), M @ T(xa + .12, -.325, za) @ Rx(math.pi / 2))
    return fr

def _carport(sk, x0, x1, y0, y1, rng, name, nbay=None):
    """Carports of the photos: yellow steel posts, green shade net on top, concrete floor, low white walls between bays."""
    g = sk.g; h = 2.25; nb = nbay or max(1, int(round((x1 - x0) / 2.7))); xs = np.linspace(x0, x1, nb + 1)
    sk.g.merge(rect_grid(x0, x1, y0, y1, .03, 'STONEFINE', lambda P: tint_noise(hexc('#8f8b84', .45), P, .12, .3, 3, .45), .9))
    for x in xs:
        for y in (y0 + .1, y1 - .1): g.merge(rod([[x, y, 0], [x, y, h]], .045, 'PAINTMETAL', jitter(rng, YELLOW_POST, .04, .01), 8))
    for y in (y0 + .1, y1 - .1): g.merge(rod([[x0, y, h], [x1, y, h]], .04, 'PAINTMETAL', YELLOW_POST, 8))
    for x in xs: g.merge(rod([[x, y0 + .1, h], [x, y1 - .1, h]], .035, 'PAINTMETAL', YELLOW_POST, 8))
    nx, ny = max(3, int((x1 - x0) / .5)), max(3, int((y1 - y0) / .5)); X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0 + .1, y1 - .1, ny), indexing='ij')
    fx = np.abs(np.sin((X - x0) / (xs[1] - xs[0]) * math.pi)); Z = h + .02 - .10 * fx * np.sin((Y - y0) / (y1 - y0) * math.pi)
    P = np.stack([X, Y, Z], -1); tn = np.concatenate([np.array(NET_GREEN[:3])[None, None] * (.9 + .15 * fbm(P.reshape(-1, 3) * .7, 2, 9).reshape(X.shape))[..., None], np.full(X.shape + (1,), .1)], -1)
    g.merge(grid(P, 'FABRIC', tn, 'arc').facing(np.array([0, 0, 1.0]))); g.merge(grid(P - [0, 0, .01], 'FABRIC', tn * [.8, .8, .8, 1], 'arc').facing(np.array([0, 0, -1.0])))
    for x in xs[1:-1]: _wall(sk, (x, y1 - .3), (x, y1 - 2.1), .85, rng, f'{name}_{int(x * 10)}', t=.18)
    for x in xs: col_box(sk, f'hull_stone_cdm_nocam_post_{name}_{int(x * 10)}', (x, (y0 + y1) / 2, 1.1), (.12, y1 - y0, 2.2))


# ------------------------------------------------------------------ villas, garden walls, shops, beach bars
def _awning(sk, M, xc, w, z, col, out=1.1, drop=.55):
    """Striped fabric awning over a window or door of the seafront houses (photo 24). Facade frame: outside = -y."""
    nx = max(4, int(w / .09)); X, U = np.meshgrid(np.linspace(xc - w / 2, xc + w / 2, nx), np.linspace(0, 1, 4), indexing='ij')
    P = np.stack([X, -.05 - out * U, z - drop * U - .04 * np.sin(U * math.pi)], -1)
    stripe = (np.floor((X - xc + w / 2) / .22) % 2)[..., None]; c1, c2 = np.array(hexc('#f1ece0')[:3]), np.array(hexc(col)[:3])
    tn = np.concatenate([c1 * (1 - stripe) + c2 * stripe, np.full(X.shape + (1,), .15)], -1)
    g = Geo(); g.merge(grid(P, 'FABRIC', tn)); g.merge(rbox(w + .06, .08, .2, .02, 'FABRIC', np.r_[c2, .15], (xc, -.05 - out, z - drop - .08)))
    for s_ in (-1, 1): g.merge(rod([[xc + s_ * w / 2, -.04, z - .02], [xc + s_ * w / 2, -.05 - out, z - drop]], .015, 'METAL', POLE, 5))
    sk.g.merge(g, M)

def _villa(sk, name, cx, cy, W, D, rng, seed, face=-1, awn=None):
    """Single-storey cream villa with a hip roof; front towards -y (face -1) or +y (face 1)."""
    x0, x1, y0, y1 = cx - W / 2, cx + W / 2, cy - D / 2, cy + D / 2
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)] if face < 0 else [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    s = dict(ST_VILLA); s['plaster'] = jitter(rng, hexc(['#efe2c6', '#f2e8d4', '#ead6b4', '#f0dcc0'][seed % 4], .10), .02, .005)
    if rng.random() < .5: s['sh'] = 'open'; s['shutter'] = jitter(rng, [hexc('#4f6a4e', .25), hexc('#6a4c34', .25), hexc('#3f5a62', .25)][seed % 3], .04, .01)
    rol = lambda: 'rollo' if s['sh'] is None else 'open'
    H = 3.25
    fac = {0: [dict(t='win', x=.2 * W, w=1.1, h=1.3, z=.95, sh=rol(), lit=float(rng.choice([0, .5]))), dict(t='door', x=.5 * W, w=1.0, h=2.3, style='panel', panels=2),
               dict(t='win', x=.8 * W, w=1.1, h=1.3, z=.95, sh=rol(), lit=float(rng.choice([0, .5])))],
           1: [dict(t='win', x=.5 * D, w=1.0, h=1.3, z=.95, sh=rol())], 2: [dict(t='win', x=.3 * W, w=1.0, h=1.3, z=.95, sh=rol()), dict(t='win', x=.7 * W, w=1.0, h=2.2, z=.05, sh=rol())],
           3: [dict(t='win', x=.5 * D, w=1.0, h=1.3, z=.95, sh=rol())]}
    counts = {k: len(sk.inst[k]) if k in sk.inst else 0 for k in ('roof_tile', 'roof_ridge')}
    fr = TN.building(sk, name, poly, H, s, fac, rng, roof=dict(type='hip', pitch=24, ov=.7, ovb=.7, eave='plain', moss=.06), chimneys=[(.7, .5, {})], seed=seed, wob=.01)
    _darken_new(sk, counts, (.96, .9, .86))
    M = fr[0][0]                                            # small porch roof on two posts over the door
    sk.g.merge(rbox(2.4, 1.5, .14, .03, 'RENDER', RENDER_W, (.5 * W, -.75, 2.72)), M)
    for s_ in (-1, 1): sk.g.merge(rbox(.2, .2, 2.65, .03, 'RENDER', RENDER_W, (.5 * W + s_ * 1.05, -1.35, 1.33)), M)
    if awn:                                                  # striped awnings over the two front windows (the seafront houses, photo 24)
        for xw in (.2 * W, .8 * W): _awning(sk, M, xw, 1.5, 2.55, awn)
    return fr

def _garden_wall(sk, xa, xb, y, rng, name, gates=(), pickets=True):
    """Cream wall with pillars and a wooden picket fence on top along y, from xa to xb, with gaps (gate centre, width)."""
    segs = [[xa, xb]]
    for gc, gw in gates:
        new = []
        for a, b in segs:
            if gc - gw / 2 > a and gc + gw / 2 < b: new += [[a, gc - gw / 2], [gc + gw / 2, b]]
            else: new.append([a, b])
        segs = new
    wt = jitter(rng, CREAM, .03, .01); ft = jitter(rng, [hexc('#7a5536', .25), hexc('#e9e6de', .12), hexc('#5d6e4e', .25)][int(rng.integers(3))], .04, .01)
    for i, (a, b) in enumerate(segs):
        L = b - a
        if L < .3: continue
        _wall(sk, (a, y), (b, y), .7, rng, f'{name}_{i}', t=.26, tint=wt, mat='PLASTER')
        n = max(1, int(round(L / 2.4)))
        for x in np.linspace(a + .18, b - .18, n + 1):
            sk.g.merge(rbox(.38, .38, 1.25, .02, 'PLASTER', wt, (x, y, .6), sub=(1, 1, 2))); sk.g.merge(rbox(.46, .46, .07, .01, 'STONEFINE', COPING, (x, y, 1.26)))
        if pickets:
            for x in np.arange(a + .42, b - .3, .14): sk.g.merge(box(.06, .025, .5, 'WOOD', ft), T(x, y, .98))
            for z in (.82, 1.15): sk.g.merge(box(L - .4, .03, .05, 'WOOD', ft), T((a + b) / 2, y + .03, z))
        col_box(sk, f'hull_stone_cdm_gwall_{name}_{i}', ((a + b) / 2, y, .65), (L, .4, 1.3))

def _shops(sk, rng):
    """Low row of beach shops on Viale Adriatico (as the surf shop of the photos): shopfronts towards the street (-x),
    yellow sign boards without text, a wooden terrace with lattice on the roof."""
    x0, x1, y0, y1 = 37.4, 44.4, -1.0, 12.6; W = y1 - y0
    st = dict(wallmat='PLASTER', plaster=hexc('#efe7d4', .10), damage=.12, trim=hexc('#e6dfd0', .1), band=hexc('#efe7d4', .05), frame=hexc('#e6e3da', .1),
              door=hexc('#355a6a', .2), sur=None, sh=None, plinth=.25, plinth_mat='STONE', plinth_t=hexc('#c9c1b0', .25), strings=(), shop_sur='plaster', shop_mat='PLASTER')
    fac = {0: [dict(t='shop', x=W * (k + .5) / 3, w=3.1, h=2.75, z=0, bays=3, doorbay=1, room=['cafe', 'fiori', 'cafe'][k], room_d=2.6) for k in range(3)],
           1: [dict(t='win', x=3.5, w=1.0, h=1.2, z=1.2)], 2: [dict(t='door', x=W * .3, w=1.0, h=2.2)], 3: [dict(t='win', x=3.5, w=1.0, h=1.2, z=1.2)]}
    fr = TN.building(sk, 'hull_stone_cdm_negozi', [(x0, y1), (x0, y0), (x1, y0), (x1, y1)], 4.0, st, fac, rng,
                     roof=dict(type='flat', parapet=.85, t=.25, coping=hexc('#e9e4d8', .1)), seed=81, wob=.008)
    M = fr[0][0]
    for k in range(3):
        xc = W * (k + .5) / 3
        sk.g.merge(rbox(3.4, .08, .62, .02, 'PAINTMETAL', jitter(rng, hexc('#f0c22e', .12), .03, .01), (xc, -.06, 3.42)), M)
        sk.g.merge(rbox(3.4, 1.4, .06, .02, 'FABRIC', [hexc('#2c5d7a', .2), hexc('#c8432f', .2), hexc('#2c5d7a', .2)][k], (xc, -.72, 2.95)), M @ Rx(-.12))
    lt = LATTICE; zt = 4.0                                   # wooden terrace on the roof: posts, rail, lattice panels, pergola
    for u in np.linspace(.3, W - .3, 6):
        sk.g.merge(box(.1, .1, 2.3, 'WOOD', lt, .01), M @ T(u, .25, zt + 1.15))
    sk.g.merge(box(W - .4, .1, .1, 'WOOD', lt, .01), M @ T(W / 2, .25, zt + 1.05)); sk.g.merge(box(W - .4, .1, .1, 'WOOD', lt, .01), M @ T(W / 2, .25, zt + 2.3))
    for u in np.arange(.5, W - .4, .6): sk.g.merge(box(.06, 3.0, .12, 'WOOD', lt, .008), M @ T(u, 1.75, zt + 2.42))
    for u in np.arange(.4, W - .3, .18): sk.g.merge(box(.035, .03, .9, 'WOOD', lt), M @ T(u, .25, zt + .55) @ Ry(.6 if int(u / .18) % 2 else -.6))
    sk.lights.append(light(tuple(apply(M, [[W / 2, 1.5, zt + 2.0]])[0]), 60.0, hexc('#ffd9a0')[:3], .2))

def _umbrella(g, x, y, z, rng):
    g.merge(rod([[x, y, z - .2], [x, y, z + 2.25]], .045, 'WOOD', hexc('#8a6a48', .25), 8))
    g.merge(revolve([(0, 2.02), (1.55, 2.0), (1.45, 2.08), (.5, 2.55), (0, 2.7)], 'WICKER', jitter(rng, hexc('#c7a76a', .3), .05, .01), 18), T(x, y, z))

def _boardwalk(sk, x, y0, y1, name):
    ys = np.arange(y0, y1, .32); g = Geo()
    for y in ys:
        z = float(beach_z(np.array([x]), np.array([y + .13]))[0]) + .12
        g.merge(box(1.5, .26, .04, 'WOOD', hexc('#9c7c58', .25)), T(x, y + .13, z))
    sk.g.merge(g); n = len(ys); Yb = np.linspace(y0, y1, max(2, n // 3)); Xb = np.array([x - .75, x + .75]); XX, YY = np.meshgrid(Xb, Yb, indexing='ij')
    col_mesh(sk, f'col_wood_cdm_board_{name}', grid(np.stack([XX, YY, beach_z(XX, YY) + .14], -1), 'WOOD', WHITE).facing(np.array([0, 0, 1.0])))


# ------------------------------------------------------------------ seafront and beach establishment (photos 23-29)
def _fan_palm(sk, x, y, z, h, seed, dwarf=False):
    """Young fan palm of the seafront (photos 23-26): straight fibrous trunk, a round crown of fan leaves on long stalks:
    a pleated palm and free segments with drooping tips. dwarf: a clump of three short trunks as the palms in pots of the beach establishment (photos 27-28)."""
    rng = np.random.default_rng(seed); g = Geo()
    trunks = [(0.0, 0.0, h)] if not dwarf else [(float(rng.normal(0, .1)), float(rng.normal(0, .1)), h * float(rng.uniform(.45, 1.0))) for _ in range(3)]
    for ti, (dx, dy, hh) in enumerate(trunks):
        lx, ly = rng.normal(0, .035 if not dwarf else .16, 2); top = np.array([dx + lx * hh, dy + ly * hh, hh])
        path = np.array([[dx, dy, 0.0], [dx + lx * hh * .45, dy + ly * hh * .45, hh * .5], top])
        r0 = .21 if not dwarf else .085
        g.merge(PC.wood(catmull(path, 5), np.linspace(r0 * 1.15, r0 * .85, 11), 'BARK', jitter(rng, hexc('#6f6150'), .05, .01)[:3], seed=seed + ti, sides=10, gnarl=.10, lobes=9, lobe_amp=.07, twist=3.0))
        nl = 24 if not dwarf else 12; R_ = .78 if not dwarf else .48; petiole = .62 if not dwarf else .3
        for i in range(nl):
            a = i * 2.39996 + float(rng.normal(0, .15)); pitch = float(np.interp(i, [0, nl - 1], [1.3, -.45])) + float(rng.normal(0, .12))
            dvec = np.array([math.cos(a) * math.cos(pitch), math.sin(a) * math.cos(pitch), math.sin(pitch)]); side = np.array([-math.sin(a), math.cos(a), 0.0])
            up = np.cross(side, dvec); base = top + dvec * .06; tip = base + dvec * petiole - np.array([0, 0, .06 * petiole])
            col = jitter(rng, hexc('#557a3e' if i > 3 else '#6c8f4a'), .08, .015)
            g.merge(rod([base, tip], .02 if not dwarf else .013, 'LEAF', col, 5))
            K = 20; th = np.linspace(-1.35, 1.35, K); dth = th[1] - th[0]; V = [tip]; F = []; Vt = []
            dr = lambda r: np.array([0, 0, 1.0]) * (-.55 * R_ * max(r - .4, 0) ** 2 * (1 + .5 * abs(math.sin(t_))))
            for k, t_ in enumerate(th):                    # the fused palm of the fan, pleated
                for sgn in (-.5, .5):
                    q = tip + (dvec * math.cos(t_ + sgn * dth) + side * math.sin(t_ + sgn * dth)) * R_ * .42 + up * (.03 * R_ * (1 if k % 2 else -1)); V.append(q)
            for k in range(K): F.append([0, 1 + 2 * k, 2 + 2 * k, -1])
            for k in range(K - 1): F.append([0, 2 + 2 * k, 1 + 2 * (k + 1), -1])
            for k, t_ in enumerate(th):                    # free segments with drooping tips (the spiky silhouette)
                i0 = len(V); u = lambda tt, r: tip + (dvec * math.cos(tt) + side * math.sin(tt)) * R_ * r + dr(r) + up * (.03 * R_ * (1 if k % 2 else -1))
                V += [u(t_ - .5 * dth, .42), u(t_ + .5 * dth, .42), u(t_ + .3 * dth, .72), u(t_ - .3 * dth, .72), u(t_, 1.0 + .08 * float(rng.normal()))]
                F += [[i0, i0 + 1, i0 + 2, i0 + 3], [i0 + 3, i0 + 2, i0 + 4, -1]]
            g.add(np.array(V), np.array(F), 'LEAF', np.r_[col[:3], 0.0])
    sk.g.merge(g, T(x, y, z)); col_box(sk, f'hull_wood_cdm_nocam_palm_{seed}', (x, y, z + 1.2), (.4, .4, 2.4))

def _ylamp(sk, x, y, z, name, h=9.4, power=150.0):
    """Tall seafront lamp (photos 23-24): slim grey pole, two short arms opening in a V, a flat head at each end."""
    g = Geo(); g.merge(rod([[0, 0, 0], [0, 0, 1.0]], .1, 'PAINTMETAL', POLE, 12)); g.merge(rod([[0, 0, .95], [0, 0, h]], .065, 'PAINTMETAL', POLE, 10))
    for s in (-1, 1):
        e = np.array([s * .62, 0, h + .38]); g.merge(rod([[0, 0, h - .05], e], .035, 'PAINTMETAL', POLE, 8))
        g.merge(rbox(.62, .2, .07, .03, 'PAINTMETAL', hexc('#62676b', .2), (e[0] + s * .2, 0, e[2] + .02)), Ry(-s * .18))
        g.merge(box(.48, .14, .02, 'LAMP', LAMP_T), T(e[0] + s * .2, 0, e[2] - .02) @ Ry(-s * .18))
        sk.lights.append(light((x + e[0] + s * .2, y, z + e[2] - .25), power, hexc('#ffe2b8')[:3], .25))
    sk.g.merge(g, T(x, y, z)); col_box(sk, f'hull_stone_cdm_nocam_ylamp_{name}', (x, y, z + 1.3), (.26, .26, 2.6))

def _post_fence(sk, a, b, name, zf, h=1.12, step=2.0, cross=False):
    """Wooden post-and-rail fence over uneven ground (photos 24, 28). zf(x, y) = ground height."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); n = max(1, int(round(L / step))); g = Geo(); rng = np.random.default_rng(len(name) * 7 + abs(int(a[0] * 3)))
    P = [a + (b - a) * k / n for k in range(n + 1)]; Z = [float(zf(np.array([p[0]]), np.array([p[1]]))[0]) for p in P]
    for p, zz in zip(P, Z): g.merge(rbox(.11, .11, h + .35, .015, 'WOOD', jitter(rng, FENCE_W, .06, .01), (p[0], p[1], zz + (h - .35) / 2)) , Rz(0))
    for k in range(n):
        p, q = P[k], P[k + 1]
        for zr in (h * .42, h * .9):
            d = np.r_[q - p, Z[k + 1] - Z[k]]; ln = float(np.linalg.norm(d)); c = np.r_[(p + q) / 2, (Z[k] + Z[k + 1]) / 2 + zr]
            yaw = math.atan2(d[1], d[0]); pit = math.atan2(d[2], math.hypot(d[0], d[1]))
            g.merge(rbox(ln, .05, .1, .01, 'WOOD', jitter(rng, FENCE_W, .06, .01)), T(*c) @ Rz(yaw) @ Ry(-pit))
        if cross and k % 3 == 1:
            d = np.r_[q - p, 0]; ln = float(np.linalg.norm(d)); yaw = math.atan2(d[1], d[0]); c = np.r_[(p + q) / 2, (Z[k] + Z[k + 1]) / 2 + h * .66]
            g.merge(rbox(math.hypot(ln, h * .48), .045, .08, .01, 'WOOD', FENCE_W), T(*c) @ Rz(yaw) @ Ry(-math.atan2(h * .48, ln)))
    sk.g.merge(g); col_box(sk, f'hull_wood_cdm_nocam_fence_{name}', (*(a + b) / 2, float(np.mean(Z)) + .55), (L, .14, 1.1), math.atan2(*(b - a)[::-1]))

def _net_fence(sk, a, b, name, h=1.9, z0=0.0):
    """Green shade net on a wire fence (photos 20-21)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; ang = math.atan2(d[1], d[0]); c = (a + b) / 2; g = Geo()
    nx = max(2, int(L / .5)); X, Z = np.meshgrid(np.linspace(-L / 2, L / 2, nx), np.linspace(.08, h, 5), indexing='ij')
    Y = .03 * np.sin(X * 2.1) * np.sin(Z / h * math.pi); P = np.stack([X, Y, Z], -1)
    tn = np.concatenate([np.array(NET_GREEN[:3])[None, None] * (.85 + .25 * fbm(P.reshape(-1, 3) * .8 + len(name), 2, 19).reshape(X.shape))[..., None], np.full(X.shape + (1,), .12)], -1)
    g.merge(grid(P, 'FABRIC', tn, 'arc'))
    for u in np.linspace(-L / 2 + .05, L / 2 - .05, max(2, int(L / 2.2) + 1)): g.merge(rod([[u, -.03, 0], [u, -.03, h + .04]], .03, 'PAINTMETAL', hexc('#2e3b31', .2), 6))
    sk.g.merge(g, T(c[0], c[1], z0) @ Rz(ang)); col_box(sk, f'hull_stone_cdm_nocam_net_{name}', (c[0], c[1], z0 + h / 2), (L, .1, h), ang)

def _tufts(sk, pts, seed, s=(1.1, 1.5), sz=(1.6, 2.4), pal=('#b8a06a', '#c9b37c', '#a8925e', '#d4c08a')):
    """Clumps of tall dry grass (photos 21, 24, 29): the dune tuft scaled up and tinted straw."""
    rng = np.random.default_rng(seed); pl = PC.Plant(); M_, T_ = [], []
    for p in pts:
        k = float(rng.uniform(*s)); M_.append(T(*p) @ Rz(float(rng.uniform(0, TAU))) @ S(k, k, k * float(rng.uniform(*sz))))
        T_.append(np.array(hexc(pal[int(rng.integers(len(pal)))])[:3]) * float(rng.uniform(.9, 1.06)))
    if M_: pl.put('tuft_dune', np.array(M_), np.array(T_)); add_plant(sk, pl)

def _kiosk_round(sk, x, y, z, name):
    """Small round wooden kiosk of the Lungomare degli Etruschi (photo 25): plank walls, a counter window, a flat cone roof."""
    g = Geo(); r = 1.35; n = 10
    for k in range(n):
        a0, a1 = k * TAU / n, (k + 1) * TAU / n; am = (a0 + a1) / 2; L = 2 * r * math.sin(math.pi / n)
        win = abs(math.atan2(math.sin(am + math.pi / 2), math.cos(am + math.pi / 2))) < .8
        m = T(x + r * math.cos(am), y + r * math.sin(am), z) @ Rz(am + math.pi / 2)
        if win:
            g.merge(rbox(L, .08, 1.05, .01, 'PLANKS', hexc('#9a7a56', .3), (0, 0, .52)), m); g.merge(rbox(L, .08, .45, .01, 'PLANKS', hexc('#9a7a56', .3), (0, 0, 2.2)), m)
            g.merge(rbox(L + .05, .35, .05, .01, 'WOOD', hexc('#6a5038', .3), (0, -.12, 1.08)), m)
        else: g.merge(rbox(L, .08, 2.42, .01, 'PLANKS', hexc('#9a7a56', .3), (0, 0, 1.21)), m)
    g.merge(revolve([(0, 2.42), (r + .45, 2.38), (r + .45, 2.5), (r * .3, 2.95), (0, 3.0)], 'WOOD', hexc('#5e4a36', .3), 20), T(x, y, z))
    g.merge(disc(r - .05, 'PLANKS', hexc('#8a6a48', .3), 20, 0, False), T(x, y, z + .02))
    sk.g.merge(g); col_box(sk, f'hull_wood_cdm_chiosco_{name}', (x, y, z + 1.2), (2 * r, 2 * r, 2.4))
    sk.lights.append(light((x, y - r - .3, z + 2.2), 45.0, hexc('#ffd59a')[:3], .12))

def _lido_umbrella(g, x, y, z, cols=('#1d5c9c', '#f1eee4')):
    """Fabric beach umbrella of a lido: white pole, eight panels in two colours with a scalloped hem, ribs and a valance."""
    g.merge(rod([[x, y, z - .3], [x, y, z + 2.62]], .026, 'PAINTMETAL', hexc('#f0eee8', .1), 8))
    tr = np.linspace(0, 1, 5); r = 1.18 * tr; zz = 2.60 - .44 * tr ** 1.3
    for k in range(8):
        a = (k + np.linspace(0, 1, 4)) * TAU / 8 + .2; sag = 1 - .05 * np.sin(np.linspace(0, math.pi, 4))
        R = r[None] * sag[:, None]; P = np.stack([x + np.cos(a)[:, None] * R, y + np.sin(a)[:, None] * R, z + zz[None] + 0 * R], -1)
        g.merge(grid(P, 'FABRIC', hexc(cols[k % 2], .08)).facing(np.array([0, 0, 1.0])))      # normals up: baked sky light on the top
        g.merge(rod([[x, y, z + 2.58], [x + 1.17 * math.cos(a[0]), y + 1.17 * math.sin(a[0]), z + 2.15]], .009, 'PAINTMETAL', hexc('#e8e6e0', .1), 4))
        Pv = np.stack([np.stack([x + 1.17 * np.cos(a) * sag, y + 1.17 * np.sin(a) * sag, np.full(4, z + 2.16)], -1), np.stack([x + 1.17 * np.cos(a) * sag, y + 1.17 * np.sin(a) * sag, z + 2.16 - .13 + .05 * np.sin(np.linspace(0, math.pi, 4))], -1)], 1)
        am = (k + .5) * TAU / 8 + .2; g.merge(grid(Pv, 'FABRIC', hexc(cols[(k + 1) % 2], .08)).facing(np.array([math.cos(am), math.sin(am), 0.0])))
    g.merge(revolve([(0, 2.6), (.05, 2.62), (0, 2.72)], 'PAINTMETAL', hexc('#f0eee8', .1), 8), T(x, y, z))

def _lettino(g, x, y, z, yaw, col='#1d5c9c'):
    """White lounger with coloured cloth: flat bed, raised back, four legs."""
    m = T(x, y, z) @ Rz(yaw); fr = hexc('#efeee8', .08); cl = hexc(col, .1)
    g.merge(rbox(1.36, .64, .05, .015, 'PAINTMETAL', fr, (-.26, 0, .30)), m); g.merge(rbox(1.30, .56, .03, .01, 'FABRIC', cl, (-.26, 0, .335)), m)
    mb = m @ T(.42, 0, .30) @ Ry(-.72); g.merge(rbox(.70, .64, .05, .015, 'PAINTMETAL', fr, (.35, 0, 0)), mb); g.merge(rbox(.64, .56, .03, .01, 'FABRIC', cl, (.35, 0, .035)), mb)
    for lx in (-.88, .36):
        for ly in (-.28, .28): g.merge(rod([[lx, ly, -.2], [lx, ly, .29]], .018, 'PAINTMETAL', fr, 5), m)

def _torretta(sk, x, y, z, name):
    """White lifeguard chair on four splayed legs, ladder, seat and a red umbrella."""
    g = sk.g; wt = hexc('#f2f0ea', .1); h = 1.85
    for dx in (-1, 1):
        for dy in (-1, 1): g.merge(rod([[x + dx * .62, y + dy * .62, z - .3], [x + dx * .40, y + dy * .40, z + h]], .05, 'WOODPAINT', wt, 6))
    for zz in (.55, 1.2): g.merge(rbox(.95, .06, .06, .01, 'WOODPAINT', wt, (x, y - .52 + .1 * zz, z + zz)))
    g.merge(rbox(1.0, 1.0, .07, .01, 'WOODPAINT', wt, (x, y, z + h))); g.merge(rbox(.7, .42, .06, .01, 'WOODPAINT', wt, (x, y + .1, z + h + .42)))
    g.merge(rbox(.7, .06, .55, .01, 'WOODPAINT', wt, (x, y + .33, z + h + .68)))
    for sx in (-1, 1): g.merge(rbox(.06, .5, .06, .01, 'WOODPAINT', wt, (x + sx * .35, y + .08, z + h + .7)))
    g.merge(rod([[x + .38, y + .38, z + h], [x + .38, y + .38, z + h + 1.75]], .022, 'PAINTMETAL', wt, 6))
    g.merge(revolve([(0, h + 1.5), (.95, h + 1.48), (.95, h + 1.40), (.55, h + 1.62), (0, h + 1.78)], 'FABRIC', hexc('#c8322a', .1), 16), T(x + .38, y + .38, z))
    for k in range(9): g.merge(rbox(.42, .06, .04, .01, 'WOODPAINT', wt, (x, y - .62 + .025 * k, z + .2 * k)))
    col_box(sk, f'hull_wood_cdm_nocam_{name}', (x, y, z + 1.0), (1.2, 1.2, 2.0))

def _pattino(sk, x, y, z, yaw, name):
    """Red lifeguard rowing boat on two pontoons ('pattino'), resting on the sand with its oars."""
    g = sk.g; m = T(x, y, z) @ Rz(yaw); red = hexc('#c8322a', .12); wt = hexc('#efede6', .1)
    for s_ in (-.58, .58): g.merge(rod([[-2.15, s_, .36], [-1.85, s_, .2], [1.55, s_, .2], [2.2, s_, .44]], .2, 'WOODPAINT', red, 10), m)
    for px in (-.7, .55): g.merge(rbox(.32, 1.5, .05, .01, 'WOODPAINT', wt, (px, 0, .46)), m)
    for s_ in (-1, 1): g.merge(rbox(.05, .05, .25, .01, 'PAINTMETAL', hexc('#555555', .2), (-.05, s_ * .78, .52)), m)
    for s_ in (-1, 1): g.merge(rod([[-1.2, s_ * .25, .5], [1.5, s_ * .45, .45]], .025, 'WOOD', hexc('#9c7c58', .2), 5), m)
    col_box(sk, f'hull_wood_cdm_nocam_{name}', (x, y, z + .35), (4.4, 1.6, .7), yaw)

def _stabilimento(sk, rng):
    """Beach establishment at the east end of the seafront (photos 27-29): dark packed-sand parking, a cane fence with dwarf palms
    in stone pots, a low red building, a round kiosk with a thatched roof, wooden fences down the beach, umbrellas."""
    g = sk.g; x0, x1 = 36.2, 55.3
    g.merge(rect_grid(x0, x1, LUN[3] + .1, PROM_Y1, .025, 'GRAVEL', lambda P: tint_noise(hexc('#8c8273', .45), P, .12, .35, 88, .45), .6))
    for x in np.arange(x0 + .6, x1, 2.2): g.merge(rod([[x, LUN[3] + .35, 0], [x, LUN[3] + .35, .72]], .07, 'WOOD', jitter(rng, FENCE_W, .05, .01), 8))
    _car(sk, 39.8, 55.2, 92, '#e6e6e2', 'hatch', 420); _car(sk, 43.4, 55.0, 86, '#b8322c', 'suv', 421); _car(sk, 53.4, 55.3, 90, '#9aa0a6', 'sedan', 422)
    # cane fence on posts with the entrance at the boardwalk, dwarf palms in stone pots in front of it
    gate = (BOARD_X[2] - 1.0, BOARD_X[2] + 1.0)
    for (a, b) in ((x0 + .1, gate[0]), (gate[1], x1 - .1)):
        L = b - a; c = (a + b) / 2
        X_, Z_ = np.meshgrid(np.arange(a, b + .001, .035), np.linspace(.05, 1.7, 4), indexing='ij'); P_ = np.stack([X_, np.full_like(X_, 58.85) + .012 * np.sin(X_ * 90.0), Z_], -1)
        st_ = np.random.default_rng(int(a * 10) + 700).uniform(.78, 1.12, len(X_))[:, None, None] * np.array(hexc('#ab9162')[:3])[None, None]
        g.merge(grid(P_, 'WICKER', np.concatenate([np.clip(st_ * np.ones_like(Z_)[..., None], 0, 1), np.full(Z_.shape + (1,), .35)], -1)))
        g.merge(rbox(L, .24, .30, .02, 'RENDER', hexc('#c9c3b8', .35), (c, 58.85, .10), sub=(max(2, int(L)), 1, 1)))   # low concrete base (photos 27-28)
        for zz in (.45, 1.3): g.merge(rod([[a, 58.80, zz], [b, 58.80, zz]], .02, 'WOOD', FENCE_W, 6))
        for x in np.linspace(a, b, max(2, int(L / 2.0) + 1)): g.merge(rbox(.1, .1, 1.85, .01, 'WOOD', FENCE_W, (x, 58.92, .9)))
        col_box(sk, f'hull_wood_cdm_canniccio_{int(a)}', (c, 58.85, .9), (L, .14, 1.8))
    for k, x in enumerate((38.0, 41.2, 44.4, 47.0, 51.8, 54.4)):
        g.merge(rbox(.72, .72, .62, .03, 'STONE', hexc('#cfc6b4', .3), (x, 58.15, .31), sub=(2, 2, 1)))
        g.merge(rect_grid(x - .3, x + .3, 57.85, 58.45, .6, 'SOIL', lambda P: tint_noise(hexc('#4d3d2d', .4), P, .1, 1.0, k, .4), .3))
        _fan_palm(sk, x, 58.15, .6, float(rng.uniform(.9, 1.4)), 900 + k, dwarf=True)
    # the low red building and the thatched round kiosk on the sand behind the fence
    st = dict(wallmat='PLASTER', plaster=hexc('#a8382c', .12), damage=.10, trim=hexc('#efe8da', .1), band=hexc('#a8382c', .05), frame=hexc('#efe8da', .1),
              door=hexc('#5a3a26', .25), shutter=hexc('#e9e6de', .1), rollo_t=hexc('#e9e6de', .08), sur=None, sh=None, rail='plain', plinth=.25, plinth_mat='STONE',
              plinth_t=hexc('#8f857a', .3), strings=(), step_mat='STONE', sill_mat='STONE')
    bx0_, bx1_, by0_, by1_ = 38.4, 47.4, 59.5, 63.3; W = bx1_ - bx0_
    fac = {0: [dict(t='door', x=1.6, w=1.0, h=2.15, style='panel', panels=2), dict(t='win', x=3.6, w=1.4, h=1.1, z=1.0, sh='open'), dict(t='door', x=5.8, w=1.0, h=2.15, style='panel', panels=2),
               dict(t='win', x=7.6, w=1.4, h=1.1, z=1.0, sh='open')], 1: [dict(t='win', x=1.0, w=.9, h=1.0, z=1.1), dict(t='win', x=2.8, w=.6, h=.6, z=1.6)],
           2: [dict(t='win', x=1.3, w=1.3, h=1.1, z=1.0, sh='open'), dict(t='door', x=3.4, w=1.0, h=2.15, style='panel', panels=2), dict(t='win', x=W * .5 + .6, w=2.2, h=1.3, z=.9, lit=.5),
               dict(t='door', x=7.6, w=1.0, h=2.15, style='panel', panels=2)], 3: [dict(t='win', x=1.9, w=.9, h=1.0, z=1.1)]}
    counts = {k_: len(sk.inst[k_]) if k_ in sk.inst else 0 for k_ in ('roof_tile', 'roof_ridge')}
    TN.building(sk, 'hull_stone_cdm_stabilimento', [(bx0_, by0_), (bx1_, by0_), (bx1_, by1_), (bx0_, by1_)], 2.75, st, fac, rng,
                roof=dict(type='hip', pitch=14, ov=.55, ovb=.55, eave='plain', moss=.02), seed=91, wob=.008)
    _darken_new(sk, counts, (.62, .52, .48))
    kx, ky = 52.6, 61.4
    for k in range(8):
        a = k * TAU / 8; g.merge(rod([[kx + 1.7 * math.cos(a), ky + 1.7 * math.sin(a), -.2], [kx + 1.7 * math.cos(a), ky + 1.7 * math.sin(a), 2.45]], .07, 'WOOD', hexc('#7a5e40', .3), 8))
    g.merge(revolve([(1.25, 0), (1.3, 0), (1.3, 1.08), (1.0, 1.12), (1.0, 0)], 'PLANKS', hexc('#8a6a48', .3), 20), T(kx, ky, .02))
    g.merge(revolve([(0, 2.35), (2.55, 2.3), (2.6, 2.18), (2.35, 2.45), (1.2, 3.25), (0, 3.9)], 'WICKER', hexc('#b69a64', .4), 28), T(kx, ky, 0))
    for k in range(56):
        a = k * TAU / 56 + float(rng.normal(0, .02)); g.merge(box(.16, .03, .5, 'WICKER', jitter(rng, hexc('#a98d58', .4), .05, .01)), T(kx + 2.5 * math.cos(a), ky + 2.5 * math.sin(a), 2.08) @ Rz(a + math.pi / 2) @ Rx(-.25))
    col_box(sk, 'hull_wood_cdm_chiosco_paglia', (kx, ky, 1.2), (2.6, 2.6, 2.4)); sk.lights.append(light((kx, ky, 2.1), 60.0, hexc('#ffcf8a')[:3], .15))
    # wooden fences down the beach at the two sides
    _post_fence(sk, (x0 + .1, 59.1), (x0 + .1, 67.2), 'est_o', beach_z, cross=True); _post_fence(sk, (x1 - .1, 59.1), (x1 - .1, 67.2), 'est_e', beach_z, cross=True)
    # the deck on the sea side of the building under a cane pergola, with small tables
    dz = .08; g.merge(rbox(W + .2, 1.75, .36, .02, 'WOOD', hexc('#6e5640', .3), (bx0_ + W / 2, by1_ + .86, dz - .2)))
    for xx in np.arange(bx0_ + .08, bx1_, .155): g.merge(box(.14, 1.72, .035, 'PLANKS', jitter(rng, hexc('#a5835c', .3), .06, .01)), T(xx, by1_ + .86, dz))
    col_box(sk, 'hull_wood_cdm_pedana', (bx0_ + W / 2, by1_ + .86, dz - .2), (W + .2, 1.75, .4))
    for xx in np.linspace(bx0_ + .2, bx1_ - .2, 5):
        g.merge(rbox(.12, .12, 2.35, .01, 'WOOD', hexc('#7a5e40', .3), (xx, by1_ + 1.62, dz + 1.17))); col_box(sk, f'hull_wood_cdm_pergola_{int(xx * 10)}', (xx, by1_ + 1.62, 1.2), (.16, .16, 2.4))
    g.merge(rbox(W + .3, .14, .16, .01, 'WOOD', hexc('#7a5e40', .3), (bx0_ + W / 2, by1_ + 1.62, dz + 2.38)))
    for xx in np.arange(bx0_ + .1, bx1_ + .05, .62): g.merge(rbox(.07, 1.9, .1, .01, 'WOOD', hexc('#7a5e40', .3), (xx, by1_ + .8, dz + 2.48)))
    Xc, Yc = np.meshgrid(np.arange(bx0_, bx1_ + .001, .04), np.linspace(by1_ - .05, by1_ + 1.75, 3), indexing='ij')
    cst = np.random.default_rng(77).uniform(.8, 1.12, Xc.shape[0])[:, None, None] * np.array(hexc('#b49862')[:3])[None, None]
    g.merge(grid(np.stack([Xc, Yc, dz + 2.56 + .01 * np.sin(Xc * 70.0)], -1), 'WICKER', np.concatenate([np.clip(cst * np.ones_like(Yc)[..., None], 0, 1), np.full(Yc.shape + (1,), .35)], -1)))
    for k, tx in enumerate((bx0_ + 1.6, bx0_ + 4.5, bx0_ + 7.4)):
        g.merge(rbox(.72, .72, .04, .01, 'WOOD', hexc('#c9b08a', .2), (tx, by1_ + .85, dz + .74))); g.merge(rod([[tx, by1_ + .85, dz], [tx, by1_ + .85, dz + .72]], .03, 'PAINTMETAL', hexc('#3a3a38', .2), 6))
        for sx in (-1, 1):
            cx_ = tx + sx * .62; m = T(cx_, by1_ + .85, dz) @ Rz(math.pi / 2 * (1 - sx))
            g.merge(rbox(.42, .42, .04, .01, 'WOOD', hexc('#8f6c48', .25), (0, 0, .45)), m); g.merge(rbox(.04, .42, .42, .01, 'WOOD', hexc('#8f6c48', .25), (.2, 0, .68)), m)
            for lx in (-.18, .18):
                for ly in (-.18, .18): g.merge(rod([[lx, ly, 0], [lx, ly, .44]], .015, 'PAINTMETAL', hexc('#3a3a38', .2), 4), m)
        col_box(sk, f'hull_wood_cdm_nocam_tavolo_{k}', (tx, by1_ + .85, .5), (1.6, .8, .9))
    # outdoor shower on its wooden tray by the boardwalk
    sx_, sy_ = BOARD_X[2] + 1.6, 64.6; szz = float(beach_z(np.array([sx_]), np.array([sy_]))[0])
    g.merge(rbox(1.0, 1.0, .1, .01, 'PLANKS', hexc('#9c7c58', .25), (sx_, sy_, szz + .05))); g.merge(rod([[sx_, sy_ + .4, szz], [sx_, sy_ + .4, szz + 2.25], [sx_, sy_ + .05, szz + 2.25]], .03, 'METAL', hexc('#cfd2d4', .1), 6))
    g.merge(revolve([(0, 2.14), (.12, 2.17), (.02, 2.23)], 'METAL', hexc('#cfd2d4', .1), 10), T(sx_, sy_ + .05, szz)); col_box(sk, 'hull_wood_cdm_nocam_doccia', (sx_, sy_ + .4, szz + 1.1), (.15, .15, 2.2))
    # the lido: two rows of fabric umbrellas with two white loungers each, a lifeguard chair and the red rowing boat
    for k, (ux, uy) in enumerate([(x_, y_) for y_ in (66.4, 68.6) for x_ in (38.8, 41.8, 44.8, 47.5, 51.6, 54.3)]):
        zu = float(beach_z(np.array([ux]), np.array([uy]))[0]); _lido_umbrella(g, ux, uy, zu)
        for s_ in (-1, 1): _lettino(g, ux + s_ * .62, uy - .15, float(beach_z(np.array([ux + s_ * .62]), np.array([uy]))[0]) + .02, -math.pi / 2 + float(rng.normal(0, .04)))
        col_box(sk, f'hull_wood_cdm_nocam_umb_{k}', (ux, uy, zu + 1.0), (.2, .2, 2.0))
    for nm, (tx, ty, yaw) in dict(torretta=(36.9, 69.4, 0.0)).items(): _torretta(sk, tx, ty, float(beach_z(np.array([tx]), np.array([ty]))[0]), nm)
    _pattino(sk, 46.2, 70.3, float(beach_z(np.array([46.2]), np.array([70.3]))[0]) - .05, .08, 'pattino')

# ------------------------------------------------------------------ build
def build(seed=2412):
    sk = TN.Sink(); rng = rng_(seed); g = sk.g; sk.spots = {}

    # ============ 1. ground: land lattice (grass / sand coast), beach and dune, shallow water, colliders
    xs = np.arange(-62.0, 68.01, .8); ys = np.r_[np.arange(-82.0, 58.59, .8), 58.6]; X, Y = np.meshgrid(xs, ys, indexing='ij'); Z = land_z(X, Y)
    P = np.stack([X, Y, Z], -1); D = land_sd(X, Y)
    fc = lambda A: (A[:-1, :-1] + A[1:, :-1] + A[:-1, 1:] + A[1:, 1:]) / 4
    # the coastal slope is sandy ground blended per vertex (a per-face material split showed steps); the sand material only under the water
    land = fc(Z) > SEA - .6
    tg = _ground_t(P.reshape(-1, 3)); w = smooth(.4, 2.6, D.reshape(-1))[:, None]
    tg = np.c_[tg[:, :3] * (1 - w) + np.array(SAND_DRY[:3])[None] * .92 * w, np.maximum(tg[:, 3:], .85 * w)]
    gg = grid(P, 'GROUND', tg.reshape(P.shape[:2] + (4,)), P[..., :2].reshape(-1, 2)); keep_faces(gg, land); g.merge(gg)
    gs = grid(P, 'BEACHSAND', _sand_t(P.reshape(-1, 3)).reshape(P.shape[:2] + (4,)), P[..., :2].reshape(-1, 2)); keep_faces(gs, ~land); g.merge(gs)
    sub2 = lambda n: np.unique(np.r_[np.arange(0, n, 2), n - 1]); Pc = P[sub2(P.shape[0])][:, sub2(P.shape[1])]; cg = grid(Pc, 'GROUND', WHITE); keep_faces(cg, fc(Pc[..., 2]) > SEA - .7); col_mesh(sk, 'col_grass_cdm_terra', cg)
    xb = xs; yb = np.arange(58.6, 98.01, .6); XB, YB = np.meshgrid(xb, yb, indexing='ij'); ZB = beach_z(XB, YB); PB_ = np.stack([XB, YB, ZB], -1)
    sand = grid(PB_, 'BEACHSAND', _sand_t(PB_.reshape(-1, 3)).reshape(PB_.shape[:2] + (4,)), PB_[..., :2].reshape(-1, 2))
    keep_faces(sand, np.maximum.reduce([ZB[:-1, :-1], ZB[1:, :-1], ZB[:-1, 1:], ZB[1:, 1:]]) > -4.4); g.merge(sand)
    Pbc = PB_[sub2(PB_.shape[0])][:, sub2(PB_.shape[1])]; cs = grid(Pbc, 'BEACHSAND', WHITE); keep_faces(cs, fc(Pbc[..., 2]) > SEA - .7); col_mesh(sk, 'col_sand_cdm_spiaggia', cs)
    # shallow water all round the area: to the south the planet ground rises above the sea and has no water of its own over our slope
    xw = np.arange(-64.0, 70.01, .9); yw = np.arange(-84.0, 102.01, .9); XW, YW = np.meshgrid(xw, yw, indexing='ij')
    HW = np.where(YW < 58.6, land_z(XW, YW), beach_z(XW, YW))
    fade = 1.0 - np.maximum.reduce([smooth(-56.0, -63.5, XW), smooth(62.0, 69.5, XW), smooth(96.0, 101.5, YW), smooth(-76.0, -83.5, YW)])
    PW = np.stack([XW, YW, np.full_like(XW, WATER_Z)], -1); wt = np.stack([np.clip(fade, 0, 1), np.zeros_like(fade), np.zeros_like(fade), np.clip((WATER_Z - HW) / 3.0 + .1, 0, 1)], -1)   # SEATYR: signed depth + .1
    wg = grid(PW, 'SEATYR', wt, PW[..., :2].reshape(-1, 2)); wet = HW < WATER_Z + .08; keep_faces(wg, wet[:-1, :-1] | wet[1:, :-1] | wet[:-1, 1:] | wet[1:, 1:]); g.merge(wg)

    # ============ 2. streets
    _asph(sk, GER, seed=1); _asph(sk, PEO, seed=2); _asph(sk, LIL, seed=3, tint=hexc('#55575a', .25)); _asph(sk, EUC, seed=4)
    _asph(sk, (ADR_X0, ADR_X1, R1[1] + R1[2] - .3, R2[1] - R2[2] + .3), seed=5); _asph(sk, (ADR_X0, ADR_X1, R2[1] + R2[2] - .3, R3[1] - R3[2] + .3), seed=6)
    _asph(sk, (32.4, 34.2, R1[1] + R1[2] + .4, R2[1] - R2[2] - .2), seed=7, tint=ASPH_RED); _asph(sk, (32.4, 34.2, R2[1] + R2[2] + .4, R3[1] - R3[2] - .2), seed=8, tint=ASPH_RED)
    _asph(sk, MIM, seed=9); _asph(sk, MEL, seed=10); _asph(sk, GIA, seed=11); _asph(sk, EST, seed=12); _asph(sk, LUN, seed=13)
    for i, (cx, cy, ra, ri) in enumerate((R1, R2, R3)):
        _disc(sk, cx, cy, 0.0, ra, .021, 'ASPHALT', ASPH, 20 + i)
        _kerb_ring(g, cx, cy, ri, rng)
        _disc(sk, cx, cy, 0.0, ri - .08, .30, 'GROUND', hexc('#748050', .25), 30 + i, 36)
        sk.col.append(dict(kind='hull', name=f'hull_grass_cdm_isola_{i}', pts=np.array([[cx + ri * math.cos(a), cy + ri * math.sin(a), z] for a in np.linspace(0, TAU, 16, endpoint=False) for z in (-.2, .3)])))
    # gravel turnaround at the east end of Via delle Gerbere, white road south to La Mangiatoia, gravel parking lots
    _asph(sk, (14.0, 22.0, -43.6, -36.4), z=.012, tint=hexc('#b9b09c', .35), seed=14, mat='GRAVEL')
    _asph(sk, (-2.3, 2.3, -78.6, -42.6), z=.012, tint=hexc('#d9d1be', .3), seed=15, mat='GRAVEL', step=1.2)
    _asph(sk, (46.0, 54.6, -14.0, 11.6), z=.012, tint=hexc('#bdb4a0', .35), seed=16, mat='GRAVEL')
    _asph(sk, (-30.0, -8.0, 34.2, 42.4), z=.012, tint=hexc('#c2b9a5', .35), seed=17, mat='GRAVEL')
    # markings
    _lines(sk, (ADR_X0 + .35, R1[1] + R1[2]), (ADR_X0 + .35, R2[1] - R2[2]), (60, 0)); _lines(sk, (ADR_X1 - .35, R1[1] + R1[2]), (ADR_X1 - .35, R2[1] - R2[2]), (60, 0))
    _lines(sk, (28.0, R1[1] + R1[2] + .5), (28.0, R2[1] - R2[2] - .5)); _lines(sk, (28.0, R2[1] + R2[2] + .5), (28.0, 33.4))
    _lines(sk, (ADR_X0 + .35, R2[1] + R2[2]), (ADR_X0 + .35, R3[1] - R3[2]), (60, 0)); _lines(sk, (ADR_X1 - .35, R2[1] + R2[2]), (ADR_X1 - .35, R3[1] - R3[2]), (60, 0))
    _lines(sk, (LUN[0] + 1, 48.0), (R3[0] - R3[2] - .5, 48.0)); _lines(sk, (R3[0] + R3[2] + .5, 48.0), (LUN[1] - 1, 48.0))
    _lines(sk, (LUN[0] + 1, LUN[2] + .35), (LUN[1] - 1, LUN[2] + .35), (60, 0)); _lines(sk, (LUN[0] + 1, LUN[3] - .35), (LUN[1] - 1, LUN[3] - .35), (60, 0))
    _lines(sk, (EUC[0] + 4, -8.0), (EUC[1] - 2, -8.0))
    _zebra(sk, 28.0, 25.0, 2.6, True, n=9); _zebra(sk, 17.6, -8.0, 2.6, False, n=6); _zebra(sk, 16.0, 48.0, 2.6, False, n=6)
    # raised sidewalks with kerbs
    _sidewalk(sk, (21.6, 23.4, R1[1] + R1[2] + .2, R2[1] - R2[2] - .2), rng, 'adr_w1', 'x1'); _sidewalk(sk, (21.6, 23.4, R2[1] + R2[2] + .2, GIA[2] - .2), rng, 'adr_w2', 'x1')
    _sidewalk(sk, (21.6, 23.4, GIA[3] + .2, 43.0), rng, 'adr_w3', 'x1')
    _sidewalk(sk, (34.4, 36.2, R1[1] + R1[2] + .6, R2[1] - R2[2] - .2), rng, 'adr_e1', 'x0'); _sidewalk(sk, (34.4, 36.2, R2[1] + R2[2] + .2, 43.0), rng, 'adr_e2', 'x0')
    _sidewalk(sk, (-44.3, 20.4, -5.0, -3.4), rng, 'euc_n', 'y0')
    _sidewalk(sk, (LUN[0], 21.6, 43.0, 44.8), rng, 'lun_s1', 'y1'); _sidewalk(sk, (34.4, LUN[1], 43.0, 44.8), rng, 'lun_s2', 'y1')
    # seafront (photos 23-24): on one raised base a verge with round bushes, the cycle path and the wide light-concrete promenade with
    # round beds of young fan palms, concrete block seats and tall double lamps; towards the sea nothing high: dry grass, a wooden fence
    bx0, bx1 = LUN[0], PROM_X1
    g.merge(rbox(bx1 - bx0, PROM_Y1 - LUN[3], Z_SW + .02, .01, 'STONE', hexc('#b8b2a6', .3), ((bx0 + bx1) / 2, (LUN[3] + PROM_Y1) / 2, (Z_SW - .02) / 2 - .005), sub=(int((bx1 - bx0) / 1.5), 5, 1)))
    _kerb_line(g, (bx0, LUN[3]), (bx1, LUN[3]), rng, Z_SW + .03); _kerb_line(g, (bx1, LUN[3]), (bx1, PROM_Y1), rng, Z_SW + .03)
    g.merge(rect_grid(bx0, bx1, LUN[3] + .1, 52.2, Z_SW + .006, 'GROUND', lambda P: tint_noise(hexc('#76804c', .25), P, .1, .5, 63, .25), .5))
    for i, x in enumerate(np.arange(bx0 + .9, bx1 - .5, 1.3)):          # the dense low hedge between the road and the cycle path (photos 24-25)
        if (i % 9) != 8: add_plant(sk, PSH.boxwood(seed=800 + i, r=float(rng.uniform(.52, .7)), shape='ball'), T(x + float(rng.normal(0, .12)), 51.72 + float(rng.normal(0, .06)), Z_SW))
    g.merge(rect_grid(bx0, bx1, 52.3, 53.5, Z_SW + .004, 'ASPHALT', lambda P: tint_noise(hexc('#55575a', .2), P, .08, .25, 61, .18), 1.0))
    _lines(sk, (bx0 + .5, 52.9), (bx1 - .5, 52.9), (1.2, 1.0), .1, Z_SW + .012)
    for yk in (52.25, 53.55): _kerb_line(g, (bx0, yk), (bx1, yk), rng, .06, .1, Z_SW - .03, tint=hexc('#cfc9bd', .2))
    g.merge(rect_grid(bx0 + .02, bx1 - .02, PROM_Y0, PROM_Y1 - .02, Z_SW + .012, 'RENDER', lambda P: tint_noise(CONC, P, .05, .2, 65, .3), .8))
    for x in np.arange(bx0 + 3.0, bx1, 3.0): g.merge(box(.025, PROM_Y1 - PROM_Y0, .004, 'STONEFINE', hexc('#a8a296', .4)), T(x, (PROM_Y0 + PROM_Y1) / 2, Z_SW + .013))
    g.merge(box(bx1 - bx0, .025, .004, 'STONEFINE', hexc('#a8a296', .4)), T((bx0 + bx1) / 2, (PROM_Y0 + PROM_Y1) / 2 + .4, Z_SW + .013))
    g.merge(rbox(bx1 - bx0, .3, .2, .02, 'STONEFINE', hexc('#c9c3b7', .3), ((bx0 + bx1) / 2, PROM_Y1 - .12, Z_SW - .08)))
    col_mesh(sk, 'col_stone_cdm_lungomare', rect_grid(bx0, bx1, LUN[3], PROM_Y1, Z_SW + .01, 'STONE', lambda P: np.tile([1, 1, 1, 0.0], (len(P), 1)), 1.8))
    for i, x in enumerate(np.arange(bx0 + 5.0, bx1 - 2.0, 10.5)):
        if min(abs(x - b) for b in BOARD_X) < 2.4: x += 3.2
        _kerb_ring(g, x, 57.3, .95, rng, Z_SW + .1, .14, -.02, tint=CONC)
        _disc(sk, x, 57.3, 0.0, .9, Z_SW + .03, 'SOIL', hexc('#5d4a36', .4), 70 + i, 20)
        add_plant(sk, PLP.ground_scatter(np.array([[x + .55 * math.cos(a), 57.3 + .55 * math.sin(a), Z_SW + .03] for a in np.linspace(0, TAU, 9, endpoint=False)]), seed=90 + i, mix='grass', scale=1.4))
        for j, a in enumerate(np.linspace(0, TAU, 5, endpoint=False) + i):                  # low green shrubs in the bed (photo 23)
            add_plant(sk, PSH.boxwood(seed=860 + 7 * i + j, r=float(rng.uniform(.2, .3)), shape='ball'), T(x + .56 * math.cos(a), 57.3 + .56 * math.sin(a), Z_SW + .03))
        _fan_palm(sk, x, 57.3, Z_SW + .03, float(rng.uniform(2.6, 3.8)), 300 + i)
        bx_ = x + 5.2
        if bx_ < bx1 - 2 and min(abs(bx_ - b) for b in BOARD_X) > 2.6:
            g.merge(rbox(2.6, .64, .46, .03, 'RENDER', jitter(rng, CONC, .03, .01), (bx_, 57.4, Z_SW + .23), sub=(3, 1, 1)))
            col_box(sk, f'hull_stone_cdm_seduta_{i}', (bx_, 57.4, Z_SW + .23), (2.6, .64, .46))
    for i, x in enumerate(np.arange(bx0 + 2.0, bx1, 15.5)): _ylamp(sk, x, 53.95, Z_SW, f'p{i}')
    for i, x in enumerate(np.arange(bx0 + 3.1, bx1, 15.5)):              # black litter bins on a post by the lamps (photo 24)
        g.merge(rod([[x, 54.05, Z_SW], [x, 54.05, Z_SW + .95]], .03, 'PAINTMETAL', hexc('#2c2d2e', .2), 6))
        g.merge(revolve([(0, .38), (.2, .38), (.21, .45), (.21, .92), (.19, .95), (.0, .95)], 'PAINTMETAL', hexc('#252627', .25), 14), T(x, 54.3, Z_SW))
        col_box(sk, f'hull_stone_cdm_nocam_cestino_{i}', (x, 54.2, Z_SW + .5), (.45, .55, 1.0))
    # the sea side: dry grass and yellow flowers, the wooden fence with its openings, a red flag
    gaps = [(x, 1.9) for x in BOARD_X[:2]]; segs = [[bx0 + .3, bx1]]
    for gc, gw in gaps:
        segs = [s_ for a_, b_ in segs for s_ in (([[a_, gc - gw / 2], [gc + gw / 2, b_]]) if a_ < gc < b_ else [[a_, b_]])]
    for i, (a_, b_) in enumerate(segs): _post_fence(sk, (a_, 59.05), (b_, 59.05), f'mare_{i}', beach_z, cross=True)
    g.merge(rod([[21.0, 58.0, Z_SW], [21.0, 58.0, Z_SW + 6.6]], .045, 'PAINTMETAL', hexc('#d8d8d2', .15), 10))
    Xf, Zf = np.meshgrid(np.linspace(0, 1.3, 9), np.linspace(0, .85, 5), indexing='ij'); Pf = np.stack([.05 + Xf, .12 * np.sin(Xf * 3.2) * (Xf / 1.3), Zf], -1)
    g.merge(grid(Pf, 'FABRIC', hexc('#c4262a', .1)), T(21.0, 58.0, Z_SW + 5.65) @ Rz(.5))
    col_box(sk, 'hull_stone_cdm_nocam_bandiera', (21.0, 58.0, Z_SW + 1.2), (.15, .15, 2.4))
    # Lungomare lamps on the south sidewalk, barriers at the two ends of the road
    bx1 = LUN[1]
    for i, x in enumerate(np.arange(bx0 + 6.0, bx1 - 3.0, 17.0)):
        if abs(x - 28) < 7: continue
        _lamp(sk, x, 43.5, Z_SW, math.pi / 2, f'lun{i}', h=7.4, reach=1.5)
    for x in (bx0 + .3, bx1 - .3):
        g.merge(rbox(.5, LUN[3] - LUN[2] + 1.6, .82, .06, 'STONE', hexc('#d6d1c6', .2), (x, 48.0, .41), sub=(1, 6, 1)))
        for k in range(4): g.merge(box(.52, .3, .1, 'PAINTMETAL', hexc('#c43a2e', .15)), T(x, 45.4 + k * 1.8, .62))
        col_box(sk, f'hull_stone_cdm_new_jersey_{int(x)}', (x, 48.0, .45), (.5, LUN[3] - LUN[2] + 1.6, .9))

    # ============ 3. condominiums of Via delle Gerbere (the photo with the heart: casa nostra = C2)
    BLK = [('c1', -39.0, -28.0, -34.0, -25.5, 11), ('casa', *HOME, 12), ('c3', -3.8, 8.2, -34.0, -25.5, 13),
           ('c4', -39.0, -28.4, -21.0, -12.6, 14), ('c5', -26.4, -15.4, -21.0, -12.6, 15), ('c6', -13.4, -2.4, -21.0, -12.6, 16)]
    for nm, x0, x1, y0, y1, sd in BLK:
        _condo(sk, f'hull_stone_cdm_{nm}', x0, x1, y0, y1, rng, sd, home=(nm == 'casa'))
    # carports in front of C1 and beside the house, a small brick garage, the paved forecourt of their door
    fx0, fx1 = HOME_DOOR_X - 1.6, HOME_DOOR_X + 1.6
    _carport(sk, -39.4, -23.4, -37.2, -34.15, rng, 'a'); _carport(sk, -23.1, fx0 - .45, -37.2, -34.15, rng, 'h1', 1); _carport(sk, fx1 + .38, -12.0, -37.2, -34.15, rng, 'h2', 1)
    _carport(sk, -11.7, -7.5, -37.2, -30.0, rng, 'b', 1); _carport(sk, 1.6, 7.8, -37.2, -34.15, rng, 'c')
    # green shade nets in front of the ground floors, behind the carports (photos 20-21)
    for nm, a_, b_ in (('c1', -39.0, -28.4), ('h1', -23.0, fx0 - .3), ('h2', fx1 + .3, -12.0), ('c3', -3.8, 8.2)): _net_fence(sk, (a_, -34.5), (b_, -34.5), nm)
    TN.building(sk, 'hull_stone_cdm_garage', [(-7.2, -33.6), (-4.2, -33.6), (-4.2, -28.4), (-7.2, -28.4)], 2.5, dict(ST_CONDO, strings=(), plinth=.3),
                {0: [dict(t='door', x=1.5, w=2.2, h=2.05, style='wood', panels=4, door=hexc('#5a4030', .3))], 1: [], 2: [], 3: []}, rng,
                roof=dict(type='hip', pitch=18, ov=.35, ovb=.35, eave='plain'), seed=21, wob=.004)
    g.merge(rect_grid(fx0, fx1, -37.35, -34.02, .05, 'STONEFINE', lambda P: tint_noise(hexc('#9b968c', .4), P, .14, .6, 71, .4), .5))
    _kerb_line(g, (fx0 - .3, -37.45), (fx1 + .3, -37.45), rng, .1, .24, -.02)
    for x in (fx0 - .16, fx1 + .16): _wall(sk, (x, -37.3), (x, -34.05), 1.05, rng, f'casa_{int(x * 10)}', t=.3, tint=hexc('#e9e5dc', .75), mat='RENDER')   # peeling white low walls
    g.merge(PP.terracotta_pot('bowl', .32, 5), T(fx0 - .16, -36.2, 1.03)); add_plant(sk, PLP.geranium_box(.42, 77, ['#c42632', '#d63a48'], density=1.1, cascade=.7), T(fx0 - .16, -36.2, 1.3))
    g.merge(PP.terracotta_pot('bowl', .26, 6), T(fx1 + .16, -36.5, 1.08)); add_plant(sk, PLP.agave_or_aloe(78, 'aloe', .26), T(fx1 + .16, -36.5, 1.3))
    g.merge(PP.planter_box(.7, 9, depth=.3, height=.26, tone='#d9d4c8'), T(fx0 - .16, -35.2, 1.08) @ Rz(math.pi / 2)); add_plant(sk, PLP.geranium_box(.62, 80, ['#c42632', '#d63a48'], density=1.2, cascade=.6), T(fx0 - .16, -35.2, 1.34) @ Rz(math.pi / 2))
    g.merge(PP.terracotta_pot('classic', .45, 7), T(HOME_DOOR_X + 1.2, -34.45, .05)); add_plant(sk, PLP.geranium_box(.32, 79, ['#c42632'], density=1.0, cascade=.4), T(HOME_DOOR_X + 1.2, -34.45, .45))
    g.merge(rbox(.15, .03, .30, .01, 'PAINTMETAL', hexc('#b4b7b9', .15), (HOME_DOOR_X + 1.02, -34.035, 1.38)))          # intercom plate by the door (no names)
    for k in range(4): g.merge(rbox(.07, .012, .04, .005, 'PAINTMETAL', hexc('#3a3b3c', .2), (HOME_DOOR_X + 1.02, -34.055, 1.30 + .055 * k)))
    # street life of Via delle Gerbere and Via delle Peonie: drain grates at the kerbs, grass in the joints of the kerbs
    for x in np.arange(GER[0] + 4.0, GER[1] - 1.0, 10.5):
        for y in (GER[2] + .2, GER[3] - .2): g.merge(box(.56, .34, .014, 'IRON', hexc('#2e2c29', .45)), T(x, y, .022))
    for y in np.arange(PEO[2] + 4.0, PEO[3] - 1.0, 10.5):
        for x in (PEO[0] + .2, PEO[1] - .2): g.merge(box(.34, .56, .014, 'IRON', hexc('#2e2c29', .45)), T(x, y, .022))
    rw = np.random.default_rng(431); kp = [[x, y + float(rw.normal(0, .04)), .02] for y in (GER[2] + .08, GER[3] - .08) for x in rw.uniform(GER[0] + 1, GER[1] - 1, 26)]
    kp += [[x + float(rw.normal(0, .04)), y, .02] for x in (PEO[0] + .08, PEO[1] - .08) for y in rw.uniform(PEO[2] + 1, PEO[3] - 1, 14)]
    add_plant(sk, PLP.ground_scatter(np.array(kp), seed=432, mix='grass', scale=.75))
    g.merge(PB.bicycle(31, lean=.2, color='#2b3a4e'), T(fx0 + .45, -35.0, .05) @ Rz(-math.pi / 2))
    g.merge(PB.bicycle(32, lean=0.0, color='#d9d2bf'), T(fx0 + 1.0, -35.5, .05) @ Rz(-math.pi / 2 + .15))
    for k in range(2): g.merge(rbox(.55, .38, .3, .01, 'WOOD', hexc('#a07a50', .4), (-22.4 + k * .1, -34.95, .15 + k * .3)), Rz(0))
    sk.lights.append(light((HOME_DOOR_X, -34.35, 2.75), 40.0, hexc('#ffd59a')[:3], .08))
    g.merge(rbox(.22, .12, .16, .03, 'LAMP', hexc('#ffe7c0', 1.1), (HOME_DOOR_X, -34.08, 2.78)))
    sk.spots['casa'] = (HOME_DOOR_X, -38.6, 0.0)
    # low white kerbs/walls of the block on the streets, hedges on Via delle Peonie and Via degli Eucalipti
    _kerb_line(g, (-39.6, -37.4), (fx0 - .3, -37.4), rng, .1, .2, -.02); _kerb_line(g, (fx1 + .3, -37.4), (9.0, -37.4), rng, .1, .2, -.02)
    _wall(sk, (-39.45, -37.2), (-39.45, -25.2), .9, rng, 'peo_s'); _wall(sk, (-39.45, -21.2), (-39.45, -11.4), .9, rng, 'peo_n')
    _wall(sk, (-39.6, -11.3), (9.2, -11.3), .8, rng, 'euc_s'); _hedge(sk, -39.4, 9.0, -12.2, -11.5, .0, 1.85, rng, 500)
    _hedge(sk, -46.4, -45.2, -42.6, -5.6, .0, 2.1, rng, 520)
    _lamp(sk, -24.6, -37.0, .03, -math.pi / 2, 'ger1', h=6.8, reach=1.2, power=130); _lamp(sk, 9.0, -37.0, .03, -math.pi / 2, 'ger2', h=6.8, reach=1.2, power=130)
    _lamp(sk, -44.8, -24.0, 0.0, 0.0, 'peo', h=6.8, reach=1.2, power=130)
    # the field across Via delle Gerbere (dry grass, a few cars on the verge as in the photo), the gravel turnaround
    _car(sk, -33.0, -43.7, 180, '#2c3440', 'hatch', 401); _car(sk, -27.4, -43.7, 180, '#1f2226', 'sedan', 402); _car(sk, -9.6, -35.7, 180, '#b8bcc0', 'hatch', 403)
    _car(sk, -14.1, -35.75, 0, '#6d7378', 'hatch', 413)

    # ============ 4. Via degli Eucalipti, the north side: two condominiums, a field with pines
    _condo(sk, 'hull_stone_cdm_rosa', 4.5, 15.5, 0.2, 9.4, rng, 17, floors=4, style=dict(wallmat='PLASTER', plaster=hexc('#e7b2a2', .1), damage=.12))
    _condo(sk, 'hull_stone_cdm_arancio', -8.0, 2.6, 0.2, 9.0, rng, 18, floors=3, style=dict(wallmat='PLASTER', plaster=hexc('#e9b27c', .1), damage=.12))
    for i, (x, y, h) in enumerate(((-38.0, 3.0, 10.4), (-27.5, 7.4, 11.2), (-17.0, 2.2, 9.6), (20.0, .2, 10.8), (20.0, 11.4, 9.8))):
        _pine(sk, x, y, 600 + i, h)
    for i, x in enumerate((-36.0, -20.0, -4.0, 12.0)): _lamp(sk, x, -4.0, Z_SW, -math.pi / 2, f'euc{i}', h=7.0, reach=1.4)
    _car(sk, -30.0, -5.95, 0, '#7a1f22', 'hatch', 404); _car(sk, -9.0, -5.95, 0, '#e0ded6', 'suv', 405); _car(sk, 13.5, -5.95, 0, '#3b4a5c', 'sedan', 406)

    # ============ 5. Viale Adriatico: islands, median with oleanders and signs, lamps, pines, oleander hedge, shops
    _sign(sk, R1[0], R1[1], .3, math.pi / 2, 'round'); _sign(sk, R2[0], R2[1], .3, math.pi / 2, 'round')
    for k in range(3): a = k * TAU / 3 + .4; add_plant(sk, PSH.oleander(seed=40 + k, h=1.5, color=['#e58fae', '#f2efe8', '#d6406a'][k]), T(R2[0] + 1.3 * math.cos(a), R2[1] + 1.3 * math.sin(a), .3))
    _fan_palm(sk, R3[0], R3[1], .3, 4.4, 330)                     # the palm of the roundabout (photo 25)
    my0, my1 = 33.6, 40.6
    g.merge(rbox(2.0, my1 - my0, .2, .08, 'STONE', KERB, (28.0, (my0 + my1) / 2, .1), sub=(1, 6, 1)))
    g.merge(rect_grid(27.15, 28.85, my0 + .15, my1 - .15, .21, 'GROUND', lambda P: tint_noise(hexc('#6f7a4a', .25), P, .1, .5, 9, .25), .5))
    for k, y in enumerate((35.0, 37.4, 39.4)): add_plant(sk, PSH.oleander(seed=50 + k, h=1.7, color=['#e58fae', '#f2efe8', '#e58fae'][k]), T(28.0, y, .2))
    _sign(sk, 28.0, my1 - .3, .2, 0.0, 'right'); _sign(sk, 28.0, my0 + .3, .2, math.pi, 'noentry')
    col_box(sk, 'hull_stone_cdm_spartitraffico', (28.0, (my0 + my1) / 2, .3), (2.0, my1 - my0, .6))
    _lamp(sk, 28.0, (my0 + my1) / 2, .2, 0.0, 'adr_m', h=8.6, arms=2, reach=2.4, power=170)
    for i, y in enumerate((3.0, 26.0)): _lamp(sk, 22.0, y, Z_SW, 0.0, f'adr_w{i}', h=8.0, reach=1.9)
    for i, y in enumerate((8.0, 30.0)): _lamp(sk, 35.8, y, Z_SW, math.pi, f'adr_e{i}', h=8.0, reach=1.9)
    _hedge(sk, 20.2, 21.3, R1[1] + R1[2] + 2.5, R2[1] - R2[2] - 1.0, .0, 1.7, rng, 540)
    _shops(sk, rng)
    _car(sk, 48.5, -6.0, 90, '#5f6670', 'suv', 407); _car(sk, 52.0, 2.5, 90, '#a62a2a', 'hatch', 408)

    # ============ 6. villas on the streets to the sea
    vi = 0
    for cx in (-34.0, -22.0, -10.0, 2.0, 14.0):              # between the street of R2 (Mimose) and the next one, fronts south
        _villa(sk, f'hull_stone_cdm_villa_{vi}', cx, 23.85, 8.0, 5.5, rng, 100 + vi, -1); _garden_wall(sk, cx - 5.8, cx + 5.8, 19.25, rng, f'v{vi}', gates=((cx, 1.2), (cx + 3.6, 2.6)))
        add_plant(sk, (PT2.cypress(seed=700 + vi, h=6.5) if vi % 2 else PSH.oleander(seed=710 + vi, h=1.9)), T(cx - 4.6, 20.4, 0)); vi += 1
    for k, cx in enumerate((2.0, 14.0)):                     # on the Lungomare, fronts to the sea with striped awnings (photo 24)
        _villa(sk, f'hull_stone_cdm_villa_{vi}', cx, 37.6, 8.0, 5.6, rng, 100 + vi, 1, awn=('#d9822b', '#3f7a5a')[k]); _garden_wall(sk, cx - 5.8, cx + 5.8, 42.6, rng, f'v{vi}', gates=((cx, 1.2),))
        _fan_palm(sk, cx + 4.4, 41.2, 0.0, 3.6, 720 + vi); vi += 1
    for cx in (41.5, 50.5):                                  # east of Viale Adriatico, two rows
        _villa(sk, f'hull_stone_cdm_villa_{vi}', cx, 24.4, 8.0, 5.6, rng, 100 + vi, -1); _garden_wall(sk, cx - 4.4, cx + 4.4, 19.25, rng, f'v{vi}', gates=((cx, 1.2),)); vi += 1
        _villa(sk, f'hull_stone_cdm_villa_{vi}', cx, 37.6, 8.0, 5.6, rng, 100 + vi, 1, awn='#2f6a9a' if cx < 45 else '#c0452f'); _garden_wall(sk, cx - 4.4, cx + 4.4, 42.6, rng, f'v{vi}', gates=((cx, 1.2),))
        add_plant(sk, PSH.oleander(seed=730 + vi, h=2.0, color='#f2efe8'), T(cx - 3.2, 41.4, 0)); vi += 1
    for x in (-28.0, -16.0, -4.0, 8.0): _hedge(sk, x - .5, x + .5, 20.0, 27.0, 0.0, 1.8, rng, 560 + int(x) + 40)
    _hedge(sk, 46.0, 46.9, 20.0, 41.8, 0.0, 1.8, rng, 600)
    _car(sk, -24.0, 38.0, 90, '#2d5a7a', 'hatch', 409); _car(sk, -18.5, 38.3, 90, '#d8d6cf', 'sedan', 410); _car(sk, -12.0, 37.6, 95, '#4a4f55', 'suv', 411)
    _car(sk, 6.0, 45.8, 0, '#c9c3b4', 'hatch', 412)
    for i, (x, y, h) in enumerate(((-40.0, 37.5, 10.2), (-34.0, 40.6, 9.4))): _pine(sk, x, y, 620 + i, h)

    # ============ 7. pinewood south-east, fields with dry grass (tufts), dune grass, boardwalks, beach bars, kiosk
    for i, (x, y, h) in enumerate(((22.0, -24.0, 10.6), (31.0, -30.5, 11.4), (41.0, -22.0, 10.0), (48.0, -34.0, 10.8), (36.0, -44.0, 9.6), (26.5, -48.5, 10.2), (44.0, -48.0, 9.8))):
        _pine(sk, x, y, 640 + i, h)
    tuft_pts = []; tall = []; flowers = []
    def scatter(n, x0, x1, y0, y1, ok=lambda x, y: True, zf=land_z, out=None):
        k = 0; out = tuft_pts if out is None else out
        while k < n:
            x, y = float(rng.uniform(x0, x1)), float(rng.uniform(y0, y1))
            if not ok(x, y): continue
            out.append((x, y, float(zf(np.array([x]), np.array([y]))[0]))); k += 1
    # tall dry grass in the fields (photos 21, 29): across Via delle Gerbere, by Via degli Eucalipti, the pinewood
    scatter(520, -48.0, 20.0, -52.5, -43.9, lambda x, y: abs(x) > 2.8 and not (-35.5 < x < -25.0 and y > -45.2), out=tall)
    scatter(50, -6.0, 6.0, -76.0, -54.0, lambda x, y: abs(x) > 2.8)
    scatter(260, -44.0, -9.0, -2.6, 12.4, lambda x, y: min(math.hypot(x - a, y - b) for a, b in ((-38, 3), (-27.5, 7.4), (-17, 2.2))) > 1.2, out=tall)
    scatter(90, -44.0, -31.0, 33.6, 42.4, out=tall)
    scatter(380, 14.0, 54.0, -52.0, -13.8, lambda x, y: not (14 < x < 22.6 and y > -44.2) and land_sd(np.array([x]), np.array([y]))[0] < -1.0, out=tall)
    _tufts(sk, tall, 78)
    # the strip of dry grass and yellow flowers between the promenade and the dark sand (photos 24-26), dune grass lower down
    near_board = lambda x: min(abs(x - b) for b in BOARD_X) < 1.2
    scatter(420, -49.0, PROM_X1, 59.25, 61.2, lambda x, y: not near_board(x) and math.hypot(x + 26.0, y - 60.4) > 1.9, zf=beach_z, out=flowers)
    _tufts(sk, flowers[:260], 79, s=(.9, 1.2), sz=(1.0, 1.5))
    add_plant(sk, PLP.ground_scatter(np.array(flowers[260:]), seed=81, mix=[('grass_b', .4), ('weed_dandelion', .6)], scale=1.5))
    scatter(140, -49.0, 35.0, 61.2, 63.4, lambda x, y: not near_board(x), zf=beach_z)
    add_plant(sk, PCAN.dune_grass_scatter(np.array(tuft_pts), seed=77))
    for i, x in enumerate(BOARD_X): _boardwalk(sk, x, 58.95, 68.0 if i == 2 else 64.6, f'{i}')
    _kiosk_round(sk, -26.0, 60.4, float(beach_z(np.array([-26.0]), np.array([60.4]))[0]) + .05, 'etruschi')
    _stabilimento(sk, rng)

    sk.spots.update(gerbere=(-30.0, -40.0, 0.0), peonie=(-42.0, -24.0, 0.0), eucalipti=(-10.0, -8.0, 0.0), adriatico=(28.0, 4.0, 0.0),
                    lungomare=(10.0, 55.6, Z_SW), spiaggia=(28.0, 63.4, SPOT_SPIAGGIA_Z))
    return sk
