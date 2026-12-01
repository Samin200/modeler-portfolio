"""Bright Fiverr gig thumbnails: light-cyan -> deep-blue plate, glossy floor.

Models are the user's exact renders; only the environment is synthetic.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
PLATE = os.path.join(ROOT, 'assets/art/fiverr-bright.jpg')
FONT = '/tmp/ogfonts/Inter-%s.ttf'
W, H = 1280, 769

INK = (7, 30, 56)
ACC = (0, 104, 154)
GLOW = (232, 248, 255)


def plate():
    bg = Image.open(PLATE).convert('RGB')
    sw, sh = bg.size
    s = max(W / sw, H / sh)
    bg = bg.resize((int(sw * s + .5), int(sh * s + .5)), Image.LANCZOS)
    l, t = (bg.size[0] - W) // 2, (bg.size[1] - H) // 2
    return bg.crop((l, t, l + W, t + H)).convert('RGBA')


def shadow(base, cx, cy, rx, ry, alpha=110, blur=30):
    lay = Image.new('RGBA', (int(rx * 2) + 140, int(ry * 2) + 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([70, 70, 70 + rx * 2, 70 + ry * 2], fill=(10, 44, 74, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(lay, (int(cx - rx - 70), int(cy - ry - 70)))


def reflect(base, art, x, foot, alpha=70, squash=0.30):
    aw, ah = art.size
    flip = art.transpose(Image.FLIP_TOP_BOTTOM)
    fh = max(1, int(ah * squash))
    flip = flip.resize((aw, fh), Image.LANCZOS)
    src_a = flip.getchannel('A')
    grad = Image.new('L', (aw, fh))
    gp = grad.load()
    sp = src_a.load()
    for y in range(fh):
        k = 1.0 - (y / fh) ** 1.3
        for xx in range(aw):
            gp[xx, y] = int(sp[xx, y] * alpha / 255 * k)
    flip.putalpha(grad)
    base.alpha_composite(flip, (int(x), int(foot)))


def vignette(art, feather=30):
    """Fade the outer band to zero so keying residue dissolves into the plate."""
    w, h = art.size
    m = Image.new('L', (w, h), 0)
    mp = m.load()
    for y in range(h):
        for x in range(w):
            dx = min(x, w - 1 - x) / feather
            dy = min(y, h - 1 - y) / feather
            mp[x, y] = int(255 * max(0.0, min(1.0, min(dx, dy))))
    out = art.copy()
    out.putalpha(Image.composite(art.getchannel('A'), Image.new('L', (w, h), 0), m))
    return out


def put(base, art, max_w, max_h, cx, foot, refl=True, soft=1.0):
    aw, ah = art.size
    s = min(max_w / aw, max_h / ah)
    art = art.resize((max(1, int(aw * s)), max(1, int(ah * s))), Image.LANCZOS)
    if soft > 0:
        art.putalpha(art.getchannel('A').filter(ImageFilter.GaussianBlur(soft)))
    aw, ah = art.size
    x = int(cx - aw / 2)
    y = int(foot - ah)
    shadow(base, cx, foot - ah * .010, int(aw * .42), int(ah * .055))
    if refl:
        reflect(base, art, x, foot)
    base.alpha_composite(art, (x, y))
    return x, y, aw, ah


def scrim(base, top=.66):
    v = Image.new('L', (1, H))
    for y in range(H):
        t = y / H
        v.putpixel((0, y), 0 if t < top else int(224 * ((t - top) / (1 - top)) ** 1.25))
    v = v.resize((W, H), Image.BILINEAR)
    base.paste(Image.new('RGBA', (W, H), GLOW + (255,)), (0, 0), v)


def headline(base, text, accent, size=84):
    d = ImageDraw.Draw(base)
    f = ImageFont.truetype(FONT % 'Bold', size)
    gap = d.textlength(' ', font=f)
    x, y = 70, H - 142
    for wd in text.split():
        d.text((x, y), wd, font=f, fill=(ACC if wd == accent else INK) + (255,))
        x += d.textlength(wd, font=f) + gap


def sub(base, text):
    d = ImageDraw.Draw(base)
    f = ImageFont.truetype(FONT % 'Medium', 21)
    x = 74
    for ch in text:
        d.text((x, 62), ch, font=f, fill=(7, 42, 72, 210))
        x += d.textlength(ch, font=f) + 3.1


if __name__ == '__main__':
    # ---- 1 vehicles: the van, ~70% of the frame
    b = plate()
    van = Image.open(os.path.join(OUT, 'm-van.png'))
    put(b, van, int(W * .74), int(H * .74), W * .57, int(H * .775), soft=0)
    scrim(b)
    headline(b, 'ROBLOX VEHICLES', 'ROBLOX')
    sub(b, 'DMR VAN  /  FRONT THREE-QUARTER')
    b.convert('RGB').save(os.path.join(OUT, 'bright1-vehicles.jpg'), 'JPEG',
                          quality=94, optimize=True, progressive=True)
    print('bright1')

    # ---- 2 characters: bear, pig, fox in a tight centre group
    b = plate()
    bear = Image.open(os.path.join(OUT, 't-bear.png'))
    fox = Image.open(os.path.join(OUT, 't-fox.png'))
    pig = Image.open(os.path.join(OUT, 't-pig.png'))
    foot = int(H * .765)
    put(b, bear, int(W * .235), int(H * .40), W * .415, foot + 6, soft=0)
    put(b, fox, int(W * .195), int(H * .38), W * .695, foot - 2, soft=0)
    put(b, pig, int(W * .225), int(H * .34), W * .545, foot + 22, soft=0)
    scrim(b)
    headline(b, 'VOXEL CHARACTERS', 'VOXEL')
    sub(b, 'ANIMAL PACK  /  8 SPECIES')
    b.convert('RGB').save(os.path.join(OUT, 'bright2-characters.jpg'), 'JPEG',
                          quality=94, optimize=True, progressive=True)
    print('bright2')

    # ---- 3 props: golden throne + red treasure chair
    b = plate()
    throne = Image.open(os.path.join(OUT, 'c-throne.png'))
    red = Image.open(os.path.join(OUT, 'c-red.png'))
    put(b, vignette(throne, 30), int(W * .395), int(H * .72), W * .612, int(H * .775), soft=0)
    put(b, vignette(red, 30), int(W * .315), int(H * .58), W * .368, int(H * .775), soft=0)
    scrim(b)
    headline(b, 'ROBLOX PROPS', 'ROBLOX')
    sub(b, 'CHAIR COLLECTION  /  16 PIECES')
    b.convert('RGB').save(os.path.join(OUT, 'bright3-props.jpg'), 'JPEG',
                          quality=94, optimize=True, progressive=True)
    print('bright3')

    for n in ('bright1-vehicles', 'bright2-characters', 'bright3-props'):
        Image.open(os.path.join(OUT, n + '.jpg')).convert('RGB').resize((300, 180), Image.LANCZOS).save(
            '/tmp/shots/t-' + n + '.jpg', quality=90)
