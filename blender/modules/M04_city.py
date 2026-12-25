"""M04 晨灣城：展開地圖的數學定義 (純 numpy)。貼圖產生器 M04_tex.py 與模型 M04.py 共用，
所以貼圖上的街廓、河岸與 3D 建築一定對得上。
座標：x = 軸向 (單位 100 m)，a = 角度 (度，同 shiplib)，s = 29*radians(a) 弧長。"""
import numpy as np, math, os
R0 = 29.0; TAU = math.tau; C = TAU * R0; HX = 38.0        # 平地 x 範圍 ±38
GK = (14.4, 243.6)                                        # 地面保留段 (外層依序多露一點，剖面像階梯)
K = math.radians(1) * R0                                  # 1 度 = 幾單位弧長
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.normpath(os.path.join(HERE, '..', '..', 'build', 'tmp', 'A')); os.makedirs(TMP, exist_ok=True)

def sm(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def wrap(d): return (d + C / 2) % C - C / 2
def hsh(*k):
    """整數座標 → 0..1 雜湊"""
    h = np.full(np.broadcast(*k).shape, 0x9E3779B9, np.uint64) if len(k) > 1 else np.full(np.shape(k[0]), 0x9E3779B9, np.uint64)
    for v in k:
        h = (h ^ (np.asarray(v).astype(np.int64).astype(np.uint64) + np.uint64(0x9E3779B97F4A7C15) + (h << np.uint64(6)) + (h >> np.uint64(2)))) * np.uint64(0xBF58476D1CE4E5B9); h ^= h >> np.uint64(29)
    return (h & np.uint64(0xFFFFFF)).astype(np.float64) / 0xFFFFFF

_L = {}
def noise(x, s, cell, seed=0, octv=3, gain=.5):
    """s 方向 360° 連續的 value noise 0..1"""
    out = 0; tot = 0; amp = 1
    for o in range(octv):
        ns = max(2, int(round(C / cell * 2 ** o))); cs = C / ns; k = (ns, seed + o * 17)
        if k not in _L: _L[k] = np.random.default_rng(seed * 131 + o).random((int(100 / cs) + 4, ns), np.float32)
        g = _L[k]; u = (x + 50) / cs; v = (s % C) / cs; i = np.floor(u).astype(int); j = np.floor(v).astype(int); fu = u - i; fv = v - j
        fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv); i = np.clip(i, 0, g.shape[0] - 2); j0 = j % ns; j1 = (j + 1) % ns
        out = out + amp * ((g[i, j0] * (1 - fu) + g[i + 1, j0] * fu) * (1 - fv) + (g[i, j1] * (1 - fu) + g[i + 1, j1] * fu) * fv); tot += amp; amp *= gain
    return out / tot

# ---------------------------------------------------------------- 水系
def spline(P, n=14):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1:]])
RIVERS = [  # (名稱, [(x, a度)...], 半寬)
    ('長河', [(39.5, 97), (33, 98), (28.5, 105), (22.5, 111), (17, 111.5), (12, 106.5), (6.5, 108), (2, 114), (-2, 120), (-6, 126)], .82),
    ('長河下游', [(-18, 132), (-23, 135), (-28, 130), (-32, 121), (-39.5, 117)], .74),
    ('梭子運河', [(4.5, 206), (2, 196), (3.2, 186), (.5, 176), (-2.5, 166), (-3, 156), (-6, 146)], .34),
    ('北河', [(39.5, 300), (32, 303), (25, 309), (16, 307), (8, 298), (0, 295), (-9, 301), (-17, 309), (-26, 306), (-33, 299), (-39.5, 300)], .75)]
RIVS = [(n, np.c_[(q := spline(np.c_[[p[0] for p in P], [p[1] * K for p in P]]))[:, 0], q[:, 1]], w) for n, P, w in RIVERS]
LAKES = [(-12, 131, 9.6, 5.6), (-18.5, 127, 5.5, 4.2), (-5.5, 136.5, 4.6, 4.0), (-9, 124.5, 4, 3)]
ISLES = [(-13.6, 133.2, 1.55), (-7.4, 129.6, .75)]
PONDS = [(6.2, 77, 2.1, 1.25), (9.6, 83.5, 1.3, .9), (3.8, 85, 1.0, .7), (5.5, 206.5, 2.6, 1.7), (30.5, 344, 2.2, 1.5), (6, 284, 2.3, 1.5)]
_W = None; WNX, WNS = 1024, 2304
def _water_raw(x, s):
    d = np.full(x.shape, 99., np.float32)
    for n, P, w in RIVS:
        for (x0, s0), (x1, s1) in zip(P, P[1:]):
            ux, us = x1 - x0, s1 - s0; L2 = ux * ux + us * us + 1e-9; ds = wrap(s - s0); dx = x - x0; t = np.clip((dx * ux + ds * us) / L2, 0, 1)
            d = np.minimum(d, np.hypot(dx - ux * t, ds - us * t) - w)
    nz = noise(x, s, 5.5, 5, 3) - .5; nw = noise(x, s, 11, 9, 2) - .5
    d = d + (nz * .55 + nw * .5) * (np.abs(d) < 6)
    lk = np.full(x.shape, 99., np.float32)
    for cx, a, rx, rs in LAKES:
        q = np.hypot((x - cx) / rx, wrap(s - a * K) / rs); lk = np.minimum(lk, (q - 1) * min(rx, rs))
    lk = lk + (nz * 2.4 + nw * 1.6); k = .9; h = np.clip(.5 + .5 * (lk - d) / k, 0, 1); d = lk * (1 - h) + d * h - k * h * (1 - h)
    for cx, a, r in ISLES: d = np.maximum(d, (r - np.hypot(x - cx, wrap(s - a * K) * 1.25)) + nz * .9)
    for cx, a, rx, rs in PONDS: q = np.hypot((x - cx) / rx, wrap(s - a * K) / rs); d = np.minimum(d, (q - 1) * min(rx, rs) + nz * .8)
    return d.astype(np.float32)
def _load():
    global _W
    if _W is not None: return _W
    f = os.path.join(TMP, 'water.npy'); src = os.path.getmtime(os.path.abspath(__file__))
    if os.path.exists(f) and os.path.getmtime(f) > src: _W = np.load(f); return _W
    xs = -42 + 84 * (np.arange(WNX) + .5) / WNX; ss = C * (np.arange(WNS) + .5) / WNS; _W = np.zeros((WNS, WNX), np.float32)
    for k in range(0, WNS, 256): X, S_ = np.meshgrid(xs, ss[k:k + 256]); _W[k:k + 256] = _water_raw(X, S_)
    np.save(f, _W); return _W
def samp(g, x, s):
    u = np.clip((x + 42) / 84 * WNX - .5, 0, WNX - 1.001); v = (s % C) / C * WNS - .5; i = np.floor(u).astype(int); j = np.floor(v).astype(int); fu = u - i; fv = v - j; j0 = j % WNS; j1 = (j + 1) % WNS
    return (g[j0, i] * (1 - fu) + g[j0, i + 1] * fu) * (1 - fv) + (g[j1, i] * (1 - fu) + g[j1, i + 1] * fu) * fv
def water(x, s): return samp(_load(), x, s)        # <0 = 水面

# ---------------------------------------------------------------- 主幹道與街區
RX = np.array([-37.3, -26.6, -12.8, .6, 14.4, 25.2, 37.3]); NR = 14; S0 = GK[0] * K
SB = np.array([14.4, 37, 66, 90.5, 115.5, 144.5, 168, 197, 219.5, 243.6, 271, 291.5, 320, 346, 374.4]) * K; SM = (SB[1:] + SB[:-1]) / 2; SW = np.diff(SB)       # 大道位置 / 街區中線 / 街區寬
def damp(x): return np.clip(1 - (np.abs(x) / 38) ** 5, 0, 1)
def warp(x, s):
    p = TAU * s / C; f = damp(x) * (1.0 * np.sin(3 * p + .7) + .8 * np.sin(5 * p + 2) + .25 * np.sin(11 * p)); g = 1.5 * np.sin(x * .085 + .4) + .6 * np.sin(x * .19 + 1)
    return x + f, s + g
def unwarp(X, S):
    x, s = X.copy(), S.copy()
    for _ in range(9): a, b = warp(x, s); x = x + (X - a); s = s + wrap(S - b)
    return x, s
TYPES = ['mid', 'cbd', 'bar', 'sub', 'old', 'park', 'forest', 'farm', 'sport', 'campus', 'indus']; TI = {k: i for i, k in enumerate(TYPES)}
GRID = [l.split() for l in """
sub sub farm bar sub forest
bar sub park mid mid sub
mid mid mid park campus bar
old old mid mid mid mid
mid park park cbd cbd mid
bar mid mid cbd sport mid
sub bar mid mid bar sub
forest sub farm park mid sub
indus bar mid mid indus forest
sub mid bar mid mid sub
sub forest mid park bar bar
mid mid cbd cbd mid old
bar farm mid sub mid park
sub bar sub mid bar sub""".strip().split('\n')]
ROT = {(3, 0): 24, (3, 1): -14, (11, 5): 21, (4, 4): 0, (6, 1): 18, (5, 1): -20, (2, 1): 14, (9, 1): 30, (1, 3): 45, (8, 2): 28, (12, 2): -22, (6, 2): 12, (13, 3): 38, (2, 0): -28, (0, 3): 16}   # 街廓轉向
BLK = dict(mid=(1.05, .86, .14), cbd=(1.0, .98, .18), bar=(1.45, .90, .12), sub=(1.50, .58, .10), old=(.74, .60, .09), park=(6, 6, 0), forest=(6, 6, 0), farm=(1.05, .72, .07), sport=(3.1, 3.25, .16), campus=(2.08, 1.86, .12), indus=(1.56, 1.3, .16))
_b = np.array([BLK[t] for t in TYPES]); _t = np.array([[TI[v] for v in r] for r in GRID]); _r = np.zeros((NR, 6)); 
for (j, i), v in ROT.items(): _r[j, i] = v
_wob = np.array([{'old': .20, 'sub': .26, 'campus': .12}.get(t, 0) for t in TYPES])
HEL = (-.95, 74.0)            # 螺旋大道：s = HEL[1] + HEL[0]*x
CORE = (6.05, 128.9)          # 市中心最高點
MAINW, RINGW, MIDW = .24, .19, .085       # 半寬
def cellxf(i, j):
    return (RX[i] + RX[i + 1]) / 2, SM[j]
def fields(x, s):
    """任意點 → 地圖屬性"""
    x = np.asarray(x, float); s = np.asarray(s, float); X, S = warp(x, s); S = (S - S0) % C + S0; j = np.clip(np.searchsorted(SB, S, 'right') - 1, 0, NR - 1); DS = SW[j]; i = np.clip(np.searchsorted(RX, X, 'right') - 1, 0, 5); out = (X < RX[0]) | (X > RX[-1])
    ty = _t[j, i]; dr = np.min(np.abs(X[..., None] - RX), -1) if X.size < 3e6 else np.minimum.reduce([np.abs(X - r) for r in RX]); dv = np.minimum(S - SB[j], SB[j + 1] - S)
    gw = noise(x, s, 8.5, 57, 2); ty = np.where((gw > .665) & (dr > RINGW + .1) & (dv > MAINW + .1) & np.isin(ty, [TI[k] for k in ('mid', 'bar', 'sub', 'old')]), TI['park'], ty)   # 不規則的鄰里大公園
    hl = np.abs(wrap(s - HEL[1] - HEL[0] * x)) / math.hypot(1, HEL[0]); hl = np.where(np.isin(ty, [TI['park'], TI['forest'], TI['sport']]), 9, hl)
    X0 = (RX[i] + RX[i + 1]) / 2; W = RX[i + 1] - RX[i]; px, py = X - X0, S - SM[j]
    # 街區內十字次幹道
    grid = ~np.isin(ty, [TI['park'], TI['forest'], TI['sport']]); dc = np.where(grid & (np.isin(ty, [TI['old']]) == 0), np.minimum(np.abs(px), np.abs(py)), 9)
    main = np.minimum(np.minimum(dv - MAINW, dr - RINGW), np.minimum(dc - MIDW, hl - .16))
    a = np.radians(_r[j, i]); c, q_ = np.cos(a), np.sin(a); p = px * c + py * q_; q = -px * q_ + py * c
    wb = _wob[ty]; sd = (j * 7 + i) * 1.7; p2 = p + wb * np.sin(q * 1.15 + sd) + wb * .5 * np.sin(q * 2.9 + sd * 2); q2 = q + wb * np.sin(p * .95 + sd * 3) + wb * .4 * np.sin(p * 2.3 + sd)
    bx, by, sw = _b[ty, 0], _b[ty, 1], _b[ty, 2]; al = _r[j, i] == 0; Wi = W - 2 * RINGW + sw; Di = DS - 2 * MAINW + sw; bx = np.where(al, Wi / (2 * np.round(Wi / bx / 2)), bx); by = np.where(al, Di / (2 * np.round(Di / by / 2)), by)
    m = np.floor(p2 / bx + 200).astype(int); n = np.floor(q2 / by + 200).astype(int)
    lp = (p2 / bx + 200 - m - .5) * bx; lq = (q2 / by + 200 - n - .5) * by
    de = np.minimum(bx / 2 - np.abs(lp), by / 2 - np.abs(lq)) - sw / 2
    return dict(X=X, S=S, i=i, j=j, ty=ty, main=main, ring=dr - RINGW, aven=dv - MAINW, coll=dc - MIDW, hel=hl - .16, lp=lp, lq=lq, m=m, n=n, de=de, bx=bx, by=by, sw=sw, w=water(x, s), out=out, cell=j * 6 + i, dr=dr, dv=dv, dc=dc, hl=hl)

def cell_blocks(j, i):
    """列出一個街區的所有街廓中心：回傳 (p2, q2, m, n, bx, by)"""
    t = _t[j, i]; W = RX[i + 1] - RX[i]; DS = SW[j]; bx, by, sw = _b[t]; al = _r[j, i] == 0
    if al: Wi = W - 2 * RINGW + sw; Di = DS - 2 * MAINW + sw; bx = Wi / (2 * round(Wi / bx / 2)); by = Di / (2 * round(Di / by / 2))
    ox = oy = 0; r = 10
    m = np.arange(int(200 - r / bx), int(201 + r / bx)); n = np.arange(int(200 - r / by), int(201 + r / by)); m, n = [v.ravel() for v in np.meshgrid(m, n, indexing='ij')]
    return (m + .5 - 200 - ox) * bx, (n + .5 - 200 - oy) * by, m, n, bx, by, sw, TYPES[t]
def to_world(j, i, p2, q2):
    """街區局部座標 → (x, s, 局部 p 軸在 (x,s) 平面的角度)"""
    wb = _wob[_t[j, i]]; sd = (j * 7 + i) * 1.7; a = math.radians(_r[j, i]); c, k = math.cos(a), math.sin(a); X0, S1 = cellxf(i, j)
    def f(p2, q2):
        p, q = p2.copy(), q2.copy()
        for _ in range(12): p = p2 - wb * np.sin(q * 1.15 + sd) - wb * .5 * np.sin(q * 2.9 + sd * 2); q = q2 - wb * np.sin(p * .95 + sd * 3) - wb * .4 * np.sin(p * 2.3 + sd)
        return unwarp(X0 + p * c - q * k, S1 + p * k + q * c)
    x, s = f(p2, q2); x1, s1 = f(p2 + .1, q2); x2, s2 = f(p2, q2 + .1)
    a1 = np.arctan2(wrap(s1 - s), x1 - x); a2 = np.arctan2(wrap(s2 - s), x2 - x) - math.pi / 2; d = (a2 - a1 + math.pi) % TAU - math.pi
    return x, s, a1 + d / 2

def height(x, s, F=None):
    """地形起伏 (單位)：公園、森林有丘陵；河床下凹"""
    F = F or fields(x, s); ty = F['ty']; e = np.minimum(np.minimum(F['ring'], F['aven']), F['w'] - .25); amp = np.where(ty == TI['forest'], 1.35, np.where(ty == TI['park'], .62, 0.))
    h = amp * sm(.15, 3.2, e) * (.25 + 1.1 * noise(x, s, 5, 31, 2)); isl = (F['w'] > 0) & (np.abs(x + 11) < 6) & (np.abs(wrap(s - 132 * K)) < 4); h = np.where(isl, .28 * sm(0, 1, F['w']), h)
    return np.where(F['w'] < 0, -.10 * sm(0, .35, -F['w']), h)
def treemask(x, s, F=None):
    """0..1 樹木密度"""
    F = F or fields(x, s); ty = F['ty']; n = noise(x, s, 2.4, 44, 3); n2 = noise(x, s, .9, 45, 2); d = np.zeros(np.shape(x))
    d = np.where(ty == TI['forest'], sm(.30, .5, n) * .9 + .1, d); d = np.where(ty == TI['park'], sm(.47, .60, n), d)
    d = np.where((F['w'] > .34) & (F['w'] < .95) & (ty != TI['cbd']) & (ty != TI['farm']), np.maximum(d, sm(.40, .55, n2)), d); d = np.where(path(x, s, F) < .05, 0, d)
    isl = (F['w'] > .15) & (np.abs(x + 11) < 6) & (np.abs(wrap(s - 132 * K)) < 4); d = np.where(isl, sm(.35, .5, n), d)
    return np.where((F['w'] < .12) | (np.minimum(F['ring'], F['aven']) < .06) | F['out'], 0, d)
def path(x, s, F):
    """公園步道的距離 (近似)"""
    n1 = noise(x, s, 6.5, 71, 1); n2 = noise(x, s, 5.2, 72, 1); d = np.minimum(np.abs(n1 - .5) * 9, np.minimum(np.abs(n2 - .46) * 8, np.abs(n1 - .7) * 9)); d = np.minimum(d, np.abs(F['w'] - .22)); return d

# ---------------------------------------------------------------- 建築配置
# 原型：名稱 → (part, 佔地寬 p, 佔地深 q)
PROTO = dict(twA=('downtown', .74, .74), twB=('downtown', .66, .66), twC=('downtown', .74, .62), twD=('downtown', .72, .72), twE=('downtown', .74, .60), ofA=('downtown', .38, .36), ofB=('downtown', .80, .32),
             ctA=('housing', .95, .74), ctB=('housing', .95, .74), ctC=('housing', .95, .74), ctD=('housing', .95, .74), brA=('housing', .64, .15), brB=('housing', .52, .17), ptA=('housing', .26, .26),
             hsA=('oldtown', .70, .45), hsB=('oldtown', .70, .45), odA=('oldtown', .66, .52), odB=('oldtown', .66, .52), odC=('oldtown', .66, .52),
             cpA=('campus', 1.30, 1.0), cpB=('campus', 1.1, 1.0), scA=('campus', .95, .74), inA=('works', 1.28, 1.0), inB=('works', 1.28, 1.0), ghA=('works', .72, .15))
CORE2 = (4.0, 311.5)
LANDMARK = [(CORE[0], CORE[1], 1.0)]      # 曙光塔、音樂廳 (湖岸)
def place():
    """回傳 {原型: dict(x,s,rot,sc(N,3))}"""
    out = {k: [] for k in PROTO}
    for j in range(NR):
        for i in range(6):
            P, Q, m, n, bx, by, sw, t = cell_blocks(j, i); cid = j * 6 + i
            if t in ('park', 'forest', 'sport'): continue
            H = lambda k: hsh(np.full(m.shape, cid), m, n, np.full(m.shape, k))
            h, h1, h2, h3 = H(1), H(2), H(3), H(4); iw, ih = bx - sw, by - sw; x, s, _ = to_world(j, i, P, Q); tone = hsh(np.array([cid * 13 + 5]))[0]
            d1 = np.hypot(x - CORE[0], wrap(s - CORE[1] * K)); d2 = np.hypot(x - CORE2[0], wrap(s - CORE2[1] * K)) * 1.25; dd = np.minimum(d1, d2 + 1.2)
            def put(name, sel, dp=0., dq=0., rot=0, sc=(1, 1, 1)):
                sel = np.asarray(sel) & np.ones(len(m), bool)
                acc = np.zeros(len(m), bool)
                if not sel.any(): return acc
                pp = (P + dp)[sel]; qq = (Q + dq)[sel]; X, S_, A = to_world(j, i, pp, qq); A = A + np.broadcast_to(rot, m.shape)[sel]; sc = np.stack([np.broadcast_to(v, m.shape)[sel] for v in sc], 1).astype(float); w, d = PROTO[name][1:]; w = w * sc[:, 0] / 2 + .015; d = d * sc[:, 1] / 2 + .015
                ok = (np.abs(X) < 37.1); ca, sa = np.cos(A), np.sin(A)
                for u, v in ((0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    F = fields(X + u * w * ca - v * d * sa, S_ + u * w * sa + v * d * ca); ok &= (F['main'] > .004) & (F['w'] > .30) & (F['cell'] == cid) & ~F['out'] & (F['ty'] == TI[t])
                for lx, la, lr in LANDMARK: ok &= np.hypot(X - lx, wrap(S_ - la * K)) > lr + .3
                e = ((S_ / K - GK[0]) % 360); e = np.minimum(np.minimum(e, 360 - e), np.abs(e - (GK[1] - GK[0]))) * K; ok &= e > np.maximum(w, d) + .03
                out[name].append(np.c_[X, S_, A, sc][ok]); acc[np.where(sel)[0][ok]] = True; return acc
            jig = lambda q, a: 1 + a * (q - .5) * 2
            if t == 'cbd':
                hf = np.exp(-(dd / 5.2) ** 2); gone = np.zeros(len(m), bool); near = (h > .05) & (dd < 4.4); mid_ = (h > .05) & (dd >= 4.4) & (dd < 9.5); fx, fy = (iw - .075) / .74, (ih - .075) / .74
                for k, nm in enumerate(('twA', 'twB', 'twC', 'twD', 'twE')):
                    gone |= put(nm, near & (np.floor(h1 * 5) == k), rot=np.pi / 2 * (hsh(np.array([cid, k]))[0] > .5) * 0, sc=(fx, fy, (.62 + .72 * hf) * jig(h3, .20)))
                    gone |= put(nm, mid_ & (h2 < .55) & (np.floor(h1 * 5) == k), sc=(fx, fy, (.30 + .62 * hf) * jig(h3, .30)))
                r = mid_ & (h2 >= .55); gx = (iw - .08) / .80; gone |= put('ofB', r & (h3 < .5), 0, -ih * .235, sc=(gx, .95, .9 + 1.0 * h1)); gone |= put('ofB', r & (h3 < .5), 0, ih * .235, sc=(gx, .95, .8 + 1.1 * h2))
                for a_, b_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)): gone |= put('ofA', r & (h3 >= .5) & (hsh(m, n, m * 0 + a_ + 3 * b_ + 9) < .85), a_ * iw * .235, b_ * ih * .235, sc=(.88, .92, .55 + 1.1 * hsh(n, m, m * 0 + a_ + 5 * b_ + 9)))
                f = (h > .05) & (dd >= 9.5); sx, sy = (iw - .075) / .95, (ih - .075) / .74
                for k, nm in enumerate(('ctC', 'ctA', 'ctD', 'ctB')): gone |= put(nm, f & (h1 < .84) & (np.floor(h1 / .21) == k), rot=np.pi * (h2 > .5), sc=(sx, sy, 1.1 + .5 * h3))
                for k, nm in enumerate(('twC', 'twE')): gone |= put(nm, f & (h1 >= .84) & (h2 < .8) & (np.floor(h3 * 2) == k), sc=(fx, fy, .26 + .14 * h2))
                miss = ~gone & (h > .03)                               # 被大道切到的畸零地：改放小棟
                for a_ in (-1, 1):
                    for b_ in (-1, 1): q = hsh(n, m, m * 0 + a_ + 5 * b_ + 9); put('ofA', miss & (q < .6), a_ * iw * .24, b_ * ih * .24, sc=(.80, .84, .45 + .9 * h2 * q)); put('ptA', miss & (q >= .6), a_ * iw * .24, b_ * ih * .24, sc=(1.05, 1.05, .6 + .7 * h3))
            elif t == 'mid':
                b = h > .09; sx, sy = (iw - .075) / .95, (ih - .075) / .74; w = [.42, .2, .2, .18]; w = np.roll(w, int(tone * 4)); e = np.cumsum(w); q = h1 / .86
                gone = np.zeros(len(m), bool)
                for k, nm in enumerate(('ctA', 'ctB', 'ctC', 'ctD')): gone |= put(nm, b & (h1 < .86) & (q < e[k]) & (q >= (e[k - 1] if k else 0)), rot=np.pi * (h2 > .5), sc=(sx, sy, .85 + .5 * h3))
                miss = b & (h1 < .86) & ~gone
                for a_ in (-1, 1):
                    for b_ in (-1, 1): put('ptA', miss, a_ * iw * .30, b_ * ih * .27, sc=(1.1, 1, .45 + .5 * hsh(m, n, m * 0 + a_ + 3 * b_ + 9)))
                r = b & (h1 >= .86) & (h1 < .955); put('brA', r, 0, -ih * .33, sc=(1.4, 1, .9 + .3 * h2)); put('brA', r, 0, ih * .33, sc=(1.4, 1, .8 + .4 * h3)); put('ptA', r & (h2 > .4), 0, 0, sc=(1, 1, .8 + .5 * h3))
                put('scA', b & (h1 >= .955), sc=(sx, sy, 1))
            elif t == 'bar':
                b = h > .10; nm = 'brA' if tone < .55 else 'brB'; k = 1.0 if nm == 'brA' else 1.18; z = b & (h1 < .82)
                for a_ in (-1, 1):
                    for b_ in (-1, 1): put(nm, z & (hsh(m, n, m * 0 + a_ + 3 * b_ + 9) < .9), a_ * iw / 4, b_ * ih * .31, sc=(k * .98, 1, .65 + .7 * hsh(n, m, m * 0 + a_ * 2 + b_ + 9)))
                r = b & (h1 >= .82); z = z & (x > 99)
                for a_ in (-1, 0, 1): put('ptA', r, a_ * iw * .33, (a_ % 2) * .2 - .1, sc=(1, 1, .8 + .6 * hsh(m, n, m * 0 + a_ + 5)))
            elif t == 'sub':
                for a_ in (-1, 1): g = hsh(m, n, m * 0 + a_ + 5); put('hsA', (g > .08) & (g < .55), a_ * iw / 4, 0, rot=np.pi * (h2 > .5)); put('hsB', g >= .55, a_ * iw / 4, 0, rot=np.pi * (h3 > .5))
            elif t == 'old':
                b = h > .05
                for k, nm in enumerate(('odA', 'odB', 'odC')): put(nm, b & (np.floor(h1 * 3) == k), rot=np.pi * (h2 > .5), sc=(iw / .69, ih / .55, .85 + .4 * h3))
            elif t == 'campus':
                put('cpA', (h > .30) & (h1 < .6), sc=(1.25, 1.35, 1)); put('cpB', (h > .30) & (h1 >= .6), sc=(1.3, 1.3, 1))
            elif t == 'indus':
                put('inA', (h > .08) & (h1 < .5)); put('inB', (h > .08) & (h1 >= .5))
            elif t == 'farm':
                for a_ in (-1, 0, 1): put('ghA', h < .10, 0, a_ * .2)
    return {k: (np.concatenate(v) if v else np.zeros((0, 6))) for k, v in out.items()}

def scatter_trees(seed=3):
    """回傳 dict：forest 樹叢、single 單株 (x,s)"""
    rng = np.random.default_rng(seed); g = .46; nx, ns = int(76 / g), int(C / g); X, S = np.meshgrid(-38 + 76 * (np.arange(nx) + .5) / nx, C * (np.arange(ns) + .5) / ns); X = (X + rng.uniform(-.2, .2, X.shape)).ravel(); S = (S + rng.uniform(-.2, .2, S.shape)).ravel()
    F = fields(X, S); d = treemask(X, S, F); k = rng.random(len(X)) < d * .92; big = np.c_[X, S][k & (d > .55)]; sm_ = np.c_[X, S][k & (d <= .55)]
    # 行道樹：沿大道與環路兩側
    T_ = []
    for r in RX[1:-1]:
        v = np.arange(0, C, .42)
        for o in (-1, 1): T_.append(np.c_[np.full(len(v), r + o * (RINGW + .075)), v])
    st = np.vstack(T_); x1, s1 = unwarp(st[:, 0], st[:, 1]); st = np.c_[x1, s1]; T_ = []
    for k_ in range(NR):
        v = np.arange(-37, 37, .42)
        for o in (-1, 1): T_.append(np.c_[v, np.full(len(v), SB[k_] + o * (MAINW + .075))])
    a = np.vstack(T_); x1, s1 = unwarp(a[:, 0], a[:, 1]); st = np.vstack([st, np.c_[x1, s1]]); F = fields(st[:, 0], st[:, 1]); ok = (F['w'] > .15) & (np.abs(st[:, 0]) < 37.2) & (F['hel'] > .03) & (np.minimum(F['ring'], F['aven']) > .03) & (F['coll'] > .03); st = st[ok]
    # 住宅區庭院樹
    n = 60000; X = rng.uniform(-37, 37, n); S = rng.uniform(0, C, n); F = fields(X, S); ty = F['ty']; q = np.isin(ty, [TI['sub'], TI['bar'], TI['campus']]) & (F['de'] > .02) & (F['main'] > .05) & (F['w'] > .2) & ~F['out']
    q &= ((ty == TI['bar']) & (np.abs(np.abs(F['lq']) - .30) > .13)) | ((ty == TI['sub']) & (np.abs(F['lp']) < .035)) | ((ty == TI['sub']) & (F['de'] < .035)) | ((ty == TI['campus']) & (F['de'] < .14)); y = np.c_[X, S][q]
    return dict(big=big, small=sm_, street=st, yard=y[:7000])
