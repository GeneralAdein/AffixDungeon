# Builds labelled contact sheets of the game's hero, town-building and townsfolk art, in the same layout as
# the monster sheets (dark background, label under each cell: key on top, description in yellow), so they can
# be redrawn by an image AI and cut back in with import_sheet.py.
#   python3 make_sheets.py OUTDIR
import sys, json, base64, io, math
from PIL import Image, ImageDraw, ImageFont
import numpy as np
OUT = sys.argv[1]
import artfiles; s = artfiles.load()   # index.html with the art/ files inlined as data URIs
def obj(name):
    i = s.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    return json.JSONDecoder().raw_decode(s[i:])[0]
def img(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')
F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
BG = (34, 34, 41)

def css_filter(im, hue=0, sat=1, bright=1):
    """The CSS hue-rotate / saturate / brightness filters the game puts on the hero for each class."""
    a = np.asarray(im).astype(float); rgb = a[..., :3]
    h = math.radians(hue); c, sn = math.cos(h), math.sin(h)
    M = np.array([[.213 + c*.787 - sn*.213, .715 - c*.715 - sn*.715, .072 - c*.072 + sn*.928],
                  [.213 - c*.213 + sn*.143, .715 + c*.285 + sn*.140, .072 - c*.072 - sn*.283],
                  [.213 - c*.213 - sn*.787, .715 - c*.715 + sn*.715, .072 + c*.928 + sn*.072]])
    rgb = rgb @ M.T
    S = np.array([[.213 + .787*sat, .715 - .715*sat, .072 - .072*sat],
                  [.213 - .213*sat, .715 + .285*sat, .072 - .072*sat],
                  [.213 - .213*sat, .715 - .715*sat, .072 + .928*sat]])
    rgb = (rgb @ S.T) * bright
    a[..., :3] = rgb.clip(0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')

def sheet(name, items, cw, ch, art_h, cols=8):
    """items: (key, description, image). Each image is scaled up by a whole number to fit art_h."""
    C = min(cols, len(items)); R = math.ceil(len(items) / C)
    sh = Image.new('RGB', (C * cw, R * ch), BG); d = ImageDraw.Draw(sh)
    for n, (key, desc, im) in enumerate(items):
        x, y = (n % C) * cw, (n // C) * ch
        k = max(1, min((cw - 16) // im.width, art_h // im.height))
        big = im.resize((im.width * k, im.height * k), Image.NEAREST)
        sh.paste(big, (x + (cw - big.width) // 2, y + 8 + art_h - big.height), big)
        d.text((x + 6, y + art_h + 14), key, font=F1, fill=(236, 236, 236))
        d.text((x + 6, y + art_h + 36), desc, font=F2, fill=(214, 200, 120))
    sh.save(f'{OUT}/{name}.png'); print(name, sh.size, len(items))

# heroes: one sprite, tinted per class by CSS (see .cls-* in index.html)
hero = img(json.JSONDecoder().raw_decode(s[s.index('const HERO_ART = ') + 17:])[0])
TINT = {'warrior': (0, 1, 1), 'knight': (200, .8, 1), 'rogue': (100, .7, .85), 'sorcerer': (270, 1.3, 1)}
sheet('heroes', [(k, k.capitalize() + ' (hero)', css_filter(hero, *t)) for k, t in TINT.items()], 240, 250, 192)

# town buildings, as the town draws them (your building art where there is some, the iso art otherwise)
USER, ISO = obj('USER_ART'), obj('ISO_ART')
order = ['guild', 'temple', 'tavern', 'shop', 'smithy', 'apothecary', 'yard', 'cartographer', 'bank', 'square', 'garden', 'gate']
NAMES = {'guild': 'Guild Hall', 'temple': 'Temple', 'tavern': 'Tavern', 'shop': 'General Shop', 'smithy': 'Smithy', 'apothecary': 'Apothecary',
         'yard': 'Training Yard', 'cartographer': 'Cartographer', 'bank': 'Bank', 'square': 'Town Square', 'garden': 'Herb Garden', 'gate': 'Dungeon Gate'}
blds = []
for k in order:
    im = img(USER[k]['src']) if k in USER else img(ISO[k])
    bb = im.getbbox(); blds.append((k, NAMES[k], im.crop(bb)))
sheet('buildings', blds, 300, 320, 250, cols=6)

# townsfolk: each keeper's portrait, then the extra faces the story uses
TF, HOB, MAR, DUR, WAR = obj('TOWNFOLK'), obj('HOB_ART'), obj('MART'), obj('DART'), obj('WART')
folk = [(k, v['name'], img(v['art'])) for k, v in TF.items()]
folk += [(f'hob_{k}', f'Big Hob, {k}', img(v)) for k, v in HOB.items()]
folk += [(f'maren_{k}', f'Sister Maren, {k}', img(v)) for k, v in MAR.items() if k != 'reliquary']
folk += [(f'durik_{k}', f'Durik, {k}', img(v)) for k, v in DUR.items()]
folk += [(f'wenna_{k}', f'Wenna, {k}', img(WAR[k])) for k in ('soot', 'glow') if k in WAR and img(WAR[k]).size[0] <= 40]
sheet('townsfolk', folk, 168, 200, 140)
