# -*- coding: utf-8 -*-
"""Generate crisp procedural PBR textures (albedo, normal, metallic-roughness, avionics) for the 10/10 Our Little World aircraft."""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'blender', 'cache', 'plane_tex')
os.makedirs(OUT, exist_ok=True)


def _font(size: int, bold: bool = True):
    candidates = [
        'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf',
        'C:/Windows/Fonts/seguisb.ttf',
        'C:/Windows/Fonts/georgia.ttf',
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _height_to_normal(h: np.ndarray, strength: float = 2.6) -> Image.Image:
    """Convert float heightmap [0..1] to OpenGL tangent-space normal map."""
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5 * strength
    nx = -gx
    ny = gy
    nz = np.ones_like(h)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    rgb = np.stack([(nx * inv * 0.5 + 0.5), (ny * inv * 0.5 + 0.5), (nz * inv * 0.5 + 0.5)], axis=-1)
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), 'RGB')


def make_airframe_sheet():
    """2048x2048 sheet for fuselage + tail fin: U = longitudinal (0=tail, 1=nose), V = vertical/circumferential."""
    W = H = 2048
    rng = np.random.default_rng(42)

    # Subtle micro-noise for hand-rubbed aircraft lacquer & brushed aluminum
    noise_lo = Image.fromarray((rng.uniform(0.45, 0.55, (128, 128)) * 255).astype(np.uint8), 'L').resize((W, H), Image.BICUBIC)
    noise_hi = Image.fromarray((rng.uniform(0.42, 0.58, (512, 512)) * 255).astype(np.uint8), 'L').resize((W, H), Image.BILINEAR)
    n_lo = np.asarray(noise_lo, dtype=np.float32) / 255.0 - 0.5
    n_hi = np.asarray(noise_hi, dtype=np.float32) / 255.0 - 0.5

    # Base warm Italian champagne-ivory lacquer (#ebe2d2 — rich tonal headroom in bright sun, never clips white)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 0.89 + n_lo * 0.035 + n_hi * 0.018
    base[..., 1] = 0.855 + n_lo * 0.035 + n_hi * 0.018
    base[..., 2] = 0.795 + n_lo * 0.030 + n_hi * 0.018

    # Heightmap for panel seams & rivets (0.5 neutral)
    hmap = np.full((H, W), 0.5, dtype=np.float32) + n_hi * 0.018
    rough = np.full((H, W), 0.24, dtype=np.float32) + n_lo * 0.05 + n_hi * 0.025
    metal = np.full((H, W), 0.16, dtype=np.float32)

    # Panel grid seams (circumferential bulkheads + longitudinal stringer joints)
    img_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8))
    dh = ImageDraw.Draw(img_h)
    img_ao = Image.new('L', (W, H), 255)
    dao = ImageDraw.Draw(img_ao)

    # Vertical (longitudinal station) panel seams every ~160 px
    stations = [120, 280, 440, 600, 780, 960, 1140, 1320, 1500, 1680, 1840]
    for sx in stations:
        dh.line([(sx, 0), (sx, H)], fill=52, width=4)
        dao.line([(sx, 0), (sx, H)], fill=176, width=5)
        # Double row of tiny flush rivets along each bulkhead seam
        for ry in range(16, H, 22):
            dh.ellipse([sx - 11, ry - 2, sx - 6, ry + 2], fill=92)
            dh.ellipse([sx + 6, ry - 2, sx + 11, ry + 2], fill=92)
            dao.ellipse([sx - 11, ry - 2, sx - 6, ry + 2], fill=215)
            dao.ellipse([sx + 6, ry - 2, sx + 11, ry + 2], fill=215)

    # Horizontal (stringer) panel seams
    stringers = [220, 480, 760, 1024, 1288, 1568, 1828]
    for sy in stringers:
        dh.line([(0, sy), (W, sy)], fill=58, width=3)
        dao.line([(0, sy), (W, sy)], fill=185, width=4)
        for rx in range(20, W, 26):
            dh.ellipse([rx - 2, sy - 9, rx + 2, sy - 5], fill=110)
            dh.ellipse([rx - 2, sy + 5, rx + 2, sy + 9], fill=110)

    # Inspection hatches & cabin access door outlines
    hatches = [(340, 860, 420, 950), (1540, 820, 1640, 930), (1540, 1120, 1640, 1230), (660, 1140, 750, 1250)]
    for x0, y0, x1, y1 in hatches:
        dh.rounded_rectangle([x0, y0, x1, y1], radius=10, outline=55, width=4)
        dao.rounded_rectangle([x0, y0, x1, y1], radius=10, outline=192, width=5)

    img_h = img_h.filter(ImageFilter.GaussianBlur(radius=0.7))
    img_ao = img_ao.filter(ImageFilter.GaussianBlur(radius=1.1))

    ao_arr = np.asarray(img_ao, dtype=np.float32) / 255.0
    hmap = np.asarray(img_h, dtype=np.float32) / 255.0

    # Apply subtle AO darkening to base paint
    base *= ao_arr[..., None]
    rough = np.clip(rough + (1.0 - ao_arr) * 0.35, 0.14, 0.85)

    col_img = Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), 'RGB')
    dc = ImageDraw.Draw(col_img)

    # Subtle registration stencil 'I-GIOIA' in deep Venetian burgundy for aft fuselage UV zone (kept clean & crisp)
    # (We also place a dedicated clean decal UV island on the fuselage flanks, so leave the base sheet seamless!)
    norm_img = _height_to_normal(hmap, strength=3.0)

    # glTF MetallicRoughness: R=AO, G=Roughness, B=Metallic
    mr = np.stack([ao_arr, rough, metal], axis=-1)
    mr_img = Image.fromarray(np.clip(mr * 255, 0, 255).astype(np.uint8), 'RGB')

    col_img.save(os.path.join(OUT, 'airframe_c.png'))
    norm_img.save(os.path.join(OUT, 'airframe_n.png'))
    mr_img.save(os.path.join(OUT, 'airframe_mr.png'))


def make_wing_sheet():
    """2048x2048 wing & stabilizer sheet: riveted ribs, spar lines, subtle oil streaks, NO STEP zone."""
    W = H = 2048
    rng = np.random.default_rng(77)
    n_lo = np.asarray(Image.fromarray((rng.uniform(0.45, 0.55, (128, 128)) * 255).astype(np.uint8), 'L').resize((W, H), Image.BICUBIC), dtype=np.float32) / 255.0 - 0.5
    n_hi = np.asarray(Image.fromarray((rng.uniform(0.44, 0.56, (512, 512)) * 255).astype(np.uint8), 'L').resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0 - 0.5

    base = np.zeros((H, W, 3), dtype=np.float32)
    base[..., 0] = 0.885 + n_lo * 0.035 + n_hi * 0.018
    base[..., 1] = 0.850 + n_lo * 0.035 + n_hi * 0.018
    base[..., 2] = 0.790 + n_lo * 0.030 + n_hi * 0.018

    img_h = Image.new('L', (W, H), 128)
    dh = ImageDraw.Draw(img_h)
    img_ao = Image.new('L', (W, H), 255)
    dao = ImageDraw.Draw(img_ao)
    rough = np.full((H, W), 0.25, dtype=np.float32) + n_lo * 0.045
    metal = np.full((H, W), 0.18, dtype=np.float32)

    # Spanwise spar & control-surface hinge seams (crisp readable mechanical break lines!)
    for sy, w_s, ao_v in ((260, 4, 165), (620, 4, 165), (1024, 5, 145), (1460, 5, 140), (1780, 4, 160)):
        dh.line([(0, sy), (W, sy)], fill=48, width=w_s)
        dao.line([(0, sy), (W, sy)], fill=ao_v, width=w_s + 2)
        for rx in range(16, W, 24):
            dh.ellipse([rx - 2, sy - 10, rx + 2, sy - 6], fill=92)
            dh.ellipse([rx - 2, sy + 6, rx + 2, sy + 10], fill=92)
            dao.ellipse([rx - 2, sy - 10, rx + 2, sy - 6], fill=212)
            dao.ellipse([rx - 2, sy + 6, rx + 2, sy + 10], fill=212)

    # Chordwise rib lines (vertical lines along V)
    for sx in range(140, W, 180):
        dh.line([(sx, 0), (sx, H)], fill=62, width=3)
        dao.line([(sx, 0), (sx, H)], fill=185, width=4)
        for ry in range(16, H, 26):
            dh.ellipse([sx - 8, ry - 2, sx - 4, ry + 2], fill=108)
            dh.ellipse([sx + 4, ry - 2, sx + 8, ry + 2], fill=108)

    # Fuel filler inspection rings
    for fx, fy in ((520, 440), (1520, 440)):
        dh.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], outline=52, width=4)
        dao.ellipse([fx - 34, fy - 34, fx + 34, fy + 34], outline=186, width=5)

    img_h = img_h.filter(ImageFilter.GaussianBlur(radius=0.7))
    img_ao = img_ao.filter(ImageFilter.GaussianBlur(radius=1.0))
    ao_arr = np.asarray(img_ao, dtype=np.float32) / 255.0
    hmap = np.asarray(img_h, dtype=np.float32) / 255.0

    base *= ao_arr[..., None]
    rough = np.clip(rough + (1.0 - ao_arr) * 0.32, 0.16, 0.85)

    col_img = Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), 'RGB')
    norm_img = _height_to_normal(hmap, strength=2.8)
    mr = np.stack([ao_arr, rough, metal], axis=-1)
    mr_img = Image.fromarray(np.clip(mr * 255, 0, 255).astype(np.uint8), 'RGB')

    col_img.save(os.path.join(OUT, 'wing_c.png'))
    norm_img.save(os.path.join(OUT, 'wing_n.png'))
    mr_img.save(os.path.join(OUT, 'wing_mr.png'))


def make_livery_decal():
    """Crisp transparent-style painted registration & Italian crest strip ('I-GIOIA')."""
    W, H = 1024, 256
    img = Image.new('RGB', (W, H), (242, 236, 224))
    d = ImageDraw.Draw(img)

    # Subtle burgundy & gold pinstripe band
    d.rectangle([0, 0, W, 28], fill=(116, 26, 38))
    d.rectangle([0, 32, W, 44], fill=(206, 158, 78))
    d.rectangle([0, H - 16, W, H], fill=(116, 26, 38))

    # Italian tricolore small shield left
    d.rectangle([44, 84, 72, 178], fill=(28, 126, 66))
    d.rectangle([72, 84, 100, 178], fill=(246, 242, 234))
    d.rectangle([100, 84, 128, 178], fill=(192, 34, 46))
    d.rectangle([42, 82, 130, 180], outline=(188, 146, 70), width=4)

    f = _font(112, bold=True)
    d.text((168, 66), 'I - GIOIA', fill=(108, 22, 34), font=f)
    img.save(os.path.join(OUT, 'decal_reg_c.png'))


def make_avionics_panel():
    """Glowing glass cockpit PFD/MFD + analog instruments for cockpit interior."""
    W, H = 1024, 512
    img = Image.new('RGB', (W, H), (22, 24, 28))
    d = ImageDraw.Draw(img)

    # Left PFD (artificial horizon: sky blue over earth amber)
    d.rounded_rectangle([40, 56, 440, 420], radius=16, fill=(14, 18, 24), outline=(72, 78, 86), width=6)
    d.rectangle([58, 74, 422, 238], fill=(34, 118, 198))
    d.rectangle([58, 238, 422, 402], fill=(142, 92, 42))
    d.line([(58, 238), (422, 238)], fill=(255, 255, 255), width=3)
    # Pitch ladder & flight director chevron
    for dy in (-90, -50, 50, 90):
        d.line([(180, 238 + dy), (300, 238 + dy)], fill=(235, 245, 255), width=2)
    d.polygon([(240, 238), (195, 260), (210, 260), (240, 246), (270, 260), (285, 260)], fill=(255, 210, 45))
    # Airspeed & altitude tapes
    d.rectangle([58, 74, 118, 402], fill=(12, 18, 24))
    d.rectangle([362, 74, 422, 402], fill=(12, 18, 24))
    for y in range(92, 390, 28):
        d.line([(104, y), (118, y)], fill=(190, 235, 255), width=2)
        d.line([(362, y), (376, y)], fill=(190, 235, 255), width=2)

    # Right MFD (moving map with glowing magenta route arc & compass rose)
    d.rounded_rectangle([584, 56, 984, 420], radius=16, fill=(10, 18, 28), outline=(72, 78, 86), width=6)
    d.ellipse([664, 116, 904, 356], outline=(52, 152, 192), width=3)
    d.ellipse([714, 166, 854, 306], outline=(34, 102, 134), width=2)
    d.line([(784, 116), (784, 356)], fill=(38, 92, 120), width=2)
    d.line([(664, 236), (904, 236)], fill=(38, 92, 120), width=2)
    d.line([(720, 340), (784, 236), (860, 136)], fill=(255, 86, 210), width=5)
    d.polygon([(784, 216), (772, 248), (784, 240), (796, 248)], fill=(255, 255, 255))

    # Center backup analog dials with warm amber glow
    for cy in (136, 256, 376):
        d.ellipse([470, cy - 42, 554, cy + 42], fill=(16, 20, 22), outline=(176, 140, 74), width=4)
        d.line([(512, cy), (540, cy - 18)], fill=(255, 190, 72), width=3)
        d.ellipse([506, cy - 6, 518, cy + 6], fill=(210, 170, 90))

    img.save(os.path.join(OUT, 'avionics_c.png'))


if __name__ == '__main__':
    make_airframe_sheet()
    make_wing_sheet()
    make_livery_decal()
    make_avionics_panel()
    print('Generated plane PBR textures in:', OUT)
