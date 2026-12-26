"""N10 中子星引擎：開放的裝甲骨架，中間抓著一顆中子星"""
import kit_n as K; from kit_n import *
h = K.begin('N10'); rng = np.random.default_rng(10)
mt('N_violet', '#000000', emissive='#9a7bff', estr=5.); mt('N10_star', '#000000', emissive='#d8ecff', estr=9.); mt('N10_halo', '#9fd0ff', opacity=.16, rough=1., emissive='#5fb0ff', estr=1.2); mt('N10_disc', '#000000', emissive='#ffb060', estr=2.6); mt('N10_disc2', '#000000', emissive='#ff6a30', estr=1.6)
b = Builder(); ball(b, 2.6, mat='N10_star', seg=64); ball(b, 3.6, mat='N10_halo', seg=48); [ball(b, .7, (math.cos(a) * 2.35, .8 * k, 2.2 * k * .5 + .0), 'plasma_core', 20) for a, k in ((.6, 1), (3.7, -1))]
S.add(b, 'star', 'star', ex=(0, 0, 0))
b = Builder()                                    # 磁力線：偶極場
for p in range(10):
    for L in (9.5, 14.5):
        a = p * 36 + (18 if L > 10 else 0); pts = []
        for t in np.linspace(math.asin(math.sqrt(2.7 / L)), math.pi - math.asin(math.sqrt(2.7 / L)), 26): r = L * math.sin(t) ** 2; pts.append((r * math.cos(t), r * math.sin(t) * math.sin(rad(a)), r * math.sin(t) * math.cos(rad(a))))
        b.pipe(pts, .1, 5, 'N_flow' if L > 10 else 'N_violet')
S.add(b, 'field', 'field', ex=(0, 0, 0))
b = Builder()
for r0, r1, m in ((10.2, 11.6, 'N10_disc'), (11.8, 13.2, 'N10_disc2'), (13.4, 14.2, 'N10_disc')):
    with b.at(R('y', 14)): b.tube(r1, r0, -.12, .12, seg=140, mat=m)
for a in (40, 220):                               # 從盤內緣沿磁力線掉到兩極
    q = [polar(a, r, x)[:3, 3] for r, x in ((10.2, 0), (8.6, 2.6), (5.6, 4.6), (2.4, 3.8), (.7, 2.6))]; b.pipe(q, .3, 8, 'N10_disc', bend=1.); b.pipe([p * (-1, 1, 1) for p in q], .3, 8, 'N10_disc', bend=1.)
S.add(b, 'stream', 'stream', ex=(0, 0, 22), t=(.3, .9))
b = Builder(); b.lathe([(-h, 2.6), (-14, 1.6), (-3, .7)], seg=28, mat='plasma'); b.lathe([(3, .7), (12, 1.0), (h, 1.0)], seg=28, mat='plasma'); b.cyl(.4, -h, h, 16, 'plasma_core'); S.add(b, 'jet', 'jet', ex=(0, 0, 0), ext=True)
b = Builder()                                    # 測地線球籠
V = np.array([p for q in [(0, s1, s2 * 1.618) for s1 in (-1, 1) for s2 in (-1, 1)] for p in (q, (q[1], q[2], 0), (q[2], 0, q[1]))], float); V /= np.linalg.norm(V[0]); E = [(i, j) for i in range(12) for j in range(i) if np.linalg.norm(V[i] - V[j]) < 1.1]; W = {}
for i, j in E: W[(i, j)] = (V[i] + V[j]) / np.linalg.norm(V[i] + V[j])
R0 = 18.; segs = [(V[i], W[k]) for k in E for i in k]; nb = list(W.items()); segs += [(p, q) for a, (k, p) in enumerate(nb) for l, q in nb[:a] if np.linalg.norm(p - q) < .72]
for p, q in segs: b.rod(p * R0, q * R0, .34, 8, 'N_chrome', caps=False); b.rod(p * (R0 - 1), q * (R0 - 1), .14, 6, 'N_flow', caps=False)
for p in list(V) + list(W.values()):
    M, _ = S.frame(p * (R0 - 1.4), p * (R0 + 1.4))
    with b.at(M): b.prism([(1.5 * math.cos(a), 1.5 * math.sin(a)) for a in np.arange(0, TAU - .01, TAU / 6)], 2.4, 'N_orange' if rng.random() < .25 else 'N_dark', .3)
S.add(b, 'cage', 'cage', ex=(0, 10, 0), t=(.2, .8), ext=True)
b = Builder()
for x in (-9.5, 9.5): b.torus(13.2, .9, x, seg=110, tube=14, mat='copper'); b.torus(13.2, .3, x + .9, seg=110, tube=6, mat='N_flow'); [b.box((2.4, 1.6, 2.4), polar(a, 13.2, x)[:3, 3], 'N_dark', .2) for a in range(0, 360, 30)]
S.add(b, 'coil', 'coil', ex=(0, 0, -20), t=(.3, .9))
b = Builder()
for i in range(6):
    a = i * 60 + 20; M, _ = S.frame(polar(a, 20.5, 0)[:3, 3], (0, 0, 0))
    with b.at(M): b.box((3.4, 3.4, 4.6), (0, 0, -2), 'N_arm2', .4); b.box((3.5, .6, 3), (0, -1.6, -2), 'N_orange', .1); [b.rod((u, v, 0), (u * .6, v * .6, 5.4), .3, 10, 'N_chrome', r2=.18) for u in (-.8, .8) for v in (-.8, .8)]; b.sphere(.5, (0, 0, 6), 12, 'molten')
S.add(b, 'feeder', 'feeder', ex=(0, 0, 30), t=(.1, .7), ext=True)
b = Builder()                                    # 船頭側的屏蔽牆
for x, d, m in ((h - 1.2, 1.2, 'foil_gold'), (h - 2.4, 2.2, 'N_dark'), (h - 3.4, 3.4, 'N_chrome')): r = 22.5 - d; b.lathe([(x - .3, 3.6), (x - .3, r), (x + .3, r + .3), (x + .3, 3.6)], seg=8, mat=m, closed=True)
S.add(b, 'shield', 'shield', ex=(18, 0, 0), t=(0, .6), ext=True)
# 四片裝甲大樑：上白下灰，把噴口和船身連起來
def blade(b, w0, w1, z0, z1, up, m):
    P = [(-h, -w1), (-h + 8, -w1 - 1.6), (h - 10, -w0 - 2), (h, -w0), (h, w0), (h - 10, w0 + 2), (-h + 8, w1 + 1.6), (-h, w1)]; b.prism(P, z1 - z0, m, .8, z0); b.prism([(x * .82, y * .62) for x, y in P], .9, 'N_dark', .3, z1); [b.box((5.4, w0 * .7, .6), (x, 0, z1 + .8), 'N_arm2' if k % 2 else 'N_arm', .15, base=True) for k, x in enumerate((-13, -5, 3, 11))]; [b.box((h * 1.7, .3, .3), (0, s * (min(w0, w1) + .4), z0 + (z1 - z0) * .3), 'N_win') for s in (-1, 1)]
for nm, rot, r, w0, w1, m, cu in (('top', 0, 23.4, 9, 7, 'N_arm', False), ('far', 90, 23.8, 7, 6, 'N_arm', False), ('bot', 180, 21, 8, 6, 'N_low', False), ('near', 270, 23.8, 7, 6, 'N_arm', True)):
    b = Builder()
    with b.at(R('x', -rot)):
        blade(b, w0, w1, r, r + 3.2, 1, m)
        for x in (-16, 0, 16): b.truss((x, 0, 19.2 if abs(x) < 5 else 21), (x, 0, r + .4), 2.2, 2, .22, 'frame_white')
        if rot in (0,): b.prism([(-h, -.9), (-2, -.9), (6, 0), (-2, .9), (-h, .9)], 1.5, 'N_arm2', .3, r + 4); [b.prism([(-h - 4 + k, -.45), (-h + 13, -.45), (-h + 13, .45), (-h - 4 + k, .45)], 2.6, ('N_arm', 'N_arm2', 'N_arm')[j], .1, r + 5 + j * 2.6) for j, k in enumerate((0, 3, 6))]; b.box((9, 1., .4), (-h + 6, 0, r + 11.6), 'N_red')
    d = np.array((0, math.sin(rad(rot)), math.cos(rad(rot)))); S.add(b, f'keel_{nm}', 'keel', ex=d * 30, t=(0, .5), cut=cu, ext=True)
b = Builder()
for i in range(8):
    a = i * 45 + 22
    with b.at(polar(a, 19.5, 15.5)): b.cyl(1.7, -3.2, 3.2, 20, 'hull_white', .3); b.tube(1.9, 1.6, -1, 1, seg=20, mat='N_blue'); b.box((1.2, 1.2, 1.4), (0, 0, 2), 'N_dark', .1)
S.add(b, 'power', 'power', ex=(12, 0, 0), t=(.1, .7))
b = Builder()
for i in range(4):
    a = 45 + i * 90
    with b.at(polar(a, 24, -13)): b.box((8, 5, 4), (0, 0, 0), 'N_dark', .5); b.box((8.2, .6, 4.2), (0, 0, 0), 'N_orange', .1); [b.cyl(1.2, -5.6, -4, 18, 'N_win') for _ in (0,)]
S.add(b, 'tug', 'tug', ex=(-10, 0, 0), t=(0, .6), ext=True)
S.light((0, -8, 0), '#bfe0ff', 2.2, 34); S.light((0, 6, 8), '#ffb070', 1., 26); S.light((0, 0, -10), '#bfe0ff', 1.2, 26)
d = 150; S.view('hero', (0, 0, 0), d * 1.1, -58, 18, 34); S.view('cut', (0, 0, 0), d * .95, -62, 20, 34, cut=True); S.view('ex', (0, 0, 0), d * 2.2, -60, 18, 34, explode=1); S.view('in1', (0, 0, 0), 62, -60, 16, 34, cut=True)
