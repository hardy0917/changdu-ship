"""比例參考物：玉山 3,952 m、台北 101 508 m、航空母艦 333 m (1u = 100 m)，地面 z=0"""
import numpy as np, math
import shiplib as S
from shiplib import *
rng = np.random.default_rng(11)
# ---- 玉山 (高 39.52u)
n = 230; W = 118.; g = np.linspace(-W / 2, W / 2, n); X, Y = np.meshgrid(g, g, indexing='ij')
def vn(x, y, sd):
    r = np.random.default_rng(sd); t = r.random((64, 64)); i = np.floor(x).astype(int); j = np.floor(y).astype(int); f = x - i; h = y - j; f = f * f * (3 - 2 * f); h = h * h * (3 - 2 * h); q = lambda a, b: t[a % 64, b % 64]
    return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - h) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * h
wx = X + 7 * (vn(X / 14 + 5, Y / 14, 1) - .5); wy = Y + 7 * (vn(X / 14, Y / 14 + 9, 2) - .5); H = np.zeros_like(X); amp = 1.; fr = 1 / 26.; tot = 0; w = 1.
for o in range(7):
    k = 1 - np.abs(vn(wx * fr + o * 7, wy * fr + o * 3, 20 + o) * 2 - 1); k = k * k * w; H += k * amp; tot += amp; w = np.clip(k * 2.0, 0, 1); amp *= .5; fr *= 2.07
H /= tot; d = np.hypot(X * .92, Y); env = np.clip(1 - d / (W / 2 - 1), 0, 1); peak = np.exp(-(np.hypot(X - 2, Y + 1) / 17) ** 1.25)
Z = env ** 1.15 * (14 + 26 * H) * .62 + peak * (13 + 12 * H); Z = Z * np.clip(env * 5, 0, 1); Z *= 39.52 / Z.max()
i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); F = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1], 1); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
fz = V[F, 2].mean(1); nr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 0]]); st = 1 - nr[:, 2] / np.linalg.norm(nr, axis=1); q = fz + rng.normal(0, .9, len(fz)) - st * 9
b = Builder(); keep = d.ravel()[F].max(1) < W / 2 - 1.2
for m, c in (('forest', q < 20), ('leaf_dark', (q >= 20) & (q < 22)), ('rock', (q >= 22) & (q < 31.5)), ('paint_white', q >= 31.5)): b.mesh(V, F[c & keep], m, True)
with b.at(R('y', -90)): b.cyl(W / 2 - 1.1, -1.6, .04, 160, 'soil')
S.add(b, 'yushan', 'yushan', ext=True); S.anchor('yushan', V[np.argmax(V[:, 2])])
# ---- 台北 101 (高 5.08u)
b = Builder(); o = T(66, -34, 0)
with b.at(o):
    b.box((3.4, 3.4, .12), (0, 0, 0), 'concrete', .03, base=True); b.box((1.1, .8, .3), (.85, .1, .12), 'facade_b', .02, base=True)
    def tier(z0, z1, a, c, m='facade_b'):
        P = lambda s, z: [(-s, -s * .72, z), (-s * .72, -s, z), (s * .72, -s, z), (s, -s * .72, z), (s, s * .72, z), (s * .72, s, z), (-s * .72, s, z), (-s, s * .72, z)]
        V = np.array(P(a, z0) + P(c, z1)); k = np.arange(8); b.mesh(V, [np.stack([k, (k + 1) % 8, (k + 1) % 8 + 8, k + 8], 1), np.array([[8, 9, 10, 11, 12, 13, 14, 15]]), np.array([[7, 6, 5, 4, 3, 2, 1, 0]])], m)
    tier(.12, 1.13, .34, .245)
    for t in range(8): z = 1.13 + t * .336; tier(z, z + .318, .222, .272); tier(z + .318, z + .336, .285, .285, 'accent_blue')
    z = 1.13 + 8 * .336; tier(z, z + .1, .21, .2); tier(z + .1, z + .36, .14, .12); tier(z + .36, z + .55, .085, .07, 'steel'); b.rod((0, 0, z + .55), (0, 0, 5.08), .035, 10, 'steel', r2=.008)
    for k in range(26):
        x, y = rng.uniform(-1.6, 1.6, 2)
        if max(abs(x), abs(y)) > .55 and not (.2 < x < 1.5 and -.4 < y < .6): b.box((.16, .16, rng.uniform(.15, .55)), (x, y, .12), ['facade_a', 'facade_c'][k % 2], base=True)
S.add(b, 'taipei101', 'taipei101', ext=True); S.anchor('taipei101', (66, -34, 5.08))
# ---- 航空母艦 (長 3.33u)
b = Builder()
with b.at(T(71.5, -36.5, 0)):
    b.box((5.2, 2.6, .05), (0, 0, -.05), 'water', base=True); b.prism([(-1.6, -.2), (1.2, -.2), (1.66, 0), (1.2, .2), (-1.6, .2)], .17, 'hull_grey', z=0.); b.prism([(-1.66, -.3), (.5, -.3), (.9, -.2), (1.6, -.12), (1.66, .1), (1.0, .2), (.3, .38), (-.9, .38), (-1.3, .22), (-1.66, .2)], .035, 'hull_dark', z=.17)
    b.box((.32, .08, .22), (-.35, -.23, .205), 'hull_grey', .01, base=True); b.box((.12, .05, .12), (-.35, -.23, .42), 'hull_grey', base=True); b.rod((-.35, -.23, .5), (-.35, -.23, .74), .012, 6, 'steel'); b.box((2.6, .012, .004), (.1, .0, .206), 'paint_white')
    for k in range(16): x = -1.4 + (k % 8) * .16; y = -.1 if k < 8 else .27; b.prism([(x, y), (x + .1, y + .012), (x + .02, y + .06), (x, y + .02), (x - .02, y + .02)], .02, 'paint_grey', z=.206)
S.add(b, 'carrier', 'carrier', ext=True); S.anchor('carrier', (71.5, -36.5, .8))
S.view('hero', (30, -14, 10), 150, -70, 12, 34); S.view('near', (70, -35, 2), 16, -75, 12, 34)
