"""F10 中子星與台北盆地 (1u = 1 km)"""
import kit_n as K; from kit_n import *
rng = np.random.default_rng(10); C0 = (0, 0, 20.); A = KEEP
mt('F_cr', '#cfe4ff', 'soil', 6, .8, .2, emissive='#9fd0ff', estr=1.6); mt('F_in', '#6f8fd0', 'hex', 3, .8, .2, emissive='#4f7fff', estr=.9); mt('F_sf', '#4a3f9a', 'foil', 4, .5, .3, emissive='#7a5cff', estr=1.1); mt('F_co', '#000000', emissive='#ffd0ff', estr=5.); mt('N_violet', '#000000', emissive='#9a7bff', estr=5.)
def part(nm, r, th, m, ex, **k):
    for a, cut in ((A, False),): b = Builder(); b.sphere(r, C0, 96, m, a=a, t=th); S.add(b, nm, nm, ex=ex, **k)
part('air', 10.25, .06, 'field', (0, 26, 6), t=(0, .8)); part('crust', 10., .6, 'F_cr', (0, 20, 4), t=(0, .9)); part('inner', 9.38, 1.0, 'F_in', (0, 13, 2.6), t=(.1, 1)); part('fluid', 8.36, 4.0, 'F_sf', (0, 6, 1.2), t=(.2, 1))
b = Builder(); ball(b, 4.3, C0, 'F_co', 64); S.add(b, 'core', 'core', ex=(0, -8, 0), t=(.2, 1))
b = Builder()                                    # 超流體渦旋
for i in range(26): a = rng.uniform(20, 240); r = rng.uniform(4.8, 8.); z = math.sqrt(max(0, 8.2 ** 2 - r * r)); p = polar(a, r)[:3, 3]; b.rod((C0[0] - z * .96, p[1], C0[2] + p[2]), (C0[0] + z * .96, p[1], C0[2] + p[2]), .05, 5, 'N_violet')
S.add(b, 'vortex', 'vortex', ex=(0, 0, 10), t=(.1, .9))
b = Builder()
for s in (-1, 1): b.sphere(.9, (s * 9.62, 0, 21.8 * 1. + (0 if s > 0 else -3.6)), 24, 'N_white', squash=.9); b.rod((s * 10, 0, 21.8 if s > 0 else 18.2), (s * 26, 0, 25.4 if s > 0 else 14.6), .5, 20, 'plasma', r2=2.6)
S.add(b, 'spot', 'spot', ex=(0, -6, 10), t=(0, .8))
b = Builder()
for p in range(8):
    for L in (15, 21):
        a = p * 45 + (22 if L > 16 else 0); t0 = math.asin(math.sqrt(10.2 / L)); pts = []
        for t in np.linspace(t0, math.pi - t0, 24): r = L * math.sin(t) ** 2; pts.append((r * math.cos(t), r * math.sin(t) * math.sin(rad(a)), 20 + r * math.sin(t) * math.cos(rad(a))))
        min(q[2] for q in pts) > 4.5 and b.pipe(pts, .06, 5, 'N_flow')
S.add(b, 'field', 'field', ex=(0, 0, 18), t=(0, .8))
# 台北盆地示意：40 × 30 km
nx, ny = 150, 110; W, D = 52., 40.; X, Y = np.meshgrid(np.linspace(-W / 2, W / 2, nx + 1), np.linspace(-D / 2, D / 2, ny + 1))
def noise(sd, f): g = np.random.default_rng(sd).random((int(f) + 3, int(f) + 3)); x = np.linspace(0, f, nx + 1); y = np.linspace(0, f, ny + 1); i, j = y.astype(int), x.astype(int); u, v = y - i, x - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (g[i][:, j] * (1 - v) + g[i][:, j + 1] * v) * (1 - u)[:, None] + (g[i + 1][:, j] * (1 - v) + g[i + 1][:, j + 1] * v) * u[:, None]
rr = np.hypot(X / 11.5, (Y + 2) / 9.5); H = np.clip(rr - 1, 0, 1) ** .8 * (.5 + noise(3, 9) * 1.6 + noise(4, 22) * .7); H = np.where(X < -17, H * np.clip((X + 24) / 7, 0, 1), H); riv = np.abs(Y + 2 - 3.2 * np.sin(X * .22 + .6)) ; rv = (riv < .55) & (X < 7); H = np.where(riv < 1.6, H * np.clip(riv / 1.6, 0, 1) ** .7 if True else H, H) * (X < 7) + H * (X >= 7); Z = H + .12
V = np.stack([X, Y, Z], -1).reshape(-1, 3); k = nx + 1; i, j = np.meshgrid(np.arange(ny), np.arange(nx), indexing='ij'); o = (i * k + j).ravel(); F = np.stack([o, o + 1, o + k + 1, o + k], 1); zc = Z.reshape(-1)[F].mean(1); isr = rv.reshape(-1)[F].any(1) | (X.reshape(-1)[F].mean(1) < -24)
b = Builder(); b.mesh(V, F[(zc >= .3) & ~isr], 'forest', True); b.mesh(V, F[(zc < .3) & ~isr], 'grass', True); b.box((W, D, 1.4), (0, 0, -.62), 'soil'); S.add(b, 'basin', 'basin', ex=(0, 0, -6), t=(0, .8))
b = Builder(); b.mesh(V * (1, 1, .3) + (0, 0, .1), F[isr], 'water', True); S.add(b, 'river', 'river', ex=(0, 0, -5), t=(0, .8))
b = Builder(); n = 0
while n < 3600:
    x, y = rng.uniform(-11, 11), rng.uniform(-11, 7); n += 1
    if math.hypot(x / 11.5, (y + 2) / 9.5) > .96 or (abs(y + 2 - 3.2 * math.sin(x * .22 + .6)) < .9 and x < 7): continue
    h = rng.uniform(.03, .1) + .12 * math.exp(-((x - 5) ** 2 + (y + 3) ** 2) / 8) * rng.random(); b.box((rng.uniform(.12, .3), rng.uniform(.12, .3), h), (x, y, .12), ('facade_a', 'facade_b', 'concrete', 'paint_white')[n % 4], base=True)
S.add(b, 'city', 'city', ex=(0, 0, -4), t=(0, .8))
b = Builder(); b.box((.07, .07, .4), (6.4, -4, .12), 'paint_green', base=True); b.rod((6.4, -4, .5), (6.4, -4, .63), .01, 5, 'steel'); 
with b.at(T(6.4, -4, .4), R('z', 90)): b.torus(1., .05, 0, seg=40, tube=5, mat='K_amber')
S.add(b, 'tower', 'tower', ex=(0, 0, -2), t=(0, .8)); S.anchor('tower', (6.4, -4, .5))
b = Builder(); [b.box((4, .5, .3), (-8 + i * 4, -D / 2 - 1.6, .3), 'paint_white' if i % 2 else 'paint_dark') for i in range(5)]; S.add(b, 'ruler', 'ruler', ex=(0, -6, 0), t=(0, .8))
S.light((0, -6, 22), '#bfe0ff', 2.2, 40); S.light((0, -14, 8), '#fff2dc', 1., 30)
S.view('hero', (0, 0, 13), 86, -64, 14, 34); S.view('ex', (0, 6, 14), 130, -62, 14, 34, explode=1)
