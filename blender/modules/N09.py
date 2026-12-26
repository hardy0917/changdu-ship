"""N09 棕矮星燃料艙：十顆自己把自己抓緊的氫球"""
import kit_n as K; from kit_n import *
h = K.begin('N09'); K.plain(h, 91, holes=[(-1, 3, -16, 16, .08, .92)]); rng = np.random.default_rng(9)
for i, (c, e, s) in enumerate((('#7a2f3a', '#ff4a2a', 1.1), ('#8a4a2c', '#ff7a30', 1.2), ('#5c2a4a', '#e0407a', 1.0))): mt(f'N09_{i}', c, 'Y01_jup', [1, 1], 1., 0., emissive=e, estr=s * .55); S.MATS[f'N09_{i}']['off'] = [i * .3, 0]
C = [(-12.5, -15, 2.4), (0, -15.5, 2.4), (12.5, -15, 2.4), (-6.5, -9.5, -12.5), (6.5, -9.5, -12.5), (-12.5, 14, 3), (0, 14.5, 3), (12.5, 14, 3), (-6.5, 9.5, -12), (6.5, 9.5, -12)]
b = Builder(); c = Builder()
for i, (x, y, z) in enumerate(C):
    ball(b, 4.6, (x, y, z), f'N09_{i % 3}', 72, .97)
    with c.at(T(x, y, z), R('z', i * 25)):
        for s in (-3.4, 0, 3.4): c.torus(math.sqrt(5.6 ** 2 - s * s) + .1, .2, s, seg=64, tube=8, mat='copper' if s else 'N_chrome')
        for a in (45, 135, 225, 315):
            q = polar(a, 5.7)[:3, 3]; c.box((2, 1.1, 1.1), q, 'N_dark', .15); c.box((2.1, .3, .3), q * 1.08, 'N_flow')
S.add(b, 'dwarf', 'dwarf', ex=(0, -10, 4), t=(.3, .9)); S.add(c, 'cage', 'cage', ex=(0, 4, 2), t=(.4, .9))
b = Builder()
for i, (x, y, z) in enumerate(C):
    q = np.array([x, y * .33, z * .3]); p = np.array([x, y, z]); d = (q - p) / np.linalg.norm(q - p); b.rod(p + d * 5, q, .55, 14, 'glass_frost'); b.rod(p + d * 4.6, q, .22, 10, 'plasma'); b.rod(p + d * 4.7, p + d * 6, .9, 16, 'N_arm', r2=.6)
S.add(b, 'siphon', 'siphon', ex=(0, 0, 14), t=(.4, .9))
b = Builder()
for s in (-1, 1): b.rod((-h, s * 5.2, -3.4), (h, s * 5.2, -3.4), 1.1, 18, 'foil_gold'); [b.tube(1.3, 1., x - .4, x + .4, seg=18, mat='N_chrome') if False else b.box((.8, 2.6, 2.6), (x, s * 5.2, -3.4), 'N_dark', .3) for x in np.arange(-16, 17, 8)]
S.add(b, 'main', 'main', ex=(0, 0, -14), t=(.4, .9))
b = Builder()
for x in (-18, 18):
    for y in (-14, 14): b.box((2.6, 8, 5), (x * .97, y, -3), 'N_arm', .3); b.box((2.7, 5, .5), (x * .97, y, -2), 'N_flow'); [b.cyl(1.1, 0, .01) if False else b.rod((x * .97, y + u, -5.5), (x * .97, y + u, -7.4), .7, 12, 'copper') for u in (-2.4, 0, 2.4)]
S.add(b, 'pump', 'pump', ex=(0, 0, -20), t=(.4, .9))
b = Builder()                                    # 收集星雲氣體的磁漏斗，掛在外側
for x in (-11, 11):
    p = surf(-1, 4, x, .55, -.4)
    with b.at(T(*p), R('x', 0)):
        with b.at(R('z', -90), R('y', 32)): [b.torus(2 + k * 1.2, .24, 1.5 + k * 2.2, seg=48, tube=8, mat='N_chrome' if k % 2 else 'N_orange') for k in range(4)]; [b.rod(polar(a, 1.8, .4)[:3, 3], polar(a, 5.6, 8.1)[:3, 3], .16, 6, 'frame_white') for a in range(0, 360, 45)]; b.cyl(1.8, -1, 1, 24, 'N_dark', .2)
S.add(b, 'scoop', 'scoop', ex=(0, -36, -30), t=(0, .5), ext=True)
b = Builder()
for x in np.linspace(-16, 16, 9): b.box((2.6, 1.0, 11), (x, 25, -1), 'radiator', .1)
S.add(b, 'cooler', 'cooler', ex=(0, 24, 0), t=(.4, .9))
b = Builder()
for x in (-16.4, 16.4): b.beam(vert(3, x, -.7), vert(4, x, -.7), 1., .9, 'N_orange', .1)
for v in (.06, .94): b.beam(surf(-1, 3, -16, v, -.7), surf(-1, 3, 16, v, -.7), 1., .9, 'N_chrome', .1)
for i in range(4): u = -9.6 + i * 6.4; b.beam(surf(-1, 3, u, .06, -.3), surf(-1, 3, u, .94, -.3), .4, .5, 'N_arm2')
slab(b, -1, 3, -15.8, 15.8, .08, .92, .5, .1, 'glass')
S.add(b, 'window', 'window', ex=D1 * 62, t=(0, .4), cut=True, ext=True)
for s in (-1, 1):                                # 側舷引擎艙：掛在短翼外面，負責轉向和煞車
    b = Builder(); Y = s * 50.; K.dart(b, [-30, -24, -6, 14, 28, 36], [4.5, 6.4, 7.4, 6.6, 4.4, 1.8], [4, 6.5, 7.5, 6, 3.6, 1.5], [-5, -8, -9, -7.5, -5, -2.4], Y, rng, 'N_blue' if s < 0 else 'N_red', (4.,), 4.)
    for k in range(2): z = 7.2 - k * 5.4; b.lathe([(-34 , 3.0), (-30, 2.5), (-27, 1.6)], seg=32, mat='N_chrome') if False else None
    with b.at(T(0, Y, 3.6)): [b.lathe([(-33.5, 2.4), (-32, 2.7), (-29, 2.2), (-29, 1.6), (-33.4, 2.0)], seg=36, mat='N_dark', closed=True) for _ in (0,)]; b.cyl(1.9, -32.4, -31.8, 28, 'N_win'); b.rod((30, -1.6, -1), (52, -1.6, -1), .42, 10, 'N_chrome', r2=.2); b.rod((30, 1.6, -1), (47, 1.6, -1), .42, 10, 'hull_dark', r2=.2); [b.box((3, 2.6, 2.6), (x, 0, -9 + abs(x - 6) * .12), 'N_dark', .3) for x in (-4, 6, 16)]; [b.sphere(.4, (x, s * 7.4, 1), 10, 'light_warm') for x in (-14, -10, -6)]
    r0 = float(dm('hw', 0)) - .5
    for z0, x0, x1 in ((9.5, -15, 7), (-1., -12, 4)): p = [(x0, s * r0), (x1 + 4, s * r0), (x1, s * 44.5), (x0 - 2, s * 44.5)]; b.prism(p if s > 0 else p[::-1], 1.7, 'N_arm' if z0 > 0 else 'N_low', .3, z0)
    for x in (-10, 0): b.truss((x, s * r0, -4), (x, s * 45, 1), 2, 5, .2, 'frame_white')
    S.add(b, f'pod_{"c" if s < 0 else "k"}', 'pod', ex=(0, s * 34, 4), t=(0, .5), cut=s < 0, ext=True)
S.light((0, -20, 4), '#ff8a50', 1.3, 24); S.light((0, -12, -8), '#ff6a4a', .9, 18); S.light((0, 10, 2), '#ff8a50', .8, 20)
K.views(h, 40, (((0, -10, -2), 48, -62, 18),))
