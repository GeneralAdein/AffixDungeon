"""Put a sprite made by import_monster.py into index.html in place of a monster's art.

    python3 patch_monster.py slime            # reads slime.png, replaces ART.slime
"""
import sys, re, base64
key = sys.argv[1]
uri = 'data:image/png;base64,' + base64.b64encode(open(f'{key}.png', 'rb').read()).decode()
import artfiles; s = artfiles.load()   # index.html with the art/ files inlined as data URIs
pat = re.compile(r'("' + re.escape(key) + r'":\s*")data:image/png;base64,[A-Za-z0-9+/=]+(")')
n = len(pat.findall(s)); assert n == 1, f'{n} entries for {key}'
s = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
artfiles.save(s); print('replaced', key)
