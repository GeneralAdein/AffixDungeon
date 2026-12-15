"""The game's art lives in PNG files under art/, and index.html points at them.

The import and paint scripts in this folder were written when every sprite sat inside
index.html as a data: URI, and they still work that way: they call load() to get
index.html with every art/ reference turned back into a data URI, change what they
need, and call save(). save() writes each data URI out to a file under art/, swaps the
URI for the file's path (plus ?v=<hash> so browsers notice a changed sprite), and
deletes art files nothing points at any more.

    python3 artfiles.py              # externalize any data: URIs left in index.html
    python3 artfiles.py --inline OUT # write a single-file copy with all art embedded

Files are named after where they sit in index.html: art/<group>/<key>.png, for example
art/monsters/rat.png or art/townsfolk/hob/idle.png.
"""
import base64, hashlib, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
ART = os.path.join(ROOT, 'art')

# index.html name -> folder under art/
GROUPS = {'ART': 'monsters', 'BART': 'buildings', 'WALL': 'wall', 'HERO_ART': 'heroes',
          'HERO_CLS_ART': 'heroes', 'TOWN_BG': 'town', 'ISO_ART': 'town/iso', 'USER_ART': 'town/buildings',
          'QUEST_NPC': 'npc', 'HOB_GRAVE': 'hob', 'HOB_ART': 'hob', 'FOLK_ART': 'townsfolk',
          'WART': 'wenna', 'MART': 'maren', 'DART': 'durik', 'TOWNFOLK': 'townfolk',
          'TILE_WALL': 'tiles', 'TILE_FLOOR': 'tiles', 'OART': 'objects', 'OART2': 'objects',
          'OART3': 'objects', 'OART4': 'objects', 'STYLE': 'ui'}
# a lone constant (const TOWN_BG = "data:...") has no key, so it is named after itself
SOLO = {'HERO_ART': 'hero', 'TOWN_BG': 'town_bg', 'HOB_GRAVE': 'grave', 'TILE_WALL': 'wall', 'TILE_FLOOR': 'floor'}

URI = re.compile(r'data:image/png;base64,[A-Za-z0-9+/=]+')
REF = re.compile(r'(?<![\w/.])art/[A-Za-z0-9_/.-]+?\.png(?:\?v=[0-9a-f]+)?')
STMT = re.compile(r'^[ \t]*(?:const|let|var)\s+(\w+)|^[ \t]*Object\.assign\((\w+)', re.M)


def load():
    """index.html with every art/ reference replaced by its data URI."""
    s = open(INDEX).read()

    def inline(m):
        path = os.path.join(ROOT, m.group().split('?')[0])
        if not os.path.isfile(path): return m.group()
        return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()
    return REF.sub(inline, s)


def _keypath(text):
    """Object keys open at the end of text: the path of the value that follows it."""
    stack, pending, prev, i, n = [], None, None, 0, len(text)
    while i < n:
        c = text[i]
        if c in '"\'`':
            j = i + 1
            while j < n and text[j] != c: j += 2 if text[j] == '\\' else 1
            prev = text[i + 1:j]; i = j + 1; continue
        if c.isalnum() or c in '_$':
            j = i
            while j < n and (text[j].isalnum() or text[j] in '_$'): j += 1
            prev = text[i:j]; i = j; continue
        if c == ':': pending = prev
        elif c in '{[': stack.append(pending); pending = None
        elif c in '}]':
            if stack: stack.pop()
            pending = None
        elif c in ',;=': pending = None
        i += 1
    return [k for k in stack if k] + ([pending] if pending else [])


def _name(s, pos, stmts):
    """art/<group>/<key path>.png for the data URI at pos."""
    style = s.rfind('<style', 0, pos) > s.rfind('</style>', 0, pos)
    if style:
        g, start = 'STYLE', s.rfind('\n', 0, pos) + 1
    else:
        g, start = 'MISC', s.rfind('\n', 0, pos) + 1
        for st in reversed(stmts):
            if st[0] <= pos: g, start = st[1], st[0]; break
    keys = _keypath(s[start:pos])
    keys = [re.sub(r'[^A-Za-z0-9_-]', '_', k) for k in keys if k not in ('art', 'src')]
    if g == 'STYLE' and keys == ['image']: keys = ['townfill']   # .townfill{background-image:url(...)}
    if not keys: keys = [SOLO.get(g, g.lower())]
    return 'art/' + GROUPS.get(g, g.lower()) + '/' + '/'.join(keys or ['img']) + '.png'


def save(s):
    """Write index.html, moving every data: PNG into art/ first."""
    stmts = [(m.start(), m.group(1) or m.group(2)) for m in STMT.finditer(s)]
    taken, out, last = {}, [], 0
    for m in URI.finditer(s):
        data = base64.b64decode(m.group().split(',', 1)[1])
        h = hashlib.sha1(data).hexdigest()[:8]
        name = _name(s, m.start(), stmts)
        base, k = name[:-4], 2
        while name in taken and taken[name] != h: name = f'{base}_{k}.png'; k += 1
        taken[name] = h
        path = os.path.join(ROOT, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not (os.path.isfile(path) and open(path, 'rb').read() == data): open(path, 'wb').write(data)
        out.append(s[last:m.start()]); out.append(f'{name}?v={h}'); last = m.end()
    out.append(s[last:]); s = ''.join(out)
    open(INDEX, 'w').write(s)
    # drop art files nothing refers to any more
    used = {os.path.normpath(os.path.join(ROOT, r.split('?')[0])) for r in REF.findall(s)}
    gone = 0
    for d, _, files in os.walk(ART, topdown=False):
        for f in files:
            p = os.path.normpath(os.path.join(d, f))
            if f.endswith('.png') and p not in used: os.remove(p); gone += 1
        if not os.listdir(d): os.rmdir(d)
    return len(taken), gone


if __name__ == '__main__':
    if '--inline' in sys.argv:
        out = sys.argv[sys.argv.index('--inline') + 1]
        open(out, 'w').write(load()); print('wrote', out)
    else:
        n, gone = save(load()); print(f'{n} art files referenced, {gone} unused removed')
