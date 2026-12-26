"""N02 星盾艙：摺起來的巨大遮陽傘，拿去幫別人的行星擋災"""
import kit_n as K; from kit_n import *
h = K.begin('N02'); K.plain(h, 21, holes=[(-1, 3, -15, 15, .1, .95)]); rng = np.random.default_rng(2)
C = [(y, z) for y in (-14, 14) for z in (3.5, -7)] + [(-6.5, -15), (6.5, -15)]
u = Builder(); m = Builder(); c = Builder()
for k, (y, z) in enumerate(C):
    with u.at(T(0, y, z)):
        n = 28; q = np.linspace(0, TAU, n * 2 + 1)[:-1]; rr = np.where(np.arange(n * 2) % 2, 4.1, 2.3)
        xs = [(-12, .25), (-9, .9), (6, 1.), (11, .55), (12.5, .12)]; V = np.concatenate([np.stack([np.full(2 * n, x), rr * f * np.sin(q), rr * f * np.cos(q)], 1) for x, f in xs]); o = np.arange(2 * n); F = np.concatenate([np.stack([j * 2 * n + o, (j + 1) * 2 * n + o, (j + 1) * 2 * n + (o + 1) % (2 * n), j * 2 * n + (o + 1) % (2 * n)], 1) for j in range(len(xs) - 1)]); u.mesh(V, F, 'foil_gold' if k % 2 else 'foil_silver')
    with m.at(T(0, y, z)):
        m.cyl(.7, -15.5, 14, 16, 'N_chrome'); m.cyl(1.6, -16.5, -13, 20, 'N_dark', .2)
        for x in (-7, 0, 7): m.tube(4.35, 4.0, x - .22, x + .22, seg=36, mat='N_orange')
    with c.at(T(0, y, z)):
        for x in (-11, 10): c.tube(5.3, 4.5, x - .5, x + .5, seg=40, mat='hull_grey', bevel=.1)
        for a in (45, 135, 225, 315): p = polar(a, 5)[:3, 3]; c.rod((-11, p[1], p[2]), (10, p[1], p[2]), .2, 6, 'frame_white')
S.add(u, 'shade', 'shade', ex=(0, 0, 0)); S.add(m, 'mast', 'mast', ex=(30, 0, 0), t=(.4, 1)); S.add(c, 'cradle', 'cradle', ex=(0, 10, -16), t=(.4, .9))
b = Builder()
for x in (-15, 15): b.beam(vert(3, x, -.9), vert(4, x, -.9), 1.2, .8, 'N_orange', .1)
for x in (-15.6, 0, 15.6): b.beam(vert(3, x, -1.3), vert(4, x, -1.3), .3, .3, 'N_blue')
for v in (.08, .96): b.beam(surf(-1, 3, -15, v, -.9), surf(-1, 3, 15, v, -.9), 1.2, .8, 'N_chrome', .1)
for i in range(5): slab(b, -1, 3, -14.4, 14.4, .11 + i * .035, .14 + i * .035, -.4 - i * .1, .35, 'N_arm2')
S.add(b, 'door', 'door', ex=D1 * 52, t=(0, .4), ext=True, cut=True)
b = Builder()
for i in range(26):
    x, y, z = rng.uniform(-14, 14), rng.uniform(-22, 20), rng.uniform(-3.4, .2) if i % 2 else rng.uniform(8, 9.4)
    with b.at(T(x, y, z), R('z', rng.uniform(0, 360))): b.box((1.5, .9, .6), (0, 0, 0), 'N_arm' if i % 3 else 'N_orange', .12); b.box((.3, 1.8, .2), (-.3, 0, .1), 'N_dark'); b.box((.2, .7, .3), (.76, 0, 0), 'N_flow')
S.add(b, 'swarm', 'swarm', ex=(0, -14, 12), t=(.3, .8))
b = Builder()
for i in range(7):
    with b.at(T(-13 + i * 4.3, 23.5, -2)): b.cyl(1.7, -1.6, 1.6, 24, ('foil_gold', 'foil_silver')[i % 2], .1); b.cyl(1.9, -1.8, -1.6, 24, 'hull_dark'); b.cyl(1.9, 1.6, 1.8, 24, 'hull_dark'); b.box((3.8, .6, 4.4), (0, 1.6, 0), 'frame_white', .1)
S.add(b, 'roll', 'roll', ex=(0, 22, 4), t=(.4, .9))
b = Builder()
for x in (-5, 6):
    b.beam((x, -23, 10.4), (x, 23, 10.4), .9, .9, 'N_orange', .1)
    for y in (-14, 14): b.box((2.2, 2.2, 1.4), (x, y, 9.6), 'N_dark', .2); b.rod((x, y, 9), (x, y, 7.8), .25, 8, 'steel')
S.add(b, 'loader', 'loader', ex=(0, 0, 26), t=(.3, .8))
S.light((0, -20, 8), '#fff4e2', 1., 20); S.light((-8, -6, -8), '#ffd9a0', .8, 18); S.light((10, 8, 4), '#dff0ff', .7, 16)
K.views(h, 40, (((0, -8, -2), 56, -60, 18),))
