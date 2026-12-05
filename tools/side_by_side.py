# Side-by-side sheet: a game screenshot next to a reference photo, same height, with a caption under each.
# The references stay on this PC: the sheets are for Daniele only (never used as textures, never published).
#   python tools/side_by_side.py out.jpg game.jpg "caption" ref.webp "caption" [more image/caption pairs]
import sys
from PIL import Image, ImageDraw, ImageFont
import matplotlib, os
a = sys.argv[1:]; out = a[0]; pairs = list(zip(a[1::2], a[2::2])); H = 620; pad = 14; cap = 44
font = ImageFont.truetype(os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf', 'DejaVuSans.ttf'), 22)
ims = []
for p, c in pairs:
    im = Image.open(p).convert('RGB'); w = round(im.width * H / im.height); ims.append((im.resize((w, H), Image.LANCZOS), c))
W = sum(i.width for i, _ in ims) + pad * (len(ims) + 1); sheet = Image.new('RGB', (W, H + cap + pad * 2), (24, 24, 26)); d = ImageDraw.Draw(sheet); x = pad
for im, c in ims:
    sheet.paste(im, (x, pad)); d.text((x + 4, pad + H + 9), c, font=font, fill=(230, 228, 222)); x += im.width + pad
sheet.save(out, quality=90); print(out, sheet.size)
