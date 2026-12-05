"""The two who wait beyond the Old Wall, in the Abyss.

    python3 abyss_bosses.py      # writes abyss_bosses.png (preview) and abyss_bosses.json (data URIs)

edric: Edric Fenn, the last Warden, who went through and stayed so nothing would follow him home.
ember: the Ember itself: a door of light, and a hand held out through it that never lets go.
"""
import os, sys, base64, io, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pxlib
from pxlib import *
import ghosts

EMBER = ['#5a1a04', '#a8400a', '#f08a1a', '#ffd04a', '#fff6d0']
GOLD = ['#4a3008', '#8a5c10', '#c89424', '#f0cc5a', '#fff2b0']


def edric():
    s = Sprite('#040305')
    COAT = ['#120e0c', '#241c16', '#3a2e22', '#54442e', '#6e5a3c']
    SKIN = ['#4a3428', '#7a5a46', '#a8826a', '#cfae92']
    s.add(ghosts.robe(24, 14, 47, 9, 8, 4), COAT, dither=True, soft=1.8)  # a travelling coat, gone to rags
    s.erase |= (yy > 41) & (NOISE > .6)
    s.add(ellipse(24, 12, 5.2, 6.2), SKIN, soft=1)  # gaunt face
    hair = (ellipse(24, 8, 6.4, 5.2) & (yy < 9.5)) | chain([(18.5, 8), (18, 14)], 1.1) | chain([(29.5, 8), (30, 14)], 1.1)
    s.add(hair, ['#1a1614', '#2e2824', '#4a423c', '#6a625a'], soft=.8, dither=True)  # grey hair, long and unkempt
    s.add(poly([(19, 15), (29, 15), (28, 21), (24, 23), (20, 21)]), ['#2a2420', '#4a423a', '#6e665c', '#948a7e'], dither=True)  # beard
    s.px([(21, 11), (22, 11), (26, 11), (27, 11)], '#ffb040'); s.px([(22, 11), (26, 11)], '#fff2b0')  # ember eyes
    s.add(chain([(16, 20), (11, 28), (10, 34)], 1.8, 1.4), COAT)  # left arm, the lantern
    s.add(chain([(10, 34), (10, 37)], .5), GOLD, flat=2)
    s.add(rect(7, 37, 13, 44), ['#2a2a30', '#4a4a56', '#6e6e7c', '#9a9aa8'], soft=.8)
    s.add(rect(8, 38, 12, 43), EMBER, flat=3, ao=False)
    s.add(chain([(32, 20), (36, 28), (34, 36)], 1.8, 1.4), COAT)  # right arm, a Warden's key
    s.add(chain([(34, 36), (38, 46)], .8), IRON := ['#1e2228', '#3a4048', '#5c646e', '#8a929c'], flat=2)
    s.add(ellipse(33.5, 35, 2.4, 2.4) & ~ellipse(33.5, 35, 1.1, 1.1), IRON, flat=2)
    s.add(rect(37, 43, 40, 45), IRON, flat=2)
    s.add(ellipse(24, 28, 3.2, 3.2) & ~ellipse(24, 28, 1.8, 1.8), GOLD, flat=3)  # the Fenn mark: a ring...
    s.px([(24, 27), (24, 28), (23, 28)], '#ff8a2a')  # ...with a flame in it
    for (x, y, L) in [(14, 30, 8), (30, 32, 9), (20, 40, 6), (28, 38, 7)]:  # the Ember's threads, holding on
        s.add(chain([(x, y), (x + 1, y + L * .5), (x - 1, y + L)], .45), EMBER, flat=3, ao=False)
    for (x, y) in [(4, 8), (44, 6), (42, 24), (3, 22)]: s.px([(x, y)], '#ffb040')
    return s


def ember():
    s = Sprite('#020101')
    door = poly([(12, 46), (12, 14), (15, 7), (24, 2), (33, 7), (36, 14), (36, 46)])
    s.add(door, ['#140806', '#2a0e06', '#4a1808', '#6a240a'], dither=True, soft=2.4)  # the door
    s.add(door & ~poly([(14, 46), (14, 15), (16, 9), (24, 4.5), (32, 9), (34, 15), (34, 46)]), GOLD, flat=3)  # its frame
    glow = ellipse(24, 24, 10, 16) & door
    s.add(glow, ['#3a0e04', '#6a1a06', '#a8300a', '#d0501a'], soft=2.6, dither=True, ao=False)
    # the hand, reaching out through the door, palm up
    HAND = ['#a8500e', '#f08a1a', '#ffd04a', '#fff6d0']
    s.add(ellipse(24, 35, 6.5, 4.4), HAND, soft=1.2, ao=False)
    for (x0, x1, h) in [(19.5, 17, 7), (22, 21, 10), (25, 25, 11), (28, 29.5, 9)]:
        s.add(chain([(x0, 33), (x1, 33 - h)], 1.05, .85), HAND, ao=False)
    s.add(chain([(30, 36), (34, 32), (35, 29)], 1.2, .9), HAND, ao=False)  # thumb
    s.add(chain([(24, 38), (24, 47)], 3.4, 4), ['#6a2a0a', '#a8400a', '#f08a1a', '#ffd04a'], ao=False)  # the wrist, back into the light
    s.add(ellipse(24, 35, 2.2, 1.8), ['#ffffff', '#ffffff', '#ffffff', '#ffffff'], flat=3, ao=False)  # what it offers, burning in its palm
    for (x, y) in [(6, 10), (42, 12), (4, 30), (44, 34), (8, 44), (40, 44), (24, 0)]: s.px([(x, y)], '#ffd04a')
    for (x, y) in [(10, 20), (38, 22), (7, 38), (41, 40)]: s.px([(x, y)], '#a8400a')
    return s


ALL = {'edric': edric, 'ember': ember}

if __name__ == '__main__':
    out, imgs = {}, []
    for k, f in ALL.items():
        pxlib.FLAT['on'] = False
        im = f().render(); imgs.append(im)
        buf = io.BytesIO(); im.save(buf, 'PNG')
        out[k] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    sheet(imgs, scale=6, cols=2).save('abyss_bosses.png')
    json.dump(out, open('abyss_bosses.json', 'w'))
    print(len(out), 'bosses')
