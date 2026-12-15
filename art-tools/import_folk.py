# Cuts a redrawn townsfolk expression sheet (made from make_folk_sheets.py) into 64px portrait frames and
# writes them into FOLK_ART in index.html. Portraits are found as the big squares on the dark sheet
# background, read left to right, top to bottom, in the order the template laid them out.
#   python3 import_folk.py WHO [--preview OUT.png]      (sheet: source-art/townsfolk/WHO.png)
import sys, json, base64, io
import numpy as np
from PIL import Image
from scipy import ndimage
ANIM = ['idle', 'blink', 'talk1', 'talk2']
GENERIC = ['happy', 'stern', 'worried', 'surprised']
FRAMES = {
  'hob': ANIM + ['wary', 'startled', 'sad', 'teary', 'hopeful', 'grave', 'happy', 'stern'],
  'maren': ANIM + ['lit', 'pale'] + GENERIC, 'durik': ANIM + ['forge', 'grim'] + GENERIC,
  'wenna': ANIM + ['soot', 'glow'] + GENERIC,
  **{w: ANIM + GENERIC for w in ['tess', 'aldra', 'brakka', 'pell', 'bram']},
}
F = 64
who = sys.argv[1]; keys = FRAMES[who]
a = np.asarray(Image.open(f'source-art/townsfolk/{who}.png').convert('RGB'))
bg = a[5, 5].astype(int)
fg = np.abs(a.astype(int) - bg).sum(2) > 30
fg = ndimage.binary_fill_holes(ndimage.binary_closing(fg, np.ones((9, 9))))   # dark hair against the dark sheet can split a portrait
lab, n = ndimage.label(fg)
boxes = [sl for sl in ndimage.find_objects(lab) if sl[0].stop - sl[0].start > 100 and sl[1].stop - sl[1].start > 100]
assert len(boxes) == len(keys), f'found {len(boxes)} portraits, expected {len(keys)}'
rowh = min(sl[0].stop - sl[0].start for sl in boxes)
boxes.sort(key=lambda sl: (round(sl[0].start / rowh), sl[1].start))
side = min(min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) for sl in boxes)   # one size, so frames line up
out = {}
for k, sl in zip(keys, boxes):
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    y0, x0 = sl[0].start + (h - side) // 2, sl[1].start + (w - side) // 2
    im = Image.fromarray(a[y0:y0 + side, x0:x0 + side]).resize((F, F), Image.BOX)
    out[k] = im.quantize(64, Image.Quantize.MEDIANCUT, dither=0).convert('RGB')
if '--preview' in sys.argv:
    sh = Image.new('RGB', (4 * F * 3 + 12, -(-len(out) // 4) * (F * 3 + 4)), (34, 34, 41))
    for i, im in enumerate(out.values()): sh.paste(im.resize((F * 3, F * 3), Image.NEAREST), ((i % 4) * (F * 3 + 4), (i // 4) * (F * 3 + 4)))
    sh.save(sys.argv[-1]); sys.exit()
def uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
import artfiles; s = artfiles.load()   # index.html with the art/ files inlined as data URIs
i = s.index('const FOLK_ART = ') + len('const FOLK_ART = '); cur, end = json.JSONDecoder().raw_decode(s[i:])
cur[who] = {k: uri(im) for k, im in out.items()}
s = s[:i] + json.dumps(cur) + s[i + end:]
artfiles.save(s); print(who, 'frames:', ' '.join(out))
