"""K07 物質鍛造區：礦倉、電漿爐、同位素分離、列印陣列與織纜機"""
import kit_k as K; from kit_k import *
h = K.begin('K07'); rng = np.random.default_rng(7); mt('K07_ore', '#b9a690', 'soil', 5, 1.); mt('plasma_forge', '#000000', emissive='#ff9a4a', estr=7)
K.hull(-h, h, 71, bands=((-h + 1.2, 'K_line'), (h - 1.2, 'K_line'), (-6, 'K_amber'), (6, 'K_amber')), mats=('K_skin',) * 4 + ('K_skin3',) * 4 + ('K_skin2',) * 2); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
RING = [i * 45 + 5 for i in range(8)]
o = Builder(); oc = Builder()
for a in RING:                                   # 礦倉
    p = P(a, 22, 13)
    for B, ar in ((o, KEEP), (oc, CUT)):
        with B.at(T(p)): B.lathe([(-4.4, 1.2), (-2.4, 4.8), (3.0, 5.2), (3.4, 4.6), (3.4, 4.3), (2.8, 4.8), (-2.2, 4.5), (-4.2, .9)], ar, 48, 'hull_grey', closed=True); [B.tube(5.35, 5.0, x - .16, x + .16, ar, 48, 'K_bronze') for x in (-1.6, .6, 2.6)]
    with o.at(T(p)): o.lathe([(-4.1, .9), (-2.1, 4.4), (1.9, 4.7), (2.7, 2.4), (2.4, 0)], seg=40, mat='K07_ore'); o.cyl(.9, -6.4, -4.2, 20, 'hull_dark', .1)
S.add(o, 'ore', 'ore', ex=(24, 0, 0), t=(.45, 1)); S.add(oc, 'ore_c', 'ore', ex=(24, -10, 6), t=(.45, 1), cut=True)
s = Builder(); sc = Builder(); pl = Builder()
for a in RING:                                   # 電漿爐
    p = P(a, 21.5, 2)
    for B, ar in ((s, KEEP), (sc, CUT)):
        with B.at(T(p)): B.lathe([(-4.6, 2.0), (-4, 3.6), (-1.5, 4.5), (1.5, 4.5), (4, 3.6), (4.6, 2.0), (4.2, 1.8), (3.6, 3.2), (1.4, 4.0), (-1.4, 4.0), (-3.6, 3.2), (-4.2, 1.8)], ar, 48, 'hull_dark', closed=True); [B.tube(r + .3, r - .15, x - .3, x + .3, ar, 48, 'accent' if x == 0 else 'copper') for x, r in ((-3, 4.1), (-1.5, 4.55), (0, 4.6), (1.5, 4.55), (3, 4.1))]
    with pl.at(T(p)): pl.lathe([(-4, 0), (-3, 1.7), (0, 2.7), (3, 1.7), (4, 0)], seg=32, mat='plasma_forge'); pl.lathe([(-3, 0), (0, 1.3), (3, 0)], seg=24, mat='molten')
S.add(s, 'furnace', 'furnace', ex=(6, 0, 0), t=(.45, 1)); S.add(sc, 'furnace_c', 'furnace', ex=(6, -12, 7), t=(.45, 1), cut=True); S.add(pl, 'melt', 'melt', ex=(6, 0, 0), t=(.45, 1))
b = Builder()
for i in range(12):                              # 同位素分離：D 形磁鐵一字排開
    a = i * 30 + 20
    with b.at(polar(a, 11.4, 2)):
        for x in (-3.6, -1.2, 1.2, 3.6): b.prism([(x - .9, -1.9), (x + .9, -1.9), (x + .9, 1.1), (x + .5, 1.8), (x - .5, 1.8), (x - .9, 1.1)], .7, 'hull_white' if int(x * 5) % 2 else 'K_bronze', .08, -1.1); b.prism([(x - .9, -1.9), (x + .9, -1.9), (x + .9, 1.1), (x + .5, 1.8), (x - .5, 1.8), (x - .9, 1.1)], .7, 'hull_white', .08, .6); b.box((1.4, 2.8, .9), (x, 0, .1), 'K_violet')
S.add(b, 'sorter', 'sorter', ex=(-1, 0, 0))
b = Builder()
for i in range(10):                              # 列印陣列
    a = 22 + i * 25
    with b.at(polar(a, 24.6, -7.6)): b.box((6.4, 7.6, .6), (0, 0, 3.4), 'hull_grey', .1); [b.box((.3, 7.2, .5), (x, 0, 2.6), 'accent') for x in (-2.4, 0, 2.4)]; [b.box((.6, .6, .7), (x, y, 2.1), 'tech', .06) for x in (-2.4, 0, 2.4) for y in (-2.4, 0, 2.4)]; b.box((6.2, 7.4, .4), (0, 0, -1.6), 'hull_dark', .08); b.prism([(-2.4, -3), (2.4, -3), (2.8, 0), (2.0, 3), (-2.0, 3), (-2.8, 0)], 1.5 + (i % 3) * .6, 'hull_white' if i % 2 else 'K_sic', .1, -1.4); [b.box((.16, .16, .1), (x, y, .3 + (i % 3) * .6), 'molten') for x in (-2, -.7, .7, 2) for y in (-1.5, 1.5)]
S.add(b, 'printer', 'printer', ex=(-10, 8, -6), t=(.45, 1))
b = Builder()                                    # 織纜機：繞著軸幹的三層編織環
for k, (x, r) in enumerate(((-13.5, 17), (-10.5, 13.5), (-7.6, 10.4))):
    b.torus(r, .55, x, KEEP, 100, 10, ('K_bronze', 'hull_white', 'accent_blue')[k])
    for i in range(18 - k * 3): a = 14 + i * (232 / (18 - k * 3)); m, _ = frame(P(a, r, x), P(a, r - 1, x)); b.box((1.0, 1.2, 1.2), P(a, r, x), 'hull_dark', .12); b.rod(P(a, r - .4, x), P(a + 30, 5.6, -17), .06, 5, 'light_blue' if i % 4 == 0 else 'carbon', caps=False)
for i in range(6): a = 25 + i * 40; p = P(a, 7.6, -15.4); b.cyl(0.001, 0, .002) if 0 else None; b.rod(p - (1.6, 0, 0), p + (1.6, 0, 0), 1.1, 20, 'carbon'); [b.rod(p + (q, 0, 0), p + (q + .16, 0, 0), 1.4, 20, 'K_bronze') for q in (-1.6, 1.5)]
S.add(b, 'loom', 'loom', ex=(-26, 0, 0), t=(.45, 1))
b = Builder(); g = Builder(); w = Builder()
for i in range(8):                               # 機器人蜂巢
    a = 24 + i * 29
    with b.at(polar(a, 29.2, 9)): b.box((8, 7.5, 1.6), (0, 0, 0), 'hull_white', .2); [b.box((.9, .9, .3), (x, y, -.8), 'light_warm' if (i + int(x * 3 + y)) % 3 else 'shipwin') for x in (-3, -1.5, 0, 1.5, 3) for y in (-2.6, -1.3, 0, 1.3, 2.6)]
for i in range(8): a = RING[i] + 22.5; p = P(a, 17.6); (12 < a < 248) and [g.rod((-13, p[1], p[2]), (13, p[1], p[2]), .42, 12, 'molten' if i % 2 else 'copper'), g.rod(P(a, 17.6, 9), P(a, 31, 9), .4, 12, 'copper'), g.rod(P(a, 17.6, -9), P(a, 31, -9), .4, 12, 'copper')]
for i in range(9):
    a = 22 + i * 27
    with w.at(polar(a, 28.2, -13.6)): [w.box((2.2, 2.4, .5), (x, y, z), ('steel', 'K_sic', 'copper', 'hull_white')[int(rng.integers(4))], .05) for x in (-1.3, 1.3) for y in (-2.8, 0, 2.8) for z in (0, .7, 1.4)]
S.add(b, 'robots', 'robots', ex=(0, 15, -12), t=(.4, .9)); S.add(g, 'heat', 'heat', ex=(0, 5, -4), t=(.5, 1)); S.add(w, 'stock', 'stock', ex=(-8, 15, -12), t=(.4, .9))
S.light(P(-60, 24, 2), '#ffb066', 1.1, 17); S.light(P(-40, 15, -11), '#cfe6ff', .7, 14); S.light(P(-60, 24, 12), '#fff1da', .5, 14)
K.views(h, 36, (((0, -16, 10), 50, -58, 22), ((-8, -14, 8), 28, -76, 18)))
