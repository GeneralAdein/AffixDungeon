"""Wenna's reagent patches and the underground spring, as found in dungeon rooms (48x48, a 16x16 grid at 3x),
plus Wenna Leafsong's sooty and lamplit portraits (33x33, painted over her portrait).
Usage: python3 reagents.py wenna.png out.json   -> {"patch_emberroot": dataURI, ..., "spring": ..., "soot": ..., "glow": ...}"""
import sys, json, base64, io, random
from PIL import Image

ROCK = {'k': (22, 20, 24), 'g': (58, 56, 62), 'G': (84, 80, 88), 'q': (40, 38, 44)}
PATCHES = {
    'emberroot': ({'r': (178, 52, 34), 'R': (226, 92, 52), 'E': (255, 170, 90)}, [
        '................',
        '................',
        '................',
        '.......R........',
        '......Rr..R.....',
        '...R..r..Rr.....',
        '...rR.r.Rr..R...',
        '....rRrRr..Rr...',
        '.....rRErRRr....',
        '...RRrEERr......',
        '..r..rrRr.......',
        '.kgggqrrqgggk...',
        '.gGGgqkkqgGGgk..',
        'kgGggqkqqggGggk.',
        '.kkqqqqqqqqqkk..',
        '................']),
    'glowcap': ({'w': (214, 240, 226), 'c': (150, 214, 196), 'C': (96, 168, 150), 's': (190, 200, 180), 'b': (92, 64, 44)}, [
        '................',
        '................',
        '................',
        '....wwww........',
        '...wccccw.......',
        '..wcCwwCcw..ww..',
        '..CCCCCCCC.wccw.',
        '.....ss...wcCCcw',
        '..ww.ss....CCCC.',
        '.wccwss.....ss..',
        '.CCCCss.....ss..',
        '..ss.ss..ww.ss..',
        'bbssbssbbccbssb.',
        'bbbbbbbbbsbbbbb.',
        '.kkqqqqqqqqqkk..',
        '................']),
    'ironbark': ({'i': (96, 88, 76), 'I': (138, 128, 110), 'J': (176, 166, 146), 'm': (70, 96, 60)}, [
        '................',
        '................',
        '................',
        '................',
        '.....kkkkkk.....',
        '....kIJJIIik....',
        '....kIiIIJik....',
        '....kiIiIiik..m.',
        '...mkIiJiIik.mm.',
        '..mmkiIIiIik.m..',
        '..kIIiiIiiiIIk..',
        '.kIiik.kikkiiIk.',
        'kiik....k...kiik',
        '.kk.........kk..',
        '..kqqqqqqqqqqk..',
        '................']),
    'mirewort': ({'v': (64, 110, 44), 'V': (108, 150, 64), 'y': (190, 200, 96), 'a': (34, 48, 40), 'A': (54, 74, 62)}, [
        '................',
        '................',
        '.....y......y...',
        '.....V..y...V...',
        '..y..V..V..vV...',
        '..V..vV.V..V....',
        '..vV.vV.vV.V..y.',
        '...vVvVvV.vV..V.',
        '....vvVvVvV..vV.',
        '.....vvvvvv.vv..',
        '..aaaaaaaaaaaaa.',
        '.aAAaaAAAaaAAaa.',
        '.aaAAaaaAAaaaAa.',
        '..aaaaaaaaaaaa..',
        '................',
        '................']),
    'ghostbloom': ({'p': (220, 216, 250), 'P': (172, 164, 226), 'o': (255, 240, 200), 'l': (110, 140, 120), 'h': (200, 196, 240)}, [
        '................',
        '...h......h.....',
        '..hph....hph....',
        '..pop...hpPph...',
        '..hPh....pop.h..',
        '...l.h...hPh.ph.',
        '...l.php..l.pop.',
        '...l.hoh..l.hPh.',
        '..ll..l...l..l..',
        '...l..l..ll..l..',
        '...ll.l...l.ll..',
        '.gggqqlqqqlqlqgk',
        '.gGGgqqqgGGgqqgk',
        'kgGggqkqqggGggk.',
        '.kkqqqqqqqqqkk..',
        '................']),
    'wyrmsalt': ({'o': (232, 140, 52), 'O': (255, 200, 110), 'W': (255, 244, 214), 'x': (120, 40, 24), 'X': (60, 26, 22)}, [
        '................',
        '................',
        '................',
        '................',
        '.......W........',
        '......WO........',
        '...W..Oo...W....',
        '..WO..Oo..WO....',
        '..Oo.WOo..Oo.W..',
        '..Oo.Ooo.WOo.Oo.',
        '.XooXOooXOooXoo.',
        'XxXXxXxXXxXxXxXX',
        'XXxXXXXxXXXXxXX.',
        '.XXXXXXXXXXXXX..',
        '................',
        '................']),
}
SPRING = ({'b': (40, 92, 140), 'B': (70, 140, 190), 'W': (190, 230, 250), 'd': (26, 56, 90)}, [
    '................',
    '................',
    '................',
    '................',
    '....kgggggggk...',
    '..kgGGgggGGggk..',
    '.kgddbbbbbbddgk.',
    '.gdbbBBbbbBbbdg.',
    'kgdbBWbbBWBbbdgk',
    'kgdbbbBbbbbbBdgk',
    '.gddbbbbBbbbddg.',
    '.kgdddddddddddk.',
    '..kgGGgggGGgk...',
    '...kkqqqqqqkk...',
    '................',
    '................'])


def paint(pal, grid):
    P = dict(ROCK); P.update(pal)
    im = Image.new('RGBA', (48, 48), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            c = P.get(ch)
            if c:
                for dy in range(3):
                    for dx in range(3): im.putpixel((x * 3 + dx, y * 3 + dy), c + (255,))
    return im


def uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


out, previews = {}, []
for k, (pal, grid) in PATCHES.items():
    im = paint(pal, grid); out['patch_' + k] = uri(im); previews.append(im)
im = paint(*SPRING); out['spring'] = uri(im); previews.append(im)

# Wenna's portraits: soot smudges after an explosion, and lit green from below by a lantern held low
w = Image.open(sys.argv[1]).convert('RGB')
skin = lambda c: c[0] > 140 and c[0] - c[2] > 60
rnd = random.Random(4)
soot = w.copy()
skinpts = [(x, y) for y in range(33) for x in range(33) if skin(w.getpixel((x, y)))]
for cx, cy in [skinpts[i] for i in rnd.sample(range(len(skinpts)), 7)]:   # smudges, not speckles
    for y in range(cy - 2, cy + 3):
        for x in range(cx - 3, cx + 3):
            if 0 <= x < 33 and 0 <= y < 33 and skin(w.getpixel((x, y))) and (x - cx) ** 2 / 9 + (y - cy) ** 2 / 4 <= 1.2:
                r, g, b = soot.getpixel((x, y)); m = (r + g + b) / 3 * .38
                soot.putpixel((x, y), (int(m + 6), int(m + 4), int(m + 4)))
for x, y in [(9, 2), (12, 1), (22, 1), (27, 3), (30, 6), (5, 5), (17, 0), (25, 0)]:   # frizzed, smoking hair
    soot.putpixel((x, y), (120, 118, 124))
    if y + 1 < 33: soot.putpixel((x, y + 1), (90, 88, 96))
glow = w.copy()
for y in range(33):
    for x in range(33):
        r, g, b = glow.getpixel((x, y))
        t = max(0, (y - 6) / 27)   # lantern light from below
        d = .62 + .25 * t
        glow.putpixel((x, y), (int(r * d * .82), min(255, int(g * d + 46 * t)), min(255, int(b * d + 22 * t))))
out['soot'] = uri(soot); out['glow'] = uri(glow)
json.dump(out, open(sys.argv[2], 'w'))
S = 4
sh = Image.new('RGBA', (len(previews) * (48 * S + 8) + 8, 48 * S + 16 + 33 * 6 + 8), (20, 22, 30, 255))
for i, im in enumerate(previews): sh.paste(im.resize((48 * S, 48 * S), Image.NEAREST), (8 + i * (48 * S + 8), 8), im.resize((48 * S, 48 * S), Image.NEAREST))
for i, im in enumerate([w, soot, glow]): sh.paste(im.resize((33 * 6, 33 * 6), Image.NEAREST), (8 + i * (33 * 6 + 8), 48 * S + 16))
sh.save(sys.argv[2].replace('.json', '_preview.png'))
