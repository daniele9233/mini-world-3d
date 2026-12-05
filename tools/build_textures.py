# -*- coding: utf-8 -*-
"""From the CC0 sources to the game sets: neutralised colour (to be tinted), GL normal, ORM, masks.
Light painterly filter: removes fine photographic noise, keeps the forms. Usage: python build_textures.py [keys...]"""
import os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'assets', 'textures', 'src'); OUT = os.path.join(HERE, '..', 'assets', 'textures', 'web'); os.makedirs(OUT, exist_ok=True)

def rd(n, size):
    im = cv2.imread(os.path.join(SRC, n), cv2.IMREAD_COLOR); assert im is not None, n
    im = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA) if im.shape[0] != size else im
    return im[..., ::-1].astype(np.float32) / 255
def wr(n, a, q=93):
    a = (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
    if a.ndim == 3 and a.shape[2] == 4: a = a[..., [2, 1, 0, 3]]
    elif a.ndim == 3: a = a[..., ::-1]
    cv2.imwrite(os.path.join(OUT, n), a, [cv2.IMWRITE_JPEG_QUALITY, q])
def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def wrap(f, a, p=64): b = cv2.copyMakeBorder(a, p, p, p, p, cv2.BORDER_WRAP); b = f(b); return b[p:-p, p:-p]
def blur(a, s): return wrap(lambda b: cv2.GaussianBlur(b, (0, 0), s), a.astype(np.float32), p=max(16, int(s * 4)))
def paint(a, amt=.6, d=9, sc=.12, ss=6):
    f = wrap(lambda b: cv2.bilateralFilter(b, d, sc, ss), a.astype(np.float32)); f = wrap(lambda b: cv2.bilateralFilter(b, d, sc * .8, ss), f); return a * (1 - amt) + f * amt
LUMA = np.array([.3, .59, .11], np.float32)
def neutral(c, keep=.5, target=.5):
    """Linear ratio to the mean; keep = how much hue variation survives. The shader does tint * tex * 2."""
    l = lin(c); m = l.mean((0, 1)); r = l / m; g = r @ LUMA; g = g[..., None] * (1 - keep) + r * keep
    return srgb(np.clip(g * target, 0, 1))
def soften_n(n, k=.8, sig=.8):
    v = n * 2 - 1; xy = blur(v[..., :2], sig) * k if sig > 0 else v[..., :2] * k
    z = np.sqrt(np.clip(1 - (xy ** 2).sum(-1, keepdims=True), .05, 1)); return np.concatenate([xy, z], -1) * .5 + .5
def add_n(a, b, ka=1., kb=1.):
    va, vb = a * 2 - 1, b * 2 - 1; s = va[..., :2] / np.clip(va[..., 2:], .2, 1) * ka + vb[..., :2] / np.clip(vb[..., 2:], .2, 1) * kb
    v = np.dstack([s, np.ones(s.shape[:2], np.float32)]); v /= np.linalg.norm(v, axis=-1, keepdims=True); return v * .5 + .5
def h2n(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    v = np.dstack([-gx, gy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=-1, keepdims=True); return (v * .5 + .5).astype(np.float32)
def tnoise(size, beta=1.6, aniso=(1, 1), seed=0, lo=1, hi=1e9):
    """Tileable spectral noise in 0..1; aniso=(x,y) stretches."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((size, size))); fy = np.fft.fftfreq(size)[:, None] * size; fx = np.fft.fftfreq(size)[None] * size
    k = np.hypot(fx * aniso[0], fy * aniso[1]); w = np.where((k >= lo) & (k <= hi), np.maximum(k, 1e-6) ** (-beta), 0); n = np.real(np.fft.ifft2(f * w)); n = (n - n.mean()) / n.std()
    return np.clip(n * .18 + .5, 0, 1).astype(np.float32)
def orm(ao, r, m=0.): return np.dstack([np.broadcast_to(np.float32(ao), r.shape), r, np.broadcast_to(np.float32(m), r.shape)])

def std(key, src, size, keep=None, nk=.9, nsig=.7, amt=.55, sat=1., tint=(1, 1, 1), rmul=1., rmin=0.):
    c = rd(src + '_diff.jpg', size); c = paint(c, amt)
    if keep is not None: c = neutral(c, keep)
    else:
        l = lin(c); g = l @ LUMA; l = g[..., None] * (1 - sat) + l * sat; c = srgb(l * np.array(tint, np.float32))
    wr(f'{key}_c.jpg', c); wr(f'{key}_n.png', soften_n(rd(src + '_nor.jpg', size), nk, nsig)); a = rd(src + '_arm.jpg', size); a[..., 1] = np.clip(a[..., 1] * rmul, rmin, 1); wr(f'{key}_r.jpg', a)

def plaster():
    s = 2048; c = paint(rd('red_plaster_weathered_diff.jpg', s), .5)
    l = lin(c); r = l / l.mean((0, 1)); g = r @ LUMA; g = 1 + (g - 1) * 1.15; chroma = r / np.maximum(g[..., None], .05)
    big = tnoise(s, 1.9, seed=3, lo=1, hi=40) * .22 + .89; out = g[..., None] * (1 + (chroma - 1) * .45) * big[..., None]; wr('plaster_c.jpg', srgb(np.clip(out * .5, 0, 1)))
    wr('plaster_n.png', add_n(soften_n(rd('red_plaster_weathered_nor.jpg', s), 1, .7), rd('clay_plaster_nor.jpg', s), .75, 1.15))
    a = rd('red_plaster_weathered_arm.jpg', s); a[..., 0] = .35 + .65 * a[..., 0]; a[..., 1] = np.clip(.78 + (a[..., 1] - a[..., 1].mean()) * .8, .5, 1); a[..., 2] = 0; wr('plaster_r.jpg', a)

def grunge():
    s = 2048
    w = rd('white_rough_plaster_diff.jpg', s); lum = w.mean(-1); peel = np.clip((blur(lum, 1.2) - .5) / .3, 0, 1); peel = blur(peel, 2.0); peel = np.clip(peel * .75 + blur(peel, 40) * .25, 0, 1)
    d = rd('worn_mossy_plasterwall_diff.jpg', s).mean(-1); leak = 1 - np.clip((blur(d, 1.0) - .25) / .4, 0, 1)
    wr('grunge.png', np.dstack([peel, leak, tnoise(s, 1.7, seed=11, lo=1, hi=90), tnoise(s, .55, seed=23, lo=40, hi=600)]))

def travertine():
    s = 1024; bands = tnoise(s, 1.25, (.22, 1.0), 31, 2, 400); fine = tnoise(s, 1.0, (.35, 1.0), 37, 8, 500); cloud = tnoise(s, 1.9, seed=41, lo=1, hi=24)
    pores = tnoise(s, .75, (.30, 1.0), 43, 16, 260); hole = np.clip((pores - .70) / .08, 0, 1); hole = blur(hole, .9) * np.clip((bands - .34) * 3.2, 0, 1)
    v = .86 + (bands - .5) * .34 + (fine - .5) * .16 + (cloud - .5) * .22; warm = np.array([1.0, .955, .86], np.float32); cool = np.array([.97, .965, .945], np.float32)
    k = np.clip((bands - .35) * 2.2, 0, 1)[..., None]; col = (warm * (1 - k) + cool * k) * v[..., None]; col = col * (1 - .45 * hole)[..., None] * np.array([1, .97, .92], np.float32) ** hole[..., None]
    wr('travertine_c.jpg', srgb(np.clip(col, 0, 1) * .5 / .86)); h = fine * .05 + cloud * .10 + bands * .04 - hole * .30
    wr('travertine_n.png', h2n(blur(h.astype(np.float32), .6), 5.0)); wr('travertine_r.jpg', orm(1 - .55 * hole, np.clip(.62 + (fine - .5) * .3 + hole * .25, .3, 1).astype(np.float32)))

def stonefine():
    s = 1024; wr('stonefine_c.jpg', neutral(paint(rd('sandstone_cracks_diff.jpg', s), .4), .25)); wr('stonefine_n.png', soften_n(rd('sandstone_cracks_nor.jpg', s), .9, .8)); a = rd('sandstone_cracks_arm.jpg', s); a[..., 2] = 0; wr('stonefine_r.jpg', a)

def woodpaint():
    s = 1024; out = {}
    for suf in ('diff', 'nor', 'arm'):
        a = rd(f'green_rough_planks_{suf}.jpg', 1024); parts = []
        for lo, hi in ((347, 541), (561, 751), (771, 960)):
            q = a[lo:hi]; m = q[::-1].copy()
            if suf == 'nor': m[..., 1] = 1 - m[..., 1]
            parts += [q, m]
        out[suf] = cv2.resize(np.concatenate(parts).astype(np.float32), (s, s), interpolation=cv2.INTER_AREA)
    c = paint(out['diff'], .3); l = lin(c); r = l / np.median(l, (0, 1)); g = np.clip(r @ LUMA, 0, 2.4); g = 1 + (g - 1) * np.where(g > 1, .45, 1.0); wr('woodpaint_c.jpg', srgb(np.repeat(np.clip(g * .5, 0, 1)[..., None], 3, 2)))
    wr('woodpaint_n.png', soften_n(out['nor'], .85, .6)); a = out['arm']; a[..., 0] = .4 + .6 * a[..., 0]; a[..., 1] = np.clip(a[..., 1] * .95, .35, 1); a[..., 2] = 0; wr('woodpaint_r.jpg', a)

def under():
    s = 1024; l = lin(paint(rd('rough_plaster_03_diff.jpg', s), .45)) * np.array([1.12, 1.03, .92], np.float32) * 1.25
    wr('under_c.jpg', srgb(l)); wr('under_n.png', soften_n(rd('rough_plaster_03_nor.jpg', s), .95, .6)); wr('under_r.jpg', rd('rough_plaster_03_arm.jpg', s))

def slabs():
    """Brushed grey basalt/granite stone surface for Av. Maritima slabs (procedural, neutral: real slab joints are geometry)."""
    s = 1024
    broad = tnoise(s, 1.85, seed=71, lo=1, hi=26); mid = tnoise(s, 1.25, seed=72, lo=10, hi=180)
    grain = tnoise(s, .65, seed=73, lo=60, hi=900); speck = tnoise(s, .35, seed=74, lo=220, hi=2400)
    brush = tnoise(s, 1.35, aniso=(3.5, 1.0), seed=75, lo=8, hi=260)
    v = 1 + (broad - .5) * .18 + (mid - .5) * .12 + (grain - .5) * .14 + (speck - .5) * .16 + (brush - .5) * .06
    col = np.clip(.5 * v[..., None] * np.array([1.0, .995, .99], np.float32), 0, 1); wr('slabs_c.jpg', srgb(col))
    h = (broad - .5) * .28 + (mid - .5) * .22 + (grain - .5) * .18 + (speck - .5) * .09 + (brush - .5) * .10
    wr('slabs_n.png', h2n(blur(h.astype(np.float32), .7), 5.5))
    wr('slabs_r.jpg', orm(np.clip(.94 + (grain - .5) * .14, .75, 1).astype(np.float32), np.clip(.80 + (broad - .5) * .22 + (mid - .5) * .14 - (speck - .5) * .12, .52, 1).astype(np.float32)))

def lava():
    """Porous coastal volcanic basalt (procedural, neutral: tinted per vertex): vesicles, stepped crust, crisp sunlit ridges."""
    s = 1024; base = tnoise(s, 1.55, seed=81, lo=1, hi=55); mid = tnoise(s, 1.15, seed=82, lo=10, hi=280); fine = tnoise(s, .72, seed=83, lo=70, hi=1400)
    ves = tnoise(s, .88, seed=84, lo=36, hi=480); pit = np.clip((ves - .62) / .09, 0, 1); pit = blur(pit, .75)
    ridge = 1 - np.abs(mid - .5) * 2; ridge = ridge ** 1.35
    h = base * .46 + mid * .32 + fine * .14 + ridge * .18 - pit * .48
    v = 1.04 + (base - .5) * .32 + (fine - .5) * .26 + ridge * .22 - pit * .50
    col = np.clip(.5 * v[..., None] * np.array([1.02, .99, .95], np.float32), 0, 1); wr('lava_c.jpg', srgb(col))
    wr('lava_n.png', h2n(blur(h.astype(np.float32), .55), 10.0))
    wr('lava_r.jpg', orm(np.clip(1 - .52 * pit, .38, 1).astype(np.float32), np.clip(.84 + (fine - .5) * .22 - ridge * .16 + pit * .14, .48, 1).astype(np.float32)))

def whitewash():
    """Hand-trowelled Canarian lime whitewash (procedural, neutral): tactile render waves, warm chalky grit, no peeling."""
    s = 1024; cloud = tnoise(s, 1.9, seed=91, lo=1, hi=22); wave = tnoise(s, 1.35, seed=92, lo=3, hi=85, aniso=(1, 1.45))
    trowel = tnoise(s, 1.2, seed=95, lo=8, hi=140, aniso=(1.7, 1.0)); grit = tnoise(s, .58, seed=93, lo=140, hi=2000)
    v = 1 + (cloud - .5) * .09 + (wave - .5) * .055 + (trowel - .5) * .04 + (grit - .5) * .065
    wr('whitewash_c.jpg', srgb(np.clip(.5 * v[..., None] * np.array([1.005, 1.0, .99], np.float32), 0, 1)))
    h = (wave - .5) * 1.15 + (trowel - .5) * .55 + (grit - .5) * .22
    wr('whitewash_n.png', h2n(blur(h.astype(np.float32), .8), 4.2))
    wr('whitewash_r.jpg', orm(np.clip(.97 + (wave - .5) * .06, .85, 1).astype(np.float32), np.clip(.87 + (cloud - .5) * .14 + (grit - .5) * .10, .65, 1).astype(np.float32)))

def paintmetal():
    """Satin marine enamel paint (Corralejo cobalt rails, poles, trims, procedural, neutral): clean coat, gentle salt bloom."""
    s = 1024; cloud = tnoise(s, 1.95, seed=101, lo=1, hi=18); salt = tnoise(s, 1.4, seed=102, lo=6, hi=90)
    peel = tnoise(s, .65, seed=103, lo=90, hi=1200); brush = tnoise(s, 1.25, aniso=(4.0, 1.0), seed=104, lo=10, hi=220)
    v = 1 + (cloud - .5) * .08 + (salt - .5) * .05 + (peel - .5) * .035 + (brush - .5) * .03
    wr('paintmetal_c.jpg', srgb(np.clip(.5 * v[..., None] * np.array([1.0, 1.0, 1.0], np.float32), 0, 1)))
    h = (cloud - .5) * .18 + (peel - .5) * .22 + (brush - .5) * .14
    wr('paintmetal_n.png', h2n(blur(h.astype(np.float32), .75), 2.8))
    wr('paintmetal_r.jpg', orm(1.0, np.clip(.44 + (salt - .5) * .22 + (cloud - .5) * .16, .24, .78).astype(np.float32)))

def beachsand():
    """Sunlit Canarian golden beach sand (procedural, neutral): gentle trade-wind ripples, fine quartz/shell grains."""
    s = 1024; y, x = np.mgrid[0:s, 0:s].astype(np.float32) / s
    warp = tnoise(s, 1.7, seed=111, lo=1, hi=20)
    rip = np.sin((y * 14.0 + (warp - .5) * 2.2) * np.pi * 2) * .5 + .5
    rip = rip ** 1.35 * (0.45 + 0.55 * tnoise(s, 1.6, seed=112, lo=1, hi=16))
    broad = tnoise(s, 1.85, seed=113, lo=1, hi=28); grains = tnoise(s, .38, seed=114, lo=180, hi=2400)
    shells = np.clip((tnoise(s, .45, seed=115, lo=140, hi=1600) - .76) / .10, 0, 1)
    v = 1.0 + (broad - .5) * .14 + (rip - .5) * .08 + (grains - .5) * .18 + shells * .14
    col = np.clip(.5 * v[..., None] * np.array([1.01, .995, .97], np.float32), 0, 1); wr('beachsand_c.jpg', srgb(col))
    h = rip * .42 + (broad - .5) * .28 + (grains - .5) * .16 + shells * .08
    wr('beachsand_n.png', h2n(blur(h.astype(np.float32), .65), 6.2))
    wr('beachsand_r.jpg', orm(np.clip(.94 + (rip - .5) * .10, .80, 1).astype(np.float32), np.clip(.86 + (broad - .5) * .12 - shells * .22 - (grains - .5) * .12, .52, .98).astype(np.float32)))

def dunesand():
    """Cream-white Corralejo dune sand (procedural, neutral): crisp asymmetric trade-wind ripples & fine marine-shell quartz grains."""
    s = 1024; y, x = np.mgrid[0:s, 0:s].astype(np.float32) / s
    warp = tnoise(s, 1.85, seed=121, lo=1, hi=18)
    # asymmetric sawtooth-like aeolian wind ripples (gentle windward rise, sharper leeward trough)
    ph = (y * 18.0 + (warp - .5) * 1.9) * np.pi * 2
    rip = (np.sin(ph) + .34 * np.sin(ph * 2 - .55) + .12 * np.sin(ph * 3 - 1.1)) * .40 + .5
    rip = np.clip(rip, 0, 1) * (.55 + .45 * tnoise(s, 1.55, seed=122, lo=1, hi=14))
    broad = tnoise(s, 1.9, seed=123, lo=1, hi=22); grains = tnoise(s, .35, seed=124, lo=200, hi=2600)
    glint = np.clip((tnoise(s, .42, seed=125, lo=160, hi=1800) - .78) / .10, 0, 1)
    v = 1.0 + (broad - .5) * .09 + (rip - .5) * .075 + (grains - .5) * .12 + glint * .10
    col = np.clip(.5 * v[..., None] * np.array([1.008, 1.00, .982], np.float32), 0, 1); wr('dunesand_c.jpg', srgb(col))
    h = rip * .58 + (broad - .5) * .20 + (grains - .5) * .12 + glint * .05
    wr('dunesand_n.png', h2n(blur(h.astype(np.float32), .55), 7.8))
    wr('dunesand_r.jpg', orm(np.clip(.95 + (rip - .5) * .08, .82, 1).astype(np.float32), np.clip(.88 + (broad - .5) * .10 - glint * .28 - (grains - .5) * .10, .54, .98).astype(np.float32)))

def asphalt():
    """Weathered volcanic-aggregate black asphalt of FV-104 (procedural, neutral): coarse basalt grit, wheel-track sheen, fine cracks."""
    s = 1024; broad = tnoise(s, 1.75, seed=131, lo=1, hi=24); mid = tnoise(s, 1.15, seed=132, lo=14, hi=240)
    grit = tnoise(s, .45, seed=133, lo=160, hi=2200); speck = np.clip((tnoise(s, .40, seed=134, lo=180, hi=2400) - .74) / .12, 0, 1)
    cr = tnoise(s, 1.4, seed=135, lo=4, hi=90); crack = np.clip((.032 - np.abs(cr - .5)) / .032, 0, 1) ** 1.6
    v = 1.0 + (broad - .5) * .18 + (mid - .5) * .14 + (grit - .5) * .26 + speck * .22 - crack * .38
    col = np.clip(.5 * v[..., None] * np.array([.99, .995, 1.01], np.float32), 0, 1); wr('asphalt_c.jpg', srgb(col))
    h = (broad - .5) * .18 + (mid - .5) * .24 + (grit - .5) * .36 + speck * .14 - crack * .55
    wr('asphalt_n.png', h2n(blur(h.astype(np.float32), .50), 7.2))
    wr('asphalt_r.jpg', orm(np.clip(.94 - crack * .35, .52, 1).astype(np.float32), np.clip(.86 + (broad - .5) * .16 - speck * .18 + crack * .12, .56, .98).astype(np.float32)))

JOBS = {
 'slabs': slabs, 'lava': lava, 'whitewash': whitewash, 'paintmetal': paintmetal, 'beachsand': beachsand, 'dunesand': dunesand, 'asphalt': asphalt,
 'plaster': plaster, 'grunge': grunge, 'travertine': travertine, 'stonefine': stonefine, 'under': under,
 'brick': lambda: std('brick', 'medieval_red_brick', 2048, None, .9, .6, .5, .82, (1.05, 1.0, .95)),
 'blocks': lambda: std('blocks', 'medieval_blocks_05', 2048, None, .95, .6, .45, .62, (1.02, 1.0, 1.0)),
 'rubble': lambda: std('rubble', 'plaster_stone_wall_02', 1024, None, .95, .6, .45, .9, (1.15, 1.08, 1.0)),
 'drystone': lambda: std('drystone', 'rustic_stone_wall_02', 1024, None, .95, .6, .45, .75, (1.18, 1.12, 1.06)),
 'woodpaint': woodpaint,
 'wood': lambda: std('wood', 'wood_table_worn', 1024, .35, .9, .6, .35),
 'planks': lambda: std('planks', 'wood_shutter', 1024, None, .9, .6, .35, .8, (.9, .9, .95)),
 'linen': lambda: std('linen', 'rough_linen', 1024, 0., .8, .4, .2),
 'metal': lambda: std('metal', 'metal_plate_02', 1024, .2, .5, 1.2, .3),
 'bark': lambda: std('bark', 'bark_brown_02', 1024, .5, .95, .6, .4),
 'barkpine': lambda: std('barkpine', 'pine_bark', 1024, None, .95, .6, .4, .9, (1.1, 1.0, .95)),
 'barkolive': lambda: std('barkolive', 'bark_willow', 1024, .4, .95, .6, .4),
 'sand': lambda: std('sand', 'coast_sand_04', 1024, .4, .8, .8, .4),
 'gravel': lambda: std('gravel', 'sandy_gravel', 1024, .4, .9, .6, .4),
 'dirt': lambda: std('dirt', 'park_dirt', 1024, .6, .9, .6, .45),
 'forest': lambda: std('forest', 'forest_floor', 1024, None, .9, .6, .45, .8),
 'trail': lambda: std('trail', 'rocky_trail_02', 1024, .5, .9, .6, .45),
 'cobblefar': lambda: std('cobblefar', 'cobblestone_color', 1024, None, .95, .6, .4, .7, (.85, .85, .88)),
 'flag': lambda: std('flag', 'monastery_stone_floor', 1024, None, .95, .6, .4, .8, (1.4, 1.45, 1.5)),
 'meadow': lambda: std('meadow', 'rocky_terrain_02', 1024, None, .9, .6, .45, .78, (1.04, 1.0, .82)),
 'soilfine': lambda: std('soilfine', 'forest_ground_04', 1024, None, .9, .6, .45, .85, (1.05, 1.0, .95)),
 'path': lambda: std('path', 'grass_path_2', 1024, None, .9, .6, .45, .8, (1.06, 1.02, .96)),
 'granite': lambda: std('granite', 'rock_tile_floor', 1024, None, .95, .6, .4, .8, (1.1, 1.08, 1.02)),
}
if __name__ == '__main__':
    for k in (sys.argv[1:] or JOBS): JOBS[k](); print(k, flush=True)
