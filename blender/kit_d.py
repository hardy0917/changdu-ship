"""M09 / D09 / M11 / D11 共用的小工具 (補 shiplib 沒有的幾何)。全部都是「吃 Builder、往裡面加面」的函式。"""
import math
import numpy as np
import shiplib as S
from shiplib import T, R, Sc, polar, xf, TAU, rad


def custom(name, **k):
    d = dict(color='#ffffff', rough=1., metal=0., tex=None, tile=4); d.update(k); S.MATS[name] = d


def pol(a, r, x=0.):
    """單點極座標 → xyz"""
    return np.array([x, r * math.sin(rad(a)), r * math.cos(rad(a))])


def rods(b, P0, P1, r, seg=5, mat='frame', caps=False):
    """向量化的一大把圓桿"""
    P0, P1 = np.atleast_2d(np.asarray(P0, float)), np.atleast_2d(np.asarray(P1, float)); n = len(P0)
    if n == 0: return
    d = P1 - P0; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
    up = np.where(np.abs(d[:, 2:3]) < .95, [[0, 0, 1.]], [[1., 0, 0]]); x = np.cross(up, d); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x)
    f = np.linspace(0, TAU, seg + 1)[:-1]; rr = np.broadcast_to(np.asarray(r, float), n)[:, None, None]
    O = (np.cos(f)[None, :, None] * x[:, None] + np.sin(f)[None, :, None] * y[:, None]) * rr
    V = np.concatenate([P0[:, None] + O, P1[:, None] + O], 1).reshape(-1, 3); j = np.arange(seg); j2 = (j + 1) % seg
    q = np.stack([j, j2, j2 + seg, j + seg], 1); F = (q[None] + (np.arange(n) * 2 * seg)[:, None, None]).reshape(-1, 4)
    b.mesh(V, F, mat, True)
    if caps:
        c = np.array([j[::-1], j + seg]); b.mesh(V, (c[None] + (np.arange(n) * 2 * seg)[:, None, None]).reshape(-1, seg), mat)


def sweep(b, P, X, Y, sec, mat='steel', closed=False, smooth=False, caps=True):
    """任意截面 sec [(u,v)..] 沿路徑 P 掃掠；X,Y 是每一點的截面座標軸 (可以是單一向量)"""
    P = np.asarray(P, float); n = len(P); X = np.broadcast_to(np.asarray(X, float), (n, 3)); Y = np.broadcast_to(np.asarray(Y, float), (n, 3)); sec = np.asarray(sec, float)
    area = np.sum(sec[:, 0] * np.roll(sec[:, 1], -1) - np.roll(sec[:, 0], -1) * sec[:, 1])
    t0 = P[1] - P[0]
    if area * (np.cross(X[0], Y[0]) @ t0) < 0: sec = sec[::-1]
    k = len(sec); V = (P[:, None] + sec[None, :, :1] * X[:, None] + sec[None, :, 1:] * Y[:, None]).reshape(-1, 3)
    m = n if closed else n - 1; i, j = np.meshgrid(np.arange(m), np.arange(k), indexing='ij'); i, j = i.ravel(), j.ravel(); i2 = (i + 1) % n; j2 = (j + 1) % k
    b.mesh(V, np.stack([i * k + j, i * k + j2, i2 * k + j2, i2 * k + j], 1), mat, smooth)
    if caps and not closed: b.mesh(V[:k], np.arange(k)[None, ::-1], mat); b.mesh(V[-k:], np.arange(k)[None], mat)


def rect(u, v, c=0.):
    """矩形截面 (中心在原點)，c = 倒角"""
    u, v = u / 2, v / 2
    if c <= 0: return [(-u, -v), (u, -v), (u, v), (-u, v)]
    return [(-u + c, -v), (u - c, -v), (u, -v + c), (u, v - c), (u - c, v), (-u + c, v), (-u, v - c), (-u, -v + c)]


# ---------------------------------------------------------------- 球 (極軸 = 局部 X；f = 從 -X 極起算的角度)
def sph(f, a, r):
    f, a = np.radians(f), np.radians(a); return np.stack([-np.cos(f) * r, np.sin(f) * r * np.sin(a), np.sin(f) * r * np.cos(a)], -1)


def sph_tiles(b, r, t, f=(18, 162), a=(0, 360), step=15., gap=.09, mats=('hull_white',), sub=2, bv=.05, jitter=.35, seed=0, skip=None, na_fix=None):
    """球面上一片片拱起的護片。skip(fm, am, rng) → True 就不放"""
    rng = np.random.default_rng(seed); nf = max(1, int(round((f[1] - f[0]) / step))); df = (f[1] - f[0]) / nf; g = math.degrees(gap / r) / 2; e = math.degrees(bv / r); acc = {}
    s = sub + 1; u = np.linspace(0, 1, s); per = [(i, 0) for i in range(sub)] + [(sub, j) for j in range(sub)] + [(i, sub) for i in range(sub, 0, -1)] + [(0, j) for j in range(sub, 0, -1)]; pi, pj = np.array(per).T; np_ = len(per)
    for i in range(nf):
        f0 = f[0] + i * df; fm = f0 + df / 2; sn = math.sin(rad(fm)); na = na_fix or max(1, int(round((a[1] - a[0]) * sn / step))); da = (a[1] - a[0]) / na
        for j in range(na):
            a0 = a[0] + j * da
            if skip and skip(fm, a0 + da / 2, rng): continue
            h = t * (1 + jitter * (rng.random() - .5) * 2); m = mats[rng.integers(len(mats))]
            F0, F1, A0, A1 = f0 + g, f0 + df - g, a0 + g / sn, a0 + da - g / sn
            U, W = np.meshgrid(u, u, indexing='ij'); full = (F0 + (F1 - F0) * U, A0 + (A1 - A0) * W); ins = (F0 + e + (F1 - F0 - 2 * e) * U, A0 + e / sn + (A1 - A0 - 2 * e / sn) * W)
            top = sph(ins[0], ins[1], r + h).reshape(-1, 3); mid = sph(full[0][pi, pj], full[1][pi, pj], r + h - bv); bot = sph(full[0][pi, pj], full[1][pi, pj], r)
            acc.setdefault(m, []).append((top, mid, bot))
    k = np.arange(sub); I, J = np.meshgrid(k, k, indexing='ij'); o = (I * s + J).ravel(); Q = np.stack([o, o + s, o + s + 1, o + 1], 1); c = np.arange(np_); c2 = (c + 1) % np_; tp = pi * s + pj
    for m, L in acc.items():
        n = len(L); Tp = np.concatenate([x[0] for x in L]); b.mesh(Tp, (Q[None] + (np.arange(n) * s * s)[:, None, None]).reshape(-1, 4), m, True)
        V = np.concatenate([np.concatenate([x[0][tp], x[1], x[2]]) for x in L]); q = np.concatenate([np.stack([c + z * np_, c + (z + 1) * np_, c2 + (z + 1) * np_, c2 + z * np_], 1) for z in (0, 1)])
        b.mesh(V, (q[None] + (np.arange(n) * 3 * np_)[:, None, None]).reshape(-1, 4), m)


def merid(b, r0, r1, w, a, f=(5, 175), n=24, mat='steel'):
    """沿經線彎曲的肋板 (r0..r1 高、w 寬)"""
    ff = np.linspace(f[0], f[1], n + 1); P = sph(ff, np.full(n + 1, a), (r0 + r1) / 2); X = sph(ff, np.full(n + 1, a), 1.); Y = np.array([0, math.cos(rad(a)), -math.sin(rad(a))])
    sweep(b, P, X, Y, rect(r1 - r0, w), mat)


def parallel(b, r0, r1, w, f, a=(0, 360), seg=72, mat='steel'):
    """球面緯圈肋 (從球內徑 r0 到 r1、沿 x 寬 w)"""
    x = -math.cos(rad(f)); s = math.sin(rad(f)); b.tube(r1 * s, r0 * s, x * (r0 + r1) / 2 - w / 2, x * (r0 + r1) / 2 + w / 2, a, seg, mat)


def perf_ring(b, x, r0, r1, nr, na, a=(0, 360), t=.1, hole=.62, mat='steel'):
    """打孔的環形板 (防晃隔板)：法線 = X"""
    rr = np.linspace(r0, r1, nr + 1); aa = np.radians(np.linspace(a[0], a[1], na + 1)); Vs = []
    c8 = np.array([(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]) / 2.; h8 = np.array([(math.cos(q), math.sin(q)) for q in np.radians([225, 270, 315, 0, 45, 90, 135, 180])]) * hole / 2
    I, J = np.meshgrid(np.arange(nr), np.arange(na), indexing='ij'); I, J = I.ravel(), J.ravel(); n = len(I)
    def P(uv, xx):
        r = rr[I][:, None] + (rr[1] - rr[0]) * (uv[None, :, 0] + .5); an = aa[J][:, None] + (aa[1] - aa[0]) * (uv[None, :, 1] + .5); return np.stack([np.full(r.shape, xx), r * np.sin(an), r * np.cos(an)], -1)
    V = np.concatenate([P(c8, x - t / 2), P(h8, x - t / 2), P(c8, x + t / 2), P(h8, x + t / 2)], 1).reshape(-1, 3); k = np.arange(8); k2 = (k + 1) % 8
    F = np.concatenate([np.stack([k, k2, k2 + 8, k + 8], 1), np.stack([k + 16, k + 24, k2 + 24, k2 + 16], 1), np.stack([k + 8, k2 + 8, k2 + 24, k + 24], 1)])
    # 自動校正方向：x- 面法線應朝 -X
    q = V[F[0]]; nx = np.cross(q[1] - q[0], q[2] - q[0])[0]
    if nx > 0: F = F[:, ::-1]
    b.mesh(V, (F[None] + (np.arange(n) * 32)[:, None, None]).reshape(-1, 4), mat)
    b.tube(r1 + t * .6, r1 - t * .6, x - t * 1.6, x + t * 1.6, a, max(24, na), mat); b.tube(r0 + t * .6, r0 - t * .6, x - t * 1.6, x + t * 1.6, a, max(24, na), mat)


def ring_truss(b, r, w, x, a=(0, 360), n=60, rc=.11, mat='frame', h=None):
    """箱形桁架環 (環軸 = X)：四根弦桿 + 橫桿 + 斜撐"""
    h = h or w; aa = np.linspace(a[0], a[1], n + 1); C = [(r + h / 2, x - w / 2), (r + h / 2, x + w / 2), (r - h / 2, x + w / 2), (r - h / 2, x - w / 2)]
    P = np.stack([np.stack([np.full(n + 1, cx), cr * np.sin(np.radians(aa)), cr * np.cos(np.radians(aa))], 1) for cr, cx in C]); A, B, D, E = [], [], [], []
    for i in range(4):
        A.append(P[i, :-1]); B.append(P[i, 1:]); j = (i + 1) % 4; D.append(P[i]); E.append(P[j]); k = np.arange(n); s = (k + i) % 2 == 0
        D.append(np.where(s[:, None], P[i, k], P[j, k])); E.append(np.where(s[:, None], P[j, k + 1], P[i, k + 1]))
    rods(b, np.concatenate(A), np.concatenate(B), rc, 6, mat); rods(b, np.concatenate(D), np.concatenate(E), rc * .55, 4, mat)


def btruss(b, p0, p1, w, bays=None, rc=None, mat='frame', h=None, roll=0):
    """向量化方桁架"""
    m, L = S.frame(p0, p1, roll); bays = bays or max(1, int(round(L / w))); rc = rc or w * .055; h = h or w; z = np.linspace(0, L, bays + 1)
    c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; P = np.stack([np.stack([np.full(bays + 1, x), np.full(bays + 1, y), z], 1) for x, y in c]); D, E = [], []; k = np.arange(bays)
    for i in range(4):
        j = (i + 1) % 4; D.append(P[i]); E.append(P[j]); s = ((k + i) % 2 == 0)[:, None]; D.append(np.where(s, P[i, k], P[j, k])); E.append(np.where(s, P[j, k + 1], P[i, k + 1]))
    with b.at(m): rods(b, P[:, 0], P[:, -1], rc, 6, mat); rods(b, np.concatenate(D), np.concatenate(E), rc * .55, 4, mat)


# ---------------------------------------------------------------- D 形截面 (托卡馬克)；局部 X = 環軸
def dshape(R0, a, k=1.7, d=.33, n=48, x0=0.):
    """逆時針 [(x,r)..]，x 沿環軸"""
    t = np.linspace(0, TAU, n + 1)[:-1]; return np.stack([x0 + k * a * np.sin(t), R0 + a * np.cos(t + d * np.sin(t))], 1)


def dring(b, prof, a, seg, mat):
    """封閉 D 截面實心環"""
    b.lathe(np.asarray(prof), a, seg, mat, closed=True, sharp=50)


def dshell(b, po, pi, a, seg, mat, inner=None):
    """兩條 D 形之間的殼 (有厚度、切面封口)"""
    po, pi = np.asarray(po), np.asarray(pi); inner = inner or mat; n = len(po)
    b.lathe(np.vstack([po, po[:1]]), a, seg, mat, sharp=60); b.lathe(np.vstack([pi, pi[:1]])[::-1], a, seg, inner, sharp=60)
    if abs(a[1] - a[0]) < 359.9:
        A = np.vstack([po, pi]); k = np.arange(n); k2 = (k + 1) % n; f = np.stack([k, k + n, k2 + n, k2], 1)
        for q, deg in enumerate(a):
            tt = rad(deg); V = np.stack([A[:, 0], A[:, 1] * math.sin(tt), A[:, 1] * math.cos(tt)], 1); e = np.array([0, math.cos(tt), -math.sin(tt)]) * (-1 if q == 0 else 1)
            nn = np.cross(V[f[0][1]] - V[f[0][0]], V[f[0][2]] - V[f[0][0]]); b.mesh(V, f if nn @ e > 0 else f[:, ::-1], mat)


def dcoil(b, prof, ang, u, v, mat, c=0., caps=False):
    """放在方位角 ang 平面上的 D 形線圈；u=徑向厚、v=環向寬"""
    P = np.asarray(prof); s, co = math.sin(rad(ang)), math.cos(rad(ang)); V = np.stack([P[:, 0], P[:, 1] * s, P[:, 1] * co], 1)
    d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); N2 = np.stack([d[:, 1], -d[:, 0]], 1); X = np.stack([N2[:, 0], N2[:, 1] * s, N2[:, 1] * co], 1)
    sweep(b, V, X, np.array([0, co, -s]), rect(u, v, c), mat, closed=True, smooth=False)


def helix(R0, a, k, d, q, n=240, turns=3, ph=0., x0=0., arc=None):
    """沿 D 形磁面纏繞的磁力線：q = 繞環圈數/繞截面圈數"""
    f = np.linspace(0, TAU * turns, n) if arc is None else np.linspace(rad(arc[0]), rad(arc[1]), n); t = f / q + ph
    r = R0 + a * np.cos(t + d * np.sin(t)); return np.stack([x0 + k * a * np.sin(t), r * np.sin(f), r * np.cos(f)], 1)


# ---------------------------------------------------------------- 有厚度的自由曲面 (葉片、捲曲薄膜、蝸殼)
def slab(b, A, B, mat, smooth=True, edge=None):
    """A、B 是同形狀 (n,m,3) 的兩面，中間補邊成實體；方向自動校正"""
    A, B = np.asarray(A, float), np.asarray(B, float); n, m = A.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'); o = (i * m + j).ravel()
    Q = np.stack([o, o + 1, o + m + 1, o + m], 1); parts = [(A.reshape(-1, 3), Q, smooth, mat), (B.reshape(-1, 3), Q[:, ::-1], smooth, mat)]
    for ea, eb, k in ((A[0], B[0], 0), (A[-1], B[-1], 1), (A[:, 0], B[:, 0], 1), (A[:, -1], B[:, -1], 0)):
        c = len(ea); q = np.arange(c - 1); F = np.stack([q, q + 1, q + c + 1, q + c], 1); parts.append((np.concatenate([ea, eb]), F if k else F[:, ::-1], False, edge or mat))
    vol = 0
    for V, F, s, mt in parts:
        for t in ((0, 1, 2), (0, 2, 3)): a, bb, c = V[F[:, t[0]]], V[F[:, t[1]]], V[F[:, t[2]]]; vol += np.einsum('ij,ij->', a - A[0, 0], np.cross(bb - A[0, 0], c - A[0, 0]))
    # 邊面方向：與主面一致性檢查 (用邊界面朝外)
    ctr = (A.mean((0, 1)) + B.mean((0, 1))) / 2; sg = 1 if vol > 0 else -1
    for V, F, s, mt in parts: b.mesh(V, F if sg > 0 else F[:, ::-1], mt, s)


def blade(b, hub, shr, az, th, mat, m=5):
    """離心／誘導輪葉片：hub, shr = (n,2) 的 (x,r)；az = (n,) 方位角 (度)；th = 厚度"""
    hub, shr = np.asarray(hub, float), np.asarray(shr, float); w = np.linspace(0, 1, m)[None, :, None]; C = hub[:, None] * (1 - w) + shr[:, None] * w; a = np.radians(np.asarray(az, float))[:, None]
    out = []
    for s in (-.5, .5): aa = a + s * th / np.maximum(C[..., 1], .05); out.append(np.stack([C[..., 0], C[..., 1] * np.sin(aa), C[..., 1] * np.cos(aa)], -1))
    slab(b, out[0], out[1], mat)


def curl(b, x, y0, y1, z0, z1, t, mat, R0=.7, turns=1.2, back=None):
    """從 z0 往上貼平、頂端往 +X 捲起來的薄膜"""
    f = np.linspace(0, TAU * turns, int(26 * turns)); r = R0 * (1 - .5 * f / f[-1]); cx, cz = x + R0, z1; P = [(x, z) for z in np.linspace(z0, z1, 8)[:-1]] + [(cx - q * math.cos(p) - (R0 - q) * 0, cz + q * math.sin(p)) for p, q in zip(f, r)]
    P = np.array(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); N = np.stack([d[:, 1], -d[:, 0]], 1); ys = np.linspace(y0, y1, 9)
    G = lambda q: np.stack([np.repeat(q[:, :1], 9, 1), np.repeat(ys[None], len(q), 0), np.repeat(q[:, 1:], 9, 1)], -1)
    slab(b, G(P), G(P + N * t), mat, True)


def suit(b, p, rot=0, pose='stand', col='fabric_white', acc='paint_orange', h=1.78):
    """穿保溫／輻射防護衣的技師：在 shiplib 的人外面加頭罩、背包、手套、反光帶"""
    S.person(b, p, rot, pose, col, col, h); s = h / 1.7; hip = .46 if pose == 'sit' else .88
    with b.at(T(*p), R('z', rot), Sc(s)):
        z = hip + .76; b.sphere(.17, (0, .02, z), 16, col); b.box((.2, .07, .13), (0, .165, z + .01), 'glass_dark', .03); b.box((.34, .2, .46), (0, -.22, hip + .32), acc, .05); b.rod((-.09, -.28, hip + .56), (-.09, -.06, z - .06), .025, 6, 'rubber')
        b.sphere(.17, (0, 0, hip + .2), 12, col, squash=1.0); b.rod((0, 0, hip + .02), (0, 0, hip + .08), .165, 14, acc)
        for g in (-1, 1): b.rod((g * .1, 0, .3), (g * .1, 0, .36), .078, 10, acc)


# ---------------------------------------------------------------- 環向一塊塊排列的模塊 (包層、偏濾器、扇形護板)
def tor_blocks(b, poly, a0, a1, n, gap, mat, sub=2, smooth=False, skip=None, jit=None):
    """poly = 截面 [(x,r)..] (順時針：外側往 +X、內側繞回)；沿 a0..a1 排 n 塊，塊間留 gap 度"""
    P = np.asarray(poly, float); m = len(P); da = (a1 - a0) / n; J = np.arange(n) if skip is None else np.array([j for j in range(n) if not skip(j)])
    if len(J) == 0: return
    ar = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if ar > 0: P = P[::-1]
    A = np.radians(a0 + J[:, None] * da + gap / 2 + np.linspace(0, 1, sub + 1)[None] * (da - gap)); s, c = np.sin(A)[..., None], np.cos(A)[..., None]
    V = np.stack([np.broadcast_to(P[None, None, :, 0], (len(J), sub + 1, m)), P[None, None, :, 1] * s, P[None, None, :, 1] * c], -1).reshape(-1, 3)
    i, k = np.meshgrid(np.arange(sub), np.arange(m), indexing='ij'); i, k = i.ravel(), k.ravel(); k2 = (k + 1) % m; q = np.stack([i * m + k, i * m + k2, (i + 1) * m + k2, (i + 1) * m + k], 1); off = (np.arange(len(J)) * (sub + 1) * m)[:, None, None]
    b.mesh(V, (q[None] + off).reshape(-1, 4), mat, smooth)
    # 端面：沿截面對半配對成四邊形條 (適用外弧+內弧截面)
    h = m // 2; k = np.arange(h - 1); st = np.stack([k, m - 1 - k, m - 2 - k, k + 1], 1); f = np.concatenate([st, (st + sub * m)[:, ::-1]])
    p0 = V[:m]; nn = np.cross(p0[st[0, 1]] - p0[st[0, 0]], p0[st[0, 2]] - p0[st[0, 0]]); t0 = A[0, 0]; tang = np.array([0, math.cos(t0), -math.sin(t0)])
    if nn @ tang > 0: f = f[:, ::-1]
    b.mesh(V, (f[None] + off).reshape(-1, 4), mat)


def dband(R0, ai, ao, k, d, t0, t1, m=4, x0=0.):
    """D 形極向一段 (t 度) 的截面多邊形：外弧 + 內弧反向"""
    t = np.radians(np.linspace(t0, t1, m)); f = lambda a: np.stack([x0 + k * a * np.sin(t), R0 + a * np.cos(t + d * np.sin(t))], 1); return np.vstack([f(ao), f(ai)[::-1]])
