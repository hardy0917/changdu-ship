"""產生 M10 散熱翼的溫度場貼圖 (系統 python：numpy + PIL)。python blender/modules/_tex_M10.py
貼圖座標：u = 弦向 x (-33..21)，v = ±0.7071*r (上下對稱，四片翼共用一張)。"""
import os, sys, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _wing as G
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex')
W, H = 2048, 4096
rng = np.random.default_rng(10)
def noise(w, h, cx, cy, oc=5):
    o = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for k in range(oc):
        g = rng.random((cy * 2 ** k + 2, cx * 2 ** k + 2)).astype(np.float32); x = np.linspace(0, cx * 2 ** k, w); y = np.linspace(0, cy * 2 ** k, h)
        i = x.astype(int); j = y.astype(int); f = x - i; q = y - j; f = f * f * (3 - 2 * f); q = (q * q * (3 - 2 * q))[:, None]
        o += amp * ((g[np.ix_(j, i)] * (1 - f) + g[np.ix_(j, i + 1)] * f) * (1 - q) + (g[np.ix_(j + 1, i)] * (1 - f) + g[np.ix_(j + 1, i + 1)] * f) * q); tot += amp; amp *= .5
    return o / tot
hh = H // 2
r = (np.arange(hh) + .5) / hh * (G.TV / 2) / .70710678        # 0..82
x = (np.arange(W) + .5) / W * G.TU + G.X0
R, X = np.meshgrid(r, x, indexing='ij')
t = np.clip((R - G.R0) / (G.R1 - G.R0), 0, 1)
d = np.abs(X - G.SP(R)) / 15.
T = 1 - .86 * t ** .8 - .26 * np.clip(d, 0, 1.2) ** 1.3        # 1 = 2,050 K，0 = 約 1,500 K
# 每個面板自己有一點流量差異
bay = np.clip(((R - G.R0) / G.BH).astype(int), 0, G.NB - 1); side = (X < G.SP(R)).astype(int)
jit = rng.uniform(-.045, .045, (G.NB, 2)); T += jit[bay, side]
n = noise(W, hh, 10, 14); T += (n - .5) * .16
# 熱管：亮線；翅片間隙暗
rk = np.array(G.pipes_r()); near = np.min(np.abs(r[:, None] - rk[None]), 1); pipe = np.clip(1 - near / .17, 0, 1)[:, None] ** .6
fin = (.5 + .5 * np.cos(X / .26 * 2 * np.pi)); br = .20 + .80 * pipe + .13 * fin * (1 - pipe)
T = np.clip(T, 0, 1); K = np.array([0, .25, .5, .75, 1.]); C = np.array([[.17, .010, .002], [.42, .034, .005], [.86, .115, .012], [1.12, .27, .035], [1.4, .55, .15]])
e = np.stack([np.interp(T, K, C[:, i]) for i in range(3)], -1) * (br * (.45 + .85 * T))[..., None]
e = np.clip(e, 0, 1) ** (1 / 2.2)
n2 = noise(W, hh, 60, 60, 3); c = .06 + .07 * pipe + .06 * (n2 - .5) + .05 * fin * (1 - pipe); c = np.stack([c * 1.08, c * .98, c * .93], -1)
def save(k, a, size=None, q=88):
    a = np.concatenate([a[::-1], a], 0); im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); im = im.resize(size, Image.LANCZOS) if size else im
    p = os.path.join(OUT, f'M10_hot_{k}.jpg'); im.save(p, quality=q); print(p, im.size, os.path.getsize(p) // 1024, 'KB')
save('e', e, q=86); save('c', c, (1024, 2048)); save('r', np.dstack([.62 + .25 * (n2 - .5) - .1 * pipe] * 3), (512, 1024))
nm = np.zeros((64, 64, 3)); nm[:] = (.5, .5, 1); Image.fromarray((nm * 255).astype(np.uint8)).save(os.path.join(OUT, 'M10_hot_n.jpg'), quality=90)

# ---- 小型漸層貼圖：M10_gradu = 左熱右冷 (u 方向)；M10_feed = 依展向 r 由根到梢變暗 (v 上下對稱)
def ramp(T): return np.stack([np.interp(T, K, C[:, i]) for i in range(3)], -1) * (.45 + .85 * T)[..., None]
def small(name, T, base):
    e = np.clip(ramp(T), 0, 1) ** (1 / 2.2); h, w = T.shape
    g = base + .05 * (rng.random((h, w)) - .5); c = np.stack([g * 1.05, g * .98, g * .92], -1)
    for k, a in (('e', e), ('c', c), ('r', np.full((h, w, 3), .55)), ('n', np.broadcast_to((.5, .5, 1.), (h, w, 3)))): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, f'{name}_{k}.jpg'), quality=92)
u = np.linspace(0, 1, 512); small('M10_gradu', np.broadcast_to(np.clip(.95 - 1.1 * u, 0, 1), (32, 512)), .30)
v = np.abs(np.linspace(-1, 1, 512)) * (G.TV / 2) / .70710678; small('M10_feed', np.repeat(np.clip(0.86 - .62 * np.clip((v - 10) / 70, 0, 1), 0, 1)[:, None], 32, 1), .30)
