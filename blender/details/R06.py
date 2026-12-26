"""R06 流索蜘蛛 (1u = 2 m)：沿著流索爬，邊爬邊把管子接長"""
from kit_r import *
b = Builder(); b.rod((-14, 0, -3), (3.4, 0, -3), 1., 32, 'N_chrome'); M_ = b.at(T(0, 0, -3)); M_.__enter__(); [b.tube(1.16, .98, x - .3, x + .3, seg=32, mat='copper', bevel=.05) for x in np.arange(-13, 3.2, 1.6)]; [b.tube(1.2, 1.1, x - .08, x + .08, seg=32, mat='N_win') for x in np.arange(-12.2, 3, 3.2)]; M_.__exit__(None, None, None); S.add(b, 'tube', 'tube', ex=(0, 0, -5), t=(0, .8))
b = Builder(); b.rod((-15.5, 0, -3), (9, 0, -3), .3, 14, 'plasma'); [b.sphere(.36, (x, 0, -3), 14, 'N_white') for x in np.arange(3.8, 9.2, .9)]; S.add(b, 'stream', 'stream', ex=(0, 0, -8.4), t=(0, .8))
b = Builder(); loft(b, [(-2, 1.2, .9, .4), (-1, 1.8, 1.3, .4), (1, 1.8, 1.3, .4), (2, 1.2, .9, .4)], 'N_dark', 32); [b.torus(.1, .02, 0) if False else None for _ in ()]; b.box((2.2, 2.2, 1.3), (0, 0, -1), 'N_chrome', .15); S.add(b, 'body', 'body', ex=(0, 0, 0))
b = Builder(); loft(b, [(-2.1, 1.35, 1., .5), (-1, 2., 1.5, .45), (1, 2., 1.5, .45), (2.1, 1.35, 1., .5)], 'N_arm', 28, (-86, 86), .12); [b.box((.8, .5, .16), (x, y, 1.92), 'N_orange' if x else 'N_dark', .05) for x in (-.9, 0, .9) for y in (-.5, .5)]; S.add(b, 'shell', 'shell', ex=(0, 0, 5), t=(0, .7))
b = Builder(); P = [(1.5, .9), (.6, .2), (-.4, -.5), (-1.4, -1.2)]
for s in (-1, 1):
    for i, (x, d) in enumerate(((1.4, 3.2), (.5, 1.2), (-.5, -1.2), (-1.4, -3.2))): limb(b, [(x, s * 1.6, .3), (x + d * .6, s * 4.4, 2.9), (x + d * 1., s * 4.6, -1.2), (x + d * 1.05, s * 1.35, -3.1)], .3, 'N_arm' if i % 2 else 'N_arm2')
S.add(b, 'leg', 'leg', ex=(0, 0, 1.8), t=(.1, .9))
b = Builder()
for s in (-1, 1):
    for x, d in ((1.4, 3.2), (.5, 1.2), (-.5, -1.2), (-1.4, -3.2)): b.sphere(.36, (x + d * 1.05, s * 1.35, -3.1), 16, 'N_dark'); b.box((.7, .16, .7), (x + d * 1.05, s * 1.2, -3.05), 'N_red', .04)
S.add(b, 'grip', 'grip', ex=(0, 0, -2.4), t=(0, .9))
b = Builder(); loft(b, [(-6.6, .8, .7, .7), (-5.6, 2.1, 1.8, .9), (-4, 2.4, 2.1, 1), (-2.8, 1.3, 1.1, .7)], 'N_arm2', 34); [b.torus(.1, .1, 0) if False else None for _ in ()]; b.rod((-2.9, 0, .6), (-1.8, 0, .4), .6, 16, 'N_chrome'); [plate(b, lambda x, v: np.array([x, 2.4 * math.sin((v - .5) * 2), 1 + 2.12 * math.cos((v - .5) * 2)]), [(x, .2), (x + .5, .2), (x + .5, .8), (x, .8)], .1, 'N_red', np.array([0, 0, 1.]), .04) for x in (-4.9, -4.1)]; S.add(b, 'silo', 'silo', ex=(-3.4, 0, 2.4), t=(0, .8))
b = Builder()
with b.at(T(4.8, 0, -3)): b.tube(1.9, 1.2, -.9, .9, seg=36, mat='N_orange', bevel=.12); [b.box((1.2, .6, .8), polar(a, 2, 0)[:3, 3], 'N_dark', .08) for a in range(0, 360, 45)]; b.torus(1.25, .1, .9, seg=36, tube=6, mat='molten')
for s in (-1, 1): limb(b, [(1.9, s * .8, .4), (4.4, s * 1.4, .8), (4.8, s * .9, -1.4)], .26)
S.add(b, 'maker', 'maker', ex=(6, 0, 0), t=(0, .8))
b = Builder()
for k in range(3):
    with b.at(T(-1.2 + k * 1.2, 0, -1.15 - .55)): b.tube(.01, 0, 0, .01) if False else b.box((.7, 2.4, .6), (0, 0, 0), 'copper', .1); b.box((.74, .4, .64), (0, 0, 0), 'N_flow')
S.add(b, 'coil', 'coil', ex=(0, 0, -1.2), t=(.2, .9))
b = Builder(); b.sphere(.9, (2.6, 0, .6), 28, 'N_dark')
for y, z, r in ((-.42, .9, .26), (.42, .9, .26), (-.62, .4, .17), (.62, .4, .17), (-.2, .35, .15), (.2, .35, .15)):
    with b.at(T(3.25, y, z)): eye(b, r)
S.add(b, 'eye', 'eye', ex=(3.4, 0, 2.6), t=(0, .8))
b = Builder(); b.box((1.4, 1.6, .7), (0, 0, .7), 'N_win', .06); [b.box((1.44, .12, .74), (0, y, .7), 'N_dark') for y in (-.5, 0, .5)]; S.add(b, 'core', 'core', ex=(0, 0, 3), t=(.25, 1))
b = Builder()
with b.at(T(7.2, -4.4, -4.), Sc(.5)): person(b, (0, 0, 0), 130, 'stand', 'paint_orange', 'paint_white')
S.add(b, 'human', 'human')
S.light((5, 0, -1), '#ffb070', 1., 12); S.light((0, -6, 5), '#fff2dc', .9, 20); views((-1.6, 0, -.6), 30, -48, 20)
