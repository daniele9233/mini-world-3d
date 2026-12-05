# Planning maps of the planet layout (docs/PLANET_LAYOUT.md). Pure numpy + Pillow, no Blender.
#   python tools/planet_map.py [out_dir]   -> planet_layout.png (whole planet around the pole), corralejo_layout.png (Corralejo, local frame)
# Also checks that the approved planet is unchanged within NEAR of the pole and that every area has its sun above the horizon.
import sys, math, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'blender', 'scripts'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from olw import planet as P2, planet_v1 as P1, planet_layout as L
from olw.core import unit

R = L.R; out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'docs', 'img'); os.makedirs(out, exist_ok=True)
try: FONT = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15); FB = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 17)
except OSError: FONT = FB = ImageFont.load_default()

def colour(h):
    img = np.zeros(h.shape + (3,)); land = h > L.SEA
    t = np.clip(h / 9, -0.05, 1)[..., None]; img[:] = np.array([.80, .78, .62]) * (1 - t) + np.array([.52, .46, .36]) * t
    d = np.clip((L.SEA - h) / 6, 0, 1)[..., None]; sea = np.array([.55, .80, .80]) * (1 - d) + np.array([.10, .27, .45]) * d
    return np.where(land[..., None], img, sea)

# ---------------------------------------------------------------- check: the piazza surroundings are untouched
V = unit(np.random.default_rng(1).normal(size=(200000, 3))); s = np.arccos(np.clip(V[:, 2], -1, 1)) * R; k = s < L.NEAR
d = np.abs(P2.height(V[k], R) - P1.height(V[k], R)); print(f'within {L.NEAR} m of the pole: max height change {d.max():.2e} m over {k.sum()} points')
# suns: elevation of the blended sun at every area centre and along the roads
for a in L.ANCHORS:
    print(f"sun {a['name']:16s} elevation {math.degrees(math.asin(np.clip(a['sun'] @ a['c'], -1, 1))):5.1f} deg  moon {math.degrees(math.asin(a['moon'] @ a['c'])):5.1f}")
worst = 90
for road in L.ROADS + [list(map(tuple, L.CORR.chart(L.C_ROADS['dune_road'][0])))]:
    q = np.array(road, float); pts = np.array([a + (b - a) * t for a, b in zip(q[:-1], q[1:]) for t in np.linspace(0, 1, 20)])
    D = unit(np.c_[pts / np.maximum(np.linalg.norm(pts, axis=1, keepdims=True), 1e-9) * np.sin(np.linalg.norm(pts, axis=1) / R)[:, None], np.cos(np.linalg.norm(pts, axis=1) / R)])
    el = np.degrees(np.arcsin(np.einsum('ij,ij->i', L.sun_at(D, clamp=False), D))); worst = min(worst, el.min())
    i = int(el.argmin()); print(f'  road from {tuple(np.round(q[0], 1))}: lowest blended sun {el[i]:5.1f} deg at chart {tuple(np.round(pts[i], 1))} (engine lifts it to >= {L.MIN_ELEV})')
print(f'lowest sun along all roads before the lift: {worst:.1f} deg')

# ---------------------------------------------------------------- whole planet, azimuthal map around the pole
N = 1100; SM = 250.0; a = np.linspace(-SM, SM, N); X, Y = np.meshgrid(a, -a); dd = np.hypot(X, Y); ok = dd <= SM; th = dd / R; kk = np.where(dd > 1e-9, np.sin(th) / np.maximum(dd, 1e-9), 0)
D = np.stack([X * kk, Y * kk, np.cos(th)], -1).reshape(-1, 3); h = P2.height(D, R).reshape(N, N); img = colour(h); img[~ok] = (1, 1, 1)
for r_ in (L.NEAR, 100, 141.4, 200): img[np.abs(dd - r_) < .35] = img[np.abs(dd - r_) < .35] * .6 + .4
im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im); px = lambda p: ((p[0] + SM) / (2 * SM) * N, (SM - p[1]) / (2 * SM) * N)
for road in L.ROADS: dr.line([px(p) for p in road], fill=(255, 255, 255), width=3)
def cpoly(frame, poly, fill=None, outline=(40, 40, 40), w=2, closed=True):
    q = [px(p) for p in frame.chart(np.array(poly, float))]; dr.polygon(q, fill=fill, outline=outline, width=w) if closed else dr.line(q, fill=outline, width=w)
cols = dict(calle_geranio=(214, 120, 90), av_carmen=(230, 170, 70), calle_iglesia=(200, 80, 120), av_maritima=(70, 140, 200), dune=(225, 200, 120))
for n, poly in L.C_PARTS.items(): cpoly(L.CORR, poly, outline=cols[n], w=3)
cpoly(L.CORR, L.C_ROADS['dune_road'][0], outline=(25, 25, 25), w=4, closed=False)
for n, f in L.RESERVED.items():
    hs = L.RES_HALF; cpoly(f, [(-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs)], outline=(90, 90, 90), w=3); c = px(f.chart([(0, 0)])[0]); dr.text((c[0] - 30, c[1] - 9), n.replace('riserva_', 'posto riservato '), fill=(30, 30, 30), font=FONT)
dr.ellipse([px((-36, 36)), px((36, -36))], outline=(150, 60, 40), width=3); dr.text((N / 2 - 24, N / 2 - 10), 'PIAZZA', fill=(120, 40, 20), font=FB)
for name, xy in (('CORRALEJO', (-20, 25)), ('Lobos', L.LOBOS[0]), ('Lanzarote', L.LANZAROTE[0])):
    c = px(L.CORR.chart([xy])[0]); dr.text((c[0] - 30, c[1] - 10), name, fill=(20, 20, 20), font=FB if name == 'CORRALEJO' else FONT)
dr.text((10, 8), 'Il pianeta visto dal polo (piazza al centro). Cerchi: 60 m (zona intoccata), 100 m, equatore, 200 m. Strade bianche, strada nera tra le dune.', fill=(20, 20, 20), font=FONT)
im.save(os.path.join(out, 'planet_layout.png')); print('wrote', os.path.join(out, 'planet_layout.png'))

# ---------------------------------------------------------------- Corralejo in its own frame
N2 = 1000; xs = np.linspace(-80, 100, N2); ys = np.linspace(110, -100, int(N2 * 210 / 180)); X, Y = np.meshgrid(xs, ys); Pl = np.c_[X.ravel(), Y.ravel()]
D = unit(L.CORR.to_planet(np.c_[Pl, np.zeros(len(Pl))])); h = P2.height(D, R).reshape(X.shape); img = colour(h)
im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im); sx = (N2 - 1) / 180; px = lambda p: ((p[0] + 80) * sx, (110 - p[1]) * sx)
for n, poly in L.C_PARTS.items(): dr.polygon([px(p) for p in poly], outline=cols[n], width=3)
dr.polygon([px(p) for p in L.C_TOWN], outline=(120, 120, 120), width=1)
for n, (line, w) in L.C_ROADS.items(): dr.line([px(p) for p in line], fill=(25, 25, 25) if n == 'dune_road' else (110, 110, 110), width=max(2, int(w * sx)))
dr.line([px(p) for p in L.C_PROMENADE], fill=(70, 140, 200), width=int(5 * sx))
dr.line([px(p) for p in L.C_HARBOUR], fill=(90, 90, 90), width=int(3 * sx))
(c, ro, ri) = L.C_ROUNDABOUT; dr.ellipse([px((c[0] - ro, c[1] + ro)), px((c[0] + ro, c[1] - ro))], outline=(110, 110, 110), width=int(2 * sx))
for (x, y), tag in L.C_RINGS: dr.ellipse([px((x - 2.5, y + 2.5)), px((x + 2.5, y - 2.5))], outline=(200, 30, 30) if tag else (60, 60, 60), width=3)
(cx, cy), cr = L.C_COVE; dr.text(px((cx - 8, cy + 9)), 'spiaggetta', fill=(20, 20, 20), font=FONT)
dr.rectangle([px((L.C_TAPAS[0] - 4, L.C_TAPAS[1] + 3)), px((L.C_TAPAS[0] + 4, L.C_TAPAS[1] - 3))], fill=(200, 80, 120))
lab = {'calle_geranio': ('E  Calle Geranio (casa)', (-44, 31)), 'av_carmen': ('D  Av. Ntra. Sra. del Carmen', (-36, 2)), 'calle_iglesia': ('C  Calle Iglesia / Tapas Oscar', (-2, 28)),
       'av_maritima': ('B  Av. Maritima', (-26, 58)), 'dune': ('A  Dune', (-26, -46))}
for n, (t, p) in lab.items(): dr.text(px(p), t, fill=cols[n] if n != 'dune' else (150, 110, 30), font=FB)
for t, p in (('Lobos', (60, 0)), ('Lanzarote (sagoma)', (40, 92)), ('colline vulcaniche', (-62, -26)), ('porto', (-44, 80)), ('strada nera tra le dune', (4, -60)), ('verso la piazza', (2, -86))): dr.text(px(p), t, fill=(30, 30, 30), font=FONT)
for x in range(-80, 101, 20): dr.line([px((x, 110)), px((x, 106))], fill=(0, 0, 0)); dr.text(px((x + 1, 109)), f'{x}', fill=(0, 0, 0), font=FONT)
for y in range(-100, 111, 20): dr.line([px((-80, y)), px((-76, y))], fill=(0, 0, 0)); dr.text(px((-79, y + 1)), f'{y}', fill=(0, 0, 0), font=FONT)
dr.text((10, im.height - 24), 'Corralejo nel suo riferimento (metri, nord vero in alto). Cerchio rosso: il loro anello di sassi.', fill=(10, 10, 10), font=FONT)
im.save(os.path.join(out, 'corralejo_layout.png')); print('wrote', os.path.join(out, 'corralejo_layout.png'))
