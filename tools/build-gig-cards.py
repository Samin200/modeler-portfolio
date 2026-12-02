"""Gig thumbnails: AI-relit studio plates, full-bleed, type on top.

Every card is 1280x769 and follows one template: the image fills the frame
edge to edge, an ice-white scrim lifts the lower band, and the headline sits
bottom-left. The subject is always the user's own render, re-lit by the image
model -- never a redraw.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
W, H = 1280, 769

INK = (7, 30, 56)
ACC = (0, 104, 154)


def cover(img, w, h, tx=.5, ty=.5):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + .5), int(ih * s + .5)
    img = img.resize((nw, nh), Image.LANCZOS)
    return img.crop((int((nw - w) * tx), int((nh - h) * ty),
                     int((nw - w) * tx) + w, int((nh - h) * ty) + h))


def fit_extend(img, w, h):
    """Full-height model group, flanks filled by stretching each edge column.

    The AI plate is square, so a 16:9 crop would either shrink the animals or
    cut them. Instead the group is scaled to the frame height and each flank is
    filled by repeating the panel's own outermost column outward -- an exact
    per-row match, so the vertical gradient continues seamlessly. Safe because
    the group never touches the left or right edge.
    """
    iw, ih = img.size
    s = h / ih
    fg = img.resize((int(iw * s + .5), int(ih * s + .5)), Image.LANCZOS).convert('RGBA')
    fw, fh = fg.size
    left = (w - fw) // 2
    y0 = (h - fh) // 2

    canvas = Image.new('RGBA', (w, h))
    canvas.alpha_composite(fg, (left, y0))

    px, cp = fg.load(), canvas.load()
    for y in range(fh):
        lc, rc = px[0, y], px[fw - 1, y]
        for x in range(left):
            cp[x, y + y0] = lc
        for x in range(left + fw, w):
            cp[x, y + y0] = rc

    return canvas.convert('RGB')


def scrim(base, top=.62, peak=232):
    """Ice-white ramp across the lower band so navy type always reads."""
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    px = lay.load()
    w, h = base.size
    y0 = int(h * top)
    for y in range(y0, h):
        t = (y - y0) / max(1, h - y0)
        a = int(peak * (min(1.0, t) ** 1.15))
        for x in range(w):
            px[x, y] = (236, 249, 255, a)
    return Image.alpha_composite(base, lay)


def headline(base, lead, rest, size=96):
    f = ImageFont.truetype(FONT % 'Bold', size)
    d = ImageDraw.Draw(base)
    x, y = 68, H - 132
    d.text((x, y), lead, font=f, fill=ACC)
    x += d.textlength(lead, font=f) + d.textlength(' ', font=f)
    d.text((x, y), rest, font=f, fill=INK)


def kicker(base, text, x=70, y=54):
    f = ImageFont.truetype('/tmp/ogfonts/PlexMono-Medium.ttf', 21)
    d = ImageDraw.Draw(base)
    d.text((x, y), text, font=f, fill=INK)


def card(src, lead, rest, kick, tx=.5, ty=.5, size=96, out='card.jpg', extend=0):
    b = Image.open(src).convert('RGB')
    if extend:
        b = fit_extend(b, W, H)
        canvas = Image.open(os.path.join(ROOT, 'assets/art/fiverr-bright.jpg')).convert('RGB')
        canvas = cover(canvas, W, H).convert('RGBA')
        canvas.alpha_composite(b.convert('RGBA'), (0, int(H * .02)))
        b = canvas
    else:
        b = cover(b, W, H, tx, ty).convert('RGBA')
    b = scrim(b, .62, 232)
    kicker(b, kick)
    headline(b, lead, rest, size)
    b.convert('RGB').save(os.path.join(OUT, out), quality=92)
    print(out)


if __name__ == '__main__':
    card(os.path.join(OUT, 'ai1-van.jpg'), 'ROBLOX', 'VEHICLES',
         'BUILT FROM A CLIENT PHOTO', ty=.52, out='shot-vehicles.jpg')
    card(os.path.join(OUT, 'ai2-animals.jpg'), 'VOXEL', 'CHARACTERS',
         'ANIMAL PACK / 8 SPECIES', out='shot-characters.jpg', extend=True)
    card(os.path.join(OUT, 'ai3-chairs.jpg'), 'ROBLOX', 'PROPS',
         'CHAIR COLLECTION', ty=.44, out='shot-props.jpg')
