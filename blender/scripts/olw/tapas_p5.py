# -*- coding: utf-8 -*-
"""Portion P5 of Corralejo (docs/PROMPT_CORRALEJO.md): Tapas Oscar (Calle Iglesia 17) & Calle Iglesia alley.
Maximum Piazza-grade detail modeled directly from references 08 (blue hour) and 09 (day):
- Hero Tapas Oscar (x = 0.4..8.6, y = 40.3..46.85): warm ochre/cream upper parapet, 3D dark-iron stacked TAPAS / OSCAR
  letters flanked by 2 weathered wooden wagon wheels, dark-wood X-brace rooftop terrace railings, 3 cream awnings
  (COCINA | [jamon] TAPAS | OSCAR) on galvanized silver posts with twin pink flower boxes, warm hanging Edison festoon
  bulbs, exposed golden-ochre Canarian stone ground floor with dark timber doors/shutters & arched stone alcove, cosy
  warmly lit interior, walnut tables with mustard-yellow tablecloths & bentwood chairs, and oak wine barrels.
- Left neighbor (x = -2.35..0.4): 13 Bistrot & Tapas Bar with burgundy valance, cream vertical '13' banner & café nook.
- Right neighbor (x = 8.6..12.15): white Canarian townhouse with projecting dark-timber 3-arch Canarian balcony,
  RESTAURANTE awning continuation, oak barrels & ochre hanging TAPAS OSCAR side sign.
- South Calle Iglesia facades (x = -2.3..16.3, y = 25.8..32.3): 3 Canarian 2-story alley houses facing Tapas Oscar,
  warm shutters, window boxes, climbing bougainvillea & coastal sconces.
- Full Calle Iglesia stone-paved pedestrian street (x = -2.5..24.05, y = 32.25..40.35) linking cleanly to P4 Av. Maritima.
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py."""
import math
import numpy as np
from .core import *
from .canario import canario
from . import town as TN, arch as A, ground as GR, planet as PL, planet_layout as L, props_canarie as PC, signs
from .props_util import light, rng_, smooth, rbox, mulc, bar, revolve, torus, rod, age
from .lungomare import (
    h_analytic, keep_faces, tris_of, col_mesh, col_box, add_plant, put_prop, GERA_COLS,
)

def _slabs_alley(x0, x1, y0, y1, rng, sx=.96, sy=.42):
    """Piazza-grade organic weathered Mediterranean limestone flagstones (GR.stones) along Calle Iglesia!"""
    ny = max(1, int(round((y1 - y0) / sy))); dy = (y1 - y0) / ny
    quads = []
    for row in range(ny):
        ry0 = y0 + row * dy; ry1 = ry0 + dy
        x = x0 - (sx * .5 if (row % 2) else 0.0)
        while x < x1 - 1e-4:
            rx0 = max(x0, x); rx1 = min(x1, x + sx)
            if rx1 - rx0 > .18:
                quads.append([[rx0, ry0], [rx1, ry0], [rx1, ry1], [rx0, ry1]])
            x += sx
    pal = [hexc(c) for c in ('#b8afa0', '#aca394', '#c2b9aa', '#a49b8d', '#b4ab9c', '#bfb6a8')]
    g = Geo()
    # Warm sunlit sand-lime mortar bed cleanly under the rounded stone flagstones (zero dark crevices!)
    nx_m = max(6, int(round((x1 - x0) / 1.2))); ny_m = max(4, int(round((y1 - y0) / 1.2)))
    Xm, Ym = np.meshgrid(np.linspace(x0, x1, nx_m), np.linspace(y0, y1, ny_m), indexing='ij')
    Pm = np.stack([Xm, Ym, np.full_like(Xm, -.009)], -1)
    g.merge(grid(Pm, 'STONEFINE', hexc('#8c8376', .22), Pm[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0])))
    if quads:
        Q = np.asarray(quads, float)
        g.merge(GR.stones(Q, rng, pal, mat='STONE', joint=.0065, h=.028, dome=.0042, round_=.11, tilt=.0035, var=.065,
                          zfn=lambda P: np.zeros(len(P)), dirt=.28, z=.002))
    return g

def _cream_awning_bay(w, d, z_front, z_back, rect, rng):
    """Sloped cream canvas terrace awning with crisp front sign fascia (SIGN) facing -Y (refs 08, 09).
    Origin: x centred in [-w/2, w/2], back edge at y=0, front fascia at y=-d."""
    g = Geo(); fc = jitter(rng, hexc('#ebd9bc', .12), .02, .004)
    # sloped canvas canopy (subdivided for clean Cycles bounce lighting underneath)
    xs = np.linspace(-w * .5, w * .5, 7); ys = np.linspace(-d, 0.0, 5)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    t = (Y + d) / max(d, 1e-4)
    Z = z_front + (z_back - z_front) * t + .018 * np.sin(np.pi * t)
    P = np.stack([X, Y, Z], -1)
    # top & underside canvas so warm Edison bulbs glow softly against the cream underside!
    g.merge(grid(P, 'FABRIC', fc, 'arc').facing(np.array([0, 0, 1.0])))
    P_dn = P.copy(); P_dn[..., 2] -= .016
    g.merge(grid(P_dn, 'FABRIC', mulc(fc, .94), 'arc').facing(np.array([0, 0, -1.0])))
    # slim anodized silver frame side arms & front fascia bar
    sc = hexc('#aeb4ba', .18)
    for sx in (-w * .5 + .03, w * .5 - .03):
        g.merge(bar([[sx, 0, z_back - .03], [sx, -d, z_front - .03]], .042, .048, 'PAINTMETAL', sc, .005, up=(0, 0, 1)))
    # flat cream front fascia backing + crisp SIGN texture panel facing -Y
    fh = .36; z0, z1 = z_front - fh, z_front + .01
    g.merge(rbox(w, .036, fh + .02, .005, 'WOOD', hexc('#d8c4a4', .16), (0, -d + .018, (z0 + z1) * .5)))
    u0, v0, u1, v1 = rect
    y_f = -d - .002
    V = [[-w * .49, y_f, z0 + .01], [w * .49, y_f, z0 + .01], [w * .49, y_f, z1 - .01], [-w * .49, y_f, z1 - .01]]
    UV = np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]])
    g.add(V, [[0, 1, 2, 3]], 'SIGN', (1, 1, 1, 0), UV)
    return g

def _stone_arch_portal(w, h, depth, rng):
    """Rustic Canarian exposed-stone archway portal on the right bay of Tapas Oscar (ref. 09).
    Origin bottom-centre, opening along Y from y=0 to y=depth."""
    g = Geo()
    st_pal = [hexc(c, .26) for c in ('#b58b58', '#9f7546', '#c69d6a', '#8c663c', '#a87f4f')]
    r = w * .48; z_sp = h - r
    # left & right stone jamb piers
    for sx in (-w * .5 - .16, w * .5 + .16):
        g.merge(rbox(.32, depth, z_sp + .04, .016, 'RUBBLE', jitter(rng, st_pal[0], .06), (sx, depth * .5, z_sp * .5), sub=(2, 2, 4)))
    # curved stone voussoirs forming the arch ring
    n_v = 11; angs = np.linspace(0, math.pi, n_v + 1)
    for k in range(n_v):
        am = (angs[k] + angs[k + 1]) * .5
        vx = math.cos(am) * (r + .13); vz = z_sp + math.sin(am) * (r + .13)
        tc = st_pal[k % len(st_pal)]
        g.merge(rbox(.24, depth + .03, .28, .014, 'RUBBLE', jitter(rng, tc, .06), (0, 0, 0)), T(vx, depth * .5, vz) @ Ry(am - math.pi / 2))
    return g

def build(hfn=None, seed=55):
    """Returns the Sink for P5 (Tapas Oscar + Calle Iglesia alley) in local Corralejo coordinates."""
    from . import props as PR, plants as P
    rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    rects = signs.rects()

    # ------------------------------------------------ 1. CALLE IGLESIA PEDESTRIAN PAVEMENT (x = -2.55 .. 24.05, y = 32.22 .. 40.38)
    g.merge(_slabs_alley(-2.55, 24.05, 32.22, 40.38, rng, sx=1.18, sy=.44))
    # subtle raised kerb line along the north terrace edge (x = -2.4 .. 12.2, y = 39.95) & south curb (y = 32.45)
    g.merge(rbox(26.6, .22, .055, .010, 'STONE', hexc('#b4b2ac', .16), (10.75, 32.34, .015), sub=(18, 1, 1)))
    # walkable flat street collider covering Calle Iglesia seamlessly to P4 Av. Maritima
    col_box(sk, 'col_stone_p5_calle_iglesia', (10.75, 36.30, -.12), (26.70, 8.20, .24))

    # ------------------------------------------------ 2. HERO: TAPAS OSCAR, CALLE IGLESIA 17 (x = 0.4 .. 8.6, y = 40.3 .. 46.85)
    X_T0, X_T1 = 0.40, 8.60; XM = (X_T0 + X_T1) * .5       # 4.50 m center, 8.20 m wide!
    YF = 40.30; YB = 46.82                                 # south face = 40.30, backs cleanly against P4 wall at 47.08
    Z_ST = 3.06; Z_PAR = 4.62; Z_GAB = 5.10

    # 2a. Ground-floor exposed warm sunlit golden-ochre Canarian stone wall (RUBBLE + 3D sandstone quoins, refs 08, 09!)
    st_warm = hexc('#d2b282', .18)
    st_dark = hexc('#bc9a6c', .22)
    quoin_c = hexc('#dfd0b4', .20)
    # Rear enclosing shell strictly BEHIND the open tapas bar & right stone-arch alcove (y = 43.35 .. 46.82)
    g.merge(rbox(8.16, 3.45, 3.05, .01, 'PLASTER', hexc('#ecd6b4', .06), (XM, 45.08, 1.525)))
    # Side enclosing interior walls + warm timber ceiling (subdivided & trimmed strictly inside room so zero buried-corner black vertices!)
    g.merge(rbox(.16, 2.26, 2.84, .008, 'PLASTER', hexc('#f2e2c6', .0), (4.38, 41.82, 1.48), sub=(1, 6, 5)))
    g.merge(rbox(.16, 2.26, 2.84, .008, 'PLASTER', hexc('#f2e2c6', .0), (8.36, 41.82, 1.48), sub=(1, 6, 5)))
    g.merge(rbox(4.10, 2.34, .12, .008, 'WOOD', hexc('#68442a', .14), (6.38, 41.84, 2.94), sub=(6, 5, 1)))
    for bx_in in (4.85, 5.75, 6.65, 7.55):
        g.merge(rbox(.16, 2.30, .16, .008, 'WOOD', hexc('#583822', .16), (bx_in, 41.84, 2.84), sub=(1, 5, 1)))
    # Left stone facade wall (x = 0.40 .. 4.45, z = 0 .. 3.06)
    g.merge(rbox(4.06, .34, Z_ST, .014, 'RUBBLE', st_warm, (2.43, YF + .17, Z_ST * .5), sub=(8, 1, 6)))
    # Mid pier between double door & right stone arch (x = 6.20 .. 6.90)
    g.merge(rbox(.70, .36, Z_ST, .014, 'RUBBLE', st_dark, (6.55, YF + .18, Z_ST * .5), sub=(2, 1, 6)))
    # Right end stone pier (x = 8.25 .. 8.60)
    g.merge(rbox(.36, .36, Z_ST, .014, 'RUBBLE', st_warm, (8.42, YF + .18, Z_ST * .5), sub=(1, 1, 6)))
    # Individual sculpted 3D beveled sandstone corner quoins framing Tapas Oscar (Piazza arch.py craft!)
    for q_idx, qz in enumerate(np.linspace(.22, Z_ST - .24, 7)):
        qw_ = .34 if q_idx % 2 == 0 else .22
        g.merge(rbox(qw_, .39, .36, .016, 'STONE', jitter(rng, quoin_c, .05), (X_T0 + qw_ * .5 - .02, YF + .16, qz)))
        g.merge(rbox(qw_, .39, .36, .016, 'STONE', jitter(rng, quoin_c, .05), (X_T1 - qw_ * .5 + .02, YF + .16, qz)))
    # Stone lintel band above doorway & arch (x = 4.42 .. 8.30, z = 2.48 .. 3.06)
    g.merge(rbox(3.90, .36, .58, .012, 'RUBBLE', st_warm, (6.36, YF + .18, 2.77), sub=(6, 1, 2)))
    # Sculpted stone arch framing the right dining alcove (x = 6.90 .. 8.25, ref. 09!)
    g.merge(_stone_arch_portal(1.32, 2.46, .38, rng), T(7.58, YF - .02, 0.0))

    # Ground-floor sculpted Canarian paneled timber doors, louvered tapas hatch & folded entrance doors (refs 08, 09!)
    dk_wood = hexc('#4c301c', .20)
    lt_wood = hexc('#644128', .18)
    iron_c = hexc('#222428', .22)
    def _paneled_door(w_, h_, cx_, cy_, cz_, panels=2):
        dg = Geo()
        dg.merge(rbox(w_, .065, h_, .008, 'WOOD', dk_wood, (cx_, cy_, cz_), sub=(2, 1, 4)))
        # Raised recessed framing stiles/rails + beveled inset panels + iron strap hinges & ring handle!
        ph_ = (h_ - .26) / panels
        for kp in range(panels):
            pz = cz_ - h_ * .5 + .14 + (kp + .5) * ph_
            dg.merge(rbox(w_ - .22, .030, ph_ - .12, .008, 'WOOD', lt_wood, (cx_, cy_ - .030, pz)))
            dg.merge(rbox(w_ - .14, .016, .042, .005, 'IRON', iron_c, (cx_ - .04, cy_ - .044, pz - ph_ * .32)))
        # Forged-iron ring pull handle
        dg.merge(revolve([(.002, -.01), (.032, -.01), (.034, .01), (.002, .01)], 'IRON', iron_c, 10),
                 T(cx_ + w_ * .32, cy_ - .042, cz_ - .06) @ Rx(math.pi / 2))
        dg.merge(torus(.038, .007, 'IRON', iron_c, 0, 12, 5), T(cx_ + w_ * .32, cy_ - .054, cz_ - .10) @ Rx(math.pi / 2))
        return dg

    # Left dark-walnut paneled service door (x = 1.12) + stone lintel
    g.merge(_paneled_door(.94, 2.28, 1.12, YF - .01, 1.14, panels=2))
    g.merge(rbox(1.12, .16, .11, .010, 'STONE', hexc('#c4a478', .24), (1.12, YF - .02, 2.33)))
    # Wide twin-leaf louvered wooden tapas window hatch (x = 2.05 .. 3.95, z = 1.02 .. 2.32, ref. 09!)
    g.merge(rbox(1.94, .10, 1.32, .010, 'WOOD', mulc(dk_wood, .92), (3.00, YF - .01, 1.66)))
    for s_lf in (-.46, .46):
        g.merge(rbox(.88, .055, 1.20, .008, 'WOOD', dk_wood, (3.00 + s_lf, YF - .04, 1.66)))
        for zl_ in np.linspace(1.16, 2.16, 11):
            g.merge(rbox(.74, .036, .048, .005, 'WOOD', lt_wood, (0, 0, 0)), T(3.00 + s_lf, YF - .064, zl_) @ Rx(math.radians(22)))
        g.merge(rbox(.26, .014, .036, .004, 'IRON', iron_c, (3.00 + s_lf + (0.28 if s_lf < 0 else -0.28), YF - .072, 1.24)))
        g.merge(rbox(.26, .014, .036, .004, 'IRON', iron_c, (3.00 + s_lf + (0.28 if s_lf < 0 else -0.28), YF - .072, 2.08)))
    g.merge(rbox(2.08, .18, .10, .010, 'STONE', hexc('#c4a478', .24), (3.00, YF - .03, 2.35)))
    g.merge(rbox(2.08, .18, .08, .010, 'STONE', hexc('#c4a478', .24), (3.00, YF - .04, .98)))
    # Central wide open paneled double doors (x = 4.45 .. 6.20) folded open against jambs revealing warm bar glow!
    for sx, ang_d in ((4.50, math.radians(-115)), (6.15, math.radians(115))):
        off_x = .36 if sx < 5 else -.36
        g.merge(_paneled_door(.72, 2.38, off_x, 0.0, 1.19, panels=2), T(sx, YF + .06, 0) @ Rz(ang_d))
    # Cosy warmly lit tapas bar interior visible inside doorway & right arch (x = 4.45..8.30, y = 40.55..43.15)
    g.merge(rbox(3.90, .14, 2.85, .006, 'PLASTER', hexc('#f4e6cc', .0), (6.38, 43.02, 1.42), sub=(6, 1, 4)))   # clean warm ivory plaster back wall (zero dark blotches!)
    g.merge(rbox(3.90, .16, 1.05, .006, 'WOOD', dk_wood, (6.38, 42.96, .52)))                                   # timber bar wainscot
    g.merge(rbox(3.90, 2.75, .06, .004, 'TERRACOTTA', hexc('#b4744e', .18), (6.38, 41.92, .01)))                # warm terracotta tile floor
    # dark wooden tapas bar counter with stone top, backlit liquor bottle cabinet & 3 HANGING JAMÓN IBÉRICO LEGS!
    g.merge(rbox(2.35, .64, 1.04, .012, 'WOOD', dk_wood, (5.55, 42.20, .52)))
    g.merge(rbox(2.44, .72, .055, .010, 'STONE', hexc('#d8cbb6', .16), (5.55, 42.20, 1.06)))
    g.merge(rbox(2.32, .08, 1.48, .008, 'WOOD', mulc(dk_wood, .85), (5.55, 42.90, 1.88)))
    for sz_ in (1.42, 1.85, 2.25):
        g.merge(rbox(2.20, .24, .045, .005, 'WOOD', lt_wood, (5.55, 42.79, sz_)))
        for bi_k, bx_ in enumerate(np.linspace(4.70, 6.40, 8)):
            g.merge(PR.bottle(.24 + ((bi_k + int(sz_ * 5)) % 3) * .035,
                              glass=('#244020', '#5a3218', '#384a22', '#703420')[bi_k % 4],
                              seed=int(bx_ * 100 + sz_ * 10)), T(bx_, 42.74, sz_ + .024))
    # Overhead forged-iron rail with 3 realistic dark-cured Jamón Ibérico legs + silver grease drip cups!
    g.merge(rod([[4.65, 42.20, 2.72], [6.45, 42.20, 2.72]], .012, 'IRON', iron_c, 6))
    ham_p = [(.002, .0), (.024, .02), (.046, .12), (.082, .28), (.088, .42), (.062, .56), (.022, .68), (.012, .75), (.002, .77)]
    for hx_ in (4.98, 5.56, 6.14):
        g.merge(revolve(ham_p, 'WOOD', hexc('#582b18', .22), 14), T(hx_, 42.20, 1.96))
        g.merge(revolve([(.002, .69), (.022, .69), (.018, .77), (.002, .77)], 'IRON', hexc('#1c1816', .24), 8), T(hx_, 42.20, 1.96))
        g.merge(revolve([(.002, -.04), (.042, -.04), (.048, .01), (.042, .01)], 'METAL', PC.STEEL, 12), T(hx_, 42.20, 1.94))
        g.merge(rod([[hx_, 42.20, 2.72], [hx_, 42.20, 2.68]], .005, 'IRON', iron_c, 5))
    # Warmly lit right arched dining alcove (NO black void!): oak barrel table + rustic wine shelves + glowing lantern + terracotta pots!
    g.merge(PC.wine_barrel(seed=91), T(7.55, 41.65, .04))
    g.merge(PR.candle_jar(.85), T(7.55, 41.65, .89))
    g.merge(PR.bottle(.30, seed=94), T(7.44, 41.72, .89))
    g.merge(PR.terracotta_pot('classic', size=.40, seed=92), T(7.08, 42.38, .04))
    g.merge(PR.terracotta_pot('orcio', size=.44, seed=93), T(8.02, 42.42, .04))
    # Rustic oak wine shelves & bottles on the sunlit-warm right-arch back wall!
    for sz_r in (1.42, 1.88):
        g.merge(rbox(1.18, .22, .042, .005, 'WOOD', lt_wood, (7.58, 42.82, sz_r)))
        for bi_r, bx_r in enumerate(np.linspace(7.14, 8.02, 5)):
            g.merge(PR.bottle(.25 + (bi_r % 2) * .04, glass=('#2a4622', '#64341c')[bi_r % 2], seed=300 + bi_r + int(sz_r * 10)),
                    T(bx_r, 42.78, sz_r + .022))
    # Hanging warm wrought-iron tavern lantern clearly visible right inside the right stone arch!
    g.merge(rod([[7.58, 41.48, 2.95], [7.58, 41.48, 2.26]], .007, 'IRON', iron_c, 6))
    g.merge(sphere(.10, 'LAMP', hexc('#ffd688', 1.35), 1, (1, 1, 1.15), (7.58, 41.48, 2.16)))
    # Natural warm-incandescent interior lights positioned CLEANLY CLEAR of the opaque lantern sphere!
    sk.lights.append(light((5.35, 41.68, 2.38), 190.0, (1.0, .86, .64), .32))
    sk.lights.append(light((7.58, 42.18, 2.28), 220.0, (1.0, .87, .64), .28))
    sk.lights.append(light((7.58, 42.12, 1.18), 105.0, (1.0, .85, .60), .24))

    # 2b. Upper weathered Canarian ochre PLASTER parapet & raised sign pediment with molded Piazza stone cornice & corbels!
    ochre_t = hexc('#ebc68c', .10)
    ochre_d = hexc('#d6ad72', .16)
    # Textured ochre PLASTER parapet band + molded travertine cornice & string course (replaces flat sharp CG box!)
    par_g = Geo()
    par_g.merge(rbox(8.22, .48, Z_PAR - Z_ST, .016, 'PLASTER', ochre_t, (XM, YF + .22, (Z_ST + Z_PAR) * .5), sub=(12, 1, 4)))
    par_g.merge(rbox(4.96, .48, .56, .016, 'PLASTER', ochre_t, (XM, YF + .22, 4.83), sub=(8, 1, 2)))
    par_g.map(lambda P: wobble(P, .010, 2.2, 505))
    g.merge(age(par_g, 505, .05, wl=.28, z0=Z_ST, z1=Z_ST + .55, dirt=.20, dark=.08, base=.08))
    # Piazza molded stone cornice along top of raised pediment & string-course ledge at z = Z_ST!
    g.merge(A.run_moulding(X_T0 - .04, X_T1 + .04, Z_ST + .04, 'string', 'STONE', hexc('#dfd2ba', .18), s=.90), T(0, YF, 0))
    g.merge(A.run_moulding(2.00, 7.00, 5.06, 'cornice', 'STONE', hexc('#dfd2ba', .18), s=.82), T(0, YF, 0))
    g.merge(rbox(8.30, .54, .075, .010, 'STONE', ochre_d, (XM, YF + .22, Z_PAR + .02)))
    # Traditional Spanish terracotta roof tiles edging the raised pediment cap!
    q_ped = np.array([[1.96, YF - .10, 5.18], [7.04, YF - .10, 5.18], [7.04, YF + .50, 5.34], [1.96, YF + .50, 5.34]])
    A.roof_tiles(q_ped, sk.instances('roof_tile', A.tile_template), rng, mossy=.06)
    # warm sunlit flat rooftop deck + set-back rear service stucco parapet (visible behind X-railings, refs 08, 09!)
    g.merge(rbox(8.16, 6.20, .20, .010, 'STONE', hexc('#c4b49a', .22), (XM, 43.70, 4.10)))
    g.merge(rbox(8.16, 2.60, 2.05, .014, 'WHITEWASH', hexc('#dccdb4', .08), (XM, 45.45, 5.12), sub=(8, 2, 3)))

    # HERO 3D DARK-IRON "TAPAS / OSCAR" LETTERS + 2 WOODEN WAGON WHEELS (cleanly above the awning at z = 4.24!, refs 08, 09!)
    g.merge(PC.tapas_oscar_letters(w=2.95, h_line=.48, depth=.075), T(XM, YF - .09, 4.24))
    g.merge(PC.wagon_wheel(r=.43, depth=.075, spokes=10, seed=1), T(2.42, YF - .06, 4.22))
    g.merge(PC.wagon_wheel(r=.43, depth=.075, spokes=10, seed=2), T(6.58, YF - .06, 4.22))
    # subtle warm uplights grazing the smooth ochre facade & 3D iron letters at blue hour!
    for ux_ in (3.1, 4.5, 5.9):
        sk.lights.append(light((ux_, YF - .42, 3.55), 18.0, (1.0, .74, .42), .08))

    # DARK-WOOD X-BRACE ROOFTOP TERRACE RAILINGS flanking left & right of the sign gable (refs 08, 09!)
    g.merge(PC.x_timber_railing(1.56, h=.94, bays=2, seed=10), T(1.22, YF + .22, Z_PAR + .01))
    g.merge(PC.x_timber_railing(1.56, h=.94, bays=2, seed=11), T(7.78, YF + .22, Z_PAR + .01))

    # 2c. THREE CREAM TERRACE AWNINGS ("COCINA" | "[jamon] TAPAS" | "OSCAR") + SILVER POSTS + PINK FLOWER BOXES + EDISON LIGHTS!
    aw_bays = [
        (0.44, 3.12, rects['tapas_cocina']),
        (3.16, 5.84, rects['tapas_ham']),
        (5.88, 8.56, rects['tapas_oscar_awning']),
    ]
    for bi, (bx0, bx1, rect_) in enumerate(aw_bays):
        g.merge(_cream_awning_bay(bx1 - bx0, 2.86, 2.74, 3.06, rect_, rng), T((bx0 + bx1) * .5, YF, 0.0))

    # Galvanized silver awning posts along y = 37.46 with twin pink/magenta flower boxes (ref. 08!)
    for pi, (px_, has_fl) in enumerate(((0.46, True), (3.14, True), (5.86, True), (8.54, False))):
        g.merge(PC.awning_post_flowers(h=2.76, flower_z=2.14, flowers=has_fl, seed=30 + pi), T(px_, 37.46, .002))

    # Warm glowing amber Edison hanging bulbs under ALL 3 awning bays (the signature blue-hour magic of ref. 08!!)
    put_prop(sk, PR.string_lights(np.array([0.65, 39.55, 2.74]), np.array([8.35, 39.55, 2.74]), sag=.09, n=12, seed=51, power=.82), np.eye(4), 'string')
    put_prop(sk, PR.string_lights(np.array([0.65, 38.25, 2.66]), np.array([8.35, 38.25, 2.66]), sag=.08, n=10, seed=52, power=.74), np.eye(4), 'string')
    # warm golden terrace wash lights illuminating the stone wall, yellow tablecloths & wine barrels at blue hour!
    for lx_ in (1.75, 4.50, 7.25):
        sk.lights.append(light((lx_, 38.85, 2.48), 36.0, (1.0, .70, .34), .14))

    # 2d. TAPAS OSCAR STREET TERRACE FURNITURE (walnut tables + golden-yellow tablecloths + bentwood chairs + oak wine barrels!)
    table_spots = [
        (1.65, 38.75, True, 3, 201),
        (3.25, 38.65, True, 3, 202),
        (4.85, 38.70, True, 3, 203),
        (6.45, 38.65, True, 3, 204),
        (7.85, 38.85, False, 2, 205),
    ]
    for ti, (tx_, ty_, cl, nch, tsd) in enumerate(table_spots):
        tm = T(tx_, ty_, .002) @ Rz(float(rng.uniform(-.07, .07)))
        put_prop(sk, PC.tapas_table_set(seed=tsd, cloth=cl, chairs=nch), tm, 'candle')
        col_box(sk, f'hull_wood_p5_tab_nocam_{ti}', (tx_, ty_, .42), (.92, .92, .84))

    # 4 iconic oak wine barrels used as high tapas tables right along the street edge (ref. 08!)
    for bi, (bx_, by_) in enumerate(((2.35, 36.95), (5.30, 36.90), (7.25, 36.95), (9.45, 37.05))):
        g.merge(PC.wine_barrel(seed=310 + bi), T(bx_, by_, .002) @ Rz(float(rng.uniform(0, TAU))))
        g.merge(PR.bottle(.30, seed=320 + bi), T(bx_ - .08, by_ + .06, .848))
        g.merge(PR.wine_glass(.36), T(bx_ + .10, by_ - .06, .848))
        col_box(sk, f'hull_wood_p5_barrel_nocam_{bi}', (bx_, by_, .44), (.62, .62, .88))

    # Tapas Oscar building solid collider (leaves street & terrace edge walkable; door threshold safely blocked)
    col_box(sk, 'hull_stone_p5_tapas_oscar', (XM, 43.58, 2.45), (8.24, 6.56, 5.20))

    # ------------------------------------------------ 3. LEFT NEIGHBOR: "13 BISTROT & TAPAS BAR" (x = -2.35 .. 0.40, y = 40.30 .. 46.82)
    X_L0, X_L1 = -2.35, 0.40; XL = (X_L0 + X_L1) * .5
    g.merge(rbox(2.76, 6.52, Z_ST, .014, 'RUBBLE', hexc('#ad865a', .26), (XL, 43.56, Z_ST * .5), sub=(4, 4, 4)))
    g.merge(rbox(2.76, 6.52, Z_PAR - Z_ST, .014, 'WHITEWASH', hexc('#e6c28e', .06), (XL, 43.56, (Z_ST + Z_PAR) * .5), sub=(4, 4, 3)))
    g.merge(PC.x_timber_railing(2.60, h=.94, bays=3, seed=12), T(XL, YF + .22, Z_PAR + .01))
    # Sculpted bistro doorway with warm amber mullions + REAL sloped scalloped burgundy fabric awning (PR.awning!)
    g.merge(_paneled_door(1.22, 2.34, XL, YF - .01, 1.17, panels=1))
    g.merge(rbox(.88, .04, 1.24, .005, 'WINDOW', hexc('#ffe0a2', .82), (XL, YF - .042, 1.56)))
    g.merge(rbox(.04, .05, 1.24, .004, 'WOOD', dk_wood, (XL, YF - .055, 1.56)))
    g.merge(rbox(.88, .05, .04, .004, 'WOOD', dk_wood, (XL, YF - .055, 1.56)))
    g.merge(PR.awning(width=2.68, depth=2.55, stripes=('#7c2444', '#681c38'), drop=.28, seed=130, slope=10.0, frame='#2a2624', box='#5a1830'), T(XL, YF, 3.06))
    # timber corner post + iconic galvanized pole with "13 BISTROT & TAPAS BAR" vertical banner (ref. 08!)
    g.merge(rbox(.16, .16, 2.84, .010, 'WOOD', hexc('#68462c', .26), (-2.22, 37.55, 1.42), sub=(1, 1, 3)))
    g.merge(PC.banner_sign_pole(rects['bistrot_13'], h=3.24, w=.70, bh=.94, seed=41), T(-1.72, 37.46, .002))
    put_prop(sk, PR.string_lights(np.array([-2.15, 38.6, 2.65]), np.array([0.25, 38.6, 2.65]), sag=.06, n=5, seed=53, power=.60), np.eye(4), 'string')
    sk.lights.append(light((XL, 38.90, 2.42), 26.0, (1.0, .70, .36), .12))
    put_prop(sk, PC.tapas_table_set(seed=209, cloth=False, chairs=2), T(-0.85, 38.70, .002), 'candle')
    col_box(sk, 'hull_stone_p5_bistrot13', (XL, 43.56, 2.45), (2.78, 6.56, 5.20))

    # ------------------------------------------------ 4. RIGHT NEIGHBOR: WHITE CANARIAN BALCONY HOUSE (x = 8.60 .. 12.12, y = 40.15 .. 46.82)
    X_R0, X_R1 = 8.60, 12.12; XR = (X_R0 + X_R1) * .5; HR = 7.65
    # Piazza-grade weathered lime-plaster 2.5-story Canarian townhouse stepping above Tapas Oscar (ref. 08!)
    g.merge(rbox(3.52, 6.66, HR, .016, 'WHITEWASH', hexc('#efe8da', .06), (XR, 43.48, HR * .5), sub=(6, 4, 8)))
    g.merge(rbox(3.58, 6.72, .52, .014, 'STONE', hexc('#c4baa8', .24), (XR, 43.48, .26)))
    # Top terracotta-trimmed parapet cornice & REAL 3D INSTANCED COPPI ROOF TILES on the front eave!
    g.merge(rbox(3.60, 6.74, .16, .012, 'STONE', hexc('#d8cfc0', .14), (XR, 43.48, HR + .04)))
    q_rf_p5 = np.array([[X_R0 - .04, 40.02, HR + .12], [X_R1 + .04, 40.02, HR + .12], [X_R1 + .04, 42.45, HR + .62], [X_R0 - .04, 42.45, HR + .62]])
    g.merge(grid(TN._grid_poly(q_rf_p5, 6, 0.0), 'ROOF', np.array([.54, .38, .30, .28]), 'arc').facing(np.array([0, 0, 1.0])))
    A.roof_tiles(q_rf_p5 + np.array([0, 0, .04]), sk.instances('roof_tile', A.tile_template), rng, mossy=.08)
    # Ground floor: sculpted paneled doorway & warm glowing multi-pane bodega window (no flat grey glass!)
    g.merge(_paneled_door(1.16, 2.34, 9.58, 40.12, 1.17, panels=1))
    g.merge(rbox(.84, .04, 1.26, .004, 'WINDOW', hexc('#ffe2a8', .78), (9.58, 40.08, 1.56)))
    g.merge(rbox(.04, .05, 1.26, .004, 'WOOD', dk_wood, (9.58, 40.06, 1.56)))
    g.merge(rbox(.86, .05, .04, .004, 'WOOD', dk_wood, (9.58, 40.06, 1.56)))
    g.merge(rbox(1.16, .12, 1.52, .010, 'WOOD', dk_wood, (11.15, 40.12, 1.56)))
    g.merge(rbox(.94, .04, 1.30, .004, 'WINDOW', hexc('#ffe2a8', .72), (11.15, 40.07, 1.56)))
    g.merge(rbox(.04, .05, 1.30, .004, 'WOOD', dk_wood, (11.15, 40.05, 1.56)))
    g.merge(rbox(.96, .05, .04, .004, 'WOOD', dk_wood, (11.15, 40.05, 1.56)))
    g.merge(rbox(1.26, .18, .08, .008, 'STONE', hexc('#e4ded2', .14), (11.15, 40.06, .78)))
    g.merge(_cream_awning_bay(3.38, 2.70, 2.74, 3.04, rects['tapas_restaurante'], rng), T(10.34, 40.15, 0.0))
    g.merge(PC.awning_post_flowers(h=2.76, flowers=False, seed=38), T(12.02, 37.46, .002))
    put_prop(sk, PR.string_lights(np.array([8.75, 38.6, 2.65]), np.array([11.90, 38.6, 2.65]), sag=.06, n=6, seed=54, power=.65), np.eye(4), 'string')
    sk.lights.append(light((10.35, 38.85, 2.42), 28.0, (1.0, .72, .38), .12))
    put_prop(sk, PC.tapas_table_set(seed=210, cloth=True, chairs=2), T(10.65, 38.65, .002), 'candle')
    # HERO PROJECTING DARK-WOOD CANARIAN 3-ARCH BALCONY (z = 3.92 m, ref. 08!)
    put_prop(sk, PC.canarian_balcony(w=3.26, d=.88, h=2.58, bays=3, seed=61), T(XR, 40.15, 3.92), 'facade')
    # OCHRE HANGING SIDE SIGN "TAPAS OSCAR" jutting perpendicular at x = 12.08 (visible from Av. Maritima, ref. 08!)
    # rotated 90 deg so its two faces face -X (down alley) and +X (toward Av. Maritima)!
    g.merge(PC.banner_sign_pole(rects['tapas_hang'], h=3.88, w=.68, bh=.82, seed=42), T(12.06, 39.20, .002) @ Rz(-math.pi / 2))
    col_box(sk, 'hull_stone_p5_casa_balcone', (XR, 43.48, HR * .5), (3.56, 6.72, HR + .2))

    # ------------------------------------------------ 4b. CLEAN CANARIAN STREET FACADE SCREEN FRONTING P4 LA LONJA BACK (x = 12.15..19.30, y = 38.72)
    # Seals the south rear wall of P4's La Lonja pavilion seamlessly with weathered lime plaster, stone plinth, shuttered windows & sconce!
    g.merge(rbox(7.16, .24, 3.96, .014, 'WHITEWASH', hexc('#efe8da', .06), (15.72, 38.72, 1.98), sub=(10, 1, 5)))
    g.merge(rbox(7.22, .30, .48, .012, 'STONE', hexc('#c4baa8', .24), (15.72, 38.72, .24)))
    g.merge(rbox(7.20, .28, .12, .010, 'PAINTMETAL', PC.BLUE, (15.72, 38.72, 3.24)))
    g.merge(rbox(7.22, .30, .09, .010, 'STONE', hexc('#dfd7c8', .18), (15.72, 38.72, 3.98)))
    for wx_ in (14.10, 17.35):
        g.merge(rbox(1.06, .10, 1.22, .008, 'PAINTMETAL', PC.BLUE, (wx_, 38.58, 1.65)))
        g.merge(rbox(.86, .03, 1.02, .004, 'GLASS', hexc('#f2bc6e', .18), (wx_, 38.522, 1.65)))
        g.merge(rbox(.045, .025, 1.04, .003, 'PAINTMETAL', PC.BLUE, (wx_, 38.502, 1.65)))
        g.merge(rbox(.88, .025, .045, .003, 'PAINTMETAL', PC.BLUE, (wx_, 38.502, 1.65)))
        g.merge(rbox(1.16, .16, .07, .008, 'STONE', hexc('#eae6dd', .12), (wx_, 38.55, 1.02)))
    put_prop(sk, PC.coastal_sconce(28, power=.88), T(15.72, 38.58, 2.38), 'facade')

    # ------------------------------------------------ 5. SOUTH SIDE OF CALLE IGLESIA (2 Piazza-Grade Canarian Alley Houses, x = 1.85 .. 16.3, y = 28.65 .. 32.3)
    # Cleanly clears the downhill beach street (y = 21.4..28.6) between ALE-HOP and SUPERMARKET!
    def alley_style(plaster_col='#efe7d8', accent=PC.BLUE, shutter_col='#355e8c'):
        pc_ = hexc(plaster_col, .16)
        return canario(dict(
            plaster=pc_, plaster2=mulc(pc_, .94), h2=3.25, base=hexc('#cec5b4', .22), trim=hexc('#dfd6c6', .18),
            shutter=hexc(shutter_col, .20), door=hexc('#4f3320', .20), iron=hexc('#282b30', .24),
            sill=hexc('#dfd7c8', .18), tile=hexc('#b86042', .22), glass=hexc('#d6e0e8', .08),
            plinth=.54, sur='stone', strings=(3.28,), bands=(), string_sides=(0, 1, 2, 3),
            wallmat='PLASTER', sh='open', damage=.18,
        ), vecchia=True)
    roof_flat = dict(type='flat', parapet=.58, t=.25, coping=hexc('#dfd7c8', .18))

    south_specs = [
        # (name, x0, x1, H, plaster, accent, shutter, seed)
        ('hull_stone_p5_sud1',  1.85,  9.80, 6.55, '#f0e8d8', PC.BLUE,           '#355e8c', 71),
        ('hull_stone_p5_sud2',  9.80, 16.30, 6.85, '#eae0ce', PC.BLUE,           '#4a6d5a', 73),
    ]
    for si, (cname, sx0, sx1, sH, pcol, acc, shc, ssd) in enumerate(south_specs):
        sw = sx1 - sx0
        # face 0 = North (+Y) facing Tapas Oscar across Calle Iglesia! (polygon CCW: (x1, 32.3) -> (x0, 32.3) -> (x0, 28.65) -> (x1, 28.65))
        fac_s = {
            0: [
                dict(t='door', x=sw * .26, w=1.02, h=2.24, arch=1, sur='stone', trim=acc),
                dict(t='win',  x=sw * .68, w=1.08, h=1.24, z=1.32, sw=.14, lit=.42, box=True),
                dict(t='win',  x=sw * .28, w=1.02, h=1.22, z=4.22, sw=.14, lit=.65, box=True),
                dict(t='win',  x=sw * .70, w=1.02, h=1.22, z=4.22, sw=.14, lit=.48, box=True),
            ],
            1: [],
            2: [],
            3: [dict(t='win', x=1.8, w=.92, h=1.12, z=4.22, sw=.14, lit=.32)] if si == 1 else [],
        }
        fr_s = TN.building(sk, cname, [(sx1, 32.30), (sx0, 32.30), (sx0, 28.65), (sx1, 28.65)], sH, alley_style(pcol, acc, shc), fac_s, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=ssd, wob=.015)
        Ms = fr_s[0][0]
        # Warm wall lantern beside each door illuminating Calle Iglesia at blue hour
        put_prop(sk, PC.coastal_sconce(20 + si, power=.92), Ms @ T(sw * .46, 0, 2.38), 'facade')
        # Terracotta potted plant beside each south entrance
        for ox_ in (sw * .11, sw * .86):
            pt = apply(Ms, [[ox_, -.36, .003]])[0]
            kd = 'orcio' if si == 1 else 'classic'; sz = .44
            psd_ = 620 + si * 2 + int(ox_ > sw * .5)
            g.merge(PR.terracotta_pot(kd, size=sz, seed=psd_), T(pt[0], pt[1], pt[2]))
            sh_ = PR.pot_info(kd, sz)['soil_z'] + pt[2]
            pl_ = P.agave_or_aloe(seed=psd_, kind='agave', r=.30) if si == 1 else P.geranium(seed=psd_, color='#c42632', cascade=True, r=.18)
            add_plant(sk, pl_, T(pt[0], pt[1], sh_) @ Rz(float(rng.uniform(0, TAU))))
        if si == 1:
            # Lush pink bougainvillea climbing the warm-sand house directly across from Tapas Oscar!
            add_plant(sk, P.climber(1.35, 4.90, seed=425, kind='bougainvillea', start_points=[.22], coverage=.36, density=.90), Ms @ T(sw * .48, -.035, 0))

    # Window flower boxes on all south-alley sill anchors
    for idx_a, a in enumerate(sk.anchors):
        if a['kind'] == 'sill':
            Lw = a['w'] * .92; m = a['m']
            g.merge(PR.planter_box(Lw, seed=90 + idx_a, depth=.19, height=.16), m @ T(0, 0, -.004))
            add_plant(sk, P.geranium_box(Lw - .06, seed=190 + idx_a, color=[GERA_COLS[idx_a % len(GERA_COLS)], '#f2efe8'], cascade=.7), m @ T(0, 0, .16))

    # ------------------------------------------------ 6. EAST ALLEY FESTOON LIGHTS LINKING TAPAS OSCAR TO AV. MARITIMA (x = 12.2 .. 23.8)
    # 3 cheerful diagonal festoon string lights overhead across the east Calle Iglesia pedestrian passage (z = 4.6..4.9 m)!
    put_prop(sk, PR.string_lights(np.array([12.15, 39.20, 4.75]), np.array([14.80, 32.35, 4.75]), sag=.35, n=9, seed=56, power=.70), np.eye(4), 'string')
    put_prop(sk, PR.string_lights(np.array([15.20, 38.80, 4.65]), np.array([18.40, 32.35, 4.65]), sag=.35, n=9, seed=57, power=.70), np.eye(4), 'string')
    put_prop(sk, PR.string_lights(np.array([18.80, 38.80, 4.65]), np.array([22.80, 32.35, 4.65]), sag=.38, n=10, seed=58, power=.72), np.eye(4), 'string')
    # Tall coastal blue lamp at the east entry corner of Calle Iglesia (x = 22.8, y = 38.2) + terracotta planters
    put_prop(sk, PC.lamp_tall(seed=9, h=4.75, power=1.15), T(22.85, 38.25, .003), 'street')
    for pi_, (px_, py_, kd_, sz_, pl_fn) in enumerate((
        (13.10, 38.35, 'orcio', .48, lambda: P.agave_or_aloe(seed=640, kind='agave', r=.33)),
        (19.60, 38.35, 'classic', .44, lambda: P.geranium(seed=641, color='#d84558', cascade=True, r=.18)),
    )):
        g.merge(PR.terracotta_pot(kd_, size=sz_, seed=640 + pi_), T(px_, py_, .003))
        sh_ = PR.pot_info(kd_, sz_)['soil_z'] + .003
        add_plant(sk, pl_fn(), T(px_, py_, sh_) @ Rz(float(rng.uniform(0, TAU))))

    # Piazza-grade Calle Iglesia street life: menu chalkboard, citrus fruit crate, curb grass tufts, sleeping tabby cat & 2 pigeons!
    from . import props_animals as PAN
    g.merge(PR.chalkboard(seed=555), T(0.85, 36.85, .003) @ Rz(math.radians(-22)))
    g.merge(PR.fruit_crate('lemons', seed=556), T(12.65, 38.42, .003) @ Rz(math.radians(14)))
    g.merge(PAN.cat_sleeping(seed=557, coat='tabby', size=1.0), T(13.85, 32.68, .004) @ Rz(math.radians(-35)))
    g.merge(PAN.pigeon(pose='stand', seed=558), T(15.2, 35.8, .004) @ Rz(math.radians(140)))
    g.merge(PAN.pigeon(pose='peck',  seed=559), T(15.65, 35.45, .004) @ Rz(math.radians(-25)))
    weed_p5 = [[wx_, 32.48 + float(rng.uniform(-.04, .06)), .004] for wx_ in np.linspace(2.2, 16.0, 14)]
    add_plant(sk, P.ground_scatter(np.array(weed_p5), seed=560, mix='joints', scale=.78), np.eye(4))
    # Subtle warm alley street bounce light near the east entrance & west corner
    sk.lights.append(light((17.5, 35.6, 3.8), 26.0, (1.0, .74, .42), .20))
    sk.lights.append(light((4.5, 34.8, 3.6), 24.0, (1.0, .74, .42), .20))

    sk.spots.update(
        tapas_front=(4.5, 35.5, 0.0),
        tapas_terrace=(4.5, 38.2, 0.0),
        alley_east=(17.5, 35.6, 0.0),
    )
    return sk
