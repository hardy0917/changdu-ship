"""K09 黑洞心臟：旋轉黑洞、吸積盤、雙向噴流與磁場籠。黑洞與盤面畫大了約百億倍"""
import kit_k as K; from kit_k import *
h = K.begin('K09'); rng = np.random.default_rng(9); mt('K09_hole', '#000000', rough=1., emissive='#000000', estr=0); mt('plasma_d1', '#000000', emissive='#fff3df', estr=13); mt('plasma_d2', '#000000', emissive='#ffb35a', estr=8); mt('plasma_d3', '#000000', emissive='#ff5a22', estr=6); mt('K09_ring', '#000000', emissive='#fff0d8', estr=9)
K.hull(-h, h, 91, bands=((-h + 1.2, 'K_violet'), (-20, 'K_violet'), (0, 'K_violet'), (20, 'K_violet'), (h - 1.2, 'K_violet')), lines=(35, 155, -85, 95, 215, -25), mats=('K_skin2',) * 6 + ('K_skin',) * 3 + ('K_skin3',)); K.bulk(-h + .8, ri=7); K.bulk(h - .8, ri=7)
for a, cut, d in SIDE:                           # 兩端軸幹
    b = Builder()
    for s in (-1, 1): x0, x1 = sorted((s * 24.5, s * h)); b.tube(4.4, 3.6, x0, x1, a, 60, 'hull_dark'); [b.tube(4.8, 3.5, x - .35, x + .35, a, 60, 'K_bronze') for x in np.arange(x0 + .6, x1, 1.6)]
    S.add(b, f'spine_{"c" if cut else "k"}', 'spine', ex=d * (9 if cut else 4), t=(.55, 1), cut=cut, ext=True)
b = Builder(); b.sphere(2.3, seg=64, mat='K09_hole'); S.add(b, 'hole', 'hole')
b = Builder(); b.torus(2.62, .1, 0, seg=96, tube=10, mat='K09_ring')
with b.at(R('z', 72), R('y', 12)): b.torus(2.66, .05, 0, seg=96, tube=8, mat='K09_ring')
S.add(b, 'photon', 'hole')
b = Builder()                                    # 吸積盤：法線沿船軸
for r0, r1, m, z in ((3.0, 4.6, 'plasma_d1', .16), (4.4, 7.0, 'plasma_d2', .24), (6.8, 10.6, 'plasma_d3', .34)): b.lathe([(-z * .3, r0), (-z, (r0 + r1) / 2), (-z * .5, r1), (z * .5, r1), (z, (r0 + r1) / 2), (z * .3, r0)], seg=110, mat=m, closed=True)
S.add(b, 'disc', 'disc', ex=(0, 0, 0))
b = Builder()
for s in (-1, 1):
    P0 = [(s * 2.2, .25), (s * 6, .8), (s * 14, 1.5), (s * 24, 2.3), (s * 32, 3.0)]; Q0 = [(x, r * .45) for x, r in P0]
    b.lathe(P0 if s > 0 else P0[::-1], seg=32, mat='plasma'); b.lathe(Q0 if s > 0 else Q0[::-1], seg=20, mat='plasma_core')
    for k in range(3): b.pipe([(s * (2.4 + 28 * t), (.6 + 2.6 * t) * math.cos(t * 13 + k * 2.09), (.6 + 2.6 * t) * math.sin(t * 13 + k * 2.09)) for t in np.linspace(0, 1, 90)], .1, 5, 'K_violet')
S.add(b, 'jet', 'jet')
# 磁場籠：三組互相垂直的懸吊環
MG = Builder()
for k, (r, w, tl) in enumerate(((13.2, 1.5, 0), (15.4, 1.3, 38), (15.4, 1.3, -38))):
    with MG.at(R('z', 90 + tl) if k else np.eye(4)):
        MG.tube(r + .7, r - .7, -w, w, seg=120, mat='hull_white', bevel=.2); MG.tube(r + .85, r + .6, -w * .45, w * .45, seg=120, mat='copper'); MG.tube(r - .66, r - .85, -w * .5, w * .5, seg=120, mat='K_violet')
        for q in range(0, 360, 15): MG.box((w * 2.2, .7, 1.9), (0, 0, 0), 'K_bronze', .1) if 0 else MG.tube(r + 1.0, r - .75, -w * 1.08, w * 1.08, (q - 1.4, q + 1.4), 200, 'K_bronze')
S.add(MG, 'magnet', 'magnet', ex=(0, 0, 0))
# 承重球籠：測地線骨架
t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
FF = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; E = set(); N = 4
for A, B_, C_ in FF:
    g = {}
    for i in range(N + 1):
        for j in range(N + 1 - i): p = V[A] * (N - i - j) + V[B_] * i + V[C_] * j; g[i, j] = tuple(np.round(p / np.linalg.norm(p), 5))
    for (i, j), p in g.items(): [E.add(tuple(sorted((p, g[q])))) for q in ((i + 1, j), (i, j + 1), (i + 1, j - 1)) if q in g]
RCG = 23.4
for nm, cu in (('k', False), ('c', True)):
    b = Builder(); nodes = set()
    for p, q in E:
        m = np.add(p, q) / 2; a = math.degrees(math.atan2(m[1], m[2])); front = -110 < a < 10
        if front != cu or math.hypot(m[1], m[2]) < .2: continue
        p, q = np.array(p) * RCG, np.array(q) * RCG; b.rod(p, q, .28, 7, 'K_sic', caps=False); b.rod(p * .955, q * .955, .14, 5, 'frame_white', caps=False); b.rod(p, q * .955, .1, 5, 'frame', caps=False); nodes |= {tuple(p), tuple(q)}
    for p in nodes: b.sphere(.62, p, 14, 'K_bronze'); p = np.array(p); b.rod(p * .955, p * 1.0, .2, 6, 'frame_white')
    S.add(b, f'cage_{nm}', 'cage', ex=(D1 * 15 if cu else D2 * 8), t=(.4, .95), cut=cu)
b = Builder()                                    # 籠子到承力殼的支柱
for i in range(9):
    a = 18 + i * 28
    for x in (-10, 10): r = math.sqrt(RCG ** 2 - x * x); b.truss(P(a, r, x), P(a, float(f(x * 1.4, 3.8)), x * 1.4), 1.5, 6, .16, 'frame_white')
S.add(b, 'strut', 'cage', ex=(0, 5, -4), t=(.4, .95))
b = Builder(); tw = Builder(); ht = Builder(); mo = Builder(); sh = Builder()
for i, a in enumerate((20, 80, 140, 200, 260, 320)):       # 餵料砲：沿盤面切線把料送進去
    sel = (a + 180) % 360 - 180
    with b.at(polar(a, 0, 0)):
        b.rod((0, 6, 21.6), (0, 6.6, 11), .5, 12, 'hull_white'); [b.rod((0, 6 + .6 * t, 21.6 - 10.6 * t), (0, 6 + .6 * (t + .03), 21.6 - 10.6 * (t + .03)), .85, 14, 'copper') for t in (.1, .3, .5, .7, .9)]; b.box((2.6, 2.6, 2.8), (0, 6, 22), 'K_bronze', .3); b.rod((0, 6.6, 11), (0, 5.4, 8.4), .12, 6, 'molten'); b.rod((0, 6, 22), (3, 6, 30 if not -112 < sel < 12 else 23), .35, 8, 'accent_blue')
S.add(b, 'feeder', 'feeder', ex=(0, 0, 0))
for i in range(12):                              # 重力拖曳塊：成對的重物，用引力牽著黑洞走
    a = i * 30 + 10; x = -20 if i % 2 else 20
    if -112 < ((a + 180) % 360 - 180) < 12 and i % 2 == 0: pass
    with tw.at(polar(a, 9.6, x)): tw.box((4.2, 3.6, 2.8), (0, 0, 0), 'hull_black', .4); tw.box((4.3, .5, 2.9), (0, 0, 0), 'accent', .1); tw.rod((0, 0, 1.2), (0, 0, 3.4), .3, 8, 'steel')
for x in (-20, 20): tw.torus(13.2, .36, x, seg=90, tube=8, mat='steel')
S.add(tw, 'tow', 'tow', ex=(0, 0, 0))
for a, cut, d in SIDE:                           # 熱輻射收集罩：盤面的光打在這裡
    ht = Builder()
    for i, x in enumerate(np.arange(-9, 9.1, 3.)):
        r = math.sqrt(20.2 ** 2 - x * x); n = 40
        for q in np.arange(a[0] + 4.5, a[1], 9.):
            with ht.at(polar(q, r, x), R('y', math.degrees(math.asin(x / 20.2)))): ht.box((2.6, 2.9, .35), (0, 0, 0), 'radiator', .05); ht.box((2.2, .2, .2), (0, 0, .3), 'copper')
    S.add(ht, f'heat_{"c" if cut else "k"}', 'heat', ex=d * (10 if cut else 4), t=(.45, 1), cut=cut)
for i in range(7):
    a = 24 + i * 34
    with mo.at(polar(a, 29.4, 20 if i % 2 else -20)): mo.box((7, 6, 2.6), (0, 0, 0), 'hull_white', .35); mo.box((7.1, 5, .6), (0, 0, -.6), 'shipwin'); mo.cyl(.01, 0, .01) if 0 else None; mo.rod((0, 0, -1.3), (0, 0, -4.6), .3, 8, 'K_bronze'); mo.sphere(.7, (0, 0, -4.8), 16, 'glass_dark')
S.add(mo, 'monitor', 'monitor', ex=(0, 15, -12), t=(.35, .85))
for a, cut, d in SIDE:
    sh = Builder()
    for s in (-1, 1): x0, x1 = sorted((s * 27.5, s * 28.9)); sh.tube(26, 6.2, x0, x1, a, 100, 'hull_dark', .1); sh.tube(25, 7, *sorted((s * 27.2, s * 27.5)), a, 100, 'foil_gold'); sh.tube(25.4, 6.6, *sorted((s * 28.9, s * 29.4)), a, 100, 'K_ice')
    S.add(sh, f'shield_{"c" if cut else "k"}', 'shield', ex=d * (13 if cut else 4), t=(.4, .95), cut=cut)
S.light((0, -5, 3), '#ffb978', 1.5, 20); S.light((0, 6, -4), '#ff8a4a', 1., 18); S.light((-22, -5, 2), '#b08cff', .7, 13); S.light((22, -5, 2), '#b08cff', .7, 13)
K.views(h, 36, (((0, 0, 0), 44, -40, 16), ((0, 0, 0), 22, -28, 14)))
