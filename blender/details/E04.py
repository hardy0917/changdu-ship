"""E04 筒內海岸小鎮 (1u = 1 m)：地面以下每一層都切開給人看"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K
rng = np.random.default_rng(4); W, D = 54., 30.
def vn(x, y, k=1.): return np.sin(x * .21 * k + 1.3) * np.cos(y * .17 * k) * .5 + np.sin(x * .47 * k + y * .33 * k) * .25
def gz(x, y):      # 地面高度：左邊高台、中間緩坡、右邊沙灘入海
    x = np.asarray(x, float); y = np.asarray(y, float); s = np.clip((14 - x) / 20, 0, 1); s = s * s * (3 - 2 * s); hill = np.clip((y - 2) / 22, 0, 1) ** 1.4 * np.clip((8 - x) / 30, 0, 1) * 13
    return -4.5 + np.clip((30 - x) / 16, 0, 1) * 3.4 + s * 5.2 + hill + vn(x, y) * .35 * np.clip((14 - x) / 10, 0, 1)
def grid(b, x0, x1, y0, y1, nx, ny, fn, mat, zb=None, bm=None):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1), indexing='ij'); Z = fn(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); o = (i * (ny + 1) + j).ravel(); b.mesh(V, np.stack([o, o + ny + 1, o + ny + 2, o + 1], 1), mat, True)
    if zb is None: return
    for ax, k in ((0, 0), (0, -1), (1, 0), (1, -1)):      # 四周封邊
        P = np.stack([X, Y, Z], -1); e = P[k] if ax == 0 else P[:, k]; Q = e.copy(); Q[:, 2] = zb(e[:, 0], e[:, 1]) if callable(zb) else zb; n = len(e); q = np.arange(n - 1); f_ = np.stack([q, q + 1, q + 1 + n, q + n], 1); b.mesh(np.concatenate([e, Q]), f_, bm or mat)
b = Builder(); grid(b, -W, 14, -D, D, 80, 60, gz, 'grass', lambda x, y: gz(x, y) - .8, 'soil'); S.add(b, 'turf', 'ground', ex=(0, 0, 10), t=(.2, .7))
b = Builder(); grid(b, 14, W, -D, D, 40, 40, gz, 'sand', lambda x, y: gz(x, y) - .8, 'sand'); S.add(b, 'beach', 'beach', ex=(0, 0, 10), t=(.2, .7))
b = Builder(); grid(b, -W, W, -D, D, 80, 40, lambda x, y: gz(x, y) - .9, 'soil', -9.5, 'soil'); 
for _ in range(150): x = rng.uniform(-W, W); b.sphere(rng.uniform(.3, .9), (x, -D + .1, rng.uniform(-8.8, float(gz(x, -D)) - 2)), 8, 'rock')
S.add(b, 'soil', 'soil', ex=(0, 0, 0), t=(0, 1))
mt = K.mt; mt('E04_sea', '#1f7f97', 'water', 9, .25, 0, opacity=.72); mt('E04_wall', '#e9e2d2', 'concrete', 5); mt('E04_wall2', '#d8a583', 'concrete', 5); mt('E04_wall3', '#9fb7bd', 'concrete', 5); mt('E04_roof', '#a4553a', 'concrete', 2)
b = Builder(); X = np.linspace(24, W, 50); grid(b, 21, W, -D, D, 60, 50, lambda x, y: -.72 + .1 * np.sin(x * .9 + y * .15) + .06 * np.sin(y * .8 + x * .3), 'E04_sea', lambda x, y: np.minimum(-.75, gz(x, y)), 'E04_sea'); b.pipe([(21.8 + 1.0 * math.sin(y * .22) + .4 * math.sin(y * .7), y, -.62) for y in np.linspace(-D, D, 60)], .16, 6, 'paint_white'); S.add(b, 'sea', 'sea', ex=(16, 0, 16), t=(.1, .6))
# 地下：排水、管廊與捷運、緩衝泡棉、奈米碳管筒殼
b = Builder(); b.box((2 * W, 2 * D, 1.2), (0, 0, -10.2), 'concrete'); 
for y in np.arange(-26, 27, 6.5): b.rod((-W - .3, y, -10.2), (W + .3, y, -10.2), .42, 12, 'accent_blue')
for x in np.arange(-48, 50, 12): b.rod((x, -D - .25, -10.2), (x, D, -10.2), .3, 10, 'steel')
S.add(b, 'drain', 'drain', ex=(0, 0, -8), t=(.2, .7))
b = Builder(); b.box((2 * W, 2 * D, .6), (0, 0, -11.3), 'concrete_dark'); b.box((2 * W, 2 * D, .8), (0, 0, -20.4), 'concrete_dark'); b.box((2 * W, .7, 8.4), (0, D - .4, -15.8), 'concrete_dark')
for x in np.arange(-W + 1, W, 13): b.box((1.1, 1.1, 8.4), (x, -8, -15.8), 'concrete', .1); b.box((1.1, 1.1, 8.4), (x, 10, -15.8), 'concrete', .1); b.box((.5, 3, .15), (x + 6, -18, -11.7), 'light_white')
for y, m, r in ((2, 'accent_blue', .9), (5, 'copper', .6), (7.4, 'steel', .7), (14, 'foil_silver', 1.2), (18, 'accent', .5), (21, 'frame_white', .8)): b.rod((-W, y, -14 - r), (W, y, -14 - r), r, 14, m)
for y in (-24, -13): b.box((2 * W, 3.4, .5), (0, y, -19.8), 'concrete', .05); [b.box((2 * W, .2, .25), (0, y + s, -19.4), 'steel') for s in (-1.2, 1.2)]
S.add(b, 'utility', 'utility', ex=(0, 0, -18), t=(.2, .75))
b = Builder()
for y, x0, m in ((-24, -44, 'hull_white'), (-13, -4, 'hull_white')):
    for k in range(3):
        x = x0 + k * 17.4; b.box((16.8, 3.1, 3.3), (x, y, -17.4), m, .5); b.box((16.0, 3.16, .95), (x, y, -16.9), 'glass_dark', .05); b.box((16.7, 3.14, .25), (x, y, -18.2), 'accent_blue'); [b.box((1.3, 3.2, 2.2), (x + q, y, -17.6), 'hull_grey', .04) for q in (-5, 0, 5)]; [b.box((1.4, 3.18, .5), (x + q, y, -16.8), 'light_warm') for q in (-7, -2.5, 2.5, 7)]
S.add(b, 'metro', 'metro', ex=(0, -16, -18), t=(.2, .75))
b = Builder(); b.box((2 * W, 2 * D, 3.0), (0, 0, -22.4), 'hex_dark'); b.box((2 * W, 2 * D, .3), (0, 0, -20.95), 'foil_silver'); S.add(b, 'pad', 'pad', ex=(0, 0, -28), t=(.2, .8))
b = Builder(); [b.box((2 * W, 2 * D, .72), (0, 0, -24.4 - k * .8), 'carbon' if k % 2 else 'K_sic') for k in range(5)]; [b.box((1.0, 2 * D + .8, 4.4), (x, 0, -26.2), 'K_bronze', .12) for x in np.arange(-48, 50, 16)]; S.add(b, 'shell', 'shell', ex=(0, 0, -38), t=(.2, .85))
# 房子
hs = Builder(); occ = []
def house(x, y, w, d, fl, m, rot=0, flat=False):
    z = float(gz(x, y)) - .5
    with hs.at(T(x, y, z), R('z', rot)):
        H = fl * 3.1 + .5; hs.box((w, d, H), (0, 0, 0), m, .08, base=True)
        for f_ in range(fl):
            for s in (-1, 1):
                for q in np.arange(-w / 2 + 1.3, w / 2 - .6, 2.3): hs.box((1.2, .12, 1.4), (q, s * d / 2, 1.9 + f_ * 3.1), 'glass_dark'); hs.box((1.36, .16, .12), (q, s * (d / 2 + .04), 1.14 + f_ * 3.1), 'paint_white'); rng.random() < .45 and hs.box((1.1, .06, 1.3), (q, s * (d / 2 + .05), 1.9 + f_ * 3.1), 'light_warm')
                for q in np.arange(-d / 2 + 1.4, d / 2 - .6, 2.6): hs.box((.12, 1.2, 1.4), (s * w / 2, q, 1.9 + f_ * 3.1), 'glass_dark')
        if flat: hs.box((w + .3, d + .3, .3), (0, 0, H), 'paint_white', .04, base=True); hs.box((w * .4, d * .5, 1.0), (w * .15, 0, H + .3), 'crop_green', .15, base=True); hs.railing([(-w / 2, -d / 2, H + .3), (w / 2, -d / 2, H + .3), (w / 2, d / 2, H + .3)], 1., 1.4, 'steel')
        else: hs.mesh([(-w / 2 - .4, -d / 2 - .5, H), (w / 2 + .4, -d / 2 - .5, H), (w / 2 + .4, d / 2 + .5, H), (-w / 2 - .4, d / 2 + .5, H), (-w / 2 - .4, 0, H + d * .33), (w / 2 + .4, 0, H + d * .33)], [np.array([[0, 1, 5, 4], [2, 3, 4, 5], [3, 2, 1, 0]]), np.array([[0, 4, 3], [1, 2, 5]])], 'E04_roof')
        hs.box((1.1, .2, 2.2), (w * .3, -d / 2 - .02, .5), 'wood_dark', base=True); hs.box((2.4, 1.2, .12), (w * .3, -d / 2 - .6, 2.9), 'fabric_warm')
    occ.append((x, y, max(w, d) * .62))
for x, y, w, d, fl, m, r, fl_ in ((-46, 20, 11, 8, 3, 'E04_wall', 4, 0), (-33, 22, 9, 8, 2, 'E04_wall2', -6, 0), (-21, 21, 12, 8, 3, 'E04_wall3', 3, 1), (-7, 23, 9, 7, 2, 'E04_wall', 8, 0), (-47, 6, 8, 8, 2, 'E04_wall2', 0, 0), (-35, 8, 10, 8, 3, 'E04_wall', -4, 1), (-22, 7, 8, 7, 2, 'E04_wall', 5, 0), (-10, 9, 9, 7, 2, 'E04_wall2', -8, 0), (4, 20, 8, 7, 1, 'E04_wall3', 0, 1)): house(x, y, w, d, fl, m, r, fl_)
S.add(hs, 'houses', 'houses', ex=(0, 0, 24), t=(0, .5))
# 地面車站：通到地下捷運
b = Builder(); zs = float(gz(-36, -16)); 
with b.at(T(-36, -17, zs - .2)):
    b.box((24, 12, .5), (0, 0, 0), 'floor', .05, base=True); b.lathe([(-11.5, 6.4), (11.5, 6.4)], (-62, 62), 40, 'glass') if 0 else None
    for x in (-10, -3.4, 3.4, 10): b.rod((x, -5, .5), (x, -4.6, 5.4), .16, 10, 'frame_white'); b.rod((x, 5, .5), (x, 4.6, 5.4), .16, 10, 'frame_white'); b.pipe([(x, y, 5.4 + 1.5 * math.cos(y / 6.4 * 1.57)) for y in np.linspace(-6.2, 6.2, 12)], .14, 6, 'frame_white')
    X, Y = np.meshgrid(np.linspace(-11.6, 11.6, 13), np.linspace(-6.4, 6.4, 13), indexing='ij'); Z = 5.6 + 1.5 * np.cos(Y / 6.4 * 1.57); i, j = np.meshgrid(np.arange(12), np.arange(12), indexing='ij'); o = (i * 13 + j).ravel(); b.mesh(np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([o, o + 13, o + 14, o + 1], 1), 'hull_white', True)
    b.box((6, 3, .05), (4, 0, .5), 'paint_dark', base=True); [b.box((.35, 2.8, .16), (1.4 + k * .5, 0, .45 - k * .02), 'steel') for k in range(10)]; b.box((.2, 3.4, 1.1), (.9, 0, .5), 'glass_frost', base=True); [b.box((6, .1, 1.1), (4, s * 1.6, .5), 'glass_frost', base=True) for s in (-1, 1)]
    for x in (-8, -5.2): b.box((2.2, .6, .45), (x, 2, .5), 'wood', .04, base=True)
    b.box((3, .16, 1.1), (-3.5, -5.2, 3.6), 'screen'); b.box((.6, .5, 1.8), (-1.6, -3, .5), 'accent_blue', .06, base=True)
occ.append((-36, -17, 14)); S.add(b, 'station', 'station', ex=(0, -6, 24), t=(0, .5))
# 樹
tr = [Builder() for _ in range(2)]
for k, B in enumerate(tr):
    B.rod((0, 0, -.3), (.1, .1, 2.6), .16, 7, 'wood_dark', r2=.1)
    for _ in range(9): p = rng.normal(0, 1, 3) * (.8, .8, .55) + (0, 0, 3.6 + k * .5); B.sphere(rng.uniform(.7, 1.2), p, 10, 'leaf' if k else 'leaf_dark')
P_ = [[], []]; n = 0
while n < 74:
    x, y = rng.uniform(-W + 1.5, 10), rng.uniform(-D + 1.5, D - 1.5)
    if any(math.hypot(x - a, y - c) < r + 1.2 for a, c, r in occ) or abs(y + 6 + 2 * math.sin(x * .1)) < 3: continue
    P_[n % 2].append((x, y, float(gz(x, y)))); occ.append((x, y, 1.2)); n += 1
for k in (0, 1): S.inst(tr[k], xf(np.array(P_[k]), rng.uniform(0, 360, len(P_[k])), rng.uniform(.75, 1.45, len(P_[k]))), f'tree{k}', 'trees', ex=(0, 0, 24), t=(0, .5))
# 步道、棧橋、渡輪
b = Builder(); pts = [(x, -6 + 2 * math.sin(x * .1)) for x in np.linspace(-W, 13, 40)]
for (x0, y0), (x1, y1) in zip(pts, pts[1:]): b.mesh([(x0, y0 - 1.6, gz(x0, y0 - 1.6) + .07), (x1, y1 - 1.6, gz(x1, y1 - 1.6) + .07), (x1, y1 + 1.6, gz(x1, y1 + 1.6) + .09), (x0, y0 + 1.6, gz(x0, y0 + 1.6) + .09)], np.array([[0, 1, 2, 3]]), 'floor')
b.box((30, 3.4, .35), (28, -5, .75), 'wood', .03); [b.rod((x, -5 + s, -4.6), (x, -5 + s, 1.0), .18, 8, 'wood_dark') for x in np.arange(15, 43, 4) for s in (-1.4, 1.4)]; b.railing([(14, -3.4, .92), (43, -3.4, .92)], 1.05, 2, 'steel'); [b.rod((x, -6.5, .9), (x, -6.5, 4.4), .06, 6, 'frame_dark') or b.sphere(.22, (x, -6.5, 4.5), 10, 'light_warm') for x in np.arange(16, 43, 6.5)]
S.add(b, 'pier', 'pier', ex=(6, -6, 24), t=(0, .5))
b = Builder()
with b.at(T(36, -14.5, -.8), R('z', 6)):
    b.prism([(-9, -2.6), (5, -2.6), (10, 0), (5, 2.6), (-9, 2.6)], 2.2, 'paint_white', .15); b.prism([(-9.05, -2.65), (5, -2.65), (10.1, 0), (5, 2.65), (-9.05, 2.65)], .5, 'paint_blue', 0, .3); b.box((11, 4.2, 2.3), (-2, 0, 2.2), 'paint_white', .15, base=True); b.box((11.1, 4.3, .9), (-2, 0, 3.0), 'glass_dark', base=True); b.box((4, 3.6, 2), (0, 0, 4.5), 'paint_white', .15, base=True); b.box((4.1, 3.7, .8), (0, 0, 5.1), 'glass_dark', base=True); b.box((12, 4.8, .15), (-2, 0, 4.5), 'accent', base=True); b.rod((1, 0, 6.5), (1, 0, 9), .07, 6, 'steel')
S.add(b, 'ferry', 'ferry', ex=(14, -10, 20), t=(.05, .55))
b = Builder(); tops = ('fabric_blue', 'fabric_warm', 'fabric_white', 'fabric_green', 'paint_red', 'paint_yellow')
for i in range(58):
    k = i % 3
    if k == 0: x = rng.uniform(-50, 12); y = -6 + 2 * math.sin(x * .1) + rng.uniform(-1.3, 1.3); z = float(gz(x, y)) + .1
    elif k == 1: x = rng.uniform(15, 42); y = -5 + rng.uniform(-1.2, 1.2); z = .93
    else: x = rng.uniform(12, 20); y = rng.uniform(-26, 26); z = float(gz(x, y)); 
    S.person(b, (x, y, z), rng.uniform(0, 360), 'stand', tops[i % 6], ('fabric_grey', 'paint_dark')[i % 2], rng.uniform(1.5, 1.85))
for i in range(7): S.person(b, (-46 + i * 3.1, -17 + rng.uniform(-3, 3), zs + .3), rng.uniform(0, 360), 'stand', tops[i % 6], 'fabric_grey')
S.add(b, 'people', 'people', ex=(0, 0, 24), t=(0, .5))
S.light((-20, -40, 24), '#fff0d8', 1., 55); S.light((0, -26, -13), '#dfe9ff', .8, 26); S.light((-36, -20, -13), '#dfe9ff', .7, 22)
S.view('hero', (0, -2, -7), 150, -66, 19, 34); S.view('ex', (0, -4, 0), 255, -62, 14, 34, explode=1); S.view('close', (-22, -8, 5), 58, -72, 14, 40); S.view('pier', (28, -8, 2), 42, -60, 14, 40); S.view('under', (-20, -20, -16), 44, -74, 6, 40)
