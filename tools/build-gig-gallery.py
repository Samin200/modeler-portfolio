"""Gallery image: the real animal render, unretouched, on the gig plate.

The cover art is relit by the image model, which means its geometry is not
byte-for-byte the engine render. This companion image exists so a buyer can
see the actual models as delivered: every voxel comes straight out of
animal-pack-1.jpg, keyed off its flat background, with nothing redrawn.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
SRC = os.path.join(ROOT, 'assets/work/animal-pack-1.jpg')
PLATE = os.path.join(ROOT, 'assets/art/fiverr-bright.jpg')
LOGO = os.path.join(ROOT, 'assets/logo.png')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
MONO = '/tmp/ogfonts/PlexMono-%s.ttf'

W, H = 1280, 769
INK = (6, 26, 48)


def cover(img, w, h, ty=.5):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    nw, nh = int(iw * s + .5), int(ih * s + .5)
    img = img.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - w) // 2, int((nh - h) * ty)
    return img.crop((l, t, l + w, t + h))


def contact_shadow(base, cx, cy, rx, ry, alpha=92, blur=26):
    lay = Image.new('RGBA', (rx * 2 + 160, ry * 2 + 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([80, 80, 80 + rx * 2, 80 + ry * 2], fill=(18, 58, 96, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(lay, (int(cx - rx - 80), int(cy - ry - 80)))


def lockup(base, size=58, pad=40):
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
    """The real render, whole, on the gig plate -- nothing keyed, nothing cut.

    Keying is not an option: the bear's legs sit within d=13 of the studio
    grey, identical to the backdrop, so any threshold that clears the
    background also clears the legs. The full frame is therefore placed
    intact, with a light caption panel beneath it.
    """
    b = cover(Image.open(PLATE).convert('RGB'), W, H).convert('RGBA')

    PAD = 48
    rw = W - PAD * 2
    real = Image.open(SRC).convert('RGB')
    rh = int(real.size[1] * rw / real.size[0])
    real = real.resize((rw, rh), Image.LANCZOS)

    CAP_H = 92
    top = 92
    y_cap = top + rh

    d = ImageDraw.Draw(b)
    d.rectangle([0, y_cap, W, H], fill=(240, 250, 255))
    d.rectangle([0, y_cap, W, y_cap + 3], fill=(6, 26, 48))

    b.alpha_composite(real.convert('RGBA'), (PAD, top))

    fb = ImageFont.truetype(MONO % 'Medium', 24)
    fr = ImageFont.truetype(FONT % 'Regular', 23)
    d = ImageDraw.Draw(b)
    d.text((PAD, y_cap + 18), 'IN ENGINE \u2014 WHAT YOU GET', font=fb, fill=INK)
    d.text((PAD, y_cap + 50),
           'Every model in the pack, exactly as rendered in Roblox \u2014 these are the files you receive.',
           font=fr, fill=(30, 68, 104))

    lockup(b)
    b.convert('RGB').save(os.path.join(OUT, 'gig2-detail.jpg'), quality=92)
    print('gig2-detail', 'rh', rh, 'y_cap', y_cap)


if __name__ == '__main__':
    main()
