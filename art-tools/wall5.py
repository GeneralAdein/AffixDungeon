"""The Old Wall with five sockets: four hollows, and the fifth in the keystone where the star is carved.
The Wardens bricked up the other four hollows long ago.

    python3 wall5.py IN_JSON OUT_JSON     # IN: the 8-hollow WALL data from index.html; OUT: the 5-socket version
"""
import sys, json, base64, io
import numpy as np
from PIL import Image
from scipy import ndimage

W = json.load(open(sys.argv[1]))
im = Image.open(io.BytesIO(base64.b64decode(W['wall']['src'].split(',')[1]))).convert('RGBA')
a = np.array(im).astype(int)
H, Wd = a.shape[:2]
holes = W['wall']['holes']
HOLE = np.array([44, 29, 50])
KEEP, BRICK = [0, 3, 5, 6], [1, 2, 4, 7]

def hole_mask(h):
    m = np.zeros((H, Wd), bool)
    sub = a[h['y0']:h['y1'] + 1, h['x0']:h['x1'] + 1, :3]
    lum = sub.mean(-1)
    d = np.sqrt(((sub - HOLE) ** 2).sum(-1))
    m[h['y0']:h['y1'] + 1, h['x0']:h['x1'] + 1] = (d < 46) | (lum < 52)
    lab, n = ndimage.label(m)
    if n > 1:
        sizes = ndimage.sum(m, lab, range(1, n + 1)); m = lab == (np.argmax(sizes) + 1)
    return ndimage.binary_fill_holes(m)

rng = np.random.default_rng(7)
MORTAR = np.array([46, 38, 54])
SH = [np.array(c) for c in [(70, 62, 80), (82, 74, 92), (94, 86, 104), (106, 98, 116)]]
for i in BRICK:
    m = hole_mask(holes[i])
    ys, xs = np.nonzero(m)
    y0 = ys.min()
    for y, x in zip(ys, xs):
        row = (y - y0) // 4; off = 4 if row % 2 else 0
        bx = (x + off) // 8
        if (y - y0) % 4 == 3 or (x + off) % 8 == 7:
            c = MORTAR
        else:
            k = int(rng.integers(0, 3)) if False else (hash((row, bx)) % 3)
            c = SH[k + (1 if (y - y0) % 4 == 0 else 0)]
        a[y, x, :3] = c
    # a shadow under the top lip, so the bricks sit back in the hollow
    top = m & ~np.roll(m, 1, 0)
    for _ in range(2):
        a[top, :3] = (a[top, :3] * .6).astype(int); top = np.roll(top, 1, 0) & m
    left = m & ~np.roll(m, 1, 1)
    a[left, :3] = (a[left, :3] * .7).astype(int)

# the fifth socket, in the keystone where the star was carved
cx, cy, rx, ry = 130, 12, 8.5, 7.5
yy, xx = np.mgrid[0:H, 0:Wd]
e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
inner, rim = e <= 1, (e > 1) & (e <= 1.45)
a[inner, :3] = HOLE
a[inner & (yy < cy - 3), :3] = [32, 20, 38]
a[rim & (yy < cy), :3] = [60, 50, 68]
a[rim & (yy >= cy), :3] = [128, 118, 138]
a[inner | rim, 3] = 255

out = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
buf = io.BytesIO(); out.save(buf, 'PNG')
key = {'cx': cx, 'cy': cy, 'x0': int(cx - rx), 'y0': int(cy - ry), 'x1': int(cx + rx), 'y1': int(cy + ry), 'size': int(inner.sum())}
W['wall'] = {'src': 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode(), 'w': Wd, 'h': H, 'holes': [holes[i] for i in KEEP] + [key]}
json.dump(W, open(sys.argv[2], 'w'))
out.resize((Wd * 4, H * 4), Image.NEAREST).save(sys.argv[2].replace('.json', '.png'))
print('ok', len(W['wall']['holes']))
