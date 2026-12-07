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
W, H = 2048, 1024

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

def _draw_ham_icon(d, cx, cy, sc=1.0, fill=(48, 34, 24)):
    """Clean geometric Iberian jamon silhouette on a wooden jamonero stand (original Pillow drawing, refs 08/09)."""
    # jamonero base + diagonal arm
    d.rectangle([cx - int(58 * sc), cy + int(38 * sc), cx + int(62 * sc), cy + int(48 * sc)], fill=fill)
    d.polygon([(cx + int(30 * sc), cy + int(38 * sc)), (cx + int(42 * sc), cy + int(38 * sc)), (cx + int(48 * sc), cy - int(22 * sc)), (cx + int(38 * sc), cy - int(22 * sc))], fill=fill)
    # ham leg silhouette (bulbous left body tapering right to hoof)
    pts = [
        (cx - int(52 * sc), cy + int(8 * sc)),
        (cx - int(48 * sc), cy - int(18 * sc)),
        (cx - int(24 * sc), cy - int(34 * sc)),
        (cx + int(6 * sc),  cy - int(28 * sc)),
        (cx + int(38 * sc), cy - int(12 * sc)),
        (cx + int(56 * sc), cy - int(24 * sc)),
        (cx + int(62 * sc), cy - int(16 * sc)),
        (cx + int(42 * sc), cy + int(2 * sc)),
        (cx + int(10 * sc), cy + int(18 * sc)),
        (cx - int(24 * sc), cy + int(24 * sc)),
    ]
    d.polygon(pts, fill=fill)

def _cream_awning_bg(d, x0, y0, w, h):
    """Warm cream canvas fascia matching Tapas Oscar awnings (refs 08, 09)."""
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(235, 217, 186))
    # subtle top/bottom hem shadow line
    d.rectangle([x0, y0, x0 + w - 1, y0 + 5], fill=(204, 182, 148))
    d.rectangle([x0, y0 + h - 6, x0 + w - 1, y0 + h - 1], fill=(198, 174, 138))

def tapas_cocina(im, x0, y0, w, h):
    """Tapas Oscar left cream awning fascia: COCINA (refs 08, 09)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); _cream_awning_bg(d, x0, y0, w, h)
    f, (l, t, r_, b) = _fit(d, 'COCINA', 'DejaVuSans-Bold.ttf', int(w * .72), int(h * .58), 160)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + (h - (b - t)) // 2 - t), 'COCINA', font=f, fill=(52, 37, 26))
    _grain(im, x0, y0, w, h, 48, amp=3.5)
    return im

def tapas_ham(im, x0, y0, w, h):
    """Tapas Oscar center cream awning fascia: jamon silhouette + TAPAS (refs 08, 09)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); _cream_awning_bg(d, x0, y0, w, h)
    sc = min(w / 500.0, h / 170.0) * 1.05
    _draw_ham_icon(d, x0 + int(w * .24), y0 + int(h * .50), sc=sc, fill=(48, 34, 24))
    f, (l, t, r_, b) = _fit(d, 'TAPAS', 'DejaVuSans-Bold.ttf', int(w * .52), int(h * .58), 160)
    d.text((x0 + int(w * .42) - l, y0 + (h - (b - t)) // 2 - t), 'TAPAS', font=f, fill=(52, 37, 26))
    _grain(im, x0, y0, w, h, 49, amp=3.5)
    return im

def tapas_oscar_awning(im, x0, y0, w, h):
    """Tapas Oscar right cream awning fascia: OSCAR (refs 08, 09)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); _cream_awning_bg(d, x0, y0, w, h)
    f, (l, t, r_, b) = _fit(d, 'OSCAR', 'DejaVuSans-Bold.ttf', int(w * .72), int(h * .58), 160)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + (h - (b - t)) // 2 - t), 'OSCAR', font=f, fill=(52, 37, 26))
    _grain(im, x0, y0, w, h, 50, amp=3.5)
    return im

def tapas_restaurante(im, x0, y0, w, h):
    """Tapas Oscar east extension cream awning fascia: RESTAURANTE (ref 08)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); _cream_awning_bg(d, x0, y0, w, h)
    f, (l, t, r_, b) = _fit(d, 'RESTAURANTE', 'DejaVuSans-Bold.ttf', int(w * .82), int(h * .46), 120)
    d.text((x0 + (w - (r_ - l)) // 2 - l, y0 + (h - (b - t)) // 2 - t), 'RESTAURANTE', font=f, fill=(56, 40, 28))
    _grain(im, x0, y0, w, h, 51, amp=3.5)
    return im

def tapas_hang(im, x0, y0, w, h):
    """Warm ochre hanging side sign on the adjacent white Canarian balcony house: TAPAS OSCAR + ham icon (ref 08)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(min(w, h) * .045)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(122, 86, 48))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(224, 180, 122))
    d.rectangle([x0 + fr + 6, y0 + fr + 6, x0 + w - 1 - fr - 6, y0 + h - 1 - fr - 6], outline=(82, 54, 30), width=3)
    f1, (l1, t1, r1, b1) = _fit(d, 'TAPAS', 'DejaVuSerif-Bold.ttf', int(w * .78), int(h * .24), 110)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * .14) - t1), 'TAPAS', font=f1, fill=(42, 28, 18))
    f2, (l2, t2, r2, b2) = _fit(d, 'OSCAR', 'DejaVuSerif-Bold.ttf', int(w * .78), int(h * .24), 110)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .40) - t2), 'OSCAR', font=f2, fill=(42, 28, 18))
    _draw_ham_icon(d, x0 + w // 2, y0 + int(h * .76), sc=min(w, h) / 380.0 * .85, fill=(48, 32, 20))
    _grain(im, x0, y0, w, h, 52, amp=4.0)
    return im

def bistrot_13(im, x0, y0, w, h):
    """Neighboring left banner sign on Calle Iglesia: 13 BISTROT & TAPAS BAR (ref 08)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im); fr = int(min(w, h) * .04)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(168, 148, 114))
    d.rectangle([x0 + fr, y0 + fr, x0 + w - 1 - fr, y0 + h - 1 - fr], fill=(228, 211, 178))
    # bold tall "13" in upper 62%
    f1, (l1, t1, r1, b1) = _fit(d, '13', 'DejaVuSans-Bold.ttf', int(w * .76), int(h * .52), 260)
    tx = x0 + (w - (r1 - l1)) // 2 - l1; ty = y0 + int(h * .14) - t1
    d.text((tx, ty), '13', font=f1, fill=(40, 34, 28))
    d.rectangle([x0 + int(w * .14), y0 + int(h * .72), x0 + int(w * .86), y0 + int(h * .735)], fill=(78, 66, 52))
    f2, (l2, t2, r2, b2) = _fit(d, 'BISTROT & TAPAS BAR', 'DejaVuSans-Bold.ttf', int(w * .82), int(h * .12), 48)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .79) - t2), 'BISTROT & TAPAS BAR', font=f2, fill=(48, 40, 32))
    _grain(im, x0, y0, w, h, 53, amp=4.0)
    return im

def clock_face(im, x0, y0, w, h):
    """Crisp circular white-and-black town clock dial for Corralejo's Clock Tower (ref. 01 far left)."""
    import math
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(214, 200, 174))
    cx, cy = x0 + w // 2, y0 + h // 2; r = int(min(w, h) * .45)
    d.ellipse([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], fill=(56, 52, 46))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 243, 235), outline=(42, 40, 38), width=4)
    d.ellipse([cx - int(r * .88), cy - int(r * .88), cx + int(r * .88), cy + int(r * .88)], outline=(72, 70, 66), width=2)
    for k in range(60):
        a = math.radians(k * 6 - 90); r0 = r * (.76 if k % 5 == 0 else .83); r1 = r * .88
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
               fill=(34, 34, 38), width=(4 if k % 5 == 0 else 2))
    # Roman numerals at 12, 3, 6, 9
    f_rn = _font('DejaVuSerif-Bold.ttf', max(14, int(r * .20)))
    for txt, deg in (('XII', -90), ('III', 0), ('VI', 90), ('IX', 180)):
        a = math.radians(deg); l, t, rr, b = d.textbbox((0, 0), txt, font=f_rn)
        px = cx + math.cos(a) * r * .60 - (rr - l) / 2 - l
        py = cy + math.sin(a) * r * .60 - (b - t) / 2 - t
        d.text((px, py), txt, font=f_rn, fill=(28, 28, 32))
    # Clock hands set to 19:10 (golden hour / sunset)
    for deg, frac, wid in ((125, .50, 7), (-30, .70, 5)):
        a = math.radians(deg)
        d.line([(cx - math.cos(a) * r * .10, cy - math.sin(a) * r * .10),
                (cx + math.cos(a) * r * frac, cy + math.sin(a) * r * frac)], fill=(24, 24, 28), width=wid)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(164, 128, 56), outline=(24, 24, 28), width=2)
    _grain(im, x0, y0, w, h, 54, amp=2.5)
    return im

def carmen_dir(im, x0, y0, w, h):
    """Stacked yellow & white Corralejo directional street sign at Av. del Carmen roundabout (ref. 01 right)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(176, 178, 180))
    rows = [
        ((244, 242, 236), (34, 36, 40), 'policia / police', '↑'),
        ((242, 206, 74),  (32, 32, 36), 'centro / center',  '↑'),
        ((242, 206, 74),  (32, 32, 36), 'puerto / port',    '←'),
        ((244, 242, 236), (32, 34, 38), 'LA OLIVA',         '←'),
        ((242, 206, 74),  (32, 32, 36), 'CORRALEJO BEACH',  '↑'),
    ]
    rh = (h - 24) // len(rows)
    for idx, (bg, fg, txt, arr) in enumerate(rows):
        ry0 = y0 + 6 + idx * (rh + 4); ry1 = ry0 + rh - 2
        d.rounded_rectangle([x0 + 8, ry0, x0 + w - 8, ry1], radius=5, fill=bg, outline=(68, 70, 74), width=2)
        f, (l, t, r_, b) = _fit(d, f'{arr} {txt}', 'DejaVuSans-Bold.ttf', int(w * .84), int(rh * .58), 36)
        d.text((x0 + (w - (r_ - l)) // 2 - l, ry0 + (rh - (b - t)) // 2 - t - 1), f'{arr} {txt}', font=f, fill=fg)
    _grain(im, x0, y0, w, h, 55, amp=2.5)
    return im

def _dark_shop_fascia(im, x0, y0, w, h, text, bg=(42, 44, 48), fg=(244, 242, 236), sub=None, accent=None, seed=56):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=bg)
    if accent:
        d.rectangle([x0, y0 + h - 9, x0 + w - 1, y0 + h - 1], fill=accent)
    if sub:
        f1, (l1, t1, r1, b1) = _fit(d, text, 'DejaVuSans-Bold.ttf', int(w * .86), int(h * .44), 84)
        d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * .14) - t1), text, font=f1, fill=fg)
        f2, (l2, t2, r2, b2) = _fit(d, sub, 'DejaVuSans.ttf', int(w * .78), int(h * .22), 36)
        d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .66) - t2), sub, font=f2, fill=(214, 210, 202))
    else:
        f1, (l1, t1, r1, b1) = _fit(d, text, 'DejaVuSans-Bold.ttf', int(w * .88), int(h * .52), 96)
        d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + (h - (b1 - t1)) // 2 - t1), text, font=f1, fill=fg)
    _grain(im, x0, y0, w, h, seed, amp=3.0)
    return im

def carmen_edelweiss(im, x0, y0, w, h):
    """Av. del Carmen west shopping fascia: EDELWEISS (strada.mp4 f_004, f_007)."""
    return _dark_shop_fascia(im, x0, y0, w, h, 'EDELWEISS', bg=(36, 33, 32), fg=(244, 236, 220), sub='PIEL · COMPLEMENTOS', accent=(188, 56, 64), seed=56)

def carmen_makhoul(im, x0, y0, w, h):
    """Beach street right side: MAKHOUL SWIMWEAR (strada.mp4 f_015)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(246, 245, 242))
    f1, (l1, t1, r1, b1) = _fit(d, 'MAKHOUL', 'DejaVuSans-Bold.ttf', int(w * .84), int(h * .48), 54)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * .14) - t1), 'MAKHOUL', font=f1, fill=(32, 36, 44))
    f2, (l2, t2, r2, b2) = _fit(d, 'SWIMWEAR', 'DejaVuSans-Bold.ttf', int(w * .54), int(h * .22), 26)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .66) - t2), 'SWIMWEAR', font=f2, fill=(58, 62, 70))
    _grain(im, x0, y0, w, h, 60, amp=2.2)
    return im

def carmen_gorilla(im, x0, y0, w, h):
    """Beach street right side: GORILLA TATTOO (strada.mp4 f_019, f_020)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(244, 243, 240))
    d.rounded_rectangle([x0 + 14, y0 + 8, x0 + w - 14, y0 + h - 8], radius=12, fill=(34, 38, 44), outline=(18, 20, 24), width=3)
    f1, (l1, t1, r1, b1) = _fit(d, 'GORILLA', 'DejaVuSans-Bold.ttf', int(w * .74), int(h * .42), 48)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * .16) - t1), 'GORILLA', font=f1, fill=(244, 242, 238))
    f2, (l2, t2, r2, b2) = _fit(d, 'TATTOO', 'DejaVuSans-Bold.ttf', int(w * .48), int(h * .24), 26)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .60) - t2), 'TATTOO', font=f2, fill=(214, 212, 206))
    _grain(im, x0, y0, w, h, 61, amp=2.2)
    return im

def carmen_bossa(im, x0, y0, w, h):
    """Beach street right side near ocean: BOSSA BEACH (strada.mp4 f_020)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(212, 186, 152))
    d.rectangle([x0 + 8, y0 + 6, x0 + w - 8, y0 + h - 6], outline=(38, 56, 88), width=3)
    f1, (l1, t1, r1, b1) = _fit(d, 'BOSSA BEACH', 'DejaVuSerif-Bold.ttf', int(w * .80), int(h * .46), 46)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * .16) - t1), 'BOSSA BEACH', font=f1, fill=(32, 48, 78))
    f2, (l2, t2, r2, b2) = _fit(d, 'BAR · TAPAS · TERRACE', 'DejaVuSans.ttf', int(w * .68), int(h * .18), 20)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .68) - t2), 'BAR · TAPAS · TERRACE', font=f2, fill=(58, 66, 82))
    _grain(im, x0, y0, w, h, 62, amp=2.4)
    return im

def carmen_alehop(im, x0, y0, w, h):
    """Av. del Carmen modern arcade fascia: ALE-HOP white logo box on dark charcoal fascia (Daniele Photo 4!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(30, 32, 36))
    bx0, by0, bx1, by1 = x0 + int(w * .22), y0 + int(h * .16), x0 + int(w * .78), y0 + int(h * .84)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill=(246, 245, 240))
    f1, (l1, t1, r1, b1) = _fit(d, 'ALE-HOP', 'DejaVuSans-Bold.ttf', int((bx1 - bx0) * .86), int((by1 - by0) * .68), 72)
    d.text((bx0 + ((bx1 - bx0) - (r1 - l1)) // 2 - l1, by0 + ((by1 - by0) - (b1 - t1)) // 2 - t1), 'ALE-HOP', font=f1, fill=(24, 26, 30))
    _grain(im, x0, y0, w, h, 57, amp=2.5)
    return im

def carmen_supermarket(im, x0, y0, w, h):
    """Corralejo white & yellow SUPERMARKET corner building fascia across from ALE-HOP (Daniele Photos 2, 3, 4!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(238, 194, 28))
    d.rectangle([x0, y0, x0 + w - 1, y0 + 5], fill=(246, 212, 68))
    d.rectangle([x0, y0 + h - 6, x0 + w - 1, y0 + h - 1], fill=(198, 152, 16))
    f1, (l1, t1, r1, b1) = _fit(d, 'SUPERMARKET', 'DejaVuSans-Bold.ttf', int(w * .88), int(h * .58), 78)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + (h - (b1 - t1)) // 2 - t1), 'SUPERMARKET', font=f1, fill=(28, 34, 46))
    _grain(im, x0, y0, w, h, 58, amp=2.8)
    return im

def carmen_sabina(im, x0, y0, w, h):
    """Av. del Carmen modern arcade flagship fascia facing the roundabout: Sabina BEAUTY & FASHION (Daniele photos & video!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(32, 34, 38))
    f1, (l1, t1, r1, b1) = _fit(d, 'Sabina', 'DejaVuSerif.ttf', int(w * .74), int(h * .52), 92)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * .10) - t1), 'Sabina', font=f1, fill=(246, 245, 242))
    d.rectangle([x0 + int(w * .20), y0 + int(h * .68), x0 + int(w * .80), y0 + int(h * .70)], fill=(150, 152, 158))
    f2, (l2, t2, r2, b2) = _fit(d, 'BEAUTY & FASHION', 'DejaVuSans.ttf', int(w * .68), int(h * .18), 32)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * .74) - t2), 'BEAUTY & FASHION', font=f2, fill=(214, 214, 218))
    _grain(im, x0, y0, w, h, 59, amp=2.8)
    return im

# Atlas layout (2048 x 1024): left half = P1/P2/P4 signs, right half = P5 Tapas Oscar & P6 Av. del Carmen
SIGNS = {
    'fogalera':           (fogalera,           (0,    0,   508, 332)),
    'pescador':           (pescador,           (516,  0,   508, 332)),
    'la_lonja':           (la_lonja,           (0,    340, 508, 332)),
    'mirador':            (mirador,            (516,  340, 508, 332)),
    'fv104_road':         (fv104_road,         (0,    680, 508, 340)),
    'parque_dune':        (parque_dune,        (516,  680, 508, 340)),
    'tapas_cocina':       (tapas_cocina,       (1032, 0,   500, 170)),
    'tapas_ham':          (tapas_ham,          (1540, 0,   500, 170)),
    'tapas_oscar_awning': (tapas_oscar_awning, (1032, 178, 500, 170)),
    'tapas_restaurante':  (tapas_restaurante,  (1540, 178, 500, 170)),
    'tapas_hang':         (tapas_hang,         (1032, 356, 360, 420)),
    'bistrot_13':         (bistrot_13,         (1400, 356, 360, 420)),
    'carmen_makhoul':     (carmen_makhoul,     (1768, 356, 276, 88)),
    'carmen_gorilla':     (carmen_gorilla,     (1768, 450, 276, 88)),
    'carmen_bossa':       (carmen_bossa,       (1768, 544, 276, 88)),
    'carmen_dir':         (carmen_dir,         (1768, 640, 276, 380)),
    'carmen_edelweiss':   (carmen_edelweiss,   (1032, 784, 360, 114)),
    'carmen_alehop':      (carmen_alehop,      (1400, 784, 360, 114)),
    'carmen_supermarket': (carmen_supermarket, (1032, 906, 360, 114)),
    'carmen_sabina':      (carmen_sabina,      (1400, 906, 360, 114)),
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
