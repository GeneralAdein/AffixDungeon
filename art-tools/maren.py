"""Sister Maren's extra faces (lit warm by the Flame, and pale and cold), painted over her portrait (33x33),
and the first Keeper's reliquary as found in a dungeon room (48x48, a 16x16 grid at 3x).
Usage: python3 maren.py maren.png out.json  -> {"lit": dataURI, "pale": ..., "reliquary": ...}"""
import sys, json, base64, io
from PIL import Image

def uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

m = Image.open(sys.argv[1]).convert('RGB')
lit, pale = m.copy(), m.copy()
for y in range(33):
    for x in range(33):
        r, g, b = m.getpixel((x, y))
        t = max(0, (y - 4) / 29)   # candlelight from below
        lit.putpixel((x, y), (min(255, int(r * (.8 + .3 * t) + 30 * t)), min(255, int(g * (.72 + .18 * t) + 8 * t)), int(b * (.55 + .1 * t))))
        l = (r * 30 + g * 59 + b * 11) // 100   # drained of colour, cold and blue
        pale.putpixel((x, y), (int(l * .78 + r * .12), int(l * .82 + g * .12), min(255, int(l * .9 + b * .2 + 14))))
P = {'k': (22, 20, 24), 'g': (70, 66, 76), 'G': (104, 98, 110), 'h': (140, 134, 146), 'w': (236, 226, 200), 'y': (255, 214, 110), 'o': (255, 150, 60), 'e': (210, 170, 70), 'q': (40, 38, 44)}
G = ['................',
     '................',
     '.......y........',
     '......yoy.......',
     '.......o........',
     '.......w........',
     '......kwk.......',
     '..kkkkkkkkkkkk..',
     '..kGGGGGGGGGGk..',
     '..kGhhhhhhhhGk..',
     '..kGheeeeeehGk..',
     '..kGhhhhhhhhGk..',
     '..kggggggggggk..',
     '..kkkkkkkkkkkk..',
     '..qqqqqqqqqqqq..',
     '................']
rel = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
for y, row in enumerate(G):
    for x, ch in enumerate(row):
        c = P.get(ch)
        if c:
            for dy in range(3):
                for dx in range(3): rel.putpixel((x * 3 + dx, y * 3 + dy), c + (255,))
json.dump({'lit': uri(lit), 'pale': uri(pale), 'reliquary': uri(rel)}, open(sys.argv[2], 'w'))
sh = Image.new('RGB', (3 * 206 + 200, 214), (20, 22, 30))
for i, im in enumerate([m, lit, pale]): sh.paste(im.resize((198, 198), Image.NEAREST), (8 + i * 206, 8))
sh.paste(rel.resize((192, 192), Image.NEAREST), (8 + 3 * 206, 8), rel.resize((192, 192), Image.NEAREST))
sh.save(sys.argv[2].replace('.json', '_preview.png'))
