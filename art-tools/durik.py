"""Durik Ironhand's extra faces, painted over his portrait (33x33): lit red by the forge, and grim in shadow.
Usage: python3 durik.py durik.png out.json  -> {"forge": dataURI, "grim": dataURI}"""
import sys, json, base64, io
from PIL import Image
def uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()
d = Image.open(sys.argv[1]).convert('RGB')
forge, grim = d.copy(), d.copy()
for y in range(33):
    for x in range(33):
        r, g, b = d.getpixel((x, y))
        t = max(0, (x - 6) / 27) * .6 + max(0, (y - 10) / 23) * .4   # forge light from the lower right
        forge.putpixel((x, y), (min(255, int(r * (.62 + .45 * t) + 40 * t)), int(g * (.5 + .22 * t)), int(b * (.42 + .1 * t))))
        s = 1 - max(0, (y - 2) / 31) * .35   # shadow falling over the brow
        l = (r * 30 + g * 59 + b * 11) // 100
        grim.putpixel((x, y), (int((r * .55 + l * .45) * .62 * s), int((g * .55 + l * .45) * .62 * s), int((b * .55 + l * .45) * .7 * s)))
json.dump({'forge': uri(forge), 'grim': uri(grim)}, open(sys.argv[2], 'w'))
sh = Image.new('RGB', (3 * 206 + 8, 214), (20, 22, 30))
for i, im in enumerate([d, forge, grim]): sh.paste(im.resize((198, 198), Image.NEAREST), (8 + i * 206, 8))
sh.save(sys.argv[2].replace('.json', '_preview.png'))
