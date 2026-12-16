# -*- coding: utf-8 -*-
"""Map of the whole planet: where every area lives, its local frame, its own sun, the reserved places, the links.
Single source of truth for the terrain (planet.py), the builders (build_planet.py, build_corralejo.py) and the engine
(exported as public/world/planet.json). See docs/PLANET_LAYOUT.md.

Coordinates
- planet: centre at origin, Blender Z up, the piazza at the north pole (+Z). R = 90 m.
- pole chart: azimuthal-equidistant map around the pole, (x east, y north) in arc metres (= the piazza local frame,
  core.bend). Used for placing areas, roads, cameras and teleports (exact at the pole, singular only at the antipode, 283 m).
- area local frame: each area is authored FLAT around its own origin, x east / y north of the area, z up. It is bent
  around the area origin exactly like the piazza around the pole (core.bend), then carried to its place on the planet by
  the rotation that moves the pole there along the great circle (same rule as core.bend_frame / three.js tangentQuaternion)
  and turned by `yaw` (degrees, counter-clockwise seen from above) about the local up.
"""
import math
import numpy as np
from .core import unit, bend

R = 90.0
SEA = -1.6                                   # same as planet.SEA (kept here to avoid an import cycle)

# ------------------------------------------------------------------ geometry helpers
def chart_dir(x, y):
    """Pole chart (arc metres) -> unit direction."""
    return unit(bend(np.array([[x, y, 0.0]], float), R))[0]

def chart_of(D):
    """Unit directions (n,3) -> pole chart (n,2)."""
    D = np.atleast_2d(np.asarray(D, float)); s = np.arccos(np.clip(D[:, 2], -1, 1)) * R; h = np.hypot(D[:, 0], D[:, 1]); k = np.where(h > 1e-12, s / np.maximum(h, 1e-12), 0.0)
    return np.c_[D[:, 0] * k, D[:, 1] * k]

def transport(c):
    """3x3 rotation taking +Z to the unit vector c along the great circle (as core.bend_frame)."""
    c = unit(np.asarray(c, float)); d = math.hypot(c[0], c[1])
    if d < 1e-12: return np.eye(3)
    th = math.atan2(d, c[2]); ax = np.array([-c[1], c[0], 0.0]) / d; x, y, z = ax; co, si = math.cos(th), math.sin(th)
    return np.array([[co + x * x * (1 - co), x * y * (1 - co) - z * si, x * z * (1 - co) + y * si], [y * x * (1 - co) + z * si, co + y * y * (1 - co), y * z * (1 - co) - x * si], [z * x * (1 - co) - y * si, z * y * (1 - co) + x * si, co + z * z * (1 - co)]])

def rotz(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

def local_dir(el, az):
    """Direction from elevation and compass azimuth (degrees, 0 = local north, 90 = local east)."""
    e, a = math.radians(el), math.radians(az); return np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])

class Frame:
    """Local frame of an area: origin at pole-chart (x, y), turned by yaw degrees."""
    def __init__(s, x, y, yaw=0.0):
        s.x, s.y, s.yaw = float(x), float(y), float(yaw); s.c = chart_dir(x, y); s.Q = transport(s.c); s.Rz = rotz(yaw); s.M = s.Q @ s.Rz
    def to_planet(s, P):
        """Local points (n,3) (flat, metres) -> planet coordinates."""
        P = np.atleast_2d(np.asarray(P, float)); return bend(P @ s.Rz.T, R) @ s.Q.T
    def vec(s, v):
        """Local direction -> planet direction (exact at the area origin)."""
        return s.M @ np.asarray(v, float)
    def local_of(s, D):
        """Unit directions (n,3) -> local flat (x, y) in arc metres."""
        L = chart_of(np.atleast_2d(D) @ s.Q); return L @ s.Rz[:2, :2]          # inverse yaw: (Rz^T applied) == row-vector @ Rz
    def chart(s, xy):
        """Local (x, y) -> pole chart (x, y): for cameras, teleports, roads."""
        xy = np.atleast_2d(np.asarray(xy, float)); return chart_of(unit(s.to_planet(np.c_[xy, np.zeros(len(xy))])))
    def frame4(s, x, y, z=0.0, heading=0.0):
        """4x4 placement (planet coords) of a local point, x axis east, y north, z up, turned by heading (deg, CCW)."""
        o = s.to_planet([[x, y, z]])[0]; up = unit(o); n = s.to_planet([[x, y + .01, z]])[0] - o; n = unit(n - up * (n @ up)); e = np.cross(n, up)
        m = np.eye(4); m[:3, :3] = np.c_[e, n, up] @ rotz(heading); m[:3, 3] = o; return m

def smooth(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def poly_sd(P, poly):
    """Signed distance (metres) of points (n,2) to a closed polygon (m,2): positive inside."""
    P = np.atleast_2d(P); q = np.asarray(poly, float); a = q; b = np.roll(q, -1, 0); d = np.full(len(P), np.inf); inside = np.zeros(len(P), bool)
    for (ax, ay), (bx, by) in zip(a, b):
        ex, ey = bx - ax, by - ay; wx, wy = P[:, 0] - ax, P[:, 1] - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(wx - t * ex, wy - t * ey))
        c = ((ay > P[:, 1]) != (by > P[:, 1])) & (P[:, 0] < (bx - ax) * (P[:, 1] - ay) / (by - ay + 1e-12) + ax); inside ^= c
    return np.where(inside, d, -d)

def poly_dist(P, line):
    """Distance of points (n,2) to an open polyline (m,2)."""
    P = np.atleast_2d(P); q = np.asarray(line, float); d = np.full(len(P), np.inf)
    for a, b in zip(q[:-1], q[1:]):
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * ab, axis=1))
    return d

def arc_to(D, c):
    """Arc distance (metres) from unit directions D (n,3) to the unit vector c."""
    return np.arccos(np.clip(np.atleast_2d(D) @ c, -1, 1)) * R

# ------------------------------------------------------------------ the areas
# Piazza: the approved vertical slice, at the pole. Its sun and moon are the ones it was approved with (do not change).
PIAZZA_SUN = unit(np.array([-.82, -.36, .455]))                  # = build_piazza.SUN
PIAZZA_MOON = unit(np.array([0.45, 0.6, 0.66]))                  # = atmosphere.ts uMoonDir (0.45, 0.66, -0.6) in three.js axes

# Corralejo: an island (Fuerteventura) east of the piazza, joined to the main land by a sandy isthmus that carries the
# dune road. Local north = the real north of Corralejo = away from the piazza; the dune road comes in from the south.
CORR_AZ = -75.0                                                  # bearing of its origin seen from the pole (chart angle): the south road
CORR_S = 140.0                                                   # arc distance of its origin from the pole
CORR = Frame(CORR_S * math.cos(math.radians(CORR_AZ)), CORR_S * math.sin(math.radians(CORR_AZ)), CORR_AZ - 90.0)

# Four reserved places for later scenes (shopping centre, the pizzeria where they fell in love, two more): 40 x 40 m,
# flat, at the ground level of the piazza, each at the end of one of the white roads that leave the piazza.
# Their local south faces the piazza (where the road arrives).
RES = [('riserva_1', 95.0, 112.0), ('riserva_2', 150.0, 112.0), ('riserva_3', 200.0, 112.0), ('riserva_4', 30.0, 112.0)]   # name, bearing, distance
RESERVED = {n: Frame(s * math.cos(math.radians(a)), s * math.sin(math.radians(a)), a - 90.0) for n, a, s in RES}
# 16/12/2026: Campo di Mare (Marina di Cerveteri), the neighbourhood where Daniele and Gioia live. Daniele: «mettilo sempre
# a Roma, più distante di Corralejo, più vicino alla Mangiatoia o Porta di Roma ma non proprio attaccato». Beyond La Mangiatoia
# (riserva_1) on the same bearing, on the far side of the planet from Corralejo; the planet is open sea there, so the area
# brings its own ground (olw/roma_campo_di_mare.py) and a white road to the Mangiatoia plateau. Local north = the sea.
CDM_AZ, CDM_S = 95.0, 210.0
CDM = Frame(CDM_S * math.cos(math.radians(CDM_AZ)), CDM_S * math.sin(math.radians(CDM_AZ)), CDM_AZ - 90.0)
RES_HALF = 20.0                                                  # half size of a reserved square
RES_MARGIN = 7.0                                                 # flat walkable border around it

# ------------------------------------------------------------------ Corralejo, in its local frame (metres)
# The island coast (counter-clockwise). Usable part ~100 x 70 m; the volcanic hills on the west are background.
C_COAST = [(-26, -60), (-8, -63), (10, -60), (27, -54), (38, -44), (42, -30), (43, -14), (41, -2), (37, 6), (34, 14), (34, 24), (33, 34), (31, 43),
           (31, 50), (27, 53), (22, 52), (17, 54), (12, 58), (0, 60), (-14, 61), (-28, 60), (-40, 58), (-50, 52), (-58, 40), (-62, 22), (-62, 0),
           (-60, -22), (-54, -40), (-42, -54)]
# Town plateau (ground level 0, like the piazza): stops where the promenade wall meets the beaches and rocks.
C_TOWN = [(-52, 4), (28, 4), (29.5, 20), (29, 34), (27.5, 42), (24, 46.5), (14, 46.5), (10.5, 51.2), (0, 51.2), (-14, 51.2), (-28, 51.2), (-40, 54.5), (-48, 48), (-55, 34), (-57, 16)]
# Dune field (crests up to ~4 m), between the volcanic hills and the beach; the dune road crosses it north-south.
C_DUNES = [(-30, -57), (30, -50), (38, -36), (39, -8), (31, 1), (-30, 1)]
C_HILLS = [((-44, -38), 15.0, 9.0), ((-36, -14), 11.0, 6.0), ((-52, -16), 9.0, 5.0)]          # volcanic cones: centre, radius, height
# Removed by Daniele's explicit decision (6/12/2026): open Atlantic horizon without Isla de Lobos or Lanzarote.
LOBOS = None
LANZAROTE = None

# The five parts (P0 blocks), in the order of their walk.
C_PARTS = {
    'calle_geranio': [(-46, 11), (-20, 11), (-20, 29), (-46, 29)],
    'av_carmen': [(-20, 0), (2, 0), (2, 47), (-20, 47)],
    'calle_iglesia': [(-1, 27), (24, 27), (24, 47), (-1, 47)],
    'av_maritima': [(-30, 47), (2, 47), (24, 46), (24, 4), (32, 4), (32, 51), (24, 55), (-30, 56)],
    'dune': [(-30, -57), (30, -50), (42, -30), (42, -4), (-30, -4)],
}
# Streets (centre lines, width) and the roundabout.
C_ROADS = {
    'dune_road': ([(-3, -70), (-3, -62), (1, -36), (1, -12), (-4, 2)], 7.0),             # black road with wooden posts
    'av_carmen': ([(-6, 13), (-6, 50)], 7.0),
    'calle_geranio': ([(-6, 20), (-46, 20)], 5.0),
    'calle_iglesia': ([(-6, 36), (24, 36)], 6.0),
    'paseo_sur': ([(-6, 7.5), (27, 7.5)], 6.0),                                           # seafront street from the roundabout to Av. Maritima
}
C_ROUNDABOUT = ((-6.0, 7.5), 6.5, 3.2)                                                   # centre, outer radius, island radius
C_PROMENADE = [(-28, 49.4), (0, 49.4), (10, 49.4), (14, 44), (24, 44), (27, 40), (27.2, 20), (26.5, 6)]   # Av. Maritima walk (6 m); P3: the sea wall of the north front at y 52.4
C_COVE = ((-17.5, 56.0), 7.5)                                                            # old-port beach (spiaggetta) in front of the north promenade: centre, radius (P3)
# Portion P3, the lungomare sample: 15 m of Av. Maritima (x0..x1) with the spiaggetta, built for real by build_corralejo.py.
C_P3 = dict(x0=-25.0, x1=-10.0, front=46.4, wall=52.4, house=[(-13.0, 46.4), (-22.5, 46.4), (-22.5, 38.4), (-13.0, 38.4)])
# The spiaggetta: sand 0.95 m below the promenade wall (y = wall), sloping 10 % down to the waterline 6.5 m out, then a
# shallow clear sea bed; x0..x1 = full profile, blended to the normal coast over `blend` metres at both ends.
C_SPIAGGETTA = dict(x0=-27.0, x1=-8.0, wall=52.4, top=-.95, slope=.10, slope2=.09, blend=4.0)
# Places already built for real: the grey blocks of P0 leave them free (local polygons).
# P2: full Corralejo dunes + FV-104 road + all 4 stone rings + western volcanic hills (supersedes P1).
# P4: full Av. Maritima seafront (including approved P3 Fogalera), north/east promenade, harbour pier & cranes.
# P5: Tapas Oscar (Calle Iglesia 17) + Calle Iglesia alley & neighboring Canarian facades.
# P6: Av. Ntra. Sra. del Carmen + Roundabout + Clock Tower + Modern Shopping Arcade + Paseo Sur connector.
# P7: Calle Geranio & Casa Loro + west Corralejo neighborhood (completes 100% of Corralejo island!).
C_BUILT = [
    [(-62.0, -68.0), (46.0, -68.0), (46.0, 4.2), (1.0, 4.2), (1.0, 1.0), (-62.0, 1.0)],   # P2 full dunes, FV-104, 4 stone rings & west hills
    [(-34.0, 37.5), (-9.6, 37.5), (-9.6, 68.0), (-34.0, 68.0)],                  # P4 west + P3 Fogalera
    [(-9.6, 46.9), (12.0, 46.9), (12.0, 68.0), (-9.6, 68.0)],                    # P4 north promenade east of Fogalera (preserves Tapas Oscar y<=46.9)
    [(11.5, 38.8), (38.0, 38.8), (38.0, 62.0), (11.5, 62.0)],                    # P4 NE cove bend & La Lonja (preserves Calle Iglesia y<=38.7)
    [(15.8, 10.6), (38.0, 10.6), (38.0, 33.0), (15.8, 33.0)],                    # P4 east promenade & seafront houses E1/E2
    [(23.5, 5.2), (38.0, 5.2), (38.0, 40.0), (23.5, 40.0)],                      # P4 east promenade strip across Calle Iglesia & Paseo Sur
    [(-50.0, 54.0), (-21.0, 54.0), (-21.0, 81.0), (-50.0, 81.0)],                # P4 Old Port breakwater & steel harbour cranes
    [(-2.4, 32.3), (12.15, 32.3), (12.15, 46.92), (-2.4, 46.92)],                # P5 Tapas Oscar + 13 Bistrot + Canarian balcony house
    [(12.15, 32.3), (24.0, 32.3), (24.0, 38.7), (12.15, 38.7)],                  # P5 Calle Iglesia east pedestrian alley to Av. Maritima
    [(-2.4, 25.5), (16.4, 25.5), (16.4, 32.3), (-2.4, 32.3)],                    # P5 Calle Iglesia south Canarian alley houses
    [(-23.0, 1.0), (23.8, 1.0), (23.8, 10.8), (-23.0, 10.8)],                    # P6 Roundabout + Clock Tower + SW Pizzeria + Paseo Sur
    [(-23.0, 10.6), (-2.3, 10.6), (-2.3, 38.4), (-23.0, 38.4)],                  # P6 Av. del Carmen west buildings, avenue & Calle Geranio mouth
    [(-13.0, 38.3), (-2.3, 38.3), (-2.3, 47.0), (-13.0, 47.0)],                  # P6 Av. del Carmen north pedestrian junction into Av. Maritima
    [(-2.5, 10.6), (16.5, 10.6), (16.5, 25.6), (-2.5, 25.6)],                    # P6 East modern shopping arcade + Paseo Sur infill house
    [(-62.0, 1.0), (-22.1, 1.0), (-22.1, 38.2), (-62.0, 38.2)],                  # P7 Calle Geranio + Casa Loro + ochre corner & neighborhood
    [(-62.0, 37.8), (-33.5, 37.8), (-33.5, 58.0), (-62.0, 58.0)],                # P7 NW coastal residential pocket next to El Pescador
]
C_RINGS = [((15, -21), 'loro'), ((26, -37), ''), ((-15, -39), ''), ((27, -9), '')]          # stone rings (5 m), 'loro' = their stop
C_TAPAS = (4.0, 43.5)                                                                    # Tapas Oscar, Calle Iglesia 17 (north side)
C_CLOCK = (-15.5, 6.0)                                                                   # clock tower at the roundabout
C_HARBOUR = [(-44, 57), (-46, 66), (-38, 74), (-26, 76)]                                 # breakwater of the harbour (background)

# ------------------------------------------------------------------ 10/12/2026: the town of Daniele's map (grows north)
# Daniele's walk: home (Calle Geraneo) -> C. Palangre -> C. J. S. Elcano -> C. Anzuelo -> Av. del Carmen at the Ale-Hop corner;
# then north up a longer Av. del Carmen to the plaza by the sea, or along the via al mare and the east lungomare.
# The old north of the town (P4 north front with Fogalera, El Pescador, spiaggetta and old port; P5 Calle Iglesia with
# Tapas Oscar; the P6 junction of Av. del Carmen with the sea) MOVES north by C_DY. Its builders keep authoring it in the
# old coordinates (the *_AUTHOR constants); build_corralejo.py moves the geometry and warps their terrain queries.
# The band C_CUT .. C_CUT + C_DY holds the new part of the avenida, the east lungomare and the blocks between (P8);
# the home walk is P7. Everything below is the NEW layout (terrain, blockout, cameras).
C_CUT, C_DY = 38.4, 22.0
C_CUT_P5 = 32.20      # P5 moves from its Calle Iglesia curb (y 32.34) north; its south houses back the via al mare and stay
C_HARBOUR_AUTHOR = list(C_HARBOUR)

def moved(y):
    """True where old authoring coordinates belong to the part that moves north."""
    return np.asarray(y, float) > C_CUT

def warp(P, whole=False):
    """Old authoring points (n,2|3) -> new layout: +C_DY in y for the moving part (P5: from C_CUT_P5 when whole)."""
    P = np.array(P, float); m = P[:, 1] > (C_CUT_P5 if whole else C_CUT); P[m, 1] += C_DY; return P

def _n(pts): return [(x, y + C_DY) if y > C_CUT else (x, y) for x, y in pts]

# 11/12/2026 night (Daniele: «isola più grande»): the island grows 16.5 m west between C. Anzuelo and C. Palangre, so that
# C. Geraneo and the parking move west and the home alley can be 31 m long. The parapets of P7 stand on the town plateau's edge
# (x -76.5, y 3.9 and 45.6); the coast runs about 2 m outside them. Before: coast [(-61, 44), (-62, 22)], town [(-55, 52),
# (-55, 34), (-57, 16)]. The dunes, the park and everything south of C. Anzuelo are unchanged.
C_WEST_COAST = [(-61, 47.8), (-76.6, 47.7), (-78.6, 46.0), (-78.6, 3.6), (-77.0, 1.8), (-62.0, 1.8)]
C_WEST_TOWN = [(-53.5, 60.8), (-55.5, 52), (-55.5, 45.6), (-76.5, 45.6), (-76.5, 3.9)]

C_COAST = [(-26, -60), (-8, -63), (10, -60), (27, -54), (38, -44), (42, -30), (43, -14), (41, -2), (37, 6), (34, 14), (34, 24), (33, 34),
           (32.5, 44), (32, 54), (31.5, 60)] + _n([(31, 43), (31, 50), (27, 53), (22, 52), (17, 54), (12, 58), (0, 60), (-14, 61), (-28, 60), (-40, 58),
           (-50, 52), (-58, 40)]) + C_WEST_COAST + [(-62, 0), (-60, -22), (-54, -40), (-42, -54)]
C_TOWN = [(-52, 4), (28, 4), (29.5, 20), (29, 34), (29, 45), (28.5, 56)] + _n([(27.5, 42), (24, 46.5), (14, 46.5), (10.5, 51.2), (0, 51.2), (-14, 51.2),
          (-28, 51.2), (-40, 54.5), (-48, 48)]) + C_WEST_TOWN
C_PROMENADE = [(-28, 71.4), (0, 71.4), (10, 71.4), (14, 66), (24, 66), (27, 62), (27.2, 20), (26.5, 6)]
C_COVE = ((-17.5, 56.0 + C_DY), 7.5)
C_P3 = dict(x0=-25.0, x1=-10.0, front=46.4 + C_DY, wall=52.4 + C_DY, house=[(-13.0, 68.4), (-22.5, 68.4), (-22.5, 60.4), (-13.0, 60.4)])
C_SPIAGGETTA = dict(C_SPIAGGETTA, wall=52.4 + C_DY)
C_TAPAS = (4.0, 43.5 + C_DY)
C_HARBOUR = [(x, y + C_DY) for x, y in C_HARBOUR_AUTHOR]
C_ROADS = dict(C_ROADS, av_carmen=([(-6, 13), (-6, 72)], 7.0), calle_iglesia=([(-6, 58), (24, 58)], 6.0),
               calle_anzuelo=([(-23, 7.15), (-76, 7.15)], 4.4), calle_elcano=([(-23.1, 7.15), (-23.1, 42.1)], 3.6),
               calle_palangre=([(-23.1, 42.1), (-76, 42.1)], 3.6), calle_geraneo=([(-65.0, 42.1), (-65.0, 7.15)], 4.0))
del C_ROADS['calle_geranio']
# Built for real (the P0 grey blocks stay out): P2, P4 south, P6 south, the example; the moved north; P7 and P8 (new).
C_BUILT = [
    [(-62.0, -68.0), (46.0, -68.0), (46.0, 4.2), (1.0, 4.2), (1.0, 1.0), (-62.0, 1.0)],   # P2 dunes, FV-104, stone rings, west hills
    [(-23.0, 1.0), (23.8, 1.0), (23.8, 10.8), (-23.0, 10.8)],                    # P6 roundabout + Paseo Sur
    [(-23.0, 10.6), (-2.3, 10.6), (-2.3, 38.4), (-23.0, 38.4)],                  # P6 Av. del Carmen west
    [(-2.5, 10.6), (16.5, 10.6), (16.5, 33.0), (-2.5, 33.0)],                    # P6 arcade, Ale-Hop, via al mare (example)
    [(15.8, 5.2), (38.0, 5.2), (38.0, 38.4), (15.8, 38.4)],                      # P4 east promenade (stays)
    [(-79.0, 1.0), (-23.0, 1.0), (-23.0, 60.4), (-79.0, 60.4)],                  # P7 the home walk (new; 11/12 night: + the west land)
    [(-34.0, 38.4), (38.0, 38.4), (38.0, 60.4), (-34.0, 60.4)],                  # P8 the band: avenida, lungomare, blocks (new)
    [(-2.5, 33.0), (16.5, 33.0), (16.5, 38.4), (-2.5, 38.4)],                    # P8 behind the via al mare (new)
    [(-62.0, 59.5), (12.0, 59.5), (12.0, 103.0), (-62.0, 103.0)],                # moved: P4 north front, P3 Fogalera, old port, P6 junction
    [(-2.4, 54.3), (38.0, 54.3), (38.0, 84.0), (-2.4, 84.0)],                    # moved: P5 Calle Iglesia & Tapas Oscar, P4 NE bend & La Lonja
]

# ------------------------------------------------------------------ links between the areas (pole chart)
def _corr_chart(xy): return [tuple(p) for p in CORR.chart(xy)]
def _res_entry(name): return tuple(RESERVED[name].chart([(0.0, -RES_HALF - RES_MARGIN)])[0])
# The white roads that leave the piazza: first points are those of the approved planet (planet_v1.ROADS), the far ends now
# lead to the areas. The road to Corralejo becomes the black dune road at the isthmus.
ROADS = [
    [(-3.2, 33), (-6, 48), (-14, 70), _res_entry('riserva_1')],
    [(4.6, -33), (6, -48), (12, -62)] + _corr_chart([(-3, -70)]),
    [(-24, 1.8), (-44, 0), (-70, 9), _res_entry('riserva_2')],
    [(24, 1.6), (44, 3), (70, -4), _res_entry('riserva_4')],
    [(-44, 0), (-56, -26), _res_entry('riserva_3')],
]
NEAR = 60.0              # nothing in the new layout changes the planet closer than this to the pole (the approved piazza ends at 58 m)

# ------------------------------------------------------------------ suns: one per area, blended by position
def _anchor(name, frame, at, core, fall, sun, moon=(41.3, 36.9)):
    """Sun anchor at local point `at` of an area. sun / moon = (elevation, compass azimuth) in degrees in the AREA frame,
    as seen AT the anchor point (the direction is carried there from the area origin along the great circle)."""
    c = unit(frame.to_planet([[at[0], at[1], 0]])[0]); T = frame.M @ transport(frame.M.T @ c)
    return dict(name=name, c=c, core=core, fall=fall, sun=unit(T @ local_dir(*sun)), moon=unit(T @ local_dir(*moon)))

ANCHORS = [dict(name='piazza', c=np.array([0, 0, 1.0]), core=40.0, fall=18.0, sun=PIAZZA_SUN, moon=PIAZZA_MOON),
           _anchor('corralejo_dune', CORR, (10, -26), 26.0, 34.0, (13.0, 258.0)),
           _anchor('corralejo_paese', CORR, (-4, 30), 28.0, 34.0, (13.0, 258.0))]
PIAZZA_LOCAL_SUN = (math.degrees(math.asin(PIAZZA_SUN[2])), math.degrees(math.atan2(PIAZZA_SUN[0], PIAZZA_SUN[1])) % 360)
for n, f in RESERVED.items(): ANCHORS.append(_anchor(n, f, (0, 0), 22.0, 34.0, PIAZZA_LOCAL_SUN))
# The moved north keeps the light it was approved with: the town sun carried north by C_DY with it, weighted around the moved part.
_nord = _anchor('corralejo_nord', CORR, (-4, 30 + C_DY), 18.0, 22.0, (13.0, 258.0)); _nord['c'] = unit(CORR.to_planet([[-4.0, 78.0, 0.0]])[0]); ANCHORS.append(_nord)
# Campo di Mare: a sun close to La Mangiatoia's (they blend over the white road), a little more to the south so that the
# fronts on Via delle Gerbere (their home) are in the light and the sea is lit from behind the viewer.
ANCHORS.append(_anchor('campo_di_mare', CDM, (0, 8), 58.0, 26.0, (50.0, 226.0)))   # sunny day at the sea: high sun from the street side, a little from the west for relief, the facades and the sea lit (photos 25-28)
MIN_ELEV = 6.0          # the engine never lets the blended sun (or moon) go lower than this above the local horizon

def weights(D):
    """Blend weights (n, k) of the area suns at unit directions D: compact support, exactly 1 inside a core.
    Where no area reaches (open sea far away) the nearest areas take over (inverse distance). Same formula in the engine."""
    D = np.atleast_2d(D); W = np.stack([smooth(a['core'] + a['fall'], a['core'], arc_to(D, a['c'])) for a in ANCHORS], 1); S = W.sum(1)
    far = S < 1e-9
    if far.any():
        g = np.stack([1.0 / (1e-3 + np.maximum(arc_to(D[far], a['c']) - a['core'], 0)) ** 4 for a in ANCHORS], 1); W[far] = g; S[far] = g.sum(1)
    return W / S[:, None]

def lift(V, U, min_el=None):
    """Raise directions V (n,3) to at least min_el degrees above the horizon of the ups U (n,3), keeping their azimuth."""
    e = math.sin(math.radians(MIN_ELEV if min_el is None else min_el)); d = np.einsum('ij,ij->i', V, U); t = unit(V - U * d[:, None])
    return np.where((d < e)[:, None], t * math.sqrt(1 - e * e) + U * e, V)

def sun_at(D, key='sun', clamp=True):
    """Blended sun (or moon) direction at unit directions D (the engine does the same at Gioia's position)."""
    D = np.atleast_2d(D); W = weights(D); V = unit(W @ np.stack([a[key] for a in ANCHORS])); return lift(V, D) if clamp else V

def layout_json(yup):
    """What the engine needs (three.js axes through `yup`)."""
    return dict(R=R, anchors=[dict(name=a['name'], c=yup(a['c']).tolist(), core=a['core'], fall=a['fall'], sun=yup(a['sun']).tolist(), moon=yup(a['moon']).tolist()) for a in ANCHORS],
                areas=dict(piazza=dict(x=0.0, y=0.0, yaw=0.0), corralejo=dict(x=CORR.x, y=CORR.y, yaw=CORR.yaw), campo_di_mare=dict(x=CDM.x, y=CDM.y, yaw=CDM.yaw), **{n: dict(x=f.x, y=f.y, yaw=f.yaw) for n, f in RESERVED.items()}))
