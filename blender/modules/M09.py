"""M09 燃料槽區 — 12 顆 2.4 km 球槽，兩排各 6 顆環繞脊柱。
球心：a = -80,-20,40,100,160,220；r=25；x=±12.7。前兩個角度 (4 顆) 落在剖面切口內。
每顆槽的極軸都平行船軸：加速時燃料沉向 -X 極，出口在 -X 極。"""
import math, numpy as np
import shiplib as S
from shiplib import *
import kit_d as K
from kit_d import rods, pol, sph, sweep, rect

K.custom('M09_slush', color='#a9dbee', rough=.9, metal=0., tex='ice', tile=5, emissive='#2f86ad', estr=.22)
K.custom('M09_he3', color='#d9c6ff', rough=.5, metal=0., tex='ice', tile=3, emissive='#8a5cff', estr=.8)
K.custom('M09_foil2', color='#c98a2c', rough=1.1, metal=.95, tex='foil', tile=3.5)

RC, XC = 25., 12.7
RW, RI = 11.0, 10.6                      # 壓力殼外／內徑
ANG = [-80, -20, 40, 100, 160, 220]; MID = [-50, 10, 70, 130, 190, 250]
FRONT = {(-20, -1): 'A', (-20, 1): 'B', (-80, -1): 'C', (-80, 1): 'D'}
W = (-125., 25.); WK = (25., 235.)       # 壓力殼切口／保留
C = lambda a, s: pol(a, RC, s * XC)
at = lambda a, s: T(*C(a, s))

S.spine(-26, 26); S.collar(-26); S.collar(26)

# 拆解向量 -------------------------------------------------------------------
def base(s): return np.array([15. * s, 0, 0])
def lift(a, s): return np.array([13.5 * s, -2.5, 8. if a == -20 else -9.])      # 每剝一層往外多走一步
rng = np.random.default_rng(9)

def shell2(b, ro, ri, a, seg, mo, mi, mc=None):
    """雙材質球殼 (外 mo / 內 mi / 切面 mc)"""
    f = np.linspace(0, math.pi, seg // 2 + 1); P = np.stack([-np.cos(f), np.sin(f)], 1); P[0, 1] = P[-1, 1] = 0
    b.lathe(P * ro, a, seg, mo); b.lathe(P[::-1] * ri, a, seg, mi)
    for q, sg in zip(a, (-1, 1)):
        c = np.array([0, math.sin(rad(q)), math.cos(rad(q))]); V = np.concatenate([P[:, :1] * [1, 0, 0] * r + P[:, 1:] * c * r for r in (ro, ri)]); n = len(P); k = np.arange(n - 1); F = np.stack([k, k + n, k + n + 1, k + 1], 1)
        e = np.array([0, math.cos(rad(q)), -math.sin(rad(q))]) * sg; m = n // 2; nn = np.cross(V[m + n] - V[m], V[m + 1] - V[m]); b.mesh(V, F if nn @ e > 0 else F[:, ::-1], mc or mo)

# ============================================================ 外護片
def tiles(b, a, s, ar, seed, step=15., mats=('hull_white',) * 6 + ('hull_grey',)):
    """陶瓷護片：四條經線與赤道留維修縫，露出底下金箔"""
    with b.at(at(a, s)):
        for k, (f0, f1) in enumerate(((21, 50), (52, 86), (94, 128), (130, 159))):
            K.sph_tiles(b, 11.62, .2, (f0, f1), ar, step, .1, mats, seed=seed + k, skip=lambda f, q, r: r.random() < .025)

def belt(b, a, s, ar=(0, 360)):
    """赤道支撐環 + 極蓋"""
    with b.at(at(a, s)):
        b.tube(12.0, 11.4, -.55, .55, ar, 72, 'hull_dark', .08); b.tube(12.08, 11.9, -.18, .18, ar, 72, 'steel')
        for x, sg in ((-10.4, -1), (10.4, 1)):
            b.tube(5.0, 4.5, min(x, x + sg * .55), max(x, x + sg * .55), ar, 48, 'hull_grey', .08)

for grp, angs, d in (('up', (40, 100), pol(70, 1)), ('dn', (160, 220), pol(190, 1))):
    b = Builder(); g = Builder()
    for a in angs:
        for s in (-1, 1):
            tiles(b, a, s, (0, 360), int(a * 7 + s) & 999, 20.)
            with g.at(at(a, s)): g.sphere(11.4, seg=38, mat='foil_gold')
    S.add(b, f'shield_{grp}', 'shield', ex=d * 30, t=(.0, .4), ext=True); S.add(g, f'mli_{grp}', 'mli', ex=d * 15, t=(.15, .55), ext=True)
for s in (-1, 1):
    b = Builder(); g = Builder(); g2 = Builder()
    for a in (-20, -80):
        tiles(b, a, s, (40, 220), int(a * 7 + s) & 999, mats=('hull_white',))
        with g.at(at(a, s)):
            for i, (r, e, m) in enumerate(((11.44, 0, 'foil_gold'), (11.3, 5, 'foil_silver'), (11.16, 10, 'M09_foil2'))):   # 每層往切口多露 5 度 → 看得到疊層
                if i == 0: g.sphere(r, seg=44, mat=m, a=(35 - e, 225 + e), t=.1)
                else:
                    with g2.at(at(a, s)): g2.sphere(r, seg=44, mat=m, a=(35 - e, 225 + e), t=.1)
    S.add(b, f'shield_rest{s}', 'shield', ex=base(s) + (0, 24, 0), t=(0, .5), ext=True); S.add(g, f'mli_rest{s}', 'mli', ex=base(s) + (0, 12, 0), t=(.1, .55), ext=True); S.add(g2, f'mli_inner{s}', 'mli', ex=base(s) + (0, 6, 0), t=(.15, .6))
for (a, s), nm in FRONT.items():
    b = Builder(); tiles(b, a, s, (-140, 40), int(a * 7 + s + 5) & 999); S.add(b, f'shield_w{nm}', 'shield', ex=base(s) + lift(a, s) * 3, t=(0, .45), cut=True, ext=True)
    b = Builder()
    with b.at(at(a, s)):
        b.sphere(11.44, seg=44, mat='foil_gold', a=(-135, 35), t=.2)
    S.add(b, f'mli_w{nm}', 'mli', ex=base(s) + lift(a, s) * 2, t=(.12, .6), cut=True, ext=True)

# ============================================================ 壓力內膽
def ribs_in(b, ar):
    for f in np.arange(24, 160, 12): K.parallel(b, RI - .32, RI + .02, .1, f, ar, 72, 'steel')
    for q in np.arange(ar[0] + 6, ar[1] - 2, 12): K.merid(b, RI - .26, RI + .02, .09, q, (14, 166), 26, 'steel')
def ribs_out(b, ar):
    for f in np.arange(20, 165, 10): K.parallel(b, RW, RW + .14, .09, f, ar, 72, 'steel')
    for q in np.arange(ar[0] + 5, ar[1], 10): K.merid(b, RW - .02, RW + .12, .08, q, (12, 168), 26, 'steel')
b = Builder()
for a in ANG[2:]:
    for s in (-1, 1):
        with b.at(at(a, s)): b.sphere(RW, seg=44, mat='steel')
S.add(b, 'vessel_back', 'vessel')
b = {-1: Builder(), 1: Builder()}
for (a, s), nm in FRONT.items():
    with b[s].at(at(a, s)):
        if nm == 'D': b[s].sphere(RW, seg=64, mat='steel'); ribs_out(b[s], (0, 360))
        else: shell2(b[s], RW, RI, WK, 64, 'steel', 'hull_grey'); ribs_in(b[s], WK)
for s in (-1, 1): S.add(b[s], f'vessel_rest{s}', 'vessel', ex=base(s), t=(.1, .6))
for (a, s), nm in FRONT.items():
    if nm == 'D': continue
    b = Builder()
    with b.at(at(a, s)): shell2(b, RW, RI, W, 64, 'steel', 'hull_grey'); ribs_in(b, W); ribs_out(b, W)
    S.add(b, f'vessel_w{nm}', 'vessel', ex=base(s) + lift(a, s) * 1.0, t=(.25, .75), cut=True)

# ============================================================ 槽內
LV = {'A': 3.2, 'B': -1.5, 'C': -5.5}
for nm in 'ABC':
    (a, s), = [k for k, v in FRONT.items() if v == nm]; e = base(s)
    bf, bb, bc, bh, bs = (Builder() for _ in range(5)); lv = LV[nm]; M = at(a, s)
    with bf.at(M):      # 氘漿
        f = np.linspace(0, math.acos(-lv / 10.3), 26); b0 = np.stack([-np.cos(f) * 10.3, np.sin(f) * 10.3], 1); b0[0, 1] = .75
        P = np.vstack([b0, [(lv, .75)]]); bf.lathe(P, (31, 229), 96, 'M09_slush', closed=True)
    with bb.at(M):      # 防晃隔板
        for x in (-7.2, -3.6, 0., 3.6, 7.2):
            ro = math.sqrt(RI ** 2 - x ** 2) - .05; K.perf_ring(bb, x, ro - 2.7, ro, 3, 46, WK, .1, .6, 'steel')
        for q in (47, 89, 131, 173, 215):        # 徑向導流葉片 (表面張力集液)
            K.merid(bb, 8.0, RI, .07, q, (8, 46), 12, 'steel'); K.merid(bb, 9.6, RI, .07, q, (46, 150), 20, 'steel')
    with bc.at(M):      # 中央集液柱
        bc.tube(.62, .5, -10.4, 10.4, seg=28, mat='hull_grey')
        for x in np.arange(-9.6, 10, 1.2): bc.tube(.78, .6, x - .1, x + .1, seg=28, mat='steel', bevel=.03)
        for x in np.arange(-9, 9.5, 1.2): bc.boxes(polar(np.arange(0, 360, 45.), .6, x), (.62, .2, .05), 'tech_dark')
        bc.lathe([(-10.55, 2.2), (-9.7, 1.9), (-9.2, 1.0), (-9.0, .62)], seg=36, mat='steel'); bc.torus(2.0, .1, -9.9, seg=36, tube=8, mat='copper')
        for q in range(0, 360, 45): bc.beam(pol(q, .7, -9.2), pol(q, 2.6, -10.0), .06, .5, 'steel')
        bc.lathe([(8.6, .62), (9.2, 1.0), (10.3, 1.5)], seg=32, mat='steel'); bc.torus(1.9, .09, 8.2, seg=36, tube=8, mat='copper')      # 噴淋環
        for q in range(0, 360, 30): bc.rod(pol(q, 1.9, 8.2), pol(q, 2.15, 7.85), .05, 5, 'brass')
        for q in range(0, 360, 90): bc.rod(pol(q, .6, 8.2), pol(q, 1.9, 8.2), .05, 6, 'copper')
        # 檢查走道：繞柱平台 + 照明
        for x in ((7.0, -.6) if nm != 'C' else (7.0, 1.2, -3.8)):
            if x - .3 < lv: continue
            bc.tube(1.7, .8, x - .05, x + .05, seg=32, mat='frame'); bc.torus(1.7, .035, x + .2, seg=32, tube=5, mat='frame_white'); bc.torus(1.55, .04, x + .09, seg=32, tube=5, mat='light_white')
            rods(bc, [pol(q, 1.7, x) for q in range(0, 360, 20)], [pol(q, 1.7, x + .22) for q in range(0, 360, 20)], .02, 4, 'frame_white')
    hx = 5.2 if nm == 'A' else 3.6 if nm == 'B' else 2.6
    with bh.at(M, T(hx, 0, 0)):      # 氦-3 內槽
        cutw = (35, 225) if nm != 'B' else (0, 360)
        if nm == 'B': bh.sphere(2.75, seg=48, mat='foil_silver')
        else:
            bh.sphere(2.75, seg=48, mat='foil_silver', a=cutw, t=.08); bh.sphere(2.6, seg=48, mat='copper', a=(30, 230), t=.14)
            f = np.linspace(0, math.acos(-.3), 18); P = np.stack([-np.cos(f) * 2.38, np.sin(f) * 2.38], 1); P[0, 1] = .7; P[0, 0] = -2.2; bh.lathe(np.vstack([P, [(.7, .7)]]), (36, 224), 48, 'M09_he3', closed=True)
        for q in (60, 130, 200): bh.lathe([(-2.7 * math.cos(z), 2.83 * math.sin(z)) for z in np.linspace(.3, 2.84, 14)], (q - 1.2, q + 1.2), 360, 'hull_dark')
        for x in (-2.62, 2.62): bh.tube(1.05, .6, x - .12, x + .12, seg=28, mat='hull_dark', bevel=.03)
        for q in range(45, 226, 45):       # 低導熱吊索
            for x in (-1, 1): bh.rod(pol(q, 2.75, x * .3), pol(q, 9.3 if abs(hx) < 4.5 else 8.6, x * 2.2), .045, 5, 'frame_white')
    with bs.at(M):      # 液位感測
        for q in (52, 110, 168, 218):
            r = 6.2; bs.rod(pol(q, r, -7.6), pol(q, r, 7.9), .07, 6, 'frame_white')
            for x in np.arange(-7, 7.9, 1.):
                with bs.at(T(*pol(q, r, x))): bs.cyl(.14, -.09, .09, 8, 'light_green' if x < lv else 'accent')
            for x in (-7.2, 0, 7.2): bs.rod(pol(q, r, x), pol(q, r + 2., x), .04, 5, 'frame')
    S.add(bf, f'fuel_{nm}', 'fuel', ex=e + ((-9, 0, 0) if nm != 'B' else (0, 0, 0)) , t=(.45, .95)); S.add(bb, f'baffle_{nm}', 'baffle', ex=e, t=(.1, .6)); S.add(bc, f'column_{nm}', 'column', ex=e + (0, -9, 2), t=(.4, .9)); S.add(bh, f'he3_{nm}', 'he3', ex=e + (0, -15, 3), t=(.5, 1)); S.add(bs, f'gauge_{nm}', 'column', ex=e + (0, -3, .5), t=(.35, .85))
    # 液面浮冰
    k = 150; ch = Builder(); ch.box((1, 1, 1), mat='M09_slush', bevel=.18); q = rng.uniform(34, 226, k); rr = np.sqrt(rng.uniform(.03, 1, k)) * math.sqrt(10.2 ** 2 - lv ** 2); p = np.stack([np.full(k, lv), rr * np.sin(np.radians(q)), rr * np.cos(np.radians(q))], 1) + C(a, s)
    S.inst(ch, xf(p, rng.uniform(0, 90, k), np.c_[rng.uniform(.05, .22, k), rng.uniform(.15, .7, k), rng.uniform(.15, .7, k)]), f'floe_{nm}', 'fuel', ex=e + ((-9, 0, 0) if nm != 'B' else (0, 0, 0)), t=(.45, .95))

# ============================================================ 桁架籠
def cage(b, mids, ar, nring):
    for x, w in ((-24.9, 2.0), (0, 1.3), (24.9, 2.0)):
        K.ring_truss(b, 36.7, w, x, ar, nring, .14, 'frame_white', 2.2)
    for q in mids:
        for x0, x1 in ((-24, -.8), (.8, 24)):
            K.btruss(b, pol(q, 36.6, x0), pol(q, 36.6, x1), 2.2, 9, .15, 'frame_white', roll=q)
        for x in (-24.9, 0, 24.9):
            K.btruss(b, pol(q, 12.2, x), pol(q, 35.6, x), 1.5, 11, .11, 'frame_white')
            with b.at(polar(q, 36.7, x)): b.box((2.5, 3.0, 2.7), mat='shipwin', bevel=.25); b.box((1.6, 1.6, .5), (0, 0, 1.2), 'accent', .1)
b = Builder(); cage(b, (10, 70, 130, 190, 250), (10, 250), 42); S.add(b, 'cage_keep', 'truss', ext=True)
b = Builder(); cage(b, (-50,), (-110, 10), 21); S.add(b, 'cage_cut', 'truss', ex=(0, -4, 56), t=(0, .5), cut=True, ext=True)
def inner_frame(b, mids, ar, sp):       # 內框
    for q in mids: K.btruss(b, pol(q, 12.4, -24.2), pol(q, 12.4, 24.2), .9, 48, .07, 'frame', roll=q)
    for x in (-24.9, 0, 24.9):
        K.ring_truss(b, 12.4, .8, x, ar, n=int((ar[1] - ar[0]) / 7.5), rc=.07, mat='frame')
        for q in sp: b.beam(pol(q, 3.3, x), pol(q, 12, x), .22, .5, 'frame_dark')
b = Builder(); inner_frame(b, (10, 70, 130, 190, 250), (10, 250), range(10, 251, 30)); S.add(b, 'frame_in', 'truss')
b = Builder(); inner_frame(b, (-50,), (-110, 10), (-80, -50, -20)); S.add(b, 'frame_in_cut', 'truss', ex=(0, -4, 56), t=(0, .5), cut=True)

# 支撐環與減震撐桿
def struts(b, a, s, sides=(-30, 30)):
    c = C(a, s)
    for sd in sides:
        for r, dx, m in ((36.0, 5.0, 'steel'), (12.8, 4.2, 'steel')):
            for sx in (-1, 1):
                p1 = pol(a + sd, r, s * XC + sx * dx); d = pol(a + sd, r, s * XC) - c; d /= np.linalg.norm(d); p0 = c + d * 12.02
                v = (p1 - p0); L = np.linalg.norm(v); v /= L; b.rod(p0, p1, .17, 8, m); b.rod(p0 + v * L * .3, p0 + v * L * .72, .3, 10, 'hull_grey'); b.rod(p0 + v * L * .3, p0 + v * L * .36, .34, 10, 'accent')
            fr, _ = S.frame(c + d * 11.9, c + d * 13)
            with b.at(fr): b.box((1.5, 1.5, .7), mat='hull_dark', bevel=.12)
b = Builder()
for a in ANG[2:]:
    for s in (-1, 1): belt(b, a, s); struts(b, a, s)
S.add(b, 'strut_back', 'truss')
for s in (-1, 1):
    b = Builder()
    for a in (-20, -80): belt(b, a, s, (40, 220)); struts(b, a, s, (30,) if a == -20 else (-30,))
    S.add(b, f'strut_rest{s}', 'truss', ex=base(s), t=(.1, .6))
    for a in (-20, -80):
        b = Builder(); belt(b, a, s, (-140, 40)); struts(b, a, s, (-30,) if a == -20 else (30,)); S.add(b, f'strut_cut{a}{s}', 'truss', ex=base(s) + lift(a, s) * 3, t=(0, .45), cut=True)

# ============================================================ 屏蔽花瓣：堵住槽與槽之間的縫
def petal(b, q):
    sec = lambda x0, x1, r0, r1, w, m: b.lathe([(x0, r1), (x1, r1), (x1, r0), (x0, r0)], (q - w, q + w), 144, m, closed=True)
    sec(24.45, 24.95, 13.0, 34.0, 16, 'hull_dark'); sec(24.95, 25.35, 13.5, 33.4, 15, 'hull_dark')
    for i in range(6):      # 含硼塊：一格一格可更換
        for sd in (-1, 1): r0 = 13.9 + i * 3.25; a0 = q + sd * 7.2; b.lathe([(25.35, r0 + 3.0), (25.85, r0 + 2.85), (25.85, r0 + .15), (25.35, r0)], (a0 - 6.6, a0 + 6.6), 144, 'hex_tile', closed=True)
b = Builder(); [petal(b, q) for q in (10, 70, 130, 190, 250)]; S.add(b, 'petal_keep', 'petal', ex=(64, 0, 0), t=(0, .45), ext=True)
b = Builder(); petal(b, -50); S.add(b, 'petal_cut', 'petal', ex=(64, 0, 0), t=(0, .45), cut=True, ext=True)

# ============================================================ 冷凍機 + 散熱板
def cryo(b, g, q):
    for x in (-18.6, -6.6, 6.6, 18.6):
        for sd in (-1, 1):
            m = (polar(q, 36.6, x), T(0, sd * 1.5, .5), R('x', sd * -20))
            with b.at(*m):
                b.box((8.2, 4.2, .16), (0, sd * 2.6, 0), 'radiator_cold', .04)
                for xx in (-4.15, 4.15): b.beam((xx, sd * .2, 0), (xx, sd * 4.8, 0), .16, .3, 'frame_dark')
            with g.at(*m):
                for y in np.linspace(.8, 4.5, 4): g.rod((-4.2, sd * y, .12), (4.2, sd * y, .12), .07, 6, 'copper')
        with g.at(polar(q, 37.5, x)):
            g.box((3.4, 1.5, .8), mat='hull_grey', bevel=.14)
            for i in (-1, 0, 1):
                with g.at(T(i * 1.0, 0, .4), R('y', -90)): g.cyl(.34, 0, .4, 12, 'steel', .04); g.cyl(.2, .4, .75, 10, 'copper', .03)
b = Builder(); g = Builder(); [cryo(b, g, q) for q in (10, 70, 130, 190, 250)]; S.add(b, 'cryo_keep', 'cryo', ext=True); S.add(g, 'cryo_mach', 'cryo')
b = Builder(); g = Builder(); cryo(b, g, -50); S.add(b, 'cryo_cut', 'cryo', ex=(0, -4, 56), t=(0, .5), cut=True, ext=True); S.add(g, 'cryo_mach_cut', 'cryo', ex=(0, -4, 56), t=(0, .5), cut=True)

# ============================================================ 泵站
def station():
    b = Builder()
    b.box((7.2, 4.6, .3), (0, 0, 0), 'hull_dark', .06, base=True); b.box((7.4, .18, .5), (0, 2.3, 0), 'frame_white', base=True); b.box((7.4, .18, .5), (0, -2.3, 0), 'frame_white', base=True)
    for x in (-2.0, 0., 2.0):
        for y in (-1.1, 1.1):
            with b.at(T(x, y, .3), R('y', -90)):
                b.cyl(.82, 0, .25, 20, 'frame', .04); b.torus(.62, .27, .52, seg=24, tube=10, mat='steel'); b.cyl(.58, .3, 1.05, 20, 'steel', .05); b.cyl(.42, 1.05, 1.35, 16, 'hull_dark'); b.cyl(.6, 1.35, 2.5, 20, 'hull_grey', .08)
                for h in np.linspace(1.5, 2.3, 6): b.tube(.68, .55, h, h + .06, seg=20, mat='tech_dark')
                b.cyl(.34, 2.5, 2.75, 12, 'accent', .05)
            b.rod((x, y + math.copysign(.62, y), .82), (x, math.copysign(2.0, y), .82), .2, 8, 'steel')
    for y, m in ((-2.0, 'foil_silver'), (2.0, 'copper')):
        b.rod((-3.4, y, .82), (3.4, y, .82), .3, 14, m)
        for x in (-1., 1., 3.0): 
            with b.at(T(x, y, .82)): b.cyl(.42, -.08, .08, 14, 'steel')
    b.box((1.9, 1.9, 1.7), (-2.9 + 6.2, 0, .3), 'shipwin', .1, base=True); b.box((1.5, 1.5, .3), (3.3, 0, 2.0), 'hull_white', .06, base=True); b.box((.9, .5, .25), (3.3, 0, 2.3), 'tech', base=True)
    for x in (-3.05,):
        for y in (-.75, .75): b.sphere(.62, (x, y, 1.0), 20, 'foil_gold')
    b.box((.12, 1.0, .1), (0, 0, 2.2), 'light_white'); b.beam((-2.4, 0, 2.15), (2.4, 0, 2.15), .16, .1, 'frame_white')
    for x in (-2.4, 2.4): b.beam((x, 0, .3), (x, 0, 2.15), .12, .12, 'frame_white')
    return b
S.inst(station(), np.array([polar(q, 7.4, x) for q in MID for x in (-2.6, -19.6)]), 'pumps', 'pump')
b = Builder()      # 冷箱平台與站體之間的環廊
for x in (-6.9, 1.6, -23.6, -15.4):
    b.tube(7.2, 6.7, x - .3, x + .3, seg=48, mat='shipwin', bevel=.05)
S.add(b, 'pump_ring', 'pump')

# ============================================================ 輸送主管
b = Builder(); v = Builder()
for q in MID:
    p = pol(q, 5.0); b.rod((9, p[1], p[2]), (-25, p[1], p[2]), .5, 14, 'foil_silver')
    for x in np.arange(-24, 9, 3.): 
        with b.at(T(x, p[1], p[2])): b.cyl(.6, -.12, .12, 14, 'steel')
    with b.at(T(9, p[1], p[2])): b.cyl(.62, -.2, .3, 14, 'accent', .06)
for x in (-10.6, 5.2): b.torus(5.9, .38, x, seg=72, tube=12, mat='foil_silver')
for q in MID:
    for x in (-10.6, 5.2): b.rod(pol(q, 5.2, x), pol(q, 6.0, x), .3, 10, 'steel')
    b.pipe([(polar(q, 8.2, x) @ np.array([0, 2.0, 0, 1]))[:3] for x in (-6.0, -8.4)] + [pol(q + 14, 5.9, -10.6)], .28, 10, 'copper', bend=1.2)
    b.pipe([(polar(q, 8.2, x) @ np.array([0, 2.0, 0, 1]))[:3] for x in (-16.2, -13.4)] + [pol(q + 14, 5.9, -10.6)], .28, 10, 'copper', bend=1.2)
for a in ANG:      # 槽底 → 隔離閥 → 泵站
    for s, xp in ((1, .12), (-1, -25.05)):
        xe = -.0 if s > 0 else -23.2; q = a + 30
        e2 = (polar(q, 8.2, xe + (.6 if s > 0 else .2)) @ np.array([0, -2.0, 0, 1]))[:3]
        b.pipe([C(a, s) + (-11.3, 0, 0), C(a, s) + (xp - s * XC, 0, 0), pol(a, 13.6, xp), pol(a + 12, 10.4, xe), e2], .36, 12, 'foil_silver', bend=1.4, bn=5)
        for r in (22.5, 20.5, 14.8): 
            with b.at(polar(a, r, xp), R('y', -90)): b.cyl(.48, -.08, .08, 14, 'steel')
        b.pipe([C(a, s) + (11.2, 1.2, 0), C(a, s) + (11.9 if s < 0 else 12.0, 1.2, 0), pol(a - 6, 13.2, s * XC + 11.6), pol(a - 6, 4.5, s * XC + 11.6)], .15, 8, 'accent_blue', bend=.8)
        with v.at(polar(a, 17.4, xp), R('y', -90)):      # 閥：局部 X = 徑向
            v.cyl(.62, -.9, .9, 18, 'steel', .1); v.cyl(.8, -1.0, -.8, 18, 'hull_dark', .04); v.cyl(.8, .8, 1.0, 18, 'hull_dark', .04); v.sphere(.78, seg=20, mat='hull_grey')
            for sd in (-1, 1):
                with v.at(R('z', 90 * sd)): v.cyl(.3, .6, 1.2, 12, 'steel'); v.box((1.1, .9, .9), (1.75, 0, 0), 'accent', .12); v.cyl(.18, 2.3, 2.6, 10, 'brass')
S.add(b, 'mains', 'main'); S.add(v, 'valves', 'main')

# ============================================================ 加注口 + 補給船
def port(b, q, x):
    with b.at(polar(q, 38.05, x), R('y', -90)):
        b.cyl(1.5, 0, .7, 28, 'hull_white', .12); b.tube(1.25, .75, .7, 1.05, seg=28, mat='accent', bevel=.08); b.cyl(.7, .5, .8, 20, 'hull_dark')
        for i in range(6):
            with b.at(polar(i * 60, 1.35, .95)): b.box((.5, .3, .3), mat='hull_dark', bevel=.05)
b = Builder()
for q in (10, 70, 130, 190, 250):
    port(b, q, 0)
    for sd in (-1, 1):      # 加注管接到左右兩顆槽
        for s in (-1, 1):
            c = C(q + sd * 30, s); k = pol(q + sd * 9, 35.0, s * 3.2); e = c + (k - c) / np.linalg.norm(k - c) * 11.6; e2 = c + (k - c) / np.linalg.norm(k - c) * 14.5
            b.pipe([pol(q + sd * 1.6, 37.6, s * .8), pol(q + sd * 4, 37.4, s * 1.2), e2, e], .24, 8, 'hull_dark', bend=2.5)
# 加注船 (停在 a=10 的加注口上，長 700 m)
with b.at(polar(10, 41.4, 0)):
    b.box((1.0, 1.0, 2.4), (0, 0, -1.2), 'hull_dark', .1); b.cyl(.95, -2.6, 2.6, 24, 'hull_white', .3); b.tube(1.02, .9, -1.4, -1.1, seg=24, mat='accent'); b.tube(1.02, .9, 1.1, 1.4, seg=24, mat='accent')
    b.cyl(.8, 2.6, 3.8, 20, 'hull_white', .1, r2=.42); b.box((.5, .8, .3), (3.1, 0, .55), 'hull_dark', .08); b.cyl(.55, -3.3, -2.6, 16, 'hull_dark')
    for i in range(4):
        with b.at(T(-3.3, 0, 0), polar(i * 90 + 45, .45, 0)): b.lathe([(-.7, .34), (-.35, .26), (0, .14)], seg=14, mat='hull_dark')
    for sd in (-1, 1): b.box((2.2, 3.4, .07), (-.4, sd * 2.7, 0), 'radiator_cold', .02)
S.add(b, 'ports', 'port', ex=(0, 0, 14), t=(0, .35), ext=True)

# ============================================================ 維修爬行機器人
p = Builder(); p.box((.62, .42, .2), (0, 0, .2), 'accent', .05, base=True); p.box((.3, .3, .16), (.05, 0, .4), 'hull_white', .04, base=True); p.box((.05, .2, .06), (.31, 0, .32), 'light_white')
for x in (-.24, .24):
    for y in (-1, 1): p.beam((x, y * .2, .28), (x * 1.5, y * .42, .02), .06, .06, 'frame_dark'); p.box((.18, .12, .06), (x * 1.5, y * .43, 0), 'rubber', base=True)
p.pipe([(-.2, 0, .4), (-.35, 0, .85), (.1, 0, 1.0), (.42, 0, .7)], .035, 6, 'frame_white', bend=.15); p.box((.1, .1, .16), (.42, 0, .55), 'steel')
def on_sph(a, s, r, f, q, inward=False, yaw=0):
    P = sph(f, q, r); z = P / np.linalg.norm(P) * (-1 if inward else 1); x = np.cross([.13, .4, .9], z); x /= np.linalg.norm(x); m = np.eye(4); m[:3, 0] = x; m[:3, 1] = np.cross(z, x); m[:3, 2] = z; m[:3, 3] = P + C(a, s); return m @ R('z', yaw) @ Sc(1.25)
Mo = [on_sph(a, s, 11.84, f, q, yaw=y) for a in ANG for s in (-1, 1) for f, q, y in ((51, a + 8, 0), (129, a - 35, 40), (90, a + 40, 90)) if a > 0]
Mi = {s: [] for s in (-1, 1)}
for (a, s), nm in FRONT.items():
    if nm == 'D': Mi[s] += [on_sph(a, s, 11.14, f, q, yaw=y) for f, q, y in ((60, -60, 20), (100, -30, 70), (75, -5, 10), (118, -88, 50))]
    else: Mi[s] += [on_sph(a, s, RI - .3, f, q, True, y) for f, q, y in ((128, 60, 0), (118, 120, 40), (138, 185, 90), (152, 90, 10), (100, 205, 0)) if -math.cos(rad(f)) * 10 > LV[nm] + .4]
S.inst(p, np.array(Mo), 'robots_out', 'robot')
for s in (-1, 1): S.inst(p, np.array(Mi[s]), f'robots_in{s}', 'robot', ex=base(s), t=(.1, .6))

for a, s, x, col, pw in ((-20, -1, 6.5, '#ffe6c0', .8), (-20, 1, 4., '#dff0ff', .8), (-80, -1, 3., '#ffe6c0', .8)): S.light(C(a, s) + (x, -3, 2.0), col, 2., 22)
S.light((3, -9, 7), '#fff0d8', 1.6, 20)

def V(p): return tuple(float(v) for v in p)
S.view('hero', target=(0, 0, 1.5), dist=240, az=-62, el=18)
S.view('cut', target=(0, -5, 2), dist=205, az=-66, el=20, cut=True)
S.view('ex', target=(0, 0, 8), dist=430, az=-74, el=16, explode=1)
S.view('in1', target=V(C(-20, -1)), dist=62, az=-62, el=26, cut=True)
S.view('in2', target=(-2, -8, 7), dist=48, az=-84, el=30, cut=True)
S.view('in3', target=V(C(-80, -1)), dist=54, az=-55, el=24, cut=True)
S.view('back', target=(0, 0, 0), dist=225, az=120, el=15)
