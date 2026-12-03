"""Store slides for the tree & fruit set.

The callout media is a tall panel with object-fit: cover, so each slide is
cropped portrait (900x1120) rather than shipped as a wide landscape frame --
that way the trees fill the panel instead of being letterboxed or cut off.

All four are crops of the existing foliage renders. Nothing is redrawn.
"""
from PIL import Image, ImageFilter
import os

ROOT = '/home/user/modeler-portfolio'
SRC = os.path.join(ROOT, 'assets/work')
OUT = os.path.join(ROOT, 'assets/store')
W, H = 900, 1120


def crop_ratio(img, ratio, cx=.5, cy=.5):
    """Largest crop of `img` with the given w/h ratio, centred on (cx, cy)."""
    iw, ih = img.size
    if iw / ih > ratio:          # source is wider than target -> trim width
        cw = int(ih * ratio)
        ch = ih
    else:
        cw = iw
        ch = int(iw / ratio)
    x = int((iw - cw) * cx)
    y = int((ih - ch) * cy)
    return img.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS)


def punch(img, gain=1.10, sat=1.22):
    """Lift the foliage a touch -- the in-engine light is flat and grey."""
    px = img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b = px[x, y]
            r, g, b = r * gain, g * gain, b * gain
            avg = (r + g + b) / 3
            r = avg + (r - avg) * sat
            g = avg + (g - avg) * sat
            b = avg + (b - avg) * sat
            px[x, y] = (min(255, int(r)), min(255, int(g)), min(255, int(b)))
    return img


def save(img, name):
    img.convert('RGB').save(os.path.join(OUT, name), quality=90)
    print(name, img.size)


def main():
    os.makedirs(OUT, exist_ok=True)

    # 1 - hero: the whole library, diagonal line-up
    one = Image.open(os.path.join(SRC, 'foliage-pack-1.jpg')).convert('RGB')
    save(punch(crop_ratio(one, W / H, cx=.55, cy=.62), 1.06, 1.22), 'trees-1.jpg')

    # 2 - big apple tree, ground level
    two = Image.open(os.path.join(SRC, 'foliage-pack-3.jpg')).convert('RGB')
    save(punch(crop_ratio(two, W / H, cx=.68, cy=.42), 1.06, 1.26), 'trees-2.jpg')

    # 3 - hanging red fruit under a broad canopy
    three = Image.open(os.path.join(SRC, 'foliage-pack-2.jpg')).convert('RGB')
    save(punch(crop_ratio(three, W / H, cx=.46, cy=.56), 1.06, 1.24), 'trees-3.jpg')

    # 4 - purple canopy + orange-dotted crowns
    four = Image.open(os.path.join(SRC, 'foliage-pack-1.jpg')).convert('RGB')
    save(punch(crop_ratio(four, W / H, cx=.84, cy=.50), 1.08, 1.26), 'trees-4.jpg')


if __name__ == '__main__':
    main()
