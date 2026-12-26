"""R08 引力拖船 (1u = 100 km)：靠自己的重量，隔空拖走一顆恆星"""
from kit_r import *
rng = np.random.default_rng(8)
b = Builder(); [b.sphere(2.1, (x, 0, 0), 48, 'rock') for x in (0,)]; b.tube(2.5, 2.2, -.3, .3, seg=60, mat='N_orange', bevel=.06); [b.sphere(rng.uniform(.3, .7), v / np.linalg.norm(v) * 1.9, 12, 'rock') for v in rng.normal(size=(24, 3))]; S.add(b, 'ballast', 'ballast', ex=(0, 0, 0))
b = Builder(); [b.torus(3.1, .16, x, seg=8, tube=8, mat='N_chrome') for x in (-2.4, 0, 2.4)]; [b.truss(polar(a, 3.1, -3)[:3, 3], polar(a, 3.1, 3)[:3, 3], .5, 8, .05, 'frame_white') for a in range(0, 360, 45)]; S.add(b, 'frame', 'frame', ex=(0, 0, 0))
b = Builder()
for i in range(8):
    if i in (4, 5): continue
    P0, P1 = polar(i * 45, 3.45)[1:3, 3], polar(i * 45 + 45, 3.45)[1:3, 3]; f = lambda u, v: np.array([u, *(P0 * (1 - v) + P1 * v)])
    for x0, x1 in ((-3, -.1), (.1, 3)): plate(b, f, [(x0, .05), (x1, .05), (x1, .95), (x0, .95)], .2, 'N_arm' if (i + (x0 > 0)) % 3 else 'N_arm2', np.zeros(3), .08); plate(b, f, [(x0 + .7, .3), (x1 - .7, .3), (x1 - .9, .7), (x0 + .7, .7)], .12, 'N_dark', np.zeros(3), .04, .2)
S.add(b, 'shell', 'shell', ex=(0, 5, 4), t=(0, .7))
b = Builder()                                    # 四具外張的引擎：噴流要避開被拖的星
E_ = []
for a in (45, 135, 225, 315):
    with b.at(polar(a, 3.4, -4.2), R('y', 28)): b.box((2.6, 1.5, 1.3), (.6, 0, 0), 'N_arm2', .2); b.box((2.7, .3, 1.4), (.6, 0, 0), 'N_orange', .05); nozzle(b, 1.15, 2.6)
S.add(b, 'engine', 'engine', ex=(-5, 0, 0), t=(0, .8))
b = Builder()
for a in (45, 135, 225, 315):
    with b.at(polar(a, 3.4, -4.2), R('y', 28)): b.rod((-2.4, 0, 0), (-9, 0, 0), .7, 18, 'plasma', r2=.15)
S.add(b, 'plume', 'plume', ex=(-8, 0, 0), t=(0, .8))
b = Builder(); [b.truss(polar(a, 2.6, -3)[:3, 3], polar(a, 3.4, -4)[:3, 3], .7, 2, .07, 'frame_white') for a in (45, 135, 225, 315)]; b.cyl(1.3, -4.6, -3, 28, 'N_dark', .1); b.sphere(.9, (-3.9, 0, 0), 24, 'N_white') if False else [b.torus(1.36, .08, x, seg=32, tube=6, mat='N_flow') for x in (-4.3, -3.8, -3.3)]; S.add(b, 'reactor', 'reactor', ex=(-3, 0, 3.8), t=(.1, .9))
b = Builder()
for i in range(6):
    with b.at(polar(i * 60 + 30, 0, 3.8)): b.sphere(.85, (0, 0, 1.75), 24, 'foil_gold'); b.torus(.01, .01, 0) if False else b.rod((0, 0, .5), (0, 0, 1.), .14, 8, 'N_chrome')
b.cyl(.6, 3.2, 4.4, 20, 'N_dark', .08); S.add(b, 'tank', 'tank', ex=(3.6, 0, 0), t=(0, .8))
b = Builder(); b.lathe([(4.9, 3.4), (5.3, 3.1), (5.6, 1.5), (5.7, 0)], seg=8, mat='foil_gold'); b.lathe([(4.8, 3.4), (5.2, 3.0), (5.5, 1.5), (5.6, 0)], seg=8, mat='N_dark'); b.rod((4.3, 0, 0), (5.5, 0, 0), .3, 12, 'N_chrome'); S.add(b, 'shield', 'shield', ex=(6.4, 0, 0), t=(0, .8))
b = Builder()
for s in (-1, 1): b.truss((0, s * 3.2, 0), (0, s * 7.4, 0), .5, 7, .06, 'frame_white'); [b.box((3.4, .9, .1), (0, s * (4.4 + k * 1.05), 0), 'radiator', .02) for k in range(3)]
S.add(b, 'radiator', 'radiator', ex=(0, 0, -4.6), t=(0, .8))
b = Builder(); b.prism([(-1.2, -.9), (1, -.7), (1.6, 0), (1, .7), (-1.2, .9)], 1.1, 'N_arm', .3, 3.4); b.box((.2, 1.1, .3), (1.05, 0, 4.1), 'N_win'); b.rod((-.6, 0, 4.4), (-.6, 0, 6), .06, 8, 'N_chrome')
with b.at(T(-.6, 0, 5.4), R('y', -20)): b.dish(.9, .35, 'N_arm')
b.sphere(.12, (-.6, 0, 6.1), 10, 'N_red'); S.add(b, 'bridge', 'bridge', ex=(0, 0, 6.4), t=(0, .8))
b = Builder(); mt('R08_star', '#000000', emissive='#ffb870', estr=5.); mt('R08_halo', '#ffc890', opacity=.16, rough=1., emissive='#ff9a50', estr=.8); ball(b, 2.4, (-17, 0, 0), 'R08_star', 48); ball(b, 3.2, (-17, 0, 0), 'R08_halo', 48); S.add(b, 'star', 'star', ex=(-9, 0, 0), t=(0, .8))
S.light((-13, 0, 0), '#ffc890', 1.4, 24); S.light((0, -7, 5), '#fff2dc', .9, 20); views((-4, 0, 0), 34, -50, 18)
