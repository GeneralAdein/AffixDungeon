# Knight variants from one source sprite: recolours the cape and plume, can take the shield off,
# can darken the armour, then shrinks to a 48px frame.
# Usage: python3 import_knight.py OUT HUE SAT VAL SHIELD(0/1) ARMOR_DARK   (run from art-tools/)
#   knight:       python3 import_knight.py knight 0.62 1.0 1.0 1 1.0
#   fallenknight: python3 import_knight.py fallenknight 0.30 0.35 0.55 0 0.72
import sys, colorsys
from PIL import Image, ImageDraw
import numpy as np
out, H, SM, VM, shield, AD = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
im = Image.open('source-art/monsters/knight.png').convert('RGBA'); a = np.asarray(im).astype(float)
h, w = a.shape[:2]
hsv = np.zeros((h, w, 3))
for y in range(h):
    for x in range(w):
        hsv[y, x] = colorsys.rgb_to_hsv(*(a[y, x, :3] / 255))
hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
op = a[..., 3] > 0
red = op & ((hue < .03) | (hue > .94)) & (sat > .4)          # cape, plume, tabard reds (not the browns or gold)

def poly(pts):
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).polygon(pts, fill=1); return np.asarray(m).astype(bool)

if not shield:
    sh = poly([(175, 66), (217, 74), (231, 111), (208, 152), (172, 172), (166, 160), (170, 128), (173, 84)])
    arm = poly([(168, 90), (186, 96), (199, 110), (209, 117), (208, 139), (194, 141), (184, 135), (176, 128), (168, 121)])
    wood = (hue > .02) & (hue < .16) & (sat > .12)
    kill = sh & ~(arm & ~wood)
    a[kill, 3] = 0
    # drop crumbs the cut left behind (anything not touching the knight)
    from scipy import ndimage
    lab, n = ndimage.label(a[..., 3] > 0); sizes = ndimage.sum(np.ones_like(lab), lab, range(n + 1))
    a[sizes[lab] < 40, 3] = 0

# recolour the reds
for y, x in zip(*np.nonzero(red)):
    r, g, b = colorsys.hsv_to_rgb(H, min(1, sat[y, x] * SM), min(1, val[y, x] * VM))
    a[y, x, :3] = [r * 255, g * 255, b * 255]
# darken the steel (low-saturation greys) for a fallen knight
if AD != 1:
    steel = op & ~red & (sat < .25)
    a[steel, :3] *= AD; a[steel, 2] = np.minimum(255, a[steel, 2] * 1.04)

src = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'); src.save(out + '_full.png')
bb = src.getbbox(); src = src.crop(bb)
F = int(sys.argv[7]) if len(sys.argv) > 7 else 48; s = (F - 3) / max(src.size)
nw, nh = max(1, round(src.width * s)), max(1, round(src.height * s))
A = np.asarray(src).astype(float); img = np.zeros((nh + 2, nw + 2, 4), np.uint8)
for j in range(nh):
    for i in range(nw):
        y0, y1 = int(j / s), max(int(j / s) + 1, int((j + 1) / s)); x0, x1 = int(i / s), max(int(i / s) + 1, int((i + 1) / s))
        c = A[y0:y1, x0:x1].reshape(-1, 4); m = c[:, 3] > 0
        if m.mean() > .4:
            cc = c[m, :3]; md = np.median(cc, 0)
            img[j + 1, i + 1, :3] = cc[np.argmin(((cc - md) ** 2).sum(1))]; img[j + 1, i + 1, 3] = 255
o = img[..., 3] > 0
ring = ~o & (np.roll(o, 1, 0) | np.roll(o, -1, 0) | np.roll(o, 1, 1) | np.roll(o, -1, 1))
img[ring] = [18, 14, 20, 255]
q = Image.fromarray(img, 'RGBA'); q = q.crop(q.getbbox()); al = q.split()[3]
q = q.convert('RGB').quantize(32, Image.Quantize.MEDIANCUT, dither=0).convert('RGBA'); q.putalpha(al)
fr = Image.new('RGBA', (F, F)); fr.paste(q, ((F - q.width) // 2, F - q.height), q); fr.save(out + '.png')
bg = Image.new('RGBA', (F, F), (40, 40, 46, 255)); bg.alpha_composite(fr); bg.resize((384, 384), Image.NEAREST).save(out + str(F) + '_prev.png')
print(out, q.size)
