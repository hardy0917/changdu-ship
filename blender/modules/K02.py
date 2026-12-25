"""K02 感知與思考核心：環形望遠鏡、行星級電腦與記憶庫"""
import kit_k as K; from kit_k import *
h = K.begin('K02'); rng = np.random.default_rng(2); mt('K02_mind', '#39434d', 'data', 5, 1., .5, emissive='#7fd6ff', estr=2.6); mt('K02_mem', '#8a7a5c', 'data', 4, 1., .6, emissive='#ffcf8a', estr=1.6)
EYE = [i * 30 + 5 for i in range(12)]
K.hull(-h, h, 21, bands=((h - 1.2, 'K_line'),), lines=(), holes=[(a - 7, a + 7, -4.5, 4.5) for a in EYE] + [(a - 367, a - 353, -4.5, 4.5) for a in EYE]); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
for nm, sel, cu in (('k', lambda a: 10 < a < 250, False), ('c', lambda a: not 10 < a < 250, True)):
    b = Builder(); d = D1 if cu else D2
    for a in EYE:
        if not sel(a): continue
        with b.at(polar(a, float(f(0)), 0), R('y', -90)):          # 局部 +X 朝外
            b.lathe([(-1.6, 2.9), (.9, 3.5), (1.5, 3.4), (1.5, 2.9), (-1.2, 2.5)], seg=48, mat='K_bronze'); b.lathe([(-.6, 2.7), (-1.1, 1.8), (-1.35, .9), (-1.4, .35)], seg=48, mat='foil_silver'); b.cyl(.5, -1.5, .6, 20, 'hull_dark', .06); b.cyl(.7, .6, .9, 20, 'hull_white', .05); b.tube(3.55, 3.4, 1.1, 1.3, seg=48, mat='K_line')
            for k in range(3):
                with b.at(R('x', k * 120 + 90)): b.rod((.75, 0, .6), (1.3, 0, 3.0), .08, 5, 'frame_white')
    S.add(b, f'eye_{nm}', 'eye', ex=d * (62 if cu else 40), t=(0, .4), cut=cu, ext=True)
# 天線冠：船殼前緣一圈相位陣列
for nm, AA, cu in (('k', np.arange(14, 250, 8.), False), ('c', np.arange(-106, 8, 8.), True)):
    b = Builder()
    for a in AA:
        with b.at(polar(a, float(f(9)) + .15, 9), R('y', 10)): b.box((5.2, 2.5, .3), (0, 0, .1), 'hex_tile', .06); b.box((4.6, .16, .12), (0, 0, .3), 'K_amber'); b.box((.5, .5, .9), (-2.2, 0, .5), 'tech', .08)
    S.add(b, f'array_{nm}', 'array', ex=(D1 * 62 if cu else D2 * 40), t=(0, .4), cut=cu, ext=True)
# 思考核心：四層同心運算殼
for k, (r, m) in enumerate(((16.4, 'K02_mind'), (14.0, 'K02_mind'), (11.7, 'K02_mind'), (9.5, 'K02_mind'))):
    w = 10.4 - k * 1.1
    for a, cut, d in SIDE:
        if cut: a = (-110 , 10)
        b = Builder(); na = 24 - k * 3; st = 360 / na
        for q in np.arange(a[0] + st / 2, a[1], st):
            for x in np.linspace(-w + 1.6, w - 1.6, 5):
                with b.at(polar(q, r, x)): b.box((w * 2 / 5 - .5, rad(st) * r - .5, .7), (0, 0, 0), m, .08)
        for x in (-w, w): b.tube(r + .3, r - .5, x - .25, x + .25, a, 96, 'K_bronze')
        for x in np.linspace(-w, w, 6)[1:-1]: b.tube(r + .1, r - .3, x - .1, x + .1, a, 96, 'light_blue')
        S.add(b, f'mind_{k}_{"c" if cut else "k"}', 'mind', ex=d * ((14 - k * 3.4) if cut else (7 - k * 1.6)) + (0, 0, 0), t=(.4, .95), cut=cut)
b = Builder(); c = Builder(); g = Builder(); e = Builder()
for i in range(20):                               # 記憶庫：石英板書架
    a = i * 18 + 9
    with b.at(polar(a, 7.4, 0)): b.box((15, 1.5, 1.7), (0, 0, 0), 'K02_mem', .12); [b.box((.14, 1.56, 1.76), (x, 0, 0), 'K_bronze') for x in np.arange(-7, 7.1, 1.75)]
b.tube(6.4, 6.2, -7.6, 7.6, seg=60, mat='glass_frost')
for i in range(9):
    a = 20 + i * 27; p = P(a, 5.6); c.rod((-12, p[1], p[2]), (12, p[1], p[2]), .3, 10, 'accent_blue' if i % 2 else 'steel'); [c.rod(P(a, 5.6, x), P(a, 17.3, x), .14, 6, 'accent_blue' if i % 2 else 'steel') for x in (-9.6, 9.6)]
c.torus(17.4, .3, -9.6, KEEP, 100, 8, 'steel'); c.torus(17.4, .3, 9.6, KEEP, 100, 8, 'accent_blue')
for i in range(8):                                # 議事環城：每座城直徑 400 km
    a = 24 + i * 29
    with g.at(polar(a, 19.3, -5.4)): g.torus(1.9, .42, 0, seg=48, tube=12, mat='hull_white'); g.tube(1.96, 1.8, -.45, .45, seg=48, mat='shipwin'); g.cyl(.5, -1, 1, 20, 'K_bronze', .1); [g.rod((0, 0, 0), P(k * 60, 1.8), .12, 6, 'frame_white') for k in range(6)]; g.rod((0, 0, 2.0), (0, 0, 3.4), .2, 8, 'steel')
for i in range(3):                                # 重力波干涉臂，沿內殼繞一圈
    x = (-7, 0, 7)[i]; rr = float(f(x, 4.7)); e.torus(rr, .16, x, KEEP, 120, 6, 'light_green'); [e.box((1.4, 1.4, 1.0), P(a, rr, x), 'hull_white', .15) for a in range(20, 250, 38)]
S.add(b, 'memory', 'memory', ex=(-24, 0, 0), t=(.5, 1)); S.add(c, 'coolant', 'coolant', ex=(0, 0, 0)); S.add(g, 'council', 'council', ex=(0, 9, -8), t=(.4, .9)); S.add(e, 'gravity', 'gravity', ex=(0, 15, -12), t=(.35, .85))
S.light(P(-50, 22, 0), '#cfeaff', .9, 17); S.light(P(-50, 12, 0), '#7fd0ff', .6, 12); S.light(P(120, 25, 0), '#fff1da', .5, 14)
K.views(h, 28, (((2, -10, 8), 44, -52, 24), ((0, -8, 4), 26, -70, 18)))
