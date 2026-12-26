"""N07 庇護艙：把有難的行星和居民接進來"""
import kit_n as K; from kit_n import *
h = K.begin('N07'); K.plain(h, 71, holes=[(-1, 3, -15, 15, .02, .99), (-1, 1, -12, 12, 0, 1)]); rng = np.random.default_rng(7)
mt('N07_e', '#ffffff', 'M06_earth', [1, 1], .8, 0.); mt('N07_m', '#ffffff', 'Y01_cal', [1, 1], 1., 0.); mt('N07_r', '#ffb18a', 'Y01_cal', [1, 1], 1., 0.); S.MATS['N07_m']['boost'] = 1.7; S.MATS['N07_r']['boost'] = 1.5; mt('N07_air', '#8fc8ff', opacity=.16, rough=.4, emissive='#4f9bff', estr=.5)
PL = [(-8, -14, 1.5, 5.2, 'N07_e'), (7.5, -15, 3, 3.6, 'N07_r'), (6.5, -11, -10, 2.8, 'N07_m')]
b = Builder(); c = Builder()
for x, y, z, r, m in PL:
    ball(b, r, (x, y, z), m, 72); ball(b, r * 1.04, (x, y, z), 'N07_air', 48) if m == 'N07_e' else None
    with c.at(T(x, y, z)):
        c.torus(r + 1.3, .28, 0, seg=70, tube=8, mat='N_chrome'); c.torus(r + 1.6, .12, 0, seg=70, tube=6, mat='N_flow')
        with c.at(R('z', 90)): c.torus(r + 1.3, .28, 0, seg=70, tube=8, mat='N_chrome')
        for a in range(0, 360, 60):
            with c.at(polar(a + 30, r + 1.3, 0)): c.box((1.6, 1.3, .9), (0, 0, 0), 'N_orange', .12); c.box((.9, .7, .2), (0, 0, -.55), 'N_blue')
        c.truss((0, r + 1.4, 0), (0, 15 - y * .3, 0), 1.5, 9, .13, 'frame_white')
S.add(b, 'planet', 'planet', ex=(0, -18, 6), t=(.2, .8)); S.add(c, 'cradle', 'cradle', ex=(0, 2, 0), t=(.4, .9))
b = Builder(); b.sphere(1.3, (0, -13, 9), 28, 'sun_tube'); b.sphere(.7, (12.5, -14, -8), 20, 'sun_tube'); [b.rod((x, y, z + 1), (x, y, 11), .16, 6, 'N_chrome') for x, y, z in ((0, -13, 9),)]
S.add(b, 'lamp', 'lamp', ex=(0, -6, 26), t=(.2, .8))
b = Builder()
for i in range(9):
    x = -12 + (i % 3) * 12; z = 4 - (i // 3) * 8
    with b.at(T(x, 20.5, z)): b.box((9.6, 6, 5.6), (0, 0, 0), 'hull_white', .5); b.box((9.7, 4, .8), (0, -1.1, 1.2), 'shipwin'); b.box((9.7, 4, .8), (0, -1.1, -.8), 'shipwin'); b.box((2.2, .2, .6), (0, -3.1, 0), 'N_red'); b.box((.6, .2, 2.2), (0, -3.1, 0), 'N_red')
S.add(b, 'hospital', 'hospital', ex=(0, 22, 2), t=(.4, .9))
b = Builder()
for i in range(4):
    with b.at(T(-13 + i * 8.6, 9, -15)): b.cyl(3.1, -3.4, 3.4, 36, 'N_arm', .3); b.tube(3.25, 3., -1.2, 1.2, seg=36, mat='N_in'); b.cyl(1.4, -4, 4, 20, 'N_dark'); b.torus(3.3, .14, 0, seg=36, tube=6, mat='N_white')
S.add(b, 'arrival', 'arrival', ex=(0, 6, -18), t=(.4, .9))
b = Builder()
for i in range(7):
    with b.at(T(-14.5 + i * 4.8, -7, -19.5)): b.sphere(1.7, (0, 0, 0), 28, 'glass'); b.sphere(1.05, (0, 0, 0), 20, ('grass', 'sand', 'rock', 'forest', 'ice', 'water', 'soil')[i]); b.torus(1.8, .16, 0, seg=28, tube=6, mat='N_orange'); b.box((1.2, 1.2, 1.4), (0, 0, -2.2), 'N_dark', .1)
S.add(b, 'quarantine', 'quarantine', ex=(0, -10, -16), t=(.3, .8))
b = Builder()
for i in range(10):
    x, y, z = rng.uniform(-14, 14), rng.uniform(-30, -23), rng.uniform(-7, 9)
    with b.at(T(x, y, z), R('z', 90 + rng.uniform(-30, 30))): b.lathe([(-1.6, .3), (-1.2, .55), (.8, .5), (1.7, 0)], seg=16, mat='N_orange' if i % 2 else 'N_arm'); b.box((.5, 1.9, .12), (-.7, 0, 0), 'N_dark'); b.cyl(.24, -1.75, -1.55, 10, 'N_flow')
S.add(b, 'boat', 'boat', ex=(0, -30, 0), t=(.1, .6), ext=True)
b = Builder()
for x in (-15.6, 15.6): b.beam(vert(3, x, -1), vert(4, x, -1), 1.6, 1.4, 'N_orange', .15); b.beam(vert(3, x - .9 * np.sign(x), -1.6), vert(4, x - .9 * np.sign(x), -1.6), .3, .3, 'N_blue' if x < 0 else 'N_red')
for v in (0., 1.): b.beam(surf(-1, 3, -15, v, -1), surf(-1, 3, 15, v, -1), 1.4, 1.2, 'N_arm', .15)
for x in (-10, 0, 10):
    p = surf(-1, 3, x, .0, -1.4); b.pipe([p, p + (0, -5, -1), p + (2, -8, -6), p + (1, -6.5, -10)], .5, 8, 'N_chrome', bend=1.5); b.box((1.8, 1.6, 1.6), p + (1, -6.5, -10), 'N_orange', .2)
S.add(b, 'gate', 'gate', ex=D1 * 62, t=(0, .4), cut=True, ext=True)
S.light((0, -14, 8.5), '#fff2dc', 1.5, 22); S.light((11, -16, -6), '#fff2dc', .8, 16); S.light((-6, 8, -4), '#dff0ff', .7, 18)
K.views(h, 42, (((0, -12, -1), 48, -62, 18),))
