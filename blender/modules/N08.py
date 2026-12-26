"""N08 母機廠：會生機器的機器，全船的零件都從這裡來"""
import kit_n as K; from kit_n import *
h = K.begin('N08'); K.plain(h, 81, holes=[(-1, 4, -14, 14, .3, .7)]); rng = np.random.default_rng(8)
b = Builder(); g = Builder()
for i, (x, y, z) in enumerate(((-11, -16, 3), (0, -16, 3), (11, -16, 3), (-11, 16, 4), (0, 16, 4), (11, 16, 4))):
    with b.at(T(x, y, z)): b.tube(4.2, 3.4, -4, 2.6, KEEP, 48, 'N_dark', .15); [b.tube(4.4, 4.1, u - .25, u + .25, KEEP, 48, 'copper') for u in (-3, -1, 1)]; b.cyl(1.1, -5.6, -4, 20, 'N_chrome')
    ball(g, 2.4, (x - .6, y, z), 'plasma' if i % 2 else 'molten', 40)
S.add(b, 'furnace', 'furnace', ex=(0, -6, 14), t=(.3, .8)); S.add(g, 'melt', 'melt', ex=(0, -14, 18), t=(.2, .8))
b = Builder()
for i in range(5):
    x = -13 + i * 6.5
    with b.at(T(x, -12, -7.4)): b.torus(2.6, .5, 0, seg=40, tube=10, mat='foil_gold'); b.tube(3.4, 3.2, -.5, .5, (-20, 230), 40, 'frame_white'); b.box((.6, 1, 2), (0, 0, -3.2), 'N_dark'); b.torus(1.5, .1, 0, seg=36, tube=6, mat='N_flow')
b.pipe([(-15, -12, -7.4), (15, -12, -7.4)], .3, 10, 'N_flow')
S.add(b, 'separator', 'separator', ex=(0, -18, -2), t=(.3, .8))
b = Builder(); w = Builder()
for i in range(4):
    x = -12 + i * 8
    b.box((6.6, 9, .5), (x, 14, -9.5), 'N_dark', .1); [b.rod((x + sx * 3, 14 + sy * 4.2, -9.5), (x + sx * 3, 14 + sy * 4.2, -2.6), .2, 8, 'N_chrome') for sx in (-1, 1) for sy in (-1, 1)]; b.box((6.8, .7, .7), (x, 14 + rng.uniform(-3, 3), -3), 'N_orange', .08); b.box((1, 1, 1.4), (x + rng.uniform(-2, 2), 14, -3.8), 'N_arm', .1)
    with w.at(T(x, 14, -7.6)): [w.cyl(1.9 - k * .35, k * .5 - 1, k * .5 - .55, 6, ('steel', 'N_arm', 'copper')[k % 3]) for k in range(4)]
S.add(b, 'printer', 'printer', ex=(0, 12, -8), t=(.4, .9)); S.add(w, 'part', 'part', ex=(0, 6, -4), t=(.4, .9))
b = Builder(); r = Builder()
for i in range(8):
    for j in range(3):
        x = -14.5 + i * 4.1 + (2 if j % 2 else 0); y = -3.4 - j * 3.4; z = -20.4 + (.7 if j == 2 else 0)
        with b.at(T(x, y, z), R('y', -90)): b.tube(1.9, 1.6, 0, 3, seg=6, mat='N_orange' if (i + j) % 4 == 0 else 'hull_grey')
        with r.at(T(x, y, z + 1.6)): r.sphere(.7, (0, 0, 0), 12, 'N_arm'); [r.rod((0, 0, 0), (math.cos(a) * 1.3, math.sin(a) * 1.3, -.6), .09, 5, 'N_dark') for a in np.arange(0, TAU, TAU / 6)]; r.box((.3, .5, .2), (.6, 0, .1), 'N_red')
S.add(b, 'hive', 'hive', ex=(0, -8, -18), t=(.3, .9)); S.add(r, 'robot', 'robot', ex=(0, -14, -8), t=(.2, .8))
b = Builder()
for i in range(12):
    x = -14 + (i % 6) * 5.6; z = -19 if i < 6 else -15; b.cyl(.01, 0, .01) if False else None
    with b.at(T(x, 8, z)): b.box((4.6, 5, 3.2), (0, 0, 0), ('soil', 'rock', 'ice', 'steel', 'carbon', 'copper')[i % 6], .3); b.box((4.9, .3, .3), (0, -2.5, 1.7), 'N_chrome'); b.box((4.9, .3, .3), (0, -2.5, -1.6), 'N_chrome')
S.add(b, 'stock', 'stock', ex=(0, 10, -18), t=(.4, .9))
b = Builder()
for y in (-9, 7): b.box((32, 2.2, .3), (0, y, -1.6), 'rubber', .05); [b.box((1.6, 1.4, 1.2), (x, y, -1.4), ('N_arm', 'N_orange', 'steel')[int(x) % 3], .12, base=True) for x in np.arange(-14, 15, 3.4)]; [b.box((32, .2, .5), (0, y + s * 1.2, -1.6), 'N_chrome') for s in (-1, 1)]
S.add(b, 'belt', 'belt', ex=(0, -4, 4), t=(.4, .9))
b = Builder()  # 紀念球：放在切開後看得到的那一側，裡面是第一台母機
with b.at(T(0, -21.4, -5.4)):
    b.sphere(3.4, (0, 0, 0), 40, 'frame_white', a=KEEP, t=.25); [b.torus(3.5, .14, x, seg=44, tube=6, mat='N_flow') for x in (-.8, .8)]
    b.cyl(1.05, -1.7, 1.3, 24, 'N_arm'); [b.tube(1.2, 1.05, x - .14, x + .14, seg=24, mat='N_orange') for x in (-1.2, 0, 1)]; b.cyl(.7, -2.3, -1.7, 16, 'N_dark'); b.torus(1.35, .16, 1.7, seg=28, tube=6, mat='copper')
    [b.rod((x, sy * .8, -.5), (x + .3, sy * 1.7, -2.1), .1, 6, 'N_chrome') for x in (-1, .8) for sy in (-1, 1)]
b.rod((0, -21.4, -8.8), (0, -21.4, -17), .5, 12, 'N_chrome'); b.box((4, 4, .5), (0, -21, -17), 'N_dark', .12)
S.add(b, 'seed', 'seed', ex=(0, -20, 6), t=(.4, .9))
b = Builder()
for x in (-14.4, 14.4): b.beam(surf(-1, 4, x, .28, -.8), surf(-1, 4, x, .72, -.8), 1., 1., 'N_orange', .1)
for v in (.28, .72): b.beam(surf(-1, 4, -14, v, -.8), surf(-1, 4, 14, v, -.8), 1., 1., 'N_chrome', .1)
for x in (-8, 0, 8): p = surf(-1, 4, x, .5, -1); b.truss(p, p + (0, -7, -5), 1.4, 6, .13, 'frame_white'); b.box((3, 2, 2), p + (0, -7, -5), 'N_orange', .2)
S.add(b, 'intake', 'intake', ex=(0, -30, -34), t=(0, .5), ext=True)
S.light((0, -18, 6), '#ffb070', 1.4, 22); S.light((-8, -12, -8), '#ffd9a0', .8, 18); S.light((8, 10, -4), '#dff0ff', .8, 18)
K.views(h, 42, (((0, -10, -3), 46, -62, 20),))
