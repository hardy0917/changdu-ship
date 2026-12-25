"""D12 點火室：先導點火站的球形靶室，主引擎點火區的縮小版。1 單位 = 1 m，地板 z=0，靶心在 (0,0,11)。"""
import math
import numpy as np
import shiplib as S
from shiplib import *
C = np.array([0, 0, 11.]); TC = T(*C); XZ = R('y', -90)                 # XZ：局部 X → 世界 +Z
S.MATS['D12_pA'] = dict(color='#ffffff', rough=1, metal=0, tex='M12_plume', tile=[24, TAU], off=[.72, 0], opacity=.16, emissive='#8f8bff', estr=1.8)
S.MATS['D12_pB'] = dict(color='#ffffff', rough=1, metal=0, tex='M12_plume', tile=[24, TAU], off=[.74, .3], opacity=.30, emissive='#dcb8ff', estr=3.4)
S.MATS['D12_ves'] = dict(color='#5f7f9c', rough=.55, metal=.55, tex='brushed', tile=3)
rng = np.random.default_rng(12); K = KEEP
def pt(th, a, d, c=C): th = rad(th); a = rad(a); return c + d * np.array([math.cos(th), math.sin(th) * math.sin(a), math.sin(th) * math.cos(a)])
BT = math.degrees(math.atan2(7.3, 5.2)); BA = [15 + 30 * k for k in range(7)]          # 與主引擎相同的光束錐角；正面 5 道隨剖面移除
TO, TI = 152, 9                        # 靶室開口：噴口側 / 注入側 (距 +X 軸的角度)
DIM = [(100, 60, 15.0), (100, 105, 15.5), (100, 150, 11.4)]

def dome(b, ro, ri, t0, t1, a, seg, m, inner=None):
    f = np.radians(np.linspace(t1, t0, 40)); P = np.c_[np.cos(f), np.sin(f)]
    if inner is None: b.lathe(np.vstack([P * ro, (P * ri)[::-1]]), a, seg, m, closed=True)
    else:
        b.lathe(P * ro, a, seg, m); b.lathe((P * ri)[::-1], a, seg, inner)
        for i in (0, -1): b.lathe([P[i] * ri, P[i] * ro] if i == 0 else [P[i] * ro, P[i] * ri], a, seg, m)
        for k, q in enumerate(a):                                       # 切面
            V = np.concatenate([P * ro, P * ri]); n = len(P); W = np.c_[V[:, 0], V[:, 1] * math.sin(rad(q)), V[:, 1] * math.cos(rad(q))]; j = np.arange(n - 1); F = np.stack([j, j + n, j + n + 1, j + 1], 1); b.mesh(W, F if k == 0 else F[:, ::-1], m)

# ---------------------------------------------------------------- 第一壁：石墨磚 (實例)
b = Builder()
with b.at(TC): dome(b, 5.78, 5.66, TI, TO, K, 96, 'steel', 'hex_dark')
S.add(b, 'wall_back', 'firstwall', ex=(41, 0, 27), t=(.0, .9))
p = Builder(); p.box((.50, .50, .07), (0, 0, 0), 'ceramic_black', .02); p.box((.09, .09, .02), (0, 0, .04), 'steel')
M = []; rows = np.arange(TI + 4, TO - 2, math.degrees(.53 / 5.6)); ports = [pt(BT, a, 5.6) for a in BA] + [pt(t, a, 5.6) for t, a, _ in DIM]; GAPQ = pt(118, 205, 5.6)
for th in rows:
    n = int(TAU * 5.6 * math.sin(rad(th)) * 240 / 360 / .53)
    for i in range(n):
        a = 10 + 240 * (i + .5) / n; q = pt(th, a, 5.62)
        if min(np.linalg.norm(q - z) for z in ports) < .82 or np.linalg.norm(q - GAPQ) < .5: continue
        ez = C - q; ez /= np.linalg.norm(ez); ex = np.cross([math.cos(rad(a)) * 0 + 0, math.cos(rad(a)), -math.sin(rad(a))], ez); ex /= np.linalg.norm(ex); m = np.eye(4); m[:3, 0] = ex; m[:3, 1] = np.cross(ez, ex); m[:3, 2] = ez; m[:3, 3] = q; M.append(m)
print('EXPORT tiles', len(M)); S.inst(p, np.array(M), 'tiles', 'firstwall', ex=(41, 0, 27), t=(0, .9))
b = Builder()
for q in ports:
    m, _ = frame(q, C)
    with b.at(m, XZ): b.tube(.76, .56, -.12, .10, seg=28, mat='copper', bevel=.03)
S.add(b, 'port_ring', 'firstwall', ex=(41, 0, 27), t=(0, .9))

# ---------------------------------------------------------------- 鋰冷卻包層
b = Builder(); th = np.linspace(TI + 3, TO - 1, 26)
for k, a in enumerate(np.arange(K[0] + 2, K[1], 5.2)):
    near = [d for d in ports]; run = []
    for t in th:
        q = pt(t, a, 6.16)
        if min(np.linalg.norm(q - z * 1.0 - (z - C) * .1) for z in near) < .85:
            if len(run) > 2: b.pipe(run, .15, 7, 'copper' if k % 3 else 'foil_silver')
            run = []
        else: run.append(q)
    if len(run) > 2: b.pipe(run, .15, 7, 'copper' if k % 3 else 'foil_silver')
with b.at(TC):
    dome(b, 6.42, 6.36, TI, TO, K, 96, 'steel')
    for t in (TI + 2, TO): b.torus(6.16 * math.sin(rad(t)), .24, 6.16 * math.cos(rad(t)), K, 90, 12, 'steel')
S.add(b, 'blanket', 'blanket', ex=(29, 0, 18.5), t=(0, .9))

# ---------------------------------------------------------------- 真空室
b = Builder()
with b.at(TC):
    dome(b, 6.86, 6.62, TI, TO, K, 110, 'D12_ves', 'steel')
    for t in (35, 72, 90, 126, 145): x, r = 6.92 * math.cos(rad(t)), 6.92 * math.sin(rad(t)); b.torus(r, .10, x, K, 100, 8, 'D12_ves')
    x, r = 6.74 * math.cos(rad(TO)), 6.74 * math.sin(rad(TO)); b.tube(r + .35, r - .1, x - .22, x + .1, K, 80, 'steel', .04)
for z in [(BT, a) for a in BA] + [(t, a) for t, a, _ in DIM]:
    m, _ = frame(C, pt(*z, 1.))
    with b.at(m, XZ):
        b.tube(.84, .66, 6.5, 8.35, seg=30, mat='D12_ves'); b.tube(1.06, .66, 8.2, 8.4, seg=30, mat='steel', bevel=.03)
        for k in range(12):
            with b.at(R('x', k * 30)): b.rod((8.14, 0, .95), (8.46, 0, .95), .04, 6, 'brass')
S.add(b, 'vessel', 'vessel', ex=(16.5, -3, 11), t=(0, .9))

# ---------------------------------------------------------------- 磁線圈 (靶室 + 縮尺磁噴嘴)
def coil(b, x, r, h, w, a=K, seg=110):
    b.lathe([(x - w / 2, r + .2 * h), (x - w / 2, r + .82 * h), (x - .32 * w, r + h), (x + .32 * w, r + h), (x + w / 2, r + .82 * h), (x + w / 2, r + .2 * h), (x + .32 * w, r), (x - .32 * w, r)], a, seg, 'paint_white', closed=True, smooth=False)
    for q in np.arange(a[0] + 8, a[1] - 4, 15.): b.tube(r + h + .03, r + h * .7, x - w * .46, x + w * .46, (q - 1., q + 1.), seg, 'steel')
    for k, q in enumerate(a):
        s = -1 if k == 0 else 1
        with b.at(polar(q, 0, 0)):
            b.box((w * .78, .03, h * .76), (x, s * .012, r + h / 2), 'foil_gold'); b.box((w * .64, .04, h * .62), (x, s * .02, r + h / 2), 'steel')
            for i in range(4):
                for j in range(4): b.box((w * .12, .05, h * .12), (x + (i - 1.5) * w * .15, s * .025, r + h / 2 + (j - 1.5) * h * .145), 'copper')
b = Builder()
with b.at(TC):
    for x in (-5.0, -2.55, 0, 2.55): coil(b, x, 7.25 if abs(x) < 4 else 5.75, .95, .95)
    coil(b, 7.6, 2.3, .8, .8, seg=60)
S.add(b, 'coils', 'coil', ex=(-5, 0, 0), t=(.1, .7))
b = Builder(); NX = [(-7.9, 3.35, .9, .85), (-9.7, 3.95, .8, .75), (-11.6, 4.65, .75, .7), (-13.6, 5.4, .95, .9)]
with b.at(TC):
    for x, r, h, w in NX: coil(b, x, r, h, w, seg=90)
    for x, r, h, w in NX: b.lathe([(x - .45 * w, r - .06), (x + .45 * w, r - .06), (x, r - .42)], K, 90, 'ceramic_black', closed=True, smooth=False)
    for a in np.arange(K[0] + 8, K[1], 32.):
        with b.at(polar(a, 0, 0)):
            q = [(x, 0, r + h + .22) for x, r, h, w in NX]; q = [(-6.6, 0, 3.75)] + q + [(-14.3, 0, 6.75)]
            for u, v in zip(q, q[1:]): b.beam(u, v, .3, .42, 'frame_dark')
            for (x, r, h, w) in NX: b.box((w * .9, .6, .3), (x, 0, r + h + .1), 'accent', .04)
S.add(b, 'nozzle', 'nozzle', ex=(-15, 0, 0), t=(.0, .7))

# ---------------------------------------------------------------- 中子屏蔽殼 (混凝土塊 + 鋼護面)
b = Builder()
with b.at(TC):
    dome(b, 9.34, 8.72, 14, 140, K, 110, 'concrete', 'paint_grey'); dome(b, 9.42, 9.35, 14, 140, (K[0] + .6, K[1] - .6), 110, 'hull_grey')
    for a in np.arange(K[0] + 20, K[1], 40.):
        with b.at(polar(a, 0, 0)):
            q = [pt(t, 0, 9.5, np.zeros(3)) for t in np.linspace(15, 139, 22)]
            for u, v in zip(q, q[1:]): b.beam(u, v, .34, .22, 'frame')
    for t in (15, 38, 80, 112, 139): b.tube(9.62 * math.sin(rad(t)), 9.3 * math.sin(rad(t)), 9.5 * math.cos(rad(t)) - .15, 9.5 * math.cos(rad(t)) + .15, K, 110, 'frame')
S.add(b, 'shield', 'shield', ex=(0, 0, 0))

# ---------------------------------------------------------------- 光束管線 ×8
for a in BA:
    b = Builder(); m, _ = frame(C, pt(BT, a, 1.)); dz = m[2, 2]; end = min(17.5, (11 - .9) / max(-dz, 1e-3)) if dz < 0 else 17.5
    with b.at(m, XZ):
        b.cyl(1.0, 8.42, 8.6, 28, 'steel', .03); b.tube(.72, .6, 8.6, 9.9, seg=28, mat='steel')
        b.lathe([(9.9, .8), (10.8, 1.1)], seg=28, mat='paint_white'); b.cyl(1.22, 9.74, 9.92, 28, 'steel', .03)
        b.box((.5, 2.7, 2.3), (11.05, 0, 0), 'paint_blue', .06); b.box((.36, .9, .7), (11.05, 1.7, 0), 'paint_blue', .04)
    with b.at(m):
        L = min(2.5, end - 11.4); b.box((2.1, 2.1, L), (0, 0, 11.35 + L / 2), 'paint_white', .08)
        for s in (-1, 1): b.box((.06, 1.5, L * .7), (s * 1.06, 0, 11.35 + L / 2), 'hull_grey', .02); b.box((1.5, .06, L * .7), (0, s * 1.06, 11.35 + L / 2), 'hull_grey', .02); b.box((.03, .5, .12), (s * 1.1, 0, 11.35 + L * .75), 'light_blue')
        for s in (-1, 1): 
            for q in (-1, 1): b.rod((s * .95, q * .95, 10.7), (s * .95, q * .95, 11.4 + L + .1), .06, 6, 'steel')
        if end > 14.5: b.box((1.5, 1.5, end - 13.9), (0, 0, (end + 13.85) / 2), 'steel'); [b.box((1.75, 1.75, .14), (0, 0, z), 'hull_grey', .02) for z in np.arange(14.2, end, 1.1)]
    d = m[:3, 2]; e = np.array([d[0], d[1], max(d[2], 0)]); e = e / np.linalg.norm(e) * 8; S.add(b, f'beam{a}', 'beam', ex=e, t=(.05, .6))
b = Builder()
for a in BA: b.rod(pt(BT, a, .45), pt(BT, a, 8.4), .035, 6, 'light_blue', caps=False)
S.add(b, 'rays', 'beam')

# ---------------------------------------------------------------- 電漿
b = Builder(); b.sphere(.34, C, 24, 'plasma_core'); S.add(b, 'core', 'plasma')
b = Builder(); b.cyl_uv = 1.
def cone(k, x1, m):
    xx = np.linspace(.9, x1, 24); r = np.interp(xx, [-15, -11, -7.9, -5, -1, .5, .9], [5.0, 3.9, 2.7, 1.7, .75, .45, .02]) * k; b.lathe(np.c_[xx, r][::-1], seg=48, mat=m)
with b.at(TC): cone(.92, -14.4, 'D12_pA'); cone(.6, -13.6, 'D12_pA'); cone(.25, -12, 'D12_pB')
S.add(b, 'plume', 'plasma')

# ---------------------------------------------------------------- 靶丸注入管 (+X 側)
b = Builder()
with b.at(TC):
    b.tube(.34, .22, 5.2, 17.6, seg=22, mat='steel'); b.lathe([(4.6, .24), (5.4, .34), (6.4, .8), (7.0, .8)], seg=28, mat='D12_ves'); b.cyl(1.0, 6.9, 7.1, 28, 'steel', .03)
    for k in range(12): x = 9.4 + k * .62; b.tube(.78, .36, x, x + .34, seg=26, mat='copper' if k % 2 else 'brass', bevel=.04)
    for s in (0, 120, 240):
        with b.at(R('x', s + 60)): b.rod((9.2, 0, .95), (16.9, 0, .95), .06, 6, 'frame')
    for x in (9.15, 16.9): b.cyl(1.1, x - .1, x + .1, 28, 'steel', .02)
    b.cyl(1.75, 17.4, 19.2, 36, 'paint_white', .12); b.torus(1.76, .07, 18.3, seg=40, tube=8, mat='accent')
    for k in range(10):
        with b.at(R('x', k * 36)): b.rod((19.1, 0, 1.25), (19.5, 0, 1.25), .24, 12, 'copper')
    b.cyl(.5, 19.1, 19.8, 18, 'frame', .05)
for x in (10.2, 14.2, 18.3): b.box((.5, 1.6, .4), (x, 0, 9.9 if x < 18 else 9.1), 'frame', .04); [b.beam((x, s * .6, 9.8 if x < 18 else 9.0), (x, s * 1.5, .1), .22, .22, 'paint_white') for s in (-1, 1)]
b.sphere(.09, C + (3.2, 0, 0), 12, 'foil_gold')
S.add(b, 'injector', 'injector', ex=(13, 0, 0), t=(.05, .7))

# ---------------------------------------------------------------- 診斷儀器 ×3
for i, (t, a, L) in enumerate(DIM):
    b = Builder(); m, _ = frame(C, pt(t, a, 1.))
    with b.at(m, XZ):
        b.lathe([(1.9, .03), (2.1, .09), (5.2, .30)], seg=20, mat='steel'); b.cyl(.34, 5.2, 9.0, 20, 'steel'); b.cyl(1.02, 8.44, 8.62, 28, 'steel', .02); b.tube(.8, .36, 8.6, 9.8, seg=28, mat='steel'); b.cyl(1.0, 9.7, 9.95, 28, 'steel', .03); b.cyl(.72, 9.95, L, 26, 'paint_yellow', .06); b.cyl(.82, L - .5, L - .2, 26, 'steel', .03)
        for s in (-1, 1): b.box((L - 10.4, .14, .14), ((L + 10.2) / 2, s * .82, 0), 'steel')
        b.box((1.1, .7, .6), ((L + 10) / 2, 0, .9), 'paint_dark', .05); b.box((.6, .5, .03), ((L + 10) / 2, 0, 1.22), 'screen')
    d = m[:3, 2]; e = np.array([d[0], d[1], max(d[2], .0)]); S.add(b, f'dim{i}', 'diag', ex=e / np.linalg.norm(e) * 11, t=(.05, .6))

# ---------------------------------------------------------------- 束流收集靶 (噴流盡頭)
b = Builder()
with b.at(TC):
    b.lathe([(-18.6, 6.6), (-17.2, 6.6), (-16.6, 6.2), (-17.0, 3.2), (-17.4, 0)], seg=64, mat='hull_grey')
    for r in np.arange(.7, 6.1, .62): x = np.interp(r, [0, 3.2, 6.2], [-17.32, -16.92, -16.5]); b.torus(r, .2, x, seg=72, tube=9, mat='copper' if int(r / .62) % 2 else 'ceramic_black')
    b.tube(6.9, 6.55, -18.7, -16.9, seg=72, mat='frame', bevel=.06)
for s in (-1, 1): b.beam((-17.8, s * 5.2, 6.4), (-17.8, s * 6.4, 0), .6, .6, 'frame'); b.beam((-17.8, s * 5.2, 6.4), (-17.8, s * 1.0, .1), .3, .3, 'frame')
for y in (-1.4, 0, 1.4): b.pipe([(-18.6, y, 8), (-19.6, y, 7.4), (-19.6, y, .3)], .22, 10, 'accent_blue' if y else 'copper', bend=.5)
S.add(b, 'dump', 'nozzle', ex=(-21, 0, 0), t=(0, .7))

# ---------------------------------------------------------------- 緩衝基座與地板
b = Builder()
for q in np.arange(22.5, 360, 45):
    x, y = 6.3 * math.cos(rad(q)), 6.3 * math.sin(rad(q)); z1 = 11 - math.sqrt(max(9.5 ** 2 - 6.3 ** 2, 0)) 
    if y < 0: z1 = min(z1, 3.7)
    b.box((1.3, 1.3, .7), (x, y, .35), 'concrete', .06); b.rod((x, y, .6), (x, y, 2.3), .48, 18, 'paint_yellow'); b.rod((x, y, 2.2), (x, y, z1 + .1), .32, 16, 'steel'); b.rod((x, y, 2.0), (x, y, 2.35), .58, 18, 'steel'); b.box((1.1, 1.1, .3), (x, y, z1 + .1), 'frame', .04)
    x2, y2 = 6.3 * math.cos(rad(q + 45)), 6.3 * math.sin(rad(q + 45)); b.beam((x, y, 1.0), (x2, y2, 2.2), .16, .16, 'frame'); b.beam((x, y, 2.2), (x2, y2, 1.0), .16, .16, 'frame')
S.add(b, 'mount', 'mount')
b = Builder(); RF = 20.5
with b.at(XZ): b.cyl(RF, -1.0, -.02, 96, 'concrete', .12); b.tube(RF + .08, RF - .5, -.5, .03, seg=96, mat='frame_dark'); b.tube(12.9, 12.6, -.02, .04, seg=96, mat='steel'); b.tube(10.2, 9.9, -.02, .02, seg=96, mat='paint_yellow')
for k in range(5): b.box((3.2, .3, .03), (-8 + k * 4, -11.2, .02), 'caution')
S.add(b, 'floor', 'building')

# ---------------------------------------------------------------- 環廊與後牆
b = Builder(); d = Builder(); pl = lambda q, r, z=0: np.array([r * math.cos(rad(q)), r * math.sin(rad(q)), z]); FZ = (5.2, 10.4, 15.6); A0, A1 = 14, 166
for z in FZ:
    qs = np.linspace(A0, A1, 40); poly = [pl(q, 17.6)[:2] for q in qs] + [pl(q, 11.6)[:2] for q in qs[::-1]]; b.prism(poly, .28, 'concrete', 0, z - .3); b.prism([pl(q, 17.4)[:2] for q in qs] + [pl(q, 11.75)[:2] for q in qs[::-1]], .03, 'floor', 0, z - .02)
    b.railing([pl(q, 11.7, z) for q in np.linspace(A0, A1, 27)], 1.05, 1.3, 'paint_yellow', .03)
    for e in (A0, A1): b.railing([pl(e, 11.7, z), pl(e, 17.3, z)], 1.05, 1.3, 'paint_yellow', .03)
    for u, v in zip(qs, qs[1:]): b.beam(pl(u, 11.6, z - .2), pl(v, 11.6, z - .2), .12, .42, 'frame')
    for q in np.linspace(A0 + 8, A1 - 8, 9): d.boxes(np.array([T(*pl(q, 14.4, z - .42)) @ R('z', q + 90)]), (1.6, .2, .08), 'light_white')
CQ = np.linspace(A0 + 2, A1 - 2, 9)
for i, q in enumerate(CQ):
    with b.at(T(*pl(q, 17.2)), R('z', q)): b.box((.5, .5, 20.4), (0, 0, 10.2), 'frame_white', .05)
    for z in FZ: b.beam(pl(q, 17.0, z - 1.6), pl(q, 13.6, z - .35), .2, .2, 'frame')
for i, (u, v) in enumerate(zip(CQ, CQ[1:])):
    m = (u + v) / 2; w = 2 * 17.8 * math.sin(rad((v - u) / 2)) + .1
    with b.at(T(*pl(m, 17.75)), R('z', m + 90)):
        b.box((w, .25, 20.6), (0, 0, 10.3), 'hull_grey', .03)
        for z in (0, *FZ):
            if (i + int(z)) % 3 == 0: b.box((w - 1.2, .12, 2.6), (0, .2, z + 2.3), 'hull_white', .04); b.box((w - 2.0, .06, .5), (0, .3, z + 3.0), 'shipwin')
            else: b.box((w - 1.0, .12, 3.4), (0, .2, z + 2.2), 'hull_dark', .04); b.pipe([(-w / 2 + .5, .4, z + 3.6), (w / 2 - .5, .4, z + 3.6)], .12, 8, 'copper'); b.pipe([(-w / 2 + .5, .4, z + 3.2), (w / 2 - .5, .4, z + 3.2)], .16, 8, 'foil_silver')
for k, z in enumerate((0, *FZ)):                                # 樓上機櫃
    for q in np.arange(A0 + 9, A1 - 6, 9.):
        if rng.random() < .28: continue
        kind = rng.integers(3); h = (2.1, 1.9, 1.3)[kind]
        with d.at(T(*pl(q, 16.2, z)), R('z', q + 90)): d.box((1.5, .8, h), (0, 0, h / 2), ('paint_dark', 'tech', 'paint_white')[kind], .04); d.box((1.3, .03, h * .75), (0, .41, h * .52), ('data', 'tech_dark', 'screen')[kind])
S.add(b, 'gallery', 'building', ex=(0, 17, 0), t=(0, .5)); S.add(d, 'gallery_d', 'building', ex=(0, 17, 0), t=(0, .5))

# ---------------------------------------------------------------- 換磚機械臂 (正面)
b = Builder(); B0 = np.array([-7.6, -13.4, 0])
b.box((3.0, 2.2, .5), B0 + (0, 0, .35), 'paint_dark', .08); [b.box((3.3, .35, .4), B0 + (0, s, .22), 'rubber', .1) for s in (-.95, .95)]; b.box((1.0, 1.7, .8), B0 + (-.9, 0, 1.0), 'paint_orange', .08); b.rod(B0 + (.4, 0, .5), B0 + (.4, 0, 1.7), .7, 24, 'paint_orange')
J = [B0 + (.4, 0, 1.9), np.array([-6.6, -12.9, 7.6]), np.array([-4.2, -9.6, 12.6]), np.array([-3.3, -6.6, 11.4]), np.array([-2.75, -4.5, 9.0])]; rr = [.42, .34, .24, .16]
for i, (u, v) in enumerate(zip(J, J[1:])): b.rod(u, v, rr[i], 18, 'paint_white', r2=rr[i] * .85); m, L = frame(u, v); b.sphere(rr[i] * 1.35, u, 20, 'paint_orange'); 
b.sphere(.2, J[-1], 14, 'steel')
for i, (u, v) in enumerate(zip(J[:3], J[1:4])): b.rod(u + (v - u) * .1 + (0, -.45, .1), u + (v - u) * .75 + (0, -.38, .1), .09, 8, 'copper')
m, _ = frame(J[-1], GAPQ)
with b.at(m): b.rod((0, 0, 0), (0, 0, .5), .1, 10, 'steel'); b.box((.6, .12, .1), (0, 0, .5), 'accent', .02); [b.box((.05, .3, .35), (s * .3, 0, .65), 'steel') for s in (-1, 1)]; b.box((.5, .5, .07), (0, 0, .78), 'ceramic_black', .02)
b.box((1.1, 1.1, .9), (-10.6, -13.0, .45), 'paint_grey', .05); [b.box((.5, .5, .06), (-10.6 + x, -13.0 + y, .93 + k * .07), 'ceramic_black', .01) for x in (-.27, .27) for y in (-.27, .27) for k in range(3)]
S.add(b, 'arm', 'arm')

# ---------------------------------------------------------------- 正面作業平台與控制台、人員
b = Builder(); PZ = 7.0
b.box((5.4, 3.0, .2), (10.2, -7.6, PZ - .1), 'tech', .03); b.railing([(7.6, -6.2, PZ), (7.6, -9.0, PZ), (12.8, -9.0, PZ), (12.8, -6.2, PZ)], 1.05, 1.3, 'paint_yellow', .03)
for x in (7.9, 12.5): [b.box((.24, .24, PZ), (x, y, PZ / 2), 'frame') for y in (-6.4, -8.8)]
b.beam((7.9, -8.8, .3), (12.5, -8.8, PZ - .4), .12, .12, 'frame'); b.beam((12.5, -8.8, .3), (7.9, -8.8, PZ - .4), .12, .12, 'frame')
n = 24
for i in range(n): b.box((.26, 1.0, .05), (12.95 + i * .25, -7.4, PZ - (i + 1) * PZ / (n + 1)), 'tech')
for y in (-6.88, -7.92): b.beam((12.8, y, PZ - .05), (12.8 + n * .25, y, .1), .06, .28, 'frame'); b.pipe([(12.8, y, PZ + 1), (12.8 + n * .25, y, 1.05), (12.8 + n * .25, y, .1)], .03, 6, 'paint_yellow')
for k, x in enumerate((-2.6, .4, 3.4)):                          # 控制台一排
    with b.at(T(x, -15.6 + .25 * abs(k - 1), 0), R('z', (k - 1) * 8)):
        b.box((2.7, .8, .8), (0, 0, .4), 'paint_dark', .05); b.mesh([(-1.25, -.36, .82), (1.25, -.36, .82), (1.25, .2, 1.02), (-1.25, .2, 1.02)], np.array([[0, 1, 2, 3]]), 'screen'); b.box((2.6, .06, .62), (0, .36, 1.45), 'paint_dark', .02); b.box((2.5, .02, .54), (0, .32, 1.45), 'screen'); b.box((.5, .5, .08), (-.5, -1.0, .46), 'fabric_grey', .02); b.box((.5, .08, .5), (-.5, -1.25, .75), 'fabric_grey', .02); b.rod((-.5, -1.0, 0), (-.5, -1.0, .45), .05, 8, 'steel')
S.add(b, 'platform', 'building')
b = Builder()
def suit(p, rot, pose='stand', top='fabric_white'): S.person(b, p, rot, pose, top, 'fabric_white' if top == 'fabric_white' else 'fabric_grey')
for k, x in enumerate((-2.6, .4, 3.4)): S.person(b, (x - .5, -16.6 + .25 * abs(k - 1), 0), 0, 'sit', ('fabric_blue', 'fabric_white', 'fabric_blue')[k])
S.person(b, (5.6, -14.6, 0), 30, 'stand', 'paint_orange'); S.person(b, (-10.2, -14.4, 0), 10, 'work', 'paint_yellow'); S.person(b, (-1.4, -12.6, 0), 80, 'walk', 'fabric_blue')
for p, q in (((9.0, -6.9, PZ), 25), ((10.6, -7.2, PZ), 40)):
    S.person(b, p, q, 'work' if q == 25 else 'stand', 'fabric_white', 'fabric_white')
    with b.at(T(*p), R('z', q)): b.sphere(.15, (0, .01, 1.62), 16, 'paint_white'); b.box((.2, .05, .11), (0, .135, 1.62), 'glass_dark')
S.add(b, 'crew_f', 'crew'); b = Builder()
for q, z, r, pose, top in ((48, 0, 13.6, 'walk', 'paint_orange'), (62, 1, 12.6, 'stand', 'fabric_blue'), (66, 1, 12.7, 'stand', 'fabric_white'), (118, 1, 12.6, 'work', 'fabric_blue'), (140, 1, 13.5, 'walk', 'paint_orange'), (84, 2, 12.6, 'stand', 'fabric_white'), (128, 2, 12.6, 'stand', 'fabric_blue'), (40, 2, 14, 'walk', 'fabric_blue'), (95, 3, 12.7, 'stand', 'paint_orange'), (150, 3, 12.8, 'stand', 'fabric_white')):
    S.person(b, pl(q, r, (0, *FZ)[z]), q + 90 if pose != 'walk' else q, pose, top)
S.add(b, 'crew_g', 'crew', ex=(0, 17, 0), t=(0, .5))

S.light(C + (0, -1.5, 1), '#c9a8ff', .9, 12); S.light((4, 11, 14), '#ffe8cc', .5, 16); S.light((-9, 12, 8), '#dfeaff', .5, 16); S.light((2, -13, 7), '#fff2df', .45, 12)
S.view('hero', target=(0, -1, 8.6), dist=82, az=-68, el=21)
S.view('ex', target=(9, 0, 17), dist=165, az=-72, el=17, explode=1)
S.view('close', target=(0, 0, 10.6), dist=27, az=-74, el=22)
S.view('c2', target=(2, -14, 4), dist=26, az=-60, el=18)
