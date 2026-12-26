"""N05 環世界艙：四顆原恆星，各圍一圈半徑 1 AU 的陸地"""
import kit_n as K; from kit_n import *
h = K.begin('N05'); K.plain(h, 51, holes=[(-1, 3, -30, -4, .1, .9), (-1, 3, 4, 30, .1, .9)]); rng = np.random.default_rng(5); RR = 9.; WW = 4.
mt('N05_a', tex='K04_land0', tile=[TAU * RR / 2, WW * 1.15]); mt('N05_b', tex='K04_land1', tile=[TAU * RR / 2, WW * 1.15]); mt('N05_c', tex='K04_land2', tile=[TAU * RR / 2, WW * 1.15]); mt('N05_star', '#000000', emissive='#ffb870', estr=7.); mt('N05_halo', '#ffc890', opacity=.16, rough=1., emissive='#ff9a50', estr=.8); mt('N05_air', '#a9d8ff', opacity=.14, rough=.4, emissive='#6fb4ff', estr=.35)
C = [(-18.5, -12.5, -1.5, 14), (18.5, -12.5, -1.5, -14), (-18.5, 13.5, .5, -10), (18.5, 13.5, .5, 12)]
for k, (x, y, z, tl) in enumerate(C):
    M = (T(x, y, z), R('z', 24 + k * 9), R('y', 62 + tl)); ex = np.array((0, (-14 if y < 0 else 9), (10 if k % 2 else -4))); e2 = np.array((x * .5, 0, 0)); ex = ex + e2
    b = Builder(); g = Builder(); w = Builder(); s = Builder(); q = Builder(); a = Builder()
    for B in (b, g, w, s, q, a): B.stack = None
    with b.at(*M):
        b.tube(RR + .5, RR + .06, -WW / 2, WW / 2, seg=160, mat='N_arm2'); [b.torus(RR + .5, .12, u, seg=160, tube=6, mat='N_flow' if j == 1 else 'N_chrome') for j, u in enumerate((-WW * .42, 0, WW * .42))]
        for i in range(24):
            with b.at(polar(i * 15, RR + .62, 0)): b.box((WW * .7, .5, .45), (0, 0, 0), 'N_dark' if i % 3 else 'N_orange', .08)
    with g.at(*M): g.cyl_uv = RR; g.uv_M = M[0] @ M[1] @ M[2]; g.lathe([(WW / 2, RR), (0, RR), (-WW / 2, RR)], seg=160, mat=('N05_a', 'N05_b', 'N05_c', 'N05_a')[k])
    with w.at(*M):
        for u in (-1, 1): x0 = u * WW / 2; w.tube(RR + .55, RR - .55, min(x0, x0 - u * .16), max(x0, x0 - u * .16), seg=160, mat='rock'); w.tube(RR - .5, RR - .58, min(x0, x0 - u * .2), max(x0, x0 - u * .2), seg=160, mat='paint_white')
    with a.at(*M): a.lathe([(WW / 2 - .2, RR - .34), (-WW / 2 + .2, RR - .34)], seg=160, mat='N05_air')
    with s.at(*M): ball(s, 1.0, mat='N05_star', seg=48); ball(s, 1.5, mat='N05_halo', seg=48)
    with q.at(*M):
        for i in range(12):
            with q.at(polar(i * 30, 3.4, 0)): q.box((2.4, 1.05, .08), (0, 0, 0), 'N_dark'); q.box((2.5, .1, .14), (0, .55, 0), 'N_chrome'); q.box((2.5, .1, .14), (0, -.55, 0), 'N_chrome')
        q.torus(3.4, .05, 1.25, seg=90, tube=5, mat='frame_white'); q.torus(3.4, .05, -1.25, seg=90, tube=5, mat='frame_white')
    S.add(b, f'ring_{k}', 'ring', ex=ex, t=(.3, .9)); S.add(g, f'land_{k}', 'land', ex=ex, t=(.3, .9)); S.add(w, f'wall_{k}', 'wall', ex=ex, t=(.3, .9)); S.add(a, f'air_{k}', 'air', ex=ex, t=(.3, .9)); S.add(s, f'star_{k}', 'star', ex=ex, t=(.3, .9)); S.add(q, f'shade_{k}', 'shade', ex=ex, t=(.3, .9)); S.light((x, y, z), '#ffc890', 1.2, 26)
b = Builder()
for x, y, z, tl in C:                                # 引力牽索：從骨架伸出來、隔空拉住恆星
    for i in range(6):
        a = i * 60 + 30; o = np.array([x + 11 * math.cos(rad(a)) * .8, y + (11 * math.sin(rad(a))) * .55, z + (9.4 if i % 2 else -11)])
        with b.at(T(*o)): b.box((1.6, 1.6, 1.0), (0, 0, 0), 'N_dark', .2); b.box((1.0, 1.0, .4), (0, 0, -.7 if o[2] > z else .7), 'N_blue')
S.add(b, 'anchor', 'anchor', ex=(0, 0, 20), t=(.2, .8))
b = Builder()
for x in (-31, 0, 31):
    for y in (-13, 13):
        with b.at(T(x, y, -13)): b.cyl(1.7, -2.6, 2.6, 24, 'N_arm', .2); b.tube(1.85, 1.6, -.4, .4, seg=24, mat='N_orange'); [b.box((.8, 2.6, .6), (u, 1.9, 0), 'N_dark', .08) for u in (-1.6, 0, 1.6)]
    b.rod((x, -13, -13), (x, 13, -13), .35, 8, 'N_chrome')
S.add(b, 'port', 'port', ex=(0, 0, -22), t=(.3, .9))
b = Builder()
for a in (-30, 4):
    for x in (a - .2, a + 26.2): b.beam(vert(3, x, -.7), vert(4, x, -.7), 1., .8, 'N_chrome', .1)
    for v in (.08, .92): b.beam(surf(-1, 3, a, v, -.7), surf(-1, 3, a + 26, v, -.7), 1., .8, 'N_chrome', .1)
    for i in range(5): u = a + 4.4 + i * 4.4; b.beam(surf(-1, 3, u, .08, -.2), surf(-1, 3, u, .92, -.2), .3, .3, 'N_arm2')
    slab(b, -1, 3, a + .4, a + 25.8, .1, .9, .5, .1, 'glass')
S.add(b, 'window', 'window', ex=D1 * 66, t=(0, .4), cut=True, ext=True)
K.views(h, 42, (((-14, -10, -2), 44, -62, 20),))
