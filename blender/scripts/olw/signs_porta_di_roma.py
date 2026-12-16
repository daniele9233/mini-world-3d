# -*- coding: utf-8 -*-
"""High-resolution procedural painted atlas (2048x2048) for Galleria Commerciale Porta di Roma (riserva_3).
Painted locally with Pillow into assets/textures/web/signs_porta_di_roma_c.png -> public/textures/signs_porta_di_roma_c.png (.ktx2).
Uses only free DejaVu fonts and clean procedural architectural graphics (ZERO photographs)."""
import os, json, math
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
WEB = os.path.join(ROOT, 'assets', 'textures', 'web')
PUB = os.path.join(ROOT, 'public', 'textures')
META = os.path.join(ROOT, 'blender', 'scenes', 'cache', 'signs_porta_di_roma.json')
W, H = 2048, 2048


def _font(name, size):
    from PIL import ImageFont
    import matplotlib
    d = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
    return ImageFont.truetype(os.path.join(d, name), size)


def _fit(draw, text, font_name, box_w, box_h, start=240):
    s = start
    while s > 8:
        f = _font(font_name, s)
        l, t, r, b = draw.textbbox((0, 0), text, font=f)
        if r - l <= box_w and b - t <= box_h:
            return f, (l, t, r, b)
        s -= 2
    f = _font(font_name, 8)
    return f, draw.textbbox((0, 0), text, font=f)


def _grain(im, x0, y0, w, h, seed, amp=2.0, vignette=0.0):
    from PIL import Image
    r = np.random.default_rng(seed)
    arr = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32)
    arr += r.normal(0, amp, (h, w, 1)).astype(np.float32)
    if vignette > 0:
        yy, xx = np.mgrid[0:h, 0:w]
        nx = (xx / max(w - 1, 1)) * 2 - 1
        ny = (yy / max(h - 1, 1)) * 2 - 1
        v = 1.0 - vignette * np.clip((nx * nx + ny * ny) * 0.55, 0, 1)
        arr *= v[:, :, None]
    im.paste(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), (x0, y0))


def _draw_pdr_monogram(d, cx, cy, sz, color=(248, 250, 252)):
    """Stylized Porta di Roma double-arch/heart-P architectural monogram."""
    lw = max(3, int(sz * 0.085))
    r = sz * 0.44
    # Outer arched-portal contour (tilted rounded heart/arch silhouette)
    pts = []
    for i in range(41):
        u = i / 40.0
        a = math.pi * 0.95 - u * math.pi * 1.15
        px = cx + math.cos(a) * r * 0.95
        py = cy - math.sin(a) * r * 0.85
        pts.append((px, py))
    d.line(pts, fill=color, width=lw, joint='curve')
    # Twin nested portal arches inside
    d.arc([cx - r * 0.82, cy - r * 0.72, cx + r * 0.14, cy + r * 0.52], 180, 360, fill=color, width=lw)
    d.arc([cx - r * 0.14, cy - r * 0.72, cx + r * 0.82, cy + r * 0.52], 180, 360, fill=color, width=lw)
    d.line([(cx - r * 0.82, cy - r * 0.10), (cx - r * 0.82, cy + r * 0.62)], fill=color, width=lw)
    d.line([(cx - r * 0.02, cy - r * 0.10), (cx - r * 0.02, cy + r * 0.62)], fill=color, width=lw)
    d.line([(cx + r * 0.82, cy - r * 0.10), (cx + r * 0.82, cy + r * 0.62)], fill=color, width=lw)
    d.line([(cx - r * 0.82, cy + r * 0.62), (cx + r * 0.82, cy + r * 0.62)], fill=color, width=lw)


def porta_fascia(im, x0, y0, w, h):
    """Permanent sleek charcoal-anthracite fascia above Ingresso Sud (Piano 0): monogram + 'PORTA DI ROMA / GALLERIA COMMERCIALE'."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(24, 30, 36))
    # Subtle architectural panel joint seams
    for px in range(x0 + 180, x0 + w, 240):
        d.line([(px, y0), (px, y0 + h - 1)], fill=(18, 22, 28), width=2)
    # Bottom hairline brushed aluminum trim
    d.rectangle([x0, y0 + h - 8, x0 + w - 1, y0 + h - 1], fill=(168, 174, 180))
    # Monogram on the left of the text block
    _draw_pdr_monogram(d, x0 + int(w * 0.21), y0 + int(h * 0.49), int(h * 0.52), (246, 248, 250))
    f1, (l1, t1, r1, b1) = _fit(d, 'PORTA DI ROMA', 'DejaVuSans-Bold.ttf', int(w * 0.56), int(h * 0.44), 128)
    tx1 = x0 + int(w * 0.28) - l1
    ty1 = y0 + int(h * 0.18) - t1
    d.text((tx1, ty1), 'PORTA DI ROMA', font=f1, fill=(248, 250, 252))
    f2, (l2, t2, r2, b2) = _fit(d, 'GALLERIA COMMERCIALE', 'DejaVuSans.ttf', int(w * 0.50), int(h * 0.20), 48)
    tx2 = x0 + int(w * 0.285) - l2
    ty2 = y0 + int(h * 0.65) - t2
    d.text((tx2, ty2), 'GALLERIA COMMERCIALE', font=f2, fill=(208, 214, 220))
    _grain(im, x0, y0, w, h, 901, amp=1.8)


def porta_nord_transom(im, x0, y0, w, h):
    """Sleek brushed-charcoal header above Ingresso Principale Nord (Piano +1, under the Tower)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(22, 26, 32))
    d.rectangle([x0, y0, x0 + w - 1, y0 + 6], fill=(198, 204, 212))
    d.rectangle([x0, y0 + h - 6, x0 + w - 1, y0 + h - 1], fill=(198, 204, 212))
    _draw_pdr_monogram(d, x0 + int(w * 0.13), y0 + int(h * 0.50), int(h * 0.56), (248, 250, 252))
    f1, (l1, t1, r1, b1) = _fit(d, 'PORTA DI ROMA', 'DejaVuSans-Bold.ttf', int(w * 0.56), int(h * 0.46), 116)
    d.text((x0 + int(w * 0.21) - l1, y0 + int(h * 0.16) - t1), 'PORTA DI ROMA', font=f1, fill=(250, 252, 255))
    f2, (l2, t2, r2, b2) = _fit(d, 'INGRESSO NORD  ·  PIANO 1', 'DejaVuSans-Bold.ttf', int(w * 0.52), int(h * 0.22), 42)
    d.text((x0 + int(w * 0.215) - l2, y0 + int(h * 0.66) - t2), 'INGRESSO NORD  ·  PIANO 1', font=f2, fill=(228, 198, 146))
    _grain(im, x0, y0, w, h, 902, amp=1.8)


def decathlon_sign(im, x0, y0, w, h):
    """Iconic Decathlon cobalt-blue fascia with bold white lettering and subtle mesh texture."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(0, 114, 186))
    # Subtle micro-perforated facade panel seams
    for px in range(x0 + 120, x0 + w, 120):
        d.line([(px, y0), (px, y0 + h - 1)], fill=(0, 96, 162), width=2)
    f1, (l1, t1, r1, b1) = _fit(d, 'DECATHLON', 'DejaVuSans-BoldOblique.ttf', int(w * 0.84), int(h * 0.62), 180)
    tx = x0 + (w - (r1 - l1)) // 2 - l1
    ty = y0 + (h - (b1 - t1)) // 2 - t1
    d.text((tx + 4, ty + 4), 'DECATHLON', font=f1, fill=(0, 74, 132))
    d.text((tx, ty), 'DECATHLON', font=f1, fill=(250, 252, 255))
    _grain(im, x0, y0, w, h, 903, amp=2.2)


def ikea_logo(im, x0, y0, w, h):
    """Iconic royal-blue & golden-yellow IKEA Arredamenti facade sign."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(12, 76, 148))
    # Subtle vertical corrugated ribs
    for px in range(x0, x0 + w, 18):
        d.line([(px, y0), (px, y0 + h - 1)], fill=(18, 86, 162), width=4)
    f1, (l1, t1, r1, b1) = _fit(d, 'IKEA', 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.56), 240)
    tx1 = x0 + (w - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(h * 0.08) - t1
    d.text((tx1 + 4, ty1 + 4), 'IKEA', font=f1, fill=(8, 46, 98))
    d.text((tx1, ty1), 'IKEA', font=f1, fill=(250, 210, 24))
    f2, (l2, t2, r2, b2) = _fit(d, 'Arredamenti', 'DejaVuSans-BoldOblique.ttf', int(w * 0.74), int(h * 0.26), 90)
    tx2 = x0 + (w - (r2 - l2)) // 2 - l2
    ty2 = y0 + int(h * 0.66) - t2
    d.text((tx2 + 3, ty2 + 3), 'Arredamenti', font=f2, fill=(8, 46, 98))
    d.text((tx2, ty2), 'Arredamenti', font=f2, fill=(250, 210, 24))
    _grain(im, x0, y0, w, h, 904, amp=2.2)


def leroy_garden(im, x0, y0, w, h):
    """Leroy Merlin white & emerald-green Garden Center facade fascia."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(244, 246, 244))
    # Top green badge: GARDEN CENTER
    bx0, by0, bx1, by1 = x0 + int(w * 0.14), y0 + int(h * 0.10), x0 + int(w * 0.86), y0 + int(h * 0.54)
    d.rectangle([bx0, by0, bx1, by1], fill=(42, 146, 56))
    f1, (l1, t1, r1, b1) = _fit(d, 'GARDEN CENTER', 'DejaVuSans-Bold.ttf', int((bx1 - bx0) * 0.90), int((by1 - by0) * 0.72), 110)
    d.text((bx0 + ((bx1 - bx0) - (r1 - l1)) // 2 - l1, by0 + ((by1 - by0) - (b1 - t1)) // 2 - t1), 'GARDEN CENTER', font=f1, fill=(252, 254, 252))
    # Lower green ribbon
    ry0, ry1 = y0 + int(h * 0.66), y0 + int(h * 0.90)
    d.rectangle([x0, ry0, x0 + w - 1, ry1], fill=(38, 138, 52))
    f2, (l2, t2, r2, b2) = _fit(d, 'BRICOLAGE · DECORAZIONE · ARREDO BAGNO · GIARDINAGGIO', 'DejaVuSans-Bold.ttf', int(w * 0.94), int((ry1 - ry0) * 0.64), 38)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, ry0 + ((ry1 - ry0) - (b2 - t2)) // 2 - t2), 'BRICOLAGE · DECORAZIONE · ARREDO BAGNO · GIARDINAGGIO', font=f2, fill=(250, 252, 250))
    _grain(im, x0, y0, w, h, 905, amp=1.8)


GABLE_BAND = 0.152   # bottom share of the 'leroy_gable' rect taken by the PORTA DI ROMA band (rest = triangle, apex top centre)


def leroy_gable(im, x0, y0, w, h):
    """Leroy Merlin Porta di Roma entrance gable (Google Earth photos): a triangle with thick white sloped bands carrying
    'LEROY' (up the left band) and 'MERLIN' (down the right band) in black, a green triangle inside, and below it a green
    band with 'PORTA DI ROMA' in white. Mapped on a triangle + band in 3D, so the corners outside the triangle are unused."""
    from PIL import Image, ImageDraw
    G1, G2, WH, BK = (64, 156, 62), (38, 128, 50), (246, 248, 246), (18, 22, 20)
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=G1)
    yb = y0 + int(round(h * (1.0 - GABLE_BAND)))      # triangle base (pixel row)
    cx, Ht, W2 = x0 + w / 2.0, yb - y0, w / 2.0
    L = math.hypot(W2, Ht); sa, ca = Ht / L, W2 / L     # sin / cos of the slope angle
    d.polygon([(cx, y0), (x0, yb), (x0 + w, yb)], fill=WH)
    b = h * 0.165                                       # white band thickness (perpendicular)
    b2 = b * 0.30                                       # thin white line above the green band
    iy_top = y0 + b / ca
    iy_bot = yb - b2
    ihw = (iy_bot - y0) / Ht * W2 - b / sa
    d.polygon([(cx, iy_top), (cx - ihw, iy_bot), (cx + ihw, iy_bot)], fill=G1)
    ang = math.degrees(math.atan2(Ht, W2))
    for word, sgn in (('LEROY', 1), ('MERLIN', -1)):
        f, (l, t, r, bb) = _fit(d, word, 'DejaVuSans-Bold.ttf', int(L * 0.60), int(b * 0.60), 140)
        tw, th = r - l, bb - t
        ti = Image.new('L', (tw + 8, th + 8), 0)
        ImageDraw.Draw(ti).text((4 - l, 4 - t), word, font=f, fill=255)
        ti = ti.rotate(sgn * ang, resample=Image.BICUBIC, expand=True)
        # centre of the band, a bit above the middle of the slope
        mx = cx - sgn * W2 * 0.56
        my = y0 + Ht * 0.56
        mx += sgn * sa * b * 0.5
        my += ca * b * 0.5
        im.paste(Image.new('RGB', ti.size, BK), (int(mx - ti.size[0] / 2), int(my - ti.size[1] / 2)), ti)
    d.rectangle([x0, yb, x0 + w - 1, y0 + h - 1], fill=G2)
    f3, (l3, t3, r3, b3) = _fit(d, 'PORTA DI ROMA', 'DejaVuSans-Bold.ttf', int(w * 0.62), int((y0 + h - yb) * 0.62), 60)
    d.text((x0 + (w - (r3 - l3)) // 2 - l3, yb + (y0 + h - yb - (b3 - t3)) // 2 - t3), 'PORTA DI ROMA', font=f3, fill=WH)
    _grain(im, x0, y0, w, h, 906, amp=1.6)


def leroy_entrata(im, x0, y0, w, h):
    """Green escalator ramp side fascia: '› Entrata'."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(38, 148, 54))
    d.rectangle([x0, y0, x0 + w - 1, y0 + 12], fill=(22, 112, 38))
    d.rectangle([x0, y0 + h - 12, x0 + w - 1, y0 + h - 1], fill=(22, 112, 38))
    f1, (l1, t1, r1, b1) = _fit(d, '›  Entrata', 'DejaVuSans-Bold.ttf', int(w * 0.68), int(h * 0.56), 116)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + (h - (b1 - t1)) // 2 - t1), '›  Entrata', font=f1, fill=(252, 254, 252))
    _grain(im, x0, y0, w, h, 907, amp=1.8)


def uci_logo(im, x0, y0, w, h):
    """Iconic UCI Cinemas IMAX emblem on silver-grey ribbed cinema cladding."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(192, 198, 206))
    for py in range(y0, y0 + h, 14):
        d.line([(x0, py), (x0 + w - 1, py)], fill=(172, 178, 186), width=3)
    # Warm golden-amber UCI oval + deep royal blue text
    ox0, oy0, ox1, oy1 = x0 + int(w * 0.14), y0 + int(h * 0.08), x0 + int(w * 0.86), y0 + int(h * 0.68)
    d.ellipse([ox0 - 5, oy0 - 5, ox1 + 5, oy1 + 5], fill=(24, 52, 122))
    d.ellipse([ox0, oy0, ox1, oy1], fill=(238, 168, 34))
    f1, (l1, t1, r1, b1) = _fit(d, 'uci', 'DejaVuSans-Bold.ttf', int((ox1 - ox0) * 0.56), int((oy1 - oy0) * 0.52), 130)
    d.text((ox0 + ((ox1 - ox0) - (r1 - l1)) // 2 - l1, oy0 + int((oy1 - oy0) * 0.12) - t1), 'uci', font=f1, fill=(20, 48, 118))
    f2, (l2, t2, r2, b2) = _fit(d, 'CINEMAS', 'DejaVuSans-Bold.ttf', int((ox1 - ox0) * 0.62), int((oy1 - oy0) * 0.20), 42)
    d.text((ox0 + ((ox1 - ox0) - (r2 - l2)) // 2 - l2, oy0 + int((oy1 - oy0) * 0.68) - t2), 'CINEMAS', font=f2, fill=(20, 48, 118))
    # Crisp blue IMAX lettering below oval
    f3, (l3, t3, r3, b3) = _fit(d, 'IMAX', 'DejaVuSans-Bold.ttf', int(w * 0.56), int(h * 0.22), 78)
    d.text((x0 + (w - (r3 - l3)) // 2 - l3, y0 + int(h * 0.73) - t3), 'IMAX', font=f3, fill=(18, 72, 152))
    _grain(im, x0, y0, w, h, 908, amp=2.0)


def fratelli_blade(im, x0, y0, w, h):
    """Dark-espresso & warm-cream vertical projecting sign: FRATELLI LA BUFALA."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(38, 28, 24))
    d.rectangle([x0 + 10, y0 + 10, x0 + w - 11, y0 + h - 11], outline=(218, 198, 168), width=4)
    lines = [('FRATELLI', 0.14, 0.22), ('LA', 0.39, 0.16), ('BUFALA', 0.56, 0.22)]
    for txt, yf, hf in lines:
        f, (l, t, r, b) = _fit(d, txt, 'DejaVuSerif-Bold.ttf', int(w * 0.80), int(h * hf), 84)
        d.text((x0 + (w - (r - l)) // 2 - l, y0 + int(h * yf) - t), txt, font=f, fill=(246, 238, 224))
    f4, (l4, t4, r4, b4) = _fit(d, 'pizzaioli emigranti', 'DejaVuSerif-Italic.ttf', int(w * 0.82), int(h * 0.10), 30)
    d.text((x0 + (w - (r4 - l4)) // 2 - l4, y0 + int(h * 0.82) - t4), 'pizzaioli emigranti', font=f4, fill=(208, 174, 128))
    _grain(im, x0, y0, w, h, 909, amp=2.0)


def totem_front(im, x0, y0, w, h):
    """Tall matte-black wayfinding totem (exact silhouette from commerciale6/8/10): PORTA DI ROMA + icon rows."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(22, 26, 30))
    d.rectangle([x0 + 6, y0 + 6, x0 + w - 7, y0 + h - 7], outline=(58, 64, 72), width=3)
    # Top monogram + title
    _draw_pdr_monogram(d, x0 + w // 2, y0 + int(h * 0.10), int(w * 0.44), (246, 248, 250))
    f1, (l1, t1, r1, b1) = _fit(d, 'PORTA', 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.06), 44)
    f2, (l2, t2, r2, b2) = _fit(d, 'DI ROMA', 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.06), 40)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.18) - t1), 'PORTA', font=f1, fill=(248, 250, 252))
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.24) - t2), 'DI ROMA', font=f2, fill=(226, 198, 146))
    # Horizontal architectural divider + wayfinding rows
    rows = [
        ('↑ PIANO 1', 'INGR. NORD'),
        ('→ UCI', 'CINEMAS'),
        ('← DECATHLON', 'PIANO 0'),
        ('↓ IKEA', 'PIANO -1'),
        ('← LEROY', 'MERLIN'),
        ('P', 'GARAGE'),
    ]
    ry = y0 + int(h * 0.34)
    step = int(h * 0.10)
    for idx, (a, b) in enumerate(rows):
        y = ry + idx * step
        d.line([(x0 + 18, y), (x0 + w - 18, y)], fill=(54, 62, 70), width=2)
        fa, (la, ta, ra, ba) = _fit(d, a, 'DejaVuSans-Bold.ttf', int(w * 0.80), int(step * 0.40), 34)
        fb, (lb, tb, rb, bb) = _fit(d, b, 'DejaVuSans.ttf', int(w * 0.80), int(step * 0.30), 26)
        d.text((x0 + (w - (ra - la)) // 2 - la, y + int(step * 0.12) - ta), a, font=fa, fill=(242, 246, 250))
        d.text((x0 + (w - (rb - lb)) // 2 - lb, y + int(step * 0.56) - tb), b, font=fb, fill=(176, 186, 196))
    _grain(im, x0, y0, w, h, 910, amp=1.8)


def billboard_clean(im, x0, y0, w, h):
    """Timeless warm-ivory & gold architectural display for the Piano +1 Maxischermo (no temporary COVID/promo ads)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    # Soft warm dusk-ivory architectural gradient
    for row in range(h):
        u = row / max(h - 1, 1)
        c = (
            int(238 - u * 22),
            int(228 - u * 28),
            int(214 - u * 34),
        )
        d.line([(x0, y0 + row), (x0 + w - 1, y0 + row)], fill=c)
    d.rectangle([x0 + 18, y0 + 18, x0 + w - 19, y0 + h - 19], outline=(182, 146, 98), width=4)
    _draw_pdr_monogram(d, x0 + w // 2, y0 + int(h * 0.22), int(h * 0.20), (44, 34, 28))
    f1, (l1, t1, r1, b1) = _fit(d, 'PORTA DI ROMA', 'DejaVuSerif-Bold.ttf', int(w * 0.78), int(h * 0.20), 108)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.38) - t1), 'PORTA DI ROMA', font=f1, fill=(38, 30, 24))
    d.line([(x0 + int(w * 0.34), y0 + int(h * 0.62)), (x0 + int(w * 0.66), y0 + int(h * 0.62))], fill=(182, 146, 98), width=4)
    f2, (l2, t2, r2, b2) = _fit(d, 'GALLERIA COMMERCIALE · ROMA', 'DejaVuSans-Bold.ttf', int(w * 0.70), int(h * 0.10), 42)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.69) - t2), 'GALLERIA COMMERCIALE · ROMA', font=f2, fill=(108, 86, 64))
    f3, (l3, t3, r3, b3) = _fit(d, 'Negozi · Cinema IMAX · Ristoranti', 'DejaVuSerif-Italic.ttf', int(w * 0.64), int(h * 0.10), 38)
    d.text((x0 + (w - (r3 - l3)) // 2 - l3, y0 + int(h * 0.81) - t3), 'Negozi · Cinema IMAX · Ristoranti', font=f3, fill=(122, 98, 74))
    _grain(im, x0, y0, w, h, 911, amp=2.0, vignette=0.14)


def garage_sign(im, x0, y0, w, h):
    """Crisp blue/white P GARAGE sign near the Piano -1 / IKEA access."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(20, 84, 162))
    d.rectangle([x0 + 10, y0 + 10, x0 + w - 11, y0 + h - 11], outline=(244, 248, 252), width=5)
    f1, (l1, t1, r1, b1) = _fit(d, 'P', 'DejaVuSans-Bold.ttf', int(w * 0.45), int(h * 0.50), 160)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.10) - t1), 'P', font=f1, fill=(252, 254, 255))
    f2, (l2, t2, r2, b2) = _fit(d, 'GARAGE', 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.22), 54)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.68) - t2), 'GARAGE', font=f2, fill=(220, 236, 252))
    _grain(im, x0, y0, w, h, 912, amp=1.8)


def ikea_entrata(im, x0, y0, w, h):
    """IKEA 'entrata': big red lowercase letters standing on the canopy, seen against the yellow band (Daniele's photos)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(239, 198, 24))
    f, (l, t, r, b) = _fit(d, 'entrata', 'DejaVuSans-Bold.ttf', int(w * 0.92), int(h * 0.86), 120)
    tx, ty = x0 + (w - (r - l)) // 2 - l, y0 + (h - (b - t)) - t - 2
    d.text((tx + 2, ty + 2), 'entrata', font=f, fill=(150, 24, 24))
    d.text((tx, ty), 'entrata', font=f, fill=(222, 36, 32))
    _grain(im, x0, y0, w, h, 913, amp=1.4)


def ikea_cambi(im, x0, y0, w, h):
    """IKEA '(<-) cambi & resi' on the dark navy wall left of the yellow door (Daniele's photos)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(22, 34, 64))
    c = (206, 212, 222)
    r = int(h * 0.30)
    cx, cy = x0 + int(h * 0.50), y0 + h // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=max(3, r // 6))
    d.line([(cx + r * 0.5, cy), (cx - r * 0.5, cy)], fill=c, width=max(3, r // 5))
    d.polygon([(cx - r * 0.62, cy), (cx - r * 0.12, cy - r * 0.42), (cx - r * 0.12, cy + r * 0.42)], fill=c)
    f, (l, t, rr, b) = _fit(d, 'cambi & resi', 'DejaVuSans.ttf', int(w - h * 1.15), int(h * 0.50), 80)
    d.text((x0 + int(h * 0.98) - l, cy - (b - t) // 2 - t), 'cambi & resi', font=f, fill=c)
    _grain(im, x0, y0, w, h, 914, amp=1.4)


SIGNS = {
    'porta_fascia':      (porta_fascia,       (0,    0,    1340, 260)),
    'porta_nord_transom':(porta_nord_transom, (0,    272,  1340, 228)),
    'decathlon_sign':    (decathlon_sign,     (0,    512,  1340, 260)),
    'leroy_garden':      (leroy_garden,       (0,    784,  1340, 260)),
    'leroy_entrata':     (leroy_entrata,      (0,    1056, 980,  220)),
    'ikea_logo':         (ikea_logo,          (1356, 0,    692,  460)),
    'uci_logo':          (uci_logo,           (1356, 476,  692,  460)),
    'leroy_gable':       (leroy_gable,        (1356, 952,  692,  560)),
    'totem_front':       (totem_front,        (996,  1056, 344,  976)),
    'billboard_clean':   (billboard_clean,    (0,    1292, 980,  740)),
    'fratelli_blade':    (fratelli_blade,     (1356, 1528, 340,  504)),
    'garage_sign':       (garage_sign,        (1712, 1528, 336,  336)),
    'ikea_entrata':      (ikea_entrata,       (1712, 1866, 336,  94)),
    'ikea_cambi':        (ikea_cambi,         (1712, 1964, 336,  82)),
}


def sign_quad(g, p0, p1, p2, p3, uv_rect, tint=(1.0, 1.0, 1.0, 0.0)):
    """Add a single UV-mapped SIGN_PORTA_DI_ROMA quad (CCW from front viewer: p0=BL, p1=BR, p2=TR, p3=TL)."""
    u0, v0, u1, v1 = uv_rect
    V = np.array([p0, p1, p2, p3], float)
    F = np.array([[0, 1, 2, 3]], int)
    UV = np.array([[[u0, v0], [u1, v0], [u1, v1], [u0, v1]]], float)
    Tn = np.tile(np.asarray(tint, float), (4, 1))
    g.add(V, F, 'SIGN_PORTA_DI_ROMA', Tn, UV)


def build():
    from PIL import Image, ImageFilter
    im = Image.new('RGB', (W, H), (24, 30, 36))
    rects = {}
    for name, (fn, (x, y, w, h)) in SIGNS.items():
        fn(im, x, y, w, h)
        pad = 2.0
        rects[name] = [(x + pad) / W, 1 - (y + h - pad) / H, (x + w - pad) / W, 1 - (y + pad) / H]
    im = im.filter(ImageFilter.SMOOTH)
    os.makedirs(WEB, exist_ok=True)
    os.makedirs(PUB, exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    im.save(os.path.join(WEB, 'signs_porta_di_roma_c.png'))
    im.save(os.path.join(PUB, 'signs_porta_di_roma_c.png'))
    json.dump(rects, open(META, 'w'), indent=1)
    return rects


def rects():
    if not os.path.exists(META):
        return build()
    data = json.load(open(META))
    if not all(k in data for k in SIGNS):
        return build()
    return data


if __name__ == '__main__':
    print(build())
