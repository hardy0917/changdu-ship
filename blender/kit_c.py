"""kit_c — M07 / D07 / M08 / D08 共用的造型工具（船殼放樣、平面裝甲板、船隻原型）。只被這四個檔案使用。"""
import math
import numpy as np
from shiplib import Builder, T, R, Sc, xf, polar, frame, TAU


# ------------------------------------------------------------ 座標系
def cols(x, y, z, o=(0, 0, 0)):
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z; m[:3, 3] = o; return m

YZ = cols((0, 1, 0), (0, 0, 1), (1, 0, 0))                # 局部 XY → (y,z)，局部 Z → +x
XZ = cols((1, 0, 0), (0, 0, 1), (0, -1, 0))               # 局部 XY → (x,z)，局部 Z → -y (朝鏡頭)
def face(name, d):
    """方艙外表面座標系：局部 XY 為牆面、+Z 朝外，d=牆面距離"""
    return {'top': T(0, 0, d), 'bottom': cols((1, 0, 0), (0, -1, 0), (0, 0, -1), (0, 0, -d)), 'front': cols((1, 0, 0), (0, 0, 1), (0, -1, 0), (0, -d, 0)),
            'back': cols((-1, 0, 0), (0, 0, 1), (0, 1, 0), (0, d, 0)), 'px': cols((0, 1, 0), (0, 0, 1), (1, 0, 0), (d, 0, 0)), 'nx': cols((0, -1, 0), (0, 0, 1), (-1, 0, 0), (-d, 0, 0))}[name]


def xprism(b, poly_yz, x0, x1, mat, bevel=0.):
    with b.at(T(x0, 0, 0) @ YZ): b.prism(poly_yz, x1 - x0, mat, bevel)


def yprism(b, poly_xz, y0, y1, mat, bevel=0.):
    """(x,z) 多邊形沿 y 拉伸 (y1<y0 朝鏡頭側長)"""
    with b.at(T(0, max(y0, y1), 0) @ XZ): b.prism(poly_xz, abs(y1 - y0), mat, bevel)


# ------------------------------------------------------------ 平面裝甲板
def mondrian(x0, y0, x1, y1, lo, hi, rng, out=None):
    out = [] if out is None else out; w, h = x1 - x0, y1 - y0
    if w <= 1e-6 or h <= 1e-6: return out
    if (w > hi or h > hi) or (max(w, h) > 2 * lo and rng.random() < .35):
        if w * rng.uniform(.8, 1.25) >= h: s = x0 + w * rng.choice([.33, .5, .5, .67]); mondrian(x0, y0, s, y1, lo, hi, rng, out); mondrian(s, y0, x1, y1, lo, hi, rng, out)
        else: s = y0 + h * rng.choice([.33, .5, .5, .67]); mondrian(x0, y0, x1, s, lo, hi, rng, out); mondrian(x0, s, x1, y1, lo, hi, rng, out)
    else: out.append((x0, y0, x1, y1))
    return out


def minus(rect, holes):
    """矩形扣掉矩形洞 → 剩餘矩形"""
    R_ = [rect]
    for a, c, d, e in holes:
        N = []
        for x0, y0, x1, y1 in R_:
            if a >= x1 or d <= x0 or c >= y1 or e <= y0: N.append((x0, y0, x1, y1)); continue
            xa, xb = max(x0, a), min(x1, d)
            if a > x0: N.append((x0, y0, a, y1))
            if d < x1: N.append((d, y0, x1, y1))
            if c > y0: N.append((xa, y0, xb, c))
            if e < y1: N.append((xa, e, xb, y1))
        R_ = N
    return R_


def tiles(b, rects, h=.3, gap=.08, bevel=.06, mats=('hull_white',), rng=None, jitter=.3, z=0.):
    """一批矩形裝甲片 (局部 XY 面，往 +Z 凸)"""
    rng = rng or np.random.default_rng(0); Q = np.array(rects, float)
    if len(Q) == 0: return
    k = rng.integers(len(mats), size=len(Q)); hh = h * (1 + jitter * rng.uniform(-1, 1, len(Q)))
    F0 = np.array([[8, 9, 10, 11], [4, 5, 9, 8], [5, 6, 10, 9], [6, 7, 11, 10], [7, 4, 8, 11], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    for mi, m in enumerate(mats):
        s = k == mi
        if not s.any(): continue
        q = Q[s]; H = hh[s]; g = gap / 2; bv = np.minimum(bevel, .4 * np.minimum(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])); V = []
        for ins, zz in ((g, np.zeros(len(q)) + z), (g, z + np.maximum(H - bv, .3 * H)), (g + bv, z + H)):
            x0, y0, x1, y1 = q[:, 0] + ins, q[:, 1] + ins, q[:, 2] - ins, q[:, 3] - ins
            for X, Y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): V.append(np.stack([X, Y, zz], 1))
        V = np.stack(V, 1); b.mesh(V.reshape(-1, 3), (F0[None] + np.arange(len(q))[:, None, None] * 12).reshape(-1, 4), m)


def wall(b, rect, holes=(), lo=1.2, hi=4., h=.3, gap=.08, mats=('hull_white',), seed=0, bevel=.06, jitter=.35, z=0.):
    rng = np.random.default_rng(seed); out = []
    for r in minus(rect, holes): mondrian(*r, lo, hi, rng, out)
    tiles(b, out, h, gap, bevel, mats, rng, jitter, z); return out


# ------------------------------------------------------------ 放樣
def _pchip(x, Y, q):
    """單調三次插值：x (n,), Y (n,...), q (m,) → (m,...)"""
    x = np.asarray(x, float); q = np.clip(q, x[0], x[-1]); h = np.diff(x); sh = (-1,) + (1,) * (Y.ndim - 1); d = np.diff(Y, axis=0) / h.reshape(sh); M = np.zeros_like(Y)
    if len(x) > 2:
        a, b = d[:-1], d[1:]; w1 = (2 * h[1:] + h[:-1]).reshape(sh); w2 = (h[1:] + 2 * h[:-1]).reshape(sh)
        with np.errstate(divide='ignore', invalid='ignore'): m = (w1 + w2) / (w1 / a + w2 / b)
        M[1:-1] = np.where(a * b > 0, m, 0)
    M[0], M[-1] = d[0], d[-1]
    i = np.clip(np.searchsorted(x, q, side='right') - 1, 0, len(x) - 2); H = h[i].reshape(sh); t = ((q - x[i]) / h[i]).reshape(sh)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * H * M[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * H * M[i + 1]


def superel(hw, zt, zb, zc=0., n=3., k=48, nb=None):
    """超橢圓斷面，由正上方開始往 +y 繞一圈，等弧長取樣 (k,2)"""
    t = np.linspace(0, TAU, 1441); c, s = np.cos(t), np.sin(t); nn = np.where(c >= 0, n, nb or n)
    y = hw * np.sign(s) * np.abs(s) ** (2 / nn); z = zc + np.where(c >= 0, zt, zb) * np.sign(c) * np.abs(c) ** (2 / nn)
    L = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(z)))]; q = np.linspace(0, L[-1], k + 1)[:-1]; return np.stack([np.interp(q, L, y), np.interp(q, L, z)], 1)


class Loft:
    """沿 X 放樣的船殼。secs = [(x, (k,2) 的 (y,z) 斷面), ...]；v 參數 0..1 由正上方往 +y 繞 (0.25=+y 側、0.5=底、0.75=-y 鏡頭側)"""

    def __init__(s, secs): s.X = np.array([q[0] for q in secs], float); s.S = np.stack([np.asarray(q[1], float) for q in secs]); s.k = s.S.shape[1]; s.x0, s.x1 = s.X[0], s.X[-1]

    @staticmethod
    def ell(st, k=48):
        """st = [(x, hw, zt, zb, zc, n[, nb])...]"""
        return Loft([(q[0], superel(*q[1:6], k=k, nb=q[6] if len(q) > 6 else None)) for q in st])

    def pt(s, x, v):
        x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); sh = x.shape; x, v = x.ravel(), v.ravel(); u, inv = np.unique(x, return_inverse=True); C = _pchip(s.X, s.S, u); f = (v % 1.) * s.k; i = np.floor(f).astype(int) % s.k; t = (f - np.floor(f))[:, None]
        q = C[inv, i] * (1 - t) + C[inv, (i + 1) % s.k] * t; return np.c_[x, q].reshape(*sh, 3)

    def nrm(s, x, v, e=1e-3):
        x = np.asarray(x, float); L = s.x1 - s.x0; a = s.pt(np.clip(x + e * L, s.x0, s.x1), v) - s.pt(np.clip(x - e * L, s.x0, s.x1), v); c = s.pt(x, np.asarray(v) + .012) - s.pt(x, np.asarray(v) - .012); n = np.cross(a, c); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)

    def skin(s, b, x0=None, x1=None, v0=0., v1=1., nx=24, nv=48, mat='hull_white', off=0., thick=0., inner=None, smooth=True, xs=None):
        """外皮；thick>0 → 有厚度的殼，切邊自動封口"""
        X = np.linspace(s.x0 if x0 is None else x0, s.x1 if x1 is None else x1, nx + 1) if xs is None else np.asarray(xs, float); nx = len(X) - 1; V = np.linspace(v0, v1, nv + 1); gx, gv = np.meshgrid(X, V, indexing='ij')
        P = s.pt(gx, gv); N = s.nrm(gx, gv); full = abs(v1 - v0) > .9999; i, j = np.meshgrid(np.arange(nx), np.arange(nv), indexing='ij'); i, j = i.ravel(), j.ravel(); w = nv + 1; f = np.stack([i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1], 1)
        A = P + N * off; b.mesh(A.reshape(-1, 3), f, mat, smooth)
        if thick > 0:
            B = P + N * (off - thick); b.mesh(B.reshape(-1, 3), f[:, ::-1], inner or mat, smooth)
            E = [(A[0], B[0], 0), (A[-1], B[-1], 1)] + ([] if full else [(A[:, 0], B[:, 0], 1), (A[:, -1], B[:, -1], 0)])
            for p, q, fl in E: n = len(p); k = np.arange(n - 1); ff = np.stack([k, k + 1, k + 1 + n, k + n], 1); b.mesh(np.r_[p, q], ff[:, ::-1] if fl else ff, mat)

    def cap(s, b, x, mat='hull_dark', off=0., end=1):
        V = np.arange(48) / 48; P = s.pt(np.full(48, float(x)), V); c = P.mean(0); P = c + (P - c) * (1 + off); f = np.stack([np.full(48, 48), np.arange(48), (np.arange(48) + 1) % 48], 1); b.mesh(np.r_[P, c[None]], f if end < 0 else f[:, ::-1], mat)

    def plates(s, b, xe, ve, t=.05, gap=.04, mats=('hull_white',), keep=None, sub=(2, 2), seed=0, bevel=None, jitter=.3, base=0.):
        """xe / ve = 板邊界列表；keep(xc,vc,rng)->bool 決定裝不裝這片 (用來做「正在鋪殼」)"""
        rng = np.random.default_rng(seed); bv = t * .5 if bevel is None else bevel
        for i in range(len(xe) - 1):
            per = np.linalg.norm(np.diff(s.pt(np.full(65, (xe[i] + xe[i + 1]) / 2), np.linspace(0, 1, 65)), axis=0), axis=1).sum() + 1e-9
            for j in range(len(ve) - 1):
                if keep is not None and not keep((xe[i] + xe[i + 1]) / 2, ((ve[j] + ve[j + 1]) / 2) % 1, rng): continue
                m = mats[rng.integers(len(mats))]; h = t * (1 + jitter * rng.uniform(-1, 1)); su, sv = sub; g = gap / 2; gv = g / per; L = []
                for (ix, iv, hh) in ((g, gv, 0.), (g, gv, h - bv), (g + bv, gv + bv / per, h)):
                    X = np.linspace(xe[i] + ix, xe[i + 1] - ix, su + 1); W = np.linspace(ve[j] + iv, ve[j + 1] - iv, sv + 1); a, c = np.meshgrid(X, W, indexing='ij'); L.append((s.pt(a, c) + s.nrm(a, c) * (base + hh)).reshape(-1, 3))
                n = (su + 1) * (sv + 1); w = sv + 1; a, c = np.meshgrid(np.arange(su), np.arange(sv), indexing='ij'); a, c = a.ravel(), c.ravel(); F = [2 * n + np.stack([a * w + c, (a + 1) * w + c, (a + 1) * w + c + 1, a * w + c + 1], 1)]
                rim = [k * w for k in range(su + 1)] + [su * w + k for k in range(1, sv + 1)] + [k * w + sv for k in range(su - 1, -1, -1)] + [k for k in range(sv - 1, 0, -1)]; rim = np.array(rim); r2 = np.roll(rim, -1)
                for l in (0, 1): F.append(np.stack([l * n + rim, l * n + r2, (l + 1) * n + r2, (l + 1) * n + rim], 1))
                b.mesh(np.concatenate(L), np.concatenate(F), m)

    def rib(s, b, x, v0=0., v1=1., nv=40, depth=.2, w=.08, mat='frame', off=0.):
        """環肋：貼著殼內側的方形斷面圈"""
        V = np.linspace(v0, v1, nv + 1); X = np.full(nv + 1, float(x)); P = s.pt(X, V); N = s.nrm(X, V); N[:, 0] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True); h = np.array([w / 2, 0, 0]); A = [P + N * off - h, P + N * off + h, P + N * (off - depth) + h, P + N * (off - depth) - h]; n = nv + 1; V_ = np.concatenate(A); k = np.arange(nv); F = [np.stack([l * n + k, ((l + 1) % 4) * n + k, ((l + 1) % 4) * n + k + 1, l * n + k + 1], 1) for l in range(4)]; b.mesh(V_, np.concatenate(F), mat)
        if abs(v1 - v0) < .9999: b.mesh(V_, np.array([[0, 3 * n, 2 * n, n], [n - 1, 2 * n - 1, 3 * n - 1, 4 * n - 1]]), mat)

    def stringer(s, b, v, x0, x1, n=16, depth=.12, w=.06, mat='frame', off=0.):
        X = np.linspace(x0, x1, n + 1); P = s.pt(X, np.full(n + 1, v)); N = s.nrm(X, np.full(n + 1, v)); t = np.cross(np.gradient(P, axis=0), N); t /= np.linalg.norm(t, axis=1, keepdims=True); a = P + N * off; c = P + N * (off - depth); m = n + 1; V = np.concatenate([a - t * w / 2, a + t * w / 2, c + t * w / 2, c - t * w / 2]); k = np.arange(n); F = [np.stack([l * m + k, l * m + k + 1, ((l + 1) % 4) * m + k + 1, ((l + 1) % 4) * m + k], 1) for l in range(4)]; b.mesh(V, np.concatenate(F), mat)
        b.mesh(V, np.array([[0, m, 2 * m, 3 * m], [m - 1, 4 * m - 1, 3 * m - 1, 2 * m - 1]]), mat)

    def slab(s, b, z, x0, x1, t=.05, n=16, inset=.05, mat='floor'):
        """殼內水平樓板：依斷面寬度裁形"""
        X = np.linspace(x0, x1, n + 1); C = _pchip(s.X, s.S, X); L = []; U = []
        for c in C:
            y, zz = c[:, 0], c[:, 1]; ys = []
            for i in range(s.k):
                a, d = zz[i], zz[(i + 1) % s.k]
                if (a - z) * (d - z) < 0: q = (z - a) / (d - a); ys.append(y[i] * (1 - q) + y[(i + 1) % s.k] * q)
            w = (min(ys), max(ys)) if len(ys) >= 2 else (0, 0); L.append(min(0, w[0] + inset)); U.append(max(0, w[1] - inset))
        poly = [(x, l) for x, l in zip(X, L)] + [(x, u) for x, u in zip(X[::-1], U[::-1])]
        A = np.array(poly); m = len(A); V = np.r_[np.c_[A, np.full(m, z)], np.c_[A, np.full(m, z - t)]]; k = np.arange(n); f = np.stack([k, k + 1, m - 2 - k, m - 1 - k], 1); r = np.arange(m); r2 = (r + 1) % m
        b.mesh(V, [f, f[:, ::-1] + m, np.stack([r + m, r2 + m, r2, r], 1)], mat)


# ------------------------------------------------------------ 小零件
def bell(b, x, r, L, y=0, z=0, seg=24, mat='hull_dark', glow=None, ring='steel'):
    """火箭噴嘴：喉部在 x，往 -x 張開"""
    with b.at(T(x, y, z)):
        lo = seg < 14; nq = 4 if lo else 9; q = np.linspace(0, 1, nq); P = np.stack([-L * q, r * (.32 + .68 * q ** .6)], 1); W = P[::-1]
        b.lathe(W, seg=seg, mat=mat); b.lathe(P - np.c_[np.zeros(nq), np.full(nq, r * .05)], seg=seg, mat='ceramic_black')
        if lo: b.tube(r * 1.06, r * .95, -L, -L * .9, seg=seg, mat=ring)
        else: b.lathe([(-L, r * .95), (-L, r)], seg=seg, mat=ring); b.torus(r * 1.0, r * .06, -L * .97, seg=seg, tube=6, mat=ring); b.torus(r * .78, r * .05, -L * .42, seg=seg, tube=6, mat=ring)
        b.cyl(r * .5, -.02 * L, L * .35, seg, ring if lo else 'steel', r * .08)
        if glow: b.cyl(r * .3, -.06 * L, -.03 * L, seg, glow)


def digits(b, txt, h, mat, t=.1, w=None):
    """七段式編號 (局部 XY 面，左下為原點，往 +Z 凸)"""
    w = w or h * .5; s = h * .13; G = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abfgcd', 'M': 'efabcm', '-': 'g'}
    for i, c in enumerate(txt):
        o = i * w * 1.45
        for g in G[c]:
            x, y, a, d = dict(a=(0, h - s, w, s), g=(0, h / 2 - s / 2, w, s), d=(0, 0, w, s), b=(w - s, h / 2, s, h / 2), c=(w - s, 0, s, h / 2), f=(0, h / 2, s, h / 2), e=(0, 0, s, h / 2), m=(w / 2 - s / 2, h * .45, s, h * .5))[g]
            b.box((a, d, t), (o + x + a / 2, y + d / 2, t / 2), mat)


def robot_arm(b, base=(0, 0, 0), h=1., yaw=0, pose=(35, 70, 40), mats=('accent', 'frame_dark'), seg=10, tool=None):
    """六軸機械臂。h=總臂長，pose=(大臂,小臂,腕) 俯仰角度。回傳末端世界座標"""
    m0, m1 = mats; u = h
    with b.at(T(*base), R('z', yaw)):
        with b.at(R('y', -90)): b.cyl(.16 * u, 0, .08 * u, seg, m1, .02 * u); b.cyl(.12 * u, .08 * u, .2 * u, seg, m0, .02 * u)
        M = T(0, 0, .22 * u) @ R('y', pose[0])
        with b.at(M):
            with b.at(R('z', 90)): b.cyl(.09 * u, -.1 * u, .1 * u, seg, m1, .01 * u)
            b.box((.12 * u, .13 * u, .46 * u), (0, 0, .23 * u), m0, .03 * u)
        M = M @ T(0, 0, .46 * u) @ R('y', pose[1])
        with b.at(M):
            with b.at(R('z', 90)): b.cyl(.075 * u, -.09 * u, .09 * u, seg, m1, .01 * u)
            b.box((.085 * u, .1 * u, .4 * u), (0, 0, .2 * u), m0, .02 * u)
        M = M @ T(0, 0, .4 * u) @ R('y', pose[2])
        with b.at(M):
            with b.at(R('z', 90)): b.cyl(.05 * u, -.06 * u, .06 * u, seg, m1, .01 * u)
            b.rod((0, 0, 0), (0, 0, .13 * u), .035 * u, seg, m1); b.rod((0, 0, .13 * u), (0, 0, .2 * u), .018 * u, 6, 'steel')
            if tool: b.sphere(.03 * u, (0, 0, .21 * u), 8, tool)
        end = b.M @ M @ np.array([0, 0, .21 * u, 1.])
    return end[:3]


# ------------------------------------------------------------ 船隻原型
LANDER = [(-22, 4.1, 3.0, 1.7, 0, 3.0, 5), (-20, 4.5, 3.3, 1.9, 0, 3.0, 5), (-14, 4.9, 3.7, 2.0, 0, 2.8, 5), (-4, 4.9, 3.9, 2.0, 0, 2.7, 5), (6, 4.5, 3.7, 1.9, 0, 2.5, 4.5), (12, 3.9, 3.2, 1.7, 0, 2.3, 4), (17, 2.9, 2.3, 1.35, -.05, 2.2, 3.2), (20.6, 1.6, 1.15, .8, -.2, 2.1, 2.5), (22.3, .55, .35, .35, -.35, 2, 2), (22.6, .05, .04, .04, -.36, 2, 2)]


def lander_mini(k=.01, mats=('hull_white', 'hull_grey', 'accent')):
    """D07 登陸艇的低模版 (約 45 m)；k = 每公尺幾單位"""
    b = Builder(); L = Loft.ell(LANDER, 24); W, G, A = mats
    with b.at(Sc(k)):
        L.skin(b, nx=9, nv=16, v0=-.32, v1=.32, mat=W, xs=[-22, -20, -14, -4, 6, 12, 17, 20.6, 22.3, 22.6]); L.skin(b, nv=8, v0=.32, v1=.68, mat='ceramic_black', xs=[-22, -20, -14, -4, 6, 12, 17, 20.6, 22.3, 22.6]); L.cap(b, -22, 'hull_dark', end=-1)
        for s in (-1, 1):
            w = [(-19, 4.4 * s), (2, 4.3 * s), (-8, 10.5 * s), (-15, 14 * s), (-19, 14 * s)]
            with b.at(T(0, 0, -1.3)): b.prism(w, .7, G)
            with b.at(T(0, 14 * s, -1.0), R('x', 90 - 14 * s)): b.prism([(-20, 0), (-14.5, 0), (-18, 5), (-20.5, 5)], .5, A)
            bell(b, -21.8, 1.5, 3.2, s * 1.9, .4, 10, glow='light_blue')
        b.box((3.0, 3.6, .9), (15.2, 0, 2.15), 'glass_dark', .3); b.box((9, .25, 1.4), (2, 4.75, 1.2), A, .05); b.box((9, .25, 1.4), (2, -4.75, 1.2), A, .05)
    return b


def shuttle(L=1.4, mats=('hull_white', 'hull_grey', 'accent')):
    """接駁船：約 140 m，圓潤前艙 + 貨艙 + 雙引擎吊艙。船頭 +X，中心在原點"""
    b = Builder(); q = L / 14.; W, G, A = mats
    with b.at(Sc(q)):
        H = Loft.ell([(-5.6, 1.5, 1.2, 1.1, 0, 4), (-4.6, 1.9, 1.5, 1.35, 0, 4), (2.2, 1.9, 1.5, 1.35, 0, 4), (4.6, 1.65, 1.25, 1.2, -.05, 3), (6.2, 1.0, .7, .85, -.2, 2.4), (6.9, .3, .2, .3, -.3, 2)], 32)
        H.skin(b, nv=24, xs=[-5.6, -4.6, 2.2, 3.4, 4.6, 5.5, 6.2, 6.6, 6.9], mat=W); H.cap(b, -5.6, 'hull_dark', end=-1); H.cap(b, 6.9, W)
        H.plates(b, [-4.4, -2.2, 0, 2.1], [-.14, 0, .14], t=.14, gap=.16, mats=(G,), sub=(1, 2)); H.plates(b, [3.1, 3.9], [-.36, .36], t=.06, gap=.0, mats=(A,), sub=(1, 16))
        H.plates(b, [4.75, 5.55], [-.17, -.06, .06, .17], t=.06, gap=.1, mats=('glass_dark',), sub=(1, 2)); H.plates(b, [-1.2, .8], [.2, .3], t=.05, gap=.1, mats=('frame_dark',), sub=(1, 1)); H.plates(b, [-1.2, .8], [.7, .8], t=.05, gap=.1, mats=('frame_dark',), sub=(1, 1))
        for s in (-1, 1):
            with b.at(T(-3.6, s * 2.9, -.1)): b.lathe([(-2.3, .55), (-1.9, .78), (1.2, .78), (2.0, .5), (2.4, 0)], seg=14, mat=G); bell(b, -2.2, .7, 1.2, seg=12, glow='light_blue'); b.box((1.8, 1.6, .4), (0, -s * .7, 0), 'frame', .05)
        b.box((2.6, .22, 1.7), (-4.4, 0, 2.1), G, .08); b.box((.9, .24, .5), (-5.1, 0, 2.75), A)
    return b


def tug(L=.26):
    """拖船／維修艙：約 26 m 的球艙，兩支機械臂"""
    b = Builder(); q = L / 2.6
    with b.at(Sc(q)):
        b.sphere(.8, (.3, 0, 0), 14, 'paint_yellow'); b.box((1.1, 1.2, 1.0), (-.6, 0, 0), 'frame_dark', .12)
        with b.at(T(.62, 0, .12)): b.sphere(.56, (0, 0, 0), 12, 'glass_dark')
        for s in (-1, 1): b.pipe([(.5, s * .8, -.4), (1.2, s * 1.0, -.5), (1.7, s * .4, -.3)], .09, 5, 'steel'); b.cyl(.22, -1.4, -1.1, 8, 'light_blue') if s > 0 else None; b.box((.5, .3, .3), (-.6, s * .8, .4), 'hull_grey')
    return b


def corvette(L=6., detail=1, mats=('hull_white', 'hull_grey', 'accent')):
    """探勘船／中型船，約 600 m：前艙居住體 + 中段桁架載貨 + 後段推進器與散熱片。船頭 +X，中心原點"""
    b = Builder(); q = L / 60.; w, g, a = mats
    with b.at(Sc(q)):
        F = Loft.ell([(6, 4.2, 3.4, 3.0, 0, 4), (8, 5.2, 4.2, 3.6, 0, 3.6), (16, 5.4, 4.3, 3.7, 0, 3.4), (22, 4.6, 3.6, 3.3, -.1, 3), (26.5, 3.0, 2.2, 2.3, -.4, 2.6), (29.2, 1.2, .8, 1.0, -.8, 2.2), (30, .3, .2, .3, -.9, 2)], 48)
        F.skin(b, nv=32, xs=[6, 7, 8, 12, 16, 19, 22, 24.5, 26.5, 28, 29.2, 30], mat='hull_dark'); F.cap(b, 6, 'hull_dark', end=-1); F.cap(b, 30, g)
        F.plates(b, [6.4, 8, 10.5, 13.2, 16, 18.5, 21, 23.5, 25.8, 27.8, 29.6], np.linspace(0, 1, 13), t=.35, gap=.22, mats=(w, w, w, g), sub=(2, 3), seed=3, keep=lambda x, v, r: not (23.5 < x < 25.8 and (v < .16 or v > .84)))
        F.plates(b, [23.6, 25.5], [-.15, -.09, -.03, .03, .09, .15], t=.12, gap=.3, mats=('glass_dark',), sub=(1, 1)); F.plates(b, [13.4, 15.8], [-.5, .5], t=.45, gap=.1, mats=(a,), sub=(1, 32))
        for v in (.2, .27, .73, .8):
            P = F.pt(np.array([9., 21.]), np.array([v, v])); b.beam(P[0] * (1, 1.09, 1.05), P[1] * (1, 1.09, 1.05), .5, .35, 'shipwin')
        b.box((7, 3.2, 2.0), (13, 0, 5.2), g, .4); b.box((3, 2.2, 1.3), (14.5, 0, 6.6), w, .3); b.box((1, 2.25, .5), (15.6, 0, 6.8), 'glass_dark'); b.rod((11, .8, 6), (10.4, .8, 10), .12, 6, 'steel'); b.rod((11.6, -.8, 6), (11.4, -.8, 9), .1, 6, 'steel')
        with b.at(T(11, 0, 7.4), R('y', -50)): b.dish(1.5, .5, seg=16, feed=False) if detail else None
        b.truss((-12, 0, 0), (6.2, 0, 0), 3.4, 6, .28, 'frame', seg=5)                             # 中段龍骨桁架
        for i, x in enumerate((-9.6, -5.0, -.4, 4.0)):
            for s in (-1, 1): b.box((4.0, 2.7, 3.6), (x, s * 3.5, 0), (g, 'hull_warm', w, g)[(i + (s > 0)) % 4], .3); b.box((.3, 2.9, 3.9), (x, s * 3.5, 0), 'frame_dark'); b.box((.7, 2.8, 3.7), (x - 1.3, s * 3.5, 0), a) if (i * 2 + s) % 3 == 0 else None
        for s in (-1, 1):
            with b.at(T(-3, 0, s * 3.1)): b.lathe([(-7, 0), (-6.6, .8), (-5.6, 1.25), (5.6, 1.25), (6.6, .8), (7, 0)], seg=16, mat='foil_gold')
        E = Loft.ell([(-25, 3.6, 3.2, 3.2, 0, 4), (-23, 4.6, 4.1, 4.1, 0, 4), (-14.5, 4.6, 4.1, 4.1, 0, 4), (-12, 3.4, 3.0, 3.0, 0, 4)], 32); E.skin(b, nv=24, xs=[-25, -23, -14.5, -12], mat='hull_dark', smooth=False); E.cap(b, -25, 'hull_black', end=-1); E.cap(b, -12, 'hull_dark')
        E.plates(b, [-22.8, -20, -17.4, -14.7], np.linspace(.03, 1.03, 9), t=.4, gap=.4, mats=(w, g, w), sub=(1, 2), seed=5)
        for y, z in ((-1.9, 1.7), (1.9, 1.7), (-1.9, -1.7), (1.9, -1.7)): bell(b, -25, 1.6, 4.2, y, z, 16, glow='light_blue')
        for s in (-1, 1):                                                                         # 散熱片
            with b.at(R('x', 90 + s * 78), T(0, 0, 0)):
                b.prism([(-23, 4.4), (-14, 4.4), (-15.5, 12.5), (-21.5, 12.5)], .25, 'radiator_cold'); b.beam((-23.2, 4.3, .12), (-21.6, 12.7, .12), .4, .5, g); b.beam((-13.8, 4.3, .12), (-15.4, 12.7, .12), .4, .5, g)
    return b


def remap(b, d):
    """把 Builder 裡的材質換名並合併 (降低 draw call)"""
    new = []; tr = []
    for n in b.names:
        m = d.get(n, n)
        if m not in new: new.append(m)
        tr.append(new.index(m))
    b.F = [(f, tr[i], s) for f, i, s in b.F]; b.names = new; return b


def xinst(n0, n1, step): return np.arange(n0, n1 + 1e-6, step)


def grid_xf(xs, ys, zs, rot=0, sc=1.):
    g = np.array([(x, y, z) for x in xs for y in ys for z in zs], float); return xf(g, rot, np.full((len(g), 3), sc))
