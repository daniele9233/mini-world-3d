# -*- coding: utf-8 -*-
"""Portion P6 of Corralejo (docs/PROMPT_CORRALEJO.md): Av. Ntra. Sra. del Carmen, Roundabout, Piazza ALE-HOP / Sabina & Paseo Sur.
Piazza-grade detail modeled directly from references 01, 02 and Daniele's Street View refs:
- Roundabout at (-6.0, 7.5) with dark volcanic asphalt carriageway, white zebra crosswalk & yield markings, raised pink-curb
  central island with agave/succulents & blue roundabout sign, seamlessly joining P2 FV-104 (south) and Paseo Sur (east).
- West side of Av. del Carmen (x = -20.16..-13.0, on a pink-tile joint; their backs face C. J. S. Elcano): 3-story white/caramel corner building, 3-story EDELWEISS & Canarian
  green-balcony commercial blocks meeting P4 Fogalera at y=38.4, lined with 4 clipped round-canopy Ficus street trees.
- East side of Av. del Carmen (x = 1.8..16.4): sleek modern white-parapet & charcoal-fascia shopping arcade (Sabina BEAUTY &
  FASHION, ALE-HOP) with recessed glowing displays, plus Canarian house fronting Paseo Sur & backing P4/P5.
- Signature street furniture: yellow/white directional signpost (policia/centro/puerto/LA OLIVA), tubular bike rack with 3 bikes,
  5 black pedestrian bollards (paletti neri), iconic laminated-wood solar ring sculpture (scultura ad anello, ref. 02),
  and 7 silver-grey arched street lamps (lampioni grigi ad arco doppio).
Authored flat in Corralejo's local frame (planet_layout.CORR), bent onto the planet by build_corralejo.py."""
import math
import numpy as np
from .core import *
from .canario import canario
from . import town as TN, arch as A, ground as GR, planet as PL, planet_layout as L, props_canarie as PC, plants_canarie as PLC, signs, signs_carmen, plants_trees2 as PT2
from .props_util import light, rng_, smooth, rbox, mulc, bar, rod, revolve, age
from .lungomare import (
    h_analytic, keep_faces, tris_of, col_mesh, col_box, add_plant, put_prop, GERA_COLS,
)


# Clean smooth render for the refined example zone (RENDER material: alpha 0 = no dirt; docs/CORRALEJO_ESEMPIO_PIANO.md).
WHITE_R = hexc('#f3f1eb', 0.0); WARM_R = hexc('#ede7dc', 0.0); CREAM_R = hexc('#efe5cc', 0.0)


def _bevel_tiles(x0, x1, y0, y1, sx, sy, rng, pal, z_fn, mat='SLABS', keep_fn=None,
                 mortar_hex='#948880', border_fn=None, border_pal=None, stagger=0.5, joint=0.0060):
    """Piazza-grade vectorized 3D beveled running-bond stone/terracotta tile paving with warm shallow lime-sand mortar bed."""
    g = Geo()
    # Warm shallow mortar bedding sheet cleanly underneath the beveled tile joints (zero black crevice lines!)
    nx_m = max(4, int(round((x1 - x0) / 1.0)))
    ny_m = max(4, int(round((y1 - y0) / 1.0)))
    Xm, Ym = np.meshgrid(np.linspace(x0, x1, nx_m), np.linspace(y0, y1, ny_m), indexing='ij')
    Zm = z_fn(Xm, Ym) - .0075
    Pm = np.stack([Xm, Ym, Zm], -1)
    mg = grid(Pm, 'STONEFINE', hexc(mortar_hex, .20), Pm[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    if keep_fn is not None:
        xc_m = .5 * (Xm[:-1, :-1] + Xm[1:, 1:]); yc_m = .5 * (Ym[:-1, :-1] + Ym[1:, 1:])
        keep_faces(mg, keep_fn(xc_m, yc_m))
    g.merge(mg)

    ny = max(1, int(round((y1 - y0) / sy))); dy = (y1 - y0) / ny
    rects = []
    for j in range(ny):
        ya, yb = y0 + j * dy, y0 + (j + 1) * dy
        off = (sx * stagger) if (j % 2) else 0.0
        xs = [x0]; x = x0 + (sx - off if off else sx)
        while x < x1 - .12: xs.append(x); x += sx
        xs.append(x1)
        for xa, xb in zip(xs[:-1], xs[1:]):
            if xb - xa <= .06: continue
            cx_, cy_ = (xa + xb) * .5, (ya + yb) * .5
            if keep_fn is not None and not keep_fn(cx_, cy_): continue
            rects.append((xa, xb, ya, yb))
    if not rects:
        return g
    R = np.array(rects, float); n = len(R); h = .028; bev = .0075
    cx = (R[:, 0] + R[:, 1]) * .5; cy = (R[:, 2] + R[:, 3]) * .5
    hx = np.maximum((R[:, 1] - R[:, 0]) * .5 - joint * .5, .015)
    hy = np.maximum((R[:, 3] - R[:, 2]) * .5 - joint * .5, .015)
    zc = z_fn(cx, cy) + .0025 * fbm(np.c_[cx * .28, cy * .28, np.zeros(n)], 3, 61) + rng.normal(0, .0010, n)
    # Local slope along X for sloped streets (like downhill beach street!)
    sx_sl = (z_fn(cx + .25, cy) - z_fn(cx - .25, cy)) / .50
    sy_sl = (z_fn(cx, cy + .25) - z_fn(cx, cy - .25)) / .50
    gx = sx_sl + rng.normal(0, .0015, n); gy = sy_sl + rng.normal(0, .0015, n)
    b = np.minimum(bev, np.minimum(hx, hy) * .35)
    c4 = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)
    def ring(rx, ry, dz):
        px = cx[:, None] + c4[None, :, 0] * rx[:, None]
        py = cy[:, None] + c4[None, :, 1] * ry[:, None]
        pz = zc[:, None] + dz + (px - cx[:, None]) * gx[:, None] + (py - cy[:, None]) * gy[:, None]
        return np.stack([px, py, pz], -1)
    V = np.concatenate([ring(hx, hy, -h), ring(hx, hy, -bev * .75), ring(hx - b, hy - b, 0.0)], 1)
    i = np.arange(4); k = (i + 1) % 4
    F_one = np.concatenate([np.stack([i, k, 4 + k, 4 + i], 1), np.stack([4 + i, 4 + k, 8 + k, 8 + i], 1), np.array([[8, 9, 10, 11]])])
    FF = (F_one[None] + (np.arange(n) * 12)[:, None, None]).reshape(-1, 4)
    p1 = np.array(pal)[:, :3]; col_ = p1[rng.integers(len(p1), size=n)]
    if border_fn is not None and border_pal is not None:
        p2 = np.array(border_pal)[:, :3]; cb = p2[rng.integers(len(p2), size=n)]
        col_ = np.where(border_fn(cx, cy)[:, None], cb, col_)
    pat = fbm(np.c_[cx * .24, cy * .24, np.full(n, 4.1)], 3, 65)
    col_ = col_ * (1 + rng.normal(0, .048, (n, 1)) + .075 * pat[:, None]) * (1 + rng.normal(0, .009, (n, 3)))
    t = np.empty((n, 12, 4)); t[..., :3] = np.clip(col_, .04, 1)[:, None]; t[..., 3] = .14
    t[:, :4, :3] *= .82; t[:, 4:8, :3] *= .92; t[:, :4, 3] = .38; t[:, 4:8, 3] = .24
    uo = rng.uniform(0, 6, (n, 1, 2)); uv_v = V[..., :2] + uo
    g.add(V.reshape(-1, 3), FF, mat, t.reshape(-1, 4), uv_v.reshape(-1, 2)[FF])
    return g

def _pink_grid(x0, x1, y0, y1, step=.55, z=0.0, mask_fn=None, rng=None):
    """Av. del Carmen dusty-rose/terracotta tiled pedestrian sidewalk grid (mattonelle rosate, refs 01 & 02)."""
    xs = np.arange(x0, x1 + 1e-4, step); ys = np.arange(y0, y1 + 1e-4, step)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    P = np.stack([X, Y, np.full_like(X, z)], -1)
    q = P.reshape(-1, 3)
    # subtle per-tile warm dusty-rose/terracotta tonal variation + mortar micro-variation
    n1 = fbm(np.c_[q[:, :2] * .38, np.full(len(q), 3.1)], 3, 61)
    n2 = fbm(np.c_[q[:, :2] * 1.65, np.full(len(q), 7.2)], 2, 62)
    tx = np.floor(q[:, 0] / .55).astype(int); ty = np.floor(q[:, 1] / .55).astype(int)
    chk = ((tx * 31 + ty * 17) % 5) * .014 - .028
    base = np.array(hexc('#c79b8b')[:3])[None]
    c = base * (.95 + .055 * n1 + .025 * n2 + chk)[:, None]
    tn = np.c_[np.clip(c, 0, 1), np.full(len(q), .20)].reshape(X.shape + (4,))
    g = grid(P, 'STONE', tn, P[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    if mask_fn is not None:
        xc = .5 * (X[:-1, :-1] + X[1:, 1:]); yc = .5 * (Y[:-1, :-1] + Y[1:, 1:])
        keep_faces(g, mask_fn(xc, yc))
    return g

def _asphalt_strip(x0, x1, y0, y1, step=.60, z=.016, mask_fn=None):
    """Dark weathered Canarian asphalt carriageway sheet."""
    xs = np.arange(x0, x1 + 1e-4, step); ys = np.arange(y0, y1 + 1e-4, step)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    P = np.stack([X, Y, np.full_like(X, z)], -1)
    q = P.reshape(-1, 3)
    n1 = fbm(np.c_[q[:, :2] * .42, np.full(len(q), 4.4)], 3, 63)
    c = np.array(hexc('#3d3f44')[:3])[None] * (.92 + .10 * n1)[:, None]
    tn = np.c_[np.clip(c, 0, 1), np.full(len(q), .22)].reshape(X.shape + (4,))
    g = grid(P, 'ASPHALT', tn, P[..., :2].reshape(-1, 2)).facing(np.array([0, 0, 1.0]))
    if mask_fn is not None:
        xc = .5 * (X[:-1, :-1] + X[1:, 1:]); yc = .5 * (Y[:-1, :-1] + Y[1:, 1:])
        keep_faces(g, mask_fn(xc, yc))
    return g

def _sign_panel_xy(rect, cx, cy, z0, z1, w, face='-x', mat='SIGN'):
    """Crisp single-sided sign rectangle placed flush on a shopfront fascia facing -X, +X, -Y, or +Y.
    mat = atlas material: 'SIGN' (signs.py) or 'SIGN_CARMEN' (signs_carmen.py)."""
    g = Geo(); u0, v0, u1, v1 = rect; hw = w * .5
    if face == '-x':
        V = [[cx, cy + hw, z0], [cx, cy - hw, z0], [cx, cy - hw, z1], [cx, cy + hw, z1]]
    elif face == '+x':
        V = [[cx, cy - hw, z0], [cx, cy + hw, z0], [cx, cy + hw, z1], [cx, cy - hw, z1]]
    elif face == '-y':
        V = [[cx - hw, cy, z0], [cx + hw, cy, z0], [cx + hw, cy, z1], [cx - hw, cy, z1]]
    else:
        V = [[cx + hw, cy, z0], [cx - hw, cy, z0], [cx - hw, cy, z1], [cx + hw, cy, z1]]
    UV = np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]])
    g.add(V, [[0, 1, 2, 3]], mat, (1, 1, 1, 0), UV)
    return g


def _barrel_awning(w, d, zt, zv, hv, tint, seg=9, nx=4):
    """Fabric barrel (quarter-round) awning on a wall: wall plane y = 0, it protrudes to -Y. The curve runs from the wall at zt
    down to the front edge (y = -d, z = zv), then a straight valance hv tall hangs below it; quarter-round end caps."""
    g = Geo(); t = np.linspace(0, math.pi / 2, seg); prof = np.c_[-d * np.sin(t), zv + (zt - zv) * np.cos(t)]
    prof = np.r_[prof, [[-d, zv - hv]]]; xs = np.linspace(-w / 2, w / 2, nx + 1)
    P = np.stack([np.c_[np.full(len(prof), x), prof[:, 0], prof[:, 1]] for x in xs], 0)
    g.merge(grid(P, 'FABRIC', tint, 'arc').facing(np.array([0, -1.0, .6])))
    cap = np.r_[prof, [[0.0, zv - hv]]]; n = len(cap); F = [[n - 1, i, i + 1] for i in range(n - 2)]
    for sx in (-1, 1):
        V = np.c_[np.full(n, sx * w / 2), cap]; g.add(V, [(f if sx > 0 else f[::-1]) + [-1] for f in F], 'FABRIC', tint)
    return g


def _sign_h(rect, w):
    """Height that keeps the atlas aspect of a sign rectangle at width w (the atlases are square)."""
    u0, v0, u1, v1 = rect; return w * (v1 - v0) / (u1 - u0)


def _celosia(x0, x1, y, z0, h, tint, face='-y', cell=.20):
    """Canarian celosia parapet as in the video: a 0.10 m thick wall of cement blocks, each pierced by a cross, between two
    end posts, a bottom rail and a top coping. Front facing -Y (or +Y); x0..x1 along X, from z0 up to z0 + h."""
    g = Geo(); t = .10; post = .10; rail = .06; cop = .07; L_ = x1 - x0
    nx = max(1, int(round((L_ - 2 * post) / cell))); cw = (L_ - 2 * post) / nx
    hz = h - rail - cop; nz = max(1, int(round(hz / cell))); chh = hz / nz
    a = .26 * min(cw, chh); Lu, Lv = .70 * cw, .70 * chh; yf, yb = -t * .5, t * .5
    rects = [(-cw / 2, cw / 2, -chh / 2, -Lv / 2), (-cw / 2, cw / 2, Lv / 2, chh / 2), (-cw / 2, -Lu / 2, -Lv / 2, Lv / 2), (Lu / 2, cw / 2, -Lv / 2, Lv / 2),
             (-Lu / 2, -a / 2, -Lv / 2, -a / 2), (a / 2, Lu / 2, -Lv / 2, -a / 2), (-Lu / 2, -a / 2, a / 2, Lv / 2), (a / 2, Lu / 2, a / 2, Lv / 2)]
    Q = []
    for u0, u1, v0, v1 in rects:                                   # solid block faces, front (-Y) and back (+Y)
        Q.append([(u0, yf, v0), (u1, yf, v0), (u1, yf, v1), (u0, yf, v1)]); Q.append([(u1, yb, v0), (u0, yb, v0), (u0, yb, v1), (u1, yb, v1)])
    hole = [(a / 2, -Lv / 2), (a / 2, -a / 2), (Lu / 2, -a / 2), (Lu / 2, a / 2), (a / 2, a / 2), (a / 2, Lv / 2), (-a / 2, Lv / 2), (-a / 2, a / 2),
            (-Lu / 2, a / 2), (-Lu / 2, -a / 2), (-a / 2, -a / 2), (-a / 2, -Lv / 2)]
    for k in range(12):                                            # walls of the cross-shaped hole, facing into it
        (pu, pv), (qu, qv) = hole[k], hole[(k + 1) % 12]
        Q.append([(pu, yf, pv), (qu, yf, qv), (qu, yb, qv), (pu, yb, pv)])
    Qt = np.array(Q, float).reshape(-1, 3); nq = len(Q)
    cu = -L_ / 2 + post + (np.arange(nx) + .5) * cw; cz = rail + (np.arange(nz) + .5) * chh
    off = np.array([[u, 0.0, zc] for u in cu for zc in cz])
    V = (Qt[None] + off[:, None]).reshape(-1, 3); F = (np.arange(4)[None, None] + 4 * np.arange(nq)[None, :, None] + (4 * nq) * np.arange(len(off))[:, None, None]).reshape(-1, 4)
    g.add(V, F, 'RENDER', tint)
    for sx in (-1, 1):
        g.merge(rbox(post, t + .02, h - cop, .006, 'RENDER', tint, (sx * (L_ / 2 - post / 2), 0, (h - cop) / 2)))
    g.merge(rbox(L_ - 2 * post, t, rail, .004, 'RENDER', tint, (0, 0, rail / 2)))
    g.merge(rbox(L_ + .04, t + .06, cop, .008, 'RENDER', tint, (0, 0, h - cop / 2)))
    return Geo().merge(g, T((x0 + x1) / 2, y, z0) @ (Rz(math.pi) if face == '+y' else np.eye(4)))


def _aframe_board(rect, w=.60, h=.95, frame_tint=hexc('#2f63a8', .2)):
    """Folding A-frame pavement board with the same SIGN_CARMEN sign on both boards; origin on the ground, boards facing +/-Y."""
    g = Geo(); b = Geo(); u0, v0, u1, v1 = rect; a = math.radians(11); t = .024; fw = .04; hw = w * .5 - fw
    b.merge(rbox(w, t, h, .006, 'WOODPAINT', frame_tint, (0, -t * .5, h * .5)))
    z0, z1 = fw + .06, h - fw
    b.add([[hw, .002, z0], [-hw, .002, z0], [-hw, .002, z1], [hw, .002, z1]], [[0, 1, 2, 3]], 'SIGN_CARMEN', (1, 1, 1, 0),
          np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]]))
    M = T(0, h * math.sin(a) + .014, 0) @ Rx(a)                    # boards lean together, top edges meeting at the hinge
    g.merge(b, M); g.merge(b, Rz(math.pi) @ M)
    g.merge(rod([[-w * .45, 0, h * math.cos(a) - .01], [w * .45, 0, h * math.cos(a) - .01]], .008, 'IRON', hexc('#2a2c30', .2), 6))
    return g


def _poster_stand(rect, w=.70, h=1.10):
    """Rolling poster stand: white frame on a black base with 4 small wheels, the same poster on both faces (+/-Y)."""
    g = Geo(); u0, v0, u1, v1 = rect; fw = .035; d = .05; zb = .16
    g.merge(rbox(w + .10, .42, .06, .010, 'PAINTMETAL', hexc('#1c1c1e', .14), (0, 0, .085)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.merge(rod([[sx * (w * .5 - .02), sy * .17 - .02, .028], [sx * (w * .5 - .02), sy * .17 + .02, .028]], .028, 'PAINTMETAL', hexc('#111113', .2), 10))
    g.merge(rbox(w, d, h, .010, 'PAINTMETAL', hexc('#f2f2ef', .08), (0, 0, zb + h * .5)))
    for sx in (-1, 1):                                             # two short posts from the base to the frame
        g.merge(rbox(.035, .035, zb - .10, .004, 'PAINTMETAL', hexc('#1c1c1e', .14), (sx * (w * .5 - .10), 0, (zb + .10) * .5)))
    hw = w * .5 - fw; z0, z1 = zb + fw, zb + h - fw
    for sg in (1, -1):
        y = sg * (d * .5 + .002)
        P4 = ([[hw, y, z0], [-hw, y, z0], [-hw, y, z1], [hw, y, z1]] if sg > 0 else [[-hw, y, z0], [hw, y, z0], [hw, y, z1], [-hw, y, z1]])
        g.add(P4, [[0, 1, 2, 3]], 'SIGN_CARMEN', (1, 1, 1, 0), np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]]))
    return g

def _wall_bay(x0w, x1w, y0w, y1w, zb, zt, wx0, wx1, wz0, wz1, y_back, mat, tint, cell=.60):
    """Solid wall x0w..x1w, y0w..y1w (front at y1w), zb..zt with the shop-window opening wx0..wx1, wz0..wz1 left open in front
    of y_back: back block, two jambs, lintel and plinth. Faces of at most `cell` m, so the per-vertex bake stays even."""
    g = Geo()
    def bx(xa, xb, ya, yb, za, zc):
        sx, sy, sz = xb - xa, yb - ya, zc - za
        if min(sx, sy, sz) <= 1e-4: return
        g.merge(rbox(sx, sy, sz, .003, mat, tint, ((xa + xb) * .5, (ya + yb) * .5, (za + zc) * .5),
                     sub=(max(1, math.ceil(sx / cell)), 1, max(1, math.ceil(sz / cell)))))
    bx(x0w, x1w, y0w, y_back, zb, zt)              # back block behind the display
    bx(x0w, wx0, y_back, y1w, zb, zt)              # left jamb
    bx(wx1, x1w, y_back, y1w, zb, zt)              # right jamb
    bx(wx0, wx1, y_back, y1w, wz1, zt)             # lintel
    bx(wx0, wx1, y_back, y1w, zb, wz0)             # plinth
    return g


def _alehop_cow():
    """Iconic Corralejo ALE-HOP life-size black-and-white spotted Holstein cow statue standing outside the corner shop (Photo 4!)."""
    g = Geo()
    w_c = hexc('#f4f2ec', .06); b_c = hexc('#1e2024', .16); p_c = hexc('#d8a09c', .14); h_c = hexc('#d6c6a4', .16)
    # Torso barrel + chest + hindquarters
    g.merge(rbox(1.18, .54, .56, .16, 'WHITEWASH', w_c, (0.0, 0.0, .92), sub=(4, 3, 3)))
    g.merge(rbox(.46, .52, .52, .14, 'WHITEWASH', w_c, (.42, 0.0, .94)))
    # Crisp black Holstein cow spots hugging both flanks & back
    for sx, sy, sz, lx, ly, lz in (
        (-.18,  .25,  .96, .42, .08, .32),
        ( .22,  .25,  .88, .32, .08, .28),
        (-.36, -.25,  .90, .38, .08, .30),
        ( .14, -.25,  .98, .36, .08, .26),
        ( .02,  .00, 1.18, .46, .34, .08),
    ):
        g.merge(rbox(lx, ly, lz, .035, 'PAINTMETAL', b_c, (sx, sy, sz)))
    # 4 legs + dark hooves
    for lx in (-.42, .40):
        for ly in (-.17, .17):
            g.merge(rbox(.11, .11, .68, .028, 'WHITEWASH', w_c, (lx, ly, .36)))
            g.merge(rbox(.12, .12, .10, .020, 'PAINTMETAL', b_c, (lx, ly, .05)))
    # Neck + cute cow head + pink muzzle + ears + small cream horns + dark eyes + brown leather collar & brass cowbell (strada.mp4 f_010!)
    g.merge(rbox(.32, .32, .34, .08, 'WHITEWASH', w_c, (.58, 0.0, 1.12)))
    g.merge(rbox(.08, .36, .38, .02, 'WOOD', hexc('#8e5226', .24), (.54, 0.0, 1.06)))
    g.merge(rbox(.09, .09, .14, .02, 'BRASS', hexc('#b89444', .20), (.60, 0.0, .86)))
    g.merge(rbox(.36, .30, .30, .08, 'WHITEWASH', w_c, (.78, 0.0, 1.24)))
    g.merge(rbox(.18, .26, .18, .05, 'WHITEWASH', p_c, (.94, 0.0, 1.16)))
    for sy in (-.18, .18):
        g.merge(rbox(.08, .16, .07, .02, 'PAINTMETAL', b_c, (.74, sy * 1.15, 1.32)))
        g.merge(rbox(.05, .05, .14, .015, 'STONE', h_c, (.74, sy * .65, 1.42)))
        g.merge(rbox(.04, .04, .04, .01, 'PAINTMETAL', b_c, (.86, sy * .72, 1.28)))
    # Tail + dark tuft
    g.merge(rod(np.array([[-.58, 0.0, 1.05], [-.66, 0.0, .62]]), .022, 'WHITEWASH', w_c, 8, caps=True))
    g.merge(rbox(.07, .07, .14, .025, 'PAINTMETAL', b_c, (-.66, 0.0, .54)))
    return g

def _shop_window(g, sk, x_face, y0, y1, z0, z1, face='-x', depth=2.15, bg_col='#f0dec2', shelves=False, rng=None, accents=None):
    """Piazza-grade recessed brightly-lit artisanal boutique/grocery shopfront along X=x_face with slim dark mullions,
    sculpted ceramic amphorae, wicker baskets, dress-form display mannequins & warm brass pendant lamps (zero boxy cubes!)."""
    sgn = -1.0 if face == '-x' else 1.0
    ym = (y0 + y1) * .5; w = y1 - y0; h = z1 - z0; zm = (z0 + z1) * .5
    x_in = x_face - sgn * depth
    # warm sunlit interior retail walls (back wall + ceiling + timber/stone floor + 2 side walls)
    ic = hexc(bg_col, .06)
    g.merge(rbox(.08, w, h, .005, 'RENDER', ic, (x_in, ym, zm)))
    g.merge(rbox(depth, w, .08, .005, 'WHITEWASH', mulc(ic, .96), (x_face - sgn * depth * .5, ym, z1 - .04)))
    g.merge(rbox(depth, w, .08, .005, 'WOOD', hexc('#b8946c', .16), (x_face - sgn * depth * .5, ym, z0 + .04)))
    for sy in (y0 + .04, y1 - .04):
        g.merge(rbox(depth, .08, h, .005, 'RENDER', mulc(ic, .92), (x_face - sgn * depth * .5, sy, zm)))
    # Hanging warm brass boutique dome pendant lamps inside every shopfront!
    for ly_ in np.linspace(y0 + w * .28, y1 - w * .28, 2):
        lx_ = x_face - sgn * min(.62, depth * .45)
        g.merge(rod([[lx_, ly_, z1 - .04], [lx_, ly_, z1 - .44]], .007, 'IRON', hexc('#282a2e', .18), 5))
        g.merge(revolve([(.02, .14), (.12, .08), (.17, .0), (.15, .0), (.10, .07)], 'BRASS', hexc('#d6a446', .10), 12), T(lx_, ly_, z1 - .54))
        g.merge(sphere(.048, 'LAMP', hexc('#ffecc4', 1.35), 1, (1, 1, 1), (lx_, ly_, z1 - .50)))
    # Artisanal 3D merchandise displays (zero flat plastic cubes!)
    sh_x = x_in + sgn * min(.26, depth * .46)
    if shelves:
        # Back-wall oak shelves stocked with sculpted ceramic bottles, amphorae & woven wicker baskets!
        for sz_i, sz in enumerate(np.linspace(z0 + .52, z1 - .52, 3)):
            g.merge(rbox(min(.30, depth * .52), w - .26, .036, .005, *(('WOOD', hexc('#a67c52', .18)) if accents is None else ('WOODPAINT', hexc('#f2f0ea', .06))), (sh_x, ym, sz)))
            n_it = max(3, int((w - .45) / .52))
            for k, sy_ in enumerate(np.linspace(y0 + .38, y1 - .38, n_it)):
                kind_i = (k + sz_i) % 3
                if kind_i == 0:
                    # Sculpted Mediterranean ceramic amphora/perfume bottle
                    vc = (accents or ('#e8dfd0', '#386494', '#c86a48', '#d8a846'))[(k + sz_i) % 4]
                    g.merge(revolve([(.004, 0), (.058, 0), (.078, .09), (.068, .18), (.030, .24), (.042, .29), (.004, .30)],
                                    'CERAMIC', hexc(vc, .10), 12), T(sh_x + sgn * .02, sy_, sz + .018))
                elif kind_i == 1:
                    # Woven coastal wicker storage basket with folded linen
                    g.merge(revolve([(.004, 0), (.10, 0), (.125, .15), (.115, .16), (.092, .02)], *(('WICKER', hexc('#b88e58', .20)) if accents is None else ('FABRIC', hexc(accents[(k + sz_i + 1) % len(accents)], .10))), 12),
                            T(sh_x + sgn * .02, sy_, sz + .018))
                else:
                    # Tall glass olive-oil / wine / skincare bottle trio
                    for dy_b, bh_b, bc_b in (((-.06, .28, '#2a4e28'), (.06, .24, '#c48a34')) if accents is None else ((-.06, .28, accents[(k + 2) % len(accents)]), (.06, .24, accents[(k + 3) % len(accents)]))):
                        g.merge(revolve([(.003, 0), (.034, 0), (.036, .14), (.014, .21), (.016, bh_b), (.003, bh_b)],
                                        'CERAMIC', hexc(bc_b, .12), 10), T(sh_x + sgn * .02, sy_ + dy_b, sz + .018))
    else:
        # Boutique window: wooden display pedestals with sculpted torso dress-forms, woven sun-hats & ceramic urns!
        for k, sy_ in enumerate(np.linspace(y0 + 1.05, y1 - 1.05, max(2, int(w / 2.0)))):
            px_d = x_face - sgn * min(.78, depth * .46)
            g.merge(revolve([(.005, 0), (.28, 0), (.28, .48), (.30, .52), (.005, .52)], 'STONE', hexc('#e8e0d2', .12), 16), T(px_d, sy_, z0 + .04))
            # Sculpted boutique dress-form torso mannequin on turned wooden stand!
            mc = ('#d8a448', '#386898', '#c85848', '#e8dfd0')[k % 4]
            g.merge(rod([[px_d, sy_, z0 + .54], [px_d, sy_, z0 + 1.02]], .016, 'WOOD', hexc('#68462c', .18), 8))
            g.merge(revolve([(.004, 0), (.16, .02), (.13, .16), (.11, .30), (.17, .46), (.14, .58), (.055, .64), (.050, .70), (.004, .72)],
                            'FABRIC', hexc(mc, .12), 14), T(px_d, sy_, z0 + .96))
            # Woven straw sun-hat / ceramic vase beside the pedestal
            g.merge(revolve([(.004, 0), (.11, 0), (.14, .18), (.06, .30), (.08, .36), (.004, .37)],
                            'TERRACOTTA', hexc('#c46848', .16), 12), T(px_d - sgn * .18, sy_ + .42, z0 + .04))
    # slim dark-anodized aluminum perimeter frame & vertical mullions + transparent GLASS pane
    fc = hexc('#2c2e32', .18)
    g.merge(rbox(.08, w + .04, .065, .006, 'PAINTMETAL', fc, (x_face, ym, z0 + .03)))
    g.merge(rbox(.08, w + .04, .065, .006, 'PAINTMETAL', fc, (x_face, ym, z1 - .03)))
    n_bays = max(2, int(round(w / 1.65)))
    for sy_ in np.linspace(y0, y1, n_bays + 1):
        g.merge(rbox(.08, .055, h, .006, 'PAINTMETAL', fc, (x_face, sy_, zm)))
    g.merge(rbox(.022, w - .08, h - .10, .002, 'GLASS', hexc('#d8e6f0', .07), (x_face - sgn * .02, ym, zm)))
    # warm recessed retail ceiling light illuminating the display & spilling onto the pink sidewalk at blue hour!
    sk.lights.append(light((x_face - sgn * (depth * .45), ym, z1 - .22), 82.0, (1.0, .88, .68), .28))

def build(hfn=None, seed=66):
    """Returns the Sink for P6 (Av. Ntra. Sra. del Carmen + Roundabout + Clock Tower + Paseo Sur) in local Corralejo coords."""
    from . import props as PR, plants as P
    rng = rng_(seed); sk = TN.Sink(); g = sk.g; sk.spots = {}
    rects = signs.rects(); RC = signs_carmen.rects()
    CX, CY = L.C_ROUNDABOUT[0]                       # (-6.0, 7.5)
    R_OUT, R_IN = 6.35, 2.65

    # ------------------------------------------------ 1. 3D BEVELED PINK SIDEWALKS, ROUNDABOUT ASPHALT, BEVELED PEDESTRIAN AVENUE & PASEO SUR
    ROSE_PAL = [hexc(c) for c in ('#d2a696', '#c89c8c', '#dab0a0', '#c09484', '#cea292', '#d5aa9a')]
    GREY_PAL = [hexc(c) for c in ('#bcb4a8', '#b2aa9e', '#c6beb2', '#a8a094', '#c0b8ac')]

    # 1a. Real 3D beveled dusty-rose/terracotta tiled pedestrian sidewalks across Av. del Carmen & Roundabout!
    def keep_pink(xc, yc):
        in_p4_west = (xc < -9.55) & (yc > 38.30)
        in_p5 = ((xc > 1.80) & (yc > 28.60)) | ((xc > -2.60) & (yc > 32.18) & (yc < 40.42))
        in_beach_street = (xc >= 1.80) & (yc >= 21.30) & (yc <= 28.65)
        in_p4_east = (xc >= 23.75) & ((yc < 21.30) | (yc > 28.65))
        in_ped_ave = (xc >= -9.25) & (xc <= -2.75) & (yc >= 13.85)
        in_rb_road = ((xc - CX) ** 2 + (yc - CY) ** 2 <= (R_OUT - .20) ** 2) | ((xc >= CX) & (yc >= 5.15) & (yc <= 9.85)) | ((xc >= -9.30) & (xc <= -2.70) & (yc <= CY))
        south_ok = np.where(xc <= 1.05, yc >= 1.55, yc >= 4.25)
        in_anzuelo = (xc <= -11.3) & (yc >= 4.95) & (yc <= 9.35)          # 11/12: C. Anzuelo enters the roundabout from the west
        in_elcano = (xc < -20.16) & (yc > 9.35)                           # C. J. S. Elcano behind the west buildings (P7)
        return south_ok & (~in_anzuelo) & (~in_elcano) & (~in_p4_west) & (~in_p5) & (~in_beach_street) & (~in_p4_east) & (~in_ped_ave) & (~in_rb_road) & (yc <= 47.05)

    g.merge(_bevel_tiles(-22.8, 23.85, 1.55, 47.05, sx=.66, sy=.48, rng=rng, pal=ROSE_PAL,
                         z_fn=lambda x, y: np.zeros_like(x, float), mat='SLABS', keep_fn=keep_pink, mortar_hex='#96847c'))
    # solid mortar/curb skirt under the outer edges (leaving the FV-104 road mouth clean & uninterrupted!)
    g.merge(box(13.4, .45, .36, 'STONE', hexc('#8a7e76', .28), 0.0), T(-16.1, 1.58, -.18))
    g.merge(box(3.8, .45, .36, 'STONE', hexc('#8a7e76', .28), 0.0), T(-.8, 1.58, -.18))
    g.merge(box(23.0, .45, .36, 'STONE', hexc('#8a7e76', .28), 0.0), T(12.3, 4.26, -.18))

    # 1b. Dark volcanic asphalt carriageway: smooth circular Roundabout + Paseo Sur + seamless FV-104 ramp
    # (Car road ends right at the 7 black bollards at y = 13.85 — entire Piazza ALE-HOP & beach street are 100% pedestrian! Photos 2-5)
    def in_road(xc, yc):
        return (xc >= CX) & (xc <= 23.85) & (yc >= 5.10) & (yc <= 9.90)

    g.merge(_asphalt_strip(-9.5, 23.85, 5.0, 10.2, step=.48, z=.018, mask_fn=in_road))
    g.merge(_asphalt_strip(-22.8, -11.5, 4.95, 9.35, step=.48, z=.0165))       # 11/12: C. Anzuelo, from C. J. S. Elcano to the ring
    # Smooth 48-segment radially-subdivided circular roundabout asphalt annulus (ZERO stair-step & ZERO spherical chord sag!)
    rb_ring = lathe([(r_, .018) for r_ in np.linspace(R_IN - .12, R_OUT, 10)], 'ASPHALT', hexc('#3d3f44', .22), n=48).facing(np.array([0, 0, 1.0]))
    g.merge(rb_ring, T(CX, CY, 0.0))
    # Dedicated exact-width rectangular south approach joining P2 FV-104 (x = -9.38..-2.62, y = 1.40..7.50)
    # Ramps gently from z = 0.095 at y = 1.4..2.0 down to z = 0.018 at y = 5.0..7.5 (strictly above planet.glb = 0.05!)
    def _ramp_z(y_val):
        t = smooth(2.0, 5.0, y_val)
        return .095 * (1.0 - t) + .018 * t
    asph_s = _asphalt_strip(-9.38, -2.62, 1.40, CY, step=.42, z=.018)
    asph_s = asph_s.map(lambda V: np.c_[V[:, :2], _ramp_z(V[:, 1])])
    g.merge(asph_s)
    col_mesh(sk, 'col_stone_p6_ramp_sud', asph_s)

    # 1c. Piazza-grade 3D BEVELED running-bond warm-limestone pedestrian avenue (y = 13.85 .. 47.05) matching Av. Maritima!
    g.merge(_bevel_tiles(-9.28, -2.72, 13.85, 47.05, sx=.72, sy=.48, rng=rng, pal=GREY_PAL,
                         z_fn=lambda x, y: np.full_like(x, .016, float), mat='SLABS', mortar_hex='#8a847c'))

    # Crisp pale granite kerb edging separating carriageway from pink sidewalks (refs 01 & 02!)
    kerb_c = hexc('#cbc2ba', .18)
    for kx in (-9.42, -2.58):
        ys_k = np.linspace(1.55, 4.40, 10)
        g.merge(PC.rail_bar(np.c_[np.full(len(ys_k), kx), ys_k, _ramp_z(ys_k) + .015], .16, .065, 'STONE', kerb_c))
    for kx, ky0, ky1 in ((-9.32, 13.85, 46.8), (-2.68, 13.85, 32.2), (-2.68, 40.3, 46.8)):
        g.merge(rbox(.16, ky1 - ky0, .042, .008, 'STONE', kerb_c, (kx, (ky0 + ky1) * .5, .018), sub=(1, max(2, int((ky1 - ky0) / 2.2)), 1)))
    for kx0, kx1, ky in ((-22.8, -11.9, 4.95), (-21.3, -12.15, 9.35)):
        g.merge(rbox(kx1 - kx0, .16, .052, .010, 'STONE', kerb_c, ((kx0 + kx1) * .5, ky, .022), sub=(6, 1, 1)))
    for kx0, kx1, ky in ((.4, 23.8, 5.06), (.4, 23.8, 9.94)):
        g.merge(rbox(kx1 - kx0, .16, .052, .010, 'STONE', kerb_c, ((kx0 + kx1) * .5, ky, .022), sub=(10, 1, 1)))
    # low whitewashed coastal retaining wall along south edge of Paseo Sur facing P2 dunes (y = 4.30, x = 1.0..23.8)
    g.merge(rbox(22.8, .28, .58, .014, 'WHITEWASH', hexc('#f2efe8', .04), (12.4, 4.32, .24), sub=(12, 1, 1)))
    g.merge(rbox(22.9, .34, .07, .010, 'STONE', hexc('#d8d2c8', .14), (12.4, 4.32, .56), sub=(12, 1, 1)))
    col_box(sk, 'hull_stone_p6_muretto_sur', (12.4, 4.32, .30), (22.9, .36, .66))

    # 1d. Painted road markings at Roundabout & Bollards (white roundabout ring, zebra crosswalk, pedestrian triangles — Photos 1-5!)
    pm_c = hexc('#eceae2', .20)
    # Crisp white painted circle hugging the central roundabout island (Photos 1, 2, 5!)
    rb_wh = lathe([(R_IN + .28, .023), (R_IN + .44, .023)], 'STONE', pm_c, n=48).facing(np.array([0, 0, 1.0]))
    g.merge(rb_wh, T(CX, CY, 0.0))
    # Zebra crosswalk across south entry from FV-104 (y = 2.6..3.9, hugging the gentle ramp slope!)
    for sx in np.linspace(-8.7, -3.3, 9):
        zy0, zy1 = float(_ramp_z(2.55)), float(_ramp_z(3.85))
        g.merge(PC.rail_bar(np.array([[sx, 2.55, zy0 + .006], [sx, 3.85, zy1 + .006]]), .38, .009, 'STONE', pm_c))
    # Stop bar & lane divider entering roundabout
    g.merge(rbox(2.8, .16, .008, .002, 'STONE', pm_c, (-4.4, 4.30, float(_ramp_z(4.30)) + .006)))
    g.merge(PC.rail_bar(np.array([[-6.0, 2.20, float(_ramp_z(2.20)) + .006], [-6.0, 4.20, float(_ramp_z(4.20)) + .006]]), .14, .008, 'STONE', pm_c))
    for gy in np.linspace(5.35, 8.95, 5):                                     # give-way dashes where C. Anzuelo meets the ring
        dy_ = gy - CY; gx = CX - math.sqrt((R_OUT + .3) ** 2 - dy_ * dy_)
        g.merge(rbox(.16, .48, .008, .002, 'STONE', pm_c, (0, 0, 0)), T(gx, gy, .021) @ Rz(math.atan2(dy_, gx - CX)))
    # Dashed white centerline along Paseo Sur
    for dx_ in (2.4, 5.4, 8.4, 11.4, 14.4, 17.4, 20.4):
        g.merge(rbox(1.45, .12, .008, .002, 'STONE', pm_c, (dx_, 7.50, .021)))
    # Dashed white threshold & geometric pedestrian triangle markings behind the 7 bollards (Photos 2, 3, 4!)
    for sx in np.linspace(-8.7, -3.3, 6):
        g.merge(rbox(.56, .16, .008, .002, 'STONE', pm_c, (sx, 13.45, .023)))
    g.merge(rbox(6.5, .14, .008, .002, 'STONE', pm_c, (-6.0, 13.86, .022)))
    g.merge(PC.rail_bar(np.array([[-8.8, 14.15, .022], [-6.2, 16.90, .022], [-3.2, 14.15, .022]]), .14, .008, 'STONE', pm_c))

    # 1e. Central Roundabout Island: Piazza-grade radial 3D beveled rosy-stone paving rings + volcanic gravel center with Canarian agaves & blue 3-arrow roundabout sign!
    isl_curb = lathe([(R_IN, 0.0), (R_IN, .15), (R_IN - .04, .18), (R_IN - .26, .18), (R_IN - .26, .14)], 'STONE', hexc('#cfa394', .20), n=36)
    g.merge(isl_curb, T(CX, CY, 0.0))
    isl_bed = lathe([(r_, .148) for r_ in np.linspace(.02, R_IN - .22, 6)], 'STONEFINE', hexc('#685c54', .30), n=36).facing(np.array([0, 0, 1.0]))
    g.merge(isl_bed, T(CX, CY, 0.0))
    # Concentric 3D beveled rosy-stone paving rings around a central volcanic gravel succulent bed!
    Q_rb = GR.ring_cells((CX, CY), 1.08, R_IN - .24, rng, course=.32, lmin=.28, lmax=.46)
    g.merge(GR.stones(Q_rb, rng, ROSE_PAL, mat='SLABS', joint=.008, h=.026, dome=.004, round_=.08, tilt=.003, var=.06,
                      zfn=lambda P: np.zeros(len(P)), dirt=.24, z=.172))
    g.merge(lathe([(1.06, .16), (1.06, .22), (.94, .22), (.94, .18)], 'STONE', hexc('#d6cec2', .18), n=28), T(CX, CY, 0.0))
    g.merge(lathe([(.02, .20), (.94, .18)], 'LAVA', hexc('#3c3632', .30), n=24).facing(np.array([0, 0, 1.0])), T(CX, CY, 0.0))
    add_plant(sk, P.agave_or_aloe(seed=601, kind='agave', r=.52), T(CX, CY, .19))
    for k_ag, (ax_, ay_, rk_) in enumerate(((-.48, .36, .24), (.50, .32, .20), (-.36, -.44, .18))):
        add_plant(sk, P.agave_or_aloe(seed=602 + k_ag, kind='aloe', r=rk_), T(CX + ax_, CY + ay_, .19) @ Rz(float(rng.uniform(0, TAU))))
        g.merge(PC.rock_lo(605 + k_ag, .14, .48, sub=1), T(CX - ax_ * .7, CY - ay_ * .7, .17) @ Rz(float(rng.uniform(0, TAU))))
    # Iconic blue circular roundabout sign with 3 crisp white directional curved arrows!
    sx_rb, sy_rb = CX + .35, CY - 1.55
    g.merge(rod(np.array([[sx_rb, sy_rb, .15], [sx_rb, sy_rb, 1.62]]), .026, 'PAINTMETAL', PC.STEEL, 10, caps=True))
    g.merge(revolve([(.001, -.02), (.29, -.02), (.29, .02), (.001, .02)], 'PAINTMETAL', PC.BLUE, 24), T(sx_rb, sy_rb, 1.50) @ Rx(math.pi / 2))
    # 3 curved white counterclockwise roundabout arrows on both sign faces
    for sgn_f in (-1, 1):
        yf_s = sy_rb + sgn_f * .024
        for ka in range(3):
            a0 = ka * TAU / 3 + .18; a1 = a0 + 1.38
            th_a = np.linspace(a0, a1, 9)
            ap = np.c_[sx_rb + np.cos(th_a) * .165, np.full(len(th_a), yf_s), 1.50 + np.sin(th_a) * .165]
            g.merge(rod(ap, .018, 'WHITEWASH', hexc('#f6f5f0', .04), 6))
            # Arrowhead tip pointing CCW (local transform -> razor sharp!)
            tx_a, tz_a = sx_rb + math.cos(a1) * .165, 1.50 + math.sin(a1) * .165
            g.merge(rbox(.052, .014, .052, .004, 'WHITEWASH', hexc('#f6f5f0', .04), (0, 0, 0)),
                    T(tx_a, yf_s, tz_a) @ Ry(-(a1 + .45)))
    # Low roundabout island collider (keeps Gioia smoothly stepping/walking around it)
    col_box(sk, 'hull_stone_p6_aiuola_rotonda', (CX, CY, .18), (R_IN * 1.75, R_IN * 1.75, .38))

    # Walkable flat colliders across Av. del Carmen & Paseo Sur (leaving downhill beach street x > 1.8, y = 21.3..28.7 for its own sloped collider!)
    col_box(sk, 'col_stone_p6_carmen_main', (-10.3, 24.0, -.12), (24.6, 46.2, .24))
    col_box(sk, 'col_stone_p6_paseo_sur', (12.0, 7.5, -.12), (24.0, 6.6, .24))

    # ------------------------------------------------ 2. OPEN SW ROUNDABOUT PALM CORNER (Clock Tower & Pizzeria removed per Daniele)
    dk_ch = hexc('#2a2c30', .20)
    add_plant(sk, PLC.canarian_palm(seed=610, h=6.6, lean=.08, crown_scale=1.00), T(-15.6, 10.12, .01))
    col_box(sk, 'hull_wood_p6_palm_clock', (-15.6, 10.12, 2.0), (.64, .64, 4.0))

    # ------------------------------------------------ 4. WEST SIDE OF AV. DEL CARMEN (3 Piazza-Grade Canarian Commercial Buildings!)
    WH = hexc('#f0e9db', .14); roof_flat = dict(type='flat', parapet=.58, t=.25, coping=hexc('#dfd7c8', .18))

    # 4a. Building W1: Weathered Cream & Caramel-Ochre 3-Story Corner Building (x = -21.6..-13.0, y = 10.8..17.4, H = 9.45 m, ref. 01!)
    Hw1 = 9.45
    st_w1 = canario(dict(wallmat='RENDER', plaster=CREAM_R, plaster2=hexc('#e6dac6', .16), h2=3.28, damage=0, streak=.1, band=hexc('#c48042', .16),
                 trim=hexc('#dfd6c6', .18), frame=hexc('#4c3626', .18), door=hexc('#4c3626', .18),
                 shutter=hexc('#543824', .22), sur='stone', sh='open', plinth=.52, strings=(3.28, 6.38), bands=(), string_sides=(0, 1, 2, 3)), rollo=True)
    fac_w1 = {
        0: [
            dict(t='shop', x=3.3, w=4.6, h=2.66, bays=3, doorbay=1, room='cafe', roommat='RENDER', name='carmen_w1', trim=hexc('#dfd6c6', .16)),
            dict(t='win', x=1.55, w=1.22, h=1.42, z=4.38, sw=.14, lit=.55, box=True),
            dict(t='win', x=4.95, w=1.22, h=1.42, z=4.38, sw=.14, lit=.72, box=True),
            dict(t='win', x=1.55, w=1.22, h=1.42, z=7.42, sw=.14, lit=.42, box=True),
            dict(t='win', x=4.95, w=1.22, h=1.42, z=7.42, sw=.14, lit=.60, box=True),
        ],
        1: [dict(t='win', x=2.4, w=1.10, h=1.28, z=4.38, sw=.14, lit=.35), dict(t='win', x=5.8, w=1.10, h=1.28, z=7.42, sw=.14, lit=.40)],
        2: [dict(t='door', x=1.4, w=.96, h=2.24, sur='plaster', trim=hexc('#4c3626', .05)), dict(t='win', x=3.6, w=1.06, h=1.24, z=1.05, sw=.14, lit=0.22), dict(t='win', x=5.3, w=1.06, h=1.24, z=1.05, sw=.14, lit=0.3),
            dict(t='win', x=2.0, w=1.06, h=1.24, z=4.38, sw=.14, lit=0.28), dict(t='win', x=4.6, w=1.06, h=1.24, z=4.38, sw=.14, lit=0.36), dict(t='win', x=2.0, w=1.06, h=1.24, z=7.42, sw=.14, lit=0.25), dict(t='win', x=4.6, w=1.06, h=1.24, z=7.42, sw=.14, lit=0.32)],
        3: [dict(t='shop', x=1.95, w=2.5, h=2.5, bays=2, doorbay=1, room='negozio', roommat='RENDER', name='p6_jewellers_a', trim=hexc('#8a5a34', .05)),
            dict(t='shop', x=5.05, w=2.5, h=2.5, bays=2, doorbay=0, room='negozio', roommat='RENDER', name='p6_jewellers_b', trim=hexc('#8a5a34', .05)),
            dict(t='bal', x=1.95, z=3.36, w=1.06, h=2.2), dict(t='bal', x=5.05, z=3.36, w=1.06, h=2.2),
            dict(t='win', x=1.95, w=1.10, h=1.28, z=7.42, sw=.14, lit=.38), dict(t='win', x=5.05, w=1.10, h=1.28, z=7.42, sw=.14, lit=.30)],
    }
    fr_w1 = TN.building(sk, 'hull_stone_p6_w1_angolo', [(-13.0, 10.8), (-13.0, 17.4), (-20.16, 17.4), (-20.16, 10.8)], Hw1, st_w1, fac_w1, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=61, wob=.015)
    Mw1 = fr_w1[0][0]
    # Warm caramel-ochre ground-floor frieze band & cream boutique awning + curved terracotta top eave accents (ref. 01!)
    g.merge(rbox(.14, 6.72, .56, .012, 'RENDER', hexc('#c47d3e', 0.0), (-12.96, 14.1, 3.04)))
    g.merge(PR.awning(width=4.95, depth=1.35, stripes=('#f4eedc', '#d4b88c'), drop=.22, seed=61, frame='#3a3028', box='#f2eee6'), Mw1 @ T(3.3, 0, 2.86))
    # Projecting upper balconies with slim dark iron railings + terracotta corner eave caps
    for zb in (3.42, 6.50):
        g.merge(rbox(.72, 2.60, .12, .012, 'STONE', hexc('#dfd6c6', .18), (-12.66, 12.4, zb)))
        g.merge(PC.pipe_rail(np.array([[-12.95, 11.15, zb + .06], [-12.34, 11.15, zb + .06], [-12.34, 13.65, zb + .06], [-12.95, 13.65, zb + .06]]), rng, h=.88, every=1.15, tint=hexc('#2e3034', .20)))
    g.merge(rbox(.96, 2.90, .18, .014, 'ROOF', hexc('#bc5e3b', .22), (-12.62, 12.4, Hw1 + .05)))
    sk.lights.append(light((-12.2, 14.1, 2.35), 42.0, (1.0, .78, .48), .20))
    M3w1 = fr_w1[3][0]                                             # C. Anzuelo side: JEWELLERS (photo 26)
    g.merge(rbox(7.0, .14, .56, .012, 'RENDER', hexc('#c47d3e', 0.0), (3.58, -.07, 3.04), sub=(5, 1, 1)), M3w1)
    for jx_ in (1.95, 5.05):
        g.merge(_barrel_awning(2.75, .80, 3.58, 2.95, .40, hexc('#e3d2ae', .30)), M3w1 @ T(jx_, 0, 0))
        g.merge(_sign_panel_xy(RC['jewellers'], jx_, -.822, 2.555, 2.555 + _sign_h(RC['jewellers'], 2.10), 2.10, face='-y', mat='SIGN_CARMEN'), M3w1)
        sk.lights.append(light(tuple(apply(M3w1, [[jx_, -.6, 2.2]])[0]), 34.0, (1.0, .84, .60), .18))
    g.merge(_sign_panel_xy(RC['calle_anzuelo'], 6.62, -.035, 3.80, 3.80 + _sign_h(RC['calle_anzuelo'], .50), .50, face='-y', mat='SIGN_CARMEN'), M3w1)

    # 4b. Building W2: Warm Cream-Sandstone 3-Story Commercial Block — EDELWEISS (x = -20.16..-13.0, y = 17.6..27.4)
    Hw2 = 9.45
    st_w2 = canario(dict(wallmat='RENDER', plaster=WHITE_R, plaster2=hexc('#dfd3be', .17), h2=3.55, damage=0, streak=.1, band=hexc('#46423e', .18),
                 trim=hexc('#ddd4c2', .18), frame=hexc('#3a3632', .18), door=hexc('#3a3632', .18),
                 shutter=hexc('#4e6656', .20), sur='stone', sh='open', plinth=.48, strings=(3.55, 6.52), bands=(), string_sides=(0, 1, 2, 3)), rollo=True, zocalo='lava')
    fac_w2 = {
        0: [
            dict(t='shop', x=4.9, w=6.4, h=2.66, bays=3, doorbay=1, room='cafe', roommat='RENDER', name='carmen_w2', trim=hexc('#363430', .18)),
            dict(t='win', x=2.4, w=1.42, h=1.48, z=4.72, sw=.14, lit=.48, box=True),
            dict(t='win', x=6.8, w=1.42, h=1.48, z=4.72, sw=.14, lit=.65, box=True),
            dict(t='win', x=2.4, w=1.42, h=1.44, z=7.62, sw=.14, lit=.35, box=True),
            dict(t='win', x=6.8, w=1.42, h=1.44, z=7.62, sw=.14, lit=.55, box=True),
        ],
        1: [dict(t='win', x=3.2, w=1.10, h=1.24, z=4.72, sw=.14, lit=.35)],
        2: [dict(t='door', x=1.9, w=.96, h=2.24, sur='plaster', trim=hexc('#3a3632', .05)), dict(t='door', x=7.7, w=.96, h=2.24, sur='plaster', trim=hexc('#3a3632', .05)), dict(t='win', x=4.0, w=1.06, h=1.24, z=1.05, sw=.14, lit=0.25), dict(t='win', x=5.8, w=1.06, h=1.24, z=1.05, sw=.14, lit=0.2),
            dict(t='win', x=2.6, w=1.06, h=1.24, z=4.72, sw=.14, lit=0.28), dict(t='win', x=4.9, w=1.06, h=1.24, z=4.72, sw=.14, lit=0.4), dict(t='win', x=7.2, w=1.06, h=1.24, z=4.72, sw=.14, lit=0.3), dict(t='win', x=2.6, w=1.06, h=1.24, z=7.62, sw=.14, lit=0.32), dict(t='win', x=4.9, w=1.06, h=1.24, z=7.62, sw=.14, lit=0.26), dict(t='win', x=7.2, w=1.06, h=1.24, z=7.62, sw=.14, lit=0.35)],
        3: [dict(t='win', x=3.2, w=1.10, h=1.24, z=4.72, sw=.14, lit=.35)],
    }
    TN.building(sk, 'hull_stone_p6_w2_edelweiss', [(-13.0, 17.6), (-13.0, 27.4), (-20.16, 27.4), (-20.16, 17.6)], Hw2, st_w2, fac_w2, rng, roof=roof_flat, bead=(0, 1, 2, 3), seed=62, wob=.014)
    g.merge(rbox(.22, 9.84, .82, .010, 'PAINTMETAL', dk_ch, (-12.92, 22.5, 3.16)))
    g.merge(_sign_panel_xy(rects['carmen_edelweiss'], -12.80, 22.5, 2.80, 3.52, 4.40, face='+x'))
    sk.lights.append(light((-12.1, 22.5, 2.38), 48.0, (1.0, .80, .50), .22))
    for ti, ty_ in enumerate((20.4, 24.4)):
        tm = T(-11.85, ty_, .003)
        g.merge(PR.cafe_table_round(650 + ti, r=.36, top='marble'), tm)
        g.merge(PR.wine_glass(.32), tm @ T(-.08, .06, .742))
        for sy_, ang_ in ((-.56, 0.0), (.56, math.pi)):
            g.merge(PR.bistro_chair(655 + ti * 2 + int(sy_ > 0)), T(-11.85, ty_ + sy_, .003) @ Rz(ang_))

    # 4c. Building W3: Weathered Canarian Lime-Plaster 3-Story Green-Balcony Block (x = -20.16..-13.0, y = 27.6..38.35)
    Hw3 = 9.10; grn_r = hexc('#326a48', .18)
    st_w3 = canario(dict(wallmat='RENDER', plaster=WHITE_R, plaster2=hexc('#e8dfd0', .16), h2=3.34, damage=0, streak=.1, band=PC.BLUE,
                 trim=hexc('#dfd6c6', .18), frame=PC.BLUE_D, door=PC.BLUE_D, shutter=PC.BLUE,
                 sur='stone', sh='open', plinth=.52, strings=(3.34, 6.26), bands=(), string_sides=(0, 1, 2, 3)), rollo=True)
    fac_w3 = {
        0: [
            dict(t='shop', x=5.35, w=6.2, h=2.66, bays=3, doorbay=1, room='cafe', roommat='RENDER', name='carmen_w3', trim=hexc('#dfd6c6', .16)),
            dict(t='win', x=2.6, w=1.16, h=1.42, z=4.38, sw=.14, lit=.60, box=True),
            dict(t='win', x=7.6, w=1.16, h=1.42, z=4.38, sw=.14, lit=.42, box=True),
            dict(t='win', x=2.6, w=1.16, h=1.38, z=7.26, sw=.14, lit=.45, box=True),
            dict(t='win', x=7.6, w=1.16, h=1.38, z=7.26, sw=.14, lit=.52, box=True),
        ],
        1: [dict(t='win', x=4.4, w=1.06, h=1.24, z=7.26, sw=.14, lit=.32)],
        2: [dict(t='door', x=6.2, w=.96, h=2.24, sur='plaster', trim=tuple(PC.BLUE_D[:3]) + (.05,)), dict(t='win', x=3.0, w=1.06, h=1.24, z=1.05, sw=.14, lit=0.22), dict(t='win', x=8.8, w=1.06, h=1.24, z=1.05, sw=.14, lit=0.28),
            dict(t='win', x=3.0, w=1.06, h=1.24, z=4.38, sw=.14, lit=0.3), dict(t='win', x=6.2, w=1.06, h=1.24, z=4.38, sw=.14, lit=0.34), dict(t='win', x=8.8, w=1.06, h=1.24, z=4.38, sw=.14, lit=0.26), dict(t='win', x=3.0, w=1.06, h=1.24, z=7.26, sw=.14, lit=0.36), dict(t='win', x=6.2, w=1.06, h=1.24, z=7.26, sw=.14, lit=0.3), dict(t='win', x=8.8, w=1.06, h=1.24, z=7.26, sw=.14, lit=0.4)],
        3: [],
    }
    fr_w3 = TN.building(sk, 'hull_stone_p6_w3_balconi', [(-13.0, 27.6), (-13.0, 38.35), (-20.16, 38.35), (-20.16, 27.6)], Hw3, st_w3, fac_w3, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=63, wob=.015)
    Mw3 = fr_w3[0][0]
    g.merge(PR.awning(width=6.40, depth=1.32, stripes=('#f4eee2', '#355e8c'), drop=.22, seed=63, frame='#242830', box='#efeae0'), Mw3 @ T(5.35, 0, 2.98))
    # Signature muted-emerald horizontal balcony railings along the 2nd & 3rd floors!
    for zb in (3.42, 6.32):
        g.merge(rbox(.70, 9.60, .11, .010, 'STONE', hexc('#dfd6c6', .18), (-12.66, 32.98, zb)))
        g.merge(PC.pipe_rail(np.array([[-12.95, 28.20, zb + .06], [-12.34, 28.20, zb + .06], [-12.34, 37.76, zb + .06], [-12.95, 37.76, zb + .06]]), rng, h=.88, every=1.35, tint=grn_r))
    sk.lights.append(light((-12.0, 33.0, 2.35), 42.0, (1.0, .78, .48), .20))

    # 4d. Four Iconic Clipped Round-Canopy Ficus Trees lining West Av. del Carmen Sidewalk (strada.mp4 f_004, f_007, f_008!)
    for ti, ty_ in enumerate((18.8, 24.0, 29.2, 34.4)):
        tx_ = -10.35
        g.merge(rbox(1.12, 1.12, .07, .012, 'STONE', kerb_c, (tx_, ty_, .028)))
        g.merge(rbox(.88, .88, .05, .006, 'SOIL', hexc('#46382b', .42), (tx_, ty_, .042)))
        add_plant(sk, PLC.clipped_ficus(seed=660 + ti, h=3.7 + (ti % 2) * .15), T(tx_, ty_, .04))
        col_box(sk, f'hull_wood_p6_ficus_{ti}', (tx_, ty_, 1.25), (.44, .44, 2.5))

    # ------------------------------------------------ 5. EAST SIDE OF AV. DEL CARMEN: SABINA -> ALE-HOP -> COW -> BEACH STREET -> SUPERMARKET!
    # 5a. Sleek White-Parapet & Charcoal-Black Shopping Arcade: Sabina (y = 10.5..16.0) + ALE-HOP (y = 16.0..21.35) (strada.mp4 f_004..f_014!)
    XA = 1.85; HA = 4.55; Y_A0, Y_A1 = 10.50, 21.35; L_A = Y_A1 - Y_A0; YM_A = (Y_A0 + Y_A1) * .5
    # main arcade shell behind the glass shopfronts (weathered lime PLASTER + travertine coping!)
    g.merge(rbox(6.65, L_A - 1.90, HA, .016, 'RENDER', WHITE_R, (7.28, Y_A0 + (L_A - 1.90) * .5, HA * .5), sub=(5, 7, 4)))
    g.merge(rbox(6.65, 1.95, 1.85, .014, 'RENDER', WHITE_R, (7.28, 20.38, 3.62), sub=(4, 2, 1)))
    # cantilevered warm-plaster parapet crown (z = 3.72..4.55) + charcoal continuous fascia band (z = 2.64..3.72)
    g.merge(rbox(8.80, L_A + .04, .86, .014, 'RENDER', WHITE_R, (6.20, YM_A, 4.14), sub=(5, 8, 1)))
    g.merge(rbox(8.88, L_A + .10, .12, .012, 'RENDER', WHITE_R, (6.20, YM_A, 4.58)))
    g.merge(rbox(8.78, L_A + .04, 1.08, .010, 'PAINTMETAL', dk_ch, (6.19, YM_A, 3.18), sub=(5, 8, 1)))
    # Crisp charcoal dividing piers framing Sabina & ALE-HOP on west face + north beach-street corner
    for py_ in (10.58, 15.95, 21.26):
        g.merge(rbox(2.22, .30, 2.66, .010, 'PAINTMETAL', dk_ch, (2.94, py_, 1.33)))
    # South Shop Bay (y = 10.75..15.75): Sabina BEAUTY & FASHION!
    g.merge(_sign_panel_xy(rects['carmen_sabina'], XA - .045, 13.25, 2.74, 3.58, 4.70, face='-x'))
    _shop_window(g, sk, XA, 10.75, 15.75, .06, 2.66, face='-x', depth=2.05, bg_col='#f2eee6', shelves=True, rng=rng)
    # North Shop Bay (y = 16.15..21.10): ALE-HOP (west face on Av. del Carmen)!
    alehop_c = hexc('#1c222c', .14)
    g.merge(rbox(.58, 5.35, 1.08, .010, 'PAINTMETAL', alehop_c, (XA - .21, 18.695, 3.18), sub=(1, 4, 1)))        # fascia 0.5 m out
    g.merge(_sign_panel_xy(RC['alehop'], XA - .512, 18.62, 2.78, 3.58, 3.20, face='-x', mat='SIGN_CARMEN'))
    g.merge(rbox(.47, .45, .66, .008, 'PAINTMETAL', alehop_c, (XA - .265, 21.105, 4.03)))                       # corner pylon
    g.merge(_sign_panel_xy(RC['alehop_blade'], XA - .512, 21.105, 2.76, 4.36, .45, face='-x', mat='SIGN_CARMEN'))
    _shop_window(g, sk, XA, 16.15, 21.10, .06, 2.66, face='-x', depth=2.05, bg_col='#f7f4ef', shelves=True, rng=rng,
                 accents=('#ef8fb1', '#8fd3c0', '#f2d35b', '#8cc4ea'))
    # ALE-HOP North Glass Side Wall along the street to the sea (x = 3.95..10.55, y = 21.35, strada.mp4 f_012..f_014; the street
    # runs between ALE-HOP and the supermarket: Daniele's photos 24 and 34, 12/12)
    g.merge(rbox(6.60, .08, .065, .006, 'PAINTMETAL', dk_ch, (7.25, 21.32, .06)))
    g.merge(rbox(6.60, .08, .065, .006, 'PAINTMETAL', dk_ch, (7.25, 21.32, 2.64)))
    for mx_ in np.linspace(3.95, 10.55, 5):
        g.merge(rbox(.06, .08, 2.64, .006, 'PAINTMETAL', dk_ch, (mx_, 21.32, 1.35)))
    g.merge(rbox(6.50, .024, 2.54, .002, 'GLASS', hexc('#d8e6f0', .07), (7.25, 21.30, 1.35)))
    g.merge(_sign_panel_xy(RC['alehop'], 7.25, 21.38, 1.62, 2.08, 1.85, face='+y', mat='SIGN_CARMEN'))
    sk.lights.append(light((7.25, 20.4, 2.35), 48.0, (1.0, .88, .68), .22))
    # Round white planter with an olive tree on the Ale-Hop corner, as in the video (smooth render, rounded rim, soil, 3 uvilla)
    g.merge(lathe([(1.25, 0.0), (1.25, .40), (1.238, .432), (1.205, .45), (1.095, .45), (1.062, .432), (1.05, .40), (1.05, .36)],
                  'RENDER', WHITE_R, n=56), T(-.35, 18.8, .002))
    g.merge(lathe([(1.05, .36), (.02, .38)], 'SOIL', hexc('#4a3a2c', .40), n=40).facing(np.array([0, 0, 1.0])), T(-.35, 18.8, .002))
    add_plant(sk, PT2.olive_tree(seed=677, h=2.7, density=.8), T(-.35, 18.8, .37))
    for k_u, (ux_, uy_) in enumerate(((.62, .25), (-.48, .52), (-.30, -.62))):
        add_plant(sk, PLC.uvilla_clump(seed=678 + k_u, r=.24, h=.18), T(-.35 + ux_, 18.8 + uy_, .37))
    th12 = np.linspace(0, TAU, 12, endpoint=False); r12 = np.c_[-.35 + np.cos(th12) * 1.30, 18.8 + np.sin(th12) * 1.30]   # round vase: 12-sided hull
    sk.col.append(dict(kind='hull', name='hull_stone_p6_vaso_ulivo', pts=np.r_[np.c_[r12, np.full(12, -.01)], np.c_[r12, np.full(12, .62)]]))
    # Iconic organically sculpted SDF Holstein ALE-HOP cow statue right at the NW corner of ALE-HOP! (Piazza implicit() craft!)
    g.merge(PC.alehop_cow(seed=66, decal_rect=RC['alehop_cow']), T(1.18, 21.55, .004) @ Rz(math.radians(-135.0)))
    col_box(sk, 'hull_stone_p6_mucca_alehop', (1.18, 21.55, .75), (2.25, .70, 1.50), yaw=math.radians(-135))
    col_box(sk, 'hull_stone_p6_galleria_est', (6.22, YM_A, HA * .5), (8.85, L_A + .10, HA + .3))

    # 5b. East Infill Canarian 2-Story House fronting Paseo Sur cleanly behind ALE-HOP/beach shops (x = 10.6..16.3, y = 10.5..21.35, H = 7.15 m)
    He_in = 7.15
    st_ein = canario(dict(wallmat='RENDER', plaster=WHITE_R, plaster2=hexc('#e6dcc8', .16), h2=3.34, damage=0, streak=.1, band=PC.BLUE,
                  trim=hexc('#dfd6c6', .18), frame=PC.BLUE_D, door=PC.BLUE_D, shutter=PC.BLUE,
                  sur='stone', sh='open', plinth=.52, strings=(3.34,), bands=(), string_sides=(0, 1, 2, 3)), vecchia=True)
    fac_ein = {
        0: [
            dict(t='door', x=1.5, w=1.02, h=2.24, arch=1, sur='stone', trim=PC.BLUE),
            dict(t='win', x=3.8, w=1.02, h=1.22, z=1.52, sw=.14, lit=.42),
            dict(t='win', x=1.5, w=1.02, h=1.22, z=4.34, sw=.14, lit=.55),
            dict(t='win', x=3.8, w=1.02, h=1.22, z=4.34, sw=.14, lit=.38),
        ],
        1: [dict(t='win', x=3.6, w=1.00, h=1.20, z=4.34, sw=.14, lit=.30)],
        2: [],
        3: [],
    }
    TN.building(sk, 'hull_stone_p6_casa_paseo_sur', [(10.6, 10.5), (16.3, 10.5), (16.3, 20.80), (10.6, 20.80)], He_in, st_ein, fac_ein, rng, roof=roof_flat, bead=(0, 1, 2, 3), quoins=(), seed=64, wob=.015)
    put_prop(sk, PC.coastal_sconce(64, power=.75), T(13.8, 10.46, 2.38), 'facade')

    # ------------------------------------------------ 5c. SUPERMARKET (SAME SIDE OF AV. DEL CARMEN, RIGHT PAST THE COW!) + DOWNHILL BEACH STREET (strada.mp4 f_012..f_025!)
    # Helper: strictly ABOVE planet.glb (-0.05 m for x <= 29) all the way to the wide beach stairs landing at x = 29.75!
    def _beach_z(xv):
        return .025 - .035 * smooth(2.0, 29.8, xv)

    # Helper: crisp recessed backlit artisanal shopfront along Y = y_face with sculpted bottles/baskets/amphorae (ZERO rainbow cubes!)
    def _shop_bay_y(x0, x1, y_face, z0, z1, face='+y', depth=.52, bg='#f0e4cc', accent_cols=('#c85e44', '#356290', '#dfa642'), frame_col=None):
        sgn = 1.0 if face == '+y' else -1.0
        xm = (x0 + x1) * .5; w_ = x1 - x0; h_ = z1 - z0; zm = (z0 + z1) * .5
        y_in = y_face - sgn * depth
        g.merge(rbox(w_, .06, h_, .005, 'RENDER', hexc(bg, .06), (xm, y_in, zm)))
        g.merge(rbox(w_, depth, .06, .005, 'WHITEWASH', hexc(bg, .08), (xm, y_face - sgn * depth * .5, z1 - .03)))
        g.merge(rbox(w_, depth, .06, .005, 'WOOD', hexc('#b48e66', .16), (xm, y_face - sgn * depth * .5, z0 + .03)))
        # Warm oak shelves stocked with sculpted Mediterranean vases, wicker baskets & wine/olive-oil bottles!
        sh_d = min(.22, depth * .60); sh_off = min(.14, depth * .42)
        for sz_i, sz in enumerate((z0 + .62, z0 + 1.32)):
            g.merge(rbox(w_ - .26, sh_d, .035, .004, 'WOOD', hexc('#a67c52', .18), (xm, y_in + sgn * sh_off, sz)))
            for k, ix_ in enumerate(np.linspace(x0 + .42, x1 - .42, max(3, int(w_ / .68)))):
                kind_y = (k + sz_i) % 3
                ac_ = accent_cols[(k + sz_i) % len(accent_cols)]
                if kind_y == 0:
                    g.merge(revolve([(.004, 0), (.052, 0), (.070, .09), (.058, .17), (.026, .23), (.036, .27), (.004, .28)],
                                    'CERAMIC', hexc(ac_, .10), 10), T(ix_, y_in + sgn * sh_off, sz + .018))
                elif kind_y == 1:
                    g.merge(revolve([(.004, 0), (.085, 0), (.105, .13), (.095, .14), (.075, .02)], 'WICKER', hexc('#bc925c', .20), 10),
                            T(ix_, y_in + sgn * sh_off, sz + .018))
                else:
                    g.merge(revolve([(.003, 0), (.035, 0), (.038, .14), (.014, .21), (.016, .29), (.003, .29)],
                                    'CERAMIC', hexc('#2c4e28' if k % 2 == 0 else ac_, .10), 10), T(ix_, y_in + sgn * sh_off, sz + .018))
        # slim dark aluminum frame + mullions + clear glass pane
        fr_c = dk_ch if frame_col is None else frame_col
        g.merge(rbox(w_ + .04, .07, .065, .006, 'PAINTMETAL', fr_c, (xm, y_face, z0 + .03)))
        g.merge(rbox(w_ + .04, .07, .065, .006, 'PAINTMETAL', fr_c, (xm, y_face, z1 - .03)))
        for mx_ in np.linspace(x0, x1, max(3, int(round(w_ / 1.5)) + 1)):
            g.merge(rbox(.055, .07, h_, .006, 'PAINTMETAL', fr_c, (mx_, y_face, zm)))
        g.merge(rbox(w_ - .08, .022, h_ - .08, .002, 'GLASS', hexc('#d8e6f0', .07), (xm, y_face - sgn * .015, zm)))

    # 5c-1. Paving of the street to the sea (x = 1.80..29.75, y = 21.35..28.65): it starts at the avenida, between ALE-HOP and the supermarket
    # mauve running-bond tiles 90 x 45 cm as in the video (v_03596-v_03616) + ochre ribbed tactile strip on the row from y = 25.0
    MAUVE_PAL = [hexc(c) for c in ('#bfa39b', '#b39893', '#c8aca2', '#ab918c', '#c4a395', '#b89f99')]
    OCHRE_PAL = [hexc(c) for c in ('#c9a35b', '#c29b55', '#cfa963')]
    dy_v = (28.65 - 21.35) / max(1, int(round((28.65 - 21.35) / .45))); y_t = 21.35 + (int(round((25.0 - 21.35) / dy_v)) + .5) * dy_v
    g.merge(_bevel_tiles(1.80, 29.75, 21.35, 28.65, sx=.90, sy=.45, rng=rng, pal=MAUVE_PAL,
                         z_fn=lambda x, y: _beach_z(x), mat='SLABS', mortar_hex='#8a7b77',
                         border_fn=lambda cx_, cy_: np.abs(cy_ - y_t) < dy_v * .5, border_pal=OCHRE_PAL))
    xs_r = np.linspace(1.86, 29.69, 40)
    for k_r in range(6):                                           # 6 ribs 25 x 5 mm along the strip
        g.merge(PC.rail_bar(np.c_[xs_r, np.full(len(xs_r), y_t + (k_r - 2.5) * .066), _beach_z(xs_r) + .0055], .025, .005, 'SLABS', hexc('#c9a35b', .14)))
    # Smooth sloped walkable collider for the downhill beach street
    xs_b = np.linspace(1.80, 29.75, 24); ys_b = np.linspace(21.35, 28.65, 8)
    Xb, Yb = np.meshgrid(xs_b, ys_b, indexing='ij')
    col_mesh(sk, 'col_stone_p6_via_mare', grid(np.stack([Xb, Yb, _beach_z(Xb)], -1), 'STONE', WHITE).facing(np.array([0, 0, 1.0])))
    # Clean flush side edge kerbs where beach street meets east granite promenade (x = 23.8..29.6)
    for ky_ in (21.35, 28.65):
        xk_ = np.linspace(23.7, 29.6, 12)
        g.merge(PC.rail_bar(np.c_[xk_, np.full(len(xk_), ky_), _beach_z(xk_) + .02], .18, .12, 'STONE', hexc('#d8d3ca', .16)))

    # 5c-2. SUPERMARKET HiperDino Express on the corner NORTH of the street to the sea (12/12, Daniele's photos 24 and 34: the street
    # runs between ALE-HOP and the supermarket, it is not closed). It dresses the P5 house sud1 (x 1.85..9.80, y 28.65..32.30) as in
    # photo 24: white walls with no upper windows and a set-back line, the yellow band wrapping both faces; on the street the big
    # HiperDino logo on a light box and SUPERMARKET over two glass bays with the Snacks Corner and FRESH CUT posters, a plain white
    # wall at the east end; on the avenida SUPERMARKET and the logo over the entrance, under a dark awning with white tables.
    yel_f = hexc('#f4c51c', .10); XS0, XS1, YS0, YS1, HS = 1.68, 9.90, 28.47, 32.30, 6.55
    xm_s, ym_s = (XS0 + XS1) * .5, (YS0 + YS1) * .5
    # upper white walls (sub-divided for the vertex bake), coping, the set-back line at 5.05 m
    g.merge(rbox(.16, YS1 - YS0 + .02, HS - 2.66, .012, 'RENDER', WHITE_R, (1.76, ym_s, (2.66 + HS) * .5), sub=(1, 4, 4)))
    g.merge(rbox(XS1 - 1.84, .18, HS - 2.66, .012, 'RENDER', WHITE_R, ((1.84 + XS1) * .5, 28.56, (2.66 + HS) * .5), sub=(8, 1, 4)))
    g.merge(rbox(.28, YS1 + .07 - 28.37, .12, .012, 'RENDER', WHITE_R, (1.73, (28.37 + YS1 + .07) * .5, HS + .05)))
    g.merge(rbox(XS1 + .07 - 1.87, .30, .12, .012, 'RENDER', WHITE_R, ((1.87 + XS1 + .07) * .5, 28.52, HS + .05)))
    g.merge(rbox(.06, YS1 - YS0, .06, .006, 'RENDER', WHITE_R, (1.65, ym_s, 5.05)))
    g.merge(rbox(XS1 - 1.62, .06, .06, .006, 'RENDER', WHITE_R, ((1.62 + XS1) * .5, 28.44, 5.05)))
    # ground floor on the street: corner piers, two glass bays, the middle pier, a white wall to the east end, low white riser
    g.merge(rbox(.18, .39, 2.70, .010, 'RENDER', WHITE_R, (1.76, 28.655, 1.35)))
    g.merge(rbox(.21, .20, 2.70, .010, 'RENDER', WHITE_R, (1.955, 28.56, 1.35)))
    g.merge(rbox(.25, .20, 2.70, .010, 'RENDER', WHITE_R, (5.475, 28.56, 1.35)))
    g.merge(rbox(XS1 - 8.62, .20, 2.70, .010, 'RENDER', WHITE_R, ((8.62 + XS1) * .5, 28.56, 1.35), sub=(2, 1, 3)))
    for bx0, bx1 in ((2.06, 5.35), (5.60, 8.62)):
        g.merge(rbox(bx1 - bx0, .20, .30, .008, 'RENDER', WHITE_R, ((bx0 + bx1) * .5, 28.56, .15), sub=(3, 1, 1)))
        _shop_bay_y(bx0, bx1, 28.42, .30, 2.66, face='-y', depth=.19, bg='#f4ebd6', accent_cols=('#dfa638', '#488854', '#c8543e', '#356290'))
    g.merge(_sign_panel_xy(RC['snacks_corner'], 3.705, 28.415, .45, .45 + _sign_h(RC['snacks_corner'], 1.60), 1.60, face='-y', mat='SIGN_CARMEN'))
    g.merge(_sign_panel_xy(RC['fresh_cut'], 7.11, 28.415, .45, .45 + _sign_h(RC['fresh_cut'], 1.60), 1.60, face='-y', mat='SIGN_CARMEN'))
    # ground floor on the avenida: the entrance (sliding doors) and the glass under the dark awning, a pier at the north end
    g.merge(rbox(.18, YS1 + .02 - 31.95, 2.70, .010, 'RENDER', WHITE_R, (1.76, (31.95 + YS1 + .02) * .5, 1.35)))
    _shop_window(g, sk, 1.66, 28.85, 31.95, .06, 2.66, face='-x', depth=.17, bg_col='#f7f3ea', shelves=True, rng=rng)
    for dy_ in (29.62, 30.38, 31.14):
        g.merge(rbox(.05, .06, 2.30, .004, 'PAINTMETAL', hexc('#3a3f45', .14), (1.625, dy_, 1.15)))
    g.merge(rbox(.05, 1.58, .07, .004, 'PAINTMETAL', hexc('#3a3f45', .14), (1.625, 30.38, 2.30)))
    # the yellow band on both faces: on the street the big logo on a light box and SUPERMARKET, on the avenida SUPERMARKET and the logo
    g.merge(rbox(.22, YS1 + .02 - 28.37, .92, .010, 'PAINTMETAL', yel_f, (1.68, (28.37 + YS1 + .02) * .5, 3.16), sub=(1, 4, 1)))
    g.merge(rbox(8.75 - 1.79, .22, .92, .010, 'PAINTMETAL', yel_f, ((1.79 + 8.75) * .5, 28.48, 3.16), sub=(6, 1, 1)))
    hs_ = _sign_h(RC['supermarket'], 3.40) * .5
    g.merge(_sign_panel_xy(RC['supermarket'], 6.80, 28.35, 3.16 - hs_, 3.16 + hs_, 3.40, face='-y', mat='SIGN_CARMEN'))
    hl_ = _sign_h(RC['hiperdino_logo'], 2.30)
    g.merge(rbox(2.42, .12, hl_ + .10, .012, 'PAINTMETAL', yel_f, (3.55, 28.31, 2.66 + (hl_ + .10) * .5)))
    g.merge(_sign_panel_xy(RC['hiperdino_logo'], 3.55, 28.245, 2.71, 2.71 + hl_, 2.30, face='-y', mat='SIGN_CARMEN'))
    hs_ = _sign_h(RC['supermarket'], 2.30) * .5
    g.merge(_sign_panel_xy(RC['supermarket'], 1.555, 29.65, 3.16 - hs_, 3.16 + hs_, 2.30, face='-x', mat='SIGN_CARMEN'))
    hl_ = _sign_h(RC['hiperdino_logo'], 1.30)
    g.merge(_sign_panel_xy(RC['hiperdino_logo'], 1.555, 31.58, 3.16 - hl_ * .5, 3.16 + hl_ * .5, 1.30, face='-x', mat='SIGN_CARMEN'))
    # dark awning over the entrance with two white tables on the avenida (photo 24), a water tank on the roof
    g.merge(PR.awning(width=3.30, depth=1.50, stripes=('#2b2d31', '#33363b'), drop=.22, seed=66, slope=16.0, frame='#1c1d20', box='#2b2d31'),
            T(1.655, 30.40, 2.66) @ Rz(math.radians(-90.0)))
    for k_t, ty_ in enumerate((29.45, 31.30)):
        g.merge(PR.cafe_table_square(667 + k_t, .68, .68, cloth=True, color='#f4f2ec'), T(.80, ty_, .004))
        for dx_, ang_ in ((-.52, math.pi / 2), (.52, -math.pi / 2)):
            g.merge(PR.bistro_chair(669 + 2 * k_t + int(dx_ > 0)), T(.80 + dx_, ty_, .004) @ Rz(ang_))
    sk.g.merge(PC.water_tank(65), T(7.4, 30.9, HS + .01))
    sk.lights.append(light((5.40, 28.00, 2.25), 55.0, (1.0, .90, .72), .22))
    sk.lights.append(light((1.20, 30.40, 2.25), 46.0, (1.0, .88, .68), .20))
    col_box(sk, 'hull_stone_p6_supermercato', (xm_s, ym_s, (HS + .6) * .5), (XS1 - XS0, YS1 - YS0, HS + .6))
    # the HOPLACO A-frame in the street in front of Hoplaco, the OFERTAS stand in front of the supermarket
    g.merge(_aframe_board(RC['hoplaco_board']), T(13.30, 27.85, float(_beach_z(13.30)) + .004) @ Rz(math.radians(-15)))
    g.merge(_poster_stand(RC['ofertas_stand']), T(8.95, 27.85, float(_beach_z(8.95)) + .004))

    # 5c-3. RIGHT SIDE OF DOWNHILL BEACH STREET (y = 21.35, x = 10.6..28.4, facing +Y): MAKHOUL -> Blue Bar -> GORILLA -> BOSSA BEACH
    # (a) MAKHOUL SWIMWEAR (weathered lime PLASTER + stone parapet coping)
    z_m = float(_beach_z(12.9))
    g.merge(_wall_bay(10.60, 15.20, 20.71, 21.33, z_m - .005, z_m + 4.445, 11.15, 14.65, z_m + .06, z_m + 2.62, 21.34 - .48 - .03, 'RENDER', WHITE_R))
    g.merge(rbox(4.66, .68, .12, .010, 'RENDER', WHITE_R, (12.90, 21.02, z_m + 4.48), sub=(8, 1, 1)))
    _shop_bay_y(11.15, 14.65, 21.34, z_m + .06, z_m + 2.62, face='+y', depth=.48, bg='#f6f0e4', accent_cols=('#356898', '#cc5c4a', '#e0b448'))
    g.merge(_sign_panel_xy(RC['makhoul'], 12.90, 21.36, z_m + 3.45 - _sign_h(RC['makhoul'], 3.60) * .5, z_m + 3.45 + _sign_h(RC['makhoul'], 3.60) * .5, 3.60, face='+y', mat='SIGN_CARMEN'))
    sk.lights.append(light((12.90, 21.95, z_m + 2.35), 40.0, (1.0, .88, .68), .18))

    # (b) MANTRA LOUNGE: blue sign panel, two black speakers, lotus on the white wall, tables on the paving (video)
    z_b = float(_beach_z(17.6))
    g.merge(_wall_bay(15.20, 20.00, 20.71, 21.33, z_b + .005, z_b + 4.355, 15.65, 19.55, z_b + .06, z_b + 2.62, 21.34 - .48 - .03, 'RENDER', WARM_R))
    g.merge(rbox(3.40, .24, 1.30, .010, 'PAINTMETAL', hexc('#1f3f78', .10), (17.10, 21.28, z_b + 3.46)))
    hs_ = _sign_h(RC['mantra'], 3.30) * .5
    g.merge(_sign_panel_xy(RC['mantra'], 17.10, 21.42, z_b + 3.46 - hs_, z_b + 3.46 + hs_, 3.30, face='+y', mat='SIGN_CARMEN'))
    for spx_ in (15.60, 18.60):
        g.merge(rbox(.22, .18, .32, .020, 'PAINTMETAL', hexc('#121214', .10), (spx_, 21.47, z_b + 2.55)))
    g.merge(_sign_panel_xy(RC['mantra_lotus'], 19.45, 21.35, z_b + 2.95, z_b + 2.95 + _sign_h(RC['mantra_lotus'], .80), .80, face='+y', mat='SIGN_CARMEN'))
    _shop_bay_y(15.65, 19.55, 21.34, z_b + .06, z_b + 2.62, face='+y', depth=.48, bg='#e6dcc8', accent_cols=('#2c4e74', '#c88c48', '#f2e4c4'))
    for ti, tx_ in enumerate((16.4, 18.8)):
        zt_ = float(_beach_z(tx_)) + .004
        tm = T(tx_, 22.15, zt_)
        g.merge(PR.cafe_table_square(720 + ti, .72, .72, cloth=False), tm)
        for sx_, ang_ in ((-.54, math.pi / 2), (.54, -math.pi / 2)):
            g.merge(PR.bistro_chair(724 + ti * 2 + int(sx_ > 0)), T(tx_ + sx_, 22.15, zt_) @ Rz(ang_))
    sk.lights.append(light((17.60, 22.15, z_b + 2.30), 46.0, (1.0, .82, .56), .20))

    # (c) GORILLA TATTOO Studio (weathered lime PLASTER + stone coping)
    z_g = float(_beach_z(22.1))
    g.merge(_wall_bay(20.00, 24.20, 20.71, 21.33, z_g - .005, z_g + 4.445, 20.45, 23.75, z_g + .06, z_g + 2.58, 21.34 - .48 - .03, 'RENDER', WHITE_R))
    g.merge(rbox(4.26, .68, .12, .010, 'RENDER', WHITE_R, (22.10, 21.02, z_g + 4.48), sub=(8, 1, 1)))
    _shop_bay_y(20.45, 23.75, 21.34, z_g + .06, z_g + 2.58, face='+y', depth=.48, bg='#e4dfd6', accent_cols=('#32363c', '#626c76', '#c8b498'),
                frame_col=hexc('#16181c', .10))
    g.merge(_sign_panel_xy(RC['gorilla_badge'], 22.60, 21.36, z_g + 2.70, z_g + 4.40, 1.70, face='+y', mat='SIGN_CARMEN'))
    g.merge(_sign_panel_xy(RC['gorilla_badge'], 21.30, 21.345, z_g + 1.05, z_g + 1.95, .90, face='+y', mat='SIGN_CARMEN'))   # on the glass
    g.merge(_sign_panel_xy(RC['gorilla_info'], 23.20, 21.345, z_g + .85, z_g + .85 + _sign_h(RC['gorilla_info'], .45), .45, face='+y', mat='SIGN_CARMEN'))
    sk.lights.append(light((22.10, 21.95, z_g + 2.30), 38.0, (1.0, .86, .66), .18))

    # (d) BOSSA BEACH as in the video (v_00265-v_00390, v_00350): white house with the wooden BOSSA BEACH plank sign, glass veranda on
    #     wooden posts, menu stand, two sail flags and two palms behind the house, small table with a black & white parasol
    z_bo = float(_beach_z(26.2))
    g.merge(_wall_bay(24.20, 28.20, 20.79, 21.33, z_bo, z_bo + 4.45, 24.55, 27.85, z_bo + .06, z_bo + 2.58, 21.34 - .42 - .03, 'RENDER', WHITE_R))
    _shop_bay_y(24.55, 27.85, 21.34, z_bo + .06, z_bo + 2.58, face='+y', depth=.42, bg='#f0e4cc', accent_cols=('#c88446', '#356290', '#e0ba62'))
    tw_b = hexc('#b47842', .22)
    hp_ = _sign_h(RC['bossa_plank'], 3.30); zp_ = z_bo + 3.80
    g.merge(rbox(3.38, .03, hp_ + .08, .006, 'WOOD', tw_b, (26.20, 21.345, zp_)))                       # 4 cm wooden frame
    g.merge(_sign_panel_xy(RC['bossa_plank'], 26.20, 21.365, zp_ - hp_ * .5, zp_ + hp_ * .5, 3.30, face='+y', mat='SIGN_CARMEN'))
    # glass veranda: plan x 24.30..28.10, y 21.36..23.50; posts 0.12 m, eave beams z 2.20..2.42, flat roof (to 2.50) with 0.10 m overhang
    XV0, XV1, YV0, YV1 = 24.30, 28.10, 21.36, 23.50; ym_v = (YV0 + YV1) * .5; yf_v = YV1 - .06
    fr_v = hexc('#2a2a2a', .12); gl_v = hexc('#d8e6f0', .08)
    for px_, py_ in [(x_, yf_v) for x_ in (24.30, 25.57, 26.83, 28.10)] + [(XV0, ym_v), (XV1, ym_v)]:
        g.merge(rbox(.12, .12, 2.20, .010, 'WOOD', tw_b, (px_, py_, z_bo + 1.10)))
    g.merge(rbox(XV1 - XV0 + .12, .14, .22, .010, 'WOOD', tw_b, ((XV0 + XV1) * .5, yf_v, z_bo + 2.31)))
    for ex_ in (XV0, XV1):
        g.merge(rbox(.14, YV1 - YV0, .22, .010, 'WOOD', tw_b, (ex_, ym_v, z_bo + 2.31)))
    g.merge(rbox(XV1 - XV0 + .32, YV1 - YV0 + .16, .08, .010, 'RENDER', WHITE_R, ((XV0 + XV1) * .5, ym_v + .08, z_bo + 2.46)))
    def _pane(a0_, a1_, c_, along_x):                                # glass 0.10..2.20 m, 3 cm dark frame, wooden rail at 0.95 m
        w_ = a1_ - a0_; m_ = (a0_ + a1_) * .5
        def bx(lw, th, hz, mat, tint, at, zc):
            g.merge(rbox(lw, th, hz, .003, mat, tint, (at, c_, zc)) if along_x else rbox(th, lw, hz, .003, mat, tint, (c_, at, zc)))
        bx(w_ - .02, .016, 2.08, 'GLASS', gl_v, m_, z_bo + 1.15)
        for zf_ in (.115, 2.185):
            bx(w_, .045, .03, 'PAINTMETAL', fr_v, m_, z_bo + zf_)
        for af_ in (a0_ + .015, a1_ - .015):
            bx(.03, .045, 2.10, 'PAINTMETAL', fr_v, af_, z_bo + 1.15)
        bx(w_, .06, .05, 'WOOD', tw_b, m_, z_bo + .95)
    for a0_, a1_ in ((25.26, 25.51), (25.63, 26.77), (26.89, 28.04)):   # front; the 0.9 m entrance is x 24.36..25.26 (west end)
        _pane(a0_, a1_, yf_v, True)
    for ex_ in (XV0, XV1):
        for a0_, a1_ in ((YV0, ym_v - .06), (ym_v + .06, yf_v - .06)):
            _pane(a0_, a1_, ex_, False)
    for ti_b, tx_b in enumerate((25.25, 27.15)):
        g.merge(PR.cafe_table_square(762 + ti_b, .72, .72, cloth=True, color='#f2eadc'), T(tx_b, 22.35, z_bo + .004))
        for dx_b, ang_b in ((-.54, math.pi / 2), (.54, -math.pi / 2)):
            g.merge(PR.wicker_chair(seed=765 + ti_b * 2 + int(dx_b > 0)), T(tx_b + dx_b, 22.35, z_bo + .004) @ Rz(ang_b))
    sk.lights.append(light((26.20, 22.40, z_bo + 2.05), 58.0, (1.0, .84, .60), .24))
    col_box(sk, 'hull_stone_p6_bossa_beach', (26.20, 22.43, z_bo + 1.25), (3.90, 2.20, 2.50))
    # menu stand on two wooden legs, turned 30 deg toward people coming down the street
    ms_ = Geo(); hm_ = _sign_h(RC['bossa_menu'], .60)
    ms_.merge(rbox(.66, .035, hm_ + .06, .006, 'WOOD', tw_b, (0, -.02, .30 + hm_ * .5)))
    ms_.merge(_sign_panel_xy(RC['bossa_menu'], 0, 0, .30, .30 + hm_, .60, face='+y', mat='SIGN_CARMEN'))
    for lx_ in (-.355, .355):
        ms_.merge(rbox(.045, .045, .36 + hm_, .006, 'WOOD', tw_b, (lx_, -.02, (.36 + hm_) * .5)))
        ms_.merge(rbox(.06, .36, .045, .006, 'WOOD', tw_b, (lx_, -.02, .0225)))
    g.merge(ms_, T(23.80, 23.10, float(_beach_z(23.80)) + .004) @ Rz(math.radians(30)))
    # two sail flags behind the house, the sail from z 5.1 to 7.3 shows whole over the roof from across the via (second pole moved off the P4 palm planter)
    for fx_ in (25.0, 26.75):
        g.merge(rod(np.array([[fx_, 20.2, -.05], [fx_, 20.2, 7.5]]), np.array([.030, .022]), 'METAL', hexc('#c9ccd0', .12), 10))
        g.merge(_sign_panel_xy(RC['bossa_flag'], fx_ + .30, 20.204, 5.1, 7.3, .55, face='+y', mat='SIGN_CARMEN'))
        g.merge(_sign_panel_xy(RC['bossa_flag'], fx_ + .30, 20.196, 5.1, 7.3, .55, face='-y', mat='SIGN_CARMEN'))
    # small table at the end of the street: black & white parasol, a yellow and a grey chair
    zt_e = float(_beach_z(29.2)) + .004
    g.merge(PR.cafe_table_round(780, r=.36, top='marble'), T(29.2, 22.4, zt_e))
    g.merge(PR.parasol(seed=771, r=1.0, stripes=('#f4f2ec', '#1b1b1b')), T(29.2, 22.4, zt_e))
    for k_c, (dy_c, ang_c) in enumerate(((-.58, math.pi), (.58, 0.0))):
        g.merge(PR.bistro_chair(782 + k_c, tone=('#e3b23c', '#8d8f8f')[k_c]), T(29.2, 22.4 + dy_c, zt_e) @ Rz(ang_c))
    # two Canarian palms behind the house in low white planters, seen over the roof as in v_00350 (clear of P4 colliders)
    for k_p, (px_, py_, ph_) in enumerate(((25.7, 19.3, 7.8), (27.0, 18.65, 8.4))):
        g.merge(lathe([(.55, 0.0), (.55, .32), (.535, .35), (.465, .35), (.45, .32), (.45, .28)], 'RENDER', WHITE_R, n=32), T(px_, py_, -.02))
        g.merge(lathe([(.45, .28), (.02, .30)], 'SOIL', hexc('#4a3a2c', .40), n=24).facing(np.array([0, 0, 1.0])), T(px_, py_, -.02))
        add_plant(sk, PLC.canarian_palm(seed=791 + k_p, h=ph_, lean=.05, crown_scale=1.0), T(px_, py_, .26))
        col_box(sk, f'hull_stone_p6_palma_bossa_{k_p}', (px_, py_, .30), (1.12, 1.12, .62))

    # 5c-4. LEFT SIDE OF DOWNHILL BEACH STREET (y = 28.65, x = 9.8..28.6, facing -Y): Hoplaco + Blue Café + anno 11 beach Pergola
    # (a) Weathered Lime-Plaster 2-story Hoplaco Resort Balconies with muted-emerald railings & scalloped coastal awning!
    z_h = float(_beach_z(14.7))
    g.merge(rbox(9.84, .26, 6.20, .014, 'RENDER', WHITE_R, (14.72, 28.56, z_h + 3.10), sub=(6, 1, 4)))
    g.merge(rbox(9.86, .55, .14, .010, 'RENDER', WHITE_R, (14.72, 28.32, z_h + 3.20)))
    g.merge(rbox(9.92, .34, .14, .010, 'RENDER', WHITE_R, (14.72, 28.52, z_h + 6.22)))
    g.merge(_celosia(9.9, 19.5, 28.10, z_h + 3.26, .95, hexc('#3f8f6b', .15)))          # green cross-block celosia (video)
    # Real sloped scalloped coastal-blue & cream striped café awning!
    g.merge(PR.awning(width=5.45, depth=1.95, stripes=('#2f6fa3', '#2f6fa3'), drop=.24, seed=728, slope=14.0, frame='#e4ded2', box='#efeae0'),
            T(16.40, 28.48, z_h + 2.95))
    for tx_ in (14.6, 16.6, 18.4):
        zt_ = float(_beach_z(tx_))
        g.merge(PR.cafe_table_square(730 + int(tx_), .72, .72, cloth=True, color='#f4f2ec'), T(tx_, 27.35, zt_ + .004))
        for dx_, ang_ in ((-.52, math.pi / 2), (.52, -math.pi / 2)):
            g.merge(PR.bistro_chair(735 + int(tx_) * 2 + int(dx_ > 0)), T(tx_ + dx_, 27.35, zt_ + .004) @ Rz(ang_))
    sk.lights.append(light((16.40, 27.50, z_h + 2.30), 48.0, (1.0, .86, .64), .22))

    # (b) anno 11 beach Slatted Cedar Bar + Sculpted Timber Pergola + 12-Rib Umbrellas + Piazza Slatted Red Loungers!
    z_a11 = 0.02
    bar_w = hexc('#1f1d1b', .16); bar_slat = hexc('#2b2724', .16)        # dark bar as in the video
    g.merge(rbox(3.96, 3.16, 3.45, .014, 'WOOD', bar_w, (21.60, 30.25, z_a11 + 1.72)))
    for kz_a in np.linspace(.22, 3.30, 14):
        g.merge(rbox(4.02, .05, .14, .006, 'WOOD', jitter(rng, bar_slat, .06), (21.60, 28.66, z_a11 + kz_a)))
    g.merge(rbox(3.10, .06, 2.05, .005, 'WINDOW', hexc('#ffe0a2', .75), (21.60, 28.62, z_a11 + 1.48)))
    g.merge(rbox(3.30, .42, .06, .010, 'WOOD', hexc('#a67848', .22), (21.60, 28.48, z_a11 + 1.06)))
    g.merge(_sign_panel_xy(RC['anno2011'], 21.60, 28.60, z_a11 + 2.75, z_a11 + 2.75 + _sign_h(RC['anno2011'], 3.30), 3.30, face='-y', mat='SIGN_CARMEN'))
    g.merge(PR.awning(width=3.60, depth=.55, stripes=('#efe6d2', '#efe6d2'), drop=.20, seed=741, slope=15.0, frame='#e4ded2', box='#efeae0'),
            T(21.60, 28.63, z_a11 + 2.70))                                    # cream valance under the sign
    g.merge(_celosia(19.6, 23.6, 28.72, z_a11 + 3.44, .90, WHITE_R))              # white celosia on the bar roof
    # Warm open cedar-timber pergola with knee braces & festoon lights extending east toward the sea!
    tw_p = hexc('#bc8650', .22)
    for px_ in (23.6, 25.6, 27.4):
        for py_ in (27.4, 29.8):
            g.merge(rbox(.15, .15, .09, .008, 'IRON', dk_ch, (px_, py_, z_a11 + .045)))
            g.merge(rbox(.125, .125, 2.78, .010, 'WOOD', tw_p, (px_, py_, z_a11 + 1.45)))
            g.merge(bar([[px_, py_, z_a11 + 2.28], [px_, py_ + (0.45 if py_ < 28.5 else -0.45), z_a11 + 2.74]], .075, .075, 'WOOD', tw_p, .006))
    for rx_ in np.linspace(23.5, 27.5, 10):
        g.merge(rbox(.08, 2.75, .12, .008, 'WOOD', jitter(rng, tw_p, .05), (rx_, 28.6, z_a11 + 2.82)))
    put_prop(sk, PR.string_lights(np.array([23.65, 27.48, z_a11 + 2.66]), np.array([27.35, 27.48, z_a11 + 2.66]), sag=.09, n=8, seed=770, power=.70), np.eye(4), 'string')
    # Piazza-grade 12-rib white café umbrellas over beach terrace tables!
    for ui, (ux_, uy_) in enumerate(((24.8, 27.4), (27.2, 27.4))):
        zu_ = float(_beach_z(ux_))
        g.merge(rbox(.40, .40, .06, .010, 'STONE', hexc('#706c66', .24), (ux_, uy_, zu_ + .03)))
        g.merge(PC.beach_umbrella(seed=750 + ui, r=1.32, h=2.26, ribs=8, col_hex='#f8f6f0'), T(ux_, uy_, zu_ + .05))
        g.merge(PR.cafe_table_round(750 + ui, r=.36, top='marble'), T(ux_, uy_, zu_ + .004))
        for k_c, (dx_c, ang_c) in enumerate(((-.58, math.pi / 2), (.58, -math.pi / 2))):
            g.merge(PR.bistro_chair(756 + ui * 2 + k_c, tone=('#4f8a64', '#e4a0a0')[(ui + k_c) % 2]), T(ux_ + dx_c, uy_, zu_ + .004) @ Rz(ang_c))
    # Green coastal terrace turf with 3 Piazza-grade slatted beach loungers & coral-red cushions behind wooden posts & rope!
    g.merge(rbox(3.40, 2.15, .06, .010, 'FABRIC', hexc('#68844c', .34), (27.4, 30.2, z_a11 + .03)))
    for li, lx_ in enumerate((26.2, 27.4, 28.6)):
        g.merge(PC.sun_lounger(seed=772 + li, frame_hex='#f5f3ed', cushion_hex='#d83b32', towel_hex='#f4efe6' if li == 1 else None),
                T(lx_, 30.2, z_a11 + .05) @ Rz(-math.pi / 2))
    # Wooden rope posts & black nautical rope edging the beach steps arrival (f_025!)
    r_posts = [(25.6, 28.95), (27.4, 28.95), (29.1, 28.95)]
    rp_top = []
    for rpx, rpy in r_posts:
        g.merge(rbox(.09, .09, .78, .012, 'WOOD', hexc('#8e6e4a', .30), (rpx, rpy, z_a11 + .39)))
        rp_top.append(np.array([rpx, rpy, z_a11 + .64]))
    for a_, b_ in zip(rp_top[:-1], rp_top[1:]):
        ts_ = np.linspace(0, 1, 9); rr_ = (1 - ts_)[:, None] * a_ + ts_[:, None] * b_; rr_[:, 2] -= .12 * np.sin(ts_ * math.pi)
        g.merge(PC.rail_bar(rr_, .024, .024, 'FABRIC', hexc('#222428', .32)))
    sk.lights.append(light((25.2, 28.2, z_a11 + 2.35), 54.0, (1.0, .84, .58), .22))
    col_box(sk, 'hull_stone_p6_anno11_bar', (21.60, 30.25, z_a11 + 1.7), (4.10, 3.30, 3.5))

    # 5c-5. Plain concrete block benches as in the video & tall silver-grey single-arc street lamps
    for bi, (bx_, by_) in enumerate(((8.0, 22.9), (20.8, 22.9))):
        zb_ = float(_beach_z(bx_))
        g.merge(rbox(1.90, .48, .44, .03, 'STONEFINE', hexc('#cfccc5', .12), (bx_, by_, zb_ + .22)))
        col_box(sk, f'hull_stone_p6_panca_mare_{bi}', (bx_, by_, zb_ + .23), (1.92, .50, .46))
    for li, lx_ in enumerate((9.2, 16.8, 24.0)):
        zl_ = float(_beach_z(lx_))
        put_prop(sk, PC.double_arc_lamp(seed=740 + li, h=5.85, twin=False, power=.95), T(lx_, 26.85, zl_ + .004) @ Rz(math.radians(-90)), 'lamp')
        col_box(sk, f'hull_metal_p6_lamp_mare_nocam_{li}', (lx_, 26.85, zl_ + 2.4), (.32, .32, 4.8))

    # ------------------------------------------------ 6. SIGNATURE AV. DEL CARMEN STREET FURNITURE & DOUBLE-ARC LAMPS (refs 01 & 02!)
    # 6a. Yellow & white directional street signpost (policia / centro / puerto / LA OLIVA, ref. 01 right!)
    g.merge(PC.dir_signpost(rects['carmen_dir'], seed=680, h=3.25), T(-.65, 11.45, .004) @ Rz(math.radians(-18)))
    col_box(sk, 'hull_metal_p6_cartelli_nocam', (-.65, 11.45, 1.4), (.36, .36, 2.8))

    # 6b. Galvanized tubular bike rack with 3 parked bicycles beside the roundabout sidewalk (ref. 01 foreground right!)
    g.merge(PC.bike_rack(seed=681, hoops=4), T(.05, 9.55, .004) @ Rz(math.radians(16)))
    for bi, (bx, by, bang, bcol) in enumerate((
        (-.55, 9.40, 1.38, '#2a5a9e'),
        (.05,  9.55, 1.56, '#c84238'),
        (.65,  9.72, 1.72, '#3c6e4e'),
    )):
        g.merge(PR.bicycle(seed=682 + bi, lean=.10, color=bcol, basket=(bi == 0)), T(bx, by, .004) @ Rz(bang))
    col_box(sk, 'hull_metal_p6_bici_nocam', (.05, 9.55, .55), (1.95, 1.05, 1.1))

    # 6c. Row of 7 slim matte-black pedestrian bollards right at the north rim of the roundabout (y = 13.85, Photos 2, 3, 4, 5!)
    for ki, bx_ in enumerate(np.linspace(-9.10, -2.90, 7)):
        g.merge(PC.bollard_black(seed=685 + ki, h=.82), T(bx_, 13.85, .016))
        col_box(sk, f'hull_metal_p6_paletto_nocam_{ki}', (bx_, 13.85, .42), (.18, .18, .86))

    # 6d. HERO ICONIC WOODEN SOLAR RING SCULPTURE on 3 white plinth blocks outside Sabina (strada.mp4 f_004!)
    rx_s, ry_s = -.85, 14.55
    put_prop(sk, PC.ring_sculpture(seed=690), T(rx_s, ry_s, .004) @ Rz(math.radians(-16)), 'street')
    for sx in (-1.00, 1.00):
        px_ = rx_s + sx * math.cos(math.radians(-16)); py_ = ry_s + sx * math.sin(math.radians(-16))
        add_plant(sk, P.geranium(seed=691 + int(sx > 0), color='#d84852', cascade=True, r=.18), T(px_, py_, .34))
    col_box(sk, 'hull_wood_p6_scultura_anello', (rx_s, ry_s, 1.05), (1.75, .82, 2.15), math.radians(-16))

    # 6e. 7 Tall Silver-Grey Double-Arc / Single-Arc Street Lamps along Av. del Carmen & Paseo Sur
    lamp_specs = [
        # (x, y, yaw_deg, twin, power)
        (-11.4,  3.8,   18.0, True,  1.00),     # SW roundabout corner
        ( -1.0, 12.6,  168.0, True,  1.00),     # SE roundabout / Sabina entry
        (-10.1, 16.2,    0.0, False, .95),      # West plaza
        ( -1.8, 28.4,  180.0, False, 1.00),     # Supermarket corner on Av. del Carmen
        (-10.1, 33.2,    0.0, False, .95),      # West pedestrian mid-avenue
        ( -2.2, 41.2,  180.0, False, .95),      # North pedestrian junction approaching Av. Maritima & Tapas Oscar
        ( 10.5, 10.3,  -90.0, False, .92),      # Paseo Sur connector heading east
    ]
    for li, (lx, ly, lang, twin, pw) in enumerate(lamp_specs):
        put_prop(sk, PC.double_arc_lamp(seed=700 + li, h=5.95, twin=twin, power=pw), T(lx, ly, .004) @ Rz(math.radians(lang)), 'lamp')
        col_box(sk, f'hull_metal_p6_lampione_nocam_{li}', (lx, ly, 2.4), (.32, .32, 4.8))

    # Coastal trash bins & subtle street signs (yield triangle at roundabout entry, ref. 01!)
    for bi, (bx, by) in enumerate(((-10.2, 11.4), (-2.1, 25.4), (-10.2, 37.8))):
        g.merge(PC.trash_bin(seed=710 + bi), T(bx, by, .004))
    # Authentic inverted-triangle Yield sign neatly beside SW FV-104 approach (never blocking plaza view!)
    g.merge(rod(np.array([[-10.1, 2.8, 0.0], [-10.1, 2.8, 2.32]]), .024, 'PAINTMETAL', PC.STEEL, 10, caps=True))
    tri_out = [(-.34, .28), (.34, .28), (0.0, -.30)]
    tri_in  = [(-.23, .22), (.23, .22), (0.0, -.18)]
    g.merge(extrude(tri_out, .036, 'PAINTMETAL', hexc('#cc322c', .14), .004), T(-10.1, 2.8, 2.15))
    g.merge(extrude(tri_in, .042, 'WHITEWASH', hexc('#f6f4ee', .04), .003), T(-10.1, 2.8, 2.15))

    # ------------------------------------------------ 7. PIAZZA-GRADE MICRO-LIFE: BOUGAINVILLEA, PLANTERS, CURB WEEDS, CAT & PIGEONS
    from . import props_animals as PAN
    # Lush terracotta flower pots & coastal agaves along Av. del Carmen & Downhill Beach Street
    for pi_c, (px_c, py_c, kd_c, sz_c) in enumerate((
        (-12.45, 17.8, 'orcio', .46), (-12.45, 27.6, 'classic', .44),
        (10.8, 21.85, 'orcio', .44), (19.9, 21.85, 'classic', .42), (10.3, 28.05, 'orcio', .44),
    )):
        zp_c = float(_beach_z(px_c)) if (px_c > 1.8 and 21.3 <= py_c <= 28.65) else .004
        g.merge(PR.terracotta_pot(kd_c, size=sz_c, seed=780 + pi_c), T(px_c, py_c, zp_c))
        sh_c = PR.pot_info(kd_c, sz_c)['soil_z'] + zp_c
        pl_c = P.agave_or_aloe(seed=785 + pi_c, kind='agave', r=.30) if pi_c % 2 == 0 else P.geranium(seed=785 + pi_c, color='#d63654', cascade=True, r=.18)
        add_plant(sk, pl_c, T(px_c, py_c, sh_c) @ Rz(float(rng.uniform(0, TAU))))
    # Climbing pink bougainvillea framing W1 corner & Hoplaco upper facade!
    add_plant(sk, P.climber(2.4, 5.8, seed=791, kind='bougainvillea', start_points=[.4], coverage=.32, density=.75),
              T(-12.96, 14.8, .01) @ Rz(math.pi / 2))
    add_plant(sk, P.climber(2.2, 5.4, seed=792, kind='bougainvillea', start_points=[.4], coverage=.30, density=.75),
              T(11.6, 28.42, float(_beach_z(11.6))))
    # Flower buckets outside Sabina/ALE-HOP + sleeping ginger cat + 4 coastal pigeons along Av. del Carmen!
    g.merge(PR.flower_bucket(seed=793, kind='mixed'), T(1.32, 15.85, .004))
    g.merge(PAN.cat_sleeping(seed=794, coat='ginger', size=1.0), T(-12.15, 19.65, .004) @ Rz(math.radians(-62)))
    g.merge(PAN.pigeon(pose='stand', seed=795), T(-4.4, 17.4, .020) @ Rz(math.radians(38)))
    g.merge(PAN.pigeon(pose='peck',  seed=796), T(-3.9, 17.8, .020) @ Rz(math.radians(-110)))
    g.merge(PAN.pigeon(pose='peck',  seed=797), T(-7.8, 27.6, .020) @ Rz(math.radians(75)))
    g.merge(PAN.pigeon(pose='stand', seed=798), T(12.2, 24.4, float(_beach_z(12.2)) + .004) @ Rz(math.radians(-20)))
    # Subtle spontaneous coastal grass tufts tucked along Paseo Sur retaining wall & Ficus tree wells
    weed_p6 = [[wx_, 4.52 + float(rng.uniform(-.04, .06)), .004] for wx_ in np.linspace(1.6, 23.0, 16)]
    add_plant(sk, P.ground_scatter(np.array(weed_p6), seed=799, mix='joints', scale=.78), np.eye(4))

    sk.spots['rotonda'] = np.array([-5.8, 3.4, .02])
    sk.spots['negozi'] = np.array([-6.0, 21.2, .02])
    sk.spots['anello'] = np.array([-3.6, 22.8, .02])
    return sk
