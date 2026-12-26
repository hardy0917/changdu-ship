"""N12 十層剖面：從護牆到龍骨，一層露出一截"""
import kit_n as K; from kit_n import *
h = K.begin('N12'); K.CX = 60.; rng = np.random.default_rng(12); FF = [(-1, 4), (-1, 5)] + [(1, i) for i in range(6)]; TOPF = [(-1, 0), (-1, 1), (-1, 2)]
E_ = lambda k: h - 2.2 - k * 2.3                       # 第 k 層的船頭端
def lay(part, k, B, ex, ext=False): S.add(B, part, part, ex=np.array(ex, float), t=(k * .06, .5 + k * .05), ext=ext)
A = FF
b = Builder(); K.armor(b, A, -h, E_(0) - 0, 121); lay('armor', 0, b, D2 * 62, True)
b = Builder(); sheet(b, A, -h, E_(0) + 1.6, .55, .3, 'foil_gold'); sheet(b, A, -h, E_(0) + 1.9, .95, .12, 'glass_frost'); lay('dust', 1, b, D2 * 52)
b = Builder(); [poly_ring(b, A, x, 1.6, .34, 'copper') for x in np.arange(-h + 1, h - 1, 2.6)]; [poly_ring(b, A, x + 1.2, 1.55, .13, 'N_blue', 4) for x in np.arange(-h + 1, h - 2, 2.6)]; lay('shield', 2, b, D2 * 44)
b = Builder(); xs = np.linspace(-h + .6, h - .6, 6)
for x in xs: poly_ring(b, A, x, 2.8, .5, 'frame_white'); poly_ring(b, A, x, 4., .24, 'frame', 5)
for s, i in A:
    for v in (0, .5): b.pipe([surf(s, i, x, v, 2.8) for x in xs], .3, 6, 'frame_white'); [b.rod(surf(s, i, xs[k], v, 2.8), surf(s, i, xs[k + 1], v, 4.), .14, 5, 'frame', caps=False) for k in range(5)]
lay('frame', 3, b, D2 * 36)
b = Builder()
for s, i in A:
    for v in (.25, .75): b.pipe([surf(s, i, x, v, 3.4) for x in xs], .42, 10, 'N_chrome'); b.pipe([surf(s, i, x, v, 3.4) for x in np.linspace(h - 3, h + 1.2, 3)], .24, 8, 'N_flow')
lay('flow', 4, b, D2 * 30)
IN = [f for f in A if f[1] not in (1, 2)]
b = Builder(); sheet(b, IN, -h + 1, h - 3, 4.9, .3, 'hull_dark')
for s, i in IN:
    for v in (.1, .35, .6, .85):
        M = on(s, i, 0, v, 5.5); 
        with b.at(M): b.box((24, 1.1, .6), (0, 0, 0), 'steel', .1); [b.box((3.2, .9, .7), (x, 0, -.6), 'N_orange' if (x + s) % 3 == 0 else 'N_arm', .15) for x in (-8, -2, 5)]
lay('rail', 5, b, D2 * 24)
b = Builder()
for s, i in IN:
    for x in np.arange(-h + 2.4, h - 4, 3.):
        for v in (.12, .37, .62, .87):
            with b.at(on(s, i, x, v, 7.4) @ R('x', 180)): b.box((2.5, 2.4, rng.uniform(1.2, 2.2)), (0, 0, -.8), ('hull_grey', 'steel', 'N_dark', 'foil_gold', 'copper')[rng.integers(5)], .15, base=True)
lay('store', 6, b, D2 * 18)
b = Builder()
for s, i in IN:
    for x in np.arange(-h + 2, h - 5, 1.9):
        for v in (.1, .24, .38, .52, .66, .8, .93):
            with b.at(on(s, i, x, v, 9.8) @ R('x', 180)): b.box((1.5, 1.4, rng.uniform(1.2, 4.2)), (0, 0, -.4), ('facade_a', 'facade_b', 'facade_c', 'hull_white')[rng.integers(4)], .05, base=True)
lay('town', 7, b, D2 * 12)
b = Builder(); [b.torus(8.6, .16, x, (0, 360), 90, 6, 'N_flow') for x in (-9, 0, 9)]; b.lathe([(-h + 3, 8.2), (h - 6, 8.2)], seg=80, mat='field'); lay('air', 8, b, (0, 0, 0))
K.spine(-h, h)
b = Builder()                                    # 甲板那一側：軌道剖面
sheet(b, [(-1, 0)], -h, 4, .1, .6, 'N_deck'); [b.box((19, 5.2, .3), (-5.5, y, 16.2), 'N_track') for y in (-9.5, -21)]; [b.box((19, .4, .5), (-5.5, y + s * 2.1, 16.4), 'N_chrome') for y in (-9.5, -21) for s in (-1, 1)]; [b.box((19, .3, .3), (-5.5, y, 16.5), 'N_flow') for y in (-9.5, -21)]
for y in (-9.5, -21):
    with b.at(T(0, y, 11)): [b.tube(3.4, 2.6, x - .5, x + .5, seg=36, mat='copper' if k % 2 else 'N_chrome', bevel=.1) for k, x in enumerate(np.arange(-13, 6, 2.6))]
with b.at(T(-4, -21, 18.6)): b.lathe([(-5, .8), (-4, 1.3), (0, 1.5), (3.6, 1.2), (4.8, .4), (5, 0)], seg=24, mat='N_arm'); b.cyl(.6, -5.2, -4.9, 16, 'N_win'); b.box((4, 2.4, .6), (0, 0, -1.7), 'N_orange', .1)
S.add(b, 'track', 'track', ex=(0, -10, 40), t=(0, .4), ext=True)
S.light((0, -12, 4), '#fff0dc', 1.4, 26); S.light((6, 8, 0), '#dff0ff', 1., 22); S.light((-4, 4, -10), '#ffd9a0', .8, 20)
S.view('hero', (0, 0, -3), 125, -38, 22, 34); S.view('cut', (0, 0, -3), 120, -38, 22, 34, cut=True); S.view('ex', (0, 12, 0), 250, -40, 20, 34, explode=1)
