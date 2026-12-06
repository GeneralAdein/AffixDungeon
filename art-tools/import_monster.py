"""Bring an AI-generated monster picture into the game as a sprite (96x96 frame by default; the drawn monsters are 48x48).

    python3 import_monster.py source-art/monsters/slime.jpg slime [--frame 96] [--colors 40] [--grid 22.5]

Takes an upscaled "pixel art" picture on a plain light background, removes the background, finds the picture's own
pixel grid and samples one colour per cell, then fits it into the frame (bottom-aligned, like the drawn monsters),
cuts it to a limited palette and puts back a 1-pixel dark outline. Writes <key>.png and <key>_preview.png next to
this script, and prints nothing else; patch_monster.py puts it into index.html.
"""
import sys, argparse
import numpy as np
from PIL import Image
from scipy import ndimage

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('key')
ap.add_argument('--frame', type=int, default=96)  # sprites are shown scaled to the same box, so a 96 frame just has finer pixels
ap.add_argument('--colors', type=int, default=40)
ap.add_argument('--grid', type=float, default=0, help='size of one art pixel in the source, when it can\'t be found on its own')
a = ap.parse_args()

A = np.array(Image.open(a.src).convert('RGB')).astype(float)
H, W = A.shape[:2]
# background: light, low-saturation pixels connected to the border
bgc = np.median(np.concatenate([A[:8].reshape(-1, 3), A[-8:].reshape(-1, 3), A[:, :8].reshape(-1, 3), A[:, -8:].reshape(-1, 3)]), 0)
near = np.sqrt(((A - bgc) ** 2).sum(-1)) < 48
lab, _ = ndimage.label(near)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
fg = ~np.isin(lab, list(edge))
fg = ndimage.binary_opening(fg, iterations=2)

# the picture's own pixel grid
def period(edges, lo, hi):
    best = None
    for p in np.arange(lo, hi, 0.05):
        for ph in np.arange(0, p, 0.5):
            idx = np.round(np.arange(ph, len(edges) - 1, p)).astype(int)
            sc = edges[idx].mean() / (edges.mean() + 1e-6)
            if best is None or sc > best[0]: best = (sc, p, ph)
    return best[1], best[2]
gx = np.abs(np.diff(A, axis=1)).sum(-1).sum(0); gy = np.abs(np.diff(A, axis=0)).sum(-1).sum(1)
def peak(g):
    f = np.abs(np.fft.rfft(g - g.mean())); fr = np.fft.rfftfreq(len(g)); ok = (fr > 1 / 80) & (fr < 1 / 6)
    return 1 / fr[ok][np.argmax(f[ok])]
px0, py0 = (a.grid, a.grid) if a.grid else (peak(gx), peak(gy))
px, phx = period(gx, px0 - 1.5, px0 + 1.5); py, phy = period(gy, py0 - 1.5, py0 + 1.5)
xs = np.arange(phx, W, px); ys = np.arange(phy, H, py)
gw, gh = len(xs) - 1, len(ys) - 1
nat = np.zeros((gh, gw, 4), np.uint8)
for j in range(gh):
    for i in range(gw):
        x0, x1 = int(xs[i] + px * .25), int(xs[i + 1] - px * .25); y0, y1 = int(ys[j] + py * .25), int(ys[j + 1] - py * .25)
        m = fg[y0:y1, x0:x1]
        if m.mean() < .5: continue
        nat[j, i, :3] = np.median(A[y0:y1, x0:x1][m], 0); nat[j, i, 3] = 255
im = Image.fromarray(nat, 'RGBA'); im = im.crop(im.getbbox())
print(f'grid {px:.1f}x{py:.1f}px, native {im.size[0]}x{im.size[1]}', file=sys.stderr)

# fit into the 48x48 frame. Halving picks, for each 2x2 block, the pixel that stands out most from the block
# (so eyes, teeth, highlights and the outline survive) instead of averaging them into mud.
def halve(im):
    a = np.array(im).astype(int); h, w = a.shape[:2]; a = np.pad(a, ((0, h % 2), (0, w % 2), (0, 0)))
    H2, W2 = a.shape[0] // 2, a.shape[1] // 2; out = np.zeros((H2, W2, 4), np.uint8)
    lum = lambda c: c[..., 0] * .3 + c[..., 1] * .59 + c[..., 2] * .11
    for j in range(H2):
        for i in range(W2):
            b = a[j*2:j*2+2, i*2:i*2+2].reshape(4, 4); on = b[b[:, 3] > 0]
            if len(on) < 2: continue
            mean = on[:, :3].mean(0); L = lum(on[:, :3].astype(float)); d = np.abs(L - lum(mean[None])[0])
            k = np.argmax(d) if d.max() > 38 else np.argmin(np.abs(on[:, :3] - mean).sum(1))
            out[j, i] = on[k]
    return Image.fromarray(out, 'RGBA')
F = a.frame
while im.width > F - 2 or im.height > F - 4:
    im = halve(im); im = im.crop(im.getbbox())
q = im.convert('RGB').quantize(colors=a.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGBA')
q.putalpha(im.getchannel('A'))
out = Image.new('RGBA', (F, F), (0, 0, 0, 0))
out.alpha_composite(q, ((F - q.width) // 2, F - 1 - q.height))
# a clean 1-pixel outline, in the darkest colour of the sprite: the outermost ring of the body
arr = np.array(out); al = arr[..., 3] > 0
body = arr[al][:, :3].astype(int); dark = body[np.argmin(body.sum(1))]
arr[al & ~ndimage.binary_erosion(al), :3] = dark
out = Image.fromarray(arr, 'RGBA')
out.save(f'{a.key}.png')
bg = Image.new('RGBA', (F, F), (16, 16, 23, 255)); bg.alpha_composite(out)
bg.resize((384, 384), Image.NEAREST).save(f'{a.key}_preview.png')
