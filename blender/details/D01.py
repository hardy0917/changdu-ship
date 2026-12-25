"""D01 護盾剖面：從前導護盾鑽下來的角柱 (寬約 31 m)，+Z = 迎向前方的撞擊面。各層真實厚度是幾十到幾百公尺，這裡每層只截幾公尺。
右半邊沿 y=0 切平，切面正好通過撞擊坑；左半邊做成階梯，每一層都露出頂面可以站人。"""
import numpy as np, math, os, sys
import shiplib as S
from shiplib import *
sys.path.insert(0, os.path.join(S.ROOT, 'blender', 'details'))
CR = [(4.4, 0., 5.0, 3.0), (.4, 9.2, 1.7, .75), (9.9, 7.9, 1.2, .5), (-5.2, 5.6, .9, .35), (-1.3, 3.6, .7, .28), (12.6, 3.2, .8, .3), (5.9, 11.6, .8, .3), (-3.9, 10.6, .55, .2), (8.0, 4.9, .5, .2)]   # 與 D01_tex.py 同一份
SPN = 34.
S.MATS['D01_top'] = dict(color='#ffffff', rough=1., metal=0., tex='D01_top', tile=[SPN, SPN], off=[.5, .5])
S.MATS['D01_sec'] = dict(color='#ffffff', rough=1., metal=0., tex='D01_sec', tile=[SPN, SPN], off=[.5, 0])
S.MATS['M01_foam'] = dict(color='#c9ccd6', rough=1., metal=.1, tex='M01_foam', tile=2.6, boost=1.25)
S.MATS['D01_foam2'] = dict(color='#9a9ca6', rough=1., metal=.1, tex='M01_foam', tile=1.7, boost=1.1)
S.MATS['D01_melt'] = dict(color='#0f1418', rough=.25, metal=.1, tex=None, tile=4)
S.MATS['D01_plume'] = dict(color='#ffb27a', rough=1, metal=0, tex=None, tile=4, opacity=.10, emissive='#ff8a3c', estr=.5)
g = np.random.default_rng(7); R_ = S.R
P = 4.4; HR = 16.2; XL = -1.6                                            # 子磚寬、角柱外接半徑、左側階梯的右界
Z = dict(truss=(0, 4.6), cool=(4.6, 5.9), sensor=(5.9, 6.3), honey=(6.3, 8.0), ice=(8.0, 12.6), gap=(12.6, 16.8), foam=(16.8, 20.0), sock=(20.0, 21.0), brick=(21.0, 25.4))
ST_ = dict(brick=0., sock=2.3, foam=4.4, gap=6.3, ice=8.9, honey=10.8, sensor=12.1, cool=13.1, truss=14.0)   # 階梯往前伸多少
EX = dict(brick=27.5, sock=22.6, foam=18, gap=13.2, ice=9.4, honey=6.4, sensor=4.2, cool=2.2, truss=0)
TM = dict(brick=(0, .5), sock=(.05, .56), foam=(.12, .62), gap=(.2, .7), ice=(.28, .78), honey=(.36, .85), sensor=(.44, .92), cool=(.52, 1), truss=(0, 1))
def kw(k, dx=0, dy=0): return dict(ex=(dx, dy, EX[k]), t=TM[k])
XC, YC = 4.4, 0.


def clip(Q, n, d):
    out = []; m = len(Q)
    for i in range(m):
        a, b = Q[i], Q[(i + 1) % m]; da, db = np.dot(n, a) - d, np.dot(n, b) - d
        if da <= 1e-9: out.append(a)
        if da * db < -1e-12: out.append(a + (b - a) * da / (da - db))
    return np.array(out).reshape(-1, 2)
HEXO = [(np.array([math.cos(rad(30 + 60 * k)), math.sin(rad(30 + 60 * k))]), HR * math.sqrt(3) / 2) for k in range(6)]
def regions(s): return [[(np.array([0, -1.]), 0.)], [(np.array([0, 1.]), 0.), (np.array([0, -1.]), s), (np.array([1., 0]), XL)]] if s > 0 else [[(np.array([0, -1.]), 0.)]]
def cells(pitch, s, gap, off=(0, 0), hexclip=True):
    """六角格 (列沿 X)，內縮 gap/2，再裁到 L 形平面"""
    H = np.array([[math.sin(rad(60 * k)), math.cos(rad(60 * k))] for k in range(6)])[::-1] * (pitch - gap) / math.sqrt(3); out = []; n = int(20 / pitch * 1.3) + 2
    for q in range(-n, n + 1):
        for p in range(-n, n + 1):
            c = np.array([pitch * (q + p / 2), pitch * p * math.sqrt(3) / 2]) + off
            if np.hypot(*c) > HR + pitch: continue
            for reg in regions(s):
                Q = H + c
                for nn, d in (HEXO if hexclip else []) + reg:
                    if len(Q) > 2: Q = clip(Q, nn, d)
                if len(Q) > 2 and abs(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])) > .12: out.append((c, Q))
    return out
def plan(s, notch=0., inset=0.):
    """整片 L 形平面 (可在撞擊點挖半圓孔)"""
    h = (HR - inset); fy = h * math.sqrt(3) / 2; hx = lambda y: h - abs(y) / math.sqrt(3); s = min(s, fy) if s > 0 else 0
    A = [(hx(0), 0), (hx(fy), fy), (-hx(fy), fy), (-hx(0), 0)]
    if s > 0: A += [(-hx(s), -s), (XL, -s), (XL, 0)]
    if notch > 0:
        k = 14; w = 1 + .10 * np.sin(np.arange(k + 1) * 2.3 + notch * 7); A += [(XC - notch * w[i] * math.cos(math.pi * i / k), notch * w[i] * math.sin(math.pi * i / k)) for i in range(k + 1)]
    return np.array(A)


# ------------------------------------------------------------------ 冰磚 (可更換的子磚)
Z0, Z1 = Z['brick']
_dd = np.linspace(0, 1, 101); _sl = np.minimum(1, np.minimum(_dd / .22, (1 - _dd) / .16)); _F = np.cumsum(_sl); _F /= _F[-1]
def bowl(d): return 1 - np.interp(d, _dd, _F, right=1.)                 # 坑的剖面：坡度固定、邊緣與坑底收圓 (坡度 < 45°，貼圖才不會跳軸)
def pit(q):
    h = np.zeros(len(q)); 
    for x, y, r, D in CR:
        d = np.hypot(q[:, 0] - x, q[:, 1] - y) / r; h += -D * bowl(d) + D * .08 * np.exp(-((d - 1.12) / .16) ** 2)
    h += .06 * np.sin(q[:, 0] * 2.1 + q[:, 1]) * np.sin(q[:, 1] * 1.7 - q[:, 0] * .6)
    return np.maximum(h, -(Z1 - Z0) + .3)
def core_brick(b, Q, off=0.):
    """撞擊坑正中央的磚 (半塊)：以孔道為圓心的放射網格，切面輪廓就是坑的剖面"""
    c = np.array([XC, YC]); q = Q - c; f0 = [math.atan2(max(y, 0), x) for x, y in q]; F_ = np.unique(np.round(np.r_[np.linspace(0, math.pi, 49), f0], 5)); n = len(q); rb = []
    for f in F_:
        d = np.array([math.cos(f), math.sin(f)]); best = 9.
        for i in range(n):
            a, e = q[i], q[(i + 1) % n] - q[i]; den = d[0] * e[1] - d[1] * e[0]
            if abs(den) < 1e-9: continue
            t = (a[0] * e[1] - a[1] * e[0]) / den; w = (a[0] * d[1] - a[1] * d[0]) / den
            if t > .1 and -1e-4 <= w <= 1.0001: best = min(best, t)
        rb.append(best)
    rb = np.array(rb); m = 12; lv = np.linspace(0, 1, m) ** 1.0; Rr = .70 + (rb[:, None] - .70) * lv; X = c[0] + Rr * np.cos(F_)[:, None]; Y = c[1] + Rr * np.sin(F_)[:, None]
    zt = Z1 + off + pit(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape); k = len(F_); V = np.stack([X, Y, zt], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(k - 1), np.arange(m - 1), indexing='ij'); o = (i * m + j).ravel(); b.mesh(V, np.stack([o, o + 1, o + m + 1, o + m], 1), 'D01_top', True)
    B_ = np.stack([X, Y, np.full_like(X, Z0)], -1); T_ = np.stack([X, Y, zt], -1); j = np.arange(m - 1)
    for r, fl in ((0, 1), (-1, -1)): f = np.stack([j, j + 1, j + 1 + m, j + m], 1); b.mesh(np.vstack([B_[r], T_[r]]), f[:, ::fl], 'D01_sec')
    i = np.arange(k - 1); b.mesh(np.vstack([B_[:, -1], T_[:, -1]]), np.stack([i, i + 1, i + 1 + k, i + k], 1), 'D01_sec'); return float(zt[:, 0].mean())
def brick(b, Q, cen, off=0., core=False, m=9):
    n = len(Q); c = np.array([XC, YC]) if core else Q.mean(0); 
    w = (np.arange(m) / m)[None, :, None]; ed = lambda A: (A[:, None] * (1 - w) + np.roll(A, -1, 0)[:, None] * w).reshape(-1, 2)
    if core: Q = np.array([q for q in Q]); 
    dd = np.linalg.norm(Q - Q.mean(0), axis=1, keepdims=True); I = Q.mean(0) + (Q - Q.mean(0)) * (1 - .10 / dd)
    if core: I[:, 1] = np.maximum(I[:, 1], 0); I[Q[:, 1] < 1e-6, 1] = 0
    E, F = ed(Q), ed(I); N = len(E); a = np.arange(N); a2 = (a + 1) % N; zt = lambda q, e=0: Z1 + off + pit(q) + e * np.clip(1 + pit(q) / .35, .12, 1)
    b.mesh(np.vstack([np.c_[E, np.full(N, Z0)], np.c_[E, np.maximum(zt(E, -.08), Z0 + .01)]]), np.stack([a, a2, a2 + N, a + N], 1), 'D01_sec')
    b.mesh(np.c_[Q, np.full(n, Z0)], np.arange(n)[None, ::-1], 'D01_sec'); b.mesh(np.vstack([np.c_[E, zt(E, -.08)], np.c_[F, zt(F)]]), np.stack([a, a2, a2 + N, a + N], 1), 'D01_top')
    lev = [1, .9, .8, .7, .6, .5, .4, .31, .28, .0] if core else [1, .84, .68, .52, .36, .18, 0]; V = []; Fs = []
    for l in lev: q = c + (F - c) * l; V.append(np.c_[q, zt(q)])
    for l in range(len(lev) - 1): Fs.append(np.stack([a + l * N, a2 + l * N, a2 + (l + 1) * N, a + (l + 1) * N], 1))
    b.mesh(np.vstack(V), np.concatenate(Fs), 'D01_top')
br, cr_ = Builder(), Builder(); rail_c = []; new_c = np.array([-2 * P, 0.])
for c, Q in cells(P, 0, .10, hexclip=False):
    q = c[0] / P - c[1] / (P * math.sqrt(3)); p = 2 * c[1] / (P * math.sqrt(3)); d = max(abs(q), abs(p), abs(q + p))
    if d > 3.01 or c[1] < -.1: continue
    if abs(q + 3) < .01: rail_c.append(c); continue                       # 左緣一列留給機器人軌道
    if np.hypot(*(c - new_c)) < .1: continue                              # 正在更換的空格
    core = np.hypot(c[0] - XC, c[1] - YC) < .1
    if core: zpit = core_brick(br, Q); continue
    brick(br, Q, c, off=float(g.uniform(-.12, .06)))
S.add(br, 'bricks', 'ice_brick', **kw('brick'))

# 坑壁再凝結的玻璃質、孔道襯、濺出的冰屑
b = cr_; PH = np.linspace(180, 0, 25)
def half(prof, mat, th=.10):
    """繞 (XC,YC) 的豎軸轉半圈 (y>=0) 的薄殼；prof [(z,r)]"""
    A = np.array([[XC + r * math.cos(rad(f)), YC + max(r * math.sin(rad(f)), 0.002), z] for f in PH for z, r in prof]); k = len(prof); i, j = np.meshgrid(np.arange(len(PH) - 1), np.arange(k - 1), indexing='ij'); o = (i * k + j).ravel(); f = np.stack([o, o + 1, o + k + 1, o + k], 1); b.mesh(A, f, mat, True); b.mesh(A, f[:, ::-1], mat, True)
half([(Z0 - .98, .80), (Z0 - .3, .72), ((Z0 + zpit) / 2, .66), (zpit - .02, .70), (zpit + .06, .95)], 'D01_melt')
for i in range(60):
    a, r = g.uniform(5, 175), 5.0 * g.uniform(.95, 1.6); x, y = XC + r * math.cos(rad(a)), r * math.sin(rad(a)); s = .10 + .38 * g.random() ** 3; q = np.array([[x, y]])
    if abs(x) + y * .58 > 14.4 or y < .3: continue
    with b.at(T(x, y, float(Z1 + pit(q)[0]) + s * .25), R_('z', g.uniform(0, 360)), R_('x', g.uniform(-30, 30))): b.box((s * 1.5, s, s * .7), mat='D01_sec' if i % 3 else 'D01_melt', bevel=s * .2)
S.add(b, 'crater', 'crater', **kw('brick', 0, 0))

# ------------------------------------------------------------------ 承座格 + 機器人軌道
b = Builder(); z0, z1 = Z['sock']; b.prism(plan(ST_['sock'], .78), .28, 'hex_dark', 0, z0)
for c, Q in cells(P, ST_['sock'], .16):
    n = len(Q); cc = Q.mean(0)
    for i in range(n):
        u, v = Q[i], Q[(i + 1) % n]; L = np.linalg.norm(v - u)
        if L < .25 or (abs(u[1]) < 1e-6 and abs(v[1]) < 1e-6 and u[0] < XL): continue
        m = (u + v) / 2; dn = (cc - m) / np.linalg.norm(cc - m); w = .16
        if np.hypot(*(m - (XC, YC))) < 1.4: continue
        b.beam((*(u + dn * w / 2), z0 + .62), (*(v + dn * w / 2), z0 + .62), w, .68, 'frame')
    if np.hypot(*(c - (XC, YC))) < .1: continue
    rail = any(np.hypot(*(c - r)) < .1 for r in rail_c)
    for k in range(6):                                                    # 夾爪與加熱觸點
        a = 60 * k + 30; q = c + 1.85 * np.array([math.cos(rad(a)), math.sin(rad(a))])
        if len(clip(np.array([q - .3, q + (.3, -.3), q + .3]), np.array([0, -1.]), ST_['sock'])) < 3 or (q[1] < .3 and (q[0] > XL - .3 or q[1] < -ST_['sock'] + .3)) or abs(q[0]) + abs(q[1]) * .577 > HR - .5: continue
        with b.at(T(*q, z0 + .28), R_('z', a)): b.box((.5, .42, .30), (0, 0, 0), 'accent', .05, True); b.box((.16, .34, .78 if not rail else .4), (.1, 0, 0), 'steel', .03, True); b.cyl(.0001, 0, .001, 3)
    if c[1] > -.1 and abs(c[0]) + abs(c[1]) * .577 < HR - 1.4:
        if c[1] >= 1 or abs(c[0] - new_c[0]) < .1:
            with b.at(T(c[0], max(c[1], .75 if c[0] > XL else 0), z0 + .28), R_('y', -90)): b.cyl(.55, 0, .22, 20, 'tech', .04); b.cyl(.3, .22, .32, 16, 'copper'); b.torus(.95, .05, .03, seg=24, tube=6, mat='copper')
S.add(b, 'socket', 'socket', **kw('sock'))
b = Builder()                                                             # 軌道 (沿左緣 60°)
p0, p1 = np.array([-3 * P + .3, -1.9]), np.array([-1.5 * P - .1 + .55, 3 * P * math.sqrt(3) / 2 + 1.7]); p0 = np.array([-13.2 - 1.1, -1.9]); UR = np.array([.5, math.sqrt(3) / 2]); L = 15.6; ra = 60.
with b.at(T(*p0, z1), R_('z', ra)):
    for y in (-1.0, 1.0): b.box((L, .32, .12), (L / 2, y, .06), 'steel', .03); b.box((L, .10, .34), (L / 2, y, .26), 'steel'); b.box((L, .24, .12), (L / 2, y, .46), 'steel', .03)
    for i in range(14): b.box((.34, 2.6, .16), (.6 + i * 1.1, 0, .0), 'frame_dark', .03); b.box((.05, .3, .05), (.6 + i * 1.1, 0, .11), 'light_warm')
    b.box((L, .5, .08), (L / 2, 0, .12), 'caution')
S.add(b, 'rail', 'robot', **kw('sock'))

# ------------------------------------------------------------------ 石墨泡棉：八層疊片，孔道越往下越寬
z0, z1 = Z['foam']; n = 8; h = (z1 - z0) / n; b = Builder()
for i in range(n):
    q = i; s = ST_['foam'] - .10 * (i % 2) ; b.prism(plan(s, .85 + (n - 1 - i) * .16 + g.uniform(-.06, .06), .05 * (i % 2)), h - .035, 'M01_foam' if i % 2 else 'D01_foam2', .03, z0 + i * h)
b.prism(plan(ST_['foam'], 2.1), .08, 'foil_silver', 0, z0 - .08)
for i in range(14):                                                       # 階梯面上的取樣孔與測溫銷
    x, y = g.uniform(-13, -2.5), -g.uniform(2.7, 4.0)
    if abs(x) + abs(y) * .577 < HR - .8: b.sphere(.0001, (0, 0, -5), 8); b.box((.16, .16, .22), (x, y, z1 - .02), 'brass', .03, True)
S.add(b, 'foam', 'foam', **kw('foam'))

# ------------------------------------------------------------------ Whipple 間隙：撐柱、兩道薄膜、碎片雲
z0, z1 = Z['gap']; b = Builder(); H_ = z1 - z0 - .1
posts = [(-12.2, 3.0), (-7.5, 9.6), (-7.0, 2.6), (-1.2, 6.2), (0.6, 12.4), (7.2, 10.8), (12.6, 4.4), (-10.6, -4.6), (-4.0, -4.9), (13.2, .9), (-2.6, 1.4)]
for x, y in posts:
    with b.at(T(x, y, z0)):
        b.box((1.5, 1.5, .14), (0, 0, 0), 'frame', .04, True); b.box((1.3, 1.3, .14), (0, 0, H_ - .14), 'frame', .04, True)
        for k in range(3):
            a = rad(120 * k + 20); b.rod((.55 * math.cos(a), .55 * math.sin(a), .1), (.12 * math.cos(a), .12 * math.sin(a), H_ / 2), .09, 8, 'frame_white'); b.rod((.12 * math.cos(a), .12 * math.sin(a), H_ / 2), (.5 * math.cos(a), .5 * math.sin(a), H_ - .1), .09, 8, 'frame_white')
        with b.at(T(0, 0, H_ / 2), R_('y', 90)): b.cyl(.28, -.22, .22, 14, 'accent', .04)
S.add(b, 'struts', 'bumper', **kw('gap'))
def foil(z, mat, notch, s, seed):
    """薄膜：依 L 形平面切成帶狀，表面有繃緊的皺褶；破口邊翻起"""
    b = Builder(); q = plan(s, notch, .35); b.prism(q, .035, mat, 0, z)
    for i in range(15):
        a = rad(12 * i + 6); r = notch * 1.02; p = np.array([XC + r * math.cos(a), r * math.sin(a), z + .02]); d = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-d[1], d[0], 0]); L = notch * (.22 + .2 * ((i * 7) % 5) / 5); w = notch * .11
        V = [p - t * w + d * .02, p + t * w + d * .02, p + d * L * .25 - np.array([0, 0, L * .8])]; b.mesh(V, np.array([[0, 1, 2], [2, 1, 0]]), mat)
    e = [(x, y) for x, y in plan(s, 0, .35)]
    for p, r in zip(e, e[1:] + e[:1]): b.beam((*p, z), (*r, z), .10, .10, 'frame')
    return b
b = foil(15.35, 'foil_silver', 2.55, ST_['gap'], 1); b.merge(foil(14.05, 'foil_gold', 3.6, ST_['gap'] + .0, 2)); S.add(b, 'foils', 'bumper', ex=(0, 0, EX['gap'] + 1.2), t=TM['gap'])
b = Builder(); PH0 = PH                                                    # 散開的碎片雲
for r0, r1 in ((1.9, 4.6), (1.4, 3.3), (.9, 1.9)): half.__globals__['b'] = b; half([(z0 + .1, r1), (z0 + 2.1, (r0 + r1) / 2 * .96), (z1 - .1, r0)], 'D01_plume')
S.add(b, 'plume', 'debris', **kw('gap'))
for nm, mt, n, sz in (('hot', 'molten', 170, .13), ('ice', 'D01_sec', 240, .17), ('soot', 'carbon', 170, .15)):
    pr = Builder(); pr.box((1, .7, .5), mat=mt, bevel=.18); t = g.random(n) ** .8; a = np.radians(g.uniform(2, 178, n)); r = (1.5 + 3.4 * t) * np.sqrt(g.random(n)) ** (.7 if nm != 'hot' else 1.4); r = np.where(r < 0, 0, r)
    ps = np.c_[XC + r * np.cos(a), r * np.sin(a) + .1, z1 - .2 - t * (z1 - z0 - .45)]; M = xf(ps, g.uniform(0, 360, n), sz * (.35 + 1.3 * g.random(n) ** 2)); M = np.array([m @ R_('x', x) for m, x in zip(M, g.uniform(0, 360, n))]); S.inst(pr, M, f'frag_{nm}', 'debris', **kw('gap'))

# ------------------------------------------------------------------ 主冰體：鈦蜂巢格 + 冰 + 取水盤管
z0, z1 = Z['ice']; b = Builder(); CP = 5.2; off = (1.7, .9)
for c, Q in cells(CP, ST_['ice'], .22, off): b.prism(Q, z1 - z0 - .35 - g.uniform(0, .12), 'D01_sec', .10, z0 + .12)
for c, Q in cells(CP, ST_['ice'], 0, off):
    cc = Q.mean(0)
    for u, v in zip(Q, np.roll(Q, -1, 0)):
        m = (u + v) / 2
        if np.linalg.norm(v - u) < .3 or (abs(u[1]) < 1e-6 and abs(v[1]) < 1e-6) or min(u[1], v[1]) < 0 and (max(u[1], v[1]) < -ST_['ice'] + 1e-4 or min(u[0], v[0]) > XL - 1e-4): continue
        dn = (cc - m) / np.linalg.norm(cc - m); b.beam((*(u + dn * .05), z0 + 2.3), (*(v + dn * .05), z0 + 2.3), .11, 4.4, 'frame_white')
b.prism(plan(ST_['ice'], 0, 0), .12, 'steel', 0, z0)
for i in range(46):                                                       # 殘餘碎片只在冰面留下淺麻點
    a, r = g.uniform(3, 177), 4.8 * math.sqrt(g.random()); x, y = XC + r * math.cos(rad(a)), r * math.sin(rad(a)) + .1; s = .08 + .2 * g.random() ** 2
    with b.at(T(x, y, z1 - .245)): b.prism([(s * math.cos(k * .785) * (1 + .3 * math.sin(k * 5)), s * math.sin(k * .785)) for k in range(8)], .02, 'D01_melt')
S.add(b, 'ice_core', 'ice_core', **kw('ice'))
b = Builder()                                                             # 盤管：突出切面，看得到斷面
for zz in (z0 + 1.2, z0 + 2.5, z0 + 3.6):
    for y in np.arange(.0, 12.5, 2.05):
        x = HR - y / math.sqrt(3) - .5; b.rod((-x, y, zz), (x, y, zz), .13, 10, 'copper')
    for y in (-2.2, -4.4, -6.6): x = HR - abs(y) / math.sqrt(3) - .5; b.rod((-x, y, zz), (XL + .28, y, zz), .13, 10, 'copper')
    for x in np.arange(-13, 15, 2.6):
        if x > XL: b.rod((x, -.22, zz + .35), (x, 13.4 if abs(x) < 8 else (HR - abs(x)) * 1.7, zz + .35), .09, 8, 'steel')
S.add(b, 'ice_pipes', 'ice_core', **kw('ice'))

# ------------------------------------------------------------------ 蜂巢背板 (面板 + 蜂巢芯)
z0, z1 = Z['honey']; b = Builder(); b.prism(plan(ST_['honey']), .12, 'frame', 0, z0); b.prism(plan(ST_['honey'] - 1.2), .12, 'frame', .02, z1 - .12)
HC = .86; pr = Builder(); H = np.array([[math.sin(rad(60 * k)), math.cos(rad(60 * k))] for k in range(6)]) * HC / math.sqrt(3); hh = z1 - z0 - .24
for r_, fl in ((1., 1), (.90, -1)):
    for i in range(6): u, v = H[i] * r_, H[(i + 1) % 6] * r_; q = np.array([[*u, 0], [*v, 0], [*v, hh], [*u, hh]]); pr.mesh(q, np.array([[3, 2, 1, 0]]) if fl > 0 else np.array([[0, 1, 2, 3]]), 'brass')
for i in range(6): u, v = H[i], H[(i + 1) % 6]; pr.mesh(np.array([[*u, hh], [*v, hh], [*(v * .9), hh], [*(u * .9), hh]]), np.array([[3, 2, 1, 0]]), 'steel')
M = []
for q in range(-26, 27):
    for p in range(-20, 21):
        x, y = HC * (q + p / 2), HC * p * math.sqrt(3) / 2
        if abs(y) > HR * .866 - .5 or abs(x) + abs(y) / math.sqrt(3) > HR - .5: continue
        if y > .42 or (x < XL - .42 and y > -ST_['honey'] + .45): M.append(T(x, y, z0 + .12))
S.inst(pr, M, 'honey_core', 'honeycomb', **kw('honey')); S.add(b, 'honey_skin', 'honeycomb', **kw('honey'))

# ------------------------------------------------------------------ 感測網
z0, z1 = Z['sensor']; b = Builder(); s = ST_['sensor']; b.prism(plan(s), .16, 'tech_dark', 0, z0)
def span(y): return (-(HR - abs(y) / math.sqrt(3)) + .3, (HR - abs(y) / math.sqrt(3) - .3) if y > 0 else XL - .2)
for y in np.arange(-11.9, 13.8, 1.0): x0, x1 = span(y); b.beam((x0, y, z0 + .19), (x1, y, z0 + .19), .05, .06, 'light_blue')
for x in np.arange(-15, 15.1, 1.0):
    y1 = min(13.7, (HR - abs(x)) * math.sqrt(3) - .4); y0 = .05 if x > XL else -min(s - .15, y1)
    if y1 > y0: b.beam((x, y0, z0 + .23), (x, y1, z0 + .23), .05, .06, 'copper')
for x in np.arange(-14, 14.1, 2.0):
    for y in np.arange(-11.5, 13, 2.0):
        a, c = span(y)
        if not (a + .4 < x < c - .4) or (x > XL and y < .3): continue
        d = np.hypot(x - XC, y - YC); b.box((.46, .46, .18), (x, y, z0 + .16), 'tech', .04, True); b.box((.16, .16, .06), (x, y, z0 + .34), 'light_red' if d < 3.6 else ('light_warm' if d < 6.5 else 'light_green'), 0, True)
S.add(b, 'sensor', 'sensor', **kw('sensor'))

# ------------------------------------------------------------------ 冷媒管
z0, z1 = Z['cool']; b = Builder(); s = ST_['cool']; b.prism(plan(s), .14, 'hull_dark', 0, z1 - .14)
ys = np.arange(-12.4, 13.6, 1.24); 
for grp, zz, m, r in ((0, z0 + .72, 'steel', .30), (1, z0 + .72, 'copper', .20)):
    for i, y in enumerate(ys):
        if i % 2 != grp: continue
        x0, x1 = span(y); b.rod((x0 + .5, y, zz), (x1 - (.0 if y > 0 else .1), y, zz), r, 14, m)
        for x in np.arange(x0 + 2, x1 - .6, 4.2):
            with b.at(T(x, y, zz)): b.tube(r + .07, r - .02, -.14, .14, seg=14, mat='frame_dark'); b.box((.22, .16, .5), (0, 0, .3), 'frame_dark')
for y0, y1, x in ((.62, 13.0, 0), ):                                     # 右側切面前的集流管 + 閥
    pass
p = [(span(y)[0] + .5, y, z0 + .72) for y in ys]; b.pipe(p, .36, 14, 'steel'); 
for i, (x, y, z) in enumerate(p[1::3]):
    with b.at(T(x - .1, y, z)): b.sphere(.52, seg=18, mat='hull_grey'); b.rod((0, 0, 0), (0, 0, .95), .09, 8, 'steel'); b.cyl(.0001, 0, .001, 3)
    with b.at(T(x - .1, y, z + .0), R_('y', -90)): b.torus(.34, .05, -.95, seg=20, tube=6, mat='accent'); b.rod((-.95, -.34, 0), (-.95, .34, 0), .03, 6, 'accent')
S.add(b, 'coolant', 'coolant', **kw('cool'))

# ------------------------------------------------------------------ 支撐桁架
z0, z1 = Z['truss']; b = Builder(); W = .42; yy = [-13.4, -8.9, -4.4, .2, 4.6, 9.1, 13.4]; zb, zt = .3, z1 - .25
def xr(y): a, c = span(y); return a - .1, c + .1
for k, y in enumerate(yy):
    x0, x1 = xr(y); n = max(2, int(round((x1 - x0) / 4.3))); X = np.linspace(x0, x1, n + 1)
    b.beam((x0, y, zt), (x1, y, zt), W, W, 'frame_white', .05); b.beam((x0, y, zb), (x1, y, zb), W, W, 'frame_white', .05)
    for i, x in enumerate(X):
        b.beam((x, y, zb), (x, y, zt), .26, .26, 'frame_white', .03); b.box((.9, .5, .7), (x, y, zt - .15), 'frame', .06); b.box((.9, .5, .7), (x, y, zb + .15), 'frame', .06)
        if i < n: u, v = ((x, y, zb + .3), (X[i + 1], y, zt - .3)); u, v = (u, v) if (i + k) % 2 else ((x, y, zt - .3), (X[i + 1], y, zb + .3)); b.rod(u, v, .13, 10, 'frame'); b.sphere(.2, ((x + X[i + 1]) / 2, y, (zb + zt) / 2), 10, 'steel')
for x in (-14.6, -10.4, -6.0, XL - .4, 2.6, 7.0, 11.4):
    y1 = min(13.4, (HR - abs(x)) * math.sqrt(3)); y0 = -y1 if x < XL else .2
    for zz in (zb, zt): b.beam((x, y0, zz), (x, y1, zz), .34, .34, 'frame_white', .04)
    for i in range(6):
        u, v = yy[i], yy[i + 1]
        if u >= y0 - .3 and v <= y1 + .3: b.rod((x, u, zb if i % 2 else zt), (x, v, zt if i % 2 else zb), .10, 8, 'frame')
S.add(b, 'truss', 'truss', **kw('truss'))
b = Builder()                                                             # 維修走道：穿過桁架，並圍著切面
def deck(x0, x1, y0, y1, z):
    b.box((x1 - x0, y1 - y0, .10), ((x0 + x1) / 2, (y0 + y1) / 2, z - .05), 'frame_dark', .02)
    for x in np.arange(x0 + .3, x1, .6): b.box((.05, y1 - y0 - .1, .03), (x, (y0 + y1) / 2, z + .01), 'steel')
    for y in (y0 + .04, y1 - .04): b.box((x1 - x0, .08, .22), ((x0 + x1) / 2, y, z + .02), 'accent')
deck(-.6, 19, -4.2, -1.2, .1); S_ = S.R
b.railing([(-.6, -4.15, .1), (18.95, -4.15, .1), (18.95, -1.25, .1)], step=1.4)
for x in (0.2, 6.4, 12.6, 18.6): b.beam((x, -4.1, -.05), (x, .3, -.05), .22, .26, 'frame')
with b.at(T(13.4, -1.9, .1)):                                             # 監控台
    b.box((2.2, .7, 1.0), (0, 0, 0), 'paint_white', .06, True); 
    with b.at(T(0, -.1, 1.02), R_('x', -18)): b.box((2.0, .08, .8), (0, 0, .42), 'paint_dark', .02); b.box((1.86, .02, .68), (0, -.05, .42), 'screen')
    b.box((2.3, .8, .06), (0, 0, 1.0), 'paint_dark', .02)
for i, x in enumerate((1.4, 3.0)):                                        # 冷媒瓶與工具箱
    with b.at(T(x, -1.75, .1)): b.box((1.2, .7, .75), (0, 0, 0), ('accent', 'paint_grey')[i], .06, True); b.box((.5, .08, .06), (0, -.36, .5), 'steel'); b.box((1.22, .72, .04), (0, 0, .5), 'paint_dark')
for x in (5.2, 5.9, 6.6):
    with b.at(T(x, -1.7, .1), R_('y', -90)): b.cyl(.28, 0, 1.45, 18, 'paint_blue', .1); b.cyl(.08, 1.45, 1.65, 10, 'brass')
b.stairs; 
for k in range(19): b.rod((-1.2, -2.2, .4 + k * .62), (-.75, -2.2, .4 + k * .62), .025, 6, 'steel')
S.add(b, 'deck', 'deck', **kw('truss'))

# ------------------------------------------------------------------ 換磚機器人
b = Builder()
with b.at(T(*(p0 + UR * 3.4), z1 := Z['sock'][1] + .52), R_('z', ra)):
    b.box((5.4, 2.9, .75), (0, 0, .75), 'accent', .14); b.box((5.0, 2.5, .5), (0, 0, 1.3), 'hull_dark', .1); b.box((1.7, 2.3, 1.1), (-1.6, 0, 1.95), 'tech', .12)
    for x in (-1.9, 1.9):
        for y in (-1.0, 1.0):
            b.box((1.3, .55, .42), (x, y, .36), 'frame_dark', .06)
            for q in (-.38, .38):
                with b.at(T(x + q, y, .22), R_('z', 90)): b.cyl(.22, -.16, .16, 18, 'steel', .03)
    b.box((.08, 2.2, .22), (2.74, 0, .8), 'light_white'); b.box((.08, 2.2, .16), (-2.74, 0, .8), 'light_red'); b.box((5.45, .06, .28), (0, -1.46, .62), 'caution'); b.box((5.45, .06, .28), (0, 1.46, .62), 'caution')
    for y in (-.7, 0, .7): b.box((.06, .4, .5), (-2.48, y, 1.95), 'frame_dark')
    b.box((.9, .5, .3), (-1.6, .5, 2.65), 'hull_white', .06); b.rod((-2.1, -.8, 2.5), (-2.1, -.8, 3.7), .03, 6, 'steel'); b.sphere(.09, (-2.1, -.8, 3.72), 10, 'light_red')
base = np.array([*(p0 + UR * 4.3), Z['sock'][1] + .52 + 1.55]); hold = np.array([new_c[0], .6, 30.2]); dr = hold[:2] - base[:2]; Ld = np.linalg.norm(dr); aa = math.degrees(math.atan2(dr[1], dr[0]))
with b.at(T(*base), R_('z', aa)):
    with b.at(R_('y', -90)): b.cyl(1.05, 0, .55, 32, 'hull_grey', .06); b.cyl(.85, .55, .95, 32, 'accent', .05)
    HT = hold[2] - base[2]; J = [np.array(v, float) for v in ((0, 0, 1.4), (-1.5, 0, 6.2), (Ld, 0, HT + 3.0), (Ld, 0, HT + .75))]
    for y in (-.55, .55): b.box((.9, .22, 1.3), (0, y, 1.2), 'hull_white', .06); b.beam(J[0] + (0, y * .6, 0), J[1] + (0, y * .6, 0), .30, .62, 'hull_white', .06)
    b.beam(J[1], J[2], .55, .62, 'hull_white', .08); b.beam(J[1] + (.4, 0, .36), J[2] - (.5, 0, -.36), .16, .1, 'accent'); b.rod(J[0] + (.5, 0, .1), J[0] * .25 + J[1] * .75 + (.4, 0, 0), .16, 12, 'steel'); b.rod(J[0] + (.5, 0, .1), J[0] * .6 + J[1] * .4 + (.45, 0, 0), .22, 12, 'frame_dark')
    b.pipe([J[0] + (-.3, .3, 0), J[0] * .5 + J[1] * .5 + (-.7, .3, 0), J[1] + (-.4, .35, .5), J[1] * .5 + J[2] * .5 + (0, .4, .7), J[2] + (0, .35, .5), J[3] + (0, .3, .8)], .07, 8, 'rubber', bend=1)
    for q, r in ((J[0], .55), (J[1], .5), (J[2], .42)):
        with b.at(T(*q), R_('z', 90)): b.cyl(r, -.72, .72, 24, 'frame_dark', .06); b.cyl(r * .6, -.78, .78, 20, 'steel', .03)
    b.rod(J[2], J[3], .22, 16, 'steel')
with b.at(T(*hold)):
    b.box((1.9, 1.9, .3), (0, 0, .7), 'frame', .06); b.box((.7, .7, .5), (0, 0, .95), 'tech', .06)
    for k in range(3):
        with b.at(R_('z', 120 * k + 30)): b.box((1.75, .4, .24), (1.3, 0, .62), 'accent', .05); b.box((.2, .5, 1.5), (2.27, 0, -.1), 'accent', .05); b.box((.3, .5, .16), (2.16, 0, -.85), 'steel', .03)
    H = np.array([[math.sin(rad(60 * k)), math.cos(rad(60 * k))] for k in range(6)])[::-1] * (P - .14) / math.sqrt(3); b.prism(H, 4.3, 'D01_sec', .12, -3.8); b.prism(H * .5, .06, 'steel', 0, -3.86)
S.add(b, 'robot', 'robot', ex=(-7, -2, EX['brick'] + 1), t=TM['brick'])

# ------------------------------------------------------------------ 太空衣維修員
def astro(b, p, rot=0, pose='stand', band='accent'):
    """1.85 m 高的艙外維修員。pose: stand / work / kneel"""
    m = 'fabric_white'
    with b.at(T(*p), R_('z', rot), *([T(0, 0, -.36)] if pose == 'kneel' else [])):
        for s_ in (-1, 1):
            hp = (s_ * .13, 0, .92); kn = (s_ * .15, .10, .52); ft = (s_ * .16, 0, .12)
            if pose == 'kneel': kn = (s_ * .16, .42 if s_ > 0 else .12, .80 if s_ > 0 else .46); ft = (s_ * .16, .40 if s_ > 0 else -.38, .44)
            b.rod(hp, kn, .135, 12, m, r2=.115); b.sphere(.125, kn, 12, m); b.rod(kn, ft, .115, 12, m, r2=.10); b.box((.20, .36, .16), (ft[0], ft[1] + .06, ft[2] - .04), 'paint_grey', .05)
            b.rod(np.array(hp) * .55 + np.array(kn) * .45, np.array(hp) * .4 + np.array(kn) * .6, .137, 12, band)
            sh = np.array((s_ * .27, 0, 1.42)); el = np.array((s_ * .36, .16, 1.17)) if pose == 'stand' else np.array((s_ * .36, .26, 1.22)); ha = np.array((s_ * .34, .30, .98)) if pose == 'stand' else np.array((s_ * .17, .58, 1.24))
            b.sphere(.125, sh, 12, m); b.rod(sh, el, .105, 12, m, r2=.09); b.sphere(.095, el, 12, m); b.rod(el, ha, .09, 12, m, r2=.07); b.sphere(.08, ha, 10, 'paint_dark'); b.rod(sh * .5 + el * .5, sh * .35 + el * .65, .105, 12, band)
        b.box((.50, .34, .56), (0, 0, 1.20), m, .12); b.sphere(.2, (0, 0, .93), 14, m); b.box((.30, .10, .22), (0, .19, 1.22), 'paint_grey', .03); b.box((.05, .03, .05), (-.08, .25, 1.27), 'light_green'); b.box((.05, .03, .05), (.02, .25, 1.27), 'light_red')
        b.box((.52, .26, .74), (0, -.27, 1.24), 'paint_white', .07); b.box((.36, .06, .28), (0, -.42, 1.3), 'accent', .02); b.sphere(.205, (0, .02, 1.67), 20, 'paint_white'); 
        with b.at(T(0, .055, 1.675), R_('z', 0)): b.sphere(.185, (0, 0, 0), 18, 'foil_gold', squash=.98)
        b.tube; b.box((.05, .10, .05), (.21, .05, 1.76), 'light_white'); b.box((.05, .10, .05), (-.21, .05, 1.76), 'light_white')
b = Builder(); astro(b, (-5.4, -1.5, Z['sock'][0] + .28), 65, 'work')
b.pipe([(-5.6, -1.7, 21.5), (-6.6, -1.9, 20.9), (-9, -1.8, 20.7), (-12.4, -1.2, 21.3)], .025, 6, 'paint_orange', bend=.8)
with b.at(T(-3.4, -1.3, Z['sock'][0] + .28)): b.box((.9, .5, .45), (0, 0, 0), 'paint_yellow', .05, True); b.box((.3, .06, .06), (0, 0, .5), 'steel')
S.add(b, 'crew_top', 'crew', **kw('sock'))
b = Builder(); astro(b, (-9.6, -7.8, Z['ice'][1] - .22), -20, 'kneel', 'accent_blue')
with b.at(T(-8.8, -7.2, Z['ice'][1] - .22)): b.box((.7, .4, .35), (0, 0, 0), 'accent', .04, True); b.rod((.6, .5, 0), (.6, .5, 1.1), .03, 8, 'steel'); b.box((.3, .06, .22), (.6, .5, 1.15), 'screen', 0)
S.add(b, 'crew_ice', 'crew', **kw('ice'))
b = Builder(); astro(b, (13.2, -2.75, .1), 0, 'work', 'accent_blue'); astro(b, (8.6, -2.9, .1), 70, 'stand'); S.add(b, 'crew_deck', 'crew', **kw('truss'))
S.light((9, -7, 19), '#ffd9b0', .8, 16); S.light((-9, -9, 25), '#e8f1ff', .6, 16); S.light((4.4, 3.5, 14.6), '#ff9a50', .6, 7)
S.anchor('crater', (4.4, 1, 24)); S.anchor('debris', (4.4, .5, 14.5))
S.view('hero', target=(1.2, 0, 16.6), dist=102, az=-68, el=18); S.view('ex', target=(-1, 0, 30.5), dist=172, az=-66, el=16, explode=1); S.view('close', target=(3.6, 0, 18.5), dist=30, az=-72, el=16)
S.view('close2', target=(-8, -3, 20.5), dist=30, az=-105, el=30); S.view('top', target=(1, 4, 25), dist=44, az=-60, el=48)
