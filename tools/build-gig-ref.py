"""Trade gig thumbnail: client reference photo -> my render, stacked.

Same 1280x769 canvas, plate, typeface and headline size as the other two
gig cards, so the trio still reads as one set. The split is what makes the
trade gig different: it shows the photo that was sent and the van that came
back, which is the whole pitch for custom work.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
PLATE = os.path.join(ROOT, 'assets/art/fiverr-bright.jpg')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
MONO = '/tmp/ogfonts/PlexMono-%s.ttf'

W, H = 1280, 769
INK = (7, 30, 56)
ACC = (0, 104, 154)
NAVY = (7, 22, 42)

REF_H = 292          # reference photo band
GAP = 10             # seam between the two bands
OUT_Y = REF_H + GAP  # result band starts here


def cover(img, w, h):
    """Scale-and-crop so the image fills w x h without distortion."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + .5), int(ih * s + .5)
    img = img.resize((nw, nh), Image.LANCZOS)
    return img.crop(((nw - w) // 2, (nh - h) // 2, (nw - w) // 2 + w, (nh - h) // 2 + h))


def cover_bias(img, w, h, ty=.5):
    """cover() but biased vertically: ty=0 keeps the top, 1 the bottom."""
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + .5), int(ih * s + .5)
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = int((nh - h) * ty)
    return img.crop((left, top, left + w, top + h))


def extend_edges(img, w):
    """Widen a band by stretching its edge columns.

    The AI studio plate is a smooth vertical gradient, so each row is nearly
    constant across x; repeating the outermost column outward is invisible
    and avoids cropping the model to fit.
    """
    h = img.size[1]
    out = Image.new('RGBA', (w, h))
    iw = img.size[0]
    left = (w - iw) // 2
    out.paste(img, (left, 0))
    px, op = img.load(), out.load()
    for y in range(h):
        lc, rc = px[0, y], px[iw - 1, y]
        for x in range(left):
            op[x, y] = lc
        for x in range(left + iw, w):
            op[x, y] = rc
    return out.filter(ImageFilter.GaussianBlur(6))


def feather(img, side=70, bottom=0):
    """Soft-fade a panel's left/right edges (and optionally its bottom)."""
    w, h = img.size
    m = Image.new('L', (w, h), 0)
    mp = m.load()
    for y in range(h):
        for x in range(w):
            a = min(1.0, min(x, w - 1 - x) / side)
            if bottom:
                a = min(a, min(1.0, (h - 1 - y) / bottom))
            mp[x, y] = int(255 * max(0.0, a))
    out = img.copy()
    out.putalpha(Image.composite(img.getchannel('A'), Image.new('L', (w, h), 0), m))
    return out


def fit_band(img, backdrop, zoom=1.0, ty=.5):
    """Fill the band with a soft echo of the plate, model sharp on top.

    The AI render is square, so it cannot cover 1280x{band} without cropping
    the model. Instead the same image is cover-cropped, blurred hard and used
    as the backdrop; the sharp model is then scaled to the band height and
    centred on it. No stretched edges, no crop damage.
    """
    w, h = backdrop.size
    s = (h / img.size[1]) * zoom
    fg = img.resize((int(img.size[0] * s + .5), int(img.size[1] * s + .5)), Image.LANCZOS)
    fw, fh = fg.size
    fg = feather(fg.convert('RGBA'), 84, bottom=110)
    band = backdrop.convert('RGBA')
    band.alpha_composite(fg, ((w - fw) // 2, int((h - fh) * ty)))
    return band


def chip(base, xy, text, fill=(7, 22, 42, 216), ink=(232, 248, 255)):
    """Small mono label with a solid slug, like the site's .refmatch labels."""
    f = ImageFont.truetype(MONO % 'Medium', 17)
    tw = base.textlength(text, font=f) if hasattr(base, 'textlength') else \
        ImageDraw.Draw(base).textlength(text, font=f)
    pad_x, h = 15, 34
    x, y = xy
    lay = Image.new('RGBA', (int(tw) + pad_x * 2, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, lay.size[0] - 1, h - 1], radius=4, fill=fill)
    d.text((pad_x, h // 2 + 1), text, font=f, fill=ink, anchor='lm')
    base.alpha_composite(lay, (int(x), int(y)))


def arrow_badge(base, cx, cy, r=26):
    lay = Image.new('RGBA', (r * 2 + 8, r * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([4, 4, r * 2 + 3, r * 2 + 3], fill=(7, 22, 42, 240),
              outline=(232, 248, 255, 255), width=3)
    # chunky down arrow, drawn rather than typeset so it reads at 300px
    c = r + 4
    d.line([(c, c - 11), (c, c + 7)], fill=(232, 248, 255), width=6)
    d.polygon([(c - 11, c + 4), (c + 11, c + 4), (c, c + 17)], fill=(232, 248, 255))
    base.alpha_composite(lay, (int(cx - c), int(cy - c)))


def scrim(base, y0, y1, peak=232):
    """Ice-white ramp so navy type always reads over the photo."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = lay.load()
    for y in range(max(0, y0), min(H, y1)):
        t = (y - y0) / max(1, (y1 - y0))
        a = int(peak * (t ** .85))
        for x in range(W):
            px[x, y] = (236, 249, 255, a)
    return Image.alpha_composite(base, lay)


def main():
    bg = Image.open(PLATE).convert('RGB')
    b = cover(bg, W, H).convert('RGBA')

    # ---- the client's photo, top band
    ref = cover_bias(Image.open(os.path.join(ROOT, 'assets/work/van-ref-1.jpg')).convert('RGB'),
                     W, REF_H, ty=.42).convert('RGBA')
    b.alpha_composite(ref, (0, 0))

    # ---- my render, lower band
    res = fit_band(Image.open(os.path.join(OUT, 'ai1-van.jpg')).convert('RGB'),
                   b.crop((0, OUT_Y, W, H)).convert('RGB'), zoom=1.14, ty=.30).convert('RGBA')
    b.alpha_composite(res, (0, OUT_Y))
    b = scrim(b, H - 214, H, 218)

    d = ImageDraw.Draw(b)
    d.rectangle([0, REF_H, W, REF_H + 3], fill=(236, 249, 255))
    d.rectangle([0, OUT_Y - 3, W, OUT_Y], fill=(236, 249, 255))

    chip(b, (44, 40), 'REFERENCE PHOTO')
    chip(b, (44, OUT_Y + 34), 'MY BUILD')

    arrow_badge(b, W * .5, REF_H + GAP * .5 + 1, r=27)

    # ---- headline, identical type scale to the other gig cards
    f = ImageFont.truetype(FONT % 'Bold', 84)
    d = ImageDraw.Draw(b)
    x, y = 70, H - 142
    d.text((x, y), 'REF', font=f, fill=ACC)
    x += d.textlength('REF', font=f) + 26
    # arrow drawn, not typeset: Inter Bold's U+2192 falls back to tofu here
    cy = y + 50
    d.line([(x, cy), (x + 58, cy)], fill=INK, width=9)
    d.polygon([(x + 46, cy - 19), (x + 46, cy + 19), (x + 74, cy)], fill=INK)
    x += 74 + 26
    d.text((x, y), 'RESULT', font=f, fill=INK)

    b.convert('RGB').save(os.path.join(OUT, 'gig4-ref-result.jpg'), quality=92)
    print('gig4-ref-result')


if __name__ == '__main__':
    main()
