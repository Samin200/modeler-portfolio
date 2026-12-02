"""Reference -> result gig card: client photo and my build, side by side.

Same 1280x769 canvas, plate, typeface and headline as the other gig cards.
Two equal panels with a label on each and an arrow bridging the seam, so the
before/after reads instantly even at 300px.
"""
from PIL import Image, ImageDraw, ImageFont
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
PLATE = os.path.join(ROOT, 'assets/art/fiverr-bright.jpg')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
MONO = '/tmp/ogfonts/PlexMono-%s.ttf'

W, H = 1280, 769
INK = (7, 30, 56)
ACC = (0, 104, 154)

MARGIN = 46
GAP = 26
TOP = 96
BOTTOM = H - 168                      # panels stop above the headline
PW = (W - MARGIN * 2 - GAP) // 2
PH = BOTTOM - TOP


def cover(img, w, h, tx=.5, ty=.5):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + .5), int(ih * s + .5)
    img = img.resize((nw, nh), Image.LANCZOS)
    l, t = int((nw - w) * tx), int((nh - h) * ty)
    return img.crop((l, t, l + w, t + h))


def scrim(base, top=.64, peak=228):
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    px = lay.load()
    w, h = base.size
    y0 = int(h * top)
    for y in range(y0, h):
        t = (y - y0) / max(1, h - y0)
        a = int(peak * (min(1.0, t) ** 1.2))
        for x in range(w):
            px[x, y] = (236, 249, 255, a)
    return Image.alpha_composite(base, lay)


def chip(base, xy, text):
    d0 = ImageDraw.Draw(base)
    f = ImageFont.truetype(MONO % 'Medium', 17)
    tw = d0.textlength(text, font=f)
    pad, h = 15, 33
    lay = Image.new('RGBA', (int(tw) + pad * 2, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, lay.size[0] - 1, h - 1], radius=4, fill=(7, 22, 42, 226))
    d.text((pad, h // 2 + 1), text, font=f, fill=(232, 248, 255), anchor='lm')
    base.alpha_composite(lay, (int(xy[0]), int(xy[1])))


def arrow_badge(base, cx, cy, r=25):
    lay = Image.new('RGBA', (r * 2 + 10, r * 2 + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = r + 5
    d.ellipse([c - r, c - r, c + r, c + r], fill=(7, 22, 42, 245),
              outline=(236, 249, 255, 255), width=3)
    d.line([(c - 10, c), (c + 6, c)], fill=(236, 249, 255), width=6)
    d.polygon([(c + 2, c - 10), (c + 2, c + 10), (c + 16, c)], fill=(236, 249, 255))
    base.alpha_composite(lay, (int(cx - c), int(cy - c)))


def panel_shadow(base, box, radius=6, spread=18, alpha=52):
    """Soft drop shadow so the two screenshots lift off the plate."""
    x0, y0, x1, y1 = box
    for i in range(spread, 0, -1):
        a = int(alpha * (i / spread) ** 2)
        lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle([x0 - i, y0 - i + 8, x1 + i, y1 + i + 8],
                            radius=radius + i, fill=(10, 40, 70, a))
        base.alpha_composite(lay)


def main():
    b = cover(Image.open(PLATE).convert('RGB'), W, H).convert('RGBA')

    # crop the photographer's credit strip off the bottom before cropping to fit
    ref_src = Image.open(os.path.join(ROOT, 'assets/work/van-ref-1.jpg')).convert('RGB')
    ref_src = ref_src.crop((0, 0, ref_src.size[0], int(ref_src.size[1] * .92)))
    ref = cover(ref_src, PW, PH, tx=.52, ty=.40).convert('RGBA')
    res = cover(Image.open(os.path.join(OUT, 'ai1-van.jpg')).convert('RGB'),
                PW, PH, ty=.50).convert('RGBA')

    lx = MARGIN
    rx = MARGIN + PW + GAP

    panel_shadow(b, (lx, TOP, lx + PW, TOP + PH))
    panel_shadow(b, (rx, TOP, rx + PW, TOP + PH))

    b.alpha_composite(ref, (lx, TOP))
    b.alpha_composite(res, (rx, TOP))

    d = ImageDraw.Draw(b)
    for x in (lx, rx):
        d.rounded_rectangle([x, TOP, x + PW - 1, TOP + PH - 1], radius=5,
                            outline=(236, 249, 255, 210), width=2)

    b = scrim(b, .66, 226)

    chip(b, (lx + 16, TOP + 16), 'REFERENCE PHOTO')
    chip(b, (rx + 16, TOP + 16), 'MY BUILD')

    arrow_badge(b, (lx + PW + rx) // 2, TOP + PH // 2, r=26)

    f = ImageFont.truetype(FONT % 'Bold', 92)
    d = ImageDraw.Draw(b)
    x, y = 60, H - 130
    d.text((x, y), 'REF', font=f, fill=ACC)
    x += d.textlength('REF', font=f) + 24
    cy = y + 55
    d.line([(x, cy), (x + 52, cy)], fill=INK, width=9)
    d.polygon([(x + 42, cy - 19), (x + 42, cy + 19), (x + 70, cy)], fill=INK)
    x += 70 + 24
    d.text((x, y), 'RESULT', font=f, fill=INK)

    k = ImageFont.truetype(MONO % 'Medium', 21)
    d.text((60, 56), 'BUILT FROM A CLIENT PHOTO', font=k, fill=INK)

    b.convert('RGB').save(os.path.join(OUT, 'gig4-ref-result.jpg'), quality=92)
    print('gig4-ref-result')


if __name__ == '__main__':
    main()
