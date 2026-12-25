"""E05 海上研究城 (1u = 1 m)：漂在大洋筒水面上的浮城，水下切開看"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K
rng = np.random.default_rng(5); mt = K.mt; mt('E05_sea', '#1d7fa3', 'water', 14, .2, 0, opacity=.42); mt('E05_top', '#2389a6', 'water', 12, .22, 0, opacity=.6); mt('E05_whale', '#3f5566', 'concrete', 6, .55); mt('E05_belly', '#c9d2d6', 'concrete', 6, .6); mt('E05_kelp', '#6f7d2a', 'forest', 2, .8)
W, D, H = 80., 48., 62.
wv = lambda x, y: .28 * np.sin(x * .24 + y * .1) + .18 * np.sin(y * .37 - x * .12) + .08 * np.sin(x * .9 + y * .7)
def grid(b, nx, ny, mat):
    X, Y = np.meshgrid(np.linspace(-W, W, nx + 1), np.linspace(-D, D, ny + 1), indexing='ij'); i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); o = (i * (ny + 1) + j).ravel(); b.mesh(np.stack([X, Y, wv(X, Y)], -1).reshape(-1, 3), np.stack([o, o + ny + 1, o + ny + 2, o + 1], 1), mat, True); P_ = np.stack([X, Y, wv(X, Y)], -1)
    return P_
b = Builder(); G = grid(b, 120, 80, 'E05_top'); S.add(b, 'surface', 'surface', ex=(0, 0, 26), t=(.1, .6))
b = Builder()
for e in (G[0], G[-1], G[:, 0], G[:, -1]): q = e.copy(); q[:, 2] = -H; n = len(e); k = np.arange(n - 1); b.mesh(np.concatenate([e, q]), np.stack([k, k + 1, k + 1 + n, k + n], 1), 'E05_sea')
S.add(b, 'water', 'water', ex=(0, 0, 0))
b = Builder(); b.box((2 * W, 2 * D, 3), (0, 0, -H - 1.5), 'hull_dark', .2); b.box((2 * W, .4, .5), (0, -D, -H - 1.5), 'K_line'); S.add(b, 'base', 'base', ex=(0, 0, -20), t=(.3, 1))
# ---- 六角浮台七塊
hexp = lambda r: [(r * math.cos(rad(60 * i)), r * math.sin(rad(60 * i))) for i in range(6)]
C_ = [(0, 0)] + [(26.2 * math.cos(rad(60 * i + 30)), 26.2 * math.sin(rad(60 * i + 30))) for i in range(6)]
b = Builder(); f = Builder()
for x, y in C_:
    with b.at(T(x, y, 0)): b.prism(hexp(14.6), 1.6, 'concrete', .2, 1.2); b.prism(hexp(14.8), .5, 'accent', .05, 1.5); b.prism(hexp(13.2), .1, 'floor', 0, 2.82)
    with f.at(T(x, y, 0)):
        for i in range(6): p = (9.6 * math.cos(rad(60 * i)), 9.6 * math.sin(rad(60 * i))); f.rod((*p, -15), (*p, 1.3), 1.5, 20, 'hull_white'); f.sphere(1.5, (*p, -15), 16, 'hull_white'); f.rod((*p, -9), (*p, -8), 1.58, 20, 'accent')
        for i in range(6): p, q = [(9.6 * math.cos(rad(60 * k)), 9.6 * math.sin(rad(60 * k))) for k in (i, i + 1)]; f.rod((*p, -13), (*q, -13), .28, 8, 'steel'); f.rod((*p, -13), (*q, -3), .2, 8, 'steel')
S.add(b, 'platform', 'platform', ex=(0, 0, 36), t=(0, .5)); S.add(f, 'float', 'float', ex=(0, 0, 14), t=(.1, .7))
# ---- 上面的房子與溫室
b = Builder(); g = Builder(); z0 = 2.85
for i, (x, y) in enumerate(C_[1:]):
    a = 60 * i + 30
    with b.at(T(x, y, z0), R('z', a)):
        if i % 2 == 0:
            for k, (u, v, w, d, h) in enumerate(((-4, 4, 9, 7, 9.6), (4.5, 3, 6, 8, 6.4), (0, -6, 12, 5, 3.4))): b.box((w, d, h), (u, v, 0), ('concrete', 'fabric_warm', 'paint_white')[(i + k) % 3] if k != 1 else 'paint_white', .15, base=True); [b.box((w + .1, d - .6, 1.5), (u, v, 1.0 + z), 'glass_dark', base=True) for z in np.arange(0, h - 2, 3.2)]; b.box((w + .6, d + .6, .3), (u, v, h), 'wood', .05, base=True); b.box((w * .6, d * .6, .5), (u, v, h + .3), 'crop_green', .1, base=True)
        else:
            with g.at(T(x, y, z0)): g.sphere(9.4, (0, 0, 0), 40, 'glass', t=.0) if 0 else g.lathe([(0, 9.6), (3.4, 9.0), (6.4, 7.0), (8.4, 4.0), (9.2, 0)], seg=40, mat='glass') if 0 else None
            with g.at(T(x, y, z0), R('y', -90)):
                pr = [(0, 10), (3.6, 9.3), (6.8, 7.2), (8.9, 4.0), (9.7, .3)]; g.lathe(pr, seg=48, mat='glass'); [g.pipe([(q[0], q[1] * math.cos(t), q[1] * math.sin(t)) for q in pr], .13, 6, 'frame_white') for t in np.arange(0, TAU, TAU / 12)]; [g.torus(r + .02, .12, h, seg=48, tube=6, mat='frame_white') for h, r in pr[:4]]
            with g.at(T(x, y, z0)):
                for u in np.arange(-6, 6.1, 2.4): g.box((1.5, 2 * math.sqrt(max(1, 81 - u * u)) - 3, .7), (u, 0, 0), 'soil', .05, base=True); g.box((1.3, 2 * math.sqrt(max(1, 81 - u * u)) - 3.4, 1.1), (u, 0, .7), 'crop_green' if int(u * 5) % 2 else 'leaf', .3, base=True)
S.add(b, 'houses', 'houses', ex=(0, 0, 52), t=(0, .5)); S.add(g, 'greenhouse', 'greenhouse', ex=(0, 0, 52), t=(0, .5))
b = Builder()                       # 中央研究塔，向下穿到水裡
with b.at(R('y', -90)): b.lathe([(-32, 0), (-31.6, 4.5), (-28, 6.2), (-20, 6.2), (-17, 3.0), (2, 3.0)], seg=48, mat='hull_white'); [b.tube(6.35, 6.1, x, x + 1.5, seg=48, mat='shipwin') for x in (-27, -23.4)]; b.tube(6.6, 6.0, -25, -24.2, seg=48, mat='accent'); b.cyl(4.2, 2.8, 16, 40, 'paint_white', .2); [b.tube(4.32, 4.1, x, x + 1.5, seg=48, mat='glass_dark') for x in (4, 7.4, 10.8, 13.6)]; b.cyl(6.4, 16, 17, 44, 'hull_white', .2); b.lathe([(17, 5.6), (19.6, 5.2), (21.2, 3.2), (21.8, 0)], seg=44, mat='glass'); b.tube(6.6, 6.2, 16.3, 16.7, seg=44, mat='light_warm')
b.rod((0, 0, 21.6), (0, 0, 30), .16, 8, 'steel'); b.box((1.6, .1, 1.0), (0, 0, 28), 'radiator_cold'); S.add(b, 'lab', 'lab', ex=(0, 0, 30), t=(0, .6))
# ---- 養殖網箱與海帶、魚群
b = Builder()
for x, y in ((-56, -22), (-56, 8), (54, 26)):
    with b.at(T(x, y, 0), R('y', -90)): b.torus(9.5, .5, .2, seg=48, tube=10, mat='accent'); b.torus(9.5, .14, -14, seg=48, tube=6, mat='steel'); [b.torus(9.5, .035, z, seg=36, tube=4, mat='frame_dark') for z in np.arange(-13, 0, 1.3)]
    for t in np.arange(0, TAU, TAU / 30): p = (x + 9.5 * math.cos(t), y + 9.5 * math.sin(t)); b.rod((*p, 0), (*p, -14), .035, 4, 'frame_dark', caps=False)
S.add(b, 'cage', 'cage', ex=(0, 0, 8), t=(.1, .7))
p = Builder(); p.pipe([(math.sin(z * .35) * .55, math.cos(z * .3) * .4, z) for z in np.arange(0, 31, 1.5)], .1, 5, 'E05_kelp')
for k, z in enumerate(np.arange(1.5, 30, .8)):
    a = k * 2.1; x, y = math.sin(z * .35) * .55, math.cos(z * .3) * .4; c_, s_ = math.cos(a), math.sin(a); p.mesh([(x, y, z), (x + c_ * .8 - s_ * .2, y + s_ * .8 + c_ * .2, z + .35), (x + c_ * 1.9, y + s_ * 1.9, z + .1), (x + c_ * .8 + s_ * .2, y + s_ * .8 - c_ * .2, z + .2)], np.array([[0, 1, 2, 3]]), 'E05_kelp')
q = [(x, y, -34 - rng.uniform(0, 3)) for x in np.arange(24, 78, 4.5) for y in np.arange(-44, -16, 4.5)]; S.inst(p, xf(np.array(q), rng.uniform(0, 360, len(q)), rng.uniform(.8, 1.1, len(q))), 'kelp', 'kelp', ex=(0, 0, 4), t=(.1, .7)); b = Builder(); [b.rod((24 - 2, y, -34.5), (78, y, -34.5), .16, 6, 'steel') for y in np.arange(-44, -16, 4.5)]; S.add(b, 'kelpline', 'kelp', ex=(0, 0, 4), t=(.1, .7))
p = Builder(); p.sphere(.5, (0, 0, 0), 10, 'steel', squash=.55); p.mesh([(-.45, 0, 0), (-1.0, 0, .35), (-1.0, 0, -.35)], np.array([[0, 1, 2]]), 'steel'); q = []
for cx, cy, cz, n, s in ((-56, -22, -7, 90, (5, 5, 4)), (-56, 8, -7, 90, (5, 5, 4)), (54, 26, -7, 80, (5, 5, 4)), (-14, -34, -34, 260, (9, 5, 4))): q += list(np.clip(rng.normal(size=(n, 3)), -1.5, 1.5) * s * (.75, .75, .75) + (cx, cy, cz))
S.inst(p, xf(np.array(q), rng.uniform(-30, 30, len(q)), rng.uniform(.8, 1.7, len(q))), 'fish', 'fish', ex=(0, 0, 0))
def whale(b, L):
    X = np.linspace(-1, 1, 30); r = .155 * np.sqrt(np.clip(1 - np.abs((X - .25) / np.where(X > .25, .78, 1.27)) ** 2.3, 0, 1)) + .008; b.lathe(np.c_[X * L / 2, r * L], (-100, 100), 40, 'E05_whale'); b.lathe(np.c_[X * L / 2, r * L * .97], (100, 260), 30, 'E05_belly')
    for s in (-1, 1): b.mesh([(.16 * L, s * .13 * L, -.05 * L), (.02 * L, s * .34 * L, -.13 * L), (-.05 * L, s * .33 * L, -.135 * L), (.06 * L, s * .13 * L, -.06 * L)], np.array([[0, 1, 2, 3]]), 'E05_whale'); b.mesh([(-.46 * L, 0, 0), (-.56 * L, s * .15 * L, .02 * L), (-.6 * L, s * .13 * L, .02 * L), (-.53 * L, 0, 0)], np.array([[0, 1, 2, 3]]), 'E05_whale')
    b.mesh([(-.2 * L, 0, .1 * L), (-.29 * L, 0, .155 * L), (-.3 * L, 0, .085 * L)], np.array([[0, 1, 2]]), 'E05_whale')
b = Builder(); 
for x, y, z, L, a, t in ((-38, -26, -46, 26, 14, 6), (-8, -10, -52, 13, 22, 4)):
    with b.at(T(x, y, z), R('z', a), R('y', -t)): whale(b, L)
S.add(b, 'whale', 'whale', ex=(0, -16, 0), t=(0, .5))
b = Builder()
with b.at(T(24, -36, -20), R('z', 190)): b.lathe([(-6.5, .3), (-5.5, 1.1), (-3, 1.7), (3, 1.7), (5, 1.3), (5.2, 0)], seg=32, mat='accent'); b.sphere(1.55, (5, 0, 0), 28, 'glass'); b.box((3, 1.2, 1.4), (-.5, 0, 1.4), 'hull_white', .2, base=True); [b.rod((-3, s * 2.1, -.6), (2, s * 2.1, -.6), .4, 12, 'hull_dark') for s in (-1, 1)]; b.box((.15, .5, .5), (6.3, 0, -1.2), 'light_white'); b.box((.2, 3, .3), (-6, 0, 0), 'hull_white')
S.add(b, 'sub', 'sub', ex=(0, -20, 0), t=(0, .5))
b = Builder()                       # 錨纜、碼頭與船
for i in range(6): t = rad(60 * i); b.rod((30 * math.cos(t), 30 * math.sin(t) * .95, -2), (60 * math.cos(t), 44 * math.sin(t), -H), .14, 6, 'carbon'); b.box((3, 3, 1.4), (60 * math.cos(t), 44 * math.sin(t), -H), 'concrete', .2, base=True)
S.add(b, 'mooring', 'mooring', ex=(0, 0, 0))
b = Builder()
for x, y, a in ((46, -14, 80), (-20, -42, 10)):
    with b.at(T(x, y, .1), R('z', a)): [b.prism([(-6, s * 2.4 - .8), (4, s * 2.4 - .8), (6.6, s * 2.4), (4, s * 2.4 + .8), (-6, s * 2.4 + .8)], 1.4, 'paint_white', .08, -.4) for s in (-1, 1)]; b.box((8, 5.4, .3), (-1, 0, 1.0), 'wood', .04, base=True); b.box((4, 3.6, 2), (-1, 0, 1.3), 'paint_white', .2, base=True); b.box((4.1, 3.7, .8), (-1, 0, 2.0), 'glass_dark', base=True)
b.box((26, 2.4, .4), (52 - 7, 0, .9), 'wood', .04) if 0 else b.box((20, 2.4, .4), (44, 2, 1.6), 'wood', .04); S.add(b, 'boats', 'boats', ex=(0, 0, 44), t=(0, .5))
b = Builder(); tops = ('fabric_blue', 'fabric_warm', 'paint_red', 'fabric_white', 'paint_yellow')
for i in range(50): x, y = C_[i % 7]; r = rng.uniform(4.6, 12); t = rng.uniform(0, TAU); S.person(b, (x + r * math.cos(t), y + r * math.sin(t), z0), rng.uniform(0, 360), 'stand', tops[i % 5], 'fabric_grey', rng.uniform(1.5, 1.85))
S.add(b, 'people', 'people', ex=(0, 0, 60), t=(0, .5))
S.light((-10, -40, -30), '#8fd4ff', 1.1, 60); S.light((40, -40, -20), '#a9e4ff', .8, 50); S.light((0, -30, 40), '#fff1da', .8, 60)
S.view('hero', (0, -4, -18), 212, -66, 15, 34); S.view('ex', (0, 0, 0), 290, -64, 12, 34, explode=1); S.view('close', (0, -6, 6), 74, -60, 18, 40); S.view('under', (-10, -26, -34), 84, -78, 4, 40)
