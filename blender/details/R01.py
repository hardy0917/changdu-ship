"""R01 母機 (1u = 1 m)：12 公尺長，會做出另一台自己"""
from kit_r import *
rng = np.random.default_rng(1)
b = Builder()                                    # 骨架：六角環 + 六根縱樑
for x in np.linspace(-5, 4, 7): b.torus(2.3, .1, x, seg=6, tube=6, mat='frame_white')
for i in range(6): p = polar(i * 60, 2.3)[:3, 3]; b.rod((-5.4, p[1], p[2]), (4.4, p[1], p[2]), .1, 8, 'N_chrome'); [b.rod((x, *p[1:]), (x + 1.5, *polar(i * 60 + 60, 2.3)[1:3, 3]), .045, 6, 'frame_white') for x in np.linspace(-5, 2.5, 6)]
S.add(b, 'frame', 'frame', ex=(0, 0, 0))
b = Builder()
for x, r in ((4.9, 1.9), (5.9, 2.6), (7.0, 3.4)): b.torus(r, .13, x, seg=48, tube=8, mat='copper'); bolts(b, r, x, 8, .34, 'N_dark')
for i in range(8): b.rod(polar(i * 45, 1.6, 4.4)[:3, 3], polar(i * 45, 3.5, 7.1)[:3, 3], .07, 8, 'N_arm')
b.torus(3.6, .05, 7.15, seg=48, tube=6, mat='N_flow'); b.lathe([(4.4, 1.0), (4.7, 1.5), (4.8, 1.5), (4.8, .9)], seg=32, mat='N_dark'); S.add(b, 'scoop', 'scoop', ex=(7, 0, 0), t=(0, .7))
b = Builder(); b.sphere(1.15, (3, 0, 0), 32, 'molten'); [b.tube(1.75, 1.35, x - .16, x + .16, seg=40, mat='copper', bevel=.04) for x in (2.2, 2.75, 3.3, 3.85)]; [b.rod(polar(a, 1.7, 1.9)[:3, 3], polar(a, 1.7, 4.1)[:3, 3], .07, 8, 'N_chrome') for a in range(30, 390, 60)]; S.add(b, 'furnace', 'furnace', ex=(3, 0, 5.4), t=(.15, .85))
b = Builder(); [b.torus(1.25, .24, x, seg=40, tube=10, mat='foil_gold') for x in (.6, 1.25)]; b.torus(.7, .08, .92, seg=30, tube=6, mat='N_flow'); [b.rod(polar(a, .2, .92)[:3, 3], polar(a, 1.9, .92)[:3, 3], .09, 8, 'N_chrome') for a in range(0, 360, 60)]; S.add(b, 'separator', 'separator', ex=(0, 0, 5.4), t=(.15, .85))
b = Builder()
for i, m in enumerate(('rock', 'copper', 'steel', 'carbon', 'foil_gold', 'ice')):
    with b.at(polar(i * 60 + 30, 1.72, .9)): b.cyl(.36, -.8, .8, 18, 'N_arm', .08); b.tube(.385, .34, -.2, .2, seg=18, mat=m); b.cyl(.2, .8, .95, 12, 'N_dark')
S.add(b, 'tank', 'tank', ex=(0, 0, -5), t=(.15, .85))
b = Builder(); [b.box((.18, 3.2, .18), (x, 0, 1.55), 'N_chrome', .03) for x in (-3.6, -.6)]; [b.box((3.2, .16, .16), (-2.1, y, 1.62), 'N_dark', .03) for y in (-1.3, 0, 1.3)]
for x, y in ((-2.9, -.7), (-1.4, .1), (-2.2, .8)): b.box((.5, .42, .5), (x, y, 1.42), 'N_orange', .06); b.rod((x, y, 1.2), (x, y, .78), .1, 10, 'N_chrome', r2=.03); b.sphere(.06, (x, y, .76), 8, 'molten')
S.add(b, 'printer', 'printer', ex=(-2.4, 0, 6.4), t=(.1, .8))
b = Builder()                                    # 做到一半的下一代
with b.at(T(-2.1, 0, -.35), Sc(.29)):
    for k, x in enumerate(np.linspace(-5, 4, 7)): b.torus(2.3, .14, x, (0, 360) if k > 2 else (100, 260), 24, 6, 'N_white' if k == 2 else 'N_arm2')
    for i in range(6): p = polar(i * 60, 2.3)[:3, 3]; b.rod((-5 if i in (2, 3) else -1, p[1], p[2]), (4.4, p[1], p[2]), .14, 6, 'N_chrome')
    b.sphere(1.1, (3, 0, 0), 20, 'copper'); [b.tube(1.75, 1.35, x - .16, x + .16, seg=24, mat='copper') for x in (2.4, 3.4)]; b.lathe([(4.4, 1.6), (7, 3.2)], seg=20, mat='N_arm')
b.box((3.4, 1.5, .14), (-2.1, 0, -1.3), 'N_dark', .04); S.add(b, 'child', 'child', ex=(-2.4, 0, -4.6), t=(.1, .8))
b = Builder(); b.box((1.1, 1.3, 1.3), (-4.4, 0, 0), 'N_dark', .12); [b.box((1.14, .1, 1.0), (-4.4, y, 0), 'N_win') for y in (-.42, -.14, .14, .42)]; S.add(b, 'brain', 'brain', ex=(-4, 0, 3.4), t=(.2, .9))
b = Builder(); [b.prism([(-4.4 + .22 * math.cos(t), y + .22 * math.sin(t)) for t in np.arange(0, TAU, TAU / 6)], .5, 'glass_frost', .05, .75) for y in (-.35, .35)]; [b.box((.12, .12, .3), (-4.4, y, 1.0), 'N_white') for y in (-.35, .35)]; S.add(b, 'seed', 'seed', ex=(-4, 0, 7.2), t=(.1, .9))
b = Builder()
for i, (x, s) in enumerate(((3.4, -1), (3.4, 1), (-.2, -1), (-.2, 1), (-3.6, -1), (-3.6, 1))):
    e = np.array((x + (.9, .2, -.6)[i // 2], s * 5.2, .9 - .4 * (i // 2))); q = np.array((x + (2.6, .4, -1.8)[i // 2], s * 6.6, -2.2)); limb(b, [(x, s * 2.2, -.6), e, q], .26); [b.rod(q, q + (d, s * .1, -.7), .08, 8, 'N_dark', r2=.03) for d in (-.3, 0, .3)]; b.sphere(.2, q, 12, 'N_orange')
S.add(b, 'arm', 'arm', ex=(0, -6, -3), t=(0, .7))
b = Builder()
for i in (0, 1, 3, 4, 5):
    for x0, x1 in ((-5, -2.1), (-1.9, 1), (1.2, 4.1)):
        if (i, x0) in ((4, -1.9), (4, -5), (5, -1.9)): continue
        P0, P1 = polar(i * 60, 2.44)[1:3, 3], polar(i * 60 + 60, 2.44)[1:3, 3]; c = (P0 + P1) / 2; f = lambda u, v: np.array([u, *(P0 * (1 - v) + P1 * v)]); plate(b, f, [(x0, .06), (x1, .06), (x1, .94), (x0, .94)], .12, ('N_arm', 'N_arm2')[(i + int(x1)) % 2], np.zeros(3), .05); plate(b, f, [(x0 + .8, .3), (x1 - .8, .3), (x1 - .8, .7), (x0 + .8, .7)], .06, 'N_dark' if i % 2 else 'N_orange', np.zeros(3), .03, .12)
S.add(b, 'shell', 'shell', ex=(0, 7.5, 3), t=(0, .6))
b = Builder(); b.rod((-3.2, 0, 2.3), (-3.2, 0, 4), .14, 10, 'N_chrome')
with b.at(T(-3.2, 0, 4.3), R('y', -24)): b.box((5, 4.4, .12), (0, 0, 0), 'N_dark', .03); [b.box((.8, .62, .04), (x, y, .08), 'N_blue') for x in np.linspace(-1.95, 1.95, 5) for y in np.linspace(-1.75, 1.75, 6)]; b.box((5.1, .1, .2), (0, 2.2, 0), 'N_chrome'); b.box((5.1, .1, .2), (0, -2.2, 0), 'N_chrome')
S.add(b, 'power', 'power', ex=(-2, 0, 8.6), t=(0, .6))
b = Builder()
for i in range(4):
    with b.at(polar(i * 90 + 45, 1.4, -5.6)): nozzle(b, .75, 1.5)
b.cyl(1.9, -5.7, -5.3, 32, 'N_dark', .08); S.add(b, 'thruster', 'thruster', ex=(-5.4, 0, 0), t=(0, .7))
person_at((5.5, -7.2, -3.), 200)
S.light((3, 0, 0), '#ffb070', 1.2, 12); S.light((-2, -2, 1), '#dff0ff', .8, 10); views((0, 0, .4), 24)
