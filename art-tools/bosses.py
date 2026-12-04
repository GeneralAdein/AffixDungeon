"""The eight bosses that guard every 10th floor, one for each townsperson's story.

    python3 bosses.py      # writes bosses.png (preview sheet) and bosses.json (data URIs)
"""
import os, sys, base64, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pxlib
from pxlib import *
import ghosts, deep

GOLD = ['#4a3008', '#8a5c10', '#c89424', '#f0cc5a', '#fff2b0']
IRON = ['#1e2228', '#3a4048', '#5c646e', '#8a929c', '#bcc4cc']
BONE = ['#4a4438', '#7a7262', '#aaa290', '#d8d0bc']


def X(side):
    return (lambda x: x) if side == 1 else (lambda x: W - x)


def crown(s, cx, y, broken=False):
    pts = [(cx - 7, y + 4), (cx - 7, y - 3), (cx - 4, y + 1), (cx - 1, y - 5), (cx + 1, y), (cx + 3, y - 5), (cx + 4, y + 1), (cx + 7, y - 3), (cx + 7, y + 4)]
    if broken:
        pts = [(cx - 7, y + 4), (cx - 7, y - 3), (cx - 4, y + 1), (cx - 1, y - 5), (cx + 1, y + 1), (cx + 3, y + 2), (cx + 7, y + 1), (cx + 7, y + 4)]
    s.add(poly(pts), GOLD, soft=.8)
    s.px([(cx - 1, y), (cx + 4, y + 2)], '#ff3040'); s.px([(cx - 5, y + 2)], '#40a0ff')


def ratking():
    s = Sprite('#08060a')
    FUR = ['#2a2420', '#4a3e34', '#6e5e4e', '#968470', '#bca88e']
    s.add(chain([(30, 40), (40, 44), (46, 38), (44, 30)], 2, .6), ['#5a3a3a', '#8a5a5a', '#b88080', '#e0a8a8'])  # tail
    s.add(ellipse(24, 32, 14, 12), FUR, soft=1.8, dither=True)
    s.add(ellipse(24, 16, 9, 8), FUR, soft=1.2)
    s.add(poly([(17, 18), (31, 18), (24, 28)]), FUR, bias=.1)  # snout
    for side in (1, -1):
        x = X(side)
        s.add(ellipse(x(15), 8, 4, 4.5), ['#5a3a3a', '#8a5a5a', '#c08888', '#e8b0b0'])  # ears
        s.add(chain([(x(13), 30), (x(8), 38), (x(10), 44)], 2.6, 1.8), FUR)
        s.px([(x(8), 45), (x(10), 46), (x(12), 45)], '#e8e0c8')
    s.px([(20, 15), (21, 15), (27, 15), (28, 15)], '#ff2020')
    s.px([(23, 27), (24, 27), (25, 27)], '#1a0a0a'); s.px([(23, 28), (25, 28)], '#f4f0e0')  # teeth
    crown(s, 24, 6)
    for (x, y) in [(5, 42), (41, 46), (11, 46)]:  # the swarm
        s.add(ellipse(x, y, 3.4, 2), FUR, flat=1); s.px([(x - 2, y - 1)], '#ff2020')
    return s


def motherweave():
    s = Sprite('#06040a')
    CH = ['#140c18', '#2a1a30', '#442a4a', '#62406a', '#8a5e90']
    for side in (1, -1):
        x = X(side)
        for (a, b, c) in [((18, 22), (8, 12), (2, 18)), ((17, 26), (6, 22), (1, 30)), ((17, 30), (6, 34), (3, 44)), ((19, 34), (11, 42), (9, 47))]:
            s.add(chain([(x(a[0]), a[1]), (x(b[0]), b[1]), (x(c[0]), c[1])], 1.6, .7), CH, bias=.05)
    s.add(ellipse(24, 34, 12, 11), CH, soft=1.8, dither=True)  # abdomen
    s.add(poly([(24, 28), (27, 33), (24, 38), (21, 33)]), ['#6a0a10', '#a01820', '#e02a30', '#ff6a5a'], flat=2)  # hourglass
    s.add(ellipse(24, 18, 7, 6), CH, soft=1.2)
    for (x, y) in [(21, 16), (23, 15), (25, 15), (27, 16), (22, 18), (26, 18)]: s.px([(x, y)], '#ff3030')
    s.add(chain([(21, 23), (20, 26)], .8) | chain([(27, 23), (28, 26)], .8), BONE, flat=2)  # fangs
    for (x, y) in [(6, 6), (40, 4), (44, 12)]:  # egg sacs in the webs
        s.add(ellipse(x, y, 3, 3.6), ['#a8a090', '#c8c0b0', '#e8e0d0', '#ffffff'], flat=2)
    s.maskpx(chain([(6, 9), (14, 20)], .3) | chain([(40, 7), (32, 16)], .3) | chain([(44, 15), (33, 20)], .3), '#d8d8e0')
    return s


def varric():
    s = Sprite('#04060a')
    GHOST = ['#1a2a3a', '#2e4a62', '#4a7090', '#7aa0c0', '#b0d0ec']
    cape = poly([(16, 12), (32, 12), (40, 44), (34, 40), (28, 46), (20, 40), (13, 46), (8, 42)])
    s.add(cape, ['#2a0a0e', '#4a1218', '#6e1e24', '#922c32'], dither=True)
    s.erase |= cape & (yy > 38) & (NOISE > .55)
    s.add(rect(18, 32, 22, 46) | rect(26, 32, 30, 46), IRON, soft=.8)
    s.add(poly([(15, 14), (33, 14), (32, 30), (16, 30)]), IRON, soft=1)
    s.add(rect(17, 30, 31, 34), ['#2a1a0c', '#4a3018', '#6e4a26', '#94683a'])
    s.add(poly([(17, 2), (31, 2), (32, 13), (16, 13)]), IRON, soft=.8)  # great helm
    s.px([(x, 7) for x in range(19, 30)], '#000000'); s.px([(21, 7), (22, 7), (26, 7), (27, 7)], '#7ff0ff')
    s.add(chain([(24, 2), (24, -2)], .8), ['#6a1018', '#a01820', '#d02a30', '#ff5a4a'])  # plume
    s.add(poly([(4, 16), (14, 16), (14, 30), (9, 36), (4, 30)]), ['#2a2a30', '#4a4a56', '#6e6e7c', '#9a9aa8'], soft=1)  # shield
    s.add(poly([(8, 20), (10, 20), (10, 30), (8, 30)]) | poly([(6, 24), (12, 24), (12, 26), (6, 26)]), ['#6a1018', '#a01820', '#d02a30', '#ff5a4a'], flat=2)
    s.add(chain([(34, 40), (40, 18), (45, 0)], 1.1, .7), WOODEN := ['#2a1808', '#4a2e14', '#6e4820', '#946630'])
    s.add(chain([(33, 18), (38, 24)], 2.4), IRON)
    for (x, y) in [(3, 40), (44, 30), (40, 8)]: s.px([(x, y)], '#7ff0ff')
    return s


def kalzir():
    import dragons
    pxlib.FLAT['on'] = True
    s = dragons.dragon(['#2a0602', '#6a1404', '#b83a0a', '#f07a1a', '#ffd04a'], ['#7a2a08', '#c05a14', '#f09a2a', '#ffe070'],
                       ['#1a0602', '#3a0e04', '#6a1a08', '#a0300e'], ['#2a2a2a', '#4a4a4a', '#6a6a6a', '#9a9a9a'], eye='#ffffff', k=1.08, horns=3)
    for (x, y) in [(4, 44), (10, 46), (38, 46), (44, 44), (24, 47)]:  # the burning hoard
        s.add(ellipse(x, y, 2.6, 1.4), GOLD, flat=3)
    s.px([(6, 40), (42, 40), (2, 36)], '#ffd04a')
    return s


def drownedbishop():
    s = Sprite('#020608')
    SEA = ['#06141a', '#0e2a34', '#1a4650', '#2e6a72', '#5a9a9a']
    s.add(ghosts.robe(24, 10, 46, 9, 8, 5), SEA, dither=True, soft=1.8)
    s.add(ellipse(24, 14, 5, 5.5), ['#3a4a44', '#5a6e66', '#7e968c', '#a8bcb2'], soft=1)
    s.add(poly([(18, 10), (30, 10), (27, -1), (24, -4), (21, -1)]), ['#c8c0a0', '#e0d8b8', '#f4ecd0', '#ffffff'], soft=.8)  # mitre
    s.add(poly([(23, 0), (25, 0), (25, 9), (23, 9)]) | poly([(21, 3), (27, 3), (27, 5), (21, 5)]), GOLD, flat=3)
    s.px([(22, 13), (26, 13)], '#40ffd0'); s.px([(23, 17), (24, 17), (25, 17)], '#06141a')
    s.add(chain([(36, 46), (37, 6)], .9), GOLD, flat=2)  # crozier
    s.add(chain([(37, 6), (40, 2), (42, 5), (40, 8)], .9), GOLD, flat=2)
    s.add(chain([(14, 22), (10, 30), (12, 36)], 1.8), SEA)
    s.add(ellipse(12, 39, 2.6, 2.8), GOLD, flat=2)  # censer
    for (x, L) in [(16, 6), (22, 4), (29, 7), (33, 5)]:  # seaweed and dripping water
        s.add(chain([(x, 30), (x + 1, 30 + L), (x - 1, 30 + L * 2)], .6), ['#0a3a1a', '#1a5a2a', '#2e7a3a', '#4a9a4a'])
    for (x, y) in [(8, 44), (40, 42), (18, 47)]: s.px([(x, y)], '#8ad8ff')
    return s


def goldenshade():
    s = Sprite('#1a1004')
    G = ['#4a3008', '#8a5c10', '#c89424', '#f0cc5a', '#fff2b0']
    s.add(ghosts.wavy_hem(24, 6, 12, 44, flare=4, tails=5, depth=6), G, soft=2.2, dither=True, bias=.05)
    ghosts.hands(s, [(13, 22), (6, 18), (4, 12)], G, 2)
    ghosts.eyes(s, 24, 15, 'angry', '#ffffff', gap=4); ghosts.mouth(s, 24, 22, 'grin', '#2a1a04')
    rng = np.random.default_rng(3)
    for i in range(10):  # coins swirling around it
        a = i / 10 * 6.28; x, y = 24 + 21 * np.cos(a), 24 + 19 * np.sin(a)
        s.add(ellipse(x, y, 1.8, 1.5), GOLD, flat=3)
    s.add(chain([(4, 12), (2, 8)], 1), GOLD, flat=2)
    return s


def maplessone():
    s = deep.horror('hungeringdark')
    for (a, L) in [(30, 14), (150, 12), (260, 15), (330, 10)]:  # broken compass needles
        ang = np.radians(a); x0, y0 = 24, 24
        s.add(chain([(x0, y0), (x0 + L * np.cos(ang), y0 + L * np.sin(ang))], .9, .3), ['#6a0a10', '#a01820', '#e02a30', '#ff6a5a'], bias=.2)
    s.add(ellipse(24, 24, 4, 4) & ~ellipse(24, 24, 2.4, 2.4), GOLD, flat=3)
    return s


def crownless():
    s = Sprite('#020104')
    ROBE = ['#0a0612', '#160c24', '#24143a', '#341e52', '#4a2c70']
    s.add(ghosts.robe(24, 12, 46, 10, 9, 5), ROBE, dither=True, soft=2)
    s.add(ellipse(24, 15, 5.5, 6.5), BONE, soft=1)  # skull
    s.px([(21, 14), (22, 14), (21, 15), (26, 14), (27, 14), (27, 15)], '#000000'); s.px([(21, 14), (27, 14)], '#c070ff')
    s.px([(22, 19), (24, 19), (26, 19), (23, 20), (25, 20)], '#1a1814')
    crown(s, 24, 4, broken=True)  # a broken crown floating above
    for side in (1, -1):
        x = X(side)
        s.add(chain([(x(15), 22), (x(8), 18), (x(6), 12)], 1.6, 1.1), BONE)
        s.add(ellipse(x(6), 10, 3.4, 3.4), ['#3a1a6a', '#6a3aa8', '#a06ae0', '#e0c0ff'], ao=False)  # stolen years, glowing in its hands
    for (x, y) in [(10, 30), (38, 32), (4, 40), (44, 42), (14, 2), (34, 2)]: s.px([(x, y)], '#c070ff')
    return s


ALL = {'gristlejaw': ratking, 'motherweave': motherweave, 'varric': varric, 'kalzir': kalzir,
       'drownedbishop': drownedbishop, 'goldenshade': goldenshade, 'maplessone': maplessone, 'crownless': crownless}

if __name__ == '__main__':
    out, imgs = {}, []
    for k, f in ALL.items():
        pxlib.FLAT['on'] = False
        im = f().render()
        imgs.append(im)
        buf = io.BytesIO(); im.save(buf, 'PNG')
        out[k] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    sheet(imgs, scale=5, cols=4).save('bosses.png')
    json.dump(out, open('bosses.json', 'w'))
    print(len(out), 'bosses')
