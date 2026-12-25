"""K04 居住筒林：18 個半徑 810 km、長 9,000 km 的旋轉筒，兩圈 (6+12)"""
import kit_k as K; from kit_k import *
h = K.begin('K04'); r0, L = 5.4, 60.; mt('K04_a', tex='K04_land0', tile=[60, TAU * 5.1], off=[.5, 0]); mt('K04_b', tex='K04_land1', tile=[60, TAU * 5.1], off=[.5, .3]); mt('K04_c', tex='K04_land2', tile=[60, TAU * 5.1], off=[.5, .7])
mt('K04_sky', '#9fd0ff', opacity=.1, rough=.4, emissive='#5fa8ff', estr=.25)
K.hull(-h, h, 41, bands=((-h + 1.2, 'K_line'), (h - 1.2, 'K_line'), (0, 'K_amber'))); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
IN = [(11.3, i * 60 + 20) for i in range(6)]; OUT = [(22.5, i * 30 + 5) for i in range(12)]
G = [('o%d' % k, [OUT[(k * 3 + j - 4) % 12] for j in range(3)], 16) for k in range(4)] + [('i0', IN[3:6], 7), ('i1', IN[0:3], 7)]
FRONT = min(OUT, key=lambda q: abs(((q[1] + 180) % 360 - 180) + 55))
for gi, (nm, L3, dist) in enumerate(G):
    ang = [math.radians(a) for _, a in L3]; c = np.array([0, sum(map(math.sin, ang)), sum(map(math.cos, ang))]); c /= np.linalg.norm(c); ex = c * dist
    for a, cut, d in SIDE:
        s = Builder(); l = Builder(); l.cyl_uv = 5.1; l.cyl_c = []; q0 = L / 2
        for j, (R0, a0) in enumerate(L3):
            y, z = P(a0, R0)[1:]; half = (R0, a0) == FRONT; hi = 6. if half and not cut else q0
            with s.at(T(0, y, z)):
                s.lathe([(-q0, r0 - .12), (-q0 + .1, r0), (hi, r0), (hi, r0 - .22), (-q0 + .1, r0 - .22)], a, 72, 'hull_white' if j % 2 else 'hull_warm', closed=True)
                for x in np.arange(-q0 + 3, hi, 6): s.tube(r0 + .13, r0 - .05, x - .16, x + .16, a, 72, 'K_bronze' if int(x) % 4 else 'frame_white')
                for q in np.arange(a[0] + 15, a[1], 30): p = P(q, r0 + .05); s.beam((-q0, p[1], p[2]), (hi, p[1], p[2]), .12, .12, 'steel')
            with l.at(T(0, y, z)): l.lathe([(hi - .02, 5.1), (0 if hi > 6 else -8, 5.1), (-q0 + .1, 5.1)], a, 72, ('K04_a', 'K04_b', 'K04_c')[(j + gi) % 3])
            l.cyl_c.append((l.n, y, z))
        t = 'cut' if cut else 'keep'; e2 = ex + (d * 6.5 if cut else 0); S.add(s, f'drum_{nm}_{t}', 'drum', ex=e2, t=(.45, 1), cut=cut); S.add(l, f'land_{nm}_{t}', 'land', ex=ex + (d * 3.4 if cut else 0), t=(.45, 1), cut=cut)
    # 光軸、端蓋、軸承
    u = Builder(); e = Builder(); m = Builder(); ec = Builder()
    for j, (R0, a0) in enumerate(L3):
        y, z = P(a0, R0)[1:]; hi = 6. if (R0, a0) == FRONT else L / 2
        with u.at(T(0, y, z)):
            u.cyl(.16, -29, hi, 12, 'sun_tube'); [u.tube(.42, .16, x - .1, x + .1, seg=20, mat='frame_white') for x in np.arange(-27, hi, 6)]
            for x in np.arange(-24, hi, 12):
                for q in (30, 150, 270): u.rod((x, 0, 0), P(q, 5.08, x), .035, 5, 'steel', caps=False)
        for B, ar in ((e, KEEP), (ec, CUT)):
            with B.at(T(0, y, z)):
                for sx in (-1, 1):
                    if sx > 0 and hi < 10: continue
                    x = sx * 30; B.lathe([(x - sx * 2.4, 5.08), (x - sx * 1.6, 4.4), (x - sx * .9, 3.0), (x - sx * .5, 1.4), (x - sx * .4, .5)], ar, 60, 'rock'); B.lathe([(x - sx * .86, 2.94), (x - sx * .5, 1.5), (x - sx * .36, .5)], ar, 60, 'paint_white'); B.tube(5.3, .5, min(x, x - sx * .25), max(x, x - sx * .25), ar, 60, 'hull_grey')
                    B.tube(1.5, .4, min(x, x + sx * .9), max(x, x + sx * .9), ar, 40, 'K_bronze', .1); B.tube(3.4, 3.1, min(x, x + sx * .3), max(x, x + sx * .3), ar, 48, 'light_warm')
        with m.at(T(0, y, z)):
            for x in (-26, -13, 0, 13, 26): m.tube(5.86, 5.56, x - .5, x + .5, KEEP, 60, 'accent' if x == 0 else 'hull_dark', .06); m.tube(5.9, 5.8, x - .08, x + .08, KEEP, 60, 'light_blue')
    S.add(u, f'sun_{nm}', 'sunline', ex=ex, t=(.45, 1)); S.add(e, f'cap_{nm}', 'endcap', ex=ex, t=(.45, 1)); S.add(ec, f'cap_{nm}_c', 'endcap', ex=ex, t=(.45, 1), cut=True); S.add(m, f'bear_{nm}', 'bearing', ex=ex * .55, t=(.45, 1))
# 筒間轉運站與空橋：兩圈之間的節點
b = Builder(); g = Builder()
for x in (-19.5, -6.5, 6.5, 19.5):
    for i in range(12):
        a = i * 30 + 20; p = P(a, 16.9, x)
        if x > 0 and -100 < a - (360 if a > 180 else 0) < 0: continue
        b.sphere(.62, p, 20, 'hull_white'); b.torus(.78, .07, 0, seg=6, tube=4, mat='accent') if 0 else None; b.rod(p, P(a - 15, 22.5 - 5.5, x), .1, 6, 'glass_frost'); b.rod(p, P(a, 11.3 + 5.4, x), .1, 6, 'steel'); b.rod(p, P(a, 28.3, x), .12, 6, 'frame_white')
        b.box((.5, .5, .2), p + P(a, .75), 'light_warm')
S.add(b, 'hub', 'hub', ex=(0, 14, -10), t=(.5, 1))
for a in range(0, 360, 30):
    if a + 5 in (275, 305, 335): continue
    p = P(a + 20, 28.6); g.rod((-32, p[1], p[2]), (32, p[1], p[2]), .16, 8, 'copper')
    for x in np.arange(-30, 31, 7.5): g.box((2.6, .5, .5), (x, p[1], p[2]), ('hull_white', 'accent', 'accent_blue')[int(a / 30 + x) % 3], .08)
S.add(g, 'freight', 'freight', ex=(0, 18, -14), t=(.4, .9))
for i, (R0, a0) in enumerate((FRONT, OUT[(OUT.index(FRONT) + 1) % 12], OUT[(OUT.index(FRONT) - 1) % 12], IN[4])): S.light(P(a0, R0, -8), '#fff1da', .55, 13)
K.views(h, 36, (((8, -14, 12), 62, -52, 20), ((-14, -18, 10), 34, -70, 24)))
