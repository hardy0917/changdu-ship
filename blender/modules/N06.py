"""N06 艦橋塔：十二座節點各自做決定的指揮塔"""
import kit_n as K; from kit_n import *
h = K.begin('N06'); K.plain(h, 61); rng = np.random.default_rng(6)
# 甲板上的島式艦橋
def tier(b, x0, x1, y0, y1, z0, z1, m, cham=2., ins=.8): p = [(x0 + cham, y0), (x1 - cham * 1.8, y0), (x1, y0 + cham), (x1, y1 - cham), (x1 - cham * 1.8, y1), (x0 + cham, y1), (x0, y1 - cham), (x0, y0 + cham)]; b.prism(p, z1 - z0, m, ins, z0)
up = T(0, 0, 21.); Y0, Y1 = 7., 25.
b = Builder(); b.M = up; lv = [(-14, 13, Y0, Y1, 16.2, 22, 'N_arm'), (-12.5, 11, Y0 + 1, Y1 - 1, 22.2, 24, 'N_dark'), (-12, 9.5, Y0 + 1.6, Y1 - 1.6, 24.2, 30, 'N_arm'), (-10, 7, Y0 + 2.6, Y1 - 2.6, 30.2, 31.6, 'N_dark'), (-10.4, 8.6, Y0 + 2.2, Y1 - 2.2, 31.8, 36, 'N_arm'), (-6, 4, Y0 + 4.5, Y1 - 4.5, 36.2, 41, 'N_arm2')]
for q in lv: tier(b, *q)
for z, x0, x1, y0, y1 in ((25.4, -11.5, 9, Y0 + 1.4, Y1 - 1.4), (28, -11.4, 8.9, Y0 + 1.55, Y1 - 1.55), (18.4, -13, 12, Y0 - .1, Y1 + .1), (20.4, -13, 11.6, Y0 + .15, Y1 - .15)):
    b.box((x1 - x0 - 6, .3, .7), ((x0 + x1) / 2 - 1, y0, z), 'N_in'); b.box((x1 - x0 - 6, .3, .7), ((x0 + x1) / 2 - 1, y1, z), 'N_in')
for y in np.linspace(Y0 + 5, Y1 - 5, 5): b.box((.4, 1.6, 1.4), (8.5, y, 33.6), 'N_white')
b.box((13, .3, 1.5), (-1.6, Y0 + 2.4, 33.6), 'N_white'); [b.box((.5, .5, 4.6), (x, Y0 + 2.4, 33.8), 'N_chrome') for x in np.linspace(-8, 5, 7)]
for s in (-1, 1): b.prism([(-15, 18 + s * 10.5), (-5, 18 + s * 9.2), (-2, 18 + s * 9.2), (-12, 18 + s * 14.5), (-16, 18 + s * 14.5)][::s], 3.2, 'N_arm2', .4, 17)
S.add(b, 'tower', 'tower', ex=(0, 18, 34), t=(0, .5), ext=True)
b = Builder(); b.M = up
for x, m in ((-4.4, 'N_red'), (2.2, 'N_blue')): b.box((3, 9, 1.1), (x, 18, 41.7), m, .3); b.box((3.4, 9.4, .4), (x, 18, 41.0), 'N_dark', .1)
for z in (30.9, 23.1):
    for x0, m in ((-9, 'N_blue'), (-1, 'N_red')): b.box((6, .25, .8), (x0 + 3, (Y0 + 2.5 if z > 25 else Y0 + .9), z), m)
S.add(b, 'siren', 'siren', ex=(0, 6, 62), t=(0, .5), ext=True)
b = Builder(); b.M = up
for i, (x, y, r) in enumerate(((-9, 13, 2.4), (-9, 23, 2.4), (5.6, 23.5, 1.7), (5.6, 12.5, 1.7))): b.rod((x, y, 36), (x, y, 39.6), .3, 8, 'N_chrome'); [None for _ in (0,)]; ctx = b.at(T(x, y, 40.4), R('y', -35), R('x', i * 40)); ctx.__enter__(); b.dish(r, r * .4, 'N_arm', 'N_dark'); ctx.__exit__(None, None, None)
b.truss((-1, 18, 42.4), (-1, 18, 55), 1.6, 9, .12, 'N_chrome'); [b.box((.3, 7 - k * 1.5, .3), (-1, 18, 45 + k * 3), 'N_arm2') for k in range(4)]; b.sphere(.5, (-1, 18, 55.4), 16, 'N_red')
for k in range(3):
    with b.at(T(-13.5, 18, 30 + k * 3.4)): b.box((.8, 11 - k * 2, 2.6), (0, 0, 0), 'N_dark', .2); b.box((.2, 10 - k * 2, .3), (-.5, 0, 0), 'N_flow')
S.add(b, 'radar', 'radar', ex=(-16, 26, 58), t=(0, .5), ext=True)
# 船身裡的指揮球
b = Builder(); c0 = (0, -13, 2.); b.sphere(6.6, c0, 64, 'N_arm', a=KEEP, t=.35); b.sphere(6.2, c0, 48, 'N_in', a=KEEP, t=.12)
with b.at(T(*c0)): [b.tube(r, r - .9, x, x + .3, KEEP, 50, 'N_dark') for x, r in ((-3, 5.), (0, 5.7), (3, 5.))]; [b.torus(6.7, .18, x, KEEP, 60, 6, 'N_flow') for x in (0,)]
S.add(b, 'core', 'core', ex=(0, -14, 2), t=(.4, .9))
b = Builder(); ball(b, 2.4, c0, 'data', 48); b.torus(3.2, .08, 0, seg=60, tube=6, mat='N_flow') if False else None
with b.at(T(*c0)):
    for i in range(3):
        with b.at(R('z', i * 60), R('y', 25)): b.torus(3.3, .07, 0, seg=60, tube=6, mat='N_flow')
S.add(b, 'holo', 'holo', ex=(0, -22, 6), t=(.3, .9))
b = Builder()
for i in range(12):                                  # 12 座節點
    x = -13.5 + (i % 4) * 9; z = (-11, -17, 9.2)[i // 4]; y = -9 if i // 4 < 2 else 12
    with b.at(T(x, y, z)): b.box((5.4, 4.6, 3.8), (0, 0, 0), 'N_dark', .4); [b.box((5.5, .5, .35), (0, -2.1, u), 'N_flow') for u in (-1, 0, 1)]; b.box((2, 2, .8), (0, 0, 2.2), 'N_orange', .1)
S.add(b, 'node', 'node', ex=(0, -4, -16), t=(.3, .9))
b = Builder()
for x in np.arange(-14, 15, 4.): b.box((3.2, 6, 14), (x, 21, -3.5), 'glass_frost', .2); b.box((3.3, 6.2, .4), (x, 21, -10.5), 'N_chrome'); b.box((3.3, 6.2, .4), (x, 21, 3.7), 'N_chrome'); b.box((.2, 6.1, 13), (x, 21, -3.5), 'N_blue')
S.add(b, 'archive', 'archive', ex=(0, 20, 0), t=(.4, .9))
b = Builder()
with b.at(T(0, 9.5, -14.5), R('y', 90)): b.lathe([(-2.4, 6.4), (-1.6, 6.6), (.4, 3.4), (.4, 0), (1.2, 0), (1.2, 3.6), (-1.2, 7.2), (-2.4, 7)], seg=60, mat='hull_white', closed=True); [b.torus(3.6 + k * .9, .12, .2 - k * .62, seg=60, tube=5, mat='light_warm') for k in range(4)]
S.add(b, 'court', 'court', ex=(0, 6, -20), t=(.4, .9))
b = Builder()
for x in (-15.6, 15.6):
    for y in (-10, 14): b.rod((x, y, -22 if y > 0 else -20), (x, y, 11), .5, 10, 'N_chrome'); b.box((2, 2, 1.2), (x, y, rng.uniform(-10, 6)), 'N_orange', .1)
b.rod((-1, 18, 11), (-1, 18, 16), 1.6, 16, 'hull_grey')
S.add(b, 'lift', 'lift', ex=(0, 0, 14), t=(.4, .9))
S.light((0, -13, 2), '#bfe6ff', 1.2, 18); S.light((-10, -18, -8), '#fff0dc', .8, 18); S.light((10, -16, 9), '#fff0dc', .8, 18)
K.views(h, 46, (((0, -10, 0), 52, -62, 18),))
