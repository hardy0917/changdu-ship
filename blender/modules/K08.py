"""K08 噴流發電段：用遞減的磁場線圈把往船頭的噴流慢慢煞停，動能變成電"""
import kit_k as K; from kit_k import *
h = K.begin('K08'); rng = np.random.default_rng(8)
K.hull(-h, h, 81, bands=((-h + 1.2, 'K_violet'), (h - 1.2, 'K_line')), lines=(35, 155, -85)); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
# 噴流：從船尾側進來，越往船頭越細越暗
b = Builder(); b.lathe([(-27, 3.4), (-10, 3.1), (6, 2.4), (15, 1.5), (19, .5), (19.4, 0)], seg=36, mat='plasma'); b.lathe([(-27, 1.5), (-6, 1.3), (8, .8), (14, 0)], seg=24, mat='plasma_core'); S.add(b, 'jet', 'jet', ex=(0, 0, 0))
RC = [(-24 + i * 4.4, 15.4 - i * .55) for i in range(10)]
for a, cut, d in SIDE:
    c = Builder(); e = Builder(); t = 'c' if cut else 'k'
    for i, (x, r) in enumerate(RC):
        c.tube(r, r - 2.6, x - 1.1, x + 1.1, a, 90, ('hull_white', 'K_bronze')[i % 2], .16); c.tube(r + .12, r - .1, x - .5, x + .5, a, 90, 'copper'); c.tube(r - 2.55, r - 2.75, x - .3, x + .3, a, 80, 'K_violet' if i < 5 else 'K_line')
        for q in np.arange(a[0] + 9, a[1], 18): c.box((2.6, 1.3, .9), P(q, r + .3, x), 'hull_dark', .1) if 0 else None
    for q in np.arange(a[0] + 6, a[1], 12.): e.beam(P(q, 6.7, -25), P(q, 5.9, 19), .55, .3, 'copper' if int(q / 12) % 2 else 'foil_silver')
    for x in np.arange(-24, 20, 5.5): e.tube(7.0, 6.6, x - .15, x + .15, a, 64, 'frame_white')
    S.add(c, f'coil_{t}', 'coil', ex=d * (12 if cut else 5), t=(.45, 1), cut=cut); S.add(e, f'pickup_{t}', 'pickup', ex=d * (6 if cut else 2), t=(.55, 1), cut=cut)
b = Builder(); g = Builder(); v = Builder(); s = Builder(); w = Builder(); o = Builder()
b.lathe([(19.6, 0), (19.6, 3.6), (22.5, 5.0), (25.5, 5.0), (25.5, 0)], seg=48, mat='carbon'); [b.tube(r + .25, r - .1, x - .2, x + .2, seg=48, mat='copper') for x, r in ((20.6, 4.1), (22.6, 5.0), (24.4, 5.0))]
for i in range(8): b.rod(P(i * 45, 4.8, 23.5), P(i * 45, 12, 23.5), .3, 8, 'K_bronze')
S.add(b, 'dump', 'dump', ex=(14, 0, 0), t=(.5, 1))
for k, x in enumerate((-20, -10, 0, 10, 20)):    # 超導儲能環
    r = 24.6 if k % 2 else 23.2; g.torus(r, 1.9, x, KEEP, 130, 22, 'foil_silver'); [g.tube(r + 2.05, r + 1.8, x - .3, x + .3, KEEP, 100, 'accent')]; [g.torus(r, 2.05, x, (q, q + 1.6), 130, 22, 'hull_dark') for q in range(14, 248, 13)]
S.add(g, 'storage', 'storage', ex=(0, 11, -9), t=(.4, .9))
for i in range(12):                              # 換流站
    a = 20 + i * 20
    for x in (-15, 5):
        with v.at(polar(a, 19.0, x)): v.box((6.4, 3.0, 2.0), (0, 0, 0), 'hull_white', .25); [v.cyl(.5, q, q + .9, 14, 'K_bronze') if 0 else v.box((.7, .7, 1.6), (q, 0, 1.4), 'K_bronze', .1) for q in (-2.2, 0, 2.2)]; v.box((6.5, .25, .3), (0, -1.45, .5), 'light_blue'); v.rod((0, 0, -1), (0, 0, -3.4), .2, 8, 'copper')
S.add(v, 'converter', 'converter', ex=(0, 5, -4), t=(.45, .95))
for i in range(10):
    a = 16 + i * 25; p = P(a, 28.9); s.rod((-26, p[1], p[2]), (26, p[1], p[2]), .42, 10, 'copper'); [s.rod(P(a, 19.8, x), P(a, 28.9, x), .2, 8, 'copper') for x in (-15, 5)]; [s.box((1.2, 1.2, 1.2), P(a, 28.9, x), 'hull_dark', .15) for x in (-22, -5, 14)]
S.add(s, 'bus', 'bus', ex=(0, 15, -12), t=(.35, .85))
for i in range(9):
    a = 18 + i * 28; p = P(a, 16.9); w.rod((-25, p[1], p[2]), (22, p[1], p[2]), .3, 8, 'accent_blue'); [w.rod(P(a, 16.9, x), P(a, float(f(x, 3.8)), x), .22, 8, 'accent_blue') for x in (-18, 14)]
S.add(w, 'coolant', 'coolant', ex=(0, 3, -2), t=(.5, 1))
for a in (40, 130, 220):
    with o.at(polar(a, 29.6, 24)): o.box((4.4, 9, 2.6), (0, 0, 0), 'hull_white', .35); o.box((4.5, 7.6, .7), (0, 0, .5), 'shipwin'); o.box((2, 4, 1), (0, 0, -1.7), 'K_bronze', .15)
S.add(o, 'control', 'control', ex=(6, 16, -13), t=(.35, .85))
S.light((-20, -10, 4), '#b48cff', 1.2, 17); S.light(P(-40, 22, 12), '#fff1da', .8, 17); S.light((8, -9, 3), '#9fc4ff', .7, 13)
K.views(h, 36, (((-6, -10, 6), 46, -58, 20), ((14, -8, 4), 26, -64, 16)))
