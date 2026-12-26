"""N11 磁噴口：把中子星的噴流整理成一束"""
import kit_n as K; from kit_n import *
h = K.begin('N11'); rng = np.random.default_rng(11)
prof = lambda x: 9 + 8.5 * ((h - x) / (2 * h)) ** .75     # 船頭端窄、船尾端寬
for a, cut, d in ((KEEP, False, D2), (S.CUT, True, D1)):
    t = 'c' if cut else 'k'; b = Builder(); g = Builder(); l = Builder()
    for i, x in enumerate(np.linspace(h - 1.6, -h + 1.4, 7)): r = prof(x); b.tube(r + 1.5, r, x - .9, x + .9, a, 90, 'copper' if i % 2 else 'N_chrome', .2); g.torus(r + 1.7, .16, x, a, 90, 6, 'N_flow'); [b.box((2.2, 1.6, 1.4), polar(q, r + 1.9, x)[:3, 3], 'N_dark', .2) for q in np.arange(a[0] + 8, a[1], 30)]
    b.merge(g); S.add(b, f'coil_{t}', 'coil', ex=d * (26 if cut else 14), t=(.1, .7), cut=cut, ext=True)
    xs = np.linspace(-h + .6, h - .6, 9); l.shell([(x, prof(x) - .1) for x in xs], .3, a, 80, 'ceramic_black'); S.add(l, f'liner_{t}', 'liner', ex=d * (12 if cut else 6), t=(.3, .9), cut=cut)
    s = Builder()                                    # 外罩：分成一片一片的裝甲花瓣
    for q in np.arange(a[0] + 15, a[1], 30):
        w = 12.; X = np.array([h - .4, 2, -h + 1, -h - 5]); RR_ = np.array([14.6, 17.6, 21.4, 22.4])
        for k in range(3): fn = lambda x, v, q=q: polar(q - w + v * 2 * w, float(np.interp(-x, -X, RR_)), x)[:3, 3]; plate(s, fn, [(X[k] - .1, .02 + .06 * (k == 2)), (X[k], .98 - .06 * (k == 2)), (X[k + 1] + .1, .98 - .16 * (k == 2)), (X[k + 1] + .1, .02 + .16 * (k == 2))], .8, ('N_arm2', 'N_arm', 'N_dark')[k] if abs((q + 180) % 360 - 180) < 100 else 'N_low', np.array([0, 0, 0.]))
        p0, p1 = polar(q, 20.4, -h + 1.6)[:3, 3], polar(q, 14.4, h - 1)[:3, 3]; s.beam(p1, p0, .5, .5, 'frame_white')
    S.add(s, f'petal_{t}', 'petal', ex=d * (46 if cut else 30), t=(0, .5), cut=cut, ext=True)
b = Builder(); b.lathe([(h, 2.6), (4, 4.6), (-h, 8.6)], seg=40, mat='plasma'); b.lathe([(h, .8), (-h, 2.6)], seg=24, mat='plasma_core'); S.add(b, 'plume', 'plume', ext=True)
b = Builder()                                    # 四具輔助引擎
for i, (y, z) in enumerate(((-21, 11), (21, 11), (-20, -11), (20, -11))):
    for bb, cu in ((b, 0),):
        c = Builder(); K.dart(c, [-h - 2, -6, 6, h + 5], [5.4, 6.2, 5.6, 3.], [4.8, 5.8, 5.4, 3.4], [-5, -6, -5.6, -3.6], y, rng, 'N_blue' if y < 0 else 'N_red', (), z)
        with c.at(T(0, y, z)): c.lathe([(-h - 6, 4.4), (-h - 4.5, 4.7), (-h - 1, 4.0), (-h - 1, 3.2), (-h - 5.8, 3.8)], seg=40, mat='N_dark', closed=True); c.cyl(3.5, -h - 3.6, -h - 3, 36, 'N_win'); c.torus(2.2, .24, -h - 3.8, seg=36, tube=6, mat='N_white')
        c.beam((0, y * .72, z * .72), (0, y * .5, z * .5), 3, 2, 'N_dark', .3); S.add(c, f'aux_{i}', 'aux', ex=(-10, y * 1.2, z * 1.4), t=(0, .5), cut=i == 0, ext=True)
b = Builder()
for i in range(8):
    a = i * 45 + 22
    with b.at(polar(a, 14.6, h - 4)): b.box((4, 2.4, 2), (0, 0, 0), 'N_dark', .3); b.box((4.1, .4, .3), (0, 0, 1), 'N_orange')
S.add(b, 'power', 'power', ex=(14, 0, 0), t=(.1, .7))
b = Builder()
for i in range(6):
    a = i * 60 + 8
    with b.at(polar(a, 16.8, -4)): b.sphere(1.5, (0, 0, 0), 24, 'foil_silver'); b.rod((0, 0, 0), (7, 0, -3), .26, 8, 'glass_frost')
S.add(b, 'cooler', 'cooler', ex=(6, 0, 0), t=(.1, .7))
S.light((0, -6, 2), '#b9a6ff', 1.8, 26); S.light((-8, 0, 6), '#9fd0ff', 1.2, 24)
d = 110; S.view('hero', (0, 0, 0), d * 1.25, -120, 18, 34); S.view('cut', (0, 0, 0), d * 1.15, -62, 20, 34, cut=True); S.view('ex', (0, 0, 0), d * 2.5, -70, 18, 34, explode=1)
