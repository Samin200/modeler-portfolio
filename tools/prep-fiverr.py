"""Prepare the model art used by tools/build-fiverr.py.

Each render is a Blender studio shot on a grey floor. Two cheap passes make it
sit on the navy plate:

* floorblend  — neutral mid-grey (floor, grid, cast shadow) is pushed to navy,
                while saturated paint and dark vehicle bodies are left alone.
                This is what keeps the black limousine and the white pickup
                intact, which a colour key cannot do.
* soft edges  — the outer band fades to nothing, so the rendered floor never
                shows up as a rectangle against the AI plate.

Run:  python3 tools/prep-fiverr.py
"""
from PIL import Image, ImageFilter
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'assets/work')
OUT = os.path.join(ROOT, 'assets/fiverr')
NAVY = (8, 15, 30)


def floorblend(im, lum_max=112, sat_max=16, strength=0.94, smooth=13):
    """Collapse neutral grey toward navy; leave colour and dark mass alone."""
    im = im.convert('RGB')
    w, h = im.size
    sm = im.filter(ImageFilter.MedianFilter(smooth))   # kills the 1px grid
    ip, sp = im.load(), sm.load()
    out = Image.new('RGB', (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = sp[x, y]
            lum = (r + g + b) / 3
            sat = max(r, g, b) - min(r, g, b)
            R, G, B = ip[x, y]
            if sat <= sat_max and lum <= lum_max:
                k = min(1.0, strength * min(1.0, (lum_max - lum) / 38.0 + 0.25))
                op[x, y] = (int(R * (1 - k) + NAVY[0] * k),
                            int(G * (1 - k) + NAVY[1] * k),
                            int(B * (1 - k) + NAVY[2] * k))
            else:
                op[x, y] = (R, G, B)
    return out


def feathered(rgb, inset=140):
    """Alpha that fades the outer band to zero."""
    w, h = rgb.size
    a = Image.new('L', (w, h), 255)
    ap = a.load()
    for y in range(h):
        for x in range(w):
            dx = min(x, w - 1 - x) / inset
            dy = min(y, h - 1 - y) / inset
            ap[x, y] = int(255 * max(0.0, min(1.0, min(dx, dy, 1.0))))
    rgba = rgb.convert('RGBA')
    rgba.putalpha(a.filter(ImageFilter.GaussianBlur(inset * 0.16)))
    return rgba


# ---------------------------------------------------------------- vehicles ---
v = Image.open(os.path.join(WORK, 'street-amp-off-road-pack-3.jpg')).convert('RGB')
w, h = v.size
v = v.crop((int(w * .03), int(h * .13), int(w * .97), int(h * .97)))
floorblend(v, lum_max=104, sat_max=20, strength=0.92, smooth=9).save(
    os.path.join(OUT, 'm-vehicles.jpg'), 'JPEG', quality=96)
print('m-vehicles.jpg')

# ------------------------------------------------------------------- props ---
# The chair collection sits on a white display plinth with a cyan trim: key the
# dull blue-grey studio wall away and keep the plinth as a floating stage.
src = Image.open(os.path.join(WORK, 'chair-collection-1.jpg')).convert('RGB').crop((28, 150, 1000, 612))
w, h = src.size
sm = src.filter(ImageFilter.MedianFilter(9))
ip, sp = src.load(), sm.load()
out = Image.new('RGBA', (w, h))
op = out.load()
for y in range(h):
    for x in range(w):
        r, g, b = sp[x, y]
        lum = (r + g + b) / 3
        sat = max(r, g, b) - min(r, g, b)
        if sat <= 34 and lum <= 140 and b >= r:        # wall + grid
            op[x, y] = (0, 0, 0, 0)
        else:
            op[x, y] = ip[x, y] + (255,)
a = out.getchannel('A').filter(ImageFilter.GaussianBlur(1.0))
ap = a.load()
for y in range(h):
    for x in range(w):
        dx = min(x, w - 1 - x) / 55.0
        dy = (h - 1 - y) / 45.0
        k = max(0.0, min(1.0, min(dx, dy) if y > h * .5 else dx))
        if k < 1.0:
            ap[x, y] = int(ap[x, y] * k)
out.putalpha(a)
bb = a.getbbox()
out = out.crop(bb)
W, H = out.size
out = out.crop((0, 0, int(W * 0.945), H))              # trim the clipped 6th chair
out.convert('RGB').save(os.path.join(OUT, 'm-props.jpg'), 'JPEG', quality=96)
print('m-props.jpg', out.size)

# -------------------------------------------------------------- characters ---
# Already keyed off a flat #3F3F3F backdrop; just lift it so it reads at 300px.
a = Image.open(os.path.join(OUT, 'cut-animals.png')).convert('RGBA')
bb = a.getchannel('A').getbbox()
a = a.crop(bb)
rgb = a.convert('RGB')
from PIL import ImageEnhance
rgb = ImageEnhance.Brightness(rgb).enhance(1.16)
rgb = ImageEnhance.Contrast(rgb).enhance(1.10)
rgb = ImageEnhance.Color(rgb).enhance(1.14)
rgb = rgb.convert('RGBA')
rgb.putalpha(a.getchannel('A'))
rgb.save(os.path.join(OUT, 'm-animals.png'))
print('m-animals.png', rgb.size)
