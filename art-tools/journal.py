"""Edric Fenn's journal, as found lying in a dungeon room (48x48, drawn on a 16x16 grid at 3x)."""
import sys, base64, io
from PIL import Image
P = {'.': None, 'k': (26,16,16), 'b': (92,52,34), 'B': (122,72,44), 'h': (150,96,58), 'p': (226,212,182), 'P': (196,180,150),
     'e': (255,150,60), 'E': (255,214,120), 'r': (178,60,30), 's': (60,40,30)}
G = [
 '................',
 '................',
 '...kkkkkkkkkk...',
 '..kBBBBBBBBBBk..',
 '..kBhhhhhhhhBkk.',
 '..kBhBBrrBBhBkpk',
 '..kBhBreErBhBkpk',
 '..kBhBrEEeBhBkpk',
 '..kBhBreerBhBkPk',
 '..kBhBBrrBBhBkpk',
 '..kBhhhhhhhhBkpk',
 '..kBBBBBBBBBBkPk',
 '..kbbbbbbbbbbkk.',
 '...kkkkkkkkkk...',
 '..ssssssssssss..',
 '................']
im = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
for y, row in enumerate(G):
    for x, ch in enumerate(row):
        c = P[ch]
        if c:
            for dy in range(3):
                for dx in range(3): im.putpixel((x*3+dx, y*3+dy+3), c + (255 if ch != 's' else 110,))
b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
open(sys.argv[1], 'w').write('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode())
im.resize((192, 192), Image.NEAREST).save(sys.argv[1] + '.png')
