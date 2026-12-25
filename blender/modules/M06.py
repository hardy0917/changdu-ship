"""M06 方舟庫：冬眠蜂巢、醫院離心環、種子塔、胚胎庫、實驗室、文化檔案館。貼圖先跑 python blender/modules/M06_tex.py"""
import math, numpy as np
import shiplib as S
from shiplib import *
rng = np.random.default_rng(66)
def mt(k, **d): S.MATS['M06_' + k] = {**dict(rough=1, metal=0, tex=None, tile=1), **d}
mt('glow', color='#0a1a26', emissive='#58b8ff', estr=1.9); mt('wake', color='#2a1608', emissive='#ffb765', estr=2.4); mt('off', color='#10151a', emissive='#28465c', estr=.25)
mt('pod', color='#e6edf0', rough=.5); mt('rim', color='#c9ced1', rough=.7, metal=.35, tex='brushed', tile=2); mt('earth', color='#ffffff', tex='M06_earth', rough=1, emissive='#0b1c30', estr=.5); mt('books', color='#ffffff', tex='M06_books', tile=1.1, emissive='#ffffff', estr=.9)
mt('stone', color='#d9cfba', tex='concrete', tile=3); mt('fac', color='#ffffff', tex='facade_a', tile=2.4, emissive='#ffffff', estr=.9); mt('leaf', color='#a9c763', tex='forest', tile=1.5, boost=5); mt('lawn', color='#a7bd6c', tex='grass', tile=3, boost=2.4)
XE = 12.4; RK = 17.85
def rad_(a, d): return (0, d * math.sin(rad(a)), d * math.cos(rad(a)))
def add(b, n, part, ex=None, t=(0, 1), **k): return S.add(b, n, part, ex=ex, t=t, **k)

# ================================================================ 外殼：十二片護甲板
def facet(b, am, k):
    g = np.random.default_rng(k)
    with b.at(polar(am, 20.42)):
        b.box((24.7, 10.75, .42), (0, 0, 0), 'hull_dark', .12, True)
        nx = 6; xs = np.linspace(-12.1, 12.1, nx + 1)
        for i in range(nx):
            x0, x1 = xs[i] + .17, xs[i + 1] - .17; xm = (x0 + x1) / 2; w = x1 - x0
            if k % 2 == 0 and i in (1, 4):                      # 冷凍散熱板：架高、鰭片
                for y in (-3.4, 0, 3.4): b.box((w * .30, .3, .34), (xm, y, .42), 'hull_dark', base=True)
                b.box((w, 9.6, .13), (xm, 0, .74), 'radiator_cold', .04, True); b.boxes(xf([(xm - w / 2 + .1, 0, .87), (xm + w / 2 - .1, 0, .87), (xm, 0, .87)]), (.10, 9.6, .10), 'hull_dark')
            else:
                ny = (2, 3, 2)[(i + k) % 3]; ys = np.linspace(-5.1, 5.1, ny + 1)
                for j in range(ny):
                    y0, y1 = ys[j] + .07, ys[j + 1] - .07; h = g.choice([.30, .36, .44])
                    if g.random() < .12: b.greeble_plane(1, 1, 1) if False else None; b.box((w, y1 - y0, .10), (xm, (y0 + y1) / 2, .42), 'hull_dark', base=True); [b.box((g.uniform(.2, .9), g.uniform(.2, .8), g.uniform(.1, .34)), (xm + g.uniform(-w / 2 + .4, w / 2 - .4), g.uniform(y0 + .4, y1 - .4), .5), g.choice(['hull_white', 'hull_dark', 'hull_dark']), .03, True) for _ in range(16)]
                    else:
                        b.box((w, y1 - y0, h), (xm, (y0 + y1) / 2, .42), 'hull_white', .10, True); q = g.random()
                        if q < .35: b.box((w * .5, .5, .10), (xm, (y0 + y1) / 2, .42 + h), 'hull_dark', .03, True)
                        elif q < .55: b.box((w * .22, (y1 - y0) * .5, .08), (xm + w * .22, (y0 + y1) / 2, .42 + h), 'hull_dark', .02, True)
        for x in xs[1:-1]: b.box((.26, 10.6, .62), (x, 0, .36), 'hull_dark', .06, True)
        for sg in (-1, 1): b.box((.5, 10.7, .84), (sg * 12.1, 0, .2), 'hull_dark', .10, True); b.box((.16, 8.8, .10), (sg * 11.72, 0, .96), 'accent', base=True)
        if k in (3, 7, 10):                                       # 圓形裝卸氣閘
            with b.at(T(0 if k != 3 else 6.05, 0, .55), R('y', -90)):
                b.lathe([(0, 2.1), (.35, 2.1), (.55, 1.9), (.55, 1.45), (.25, 1.35), (.25, 0)], seg=40, mat='hull_white'); b.tube(1.62, 1.50, .55, .62, seg=40, mat='light_warm'); b.cyl(.55, .25, .42, 24, 'accent', .05)
                for q in range(6):
                    with b.at(R('x', q * 60)): b.box((.22, .26, .95), (.36, 0, .95), 'hull_dark', .04)
    with b.at(polar(am - 15, 21.72)):
        b.box((25.0, .92, .62), (0, 0, -.66), 'hull_dark', .14, True)
        for x in np.arange(-10.5, 10.6, 3.5): b.box((.5, .22, .08), (x, 0, -.04), 'light_warm', base=True)
def endplate(b, sg, a0, a1):
    n = int(round((a1 - a0) / 30)); x = sg * XE; lo, hi = sorted((x + sg * .02, x + sg * .5)); b.tube(20.9, 18.9, lo, hi, (a0, a1), n, 'hull_dark', .08); b.tube(18.8, 10.6, lo + .1, hi - .1, (a0, a1), n * 5, 'hull_dark')
    for i in range(n):
        q0, q1 = a0 + i * 30 + 1.3, a0 + (i + 1) * 30 - 1.3; l2, h2 = sorted((x + sg * .4, x + sg * .72)); b.tube(20.6, 16.4, l2, h2, (q0, q1), 1, 'hull_white', .06); b.tube(15.9, 11.6, l2, h2 - .05, (q0, q1), 1, 'hull_white', .06)
        m = (q0 + q1) / 2; p = polar(q0 - 1.3, 1)[:3, 3]; b.beam((x + sg * .55, *(p[1:] * 10.8)), (x + sg * .55, *(p[1:] * 20.7)), .42, .5, 'hull_dark', .06)
        with b.at(polar(m, 13.7, x + sg * .70)): b.box((.16, 1.7, 1.0), (0, 0, 0), 'hull_dark', .03); b.box((.20, 1.3, .08), (sg * .02, 0, .3), 'hull_white')
    b.tube(11.3, 10.4, *sorted((x + sg * .1, x + sg * .95)), (a0, a1), n * 5, 'hull_dark', .1)
FA = [-95 + 30 * k for k in range(12)]
for g, (ks, cut) in enumerate((((0, 1), True), ((2, 3), True), ((4, 5), False), ((6, 7), False), ((8, 9), False), ((10, 11), False))):
    b = Builder(); [facet(b, FA[k], k) for k in ks]; am = (FA[ks[0]] + FA[ks[1]]) / 2; add(b, f'armor_{g}', 'armor', ex=rad_(am, 25) if not cut else (0, -4 if g else -13, 45), t=(0, .45), cut=cut, ext=True)
for sg in (-1, 1):
    b = Builder(); endplate(b, sg, 10, 250); add(b, f'end_{sg}', 'armor', ex=(sg * 25, 0, 0), t=(0, .45), ext=True); b = Builder(); endplate(b, sg, -110, 10); add(b, f'endc_{sg}', 'armor', ex=(sg * 25, 0, 0), t=(0, .45), ext=True, cut=True)

# ================================================================ 屏蔽層、絕熱層
SEG = [(10, 70), (70, 130), (130, 190), (190, 250), (-110, -50), (-50, 10)]
for i, (a0, a1) in enumerate(SEG):
    am = (a0 + a1) / 2; c = i > 3; b = Builder(); g0, g1 = a0 + .4, a1 - .4
    b.tube(20.18, 19.86, -11.9, 11.9, (g0, g1), 20, 'hex_dark'); b.tube(19.84, 19.40, -11.8, 11.8, (g0, g1), 20, 'accent_blue')           # 含硼板、水箱
    for x in np.arange(-11.8, 11.9, 3.93): b.tube(20.24, 19.30, x - .10, x + .10, (g0, g1), 20, 'hull_grey')
    for a in np.linspace(g0 + .3, g1 - .3, 7):
        with b.at(polar(a, 19.28)): b.box((23.8, .16, .94), (0, 0, 0), 'hull_grey', base=True)
    for a in np.linspace(g0 + 5, g1 - 5, 6):
        for x in np.arange(-9.8, 10, 3.93): b.rod(polar(a, 19.4, x)[:3, 3], polar(a, 19.12, x)[:3, 3], .16, 10, 'hull_grey')
    add(b, f'shield_{i}', 'shield', ex=rad_(am, 16.5) if not c else (0, -4 if i == 5 else -11, 33), t=(.12, .55), cut=c)
    b = Builder(); b.tube(18.78, 18.40, -11.8, 11.8, (g0, g1), 24, 'foil_gold')
    for x in np.arange(-11.2, 11.3, 2.8): b.tube(18.92, 18.28, x - .09, x + .09, (g0, g1), 24, 'frame_white')
    for a in np.linspace(g0 + .4, g1 - .4, 5): b.boxes(polar(a, 18.72, np.array([0.])), (23.6, .14, .24), 'frame_white')
    add(b, f'insul_{i}', 'insulation', ex=rad_(am, 9.5) if not c else (0, -4 if i == 5 else -9, 22), t=(.22, .62), cut=c)

# ================================================================ 冬眠蜂巢：全周 8,000 格 × 5 具
P_ = .38; RC = 17.25; DA = math.degrees(P_ * .866 / RC); X0 = -11.95
def hexa(r, z, n=6): t = np.radians(np.arange(6) * 60 + 30); return np.c_[r * np.cos(t), r * np.sin(t), np.full(6, z)]
def cell(kind):
    b = Builder(); ro, ri, d = P_ * .5 / .866 * .985, P_ * .5 / .866 * .83, .22; V = np.vstack([hexa(ro, 0), hexa(ri, 0), hexa(ri * .95, -d), hexa(ro, -.10), hexa(ri * .98, -.05)]); i = np.arange(6); j = (i + 1) % 6
    b.mesh(V, np.stack([i, j, j + 6, i + 6], 1), 'M06_rim'); b.mesh(V, np.stack([i + 18, j + 18, j, i], 1), 'M06_rim'); gl = dict(a='M06_glow', w='M06_wake', o='M06_off')[kind]; b.mesh(V, np.stack([i + 6, j + 6, j + 24, i + 24], 1), 'M06_rim'); b.mesh(V, np.stack([i + 24, j + 24, j + 12, i + 12], 1), gl); b.mesh(V, [np.array([[12, 13, 14, 15], [12, 15, 16, 17]])], gl)
    if kind != 'o':
        for q in range(5):
            x = (q - 2) * .053; L = .19 if abs(q - 2) < 2 else .15; b.box((.036, L, .040), (x, 0, -.13), 'M06_rim'); b.box((.016, L * .62, .006), (x, .01, -.089), gl, base=True)
    else: b.box((.20, .05, .05), (0, 0, -.15), 'M06_rim')
    return b
CE = {k: cell(k) for k in 'awo'}; xs = np.concatenate([X0 + .21 + P_ * (np.arange(9) + z * 9) + z * .42 for z in range(3)]); HX1 = xs[-1] + .4
skip = set(); cent = [(5, 4), (18, 22), (12, 13)]; tot = 0; CELLS = {}
for sg_ in range(12):
    A = []; a0 = -110 + 30 * sg_ + 1.0; r_, c_ = np.meshgrid(np.arange(25), np.arange(27), indexing='ij'); r_ = r_.ravel(); c_ = c_.ravel(); x = xs[c_] + (r_ % 2) * P_ / 2 - P_ / 4; a = a0 + DA * (r_ + 1)
    ce, cx = a0 + DA * 13, xs[13]; dd = np.hypot((a - ce) / DA * .866, (x - cx) / P_); o = np.argsort(dd); kill = np.zeros(len(a), bool); kill[o[:8 if sg_ < 8 else 9]] = True      # 每段留一個檢修門 (共 100 格)
    k = np.array(['a'] * len(a)); k[rng.random(len(a)) < .035] = 'o'
    if sg_ == 7: w = np.hypot((a - (a0 + DA * 7)) / DA * .866, (x - xs[21]) / P_) < 5.2; k[w] = 'w'
    if sg_ == 6: w = np.hypot((a - (a0 + DA * 19)) / DA * .866, (x - xs[5]) / P_) < 3.2; k[w] = 'o'
    CELLS[sg_] = (a[~kill], x[~kill], k[~kill], ce, cx); tot += (~kill).sum()
print('count 冬眠格', tot)
def hall(sgs, name, cut, ex):
    b = Builder(); lo, hi = -110 + 30 * sgs[0], -110 + 30 * sgs[-1] + 30; b.tube(18.1, 17.5, X0 - .1, HX1, (lo + .1, hi - .1), 8 * len(sgs), 'hull_dark')
    for z in (1, 2): xm = (xs[z * 9 - 1] + xs[z * 9]) / 2; b.tube(17.36, 17.1, xm - .10, xm + .10, (lo + .1, hi - .1), 12 * len(sgs), 'hull_white'); [b.boxes(polar(np.arange(lo + 1.2, hi, 1.5), 17.1, xm, True), (.10, .10, .03), 'light_white')]
    for s in range(sgs[0], sgs[-1] + 2):
        a = -110 + 30 * s
        if s in (sgs[0], sgs[-1] + 1): a += .7 if s == sgs[0] else -.7
        with b.at(polar(a, 17.6, (X0 + HX1) / 2, True)): b.box((HX1 - X0, .36, .75), (0, 0, 0), 'hull_white', .07, True); b.box((HX1 - X0 - .6, .08, .04), (0, 0, .75), 'light_white', base=True)
    for s in sgs:
        a, x, k, ce, cx = CELLS[s]
        with b.at(polar(ce, 17.5, cx, True)):
            b.cyl(.01, 0, .01, 3, 'hull_dark')
            with b.at(R('y', -90)): b.lathe([(0, .52), (.34, .52), (.40, .46), (.40, .36), (.30, .32), (.30, 0)], seg=6, mat='accent', smooth=False); b.tube(.42, .38, .40, .43, seg=24, mat='light_white')
    add(b, 'hall_' + name, 'hiber', ex=ex, t=(.3, .8), cut=cut)
    for kk in 'awo':
        M = np.concatenate([polar(CELLS[s][0][CELLS[s][2] == kk], RC, CELLS[s][1][CELLS[s][2] == kk], True) for s in sgs])
        if len(M): S.inst(CE[kk], M, f'cell_{name}_{kk}', 'hiber', ex=ex, t=(.3, .8), cut=cut)
HEX = -15.
hall((4, 5, 6, 7), 'a', False, (HEX, *np.array(rad_(70, 4))[1:])); hall((8, 9, 10, 11), 'b', False, (HEX, *np.array(rad_(190, 4))[1:])); hall((0, 1, 2, 3), 'c', True, (HEX, -3, 11))

# ---------------------------------------------------------------- 環軌與搬運臂
b = Builder(); XR = [(xs[8] + xs[9]) / 2, (xs[17] + xs[18]) / 2]
for x in XR:
    for r in (16.35,): b.tube(r + .10, r - .10, x - .13, x + .13, (10.5, 249.5), 160, 'steel')
    for a in np.arange(15, 248, 7.5): b.rod(polar(a, 17.1, x)[:3, 3], polar(a, 16.4, x)[:3, 3], .05, 6, 'frame')
def arm(b, a, px, ext_=1.):
    with b.at(polar(a, 16.35, 0, True)):
        x0, x1 = XR; b.box((x1 - x0 + 1.0, .62, .42), ((x0 + x1) / 2, 0, .10), 'accent', .07, True); [b.box((.7, .95, .5), (x, 0, -.12), 'hull_dark', .06, True) for x in XR]; b.box((x1 - x0 - .8, .22, .14), ((x0 + x1) / 2, 0, .52), 'steel', base=True)
        with b.at(T(px, 0, .52)):
            b.box((.95, .95, .55), (0, 0, 0), 'hull_white', .10, True)
            with b.at(R('y', -90)): b.cyl(.34, .5, .95, 20, 'hull_dark', .05)
            p = [np.array(v) for v in ((0, 0, .85), (.75, .55, 1.7), (.55, -.95, 1.25), (.35, -1.25, .45))]
            for i in range(3): b.beam(p[i], p[i + 1], .24 - i * .04, .24 - i * .04, 'hull_white', .04)
            for q in p: b.sphere(.20, q, 14, 'hull_dark')
            b.box((.42, .30, .12), p[3] - [0, 0, .16], 'accent', .03); b.box((.20, .62, .20), p[3] - [0, 0, .34], 'M06_pod', .07); b.box((.08, .42, .02), p[3] - [0, 0, .23], 'M06_wake')
for a, px in ((78, -6.3), (128, -9.0), (176, -4.6), (221, -6.8)): arm(b, a, px)
add(b, 'handler', 'handler', ex=(HEX - 0, -9, -3), t=(.35, .85))

# ================================================================ 低溫系統 (環繞中軸)
b = Builder(); 
for i in range(8):
    a = 25 + i * 30; p = polar(a, 6.0)[:3, 3]
    with b.at(T(*p)):
        b.cyl(.98, -11.2, -3.4, 28, 'foil_silver', .34); [b.tube(1.06, .97, x - .10, x + .10, seg=28, mat='frame_dark') for x in (-10.4, -8.4, -6.2, -4.2)]; b.cyl(.36, -3.4, -2.9, 14, 'copper', .06); b.cyl(.42, -11.7, -11.2, 14, 'hull_dark', .06)
    b.pipe([p + [-2.9, 0, 0], p + [-2.3, 0, 0], polar(a, 7.4, -2.3)[:3, 3]], .14, 8, 'copper', bend=.3)
for x, r, m in ((-2.3, 7.4, 'copper'), (-11.9, 7.4, 'foil_silver')): b.torus(r, .24, x, (11, 249), 90, 10, m)
for i, x in enumerate(XR):
    b.torus(7.45, .20, x, (11, 249), 90, 10, 'foil_silver')
    for a in np.arange(24, 205, 15.):
        q = polar(a, 1)[:3, 3]; p0, p1 = q * 7.5, q * 17.2; p0[0] = p1[0] = x; (i + int(a / 15)) % 2 == 0 and (b.rod(p0, p1, .12, 8, 'foil_silver'), b.rod(p0 + (p1 - p0) * .46, p0 + (p1 - p0) * .54, .22, 10, 'frame_dark'), b.rod(p0 + (p1 - p0) * .93, p1, .22, 10, 'copper'))
b.tube(4.7, 4.35, -12, -2.4, (10, 250), 60, 'hull_grey', .05); b.greeble(4.7, -11.6, -2.8, (14, 246), 90, (.3, 1.2), (.1, .35), ('tech', 'frame', 'tech_dark'), 5)
for x in (-9.4, -7.3, -5.2): b.tube(5.2, 4.7, x - .16, x + .16, (10, 250), 60, 'frame_white', .04)
add(b, 'cryo', 'cryo', ex=(HEX - 6, 0, 0), t=(.4, .9))

# ================================================================ 復甦中心：夾在冷庫與醫院之間的環形樓
D0, D1 = HX1 + .15, 1.35; b = Builder(); K0, K1 = 10.0, 250.0
b.tube(17.8, 5.4, D0, D0 + .12, (K0, K1), 72, 'hull_white'); RR = [5.6, 7.0, 8.5, 10.0, 11.5, 13.0, 14.5, 16.0, 17.6]
for r in RR: b.tube(r + .05, r - .05, D0 + .1, D1, (K0, K1), 72, 'floor')
for i in range(len(RR) - 1):
    r0, r1 = RR[i] + .05, RR[i + 1] - .05; b.tube(r0 + (r1 - r0) * .72, r0 + (r1 - r0) * .30, D1 - .10, D1 - .06, (K0 + .3, K1 - .3), 72, 'shipwin'); b.tube(r1, r0 + (r1 - r0) * .72, D1 - .12, D1, (K0 + .3, K1 - .3), 72, 'hull_white', .02); b.tube(r0 + (r1 - r0) * .30, r0, D1 - .12, D1, (K0 + .3, K1 - .3), 72, 'hull_white', .02)
    for a in np.arange(K0, K1 + 1, 12.):
        a_ = min(max(a, K0 + .2), K1 - .2)
        if K0 + 2 < a < K1 - 2: 
            with b.at(polar(a_, r0, (D0 + D1) / 2)): b.box((D1 - D0 - .1, .07, r1 - r0), (0, 0, 0), 'hull_white', base=True); b.box((.14, .22, r1 - r0), ((D1 - D0) / 2 + .03, 0, 0), 'hull_grey', .02, True)
    for a_, sg in ((K0, 1), (K1, -1)):                      # 剖面上看得到的房間
        n = 4; cw = (D1 - D0 - .3) / n
        for j in range(n):
            x = D0 + .2 + cw * (j + .5)
            with b.at(polar(a_ + sg * .9, r0, x)):
                b.box((cw - .06, .06, r1 - r0), (0, sg * 1.2, 0), ('paint_white', 'fabric_warm', 'paint_green', 'fabric_blue')[(i + j) % 4], base=True); b.box((cw - .2, .3, .03), (0, sg * .3, r1 - r0 - .06), 'light_warm', base=True)
                [b.box((.10, .34, .09), (u, sg * .2, .0), 'M06_pod', .02, True) for u in ((-.14, .14) if j % 2 else (0,))]; b.box((.08, .08, .3), (cw / 2 - .12, sg * .5, 0), 'M06_leaf' if (i + j) % 3 == 0 else 'tech', base=True)
for a in np.arange(25, 250, 15.):                           # 冷庫側的接收口
    with b.at(T(D0 + .02, 0, 0), T(*polar(a, 15.2)[:3, 3]), R('z', 180)): b.lathe([(0, .62), (.18, .62), (.26, .54), (.26, .42), (.05, .38), (.05, 0)], seg=28, mat='hull_grey'); b.tube(.52, .46, .26, .29, seg=28, mat='light_warm'); b.cyl(.36, .05, .08, 20, 'M06_wake')
for a in np.arange(17.5, 250, 15.):
    with b.at(T(D0 - .06, 0, 0), T(*polar(a, 11.6)[:3, 3])): b.box((.16, 1.3, 3.2), (0, 0, 0), 'hull_grey', .04) if False else None
for r in (8.0, 10.5, 13.2): b.tube(r + .06, r - .06, D0 - .04, D0 + .02, (K0 + .5, K1 - .5), 72, 'light_white')
for a in np.arange(K0 + 6, K1, 12.):                         # +X 側的空中花園陽台
    for r in (10.0, 13.0, 16.0):
        if (int(a) + int(r)) % 2 == 0:
            with b.at(polar(a, r, D1 + .28)): b.box((.56, 1.5, .10), (0, 0, -.05), 'hull_white', .03, True); b.box((.42, 1.3, .05), (0, 0, .05), 'M06_lawn', base=True); [b.sphere(rng.uniform(.10, .17), (rng.uniform(-.1, .1), y, .2), 8, 'M06_leaf') for y in (-.45, 0, .42)]
add(b, 'revival', 'revival', ex=(-1.0, 0, 0), t=(.3, .8))

# ================================================================ 右半：貼在筒壁上的各庫房 (甲板 x 1.6..8.4)
VX0, VX1 = 1.6, 8.5; XM = (VX0 + VX1) / 2
def deck(b, a0, a1, mat='floor', x0=VX0, x1=VX1):
    b.tube(18.1, RK, x0, x1, (a0, a1), max(4, int((a1 - a0) / 2.5)), mat); b.tube(18.2, 18.08, x0, x1, (a0, a1), max(4, int((a1 - a0) / 2.5)), 'hull_dark')
    for a in (a0, a1): b.boxes(polar(np.array([a + (.35 if a == a0 else -.35)]), 18.1, (x0 + x1) / 2, True), (x1 - x0, .2, .7), 'hull_white')
    for x in (x0, x1): b.tube(RK, RK - .45, x - .09, x + .09, (a0, a1), max(4, int((a1 - a0) / 2.5)), 'hull_white')
def at(u, x, ac): return polar(ac + math.degrees(u / RK), RK, x, True)
def out(am, d, x=0): return (x, *np.array(rad_(am, d))[1:])
TOPEX = 9.

# ---------------- 基因與種子庫
SA = (62, 119); b = Builder(); deck(b, *SA, 'hull_grey')
def tower(op=False, h=3.6):
    b = Builder(); 
    with b.at(R('y', -90)):
        b.cyl(.66, 0, .22, 24, 'hull_dark', .05); b.cyl(.50, .2, h, 24, 'tech_dark'); b.lathe([(h - .02, .60), (h + .12, .60), (h + .22, .50), (h + .22, .30), (h + .34, .26), (h + .34, 0)], seg=24, mat='hull_white'); b.tube(.50, .44, h + .22, h + .26, seg=24, mat='light_blue'); [b.tube(.61, .50, z - .03, z + .03, seg=24, mat='frame_white') for z in np.arange(.55, h, .62)]
    N = 18; Z = np.arange(.27, h - .5, .31); m = []; lt = []
    for k in range(N):
        for zi, z in enumerate(Z):
            o = .34 if op and (k * 7 + zi * 5) % 11 == 0 else 0
            with b.at(R('z', k * 360 / N), T(.53 + o, 0, z)): m.append(b.M.copy()); lt.append(b.M @ T(.075, 0, .08))
            if o:
                with b.at(R('z', k * 360 / N), T(.53, 0, z)): b.box((o, .12, .12), (o / 2, 0, .06), 'M06_glow', base=True)
    b.boxes(m, (.15, .155, .26), 'M06_pod'); b.boxes(lt[::2], (.012, .06, .02), 'light_blue'); return b
TW = {'a': [], 'o': []}; cols = np.arange(VX0 + .95, VX1 - .7, 1.62)
for i, u in enumerate(np.arange(-7.9, 8.0, 1.42)):
    for j, x in enumerate(cols):
        x_ = x + (i % 2) * .81 - .25
        if x_ > VX1 - .75: continue
        TW['o' if (i * 5 + j * 3) % 7 == 0 else 'a'].append(at(u, x_, 90.5))
SX = out(90.5, TOPEX, 6); [S.inst(tower(k == 'o'), np.array(TW[k]), 'seedtower_' + k, 'seedvault', ex=SX, t=(.3, .85)) for k in TW]; nT = sum(len(v) for v in TW.values())
for u in np.arange(-7.2, 8, 2.84): b.boxes([at(u, XM, 90.5)], (VX1 - VX0 - .5, .16, .05), 'light_white')
for sg in (-1, 1): b.tube(12.65, 12.40, XM + sg * 3.35 - .1, XM + sg * 3.35 + .1, (SA[0] + .6, SA[1] - .6), 30, 'steel'); [b.beam(polar(a, 17.8, XM + sg * 3.35)[:3, 3], polar(a, 12.5, XM + sg * 3.35)[:3, 3], .22, .22, 'frame_white', .03) for a in np.linspace(SA[0] + 1, SA[1] - 1, 5)]
with b.at(polar(101, 12.4, XM, True)): b.box((7.0, .8, .45), (0, 0, 0), 'accent', .07, True); b.box((1.0, 1.1, .5), (-1.0, 0, -.45), 'hull_white', .06, True); b.rod((-1.0, 0, -.4), (-1.0, 0, -1.5), .07, 8, 'steel'); b.box((.5, .4, .3), (-1.0, 0, -1.6), 'hull_dark', .05)
add(b, 'seed_deck', 'seedvault', ex=SX, t=(.3, .85))
print('count 種子塔', nT)

# ---------------- 胚胎與組織庫
EA = (121, 146); b = Builder(); deck(b, *EA, 'hull_grey'); ac = 133.5
for i, u in enumerate((-2.5, 0, 2.5)):
    for j, x in enumerate((2.9, 5.05, 7.2)):
        with b.at(at(u, x, ac)):
            z = 1.35; b.sphere(.86, (0, 0, z), 32, 'foil_gold' if (i + j) % 2 else 'hull_white'); b.sphere(.30, (0, 0, z + .80), 16, 'hull_dark'); b.pipe([(0, 0, z + .9), (0, 0, z + 1.35), (.9, 0, z + 1.35), (1.05, 0, z + .4)], .07, 8, 'copper', bend=.25)
            with b.at(T(0, 0, z), R('y', -90)): b.torus(.90, .07, 0, seg=36, tube=8, mat='frame_white')
            for q in range(6): t = q * TAU / 6; b.rod((.62 * math.cos(t) * 1.45, .62 * math.sin(t) * 1.45, z), (.62 * math.cos(t) * 1.5, .62 * math.sin(t) * 1.5, 0), .06, 6, 'frame_white')
            with b.at(R('y', -90)): b.tube(1.02, .92, 0, .06, seg=30, mat='light_blue'); b.cyl(.38, 0, .5, 14, 'tech')
with b.at(at(3.35, XM, ac)): b.box((6.2, .62, 1.3), (0, 0, 0), 'hull_white', .06, True); b.box((5.8, .03, .8), (0, -.32, .3), 'data', base=True); b.box((5.8, .5, .06), (0, 0, 1.3), 'glass_dark', base=True)
with b.at(at(-3.5, XM, ac)): [b.box((.7, .5, rng.uniform(.6, 1.2)), (x, 0, 0), ('hull_white', 'tech')[i % 2], .05, True) for i, x in enumerate(np.arange(-2.8, 3, .95))]
add(b, 'embryo', 'embryo', ex=out(ac, TOPEX, 6), t=(.3, .85))

# ---------------- 生物實驗室
LA = (148, 177); b = Builder(); deck(b, *LA, 'M06_stone'); ac = 162.5
def block(b, w, d, h, wall='M06_fac', green=True):
    b.box((w, d, h), (0, 0, 0), wall, .03, True); b.box((w + .06, d + .06, .06), (0, 0, h), 'hull_white', .02, True); green and b.box((w - .14, d - .14, .03), (0, 0, h + .06), 'M06_lawn', base=True); [b.box((rng.uniform(.12, .3), rng.uniform(.12, .3), rng.uniform(.08, .2)), (rng.uniform(-w / 2 + .2, w / 2 - .2), rng.uniform(-d / 2 + .2, d / 2 - .2), h + .06), 'tech', .02, True) for _ in range(3)]
for x, u, w, d, h in ((2.7, -3.2, 1.5, 1.7, 1.5), (2.6, -1.1, 1.3, 1.5, 2.3), (4.4, -3.3, 1.3, 1.4, .9), (2.65, 1.0, 1.4, 1.5, 1.2), (2.7, 3.1, 1.5, 1.6, 1.9), (7.5, -3.2, 1.3, 1.6, 1.1), (4.5, 3.3, 1.4, 1.2, .8)):
    with b.at(at(u, x, ac)): block(b, w, d, h)
for x, u in ((5.0, -.9), (7.0, 1.4)):                         # 溫室穹頂
    with b.at(at(u, x, ac)):
        R_ = 1.15; b.box((.1, .1, .05), (0, 0, 0), 'hull_white', base=True)
        with b.at(R('y', -90)): b.cyl(R_ + .1, 0, .12, 40, 'hull_white', .03); b.cyl(R_ - .02, .12, .16, 40, 'M06_lawn'); f = np.linspace(0, 90, 9); b.lathe(np.c_[.14 + R_ * np.sin(np.radians(f)), R_ * np.cos(np.radians(f))], seg=40, mat='glass'); [b.torus(R_ * math.cos(rad(q)) + .01, .016, .14 + R_ * math.sin(rad(q)), seg=40, tube=5, mat='frame_white') for q in (0, 28, 55)]
        for q in range(10): t = q * TAU / 10; b.pipe([(R_ * math.cos(v) * math.cos(t), R_ * math.cos(v) * math.sin(t), .14 + R_ * math.sin(v)) for v in np.linspace(0, 1.5, 7)], .016, 5, 'frame_white')
        for _ in range(26): t, q = rng.random() * TAU, rng.random() ** .5 * .9; h = rng.uniform(.15, .55) * (1.2 - q); b.rod((q * math.cos(t), q * math.sin(t), .15), (q * math.cos(t), q * math.sin(t), .15 + h), .014, 4, 'wood_dark', caps=False); b.sphere(rng.uniform(.08, .16), (q * math.cos(t), q * math.sin(t), .18 + h), 8, 'M06_leaf')
with b.at(at(-1.2, 7.5, ac)):
    for i in range(5): b.box((1.5, .16, .10), (0, -.7 + i * .35, 0), 'M06_lawn', base=True); b.box((1.5, .05, .04), (0, -.7 + i * .35, .34), 'light_grow', base=True)
    b.box((1.7, 1.9, .5), (0, 0, 0), 'glass', base=True)
with b.at(at(1.1, 4.7, ac)): [(b.cyl(.01, 0, .01, 3, 'steel'), [b.rod((x, y, 0), (x, y, .8), .17, 14, 'steel') for x in (-.45, 0, .45) for y in (-.3, .15)], b.box((1.4, .9, .05), (0, 0, .5), 'frame', base=True))]
for u in (-2.15, .1, 2.2): b.boxes([at(u, XM, ac)], (6.6, .16, .015), 'light_warm')
add(b, 'lab', 'lab', ex=out(ac, TOPEX, 6), t=(.3, .85))

# ---------------- 文化檔案館
CA = (179, 248); ac = 213.5; b = Builder(); deck(b, *CA, 'M06_stone')
def vault(b, L, w, h):                                        # 沿局部 y 的長廊：玻璃拱頂、列柱、書牆
    b.box((w, L, .10), (0, 0, 0), 'M06_stone', .03, True)
    for g in (-1, 1):
        b.box((.05, L - .1, h - .15), (g * (w / 2 - .34), 0, .1), 'M06_books', base=True); b.box((.30, L, .10), (g * (w / 2 - .17), 0, h), 'M06_stone', .02, True); n = int(L / .30)
        for i in range(n + 1): y = -L / 2 + .08 + (L - .16) * i / n; b.rod((g * (w / 2 - .09), y, .1), (g * (w / 2 - .09), y, h), .045, 8, 'M06_stone')
    t = np.linspace(0, math.pi, 9); r = w / 2 - .30; V = np.array([[r * math.cos(q), y, h + .10 + r * .8 * math.sin(q)] for y in (-L / 2, L / 2) for q in t]); k = np.arange(8); b.mesh(V, np.stack([k, k + 1, k + 10, k + 9], 1), 'glass', True)
    for y in np.linspace(-L / 2, L / 2, int(L / .5) + 1): b.pipe([(r * math.cos(q), y, h + .10 + r * .8 * math.sin(q)) for q in t], .022, 5, 'brass')
    b.box((.62, L - .3, .03), (0, 0, .1), 'wood_dark', base=True); [b.box((.03, L - .3, .035), (g * .36, 0, .1), 'light_warm', base=True) for g in (-1, 1)]
    for i, y in enumerate(np.arange(-L / 2 + .4, L / 2 - .2, .46)): b.box((.16, .16, .16), ((-.24, .24)[i % 2], y, .1), 'M06_stone', .02, True); [lambda: b.sphere(.08, (((-.24, .24)[i % 2]), y, .36), 10, 'brass'), lambda: b.rod((((-.24, .24)[i % 2]), y, .26), (((-.24, .24)[i % 2]), y, .55), .06, 8, 'paint_white', r2=.03), lambda: b.box((.11, .11, .22), (((-.24, .24)[i % 2]), y, .26), 'paint_blue', .02, True)][i % 3]()
RT = (0, 5.0)
with b.at(at(RT[0], RT[1], ac)):                              # 圓廳與地球儀
    with b.at(R('y', -90)):
        b.cyl(2.35, 0, .16, 64, 'M06_stone', .05); b.cyl(2.12, .16, .30, 64, 'M06_stone', .04); b.tube(1.42, 1.34, .30, .34, seg=60, mat='light_warm'); b.tube(2.02, 1.72, 1.62, 1.84, seg=60, mat='M06_stone', bevel=.04); b.tube(1.66, 1.60, .30, 1.62, (0, 360), 48, 'M06_books')
        RD = 1.80; f = np.linspace(0, 90, 11); b.lathe(np.c_[1.84 + RD * .92 * np.sin(np.radians(f)), RD * np.cos(np.radians(f)) + .001], seg=48, mat='glass'); b.tube(.34, .26, 1.84 + RD * .92 - .02, 1.84 + RD * .92 + .10, seg=24, mat='brass')
    for q in range(24): t = q * TAU / 24; b.rod((1.88 * math.cos(t), 1.88 * math.sin(t), .30), (1.88 * math.cos(t), 1.88 * math.sin(t), 1.62), .075, 10, 'M06_stone')
    for q in range(16): t = q * TAU / 16; b.pipe([(RD * math.cos(v) * math.cos(t), RD * math.cos(v) * math.sin(t), 1.84 + RD * .92 * math.sin(v)) for v in np.linspace(0, 1.42, 9)], .022, 5, 'brass')
    b.rod((0, 0, .3), (0, 0, .62), .22, 20, 'M06_stone', r2=.12); b.pipe([(1.28 * math.cos(v) * .42, 1.28 * math.cos(v) * .9, 1.66 + 1.28 * math.sin(v)) for v in np.linspace(-1.35, 1.75, 16)], .035, 6, 'brass')
for u, L, x, w in ((-4.75, 5.0, 3.0, 1.5), (-4.75, 5.0, 5.05, 1.5), (-4.75, 5.0, 7.1, 1.5), (4.75, 5.0, 3.0, 1.5), (4.75, 5.0, 7.1, 1.5)):
    with b.at(at(u, x, ac)): vault(b, L, w, .78)
def sauro(b, s=1.):                                           # 恐龍骨架
    P = [(-1.25, .30), (-.8, .42), (-.4, .55), (0, .62), (.35, .72), (.6, 1.0), (.72, 1.35), (.9, 1.5)]; b.pipe([(0, p[0] * s, p[1] * s) for p in P], .035 * s, 6, 'paint_white'); b.box((.10 * s, .26 * s, .10 * s), (0, 1.02 * s, 1.5 * s), 'paint_white', .02)
    for i in range(9):
        y = (-.35 + i * .085) * s; z = (.58 + max(0, i - 4) * .02) * s
        for g in (-1, 1): b.pipe([(0, y, z), (g * .17 * s, y, z - .06 * s), (g * .13 * s, y, z - .26 * s)], .012 * s, 4, 'paint_white')
    for y, z in ((-.35, .55), (.28, .66)):
        for g in (-1, 1): b.pipe([(g * .05 * s, y * s, z * s), (g * .16 * s, (y + .06) * s, z * .5 * s), (g * .15 * s, y * s, 0)], .025 * s, 5, 'paint_white')
with b.at(at(4.8, 5.05, ac)):                                 # 雕塑庭園
    b.box((1.7, 5.0, .06), (0, 0, 0), 'M06_lawn', base=True); b.box((.34, 5.0, .08), (0, 0, 0), 'M06_stone', base=True)
    with b.at(T(.0, .1, .08)): b.box((.9, 2.6, .08), (0, 0, 0), 'M06_stone', .03, True)
    with b.at(T(0, .1, .16)): sauro(b, .95)
    with b.at(T(0, -1.95, .08)): b.box((.5, .5, .2), (0, 0, 0), 'M06_stone', .03, True); b.rod((0, 0, .2), (0, 0, 1.35), .13, 4, 'M06_stone', r2=.07); b.rod((0, 0, 1.35), (0, 0, 1.5), .07, 4, 'brass', r2=.005)
    with b.at(T(0, 2.0, .08)):                                # 塔
        for i in range(5): q = .34 - i * .045; b.box((q, q, .16), (0, 0, i * .22), 'paint_red', base=True); b.box((q + .16, q + .16, .035), (0, 0, i * .22 + .16), 'wood_dark', .015, True)
        b.rod((0, 0, 1.1), (0, 0, 1.4), .02, 5, 'brass')
    for y in np.arange(-2.3, 2.4, .42):
        for g in (-1, 1): b.rod((g * .68, y, .06), (g * .68, y, .30), .016, 4, 'wood_dark', caps=False); b.sphere(.14, (g * .68, y, .40), 8, 'M06_leaf')
for u in (-7.7, 7.7):
    with b.at(at(u, XM, ac)): b.box((6.2, .8, .06), (0, 0, 0), 'M06_lawn', base=True); [(b.rod((x, 0, .05), (x, 0, .3), .018, 4, 'wood_dark', caps=False), b.sphere(.19, (x, 0, .42), 8, 'M06_leaf')) for x in np.arange(-2.9, 3, .52)]
AX_ = out(ac, TOPEX, 6); add(b, 'archive', 'archive', ex=AX_, t=(.3, .85))
b = Builder(); n, m = 48, 24; lo = np.linspace(0, TAU, n + 1); la = np.linspace(-math.pi / 2, math.pi / 2, m + 1); LO, LA_ = np.meshgrid(lo, la); r = 1.12; tl = rad(23.4); V = np.stack([r * np.cos(LA_) * np.cos(LO), r * np.cos(LA_) * np.sin(LO), r * np.sin(LA_)], -1).reshape(-1, 3); UV = np.stack([LO / TAU, LA_ / math.pi + .5], -1).reshape(-1, 2); i, j = [v.ravel() for v in np.meshgrid(np.arange(m), np.arange(n), indexing='ij')]; Fq = np.stack([i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j], 1); Fq = Fq[(i > 0) & (i < m - 1)]
with b.at(at(RT[0], RT[1], ac), T(0, 0, 1.70), R('x', 23.4), R('z', 60)): b.mesh(V, Fq, 'M06_earth', True)
o = add(b, 'globe', 'archive', ex=AX_, t=(.3, .85)); o.data.uv_layers['UVMap'].data.foreach_set('uv', UV[Fq].astype(np.float32).ravel())

# ---------------- 備援電源
PA = (12, 60); b = Builder(); deck(b, *PA, 'hull_grey'); ac = 36
for i, u in enumerate(np.arange(-6.3, 6.4, 1.8)):
    for j, x in enumerate((2.6, 4.2)):
        with b.at(at(u, x, ac)): b.box((1.2, 1.3, 1.5), (0, 0, 0), 'hull_white', .08, True); [b.box((1.24, .10, 1.1), (0, y, .2), 'tech_dark', base=True) for y in (-.4, 0, .4)]; b.box((.6, .9, .14), (0, 0, 1.5), 'copper', .03, True); b.box((.05, .5, .08), (-.62, 0, 1.2), 'light_green', base=True)
    with b.at(at(u, 6.9, ac)):
        if i % 2 == 0: b.sphere(.80, (0, 0, 1.15), 28, ('hull_white', 'accent_blue')[i // 2 % 2]); [b.rod((.7 * c, .7 * s, 0), (.6 * c, .6 * s, .8), .06, 6, 'frame') for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))]; b.pipe([(-.7, 0, 1.15), (-1.3, 0, 1.15), (-1.3, 0, .3), (-1.9, 0, .3)], .08, 8, 'steel', bend=.2)
        else:
            with b.at(R('y', -90)): b.cyl(.74, 0, .8, 28, 'hull_dark', .08); b.cyl(.60, .8, .95, 28, 'copper', .04); b.cyl(.18, .95, 1.2, 12, 'steel', .03)
b.tube(16.2, 16.0, 5.2, 5.5, (PA[0] + 1, PA[1] - 1), 24, 'copper')
add(b, 'power', 'power', ex=out(ac, TOPEX + 3, 8), t=(.3, .85))

# ================================================================ 中央醫院：自轉離心環
H0, H1, RF, RI = 9.1, 12.0, 13.4, 11.2; HE = (15, 0, 0); XH = (H0 + H1) / 2; BB = {}
def ring(b, a0, a1, i):
    n = int((a1 - a0) / 3); b.tube(RF + .30, RF, H0 - .1, H1 + .1, (a0, a1), n, 'hull_white', .06); b.tube(RF + .42, RF + .28, XH - .30, XH + .30, (a0, a1), n, 'accent'); b.tube(RF, RF - .10, H0 + .1, H1 - .1, (a0, a1), n, 'M06_lawn')
    for x, m in ((H0, 1), (H1, -1)): b.tube(RF, RI + .3, x - .08, x + .08, (a0, a1), n, 'shipwin'); b.tube(RI + .36, RI + .12, x - .15, x + .15, (a0, a1), n, 'hull_white', .04); b.tube(RF + .05, RF - .22, x - .13, x + .13, (a0, a1), n, 'hull_white', .03)
    b.tube(RF - .10, RF - .13, XH - .12, XH + .12, (a0, a1), n, 'M06_stone')
    for x in np.arange(H0 + .55, H1, .62): b.tube(RI + .26, RI + .20, x - .025, x + .025, (a0, a1), n, 'frame_white')
    for a in np.arange(math.ceil(a0 / 5) * 5, a1, 5.): b.boxes(polar(a, RI + .20, np.array([XH])), (H1 - H0, .06, .08), 'frame_white')
    b.tube(RI + .24, RI + .22, H0 + .1, H1 - .1, (a0, a1), n, 'glass')
    g = np.random.default_rng(40 + i); da = 5.0
    for a in np.arange(a0 + 2.6, a1 - 1.5, da):
        for sg in (-1, 1):
            with b.at(polar(a, RF - .1, XH + sg * .84, True)):
                if g.random() < .8: h = g.choice([.5, .7, .9, 1.2]); b.box((.95, .82, h), (0, 0, 0), 'M06_fac', .02, True); b.box((.99, .86, .05), (0, 0, h), 'hull_white', .015, True); g.random() < .4 and (b.box((.40, .12, .02), (0, 0, h + .05), 'light_green', base=True), b.box((.12, .40, .021), (0, 0, h + .05), 'light_green', base=True))
                else: [(b.rod((x, y, 0), (x, y, .2), .014, 4, 'wood_dark', caps=False), b.sphere(.14, (x, y, .28), 8, 'M06_leaf')) for x, y in ((-.25, -.2), (.2, .2), (.25, -.25), (-.15, .25))]
def hub(b, a0, a1):
    n = int((a1 - a0) / 4); b.tube(6.3, 5.5, H0 + .3, H1 - .3, (a0, a1), n, 'hull_white', .08); b.tube(6.42, 6.28, XH - .2, XH + .2, (a0, a1), n, 'light_warm')
for i, (a0, a1, c) in enumerate(((10, 130, 0), (130, 250, 0), (-110, 10, 1))):
    b = Builder(); ring(b, a0 + .05, a1 - .05, i); hub(b, a0, a1)
    for a in ((40, 100) if i == 0 else (160, 220) if i == 1 else (-80, -20)):
        with b.at(polar(a, 6.2, XH)): b.box((.9, .8, RI - 6.0), (0, 0, 0), 'hull_white', .10, True); b.box((.92, .30, RI - 6.6), (0, 0, .3), 'shipwin', base=True); b.box((1.3, 1.2, .5), (0, 0, 0), 'hull_grey', .1, True); b.box((1.2, 1.1, .4), (0, 0, RI - 6.4), 'hull_grey', .1, True)
    add(b, f'ring_{i}', 'hospital', ex=HE, t=(.25, .8), spin=1, cut=bool(c))
b = Builder(); b.tube(5.4, 4.6, H0 - .4, H1 + .3, (10, 250), 60, 'hull_grey', .06); [b.tube(5.46, 5.3, x - .1, x + .1, (10, 250), 60, 'copper') for x in (H0 + .5, XH, H1 - .5)]
for a in np.arange(20, 250, 30): b.beam(polar(a, 4.7, H0 - .2)[:3, 3], polar(a, 4.2, D1 + .3)[:3, 3], .3, .3, 'frame', .03)
b.tube(4.5, 4.1, D1, H0 - .3, (10, 250), 60, 'hull_grey', .05); b.greeble(4.5, D1 + .4, H0 - .6, (14, 246), 60, (.3, 1.1), (.08, .3), ('tech', 'frame'), 8)
add(b, 'hosp_bearing', 'hospital', ex=(10, 0, 0), t=(.25, .8))

S.spine(-13, 13); S.collar(-13, ex=(-38, 0, 0), t=(0, .5)); S.collar(13, ex=(38, 0, 0), t=(0, .5))
S.light((-6, -7, 5), '#cfe6ff', 1.8, 34); S.light((5.2, -7, 2), '#ffeeda', 1.9, 34); S.light((XH, -9, 0), '#fff4e4', .8, 16)
for k, p in dict(collar=(13, -8, 6), armor=(4, -16, 14), shield=(-10, 19, 4), insulation=(0, 18.5, 0), hiber=(-7, 15.5, -7), handler=(-6.5, 12, 8), cryo=(-8, 5, -4), revival=(.4, 0, 14), seedvault=(5, 14, 0), embryo=(5, 11, -12), lab=(5, 4, -16), archive=(5, -9.5, -13), hospital=(10.5, 3, 12.6), power=(5, 9, 13), spine=(3, 0, 3.4)).items(): S.anchor(k, p)
def viewp(name, cam, tgt, fov=55, **k): d = np.subtract(cam, tgt).astype(float); L = np.linalg.norm(d); S.view(name, target=tuple(map(float, tgt)), dist=float(L), az=math.degrees(math.atan2(d[1], d[0])), el=math.degrees(math.asin(d[2] / L)), fov=fov, **k)
S.view('hero', target=(0, 0, 0), dist=150, az=-52, el=16)
S.view('cut', target=(0, 0, 0), dist=134, az=-76, el=35, cut=True)
S.view('ex', target=(-3, 0, 12), dist=318, az=-64, el=17, explode=1)
viewp('in1', (-2.6, -13, -7.6), (-7.6, 9, -12.5), 62, cut=True)
viewp('in2', (8.6, -11, -6.0), (4.6, -9.0, -15.5), 55, cut=True)
viewp('in3', (2.4, 4.8, 9.5), (5.8, 16.5, -2.5), 62, cut=True)
viewp('in4', (8.2, -7.4, -4.2), (10.9, 3.2, -12.4), 66, cut=True)
viewp('in5', (8.2, -7, -7.5), (4.5, 5, -17), 58, cut=True)
