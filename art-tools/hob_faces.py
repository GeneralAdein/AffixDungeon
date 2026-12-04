"""Big Hob's expressions, painted over his grave portrait (33x33).
Usage: python3 hob_faces.py grave.png out.json  -> {"wary":dataURI, ...}"""
import sys, json, base64, io
from PIL import Image
SKIN, SHADE, DARK, WHITE, IRIS, BROW, TEAR, BLUSH = (222,146,112), (197,121,87), (26,16,16), (236,230,216), (70,48,30), (94,60,51), (140,190,230), (214,120,100)
L_EYE, R_EYE = range(13, 17), range(24, 28)
def base(): return Image.open(sys.argv[1]).convert('RGB')
def fill(im, pts, c):
    for p in pts: im.putpixel(p, c)
def clear_brows(im):
    for y in (2, 3, 4, 5):
        for x in list(range(12, 20)) + list(range(21, 28)): im.putpixel((x, y), SKIN)
def brows(im, left, right):   # lists of (x,y)
    clear_brows(im); fill(im, left, BROW); fill(im, right, BROW)
def clear_eyes(im):
    for y in (7, 8, 9, 10, 11):
        for x in list(L_EYE) + list(R_EYE): im.putpixel((x, y), SKIN)
def eye(im, xs, top, rows):    # rows: list of strings of 4 chars over xs: d=dark w=white i=iris .=skin s=shade
    m = {'d': DARK, 'w': WHITE, 'i': IRIS, '.': SKIN, 's': SHADE, 't': TEAR}
    for j, r in enumerate(rows):
        for k, ch in enumerate(r): im.putpixel((xs[k], top + j), m[ch])
def clear_mouth(im):
    for y in (19, 20, 21):
        for x in range(18, 24): im.putpixel((x, y), SKIN)
def mouth(im, pts, c=DARK): clear_mouth(im); fill(im, pts, c)
def flat_brows(dy=0): return [(x, 3 + dy) for x in range(14, 18)] + [(x, 4 + dy) for x in range(13, 19)], [(x, 3 + dy) for x in range(23, 27)] + [(x, 4 + dy) for x in range(22, 28)]
F = {}
# wary: narrowed eyes, brows low and drawn in, mouth a flat line
im = base(); l = [(13,4),(14,4),(15,4),(16,5),(17,5),(18,5),(14,5),(15,5)]; r = [(26,4),(25,4),(24,4),(23,5),(22,5),(21,5),(24,5),(25,5)]
brows(im, l, r); clear_eyes(im)
eye(im, list(L_EYE), 9, ['dddd', 'wiiw']); eye(im, list(R_EYE), 9, ['dddd', 'wiiw'])
mouth(im, [(19,20),(20,20),(21,20),(22,20)]); F['wary'] = im
# startled: brows high, eyes wide with small pupils, mouth open
im = base(); brows(im, *flat_brows(-1)); clear_eyes(im)
eye(im, list(L_EYE), 8, ['dddd', 'wwiw', 'wwdw', 'swws']); eye(im, list(R_EYE), 8, ['dddd', 'wiww', 'wdww', 'swws'])
mouth(im, [(20,19),(21,19),(19,20),(20,20),(21,20),(22,20),(20,21),(21,21)]); F['startled'] = im
# sad: brows tilted up in the middle, heavy lids looking down, mouth turned down
im = base(); l = [(13,5),(14,5),(15,4),(16,4),(17,3),(18,3)]; r = [(27,5),(26,5),(25,4),(24,4),(23,3),(22,3)]
brows(im, l + [(x, y+1) for x, y in l if x in (15,16,17)], r + [(x, y+1) for x, y in r if x in (24,25,23)]); clear_eyes(im)
eye(im, list(L_EYE), 9, ['dddd', 'wiiw']); eye(im, list(R_EYE), 9, ['dddd', 'wiiw'])
mouth(im, [(20,19),(21,19),(19,20),(22,20)]); F['sad'] = im
# teary: sad, with tears
im = F['sad'].copy(); fill(im, [(16,11),(16,12),(13,11),(27,11),(27,12)], TEAR); F['teary'] = im
# hopeful: open eyes, soft raised brows, a small closed smile
im = base(); brows(im, *flat_brows(-1)); clear_eyes(im)
eye(im, list(L_EYE), 8, ['dddd', 'wiiw', 'wiiw']); eye(im, list(R_EYE), 8, ['dddd', 'wiiw', 'wiiw'])
mouth(im, [(19,19),(22,19),(20,20),(21,20)]); fill(im, [(12,12),(28,12)], BLUSH); F['hopeful'] = im
out = {}
for k, im in F.items():
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); out[k] = 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
json.dump(out, open(sys.argv[2], 'w'))
S = 8; sh = Image.new('RGB', (len(F) * (33*S + 8) + 8, 33*S + 16), (20, 22, 30))
for i, im in enumerate(F.values()): sh.paste(im.resize((33*S, 33*S), Image.NEAREST), (8 + i * (33*S + 8), 8))
sh.save(sys.argv[2].replace('.json', '_preview.png'))
