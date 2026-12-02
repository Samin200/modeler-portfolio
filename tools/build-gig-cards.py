"""Gig thumbnails: AI-relit studio plates, full-bleed, type on top.

One template across every card: image to the frame edge, a soft ice ramp at
the bottom for type, the Saitrexx mark top-right, headline bottom-left.

Subjects are the user's own renders, re-lit by the image model -- never
redrawn. DMCA-sensitive marks (VW badge, number plate) are removed first.
"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
MONO = '/tmp/ogfonts/PlexMono-%s.ttf'
LOGO = os.path.join(ROOT, 'assets/logo.png')

W, H = 1280, 769

INK = (6, 26, 48)        # navy, dark enough to hold on the light plate
ACC = (0, 92, 138)       # deeper blue so the accent word never fades out
WHITE = (236, 249, 255)


def cover(img, w, h, tx=.5, ty=.5):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + .5), int(ih * s + .5)
    img = img.resize((nw, nh), Image.LANCZOS)
    l, t = int((nw - w) * tx), int((nh - h) * ty)
    return img.crop((l, t, l + w, t + h))


def fit_extend_v(img, w, h):
    """Fit the full width, then extend top/bottom from their own rows."""
    iw, ih = img.size
    s = w / iw
    fg = img.resize((w, int(ih * s + .5)), Image.LANCZOS).convert('RGB')
    fw, fh = fg.size
    canvas = Image.new('RGB', (w, h))
    src, dst = fg.load(), canvas.load()
    top = (h - fh) // 2
    bottom = h - top - fh
    for x in range(w):
        c_top, c_bot = src[x, 0], src[x, fh - 1]
        for y in range(top):
            dst[x, y] = c_top
        for y in range(fh):
            dst[x, y + top] = src[x, y]
        for y in range(bottom):
            dst[x, y + top + fh] = c_bot
    return canvas


def fit_extend_h(img, w, h):
    """Fit the full height, then extend left/right from their own columns."""
    iw, ih = img.size
    s = h / ih
    fg = img.resize((int(iw * s + .5), h), Image.LANCZOS).convert('RGB')
    fw, fh = fg.size
    canvas = Image.new('RGB', (w, h))
    src, dst = fg.load(), canvas.load()
    left = (w - fw) // 2
    right = w - left - fw
    for y in range(h):
        c_l, c_r = src[0, y], src[fw - 1, y]
        for x in range(left):
            dst[x, y] = c_l
        for x in range(fw):
            dst[x + left, y] = src[x, y]
        for x in range(right):
            dst[x + left + fw, y] = c_r
    return canvas


def scrim(base, top=.66, peak=236):
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    px = lay.load()
    w, h = base.size
    y0 = int(h * top)
    for y in range(y0, h):
        t = (y - y0) / max(1, h - y0)
        a = int(peak * (min(1.0, t) ** 1.25))
        for x in range(w):
            px[x, y] = (240, 250, 255, a)
    return Image.alpha_composite(base, lay)


def lockup(base, size=58, pad=40):
    """Dino mark + SAITREXX, top-right. Ties the three gigs together."""
    mark = Image.open(LOGO).convert('RGBA')
    mark = mark.resize((size, size), Image.LANCZOS)
    f = ImageFont.truetype(FONT % 'Bold', 27)
    d0 = ImageDraw.Draw(base)
    text = 'SAITREXX'
    tw = d0.textlength(text, font=f)
    gap = 13
    total = size + gap + tw
    x = W - pad - total
    y = pad - 4
    base.alpha_composite(mark, (int(x), int(y)))
    d0.text((x + size + gap, y + size / 2 + 2), text, font=f, fill=INK, anchor='lm')


def headline(base, lead, rest, size=104):
    f = ImageFont.truetype(FONT % 'Bold', size)
    d = ImageDraw.Draw(base)
    x, y = 60, H - 150
    d.text((x, y), lead, font=f, fill=ACC)
    x += d.textlength(lead, font=f) + d.textlength(' ', font=f)
    d.text((x, y), rest, font=f, fill=INK)


def kicker(base, text, x=64, y=58, size=30):
    f = ImageFont.truetype(MONO % 'Medium', size)
    d = ImageDraw.Draw(base)
    d.text((x, y), text, font=f, fill=INK)


def card(src, lead, rest, kick, mode='cover', tx=.5, ty=.5, size=104,
         out='card.jpg', zoom=1.0):
    b = Image.open(src).convert('RGB')
    if mode == 'w':
        b = fit_extend_v(b, W, H)
    elif mode == 'h':
        b = fit_extend_h(b, W, H)
    else:
        b = cover(b, W, H, tx, ty)
    if zoom != 1.0:
        nw, nh = int(W * zoom), int(H * zoom)
        b = cover(b.resize((nw, nh), Image.LANCZOS), W, H, .5, .34)
    b = b.convert('RGBA')
    b = scrim(b, .66, 236)
    if kick:
        kicker(b, kick)
    lockup(b)
    headline(b, lead, rest, size)
    b.convert('RGB').save(os.path.join(OUT, out), quality=92)
    print(out)


if __name__ == '__main__':
    card(os.path.join(OUT, 'ai1-van.jpg'), 'ROBLOX', 'VEHICLES',
         'VEHICLE PACK', ty=.52, out='shot-vehicles.jpg')
    card(os.path.join(OUT, 'ai2-animals.jpg'), 'VOXEL', 'CHARACTERS',
         'ANIMAL PACK', mode='w', out='shot-characters.jpg')
    card(os.path.join(OUT, 'ai3-chairs.jpg'), 'ROBLOX', 'PROPS',
         'CHAIR COLLECTION', ty=.30, zoom=1.16, out='shot-props.jpg')
