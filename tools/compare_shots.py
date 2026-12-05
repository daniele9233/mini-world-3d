# Pixel comparison of two folders of screenshots (same names): mean difference, share of changed pixels, and a heat map
# of where they changed. Used to prove that a portion did not touch the approved piazza.
#   python tools/compare_shots.py before_dir after_dir [out_dir] [--noise noise_dir]
import sys, os
import numpy as np
from PIL import Image
a = [x for x in sys.argv[1:] if not x.startswith('--')]; noise = sys.argv[sys.argv.index('--noise') + 1] if '--noise' in sys.argv else None
if noise: a.remove(noise)
A, B = a[0], a[1]; out = a[2] if len(a) > 2 else None
if out: os.makedirs(out, exist_ok=True)
def load(p): return np.asarray(Image.open(p).convert('RGB'), np.float32)
def stats(x, y):
    d = np.abs(x - y).max(2); return d.mean(), (d > 12).mean() * 100, d
rows = []
for n in sorted(os.listdir(A)):
    if not n.endswith('.jpg') or not os.path.exists(os.path.join(B, n)): continue
    m, share, d = stats(load(os.path.join(A, n)), load(os.path.join(B, n))); nz = ''
    if noise and os.path.exists(os.path.join(noise, n)): nm, ns, _ = stats(load(os.path.join(A, n)), load(os.path.join(noise, n))); nz = f'   (noise between two runs before: {nm:5.2f} / {ns:5.2f} %)'
    rows.append((n, m, share)); print(f'{n:18s} mean |diff| {m:5.2f}   changed pixels {share:5.2f} %{nz}')
    if out and share > .5:
        h = np.clip(d / 60, 0, 1); img = load(os.path.join(B, n)) * .35; img[..., 0] += h * 255 * .9; img[..., 1] += h * 40
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(out, n.replace('.jpg', '_diff.jpg')), quality=88)
