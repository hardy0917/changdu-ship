"""R04 掃塵帆 (1u = 10 km)：直徑 200 公里的磁場網"""
from kit_r import *
import math
b = Builder(); N = 6; rr = lambda r: 5.2 * (r / 10) ** 2 - 1        # 拋物面網
for k in range(6):
    for i in range(1, 10): r = i; A = [k * 60 + u * 60 for u in np.linspace(0, 1, 3)]; b.pipe([(rr(r * (1 - .05 * math.sin(math.pi * u))), *(polar(k * 60 + u * 60, r * (1 - .06 * math.sin(math.pi * u)))[1:3, 3])) for u in np.linspace(0, 1, 7)], .02, 4, 'N_flow' if i % 3 == 0 else 'steel')
for a in range(0, 360, 10): b.pipe([(rr(r), *polar(a, r)[1:3, 3]) for r in np.linspace(1, 9.6, 9)], .016, 4, 'steel')
S.add(b, 'net', 'net', ex=(5, 0, 0), t=(0, .8))
b = Builder(); A = np.linspace(0, TAU, 73); R_ = np.linspace(1.2, 9.6, 12); V = np.array([(rr(r) - .04, r * math.sin(a), r * math.cos(a)) for r in R_ for a in A]); m = 73; i, j = np.meshgrid(np.arange(11), np.arange(72), indexing='ij'); o = (i * m + j).ravel(); F = np.stack([o, o + 1, o + m + 1, o + m], 1); b.mesh(V, F, 'field', True); S.add(b, 'field', 'field', ex=(9, 0, 0), t=(0, .8))
b = Builder(); b.torus(10, .24, rr(10), seg=120, tube=10, mat='copper'); b.torus(10.3, .06, rr(10) + .25, seg=120, tube=6, mat='N_white'); [b.box((.9, .7, .6), (rr(10), *polar(a, 10)[1:3, 3]), 'N_dark', .1) for a in range(0, 360, 30)]; S.add(b, 'ring', 'ring', ex=(1.6, 0, 0), t=(0, .8))
b = Builder(); [b.pipe([(-1, *polar(a, .9)[1:3, 3]), (rr(5) - .5, *polar(a, 5)[1:3, 3]), (rr(9.8) - .1, *polar(a, 9.8)[1:3, 3])], .13, 8, 'frame_white', bend=1.4) for a in range(0, 360, 30)]; S.add(b, 'mast', 'mast', ex=(-1.5, 0, 0), t=(.1, .9))
b = Builder(); b.rod((-1, 0, 0), (8.6, 0, 0), .12, 10, 'N_chrome'); b.cyl(.5, 8.2, 9.4, 20, 'N_arm', .1); [b.rod((9.2, 0, 0), (10.2, *polar(a, .8)[1:3, 3]), .06, 6, 'N_dark') for a in range(0, 360, 60)]; [b.sphere(.13, (10.2, *polar(a, .8)[1:3, 3]), 12, 'N_blue') for a in range(0, 360, 60)]; S.add(b, 'gun', 'gun', ex=(9, 0, 3), t=(0, .8))
b = Builder(); b.lathe([(-1.8, .5), (-1.3, 1.1), (-.8, 1.2), (-.6, .8), (-.9, .75), (-1.3, .6)], seg=36, mat='N_arm', closed=True); b.torus(1., .08, -.7, seg=36, tube=6, mat='N_flow'); S.add(b, 'throat', 'throat', ex=(-3, 0, 0), t=(.1, .9))
b = Builder()
for i, mt_ in enumerate(('rock', 'ice', 'soil', 'carbon', 'copper', 'steel')):
    with b.at(polar(i * 60, 1.5, -3.2)): b.sphere(.78, (0, 0, 0), 24, mt_); b.torus(.82, .06, 0, seg=28, tube=6, mat='N_orange'); b.rod((.6, 0, 0), (1.5, 0, -.7), .1, 8, 'N_chrome')
S.add(b, 'bag', 'bag', ex=(-5, 0, 0), t=(.1, .9))
b = Builder(); b.cyl(.55, -5, -1.8, 24, 'N_dark', .1); [b.torus(.6, .06, x, seg=24, tube=6, mat='N_win') for x in (-2.4, -4.2)]; b.box((.9, 1.5, .7), (-4.6, 0, 0), 'N_arm', .15); S.add(b, 'core', 'core', ex=(-5, 0, 4.6), t=(.1, .9))
b = Builder()
for i in range(3):
    with b.at(polar(i * 120 + 60, .7, -5.2)): nozzle(b, .5, 1.1)
S.add(b, 'thruster', 'thruster', ex=(-9.4, 0, 0), t=(0, .8))
b = Builder(); [b.box((2.2, .1, 2.6), (-4, *polar(a, 3)[1:3, 3]), 'radiator', .03) if False else None for a in ()]
for a in (30, 150, 270):
    with b.at(polar(a, 1.6, -4.2)): b.box((1.6, .1, 3.2), (0, 0, 1.4), 'radiator', .02); b.rod((0, 0, -1), (0, 0, 3), .08, 8, 'N_chrome')
S.add(b, 'radiator', 'radiator', ex=(-9.4, 0, 4.6), t=(0, .8))
b = Builder(); rng = np.random.default_rng(4); [b.sphere(rng.uniform(.03, .11), (rng.uniform(5, 14), *(polar(rng.uniform(0, 360), rng.uniform(1, 9))[1:3, 3])), 7, ('rock', 'ice', 'foil_gold')[k % 3]) for k in range(150)]; S.add(b, 'dust', 'dust', ex=(12, 0, 0), t=(0, .8))
S.light((8, 0, 0), '#bfe0ff', 1.2, 24); views((1.5, 0, 0), 34, -32, 18)
