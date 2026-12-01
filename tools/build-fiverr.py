"""Assemble the three Fiverr gig thumbnails (1280x769) on the AI navy plate."""
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter
import os

ROOT = '/home/user/modeler-portfolio'
OUT = os.path.join(ROOT, 'assets/fiverr')
PLATE = os.path.join(ROOT, 'assets/art/fiverr-bg.jpg')
LOGO = os.path.join(ROOT, 'assets/logo.png')
FONT = '/tmp/ogfonts/Inter-%s.ttf'

W, H = 1280, 769
NAVY = (8, 15, 30)
INK = (244, 248, 252)
ACC = (8, 217, 245)


def plate():
    bg = Image.open(PLATE).convert('RGB')
    sw, sh = bg.size
    s = max(W / sw, H / sh)
    bg = bg.resize((int(sw * s + .5), int(sh * s + .5)), Image.LANCZOS)
    l, t = (bg.size[0] - W) // 2, (bg.size[1] - H) // 2
    return bg.crop((l, t, l + W, t + H)).convert('RGBA')


def place(base, art, fit_w, fit_h, cx, cy):
    aw, ah = art.size
    s = min(fit_w / aw, fit_h / ah)
    art = art.resize((max(1, int(aw * s)), max(1, int(ah * s))), Image.LANCZOS)
    aw, ah = art.size
    base.alpha_composite(art, (int(cx - aw / 2), int(cy - ah / 2)))


def place_soft(base, art, fit_w, fit_h, cx, cy, feather=130):
    """Composite an already floor-blended render whose edges dissolve into the
    plate. The render's own outer band is pure navy, so the fade is invisible."""
    aw, ah = art.size
    s = min(fit_w / aw, fit_h / ah)
    art = art.resize((max(1, int(aw * s)), max(1, int(ah * s))), Image.LANCZOS)
    aw, ah = art.size
    m = Image.new('L', (aw, ah), 0)
    mp = m.load()
    for y in range(ah):
        for x in range(aw):
            dx = min(x, aw - 1 - x) / feather
            dy = min(y, ah - 1 - y) / feather
            mp[x, y] = int(255 * max(0.0, min(1.0, min(dx, dy, 1.0))))
    lay = art.convert('RGBA')
    lay.putalpha(m)
    base.alpha_composite(lay, (int(cx - aw / 2), int(cy - ah / 2)))


def glow(base, cx, cy, rx, ry, colour=(0, 190, 225), alpha=52):
    """Soft cyan pool of light, composed only over its own footprint."""
    gw, gh = int(rx * 2) + 160, int(ry * 2) + 160
    lay = Image.new('RGBA', (gw, gh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([80, 80, 80 + rx * 2, 80 + ry * 2], fill=colour + (alpha,))
    lay = lay.filter(ImageFilter.GaussianBlur(70))
    base.alpha_composite(lay, (int(cx - gw / 2), int(cy - gh / 2)))


def scrim(base):
    """Darken the bottom band and the title side, as two pure one-axis ramps."""
    vert = Image.new('L', (1, H))
    for y in range(H):
        t = y / H
        vert.putpixel((0, y), 0 if t < .60 else int(215 * ((t - .60) / .40) ** 1.45))
    vert = vert.resize((W, H), Image.BILINEAR)

    horiz = Image.new('L', (W, 1))
    for x in range(W):
        t = x / W
        horiz.putpixel((x, 0), 0 if t > .44 else int(112 * (1 - t / .44) ** 1.3))
    horiz = horiz.resize((W, H), Image.BILINEAR)

    s = ImageChops.lighter(vert, horiz)
    base.paste(Image.new('RGBA', (W, H), NAVY + (255,)), (0, 0), s)


def headline(base, text, accent):
    d = ImageDraw.Draw(base)
    f = ImageFont.truetype(FONT % 'Bold', 82)
    gap = d.textlength(' ', font=f)
    words = text.split()
    x, y = 76, H - 148
    for wd in words:
        col = ACC if wd == accent else INK
        d.text((x + 2, y + 4), wd, font=f, fill=(2, 6, 14, 190))
        d.text((x, y), wd, font=f, fill=col + (255,))
        x += d.textlength(wd, font=f) + gap
    return x


def logo(base):
    m = Image.open(LOGO).convert('RGBA').resize((56, 56), Image.LANCZOS)
    a = m.getchannel('A')
    base.paste((4, 10, 20, 120), (W - 78 - 56 + 2, 42 + 2), a.point(lambda v: v // 3))
    base.alpha_composite(m, (W - 78 - 56, 42))


def build(name, art, fit, cx, cy, text, accent, gpos, gr):
    b = plate()
    glow(b, gpos[0], gpos[1], gr[0], gr[1])
    place_soft(b, art, fit[0], fit[1], cx, cy)
    scrim(b)
    headline(b, text, accent)
    logo(b)
    p = os.path.join(OUT, name + '.jpg')
    b.convert('RGB').save(p, 'JPEG', quality=94, optimize=True, progressive=True)
    print('  %-22s %d KB' % (name, os.path.getsize(p) // 1024))


def pill(base, xy, text, size=21, sp=2.4, padx=20, pady=11):
    """Small tracked capsule label, top left."""
    f = ImageFont.truetype(FONT % 'Medium', size)
    d = ImageDraw.Draw(base)
    tw = sum(d.textlength(c, font=f) for c in text) + sp * (len(text) - 1)
    x, y = xy
    w, h = tw + padx * 2, size + pady * 2 - 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2,
                        fill=(6, 14, 27, 238), outline=ACC + (255,), width=2)
    cx = x + padx
    for ch in text:
        d.text((cx, y + pady - 2), ch, font=f, fill=ACC + (255,))
        cx += d.textlength(ch, font=f) + sp


def slab(base, text, size=100, left=64, bottom=52):
    """Cyan plate across the foot of the tile with navy type knocked into it.

    This is the piece that makes the tile read at 250-300px, which is where a
    gig thumbnail actually gets seen.
    """
    f = ImageFont.truetype(FONT % 'Bold', size)
    d = ImageDraw.Draw(base)
    tw = d.textlength(text, font=f)
    x0, y1 = left, H - bottom
    x1 = x0 + tw + 76
    y0 = y1 - 146
    d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=(4, 200, 228, 255))
    d.rectangle([x0, y0, x0 + 12, y1], fill=(3, 132, 158, 255))   # darker leading edge
    d.text((x0 + 38, y0 + 20), text, font=f, fill=(6, 17, 33, 255))


def build(name, art, fit, cx, cy, text, label, size=102):
    b = plate()
    glow(b, W * .55, H * .58, 440, 150, alpha=70)
    place_soft(b, art, fit[0], fit[1], W * cx, H * cy, feather=150)
    slab(b, text, size=size)
    pill(b, (64, 58), label)
    logo(b)
    p = os.path.join(OUT, name + '.jpg')
    b.convert('RGB').save(p, 'JPEG', quality=94, optimize=True, progressive=True)
    print('  %-22s %d KB' % (name, os.path.getsize(p) // 1024))


if __name__ == '__main__':
    veh = Image.open(os.path.join(OUT, 'm-vehicles.jpg')).convert('RGB')
    ani = Image.open(os.path.join(OUT, 'm-animals.png'))
    pro = Image.open(os.path.join(OUT, 'm-props.jpg')).convert('RGB')

    build('gig1-vehicles', veh, (1270, 660), .55, .43, 'ROBLOX VEHICLES', 'ROBLOX 3D ASSETS')
    build('gig2-characters', ani, (1210, 470), .53, .40, 'VOXEL CHARACTERS', 'VOXEL CHARACTER PACK')
    build('gig3-props', pro, (1150, 620), .55, .43, 'ROBLOX PROPS', 'ROBLOX 3D ASSETS')
