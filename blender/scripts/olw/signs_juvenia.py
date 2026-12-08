# -*- coding: utf-8 -*-
"""High-resolution procedural painted atlas (2048x2048) for Palestra Juvenia (Roma · Via Ischia di Castro, since 1970).
Painted locally with Pillow into assets/textures/web/signs_juvenia_c.png -> public/textures/signs_juvenia_c.png (.ktx2).
Uses only free DejaVu fonts and procedural painterly graphics (ZERO photographs)."""
import os, json, math
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
WEB = os.path.join(ROOT, 'assets', 'textures', 'web')
PUB = os.path.join(ROOT, 'public', 'textures')
META = os.path.join(ROOT, 'blender', 'scenes', 'cache', 'signs_juvenia.json')
W, H = 2048, 2048


def _font(name, size):
    from PIL import ImageFont
    import matplotlib
    d = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
    return ImageFont.truetype(os.path.join(d, name), size)


def _fit(draw, text, font_name, box_w, box_h, start=220):
    s = start
    while s > 8:
        f = _font(font_name, s)
        l, t, r, b = draw.textbbox((0, 0), text, font=f)
        if r - l <= box_w and b - t <= box_h:
            return f, (l, t, r, b)
        s -= 2
    f = _font(font_name, 8)
    return f, draw.textbbox((0, 0), text, font=f)


def _grain(im, x0, y0, w, h, seed, amp=2.4, vignette=0.0):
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


def bar_juvenia_front(im, x0, y0, w, h):
    """Iconic Juvenia Bar counter front (exact Photo 9!): pale sky-blue vertical subway tiles, warm oak plinth, bold royal-blue 'Juvenia Since 1970' + wave."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    # Pale ice-blue subway-tile wall background
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(208, 224, 234))
    plinth_h = int(h * 0.16)
    tile_h_lim = h - plinth_h
    rng = np.random.default_rng(701)
    # Vertical subway brick tiles (exact staggered vertical rhythm of Photo 9)
    tw, th = 34, 92
    for row in range(0, tile_h_lim // th + 2):
        for col in range(-1, w // tw + 2):
            tx0 = x0 + col * tw
            ty0 = y0 + row * th + (col % 2) * (th // 2) - th // 2
            tx1 = min(x0 + w - 1, tx0 + tw - 2)
            ty1 = min(y0 + tile_h_lim - 1, ty0 + th - 2)
            rx0, ry0 = max(x0, tx0), max(y0, ty0)
            if ty1 <= ry0 or tx1 <= rx0:
                continue
            dv = int(rng.integers(-5, 6))
            c = (206 + dv, 223 + dv, 234 + dv)
            d.rectangle([rx0, ry0, tx1, ty1], fill=c, outline=(182, 200, 212), width=1)
    # Warm natural oak bottom kick-plinth
    d.rectangle([x0, y0 + tile_h_lim, x0 + w - 1, y0 + h - 1], fill=(198, 174, 134))
    for k in range(8):
        ly = y0 + tile_h_lim + int((k + 0.5) * plinth_h / 8)
        d.line([(x0, ly), (x0 + w - 1, ly)], fill=(182, 156, 118), width=2)
    d.line([(x0, y0 + tile_h_lim), (x0 + w - 1, y0 + tile_h_lim)], fill=(142, 122, 92), width=3)

    # Bold royal-blue italic "Juvenia" with soft 3D drop shadow
    f1, (l1, t1, r1, b1) = _fit(d, 'Juvenia', 'DejaVuSerif-BoldItalic.ttf', int(w * 0.68), int(tile_h_lim * 0.54), 210)
    tx1 = x0 + (w - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(tile_h_lim * 0.14) - t1
    d.text((tx1 + 5, ty1 + 6), 'Juvenia', font=f1, fill=(132, 154, 172))
    d.text((tx1, ty1), 'Juvenia', font=f1, fill=(18, 92, 168))

    # "Since 1970" centered beneath "Juvenia"
    f2, (l2, t2, r2, b2) = _fit(d, 'Since 1970', 'DejaVuSans-BoldOblique.ttf', int(w * 0.24), int(tile_h_lim * 0.13), 56)
    tx2 = x0 + (w - (r2 - l2)) // 2 - l2
    ty2 = y0 + int(tile_h_lim * 0.64) - t2
    d.text((tx2 + 2, ty2 + 2), 'Since 1970', font=f2, fill=(154, 174, 188))
    d.text((tx2, ty2), 'Since 1970', font=f2, fill=(22, 54, 96))

    # Iconic sweeping royal-blue wave swooping underneath
    pts_top = []
    pts_bot = []
    x_s, x_e = x0 + int(w * 0.16), x0 + int(w * 0.84)
    wy_base = y0 + int(tile_h_lim * 0.81)
    for i in range(41):
        u = i / 40.0
        px = x_s + (x_e - x_s) * u
        wave = -math.sin(u * math.pi * 1.45) * (tile_h_lim * 0.055)
        thick = (tile_h_lim * 0.055) * math.sin(u * math.pi) + 4.0
        pts_top.append((px, wy_base + wave - thick * 0.4))
        pts_bot.append((px, wy_base + wave + thick * 0.7))
    poly = pts_top + pts_bot[::-1]
    d.polygon([(p[0] + 3, p[1] + 4) for p in poly], fill=(138, 160, 178))
    d.polygon(poly, fill=(18, 92, 168))
    _grain(im, x0, y0, w, h, 702, amp=2.0)


def entrance_fascia(im, x0, y0, w, h):
    """Exterior entrance sign above Palestra Juvenia glass doors: deep teal & crisp white."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(22, 82, 86))
    d.rectangle([x0 + 12, y0 + 12, x0 + w - 13, y0 + h - 13], outline=(228, 240, 242), width=4)
    f1, (l1, t1, r1, b1) = _fit(d, 'JUVENIA', 'DejaVuSerif-BoldItalic.ttf', int(w * 0.56), int(h * 0.52), 160)
    tx1 = x0 + (w - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(h * 0.12) - t1
    d.text((tx1 + 3, ty1 + 3), 'JUVENIA', font=f1, fill=(10, 44, 48))
    d.text((tx1, ty1), 'JUVENIA', font=f1, fill=(248, 252, 254))
    f2, (l2, t2, r2, b2) = _fit(d, 'SPORT & FITNESS  ·  SINCE 1970', 'DejaVuSans-Bold.ttf', int(w * 0.72), int(h * 0.20), 46)
    tx2 = x0 + (w - (r2 - l2)) // 2 - l2
    ty2 = y0 + int(h * 0.69) - t2
    d.text((tx2, ty2), 'SPORT & FITNESS  ·  SINCE 1970', font=f2, fill=(178, 226, 224))
    _grain(im, x0, y0, w, h, 703, amp=2.2)


def locker_sign(im, x0, y0, w, h, title, sub, accent_rgb):
    """Modern architectural plaque for Spogliatoio Donne / Spogliatoio Uomini / Reception."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(246, 244, 238))
    d.rectangle([x0, y0, x0 + int(w * 0.06), y0 + h - 1], fill=accent_rgb)
    d.rectangle([x0 + 6, y0 + 6, x0 + w - 7, y0 + h - 7], outline=(54, 62, 70), width=4)
    f1, (l1, t1, r1, b1) = _fit(d, title, 'DejaVuSans-Bold.ttf', int(w * 0.78), int(h * 0.44), 96)
    tx1 = x0 + int(w * 0.06) + (int(w * 0.94) - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(h * 0.16) - t1
    d.text((tx1, ty1), title, font=f1, fill=(28, 36, 44))
    f2, (l2, t2, r2, b2) = _fit(d, sub, 'DejaVuSans.ttf', int(w * 0.72), int(h * 0.22), 44)
    tx2 = x0 + int(w * 0.06) + (int(w * 0.94) - (r2 - l2)) // 2 - l2
    ty2 = y0 + int(h * 0.65) - t2
    d.text((tx2, ty2), sub, font=f2, fill=accent_rgb)
    _grain(im, x0, y0, w, h, 704 + sum(accent_rgb), amp=1.8)


def gym_banner(im, x0, y0, w, h, title, sub, bg_rgb, fg_rgb, hi_rgb, seed):
    """Overhead beam banner in Sala Pesi (like the '4esse' / fitness banners along glulam beams in Photo 1!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=bg_rgb)
    # Subtle diagonal athletic stripe accent
    d.polygon([(x0, y0), (x0 + int(w * 0.16), y0), (x0 + int(w * 0.08), y0 + h), (x0, y0 + h)], fill=hi_rgb)
    d.rectangle([x0 + 8, y0 + 8, x0 + w - 9, y0 + h - 9], outline=hi_rgb, width=3)
    f1, (l1, t1, r1, b1) = _fit(d, title, 'DejaVuSans-Bold.ttf', int(w * 0.72), int(h * 0.46), 110)
    tx1 = x0 + int(w * 0.14) + (int(w * 0.82) - (r1 - l1)) // 2 - l1
    ty1 = y0 + int(h * 0.14) - t1
    d.text((tx1, ty1), title, font=f1, fill=fg_rgb)
    f2, (l2, t2, r2, b2) = _fit(d, sub, 'DejaVuSans.ttf', int(w * 0.72), int(h * 0.22), 46)
    tx2 = x0 + int(w * 0.14) + (int(w * 0.82) - (r2 - l2)) // 2 - l2
    ty2 = y0 + int(h * 0.66) - t2
    d.text((tx2, ty2), sub, font=f2, fill=hi_rgb)
    _grain(im, x0, y0, w, h, seed, amp=2.2)


def tv_screen(im, x0, y0, w, h, variant=0):
    """Wall-mounted Sala Pesi sports/workout TV screen (clean procedural broadcast UI)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    # Dark blue/teal sports broadcast backdrop
    top = (16, 42, 86) if variant == 0 else (18, 66, 68)
    bot = (10, 22, 44) if variant == 0 else (12, 34, 42)
    for y in range(h):
        u = y / max(h - 1, 1)
        c = tuple(int(top[i] * (1 - u) + bot[i] * u) for i in range(3))
        d.line([(x0, y0 + y), (x0 + w - 1, y0 + y)], fill=c)
    # Live sports graphics / heart-rate bars
    d.rectangle([x0 + 22, y0 + 20, x0 + 110, y0 + 54], fill=(214, 38, 52))
    fl, _ = _fit(d, 'LIVE', 'DejaVuSans-Bold.ttf', 74, 24, 28)
    d.text((x0 + 36, y0 + 24), 'LIVE', font=fl, fill=(255, 255, 255))
    # Pitch / workout graphic cards
    if variant == 0:
        d.rounded_rectangle([x0 + 26, y0 + 74, x0 + w - 26, y0 + h - 62], radius=14, fill=(32, 118, 68), outline=(220, 244, 226), width=3)
        d.line([(x0 + w // 2, y0 + 74), (x0 + w // 2, y0 + h - 62)], fill=(230, 248, 234), width=3)
        d.ellipse([x0 + w // 2 - 42, y0 + h // 2 - 34, x0 + w // 2 + 42, y0 + h // 2 + 50], outline=(230, 248, 234), width=3)
        d.rectangle([x0 + 22, y0 + h - 48, x0 + w - 22, y0 + h - 14], fill=(238, 244, 250))
        ft, _ = _fit(d, 'JUVENIA SPORT TV  ·  CALCIO & PADEL', 'DejaVuSans-Bold.ttf', w - 64, 22, 26)
        d.text((x0 + 34, y0 + h - 42), 'JUVENIA SPORT TV  ·  CALCIO & PADEL', font=ft, fill=(20, 38, 68))
    else:
        for i, (col, pct) in enumerate([((56, 189, 248), 0.72), ((52, 211, 153), 0.88), ((251, 191, 36), 0.64), ((248, 113, 113), 0.92)]):
            bx = x0 + 34 + i * ((w - 68) // 4)
            bw = (w - 110) // 4
            bh = int((h - 150) * pct)
            d.rounded_rectangle([bx, y0 + h - 66 - bh, bx + bw, y0 + h - 66], radius=8, fill=col)
        ft, _ = _fit(d, 'TRAINING ZONE  ·  FUNCTIONAL & CARDIO', 'DejaVuSans-Bold.ttf', w - 64, 22, 26)
        d.text((x0 + 34, y0 + h - 44), 'TRAINING ZONE  ·  FUNCTIONAL & CARDIO', font=ft, fill=(210, 242, 238))
    _grain(im, x0, y0, w, h, 720 + variant, amp=1.8)


def fridge_drinks(im, x0, y0, w, h):
    """Glass-front chilled beverage fridge display facing the bar tables (stocked colorful rows!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    # Cool chilled white interior glow
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(228, 238, 244))
    # Header bar
    hh = int(h * 0.11)
    d.rectangle([x0, y0, x0 + w - 1, y0 + hh], fill=(22, 92, 162))
    fh, (l1, t1, r1, b1) = _fit(d, 'FRESH DRINKS', 'DejaVuSans-Bold.ttf', int(w * 0.82), int(hh * 0.62), 60)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + (hh - (b1 - t1)) // 2 - t1), 'FRESH DRINKS', font=fh, fill=(246, 252, 255))

    shelves = 5
    sh_h = (h - hh - 24) // shelves
    row_palettes = [
        [(96, 178, 232), (128, 202, 242), (72, 152, 218)],   # mineral water
        [(242, 152, 42), (248, 198, 52), (228, 118, 36)],    # citrus / orange sports drinks
        [(52, 168, 96),  (74, 194, 116), (38, 142, 78)],     # green isotonic / iced tea
        [(208, 44, 58),  (184, 34, 48),  (226, 72, 82)],     # red berry / cola
        [(234, 218, 184),(188, 134, 78), (94, 158, 212)],    # protein shakes & juices
    ]
    for s in range(shelves):
        sy_bot = y0 + hh + (s + 1) * sh_h
        # Metal shelf lip
        d.rectangle([x0 + 8, sy_bot - 9, x0 + w - 9, sy_bot], fill=(166, 176, 184))
        d.rectangle([x0 + 8, sy_bot - 12, x0 + w - 9, sy_bot - 9], fill=(244, 248, 252))
        n_bot = 8
        bw = (w - 44) // n_bot
        pal = row_palettes[s]
        for b in range(n_bot):
            bx0 = x0 + 22 + b * bw + 4
            bx1 = bx0 + bw - 8
            bh = int(sh_h * (0.70 if s < 3 else 0.62))
            by0 = sy_bot - 12 - bh
            col = pal[b % len(pal)]
            # Bottle body + cap + white label band
            d.rounded_rectangle([bx0, by0 + 14, bx1, sy_bot - 12], radius=8, fill=col, outline=(60, 72, 82), width=2)
            d.rectangle([bx0 + (bx1 - bx0) // 3, by0 + 2, bx1 - (bx1 - bx0) // 3, by0 + 16], fill=(242, 246, 250))
            d.rectangle([bx0 + 2, by0 + int(bh * 0.42), bx1 - 2, by0 + int(bh * 0.66)], fill=(248, 250, 252))
            # Vertical glass highlight
            d.rectangle([bx0 + 4, by0 + 18, bx0 + 8, sy_bot - 18], fill=(255, 255, 255))
    # Subtle glass reflection diagonal
    d.polygon([(x0 + int(w * 0.12), y0 + hh), (x0 + int(w * 0.24), y0 + hh), (x0 + int(w * 0.06), y0 + h), (x0, y0 + h)], fill=(242, 248, 252))
    _grain(im, x0, y0, w, h, 730, amp=1.6)


def crosswalk_sign(im, x0, y0, w, h):
    """Official Italian blue square pedestrian crossing road sign (Via Ischia di Castro)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(22, 86, 168))
    d.rectangle([x0 + 12, y0 + 12, x0 + w - 13, y0 + h - 13], outline=(244, 246, 248), width=7)
    cx = x0 + w // 2
    tri = [(cx, y0 + int(h * 0.14)), (x0 + int(w * 0.14), y0 + int(h * 0.85)), (x0 + int(w * 0.86), y0 + int(h * 0.85))]
    d.polygon(tri, fill=(246, 248, 250))
    # Zebra bars
    for i in range(5):
        bx = x0 + int(w * (0.24 + i * 0.115))
        d.rectangle([bx, y0 + int(h * 0.72), bx + int(w * 0.065), y0 + int(h * 0.81)], fill=(24, 28, 34))
    # Walking figure
    d.ellipse([cx - 14, y0 + int(h * 0.34), cx + 14, y0 + int(h * 0.42)], fill=(24, 28, 34))
    d.line([(cx, y0 + int(h * 0.42)), (cx - 4, y0 + int(h * 0.58))], fill=(24, 28, 34), width=14)
    d.line([(cx - 4, y0 + int(h * 0.58)), (cx - 24, y0 + int(h * 0.71))], fill=(24, 28, 34), width=11)
    d.line([(cx - 4, y0 + int(h * 0.58)), (cx + 22, y0 + int(h * 0.71))], fill=(24, 28, 34), width=11)
    d.line([(cx, y0 + int(h * 0.47)), (cx - 24, y0 + int(h * 0.55))], fill=(24, 28, 34), width=9)
    d.line([(cx, y0 + int(h * 0.47)), (cx + 24, y0 + int(h * 0.54))], fill=(24, 28, 34), width=9)
    _grain(im, x0, y0, w, h, 740, amp=1.8)


def parking_sign(im, x0, y0, w, h):
    """Parking lot entrance sign: 'P · PARCHEGGIO JUVENIA'."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(24, 88, 166))
    d.rectangle([x0 + 10, y0 + 10, x0 + w - 11, y0 + h - 11], outline=(244, 248, 252), width=5)
    f1, (l1, t1, r1, b1) = _fit(d, 'P', 'DejaVuSans-Bold.ttf', int(w * 0.48), int(h * 0.52), 180)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + int(h * 0.10) - t1), 'P', font=f1, fill=(252, 254, 255))
    f2, (l2, t2, r2, b2) = _fit(d, 'JUVENIA', 'DejaVuSans-Bold.ttf', int(w * 0.80), int(h * 0.20), 60)
    d.text((x0 + (w - (r2 - l2)) // 2 - l2, y0 + int(h * 0.70) - t2), 'JUVENIA', font=f2, fill=(214, 234, 252))
    _grain(im, x0, y0, w, h, 741, amp=1.8)


def window_decal(im, x0, y0, w, h):
    """Playful '#juveniafriends' magenta-coral sticker badge (exact Photo 9 window detail!)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=(182, 46, 98))
    d.rounded_rectangle([x0 + 12, y0 + 12, x0 + w - 13, y0 + h - 13], radius=24, fill=(198, 58, 108), outline=(252, 244, 246), width=5)
    f1, (l1, t1, r1, b1) = _fit(d, '#juveniafriends', 'DejaVuSans-BoldOblique.ttf', int(w * 0.86), int(h * 0.56), 92)
    d.text((x0 + (w - (r1 - l1)) // 2 - l1, y0 + (h - (b1 - t1)) // 2 - t1), '#juveniafriends', font=f1, fill=(255, 252, 254))
    _grain(im, x0, y0, w, h, 742, amp=1.8)


SIGNS = {
    # Row 0 (y = 0..560): Hero Juvenia Bar Counter Front (1240 x 540) + Entrance Fascia (792 x 260) + Decal (792 x 260)
    'bar_juvenia_front': (bar_juvenia_front, (0,    0,    1240, 540)),
    'entrance_fascia':   (entrance_fascia,   (1252, 0,    796,  260)),
    'window_decal':      (window_decal,      (1252, 272,  796,  268)),
    # Row 1 (y = 556..1060): Fridge Drinks (540 x 720) + Spogliatoio Donne + Spogliatoio Uomini + Reception
    'fridge_drinks':     (fridge_drinks,     (0,    556,  540,  720)),
    'spogliatoio_donne': (lambda im, x, y, w, h: locker_sign(im, x, y, w, h, 'SPOGLIATOIO DONNE', 'WOMEN · LOCKER ROOM', (196, 62, 108)), (556, 556, 736, 228)),
    'spogliatoio_uomini':(lambda im, x, y, w, h: locker_sign(im, x, y, w, h, 'SPOGLIATOIO UOMINI', 'MEN · LOCKER ROOM', (24, 98, 168)),  (556, 800, 736, 228)),
    'reception_sign':    (lambda im, x, y, w, h: locker_sign(im, x, y, w, h, 'RECEPTION', 'JUVENIA SPORT & FITNESS', (20, 118, 114)),     (1308, 556, 740, 228)),
    'sala_pesi_sign':    (lambda im, x, y, w, h: locker_sign(im, x, y, w, h, 'SALA PESI', 'CARDIO · FITNESS · FUNCTIONAL', (214, 116, 26)), (1308, 800, 740, 228)),
    # Row 2 (y = 1048..1540): Gym Beam Banners + TV Screens
    'gym_banner_1':      (lambda im, x, y, w, h: gym_banner(im, x, y, w, h, 'JUVENIA', 'PERFORMANCE & WELLNESS', (22, 52, 98), (248, 250, 255), (244, 196, 56), 750), (556,  1048, 736, 240)),
    'gym_banner_2':      (lambda im, x, y, w, h: gym_banner(im, x, y, w, h, 'SPARTACUS 980', 'STRENGTH · MOBILITY · PRO', (28, 32, 38), (248, 248, 246), (22, 148, 142), 751), (1308, 1048, 740, 240)),
    # Row 3 (y = 1300..2040): TV Screens + Road Signs
    'tv_screen_1':       (lambda im, x, y, w, h: tv_screen(im, x, y, w, h, 0), (0,    1304, 680, 420)),
    'tv_screen_2':       (lambda im, x, y, w, h: tv_screen(im, x, y, w, h, 1), (696,  1304, 680, 420)),
    'crosswalk_sign':    (crosswalk_sign,                                      (1392, 1304, 320, 320)),
    'parking_sign':      (parking_sign,                                        (1728, 1304, 320, 320)),
    'padel_sign':        (lambda im, x, y, w, h: gym_banner(im, x, y, w, h, 'JUVENIA PADEL', '5 CAMPI PANORAMICI', (22, 74, 152), (250, 252, 255), (96, 214, 136), 752), (0, 1744, 1020, 288)),
    'calcio_sign':       (lambda im, x, y, w, h: gym_banner(im, x, y, w, h, 'CAMPI DA CALCIO', 'ERBA SINTETICA · TORNEI', (20, 96, 52), (250, 252, 250), (244, 206, 62), 753), (1036, 1744, 1012, 288)),
}


def build():
    from PIL import Image, ImageFilter
    im = Image.new('RGB', (W, H), (24, 78, 86))
    rects = {}
    for name, (fn, (x, y, w, h)) in SIGNS.items():
        fn(im, x, y, w, h)
        pad = 1.5
        rects[name] = [(x + pad) / W, 1 - (y + h - pad) / H, (x + w - pad) / W, 1 - (y + pad) / H]
    im = im.filter(ImageFilter.SMOOTH)
    os.makedirs(WEB, exist_ok=True)
    os.makedirs(PUB, exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    im.save(os.path.join(WEB, 'signs_juvenia_c.png'))
    im.save(os.path.join(PUB, 'signs_juvenia_c.png'))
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
