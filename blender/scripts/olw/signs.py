# -*- coding: utf-8 -*-
"""Shop & road signs of Corralejo: the real names (Daniele's decision, PROMPT_CORRALEJO.md 2.1), painted locally with Pillow into one
atlas (assets/textures/web/signs_c.png -> public/textures/signs_c.ktx2) and drawn by the SIGN material (uv = atlas coordinates).
Fonts: only free ones (DejaVu, Bitstream Vera licence; see ASSET_MANIFEST.md). No photographs, no logos copied: where the real
sign has a logo we cannot read, a clean geometric motif stands in for it.
Usage (no Blender needed): python -c "from olw import signs; signs.build()"  ->  writes the atlas and signs.json (rects)."""
import os, json
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
WEB = os.path.join(ROOT, 'assets', 'textures', 'web'); PUB = os.path.join(ROOT, 'public', 'textures'); META = os.path.join(ROOT, 'blender', 'scenes', 'cache', 'signs.json')
W, H = 1024, 1024

def _font(name, size):
    from PIL import ImageFont
    import matplotlib
    d = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf'); return ImageFont.truetype(os.path.join(d, name), size)

def _fit(draw, text, font_name, box_w, box_h, start=200):
    s = start
    while s > 8:
        f = _font(font_name, s); l, t, r, b = draw.textbbox((0, 0), text, font=f)
        if r - l <= box_w and b - t <= box_h: return f, (l, t, r, b)
        s -= 2
    return _font(font_name, 8), draw.textbbox((0, 0), text, font=_font(font_name, 8))

def _grain(im, x0, y0, w, h, seed, amp=2.2):
    from PIL import Image
    r = np.random.default_rng(seed)
    arr = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32)
    arr = np.clip(arr + r.normal(0, amp, (h, w, 1)).astype(np.float32), 0, 255).astype(np.uint8)
    im.paste(Image.fromarray(arr), (x0, y0))

def fogalera(im, x0, y0, w, h):
    """Av. Maritima, ref. 04: weathered ivory board in charcoal frame, crimson grill emblem panel above, FOGALERA below."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(w * .032)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(32, 33, 38))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(242, 238, 229))
    in_ = int(w * .054)
    d.rectangle([x0 + in_, y0 + in_, x0 + w - 1 - in_, y0 + h - 1 - in_], outline=(196, 190, 179), width=2)
    px0, py0, px1, py1 = x0 + int(w * .16), y0 + int(h * .12), x0 + int(w * .84), y0 + int(h * .46)
    d.rounded_rectangle([px0 - 4, py0 - 4, px1 + 4, py1 + 4], radius=10, fill=(132, 26, 32))
    d.rounded_rectangle([px0, py0, px1, py1], radius=8, fill=(176, 36, 42))
    d.rounded_rectangle([px0 + 7, py0 + 7, px1 - 7, py1 - 7], radius=5, outline=(228, 178, 134), width=2)
    cx, cy = (px0 + px1) // 2, (py0 + py1) // 2
    sc = w / 1024.0
    for k, dx in enumerate((-110, -55, 0, 55, 110)):
        hh = int((56, 74, 88, 74, 56)[k] * sc); dxs = int(dx * sc); b44 = int(44 * sc); b12 = max(3, int(12 * sc)); b4 = max(2, int(4 * sc))
        d.polygon([(cx + dxs - b12, cy + b44), (cx + dxs + b12, cy + b44), (cx + dxs + b4, cy + b44 - hh), (cx + dxs - b4, cy + b44 - hh)], fill=(245, 226, 198))
    d.rectangle([px0 + int(46 * sc), cy + int(48 * sc), px1 - int(46 * sc), cy + int(56 * sc)], fill=(245, 226, 198))
    f, (l, t, r_, b) = _fit(d, 'FOGALERA', 'DejaVuSerif-BoldItalic.ttf', int(w * .80), int(h * .27), 160)
    tx = x0 + (w - (r_ - l)) // 2 - l; ty = y0 + int(h * .55) - t
    d.text((tx + 2, ty + 2), 'FOGALERA', font=f, fill=(195, 190, 182))
    d.text((tx, ty), 'FOGALERA', font=f, fill=(24, 24, 30))
    d.rectangle([x0 + int(w * .22), y0 + int(h * .855), x0 + int(w * .78), y0 + int(h * .874)], fill=(30, 82, 166))
    _grain(im, x0, y0, w, h, 42)
    return im

def pescador(im, x0, y0, w, h):
    """Av. Maritima west restaurant (ref. 04): coastal marine-cobalt enamel board with cream serif lettering EL PESCADOR."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(w * .035)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(240, 236, 226))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(27, 74, 146))
    in_ = int(w * .060)
    d.rectangle([x0 + in_, y0 + in_, x0 + w - 1 - in_, y0 + h - 1 - in_], outline=(230, 224, 210), width=3)
    # subtle wave rule
    wy = y0 + int(h * .66)
    d.rectangle([x0 + int(w * .16), wy, x0 + int(w * .84), wy + 4], fill=(230, 200, 132))
    f1, (l, t, r_, b) = _fit(d, 'EL PESCADOR', 'DejaVuSerif-Bold.ttf', int(w * .78), int(h * .34), 120)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + int(h * .20) - t), 'EL PESCADOR', font=f1, fill=(248, 245, 238))
    f2, (l2, t2, r2, b2) = _fit(d, 'PESCADO FRESCO · MARISCOS', 'DejaVuSans-Bold.ttf', int(w * .74), int(h * .15), 60)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .73) - t2), 'PESCADO FRESCO · MARISCOS', font=f2, fill=(232, 226, 212))
    _grain(im, x0, y0, w, h, 43)
    return im

def la_lonja(im, x0, y0, w, h):
    """Av. Maritima cove pergola seafood grill: warm weathered timber-white fascia board with navy & terracotta nautical trim."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(w * .030)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(32, 54, 92))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(244, 240, 230))
    d.rectangle([x0 + fr + 6, y0 + fr + 6, x0 + w - 1 - fr - 6, y0 + h - 1 - fr - 6], outline=(32, 82, 162), width=3)
    f1, (l, t, r_, b) = _fit(d, 'LA LONJA', 'DejaVuSerif-Bold.ttf', int(w * .76), int(h * .42), 140)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + int(h * .14) - t), 'LA LONJA', font=f1, fill=(26, 62, 128))
    f2, (l2, t2, r2, b2) = _fit(d, 'TERRAZA · MARÍTIMA', 'DejaVuSans-Bold.ttf', int(w * .70), int(h * .18), 64)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .68) - t2), 'TERRAZA · MARÍTIMA', font=f2, fill=(170, 56, 46))
    _grain(im, x0, y0, w, h, 44)
    return im

def mirador(im, x0, y0, w, h):
    """East Av. Maritima cafe overlooking Isla de Lobos: crisp deep-navy fascia with warm cream letters."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(w * .032)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(238, 234, 224))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(24, 52, 98))
    f1, (l, t, r_, b) = _fit(d, 'MIRADOR LOBOS', 'DejaVuSerif-BoldItalic.ttf', int(w * .80), int(h * .36), 120)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + int(h * .18) - t), 'MIRADOR LOBOS', font=f1, fill=(246, 242, 232))
    f2, (l2, t2, r2, b2) = _fit(d, 'CAFÉ · TAPAS · VINO', 'DejaVuSans.ttf', int(w * .68), int(h * .18), 60)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .66) - t2), 'CAFÉ · TAPAS · VINO', font=f2, fill=(214, 198, 162))
    _grain(im, x0, y0, w, h, 45)
    return im

def fv104_road(im, x0, y0, w, h):
    """Road stencil FV-104 painted directly on weathered dark volcanic asphalt (ref. 05)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(42, 43, 46))
    f, (l, t, r_, b) = _fit(d, 'FV-104', 'DejaVuSans-Bold.ttf', int(w * .86), int(h * .66), 220)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + (h - (b - t)) // 2 - t), 'FV-104', font=f, fill=(232, 229, 222))
    # subtle asphalt grain wearing through the paint
    _grain(im, x0, y0, w, h, 46, amp=9.5)
    return im

def parque_dune(im, x0, y0, w, h):
    """Weathered timber Natural Park trail sign along the Corralejo Dunes (warm cedar & carved cream lettering)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(w * .035)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(82, 58, 38))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(116, 86, 58))
    d.rectangle([x0 + fr + 8, y0 + fr + 8, x0 + w - 1 - fr - 8, y0 + h - 1 - fr - 8], outline=(228, 214, 184), width=3)
    f1, (l, t, r_, b) = _fit(d, 'PARQUE NATURAL', 'DejaVuSans-Bold.ttf', int(w * .80), int(h * .22), 80)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + int(h * .16) - t), 'PARQUE NATURAL', font=f1, fill=(242, 232, 210))
    f2, (l2, t2, r2, b2) = _fit(d, 'DUNAS DE CORRALEJO', 'DejaVuSerif-Bold.ttf', int(w * .84), int(h * .28), 96)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .46) - t2), 'DUNAS DE CORRALEJO', font=f2, fill=(248, 242, 228))
    f3, (l3, t3, r3, b3) = _fit(d, 'FUERTEVENTURA', 'DejaVuSans.ttf', int(w * .55), int(h * .14), 48)
    d.text((x0 + (w - (r3 - l3)) // 2 - l3, y0 + int(h * .78) - t3), 'FUERTEVENTURA', font=f3, fill=(220, 206, 178))
    _grain(im, x0, y0, w, h, 47, amp=4.5)
    return im

# Atlas layout (1024 x 1024): cleanly packed with 8 px gutters so mipmaps never bleed
SIGNS = {
    'fogalera':    (fogalera,    (0,   0,   508, 332)),
    'pescador':    (pescador,    (516, 0,   508, 332)),
    'la_lonja':    (la_lonja,    (0,   340, 508, 332)),
    'mirador':     (mirador,     (516, 340, 508, 332)),
    'fv104_road':  (fv104_road,  (0,   680, 508, 340)),
    'parque_dune': (parque_dune, (516, 680, 508, 340)),
}

def build():
    from PIL import Image, ImageFilter
    im = Image.new('RGB', (W, H), (128, 128, 128)); rects = {}
    for name, (fn, (x, y, w, h)) in SIGNS.items():
        fn(im, x, y, w, h); rects[name] = [x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H]          # u0, v0, u1, v1 with v up (OpenGL)
    im = im.filter(ImageFilter.SMOOTH)
    os.makedirs(WEB, exist_ok=True); os.makedirs(os.path.dirname(META), exist_ok=True)
    im.save(os.path.join(WEB, 'signs_c.png')); im.save(os.path.join(PUB, 'signs_c.png')); json.dump(rects, open(META, 'w'), indent=1); return rects

def rects():
    if not os.path.exists(META): return build()
    return json.load(open(META))

if __name__ == '__main__': print(build())
