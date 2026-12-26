"""N04 機庫城：一格一格的停機位，停著 4,000 艘北冥號等級的救援艦"""
import kit_n as K; from kit_n import *
h = K.begin('N04'); K.plain(h, 41, holes=[(-1, 3, a, a + 16, .06, .95) for a in (-27, -8, 11)]); rng = np.random.default_rng(4)
b = Builder(); f = Builder(); g = Builder()
def cigar(B, L, r, m): B.lathe([(-L, r * .5), (-L * .8, r * .85), (0, r), (L * .7, r * .8), (L * .95, r * .3), (L, 0)], seg=20, mat=m); B.tube(r * 1.04, r * .8, -.1 * L, .02 * L, seg=20, mat='N_blue'); B.tube(r * 1.04, r * .8, .4 * L, .46 * L, seg=20, mat='N_orange'); B.cyl(r * .42, -L * 1.03, -L * .99, 14, 'light_blue')
Z = (-19, -12.6, -6.2, .2, 6.6); XS = np.arange(-26, 27, 10.4)
for z in Z:
    w = 27 if z > -10 else 22 if z > -15 else 17
    for x0, x1 in ((-31, 31),): b.box((x1 - x0, w - 5.5, .4), (0, 5.5 + (w - 5.5) / 2, z - 2.7), 'N_in', .05); z < -5 and b.box((x1 - x0, 9, .4), (0, -10.5, z - 2.7), 'N_in', .05)
    for x in XS:
        for y, on_ in ((10.5, 1), (19.5, w > 24), (-10.5, z < -5)):
            if not on_: continue
            for s in (-4.6, 4.6): b.box((.35, 7.6, 5.6), (x + s, y, z), 'frame_white') if s < 0 else None
            b.box((8.4, .25, .3), (x, y - 4., z + 2.3), 'light_warm'); b.box((1.2, 1.4, .7), (x, y, z - 2.2), 'N_orange', .1)
            if rng.random() < .8:
                with f.at(T(x, y, z), R('z', 180 if rng.random() < .4 else 0)): cigar(f, 4., 1.35, ('N_arm', 'N_arm2', 'K_skin', 'N_arm')[rng.integers(4)])
fd = Builder(); K.fighters(fd, -31, 31, -4.6, 18); S.add(fd, 'parked', 'fleet', ex=(0, -16, 50), t=(0, .5), ext=True); S.add(b, 'bay', 'bay', ex=(0, 6, 0), t=(.3, .9)); S.add(f, 'fleet', 'fleet', ex=(0, -16, 6), t=(.2, .8))
b = Builder()
for x in (-31, -10.4 * 1.0 + 5.2 - 5.2, 10.4, 31):
    for y in (-6.4, 6): [b.rod((x + s, y, -21), (x + s, y, 10), .22, 8, 'N_chrome') for s in (-.9, .9)]; b.box((3.6, 3, .7), (x, y, rng.uniform(-14, 6)), 'N_orange', .1)
S.add(b, 'lift', 'lift', ex=(0, -5, 18), t=(.4, .9))
b = Builder()
for x in (-22, 0, 22):
    b.truss((x, -26, 11.4), (x, 26, 11.4), 1.4, 16, .14, 'N_arm2'); b.box((2.4, 2.4, 1.2), (x, -13 + x * .2, 10.6), 'N_orange', .15); b.rod((x, -13 + x * .2, 10), (x, -13 + x * .2, 5.4), .14, 6, 'steel'); b.box((3.4, 1, .5), (x, -13 + x * .2, 5.2), 'N_dark', .1)
S.add(b, 'crane', 'crane', ex=(0, -6, 30), t=(.2, .7))
b = Builder()
for i, x in enumerate((-20, 0, 20)):                 # 近側的維修台
    with b.at(T(x, -17, 0)):
        with b.at(R('z', 0)): b.lathe([(-6, 1.), (-4.8, 1.7), (0, 2.), (4.2, 1.6), (5.7, .6), (6, 0)], a=(-20, 230), seg=28, mat='N_arm2'); [b.torus(1.8, .14, u, seg=28, tube=6, mat='frame_white') for u in np.arange(-5, 5, 1.2)]; b.cyl(.4, -5.5, 5, 12, 'light_blue')
        for u in (-4, 0, 4): b.torus(3.2, .2, u, (-150, 150), 32, 6, 'N_orange'); b.box((.6, .6, 3.6), (u, 0, -4), 'frame_white')
S.add(b, 'shop', 'shop', ex=(0, -26, 4), t=(.1, .6))
b = Builder()
for x in np.arange(-28, 29, 5.6): hh = rng.uniform(2, 5); b.box((3.8, 3.4, hh), (x, -4 + 3.6 * (int(x) % 2), -25.2 + 2.0), ('facade_b', 'hull_white')[int(x) % 2], .1, base=True) if True else None
S.add(b, 'town', 'town', ex=(0, -6, -14), t=(.5, 1))
b = Builder()
for a in (-27, -8, 11):
    for x in (a - .4, a + 16.4): b.beam(vert(3, x, -.8), vert(4, x, -.8), 1.1, 1., 'N_orange' if x > a else 'N_arm', .1)
    for v in (.03, .98): b.beam(surf(-1, 3, a, v, -.8), surf(-1, 3, a + 16, v, -.8), 1., .8, 'N_chrome', .1); b.beam(surf(-1, 3, a + .6, v, -1.4), surf(-1, 3, a + 15.4, v, -1.4), .25, .25, 'N_blue')
    for v in (.25, .5, .75): b.beam(surf(-1, 3, a, v, .5), surf(-1, 3, a + 16, v, .5), .22, .22, 'field')
S.add(b, 'gate', 'gate', ex=D1 * 66, t=(0, .4), cut=True, ext=True)
S.light((-18, -20, 6), '#fff0dc', 1., 20); S.light((16, -20, 4), '#fff0dc', 1., 20); S.light((0, -14, -12), '#dff0ff', .8, 18); S.light((0, 10, 4), '#ffe2b8', .7, 20)
K.views(h, 42, (((0, -10, -2), 72, -60, 18),))
