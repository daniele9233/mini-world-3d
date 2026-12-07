# -*- coding: utf-8 -*-
"""High-resolution procedural painted atlas (2048x2048) for Pizzeria La Mangiatoia (Roma, Via dei Due Ponti - dal 1967).
Painted locally with Pillow into assets/textures/web/signs_roma_c.png -> public/textures/signs_roma_c.png (.ktx2).
Uses only free DejaVu fonts and procedural painterly brushwork (ZERO photographs, ZERO copied logos).
Usage: python -c "from olw import signs_roma; signs_roma.build()" """
import os, json, math
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
WEB = os.path.join(ROOT, 'assets', 'textures', 'web')
PUB = os.path.join(ROOT, 'public', 'textures')
META = os.path.join(ROOT, 'blender', 'scenes', 'cache', 'signs_roma.json')
W, H = 2048, 2048


def _font(name, size):
    from PIL import ImageFont
    import matplotlib
    d = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
    return ImageFont.truetype(os.path.join(d, name), size)


def _fit(draw, text, font_name, box_w, box_h, start=200):
    s = start
    while s > 8:
        f = _font(font_name, s)
        l, t, r, b = draw.textbbox((0, 0), text, font=f)
        if r - l <= box_w and b - t <= box_h:
            return f, (l, t, r, b)
        s -= 2
    f = _font(font_name, 8)
    return f, draw.textbbox((0, 0), text, font=f)


def _grain(im, x0, y0, w, h, seed, amp=3.0, vignette=0.0):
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


def _paint_sky_gradient(im, x0, y0, w, h, top_rgb, bot_rgb):
    from PIL import Image
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    c0 = np.array(top_rgb, np.float32)[None, None, :]
    c1 = np.array(bot_rgb, np.float32)[None, None, :]
    arr = np.broadcast_to(c0 * (1 - t) + c1 * t, (h, w, 3)).astype(np.uint8)
    im.paste(Image.fromarray(arr), (x0, y0))


def _brush_strokes(d, x0, y0, w, h, palette, seed, count=140, rx=(8, 28), ry=(3, 12)):
    r = np.random.default_rng(seed)
    for _ in range(count):
        cx = x0 + int(r.integers(0, w))
        cy = y0 + int(r.integers(0, h))
        dx = int(r.integers(rx[0], rx[1]))
        dy = int(r.integers(ry[0], ry[1]))
        col = palette[int(r.integers(len(palette)))]
        d.ellipse([cx - dx, cy - dy, cx + dx, cy + dy], fill=col)


# ====================================================================
# 1. ENTRANCE & STREET SIGNS
# ====================================================================
def scroll_crest(im, x0, y0, w, h):
    """Arched entrance canopy crest: cream canvas scroll with classic italic 'La Mangiatoia · dal 1967'."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(238, 226, 200))
    # Subtle arched parchment banner with curled scroll ends (matching photo_2 / photo_3)
    px, py = int(w * 0.055), int(h * 0.11)
    d.rounded_rectangle([x0 + px, y0 + py, x0 + w - px, y0 + h - py], radius=36, fill=(247, 239, 222), outline=(66, 40, 26), width=6)
    d.rounded_rectangle([x0 + px + 14, y0 + py + 14, x0 + w - px - 14, y0 + h - py - 14], radius=26, outline=(156, 118, 72), width=3)
    # Scroll curl cylinders on both ends
    cy = y0 + h // 2
    for sx in (-1, 1):
        cx = x0 + (int(w * 0.088) if sx < 0 else int(w * 0.912))
        d.ellipse([cx - 28, cy - 48, cx + 28, cy + 48], fill=(232, 218, 192), outline=(66, 40, 26), width=4)
        d.ellipse([cx - 14, cy - 22, cx + 14, cy + 22], outline=(112, 62, 42), width=3)
        d.ellipse([cx - 7, cy - 10, cx + 7, cy + 10], fill=(138, 36, 44))
    # Main title
    f1, (l1, t1, r1, b1) = _fit(d, 'La Mangiatoia', 'DejaVuSerif-BoldItalic.ttf', int(w * 0.72), int(h * 0.46), 170)
    tx1 = x0 + (w - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(h * 0.17) - t1
    d.text((tx1 + 3, ty1 + 3), 'La Mangiatoia', font=f1, fill=(204, 186, 158))
    d.text((tx1, ty1), 'La Mangiatoia', font=f1, fill=(54, 28, 20))
    # Divider + dal 1967
    ly = y0 + int(h * 0.70)
    d.rectangle([x0 + int(w * 0.21), ly, x0 + int(w * 0.35), ly + 4], fill=(138, 34, 44))
    d.rectangle([x0 + int(w * 0.65), ly, x0 + int(w * 0.79), ly + 4], fill=(138, 34, 44))
    f2, (l2, t2, r2, b2) = _fit(d, 'dal 1967', 'DejaVuSerif-Italic.ttf', int(w * 0.24), int(h * 0.19), 64)
    tx2 = x0 + (w - (r2 - l2)) // 2 - l2
    ty2 = y0 + int(h * 0.61) - t2
    d.text((tx2, ty2), 'dal 1967', font=f2, fill=(132, 30, 40))
    _grain(im, x0, y0, w, h, 101, amp=3.0, vignette=0.10)


def oval_pole(im, x0, y0, w, h):
    """Iconic burgundy-red oval street pole sign on Via dei Due Ponti: 'La Mangiatoia · PIZZERIA'."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(102, 20, 32))
    m1, m2 = 20, 34
    d.ellipse([x0 + m1, y0 + m1, x0 + w - m1, y0 + h - m1], fill=(118, 24, 38), outline=(242, 228, 198), width=7)
    d.ellipse([x0 + m2, y0 + m2, x0 + w - m2, y0 + h - m2], outline=(208, 174, 120), width=3)
    f1, (l1, t1, r1, b1) = _fit(d, 'La Mangiatoia', 'DejaVuSerif-BoldItalic.ttf', int(w * 0.70), int(h * 0.30), 120)
    tx1 = x0 + (w - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(h * 0.27) - t1
    d.text((tx1 + 2, ty1 + 2), 'La Mangiatoia', font=f1, fill=(68, 12, 20))
    d.text((tx1, ty1), 'La Mangiatoia', font=f1, fill=(250, 243, 228))
    ry = y0 + int(h * 0.59)
    d.rectangle([x0 + int(w * 0.24), ry, x0 + int(w * 0.76), ry + 4], fill=(228, 192, 130))
    d.ellipse([x0 + w // 2 - 6, ry - 4, x0 + w // 2 + 6, ry + 8], fill=(242, 214, 152))
    f2, (l2, t2, r2, b2) = _fit(d, 'PIZZERIA', 'DejaVuSerif-Bold.ttf', int(w * 0.46), int(h * 0.19), 76)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.65) - t2), 'PIZZERIA', font=f2, fill=(244, 234, 212))
    _grain(im, x0, y0, w, h, 102, amp=2.6, vignette=0.14)


def hedge_plaque(im, x0, y0, w, h, title, sub, seed):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(94, 18, 30))
    d.rectangle([x0 + 10, y0 + 10, x0 + w - 11, y0 + h - 11], fill=(112, 24, 36), outline=(236, 220, 190), width=4)
    d.rectangle([x0 + 18, y0 + 18, x0 + w - 19, y0 + h - 19], outline=(196, 164, 114), width=1)
    f1, (l1, t1, r1, b1) = _fit(d, title, 'DejaVuSerif-BoldItalic.ttf', int(w * 0.80), int(h * 0.44), 90)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.14) - t1), title, font=f1, fill=(250, 244, 230))
    f2, (l2, t2, r2, b2) = _fit(d, sub, 'DejaVuSans-Bold.ttf', int(w * 0.74), int(h * 0.22), 46)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.64) - t2), sub, font=f2, fill=(228, 198, 144))
    _grain(im, x0, y0, w, h, seed, amp=2.2, vignette=0.12)


# ====================================================================
# 2. DIALS: ANTIQUE CLOCK, BAROMETER & ESPRESSO PRESSURE GAUGE
# ====================================================================
def clock_face(im, x0, y0, w, h):
    """Antique warm ivory Roman-numeral wall clock dial (Photo 2 & Photo 3)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(236, 222, 192))
    cx, cy = x0 + w // 2, y0 + h // 2
    rad = min(w, h) // 2 - 8
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(246, 236, 212), outline=(48, 30, 18), width=6)
    d.ellipse([cx - rad + 12, cy - rad + 12, cx + rad - 12, cy + rad - 12], outline=(136, 102, 64), width=2)
    d.ellipse([cx - int(rad * 0.64), cy - int(rad * 0.64), cx + int(rad * 0.64), cy + int(rad * 0.64)], outline=(156, 124, 84), width=1)
    # 60 minute ticks
    for k in range(60):
        a = k * math.tau / 60 - math.pi / 2
        r0 = rad * (0.85 if k % 5 == 0 else 0.89)
        r1 = rad * 0.93
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
               fill=(46, 28, 18), width=3 if k % 5 == 0 else 1)
    # Roman numerals I..XII
    numerals = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']
    fn = _font('DejaVuSerif-Bold.ttf', max(14, int(rad * 0.165)))
    for k, num in enumerate(numerals):
        a = k * math.tau / 12 - math.pi / 2
        nx = cx + math.cos(a) * rad * 0.74
        ny = cy + math.sin(a) * rad * 0.74
        l, t, r, b = d.textbbox((0, 0), num, font=fn)
        d.text((nx - (r - l) / 2 - l, ny - (b - t) / 2 - t), num, font=fn, fill=(42, 26, 18))
    # Small vintage maker text
    fs = _font('DejaVuSerif-Italic.ttf', max(10, int(rad * 0.095)))
    l, t, r, b = d.textbbox((0, 0), 'ROMA', font=fs)
    d.text((cx - (r - l) / 2 - l, cy - int(rad * 0.30) - t), 'ROMA', font=fs, fill=(98, 68, 44))
    # Elegant hands set to cozy dinner hour (20:10)
    for ang, ln, wd in ((math.radians(155), rad * 0.46, 8), (math.radians(-30), rad * 0.66, 5)):
        d.line([(cx - math.cos(ang) * rad * 0.12, cy - math.sin(ang) * rad * 0.12),
                (cx + math.cos(ang) * ln, cy + math.sin(ang) * ln)], fill=(30, 18, 14), width=wd)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(176, 134, 68), outline=(48, 30, 18), width=2)
    _grain(im, x0, y0, w, h, 105, amp=2.2, vignette=0.16)


def barometer_face(im, x0, y0, w, h):
    """Antique brass & ivory barometer dial mounted on central oak pillar (Photo 3)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(230, 214, 182))
    cx, cy = x0 + w // 2, y0 + h // 2
    rad = min(w, h) // 2 - 8
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(242, 228, 198), outline=(146, 112, 54), width=7)
    d.ellipse([cx - rad + 12, cy - rad + 12, cx + rad - 12, cy + rad - 12], outline=(72, 48, 30), width=2)
    # Barometric scale arc
    for k in range(25):
        a = math.radians(-215 + k * 250 / 24)
        r0 = rad * (0.76 if k % 4 == 0 else 0.82)
        r1 = rad * 0.90
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
               fill=(48, 32, 22), width=3 if k % 4 == 0 else 1)
    fs = _font('DejaVuSerif-Bold.ttf', max(11, int(rad * 0.105)))
    for txt, deg in (('PIOGGIA', -160), ('VARIABILE', -90), ('BEL TEMPO', -20)):
        a = math.radians(deg)
        tx, ty = cx + math.cos(a) * rad * 0.56, cy + math.sin(a) * rad * 0.56
        l, t, r, b = d.textbbox((0, 0), txt, font=fs)
        d.text((tx - (r - l) / 2 - l, ty - (b - t) / 2 - t), txt, font=fs, fill=(76, 46, 28))
    # Indicator needle pointing toward fair weather
    ang = math.radians(-48)
    d.line([(cx - math.cos(ang) * rad * 0.22, cy - math.sin(ang) * rad * 0.22),
            (cx + math.cos(ang) * rad * 0.74, cy + math.sin(ang) * rad * 0.74)], fill=(30, 22, 18), width=5)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(182, 140, 68), outline=(48, 32, 20), width=2)
    _grain(im, x0, y0, w, h, 106, amp=2.4, vignette=0.18)


def pressure_gauge(im, x0, y0, w, h):
    """Readable vintage brass espresso boiler pressure gauge (0..2.5 BAR with green/red zones)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(242, 234, 214))
    cx, cy = x0 + w // 2, y0 + h // 2
    rad = min(w, h) // 2 - 8
    d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(248, 242, 226), outline=(168, 128, 56), width=8)
    # Green optimal band (0.8..1.3 bar) and red overpressure band (1.8..2.5 bar)
    rb = int(rad * 0.78)
    d.arc([cx - rb, cy - rb, cx + rb, cy + rb], start=210, end=275, fill=(56, 138, 72), width=10)
    d.arc([cx - rb, cy - rb, cx + rb, cy + rb], start=310, end=375, fill=(188, 42, 36), width=10)
    for k in range(26):
        a = math.radians(145 + k * 250 / 25)
        r0 = rad * (0.68 if k % 5 == 0 else 0.76)
        r1 = rad * 0.88
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
               fill=(36, 26, 20), width=3 if k % 5 == 0 else 1)
    fn = _font('DejaVuSans-Bold.ttf', max(12, int(rad * 0.14)))
    for k, lbl in enumerate(['0', '0.5', '1.0', '1.5', '2.0', '2.5']):
        a = math.radians(145 + k * 50)
        tx, ty = cx + math.cos(a) * rad * 0.54, cy + math.sin(a) * rad * 0.54
        l, t, r, b = d.textbbox((0, 0), lbl, font=fn)
        d.text((tx - (r - l) / 2 - l, ty - (b - t) / 2 - t), lbl, font=fn, fill=(38, 28, 22))
    fb = _font('DejaVuSerif-Bold.ttf', max(12, int(rad * 0.13)))
    l, t, r, b = d.textbbox((0, 0), 'BAR', font=fb)
    d.text((cx - (r - l) / 2 - l, cy + int(rad * 0.34) - t), 'BAR', font=fb, fill=(124, 42, 32))
    # Needle resting at 1.1 bar (hot & ready!)
    ang = math.radians(255)
    d.line([(cx - math.cos(ang) * rad * 0.18, cy - math.sin(ang) * rad * 0.18),
            (cx + math.cos(ang) * rad * 0.74, cy + math.sin(ang) * rad * 0.74)], fill=(184, 34, 28), width=6)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(176, 132, 58), outline=(44, 30, 18), width=2)
    _grain(im, x0, y0, w, h, 107, amp=2.0, vignette=0.14)


# ====================================================================
# 3. CARVED WOODEN OVEN PLAQUE & CASSA PLAQUE
# ====================================================================
def oven_plaque(im, x0, y0, w, h):
    """Carved dark-oak & gold crest plaque above the wood-fired pizza oven (Photo 4!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(56, 34, 20))
    # Carved scalloped baroque wood frame
    m = 16
    d.rounded_rectangle([x0 + m, y0 + m, x0 + w - m, y0 + h - m], radius=28, fill=(46, 28, 16), outline=(188, 146, 74), width=6)
    d.rounded_rectangle([x0 + m + 12, y0 + m + 12, x0 + w - m - 12, y0 + h - m - 12], radius=20, outline=(136, 98, 48), width=2)
    # Top golden wheat / emblem flourish
    cx = x0 + w // 2
    d.ellipse([cx - 28, y0 + 26, cx + 28, y0 + 62], outline=(212, 168, 86), width=3)
    d.ellipse([cx - 10, y0 + 36, cx + 10, y0 + 52], fill=(212, 168, 86))
    f1, (l1, t1, r1, b1) = _fit(d, 'La Mangiatoia', 'DejaVuSerif-BoldItalic.ttf', int(w * 0.78), int(h * 0.34), 86)
    d.text((cx - (r1 - l1) // 2 - l1, y0 + int(h * 0.36) - t1), 'La Mangiatoia', font=f1, fill=(232, 192, 112))
    f2, (l2, t2, r2, b2) = _fit(d, 'FORNO A LEGNA · 1967', 'DejaVuSerif-Bold.ttf', int(w * 0.70), int(h * 0.16), 36)
    d.text((cx - (r2 - l2) // 2 - l2, y0 + int(h * 0.70) - t2), 'FORNO A LEGNA · 1967', font=f2, fill=(198, 158, 92))
    _grain(im, x0, y0, w, h, 108, amp=3.5, vignette=0.22)


def cassa_sign(im, x0, y0, w, h):
    """Hanging rustic wood plaque 'CASSA' above the bar counter (Photo C)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(116, 74, 44))
    d.rectangle([x0 + 8, y0 + 8, x0 + w - 9, y0 + h - 9], fill=(134, 88, 52), outline=(62, 36, 20), width=4)
    f1, (l1, t1, r1, b1) = _fit(d, 'CASSA', 'DejaVuSerif-Bold.ttf', int(w * 0.78), int(h * 0.64), 96)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1 + 2, y0 + (h - (b1 - t1)) // 2 - t1 + 2), 'CASSA', font=f1, fill=(64, 36, 18))
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + (h - (b1 - t1)) // 2 - t1), 'CASSA', font=f1, fill=(246, 232, 202))
    _grain(im, x0, y0, w, h, 109, amp=4.0, vignette=0.14)


# ====================================================================
# 4. 3 VERTICAL SEPIA PRINTS (PHOTO 4) + 4 OIL PAINTINGS + CAT PAINTING
# ====================================================================
def sepia_print(im, x0, y0, w, h, variant=0):
    """Procedural warm sepia-toned antique Roman etching/print for the 3 frames left of the oven (Photo 4)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    # Aged cream mat border
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(224, 206, 174))
    m = int(min(w, h) * 0.11)
    ix, iy, iw, ih = x0 + m, y0 + m, w - 2 * m, h - 2 * m
    _paint_sky_gradient(im, ix, iy, iw, ih, (218, 196, 158), (186, 154, 114))
    d.rectangle([ix - 3, iy - 3, ix + iw + 3, iy + ih + 3], outline=(102, 74, 48), width=3)
    if variant == 0:
        # Roman viaduct / old farmhouse & umbrella pines
        d.polygon([(ix, iy + ih), (ix, iy + int(ih * 0.62)), (ix + int(iw * 0.45), iy + int(ih * 0.56)),
                   (ix + iw, iy + int(ih * 0.68)), (ix + iw, iy + ih)], fill=(124, 92, 62))
        # Arched aqueduct / osteria facade
        bx, by, bw, bh = ix + int(iw * 0.14), iy + int(ih * 0.34), int(iw * 0.56), int(ih * 0.34)
        d.rectangle([bx, by, bx + bw, by + bh], fill=(148, 114, 78), outline=(74, 50, 32), width=2)
        d.polygon([(bx - 10, by), (bx + bw // 2, by - int(ih * 0.11)), (bx + bw + 10, by)], fill=(86, 58, 38))
        for k in range(3):
            ax = bx + int(bw * (0.14 + k * 0.28))
            d.pieslice([ax, by + int(bh * 0.35), ax + int(bw * 0.18), by + bh + 18], 180, 360, fill=(68, 44, 28))
        # Umbrella pines
        for px, py_t, pr in ((ix + int(iw * 0.80), iy + int(ih * 0.28), int(iw * 0.15)),
                             (ix + int(iw * 0.90), iy + int(ih * 0.40), int(iw * 0.10))):
            d.line([(px, py_t + 10), (px - 4, iy + int(ih * 0.72))], fill=(62, 42, 26), width=5)
            d.ellipse([px - pr, py_t - int(pr * 0.45), px + pr, py_t + int(pr * 0.35)], fill=(76, 54, 36))
    elif variant == 1:
        # Old Roman cobblestone alley with arched portal & sunlit wall
        d.rectangle([ix, iy + int(ih * 0.68), ix + iw, iy + ih], fill=(138, 108, 76))
        d.polygon([(ix, iy + int(ih * 0.12)), (ix + int(iw * 0.42), iy + int(ih * 0.26)),
                   (ix + int(iw * 0.42), iy + int(ih * 0.74)), (ix, iy + int(ih * 0.86))], fill=(116, 84, 56))
        d.polygon([(ix + iw, iy + int(ih * 0.16)), (ix + int(iw * 0.62), iy + int(ih * 0.28)),
                   (ix + int(iw * 0.62), iy + int(ih * 0.72)), (ix + iw, iy + int(ih * 0.84))], fill=(92, 64, 42))
        # Distant sunlit archway
        d.rectangle([ix + int(iw * 0.40), iy + int(ih * 0.44), ix + int(iw * 0.64), iy + int(ih * 0.72)], fill=(170, 138, 98))
        d.pieslice([ix + int(iw * 0.46), iy + int(ih * 0.50), ix + int(iw * 0.58), iy + int(ih * 0.78)], 180, 360, fill=(68, 46, 30))
        for k in range(2):
            wx = ix + int(iw * (0.10 + k * 0.14))
            d.rectangle([wx, iy + int(ih * 0.36), wx + int(iw * 0.08), iy + int(ih * 0.52)], fill=(60, 40, 26))
    else:
        # Rustic Campagna Romana oxen cart & cypress hills (matches bottom sepia frame in Photo 4!)
        d.polygon([(ix, iy + ih), (ix, iy + int(ih * 0.58)), (ix + int(iw * 0.55), iy + int(ih * 0.52)),
                   (ix + iw, iy + int(ih * 0.60)), (ix + iw, iy + ih)], fill=(122, 92, 60))
        d.polygon([(ix, iy + ih), (ix, iy + int(ih * 0.74)), (ix + iw, iy + int(ih * 0.70)), (ix + iw, iy + ih)], fill=(96, 68, 44))
        # Cypresses in background
        for cx_c in (0.16, 0.22, 0.78, 0.86):
            cx_p = ix + int(iw * cx_c)
            d.ellipse([cx_p - 8, iy + int(ih * 0.26), cx_p + 8, iy + int(ih * 0.58)], fill=(78, 54, 34))
        # Ox silhouette & wooden wine cart
        ox, oy = ix + int(iw * 0.56), iy + int(ih * 0.68)
        d.ellipse([ox - 28, oy - 16, ox + 28, oy + 14], fill=(66, 44, 28))
        d.ellipse([ox + 18, oy - 24, ox + 40, oy - 4], fill=(66, 44, 28))
        for lx in (-18, -8, 12, 22):
            d.line([(ox + lx, oy + 8), (ox + lx, oy + 32)], fill=(58, 38, 24), width=5)
        # Cart & spoked wheel
        cx_w, cy_w = ix + int(iw * 0.34), iy + int(ih * 0.75)
        d.rectangle([cx_w - 34, cy_w - 28, cx_w + 28, cy_w - 4], fill=(82, 56, 36))
        d.ellipse([cx_w - 20, cy_w - 20, cx_w + 20, cy_w + 20], outline=(54, 36, 22), width=5)
        for ka in range(6):
            a = ka * math.tau / 6
            d.line([(cx_w, cy_w), (cx_w + math.cos(a) * 18, cy_w + math.sin(a) * 18)], fill=(54, 36, 22), width=2)
    _grain(im, x0, y0, w, h, 120 + variant, amp=5.5, vignette=0.25)


def oil_painting(im, x0, y0, w, h, variant=0):
    """Warm painterly oil canvases for the Sala Grande walls (Photo 3)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    if variant == 0:
        # Roman hills & golden sunset pines
        _paint_sky_gradient(im, x0, y0, w, int(h * 0.58), (118, 146, 166), (232, 186, 122))
        d.rectangle([x0, y0 + int(h * 0.56), x0 + w, y0 + h], fill=(92, 102, 56))
        # Distant warm hills
        d.polygon([(x0, y0 + int(h * 0.62)), (x0 + int(w * 0.30), y0 + int(h * 0.44)),
                   (x0 + int(w * 0.68), y0 + int(h * 0.50)), (x0 + w, y0 + int(h * 0.42)),
                   (x0 + w, y0 + int(h * 0.68)), (x0, y0 + int(h * 0.68))], fill=(128, 114, 86))
        # Sunlit ochre villa on hill
        vx, vy = x0 + int(w * 0.58), y0 + int(h * 0.42)
        d.rectangle([vx, vy, vx + 48, vy + 32], fill=(224, 182, 122))
        d.polygon([(vx - 6, vy), (vx + 24, vy - 16), (vx + 54, vy)], fill=(156, 72, 46))
        # Foreground olive/pine brushwork
        _brush_strokes(d, x0, y0 + int(h * 0.56), w, int(h * 0.44),
                       [(78, 92, 48), (108, 118, 62), (146, 134, 76), (62, 74, 38)], 201, count=160)
        # Signature Roman stone pine on left
        px, py = x0 + int(w * 0.24), y0 + int(h * 0.30)
        d.line([(px, py + 12), (px - 10, y0 + int(h * 0.86))], fill=(76, 48, 32), width=10)
        d.ellipse([px - 76, py - 28, px + 76, py + 28], fill=(54, 78, 42))
        d.ellipse([px - 54, py - 34, px + 60, py + 10], fill=(74, 102, 52))
    elif variant == 1:
        # Still life: Chianti fiasco, terracotta jug, bread, red grapes & apples on dark table
        _paint_sky_gradient(im, x0, y0, w, h, (56, 42, 32), (38, 26, 20))
        d.rectangle([x0, y0 + int(h * 0.66), x0 + w, y0 + h], fill=(96, 62, 38))
        # Warm light halo behind still life
        d.ellipse([x0 + int(w * 0.18), y0 + int(h * 0.14), x0 + int(w * 0.84), y0 + int(h * 0.78)], fill=(86, 60, 40))
        # Tall wine bottle / fiasco
        fx, fy = x0 + int(w * 0.38), y0 + int(h * 0.56)
        d.ellipse([fx - 38, fy - 42, fx + 38, fy + 44], fill=(42, 72, 36))
        d.rectangle([fx - 12, fy - 110, fx + 12, fy - 36], fill=(38, 66, 34))
        d.pieslice([fx - 40, fy - 10, fx + 40, fy + 46], 0, 180, fill=(196, 152, 86))
        # Terracotta pitcher
        px, py = x0 + int(w * 0.62), y0 + int(h * 0.52)
        d.ellipse([px - 34, py - 38, px + 34, py + 42], fill=(178, 92, 56))
        d.ellipse([px - 18, py - 66, px + 18, py - 24], fill=(162, 82, 48))
        # Golden loaf of bread & grapes
        d.ellipse([x0 + int(w * 0.44), y0 + int(h * 0.64), x0 + int(w * 0.78), y0 + int(h * 0.84)], fill=(208, 152, 82))
        for gx, gy in ((0.22, 0.72), (0.26, 0.75), (0.29, 0.71), (0.25, 0.79), (0.31, 0.77), (0.34, 0.74)):
            cx_g, cy_g = x0 + int(w * gx), y0 + int(h * gy)
            d.ellipse([cx_g - 12, cy_g - 12, cx_g + 12, cy_g + 12], fill=(104, 28, 52))
        # Red apples
        d.ellipse([x0 + int(w * 0.70), y0 + int(h * 0.70), x0 + int(w * 0.84), y0 + int(h * 0.84)], fill=(186, 46, 38))
    elif variant == 2:
        # Classic Roman piazza / St. Peter dome & terracotta roofs at golden hour
        _paint_sky_gradient(im, x0, y0, w, int(h * 0.55), (96, 128, 162), (238, 198, 138))
        # Dome silhouette
        dx, dy = x0 + int(w * 0.52), y0 + int(h * 0.46)
        d.pieslice([dx - 52, dy - 64, dx + 52, dy + 42], 180, 360, fill=(148, 138, 132))
        d.rectangle([dx - 54, dy - 10, dx + 54, dy + 32], fill=(186, 164, 136))
        d.rectangle([dx - 10, dy - 82, dx + 10, dy - 56], fill=(168, 154, 142))
        # Warm ochre/sienna Roman facades & terracotta roofs
        for bx, bw, bh, col in ((0.0, 0.34, 0.46, (196, 124, 78)), (0.28, 0.28, 0.38, (218, 168, 108)),
                                (0.64, 0.36, 0.48, (182, 104, 68))):
            x_ = x0 + int(w * bx)
            y_ = y0 + h - int(h * bh)
            d.rectangle([x_, y_, x_ + int(w * bw), y0 + h], fill=col)
            d.polygon([(x_ - 6, y_), (x_ + int(w * bw * 0.5), y_ - 22), (x_ + int(w * bw) + 6, y_)], fill=(148, 66, 42))
        _brush_strokes(d, x0, y0 + int(h * 0.52), w, int(h * 0.48),
                       [(192, 118, 72), (218, 162, 104), (144, 72, 46), (112, 86, 62)], 203, count=110)
    else:
        # Warm convivial Roman trattoria interior / portrait study (matches right painting in Photo 3!)
        _paint_sky_gradient(im, x0, y0, w, h, (164, 132, 92), (96, 66, 44))
        d.rectangle([x0 + int(w * 0.08), y0 + int(h * 0.12), x0 + int(w * 0.46), y0 + int(h * 0.60)], fill=(214, 186, 138))
        # Warm seated figure silhouette in cream shawl & dark dress
        cx_p, cy_p = x0 + int(w * 0.54), y0 + int(h * 0.44)
        d.ellipse([cx_p - 26, cy_p - 68, cx_p + 26, cy_p - 16], fill=(218, 174, 136))
        d.pieslice([cx_p - 30, cy_p - 72, cx_p + 30, cy_p - 28], 180, 360, fill=(72, 46, 32))
        d.polygon([(cx_p - 52, cy_p + 86), (cx_p - 38, cy_p - 14), (cx_p + 38, cy_p - 14), (cx_p + 58, cy_p + 86)], fill=(66, 78, 86))
        d.polygon([(cx_p - 32, cy_p - 12), (cx_p + 26, cy_p - 12), (cx_p + 18, cy_p + 46), (cx_p - 22, cy_p + 46)], fill=(228, 212, 184))
        _brush_strokes(d, x0, y0, w, h, [(146, 112, 74), (186, 148, 102), (94, 68, 46)], 204, count=80, rx=(6, 16), ry=(4, 10))
    _grain(im, x0, y0, w, h, 210 + variant, amp=5.0, vignette=0.26)


def cat_painting(im, x0, y0, w, h):
    """Iconic dark painting of a playful black cat holding a rose/pasta next to the veranda door (Photo B!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    _paint_sky_gradient(im, x0, y0, w, h, (48, 52, 54), (26, 28, 30))
    cx, cy = x0 + w // 2, y0 + int(h * 0.54)
    # Cat silhouette + ears
    d.ellipse([cx - 64, cy - 58, cx + 64, cy + 62], fill=(20, 22, 24))
    d.polygon([(cx - 56, cy - 32), (cx - 48, cy - 96), (cx - 12, cy - 52)], fill=(20, 22, 24))
    d.polygon([(cx + 56, cy - 32), (cx + 48, cy - 96), (cx + 12, cy - 52)], fill=(20, 22, 24))
    # Bright golden-amber cat eyes
    for sx in (-24, 24):
        d.ellipse([cx + sx - 13, cy - 22, cx + sx + 13, cy - 4], fill=(236, 198, 76))
        d.ellipse([cx + sx - 3, cy - 20, cx + sx + 3, cy - 6], fill=(18, 16, 14))
    # Whiskers & cream rose held in mouth
    for sx in (-1, 1):
        for dy in (-4, 4, 12):
            d.line([(cx + sx * 18, cy + 12 + dy), (cx + sx * 72, cy + 8 + dy * 2)], fill=(196, 194, 184), width=2)
    d.ellipse([cx - 24, cy + 14, cx + 22, cy + 48], fill=(214, 206, 178), outline=(136, 124, 96), width=3)
    d.ellipse([cx - 12, cy + 20, cx + 10, cy + 40], fill=(186, 176, 146))
    _grain(im, x0, y0, w, h, 220, amp=4.0, vignette=0.22)


# ====================================================================
# 5. ARCHITECTURAL TILES, MOSAIC, STREET SIGNS & NEIGHBORHOOD SHOPS
# ====================================================================
def tile_white_grid(im, x0, y0, w, h):
    """Glossy white square ceramic backsplash tiles with subtle warm grout & reflections (Photo 4)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(301)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(182, 176, 164))
    nx, ny = 8, 5
    tw, th = w / nx, h / ny
    for i in range(nx):
        for j in range(ny):
            v = int(242 + r.integers(-5, 6))
            tx0 = int(x0 + i * tw + 3)
            ty0 = int(y0 + j * th + 3)
            tx1 = int(x0 + (i + 1) * tw - 3)
            ty1 = int(y0 + (j + 1) * th - 3)
            d.rectangle([tx0, ty0, tx1, ty1], fill=(v, v - 2, v - 6))
            d.line([(tx0 + 2, ty0 + 2), (tx1 - 2, ty0 + 2)], fill=(252, 250, 246), width=2)
            d.line([(tx0 + 2, ty1 - 2), (tx1 - 2, ty1 - 2)], fill=(224, 218, 206), width=2)
    _grain(im, x0, y0, w, h, 301, amp=1.8)


def tile_beige_oven(im, x0, y0, w, h):
    """Warm beige/ochre tiled masonry for the wood-fired oven pedestal (Photo 4!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(302)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(112, 86, 58))
    nx, ny = 6, 8
    tw, th = w / nx, h / ny
    for i in range(nx):
        for j in range(ny):
            off = (tw * 0.5) if (j % 2 == 1) else 0
            tx0 = max(x0, int(x0 + i * tw + off - (tw if off and i == nx - 1 else 0) + 4))
            tx1 = min(x0 + w - 1, int(tx0 + tw - 8))
            ty0 = int(y0 + j * th + 4)
            ty1 = int(y0 + (j + 1) * th - 4)
            base = np.array([196, 152, 98]) + r.integers(-12, 13, 3)
            c = tuple(int(np.clip(v, 0, 255)) for v in base)
            d.rectangle([tx0, ty0, tx1, ty1], fill=c)
            d.rectangle([tx0 + 2, ty0 + 2, tx1 - 2, ty1 - 2], outline=tuple(min(255, v + 14) for v in c), width=1)
    _grain(im, x0, y0, w, h, 302, amp=3.5)


def tile_mosaic(im, x0, y0, w, h):
    """Vibrant ceramic mosaic pattern for the watering can & majolica bar wall plate (Photo 2!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(303)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(224, 216, 204))
    pal = [(178, 54, 92), (224, 174, 62), (76, 136, 156), (112, 152, 74), (218, 118, 86), (242, 232, 214), (128, 52, 108)]
    step = 20
    for yy in range(y0 + 3, y0 + h - 3, step):
        for xx in range(x0 + 3, x0 + w - 3, step):
            col = pal[int(r.integers(len(pal)))]
            dx = int(r.integers(-2, 3))
            dy = int(r.integers(-2, 3))
            d.rectangle([xx + dx, yy + dy, min(x0 + w - 2, xx + step - 4), min(y0 + h - 2, yy + step - 4)], fill=col)
    _grain(im, x0, y0, w, h, 303, amp=2.2)


def crosswalk_sign(im, x0, y0, w, h):
    """Authentic Italian blue square pedestrian crossing street sign ('Attraversamento Pedonale')."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(26, 84, 162))
    d.rounded_rectangle([x0 + 10, y0 + 10, x0 + w - 11, y0 + h - 11], radius=16, fill=(24, 82, 160), outline=(244, 244, 240), width=7)
    # White triangle
    cx, cy = x0 + w // 2, y0 + h // 2
    tri = [(cx, y0 + int(h * 0.14)), (x0 + int(w * 0.14), y0 + int(h * 0.84)), (x0 + int(w * 0.86), y0 + int(h * 0.84))]
    d.polygon(tri, fill=(246, 246, 242))
    # Zebra stripes at bottom of triangle
    for k in range(5):
        sx = x0 + int(w * (0.28 + k * 0.105))
        d.polygon([(sx, y0 + int(h * 0.80)), (sx + 14, y0 + int(h * 0.80)), (sx + 10, y0 + int(h * 0.72)), (sx + 4, y0 + int(h * 0.72))], fill=(26, 28, 32))
    # Walking pedestrian pictogram
    d.ellipse([cx - 12, y0 + int(h * 0.34), cx + 12, y0 + int(h * 0.44)], fill=(26, 28, 32))
    d.line([(cx, y0 + int(h * 0.44)), (cx - 4, y0 + int(h * 0.62))], fill=(26, 28, 32), width=12)
    d.line([(cx - 4, y0 + int(h * 0.60)), (cx - 22, y0 + int(h * 0.74))], fill=(26, 28, 32), width=9)
    d.line([(cx - 4, y0 + int(h * 0.60)), (cx + 18, y0 + int(h * 0.74))], fill=(26, 28, 32), width=9)
    d.line([(cx - 2, y0 + int(h * 0.49)), (cx - 24, y0 + int(h * 0.58))], fill=(26, 28, 32), width=8)
    d.line([(cx - 2, y0 + int(h * 0.49)), (cx + 22, y0 + int(h * 0.56))], fill=(26, 28, 32), width=8)
    _grain(im, x0, y0, w, h, 304, amp=1.8)


def shop_sign(im, x0, y0, w, h, title, sub, bg, fg, accent, seed):
    """Authentic Roman neighborhood shopfront fascia sign."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=bg)
    d.rectangle([x0 + 8, y0 + 8, x0 + w - 9, y0 + h - 9], outline=accent, width=4)
    f1, (l1, t1, r1, b1) = _fit(d, title, 'DejaVuSerif-Bold.ttf', int(w * 0.84), int(h * 0.50), 96)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.14) - t1), title, font=f1, fill=fg)
    f2, (l2, t2, r2, b2) = _fit(d, sub, 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.24), 42)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.66) - t2), sub, font=f2, fill=accent)
    _grain(im, x0, y0, w, h, seed, amp=2.6, vignette=0.10)


def ama_sticker(im, x0, y0, w, h):
    """AMA Roma dumpster recycling label & red/white chevron reflective strips."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(236, 234, 226))
    d.rectangle([x0 + 8, y0 + 8, x0 + w - 9, y0 + h - 9], outline=(42, 86, 146), width=5)
    d.rectangle([x0 + 12, y0 + 12, x0 + w - 13, y0 + int(h * 0.36)], fill=(42, 86, 146))
    f1, (l1, t1, r1, b1) = _fit(d, 'AMA ROMA', 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.20), 48)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.14) - t1), 'AMA ROMA', font=f1, fill=(246, 246, 242))
    # Recycling icon circle
    cx, cy = x0 + w // 2, y0 + int(h * 0.64)
    d.ellipse([cx - 38, cy - 38, cx + 38, cy + 38], outline=(46, 118, 68), width=7)
    f2, (l2, t2, r2, b2) = _fit(d, 'CARTA · VETRO', 'DejaVuSans-Bold.ttf', int(w * 0.80), int(h * 0.14), 26)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.84) - t2), 'CARTA · VETRO', font=f2, fill=(46, 52, 58))
    _grain(im, x0, y0, w, h, 310, amp=2.2)


# ====================================================================
# ATLAS LAYOUT (2048 x 2048, non-overlapping padded rects)
# ====================================================================
SIGNS = {
    # Row 0 (y = 0..320)
    'scroll_crest':     (scroll_crest,                                                                     (0,    0,    1280, 310)),
    'oval_pole':        (oval_pole,                                                                        (1288, 0,    760,  360)),
    # Row 1 (y = 320..620)
    'hedge_pizzeria':   (lambda im, x, y, w, h: hedge_plaque(im, x, y, w, h, 'Pizzeria', 'FORNO A LEGNA', 103), (0, 320, 620, 180)),
    'hedge_ristorante': (lambda im, x, y, w, h: hedge_plaque(im, x, y, w, h, 'Ristorante', 'DAL 1967', 104),    (628, 320, 480, 180)),
    'cassa_sign':       (cassa_sign,                                                                       (1116, 368, 360, 140)),
    'oven_plaque':      (oven_plaque,                                                                      (1484, 368, 560, 310)),
    # Row 2 (y = 512..896): Dials & Signs
    'clock_face':       (clock_face,                                                                       (0,    512,  360,  360)),
    'barometer_face':   (barometer_face,                                                                   (368,  512,  360,  360)),
    'pressure_gauge':   (pressure_gauge,                                                                   (736,  512,  360,  360)),
    'crosswalk_sign':   (crosswalk_sign,                                                                   (1104, 516,  360,  360)),
    'ama_sticker':      (ama_sticker,                                                                      (1484, 686,  276,  240)),
    'cat_painting':     (cat_painting,                                                                     (1768, 686,  276,  340)),
    # Row 3 (y = 884..1280): 3 Sepia Prints + Shop Signs
    'sepia_1':          (lambda im, x, y, w, h: sepia_print(im, x, y, w, h, 0),                            (0,    884,  420,  320)),
    'sepia_2':          (lambda im, x, y, w, h: sepia_print(im, x, y, w, h, 1),                            (428,  884,  420,  320)),
    'sepia_3':          (lambda im, x, y, w, h: sepia_print(im, x, y, w, h, 2),                            (856,  884,  420,  320)),
    'shop_sign_1':      (lambda im, x, y, w, h: shop_sign(im, x, y, w, h, 'BAR · TABACCHI', 'CAFFÈ · CORNETTERIA', (32, 46, 72), (246, 238, 218), (218, 176, 98), 321), (1284, 936, 472, 150)),
    'shop_sign_2':      (lambda im, x, y, w, h: shop_sign(im, x, y, w, h, 'ALIMENTARI', 'FORNO · SALUMERIA', (92, 34, 30), (248, 240, 224), (226, 188, 114), 322),     (1284, 1094, 472, 150)),
    # Row 4 (y = 1216..1620): 4 Oil Paintings
    'painting_1':       (lambda im, x, y, w, h: oil_painting(im, x, y, w, h, 0),                           (0,    1216, 480,  380)),
    'painting_2':       (lambda im, x, y, w, h: oil_painting(im, x, y, w, h, 1),                           (488,  1216, 480,  380)),
    'painting_3':       (lambda im, x, y, w, h: oil_painting(im, x, y, w, h, 2),                           (976,  1216, 480,  380)),
    'painting_4':       (lambda im, x, y, w, h: oil_painting(im, x, y, w, h, 3),                           (1464, 1252, 480,  380)),
    # Row 5 (y = 1608..2048): Tiles & Mosaic + Shop 3
    'tile_white_grid':  (tile_white_grid,                                                                  (0,    1608, 640,  436)),
    'tile_beige_oven':  (tile_beige_oven,                                                                  (648,  1608, 520,  436)),
    'tile_mosaic':      (tile_mosaic,                                                                      (1176, 1608, 420,  436)),
    'shop_sign_3':      (lambda im, x, y, w, h: shop_sign(im, x, y, w, h, 'FERRAMENTA', 'CASALINGHI · COLORI', (42, 74, 54), (246, 240, 224), (218, 192, 134), 323),   (1604, 1644, 440, 156)),
}


def build():
    from PIL import Image, ImageFilter
    im = Image.new('RGB', (W, H), (104, 22, 34))
    rects = {}
    for name, (fn, (x, y, w, h)) in SIGNS.items():
        fn(im, x, y, w, h)
        # Inset UV rect by 1.5 px to prevent bilinear bleed across adjacent tiles
        pad = 1.5
        rects[name] = [(x + pad) / W, 1 - (y + h - pad) / H, (x + w - pad) / W, 1 - (y + pad) / H]
    im = im.filter(ImageFilter.SMOOTH)
    os.makedirs(WEB, exist_ok=True)
    os.makedirs(PUB, exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    im.save(os.path.join(WEB, 'signs_roma_c.png'))
    im.save(os.path.join(PUB, 'signs_roma_c.png'))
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
