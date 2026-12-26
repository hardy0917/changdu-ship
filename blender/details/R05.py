"""R05 搬運甲蟲 (1u = 5 m)：80 公尺長的太空貨車"""
from kit_r import *
rng = np.random.default_rng(5)
b = Builder(); [b.beam((-6, y, -.9), (5.2, y, -.9), .4, .6, 'frame_white', .05) for y in (-1.9, 1.9)]; [b.beam((x, -1.9, -.9), (x, 1.9, -.9), .3, .5, 'N_chrome', .04) for x in np.linspace(-5.6, 5, 7)]; b.box((10.6, 4.2, .2), (-.4, 0, -.5), 'N_dark', .04); S.add(b, 'frame', 'frame', ex=(0, 0, 0))
b = Builder()
for i, x in enumerate(np.linspace(-4.6, 2.8, 5)):
    for y in (-1.05, 1.05):
        for k in range(2): m = ('N_orange', 'N_arm', 'N_blue', 'copper', 'foil_gold', 'N_arm2')[rng.integers(6)]; m = 'steel' if m == 'N_blue' else m; b.box((1.64, 1.9, 1.2), (x, y, -.4 + k * 1.26), m, .08, base=True); b.box((1.68, .1, .1), (x, y - .92, .2 + k * 1.26), 'N_chrome')
S.add(b, 'cargo', 'cargo', ex=(0, 0, 3.4), t=(.1, .9))
for s in (-1, 1):                                # 兩片打開的背殼
    b = Builder()
    with b.at(T(0, s * .5, 2.6), R('x', -s * 38)): loft(b, [(-6.6, 1.2, .8, -.9), (-5.2, 2.7, 1.9, -1), (-1, 3.2, 2.4, -1), (2.6, 2.8, 2, -1), (4.4, 1.4, 1.1, -.9)], 'N_arm', 22, (4, 92) if s > 0 else (-92, -4), .14); [b.torus(.1, .05, 0) if False else None for _ in ()]
    S.add(b, f'wing_{s + 1}', 'wing', ex=(0, s * 5, 4), t=(0, .7))
b = Builder(); [b.rod((x, -.5, 2.55), (x, .5, 2.55), .16, 12, 'N_orange') for x in (-4, -1, 2)]; b.rod((-5.6, 0, 2.55), (3.4, 0, 2.55), .2, 12, 'N_chrome'); [b.rod((x, 0, 2.5), (x, 0, -.5), .12, 8, 'N_chrome') for x in (-5.5, 3.7)]; S.add(b, 'hinge', 'hinge', ex=(0, 0, 6.4), t=(0, .8))
b = Builder(); loft(b, [(5, 2, 1.4, .1), (6.2, 2.1, 1.5, .1), (7.4, 1.6, 1.1, 0), (8.2, .8, .6, -.1)], 'N_arm2', 32); b.box((.5, 2.8, .3), (7.5, 0, .75), 'N_win', .05); [b.box((.3, .5, .3), (7.9, s * .8, .0), 'light_white', .05) for s in (-1, 1)]; [b.box((1.2, .1, .7), (6, s * 2.08, .1), 'N_orange', .03) for s in (-1, 1)]; S.add(b, 'head', 'head', ex=(4, 0, .6), t=(0, .8))
b = Builder()
for s in (-1, 1): b.pipe([(7.4, s * 1.2, -.5), (9, s * 2.5, -.5), (10.6, s * 2.2, -.5), (11.4, s * .7, -.5)], .34, 10, 'N_dark', bend=1.2); [b.rod(p, np.array(p) + (0, -s * .5, 0), .12, 8, 'N_chrome', r2=.03) for p in ((9.6, s * 2.3, -.5), (10.4, s * 2.2, -.5), (11, s * 1.4, -.5))]; b.sphere(.5, (7.6, s * 1.3, -.5), 16, 'N_orange')
S.add(b, 'claw', 'claw', ex=(7, 0, -1.4), t=(0, .8))
b = Builder()
for s in (-1, 1):
    for x in (-4.4, -.4, 3.6): limb(b, [(x, s * 2, -1), (x + .4, s * 4.2, .2), (x + .2, s * 5, -2.6)], .32); b.box((1.5, 1.1, .3), (x + .2, s * 5, -2.75), 'N_dark', .08); b.box((1.3, .9, .08), (x + .2, s * 5, -2.94), 'N_win')
S.add(b, 'leg', 'leg', ex=(0, 0, -3), t=(.1, .9))
b = Builder(); [b.lathe([(-3.6, .3), (-3, .75), (2.6, .75), (3.2, .3)], seg=24, mat='foil_silver') for _ in ()]
for y in (-1.1, 0, 1.1):
    with b.at(T(-.6, y, -1.75)): b.lathe([(-3.4, .1), (-3, .48), (2.8, .48), (3.2, .1)], seg=22, mat='foil_silver'); [b.tube(.52, .44, x - .1, x + .1, seg=22, mat='N_orange') for x in (-2, 1.8)]
S.add(b, 'tank', 'tank', ex=(0, 0, -5.2), t=(0, .8))
b = Builder(); b.box((1.2, 4, 2.6), (-6.6, 0, .4), 'N_dark', .2)
for y in (-1.2, 1.2):
    for z in (-.3, 1.1):
        with b.at(T(-7.2, y, z)): nozzle(b, .72, 1.6)
S.add(b, 'engine', 'engine', ex=(-4.4, 0, 0), t=(0, .8))
b = Builder(); b.box((1.4, 2.4, 1), (4.4, 0, .1), 'N_dark', .1); [b.box((1.44, .2, .7), (4.4, y, .1), 'N_blue') for y in (-.8, -.3, .3, .8)]; S.add(b, 'core', 'core', ex=(2.6, 0, 3.6), t=(.1, .9))
b = Builder()
with b.at(T(9.5, -4.6, -2.95), Sc(.2)): person(b, (0, 0, 0), 120, 'stand', 'paint_orange', 'paint_white')
with b.at(T(9.5, -4.6, -2.0), R('z', 90)): b.torus(.6, .03, 0, seg=30, tube=5, mat='N_orange') if False else None
S.add(b, 'human', 'human'); S.anchor('human', (9.5, -4.6, -2.5))
S.light((0, -5, 6), '#fff2dc', 1.2, 24); views((.8, 0, .6), 32, -46, 24)
