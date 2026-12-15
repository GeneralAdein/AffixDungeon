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
  # sprites here dip into the label band, so rows are cut below the labels and each label is masked
  'sheet3': ('sheet3.png', '''jinn inhumanspirit wight dullahan ifrit psychopomp demonicentity mimic
brownbear grizzly polarbear slug worm bee mosquito daddylonglegs
beetle moth firefly walkingstick wasp tarantula wolfspider recluse
redwidow mantis blackrat plaguerat molerat giantrat ratking garter
copperhead rattlesnake coral cobra python mamba fireant carpenterant
leafcutter honeypot armyant trapjaw bulletant queenant goblinarcher kobold''',
     {'names': [148, 343, 538, 733, 924, 1122]}, True),
  # a key starting with _ is cut but not patched in (the knights keep the art made from the user's own knight sprite)
  'sheet4': ('sheet4.png', '''bandit cutpurse goblinshaman koboldtrapper thug cultfanatic hobgoblin orcgrunt
mercenary hedgewitch gnoll lizardfolk troglodyte bugbear orcberserker banditcaptain
assassin pyromancer gladiator warlock darkelf madmonk necromancer _fallenknight
executioner deepdwarf inquisitor orcwarchief squire bowman jester pikeman
swordsman mage priest _knight dreadknight wyrmling drake wyvern
reddragon bluedragon greendragon blackdragon whitedragon golddragon shadowdragon bonedragon''',
     {'names': [148, 343, 539, 733, 923, 1123]}, True),
  # a short one-row sheet; its columns are given because it isn't 8 even cells
  'sheet5': ('sheet5.png', 'elderdragon golem edric ember', {'names': [466], 'cols': [0, 277, 553, 830, 1086]}, True),
  # the four playable heroes; these patch HERO_CLS_ART rather than ART
  'heroes': ('heroes.png', 'hero_warrior hero_knight hero_rogue hero_sorcerer', {'names': [605], 'cols': [0, 543, 1086, 1629, 2172]}, True),
}
# KEEP_SCALE: one shared scale for the whole sheet, so small things stay small
name = sys.argv[1]; img_name, keys, ROW_END, KEEP_SCALE = SHEETS[name]; KEYS = keys.split()
COLS = ROW_END.get('cols') if isinstance(ROW_END, dict) else None
NAMES = ROW_END['names'] if isinstance(ROW_END, dict) else None
if NAMES:   # cut each row just below its labels; the labels themselves get masked out
    ROW_END = [t + 75 for t in NAMES]                     # so ROW_END - 41 = 34px below the name line
    ROW_TOP = [0] + [t + 35 for t in NAMES[:-1]]
else:
    ROW_TOP = [0] + [e + 3 for e in ROW_END[:-1]]
F = 64
a = np.asarray(Image.open('source-art/monsters/' + img_name).convert('RGB')).astype(int)
H, W, _ = a.shape; bg = np.array([34, 34, 41])
out = {}; crops = []
for n, key in enumerate(KEYS):
    r, c = divmod(n, 8)
    y0, y1 = ROW_TOP[r], ROW_END[r] - 41
    x0, x1 = (COLS[c], COLS[c + 1]) if COLS else (round(c * W / 8), round((c + 1) * W / 8))
    cell = a[y0:y1, x0:x1]
    d = np.abs(cell - bg).sum(2)
    fg = d > 22
    if NAMES:   # blank this cell's label: text runs from the cell's left edge until a gap of 10+ columns
        ly0 = NAMES[r] - 3 - y0; ly1 = ly0 + 37
        band = cell[ly0:ly1]
        txt = ((band.min(2) > 160) | ((band[..., 0] > 140) & (band[..., 1] > 130) & (band[..., 2] < 120))).any(0)
        right, gap = 0, 0
        for x in range(len(txt)):
            if txt[x]: right, gap = x, 0
            else:
                gap += 1
                if gap > 10 and right: break
        fg[ly0:ly1, :right + 3] = False
        lab0, k0 = ndimage.label(fg)                     # and any label crumbs left in the band
        main0 = max((lab0 == i).sum() for i in range(1, k0 + 1)) if k0 else 0
        for sl, idx in zip(ndimage.find_objects(lab0), range(1, k0 + 1)):
            n0 = (lab0[sl] == idx).sum()
            if (sl[0].start >= ly0 and n0 < 60) or ((sl[1].start < 3 or sl[1].stop > fg.shape[1] - 3) and n0 < max(200, .08 * main0)): fg[lab0 == idx] = False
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
    C = 8; sh = Image.new('RGBA', (C * 136, (len(KEYS) + 7) // 8 * 136), (40, 40, 46, 255))
    for n, key in enumerate(KEYS):
        sh.alpha_composite(out[key].resize((128, 128), Image.NEAREST), ((n % C) * 136 + 4, (n // C) * 136 + 4))
    sh.save(sys.argv[-1]); sys.exit()
import artfiles; s = artfiles.load()   # index.html with the art/ files inlined as data URIs
for key, fr in out.items():
    if key.startswith('_'): continue
    buf = io.BytesIO(); fr.save(buf, 'PNG')
    uri = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    pat = re.compile(r'("' + re.escape(key) + r'":\s*")data:image/png;base64,[A-Za-z0-9+/=]+(")')
    assert len(pat.findall(s)) == 1, key
    s = pat.sub(lambda mm: mm.group(1) + uri + mm.group(2), s)
artfiles.save(s); print('patched', len(out))
