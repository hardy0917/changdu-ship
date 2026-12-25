"""K12 十二層剖面：最粗處切下來的一片，每一層往內多露出一截"""
import kit_k as K; from kit_k import *
h = K.begin('K12'); rng = np.random.default_rng(12); mt('K04_a', tex='K04_land0', tile=[60, TAU * 5.1], off=[.5, 0]); mt('K04_b', tex='K04_land1', tile=[60, TAU * 5.1], off=[.5, .3]); mt('K04_c', tex='K04_land2', tile=[60, TAU * 5.1], off=[.5, .7])
A = (10, 250); C_ = (-110, 10); X0 = -17.
def both(name, part, k, x1, fn, ext=True):
    """k=第幾層 (0 最外)，x1=這一層露到哪裡"""
    for a, cut, d in SIDE:
        b = Builder(); fn(b, a, x1); S.add(b, f'{name}_{"c" if cut else "k"}', part, ex=d * ((66 - k * 7) if cut else (34 - k * 3.6)), t=(k * .05, .5 + k * .05), cut=cut, ext=ext)
def skin(b, a, x1): b.tube(36, 35.6, X0, x1, a, 160, 'hull_black'); b.panels(36, X0, x1, a, 4, 18 if a[1] - a[0] < 200 else 36, .2, .22, .7, ('K_skin', 'K_skin', 'K_skin2', 'K_skin3'), .02, 3)
def dust(b, a, x1):
    for r in (35.2, 34.8): b.tube(r, r - .1, X0, x1, a, 140, 'foil_silver')
    b.tube(34.6, 34.0, X0, x1, a, 140, 'hex_tile')
def ice(b, a, x1): b.tube(33.8, 32.2, X0, x1, a, 140, 'K_ice'); [b.tube(32.2, 32.0, x - .12, x + .12, a, 140, 'copper') for x in np.arange(X0 + 2, x1, 2.4)]
def field(b, a, x1):
    for x in np.arange(X0 + 1, x1, 1.5): b.torus(31.6, .2, x, a, 150, 8, 'foil_silver')
    for q in np.arange(a[0] + 3, a[1], 6.): b.beam(P(q, 31.6, X0), P(q, 31.6, x1), .14, .14, 'K_line')
def frame(b, a, x1):
    xs = np.linspace(X0 + .5, x1 - .3, 5)
    for x in xs: b.ring_frame(31.0, .7, .5, x, a, 140, 'K_sic'); b.ring_frame(28.8, .7, .5, x, a, 140, 'K_sic')
    for i, x in enumerate(xs):
        for j, q in enumerate(np.arange(a[0] + 2.5, a[1], 5.)): b.rod(P(q, 30.6, x), P(q + (2.5 if j % 2 else -2.4), 28.8, x), .1, 5, 'frame_white', caps=False); i < 4 and (b.rod(P(q, 30.8, x), P(q, 28.5, xs[i + 1]), .09, 5, 'frame', caps=False), b.rod(P(q, 30.9, x), P(q, 30.9, xs[i + 1]), .1, 5, 'frame_white', caps=False), b.rod(P(q, 28.5, x), P(q, 28.5, xs[i + 1]), .1, 5, 'frame_white', caps=False))
def rail(b, a, x1):
    b.tube(28.2, 28.0, X0, x1, a, 140, 'hull_dark')
    for q in np.arange(a[0] + 5, a[1], 10.):
        with b.at(polar(q, 27.7, (X0 + x1) / 2)): b.box((x1 - X0, .5, .5), (0, 0, 0), 'steel'); [b.box((2.4, .8, .8), (x, 0, -.35), ('hull_white', 'accent', 'accent_blue')[int(rng.integers(3))], .1) for x in np.arange(-(x1 - X0) / 2 + 2, (x1 - X0) / 2 - 1, 5.4)]
def store(b, a, x1):
    b.tube(27.2, 27.0, X0, x1, a, 140, 'hull_grey'); b.tube(25.0, 24.85, X0, x1, a, 140, 'K_deck'); n = 24 if a[1] - a[0] < 200 else 48
    for q in np.linspace(a[0], a[1], n, False) + (a[1] - a[0]) / n / 2:
        for x in np.arange(X0 + 1.4, x1 - .8, 2.6): b.box((1.9, 1.7, 1.5), (0, 0, 0), 'steel') if 0 else b.boxes(polar([q], 25.1, [x]), (1.9, 1.8, rng.uniform(.8, 1.7)), ('hull_white', 'hull_warm', 'K_bronze', 'accent_blue', 'hull_grey')[int(rng.integers(5))])
def town(b, a, x1):
    b.tube(24.6, 24.4, X0, x1, a, 140, 'concrete'); n = int((a[1] - a[0]) * 5); q = rng.uniform(a[0] + 1, a[1] - 1, n); x = rng.uniform(X0 + .8, x1 - .8, n); hh = np.exp(rng.uniform(math.log(.2), math.log(1.5), n)); k = rng.integers(3, size=n)
    for i, m in enumerate(('facade_a', 'facade_b', 'facade_c')): b.boxes(polar(q, 24.4, x, True)[k == i], np.c_[np.full(n, .6), np.full(n, .6), hh][k == i], m)
    q = rng.uniform(a[0] + 1, a[1] - 1, n // 2); b.boxes(polar(q, 24.4, rng.uniform(X0 + .8, x1 - .8, n // 2), True), (.9, .9, .16), 'leaf')
for i, (nm, pt, x1, fn) in enumerate((('skin', 'skin', -7, skin), ('dust', 'dust', -4.5, dust), ('ice', 'ice', -2, ice), ('field', 'field', .5, field), ('frame', 'frame', 3, frame), ('rail', 'rail', 5.5, rail), ('store', 'store', 8, store), ('town', 'town', 10.5, town))): both(nm, pt, i, x1, fn)
# 居住筒：外圈 11、內圈 6，越靠內露得越長
RO, RI_, r0 = 18.6, 10.0, 4.15
for nm, R0, n, of, x1, k in (('o', RO, 12, 5, 13.5, 8), ('i', RI_, 6, 20, 16.5, 9)):
    for a, cut, d in SIDE:
        s = Builder(); l = Builder(); l.cyl_uv = 3.95; l.cyl_c = []; u = Builder(); be = Builder(); r1 = r0 if nm == 'o' else 4.4
        for i in range(n):
            q = i * 360 / n + of; y, z = P(q, R0)[1:]
            with s.at(T(0, y, z)): s.tube(r1, r1 - .2, X0, x1, a, 64, 'hull_white' if i % 2 else 'hull_warm'); [s.tube(r1 + .12, r1 - .02, x - .14, x + .14, a, 64, 'K_bronze') for x in np.arange(X0 + 2, x1, 5)]
            with l.at(T(0, y, z)): l.lathe([(x1 - .02, r1 - .22), (0, r1 - .22), (X0 + .02, r1 - .22)], a, 64, ('K04_a', 'K04_b', 'K04_c')[i % 3])
            l.cyl_c.append((l.n, y, z))
            if not cut:
                with u.at(T(0, y, z)): u.cyl(.16, X0 + .5, x1 + 1, 12, 'sun_tube'); [u.rod((x, 0, 0), P(g, r1 - .25, x), .04, 5, 'steel', caps=False) for x in (-12, 0, 10) for g in (30, 150, 240)]
                with be.at(T(0, y, z)): [be.tube(r1 + .42, r1 + .18, x - .5, x + .5, KEEP, 56, 'hull_dark', .05) for x in (-13, 0, x1 - 3)]
        t = 'c' if cut else 'k'; e = np.array((8 if nm == 'i' else 0, 0, 0)); S.add(s, f'drum_{nm}{t}', 'drum', ex=e + d * (12 if cut else 0), t=(.5, 1), cut=cut, ext=True); S.add(l, f'land_{nm}{t}', 'land', ex=e + d * (6 if cut else 0), t=(.5, 1), cut=cut, ext=True)
        if not cut: S.add(u, f'sun_{nm}', 'sunline', ex=e, t=(.5, 1), ext=True); S.add(be, f'bear_{nm}', 'bearing', ex=e, t=(.5, 1), ext=True)
for a, cut, d in SIDE:
    b = Builder(); b.tube(5.2, 4.7, X0, 19, a, 70, 'hull_dark'); b.tube(5.3, 5.1, X0, 19, a, 70, 'foil_gold'); [b.tube(5.5, 4.6, x - .3, x + .3, a, 70, 'K_bronze') for x in np.arange(X0 + 1, 19, 4)]; S.add(b, f'armor_{"c" if cut else "k"}', 'shaft', ex=d * (9 if cut else 3) + (4, 0, 0), t=(.6, 1), cut=cut, ext=True)
b = Builder(); b.cyl(1.5, X0, 24, 30, 'frame_white'); [b.tube(1.62, 1.4, x - .5, x + .5, seg=30, mat='light_blue') for x in np.arange(X0 + 2, 24, 4)]
for i in range(6): p = P(i * 60 + 30, 2.6); b.rod((X0, p[1], p[2]), (22, p[1], p[2]), .5, 14, 'glass_frost' if i % 2 else 'steel')
for i in range(12): p = P(i * 30, 3.9); b.rod((X0, p[1], p[2]), (21, p[1], p[2]), .24, 8, ('copper', 'accent_blue', 'foil_gold')[i % 3])
S.add(b, 'transit', 'spine', ex=(12, 0, 0), t=(.6, 1), ext=True)
S.light(P(-55, RO, 8), '#fff1da', .7, 14); S.light(P(-10, RO, 10), '#fff1da', .5, 13); S.light(P(-100, RO, 8), '#fff1da', .5, 13); S.light((18, -9, 5), '#cfe6ff', .6, 14)
S.view('hero', (0, 0, 0), 190, -34, 15, 34); S.view('cut', (0, 0, 0), 175, -44, 18, 34, cut=True); S.view('ex', (0, -8, 8), 330, -42, 18, 34, explode=1); S.view('in1', (4, -16, 10), 46, -36, 18, 34, cut=True); S.view('in2', (0, -24, 16), 34, -40, 26, 34, cut=True)
