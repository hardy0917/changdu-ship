"""建造用設備 (1u = 100 m)：船塢骨架用全船座標；其餘以原點為中心，由網頁的 build.js 擺位置、移動。"""
import numpy as np, math
import shiplib as S
from shiplib import *
rng = np.random.default_rng(22)
S.MATS['X02_ore'] = dict(S.MATS['soil'], color='#fff4e8', boost=2.6, rough=1., tile=5)
RR = 58.                                   # 船塢半徑
RIBS = [x for x in range(-245, 251, 35) if not -197 < x < -143]      # 散熱翼的位置要留空
P = lambda a, r, x=0: tuple(polar(a, r, x)[:3, 3])


def arc_truss(b, r, x, a0, a1, w, n, mat='frame_white', rr=.3):
    """沿圓弧的方形桁架"""
    aa = np.linspace(a0, a1, n + 1); c = [(r + s * w / 2, x + t * w / 2) for s, t in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    for R_, X_ in c: b.pipe([P(a, R_, X_) for a in aa], rr, 6, mat)
    for i, a in enumerate(aa):
        for k in range(4):
            p, q = c[k], c[(k + 1) % 4]; b.rod(P(a, *p), P(a, *q), rr * .6, 5, mat, caps=False)
            if i < n: p, q = (p, q) if (i + k) % 2 else (q, p); b.rod(P(a, *p), P(aa[i + 1], *q), rr * .5, 5, mat, caps=False)


# ---- 三根縱向主樑：上、後、下。朝鏡頭那一側開口，船從這裡看得到
b = Builder()
for a in (0, 90, 180):
    with b.at(polar(a, RR)):
        b.truss((-250, 0, 0), (250, 0, 0), 3.4, 100, .34, 'frame_white', seg=6); b.box((500, .7, .5), (0, 0, -1.9), 'frame_dark')          # 內側是龍門吊的軌道
        for x in range(-240, 241, 40): b.box((5, 2.6, 1.6), (x + 12, 0, 1.9), 'hull_grey', .2, base=True); b.box((3, .1, .5), (x + 12, -1.32, 2.5), 'shipwin'); b.box((1.2, 1.2, .9), (x + 15, 0, 3.5), 'accent', .1, base=True)
S.add(b, 'rails', 'yard', ext=True)
# ---- C 形環肋
b = Builder()
for x in RIBS:
    arc_truss(b, RR, x, -8, 188, 2.6, 30)
    for a in (0, 90, 180):
        with b.at(polar(a, RR, x)): b.box((4.4, 5.2, 4.4), (0, 0, 0), 'hull_white', .5); b.box((4.6, 1.2, 4.6), (0, 0, 0), 'accent', .3)
    for a in (-8, 188):
        with b.at(polar(a, RR, x)): b.box((3.4, 1.6, 3.4), (0, 0, 0), 'hull_dark', .3); b.box((1.6, .5, 1.6), (0, -1 if a < 0 else 1, 0), 'light_white')
S.add(b, 'ribs', 'yard', ext=True)
# ---- 沿環肋的工作燈
S.inst((lambda q: (q.box((.9, .5, .5), (0, 0, 0), 'light_warm'), q)[1])(Builder()), np.concatenate([polar(np.arange(10, 180, 17.), RR - 1.7, float(x)) for x in RIBS]), 'lamps', 'yard', ext=True)
# ---- 從環肋伸進來撐住船身的支撐臂 (啟航時縮回)
b = Builder()
for i, x in enumerate(RIBS):
    for a in (62, 118):
        with b.at(polar(a, 0, x)):
            r0 = 46 if x > 215 else 38; b.truss((0, 0, r0), (0, 0, RR - 1), 1.8, 8 if r0 > 40 else 12, .2, 'frame'); b.box((4, 3.2, .8), (0, 0, r0 - .4), 'accent', .2); b.box((3.2, 2.4, .5), (0, 0, r0 - 1), 'rubber', .1)
S.add(b, 'arms', 'yard_arm', ext=True)
# ---- 工人住的旋轉環
b = Builder()
b.torus(6.5, 1.0, 0, seg=72, tube=14, mat='hull_white'); b.tube(6.58, 6.3, -1.04, 1.04, seg=72, mat='shipwin'); b.cyl(1.5, -2.6, 2.6, 28, 'hull_grey', .3); b.cyl(.9, -4.2, 4.2, 20, 'hull_dark', .2)
for i in range(6):
    with b.at(R('x', i * 60)): b.rod((0, 0, 1.2), (0, 0, 5.7), .36, 10, 'frame_white'); b.box((.9, .9, .9), (0, 0, 5.4), 'accent', .1)
S.add(b, 'wheel', 'wheel', ext=True)


# ---- 小行星：球面位移＋隕石坑
def rock(r, sd, n=150, squash=(1.18, .92, .98), craters=26):
    g = np.random.default_rng(sd); th = np.linspace(0, math.pi, n // 2 + 1); ph = np.linspace(0, TAU, n + 1); A, Bb = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(A) * np.cos(Bb), np.sin(A) * np.sin(Bb), np.cos(A)], -1); H = np.ones(A.shape)
    for f, amp, k in ((1.3, .11, 6), (2.6, .06, 9), (5.5, .028, 14), (12, .012, 18), (26, .006, 22)):
        for _ in range(k): w = g.normal(size=3); w = w / np.linalg.norm(w) * f; H += amp / math.sqrt(k) * np.sin(D @ w * 2.2 + g.uniform(0, TAU))
    for _ in range(craters):
        c = g.normal(size=3); c /= np.linalg.norm(c); s = g.uniform(.08, .34) ** 1.3; d = np.arccos(np.clip(D @ c, -1, 1)) / s; H += s * .34 * np.where(d < 1, (d ** 2 - 1) * .62 + .12, .12 * np.exp(-(d - 1) * 4))
    V = D * H[..., None] * r * np.array(squash); m = n + 1; i, j = np.meshgrid(np.arange(n // 2), np.arange(n), indexing='ij'); o = (i * m + j).ravel(); return V.reshape(-1, 3), np.stack([o, o + m, o + m + 1, o + 1], 1), H


def on(V, d):
    """朝方向 d 的表面點"""
    d = np.array(d, float); d /= np.linalg.norm(d); k = np.argmax((V / np.linalg.norm(V, axis=1, keepdims=True)) @ d); return V[k], d


for name, r, sd, mats, dirs in (('asteroid', 8.0, 5, ('X02_ore',), [(-.5, -.8, .5), (.5, -.8, .2), (0, -.4, .95), (-.1, -.95, -.3), (.9, .1, .5), (-.9, 0, .4)]), ('iceball', 8.6, 9, ('ice',), [(-.3, -.85, .5), (.6, -.7, .4), (-.8, -.4, -.2), (.1, -.5, .9)])):
    V, F, H = rock(r, sd); b = Builder(); b.mesh(V, F, mats[0], True)
    S.add(b, name, name, ext=True); b = Builder()
    for k, d in enumerate(dirs):              # 採礦站：圓台、鑽塔、輸送管、燈
        p, d = on(V, d); m, _ = frame(p - d * .3, p + d)
        with b.at(m):
            with b.at(R('y', -90)): b.cyl(1.5, 0, .7, 28, 'hull_grey', .12); b.cyl(1.1, .7, 1.0, 28, 'accent', .06)
            b.truss((0, 0, 1), (0, 0, 4.2), .9, 5, .08, 'frame_white'); b.box((1.1, 1.1, .5), (0, 0, 4.2), 'hull_dark', .08, base=True); b.box((.35, .35, .3), (0, 0, 4.75), 'light_red')
            for q in range(3):
                with b.at(R('z', q * 120 + k * 20)): b.rod((1.2, 0, .7), (2.6, 0, -.6), .12, 6, 'steel'); b.box((.6, .9, .7), (1.9, .9, .1), 'tech', .06, base=True); b.box((.5, .12, .2), (1.9, .42, .5), 'light_warm')
    b.torus(r * 1.32, .22, 0, seg=96, tube=8, mat='frame_white')
    for i in range(8):
        a = i * 45 + 10; p0 = P(a, r * 1.32); w, _ = on(V, p0); b.rod(p0, tuple(w), .1, 6, 'steel')
        with b.at(polar(a, r * 1.32)): b.box((1.3, 1.1, .9), (0, 0, 0), 'hull_white', .12); b.box((.3, .3, .5), (.8, 0, 0), 'light_blue')
    S.add(b, name + '_rig', name, ext=True)

# ---- 太陽能熔煉廠：大反射鏡把陽光聚到爐子上
b = Builder(); sun = np.array((-.42, -.62, .66)); sun /= np.linalg.norm(sun); m, _ = frame((0, 0, 0), sun)
with b.at(m, R('y', -90)):
    f = 11.; q = np.linspace(.09, 1, 22); prof = np.stack([(q * 15) ** 2 / (4 * f), q * 15], 1); b.lathe(prof[::-1], seg=72, mat='foil_silver'); b.lathe(prof - (.25, 0), seg=72, mat='hull_dark'); xr = prof[-1, 0]; b.torus(15, .3, xr, seg=96, tube=8, mat='frame_white')
    for i in range(24):
        with b.at(R('x', i * 15)): b.pipe([((t * 15) ** 2 / (4 * f) - .5, 0, t * 15) for t in np.linspace(.1, .99, 8)], .14, 5, 'frame')
    for i in range(3):
        with b.at(R('x', i * 120 + 30)): b.truss((xr, 0, 15), (f, 0, 2.2), .8, 14, .07, 'frame_white')
    b.sphere(1.9, (f, 0, 0), 36, 'hull_dark'); b.cyl(1.35, f - 2.1, f - 1.3, 28, 'molten'); b.cyl(.9, f + 1.4, f + 3.2, 20, 'hull_white', .15); b.torus(2.0, .16, f, seg=40, tube=8, mat='accent')
    b.cyl(3.1, -7, -.6, 40, 'hull_white', .3); b.tube(3.22, 3.0, -4.6, -3.4, seg=40, mat='accent'); b.tube(3.16, 3.0, -2.4, -2.0, seg=40, mat='shipwin'); b.cyl(4.1, -13.5, -7, 44, 'hull_grey', .35); b.greeble(4.05, -13, -7.4, n=170, size=(.3, 1.3), h=(.08, .4), seed=4); b.cyl(3.3, -14.3, -13.4, 40, 'hull_dark', .2)
    for i in range(4):
        with b.at(R('x', i * 90 + 45)): b.box((6.6, .22, 9.5), (-10.4, 0, 9), 'radiator', .03); b.box((6.9, .5, .4), (-10.4, 0, 4.4), 'frame'); b.box((6.9, .4, .3), (-10.4, 0, 13.8), 'frame_white')
    b.cyl(2.2, -14.6, -14.25, 32, 'molten')
    for k in range(5):                       # 剛軋出來的殼板排成一列，越前面越燙
        b.box((.9, 6.4, 4.2), (-17 - k * 2.4, 0, 0), 'molten' if k == 0 else ('hull_warm' if k == 1 else 'steel'), .08)
    for s in (-1, 1): b.truss((-13, s * 4.1, 0), (-29, s * 4.1, 0), 1., 16, .08, 'frame_white')
S.add(b, 'smelter', 'smelter', ext=True)

# ---- 移動龍門：C 形環，伸縮臂另外擺
b = Builder(); arc_truss(b, 53, 0, -4, 184, 3.2, 34, 'frame_white', .34)
for a in (0, 90, 180):
    with b.at(polar(a, 55.6)): b.box((8, 3.2, 1.6), (0, 0, -.6), 'accent', .3); b.cyl(.5, -4.2, 4.2, 12, 'steel')
for a in np.arange(12, 180, 24.):
    with b.at(polar(a, 53)): b.box((4.6, 5.4, 4.2), (0, 0, 0), 'hull_white', .4); b.box((4.8, 2.2, 1.), (0, 0, 0), 'shipwin'); b.box((1.8, 3, .4), (0, 0, -2.3), 'light_white')
with b.at(polar(90, 58.5)): b.box((9, 11, 3.4), (0, 0, 0), 'hull_white', .5, base=True); b.box((9.1, 9, .7), (0, 0, 1.6), 'shipwin'); b.box((5, 6, 1.8), (0, 0, 3.4), 'hull_grey', .3, base=True)
S.add(b, 'gantry', 'gantry', ext=True)
# 伸縮臂：局部 +Z 朝外、頭在原點
b = Builder(); b.truss((0, 0, 2.4), (0, 0, 46), 2.0, 22, .2, 'accent'); b.box((3, 3, 1.4), (0, 0, 2.0), 'hull_dark', .3); b.sphere(1.1, (0, 0, 1.2), 24, 'hull_white')
for i in range(4):
    with b.at(R('z', i * 90)): b.pipe([(1, 0, 1.6), (3.4, 0, 2.2), (4.2, 0, .8), (3.4, 0, -.2)], .26, 8, 'frame_white', bend=.6); b.box((.7, .7, .5), (3.4, 0, -.2), 'light_warm', .0)
S.add(b, 'boom', 'boom', ext=True)

# ---- 拖船 (約 300 m，夾著一片殼板)
b = Builder(); b.cyl(.42, -1.1, .7, 18, 'hull_white', .1); b.cyl(.3, .7, 1.15, 16, 'shipwin', .08); b.cyl(.52, -.5, -.1, 18, 'accent', .06)
for i in range(4):
    with b.at(R('x', i * 90 + 45)): b.sphere(.3, (-.95, 0, .55), 14, 'foil_gold'); b.rod((.1, 0, .35), (.8, 0, .95), .06, 5, 'frame_white')
b.cyl(.2, -1.75, -1.1, 14, 'hull_dark', r2=.34); b.cyl(.2, -1.8, -1.72, 14, 'light_blue'); b.lathe([(-.9, 1.6), (1.5, 1.6)], (-50, 50), 48, 'steel'); b.lathe([(-.9, 1.5), (1.5, 1.5)], (-50, 50), 48, 'hull_warm')
S.add(b, 'tug', 'tug', ext=True)
# ---- 補給船 (約 900 m)
b = Builder(); b.truss((-3.6, 0, 0), (3.6, 0, 0), .8, 10, .08, 'frame_white')
for x in (-2.1, .1, 2.3):
    b.sphere(1.25, (x, 0, 0), 28, 'foil_gold'); b.torus(1.28, .07, x, seg=36, tube=6, mat='frame_dark')
b.cyl(.7, 3.6, 4.6, 24, 'hull_white', .15); b.tube(.73, .6, 3.95, 4.2, seg=24, mat='shipwin'); b.cyl(.5, -4.4, -3.6, 20, 'hull_grey', .1)
for i in range(3):
    with b.at(R('x', i * 120)): b.lathe([(-5.2, .82), (-4.4, .5)], (-20, 20), 40, 'hull_dark'); b.box((1.8, .06, 1.5), (-3.2, 0, 1.3), 'radiator')
b.cyl(.36, -5.0, -4.4, 16, 'light_blue')
S.add(b, 'tanker', 'tanker', ext=True)
# 預覽視角
for n, k, d in (('asteroid', 'asteroid', 40), ('iceball', 'iceball', 44), ('smelter', 'smelter', 95), ('tug', 'tug', 11), ('tanker', 'tanker', 24), ('wheel', 'wheel', 34)): S.view(n, (0, 0, 0), d, -65, 20, 34, only=(k,))
S.view('hero', (0, 10, 0), 900, -58, 15, 34, only=('yard', 'yard_arm')); S.view('yard', (60, 20, 0), 260, -60, 14, 34, only=('yard', 'yard_arm')); S.view('gantry', (0, 25, 0), 230, -50, 14, 34, only=('gantry', 'boom'))
