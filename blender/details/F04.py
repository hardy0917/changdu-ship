"""F04 北冥號的停機位 (1u = 1,000 km)"""
import kit_n as K; from kit_n import *; import kit_k as KK
rng = np.random.default_rng(4); KK.CX = 0.; q = .15
b = Builder()
with b.at(T(0, 0, 0), Sc(q)):
    KK.ppanels(b, -249, 214, (0, 360), 58, 26, .1, .5, .5, ('K_skin',) * 5 + ('K_skin2',) * 3 + ('K_skin3',), .02, 3); xs = np.linspace(-249, 249, 60); b.lathe([(x, float(KK.rad_at(x)) - .3) for x in xs], seg=90, mat='hull_black'); b.lathe([(214, 21.9), (224, 19.4), (236, 14.4), (244, 9.4), (249.5, .5)], seg=60, mat='K_ice')
    for x in (-206, -160, -96, -42, -6, 22, 74, 144, 188): r = float(KK.rad_at(x)); b.torus(r + .5, .6, x, seg=100, tube=6, mat='K_line' if x % 4 else 'K_amber')
    for a in range(5, 365, 45): [b.box((14, 9, 1.4), polar(a, float(KK.rad_at(8)) + .5, 8)[:3, 3], 'K_amber') if False else None]; M = polar(a, float(KK.rad_at(8)) + .6, 8); ctx = b.at(M); ctx.__enter__(); b.box((15, 12, .8), (0, 0, 0), 'hull_black'); b.box((13, 1, .5), (0, 0, .5), 'light_warm'); ctx.__exit__(None, None, None)
    b.lathe([(-250, 12), (-262, 9)], seg=40, mat='K_violet')
S.add(b, 'ship', 'ship', ex=(0, 0, 20), t=(.2, .9))
b = Builder(); b.box((96, 34, 1.6), (0, 0, -12.6), 'N_deck', .2); [b.box((92, .5, .2), (0, y, -11.7), 'N_flow') for y in (-14, 14)]; [b.box((3, .4, .14), (x, y, -11.72), 'paint_white') for x in np.arange(-44, 45, 6) for y in (-10, 10)]; [b.box((1.6, 1.2, .16), (x, 0, -11.72), 'N_orange') for x in np.arange(-42, 43, 12)]
S.add(b, 'pad', 'pad', ex=(0, 0, -14), t=(0, .7))
b = Builder()
for x in (-28, -14, 0, 14, 28):
    r = float(KK.rad_at(x / q)) * q
    for s in (-1, 1): b.pipe([(x, s * 13, -11.8), (x, s * 12.4, -3), (x, s * (r + 1.6), -r * .55 - .6), (x, s * r * .8, -r * .66)], .55, 10, 'N_arm2', bend=2.); b.box((3, 1.4, 1.4), (x, s * (r * .86 + .3), -r * .6), 'N_orange', .2); b.box((3.4, 2.4, 2.2), (x, s * 13, -11), 'N_dark', .3)
S.add(b, 'cradle', 'cradle', ex=(0, 0, -6), t=(.1, .8))
b = Builder()
for x in (-34, 34):
    for y in (-15.5, 15.5): b.truss((x, y, -11.8), (x, y, 13), 1.8, 10, .14, 'N_arm2')
    b.truss((x, -15.5, 13), (x, 15.5, 13), 1.8, 12, .14, 'N_arm2'); b.box((2.4, 3, 1.6), (x, 3, 12), 'N_orange', .2); b.rod((x, 3, 11), (x, 3, 7.4), .12, 6, 'steel')
S.add(b, 'gantry', 'gantry', ex=(0, 0, 30), t=(0, .6))
b = Builder()                                    # 後牆：下一排機位的藍光窗
b.box((96, 1.4, 27), (0, 18.6, 1.2), 'N_dark', .2)
for i in range(10):
    x = -43.2 + i * 9.6; b.box((7.6, .5, 9), (x, 17.8, 4), 'N_win'); b.box((8.4, 1.4, 1.4), (x, 17.6, 9.2), 'N_arm', .2); b.box((8.4, 1.6, 1.2), (x, 17.4, -1.4), 'hull_dark', .1); [b.box((.4, .9, 9.4), (x + u, 17.6, 4), 'hull_dark') for u in (-3.8, -1.3, 1.3, 3.8)]
    b.box((8.6, 2.4, 2.6), (x, 17.2, 12.4), ('N_arm', 'N_arm2')[i % 2], .4); b.box((7, .4, 5.4), (x, 17.7, -6.4), 'shipwin')
S.add(b, 'wall', 'wall', ex=(0, 26, 0), t=(0, .7))
b = Builder()
for i in range(70): x, y = rng.uniform(-45, 45), rng.choice((-1, 1)) * rng.uniform(11, 15.4); b.box((rng.uniform(.8, 2), rng.uniform(.8, 1.8), rng.uniform(.3, 2.2)), (x, y, -11.8), ('facade_a', 'facade_b', 'hull_white', 'N_arm')[rng.integers(4)], .05, base=True)
S.add(b, 'town', 'town', ex=(0, -10, -10), t=(.2, .9))
b = Builder()
for x in (-20, -6, 8, 22): b.pipe([(x, 14, -10), (x, 13.4, 1), (x, 9, 4.6), (x, float(KK.rad_at(x / q)) * q * .86, 3.4)], .4, 10, 'foil_gold', bend=2.); b.cyl(1.4, x - 1.6, x + 1.6, 18, 'hull_white') if False else b.box((3.2, 2, 2), (x, 14, -10.6), 'hull_white', .3)
S.add(b, 'supply', 'supply', ex=(0, 14, 10), t=(.1, .7))
b = Builder()
for i in range(26):
    x, y, z = rng.uniform(-40, 40), -rng.uniform(10, 17), rng.uniform(-6, 9)
    with b.at(T(x, y, z), R('z', rng.uniform(0, 360)), Sc(.5)): b.prism([(1.6, 0), (.2, .5), (-1.2, 1.1), (-1, 0), (-1.2, -1.1), (.2, -.5)], .5, 'N_arm' if i % 3 else 'N_orange', .1); b.box((.2, .8, .3), (-1.1, 0, .2), 'N_win')
S.add(b, 'boats', 'boats', ex=(0, -22, 6), t=(0, .6))
b = Builder(); c = np.array((-30., -13.5, -6.)); b.box((.05, .02, .02), c, 'light_white')
with b.at(T(*c), R('z', 90)): b.torus(1.3, .06, 0, seg=48, tube=6, mat='K_amber'); [b.box((.08, .08, .8), tuple(np.array((0, math.cos(rad(a)), math.sin(rad(a)))) * 1.7), 'K_amber') if a % 180 else b.box((.08, .8, .08), tuple(np.array((0, math.cos(rad(a)), math.sin(rad(a)))) * 1.7), 'K_amber') for a in (0, 90, 180, 270)]
S.add(b, 'changdu', 'changdu', ex=(0, -10, 0), t=(0, .5)); S.anchor('changdu', tuple(c))
b = Builder(); b.rod((-44, -12.4, -11.2), (44, -12.4, -11.2), .4, 8, 'N_chrome'); [b.box((4.6, 1.6, 1.2), (x, -12.4, -10.4), 'N_arm' if i % 2 else 'N_orange', .3) for i, x in enumerate(np.arange(-18, 20, 5))]
S.add(b, 'train', 'train', ex=(0, -16, -4), t=(0, .6))
b = Builder(); [b.box((1.4, .8, .8), (x, y, 13.6), 'light_warm') for x in np.arange(-30, 31, 10) for y in (-6, 6)]; [b.rod((-34, y, 13.6), (34, y, 13.6), .3, 8, 'N_dark') for y in (-6, 6)]
S.add(b, 'lamp', 'lamp', ex=(0, 0, 40), t=(0, .5))
S.light((-20, -8, 11), '#fff0dc', 1.2, 40); S.light((20, -8, 11), '#fff0dc', 1.2, 40); S.light((0, 14, 4), '#8fdcff', 1., 36)
S.view('hero', (0, 0, -1), 118, -58, 16, 34); S.view('ex', (0, 0, 4), 190, -58, 16, 34, explode=1)
