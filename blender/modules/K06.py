"""K06 星港：八道長 2,400 km 的港口開口、泊位樹、環城與轉運中樞"""
import kit_k as K; from kit_k import *
h = K.begin('K06'); rng = np.random.default_rng(6); GA = [i * 45 + 5 for i in range(8)]
K.hull(-h, h, 61, bands=((-h + 1.2, 'K_line'), (h - 1.2, 'K_line')), lines=(), nx=8, holes=[(a - 11 - o, a + 11 - o, -8, 8) for a in GA for o in (0, 360)]); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
for nm, sel, cu in (('k', lambda a: 10 < a < 250, False), ('c', lambda a: not 10 < a < 250, True)):
    b = Builder(); d = D1 if cu else D2
    for a in GA:
        if not sel(a): continue
        r = float(f(0)); b.lathe([(-8.2, r + .5), (-7.2, r + .8), (-7.2, r + .2), (-8.2, r)], (a - 11, a + 11), 160, 'K_bronze', closed=True); b.lathe([(7.2, r + .8), (8.2, r + .5), (8.2, r), (7.2, r + .2)], (a - 11, a + 11), 160, 'K_bronze', closed=True)
        for q in (a - 11, a + 11):
            with b.at(polar(q, r + .3, 0)): b.box((16.4, 1.0, 1.1), (0, 0, 0), 'K_bronze', .15); b.box((15.4, .2, .2), (0, 0, .6), 'K_line')
        b.lathe([(-7.2, r + .12), (7.2, r + .12)], (a - 10.4, a + 10.4), 160, 'hull_black')
        for q in (a - 7.5, a - 2.5, a + 2.5, a + 7.5):
            with b.at(polar(q, r + .1, 0)): b.box((14, .4, .25), (0, 0, .1), 'light_warm'); [b.box((1.6, 1.8, .7), (x, 0, .3), 'hull_white', .15) for x in (-5, 0, 5)]
        for x in (-7.9, 7.9):
            for q in np.linspace(a - 10, a + 10, 5): b.box((.5, .5, .5), P(q, r + .95, x), 'light_green' if x > 0 else 'light_red')
    S.add(b, f'mouth_{nm}', 'mouth', ex=d * (62 if cu else 40), t=(0, .4), cut=cu, ext=True)
# 泊位樹：從轉運中樞往每道港口長出來
b = Builder(); s = Builder(); tr = Builder()
def ship(B, L, k):
    m = ('hull_white', 'hull_warm', 'hull_grey', 'accent')[k % 4]; t = k % 3
    if t == 0: B.lathe([(-L, .12 * L), (-L * .9, .2 * L), (.3 * L, .24 * L), (.8 * L, .13 * L), (L, 0)], seg=20, mat=m); B.tube(.255 * L, .22 * L, -.1 * L, .05 * L, seg=20, mat='shipwin'); B.cyl(.15 * L, -1.06 * L, -L, 14, 'light_blue')
    elif t == 1: B.cyl(.1 * L, -L, L, 12, 'frame_white'); [B.sphere(.25 * L, (x * L, 0, 0), 18, 'foil_gold') for x in (-.5, .05, .6)]; B.cyl(.16 * L, -1.05 * L, -.95 * L, 14, 'light_blue')
    else: B.box((2 * L, .34 * L, .26 * L), (0, 0, 0), m, .05 * L); B.box((1.2 * L, .36 * L, .06 * L), (0, 0, .02 * L), 'shipwin'); B.box((.3 * L, .3 * L, .2 * L), (-.7 * L, 0, .2 * L), 'tech', .03 * L); B.cyl(.1 * L, -1.08 * L, -L, 12, 'light_blue')
kk = 0
for a in GA:
    fr = not 10 < a < 250
    for x in (-4.6, 4.6): b.truss(P(a, 11.5, x), P(a, 31.3, x), .9, 18, .1, 'frame_white')
    for r in (17, 21.5, 26):
        with b.at(polar(a, r, 0)): b.box((12.4, 1.0, .5), (0, 0, 0), 'hull_grey', .1); b.box((12, .16, .2), (0, -.52, 0), 'light_warm')
        for x in (-4.8, -1.6, 1.6, 4.8):
            for sd in (-1, 1):
                kk += 1; L = rng.uniform(.9, 1.7) * (r / 24)
                with b.at(polar(a, r, x)): b.box((.4, 1.5, .28), (0, sd * 1.0, 0), 'accent', .05)
                if rng.random() < .82:
                    with s.at(polar(a, r, x), T(0, sd * 2.4, 0), R('z', 90 + rng.choice((0, 180)))): ship(s, L, kk)
S.add(b, 'berth', 'berth', ex=(0, 0, 0)); S.add(s, 'ships', 'ships', ex=(0, 8, -6), t=(.5, 1))
# 轉運中樞與環城
for a, cut, d in SIDE:
    c = Builder(); c.tube(11.4, 10.6, -9.5, 9.5, a, 100, 'hull_white', .15)
    for x in np.arange(-8, 8.1, 2): c.tube(11.55, 11.3, x - .18, x + .18, a, 100, 'K_bronze' if int(x) % 4 else 'accent')
    for x in np.arange(-7, 7.1, 2): c.tube(11.5, 11.35, x - .3, x + .3, a, 100, 'shipwin')
    S.add(c, f'hub_{"c" if cut else "k"}', 'hub', ex=d * (9 if cut else 0), t=(.5, 1), cut=cut)
g = Builder(); lf = Builder(); w = Builder(); cr = Builder()
for x in (-6, 0, 6): g.tube(10.4, 5.2, x - .12, x + .12, KEEP, 90, 'K_deck'); g.greeble(5.4, x - 2, x + 2, KEEP, 40, (.4, 1.3), (.3, 1.6), ('facade_b', 'hull_white', 'K_bronze'), int(x + 9))
for i in range(12): a = 18 + i * 20; [g.rod(P(a, 5.2, x), P(a, 10.6, x), .16, 8, 'light_blue' if i % 3 == 0 else 'frame_white') for x in (-3, 3)]
S.add(g, 'city', 'city', ex=(0, 0, 0))
for i in range(5):                               # 種子方舟：小一號的雪茄
    a = 27.5 + i * 45
    with lf.at(polar(a, 27.4, 0)): lf.lathe([(-9, .7), (-7, 1.5), (0, 2.0), (6, 1.6), (9, .4), (9.4, 0)], seg=36, mat='hull_warm'); lf.cyl(.6, -9.6, -9, 20, 'K_violet'); [lf.tube(2.06 - abs(x) * .05, 1.6, x - .15, x + .15, seg=36, mat='K_amber') for x in (-5, 0, 4)]; [lf.box((.6, 1.2, 2.4), (x, 0, 2.4), 'accent', .1) for x in (-5, 4)]
S.add(lf, 'ark', 'ark', ex=(0, 16, -13), t=(.4, .9))
for i in range(5):
    a = 27.5 + i * 45
    for x in (-6.5, 0, 6.5):
        with w.at(polar(a, 19.5, x)): w.box((5.2, 5.0, 4.0), (0, 0, 0), 'hull_grey', .3); w.box((5.3, 1.0, .5), (0, -2.1, 1.2), 'shipwin'); [w.box((1.0, 1.0, .8), (u, v, 2.4), ('accent', 'accent_blue', 'hull_white', 'K_bronze')[int(rng.integers(4))], .06) for u in (-1.8, -.6, .6, 1.8) for v in (-1.6, -.4, .8)]
S.add(w, 'depot', 'depot', ex=(0, 9, -7), t=(.5, 1))
for x in (-9.6, 9.6): cr.torus(29.8, .26, x, KEEP, 120, 8, 'steel'); [cr.box((1.5, 2.6, 1.3), P(a, 29.5, x), 'accent', .2) for a in range(16, 250, 26)]
S.add(cr, 'tram', 'tram', ex=(0, 15, -12), t=(.4, .9))
S.light(P(-55, 24, 0), '#fff1da', 1., 17); S.light(P(-20, 16, 0), '#cfe6ff', .7, 14); S.light(P(-90, 18, 0), '#fff1da', .6, 14)
K.views(h, 36, (((0, -18, 12), 44, -56, 22), ((2, -20, 10), 22, -70, 14)))
