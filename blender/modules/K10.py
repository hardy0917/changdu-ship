"""K10 混流段：把液態氫混進往船尾的噴流"""
import kit_k as K; from kit_k import *
h = K.begin('K10'); rng = np.random.default_rng(10); mt('plasma_mix', '#000000', emissive='#8fb4ff', estr=7)
K.hull(-h, h, 101, bands=((-h + 1.2, 'K_violet'), (h - 1.2, 'K_violet')), lines=(35, 155, -85), mats=('K_skin2',) * 5 + ('K_skin',) * 4 + ('K_skin3',)); K.bulk(-h + .8, ri=6.5); K.bulk(h - .8, ri=5)
pj = [(23, 1.2), (14, 1.8), (6, 3.4), (-6, 5.2), (-16, 4.6), (-23, 4.0)]
b = Builder(); b.lathe(pj[::-1], seg=48, mat='plasma_mix'); b.lathe([(x, r * .5) for x, r in pj][::-1], seg=32, mat='plasma'); b.lathe([(x, r * .2) for x, r in pj][::-1], seg=20, mat='plasma_core'); S.add(b, 'mix', 'mix')
wall = [(-23, 6.0), (-16, 6.9), (-6, 7.8), (6, 6.0), (14, 4.3), (23, 3.8)]
for a, cut, d in SIDE:
    t = 'c' if cut else 'k'; b = Builder(); b.shell(wall, .35, a, 90, 'hull_dark', 'K_bronze'); [b.pipe([P(q, r + .2, x) for x, r in wall], .16, 6, 'accent_blue') for q in np.arange(a[0] + 4, a[1], 8.)]; S.add(b, f'chamber_{t}', 'chamber', ex=d * (7 if cut else 3), t=(.55, 1), cut=cut); S.add((lambda q: (q.tube(5.2, 4.6, 17, h, a, 60, 'hull_grey', .1), q)[1])(Builder()), f'spine_{t}', 'spine', ex=d * (9 if cut else 4), t=(.55, 1), cut=cut, ext=True)
    c = Builder()
    for i, x in enumerate((-20, -14.5, -9, 10, 15.5)): r = 11.6 if i < 3 else 8.6; c.tube(r, r - 2.6, x - 1.4, x + 1.4, a, 90, 'hull_white' if i % 2 else 'K_bronze', .18); c.tube(r + .15, r - .1, x - .6, x + .6, a, 90, 'copper'); c.tube(r - 2.5, r - 2.7, x - .4, x + .4, a, 90, 'K_violet')
    S.add(c, f'choke_{t}', 'choke', ex=d * (13 if cut else 6), t=(.45, 1), cut=cut)
b = Builder(); m = Builder(); p_ = Builder(); q_ = Builder(); th = Builder(); s = Builder()
for x, r, n in ((4, 8.4, 24), (-2.5, 9.8, 28)):  # 注料環
    b.torus(r + 1.4, .55, x, seg=100, tube=12, mat='accent_blue')
    for i in range(n): a = i * 360 / n + 3; b.rod(P(a, r + 1.2, x), P(a, r - 1.4, x - 2), .24, 8, 'foil_silver'); b.rod(P(a, r - 1.4, x - 2), P(a, r - 1.9, x - 2.5), .14, 6, 'light_blue')
S.add(b, 'injector', 'injector')
for i in range(8):
    a = 22 + i * 32; p = P(a, 22.5); m.rod((-3, p[1], p[2]), (h, p[1], p[2]), 1.0, 18, 'foil_silver'); m.rod(P(a, 22.5, -2.5), P(a, 11, -2.5), .6, 12, 'accent_blue'); m.rod(P(a, 22.5, 4), P(a, 10, 4), .6, 12, 'accent_blue'); [m.rod(p + (x, 0, 0), p + (x + .5, 0, 0), 1.25, 20, 'accent') for x in (2, 9, 16)]
    with p_.at(polar(a, 16.6, -2.5)): p_.box((3.2, 3.2, 2.6), (0, 0, 0), 'hull_white', .3); p_.box((3.3, .5, .6), (0, -1.5, .4), 'light_blue'); p_.rod((-2.6, 0, 0), (2.6, 0, 0), 1.0, 20, 'tech')
    with p_.at(polar(a, 15.6, 5.5)): p_.box((2.6, 2.8, 2.2), (0, 0, 0), 'K_bronze', .25)
S.add(m, 'main', 'main', ex=(0, 8, -6), t=(.45, .95)); S.add(p_, 'pump', 'pump', ex=(0, 4, -3), t=(.5, 1))
for i in range(12):
    a = 16 + i * 20
    with q_.at(polar(a, float(f(-14, 6.2)), -14)): q_.box((8, 3.4, 2.0), (0, 0, 0), 'radiator_cold', .2); [q_.box((.3, 3.5, 2.3), (x, 0, 0), 'copper') for x in np.arange(-3.5, 3.6, 1)]
S.add(q_, 'exchanger', 'exchanger', ex=(-4, 11, -9), t=(.4, .9))
for i in range(10):                              # 推力架
    a = 14 + i * 25.5; th.truss(P(a, 11.8, -17), P(a, float(f(19, 3.8)), 19), 1.7, 12, .2, 'frame_white'); th.box((2.2, 2.2, 2.2), P(a, 12, -17), 'K_bronze', .3)
S.add(th, 'thrust', 'thrust', ex=(0, 0, 0))
for i in range(6):
    a = 30 + i * 38
    with s.at(polar(a, float(f(16, 6.0)), 12)): s.box((5, 5, 2.4), (0, 0, 0), 'hull_white', .3); s.box((5.1, 4, .6), (0, 0, -.5), 'shipwin')
S.add(s, 'control', 'control', ex=(6, 13, -10), t=(.4, .9))
S.light((-8, -9, 4), '#9fb8ff', 1.3, 17); S.light((14, -8, 4), '#b48cff', .8, 13); S.light(P(-40, 20, 0), '#fff1da', .6, 15)
K.views(h, 32, (((-2, -8, 5), 44, -58, 20), ((2, -8, 4), 24, -66, 14)))
