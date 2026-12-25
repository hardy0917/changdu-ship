"""M01 前導護盾：由前往後 冰磚 → 承座與軌道 → 石墨泡棉 → Whipple 間隙 → 主冰體 → 冷卻管 → 支撐桁架 → 磁帆線圈 → 推力錐架。
所有圓頂層都是同一條球冠曲線沿 X 平移，所以拆解時就是「一疊盤子往船頭抽開」。"""
import numpy as np, math, os, sys
import shiplib as S
from shiplib import *
sys.path.insert(0, os.path.join(S.ROOT, 'blender', 'modules'))
import M01_tex as TX
S.MATS['M01_face'] = dict(color='#ffffff', rough=1., metal=0., tex='M01_face', tile=[TX.SPAN, TX.SPAN], off=[.5, .5])
S.MATS['M01_foam'] = dict(color='#c9ccd6', rough=1., metal=.1, tex='M01_foam', tile=5, boost=1.25)
S.MATS['M01_foamface'] = dict(color='#ffffff', rough=1., metal=.05, tex='M01_foamface', tile=[TX.SPAN, TX.SPAN], off=[.5, .5], boost=1.7)
S.MATS['M01_white'] = dict(color='#e2e2dd', rough=.9, metal=.1, tex='hull', tile=24)
S.MATS['M01_ice'] = dict(color='#c3d6e0', rough=.8, metal=0., tex='ice', tile=5)

R0 = 85.7; XC = 14.3 - R0; RIM = TX.RIM; HUB = 5.4
def xs(r, o=0.): return XC + np.sqrt(R0 ** 2 - np.asarray(r, float) ** 2) - o         # 圓頂表面 (o=往後退多少)
def nrm(y, z): s = np.sqrt(R0 ** 2 - y * y - z * z); return np.array([s, y, z]) / R0
O_BR, O_GR, O_FO, O_GA, O_IC, O_CO = 1.4, 1.85, 3.3, 5.3, 9.3, 10.1                   # 各層背面的偏移量
SEC = ((KEEP, 'k', False), (CUT, 'c', True))
AXR = [30 + 60 * k for k in range(6)]                                                  # 徑向軌道角度
# 拆解：每一層往 +X 滑多遠
DX = dict(laser=206, brick=182, robot=182, rails=160, foam=140, gap=122, ice=102, cool=83, rim=66, truss=47, depot=23, coil=0, mount=0)
def ex(k, a, b): return dict(ex=(DX[k], 0, 0), t=(a, b))
def dome(b, o0, o1, a, mat, r0=HUB, r1=RIM, seg=144, n=14):
    r = np.linspace(r1, r0, n); b.lathe(np.vstack([np.c_[xs(r, o0), r], np.c_[xs(r, o1), r][::-1]]), a, seg, mat, closed=True)
def split(b, name, part, extm, **k):
    """把一個 Builder 依材質拆成 ext (遠看外觀) 與 int (細節) 兩個物件"""
    V = np.concatenate(b.V)
    for tag, test in (('', lambda n: n in extm), ('_d', lambda n: n not in extm)):
        q = Builder()
        for f, mi, sm in b.F:
            if not test(b.names[mi]): continue
            u, iv = np.unique(f, return_inverse=True); q.mesh(V[u], iv.reshape(f.shape), b.names[mi], sm)
        if q.V: S.add(q, name + tag, part, ext=(tag == ''), **k)
def rnd(seed): return np.random.default_rng(seed)
def inA(a, A): return ((np.asarray(a) - A[0]) % 360) < (A[1] - A[0])
def ang(y, z): return np.degrees(np.arctan2(y, z))
R_ = S.R
def pc(a, r, x=0.): return np.array([x, r * math.sin(rad(a)), r * math.cos(rad(a))])


# ------------------------------------------------------------------ 冰磚
def clip(P, n, d):
    """凸多邊形保留 n·p <= d 的一側"""
    out = []; m = len(P)
    for i in range(m):
        a, b = P[i], P[(i + 1) % m]; da, db = n @ a - d, n @ b - d
        if da <= 0: out.append(a)
        if da * db < 0: out.append(a + (b - a) * da / (da - db))
    return np.array(out)

L = TX.layout(); CR = TX.craters(); G = rnd(4)
HEX = np.array([[math.sin(rad(TX.CH + 30 + 60 * k)), math.cos(rad(TX.CH + 30 + 60 * k))] for k in range(6)]) * (TX.W / math.sqrt(3) - .045)
PL = [(np.array([math.cos(rad(a)), -math.sin(rad(a))]), a) for a in CUT]                # 切面法向 (y,z)
_dd = np.linspace(0, 1, 101); _F = np.cumsum(np.minimum(1, np.minimum(_dd / .22, (1 - _dd) / .16))); _F /= _F[-1]
def bowl(d): return 1 - np.interp(d, _dd, _F, right=1.)                                 # 坑剖面：等坡、收圓
def pit(y, z):
    h = np.zeros_like(y)
    for cy, cz, R, D in CR:
        d = np.hypot(y - cy, z - cz) / R; h += -D * bowl(d) + D * .14 * np.exp(-((d - 1.1) / .24) ** 2)
    return h
def brick(b, P, off, fine):
    """直柱冰磚：底在 O_BR，頂面跟著圓頂 + 坑洞起伏"""
    n = len(P); c = P.mean(0); e = np.roll(P, -1, 0) - P; k = np.linalg.norm(e, axis=1); P = P[k > .02]; n = len(P)
    if n < 3: return
    s = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if s > 0 else P[::-1]     # (y,z) 逆時針 = 朝 +X
    dd = np.linalg.norm(P - c, axis=1, keepdims=True); Q = c + (P - c) * np.maximum(0, 1 - .085 / dd)
    top = lambda q, extra=0.: np.maximum(xs(np.hypot(q[:, 0], q[:, 1])) + off + pit(q[:, 0], q[:, 1]) + extra * np.clip(1 + pit(q[:, 0], q[:, 1]) / .22, .15, 1), xs(np.hypot(q[:, 0], q[:, 1]), O_BR - .06))
    tp = top(P, -.085); bt = xs(np.hypot(P[:, 0], P[:, 1]), O_BR); i = np.arange(n); j = (i + 1) % n
    V = np.vstack([np.c_[bt, P], np.c_[tp, P]]); b.mesh(V, np.stack([i, j, j + n, i + n], 1), 'M01_ice')
    # 倒角 + 頂面
    if not fine:
        V = np.vstack([np.c_[tp, P], np.c_[top(Q), Q], [[top(c[None])[0], *c]]]); b.mesh(V, [np.stack([i, j, j + n, i + n], 1), np.stack([i + n, j + n, np.full(n, 2 * n)], 1)], 'M01_face')
    else:
        m = 3; q0 = np.repeat(Q, m, 0).reshape(n, m, 2); q1 = np.roll(Q, -1, 0)[:, None]; w = (np.arange(m) / m)[None, :, None]; edge = (q0 * (1 - w) + q1 * w).reshape(-1, 2); N = len(edge); Vs = []; Fs = []
        lev = [1, .66, .33]
        for l in lev: q = c + (edge - c) * l; Vs.append(np.c_[top(q), q])
        a = np.arange(N); a2 = (a + 1) % N
        for l in range(len(lev) - 1): Fs.append(np.stack([a + l * N, a2 + l * N, a2 + (l + 1) * N, a + (l + 1) * N], 1))
        Vs.append(np.array([[top(c[None])[0], *c]])); Fs = [np.concatenate(Fs), np.stack([a + (len(lev) - 1) * N, a2 + (len(lev) - 1) * N, np.full(N, len(lev) * N)], 1)]; b.mesh(np.vstack(Vs), Fs, 'M01_face')
        E = c + (np.repeat(P, m, 0).reshape(n, m, 2) * (1 - w) + np.roll(P, -1, 0)[:, None] * w).reshape(-1, 2) - c; b.mesh(np.vstack([np.c_[top(E, -.085), E], np.c_[top(edge), edge]]), np.stack([a, a2, a2 + N, a + N], 1), 'M01_face')

BK = {k: Builder() for k in ('k', 'c')}; holes = []
for y, z, r, age, st, sd in zip(L['y'], L['z'], L['r'], L['age'], L['state'], L['seed']):
    if st == 1: holes.append((y, z)); continue
    P = HEX + (y, z)
    if r + 1.0 > RIM:
        for t in np.arange(-6, 7) * .8: u = np.array([math.sin(rad(ang(y, z) + t)), math.cos(rad(ang(y, z) + t))]); P = clip(P, u, RIM) if len(P) > 2 else P
        if len(P) < 3: continue
    a = float(ang(y, z)); off = -.30 * age * (.5 + sd * .8) + (.05 if age < .1 else 0); fine = bool(np.any((np.hypot(CR[:, 0] - y, CR[:, 1] - z) < CR[:, 2] * 1.2 + .8) & (CR[:, 2] > .62)))
    # 剖面切口：跨在切面上的磚劈成兩半
    parts = [(P, 'c' if inA(a, CUT) else 'k')]
    for (n, pa) in PL:
        s = P @ n; along = P @ np.array([math.sin(rad(pa)), math.cos(rad(pa))])
        if s.min() < -1e-6 < 1e-6 < s.max() and along.min() > 0:
            ins = 1 if pa == CUT[0] else -1                                              # n 是 +a 方向
            parts = [(clip(P, -n * ins, 0), 'c'), (clip(P, n * ins, 0), 'k')]
    for q, w in parts:
        if len(q) >= 3: brick(BK[w], q, off, fine)
for A, k, c in SEC: S.add(BK[k], f'bricks_{k}', 'ice_brick', cut=c, ext=True, **ex('brick', 0, .55))

# ------------------------------------------------------------------ 承座與軌道
for A, k, c in SEC:
    b = Builder(); dome(b, O_BR + .02, O_GR, A, 'hex_dark'); 
    # 六角承座格的凸肋 (缺磚的地方看得到)
    S.add(b, f'socket_{k}', 'rails', cut=c, ext=True, **ex('rails', .04, .62))
b = {'k': Builder(), 'c': Builder()}; bolts = []; lamps = []
Rc = TX.W * TX.RING; hexv = [pc(a, Rc) for a in AXR]
def track(p0, p1, key, lift=.5):
    """沿圓頂表面的雙軌 + 枕木；p0,p1 是 (y,z)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L_ = np.linalg.norm(p1 - p0); n = max(2, int(L_ / 1.6)); d = (p1 - p0) / L_; sd = np.array([-d[1], d[0]]); q = p0 + np.linspace(0, 1, n + 1)[:, None] * (p1 - p0)
    for g in (-1, 1):
        e = q + sd * g * .30; P = np.c_[xs(np.hypot(e[:, 0], e[:, 1]), O_BR - lift), e]
        for u, v in zip(P, P[1:]): b[key].beam(u, v, .13, .16, 'steel')
    for i in range(int(L_ / .6)):
        c_ = p0 + d * (i + .5) * .6; N = nrm(*c_); M = np.eye(4); M[:3, 2] = N; X_ = np.array([0, *sd]); X_ = X_ - N * (X_ @ N); X_ /= np.linalg.norm(X_); M[:3, 0] = X_; M[:3, 1] = np.cross(N, X_); M[:3, 3] = (xs(np.hypot(*c_), O_BR - lift + .14), *c_); (bolts if i % 5 else lamps).append((M, key))
for a in AXR:
    key = 'c' if inA(a, CUT) else 'k'; u = pc(a, 1)[1:]; track(u * 5.6, u * (Rc - 1.7), key); track(u * (Rc + 1.7), u * (RIM - .3), key)
for i in range(6):
    p, q = hexv[i][1:], hexv[(i + 1) % 6][1:]; d = (q - p) / np.linalg.norm(q - p); p, q = p + d * 1.7, q - d * 1.7; am = AXR[i] + 30
    pcut = [pa for pa in CUT if inA(pa, (AXR[i], AXR[i] + 60))]
    if not pcut: track(p, q, 'c' if inA(am, CUT) else 'k')
    else:
        n = [n for n, pa in PL if pa == pcut[0]][0]; t = -(p @ n) / ((q - p) @ n); m = p + (q - p) * t; ka = 'c' if inA(AXR[i] % 360, CUT) else 'k'; track(p, m, ka); track(m, q, 'k' if ka == 'c' else 'c')
for A, k, c in SEC: S.add(b[k], f'track_{k}', 'rails', cut=c, **ex('rails', .04, .62))
sl = Builder(); sl.box((.98, .16, .1), mat='frame_dark'); lp = Builder(); lp.box((.1, .12, .12), (.45, 0, .06), 'light_warm'); lp.box((.1, .12, .12), (-.45, 0, .06), 'light_warm')
for A, k, c in SEC:
    S.inst(sl, [m for m, q in bolts if q == k], f'sleeper_{k}', 'rails', cut=c, **ex('rails', .04, .62)); S.inst(lp, [m for m, q in lamps if q == k], f'raillamp_{k}', 'rails', cut=c, ext=True, **ex('rails', .04, .62))
# 空格承座：框 + 四支夾爪
sk = Builder(); sk.prism(HEX * .97, .12, 'frame'); 
with sk.at(T(0, 0, .12)): sk.prism(HEX * .72, .10, 'tech_dark', .03); sk.cyl(.2, 0, .01, 12, 'frame')
for i in range(3):
    with sk.at(R('z', 60 * i * 2)): sk.box((.26, .16, .55), (.6, 0, .3), 'accent', .03)
def onface(y, z, o, roll=0):
    """圓頂上的局部座標：+Z=法線、+X=遠離軸心"""
    N = nrm(y, z); X_ = np.array([0, y, z]) / math.hypot(y, z); X_ = X_ - N * (X_ @ N); X_ /= np.linalg.norm(X_); M = np.eye(4); M[:3, 0] = X_; M[:3, 1] = np.cross(N, X_); M[:3, 2] = N; M[:3, 3] = (xs(math.hypot(y, z), o), y, z); return M @ R('z', roll) if roll else M
def flat(y, z, o): M = np.eye(4); M[:3, 0] = (0, 1, 0); M[:3, 1] = (0, 0, 1); M[:3, 2] = (1, 0, 0); M[:3, 3] = (xs(math.hypot(y, z), o), y, z); return M
hr = Builder()                                                                                            # 每塊冰磚底下的六角框
for r_, h_ in ((1., .16),):
    P_, Q_ = HEX * .985, HEX * .86
    for i in range(6):
        j = (i + 1) % 6; hr.mesh(np.array([[*P_[i], 0], [*P_[j], 0], [*P_[j], h_], [*P_[i], h_], [*Q_[i], 0], [*Q_[j], 0], [*Q_[j], h_], [*Q_[i], h_]]), np.array([[0, 1, 2, 3], [3, 2, 6, 7], [7, 6, 5, 4]]), 'frame')
hr.box((.34, .34, .14), (0, 0, .07), 'steel')
for A, k, c in SEC:
    S.inst(hr, [flat(y, z, O_BR + .03) for y, z in zip(L['y'], L['z']) if np.hypot(y, z) < RIM - .9 and inA(ang(y, z), A) and not (y, z) in holes], f'hexframe_{k}', 'rails', cut=c, **ex('rails', .04, .62))
for A, k, c in SEC:
    m = [flat(y, z, O_BR + .1) for y, z in holes if inA(ang(y, z), A)]
    S.inst(sk, m, f'emptysocket_{k}', 'rails', cut=c, **ex('rails', .04, .62))

# ------------------------------------------------------------------ 石墨泡棉
for A, k, c in SEC:
    b = Builder(); dome(b, O_GR + .18, O_FO, A, 'M01_foam'); r = np.linspace(RIM, HUB, 24)          # 正面單獨一張圖：大六角塊與濺射灰痕
    b.lathe(np.c_[xs(r, O_GR + .12), r], A, 160, 'M01_foamface')
    for q in (RIM, HUB): b.lathe([(xs(q, O_GR + .12), q), (xs(q, O_GR + .2), q)] if q > 20 else [(xs(q, O_GR + .2), q), (xs(q, O_GR + .12), q)][::-1], A, 160, 'M01_foam')
    S.add(b, f'foam_{k}', 'foam', cut=c, **ex('foam', .08, .68))

# ------------------------------------------------------------------ Whipple 間隙：撐柱 + 三道薄膜
st_ = Builder()
for i in range(3):
    with st_.at(R('z', 120 * i)): st_.rod((.42, 0, 0), (.1, 0, 1.9), .055, 6, 'frame_white')
st_.box((1.1, 1.1, .08), (0, 0, .02), 'frame', .02); st_.cyl(.01, 0, .01, 3); st_.box((.5, .5, .08), (0, 0, 1.92), 'frame', .02)
with st_.at(T(0, 0, .95), R('y', -90)): st_.tube(.4, .32, -.04, .04, seg=12, mat='accent')
pts = [(a + (r * 7) % 13, r) for r, n in ((7, 9), (11.5, 14), (16, 20), (20.5, 26), (25, 32), (29.5, 37), (34, 43), (38.6, 48)) for a in np.arange(n) * 360 / n]
for A, k, c in SEC:
    S.inst(st_, [onface(*pc(a, r)[1:], O_GA) for a, r in pts if inA(a, A) and not any(abs(((a - q + 180) % 360) - 180) < 5 and abs(r - Rc) < 2.6 for q in AXR)], f'strut_{k}', 'whipple', cut=c, **ex('gap', .12, .74))
    b = Builder(); dome(b, O_FO + .55, O_FO + .60, A, 'foil_silver', r1=RIM - .4); dome(b, O_FO + 1.22, O_FO + 1.27, A, 'foil_gold', r1=RIM - .4)
    for r in (HUB + .1, 14, 23, 32, RIM - .4): b.lathe([(xs(r, O_GA), r - .14), (xs(r, O_GA), r + .14), (xs(r, O_FO + .02), r + .14), (xs(r, O_FO + .02), r - .14)][::-1], A, 144, 'frame_white', closed=True, smooth=False)
    for i, (cy, cz, Rq, D) in enumerate(CR):                                                          # 被打穿的薄膜：破口翻邊，越後面越散
        if Rq < .7 or not inA(ang(cy, cz), A) or min(abs(((ang(cy, cz) - q + 180) % 360) - 180) for q in CUT) < 4: continue
        for o, m, sc_, n in ((O_FO + .54, 'foil_silver', .34, 1), (O_FO + 1.21, 'foil_gold', .16, 9)):
            for j in range(n):
                t = j * 2.4; u, w = (cy + Rq * .75 * math.sqrt(j / n) * math.cos(t), cz + Rq * .75 * math.sqrt(j / n) * math.sin(t)); rr = Rq * sc_ * (1 if n == 1 else .55 + .5 * ((j * 7) % 5) / 5)
                with b.at(onface(u, w, o)):
                    b.prism([(rr * math.cos(x) * (1 + .15 * math.sin(3 * x)), rr * math.sin(x) * (1 + .15 * math.sin(3 * x))) for x in np.arange(12) * TAU / 12], .012, 'carbon')
                    for x in range(8 if n == 1 else 5):
                        with b.at(R_('z', x * 360 / (8 if n == 1 else 5) + j * 20)): b.mesh([(rr * .95, -rr * .34, .01), (rr * .95, rr * .34, .01), (rr * 1.5, 0, rr * .5)], np.array([[0, 1, 2], [2, 1, 0]]), m)
    S.add(b, f'bumper_{k}', 'whipple', cut=c, **ex('gap', .12, .74))

# ------------------------------------------------------------------ 主冰體：鈦框 + 楔形冰塊 + 融冰管廊
IE = [HUB + .5, 12.5, 19.5, 26.5, 33.5, RIM - .6]; IN = [12, 24, 36, 48, 48]
for A, k, c in SEC:
    b = Builder(); g = rnd(2)
    dome(b, O_IC - .28, O_IC, A, 'frame', r1=RIM - .2)                                              # 背板
    for r in IE: 
        rr = np.array([r + .14, r - .14]); b.lathe(np.vstack([np.c_[xs(rr, O_GA + .05), rr], np.c_[xs(rr, O_IC), rr][::-1]]), A, 144, 'frame_white', closed=True, smooth=False)
    for i in range(5):
        da = 360 / IN[i]; r0, r1 = IE[i] + .22, IE[i + 1] - .22; rm = (r0 + r1) / 2; ga = math.degrees(.12 / rm)
        for j in range(IN[i]):
            a0 = 10 + j * da
            if not inA(a0 + da / 2, A): continue
            rr = np.linspace(r1, r0, 5); q = np.r_[rr[0], rr[0] - .2, rr[1:-1], rr[-1] + .2, rr[-1]]; o = np.r_[.42, .22, .22, .22, .22, .22, .42]; top = np.c_[xs(q, O_GA + o), q]
            # 冰塊分兩層，中間夾一道管廊
            mid = (O_GA + O_IC) / 2; bot = np.c_[xs(rr, mid - .30), rr][::-1]; b.lathe(np.vstack([top, bot]), (a0 + ga, a0 + da - ga), max(72, int(720 / da)), 'M01_ice', closed=True, sharp=25)
            b.lathe(np.vstack([np.c_[xs(rr, mid + .30), rr], np.c_[xs(rr, O_IC - .3), rr][::-1]]), (a0 + ga, a0 + da - ga), max(72, int(720 / da)), 'M01_ice', closed=True, sharp=25)
        for a0 in np.arange(IN[i]) * da + 10:                                                       # 徑向鈦隔板
            if inA(a0, A) and abs(((a0 - A[0] + 180) % 360) - 180) > .01:
                e = -ga / 2
                rr = np.array([r1, r0]); b.lathe(np.vstack([np.c_[xs(rr, O_GA + .12), rr], np.c_[xs(rr, O_IC - .2), rr][::-1]]), (a0 + e, a0 + e + ga), 360, 'frame_white', closed=True, smooth=False)
        for r in np.arange(r0 + .8, r1 - .3, 1.25): b.torus(r, .24, xs(r, mid), A, 144, 8, 'copper')         # 融冰/取水環管
    S.add(b, f'icecore_{k}', 'ice_core', cut=c, **ex('ice', .16, .80))

# ------------------------------------------------------------------ 冷卻與感測層
for A, k, c in SEC:
    b = Builder()
    for r in (7, 13, 19, 25, 31, 37): b.torus(r, .30, xs(r, O_IC + .42), A, 144, 10, 'steel'); b.torus(r + .75, .16, xs(r + .75, O_IC + .3), A, 144, 8, 'copper')
    for a in np.arange(24) * 15 + 2.5:
        if not inA(a, A): continue
        for q, m, w in ((0, 'steel', .22), (2.0, 'copper', .15)): r = np.linspace(6.8, 38.5, 12); b.pipe([pc(a + q * 13 / max(v, 13), v, xs(v, O_IC + .62)) for v in r], w, 8, m)
        for r in (13, 25, 37):
            with b.at(onface(*pc(a, r)[1:], O_IC + .95)): b.box((1.1, .8, .5), (0, 0, 0), 'tech' if r != 25 else 'accent_blue', .08); b.box((.3, .3, .12), (0, 0, -.3), 'light_green' if a % 60 > 30 else 'light_warm')
    S.add(b, f'cooling_{k}', 'cooling', cut=c, **ex('cool', .22, .84))

# ------------------------------------------------------------------ 支撐桁架盤 (前弦跟圓頂、後弦較平)
def fr(r): return float(xs(r, O_CO + .35))
def bk(r): return -8.4 + (r - 40) * -.10 if r > 26 else -7.0 + (26 - r) * .24
RT = [7.2, 12.5, 18.5, 25, 32, 39.4]
for A, k, c in SEC:
    b = Builder()
    for i, a in enumerate(np.arange(24) * 15 + 10):
        last = abs(((a - A[1] + 180) % 360) - 180) < .01
        if not (inA(a, A)) or (k == 'c' and abs(((a - A[0] + 180) % 360) - 180) < .01): 
            if not (k == 'k' and last): continue
        F_ = [pc(a, r, fr(r)) for r in RT]; B_ = [pc(a, r, bk(r)) for r in RT]
        for u, v in zip(F_, F_[1:]): b.beam(u, v, .42, .42, 'frame_white')
        for u, v in zip(B_, B_[1:]): b.beam(u, v, .5, .5, 'frame_white')
        for j in range(len(RT)): b.beam(F_[j], B_[j], .3, .3, 'frame_white')
        for j in range(len(RT) - 1): u, v = (F_[j], B_[j + 1]) if (j + i) % 2 else (B_[j], F_[j + 1]); b.rod(u, v, .13, 6, 'frame'); 
        for j in (1, 3, 5):
            with b.at(polar(a, RT[j], bk(RT[j]) - .1)): b.box((.5, .9, .9), (0, 0, 0), 'hull_grey', .1)
    for j, r in enumerate(RT):
        b.ring_frame(r + .25, .7, .75, bk(r), A, 144, 'frame_white', holes=int(4 * r) if j in (2, 4) else 0); b.torus(r, .16, fr(r), A, 144, 6, 'frame')
        if j < 5:
            a0s = [a for a in np.arange(24) * 15 + 10 if inA(a + 7.5, A)]
            for i, a in enumerate(a0s): u, v = pc(a, r, bk(r)), pc(a + 15, RT[j + 1], bk(RT[j + 1])); w, q = pc(a + 15, r, bk(r)), pc(a, RT[j + 1], bk(RT[j + 1])); b.rod(u, v, .09, 5, 'steel', caps=False); b.rod(w, q, .09, 5, 'steel', caps=False)
    S.add(b, f'truss_{k}', 'truss', cut=c, **ex('truss', .30, .92))

# ------------------------------------------------------------------ 護緣環
b0 = {}
for A, k, c in SEC:
    b = Builder(); xf_ = float(xs(RIM))
    b.lathe([(-8.6, RIM + .15), (-8.6, 40.9), (-7.9, 41.3), (xf_ - .5, 41.3), (xf_ + .15, 40.9), (xf_ + .25, RIM + .12), (xf_ - .4, RIM + .12)], A, 160, 'hull_dark', closed=True, smooth=False)
    n = 48; arcs = [10 + j * 7.5 for j in range(n) if inA(10 + j * 7.5 + 3.7, A)]; g = rnd(3)
    for j, a in enumerate(arcs):
        q = int(round((a - 10) / 7.5)); B = (a + .22, a + 7.28); m = 'accent' if q % 8 == 0 else ('hull_white' if q % 8 not in (3, 5) else 'hull_grey')
        b.tube(41.95, 41.2, xf_ - 2.9, xf_ - .55, B, 160, m, .1); b.tube(41.85, 41.2, -2.6, xf_ - 3.05, B, 160, 'hull_white' if q % 5 else 'hull_grey', .1); b.tube(41.95, 41.2, -7.6, -5.3, B, 160, 'hull_grey' if q % 3 else 'hull_dark', .1)
        with b.at(polar(a + 3.75, 41.3, -3.95)):                                                      # 中段凹槽：阻尼器與管線
            b.box((1.9, 1.5, .35), (0, 0, .1), 'tech_dark', .05); b.cyl(.22, -1.1, 1.1, 10, 'steel'); b.box((.3, .6, .5), (0, 1.3, .15), 'accent' if q % 4 == 2 else 'frame', .04)
        with b.at(polar(a, 41.2, xf_ - .3)): b.box((.5, .3, .5), (0, 0, .1), 'light_white' if q % 4 == 0 else 'frame_dark')
        if q % 4 == 0:
            with b.at(polar(a, 41.5, -4)): b.box((8.2, .55, .7), (0, 0, 0), 'frame', .1)
    b.torus(41.35, .2, -2.45, A, 160, 8, 'copper'); b.torus(41.35, .2, -5.35, A, 160, 8, 'steel')
    split(b, f'rim_{k}', 'rim', ('hull_dark', 'hull_white', 'hull_grey', 'accent'), cut=c, **ex('rim', .26, .88))

# ------------------------------------------------------------------ 除塵雷射 / 電漿發射器：中央主炮 + 六座節點塔
b = Builder(); X = 14.3
b.lathe([(X - 3.6, 5.2), (X - .75, 5.2), (X + .05, 4.75), (X + .35, 4.3), (X + .35, 3.75), (X - .5, 3.45), (X - 3.6, 3.45)], seg=96, mat='M01_white', closed=True, smooth=False)
b.tube(5.28, 4.9, X - 2.5, X - 1.9, seg=96, mat='accent'); b.lathe([(X - 1.25, 3.5), (X - 1.25, 0)], seg=72, mat='tech_dark')
for i in range(24):
    with b.at(polar(i * 15, 4.55, X + .12), R('y', 28)): b.box((.55, .5, .2), (0, 0, 0), 'hull_grey' if i % 4 else 'accent', .05)
for i in range(12):
    with b.at(polar(i * 30 + 15, 5.2, X - 1.3)): b.box((1.5, .8, .35), (0, 0, .05), 'hull_dark', .08)
def lens(b, r, x, ring='hull_grey', core='light_blue'):
    b.lathe([(x - 2.6, r), (x - .1, r), (x, r - .08), (x, r * .84), (x - .5, r * .74), (x - 2.6, r * .74)], seg=48, mat=ring, closed=True, smooth=False); b.lathe([(x - .62, r * .76), (x - .5, r * .5), (x - .45, 0)], seg=40, mat='glass_dark'); b.torus(r * .60, r * .045, x - .55, seg=40, tube=6, mat=core)
    b.cyl(r * .22, x - .8, x - .42, 20, core); b.torus(r * .9, r * .05, x + .01, seg=48, tube=6, mat='brass')
    for i in range(8):
        with b.at(R('x', i * 45)): b.box((.12, r * .08, r * .24), (x - .5, 0, r * .63), 'frame_dark')
lens(b, 1.62, X + .25, 'M01_white')
for i in range(6):
    with b.at(T(0, *pc(i * 60, 2.52)[1:])): lens(b, .78, X - .1)
    with b.at(polar(i * 60 + 30, 2.95, X - 1.25)): b.box((.7, .5, .35), (.2, 0, 0), 'tech', .05); b.cyl(.14, 0, 1.0, 10, 'copper')
# 砲管：貫穿各層的筒身
b.tube(5.0, 4.6, O_FO * 0 + 5.2, X - 3.6, seg=72, mat='hull_grey')
for x in (6.0, 7.6, 9.2): b.tube(5.15, 4.9, x, x + .35, seg=72, mat='frame_dark')
for i in range(6):
    with b.at(T(0, *pc(i * 60, 2.52)[1:])): b.cyl(.6, 4.2, X - 2.6, 20, 'steel'); [b.torus(.68, .1, x, seg=20, tube=6, mat='copper') for x in np.arange(4.6, 11, .8)]
b.cyl(1.3, 3.4, X - 2.2, 32, 'foil_gold'); [b.torus(1.5, .16, x, seg=32, tube=8, mat='copper') for x in np.arange(4, 11, .62)]
split(b, 'laser_main', 'laser', ('M01_white', 'hull_grey', 'glass_dark', 'light_blue', 'accent'), **ex('laser', 0, .5))
for key, C_ in (('k', False), ('c', True)):
    b = Builder()
    for a in AXR:
        if ('c' if inA(a, CUT) else 'k') != key: continue
        y, z = pc(a, Rc)[1:]; M = np.eye(4); M[:3, 3] = (float(xs(Rc)), y, z)
        with b.at(M):
            b.tube(1.72, 1.2, -1.55, .15, seg=36, mat='hull_grey', bevel=.12); b.tube(1.8, 1.6, -.5, -.2, seg=36, mat='accent'); b.cyl(1.2, -1.5, -.25, 32, 'tech_dark')
            for i in range(6):
                with b.at(polar(i * 60, 1.46, .15)): b.box((.18, .3, .22), (0, 0, 0), 'frame_dark', .03)
            b.sphere(.98, (.05, 0, 0), 32, 'M01_white')
            with b.at(T(.05, 0, 0), R('z', 6 * math.sin(a)), R('y', 7 * math.cos(a * 2))): b.tube(.52, .34, .5, 1.75, seg=24, mat='hull_dark', bevel=.05); b.cyl(.33, .4, 1.5, 20, 'light_blue'); b.torus(.53, .07, 1.2, seg=24, tube=6, mat='brass'); b.box((1.0, .3, .22), (.9, 0, .62), 'tech', .04); b.box((1.0, .3, .22), (.9, 0, -.62), 'tech', .04)
            b.cyl(.85, -9.6, -1.5, 24, 'steel'); [b.tube(1.0, .8, x, x + .25, seg=24, mat='frame_dark') for x in (-3, -4.8, -7, -9)]; b.cyl(1.35, -11, -9.5, 24, 'tech', .15); b.tube(1.42, 1.3, -10.5, -10.1, seg=24, mat='light_blue')
    split(b, f'laser_node_{key}', 'laser', ('M01_white', 'hull_grey', 'light_blue', 'accent'), cut=C_, **ex('laser', 0, .5))

# ------------------------------------------------------------------ 換磚機器人
def robot(b, brick_=True, reach=1.75, swing=0):
    """局部 +X 沿軌道、+Z 離開護盾面。車身約 150 m 長"""
    b.box((1.5, .92, .30), (0, 0, .28), 'accent', .06); b.box((1.1, .7, .16), (0, 0, .50), 'hull_dark', .04); b.box((.34, .6, .28), (-.5, 0, .6), 'tech', .04)
    for x in (-.55, .55):
        for y in (-.32, .32): b.box((.36, .16, .2), (x, y, .08), 'frame_dark', .03)
    b.box((.05, .5, .07), (.76, 0, .3), 'light_white'); b.box((.05, .5, .05), (-.76, 0, .3), 'light_red')
    with b.at(T(.25, 0, .56), R('z', swing)):
        b.tube(.3, 0, -.0, .01, seg=8); 
        with b.at(R('y', -90)): b.cyl(.30, 0, .22, 20, 'hull_grey', .03)
        p = [np.array(v, float) for v in ((0, 0, .2), (.3, 0, 1.75), (reach, 0, 2.6), (reach, 0, 1.95))]
        for g in (-.13, .13): b.beam(p[0] + (0, g, 0), p[1] + (0, g, 0), .10, .16, 'hull_white', .02)
        b.beam(p[1], p[2], .17, .2, 'hull_white', .03); b.rod(p[2], p[3], .08, 10, 'steel')
        for q in p[:3]:
            with b.at(T(*q), R('z', 90)): b.cyl(.17, -.2, .2, 16, 'frame_dark', .03)
        b.rod((.04, 0, .75), (.9, 0, 2.0), .045, 8, 'steel')
        with b.at(T(*p[3])):
            b.box((.7, .7, .12), (0, 0, 0), 'frame', .03)
            for i in range(3):
                with b.at(R('z', 120 * i)): b.box((.5, .12, .1), (.45, 0, -.02), 'accent', .02); b.box((.1, .16, .4), (.72, 0, -.2), 'accent', .02)
            if brick_:
                with b.at(T(0, 0, -1.42), R('z', 0)): b.prism(HEX * .80, 1.32, 'M01_ice', .06)
def rail_frame(a, r, o=O_BR - .62): return onface(*pc(a, r)[1:], o)
def hexrail(i, t):
    p, q = hexv[i][1:], hexv[(i + 1) % 6][1:]; c_ = p + (q - p) * t; M = onface(*c_, O_BR - .62); d = np.array([0, *(q - p)]) / np.linalg.norm(q - p); N = M[:3, 2]; X_ = d - N * (d @ N); X_ /= np.linalg.norm(X_); M[:3, 0] = X_; M[:3, 1] = np.cross(N, X_); return M
RB = [(rail_frame(-90, 13.2), True, 100, 1.9), (rail_frame(-90, 17.4), False, 170, 1.4), (hexrail(3, .44), True, 80, 1.8), (hexrail(3, .60), True, -95, 1.7), (rail_frame(90, 28.5), False, 95, 1.8), (hexrail(0, .74), True, -95, 1.7),
      (rail_frame(-30, 31.6), True, -90, 1.9), (rail_frame(-30, 13), False, 175, 1.3), (rail_frame(30, 33), True, 90, 1.8), (rail_frame(150, 31), False, 180, 1.3), (hexrail(2, .1), True, 95, 1.7), (rail_frame(210, 18), True, 85, 1.8), (hexrail(4, .7), False, 0, 1.4), (hexrail(1, .5), True, 175, 1.3)]
for A, k, c in SEC:
    b = Builder()
    for M, br, sw, rc in RB:
        if inA(ang(M[1, 3], M[2, 3]), A):
            with b.at(M): robot(b, br, rc, sw)
    S.add(b, f'robots_{k}', 'robot', cut=c, ex=(DX['robot'] - 6, 0, 0), t=(0, .56))

# ------------------------------------------------------------------ 後方：冰磚庫、環形車廠、雷射電源
def depot(b, a):
    """一座冰磚庫 (局部 +X=船頭, +Z=徑向外)：托架上一疊疊冰磚 + 鑄冰廠"""
    b.box((.5, 6.6, 6.2), (-1.6, 0, 0), 'frame', .1); b.box((.12, 6.0, 5.6), (-1.3, 0, 0), 'tech_dark')
    for y in (-3.2, 3.2): b.beam((-1.6, y, -3), (2.2, y, -3), .22, .22, 'frame'); b.beam((-1.6, y, 3), (2.2, y, 3), .22, .22, 'frame'); b.beam((2.2, y, -3), (2.2, y, 3), .18, .18, 'frame')
    b.box((2.6, 1.5, 6.4), (.1, 0, 0), 'hull_white', .15)
    for z in (-2.2, 0, 2.2): b.box((.1, 1.0, .5), (1.42, 0, z), 'shipwin'); b.cyl(.0001, 0, .001, 3)
    b.box((.5, .5, 5.8), (1.5, 0, 0), 'frame_dark', .05); b.box((.12, 1.52, .3), (1.42, 0, 1.1), 'accent')
dm = [40, 100, 160, 220, -20, -80]
for A, k, c in SEC:
    b = Builder(); br = []
    for a in dm:
        if not inA(a, A): continue
        with b.at(polar(a, 17.2, -3.2)): depot(b, a)
        for y in (-2.35, 2.35, -1.25 * 1.0 - .0, ):
            pass
        for y in (-2.45, 2.45):
            for z in (-2.3, -.75, .8, 2.35):
                for x in range(2): br.append(polar(a, 17.2, -4.35 + x * 1.5) @ T(0, y, z) @ R('y', 90) @ R('z', 90))
    # 環形維修軌與列車
    for r in (22.3, 23.3): b.torus(r, .13, -5.0, A, 144, 6, 'steel')
    for a in np.arange(72) * 5 + 12.5:
        if inA(a, A): b.boxes(polar(np.array([a]), 22.0, -5.25), (.3, .35, 1.6), 'frame_dark')
    for a in (25, 62, 118, 135, 176, 201, 238, -5, -48, -57, -102):
        if inA(a, A):
            with b.at(polar(a, 22.8, -4.6), R('z', 90)): b.box((2.4, .8, 1.1), (0, 0, 0), 'hull_white', .12); b.box((2.42, .3, .3), (0, .3, .2), 'shipwin'); b.box((.5, .82, 1.12), (.9, 0, 0), 'accent', .1); b.box((1.6, .1, .9), (0, .45, 0), 'hull_grey', .05)
    for a in (70, 130, 190, 250, 10.001, -50, -110):                                                    # 輻射走道
        if inA(a, A) and a not in (10.001, 250): b.beam(pc(a, 9, -4.2), pc(a, 22.4, -5.2), .7, .5, 'hull_grey', .08); b.beam(pc(a, 9, -3.9), pc(a, 22.4, -4.9), .3, .1, 'light_warm')
    S.add(b, f'depot_{k}', 'depot', cut=c, **ex('depot', .36, .96))
    bp = Builder(); bp.prism(HEX * .82, 1.3, 'M01_ice', .06); S.inst(bp, br, f'depot_bricks_{k}', 'depot', cut=c, **ex('depot', .36, .96))
b = Builder()                                                                                            # 雷射電源與電容 (軸上，整顆保留)
b.cyl(2.7, -7.6, 2.6, 48, 'hull_grey', .2); b.tube(3.6, 2.6, .2, 1.4, seg=48, mat='tech', bevel=.1); b.tube(3.4, 2.6, -7.4, -6.6, seg=48, mat='hull_dark', bevel=.1); b.tube(2.85, 2.65, -1.2, -.8, seg=48, mat='light_blue'); b.tube(2.85, 2.65, -5.6, -5.3, seg=48, mat='accent')
for i in range(18):
    for x in (-5.0, -2.6):
        with b.at(polar(i * 20, 3.55, x)): b.cyl(.48, -.95, .95, 16, 'foil_gold' if i % 3 else 'copper', .08); b.cyl(.2, .95, 1.15, 10, 'steel'); b.box((.3, .2, .8), (0, 0, -.5), 'frame_dark')
for i in range(6):
    p = pc(i * 60, 2.52); b.pipe([pc(i * 60, 2.4, 1.2), pc(i * 60, 2.52, 2.6), pc(i * 60, 2.52, 3.4)], .22, 8, 'copper'); q = AXR[i]; b.pipe([pc(q, 3.6, .8), pc(q, 5.6, .8), pc(q, 6.2, -1.2), pc(q, 8.5, -1.6)], .2, 8, 'copper', bend=.6)
S.add(b, 'laser_power', 'power', **ex('depot', .36, .96))

# ------------------------------------------------------------------ 磁帆線圈 (收納狀態)
for A, k, c in SEC:
    b = Builder()
    b.lathe([(-13.3, 36.2), (-13.3, 40.0), (-12.9, 40.4), (-10.2, 40.4), (-9.8, 40.0), (-9.8, 36.2), (-10.3, 36.2), (-10.3, 39.8), (-12.8, 39.8), (-12.8, 36.2)], A, 160, 'hull_grey', closed=True, smooth=False)   # U 形收納槽 (開口朝內)
    for i in range(4):
        for j in range(5): b.torus(39.3 - i * .74, .30, -12.35 + j * .40 + (i % 2) * .2, A, 144, 8, 'copper' if (i + j) % 3 else 'brass')
    b.torus(36.4, .22, -10.05, A, 144, 8, 'steel'); b.torus(36.4, .22, -13.05, A, 144, 8, 'steel')
    for i, a in enumerate(np.arange(12) * 30 + 25):
        if not inA(a, A): continue
        with b.at(polar(a, 40.3, -11.55)):                                                             # 釋放艙：火箭牽引把線圈拉開
            b.box((3.9, 3.2, 1.0), (0, 0, .15), 'hull_white', .2); b.box((3.95, .5, .6), (0, 0, .2), 'accent', .06); b.box((1.2, .9, .3), (0, 1.0, .7), 'hull_dark', .05); b.box((1.2, .9, .3), (0, -1.0, .7), 'hull_dark', .05)
            for x in (-.35, .35): b.cyl(.0001, 0, .001, 3)
        with b.at(polar(a, 34.4, -11.55), R('y', 0)): 
            with b.at(R('z', 90)): b.cyl(1.25, -1.0, 1.0, 28, 'frame', .1); b.cyl(.95, -1.12, 1.12, 24, 'copper', .05); b.cyl(.35, -1.4, 1.4, 14, 'steel')
            b.box((.4, 2.9, 1.8), (-1.5, 0, .9), 'frame_dark', .06); b.box((.4, 2.9, 1.8), (1.5, 0, .9), 'frame_dark', .06)
        b.beam(pc(a, 36.6, -9.7), pc(a, 36.2, -8.9), .8, .8, 'frame')
    for a in np.arange(48) * 7.5 + 13.7:
        if inA(a, A): b.boxes(polar(np.array([a]), 40.38, -11.55), (3.5, .35, .25), 'frame_dark')
    split(b, f'coil_{k}', 'coil', ('hull_grey', 'hull_white', 'accent'), cut=c, ex=(DX['coil'], 0, 0), t=(.5, 1))

# ------------------------------------------------------------------ 推力錐架與減震器 (接回脊柱)
b = Builder(); ra, rb_ = 28.5, 10.6; xa, xb = -8.6, -13.9
b.ring_frame(ra + .6, 1.0, 1.4, xa, seg=128, mat='frame_white', holes=60); b.ring_frame(rb_ + .4, 1.2, 1.6, xb, seg=72, mat='frame_white', holes=24); b.ring_frame(19.9, .7, .9, (xa + xb) / 2 + .1, seg=96, mat='frame')
for i in range(24):
    a = i * 15 + 2.5; u, v = pc(a, ra, xa), pc(a, rb_, xb); m = v + (u - v) * .42; b.rod(v, m, .42, 12, 'hull_white'); b.rod(m, u, .24, 10, 'steel'); b.rod(v + (u - v) * .38, v + (u - v) * .44, .5, 12, 'accent' if i % 4 == 0 else 'frame_dark'); b.sphere(.5, u, 12, 'frame_dark')
    b.rod(pc(a, 19.6, (xa + xb) / 2), pc(a + 15, 19.6, (xa + xb) / 2), .12, 6, 'frame'); b.rod(pc(a, ra, xa), pc(a + 15, rb_, xb), .10, 6, 'frame', caps=False)
b.lathe([(-14.4, 9.2), (-14.4, 11.6), (-13.6, 12.2), (-13.0, 11.4), (-13.0, 9.2)], seg=72, mat='hull_grey', closed=True, smooth=False)
for i in range(8): p, q = pc(i * 45 + 22.5, 3.2, -8.6), pc(i * 45 + 22.5, 9.4, -13.4); b.beam(p, q, .5, .5, 'frame_white')
b.tube(3.9, 3.3, -9.2, -8.2, seg=48, mat='hull_dark', bevel=.1)
split(b, 'mount', 'mount', ('hull_grey', 'hull_white', 'frame_white', 'hull_dark'), ex=(DX['mount'], 0, 0))
S.spine(-15, -9); S.collar(-15)

S.light((-1, -20, 12), '#ffe2b8', .8, 26); S.light((2, 14, 14), '#cfe4ff', .7, 26); S.light((40, -34, 26), '#eaf2ff', 1.2, 60)
S.anchor('ice_brick', (12, -14, 14)); S.anchor('laser', (14.6, 0, 0))
S.view('hero', target=(-1, 0, 0), dist=236, az=-33, el=13); S.view('cut', target=(-1, 0, 0), dist=232, az=-52, el=21, cut=True)
S.view('ex', target=(97, 0, -3), dist=430, az=-66, el=15, explode=1); S.view('in1', target=(2, -6, 17), dist=48, az=-72, el=10, cut=True); S.view('in2', target=(-4, -14, -8), dist=52, az=-64, el=30, cut=True)
S.view('face', target=(12, -14, 6), dist=34, az=-28, el=16); S.view('back', target=(-2, 0, 0), dist=150, az=-140, el=16)

if os.environ.get('F_DBG'):
    for o in S.ST.objs: print('EXPORT?', o.name, o['ext'], len(o.data.materials), sum(len(p.vertices) - 2 for p in o.data.polygons), len(S.ST.inst[o['inst']][1]) if 'inst' in o else 1)
