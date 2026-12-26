"""N03 彈射甲板：120 AU 長的電磁軌道"""
import kit_n as K; from kit_n import *
h = K.begin('N03'); K.plain(h, 31, holes=[(-1, 3, -26, 26, .3, .75)]); rng = np.random.default_rng(3)
def cigar(b, L, r, m='N_arm', e=True):
    b.lathe([(-L, r * .5), (-L * .8, r * .85), (0, r), (L * .7, r * .8), (L * .95, r * .3), (L, 0)], seg=24, mat=m); [b.tube(r * 1.03, r * .8, x * L - .07 * r, x * L + .07 * r, seg=24, mat='N_blue' if i % 2 else 'N_orange') for i, x in enumerate((-.5, -.1, .35))]
    if e: b.cyl(r * .42, -L * 1.03, -L * .99, 16, 'light_blue')
b = Builder()
for y in (-19.5, -9, 9.5, 19):
    for x in np.arange(-28, 28.1, 3.5): b.torus(3.6, .5, x, seg=32, tube=8, mat='copper') if False else None
    with b.at(T(0, y, 6.2)):
        for x in np.arange(-28, 28.1, 3.5): b.tube(3.7, 2.7, x - .55, x + .55, seg=36, mat='copper' if round(x / 3.5) % 2 else 'N_chrome', bevel=.1); b.tube(3.85, 3.6, x - .15, x + .15, seg=36, mat='N_flow')
        for a in (0, 90, 180, 270): p = polar(a + 45, 3.9)[:3, 3]; b.rod((-29, p[1], p[2]), (29, p[1], p[2]), .2, 6, 'frame_white')
S.add(b, 'coil', 'coil', ex=(0, -4, 20), t=(.3, .8))
b = Builder()
for y in (-19.5, -9, 9.5, 19):
    for x in (-20, 2, 22): 
        with b.at(T(x + (4 if abs(y) < 12 else 0), y, 6.2)): cigar(b, 5, 1.7)
S.add(b, 'fleet', 'fleet', ex=(0, -10, 28), t=(.2, .7))
b = Builder()                                    # 甲板上待發的救援艦
K.fighters(b, -29, 29, -4.4, 17)
for y, x in ((-23.2, 6), (-23.2, -18), (-14.2, -6), (-14.2, 18)):
    with b.at(T(x, y, 18.6)): cigar(b, 5.5, 1.5, 'N_arm' if x > 0 else 'N_arm2'); b.box((5, 2.6, .7), (-.5, 0, -1.7), 'N_orange', .15); b.box((1.2, 3.6, .5), (-3.6, 0, -1.9), 'N_dark', .1)
S.add(b, 'sled', 'sled', ex=(14, 0, 60), t=(0, .4), ext=True)
b = Builder()
for i in range(16):
    x = -26 + (i % 8) * 7.4; y = -13 if i < 8 else 13
    with b.at(T(x, y, -10)): b.torus(3.4, 1.1, 0, seg=40, tube=12, mat='foil_gold' if i % 2 else 'copper'); b.tube(4.8, 4.4, -.4, .4, seg=40, mat='frame_white'); b.box((1.2, 3.2, 3.), (0, 0, 0), 'N_dark', .2); b.box((1.3, .5, 2.), (0, 0, 0), 'N_flow')
S.add(b, 'cap', 'cap', ex=(0, -4, -18), t=(.4, .9))
b = Builder()
b.M = T(0, -20, 14.2)
for x in (-22, 0, 22):
    b.prism([(x - 2.6, 34.6), (x + 2.6, 34.6), (x + 1.8, 38), (x - 1.8, 38)], 7, 'N_arm', .5, 10.); b.box((3.6, .2, .8), (x, 34.5, 15.2), 'N_white'); b.box((3.2, 2, 1.6), (x, 36, 18), 'N_dark', .3); b.box((3.3, 2.1, .4), (x, 36, 18.3), 'light_warm'); b.rod((x, 36, 18.6), (x, 36, 24), .14, 6, 'N_chrome')
S.add(b, 'tower', 'tower', ex=(0, 34, 20), t=(0, .5), ext=True)
b = Builder()
for x in np.arange(-24, 25, 8.):
    b.box((6.6, 9, 3), (x, 21, -1.6), 'hull_white', .3); b.box((6.7, .4, .8), (x, 16.5, -1.2), 'shipwin'); [b.box((1.2, .8, .6), (x - 2 + j * 2, 18 + k * 2.2, .2), 'N_orange' if (j + k) % 3 == 0 else 'N_arm2', .08) for j in range(3) for k in range(3)]
S.add(b, 'crew', 'crew', ex=(0, 16, 2), t=(.4, .9))
b = Builder()
for x in np.arange(-25, 26, 10.):
    b.beam(surf(-1, 3, x - 3.6, .32, 1), surf(-1, 3, x + 3.6, .32, 1), .8, .8, 'N_chrome'); b.beam(surf(-1, 3, x - 3.6, .73, 1), surf(-1, 3, x + 3.6, .73, 1), .8, .8, 'N_chrome'); [b.beam(surf(-1, 3, x + s, .32, 1), surf(-1, 3, x + s, .73, 1), .8, .8, 'N_chrome') for s in (-3.6, 3.6)]
    p = surf(-1, 3, x, .52, 1.4); b.box((6, .3, 4.4), p, 'N_dark'); b.box((4.6, .2, .5), p + (0, -.3, 0), 'N_flow')
S.add(b, 'port', 'port', ex=D1 * 64, t=(0, .4), cut=True, ext=True)
S.light((-14, -20, 8), '#dff0ff', 1., 22); S.light((14, -20, 6), '#fff0dc', 1., 22); S.light((0, -14, -8), '#9fd8ff', .8, 20)
K.views(h, 42, (((0, -10, 0), 70, -60, 18),))
