"""K11 磁噴口：把混好的噴流張開、導正方向"""
import kit_k as K; from kit_k import *
h = K.begin('K11'); rng = np.random.default_rng(11); mt('plasma_mix', '#000000', emissive='#8fb4ff', estr=7); mt('plasma_out', '#000000', emissive='#7a8cff', estr=3.5)
K.hull(-16, h, 111, bands=((h - 1.2, 'K_violet'), (-6, 'K_violet')), lines=(35, 155, -85), mats=('K_skin2',) * 5 + ('K_skin',) * 3 + ('K_skin3',) * 2, deck=False); K.bulk(h - .8, ri=6.8)
CO = [(18, 7.4), (12.5, 7.8), (7, 8.4), (1.5, 9.2), (-4, 10.1), (-9.5, 11.2), (-15, 12.4), (-20.5, 13.7)]
for a, cut, d in SIDE:
    t = 'c' if cut else 'k'; c = Builder()
    for i, (x, r) in enumerate(CO): c.tube(r + 1.5, r - .5, x - 1.3, x + 1.3, a, 100, ('hull_white', 'K_bronze')[i % 2], .2); c.tube(r + 1.65, r + 1.4, x - .55, x + .55, a, 100, 'copper'); c.tube(r - .45, r - .65, x - .5, x + .5, a, 100, 'K_violet')
    S.add(c, f'coil_{t}', 'coil', ex=d * (14 if cut else 6), t=(.45, 1), cut=cut)
    b = Builder(); [b.beam(P(q, 8.6 if x0 > 0 else 0, x0), P(q, r1, x1), .5, .5, 'K_sic') if 0 else b.pipe([P(q, r + 1.9, x) for x, r in CO], .32, 7, 'K_sic') for q in np.arange(a[0] + 10, a[1], 20.) for x0, r1, x1 in ((0, 0, 0),)]
    for x, r in CO[1:-1]: b.tube(r + 2.3, r + 1.9, x + 2.6, x + 2.9, a, 90, 'frame_white')
    S.add(b, f'strut_{t}', 'strut', ex=d * (20 if cut else 9), t=(.4, .95), cut=cut)
    l = Builder(); l.shell([(-21, 13.4), (-9, 10.9), (4, 8.4), (h, 6.6)], .22, a, 100, 'hull_black', 'radiator'); S.add(l, f'liner_{t}', 'liner', ex=d * (8 if cut else 3), t=(.5, 1), cut=cut)
    # 尾緣瓣：12 片可動的磁場導流瓣
    v = Builder()
    for q in range(-100, 260, 30):
        if not (a[0] < q < a[1] or a[0] < q - 360 < a[1]): continue
        w = 11.5; r1, r2 = float(f(-15.5)), 14.8; v.lathe([(-22, r2), (-15.6, r1 + .1), (-15.6, r1 - .7), (-22, r2 - .5)], (q - w, q + w), 220, 'hull_dark', closed=True); v.lathe([(-21.6, r2 + .15), (-16, r1 + .16)], (q - .8, q + .8), 200, 'K_violet'); v.lathe([(-20, r2 + .55), (-17, r1 + .3)], (q - 7, q - 5.4), 200, 'K_bronze'); v.lathe([(-20, r2 + .55), (-17, r1 + .3)], (q + 5.4, q + 7), 200, 'K_bronze'); v.rod(P(q, r2 - .7, -19), P(q, 14.6, -12), .34, 8, 'steel')
    S.add(v, f'vane_{t}', 'vane', ex=d * (30 if cut else 18) + (-16, 0, 0), t=(0, .5), cut=cut, ext=True)
    S.add((lambda q: (q.tube(7.2, 6.6, 19, h, a, 60, 'hull_grey', .1), q)[1])(Builder()), f'spine_{t}', 'spine', ex=d * (9 if cut else 4), t=(.55, 1), cut=cut, ext=True)
b = Builder(); b.lathe([(-22, 8.4), (-8, 6.0), (6, 4.6), (22, 4.0)], seg=48, mat='plasma_mix'); b.lathe([(-22, 4.4), (0, 2.8), (22, 2.0)], seg=32, mat='plasma'); b.lathe([(-22, 1.6), (0, 1.0), (22, .8)], seg=20, mat='plasma_core'); S.add(b, 'plume', 'plume')
b = Builder(); g = Builder(); s = Builder(); w = Builder()
for i in range(6):                               # 側向姿態噴口
    a = i * 60 + 35; cu = -112 < ((a + 180) % 360 - 180) < 12
    if cu: continue
    with b.at(polar(a, float(f(8, 1.2)), 8), R('y', -90)): b.lathe([(-6, 1.2), (-3, 1.4), (0, 2.2), (1.7, 3.0), (1.8, 2.8), (0, 1.9), (-3, 1.0), (-6, .8)], seg=36, mat='K_bronze'); [b.tube(q + .3, q - .1, x - .2, x + .2, seg=36, mat='copper') for x, q in ((-4, 1.35), (-2, 1.7), (0, 2.2))]; b.cyl(.7, -5, .6, 18, 'plasma_mix')
S.add(b, 'side', 'side', ex=D2 * 26, t=(.2, .7))
for i in range(10):
    a = 15 + i * 25; p = P(a, 13.6); g.rod((-8, p[1], p[2]), (21, p[1], p[2]), .4, 10, 'copper'); g.box((3.4, 2.4, 1.8), P(a, 15.0, 14), 'hull_white', .25); g.box((3.4, 2.4, 1.8), P(a, 15.6, 4), 'tech', .2)
S.add(g, 'power', 'power', ex=(0, 5, -4), t=(.45, .95))
for i in range(8):
    a = 20 + i * 30
    with w.at(polar(a, float(f(16, 6.4)), 15)): w.sphere(1.9, (0, 0, 0), 24, 'foil_gold'); w.rod((0, 0, -1.8), (0, 0, -4.2), .22, 8, 'accent_blue')
S.add(w, 'coolant', 'coolant', ex=(8, 9, -7), t=(.4, .9))
for i in range(6):
    a = 26 + i * 40
    with s.at(polar(a, float(f(-10, 4.6)), -9)): s.box((3, 2.6, 1.2), (0, 0, 0), 'hull_white', .2); s.cyl(.5, -2.6, -1.4, 16, 'glass_dark'); s.box((2.6, .2, .3), (0, -1.3, .2), 'light_blue')
S.add(s, 'sensor', 'sensor', ex=(-4, 11, -9), t=(.4, .9))
S.light((-12, -9, 4), '#8fa6ff', 1.4, 17); S.light((8, -8, 4), '#b48cff', .8, 13); S.light(P(-40, 17, 8), '#fff1da', .5, 14)
K.views(h, 27, (((-4, -8, 5), 42, -64, 18), ((-14, -4, 2), 36, -128, 14)))
