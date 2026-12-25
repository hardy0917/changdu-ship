"""K05 大洋筒：6 個半徑 1,350 km、長 6,300 km 的旋轉海洋"""
import kit_k as K; from kit_k import *
h = K.begin('K05'); r0, L, R0 = 9., 42., 18.4; q0 = L / 2; RI = 8.45
for i, o in enumerate((0, .37, .7)): mt(f'K05_{"abc"[i]}', tex='K05_sea', tile=[42, TAU * RI], off=[.5, o], rough=.9)
mt('K05_deep', '#0d3f5c', rough=.15, metal=0., emissive='#0b4a66', estr=.35, opacity=.86); mt('K05_cloud', '#ffffff', rough=1., opacity=.4)
K.hull(-h, h, 51, bands=((-h + 1.2, 'K_line'), (0, 'K_line'), (h - 1.2, 'K_line')), lines=(35, 155, -85, 65, 185, -55)); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
D = [i * 60 + 5 for i in range(6)]                      # -55 朝鏡頭
G = [('a', [305]), ('b', [5]), ('c', [245]), ('d', [65, 125, 185])]
for gi, (nm, A3) in enumerate(G):
    ang = [math.radians(a) for a in A3]; c = np.array([0, sum(map(math.sin, ang)), sum(map(math.cos, ang))]); c /= np.linalg.norm(c); ex = c * (13 if nm != 'a' else 24)
    for a, cut, d in SIDE:
        s = Builder(); l = Builder(); l.cyl_uv = RI; l.cyl_c = []; w = Builder()
        for j, a0 in enumerate(A3):
            y, z = P(a0, R0)[1:]
            with s.at(T(0, y, z)):
                s.lathe([(-q0, r0 - .15), (-q0 + .15, r0), (q0 - .15, r0), (q0, r0 - .15), (q0, r0 - .25), (-q0, r0 - .25)], a, 96, 'hull_grey' if j % 2 else 'hull_white', closed=True)
                for x in np.arange(-q0 + 2.6, q0, 5.2): s.tube(r0 + .16, r0 - .05, x - .2, x + .2, a, 96, 'K_bronze')
                for q in np.arange(a[0] + 10, a[1], 20): p = P(q, r0 + .06); s.beam((-q0, p[1], p[2]), (q0, p[1], p[2]), .16, .14, 'steel')
            with w.at(T(0, y, z)): w.lathe([(-q0 + .05, r0 - .26), (q0 - .05, r0 - .26), (q0 - .05, RI + .01), (-q0 + .05, RI + .01)], a, 96, 'K05_deep', closed=True)
            with l.at(T(0, y, z)): l.lathe([(q0 - .1, RI), (0, RI), (-q0 + .1, RI)], a, 96, f'K05_{"abc"[(gi + j) % 3]}')
            l.cyl_c.append((l.n, y, z))
        t = 'cut' if cut else 'keep'; S.add(s, f'basin_{nm}_{t}', 'basin', ex=ex + (d * 11 if cut else 0), t=(.45, 1), cut=cut); S.add(w, f'deep_{nm}_{t}', 'deep', ex=ex + (d * 7.5 if cut else 0), t=(.45, 1), cut=cut); S.add(l, f'sea_{nm}_{t}', 'ocean', ex=ex + (d * 4 if cut else 0), t=(.45, 1), cut=cut)
    u = Builder(); e = Builder(); m = Builder(); n = Builder(); st = Builder(); rng = np.random.default_rng(5 + gi)
    for a0 in A3:
        y, z = P(a0, R0)[1:]
        with u.at(T(0, y, z)):
            u.cyl(.2, -q0 + 1, q0 - 1, 14, 'sun_tube')
            for x in np.arange(-18, 19, 6): u.tube(.6, .2, x - .12, x + .12, seg=24, mat='frame_white'); [u.rod((x, 0, 0), P(q, RI, x), .045, 5, 'steel', caps=False) for q in (40, 160, 230)]
        with e.at(T(0, y, z)):
            for sx in (-1, 1):
                x = sx * q0; e.lathe([(x - sx * 1.8, RI), (x - sx * 1.2, 7.2), (x - sx * .8, 5), (x - sx * .5, 1)], KEEP, 72, 'K_ice'); e.tube(r0 - .2, .8, min(x, x - sx * .3), max(x, x - sx * .3), KEEP, 72, 'hull_grey'); e.tube(2.2, .6, min(x, x + sx * 1.2), max(x, x + sx * 1.2), KEEP, 44, 'K_bronze', .1); e.tube(5.6, 5.2, min(x, x + sx * .35), max(x, x + sx * .35), KEEP, 60, 'light_blue')
                for i in range(9): e.rod(P(i * 27 + 20, 5.6, x + sx * .2), P(i * 27 + 20, r0 - .3, x + sx * .2), .14, 6, 'steel')
        with m.at(T(0, y, z)):
            for x in (-15.6, 0, 15.6): m.tube(r0 + .62, r0 + .28, x - .7, x + .7, KEEP, 80, 'hull_dark', .08); m.tube(r0 + .66, r0 + .55, x - .1, x + .1, KEEP, 80, 'K_line')
        with n.at(T(0, y, z)):                # 海底城、深海觀測柱
            for q, x in zip(rng.uniform(25, 235, 16), rng.uniform(-19, 19, 16)):
                with n.at(polar(q, RI, x, inward=True)): n.cyl(.0, 0, 0) if 0 else None; n.rod((0, 0, -.5), (0, 0, .5), .07, 8, 'frame_white'); n.sphere(.2, (0, 0, .5), 14, 'hull_white'); n.box((.44, .44, .08), (0, 0, .3), 'light_warm')
        with st.at(T(0, y, z)):               # 造浪與氣候塔
            for x in (-12, 12):
                for q in (60, 130, 200):
                    with st.at(polar(q, RI, x, inward=True), R('y', -90)): st.lathe([(0, .9), (.5, .45), (1.6, .3), (3.0, .34), (3.4, .6)], seg=24, mat='hull_white'); st.tube(.66, .5, 3.3, 3.5, seg=24, mat='light_blue')
    for B, k, pt, e2 in ((u, 'lamp', 'lamp', .0), (e, 'cap', 'icecap', 0), (m, 'bear', 'bearing', 0), (n, 'reef', 'reef', 0), (st, 'storm', 'climate', 0)): S.add(B, f'{k}_{nm}', pt, ex=ex * (.7 if k == 'bear' else 1), t=(.45, 1))
# 中央淨水與換水：圍著軸幹
b = Builder(); g = Builder()
for i in range(6):
    a = i * 60 + 35
    for x in (-15, -5, 5, 15): p = P(a, 7.2, x); b.sphere(1.25, p, 24, 'glass_frost' if i % 2 else 'hull_white', squash=1.6); b.torus(1.0, .1, 0) if 0 else None
    p = P(a, 7.2); b.rod((-20, p[1], p[2]), (20, p[1], p[2]), .3, 10, 'steel')
S.add(b, 'filter', 'filter', ex=(0, 0, 0))
for x in (-10, 10):
    g.torus(9.3, .28, x, KEEP, 80, 10, 'accent_blue')
    for a0 in (65, 125, 185): p = P(a0, R0 - r0 - .2, x); q = P(a0, 28.8, x); g.rod(P(a0 - 30, 9.3, x), P(a0 - 30, 28.6, x), .26, 10, 'accent_blue'); g.box((1.2, 1.2, 1.2), P(a0 - 30, 20, x), 'tech', .15)
for a in range(15, 250, 24): p = P(a, 29.2); g.rod((-23, p[1], p[2]), (23, p[1], p[2]), .2, 8, 'copper' if a % 48 == 15 else 'accent_blue')
S.add(g, 'exchange', 'exchange', ex=(0, 14, -12), t=(.4, .9))
S.light(P(-55, R0, 0), '#e8f4ff', .8, 17); S.light(P(5, R0, 0), '#fff1da', .6, 15); S.light(P(-115, R0, 0), '#fff1da', .5, 15)
K.views(h, 36, (((2, -16, 8), 52, -58, 24), ((-10, -16, 4), 26, -80, 20)))
