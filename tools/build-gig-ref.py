"""Reference -> result gig card: client photo and my build, side by side.

Same 1280x769 canvas, plate, typeface and headline as the other gig cards.
Two equal panels with a label on each and an arrow bridging the seam, so the
before/after reads instantly even at 300px.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
PLATE = os.path.join(ROOT, 'assets/art/fiverr-bright.jpg')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
MONO = '/tmp/ogfonts/PlexMono-%s.ttf'
LOGO = os.path.join(ROOT, 'assets/logo.png')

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


def lockup(base, size=58, pad=40):
    """Dino mark + SAITREXX, top-right -- shared with the cover cards."""
    mark = Image.open(LOGO).convert('RGBA').resize((size, size), Image.LANCZOS)
    f = ImageFont.truetype(FONT % 'Bold', 27)
    d = ImageDraw.Draw(base)
    text = 'SAITREXX'
    tw = d.textlength(text, font=f)
    x = W - pad - (size + 13 + tw)
    y = pad - 4
    base.alpha_composite(mark, (int(x), int(y)))
    d.text((x + size + 13, y + size / 2 + 2), text, font=f, fill=INK, anchor='lm')


def main():
    """Gallery card: my build as the hero, client photo as a small inset.

    Used only where the client has agreed to their photo being shown. The
    photo is deliberately small and the result is full-size, so the card
    never presents someone else's photograph as the work.
    """
    b = cover(Image.open(PLATE).convert('RGB'), W, H).convert('RGBA')

    hero = cover(Image.open(os.path.join(OUT, 'ai1-van.jpg')).convert('RGB'),
                 W, H, ty=.52).convert('RGBA')
    b = hero

    # small inset of the client photo, top-left
    ref_src = Image.open(os.path.join(ROOT, 'assets/work/van-ref-1.jpg')).convert('RGB')
    ref_src = ref_src.crop((0, 0, ref_src.size[0], int(ref_src.size[1] * .92)))
    iw, ih = 344, 216
    ins = cover(ref_src, iw, ih, tx=.52, ty=.40).convert('RGBA')
    ix, iy = 48, 44

    # soft shadow behind the inset
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    dd.rounded_rectangle([ix - 10, iy - 10, ix + iw + 10, iy + ih + 12],
                         radius=12, fill=(6, 26, 48, 60))
    b.alpha_composite(lay.filter(ImageFilter.GaussianBlur(12)))
    b.alpha_composite(ins, (ix, iy))

    d = ImageDraw.Draw(b)
    d.rounded_rectangle([ix, iy, ix + iw - 1, iy + ih - 1], radius=5,
                        outline=(236, 249, 255, 230), width=2)
    chip = ImageFont.truetype(MONO % 'Medium', 16)
    d.rounded_rectangle([ix + 10, iy + 10, ix + 10 + 168, iy + 42],
                        radius=4, fill=(6, 26, 48, 228))
    d.text((ix + 22, iy + 26), 'CLIENT PHOTO', font=chip, fill=(236, 249, 255), anchor='lm')

    b = scrim(b, .70, 240)
    d = ImageDraw.Draw(b)
    f = ImageFont.truetype(FONT % 'Bold', 92)
    x = 60
    d.text((x, H - 118), 'BUILT TO', font=f, fill=INK)
    x += d.textlength('BUILT TO ', font=f)
    d.text((x, H - 118), 'PHOTO', font=f, fill=ACC)

    lockup(b)
    b.convert('RGB').save(os.path.join(OUT, 'gig4-ref-result.jpg'), quality=92)
    print('gig4-ref-result')


if __name__ == '__main__':
    main()
