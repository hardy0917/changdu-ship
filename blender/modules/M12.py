"""M12 主引擎：中央主磁噴嘴 ×1 + 外圈輔助噴嘴 ×6，全部是開放式超導線圈環籠。噴口朝 -X。1 單位 = 100 m。"""
import math
import numpy as np
import shiplib as S
from shiplib import *

S.MATS['M12_pA'] = dict(color='#ffffff', rough=1, metal=0, tex='M12_plume', tile=[27, TAU], off=[22 / 27, 0], opacity=.16, emissive='#8f8bff', estr=1.6)
S.MATS['M12_pB'] = dict(color='#ffffff', rough=1, metal=0, tex='M12_plume', tile=[27, TAU], off=[22 / 27, .3], opacity=.24, emissive='#d0a8ff', estr=2.6)
S.MATS['M12_pC'] = dict(color='#ffffff', rough=1, metal=0, tex='M12_plume', tile=[27, TAU], off=[22 / 27, .6], opacity=.42, emissive='#ffe6ff', estr=5.0)
AUX = (30, 90, 150, 210, -90, -30); CUTA = (-90, -30); AR = 23.4
P_KEEP, P_CUT = KEEP, CUT

def loft(b, secs, mat, caps=True, smooth=False):
    n = len(secs[0]); V = np.concatenate(secs); i = np.arange(n); j = (i + 1) % n
    for k in range(len(secs) - 1): b.mesh(V, np.stack([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i], 1), mat, smooth)
    if caps: b.mesh(secs[0], i[None, ::-1], mat); b.mesh(secs[-1], i[None], mat)

def bar(b, p, q, w, h, mat, up=(0, 1, 0)):
    p = np.asarray(p, float); q = np.asarray(q, float); d = q - p; d /= np.linalg.norm(d); s = np.cross(d, up); s = s / np.linalg.norm(s) * w / 2; u = np.cross(s, d); u = u / np.linalg.norm(u) * h / 2
    V = [p - s - u, p + s - u, p + s + u, p - s + u, q - s - u, q + s - u, q + s + u, q - s + u]
    b.mesh(np.array(V), np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), mat)

def rprof(R0, R1, x0, x1, p=.72): return lambda x: R0 + (R1 - R0) * np.clip((x0 - np.asarray(x, float)) / (x0 - x1), 0, 1) ** p

# ---------------------------------------------------------------- 磁噴嘴零件
def coil(b, d, x, R, h, w, a, seg, face=False):
    """一道超導線圈：白色低溫罩殼 (b) + 金箔內襯與夾具 (d)。face=True 時在切面畫出繞組"""
    b.lathe([(x - w / 2, R + .28 * h), (x - w / 2, R + .8 * h), (x - .3 * w, R + h), (x + .3 * w, R + h), (x + w / 2, R + .8 * h), (x + w / 2, R + .28 * h)], a, seg, 'paint_white', smooth=False)
    b.lathe([(x + w / 2, R + .28 * h), (x + .32 * w, R), (x - .32 * w, R), (x - w / 2, R + .28 * h)], a, seg, 'hull_dark', smooth=False)
    if abs(a[1] - a[0]) < 359:
        for k, q in enumerate(a):
            s = -1 if k == 0 else 1; M = polar(q, 0, 0); pts = np.array([(x - w / 2, R + .28 * h), (x - w / 2, R + .8 * h), (x - .3 * w, R + h), (x + .3 * w, R + h), (x + w / 2, R + .8 * h), (x + w / 2, R + .28 * h), (x + .32 * w, R), (x - .32 * w, R)])
            with b.at(M): V = np.c_[pts[:, 0], np.zeros(8), pts[:, 1]]; b.mesh(V, np.arange(8)[None, ::(1 if s > 0 else -1)][:, ::-1], 'paint_white')
            if face:
                with d.at(M):
                    d.box((w * .74, .05, h * .72), (x, s * .02, R + .53 * h), 'foil_gold'); d.box((w * .60, .07, h * .58), (x, s * .03, R + .53 * h), 'steel')
                    for i in range(4):
                        for j in range(4): d.box((w * .115, .09, h * .115), (x + (i - 1.5) * w * .14, s * .035, R + .53 * h + (j - 1.5) * h * .135), 'copper')

def wedge(b, x, R, h, w, a, seg, mat='ceramic_black'):
    b.lathe([(x - .62 * w, R - .10), (x + .62 * w, R - .10), (x + .10 * w, R - .10 - .42 * h), (x - .10 * w, R - .10 - .42 * h)], a, seg, mat, closed=True, smooth=False)

def rib(b, f, g, xs, a, w, m='frame_dark', web='frame'):
    """縱肋：內弦貼著線圈外緣 f(x)、外弦再高 g(x)，之字腹桿"""
    with b.at(polar(a, 0, 0)):
        for i, (p, q) in enumerate(zip(xs, xs[1:])):
            bar(b, (p, 0, f(p)), (q, 0, f(q)), w, w * .55, m); bar(b, (p, 0, f(p) + g(p)), (q, 0, f(q) + g(q)), w * .8, w * .55, m)
            s, e = ((p, 0, f(p)), (q, 0, f(q) + g(q))) if i % 2 else ((p, 0, f(p) + g(p)), (q, 0, f(q))); bar(b, s, e, w * .42, w * .42, web)
        for p in (xs[0], xs[-1]): bar(b, (p, 0, f(p) - w * .2), (p, 0, f(p) + g(p) + w * .2), w * .9, w * .8, m, up=(0, 1, 0))

# ================================================================ 中央主噴嘴
X0, X1 = 2.0, -16.2; PR = rprof(4.3, 15.6, X0, X1); NR = 8
XR = [X0 - (X0 - X1) * (i / (NR - 1)) ** 1.12 for i in range(NR)]; HR = [2.0, 1.9, 1.75, 1.6, 1.45, 1.35, 1.25, 1.55]; WR = [1.7, 1.45, 1.35, 1.25, 1.15, 1.05, 1.0, 1.35]
hm = lambda x: np.interp(x, XR[::-1], HR[::-1]); fo = lambda x: PR(x) + hm(x) + .22; go = lambda x: np.interp(x, [X1, X0], [.95, 1.5])
EXR = [(-3, 0, 0), (-9, 0, 0), (-16, 0, 0)]; GRP = [(0, 1, 2), (3, 4), (5, 6, 7)]
for a, cut, tag in ((KEEP, False, 'k'), (CUT, True, 'c')):
    for gi, g in enumerate(GRP):
        b, d, l = Builder(), Builder(), Builder()
        for i in g:
            seg = int(np.interp(PR(XR[i]), [4, 16], [72, 144])); coil(b, d, XR[i], float(PR(XR[i])), HR[i], WR[i], a, seg, face=not cut); wedge(l, XR[i], float(PR(XR[i])), HR[i], WR[i], a, seg)
            aa = np.arange(a[0] + 5 + (0 if cut else 0), a[1], 30.)              # 肋座在 15+30k
            for q in aa:
                with d.at(polar(q, float(PR(XR[i])) + HR[i], XR[i])): d.box((WR[i] * .8, 1.15, .5), (0, 0, .08), 'frame', .08); d.box((WR[i] * 1.12, .5, HR[i] * .5), (0, 0, -HR[i] * .3), 'accent' if i in (0, 7) else 'frame', .06)
                with d.at(polar(q + 15, float(PR(XR[i])) + HR[i], XR[i])): d.box((WR[i] * .62, 1.3, .42), (0, 0, .1), 'tech_dark', .06); d.cyl(.12, -WR[i] * .62, WR[i] * .62, 8, 'copper')
            for q in np.arange(a[0] + 7.5, a[1], 15.): d.tube(PR(XR[i]) + HR[i] + .03, PR(XR[i]) + HR[i] * .74, XR[i] - WR[i] * .44, XR[i] + WR[i] * .44, (q - .8, q + .8), seg, 'steel')
        ex = EXR[gi]; t = (.35, .85); S.add(b, f'coil{gi}{tag}', 'coil', ex=ex, t=t, cut=cut, ext=True); S.add(d, f'coil{gi}{tag}_d', 'coil', ex=ex, t=t, cut=cut); S.add(l, f'wedge{gi}{tag}', 'liner', ex=ex, t=t, cut=cut, ext=gi > 0)
    # 縱肋骨架
    b, d = Builder(), Builder(); xs = np.linspace(4.0, X1 - .4, 21)
    for q in np.arange(a[0] + 5, a[1], 30.): rib(b, fo, go, xs, q, .52, 'frame_dark', 'frame_dark')
    for q in np.arange(a[0] + 5, a[1], 30.):                                       # 肋上的冷卻管與匯流排
        with d.at(polar(q, 0, 0)):
            for s, m, r in ((-.42, 'copper', .13), (.42, 'foil_silver', .15)): d.pipe([(x, s, float(fo(x) + go(x) * .5)) for x in np.linspace(4.6, X1 + .4, 16)], r, 7, m)
    for i in range(NR - 1):                                                         # 環向拉桿
        x = (XR[i] + XR[i + 1]) / 2; aa = np.arange(a[0] + 5, a[1] - 1, 30.)
        for q0 in aa:
            q1 = q0 + 30
            if q1 > a[1] and not (tag == 'k' or tag == 'c'): continue
            p = polar(q0, float(fo(XR[i])) + .3, XR[i])[:3, 3]; r = polar(min(q1, a[1]), float(fo(XR[i + 1])) + .3, XR[i + 1])[:3, 3]; u = polar(q0, float(fo(XR[i + 1])) + .3, XR[i + 1])[:3, 3]; v = polar(min(q1, a[1]), float(fo(XR[i])) + .3, XR[i])[:3, 3]
            d.rod(p, r, .06, 5, 'steel', caps=False); d.rod(u, v, .06, 5, 'steel', caps=False)
    ex = (0, 17, -10) if not cut else (0, -27, 21); S.add(b, 'cage' + tag, 'cage', ex=ex, t=(.2, .7), cut=cut, ext=True); S.add(d, 'cage_d' + tag, 'cage', ex=ex, t=(.2, .7), cut=cut)
    # 能量回收線圈 (細銅環，夾在主線圈之間)
    b = Builder()
    for i in range(2, NR - 1):
        for k in (.36, .64):
            x = XR[i] + (XR[i + 1] - XR[i]) * k; r = float(PR(x)) + .35; b.torus(r, .17, x, a, 120, 8, 'copper'); b.torus(r + .42, .09, x, a, 120, 6, 'foil_gold')
        for q in np.arange(a[0] + 5, a[1], 15.):
            x0, x1 = XR[i] + (XR[i + 1] - XR[i]) * .36, XR[i] + (XR[i + 1] - XR[i]) * .64
            with b.at(polar(q, 0, 0)): b.beam((x0, 0, float(PR(x0)) + .55), (x1, 0, float(PR(x1)) + .55), .3, .5, 'tech_dark')
    S.add(b, 'mhd' + tag, 'mhd', ex=(-30, 0, 0), t=(.3, .85), cut=cut)
    # 喉部耐熱襯：封閉段 + 花瓣襯片
    b = Builder(); q = lambda x: float(PR(x)) - 1.15
    b.shell([(-1.6, q(-1.6)), (-.4, q(-.4)), (.8, q(.8)), (2.0, 3.15), (3.4, 3.2), (4.6, 2.95), (5.5, 2.35), (6.1, 1.5), (6.35, .62)], .32, a, 72, 'steel', 'ceramic_black')
    for x in (-1.2, .4, 1.8, 3.2, 4.6): r = np.interp(x, [-1.6, -.4, .8, 2, 3.4, 4.6], [q(-1.6), q(-.4), q(.8), 3.15, 3.2, 2.95]); b.tube(r + .16, r - .02, x - .12, x + .12, a, 72, 'foil_gold')
    for z in np.arange(a[0] + 5, a[1], 10.):
        with b.at(polar(z, 0, 0)):
            xx = [-1.75, -3.2, -4.8, -6.4]; ww = [.52, .66, .74, .5]
            for (x, w0), (y, w1) in zip(zip(xx, ww), list(zip(xx, ww))[1:]): r0, r1 = q(x) + .1, q(y) + .1; V = np.array([(x, -w0, r0), (x, w0, r0), (y, w1, r1), (y, -w1, r1)]); V = np.vstack([V, V + (0, 0, .16)]); b.mesh(V, np.array([[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), 'hex_dark')
    S.add(b, 'liner' + tag, 'liner', ex=(0, 8, -5) if not cut else (0, -13, 10), t=(.4, .9), cut=cut)

# ---------------------------------------------------------------- 電漿：半透明巢狀羽流 + 靶心
b = Builder(); b.cyl_uv = 1.0
def plume(k, x1, mat, n=26, seg=56):
    xx = np.linspace(2.4, x1, n); r = np.array([float(PR(x)) - 1.7 if x < 2 else 2.6 for x in xx]) * k; r *= np.clip((2.6 - xx) / 1.6, .12, 1) ** .6; b.lathe(np.c_[xx, r][::-1], seg=seg, mat=mat)
plume(.90, -16.4, 'M12_pA'); plume(.66, -16.0, 'M12_pA'); plume(.40, -15.5, 'M12_pB'); plume(.17, -14, 'M12_pC', 26, 40)
for x, r in ((-3.4, 3.6), (-7.4, 6.2), (-11.8, 8.6)):              # 一發一發的脈衝波前
    f = np.linspace(0, 1, 12); b.lathe(np.c_[x - 1.9 * (1 - f ** 2) , r * f + .001], seg=56, mat='M12_pB')
S.add(b, 'plume', 'plasma', ext=True)
b = Builder(); b.sphere(.62, (1.0, 0, 0), 28, 'plasma_core'); b.lathe([(-6.5, .02), (-3, .16), (0, .42), (1.0, .5)], seg=24, mat='plasma_core'); S.add(b, 'core', 'plasma')
FOC = np.array([1.0, 0, 0])

# ================================================================ 輔助噴嘴 ×6
def aux():
    b, d = Builder(), Builder(); x0, x1 = 2.6, -8.6; P = rprof(1.45, 5.9, x0, x1, .74); n = 6; xr = [x0 - (x0 - x1) * (i / (n - 1)) ** 1.1 for i in range(n)]; hr = [1.05, .95, .85, .75, .68, .85]; wr = [1.0, .85, .75, .7, .65, .85]
    H = lambda x: np.interp(x, xr[::-1], hr[::-1]); f = lambda x: P(x) + H(x) + .1; g = lambda x: np.interp(x, [x1, x0], [.5, .8])
    for i in range(n):
        coil(b, d, xr[i], float(P(xr[i])), hr[i], wr[i], (0, 360), int(np.interp(i, [0, 5], [36, 72]))); wedge(d, xr[i], float(P(xr[i])), hr[i], wr[i], (0, 360), 48)
        for q in np.arange(0, 360, 45):
            with d.at(polar(q, float(P(xr[i])) + hr[i], xr[i])): d.box((wr[i] * .8, .7, .3), (0, 0, .03), 'frame', .04)
            with d.at(polar(q + 22.5, float(P(xr[i])) + hr[i], xr[i])): d.box((wr[i] * .5, .6, .22), (0, 0, .05), 'accent' if i == 5 else 'frame', .03)
        if 1 < i < n - 1: x = (xr[i] + xr[i + 1]) / 2; d.torus(float(P(x)) + .2, .1, x, seg=60, tube=7, mat='copper')
    for q in np.arange(0, 360, 45): rib(b, f, g, np.linspace(3.6, x1 - .25, 13), q, .3, 'hull_dark', 'hull_dark')
    # 頭部：推力環、反應室、屏蔽圓盤、點火器
    b.tube(3.5, 2.2, 3.4, 4.0, seg=48, mat='hull_dark', bevel=.1)
    b.lathe([(4.2, 5.5), (4.55, 5.75), (5.1, 5.75), (5.3, 5.5)], seg=60, mat='paint_white'); b.lathe([(4.2, 1.2), (4.2, 5.5)], seg=60, mat='hull_dark'); b.lathe([(5.3, 5.5), (5.3, 1.2)], seg=60, mat='hull_dark')
    d.lathe([(2.2, 1.35), (4.4, 1.5), (5.6, 1.35), (6.5, .9), (6.9, .35)], seg=36, mat='steel'); d.sphere(.3, (1.6, 0, 0), 16, 'copper'); d.cyl(.42, 6.7, 10.5, 16, 'copper')
    for k in range(6): d.tube(.78, .42, 6.9 + k * .55, 7.15 + k * .55, seg=20, mat='copper')
    for q in np.arange(0, 360, 60):
        with d.at(R('x', q)): d.rod((5.5, 0, 1.4), (7.9, 0, 2.3), .36, 12, 'steel', r2=.5); d.rod((7.9, 0, 2.3), (8.25, 0, 2.43), .55, 12, 'accent'); d.rod((4.2, 0, 3.0), (7.6, 0, 3.5), .14, 8, 'steel'); d.rod((5.6, 0, 3.2), (7.0, 0, 3.42), .26, 10, 'frame')
    return b, d
PA, PD = aux()
for a in AUX:
    M = [polar(a, AR, 0), R('y', -3.5)]; ex = (-4, 21 * math.sin(rad(a)), 21 * math.cos(rad(a))); c = a in CUTA
    b = Builder(); b.merge(PA, *M); S.add(b, f'aux{a}', 'aux', ex=ex, t=(.1, .6), cut=c, ext=True); b = Builder(); b.merge(PD, *M); S.add(b, f'aux{a}_d', 'aux', ex=ex, t=(.1, .6), cut=c)

# ================================================================ 屏蔽盤 (整圈環板 + 六塊鏤空扇片)
XY = np.eye(4); XY[:3, 0] = (0, 1, 0); XY[:3, 1] = (0, 0, 1); XY[:3, 2] = (1, 0, 0)       # prism 平面 → YZ，往 +X 拉
RI, RO, RC = 17.3, 28.2, 6.05
def cell(a0):
    """a0 與 a0+60 兩具輔助噴嘴之間的扇片輪廓"""
    P = []; cy = lambda a: np.array([AR * math.sin(rad(a)), AR * math.cos(rad(a))])
    cosv = (RO ** 2 + AR ** 2 - RC ** 2) / (2 * RO * AR); ph = math.degrees(math.acos(cosv))
    for q in np.linspace(a0 + ph, a0 + 60 - ph, 10): P.append((RO * math.sin(rad(q)), RO * math.cos(rad(q))))
    def arc(a, sgn):       # 從外緣交點沿圓周到最內點
        c = cy(a); e = np.array([RO * math.sin(rad(a + sgn * ph)), RO * math.cos(rad(a + sgn * ph))]) - c; t0 = math.atan2(e[0], e[1]); t1 = rad(a) + math.pi
        dt = (t1 - t0) % TAU; dt = dt if sgn > 0 else dt - TAU
        return [tuple(c + RC * np.array([math.sin(t0 + dt * k), math.cos(t0 + dt * k)])) for k in np.linspace(0, .94, 14)]
    P += arc(a0 + 60, -1)[1:]; P += [(RI * math.sin(rad(q)), RI * math.cos(rad(q))) for q in np.linspace(a0 + 58, a0 + 2, 9)]; P += arc(a0, 1)[1:][::-1]; return P
for cut in (False, True):
    b, d = Builder(), Builder(); a = CUT if cut else KEEP
    for x0, x1, m in ((4.1, 4.45, 'hex_dark'), (4.45, 5.0, 'hull_white'), (5.0, 5.6, 'hull_dark')): b.tube(RI, 8.6, x0, x1, a, 96, m)
    for z in (30, 90, 150, -150, -90, -30):
        if (z in (-90, -30)) != cut: continue
        with b.at(XY):
            for x0, h, m in ((4.1, .35, 'hex_dark'), (4.45, .55, 'hull_white'), (5.0, .6, 'hull_dark')): b.prism(cell(z), h, m, 0, x0)
        with d.at(polar(z + 30, 22.6, 0)): d.box((.5, 3.4, 3.4), (5.8, 0, .4), 'tech', .08); d.box((.3, 2.2, 1.0), (6.1, 0, .4), 'accent_blue', .06)
        for q in (-13, -6.5, 0, 6.5, 13):                                   # 朝噴流面的加強肋與檢修蓋
            with d.at(polar(z + 30 + q, 0, 0)): d.box((.35, .3, 9.6 if abs(q) < 10 else 6.4), (4.0, 0, 22.8 if abs(q) < 10 else 23.0), 'frame', .04)
        for r in (19.6, 22.7, 25.8): h = {19.6: 14, 22.7: 14.5, 25.8: 13}[r]; d.tube(r + .15, r - .15, 3.88, 4.12, (z + 30 - h, z + 30 + h), 144, 'frame')
        for q, r in ((-9.7, 21.1), (9.7, 24.2)):
            with d.at(polar(z + 30 + q, r, 4.0)): d.box((.4, 1.5, 1.5), (0, 0, 0), 'tech', .08); d.box((.2, 1.1, .25), (-.2, 0, .3), 'accent_blue', .03)
    for r in (10.5, 13.2, 15.9): d.torus(r, .14, 5.75, a, 96, 7, 'foil_silver')
    for r in (13.0, 16.9): d.tube(r + .15, r - .15, 3.88, 4.12, a, 144, 'frame')
    for q in np.arange(a[0] + 5, a[1], 10.):
        with d.at(polar(q, 0, 0)): d.box((.3, .26, 7.6), (4.0, 0, 13.2), 'frame')
    for q in np.arange(a[0] + 5, a[1], 10.): 
        with d.at(polar(q, 13, 5.7)): d.box((.24, .2, 8.0), (0, 0, 0), 'frame')
    S.add(b, 'shield' + 'kc'[cut], 'shield', ex=(5, 0, 0), t=(.4, .9), cut=cut, ext=True); S.add(d, 'shield_d' + 'kc'[cut], 'shield', ex=(5, 0, 0), t=(.4, .9), cut=cut)

# ================================================================ 尾裙 (外殼) + 整流罩 + 姿態推進器
def skirt(a0, a1, cut):
    b, d, r = Builder(), Builder(), Builder(); m = (a0 + a1) / 2; n = int(round((a1 - a0) / 7.5))
    b.shell([(4.3, 28.9), (5.4, 28.4), (6.4, 27.0), (15.2, 27.0), (16.4, 25.6)], .55, (a0, a1), 144, 'hull_grey', 'hull_dark')
    b.panels(27.0, 6.6, 15.0, (a0 + .3, a1 - .3), nx=3, na=n, mats=('hull_white', 'hull_white', 'hull_white', 'hull_grey'), t=.2, gap=.12, seed=int(a0) + 300)
    for z in AUX:
        if not any(a0 < z + k < a1 for k in (0, 360)): continue
        sec = lambda x, w, h: np.array([(x, y, q) for y, q in ((-w, -.3), (w, -.3), (w * .93, h * .55), (w * .62, h), (-w * .62, h), (-w * .93, h * .55))])
        with b.at(polar(z, 27.0, 0)), d.at(polar(z, 27.0, 0)):
            loft(b, [sec(15.0, 2.6, .25), sec(12.6, 4.0, 1.75), sec(9.2, 4.6, 2.5), sec(5.0, 5.0, 3.0), sec(4.0, 4.7, 2.7)], 'hull_white')
            d.box((1.0, 6.4, .2), (6.6, 0, 2.86), 'accent', .05); d.box((3.4, 2.4, .3), (10.2, 0, 2.3), 'tech_dark', .05); [d.box((3.0, .14, .36), (10.2, y, 2.36), 'frame') for y in (-.8, -.4, 0, .4, .8)]
            for s in (-1, 1): d.rod((13.6, s * 3.6, 1.0), (4.6, s * 4.9, 1.75), .16, 7, 'steel'); d.box((1.6, .3, .7), (8.0, s * 4.62, 1.1), 'shipwin', .05)
    d.tube(27.35, 27.0, 6.3, 6.75, (a0 + .2, a1 - .2), 144, 'accent')
    for z in range(-60, 300, 60):
        if not a0 < z < a1: continue
        with r.at(polar(z, 27.15, 10.6)):
            r.box((3.4, 3.0, .8), (0, 0, .35), 'hull_grey', .15); r.box((2.2, 2.0, .8), (0, 0, 1.0), 'hull_white', .2); r.sphere(.5, (0, 0, 1.45), 14, 'copper')
            for M in (R('z', 0), R('z', 90), R('z', 180), R('z', -90)):
                with r.at(T(0, 0, 1.0), M): r.lathe([(1.0, .22), (1.35, .3), (1.85, .56)], seg=20, mat='hull_grey'); r.lathe([(1.86, .54), (1.4, .26), (1.36, 0)], seg=20, mat='copper'); r.cyl(.32, .85, 1.1, 14, 'steel')
            for y in (-1.8, 1.8): r.sphere(.55, (0, y, .4), 16, 'steel'); r.rod((0, y, .5), (0, y * .5, .9), .08, 6, 'steel')
    ex = (24, 36 * math.sin(rad(m)), 36 * math.cos(rad(m))); t = (0, .45); nm = f'skirt{int(a0)}'
    S.add(b, nm, 'skirt', ex=ex, t=t, cut=cut, ext=True); S.add(d, nm + '_d', 'skirt', ex=ex, t=t, cut=cut); S.add(r, nm + '_rcs', 'rcs', ex=ex, t=t, cut=cut)
skirt(10, 130, False); skirt(130, 250, False); skirt(-110, -50, True); skirt(-50, 10, True)

# ================================================================ 推力框架 (不動)
b = Builder(); TX = (13, 0, 0)
b.tube(8.2, 6.5, 3.5, 4.0, seg=72, mat='frame_white', bevel=.1); b.ring_frame(8.1, 1.2, 1.6, 4.9, seg=72, mat='frame_white', holes=24)
b.ring_frame(8.0, 1.2, 1.6, 8.6, seg=72, mat='frame_white', holes=24); b.ring_frame(5.6, 1.0, 1.7, 13.4, seg=60, mat='frame_white', holes=16); b.ring_frame(25.2, 1.0, 1.5, 15.2, seg=120, mat='frame_white', holes=60)
for k in range(12):
    q = k * 30; p = lambda x, r, a=q: polar(a, r, x)[:3, 3]
    b.rod(p(5.4, 7.3), p(6.9, 7.3), .5, 14, 'hull_grey'); b.rod(p(6.8, 7.3), p(8.1, 7.3), .3, 12, 'steel'); b.rod(p(5.35, 7.3), p(5.6, 7.3), .62, 14, 'accent')       # 緩衝缸
    b.beam(p(9.0, 7.3), p(13.2, 4.9), .5, .5, 'frame_white'); b.beam(p(9.0, 7.3), p(13.2, 4.9, q + 15), .22, .22, 'frame'); b.beam(p(9.0, 7.3), p(13.2, 4.9, q - 15), .22, .22, 'frame')
for k in range(48):
    with b.at(polar(k * 7.5, 25.2, 15.2)): b.box((1.25, .5, .3), (0, 0, .02), 'frame', .05)
    if k % 4 == 0:
        with b.at(polar(k * 7.5 + 3.75, 25.2, 15.2)): b.box((1.1, 1.9, .5), (0, 0, .1), 'tech', .08); b.box((.3, 1.92, .1), (-.2, 0, .36), 'accent')
for k in range(24):
    for x in (4.9, 8.6):
        with b.at(polar(k * 15, 8.1, x)): b.box((1.3, .3, .24), (0, 0, .03), 'frame', .04)
b.tube(8.16, 8.0, 8.35, 8.85, seg=72, mat='accent')
for a in AUX:
    p = lambda x, r, da=0: polar(a + da, r, x)[:3, 3]
    b.truss(p(9.1, 7.6), p(9.1, AR - 1.8), 1.5, 9, .15, 'frame_white'); b.truss(p(9.4, AR), p(15.0, AR + .8), 1.2, 4, .12, 'frame_white')
    for s in (-1, 1): b.rod(p(9.1, AR - 3), p(15.0, 24.2, s * 16), .2, 8, 'frame'); b.rod(p(9.1, 13), p(15.2, 24.2, s * 20), .16, 8, 'frame')
    with b.at(polar(a, AR, 9.0), R('y', -3.5)):                  # 萬向架
        b.tube(2.9, 2.35, -.35, .35, seg=40, mat='frame_white', bevel=.08); b.tube(2.2, 1.7, -.3, .3, seg=36, mat='steel', bevel=.06)
        for q in (0, 180): 
            with b.at(R('x', q)): b.rod((0, 0, 2.1), (0, 0, 3.0), .3, 10, 'brass')
            with b.at(R('x', q + 90)): b.rod((0, 0, 1.6), (0, 0, 2.5), .3, 10, 'brass')
        for q in (45, 165, 285):
            with b.at(R('x', q)): b.rod((-1.6, 0, 3.0), (2.0, 0, 2.6), .2, 10, 'hull_grey'); b.rod((-3.0, 0, 3.2), (-1.6, 0, 3.0), .12, 8, 'steel')
S.add(b, 'thrust', 'thrust', ex=TX, t=(.5, 1))

# ================================================================ 點火光束環 + 先導點火站
b, l = Builder(), Builder(); dr = np.array([5.2, 7.3]); dr = dr / np.linalg.norm(dr)
for k in range(12):
    with b.at(polar(k * 30 + 15, 0, 0)), l.at(polar(k * 30 + 15, 0, 0)):
        p = lambda d: (FOC[0] + dr[0] * d, 0, dr[1] * d)
        b.rod(p(3.0), p(4.2), .26, 10, 'copper'); b.rod(p(9.6), p(10.6), .42, 16, 'frame_dark', r2=.8); b.rod(p(10.6), p(15.2), .82, 20, 'hull_white'); b.rod(p(15.2), p(15.7), .92, 20, 'accent_blue'); b.rod(p(12.0), p(12.4), .9, 20, 'steel'); b.rod(p(14.0), p(14.3), .9, 20, 'steel')
        b.box((2.6, 1.7, 1.5), np.array(p(16.4)) + (1.2, 0, -.1), 'tech', .1); b.pipe([p(15.7), np.array(p(16.4)) + (.4, 0, .2), (13.6, 0, 14.2)], .16, 7, 'foil_gold', bend=.4)
        l.rod(p(.7), p(9.6), .055, 6, 'light_blue', caps=False)
b.ring_frame(11.9, .8, .7, 8.7, seg=90, mat='frame')
S.add(b, 'beams', 'beam', ex=(2, 0, 0), t=(.5, 1)); S.add(l, 'rays', 'beam', ex=(2, 0, 0), t=(.5, 1))
PIL = polar(-60, 23.2, 10.8); b = Builder()
with b.at(PIL):
    b.box((5.0, 4.2, .5), (0, 0, -1.9), 'frame', .08); b.box((3.0, 3.4, 2.2), (-.6, 0, -.55), 'hull_white', .15); b.box((3.06, 2.7, .5), (-.6, 0, -.5), 'shipwin'); b.box((2.3, 3.46, .5), (-.6, 0, -.5), 'shipwin'); b.sphere(.62, (-.6, 0, .6), 24, 'foil_gold')
    b.box((1.3, 2.2, 1.6), (1.7, .3, -.85), 'tech', .08); b.rod((1.7, -1.3, -1.6), (1.7, -1.3, .9), .32, 12, 'steel'); b.box((.7, 3.0, .1), (-2.3, 0, .6), 'light_white')
S.add(b, 'pilot', 'beam', ex=(11, 0, 0), t=(.5, 1))

# ================================================================ 靶丸供應鏈
b = Builder(); PX = (29, 0, 0)
b.tube(.62, .42, 6.3, 13.0, seg=20, mat='steel')
for k in range(11): b.tube(1.15, .62, 6.7 + k * .58, 7.0 + k * .58, seg=24, mat='copper' if k % 2 else 'brass', bevel=.04)
b.cyl(2.9, 13.0, 14.6, 36, 'hull_grey', .15); b.torus(2.95, .14, 13.8, seg=48, tube=8, mat='accent')
for k in range(6):                       # 靶丸庫
    a = k * 60
    with b.at(polar(a, 12.6, 0)):
        with b.at(T(13.2, 0, 0)):
            b.cyl(1.95, -2.1, 2.1, 30, 'hull_white', .15); b.tube(2.08, 1.9, -1.5, -1.2, seg=30, mat='accent'); b.tube(2.08, 1.9, 1.2, 1.5, seg=30, mat='steel'); b.cyl(.7, 2.1, 2.5, 20, 'steel')
            for q in range(6):
                with b.at(R('x', q * 60)): b.rod((-2.45, 0, 1.15), (-2.05, 0, 1.15), .42, 12, 'copper'); b.box((3.0, .5, .1), (0, 0, 1.95), 'hull_grey')
            b.cyl(.45, -2.6, -2.05, 14, 'steel')
    p = lambda x, r, da=0: polar(a + da, r, x)[:3, 3]
    b.pipe([p(10.6, 12.6), p(10.1, 12.6), p(10.1, 9.8), p(13.8, 6.5), p(13.8, 2.8)], .2, 9, 'steel', bend=.9)
    e = polar(a + 30, AR, 10.4)[:3, 3]; b.pipe([p(10.9, 14.3), p(11.9, 17.5, 14), polar(a + 30, 20.5, 11.8)[:3, 3], polar(a + 30, AR, 11.8)[:3, 3], e], .2, 9, 'steel', bend=1.5, bn=7)
S.add(b, 'pellet', 'pellet', ex=PX, t=(.55, 1))

# ================================================================ 電容環 (實例) + 匯流排
p = Builder(); p.box((1.55, 1.15, 2.1), (0, 0, 0), 'hull_grey', .08); p.box((1.35, .95, .2), (0, 0, 1.1), 'accent_blue', .04); [p.rod((x, 0, 1.15), (x, 0, 1.6), .13, 8, 'copper') for x in (-.4, .4)]; p.box((.2, 1.18, .5), (.79, 0, .3), 'tech_dark')
M = [polar(q, 17.6, x) for x in (10.6, 12.5, 14.4) for q in np.arange(0, 360, 4.6) if min(abs((q - 30) % 60), 60 - (q - 30) % 60) > 4.4]
S.inst(p, np.array(M), 'capacitors', 'mhd', ex=PX, t=(.55, 1))
b = Builder()
for x in (10.1, 11.1, 12.9): b.torus(19.35, .16, x, seg=120, tube=8, mat='copper')
b.ring_frame(16.4, 5.4, .5, 12.5, seg=110, mat='frame')
S.add(b, 'bus', 'mhd', ex=PX, t=(.55, 1))
b = Builder()
for k in range(12):                       # 從環籠回到電容的匯流排
    a = k * 30 + 15; b.pipe([polar(a, 8.5, 5.2)[:3, 3], polar(a, 14.6, 6.9)[:3, 3], polar(a, 18.9, 7.4)[:3, 3], polar(a, 19.3, 10.0)[:3, 3]], .2, 7, 'copper', bend=1.2)
S.add(b, 'busbar', 'mhd', ex=(6, 0, 0), t=(.5, 1))

# ================================================================ 冷卻：氦杜瓦、冷凍機、環管
b = Builder()
for a in (0, 60, 120, 180, 240):
    with b.at(polar(a, 23.0, 0)):
        b.sphere(2.25, (11.2, 0, 0), 36, 'foil_silver'); b.sphere(2.3, (11.2, 0, 0), 36, 'foil_gold', squash=.16)
        for q in (-1.5, 1.5): b.box((.3, 3.6, .4), (11.2 + q, 0, -2.2), 'frame'); b.rod((11.2 + q, -1.5, -2.1), (11.2 + q * .7, -1.2, -1.3), .14, 8, 'frame'); b.rod((11.2 + q, 1.5, -2.1), (11.2 + q * .7, 1.2, -1.3), .14, 8, 'frame')
        b.cyl(.9, 7.0, 8.6, 20, 'hull_white', .1); b.box((1.4, 2.6, 1.2), (7.8, 0, -1.3), 'tech', .08); b.pipe([(8.6, 0, 0), (9.0, 0, 0)], .3, 8, 'copper'); b.pipe([(7.8, 0, .8), (7.8, 0, 1.6), (9.6, 0, 1.6)], .18, 8, 'copper', bend=.4)
        b.pipe([(7.6, .8, -1.6), (6.4, .8, -3.2), (6.2, .8, -8.5)], .2, 8, 'foil_silver', bend=.8)
for r, x, m in ((14.4, 6.3, 'foil_silver'), (15.1, 6.3, 'copper'), (8.9, 5.8, 'foil_silver')): b.torus(r, .2, x, seg=100, tube=8, mat=m)
S.add(b, 'cooling', 'cooling', ex=(13, 0, 0), t=(.5, 1))

# ================================================================ 尾部檢修平台
def plat(a, cut):
    b = Builder(); r0, r1 = 18.1, 19.2; X = -15.6
    b.tube(r1, r0, X - .06, X + .06, a, 144, 'tech_dark'); b.tube(r1 + .12, r1 - .02, X - .3, X + .3, a, 144, 'frame_white'); b.tube(r0 + .02, r0 - .1, X - .2, X + .2, a, 144, 'frame_white')
    for s in (-1, 1): b.torus(r1 + .05, .035, X + s * .55, a, 144, 5, 'paint_yellow'); b.torus(r0, .035, X + s * .55, a, 144, 5, 'paint_yellow')
    for q in np.arange(a[0] + 5, a[1], 30.):
        p = lambda x, r, dq=0: polar(q + dq, r, x)[:3, 3]; b.beam(p(-14.2, 17.4), p(X, 18.6), .24, .24, 'frame_white'); b.beam(p(-12.2, 16.9), p(X, 18.6), .18, .18, 'frame_white'); b.box((.5, .3, .1), p(X, r1 + .25), 'light_white')
    for q, c in (((55, 0), (175, 1)) if not cut else ((-72, 0),)):
        with b.at(polar(q, 19.3, X)):
            b.box((2.4, 1.7, 1.1), (0, 0, .75), 'hull_white', .15); b.box((2.46, 1.2, .35), (0, 0, .85), 'shipwin'); b.box((1.6, 1.76, .35), (0, 0, .85), 'shipwin'); b.box((2.0, 1.4, .2), (0, 0, 1.4), 'accent', .06); b.box((1.0, .9, .5), (0, 0, .1), 'frame', .05)
            b.pipe([(-1.0, 0, 1.3), (-2.6, 0, 2.2), (-3.2, 0, .3), (-2.6, 0, -1.4)], .12, 8, 'frame_white', bend=.4); b.box((.4, .4, .4), (-2.6, 0, -1.5), 'accent', .05); b.box((.12, .9, .2), (-1.25, 0, .5), 'light_white')
    S.add(b, 'platform' + 'kc'[cut], 'platform', ex=(-42, 0, 0), t=(.2, .8), cut=cut)
plat(KEEP, False); plat(CUT, True)
S.spine(13, 17, ext=False); S.collar(17, ex=(40, 0, 0), t=(.3, .9))

S.light((-3, 0, 0), '#b99aff', 1.2, 30); S.light((9, -13, 9), '#ffe2c0', .8, 26); S.light((11, 12, -8), '#cfe0ff', .5, 24)
S.view('hero', target=(-1, 0, 0), dist=178, az=-126, el=17)
S.view('cut', target=(-1, 0, 0), dist=150, az=-78, el=13, cut=True)
S.view('ex', target=(6, -4, 0), dist=330, az=-118, el=20, explode=1)
S.view('in1', target=(2, 0, 1), dist=46, az=-86, el=14, cut=True)
S.view('in2', target=(9, -6, 6), dist=62, az=-46, el=30, cut=True)
S.view('front', target=(0, 0, 0), dist=178, az=-50, el=17)
S.view('tail', target=(-8, 0, 0), dist=120, az=-165, el=12)
