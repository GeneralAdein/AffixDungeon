# Builds one labelled sheet per townsperson, 4 frames across, for redrawing as portrait sprite sheets.
# Row 1 is the talk/blink animation; the rows below are expressions. Each cell starts with the art the game
# has now (the base portrait, or the story face where one exists) so an image AI has a reference to redraw.
# Labels follow the monster-sheet layout (key on top, description in yellow) so import_sheet.py can cut them back.
#   python3 make_folk_sheets.py OUTDIR
import sys, json, base64, io, math, os
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
import artfiles; s = artfiles.load()   # index.html with the art/ files inlined as data URIs
def obj(name):
    i = s.index('const ' + name + ' = ') + len('const ' + name + ' = ')
    return json.JSONDecoder().raw_decode(s[i:])[0]
def img(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGBA')
F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
BG = (34, 34, 41); CW, CH, ART_H = 256, 300, 224

TF, HOB, MAR, DUR, WAR = obj('TOWNFOLK'), obj('HOB_ART'), obj('MART'), obj('DART'), obj('WART')
HOB = dict(HOB, grave=json.JSONDecoder().raw_decode(s[s.index('const HOB_GRAVE = ') + 18:])[0])
ANIM = [('idle', 'idle, mouth closed'), ('blink', 'eyes shut'), ('talk1', 'talking, mouth open'), ('talk2', 'talking, mouth half open')]
GENERIC = [('happy', 'smiling, warm'), ('stern', 'stern, displeased'), ('worried', 'worried, brow up'), ('surprised', 'surprised, eyes wide')]
# story faces the game already uses, per keeper (they replace generic ones they'd duplicate)
STORY = {
  'tavern': [('wary', 'wary, guarded', HOB['wary']), ('startled', 'startled', HOB['startled']), ('sad', 'sad', HOB['sad']),
             ('teary', 'teary, holding it in', HOB['teary']), ('hopeful', 'hopeful', HOB['hopeful']), ('grave', 'grave, mourning', HOB['grave']),
             ('happy', 'laughing, warm', None), ('stern', 'stern, displeased', None)],
  'temple': [('lit', 'lit by the candle, calm', MAR['lit']), ('pale', 'pale, unwell', MAR['pale'])] + [(k, d, None) for k, d in GENERIC],
  'smithy': [('forge', 'at the forge, glowing', DUR['forge']), ('grim', 'grim, burdened', DUR['grim'])] + [(k, d, None) for k, d in GENERIC],
  'apothecary': [('soot', 'soot-covered, after the blast', WAR['soot']), ('glow', 'glowing with herb-light', WAR['glow'])] + [(k, d, None) for k, d in GENERIC],
}
WHO = {'shop': 'tess', 'tavern': 'hob', 'guild': 'aldra', 'yard': 'brakka', 'temple': 'maren', 'apothecary': 'wenna',
       'smithy': 'durik', 'bank': 'pell', 'cartographer': 'bram'}
made = []
for b, f in TF.items():
    first = WHO[b]
    base = img(f['art'])
    cells = [(k, d, base) for k, d in ANIM] + [(k, d, img(a) if a else base) for k, d, a in STORY.get(b, [(k, d, None) for k, d in GENERIC])]
    R = math.ceil(len(cells) / 4)
    sh = Image.new('RGB', (4 * CW, R * CH), BG); dr = ImageDraw.Draw(sh)
    for n, (k, d, im) in enumerate(cells):
        x, y = (n % 4) * CW, (n // 4) * CH
        z = max(1, min((CW - 24) // im.width, ART_H // im.height))
        big = im.resize((im.width * z, im.height * z), Image.NEAREST)
        sh.paste(big, (x + (CW - big.width) // 2, y + 8 + ART_H - big.height), big)
        dr.text((x + 6, y + ART_H + 16), f'{first}_{k}', font=F1, fill=(236, 236, 236))
        dr.text((x + 6, y + ART_H + 38), d, font=F2, fill=(214, 200, 120))
    name = f'folk_{first}'
    sh.save(f'{OUT}/{name}.png'); made.append(name); print(name, f['name'], sh.size, len(cells), 'frames')
print(len(made), 'sheets')
