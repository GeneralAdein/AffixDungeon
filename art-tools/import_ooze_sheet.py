# Cuts the 8x6 ooze sheet (source-art/monsters/oozes-sheet.png) into 64px sprites and patches ART.
# Usage: python3 import_ooze_sheet.py [--preview]   (run from art-tools/)
import sys, re, base64, io
from PIL import Image
import numpy as np
from scipy import ndimage
KEYS = '''livingsap ooze grayooze swampooze acidslime livingresin toxicsludge ochrejelly
mudelemental venomjelly tarmonster frostslime boneslime mimicslime gelatinouscube corrosiveooze
bloodooze lavaslime plagueslime livingtar sludgelurker blackpudding crystalslime ectoplasmicooze
necroticslime parasiticooze sludgebeast livingacid shadowooze arcaneooze metallicooze livingquicksilver
fleshooze shapeshiftingooze oblex magmaooze psychicooze sludgegolem slimehydra gibberingmouther
oozedevourer chaosslime voidslime slimehorror gelatinousabomination putridamalgamation abyssalooze amorphoushorror'''.split()
ROW_END = [181, 374, 566, 752, 936, 1143]          # bottom of each row's two label lines
ROW_TOP = [0, 186, 380, 572, 754, 940]
F = 64
a = np.asarray(Image.open('source-art/monsters/oozes-sheet.png').convert('RGB')).astype(int)
H, W, _ = a.shape; bg = np.array([34, 34, 41])
out = {}
for n, key in enumerate(KEYS):
    r, c = divmod(n, 8)
    y0, y1 = ROW_TOP[r], ROW_END[r] - 41
    x0, x1 = round(c * W / 8), round((c + 1) * W / 8)
    cell = a[y0:y1, x0:x1]
    d = np.abs(cell - bg).sum(2)
    fg = d > 22
    lab, k = ndimage.label(fg); sz = ndimage.sum(fg, lab, range(k + 1))
    big = sz.argmax() if k else 0
    by, bx = ndimage.find_objects((lab == big).astype(int))[0]
    keep = sz[lab] >= 6                                   # drop speckle, keep bubbles and drips
    keep = ndimage.binary_fill_holes(keep | (lab == big))
    keep = ndimage.binary_opening(keep, iterations=1) | (lab == big)
    ys, xs = np.nonzero(keep); cy0, cy1, cx0, cx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgb = cell[cy0:cy1, cx0:cx1]; m = keep[cy0:cy1, cx0:cx1]
    h, w = m.shape; s = (F - 1) / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    img = np.zeros((nh, nw, 4), np.uint8)
    for j in range(nh):
        for i in range(nw):
            ya, yb = int(j / s), max(int(j / s) + 1, int((j + 1) / s)); xa, xb = int(i / s), max(int(i / s) + 1, int((i + 1) / s))
            mm = m[ya:yb, xa:xb]
            if mm.mean() > .45:
                cc = rgb[ya:yb, xa:xb][mm]; md = np.median(cc, 0)
                img[j, i, :3] = cc[np.argmin(((cc - md) ** 2).sum(1))]; img[j, i, 3] = 255
    q = Image.fromarray(img, 'RGBA'); al = q.split()[3]
    q = q.convert('RGB').quantize(40, Image.Quantize.MEDIANCUT, dither=0).convert('RGBA'); q.putalpha(al)
    fr = Image.new('RGBA', (F, F)); fr.paste(q, ((F - q.width) // 2, F - q.height), q)
    out[key] = fr
if '--preview' in sys.argv:
    C = 8; sh = Image.new('RGBA', (C * 136, 6 * 136), (40, 40, 46, 255))
    for n, key in enumerate(KEYS):
        sh.alpha_composite(out[key].resize((128, 128), Image.NEAREST), ((n % C) * 136 + 4, (n // C) * 136 + 4))
    sh.save(sys.argv[-1]); sys.exit()
P = '../index.html'; s = open(P).read()
for key, fr in out.items():
    buf = io.BytesIO(); fr.save(buf, 'PNG')
    uri = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    pat = re.compile(r'("' + re.escape(key) + r'":\s*")data:image/png;base64,[A-Za-z0-9+/=]+(")')
    assert len(pat.findall(s)) == 1, key
    s = pat.sub(lambda mm: mm.group(1) + uri + mm.group(2), s)
open(P, 'w').write(s); print('patched', len(out))
