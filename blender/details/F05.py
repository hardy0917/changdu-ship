"""F05 環世界的海岸 (1u ≈ 20 km)：山牆、海、大陸、雲，切開看底下"""
import kit_n as K; from kit_n import *
rng = np.random.default_rng(5); W, D = 104., 60.; nx, ny = 260, 150
def noise(sd, f):
    g = np.random.default_rng(sd).random((int(f * D / W) + 3, int(f) + 3)); x = np.linspace(0, f, nx + 1); y = np.linspace(0, f * D / W, ny + 1); i, j = y.astype(int), x.astype(int); u, v = y - i, x - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (g[i][:, j] * (1 - v) + g[i][:, j + 1] * v) * (1 - u)[:, None] + (g[i + 1][:, j] * (1 - v) + g[i + 1][:, j + 1] * v) * u[:, None]
H = sum(noise(20 + k, 4 * 2 ** k) * .5 ** k for k in range(6)) / 1.97; X, Y = np.meshgrid(np.linspace(-W / 2, W / 2, nx + 1), np.linspace(-D / 2, D / 2, ny + 1)); rg = 1 - np.abs(noise(77, 7) * 2 - 1); H = H + (Y / D) * .34 + .06 * np.sin(X * .08 + 1); Z = (H - .5) * 14; Z = np.where(Z > 1.2, 1.2 + (Z - 1.2) * (1 + 1.6 * rg ** 3), Z); Z = np.clip(Z, -3.2, 13); Z += np.where(Z > 2.5, (noise(91, 60) - .5) * 1.3, 0)
V = np.stack([X, Y, Z], -1).reshape(-1, 3); k = nx + 1; i, j = np.meshgrid(np.arange(ny), np.arange(nx), indexing='ij'); o = (i * k + j).ravel(); F = np.stack([o, o + 1, o + k + 1, o + k], 1); zc = Z.reshape(-1)[F].mean(1); mo = (noise(33, 9)[:-1, :-1]).ravel(); slope = np.ptp(Z.reshape(-1)[F], axis=1)
def part(nm, sel, mat, ex): b = Builder(); b.mesh(V, F[sel], mat, True); S.add(b, nm, nm, ex=ex, t=(0, .8))
part('beach', zc < .28, 'sand', (0, 0, 24)); part('plain', (zc >= .28) & (zc < 3) & (mo < .52), 'grass', (0, 0, 24)); part('forest', (zc >= .28) & (zc < 4.6) & ~((zc < 3) & (mo < .52)), 'forest', (0, 0, 24)); part('mountain', (zc >= 4.6), 'rock', (0, 0, 24))
b = Builder(); sn = zc > 7.4; b.mesh(V + (0, 0, .12), F[sn], 'paint_white', True); S.add(b, 'snow', 'mountain', ex=(0, 0, 24), t=(0, .8))
b = Builder(); b.box((W, D, .06), (0, 0, -.03), 'water'); S.add(b, 'sea', 'sea', ex=(0, 0, 9), t=(0, .8))
b = Builder(); b.box((W, D, 3.4), (0, 0, -5.1), 'soil', .02); b.box((W, D, 1.2), (0, 0, -7.4), 'concrete_dark'); S.add(b, 'soil', 'soil', ex=(0, 0, 0))
b = Builder(); b.box((W, D, 3), (0, 0, -9.6), 'N_dark', .1); [b.box((W + .1, .3, .3), (0, s * D / 2, -9.6), 'N_white') for s in (-1, 1)]; S.add(b, 'base', 'base', ex=(0, 0, -12))
b = Builder()
for y in np.arange(-26, 27, 6.5): b.rod((-W / 2 - 1.5, y, -12.8), (W / 2 + 1.5, y, -12.8), 1.1, 16, 'N_chrome'); b.rod((-W / 2 - 4, y, -12.8), (W / 2 + 4, y, -12.8), .45, 12, 'N_flow')
S.add(b, 'stream', 'stream', ex=(0, 0, -26))
b = Builder()                                    # 山牆 (邊緣高 1,600 km)
P = [(D / 2, -11), (D / 2 + 9, -11), (D / 2 + 7.4, 30), (D / 2 + 5, 38), (D / 2 + 3.4, 38), (D / 2 + 1.6, 20), (D / 2, 8)]; V2 = np.array([(x, y, z) for x in (-W / 2, W / 2) for y, z in P]); n = len(P); b.mesh(V2, [np.array([list(range(n))]), np.array([list(range(n, 2 * n))[::-1]]), np.array([[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)])], 'rock'); b.mesh(V2, np.array([[(i + 1) % n, n + (i + 1) % n, n + i, i] for i in range(n)]), 'rock')
for i in range(60): x = rng.uniform(-W / 2 + 2, W / 2 - 2); h = rng.uniform(3, 13); b.lathe([(0, rng.uniform(2, 4.4)), (h, .3)], seg=7, mat='rock') if False else b.rod((x, D / 2 + 1., -1), (x + rng.uniform(-1, 1), D / 2 + 1.4, 8 + h), rng.uniform(2.2, 4.4), 7, 'rock', r2=.3)
b.box((W, 2.4, .8), (0, D / 2 + 4.2, 38.3), 'N_arm', .1); [b.box((1.6, 1.8, 2.6), (x, D / 2 + 4.2, 39.6), 'N_arm2', .2) for x in np.arange(-46, 47, 13)]
S.add(b, 'wall', 'wall', ex=(0, 26, 0))
b = Builder(); ck = 0
while ck < 26:
    x, y = rng.uniform(-48, 48), rng.uniform(-27, 24); ck += 1; z = rng.uniform(9.5, 11.5)
    for _ in range(int(rng.integers(5, 11))): ball(b, rng.uniform(1., 2.6), (x + rng.normal(0, 2.6), y + rng.normal(0, 1.4), z + rng.uniform(-.2, .3)), 'paint_white', 14, .3)
S.add(b, 'cloud', 'cloud', ex=(0, 0, 44), t=(0, .8))
b = Builder(); ok = np.argwhere((Z > .35) & (Z < 1.6)); c0 = ok[np.argmin(np.hypot(X[ok[:, 0], ok[:, 1]] + 10, Y[ok[:, 0], ok[:, 1]] + 14))]; cx, cy = X[c0[0], c0[1]], Y[c0[0], c0[1]]
for a, c in ok:
    d = math.hypot(X[a, c] - cx, Y[a, c] - cy)
    if rng.random() < .8 * math.exp(-(d / 4.2) ** 2) + .05 * math.exp(-(d / 16) ** 2): h = rng.uniform(.3, 1) * (1 + 3.4 * math.exp(-(d / 2.4) ** 2)); b.box((.34, .34, h), (X[a, c], Y[a, c], Z[a, c] - .1), ('facade_a', 'facade_b', 'hull_white', 'N_arm')[rng.integers(4)], base=True)
S.add(b, 'city', 'city', ex=(0, 0, 28), t=(0, .8)); S.anchor('city', (cx, cy, 3))
b = Builder(); tx = min(max(cx + 12, -40), 40); b.rod((tx, -20, -14), (tx, -20, -24), .5, 10, 'N_chrome'); b.box((14, 9, 2), (tx, -20, -24.6), 'N_arm', .3); [b.box((3.4, 1.2, 1), (tx + u, -20 + v, -26.2), 'N_orange', .2) for u in (-4, 0, 4) for v in (-3, 0, 3)]; b.box((14.2, .4, .5), (tx, -24.6, -24.4), 'N_win')
S.add(b, 'dock', 'dock', ex=(0, 0, -44))
b = Builder(); [b.box((W, .16, .16), (0, -D / 2, z), 'N_flow') for z in (22,)]; b.box((W, D, .04), (0, 0, 22), 'field'); S.add(b, 'air', 'air', ex=(0, 0, 58), t=(0, .8))
S.light((-20, -10, 30), '#fff2dc', 2., 90)
S.view('hero', (0, 2, 2), 176, -62, 26, 34); S.view('ex', (0, 6, 8), 280, -62, 18, 34, explode=1)
