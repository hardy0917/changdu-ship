"""E09 黑洞本人 (1u = 0.01 mm)：視界直徑 0.06 mm，跟頭髮、沙粒擺在一起"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K
rng = np.random.default_rng(9); mt = K.mt; mt('K09_hole', '#000000', rough=1., emissive='#000000', estr=0); mt('plasma_d1', '#000000', emissive='#fff3df', estr=13); mt('plasma_d2', '#000000', emissive='#ffb35a', estr=8); mt('plasma_d3', '#000000', emissive='#ff5a22', estr=6); mt('K09_ring', '#000000', emissive='#fff0d8', estr=9)
mt('E09_hair', '#5b3a24', 'wood', 5, .7); mt('E09_sand', '#e9cf9a', 'concrete', 14, .7, 0.); mt('E09_erg', '#9a8cff', None, 4, .2, 0., opacity=.13); mt('E09_ph', '#ffe2b0', None, 4, .2, 0., opacity=.16); mt('E09_pol', '#f0bf3c', 'concrete', 3, .9)
AX = R('y', -90)                      # 轉軸朝 +Z
C = T(0, 0, 0)
b = Builder(); b.sphere(3.0, seg=80, mat='K09_hole', squash=.92); S.add(b, 'hole', 'hole', ex=(0, 0, 0))
b = Builder()                        # 動圈：腰部鼓出來的扁橢球
b.sphere(4.7, seg=72, mat='E09_erg', squash=.66); [b.pipe([(4.72 * math.cos(q) * math.cos(t), 4.72 * math.sin(q) * math.cos(t), 4.72 * .66 * math.sin(t)) for q, t in [(q0 + t * 1.5, t) for t in np.linspace(-1.35, 1.35, 40)]], .035, 5, 'K_violet') for q0 in np.arange(0, TAU, TAU / 12)]; S.add(b, 'ergo', 'ergo', ex=(-19, 0, 0), t=(0, .6))
b = Builder()
with b.at(AX): b.torus(5.0, .13, 0, seg=120, tube=10, mat='K09_ring'); b.torus(5.35, .05, 0, seg=120, tube=8, mat='K09_ring')
S.add(b, 'photon', 'photon', ex=(19, 0, 0), t=(0, .6))
b = Builder()
with b.at(AX):
    for r0, r1, m, z in ((6.2, 9.4, 'plasma_d1', .22), (9.2, 14.5, 'plasma_d2', .4), (14.2, 22, 'plasma_d3', .7)): b.lathe([(-z * .3, r0), (-z, (r0 + r1) / 2), (-z * .5, r1), (z * .5, r1), (z, (r0 + r1) / 2), (z * .3, r0)], seg=130, mat=m, closed=True)
S.add(b, 'disc', 'disc', ex=(0, 0, -15), t=(.1, .8))
b = Builder(); 
with b.at(AX):
    for s in (-1, 1): Q = [(s * 3.0, .5), (s * 8, 1.6), (s * 17, 2.7), (s * 30, 4.2)]; b.lathe(Q if s > 0 else Q[::-1], seg=36, mat='plasma'); W = [(x, r * .4) for x, r in Q]; b.lathe(W if s > 0 else W[::-1], seg=24, mat='plasma_core')
S.add(b, 'jet', 'jet', ex=(0, 0, 0))
b = Builder()                        # 被自轉擰成麻花的磁力線
for s in (-1, 1):
    for k in range(6): b.pipe([((1.4 + 4.6 * t) * math.cos(t * 11 + k * TAU / 6), (1.4 + 4.6 * t) * math.sin(t * 11 + k * TAU / 6), s * (2.6 + 27 * t)) for t in np.linspace(0, 1, 110)], .11, 6, 'K_line')
S.add(b, 'field', 'field', ex=(0, 0, 24), t=(0, .7))
b = Builder(); pts = []; V = rng.normal(size=(70, 3)) * (1, 1, .12)
for i in range(60):                  # 落入的物質：越靠近越密
    r = 23 + 16 * rng.random(); a = rng.random() * TAU; b.sphere(rng.uniform(.08, .34), (r * math.cos(a), r * math.sin(a), rng.normal() * .7), 8, 'molten' if i % 3 else 'rock')
for k in range(4): b.pipe([((22 + 17 * t) * math.cos(k * TAU / 4 + t * 1.3), (22 + 17 * t) * math.sin(k * TAU / 4 + t * 1.3), 0) for t in np.linspace(0, 1, 40)], .16, 6, 'molten')
S.add(b, 'infall', 'infall', ex=(0, 0, -30), t=(.1, .8))
# ---- 比例參考：頭髮、沙粒、花粉、刻度尺
b = Builder(); 
with b.at(T(-44, 6, 0), R('y', -84)): 
    b.cyl(4.0, -34, 34, 48, 'E09_hair', .4); X = np.arange(-33, 33, 2.6)
    for i, x in enumerate(X): b.lathe([(x, 4.02), (x + 2.2, 4.28), (x + 2.5, 4.0)], (i * 77 % 360, i * 77 % 360 + 250), 40, 'E09_hair')
S.add(b, 'hair', 'hair', ex=(-26, 0, 0), t=(0, .5))
n = 90; th = np.linspace(0, math.pi, n + 1); ph = np.linspace(0, TAU, 2 * n + 1); A, B_ = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(A) * np.cos(B_), np.sin(A) * np.sin(B_), np.cos(A)], -1); H = np.ones(A.shape)
for _ in range(46): w = rng.normal(size=3); w /= np.linalg.norm(w); H = np.minimum(H, rng.uniform(.82, .97) / np.maximum(.2, D @ w))        # 切面讓沙粒有稜角
for fr, am in ((5, .008), (13, .004)):
    for _ in range(12): w = rng.normal(size=3) * fr; H = H + am * np.sin(D @ w + rng.uniform(0, TAU))
b = Builder(); i, j = np.meshgrid(np.arange(n), np.arange(2 * n), indexing='ij'); m = 2 * n + 1; o = (i * m + j).ravel(); b.mesh((D * H[..., None] * 25 * np.array((1.1, .95, .9))).reshape(-1, 3) + (62, 14, 2), np.stack([o, o + m, o + m + 1, o + 1], 1), 'E09_sand', True); S.add(b, 'sand', 'sand', ex=(30, 0, 0), t=(0, .5))
b = Builder()
for x, y, z, r in ((-26, -12, -15, 1.5), (30, -20, -13, 1.6), (24, -16, 14, 1.4)):
    b.sphere(r, (x, y, z), 24, 'E09_pol')
    for _ in range(60): d = rng.normal(size=3); d /= np.linalg.norm(d); b.rod(tuple(np.array((x, y, z)) + d * r * .95), tuple(np.array((x, y, z)) + d * r * 1.22), .07, 5, 'E09_pol', r2=.02)
S.add(b, 'pollen', 'pollen', ex=(0, -22, 0), t=(0, .5))
b = Builder(); z0 = -36
b.box((100, 3, .8), (-8, -12, z0), 'paint_white', .1)
for k in range(11): b.box((.3, 3.02, .82), (-58 + k * 10, -12, z0), 'paint_dark'); 
for k in range(5): b.box((10, 3.04, .5), (-53 + k * 20, -12, z0 + .3), 'paint_dark')
S.add(b, 'ruler', 'ruler', ex=(0, -6, -16), t=(0, .5))
S.light((0, -14, 6), '#ffb978', 1., 46); S.light((-30, -26, 10), '#dfe9ff', .8, 50); S.light((50, -34, 26), '#fff1da', 1., 60)
S.view('hero', (6, 0, -2), 178, -72, 20, 34); S.view('ex', (4, 0, -2), 260, -74, 16, 34, explode=1); S.view('close', (0, 0, 0), 52, -66, 24, 38)
