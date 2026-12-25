"""北冥號共用工具：雪茄外形、四層船殼、軸幹、隔艙壁。1u = 150 km，設定見 docs/DESIGN2.md"""
import math, numpy as np
import shiplib as S
from shiplib import *

POS = {'K01': (232, 36), 'K02': (201, 26), 'K03': (166, 44), 'K04': (109, 70), 'K05': (48, 52), 'K06': (8, 28), 'K07': (-24, 36), 'K08': (-69, 54), 'K09': (-128, 64), 'K10': (-183, 46), 'K11': (-228, 44), 'K12': (0, 34)}
def mt(n, color='#ffffff', tex=None, tile=4, rough=1., metal=0., **k): S.MATS[n] = dict(color=color, rough=rough, metal=metal, tex=tex, tile=tile, **k)
mt('K_skin', '#565c66', 'K00_skin', 26, 1., .45, emissive='#ffffff', estr=5.); mt('K_skin2', '#3b4048', 'K00_skin', 26, 1., .5, emissive='#ffffff', estr=3.4); mt('K_skin3', '#7c7466', 'K00_skin', 26, 1., .55, emissive='#ffffff', estr=2.6)
mt('K_line', '#000000', None, 4, 1., 0., emissive='#8fd8ff', estr=4.5); mt('K_amber', '#000000', None, 4, 1., 0., emissive='#ffb45e', estr=4.5); mt('K_violet', '#000000', None, 4, 1., 0., emissive='#9a7bff', estr=5.)
mt('K_ice', '#dcecf5', 'ice', 14, 1., 0.); mt('K_deck', '#5b5f66', 'shipwin', 9, 1., .35, emissive='#ffd9a8', estr=1.6); mt('K_bronze', '#8d6a43', 'brushed', 5, .95, .9); mt('K_sic', '#4b5560', 'brushed', 6, 1.05, .6)

def rad_at(X): X = np.asarray(X, float); return np.where(X >= 0, 36 * np.sqrt(np.maximum(0, 1 - np.abs(X / 250) ** 3)), 36 * np.sqrt(np.maximum(0, 1 - np.abs(X / 262) ** 3.2)))
CX = 0.
def begin(code):
    global CX; CX, L = POS[code]; return L / 2
f = lambda x, d=0.: np.maximum(0, rad_at(np.asarray(x, float) + CX) - d)      # 本段局部 x → 外半徑減 d
P = lambda a, r, x=0: polar(a, r, x)[:3, 3]
D1, D2 = P(-24, 1), P(158, 1)              # 剖面側往鏡頭剝、保留側往後退
SIDE = ((KEEP, False, D2), (CUT, True, D1))
def prof(x0, x1, d, n=None): n = n or max(3, int(abs(x1 - x0) / 2.2)); x = np.linspace(x0, x1, n + 1); return np.stack([x, f(x, d)], 1)

def ppanels(b, x0, x1, a, nx, na, d=0., t=.16, gap=.14, mats=('K_skin',), skip=0., seed=0, jitter=.7, holes=()):
    """沿雪茄外形鋪微凸的大板塊；holes = [(a0,a1,x0,x1)] 不鋪"""
    rng = np.random.default_rng(seed); xs = np.linspace(x0, x1, nx + 1); aa = np.linspace(a[0], a[1], na + 1); sub = max(2, int((aa[1] - aa[0]) / 4) + 1)
    for i in range(nx):
        for j in range(na):
            h = t * (1 + jitter * (rng.random() * 2 - 1)); m = mats[rng.integers(len(mats))]
            if rng.random() < skip: continue
            ac = (aa[j] + aa[j + 1]) / 2; xc = (xs[i] + xs[i + 1]) / 2
            if any(q[0] < ac < q[1] and q[2] < xc < q[3] for q in holes): continue
            X = np.array([xs[i] + gap / 2, (xs[i] + xs[i + 1]) / 2, xs[i + 1] - gap / 2]); r = f(X, d); ga = math.degrees(gap / max(1, r.mean())) / 2; q = np.radians(np.linspace(aa[j] + ga, aa[j + 1] - ga, sub + 1)); k = sub + 1; V = []
            for e in (0, h):
                for xx, rr in zip(X, r): V.append(np.stack([np.full(k, xx), (rr + e) * np.sin(q), (rr + e) * np.cos(q)], 1))
            s = np.arange(sub); F = [np.stack([o * k + s, (o + 1) * k + s, (o + 1) * k + s + 1, o * k + s + 1], 1) for o in (3, 4)]; F += [np.stack([s, 3 * k + s, 3 * k + s + 1, s + 1], 1), np.stack([2 * k + s, 2 * k + s + 1, 5 * k + s + 1, 5 * k + s], 1)]
            for o in (0, 1): F += [np.array([[o * k, (o + 1) * k, (o + 4) * k, (o + 3) * k]]), np.array([[o * k + sub, (o + 3) * k + sub, (o + 4) * k + sub, (o + 1) * k + sub]])]
            b.mesh(np.concatenate(V), np.concatenate(F), m)

def merid(b, a, x0, x1, d, w, h, mat, n=None):
    """貼著外形的縱向細條"""
    p = prof(x0, x1, d, n); th = math.degrees(w / 2 / max(4, p[:, 1].mean())); b.lathe(np.vstack([p + (0, h), p[::-1]]), (a - th, a + th), 360, mat, closed=True, smooth=False) if False else b.pipe([P(a, r + h / 2, x) for x, r in p], w / 2, 5, mat)

def hull(x0, x1, seed=1, mats=('K_skin',) * 6 + ('K_skin2',) * 3 + ('K_skin3',), nx=None, holes=(), lines=(35, 95, 155, 215, -25, -85), bands=(), deck=True, ice=True, skip=.04, only=None, k=1.):
    """四層船殼：散熱皮 skin、冰盾 ice、承力骨架 frame、內甲板 deck。外層先剝"""
    nx = nx or max(3, int(round((x1 - x0) / 4.4)))
    for a, cut, d in SIDE:
        n = 'cut' if cut else 'keep'; mv = (lambda u, v: d * (u if cut else v) * k); seg = 150; full = lambda: Builder()
        b = Builder(); b.shell(prof(x0, x1, .12), .42, a, seg, 'hull_black'); ppanels(b, x0, x1, a, nx, 18 if cut else 36, .1, .2, .2, mats, skip, seed + cut, holes=holes)
        for q in lines:
            if a[0] < q < a[1] or a[0] < q + 360 < a[1]: merid(b, q, x0 + .1, x1 - .1, -.16, .3, .12, 'K_line' if round(q) % 120 == 35 else 'K_amber')
        for x, m in bands: r = float(f(x)); b.tube(r + .42, r - .4, x - .5, x + .5, a, seg, 'K_bronze', .1); b.tube(r + .5, r + .3, x - .1, x + .1, a, seg, m)
        S.add(b, f'skin_{n}', 'skin', ex=mv(62, 40), t=(0, .4), cut=cut, ext=True)
        if ice:
            b = Builder(); b.shell(prof(x0, x1, .7), 1.15, a, seg, 'K_ice')
            for x in np.arange(x0 + 2, x1 - 1, 4.): r = float(f(x, 1.9)); b.tube(r, r - .16, x - .12, x + .12, a, seg, 'copper')
            S.add(b, f'ice_{n}', 'ice', ex=mv(47, 30), t=(.1, .55), cut=cut)
        b = Builder(); xs = np.linspace(x0 + .5, x1 - .5, max(3, int((x1 - x0) / 5) + 1)); aa = np.arange(a[0] + 5, a[1], 10.)
        for x in xs: r = float(f(x, 2.15)); b.ring_frame(r, .8, 1.35, float(x), a, 120, 'K_sic')
        for q in aa:
            for o in (2.3, 3.35): b.pipe([P(q, r, x) for x, r in prof(x0 + .3, x1 - .3, o)], .13, 5, 'frame_white')
        for i in range(len(xs) - 1):
            for j, q in enumerate(aa): u, v = (2.3, 3.35) if (i + j) % 2 else (3.35, 2.3); b.rod(P(q, f(xs[i], u), xs[i]), P(q, f(xs[i + 1], v), xs[i + 1]), .1, 5, 'frame', caps=False); q2 = q + (10 if q + 10 < a[1] else 0); q2 != q and b.rod(P(q, f(xs[i], 2.3), xs[i]), P(q2, f(xs[i + 1], 2.3), xs[i + 1]), .08, 5, 'frame', caps=False)
        S.add(b, f'frame_{n}', 'frame', ex=mv(33, 20), t=(.2, .7), cut=cut)
        if deck:
            b = Builder(); b.shell(prof(x0, x1, 3.6), .3, a, 120, 'K_deck'); rr = float(f((x0 + x1) / 2, 3.95)); b.greeble(rr - .1, x0 + 1, x1 - 1, (a[0] + 2, a[1] - 2), int((x1 - x0) * (a[1] - a[0]) / 60), (.4, 2.2), (.1, .45), ('tech', 'tech_dark', 'hull_grey', 'K_bronze'), seed, True) if abs(f(x0) - f(x1)) < 3.2 else None
            for x in np.linspace(x0 + 1.5, x1 - 1.5, 4): r = float(f(x, 3.86)); b.tube(r, r - .12, x - .1, x + .1, a, 120, 'light_warm')
            S.add(b, f'deck_{n}', 'deck', ex=mv(21, 11), t=(.3, .8), cut=cut)

def spine(x0, x1, jet=False, r=4.4):
    """軸幹：噴流管外包磁浮幹線與超導匯流排"""
    for a, cut, d in SIDE:
        b = Builder(); b.tube(r - .5, r - .75, x0, x1, a, 60, 'hull_dark'); n = max(2, int((x1 - x0) / 3.2))
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; b.tube(r, r - .8, max(x0, x - .3), min(x1, x + .3), a, 60, 'hull_grey' if i % 3 else 'K_bronze', .06)
        for i in range(12):
            q = i * 30 + 5
            if a[0] < q < a[1] or a[0] < q - 360 < a[1]: p = P(q, r - .22); b.rod((x0, p[1], p[2]), (x1, p[1], p[2]), .2 if i % 3 else .28, 8, ('copper', 'steel', 'foil_gold', 'frame_white')[i % 4])
        S.add(b, f'spine_{"cut" if cut else "keep"}', 'spine', ex=d * (9 if cut else 4), t=(.55, 1), cut=cut, ext=True)
    b = Builder()
    if jet: b.cyl(1.0, x0, x1, 24, 'plasma'); b.cyl(.42, x0, x1, 16, 'plasma_core')
    else:
        b.cyl(1.5, x0, x1, 28, 'frame_white')
        for i in range(6): p = P(i * 60 + 30, 2.4); b.rod((x0, p[1], p[2]), (x1, p[1], p[2]), .42, 12, 'glass_frost' if i % 2 else 'steel')
        for x in np.arange(x0 + 2, x1, 4.): b.tube(3.3, 1.5, x - .08, x + .08, KEEP, 40, 'hull_grey'); b.tube(1.56, 1.4, x - .5, x + .5, seg=28, mat='light_blue')
    S.add(b, 'spine_core', 'spine')

def bulk(x, out=3.7, ri=4.9, n=12):
    """隔艙壁：外環、內環與輻條桁架"""
    ro = float(f(x, out))
    if ro < ri + 2: return
    for a, cut, d in SIDE:
        b = Builder(); b.tube(ro, ro - .9, x - .35, x + .35, a, 120, 'hull_grey', .08); b.tube(ri + .8, ri, x - .45, x + .45, a, 60, 'K_bronze', .08); m = (ro + ri) / 2; b.tube(m + .2, m - .2, x - .2, x + .2, a, 90, 'frame_white')
        for i in range(n):
            q = i * 360 / n + 14
            if a[0] < q < a[1] or a[0] < q - 360 < a[1]: b.truss(P(q, ri + .6, x), P(q, ro - .5, x), .55, max(3, int((ro - ri) / 1.4)), .07, 'frame_white', sides=3, seg=5); p = P(q + 6, m, x); b.rod(P(q, m, x), P(q + 360 / n, ro - .6, x), .09, 5, 'steel', caps=False)
        S.add(b, f'collar_{"c" if cut else "k"}{x:g}', 'collar', ex=d * (30 if cut else 0) + np.array((np.sign(x) * 6, 0, 0)), t=(.3, .9), cut=cut)

def views(h, r=36, cut=(), **k):
    """標準五視角"""
    d = max(h * 2 * 1.55, r * 2 * 1.75) + r; S.view('hero', (0, 0, 0), d * 1.25, -60, 16, 34); S.view('cut', (0, 0, 0), d * 1.2, -64, 20, 34, cut=True); S.view('ex', (0, -8, 6), d * 2.4, -62, 18, 34, explode=1)
    for i, v in enumerate(cut): S.view(f'in{i + 1}', *v, 34, cut=True)
def sph_shell(b, r, t, a, seg, mat, loc=(0, 0, 0)): b.sphere(r, loc, seg, mat, a, t)
def ring_at(b, a, r, x=0, tilt=0): return b.at(polar(a, r, x), R('y', tilt))
