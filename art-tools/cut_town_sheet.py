# Cuts the labelled 6x2 town-building sheet (source-art/buildings-set-3.png, made from make_sheets.py's
# buildings sheet) into town sprites and rewrites USER_ART in index.html.
# Every building gets the same scale, set so the old buildings keep about their old size on the town map,
# and each is anchored at the middle of the widest row of its grass base (as cut_buildings.py does).
#   python3 cut_town_sheet.py [--preview OUT.png]
import sys, json, base64, io, re
import numpy as np
from PIL import Image
from scipy import ndimage
SRC = 'source-art/buildings-set-3.png'
KEYS = [['guild', 'temple', 'tavern', 'shop', 'smithy', 'apothecary'], ['yard', 'cartographer', 'bank', 'square', 'garden', 'gate']]
COLS = [0, 350, 694, 1050, 1399, 1749, 2103]
ROWS = [(0, 306), (350, 650)]                       # stops just above each row's label
a = np.asarray(Image.open(SRC).convert('RGB')).astype(int); bg = a[2:12, 2:12].reshape(-1, 3).mean(0)
P = '../index.html'; s = open(P).read()
i = s.index('const USER_ART = ') + len('const USER_ART = '); old, end = json.JSONDecoder().raw_decode(s[i:])
crops = {}
for r, row in enumerate(KEYS):
    for c, k in enumerate(row):
        cell = a[ROWS[r][0]:ROWS[r][1], COLS[c]:COLS[c + 1]]
        fg = np.abs(cell - bg).sum(2) > 26
        lab, n = ndimage.label(fg); sz = ndimage.sum(fg, lab, range(n + 1)); sz[0] = 0
        keep = (sz[lab] >= max(40, sz.max() * .004)) & (lab > 0)   # the building plus detached bits (smoke, flags)
        keep = ndimage.binary_fill_holes(keep)
        ys, xs = np.nonzero(keep)
        crops[k] = (cell[ys.min():ys.max() + 1, xs.min():xs.max() + 1], keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
# one scale for all: the old sprites' average width over the new ones' (for the buildings that had old art)
had = [k for k in crops if k in old]
S = np.mean([old[k]['w'] for k in had]) / np.mean([crops[k][1].shape[1] for k in had])
out, prev = {}, []
for row in KEYS:
    for k in row:
        rgb, m = crops[k]; h, w = m.shape; nh, nw = round(h * S), round(w * S)
        res = np.zeros((nh, nw, 4), np.uint8)
        for j in range(nh):
            for x in range(nw):
                y0, y1 = int(j / S), max(int(j / S) + 1, int((j + 1) / S)); x0, x1 = int(x / S), max(int(x / S) + 1, int((x + 1) / S))
                mm = m[y0:y1, x0:x1]
                if mm.mean() > .45:
                    cc = rgb[y0:y1, x0:x1][mm]; md = np.median(cc, 0)
                    res[j, x, :3] = cc[np.argmin(((cc - md) ** 2).sum(1))]; res[j, x, 3] = 255
        im = Image.fromarray(res, 'RGBA'); im = im.crop(im.getbbox()); al = im.split()[3]
        im = im.convert('RGB').quantize(48, Image.Quantize.MEDIANCUT, dither=0).convert('RGBA'); im.putalpha(al)
        mk = np.asarray(im)[..., 3] > 0; H, W = mk.shape
        rows = [y for y in range(int(H * .5), H) if mk[y].any()]
        widest = max(rows, key=lambda y: np.ptp(np.nonzero(mk[y])[0]))
        xw = np.nonzero(mk[widest])[0]
        b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
        out[k] = {'src': 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode(), 'w': W, 'h': H,
                  'ax': round((xw.min() + xw.max() + 1) / 2, 1), 'ay': widest}
        prev.append(im); print(k, W, H, out[k]['ax'], out[k]['ay'], ' old', (old[k]['w'], old[k]['h'], old[k]['ax'], old[k]['ay']) if k in old else '')
if '--preview' in sys.argv:
    Z = 4; sh = Image.new('RGBA', (sum(p.width * Z + 8 for p in prev[:6]), 2 * (max(p.height for p in prev) * Z + 8)), (40, 40, 46, 255))
    for n, p in enumerate(prev):
        x = sum(q.width * Z + 8 for q in prev[(n // 6) * 6:n]); y = (n // 6) * (max(q.height for q in prev) * Z + 8)
        sh.alpha_composite(p.resize((p.width * Z, p.height * Z), Image.NEAREST), (x, y))
    sh.save(sys.argv[-1]); sys.exit()
s = s[:i] + json.dumps(out) + s[i + end:]
open(P, 'w').write(s); print('USER_ART rewritten:', len(out))
