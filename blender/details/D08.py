"""D08 熔煉／列印產線 — 約 54 m 的試製線剖面。1 單位 = 1 m，流程由左 (-X) 到右 (+X)：
廢鋼進料 → 電弧爐 → 鋼水包 → 連鑄 → 切坯 → 金屬 3D 列印 → 檢測。鏡頭在 -Y 側。"""
import math
import numpy as np
import shiplib as S
from shiplib import *
import kit_c as K
from kit_c import wall, robot_arm, yprism, xprism

RNG = np.random.default_rng(21)
S.MATS['D08_brick'] = {**S.MATS['hull_warm'], 'color': '#a8704f', 'tile': 2.2, 'metal': 0, 'rough': 1.1}
S.MATS['D08_brick2'] = {**S.MATS['hull_warm'], 'color': '#d2b58c', 'tile': 1.6, 'metal': 0, 'rough': 1.1}
S.MATS['D08_melt'] = {**S.MATS['molten'], 'estr': 2.6, 'tile': 3}
S.MATS['D08_hot'] = dict(color='#2a0e06', rough=1, metal=0, tex=None, tile=4, emissive='#ff5a12', estr=2.6)
S.MATS['D08_warm'] = dict(color='#3c1c12', rough=.9, metal=.2, tex=None, tile=4, emissive='#ff3c0c', estr=.9)
S.MATS['D08_dull'] = dict(color='#4a3a34', rough=.85, metal=.5, tex=None, tile=4, emissive='#ff3208', estr=.16)
S.MATS['D08_print'] = {**S.MATS['paint_grey'], 'color': '#bfb6a6', 'metal': .55, 'rough': .8, 'tile': 2.5}
BR, BR2, ML, HOT, WARM, DULL, PRT = ('D08_' + k for k in ('brick', 'brick2', 'melt', 'hot', 'warm', 'dull', 'print'))
SL = R('y', -90)                           # 旋轉體直立：局部 X → +Z；a=-90 朝鏡頭
AK, AC = (-28, 208), (-152, -28)           # 爐體保留 / 可拆的角度
RM = {'hull_dark': 'frame_dark', 'paint_dark': 'frame_dark', 'accent': 'paint_orange', 'light_white': 'light_warm', 'hair': 'frame_dark', 'rubber': 'frame_dark', 'light_green': 'light_blue'}
def add(b, name, part, m=None, **k): return S.add(K.remap(b, {**RM, **(m or {})}), name, part, **k)
def person(b, x, y, z=0, r=0, pose='stand', top='paint_orange', bot='fabric_grey', helmet='paint_yellow', h=1.72):
    S.person(b, (x, y, z), r, pose, top, bot, h)
    if helmet: s = h / 1.7; hip = .46 if pose == 'sit' else .88; b.sphere(.135 * s, (x, y, z + (hip + .52 + .27) * s), 12, helmet, squash=.8)
def arm_to(b, base, tip, h, mats=('accent', 'frame_dark'), tool=HOT, seg=14):
    """機械臂：末端噴頭朝下停在 tip"""
    base, tip = np.array(base, float), np.array(tip, float); d = tip - base; yaw = math.degrees(math.atan2(d[1], d[0])); r = math.hypot(d[0], d[1]); z = d[2] + .21 * h - .22 * h; L1, L2 = .46 * h, .40 * h; D = min(math.hypot(r, z), (L1 + L2) * .999)
    c = (D * D + L1 * L1 - L2 * L2) / (2 * D * L1); a0 = math.atan2(r, z); p1 = a0 - math.acos(max(-1, min(1, c))); el = np.array([L1 * math.sin(p1), L1 * math.cos(p1)]); p2 = math.atan2(r - el[0], z - el[1]); robot_arm(b, base, h, yaw, (math.degrees(p1), math.degrees(p2 - p1), 180 - math.degrees(p2)), mats, seg, tool)

X0, X1, YF, YB = -27.5, 27.5, -11, 12
# ================================================================ 廠房
b = Builder(); b.box((X1 - X0, YB - YF, .4), (0, (YB + YF) / 2, -.2), 'floor'); b.box((X1 - X0, YB - YF, .5), (0, (YB + YF) / 2, -2.0), 'frame_dark'); b.boxes(xf([(x, (YB + YF) / 2, -1.75) for x in np.arange(X0 + .3, X1, 3.43)]), (.35, YB - YF - .1, 1.36), 'frame')
for y, z, r, m in ((-10.3, -.8, .22, 'copper'), (-9.7, -.75, .28, 'foil_silver'), (-9.1, -.85, .18, 'steel'), (-10.2, -1.4, .14, 'paint_blue')): b.pipe([(X0 + .1, y, z), (X1 - .1, y, z)], r, 9, m)
for y in (-7.2, 6.9): b.box((X1 - X0 - 1, .14, .02), (0, y, .01), 'paint_yellow')
b.box((X1 - X0, .6, .02), (0, YF + .45, .01), 'caution'); b.boxes(xf([(x, y, 0) for x in np.arange(-26, 27, 4) for y in (-9.4, 7.6)]), (.3, .3, .03), 'steel')
for y in (-1.0, 1.0): b.box((9.4, .1, .06), (-5.4, y, .03), 'steel')
S.add(K.remap(b, {**RM, 'frame': 'frame_dark', 'foil_silver': 'steel'}), 'floor', 'bay', ex=(0, 0, -7), t=(.1, .6))
b = Builder(); WH = 15.5; b.box((X1 - X0, .5, WH), (0, YB + .25, WH / 2), 'hull_dark')
with b.at(T(0, YB, 0) @ K.XZ):
    wall(b, (X0 + .1, .3, X1 - .1, WH - .1), [(-21.5, 0, -17.5, 4.6)], 1.8, 4.6, .16, .06, ('paint_white', 'paint_white', 'paint_white', 'paint_grey'), 5, .03)
    for i in range(4): b.box((3.9, 1.0, .12), (-19.5, .65 + i * 1.1, .05), 'accent', .03)
    b.box((4.4, .25, .3), (-19.5, 4.75, .1), 'caution'); [b.box((.25, 4.7, .3), (-19.5 + s * 2.1, 2.35, .1), 'caution') for s in (-1, 1)]
    for x in np.arange(-24, 26, 6.0): b.box((3.0, .25, .12), (x, 13.9, .2), 'light_white')
    with b.at(T(21.6, 6.9, .16)): K.digits(b, '08', 2.4, 'accent', .06)
for x in np.arange(-27, 27.5, 9.0): b.box((.7, .7, WH), (x, YB - .45, WH / 2), 'frame', .05)
b.box((X1 - X0, .5, .9), (0, YB - .95, 12.2), 'frame', .05); b.box((X1 - X0, .16, .14), (0, YB - 1.1, 12.72), 'steel')
for z, r, m in ((10.7, .22, 'copper'), (10.1, .16, 'steel')): b.pipe([(X0 + .2, YB - .5, z), (X1 - .2, YB - .5, z)], r, 9, m)
for x in (-24.5, -22.6): b.box((1.5, .7, 2.2), (x, YB - .6, 1.1), 'tech', .04); b.box((.8, .05, .45), (x, YB - .97, 1.6), 'screen')
S.add(K.remap(b, {**RM, 'frame': 'frame_dark', 'tech': 'frame_dark'}), 'wall', 'bay', ex=(0, 13, 0), t=(0, .5))

# ================================================================ 廢鋼進料
b = Builder(); r = np.random.default_rng(4)
for y, h in ((3.2, 1.0), (10.2, 2.4)): b.box((7.6, .3, h), (-23.2, y, h / 2), 'concrete_dark', .04)
b.box((.3, 7.2, 2.2), (-27.0, 6.7, 1.1), 'concrete_dark', .04)
n = 420; u = r.normal(0, 1, (n, 2)) * (1.35, 1.35); hh = np.maximum(.05, 2.5 - .3 * (u ** 2).sum(1)) * r.uniform(.2, 1, n); mats = np.array([T(-23.5 + a, 6.7 + c, z) @ R('z', r.uniform(0, 360)) @ R('x', r.uniform(-50, 50)) @ R('y', r.uniform(-50, 50)) for (a, c), z in zip(np.clip(u, -3.1, 3.1), hh)]); sz = np.exp(r.uniform(math.log(.12), math.log(.95), (n, 3))); sz[:, 2] *= .35; kk = r.integers(0, 4, n)
for i, m in enumerate(('steel', 'frame', 'copper', 'hull_warm')): b.boxes(mats[kk == i], sz[kk == i], m, base=False)
P0, P1 = np.array([-22.6, 1.0, 1.0]), np.array([-15.9, .9, 5.7])   # 斜坡輸送帶
b.beam(P0, P1, 1.7, .25, 'frame_dark'); b.beam(P0 + (0, 0, .2), P1 + (0, 0, .2), 1.3, .08, 'rubber'); [b.beam(P0 + (0, s * .8, .35), P1 + (0, s * .8, .35), .1, .4, 'paint_yellow') for s in (-1, 1)]
for t in (.3, .62, .93): q = P0 + (P1 - P0) * t; [b.beam((q[0], q[1] + s * .75, 0), (q[0], q[1] + s * .75, q[2] - .1), .16, .16, 'frame') for s in (-1, 1)]
m2 = [T(*(P0 + (P1 - P0) * t + (0, r.uniform(-.4, .4), .45))) @ R('z', r.uniform(0, 360)) @ R('x', r.uniform(-30, 30)) for t in np.linspace(.03, .97, 40)]; b.boxes(np.array(m2), np.c_[r.uniform(.2, .6, (40, 2)), r.uniform(.08, .3, 40)], 'steel', base=False)
b.prism([(-23.7, .1), (-21.7, .1), (-21.7, 1.9), (-23.7, 1.9)], .9, 'hull_grey', 0, .7)
with b.at(T(-21.4, -4.4, 0)):                             # 抓斗／進料桶
    b.box((3.6, 3.0, .35), (0, 0, .5), 'frame_dark', .06); [b.box((.5, .3, .5), (x, y, .25), 'rubber', .08) for x in (-1.3, 1.3) for y in (-1.1, 1.1)]
    with b.at(T(0, 0, .75), SL): b.lathe([(0, .5), (.7, 1.25), (2.3, 1.45), (2.3, 1.36), (.75, 1.17), (.1, .4)], seg=28, mat='paint_yellow', closed=True); b.tube(1.56, 1.42, 1.7, 1.95, seg=28, mat='frame_dark')
    m3 = [T(r.uniform(-.8, .8), r.uniform(-.8, .8), 2.55 + r.uniform(0, .6)) @ R('z', r.uniform(0, 360)) @ R('x', r.uniform(-50, 50)) for _ in range(46)]; b.boxes(np.array(m3), np.c_[r.uniform(.2, .8, (46, 2)), r.uniform(.08, .25, 46)], 'frame', base=False)
add(b, 'scrap', 'scrap', {'hull_grey': 'frame'}, ex=(-7, 0, 0), t=(.3, .8))

# ================================================================ 電弧爐
FC = T(-11.6, 0, 0)
OUT = [(1.0, 0.), (1.0, 1.9), (1.45, 3.0), (2.3, 3.7), (4.9, 3.75)]; MID = [(4.9, 3.6), (2.35, 3.55), (1.6, 2.9), (1.18, 1.85), (1.18, 0.)]
INN = [(4.85, 3.05), (3.0, 3.0), (2.45, 2.55), (2.05, 1.5), (1.95, 0.)]; BED = [(1.2, 0.), (1.2, 1.84), (1.62, 2.88), (2.37, 3.53), (4.85, 3.58)]
MS = 3.55                                   # 鋼液面高度
rI = lambda h: float(np.interp(h, [1.95, 2.05, 2.45, 3.0, 4.85], [0, 1.5, 2.55, 3.0, 3.05]))
def vessel(b, a):
    b.lathe(OUT + MID, a, 64, 'hull_dark', closed=True)
    for h, rr in ((2.35, 3.95), (3.5, 3.95), (4.75, 4.0)): b.tube(rr, 3.6, h, h + .22, a, 64, 'frame')
MB = [(4.85, 3.36), (2.72, 3.31), (2.1, 2.74), (1.66, 1.68), (1.58, 0.)]
def brick(b, a): b.lathe(BED + MB, a, 64, BR2, closed=True); b.lathe(MB[::-1] + INN, a, 64, BR, closed=True)
def bricktop(b, a):                          # 爐壁水冷板
    for h in np.arange(3.75, 4.8, .26): b.torus(3.02, .1, h, a, 64, 6, 'copper')
b = Builder()
with b.at(FC, SL): vessel(b, AK)
with b.at(FC):
    for s in (-1, 1):                         # 傾動搖架與油壓缸
        yprism(b, [(-2.9, .55), (-2.0, .28), (0, .16), (2.0, .28), (2.9, .55), (2.9, 1.5), (1.6, 1.25), (-1.6, 1.25), (-2.9, 1.5)], s * 2.1 - .16, s * 2.1 + .16, 'accent'); b.box((6.6, .7, .2), (0, s * 2.1, .1), 'frame'); b.rod((-3.6, s * 2.1, .3), (-3.3, s * 2.1, 2.2), .16, 12, 'steel'); b.rod((-3.6, s * 2.1, .2), (-3.45, s * 2.1, 1.3), .24, 12, 'paint_yellow')
    b.box((1.7, 1.0, .5), (4.3, 0, 3.45), 'hull_dark', .06); b.box((1.9, .62, .12), (4.5, 0, 3.72), HOT); b.box((1.9, .16, .4), (4.5, .42, 3.75), 'frame_dark'); b.box((1.9, .16, .4), (4.5, -.42, 3.75), 'frame_dark')
with b.at(FC, SL):
    for rr, h in ((.8, .72), (1.3, .72), (1.8, .76)): b.torus(rr, .13, h, (0, 360), 40, 8, 'copper')        # 爐底電磁線圈
add(b, 'vessel', 'vessel', {'frame': 'frame_dark'}, ex=(0, 0, -1.2), t=(.35, .8))
b = Builder()
with b.at(FC, SL): brick(b, AK); bricktop(b, AK)
add(b, 'brick', 'brick', ex=(0, 6.2, 1.2), t=(.35, .8))
b = Builder()
with b.at(FC, SL): vessel(b, AC)
add(b, 'vessel_cut', 'vessel', {'frame': 'frame_dark'}, ex=(0, -7, -1.2), t=(.2, .6), cut=True)
b = Builder()
with b.at(FC, SL): brick(b, AC); bricktop(b, AC)
add(b, 'brick_cut', 'brick', ex=(0, -3.4, 1.2), t=(.2, .6), cut=True)
# 熔池：鋼液 + 爐渣 + 電弧
PB = [(1.97, 0.), (2.07, 1.48), (2.47, 2.53), (3.02, 2.98), (MS - .14, 2.99)]
EL = [(.95 * math.cos(rad(g)), .95 * math.sin(rad(g)) + .15) for g in (90, 210, 330)]
b = Builder()
with b.at(FC, SL): b.lathe(PB + [(MS - .14, 0)], AK, 56, ML, closed=True); b.tube(3.0, .02, MS - .13, MS, AK, 56, DULL)
with b.at(FC):
    for x, y in EL:
        with b.at(T(x, y, MS), SL): b.cyl(.55, .005, .02, 18, HOT); b.lathe([(0, .3), (.16, .17), (.38, .2)], seg=12, mat='plasma_core')
S.add(b, 'melt', 'melt', ex=(0, 0, 4.4), t=(.4, .85))
b = Builder()
with b.at(FC, SL): b.lathe(PB + [(MS - .14, 0)], AC, 40, ML, closed=True); b.tube(3.0, .02, MS - .13, MS, AC, 40, DULL)
S.add(b, 'melt_cut', 'melt', ex=(0, 0, 4.4), t=(.4, .85), cut=True)

def roof(b, a): b.lathe([(5.0, 3.9), (5.3, 3.95), (5.75, 2.9), (6.0, 1.6), (6.0, 0.), (5.7, 0.), (5.7, 1.55), (5.45, 2.75), (5.05, 3.55)], a, 56, 'steel', closed=True); [b.torus(rr, .09, h, a, 56, 6, 'copper') for rr, h in ((3.4, 5.62), (2.7, 5.9), (2.0, 6.04))]
b = Builder()
with b.at(FC, SL): roof(b, AK)
with b.at(FC):
    for i, (x, y) in enumerate(EL):          # 三支石墨電極、夾持臂、升降柱
        b.rod((x, y, MS + .36), (x, y, 9.4), .3, 18, 'carbon'); [b.rod((x, y, z), (x, y, z + .05), .31, 18, 'steel') for z in (6.6, 8.9)]
        with b.at(T(x, y, 0), SL): b.tube(.55, .33, 5.9, 6.3, seg=20, mat='hull_grey'); b.tube(.5, .3, 8.0, 8.5, seg=18, mat='copper', bevel=.04)
        mx = (i - 1) * 1.25; b.beam((x, y + .4, 8.25), (mx, 5.4, 8.25), .34, .4, 'accent', .05); b.beam((x, y + .4, 8.55), (mx, 5.4, 8.55), .14, .1, 'copper'); b.box((.42, .42, 8.6), (mx, 5.5, 4.4), 'frame', .04); b.rod((mx, 5.5, 8.6), (mx, 5.5, 9.4), .1, 8, 'steel')
        b.pipe([(mx, 5.75, 8.5), (mx, 6.6, 8.3), (mx, 7.4, 6.4), (mx, 8.6, 5.6), (mx, 11.4, 5.6)], .13, 8, 'copper', bend=.9)
add(b, 'roof', 'electrode', {'frame': 'frame_dark'}, ex=(0, 0, 7.6), t=(.25, .75))
b = Builder()
with b.at(FC, SL): roof(b, AC)
add(b, 'roof_cut', 'electrode', ex=(0, -3, 7.6), t=(.25, .75), cut=True)
b = Builder()                               # 操作平台、變壓器室
with b.at(FC, SL): b.tube(5.9, 4.25, 2.9, 3.05, (-12, 205), 48, 'steel'); b.tube(5.95, 5.85, 2.8, 3.1, (-12, 205), 48, 'paint_yellow')
with b.at(FC):
    P = [(-5.85 * math.cos(rad(g)), 5.85 * math.sin(rad(g)), 3.05) for g in np.linspace(-12, 160, 15)]; b.railing(P, 1.05, 2.2, 'paint_yellow', .028)
    for g in (-8, 25, 60, 95, 130, 165, 200): p = (-5.5 * math.cos(rad(g)), 5.5 * math.sin(rad(g))); b.rod((*p, 0), (*p, 2.9), .13, 10, 'frame_dark')
    for i in range(12): b.box((1.1, .3, .05), (-6.9 + 0, -1.6 - .0 + i * -.27 + .6, 3.0 - .25 * (i + 1)), 'steel')
    b.beam((-7.5, -1.0, 2.9), (-7.5, -4.4, .1), .06, .3, 'paint_yellow'); b.beam((-6.3, -1.0, 2.9), (-6.3, -4.4, .1), .06, .3, 'paint_yellow'); b.box((1.6, 1.6, .12), (-6.6, -.4, 2.96), 'steel')
b.box((6.6, 3.0, 4.4), (-11.6, 10.2, 2.2), 'hull_grey', .08); b.boxes(xf([(x, 8.66, .6) for x in np.arange(-14.2, -9, .42)]), (.2, .08, 2.6), 'frame_dark'); b.box((1.4, .08, .5), (-9.6, 8.66, 3.6), 'screen'); b.box((6.0, 1.6, 1.0), (-11.6, 10.4, 4.9), 'tech', .06)
person(b, -8.0, 3.9, 3.05, 150, 'work', 'fabric_white', 'fabric_white'); person(b, -14.9, 4.3, 3.05, -140, 'stand', 'fabric_white', 'fabric_white')
add(b, 'platform', 'electrode', {'fabric_white': 'paint_white', 'tech': 'frame_dark'}, ex=(0, 4.5, -1.2), t=(.35, .8))
b = Builder()                               # 排煙集塵
b.pipe([(-13.6, .9, 5.7), (-13.6, .9, 7.4), (-14.4, 3.0, 8.6), (-14.4, 9.6, 9.0), (-14.4, 10.2, 9.0), (2, 10.2, 9.0), (3.4, 10.2, 9.0)], .62, 18, 'foil_silver', bend=1.4, bn=8)
for p in ((-14.4, 5.0, 8.72), (-14.4, 7.4, 8.86)): b.beam(p, np.array(p) + (0, .25, .02), 1.42, 1.42, 'frame_dark', .1)
for x in (-11, -7, -3, 1): b.box((.25, 1.45, 1.45), (x, 10.2, 9.0), 'frame_dark', .08); b.box((.16, .16, 1.6), (x, 10.9, 10.3), 'frame_dark')
with b.at(T(-13.6, .9, 5.6), SL): b.tube(.95, .55, 0, .4, seg=24, mat='hull_grey', bevel=.05)
b.box((3.0, 2.4, 3.4), (4.8, 10.4, 9.4), 'hull_grey', .1); b.boxes(xf([(4.8 + u, 9.16, 8.2) for u in (-1.0, -.35, .3, .95)]), (.45, .08, 2.4), 'frame_dark'); b.box((3.2, .1, .3), (4.8, 9.15, 7.85), 'accent')
add(b, 'offgas', 'gas', ex=(0, 5, 8), t=(.2, .7))

# ================================================================ 鋼水包
def ladle(b, x, y, z, cut=False, fill=True, hook=False):
    a = AK if cut else (0, 360)
    with b.at(T(x, y, z), SL):
        b.lathe([(0, 0.), (0, 1.05), (.2, 1.15), (2.5, 1.32), (2.5, 1.2), (.3, 1.04), (.16, .95), (.16, 0.)], a, 36, 'hull_dark', closed=True); b.lathe([(.17, 0.), (.17, .94), (.31, 1.03), (2.45, 1.19), (2.45, .98), (.5, .84), (.42, .7), (.42, 0.)], a, 36, BR, closed=True); [b.tube(1.4, 1.2, h, h + .16, a, 36, 'frame') for h in (.8, 1.75)]
        if fill: b.lathe([(.44, 0.), (.44, .7), (.52, .83), (2.0, .94), (2.0, 0.)], a, 32, ML, closed=True)
    for s in (-1, 1): b.rod((x + s * 1.25, y, z + 1.95), (x + s * 1.75, y, z + 1.95), .16, 12, 'steel')
b = Builder(); ladle(b, -5.9, 0, 1.0); b.box((3.4, 2.6, .4), (-5.9, 0, .72), 'paint_yellow', .06); [b.rod((-5.9 + s * 1.2, y - .15, .32), (-5.9 + s * 1.2, y + .15, .32), .3, 16, 'steel') for s in (-1, 1) for y in (-1, 1)]
b.pipe([(-6.35, 0, 3.72), (-6.0, 0, 3.62), (-5.9, 0, 3.3), (-5.9, 0, 2.95)], .13, 10, HOT); b.box((.5, .5, .9), (-4.55, -1.0, 1.3), 'tech', .04)
add(b, 'ladle_car', 'ladle', {'frame': 'frame_dark', 'tech': 'frame_dark'}, ex=(0, -6, 0), t=(.3, .8))
LX, LZ = -.9, 8.55
b = Builder(); ladle(b, LX, 0, LZ, True)
with b.at(T(LX, 0, LZ), SL): b.cyl(.16, -.62, 0, 12, BR2)
add(b, 'ladle_hang', 'ladle', {'frame': 'frame_dark', BR2: BR}, ex=(0, 0, 6.4), t=(.25, .75))

# ================================================================ 橋式吊車 (無重力，吊具用剛性伸縮柱而非鋼索)
b = Builder(); Y = 'paint_yellow'; ZT = 13.6
for s in (-1, 1): b.box((.7, 20.6, 1.0), (LX + s * 1.5, .5, ZT), Y, .06); b.box((.16, 20.4, .1), (LX + s * 1.5, .5, ZT + .55), 'steel'); b.boxes(xf([(LX + s * 1.87, y, ZT) for y in np.arange(-9, 10.5, 1.5)]), (.05, .1, .9), Y)
for y in (-10.1, 10.95): b.box((4.8, .8, .8), (LX, y, ZT - .3), 'frame_dark', .06); [b.rod((LX + u, y - .12, ZT - .72), (LX + u, y + .12, ZT - .72), .26, 14, 'steel') for u in (-1.9, 1.9)]
b.railing([(LX + 1.95, 9.8, ZT + .5), (LX + 1.95, -9.4, ZT + .5)], .95, 1.9, Y, .025)
b.box((3.9, 2.4, .6), (LX, 0, ZT + .9), 'hull_grey', .06); b.rod((LX - 1.4, -.75, ZT + 1.55), (LX + .4, -.75, ZT + 1.55), .36, 18, 'steel'); b.box((1.0, .9, .9), (LX + 1.2, .75, ZT + 1.6), 'accent', .06); b.box((.7, .8, .7), (LX - 1.3, .75, ZT + 1.5), 'tech', .04)
b.box((.95, .95, 1.6), (LX, 0, ZT + .4), 'frame_dark', .05); b.box((.7, .7, 1.4), (LX, 0, 12.8), 'steel', .04); b.box((.5, .5, .7), (LX, 0, 12.3), Y, .04)
b.box((3.8, .6, .55), (LX, 0, 11.95), 'accent', .06)
for s in (-1, 1): b.box((.2, .34, 1.4), (LX + s * 1.62, 0, 11.1), 'steel', .03); b.rod((LX + s * 1.62, -.25, 11.75), (LX + s * 1.62, .25, 11.75), .17, 12, 'steel')
b.box((1.5, 1.6, 1.7), (LX + 2.9, 7.6, 12.2), 'hull_white', .08); b.box((1.52, 1.3, .8), (LX + 2.9, 7.58, 12.3), 'glass_dark'); b.box((1.2, .05, .7), (LX + 2.9, 6.78, 12.3), 'glass_dark')
add(b, 'crane', 'ladle', {'tech': 'frame_dark'}, ex=(0, 0, 10.5), t=(.15, .65))
b = Builder()                               # 屋頂樑與前側吊車軌道：剖面時拿掉
b.box((X1 - X0, .5, .9), (0, -10.1, 12.2), 'frame', .05); b.box((X1 - X0, .16, .14), (0, -10.1, 12.72), 'steel')
for x in np.arange(-27, 27.5, 9.0): b.box((.5, YB - YF, .9), (x, (YB + YF) / 2, 16.0), 'frame', .05); b.box((.36, .36, 3.0), (x, -10.1, 14.1), 'frame'); b.beam((x, -7.4, 15.6), (x, -9.9, 12.7), .26, .26, 'frame')
for y in (-6.5, -1., 4.5): b.box((X1 - X0, .3, .4), (0, y, 16.6), 'frame'); b.boxes(xf([(x, y, 16.25) for x in np.arange(-22.5, 23, 9)]), (4.5, .34, .14), 'light_white')
add(b, 'roof_beams', 'bay', {'frame': 'frame_dark'}, ex=(0, 0, 16.5), t=(0, .5), cut=True)

# ================================================================ 連鑄機
b = Builder(); MX, RA, ZE = -.9, 4.3, 1.15           # 結晶器 x、弧半徑、出坯高度
b.box((6.4, 6.6, .16), (MX, .3, 6.0), 'steel'); b.box((6.5, .14, .3), (MX, -3.0, 5.98), 'paint_yellow'); b.railing([(MX + 3.1, 3.5, 6.08), (MX - 3.1, 3.5, 6.08), (MX - 3.1, -2.9, 6.08)], 1.05, 1.2, 'paint_yellow', .028); b.railing([(MX + 3.1, 3.5, 6.08), (MX + 3.1, 1.4, 6.08)], 1.05, 1.2, 'paint_yellow', .028)
for x in (-2.9, 2.9):
    for y in (-2.8, 3.4): b.box((.34, .34, 5.95), (MX + x, y, 2.97), 'frame_dark', .03) if not (x > 0 and y < 0) else b.box((.34, .34, 5.95), (MX + x, y, 2.97), 'frame_dark', .03)
yprism(b, [(MX - 2.1, 6.75), (MX + 2.1, 6.75), (MX + 2.3, 7.75), (MX - 2.3, 7.75)], .8, .62, 'hull_grey'); b.box((.18, 1.5, 1.0), (MX - 2.2, .0, 7.25), 'hull_grey'); b.box((.18, 1.5, 1.0), (MX + 2.2, .0, 7.25), 'hull_grey'); b.box((4.3, 1.5, .16), (MX, 0, 6.75), 'hull_grey'); b.box((4.1, 1.3, .22), (MX, .0, 6.93), BR); b.box((4.1, 1.24, .5), (MX, 0, 7.28), ML)     # 中間包 (前壁剖開)
for x in (-1.8, 1.8): b.box((.3, 1.7, .62), (MX + x, 0, 6.38), 'accent', .03)
b.rod((MX, 0, 6.75), (MX, 0, 5.75), .13, 12, BR2)
for s in (-1, 1): b.box((.22, 1.9, 1.1), (MX + s * .32, 0, 5.75), 'copper', .02); b.box((.2, 2.1, .9), (MX + s * .55, 0, 5.72), 'frame', .03)
def strand(b, u0, u1, n, mat, w=1.5, t=.36, core=None):
    """鑄流：先直下再走圓弧到水平；u = 弧長"""
    L0 = 5.3 - (ZE + RA); P = []
    for u in np.linspace(u0, u1, n + 1):
        if u < L0: P.append((MX, 5.3 - u, 0.))
        elif u < L0 + RA * math.pi / 2: a = (u - L0) / RA; P.append((MX + RA * (1 - math.cos(a)), ZE + RA * (1 - math.sin(a)), a))
        else: P.append((MX + RA + u - L0 - RA * math.pi / 2, ZE, math.pi / 2))
    P = np.array(P); nx, nz = np.cos(P[:, 2]), np.sin(P[:, 2]); V = []
    for sy in (-1, 1):
        for sn in (-1, 1): V.append(np.c_[P[:, 0] + nx * sn * t / 2, np.full(n + 1, sy * w / 2), P[:, 1] + nz * sn * t / 2])
    V = np.concatenate(V); m = n + 1; k = np.arange(n); f = lambda a, c: np.stack([a * m + k, a * m + k + 1, c * m + k + 1, c * m + k], 1); b.mesh(V, [np.concatenate([f(0, 1), f(1, 3), f(3, 2), f(2, 0)]), np.array([[0, m, 3 * m, 2 * m], [n, 2 * m + n, 3 * m + n, m + n]])], mat, False); return P
L0 = max(0, 5.3 - (ZE + RA)); LA = L0 + RA * math.pi / 2
strand(b, 0, LA * .5, 10, HOT); strand(b, LA * .5, LA + 1.6, 12, WARM); strand(b, LA + 1.6, LA + 3.4, 4, DULL)
for u in np.arange(.25, LA, .5):             # 夾送輥
    a = max(0, (u - L0) / RA); c = np.array([MX + RA * (1 - math.cos(a)), ZE + RA * (1 - math.sin(a))]) if u > L0 else np.array([MX, 5.3 - u])
    for s in (-1, 1): p = c + np.array([math.cos(a), math.sin(a)]) * s * .33; b.rod((p[0], -.95, p[1]), (p[0], .95, p[1]), .135, 12, 'steel')
for y in (1.02,):                            # 扇形段側板 (近側拿掉)
    A_ = np.linspace(0, math.pi / 2, 13); o = [(MX + RA - (RA + .62) * math.cos(a), ZE + RA - (RA + .62) * math.sin(a)) for a in A_]; i_ = [(MX + RA - (RA - .62) * math.cos(a), ZE + RA - (RA - .62) * math.sin(a)) for a in A_]; yprism(b, o + i_[::-1], y, y + .14, 'hull_grey')
for a in (.35, .8, 1.2): p = (MX + RA - (RA + .6) * math.cos(a), ZE + RA - (RA + .6) * math.sin(a)); b.beam((p[0], 1.1, p[1]), (p[0] - .1, 1.5, 0), .2, .24, 'frame_dark'); b.pipe([(p[0], 1.2, p[1]), (p[0], 1.9, p[1]), (p[0], 2.4, .2)], .06, 7, 'paint_blue', bend=.3)
XR0, XR1 = MX + RA + .2, 9.0
for y in (-.95, .95): b.box((XR1 - XR0, .14, .5), ((XR0 + XR1) / 2, y, ZE - .42), 'frame_dark', .02); b.boxes(xf([(x, y, 0) for x in np.arange(XR0 + .3, XR1, 1.2)]), (.16, .16, .7), 'frame_dark')
for x in np.arange(XR0 + .1, XR1, .42): b.rod((x, -.9, ZE - .32), (x, .9, ZE - .32), .13, 10, 'steel')
b.railing([(MX - 3.1, -2.9, 6.08), (MX + 3.1, -2.9, 6.08), (MX + 3.1, -.2, 6.08)], 1.05, 1.2, 'paint_yellow', .028)
b.boxes(xf([(MX, y, 6.085) for y in np.arange(-2.7, 3.6, .3)]), (6.2, .04, .02), 'frame_dark'); b.beam((MX + 3.3, 2.6, 6.0), (MX + 3.3, 2.6, .1), .1, .5, 'paint_yellow')
person(b, MX + 2.4, -2.3, 6.08, 80, 'work', 'fabric_white', 'fabric_white'); person(b, MX - 2.6, -2.2, 6.08, -60, 'stand', 'fabric_white', 'fabric_white')
add(b, 'caster', 'caster', {'frame': 'frame_dark', 'hull_grey': 'frame', 'paint_blue': 'steel', BR2: BR, 'fabric_white': 'paint_white'}, ex=(0, 0, .8), t=(.35, .8))
b = Builder(); b.box((1.5, 1.5, .34), (6.85 - .4, 0, ZE), DULL, .01); b.box((1.4, 1.5, .34), (8.2, 0, ZE), 'steel', .01)       # 火焰切斷機 + 切好的鋼坯
CX = 5.62
for s in (-1, 1): b.box((.5, .3, 2.4), (CX, s * 1.45, 1.2), 'accent', .04); b.box((.9, .36, .2), (CX, s * 1.45, .1), 'frame_dark')
b.box((.6, 3.2, .45), (CX, 0, 2.5), 'accent', .05); b.box((.5, .5, .6), (CX, -.35, 2.1), 'tech', .04); b.rod((CX, -.35, 1.9), (CX, -.35, 1.45), .05, 8, 'steel'); b.rod((CX, -.35, 1.45), (CX, -.35, 1.2), .035, 8, 'plasma_core', r2=.01); b.pipe([(CX, .4, 2.7), (CX, 1.2, 3.1), (CX, 2.6, 2.6), (CX, 3.2, .1)], .05, 7, 'rubber', bend=.5)
for i in range(3): b.box((1.4, 1.5, .32), (6.9, 4.6, .3 + i * .4), 'steel', .01); b.box((.12, 1.6, .08), (6.5, 4.6, .52 + i * .4), 'wood'); b.box((.12, 1.6, .08), (7.3, 4.6, .52 + i * .4), 'wood')
b.box((2.6, 1.6, 1.9), (9.4, 5.2, .95), 'hull_grey', .08); b.box((.9, .06, .5), (9.0, 4.38, 1.45), 'screen')                     # 抽線機 → 線材捲
for i, x in enumerate((11.2, 12.1, 13.0)):
    with b.at(T(x, 5.4, .75), R('z', 0)): b.tube(.68, .22, -.26, .26, seg=26, mat='copper' if i == 1 else 'steel', bevel=.03); [b.tube(.75, .2, s * .3 - .03, s * .3 + .03, seg=26, mat='paint_blue') for s in (-1, 1)]
b.box((3.2, 1.0, .12), (12.1, 5.4, .06), 'frame_dark')
add(b, 'billet', 'billet', {'hull_grey': 'frame', 'tech': 'frame'}, ex=(3, -2.5, 1.5), t=(.35, .8))

# ================================================================ 金屬 3D 列印：登陸艇環肋
RC = (15.0, 0.6, 3.15); sec = K.superel(4.75, 3.75, 1.9, 0, 2.7, 160, 5)
def rl(b, ids, y, w, k0, k1, mat):
    P0 = sec[ids % 160]; d = np.roll(sec, -1, 0) - np.roll(sec, 1, 0); n0 = np.stack([d[:, 1], -d[:, 0]], 1); n0 /= np.linalg.norm(n0, axis=1, keepdims=True); n0 *= np.sign((n0 * sec).sum(1, keepdims=True)); N = n0[ids % 160]; P, Q = P0 - N * k0, P0 - N * k1; m = len(ids); s = np.arange(m - 1)
    V = np.concatenate([np.c_[A_[:, 0] + RC[0], np.full(m, yy), A_[:, 1] + RC[2]] for A_, yy in ((P, y - w / 2), (P, y + w / 2), (Q, y + w / 2), (Q, y - w / 2))]); b.mesh(V, [np.concatenate([np.stack([l * m + s, l * m + s + 1, ((l + 1) % 4) * m + s + 1, ((l + 1) % 4) * m + s], 1) for l in range(4)]), np.array([[0, m, 2 * m, 3 * m], [m - 1, 4 * m - 1, 3 * m - 1, 2 * m - 1]])], mat); return P, Q
b = Builder(); kd = 19; ids = np.arange(kd, 160 - kd + 1); y0 = RC[1]
[rl(b, np.arange(i, min(i + 2, 160 - kd) + 1), y0, .5 + .03 * (i // 2 % 2), -.014 * (i // 2 % 2), .06, PRT) for i in range(kd, 160 - kd, 2)]; rl(b, ids, y0, .08, .04, .5, PRT); rl(b, ids, y0, .32, .48, .54, PRT)
for i in range(kd + 3, 160 - kd - 1, 5): P, Q = sec[i], sec[i] * (1 - .48 / np.linalg.norm(sec[i])); b.beam((P[0] + RC[0], y0, P[1] + RC[2]), (Q[0] + RC[0], y0, Q[1] + RC[2]), .3, .05, PRT)
tips = []
for e, d in ((kd, 1), (160 - kd, -1)):
    for m, q0, q1, g in ((HOT, 0, 1, .02), (WARM, 1, 5, .016), (DULL, 5, 10, .012)): q = np.sort(e + d * np.arange(q0, q1 + 1)); [rl(b, q, y0, w + 2 * g, k0 - g, k1 + g, m) for w, k0, k1 in ((.53, -.014, .06), (.08, .04, .5), (.32, .48, .54))]
    P = sec[e % 160]; c = P * (1 - .27 / np.linalg.norm(P)); tips.append((c[0] + RC[0], y0, c[1] + RC[2] + .12))
S.add(b, 'rib', 'rib', ex=(0, -4.6, 1.2), t=(.35, .8))
b = Builder(); b.box((10.6, 2.6, .5), (RC[0], RC[1], .28), 'frame_dark', .05); b.box((10.2, 2.2, .14), (RC[0], RC[1], .58), 'steel', .02)
for x in (-3.4, -1.2, 1.2, 3.4): b.box((.5, 1.0, .62), (RC[0] + x, RC[1], .92), 'paint_yellow', .04)
b.boxes(xf([(RC[0] + x, RC[1] - 1.12, .62) for x in np.arange(-4.8, 5, .8)]), (.3, .1, .12), 'accent')
b.box((11.0, 1.1, .3), (RC[0], 3.6, .2), 'frame_dark', .03); [b.box((11.0, .12, .12), (RC[0], 3.6 + s * .35, .4), 'steel') for s in (-1, 1)]     # 機械臂走行軌
for s, tip in ((-1, tips[1]), (1, tips[0])) if tips[1][0] < RC[0] else ((-1, tips[0]), (1, tips[1])):
    bx = RC[0] + s * 3.0; b.box((1.2, 1.2, .3), (bx, 3.6, .6), 'accent', .04); b.box((.8, .8, 2.7), (bx, 3.6, 2.0), 'hull_white', .06); arm_to(b, (bx, 3.6, 3.35), tip, 5.4); b.pipe([(bx - s * .7, 3.9, .9), (bx - s * .9, 4.4, 3.0), (bx - s * .5, 4.2, 5.4), (bx, 3.6, 5.6)], .06, 7, 'rubber', bend=.6); b.pipe([(12.1 + (s > 0) * .9, 5.2, 1.4), (bx, 4.6, 2.4), (bx, 4.1, 4.6)], .025, 5, 'copper', bend=.6)
arm_to(b, (RC[0] + .2, 3.6, .75), (RC[0] - .9, RC[1] + .1, 1.75), 4.0, tool='light_blue')
for x in (9.0, 21.0): b.box((.12, .12, 2.4), (x, -2.6, 1.2), 'paint_yellow'); b.box((.12, .12, 2.4), (x, 3.0, 1.2), 'paint_yellow'); b.box((.05, 5.5, 1.5), (x, .2, 1.5), 'glass')
for x in (9.0, 21.0): b.sphere(.09, (x, -2.6, 2.5), 8, 'light_green')
add(b, 'print_cell', 'printer', {'hull_white': 'paint_white'}, ex=(0, 5.2, 0), t=(.35, .8))

# ================================================================ 檢測站
b = Builder(); SX, SY = 24.0, .4
with b.at(T(SX, SY, 0), SL): b.cyl(1.35, .1, .45, 40, 'frame_dark', .05); b.cyl(1.2, .45, .62, 40, 'steel', .03); b.tube(1.75, 1.5, .02, .06, seg=40, mat='caution'); b.cyl(.3, .62, 1.3, 20, 'paint_grey', .03)
N0 = np.array([SX, SY, 2.35]); b.sphere(.62, N0, 24, PRT)          # 待檢零件：桁架節點
for d in ((1, 0, .35), (-1, .2, .35), (0, 1, .3), (.1, -1, .3), (0, .1, 1)): d = np.array(d, float); d /= np.linalg.norm(d); b.rod(N0 + d * .5, N0 + d * 1.25, .27, 18, PRT); b.rod(N0 + d * 1.2, N0 + d * 1.3, .36, 18, 'steel')
for s in (-1, 1): b.box((.55, .5, 4.6), (SX + s * 2.35, SY, 2.3), 'hull_white', .08); b.box((.06, .16, 3.6), (SX + s * 2.05, SY, 2.4), 'light_blue'); b.box((.7, 3.4, .16), (SX + s * 2.35, SY, .08), 'steel')
b.box((5.3, .6, .6), (SX, SY, 4.8), 'hull_white', .08); b.box((3.4, .18, .06), (SX, SY, 4.48), 'light_blue'); b.box((3.9, .02, 3.6), (SX, SY, 2.6), 'field')
b.box((.8, .7, .5), (SX - 1.0, SY, 4.35), 'accent', .05); b.box((2.0, .7, .95), (SX - .3, -4.6, .48), 'paint_grey', .05)
for u in (-.6, .1): b.box((.62, .05, .42), (SX - .3 + u, -4.35, 1.35), 'screen'); b.box((.68, .04, .48), (SX - .3 + u, -4.31, 1.35), 'frame_dark'); b.box((.06, .06, .3), (SX - .3 + u, -4.3, 1.05), 'frame_dark')
add(b, 'scan', 'scan', {'hull_white': 'paint_white'}, ex=(6.5, 0, 0), t=(.3, .8))

# ================================================================ 控制室 (後側夾層)
b = Builder(); CX0, CX1, CY0, CZ = 7.6, 18.4, 7.4, 5.0; cx = (CX0 + CX1) / 2; cw = CX1 - CX0
b.box((cw, 4.4, .3), (cx, CY0 + 2.2, CZ - .15), 'paint_white', .04); b.box((cw, .2, .34), (cx, CY0 - .02, CZ - .15), 'accent', .03); b.box((cw, 4.4, .3), (cx, CY0 + 2.2, CZ + 3.35), 'paint_white', .04); b.box((cw - .1, .05, 2.6), (cx, CY0 + .08, CZ + 1.75), 'glass'); b.box((cw, .14, .42), (cx, CY0 + .1, CZ + .3), 'paint_grey', .02)
for x in np.linspace(CX0 + .1, CX1 - .1, 7): b.box((.12, .16, 3.2), (x, CY0 + .1, CZ + 1.6), 'frame_dark')
for x in (CX0 + .3, cx, CX1 - .3): b.box((.4, .4, CZ - .3), (x, CY0 + .5, (CZ - .3) / 2), 'frame_dark', .03)
b.box((cw - .4, .1, 2.9), (cx, YB - .3, CZ + 1.6), 'paint_grey'); b.boxes(xf([(x, YB - .37, CZ + 1.1) for x in np.arange(CX0 + 1.3, CX1 - 1, 1.75)]), (1.6, .05, 1.3), 'screen')
for x in (9.4, 12.0, 14.6, 17.0): b.box((1.9, .8, .75), (x, CY0 + 1.2, CZ), 'paint_grey', .04, base=True); [b.box((.6, .04, .4), (x + u, CY0 + 1.0, CZ + 1.02), 'screen') for u in (-.45, .3)]; b.box((.5, .5, .5), (x, CY0 + 2.35, CZ), 'frame_dark', .05, base=True); b.box((.5, .1, .6), (x, CY0 + 2.62, CZ + .5), 'frame_dark', .03, base=True)
for x, t in ((9.4, 'fabric_blue'), (12.0, 'fabric_white'), (17.0, 'fabric_blue')): S.person(b, (x, CY0 + 2.3, CZ + .02), 180, 'sit', t, 'fabric_grey')
S.person(b, (14.0, CY0 + 3.2, CZ), 165, 'stand', 'fabric_white', 'fabric_grey'); b.boxes(xf([(x, CY0 + 2.2, CZ + 3.12) for x in np.arange(9, 18, 2.2)]), (1.4, .3, .06), 'light_white')
for i in range(20): b.box((.3, 1.1, .05), (CX1 + .2 + i * .28, CY0 + 1.0, CZ - .25 * (i + 1)), 'steel')      # 樓梯
for y in (CY0 + .42, CY0 + 1.58): b.beam((CX1, y, CZ - .1), (CX1 + 5.8, y, -.05), .06, .28, 'paint_yellow'); b.rod((CX1, y, CZ + 1.0), (CX1 + 5.7, y, 1.0), .028, 6, 'paint_yellow'); [b.rod((CX1 + u, y, CZ - u * .893), (CX1 + u, y, CZ + 1.0 - u * .893), .022, 5, 'paint_yellow') for u in np.arange(0, 5.8, .95)]
b.box((3.4, 1.4, 2.3), (16.2, 10.8, 1.15), 'tech', .05); b.boxes(xf([(15 + i * .8, 10.08, .5) for i in range(4)]), (.5, .04, 1.3), 'frame_dark')
add(b, 'control', 'control', {'fabric_white': 'paint_white', 'tech': 'frame_dark'}, ex=(0, 9.5, 4), t=(.2, .7))

# ================================================================ 現場人員與搬運車
b = Builder()
person(b, -6.6, -5.4, 0, 20, 'work', 'fabric_white', 'fabric_white'); person(b, -8.6, -6.2, 0, -10, 'stand', 'fabric_white', 'fabric_white'); person(b, -18.4, -6.4, 0, 70, 'work'); person(b, -24.6, -6.8, 0, -60, 'walk'); person(b, 3.4, -5.0, 0, 20, 'stand'); person(b, 6.6, -3.4, 0, 10, 'work'); person(b, 10.6, -5.6, 0, -40, 'walk', 'fabric_blue'); person(b, 13.6, -4.4, 0, 0, 'stand', 'fabric_blue'); person(b, 14.8, -4.7, 0, 15, 'work', 'paint_orange'); person(b, 16.9, -8.7, 0, -90, "walk"); person(b, SX - .3, -5.45, 0, 0, 'work', 'fabric_blue', 'fabric_grey')
def forklift(b, x, y, rot):
    with b.at(T(x, y, 0), R('z', rot)):
        b.box((2.2, 1.2, .8), (0, 0, .75), 'paint_yellow', .08); b.box((.5, 1.16, .9), (-.95, 0, 1.0), 'frame_dark', .08); [b.box((.08, .08, 1.3), (px, py, 1.8), 'frame_dark') for px in (-.6, .75) for py in (-.52, .52)]; b.box((1.6, 1.2, .08), (.08, 0, 2.45), 'frame_dark'); [b.box((.1, .12, 2.4), (1.2, s * .35, 1.3), 'steel') for s in (-1, 1)]; [b.box((1.2, .14, .05), (1.85, s * .32, .5), 'steel') for s in (-1, 1)]
        for px in (-.7, .75):
            for s in (-1, 1): b.rod((px, s * .5, .34), (px, s * .72, .34), .34, 16, 'rubber')
        b.box((.95, 1.1, .55), (1.95, 0, .82), PRT, .05); S.person(b, (-.15, 0, .72), -90, 'sit', 'paint_orange', 'fabric_grey')
forklift(b, 20.6, -8.3, 178); forklift(b, 1.6, -7.9, 0)
for x, y in ((-16.4, -4.6), (-2.4, -5.8), (8.6, -4.2), (21.4, -4.6)): b.box((.36, .36, .04), (x, y, .02), 'rubber'); b.rod((x, y, .04), (x, y, .62), .15, 12, 'paint_orange', r2=.03)
b.box((1.2, .6, 1.0), (11.6, -7.0, .55), 'paint_red', .03); b.box((1.24, .64, .05), (11.6, -7.0, 1.08), 'rubber')
add(b, 'crew', 'bay', {'fabric_white': 'paint_white', 'paint_red': 'paint_orange'}, ex=(0, -4, -7), t=(.1, .6))

S.light((-11.6, -1.5, 4.6), '#ff9a48', .9, 9); S.light((-1, -2, 6), '#ffa65a', .5, 8); S.light((15, -3, 7), '#fff0dc', .7, 12); S.light((13, 8.6, 7.4), '#eaf2ff', .4, 7)
S.view('hero', (.4, -.6, 5.6), 84, -82, 17, 36, cut=True); S.view('ex', (1.5, 0, 10.8), 134, -78, 19, 36, explode=1); S.view('close', (-10.8, -.5, 4.2), 22, -78, 17, 38, cut=True)
S.view('close2', (13.8, .8, 4.2), 24, -78, 14, 38, cut=True); S.view('close3', (0, 0, 5), 24, -70, 14, 38, cut=True); S.view('full', (0, 0, 5.4), 92, -58, 22, 36)

