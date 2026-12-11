# Cuts an 8-across labelled monster sheet into 64px sprites and patches ART (run from art-tools/).
#   python3 import_sheet.py SHEET_NAME [--preview OUT.png]
# Each sheet is listed in SHEETS: its image, the ART keys in grid order, and the bottom y of each
# row's two label lines (the sprite area is everything between the previous row's labels and this one's).
import sys, re, base64, io
from PIL import Image
import numpy as np
from scipy import ndimage
SHEETS = {
  'oozes': ('oozes-sheet.png', '''livingsap ooze grayooze swampooze acidslime livingresin toxicsludge ochrejelly
mudelemental venomjelly tarmonster frostslime boneslime mimicslime gelatinouscube corrosiveooze
bloodooze lavaslime plagueslime livingtar sludgelurker blackpudding crystalslime ectoplasmicooze
necroticslime parasiticooze sludgebeast livingacid shadowooze arcaneooze metallicooze livingquicksilver
fleshooze shapeshiftingooze oblex magmaooze psychicooze sludgegolem slimehydra gibberingmouther
oozedevourer chaosslime voidslime slimehorror gelatinousabomination putridamalgamation abyssalooze amorphoushorror''',
     [181, 374, 566, 752, 936, 1143], False),
  'sheet0': ('sheet0.png', '''ant rat bat slime gristlejaw motherweave varric kalzir
drownedbishop goldenshade maplessone crownless hillgiant magmacolossus brimstonebrute frostgiant
ironcolossus eyeofthedeep firegiant tempest chaindemon elderfiredragon stonegiant dreameater
clockworkbehemoth ashentormentor cyclops thousandeyedwatcher voiddragon glacierelemental flayerprince obsidiansentinel
ettin mawofnothing stormdragon earthshaker cinderduke runicjuggernaut stormgiant hollowking
gravewyrm abyssalwarlord titanwarden hungeringdark greenslime sewerslime jellyspawn slimecrawler''',
     [183, 377, 570, 756, 941, 1129], True),
  'sheet2': ('sheet2.png', '''slimequeen jellybehemoth slimeking sludgeleviathan shoggoth primordialooze oozetitan sporeling
spider skeleton goblin wolf ghoul scorpion cultist wraith
apparition orb lostsoul willowisp poltergeist residualhaunting shade attachmentspirit
fetch specter phantom ectoplasmicspirit crisisapparition shadowperson yurei banshee
ancestralspirit guardianspirit mare preta pontianak revenant doppelganger elementalspirit
dybbuk lallorona yokai vengefulspirit onryo intelligentspirit draugr portalspirit''',
     [187, 381, 571, 765, 955, 1155], True),
}
# KEEP_SCALE: one shared scale for the whole sheet, so small things stay small
name = sys.argv[1]; img_name, keys, ROW_END, KEEP_SCALE = SHEETS[name]; KEYS = keys.split()
ROW_TOP = [0] + [e + 3 for e in ROW_END[:-1]]
F = 64
a = np.asarray(Image.open('source-art/monsters/' + img_name).convert('RGB')).astype(int)
H, W, _ = a.shape; bg = np.array([34, 34, 41])
out = {}; crops = []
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
    crops.append((key, cell[cy0:cy1, cx0:cx1], keep[cy0:cy1, cx0:cx1]))
biggest = max(max(m.shape) for _, _, m in crops)
for key, rgb, m in crops:
    h, w = m.shape; s = (F - 1) / (biggest if KEEP_SCALE else max(h, w))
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
