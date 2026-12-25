"""M10 散熱翼：四片後掠巨翼 (±45°、±135°)＋根部熱交換艙。1 單位 = 100 m。"""
import os, sys, math
import numpy as np
import shiplib as S
from shiplib import *
sys.path.insert(0, os.path.join(S.ROOT, 'blender', 'modules'))
import _wing as G

S.MATS['M10_hot'] = dict(color='#ffffff', rough=1, metal=.2, tex='M10_hot', tile=[G.TU, G.TV], off=[-G.X0 / G.TU, .5], emissive='#ffffff', estr=2.0)
S.MATS['M10_feed'] = dict(color='#ffffff', rough=1, metal=.5, tex='M10_feed', tile=[20, G.TV], off=[0, .5], emissive='#ffffff', estr=1.1)
S.MATS['M10_ret'] = dict(color='#7a4a38', rough=.55, metal=.85, tex='brushed', tile=3)
S.MATS['M10_gradu'] = dict(color='#ffffff', rough=1, metal=.6, tex='M10_gradu', tile=[22, 4], off=[.5, 0], emissive='#ffffff', estr=.65)

WINGS = (45, 135, 225, -45); CUTW = -45
rng = np.random.default_rng(10)
# 局部翼座標：x=弦向(船頭+)、y=法向、z=展向 r
def wing(a): return polar(a, 0, 0)

def loft(b, secs, mat, caps=True, smooth=False):
    """把數個同點數的截面 (N,3) 接成實體"""
    n = len(secs[0]); V = np.concatenate(secs); i = np.arange(n); j = (i + 1) % n
    for k in range(len(secs) - 1): b.mesh(V, np.stack([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i], 1), mat, smooth)
    if caps: b.mesh(secs[0], i[None, ::-1], mat); b.mesh(secs[-1], i[None], mat)

def slab(b, a, c, xl, xr, h, mat):
    """a..c 展向、xl/xr 弦向函數 (xl>xr)、厚 h 的平板"""
    P = np.array([[xr(a), 0, a], [xl(a), 0, a], [xl(c), 0, c], [xr(c), 0, c]]); V = np.vstack([P + (0, -h / 2, 0), P + (0, h / 2, 0)])
    b.mesh(V, np.array([[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]), mat)

def bar(b, p, q, w, h, mat):
    """翼面上的方條：沿 p→q，寬 w (面內)、厚 h (法向)"""
    p = np.asarray(p, float); q = np.asarray(q, float); d = q - p; d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)); s = s / np.linalg.norm(s) * w / 2; u = np.cross(s, d); u = u / np.linalg.norm(u) * h / 2
    V = [p - s - u, p + s - u, p + s + u, p - s + u, q - s - u, q + s - u, q + s + u, q - s + u]
    b.mesh(np.array(V), np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), mat)

def ttruss(b, st, main, web, t=.16, tw=.09):
    """漸縮箱形桁架。st = [(中心xyz, 半寬x, 半深y), ...]"""
    C = []
    for (c, w, d) in st: c = np.asarray(c, float); C.append([c + (sx * w, sy * d, 0) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    for k in range(len(C)):
        for i in range(4):
            j = (i + 1) % 4; bar(b, C[k][i], C[k][j], tw, tw, web)
            if k + 1 < len(C):
                bar(b, C[k][i], C[k + 1][i], t, t, main); p, q = (i, j) if (k + i) % 2 else (j, i); bar(b, C[k][p], C[k + 1][q], tw, tw, web)

# ---------------------------------------------------------------- 高溫面板
FLIP = (225, 5, 'B')          # 這一塊排空檢修中，不發光
def hot_panel(b, i, side, dead=False):
    a, c = G.bays()[i]; f = G.HA if side == 'A' else G.HB; xl = lambda r: f(r)[0]; xr = lambda r: f(r)[1]; hot = 'carbon' if dead else 'M10_hot'
    slab(b, a, c, xl, xr, .11, hot)
    for r in np.array(G.pipes_r()).reshape(G.NB, G.NP)[i]: b.rod((xr(r) + .1, 0, r), (xl(r) - .1, 0, r), .17, 8, hot, caps=False)
    # 邊框、三道橫帶
    q = [(xr(a), 0, a), (xl(a), 0, a), (xl(c), 0, c), (xr(c), 0, c)]
    for k in range(4): bar(b, q[k], q[(k + 1) % 4], .24, .5, 'frame_dark')
    for u in (.25, .5, .75): bar(b, (xr(a) + (xl(a) - xr(a)) * u, 0, a), (xr(c) + (xl(c) - xr(c)) * u, 0, c), .16, .46, 'frame_dark')

hA, hAc, hB, hBc = Builder(), Builder(), Builder(), Builder()
for w in WINGS:
    A, B_ = (hAc, hBc) if w == CUTW else (hA, hB)
    with A.at(wing(w)), B_.at(wing(w)):
        for i in range(G.NB): hot_panel(A, i, 'A'); hot_panel(B_, i, 'B', (w, i, 'B') == FLIP)
S.add(hA, 'hotA', 'panel_hot', ex=(15, 0, 0), t=(.15, .6), ext=True); S.add(hB, 'hotB', 'panel_hot', ex=(-15, 0, 0), t=(.15, .6), ext=True)
S.add(hAc, 'hotA_cut', 'panel_hot', ex=(15, 0, 0), t=(.15, .6), ext=True, cut=True); S.add(hBc, 'hotB_cut', 'panel_hot', ex=(-15, 0, 0), t=(.15, .6), ext=True, cut=True)

# ---------------------------------------------------------------- 低溫面板 (前緣白色長條)
co, coc = Builder(), Builder()
for w in WINGS:
    b = coc if w == CUTW else co
    with b.at(wing(w)):
        for a, c in G.bays():
            xl = lambda r: G.CO(r)[0]; xr = lambda r: G.CO(r)[1]
            m = (a + c) / 2
            for p, q in ((a, m - .06), (m + .06, c)):
                slab(b, p, q, xl, xr, .16, 'radiator_cold'); Q = [(xr(p), 0, p), (xl(p), 0, p), (xl(q), 0, q), (xr(q), 0, q)]
                for k in range(4): bar(b, Q[k], Q[(k + 1) % 4], .12, .3, 'frame_white')
                for u in (.33, .67): bar(b, (xr(p) + (xl(p) - xr(p)) * u, 0, p), (xr(q) + (xl(q) - xr(q)) * u, 0, q), .1, .26, 'frame_white')
S.add(co, 'cold', 'panel_cold', ex=(22, 0, 0), t=(.08, .5), ext=True); S.add(coc, 'cold_cut', 'panel_cold', ex=(22, 0, 0), t=(.08, .5), ext=True, cut=True)

# ---------------------------------------------------------------- 前緣護緣 (兩層 Whipple 鼻錐)
gd, gdc = Builder(), Builder()
def nose(b, r0, r1, off, L, h, mat):
    s = np.array([(0, h * .5), (-L * .55, h * .5), (-L * .55, h * .28), (-L * .2, h * .24), (L * .28, 0), (-L * .2, -h * .24), (-L * .55, -h * .28), (-L * .55, -h * .5), (0, -h * .5), (L * .45, -h * .22), (L * .62, 0), (L * .45, h * .22)])
    loft(b, [np.c_[s[:, 0] + G.LE(r) + off, s[:, 1], np.full(len(s), r)] for r in (r0, r1)], mat)
for w in WINGS:
    b = gdc if w == CUTW else gd
    with b.at(wing(w)):
        n = 0
        for a, c in G.bays():
            for p in np.linspace(a, c, 4)[:-1]:
                q = p + (c - a) / 3 - .1; n += 1
                nose(b, p, q, -.55, 1.5, 1.15 - .45 * (p - 13) / 66, 'accent' if n % 12 == 5 else 'hull_white')
                bar(b, (G.LE(p) - .95, 0, p + .05), (G.LE(q) - .95, 0, q - .05), .35, .3, 'ceramic_black')
S.add(gd, 'guard', 'guard', ex=(30, 0, 0), t=(0, .4), ext=True); S.add(gdc, 'guard_cut', 'guard', ex=(30, 0, 0), t=(0, .4), ext=True, cut=True)

# ---------------------------------------------------------------- 主樑、副樑、橫肋 (不移動的骨架)
sp, rb = Builder(), Builder(); RS = [G.R0 + i * G.BH for i in range(G.NB + 1)]
for w in WINGS:
    with sp.at(wing(w)), rb.at(wing(w)):
        rr = np.concatenate([[10.6, 12.0], np.linspace(G.R0, G.R1, G.NB * 3 + 1)])
        ttruss(sp, [((G.SP(r), 0, r), G.SW(r), G.SD(r)) for r in rr], 'frame_white', 'frame_white', .24, .12)
        r2 = np.concatenate([[11.2], np.linspace(G.R0, G.R1, G.NB * 3 + 1)])
        ttruss(rb, [((G.FB(r), 0, r), .34, .42 - .16 * (r - 12) / 68) for r in r2], 'frame', 'frame', .15, .08)
        # 後副樑：箱形
        for p, q in zip(r2, r2[1:]): bar(rb, (G.TE(p) + 1.02, 0, p), (G.TE(q) + 1.02, 0, q), .5, .62, 'frame')
        for k, r in enumerate(RS):
            for x0, x1 in ((G.LE(r) - 1.0, G.SP(r) + G.SW(r)), (G.SP(r) - G.SW(r), G.TE(r) + 1.0)):
                d0 = .5; n = max(3, int(round((x0 - x1) / 1.5))); xs = np.linspace(x0, x1, n + 1)
                for s in (-1, 1): bar(rb, (x0, s * d0 * .8, r), (x1, s * d0 * .8, r), .16, .14, 'frame')
                for i in range(n): s = 1 if i % 2 else -1; bar(rb, (xs[i], s * d0 * .8, r), (xs[i + 1], -s * d0 * .8, r), .1, .1, 'frame')
        # 根部斜撐：副樑拉回根艙兩端
        for s in (-1, 1): sp.rod((16.5, s * 1.1, 11.0), (G.FB(20), s * .35, 20), .16, 6, 'frame_white', caps=False); sp.rod((-17., s * 1.1, 11.0), (G.TE(20) + 1.0, s * .3, 20), .16, 6, 'frame_white', caps=False)
        # 翼梢：收尾樑、信標
        r = G.R1; sp.box((G.LE(r) - G.TE(r) - 1.2, .8, .5), ((G.LE(r) + G.TE(r)) / 2, 0, r + .35), 'hull_white', .12)
        sp.box((3.0, 1.3, 1.1), (G.SP(r), 0, r + .75), 'accent', .2)
        for x in (G.LE(r) - 1.2, G.TE(r) + 1.0): sp.box((1.1, .9, .9), (x, 0, r + .45), 'hull_white', .15); sp.sphere(.2, (x, 0, r + 1.05), 10, 'light_red')
S.add(sp, 'spar', 'spar', ext=True); S.add(rb, 'ribs', 'spar', ext=True)

# ---------------------------------------------------------------- 主管：去程(發紅)與回程
fe, rt = Builder(), Builder()
for w in WINGS:
    with fe.at(wing(w)), rt.at(wing(w)):
        rr = np.linspace(10.2, G.R1 - 1.2, 9)
        for s in (-1, 1):
            for p, q in zip(rr, rr[1:]):
                f = lambda r: .46 - .22 * (r - 10) / 70; k = lambda r: .5 - .22 * (r - 10) / 70
                fe.rod((G.SP(p) + s * k(p), .3, p), (G.SP(q) + s * k(q), .3, q), f(p), 12, 'M10_feed', r2=f(q), caps=False)
                rt.rod((G.SP(p) + s * k(p), -.55 + .2 * (p - 10) / 70, p), (G.SP(q) + s * k(q), -.55 + .2 * (q - 10) / 70, q), f(p) * .92, 12, 'M10_ret', r2=f(q) * .92, caps=False)
        for r in G.R0 + np.arange(G.NB) * G.BH + .2:      # 每節一組伸縮波紋管與管夾
            for s in (-1, 1):
                for y, g in ((.3, fe), (-.55 + .2 * (r - 10) / 70, rt)):
                    f = .46 - .22 * (r - 10) / 70
                    with g.at(T(G.SP(r) + s * (.5 - .22 * (r - 10) / 70), y, r), R('y', -90)): g.lathe([(k * .14, f + (.12 if k % 2 else .02)) for k in range(9)], seg=12, mat='steel', smooth=False)
S.add(fe, 'feed', 'feed', ex=(5.5, 0, 0), t=(.35, .8), ext=True); S.add(rt, 'ret', 'feed', ex=(-5.5, 0, 0), t=(.35, .8), ext=True)

# ---------------------------------------------------------------- 根部艙殼 (依翼面分成四瓣)
def hub(a0, a1, name, d, cut):
    ex = (-42, -14, 0) if d == -90 else (0, 21 * math.sin(rad(d)), 21 * math.cos(rad(d)))
    b = Builder(); n = max(1, int(round((a1 - a0) / 11)))
    b.panels(11.45, -17.6, 17.6, (a0, a1), nx=9, na=n, mats=('hull_white', 'hull_white', 'hull_white', 'hull_grey'), t=.16, gap=.09, seed=int(a0) + 400)
    b.shell([(-18.2, 10.2), (-17.4, 11.45), (17.4, 11.45), (18.2, 10.2)], .55, (a0, a1), 96, 'hull_grey', 'foil_gold')
    S.add(b, name, 'hub', ex=ex, t=(.25, .7), cut=cut, ext=True)
    b = Builder(); g = np.random.default_rng(int(a0) + 500); m = (a0 + a1) / 2                                 # 殼面細節：觀測窗帶、檢修門、管溝
    for x in (-15.4, 15.4): b.tube(11.74, 11.5, x - .35, x + .35, (a0 + .4, a1 - .4), 96, 'accent')
    if a1 - a0 > 45:
        with b.at(polar(m + 19, 11.62, 5.9)): b.box((8.2, 1.5, .5), (0, 0, .1), 'shipwin', .12)
        with b.at(polar(m - 14, 11.62, -7.8)): b.box((3.4, 3.4, .45), (0, 0, .1), 'frame', .15); b.box((2.5, 1.15, .3), (0, .62, .3), 'hull_white', .08); b.box((2.5, 1.15, .3), (0, -.62, .3), 'hull_white', .08); b.box((3.4, .25, .1), (0, 1.55, .33), 'caution'); b.box((3.4, .25, .1), (0, -1.55, .33), 'caution')
        for k in (0, .5, 1.0): 
            with b.at(polar(m + k * 5 - 2, 11.78, 0)): b.rod((-13.6, 0, 0), (13.6, 0, 0), .13, 7, 'steel')
        b.greeble(11.62, 3, 14, (m - 20, m - 6), 46, (.3, 1.5), (.12, .5), ('hull_grey', 'frame'), int(a0) + 400); S.add(b, name + '_d', 'hub', ex=ex, t=(.25, .7), cut=cut)
    else: S.add(b, name + '_d', 'hub', ex=ex, t=(.25, .7), cut=cut)
hub(10, 42, 'hub0k', 0, False); hub(48, 132, 'hub90', 90, False); hub(138, 222, 'hub180', 180, False); hub(228, 250, 'hub270k', -90, False)
hub(-110, -48, 'hub270c', -90, True); hub(-42, 10, 'hub0c', 0, True)
b = Builder()
for a in WINGS:                                     # 翼根承座
    with b.at(wing(a)):
        for y in (-1, 1): b.box((35.2, .55, 1.5), (0, y * .92, 11.55), 'hull_grey', .12)
        for x in (12.6, -2.0, -17.0): b.box((3.4 if x == -2 else 2.2, 3.1, 1.7), (x, 0, 11.9), 'frame_white', .25)
S.add(b, 'yoke', 'spar', ext=True)
S.collar(-20, ex=(-10, 0, 0), t=(.5, 1)); S.collar(20, ex=(10, 0, 0), t=(.5, 1))

# ================================================================ 內部 (int)
# ---------------------------------------------------------------- 集流管與閥：主管 → 每塊面板
hd = {}
for side, sg in (('A', 1), ('B', -1)):
    b = Builder(); hd[side] = b
    for w in WINGS:
        with b.at(wing(w)):
            for i, (a, c) in enumerate(G.bays()):
                e = (lambda r: G.HA(r)[1] + .02) if side == 'A' else (lambda r: G.HB(r)[0] - .02); k = lambda r: G.SP(r) + sg * (.5 - .22 * (r - 10) / 70); q = .19 - .06 * i / 7
                for y, r0, m, yy in ((.34, a + .9, 'M10_feed', .3), (-.34, c - .9, 'M10_ret', -.5)):
                    b.rod((e(a + .3), y, a + .3), (e(c - .3), y, c - .3), q, 8, m); b.pipe([(k(r0), yy, r0), ((k(r0) + e(r0)) / 2, yy, r0), (e(r0), y, r0)], q * .9, 8, m)
                    x = (k(r0) + e(r0)) / 2 + sg * .1; b.box((.34, .5, .5), (x, y, r0), 'steel', .06); b.box((.2, .26, .3), (x, y * 1.9, r0), 'accent' if m == 'M10_feed' else 'accent_blue', .04)
                for r in np.linspace(a + .8, c - .8, 5): b.box((.24, 1.0, .12), (e(r), 0, r), 'frame')
    S.add(b, 'header' + side, 'header', ex=(sg * 10, 0, 0), t=(.3, .75))

# ---------------------------------------------------------------- 鉸鏈滑座 (實例)
p = Builder(); p.box((.75, .34, .5), (0, 0, 0), 'frame_white', .06); p.box((.5, .8, .22), (.2, 0, 0), 'steel', .05); p.rod((.35, 0, -.42), (.35, 0, .42), .11, 8, 'brass'); p.rod((-.3, .22, 0), (.62, .3, 0), .06, 6, 'steel')
M = []
for w in WINGS:
    for a, c in G.bays():
        for r in np.linspace(a + 1.5, c - 1.5, 3):
            M.append(wing(w) @ T(G.SP(r) + G.SW(r) + .1, G.SD(r) * .55, r)); M.append(wing(w) @ T(G.SP(r) - G.SW(r) - .1, G.SD(r) * .55, r) @ R('y', 180))
            M.append(wing(w) @ T(G.TE(r) + 1.4, 0, r) @ R('y', 180)); M.append(wing(w) @ T(G.FB(r) - .45, 0, r) @ R('y', 180))
S.inst(p, np.array(M), 'hinge', 'hinge')

# ---------------------------------------------------------------- 液滴回收槽 (後緣 C 形溝＋回收罐)
dr = Builder()
for w in WINGS:
    with dr.at(wing(w)):
        for a, c in G.bays():
            for p0, p1 in ((a, (a + c) / 2 - .05), ((a + c) / 2 + .05, c)):
                s = np.array([(.55, .55), (-.25, .75), (-.55, .45), (-.55, -.45), (-.25, -.75), (.55, -.55), (.55, -.42), (-.2, -.6), (-.42, -.36), (-.42, .36), (-.2, .6), (.55, .42)])
                loft(dr, [np.c_[s[:, 0] + G.TE(r) + .1, s[:, 1], np.full(len(s), r)] for r in (p0, p1)], 'hull_dark')
            r = a + .8; dr.sphere(.42, (G.TE(r) - .55, 0, r), 16, 'foil_silver'); dr.rod((G.TE(r) - .5, .3, r), (G.TE(r) + 1.0, .5, r), .08, 6, 'copper')
            dr.pipe([(G.TE(q) - .5, -.38, q) for q in np.linspace(a, c, 4)], .1, 6, 'copper'); dr.box((.12, .3, 1.2), (G.TE(r + 3) - .52, 0, r + 3), 'caution')
S.add(dr, 'droplet', 'droplet', ex=(-25, 0, 0), t=(.1, .5))

# ---------------------------------------------------------------- 感測桿 (實例) 與維修軌道車
p = Builder(); p.rod((0, 0, 0), (0, 1.5, 0), .05, 6, 'frame_white'); p.box((.3, .3, .3), (0, .15, 0), 'tech_dark'); p.sphere(.16, (0, 1.55, 0), 10, 'foil_gold'); p.rod((-.4, 1.1, 0), (.4, 1.1, 0), .03, 5, 'steel'); p.box((.12, .1, .12), (0, 1.75, 0), 'light_red')
M = []
for w in WINGS:
    for k, r in enumerate(RS[1:]):
        for x in (G.SP(r), G.FB(r), G.TE(r) + 1.0):
            for s in (0, 180): M.append(wing(w) @ T(x, (G.SD(r) if x == G.SP(r) else .3) * (1 if s == 0 else -1), r) @ R('x', s))
S.inst(p, np.array(M), 'sensor', 'sensor')

def rover_proto():
    p = Builder(); p.box((1.0, .42, .6), (0, .38, 0), 'paint_yellow', .08); p.box((.5, .3, .5), (.22, .7, 0), 'hull_white', .06); p.box((.34, .16, .52), (.32, .74, 0), 'glass_dark')
    for x in (-.36, .36):
        for z in (-.34, .34): p.box((.26, .26, .1), (x, .16, z), 'frame_dark', .03)
    p.pipe([(-.3, .6, 0), (-.5, 1.1, 0), (-1.0, 1.15, .1), (-1.25, .7, .1)], .06, 6, 'frame_white', bend=.1); p.box((.18, .18, .18), (-1.25, .62, .1), 'accent', .03); p.box((.1, .06, .4), (.52, .6, 0), 'light_white'); return p
M = []
for w, rs in ((45, (24, 61)), (135, (38,)), (225, (30, 52)), (-45, (45, 70))):
    for k, r in enumerate(rs):
        for s in ((1,) if k else (1, -1)): M.append(wing(w) @ T(G.SP(r) + G.SW(r) * .2, s * (G.SD(r) + .08), r) @ R('x', 0 if s > 0 else 180) @ R('y', 0 if k else 180) @ Sc(1.25))
S.inst(rover_proto(), np.array(M), 'rover', 'rover')
b = Builder(); w, i, _ = FLIP                       # 檢修中的面板：軌道龍門＋焊接臂
with b.at(wing(w)):
    a, c = G.bays()[i]; r = a + 3.1; x0, x1 = G.HB(r)[0], G.HB(r)[1]
    for s in (-1, 1): 
        b.beam((x0, s * .55, r - .5), (x1, s * .55, r - .5), .12, .12, 'paint_yellow'); b.beam((x0, s * .55, r + .5), (x1, s * .55, r + .5), .12, .12, 'paint_yellow')
    for x in np.linspace(x0, x1, 9): 
        for s in (-1, 1): b.beam((x, s * .55, r - .5), (x, s * .55, r + .5), .08, .08, 'paint_yellow')
    x = x1 + 3.2; b.box((1.6, .7, 1.5), (x, -.95, r), 'hull_white', .12); b.box((.1, .3, 1.0), (x + .8, -1.0, r), 'light_white'); b.pipe([(x, -1.3, r), (x - .3, -2.0, r + .6), (x - 1.0, -1.7, r + 2.0), (x - 1.1, -.45, r + 2.4)], .09, 7, 'frame_white', bend=.2); b.sphere(.14, (x - 1.1, -.35, r + 2.4), 8, 'light_blue'); b.box((1.2, .9, .9), (x + 2.4, -1.0, r), 'paint_orange', .1)
S.add(b, 'rover_big', 'rover')

# ---------------------------------------------------------------- 根艙骨架、走道
b = Builder()
for x in (-16.6, -8.3, 0, 8.3, 16.6): b.ring_frame(10.85, .7, .9, x, seg=72, mat='frame')
for k in range(24):
    a = k * 15 + 7.5; q = polar(a, 10.55)[:3, 3]; b.beam((-17, q[1], q[2]), (17, q[1], q[2]), .16, .3, 'frame_dark')
for x in (-18.0, 17.6): b.tube(10.2, 3.75, x, x + .4, seg=72, mat='hull_dark')
for x in (-12.6, 12.6):                                # 環形維修平台
    b.tube(10.0, 3.9, x - .07, x + .07, seg=72, mat='tech_dark'); b.torus(4.6, .05, x + .5, seg=48, tube=5, mat='paint_yellow'); b.torus(9.9, .05, x + .5, seg=72, tube=5, mat='paint_yellow')
    for k in range(24): q = polar(k * 15, 9.9, x)[:3, 3]; b.rod(q, q + (.5, 0, 0), .035, 5, 'paint_yellow')
for a in (-100, -8, 82, 172): 
    for k, x in enumerate(np.linspace(-15, 15, 13)):
        with b.at(polar(a, 10.1, x)): b.box((1.1, .12, .08), (0, 0, 0), 'light_white')
S.add(b, 'hubframe', 'hub')

# ---------------------------------------------------------------- 熱交換器 ×4 (對準四片翼)
HR = 7.25; prof = [(-13.7, .7), (-13.4, 1.6), (-12.6, 2.4), (-11.3, 2.85), (11.3, 2.85), (12.6, 2.4), (13.4, 1.6), (13.7, .7)]
def hx_shell(w, a0, a1, ex, cut, name):
    b = Builder()
    with b.at(T(*polar(w, HR)[:3, 3])):
        b.shell(prof, .32, (a0, a1), 48, 'steel', 'ceramic_black')
        for x in (-10.6, -7, -3.5, 0, 3.5, 7, 10.6): b.tube(3.02, 2.8, x - .16, x + .16, (a0, a1), 48, 'frame_dark', .04)
        for x0, x1 in ((-10.2, -7.4), (-3.1, -.4), (3.9, 6.6)): b.tube(2.93, 2.84, x0, x1, (a0, a1), 48, 'foil_gold')
        for q in (a0 + 1.2, a1 - 1.2):
            for x in np.linspace(-10.8, 10.8, 22): b.boxes(polar(np.array([q]), 2.9, x), (.3, .22, .3), 'frame_dark')
    S.add(b, name, 'hx', ex=ex, t=(.55, 1), cut=cut)
for w in WINGS:
    tn = np.array([0, math.cos(rad(w)), -math.sin(rad(w))]) * 5.2
    if w != CUTW: hx_shell(w, w, w + 180, tn, False, f'hxs{w}a'); hx_shell(w, w + 180, w + 360, -tn, False, f'hxs{w}b')
    else: hx_shell(w, 10, 135, tn, False, 'hxs_a'); hx_shell(w, -45, 10, tn, True, 'hxs_ac'); hx_shell(w, 135, 250, -tn, False, 'hxs_b'); hx_shell(w, 250, 315, -tn, True, 'hxs_bc')
b = Builder()
for w in WINGS:
    with b.at(T(*polar(w, HR)[:3, 3])):
        for x in (-10.7, 10.7): b.tube(2.5, 0, x - .18, x + .18, seg=40, mat='steel')
        for k, x in enumerate(np.linspace(-8.4, 8.4, 8)): b.tube(2.46, .0, x - .06, x + .06, (w + (0 if k % 2 else 180) - 118, w + (0 if k % 2 else 180) + 118), 40, 'brass')
        for a in (30, 150, 270): 
            with b.at(R('x', a)): b.rod((-10.6, 0, 2.35), (10.6, 0, 2.35), .08, 6, 'steel')
        b.cyl(.32, -10.6, 10.6, 14, 'M10_gradu')
S.add(b, 'hx_core', 'hx')
p = Builder(); p.lathe([(-10.5, .125), (-7, .125), (-3.5, .125), (0, .125), (3.5, .125), (7, .125), (10.5, .125)], seg=6, mat='M10_gradu')
g = np.array([(i * .46 + (j % 2) * .23, j * .40) for i in range(-6, 7) for j in range(-7, 8)]); d = np.hypot(g[:, 0], g[:, 1]); g = g[(d < 2.3) & (d > .42)]
p2 = Builder(); p2.lathe([(-10.5, .125), (-3.5, .125), (3.5, .125), (10.5, .125)], seg=6, mat='steel'); alt = (np.round(g[:, 1] / .40).astype(int) + np.round(g[:, 0] / .23).astype(int) // 2) % 2 == 0     # 發光 = 反應爐側熱管、鋼色 = 旁通管，交錯排列才看得出管束
for q, k, nm in ((p, alt, 'hx_tubes'), (p2, ~alt, 'hx_tubes2')): S.inst(q, np.concatenate([T(*polar(w, HR)[:3, 3]) @ xf(np.c_[np.zeros(k.sum()), g[k]]) for w in WINGS]), nm, 'hx')
b = Builder()                                         # 進出口管：反應爐側進、頂部通往翼根
for w in WINGS:
    c = polar(w, HR)[:3, 3]
    with b.at(wing(w)):
        b.rod((-19.2, 0, HR), (-13.4, 0, HR), .62, 16, 'M10_feed'); b.pipe([(-19.2, 1.7, HR + .5), (-15.5, 1.7, HR + .5), (-13.6, 1.2, HR), (-12.6, 1.0, HR)], .5, 14, 'M10_ret', bend=1.)
        for x, m in ((G.SP(10.5) - .6, 'M10_feed'), (G.SP(10.5) + .6, 'M10_ret')): b.rod((x, 0, HR + 2.6), (x, 0, 10.9), .48, 14, m); b.rod((x, 0, HR + 2.55), (x, 0, HR + 2.95), .72, 14, 'steel')
        b.rod((-13.9, 0, HR), (-13.5, 0, HR), .95, 16, 'steel')
S.add(b, 'hx_pipe', 'hx')

# ---------------------------------------------------------------- 電磁泵站 (a=±90) 與低溫熱泵 (a=0,180)
def pump():
    b = Builder()
    for x in (-8.6, 0, 8.6):
        b.cyl(.62, x - 3.3, x + 3.3, 20, 'M10_ret')
        for k in range(9): b.tube(1.42 if k % 2 else 1.3, .64, x - 2.05 + k * .46, x - 1.72 + k * .46, seg=28, mat='copper' if k % 2 else 'brass', bevel=.05)
        for s in (-1, 1): b.tube(1.65, .62, x + s * 2.35 - .14, x + s * 2.35 + .14, seg=28, mat='steel', bevel=.05); b.tube(.95, .6, x + s * 3.2 - .1, x + s * 3.2 + .1, seg=20, mat='steel')
        for a in range(0, 360, 60):
            with b.at(R('x', a)): b.rod((x - 2.35, 0, 1.56), (x + 2.35, 0, 1.56), .07, 6, 'steel')
        b.box((4.4, 2.4, .3), (x, 0, -1.75), 'frame', .05); b.box((1.4, 1.0, .7), (x + 1.2, 1.9, -1.2), 'tech', .06); b.box((.9, .9, 1.0), (x - 1.2, 1.9, -1.1), 'tech', .06)
    for x in (-4.3, 4.3):
        b.sphere(.95, (x, 0, 1.0), 28, 'foil_silver'); b.rod((x, 0, -.1), (x, 0, .4), .22, 10, 'steel'); b.torus(.62, .09, x, seg=20, tube=8, mat='steel')
        with b.at(T(x, 0, 1.0)): b.torus(.97, .05, 0, seg=28, tube=6, mat='frame_dark')
    b.box((25.5, .5, .08), (0, -2.0, -1.4), 'tech_dark'); b.railing([(-12.6, -2.25, -1.4), (12.6, -2.25, -1.4)], .45, 1.0, 'paint_yellow', .03); return b
def hpump():
    b = Builder()
    for x in (-9.3, -3.1, 3.1, 9.3):
        b.cyl(1.15, x - 1.9, x + .6, 26, 'hull_white', .15); b.cyl(.8, x + .6, x + 1.8, 22, 'accent_blue', .1); b.tube(1.25, 1.0, x - 1.1, x - .8, seg=26, mat='steel'); b.tube(1.25, 1.0, x - .1, x + .2, seg=26, mat='steel')
        b.box((2.8, 1.5, 1.2), (x - .2, 2.3, -.8), 'radiator_cold', .06); b.pipe([(x - 1.2, .8, .5), (x - 1.2, 2.2, .7), (x - 1.2, 2.3, -.2)], .16, 8, 'foil_silver', bend=.4); b.pipe([(x + 1.6, 0, 0), (x + 2.4, 0, 0), (x + 2.4, -1.6, 0)], .2, 8, 'steel', bend=.4); b.box((3.9, 2.6, .25), (x, 0, -1.4), 'frame', .05)
    for y, m in ((-1.6, 'steel'), (-2.2, 'accent_blue')): b.rod((-13, y, 0), (17.2, y, 0), .24, 10, m)
    b.rod((-13, 2.3, .6), (17.2, 2.3, .6), .24, 10, 'steel'); return b
P1, P2 = pump(), hpump()
for a, pr, n in ((90, P1, 'pump'), (-90, P1, 'pump'), (0, P2, 'coldloop'), (180, P2, 'coldloop')):
    b = Builder(); b.merge(pr, polar(a, 7.7 if n == 'pump' else 8.2)); S.add(b, f'{n}{a}', n, ex=(0, 9 * math.sin(rad(a)), 9 * math.cos(rad(a))), t=(.5, .95))
b = Builder()                                         # 低溫管沿前副樑上翼
for w in WINGS:
    with b.at(wing(w)):
        for s, m in ((-1, 'steel'), (1, 'accent_blue')):
            b.pipe([(17.3, s * 3.0, 8.6), (17.3, s * .9, 10.6), (G.FB(13) + .2, s * .28, 13)] + [(G.FB(r) + .2, s * .28, r) for r in np.linspace(16, G.R1 - 1, 9)], .13, 7, m)
            for i, (a, c) in enumerate(G.bays()): r = a + 1.2 if s > 0 else c - 1.2; b.rod((G.FB(r) + .2, s * .28, r), (G.CO(r)[1] + .1, s * .1, r), .09, 6, m)
S.add(b, 'coldpipe', 'coldloop')

# ---------------------------------------------------------------- 翼根控制站 (有人)
b = Builder()
with b.at(polar(-101, 9.0, 12.0)):
    b.box((6.4, 2.3, 1.5), (0, 0, 0), 'shipwin', .12); b.box((6.7, 2.6, .18), (0, 0, .84), 'hull_white', .05); b.box((6.7, 2.6, .18), (0, 0, -.84), 'hull_white', .05); b.box((1.2, 1.2, .6), (-2, 0, 1.2), 'tech', .06); b.box((1.6, 1.0, .5), (1.4, .2, 1.15), 'hull_grey', .06)
    for x in (-3.6, 3.6): b.cyl(.5, x - .5, x + .5, 14, 'hull_grey', .05)
S.add(b, 'control', 'hub', ex=(6, 9 * math.sin(rad(-101)), 9 * math.cos(rad(-101))), t=(.5, .95))
S.spine(-20, 20, ext=False)

S.light((0, -6, 14), '#ffb070', 1, 26); S.light((6, -9, -3), '#ffe6cc', .5, 20)
S.view('hero', target=(-3, 0, 0), dist=400, az=-58, el=17)
S.view('cut', target=(-1, -4, 3), dist=92, az=-70, el=10, cut=True)
S.view('ex', target=(0, 0, 0), dist=450, az=-58, el=17, explode=1)
S.view('in1', target=(3, -8, 3), dist=36, az=-72, el=8, cut=True)
S.view('in2', target=(-4, -34, -34), dist=46, az=-75, el=30, cut=True)
S.view('wing', target=(-6, -34, -34), dist=95, az=-82, el=38)
S.view('side', target=(0, 0, 0), dist=440, az=-90, el=0)
S.view('back', target=(-3, 0, 0), dist=430, az=-140, el=25)
