# -*- coding: utf-8 -*-
"""Atlante delle insegne per le rifiniture di Corralejo (docs/CORRALEJO_RIFINITURA.md, piano docs/CORRALEJO_ESEMPIO_PIANO.md):
angolo Ale-Hop, via al mare e Bossa Beach; più avanti avenida, lungomare, Tapas Oscar e Calle Geranio.
I nomi veri dei negozi restano (decisione di Daniele) ma sono ridisegnati qui con Pillow e i font liberi DejaVu: nessuna
fotografia, nessun logo disegnato copiato (dove il negozio vero ha un disegno, qui c'è una forma geometrica semplice).
I fotogrammi del video servono solo come riferimento a occhio e non entrano mai nell'atlante.
L'atlante è A SOLA AGGIUNTA: un rettangolo già usato non si sposta mai, perché le parti già costruite puntano alle sue UV.
Spazio libero per le parti successive: x >= 1808 per y 1512..1800, x >= 688 per y >= 1808 (il lungomare P8 usa il resto di y >= 1512).
Uso (senza Blender): python -c "from olw import signs_carmen; signs_carmen.build()"
  -> assets/textures/web/signs_carmen_c.png, public/textures/signs_carmen_c.png, blender/scenes/cache/signs_carmen.json;
  poi la KTX2: node tools/ktx2.mjs <cartella con il solo png> public/textures"""
import os, json, math
import numpy as np
from .signs import _font, _grain

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
WEB = os.path.join(ROOT, 'assets', 'textures', 'web'); PUB = os.path.join(ROOT, 'public', 'textures')
META = os.path.join(ROOT, 'blender', 'scenes', 'cache', 'signs_carmen.json')
W, H = 2048, 2048
SANS, SANS_B, SANS_BO = 'DejaVuSans.ttf', 'DejaVuSans-Bold.ttf', 'DejaVuSans-BoldOblique.ttf'
SERIF_B, SERIF_BI = 'DejaVuSerif-Bold.ttf', 'DejaVuSerif-BoldItalic.ttf'
WALL = '#f3f1eb'                                   # = WHITE_R of carmen_p6: insegne dipinte direttamente sul muro bianco


# ------------------------------------------------------------------------------------------------------------- helpers
def _c(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _ca(h, a=255): return _c(h) + (a,)


def _line(segs, font, stroke=0, stroke_fill=None, track=0.0):
    """One line of text as a tight RGBA image. segs = [(text, '#rrggbb'), ...]; track = extra letter spacing in em
    (then the letters are drawn one by one on a common baseline)."""
    from PIL import Image, ImageDraw
    chars = [(ch, f) for t, f in segs for ch in t]
    sp = font.size * track; asc, desc = font.getmetrics(); adv = [font.getlength(ch) for ch, _ in chars]
    w = int(sum(adv) + sp * max(len(chars) - 1, 0) + 2 * stroke + 8); h = asc + desc + 2 * stroke + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = stroke + 4
    sf = _ca(stroke_fill) if stroke_fill else None
    if track == 0 and len(segs) == 1:
        d.text((x, stroke + 4), segs[0][0], font=font, fill=_ca(segs[0][1]), stroke_width=stroke, stroke_fill=sf)
    else:
        for (ch, f), a in zip(chars, adv):
            d.text((x, stroke + 4), ch, font=font, fill=_ca(f), stroke_width=stroke, stroke_fill=sf); x += a + sp
    bb = im.getbbox(); return im.crop(bb) if bb else im


def _put(im, t, box, squeeze=1.0, align='c', valign='c'):
    """Paste the RGBA image t into box = (x, y, w, h) as large as it fits; squeeze < 1 narrows the letters (condensed)."""
    from PIL import Image
    x, y, w, h = box; s = min(w / (t.width * squeeze), h / t.height)
    tw, th = max(1, int(round(t.width * s * squeeze))), max(1, int(round(t.height * s)))
    t = t.resize((tw, th), Image.LANCZOS)
    ox = x + (w - tw) // 2 if align == 'c' else (x if align == 'l' else x + w - tw)
    oy = y + (h - th) // 2 if valign == 'c' else (y if valign == 't' else y + h - th)
    im.paste(t, (int(ox), int(oy)), t)


def _bg(im, x0, y0, w, h, col, col2=None):
    """Flat or vertical-gradient background; returns an ImageDraw on im."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    if col2 is None:
        d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=_c(col)); return d
    a, b = np.array(_c(col), float), np.array(_c(col2), float)
    for j in range(h):
        d.line([(x0, y0 + j), (x0 + w - 1, y0 + j)], fill=tuple(int(v) for v in a + (b - a) * j / max(h - 1, 1)))
    return d


def _petal(d, cx, cy, ang, L, wd, col, width):
    """Outline of a pointed lotus petal growing up from (cx, cy), turned clockwise by ang degrees."""
    a = math.radians(ang); half = [(wd * math.sin(math.pi * t) * (1 - .35 * t), -L * t) for t in np.linspace(0, 1, 24)]
    pts = half + [(-x, y) for x, y in reversed(half)]
    P = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
    d.line(P + [P[0]], fill=col, width=width, joint='curve')


def _palm(d, x, y, s, col, seed):
    """Silhouette of a palm crown: 7 drooping fronds fanned above (x, y), size s pixels."""
    r = np.random.default_rng(seed)
    for k in range(7):
        th = math.radians(-165 + k * 25 + r.uniform(-6, 6)); L = s * r.uniform(.8, 1.05)
        pts = [(x + math.cos(th) * L * t, y + math.sin(th) * L * t + .35 * L * t * t) for t in np.linspace(0, 1, 9)]
        d.line(pts, fill=col, width=max(2, int(s * .05)))
        for i in range(1, 8):
            px, py = pts[i]; ll = s * .22 * (1 - i / 9)
            for sg in (-1, 1):
                a = th + sg * math.radians(55)
                d.line([(px, py), (px + math.cos(a) * ll, py + math.sin(a) * ll + ll * .3)], fill=col, width=max(1, int(s * .03)))


def _arc_text(im, text, font, cx, cy, r, fill, stroke=0, stroke_fill=None, track=.10):
    """Letters along the top of a circle of radius r, centred on 12 o'clock, each upright on the arc and spaced by its own
    advance width (+ track em), so narrow and wide letters never overlap."""
    from PIL import Image
    adv = [font.getlength(ch) + font.size * track for ch in text]; tot = sum(adv) - font.size * track
    a = -tot / 2
    for ch, w in zip(text, adv):
        ang = math.degrees((a + (w - font.size * track) / 2) / r); a += w
        t = _line([(ch, fill)], font, stroke, stroke_fill).rotate(-ang, resample=Image.BICUBIC, expand=True)
        px = cx + r * math.sin(math.radians(ang)); py = cy - r * math.cos(math.radians(ang))
        im.paste(t, (int(px - t.width / 2), int(py - t.height / 2)), t)


def _box(x0, y0, w, h, fx, fy, fw, fh):
    return (int(x0 + w * fx), int(y0 + h * fy), int(w * fw), int(h * fh))


# ------------------------------------------------------------------------------------------------------------ painters
def makhoul(im, x0, y0, w, h):
    """MAKHOUL SWIMWEAR: dark letters straight on the white wall, wide tracking (video 5:35)."""
    _bg(im, x0, y0, w, h, WALL)
    _put(im, _line([('MAKHOUL', '#2b3340')], _font(SANS, 160), track=.28), _box(x0, y0, w, h, .06, .10, .88, .52))
    _put(im, _line([('SWIMWEAR', '#2b3340')], _font(SANS, 80), track=.55), _box(x0, y0, w, h, .30, .70, .40, .16))
    _grain(im, x0, y0, w, h, 501, 1.6)


def mantra(im, x0, y0, w, h):
    """Mantra Lounge: blue fascia; a plain white M with a thin ring stands in for the drawn winged logo."""
    d = _bg(im, x0, y0, w, h, '#1f3f78')
    _put(im, _line([('M', '#f4f6f8')], _font(SERIF_B, 300)), _box(x0, y0, w, h, .05, .26, .22, .66))
    cx, cy, rx, ry = x0 + w * .16, y0 + h * .15, w * .055, h * .045
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=(244, 246, 248), width=7)
    _put(im, _line([('Mantra Lounge', '#f4f6f8')], _font(SERIF_BI, 160)), _box(x0, y0, w, h, .31, .24, .65, .48))
    d.line([(x0 + w * .33, y0 + h * .80), (x0 + w * .94, y0 + h * .80)], fill=(150, 170, 205), width=3)
    _grain(im, x0, y0, w, h, 502, 1.8)


def mantra_lotus(im, x0, y0, w, h):
    """Line-drawn lotus on the white wall next to the blue fascia, with two unreadable caption lines."""
    d = _bg(im, x0, y0, w, h, WALL); col = _c('#6f747a'); cx, base = x0 + w / 2, y0 + h * .64
    for ang, L, wd in ((0, .50, .17), (-24, .44, .16), (24, .44, .16), (-50, .36, .15), (50, .36, .15), (-76, .26, .13), (76, .26, .13)):
        _petal(d, cx, base, ang, h * L, w * wd, col, 4)
    d.arc([cx - w * .34, base - h * .10, cx + w * .34, base + h * .08], 10, 170, fill=col, width=4)
    for k, ww in enumerate((.62, .44)):
        y = y0 + h * (.84 + k * .08); d.line([(cx - w * ww / 2, y), (cx + w * ww / 2, y)], fill=_c('#9aa0a6'), width=6)
    _grain(im, x0, y0, w, h, 503, 1.4)


def gorilla_badge(im, x0, y0, w, h):
    """GORILLA TATTOO round badge on the white wall: big lettering, palms, 20 24; a plain shield instead of the gorilla."""
    d = _bg(im, x0, y0, w, h, WALL); navy = _c('#1e2430'); cx, cy, R = x0 + w / 2, y0 + h * .55, w * .40
    for k, (px, s) in enumerate(((-.30, .95), (-.15, 1.0), (0, 1.1), (.15, 1.0), (.30, .95))):
        _palm(d, cx + w * px, cy - R * .80, w * .20 * s, navy, 600 + k)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=navy)
    d.ellipse([cx - R * .93, cy - R * .93, cx + R * .93, cy + R * .93], outline=(240, 240, 236), width=6)
    sh = [(cx - R * .28, cy - R * .30), (cx + R * .28, cy - R * .30), (cx + R * .28, cy + R * .02), (cx, cy + R * .34), (cx - R * .28, cy + R * .02)]
    d.polygon(sh, fill=_c('#2c3546'), outline=(240, 240, 236), width=5)
    _arc_text(im, 'GORILLA', _font(SANS_B, 66), cx, cy, R * .69, '#f4f4f0', 4, '#0c0e12')
    rb = [(cx - R * .80, cy + R * .40), (cx + R * .80, cy + R * .40), (cx + R * .70, cy + R * .53),
          (cx + R * .80, cy + R * .66), (cx - R * .80, cy + R * .66), (cx - R * .70, cy + R * .53)]
    d.polygon(rb, fill=(240, 240, 236), outline=navy, width=4)
    _put(im, _line([('TATTOO', '#1e2430')], _font(SANS_B, 90)), (int(cx - R * .55), int(cy + R * .43), int(R * 1.1), int(R * .20)))
    _put(im, _line([('20', '#f4f4f0')], _font(SANS_B, 60)), (int(cx - R * .62), int(cy + R * .06), int(R * .22), int(R * .15)))
    _put(im, _line([('24', '#f4f4f0')], _font(SANS_B, 60)), (int(cx + R * .40), int(cy + R * .06), int(R * .22), int(R * .15)))
    _grain(im, x0, y0, w, h, 504, 1.6)


def gorilla_info(im, x0, y0, w, h):
    """Black window panel by the Gorilla Tattoo door: walk-ins welcome / OPEN EVERY DAY 10 to 10 (video 5:50)."""
    d = _bg(im, x0, y0, w, h, '#16181c'); wh = '#f2f2ee'; cx, r = x0 + w / 2, w * .22; cy = y0 + h * .14
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=_c(wh), width=4)
    _put(im, _line([('G', wh)], _font(SANS_B, 80)), (int(cx - r * .6), int(cy - r * .6), int(r * 1.2), int(r * 1.2)))
    for txt, yy, hh in (('walk-ins', .31, .08), ('welcome', .41, .08), ('OPEN', .61, .07), ('EVERY DAY', .71, .06), ('10 to 10', .81, .07)):
        _put(im, _line([(txt, wh)], _font(SANS_B, 60)), _box(x0, y0, w, h, .10, yy, .80, hh))
    d.line([(x0 + w * .2, y0 + h * .54), (x0 + w * .8, y0 + h * .54)], fill=_c('#8a8e94'), width=3)
    _grain(im, x0, y0, w, h, 505, 1.5)


def bossa_plank(im, x0, y0, w, h):
    """BOSSA BEACH · SNACK · BAR · RESTAURANT on five warm cedar planks, tall navy letters (video 5:50)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); r = np.random.default_rng(506); ph = h / 5
    tones = ['#b8834f', '#c99460', '#bf8a55', '#c58f5a', '#b98450']
    for i, tone in enumerate(tones):
        ya, yb = y0 + i * ph, y0 + (i + 1) * ph; base = _c(tone)
        d.rectangle([x0, ya, x0 + w - 1, yb - 1], fill=base)
        for _ in range(14):
            yy = ya + r.uniform(.1, .9) * ph; amp, per, ph0 = r.uniform(1, 4), r.uniform(40, 90), r.uniform(0, 6.3)
            d.line([(x0 + t, yy + amp * math.sin(t / per + ph0)) for t in range(0, w, 8)], fill=tuple(int(v * r.uniform(.80, .90)) for v in base), width=1)
        d.line([(x0, yb - 1), (x0 + w - 1, yb - 1)], fill=_c('#5e4026'), width=3)
    for _ in range(3):
        kx, ky, kr = x0 + r.uniform(.1, .9) * w, y0 + r.uniform(.1, .9) * h, r.uniform(4, 8)
        d.ellipse([kx - kr * 1.6, ky - kr, kx + kr * 1.6, ky + kr], outline=_c('#7a5434'), width=2)
    _put(im, _line([('BOSSA BEACH', '#1f2f5c')], _font(SANS_B, 200)), _box(x0, y0, w, h, .06, .10, .88, .56), squeeze=.62)
    _put(im, _line([('SNACK · BAR · RESTAURANT', '#1f2f5c')], _font(SANS_B, 70), track=.12), _box(x0, y0, w, h, .14, .72, .72, .16))
    _grain(im, x0, y0, w, h, 507, 2.0)


def bossa_menu(im, x0, y0, w, h):
    """Menu board on its stand: dark frame, cream paper, MENÚ and grey lines (no dishes, no prices)."""
    d = _bg(im, x0, y0, w, h, '#3a2a1e'); m = int(w * .07)
    d.rectangle([x0 + m, y0 + m, x0 + w - m - 1, y0 + h - m - 1], fill=_c('#f1e8d6'))
    _put(im, _line([('MENÚ', '#3a2a1e')], _font(SERIF_B, 90)), _box(x0, y0, w, h, .20, .06, .60, .09))
    r = np.random.default_rng(508); y = y0 + h * .20
    for k in range(14):
        ww, c, t = (.45, '#5a4c40', 6) if k in (0, 6, 11) else (r.uniform(.45, .72), '#7d756b', 4)
        d.line([(x0 + w * .16, y), (x0 + w * (.16 + ww), y)], fill=_c(c), width=t); y += h * .052
    _grain(im, x0, y0, w, h, 509, 1.5)


def bossa_flag(im, x0, y0, w, h):
    """Feather flag: BOSSA BEACH written upwards under an orange disc."""
    d = _bg(im, x0, y0, w, h, '#f6f4ef'); cx, r = x0 + w / 2, w * .30; cy = y0 + w * .55
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c('#e0782a'))
    _put(im, _line([('BOSSA BEACH', '#1f2f5c')], _font(SANS_B, 120)).rotate(90, expand=True),
         (int(x0 + w * .12), int(y0 + w * 1.0), int(w * .76), int(h - w * 1.15)))
    _grain(im, x0, y0, w, h, 510, 1.4)


def alehop(im, x0, y0, w, h):
    """ALE-HOP white letters on the dark navy shop fascia."""
    _bg(im, x0, y0, w, h, '#1c222c')
    _put(im, _line([('ALE-HOP', '#ffffff')], _font(SANS_B, 160)), _box(x0, y0, w, h, .08, .18, .84, .64))
    _grain(im, x0, y0, w, h, 511, 1.4)


def alehop_blade(im, x0, y0, w, h):
    """Vertical ALE-HOP sign at the corner of the fascia, reading downwards."""
    _bg(im, x0, y0, w, h, '#1c222c')
    _put(im, _line([('ALE-HOP', '#ffffff')], _font(SANS_B, 140)).rotate(-90, expand=True), _box(x0, y0, w, h, .16, .06, .68, .88))
    _grain(im, x0, y0, w, h, 512, 1.4)


def alehop_cow(im, x0, y0, w, h):
    """Flank lettering of the Ale-Hop cow: ALE-HOP in a white rounded frame on the black patch (video 4:55)."""
    d = _bg(im, x0, y0, w, h, '#141414'); m = h * .14
    d.rounded_rectangle([x0 + m, y0 + m, x0 + w - m, y0 + h - m], radius=h * .14, outline=(245, 245, 242), width=6)
    _put(im, _line([('ALE-HOP', '#f5f5f2')], _font(SANS_B, 120)), _box(x0, y0, w, h, .16, .28, .68, .44))


def supermarket(im, x0, y0, w, h):
    """SUPERMARKET in red with a white outline on the bright yellow band (video 5:05 and 60:36)."""
    d = _bg(im, x0, y0, w, h, '#f4c51c')
    d.rectangle([x0, int(y0 + h * .90), x0 + w - 1, y0 + h - 1], fill=_c('#e0b014'))
    _put(im, _line([('SUPERMARKET', '#d42a2a')], _font(SANS_BO, 170), stroke=4, stroke_fill='#ffffff'), _box(x0, y0, w, h, .05, .12, .90, .70))
    _grain(im, x0, y0, w, h, 513, 1.6)


def hiperdino(im, x0, y0, w, h):
    """HiperDino Express name on the yellow band (only the name, no mascot)."""
    _bg(im, x0, y0, w, h, '#f4c51c')
    _put(im, _line([('HiperDino', '#1e8a3c'), (' Express', '#1e8a3c')], _font(SANS_BO, 120)), _box(x0, y0, w, h, .06, .16, .88, .68))
    _grain(im, x0, y0, w, h, 514, 1.4)


def fresh_cut(im, x0, y0, w, h):
    """Window graphic: FRESH CUT and five round fruits on a yellow diagonal band."""
    d = _bg(im, x0, y0, w, h, '#ffffff')
    d.polygon([(x0 + w * .42, y0 + h), (x0 + w * .62, y0), (x0 + w, y0), (x0 + w, y0 + h)], fill=_c('#f4c51c'))
    for col, fx, fy in (('#f08a24', .70, .30), ('#d8302c', .86, .26), ('#5aa83a', .78, .58), ('#f2d03b', .93, .62), ('#7a3a8c', .66, .78)):
        cx, cy, rr = x0 + w * fx, y0 + h * fy, h * .13
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=_c(col))
        d.ellipse([cx - rr * .45, cy - rr * .6, cx - rr * .05, cy - rr * .2], fill=(255, 255, 255))
    _put(im, _line([('FRESH', '#d42a2a')], _font(SANS_B, 140)), _box(x0, y0, w, h, .05, .14, .45, .36), align='l')
    _put(im, _line([('CUT', '#151515')], _font(SANS_B, 140)), _box(x0, y0, w, h, .05, .54, .32, .32), align='l')
    _grain(im, x0, y0, w, h, 515, 1.4)


def snacks_corner(im, x0, y0, w, h):
    """Window graphic: Snacks Corner / FOOD & DRINK with yellow diagonal strokes."""
    d = _bg(im, x0, y0, w, h, '#e9e9e6')
    for k in range(4):
        o = k * w * .06; d.line([(x0 + w * .74 + o, y0 + h), (x0 + w * .98 + o, y0 + h * .05)], fill=_c('#f4c51c'), width=int(w * .025))
    _put(im, _line([('Snacks Corner', '#151515')], _font(SANS_B, 120)), _box(x0, y0, w, h, .05, .20, .70, .38), align='l')
    _put(im, _line([('FOOD & DRINK', '#4a4a4a')], _font(SANS_B, 60), track=.18), _box(x0, y0, w, h, .06, .64, .46, .14), align='l')
    _grain(im, x0, y0, w, h, 516, 1.4)


def ofertas_stand(im, x0, y0, w, h):
    """Poster of the rolling stand by the supermarket: OFERTAS / OFFERS and six coloured product blocks (no prices)."""
    d = _bg(im, x0, y0, w, h, '#ffffff')
    d.rectangle([x0, y0, x0 + w - 1, int(y0 + h * .20)], fill=_c('#f4c51c'))
    _put(im, _line([('OFERTAS', '#d42a2a')], _font(SANS_B, 100)), _box(x0, y0, w, h, .08, .015, .84, .11))
    _put(im, _line([('OFFERS', '#d42a2a')], _font(SANS_B, 60)), _box(x0, y0, w, h, .25, .125, .50, .06))
    for k, c in enumerate(('#e04a3a', '#3a8ad0', '#5aa83a', '#f08a24', '#8a4ab0', '#e0c030')):
        bx, by = x0 + w * (.08 + (k % 2) * .44), y0 + h * (.25 + (k // 2) * .245)
        d.rectangle([bx, by, bx + w * .40, by + h * .21], fill=_c(c), outline=(255, 255, 255), width=5)
        d.rectangle([bx + w * .06, by + h * .14, bx + w * .34, by + h * .18], fill=(255, 255, 255))
    _grain(im, x0, y0, w, h, 517, 1.4)


def hoplaco_board(im, x0, y0, w, h):
    """Chalkboard: HOPLACO / FULL / ENGLISH / BREAKFAST (video 5:05)."""
    from PIL import Image
    d = _bg(im, x0, y0, w, h, '#24282a'); r = np.random.default_rng(518)
    for _ in range(9):
        yy = y0 + r.uniform(.05, .95) * h
        d.line([(x0 + r.uniform(0, .3) * w, yy), (x0 + r.uniform(.6, 1) * w, yy + r.uniform(-8, 8))], fill=(52, 57, 60), width=int(r.uniform(6, 16)))
    for txt, yy, hh, ww in (('HOPLACO', .08, .14, .78), ('FULL', .32, .14, .50), ('ENGLISH', .52, .14, .80), ('BREAKFAST', .72, .14, .86)):
        a = np.asarray(_line([(txt, '#efefe8')], _font(SANS_B, 110)), np.float32).copy()
        a[..., 3] *= .72 + .28 * r.random(a.shape[:2])
        _put(im, Image.fromarray(a.astype(np.uint8)), _box(x0, y0, w, h, (1 - ww) / 2, yy, ww, hh))
    _grain(im, x0, y0, w, h, 519, 2.0)


def anno2011(im, x0, y0, w, h):
    """anno 2011 beach: white, red 2011, white, bold and narrow on the black fascia (video 6:05)."""
    _bg(im, x0, y0, w, h, '#151515')
    _put(im, _line([('anno ', '#f4f4f0'), ('2011', '#d0302c'), (' beach', '#f4f4f0')], _font(SANS_B, 150)), _box(x0, y0, w, h, .04, .14, .92, .72), squeeze=.78)
    _grain(im, x0, y0, w, h, 520, 1.3)


# ---------------------------------------------------------------------------- layout (pixels, y down) — A SOLA AGGIUNTA

# ---------------------------------------------------------------- lungomare (P8): CANTANTE café and LA MARINA (video 11:56-12:36)
def cantante(im, x0, y0, w, h):
    """CANTANTE café: black board with a red and a pink frame, red condensed letters, small café; a plain four-petal
    flower stands in for the drawn emblem (video 11:56, 12:08: on the pole and on the facade)."""
    d = _bg(im, x0, y0, w, h, '#151517'); m = int(h * .07)
    d.rectangle([x0 + m, y0 + m, x0 + w - m - 1, y0 + h - m - 1], outline=_c('#c8243e'), width=max(4, int(h * .045)))
    m2 = int(h * .17); d.rectangle([x0 + m2, y0 + m2, x0 + w - m2 - 1, y0 + h - m2 - 1], outline=_c('#e07a8c'), width=max(2, int(h * .018)))
    cx, cy, r = x0 + w * .135, y0 + h * .50, h * .13
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; px, py = cx + math.cos(a) * r * .95, cy + math.sin(a) * r * .95
        d.ellipse([px - r * .62, py - r * .62, px + r * .62, py + r * .62], outline=_c('#d8c7a8'), width=max(2, int(h * .02)))
    d.ellipse([cx - r * .28, cy - r * .28, cx + r * .28, cy + r * .28], fill=_c('#d8c7a8'))
    _put(im, _line([('CANTANTE', '#e8364f')], _font(SANS_B, 170)), _box(x0, y0, w, h, .22, .28, .58, .46), squeeze=.80)
    _put(im, _line([('café', '#f0e6ea')], _font(SERIF_BI, 90)), _box(x0, y0, w, h, .80, .22, .14, .22))
    _grain(im, x0, y0, w, h, 531, 1.4)


def la_marina(im, x0, y0, w, h):
    """LA MARINA / Restaurant / Grill / Cafe: teal raised letters on a light grey box sign (video 12:24)."""
    from PIL import Image
    _bg(im, x0, y0, w, h, '#e8ebea', '#d3d8d8')
    t = _line([('LA MARINA', '#2aa9a6')], _font(SANS_B, 200), track=.06); sh = _line([('LA MARINA', '#1b6567')], _font(SANS_B, 200), track=.06)
    box = _box(x0, y0, w, h, .07, .08, .86, .52); _put(im, sh, (box[0] + 5, box[1] + 6, box[2], box[3])); _put(im, t, box)
    _put(im, _line([('Restaurant  /  Grill  /  Cafe', '#3b4044')], _font(SANS_BO, 90)), _box(x0, y0, w, h, .14, .68, .72, .20))
    _grain(im, x0, y0, w, h, 532, 1.2)


def tropical(im, x0, y0, w, h):
    """Tropical, the canarian beer printed on the white awnings and umbrellas: green italic name after a green disc
    with a white palm (a plain shape for the drawn emblem)."""
    from PIL import ImageDraw
    d = _bg(im, x0, y0, w, h, '#f6f6f2'); r = h * .40; cx, cy = x0 + h * .62, y0 + h * .5
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c('#2f8f3e')); _palm(d, cx, cy + r * .55, r * .9, '#f6f6f2', 533)
    _put(im, _line([('Tropical', '#2f8f3e')], _font(SANS_BO, 120)), _box(x0, y0, w, h, .24, .10, .70, .80), align='l')


def helados(im, x0, y0, w, h):
    """Ice-cream board by the café: HELADOS on a blue board, six plain cones and bars (no brands, video 11:56)."""
    d = _bg(im, x0, y0, w, h, '#1f3f8e', '#2a56b4')
    _put(im, _line([('HELADOS', '#ffffff')], _font(SANS_B, 110)), _box(x0, y0, w, h, .08, .03, .84, .10))
    _put(im, _line([('ICE CREAM', '#ffd94a')], _font(SANS_B, 60)), _box(x0, y0, w, h, .20, .14, .60, .05))
    cols = ('#f2c14e', '#e8708a', '#8a5a3c', '#f4efe2', '#7cc4e8', '#c03a48')
    for k, c in enumerate(cols):
        bx, by = x0 + w * (.10 + (k % 2) * .45), y0 + h * (.24 + (k // 2) * .25); cw_, ch_ = w * .35, h * .21
        d.rounded_rectangle([bx, by, bx + cw_, by + ch_], radius=int(w * .04), fill=_c('#eaf2fb'))
        if k % 2 == 0:
            d.polygon([(bx + cw_ * .30, by + ch_ * .42), (bx + cw_ * .70, by + ch_ * .42), (bx + cw_ * .50, by + ch_ * .94)], fill=_c('#d6a55e'))
            d.ellipse([bx + cw_ * .26, by + ch_ * .08, bx + cw_ * .74, by + ch_ * .52], fill=_c(c))
        else:
            d.rounded_rectangle([bx + cw_ * .32, by + ch_ * .08, bx + cw_ * .68, by + ch_ * .72], radius=int(cw_ * .14), fill=_c(c))
            d.rectangle([bx + cw_ * .46, by + ch_ * .72, bx + cw_ * .54, by + ch_ * .94], fill=_c('#d9c3a0'))
    _grain(im, x0, y0, w, h, 534, 1.4)


def menu_cantante(im, x0, y0, w, h):
    """A-frame of the café: MENÚ over a pizza and a salad drawn as plain shapes (the real boards carry photos, video 12:08)."""
    d = _bg(im, x0, y0, w, h, '#151517'); m = int(w * .05)
    d.rectangle([x0 + m, y0 + m, x0 + w - m - 1, y0 + h - m - 1], outline=_c('#c8243e'), width=max(3, int(w * .025)))
    _put(im, _line([('MENÚ', '#f0e6ea')], _font(SANS_B, 100)), _box(x0, y0, w, h, .18, .05, .64, .10))
    cx, cy, r = x0 + w * .5, y0 + h * .36, w * .30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_c('#e3a24a')); d.ellipse([cx - r * .84, cy - r * .84, cx + r * .84, cy + r * .84], fill=_c('#d2452c'))
    rr = np.random.default_rng(535)
    for _ in range(9):
        a, q = rr.uniform(0, 2 * math.pi), rr.uniform(.1, .65) * r; px, py = cx + math.cos(a) * q, cy + math.sin(a) * q
        d.ellipse([px - r * .10, py - r * .10, px + r * .10, py + r * .10], fill=_c('#f3e7c8'))
    cy2 = y0 + h * .74; d.chord([cx - r, cy2 - r * .55, cx + r, cy2 + r * .75], 0, 180, fill=_c('#f2f2ee'))
    for _ in range(14):
        px, py = cx + rr.uniform(-.75, .75) * r, cy2 + rr.uniform(-.25, .12) * r
        d.ellipse([px - r * .16, py - r * .10, px + r * .16, py + r * .10], fill=_c(['#4c9a3a', '#78b84a', '#c83a2e'][int(rr.integers(3))]))
    _grain(im, x0, y0, w, h, 536, 1.4)


def marina_carta(im, x0, y0, w, h):
    """Menu on the lectern of LA MARINA: pale paper, the name in teal and grey lines (no dishes, no prices)."""
    d = _bg(im, x0, y0, w, h, '#2a2c2e'); m = int(h * .06)
    d.rectangle([x0 + m, y0 + m, x0 + w - m - 1, y0 + h - m - 1], fill=_c('#eef3ef'))
    _put(im, _line([('LA MARINA', '#2aa9a6')], _font(SANS_B, 80), track=.06), _box(x0, y0, w, h, .25, .10, .50, .12))
    r = np.random.default_rng(537)
    for col_ in (.12, .54):
        y = y0 + h * .32
        for k in range(8):
            ww, c, t = (.22, '#4a5052', 4) if k in (0, 5) else (r.uniform(.22, .34), '#8a9092', 3)
            d.line([(x0 + w * col_, y), (x0 + w * (col_ + ww), y)], fill=_c(c), width=t); y += h * .075
    _grain(im, x0, y0, w, h, 538, 1.2)


SIGNS = {
    'mantra':        (mantra,        (0,    0,    1024, 384)),
    'gorilla_info':  (gorilla_info,  (1032, 0,    192,  384)),
    'bossa_menu':    (bossa_menu,    (1232, 0,    192,  384)),
    'ofertas_stand': (ofertas_stand, (1432, 0,    256,  384)),
    'hoplaco_board': (hoplaco_board, (1696, 0,    256,  384)),
    'gorilla_badge': (gorilla_badge, (0,    392,  512,  512)),
    'bossa_flag':    (bossa_flag,    (520,  392,  128,  512)),
    'alehop_blade':  (alehop_blade,  (656,  392,  160,  512)),
    'makhoul':       (makhoul,       (824,  392,  1024, 256)),
    'bossa_plank':   (bossa_plank,   (824,  656,  768,  240)),
    'mantra_lotus':  (mantra_lotus,  (1856, 392,  192,  240)),
    'supermarket':   (supermarket,   (0,    912,  1024, 192)),
    'alehop':        (alehop,        (1032, 912,  768,  192)),
    'fresh_cut':     (fresh_cut,     (0,    1112, 512,  256)),
    'snacks_corner': (snacks_corner, (520,  1112, 512,  256)),
    'anno2011':      (anno2011,      (1040, 1112, 1008, 160)),
    'hiperdino':     (hiperdino,     (0,    1376, 512,  128)),
    'alehop_cow':    (alehop_cow,    (520,  1376, 256,  128)),
    # lungomare (P8), 10/12/2026
    'cantante':      (cantante,      (0,    1512, 768,  224)),
    'la_marina':     (la_marina,     (776,  1512, 1024, 288)),
    'tropical':      (tropical,      (0,    1744, 512,  64)),
    'helados':       (helados,       (520,  1744, 160,  240)),
    'menu_cantante': (menu_cantante, (0,    1816, 160,  232)),
    'marina_carta':  (marina_carta,  (168,  1816, 288,  192)),
}


def rects():
    """{name: [u0, v0, u1, v1]} with v up (OpenGL), straight from the layout: never stale, no Pillow needed (Blender)."""
    return {n: [x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H] for n, (_, (x, y, w, h)) in SIGNS.items()}


def build():
    """Paint every sign on its own tile (nothing can spill onto a neighbour), write the atlas and the rects."""
    from PIL import Image, ImageFilter
    im = Image.new('RGB', (W, H), (128, 128, 128))
    for name, (fn, (x, y, w, h)) in SIGNS.items():
        tile = Image.new('RGB', (w, h), (128, 128, 128)); fn(tile, 0, 0, w, h); im.paste(tile.filter(ImageFilter.SMOOTH), (x, y))
    os.makedirs(WEB, exist_ok=True); os.makedirs(PUB, exist_ok=True); os.makedirs(os.path.dirname(META), exist_ok=True)
    im.save(os.path.join(WEB, 'signs_carmen_c.png')); im.save(os.path.join(PUB, 'signs_carmen_c.png'))
    r = rects(); json.dump(r, open(META, 'w'), indent=1); return r


if __name__ == '__main__': print(build())
