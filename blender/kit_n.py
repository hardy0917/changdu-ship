"""圖南號共用工具：航母外形（寬甲板＋削角船身）、裝甲、磁盾、流索骨架、內艙。1u = 0.3 AU，設定見 docs/DESIGN3.md"""
import math, numpy as np
import shiplib as S
from shiplib import *
import kit_k
from kit_k import mt

POS = {'N01': (227, 46), 'N02': (184, 40), 'N03': (134, 60), 'N04': (72, 64), 'N05': (4, 72), 'N06': (-50, 36), 'N07': (-86, 36), 'N08': (-122, 36), 'N09': (-160, 40), 'N10': (-202, 44), 'N11': (-237, 26), 'N12': (0, 30)}
mt('N_arm', '#f1f2f3', 'hull', 30, .75, .15); mt('N_arm2', '#aeb5be', 'hull', 30, .8, .25); mt('N_dark', '#2a2e35', 'K00_skin', 22, .9, .6, emissive='#ffe0b0', estr=4.5); mt('N_chrome', '#dfe5ea', 'brushed', 8, .45, 1.)
mt('N_blue', '#000000', None, 4, 1., 0., emissive='#3f8cff', estr=6.); mt('N_red', '#000000', None, 4, 1., 0., emissive='#ff3b30', estr=5.); mt('N_white', '#000000', None, 4, 1., 0., emissive='#eaf4ff', estr=4.5); mt('N_orange', '#e8641c', 'hull', 10, .9, .1); mt('N_stripe', '#c8281e', 'hull', 10, .9, .1); mt('N_deck', '#4b5058', 'plate', 12, 1., .35); mt('N_track', '#23272d', 'plate', 8, .8, .6)
mt('N_win', '#000000', None, 4, 1., 0., emissive='#7fdcff', estr=3.2); mt('N_low', '#7b828b', 'K00_skin', 22, .9, .45, emissive='#ffdfae', estr=2.); mt('N_in', '#5f666f', 'shipwin', 9, 1., .3, emissive='#ffdcae', estr=1.8); mt('N_flow', '#000000', None, 4, 1., 0., emissive='#67e0ff', estr=4.)
KX = np.array([-250, -224, -186, -180, -140, -126, -112, -68, -32, -20, 40, 62, 104, 164, 204, 226, 250.])
_D = dict(Wn=[20, 22, 26, 27, 31, 33, 52, 56, 56, 54, 43, 37, 35, 32, 26, 22, 20], Wf=[20, 22, 26, 27, 30, 32, 48, 52, 52, 50, 41, 35, 33, 30, 25, 22, 20], zt=[11, 12, 14, 14, 15.5, 16, 16, 16, 16, 16, 16, 16, 16, 15, 13, 11.5, 10], hw=[18, 20, 23, 24, 28, 29, 30, 30.5, 31, 31, 31, 30.5, 30, 27, 22, 19, 17], zw=[-3, -3, -4, -4, -5, -5.5, -6, -6, -6, -6, -6, -6, -6, -5, -4, -3.5, -3], kw=[8, 9, 10, 10, 12, 13, 14, 15, 15, 15, 15, 15, 14, 12, 9, 7, 6], zb=[-17, -18, -21, -21, -25, -26, -27, -28, -28, -28, -28, -28, -27, -24, -19, -16, -13])
# 右舷上層建築 (dorsal)：內牆 yi、屋脊高 dh
DX = np.array([-250, -181, -179, -150, -138, -108, -104, -66, -44, -32, -24, 36, 48, 150, 172, 198, 250.])
DH = [0, 0, 3, 7, 13, 15, 22, 22, 21, 15, 10.5, 10, 8.5, 8.5, 6, .6, 0]; DY = [3, 3, 3, 2, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 6, 21, 21]
CX = 0.
def begin(code):
    global CX; CX, L = POS[code]; return L / 2
def dm(k, x): return np.interp(np.asarray(x, float) + CX, KX, _D[k])
# 截面頂點編號：0 頂中央, 1 甲板邊, 2 甲板下緣, 3 肩, 4 腰, 5 龍骨邊, 6 底中央。near = -Y 側
NV = 7
def vert(i, x, d=0., s=-1):
    """第 i 個截面頂點 (局部 x, 內縮 d, s=-1 近側/+1 遠側) → (…,3)"""
    x = np.asarray(x, float); W = dm('Wn' if s < 0 else 'Wf', x); hw = np.maximum(dm('hw', x) - d, .5); zt = dm('zt', x); zb = dm('zb', x); kw = np.maximum(dm('kw', x) - d * .55, .3); q = max(0, 1 - d / 3.6); We = np.maximum(hw + (W - dm('hw', x)) * q, hw + .02)
    y = [0 * x, We, We, hw, hw, kw, 0 * x][i]; z = [zt - d, zt - d, zt - 2.6 - d * .95, zt - 6 - d * .2, dm('zw', x) - 2 + 0 * x, zb + d, zb + d][i]
    return np.stack([x, s * y, z + 0 * x], -1)
CUTF = [(-1, i) for i in range(4)]; KEEPF = [(-1, 4), (-1, 5)] + [(1, i) for i in range(6)]
SIDE = ((False, KEEPF), (True, CUTF))
def surf(s, i, x, v, d=0.): return vert(i, x, d, s) * (1 - v) + vert(i + 1, x, d, s) * v
def _n(A, B, C_, D):
    n = np.cross(B - A, D - A); L = np.linalg.norm(n, axis=-1, keepdims=True); return n / np.maximum(L, 1e-9)
def slab(b, s, i, x0, x1, v0, v1, d, t, mat, gap=.12, bev=.12):
    """外殼第 i 面上的一塊板：沿 x、v 範圍，底面內縮 d、厚 t"""
    c = lambda x, v: surf(s, i, x, v, d); A, B, C_, D = c(x0, v0), c(x1, v0), c(x1, v1), c(x0, v1); m = (A + B + C_ + D) / 4
    def sh(p, g):
        u = np.array([1., 0, 0]); w = (D - A) / max(1e-6, np.linalg.norm(D - A)); q = p.copy(); q = q + u * (g if p[0] < m[0] else -g); return q + w * (g if np.dot(p - m, w) < 0 else -g)
    P4 = [A, B, C_, D]; n = _n(A, B, C_, D); 
    if s > 0: n = -n
    if np.dot(n, m - np.array([m[0], 0, -4])) < 0: n = -n
    lo = [sh(p, gap / 2) for p in P4]; hi = [sh(p, gap / 2 + min(bev, t * .8)) + n * t for p in P4]; V = np.array(lo + hi)
    F = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); nn = np.cross(V[5] - V[4], V[7] - V[4])
    b.mesh(V, F if np.dot(nn, n) > 0 else F[:, ::-1], mat)
def on(s, i, x, v, d=0., lift=0.):
    """外殼面上的座標系：+X 船頭、+Z 朝外"""
    p = surf(s, i, x, v, d); e = surf(s, i, x + .5, v, d) - surf(s, i, x - .5, v, d); w = surf(s, i, x, v + .05, d) - surf(s, i, x, v - .05, d); e /= np.linalg.norm(e); n = np.cross(e, w); n /= np.linalg.norm(n)
    if np.dot(n, p - np.array([p[0], 0, -4])) < 0: n = -n
    m = np.eye(4); m[:3, 0] = e; m[:3, 1] = np.cross(n, e); m[:3, 2] = n; m[:3, 3] = p + n * lift; return m
def sheet(b, faces, x0, x1, d, t, mat, nx=None):
    """沿截面各面的薄殼 (兩面都有面)"""
    nx = nx or max(1, int((x1 - x0) / 9)); xs = np.linspace(x0, x1, nx + 1)
    for s, i in faces:
        A = vert(i, xs, d, s); B = vert(i + 1, xs, d, s); C_ = vert(i, xs, d + t, s); D = vert(i + 1, xs, d + t, s); V = np.concatenate([A, B, C_, D]); k = nx + 1; o = np.arange(nx); F = np.stack([o, o + 1, k + o + 1, k + o], 1); G = F + 2 * k
        E = [np.stack([o, 2 * k + o, 2 * k + o + 1, o + 1], 1), np.stack([k + o, k + o + 1, 3 * k + o + 1, 3 * k + o], 1), np.array([[0, k, 3 * k, 2 * k]]), np.array([[nx, 2 * k + nx, 3 * k + nx, k + nx]])]
        fl = s > 0; b.mesh(V, [q[:, ::-1] if fl else q for q in (F[:, ::-1], G, *E)], mat)
def poly_ring(b, faces, x, d, r, mat, seg=6):
    """沿截面走一圈的管 (肋、線圈)"""
    near = sorted(i for s, i in faces if s < 0); far = sorted(i for s, i in faces if s > 0)
    for s, L in ((-1, near), (1, far)):
        if not L: continue
        run = [L[0]]
        for a in L[1:] + [None]:
            if a is not None and a == run[-1] + 1: run.append(a); continue
            b.pipe([vert(i, x, d, s) for i in run + [run[-1] + 1]], r, seg, mat, bend=.8, bn=3); run = [a]
D1 = np.array((0, -.72, .55)); D2 = np.array((0, .72, -.35))
def armor(b, faces, x0, x1, seed, holes=(), nx=None, skipf=(), dark=.16, orange=.025):
    """分層裝甲：大板不等長，板縫露出深色內襯"""
    rng = np.random.default_rng(seed); sheet(b, [f for f in faces if f not in skipf], x0, x1, .1, .35, 'hull_black')
    NV_ = {0: 5, 1: 1, 2: 2, 3: 3, 4: 4, 5: 2}
    for s, i in faces:
        if (s, i) in skipf: continue
        for j in range(NV_[i]):
            v0, v1 = j / NV_[i], (j + 1) / NV_[i]; x = x0
            while x < x1 - .5:
                w = rng.uniform(5, 15); e = x + w; e = x1 if e > x1 - 3 else e; xc = (x + e) / 2; vc = (v0 + v1) / 2
                if not any(h[0] == s and h[1] == i and h[2] < xc < h[3] and h[4] < vc < h[5] for h in holes):
                    u = rng.random(); m = ('N_orange' if u < orange * .6 else 'N_dark' if u < .34 else 'N_low' if u < .8 else 'N_arm2') if i >= 3 else ('N_orange' if u < orange else 'N_dark' if u < orange + .08 else 'N_arm2' if u < .3 else 'N_arm'); t = rng.uniform(.3, .85); slab(b, s, i, x, e, v0, v1, 0., t, m)
                    if w > 6 and rng.random() < .45: slab(b, s, i, x + (e - x) * .2, x + (e - x) * .75, v0 + (v1 - v0) * .22, v0 + (v1 - v0) * .78, -t, .28, ('N_dark' if m != 'N_dark' else 'N_low') if i >= 3 else 'N_arm' if m != 'N_arm' else 'N_arm2')
                    if rng.random() < .5:
                        with b.at(on(s, i, xc, vc, -t)):
                            for _ in range(int(rng.integers(1, 5))): b.box((rng.uniform(.4, 1.8), rng.uniform(.3, 1.), rng.uniform(.15, .5)), (rng.uniform(-.35, .35) * (e - x), rng.uniform(-1.2, 1.2), 0), ('tech', 'hull_grey', 'N_chrome', 'tech_dark')[rng.integers(4)], base=True)
                x = e
def ds(x): x = np.asarray(x, float) + CX; return np.interp(x, DX, DY), np.interp(x, DX, DH)
def dsurf(k, x, v):
    """上層建築的面：0 內牆 1 內斜面 2 屋頂 3 外斜面 4 外牆"""
    x = np.asarray(x, float); yi, hh = ds(x); zt = dm('zt', x); yo = dm('Wf', x) - 1.5; w = np.maximum(yo - yi, .2); P5 = [(yi, zt), (yi, zt + hh * .6), (yi + np.minimum(3, w * .2), zt + hh), (yi + w * .6, zt + hh), (yo - .5, zt + hh * .42), (yo, zt)]
    a = np.stack([x + 0 * yi, P5[k][0] + 0 * x, P5[k][1] + 0 * x], -1); b = np.stack([x + 0 * yi, P5[k + 1][0] + 0 * x, P5[k + 1][1] + 0 * x], -1); return a * (1 - v) + b * v
def plate(b, fn, q, t, mat, ref, bev=.14, lift=0.):
    """任意四邊形 (x,v) 的倒角板：可做斜的前緣"""
    P4 = np.array([fn(*p) for p in q], float); m = P4.mean(0); n = np.cross(P4[2] - P4[0], P4[3] - P4[1]); n /= max(1e-9, np.linalg.norm(n)); n = -n if np.dot(n, m - ref) < 0 else n
    lo = P4 + n * lift; d = m - P4; L = np.linalg.norm(d, axis=1, keepdims=True); hi = P4 + d / np.maximum(L, 1e-6) * min(bev * 1.4, t) + n * (lift + t); V = np.concatenate([lo, hi]); F = np.array([[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); nn = np.cross(V[6] - V[4], V[7] - V[5]); b.mesh(V, F if np.dot(nn, n) > 0 else F[:, ::-1], mat)
def dorsal(x0, x1, seed=0, gallery=True):
    """右舷上層建築：白色層疊裝甲、箭頭狀前緣，內牆是一整排發藍光的機庫窗"""
    if ds(np.array([x0, x1]))[1].max() < 1: return
    rng = np.random.default_rng(seed + 900); b = Builder(); g = Builder(); xs = np.linspace(x0, x1, max(2, int((x1 - x0) / 4) + 1)); n = len(xs); o = np.arange(n - 1)
    for k in range(5): A, B_ = dsurf(k, xs, 0), dsurf(k, xs, 1); b.mesh(np.concatenate([A, B_]), np.stack([o, o + 1, n + o + 1, n + o], 1), 'hull_black'); b.mesh(np.concatenate([A, B_]), np.stack([n + o, n + o + 1, o + 1, o], 1), 'hull_black')
    for x in (x0, x1):
        P6 = np.array([dsurf(0, x, 0), dsurf(0, x, 1), dsurf(1, x, 1), dsurf(2, x, 1), dsurf(3, x, 1), dsurf(4, x, 1)]); F = np.array([[0, 1, 2, 3, 4, 5]]); b.mesh(P6, F, 'hull_dark'); b.mesh(P6, F[:, ::-1], 'hull_dark')
    ref = np.array([(x0 + x1) / 2, 14, 8.])
    for k, nv, sk in ((1, 1, 0), (2, 4, 1), (3, 3, .7), (4, 1, 0)):
        for j in range(nv):
            v0, v1 = j / nv + .012, (j + 1) / nv - .012; x = x0
            while x < x1 - .5:
                w = rng.uniform(6, 17); e = x + w; e = x1 if e > x1 - 4 else e; s0, s1 = [(-3.2 * sk * (j + q)) for q in (0, 1)]; cl = lambda u: min(x1 - .06, max(x0 + .06, u)); q = [(cl(x + s0 + .07 if x > x0 else x), v0), (cl(e + s0 - .07 if e < x1 else e), v0), (cl(e + s1 - .07 if e < x1 else e), v1), (cl(x + s1 + .07 if x > x0 else x), v1)]
                u = rng.random(); m = 'N_dark' if u < .1 else 'N_arm2' if u < .3 else 'N_arm'; t = rng.uniform(.35, .95); plate(b, lambda a, c: dsurf(k, a, c), q, t, m, ref)
                if e - x > 7 and rng.random() < .5: qq = [(a * .62 + (x + e) / 2 * .38 + (s0 + s1) / 2 * .38, c * .6 + (v0 + v1) / 2 * .4) for a, c in q]; plate(b, lambda a, c: dsurf(k, a, c), qq, .35, 'N_arm' if m != 'N_arm' else 'N_arm2', ref, lift=t)
                if k == 2 and rng.random() < .16: qq = [(a * .8 + (x + e) / 2 * .2, v0 + (v1 - v0) * (.42 if i < 2 else .5)) for i, (a, c) in enumerate(q)]; plate(b, lambda a, c: dsurf(k, a, c), qq, .1, 'N_stripe', ref, .02, t)
                if rng.random() < .55 and k in (2, 3):
                    p = dsurf(k, (x + e) / 2, (v0 + v1) / 2)
                    for _ in range(int(rng.integers(2, 6))): b.box((rng.uniform(.5, 2.4), rng.uniform(.4, 1.3), rng.uniform(.4, 1.1)), p + np.array((rng.uniform(-.35, .35) * (e - x), rng.uniform(-1.6, 1.6), .5)), ('tech', 'hull_grey', 'N_dark', 'N_chrome')[rng.integers(4)], .08)
                x = e
    if gallery:
        L = x1 - x0; N = max(2, int(L / 6.5)); w = L / N
        for i in range(N):
            xc = x0 + (i + .5) * w; yi, hh = ds(xc); zt = float(dm('zt', xc)); hh = float(hh) * .6; yi = float(yi)
            if hh < 1.5: continue
            sl = float(ds(xc + .5)[0] - ds(xc - .5)[0])
            with g.at(T(xc, yi, zt), R('z', math.degrees(math.atan(sl)))):
                g.box((w * .8, .4, hh * .52), (0, -.1, hh * .56), 'N_win'); g.box((w * .84, .9, hh * .14), (0, -.35, hh * .9), 'N_arm'); g.box((w * .84, 1.2, hh * .12), (0, -.5, hh * .2), 'N_dark'); [g.box((.35, .7, hh * .6), (u * w * .8, -.3, hh * .55), 'hull_dark') for u in (-.5, -.17, .17, .5)]; g.box((w * .5, .5, .3), (0, -1., hh * .1), 'light_warm')
        S.add(g, f'gallery_{seed}', 'dorsal', ex=D2 * 36 + np.array((0, 0, 40)), t=(0, .4), ext=True)
    S.add(b, f'dorsal_{seed}', 'dorsal', ex=D2 * 36 + np.array((0, 0, 40)), t=(0, .4), ext=True)
def dart(b, XS, PW, PT, PB, Y, rng, glow='N_blue', turrets=(), Z=0.):
    """削尖的裝甲艇身 (艦艏、側舷引擎艙)：上白下灰、板縫有燈"""
    g = lambda k, x: np.interp(x, XS, k); ref = np.array([np.mean(XS), Y, Z - 2.]); nx = len(XS)
    def fn(i):
        def f_(x, v):
            w, t, bt = g(PW, x), g(PT, x) + Z, g(PB, x) + Z; m = (t + bt) / 2 + 1; Q = [(-w * .55, t), (w * .55, t), (w, m + 1.5), (w * .95, m - 2), (w * .4, bt), (-w * .4, bt), (-w * .95, m - 2), (-w, m + 1.5), (-w * .55, t)]
            a, c = Q[i], Q[i + 1]; return np.array([x, Y + a[0] * (1 - v) + c[0] * v, a[1] * (1 - v) + c[1] * v])
        return f_
    for i in range(8):
        F = fn(i); V = np.array([F(x, v) for x in XS for v in (0, 1)]); k = np.arange(nx - 1); q0 = np.stack([k * 2, k * 2 + 2, k * 2 + 3, k * 2 + 1], 1); b.mesh(V, q0, 'hull_black'); b.mesh(V, q0[:, ::-1], 'hull_black'); up = i in (0, 1, 7); n = 2 if i in (0, 4) else 1
        for j in range(n):
            x = XS[0]
            while x < XS[-1] - .3:
                w = rng.uniform(4, 9); e = x + w; e = XS[-1] if e > XS[-1] - 3 else e; sk = 2.2 if i == 0 else 1.2; cl = lambda u: min(XS[-1], max(XS[0], u)); v0, v1 = j / n + .015, (j + 1) / n - .015; q = [(cl(x + .06 - sk * v0), v0), (cl(e - .06 - sk * v0), v0), (cl(e - .06 - sk * v1), v1), (cl(x + .06 - sk * v1), v1)]; u = rng.random(); m = ('N_arm' if u < .75 else 'N_arm2' if u < .92 else 'N_dark') if up else ('N_low' if u < .55 else 'N_dark'); t = rng.uniform(.3, .75); plate(b, F, q, t, m, ref)
                if up and e - x > 4 and rng.random() < .6: qq = [(a * .6 + (x + e) / 2 * .4, c * .6 + (v0 + v1) / 2 * .4) for a, c in q]; plate(b, F, qq, .3, 'N_arm2' if m == 'N_arm' else 'N_arm', ref, lift=t)
                x = e
        if i in (2, 6): b.pipe([F(x, .5) for x in XS], .16, 5, glow)
    for x in turrets:
        z = g(PT, x) + Z; b.prism([(x - 3.4, Y - 2.4), (x + 2, Y - 2.4), (x + 4, Y - 1), (x + 4, Y + 1), (x + 2, Y + 2.4), (x - 3.4, Y + 2.4)], 1.7, 'N_arm', .7, z - .2); b.box((3, 3.2, .9), (x - .6, Y, z + 1.4), 'glass_dark', .3, base=True); b.box((.3, 3.3, .3), (x + 1, Y, z + 1.7), 'N_win')
def fighters(b, x0, x1, y, n, L=2.6, rot=52, z=None):
    """甲板上斜停的小船"""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n; zz = float(dm('zt', x)) + 1.2 if z is None else z
        with b.at(T(x, y, zz), R('z', rot), Sc(L)):
            b.prism([(1, 0), (.1, .22), (-.35, .62), (-.75, .66), (-.62, .2), (-.8, .12), (-.8, -.12), (-.62, -.2), (-.75, -.66), (-.35, -.62), (.1, -.22)], .16, ('N_arm', 'N_arm2', 'N_arm')[i % 3], .05); b.box((.6, .2, .14), (.05, 0, .16), 'glass_dark', .05, base=True); b.box((.08, .3, .12), (-.8, 0, .03), 'N_win', base=True); b.box((.3, .9, .08), (-.45, 0, .16), 'N_orange', base=True) if i % 4 == 0 else None; b.box((.25, .25, .3), (0, 0, -.3), 'hull_dark', base=True)
def strip(b, s, i, v, x0, x1, mat, w=.35, d=-.95, n=None):
    xs = np.linspace(x0, x1, n or max(2, int((x1 - x0) / 8) + 1)); b.pipe([surf(s, i, x, v, d) for x in xs], w / 2, 5, mat)
def hull(x0, x1, seed=1, holes=(), track=True, dors=True, tower=None, ribs=None, lower=True, deck=True, nofaces=()):
    """五層船殼：裝甲 armor、磁盾線圈 shield、流索骨架 frame、內艙 deck；甲板頂是彈射軌道 track"""
    for cut, FF in SIDE:
        FF = [f for f in FF if f not in nofaces]; d = D1 if cut else D2; n = 'cut' if cut else 'keep'; top = (-1, 0) if cut else (1, 0)
        b = Builder(); armor(b, FF, x0, x1, seed + cut, holes, skipf=(top,) if track and cut or (dors and not cut and ds(x0)[0] < 1.6 and ds(x1)[0] < 1.6) else ())
        for s in ((-1,) if cut else (1,)):
            strip(b, s, 2, .5, x0 + .3, x1 - .3, 'N_blue' if s < 0 else 'N_red', .5); strip(b, s, 1, .5, x0 + .3, x1 - .3, 'N_white', .3)
            if (s, 3) in FF: strip(b, s, 3, .33, x0 + .3, x1 - .3, 'N_white', .22)
        S.add(b, f'armor_{n}', 'armor', ex=d * (60 if cut else 42), t=(0, .45), cut=cut, ext=True)
        if track and (cut or not dors):
            b = Builder(); s = -1 if cut else 1; sheet(b, [top], x0, x1, .1, .5, 'N_deck'); W = float(dm('Wn' if cut else 'Wf', 0)); NT = 3 if cut else 2
            for j in range(NT):
                vc = (j + .85) / (NT + 1.15); hw = 2.5 / W
                slab(b, s, 0, x0, x1, vc - hw, vc + hw, 0, .3, 'N_track', 0); [strip(b, s, 0, vc + q * hw * .8, x0, x1, 'N_chrome', .34, -.42) for q in (-1, 1)]; strip(b, s, 0, vc, x0, x1, 'N_flow', .26, -.36)
                for x in np.arange(x0 + 2, x1, 4.):
                    with b.at(on(s, 0, x, vc, -.3)): b.box((.7, 5.6, .4), (0, 0, 0), 'hull_dark', .1, base=True); round(x) % 3 == 0 and b.box((.25, 1.6, .1), (0, 0, .4), 'N_white', base=True)
            if cut:                              # 左舷緣的護牆：一段一段斜切的白色裝甲
                rr = np.random.default_rng(seed + 55); x = x0
                while x < x1 - 1:
                    e = min(x1, x + rr.uniform(9, 20)); e = x1 if e > x1 - 5 else e; q = [(x + .1, .985), (e - .1, .985), (e - (1.6 if e < x1 else .1), .87), (x + (1.6 if x > x0 else .1), .87)]; plate(b, lambda a, c: surf(-1, 0, a, c, 0), q, rr.uniform(1.4, 2.6), 'N_arm' if rr.random() < .75 else 'N_arm2', np.array([0, -20, -30.]), .5, -.1); x = e
            for x in np.arange(x0 + 4, x1 - 2, 8.):
                for v in (.06, .4, .72):
                    with b.at(on(s, 0, x, v, 0)): b.box((3.2, .3, .16), (0, 0, 0), 'paint_white' if v < .9 else 'N_orange', base=True)
            S.add(b, f'track_{n}', 'track', ex=d * (74 if cut else 50) + np.array((0, 0, 10)), t=(0, .4), cut=cut, ext=True)
        b = Builder()
        for x in np.arange(x0 + 2, x1 - 1, 4.): poly_ring(b, FF, x, 1.35, .34, 'copper'); poly_ring(b, FF, x + 1, 1.3, .12, 'N_blue', 4)
        S.add(b, f'shield_{n}', 'shield', ex=d * (45 if cut else 30), t=(.1, .55), cut=cut)
        b = Builder(); xs = np.linspace(x0 + .7, x1 - .7, ribs or max(3, int(round((x1 - x0) / 7)) + 1))
        for x in xs: poly_ring(b, FF, x, 2.5, .5, 'frame_white', 6); poly_ring(b, FF, x, 3.7, .26, 'frame', 5)
        for s, i in FF:
            for v in (0., .5) if i in (0, 3, 4) else (0.,):
                a = [surf(s, i, x, v, 2.5) for x in xs]; c = [surf(s, i, x, v, 3.7) for x in xs]; b.pipe(a, .3, 6, 'N_flow' if v == 0 else 'frame_white'); b.pipe(c, .16, 5, 'frame')
                for k in range(len(xs) - 1): b.rod(a[k], c[k + 1], .12, 5, 'frame_white', caps=False); b.rod(surf(s, i, xs[k], 0, 2.6), surf(s, i, xs[k + 1], 1, 2.6), .13, 5, 'frame', caps=False)
        S.add(b, f'frame_{n}', 'frame', ex=d * (32 if cut else 19), t=(.2, .7), cut=cut)
        if deck:
            b = Builder(); G = [f for f in FF if f[1] not in (1, 2)]; sheet(b, G, x0 + .2, x1 - .2, 4.6, .3, 'N_in'); rng = np.random.default_rng(seed + 7 + cut)
            for s, i in G:
                for _ in range(int((x1 - x0) * 1.1)):
                    M = on(s, i, rng.uniform(x0 + 2, x1 - 2), rng.uniform(.06, .94), 4.9) @ R('x', 180)
                    with b.at(M): b.box((rng.uniform(.6, 3), rng.uniform(.5, 1.8), rng.uniform(.2, .9)), (0, 0, 0), ('tech', 'hull_grey', 'N_in', 'hull_dark', 'N_chrome')[rng.integers(5)], base=True)
            for x in np.linspace(x0 + 3, x1 - 3, max(2, int((x1 - x0) / 9))): poly_ring(b, G, x, 5.05, .13, 'light_warm', 4)
            S.add(b, f'deck_{n}', 'deck', ex=d * (20 if cut else 10), t=(.3, .8), cut=cut)
def spine(x0, x1, beam=True, r=3.2):
    """中央龍骨：流索束、磁浮幹線，中間是脈衝光束管"""
    for a, cut, d in ((KEEP, False, D2), (S.CUT, True, D1)):
        b = Builder(); b.tube(r - .4, r - .6, x0, x1, a, 48, 'hull_dark'); n = max(2, int((x1 - x0) / 4))
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; b.tube(r, r - .7, max(x0, x - .4), min(x1, x + .4), a, 48, 'N_arm' if i % 2 else 'N_chrome', .08)
        for i in range(12):
            q = i * 30 + 5
            if a[0] < q < a[1] or a[0] < q - 360 < a[1]: p = polar(q, r - .15)[:3, 3]; b.rod((x0, p[1], p[2]), (x1, p[1], p[2]), .22, 8, ('N_flow', 'steel', 'foil_gold', 'copper')[i % 4])
        S.add(b, f'spine_{"cut" if cut else "keep"}', 'spine', ex=d * (9 if cut else 4), t=(.55, 1), cut=cut, ext=True)
    b = Builder()
    if beam: b.cyl(.5, x0, x1, 20, 'plasma_core'); b.cyl(1.0, x0, x1, 24, 'plasma')
    else: b.cyl(1.4, x0, x1, 24, 'frame_white')
    for x in np.arange(x0 + 2, x1, 4.): b.tube(1.9, 1.2, x - .3, x + .3, seg=28, mat='copper')
    S.add(b, 'spine_core', 'spine')
def bulk(x, n=9):
    """隔艙壁：截面形狀的雙層框與放射拉桿"""
    for cut, FF in SIDE:
        d = D1 if cut else D2; b = Builder(); G = [f for f in FF if f[1] not in (1, 2)]; g = Builder()
        poly_ring(b, G, x, 5.4, .55, 'N_chrome', 8); poly_ring(b, G, x, 9.5, .3, 'hull_grey', 6); A = KEEP if not cut else S.CUT; b.tube(4.6, 3.3, x - .5, x + .5, A, 48, 'N_orange', .08)
        for s, i in G:
            for v in (.12, .5, .88) if i in (0, 3, 4) else (.5,):
                p = surf(s, i, x, v, 5.6); q = np.array([x, p[1], p[2]]); L = math.hypot(p[1], p[2]); u = np.array([x, p[1] / L * 4.5, p[2] / L * 4.5]); b.truss(u, q, .8, max(3, int(L / 3)), .1, 'frame_white', sides=3, seg=5)
        S.add(b, f'collar_{"c" if cut else "k"}{x:g}', 'collar', ex=d * (30 if cut else 0) + np.array((np.sign(x) * 6, 0, 0)), t=(.3, .9), cut=cut)
def views(h, r=42, cut=(), **k):
    d = max(h * 2 * 1.5, r * 2 * 1.6) + r; S.view('hero', (0, 0, 0), d * 1.2, -58, 18, 34); S.view('cut', (0, -4, -4), d * 1.12, -62, 20, 34, cut=True); S.view('ex', (0, -8, 8), d * 2.5, -60, 18, 34, explode=1)
    for i, v in enumerate(cut): S.view(f'in{i + 1}', *v, 34, cut=True)
def plain(h, seed, **k): hull(-h, h, seed, **k); k.get('dors', True) and dorsal(-h, h, seed); spine(-h, h); bulk(-h + .8); bulk(h - .8)
def ball(b, r, c=(0, 0, 0), mat='steel', seg=64, sq=1.):
    th = np.linspace(0, math.pi, seg // 2 + 1); ph = np.linspace(0, TAU, seg + 1); A, B_ = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(A) * np.cos(B_), np.sin(A) * np.sin(B_), np.cos(A)], -1).reshape(-1, 3); m = seg + 1; i, j = np.meshgrid(np.arange(seg // 2), np.arange(seg), indexing='ij'); o = (i * m + j).ravel()
    b.sph_uv = (0, 0, 0); b.mesh(D * r * (1, 1, sq) + np.array(c), np.stack([o, o + m, o + m + 1, o + 1], 1), mat, True); b.sph_c = getattr(b, 'sph_c', []) + [(b.n, tuple(b.M[:3, :3] @ np.array(c, float) + b.M[:3, 3]))]
