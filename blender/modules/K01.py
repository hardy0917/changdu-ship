"""K01 冰冠：船頭的防撞冰、除塵雷射與集塵磁場"""
import kit_k as K; from kit_k import *
h = K.begin('K01'); rng = np.random.default_rng(1); K.spine(-h, 2); K.bulk(-h + .8)
xe = np.concatenate([np.linspace(-h, 12, 14), 18 * np.sin(np.linspace(math.asin(12 / 18), math.pi / 2, 12))[1:]])
def pr(d): p = np.stack([xe - d * .55 * np.clip((xe + 4) / 22, 0, 1), np.maximum(0, f(xe, d))], 1); p[-1, 1] = 0; return p
def shell(b, d0, d1, a, mo, mi=None): b.lathe(np.vstack([pr(d0), pr(d1)[::-1]]), a, 120, mo, closed=True)
for a, cut, d in SIDE:
    n = 'cut' if cut else 'keep'; fw = np.array((26, 0, 0)); u = lambda p, q, x: d * (p if cut else q) + fw * x
    b = Builder(); shell(b, 0, .35, a, 'K_ice')                    # 外層冰磚
    for i in range(9):
        x0, x1 = -h + 1 + i * 3.1, -h + 1 + i * 3.1 + 2.8; K.ppanels(b, x0, x1, a, 1, 14 if cut else 28, -.02, .32, .3, ('K_ice', 'K_ice', 'ice'), .03, i * 7 + cut)
    for q in ((35, 95, 155, 215) if not cut else (-85, -25)): K.merid(b, q, -h + .1, 9, -.4, .32, .12, 'K_line' if q in (35, 155, -85) else 'K_amber')
    S.add(b, f'brick_{n}', 'brick', ex=u(56, 38, .9), t=(0, .4), cut=cut, ext=True)
    b = Builder(); shell(b, .6, 4.0, a, 'K_ice'); S.add(b, f'ice_{n}', 'ice', ex=u(40, 26, .65), t=(.1, .55), cut=cut)
    b = Builder()
    for x in np.arange(-15, 13, 3.): r = float(f(x, 4.3)); r > 2 and b.tube(r, r - .4, x - .2, x + .2, a, 90, 'copper')
    for q in np.arange(a[0] + 6, a[1], 12.): b.pipe([P(q, r, x) for x, r in pr(4.5)[:-2]], .16, 6, 'accent_blue')
    S.add(b, f'cooling_{n}', 'cooling', ex=u(28, 18, .45), t=(.2, .65), cut=cut)
    b = Builder()
    for x in (-16, -11, -6, -1, 4, 9): r = float(f(x, 5.0)); r > 3 and b.ring_frame(r, .9, 1.3, x, a, 90, 'K_sic')
    for q in np.arange(a[0] + 5, a[1], 10.): b.pipe([P(q, r, x) for x, r in pr(5.2)[:-3]], .17, 5, 'frame_white'); b.pipe([P(q, r, x) for x, r in pr(6.2)[:-3]], .12, 5, 'frame')
    S.add(b, f'frame_{n}', 'frame', ex=u(16, 9, .25), t=(.3, .75), cut=cut)
# 除塵雷射：環繞冰冠的 12 座 (外凸)、中央主砲
for nm, AA, cu in (('k', range(20, 250, 30), False), ('c', (-100, -70, -40, -10), True)):
    b = Builder(); d = D1 if cu else D2
    for a in AA:
        r = float(f(3)); 
        with b.at(polar(a, r - .3, 3), R('y', 24)): b.box((4.2, 2.4, 1.1), (0, 0, .3), 'hull_white', .25); b.cyl(.62, 1.4, 4.2, 24, 'hull_dark', .1); b.tube(.8, .5, 4.0, 4.5, seg=24, mat='accent'); b.cyl(.48, 4.25, 4.35, 20, 'K_violet'); b.box((1.6, 1.2, .8), (-1.2, 0, 1.1), 'tech', .12); b.box((.5, 1.3, .15), (.9, 0, .92), 'light_warm')
    S.add(b, f'laser_{nm}', 'laser', ex=d * (56 if cu else 38) + (32, 0, 0), t=(0, .4), cut=cu, ext=True)
# 集塵磁環：船頭外伸出的三圈超導線圈
b = Builder()
RG = [(x, float(f(x)) + 3.) for x in (3.5, 9., 14.)]
for x, r in RG:
    b.torus(r, .38, x, seg=140, tube=10, mat='foil_silver'); b.torus(r, .14, x + .42, seg=140, tube=6, mat='K_line')
for i in range(6):
    a = i * 60 + 5
    for (x, r), (x2, r2) in zip(RG, RG[1:]): b.rod(P(a, r, x), P(a, r2, x2), .18, 8, 'frame_white')
    for x, r in RG: b.rod(P(a, float(f(x - 2)) - .4, x - 2), P(a, r, x), .22, 8, 'frame_white'); b.box((1.1, 1.3, 1.1), P(a, r, x), 'K_bronze', .15)
S.add(b, 'coil', 'coil', ex=(44, 0, 0), t=(0, .5), ext=True)
# 內部：儲水球、再凍廠、換磚工廠、前視觀測井
b = Builder(); g = Builder(); q_ = Builder(); o = Builder()
for i in range(8):
    a = i * 45 + 20; p = P(a, 9.8, -9); b.sphere(2.6, p, 32, 'hull_white'); b.torus(.1, .02, 0) if 0 else None
    with b.at(T(p)): b.tube(2.75, 2.5, -.3, .3, seg=40, mat='accent_blue'); b.rod((0, 0, 0), P(a, -6.2), .3, 8, 'steel')
    b.rod(p + (2.6, 0, 0), P(a, 6.8, .5), .24, 8, 'accent_blue')
for i in range(10):
    a = i * 36 + 12
    with g.at(polar(a, 6.6, 1.5)): g.box((5.0, 2.4, 1.8), (0, 0, 0), 'hull_grey', .3); g.box((5.1, .4, .5), (0, -1.1, .4), 'light_blue'); [g.cyl(.45, -2 + k * 1.5, -1 + k * 1.5, 14, 'K_bronze') for k in range(3)]; g.rod((2.5, 0, .5), (4.6, 0, 3.0), .3, 8, 'accent_blue')
for i in range(12):
    a = i * 30 + 18; x = -13.4 if i % 2 else -14.8
    with q_.at(polar(a, 12.6, x)): q_.box((2.6, 3.4, 1.4), (0, 0, 0), 'K_bronze', .2); q_.box((2.0, 2.6, .9), (0, 0, .8), 'K_ice', .1); q_.box((2.7, .3, .4), (0, -1.6, .2), 'light_warm')
q_.torus(12.6, .22, -14.1, KEEP, 90, 8, 'steel')
o.cyl(2.2, 2, 12.5, 36, 'hull_white', .2, r2=1.6); o.tube(2.6, 2.1, 5, 6, seg=36, mat='K_bronze'); o.tube(2.4, 1.9, 8.4, 9, seg=36, mat='shipwin'); o.cyl(1.2, 12.4, 14.4, 28, 'glass_dark'); o.tube(1.5, 1.2, 12.4, 14.6, seg=28, mat='accent')
S.add(b, 'reserve', 'reserve', ex=(-14, 0, 0), t=(.5, 1)); S.add(g, 'freezer', 'freezer', ex=(6, 0, 0), t=(.5, 1)); S.add(q_, 'factory', 'factory', ex=(-4, 0, 0), t=(.5, 1)); S.add(o, 'lookout', 'lookout', ex=(18, 0, 0), t=(.5, 1))
S.light(P(-55, 14, -8), '#e8f4ff', .9, 16); S.light(P(-40, 9, 7), '#bfe0ff', .8, 12)
K.views(h, 26, (((-2, -8, 6), 44, -56, 22), ((4, -6, 4), 26, -70, 16)))
