"""D02 主望遠鏡的其中一支鏡筒 (M02 裡 37 支之一)：直徑 54 m、高約 66 m，前側打開看內部。
+Z = 指向星空。主鏡直徑約 44 m、焦距 40 m，光線：進來 → 主鏡 → 副鏡 → 穿過主鏡中央孔 → 儀器艙。"""
import numpy as np, math, os
import shiplib as S
from shiplib import *
R_ = S.R; g = np.random.default_rng(5); UP = R_('y', -90)                     # lathe/cyl/torus 的軸 → +Z；角度 a：0=-X, 90=+Y, 180=+X, 270=-Y
S.MATS['D02_mirror'] = dict(color='#f2cd74', rough=.16, metal=.9, tex=None, tile=4, emissive='#e0a83e', estr=.10)
S.MATS['D02_white'] = dict(color='#e6e7e3', rough=.8, metal=.08, tex='hull', tile=14)
S.MATS['D02_black'] = dict(color='#15171a', rough=1.1, metal=.05, tex='fabric', tile=3)
S.MATS['D02_beam'] = dict(color='#bfe0ff', rough=1, metal=0, tex=None, tile=4, opacity=.035, emissive='#8fc4ff', estr=.25)
S.MATS['D02_ray'] = dict(color='#000000', rough=1, metal=0, tex=None, tile=4, emissive='#ffe2a8', estr=2.2)
S.MATS['D02_mirror2'] = dict(color='#e2b85c', rough=.2, metal=.9, tex=None, tile=4, emissive='#e0a83e', estr=.07)
S.MATS['D02_beam2'] = dict(color='#ffe6b0', rough=1, metal=0, tex=None, tile=4, opacity=.13, emissive='#ffd078', estr=.6)
S.MATS['D02_deck'] = dict(color='#8f9498', rough=.9, metal=.35, tex='concrete', tile=3)
OPEN = (182., 312.); KA = (OPEN[1] - 360, OPEN[0]); RT = 27.; F = 40.; ZM = 17.4; RM = 21.6; ZS = 51.
def remap(b, **m):
    b.names = [m.get(n, n) for n in b.names]; u = list(dict.fromkeys(b.names)); b.F = [(f, u.index(b.names[i]), s) for f, i, s in b.F]; b.names = u; return b
def P(a, r, z=0.): return np.array([-r * math.cos(rad(a)), r * math.sin(rad(a)), z])
def ang(x, y): return math.degrees(math.atan2(y, -x))
def at_(a, r, z, face=0): return T(*P(a, r, z)) @ R_('z', -a + face)           # 局部 -X = 徑向外、+Y = 切線
def zp(r): return ZM + r * r / (4 * F)
def ring(b, ro, ri, z0, z1, a=(0, 360), seg=96, mat='frame', bv=0.):
    with b.at(UP): b.tube(ro, ri, z0, z1, a, seg, mat, bv)


# ------------------------------------------------------------------ 鏡筒外殼 (前側 130° 打開)
b = Builder()
with b.at(UP):
    b.tube(RT, RT - .35, 1.2, 62, KA, 160, 'D02_white'); b.tube(RT - .42, RT - .62, 1.2, 61.6, KA, 160, 'foil_gold'); b.tube(RT - .66, RT - .74, 1.2, 14.2, KA, 160, 'paint_grey'); b.tube(RT - .66, RT - .74, 20.5, 61.6, KA, 160, 'D02_black')
    b.lathe([(62, RT + .1), (63.6, RT + .7), (64.0, RT + .55), (63.6, RT - .1), (62.2, RT - .8), (61.4, RT - .8), (61.4, RT + .1)], KA, 160, 'D02_white', closed=True, smooth=False)
    for z in (1.4, 8, 14.6, 21, 29, 37, 45, 53, 60.5): b.tube(RT + .55, RT - .05, z - .35, z + .35, KA, 160, 'frame_white', .06)
    b.tube(RT + .22, RT, 24.4, 25.6, KA, 160, 'accent')
    for z in np.arange(23, 61, 2.35): b.lathe([(z, RT - .74), (z + .75, RT - 2.0), (z + .82, RT - 2.0), (z + .12, RT - .74)], KA, 160, 'D02_black', closed=True, smooth=False)
for a in np.linspace(KA[0], KA[1], 17):                                       # 縱肋：開口兩側加粗成切面框
    e = a in (KA[0], KA[1]); a_ = a + (.35 if a == KA[0] else -.35 if e else 0)
    with b.at(at_(a_, RT + .15, 31.6)): b.box((1.1 if e else .5, .36, 60.6), (0, 0, 0), 'frame_white' if not e else 'accent', .05)
    if not e:
        for z in (11.5, 33, 49):
            with b.at(at_(a + 5.4, RT + .3, z)): b.box((.7, 2.6, 1.8), (0, 0, 0), ('tech', 'D02_white', 'hull_dark')[int(z + a) % 3], .12); b.box((.1, .5, .3), (-.4, 0, .4), 'light_warm')
remap(b, tech='hull_dark'); S.add(b, 'shell', 'tube', ex=(6, 46, 0), t=(0, .5))

# ------------------------------------------------------------------ 塞魯里爾桁架 + 上端環
b = Builder(); RU = 23.6; zu = ZS
ring(b, RU + .7, RU - .5, zu - .6, zu + .6, mat='frame_white', bv=.12); ring(b, RU + .78, RU + .68, zu - .25, zu + .25, mat='accent'); ring(b, 24.4, 23.2, 19.1, 20.1, mat='frame_white', bv=.1)
for i in range(8):
    a0, a1 = i * 45 + 22.5, i * 45 + 45
    for q in (-1, 1): b.rod(P(a0, 23.8, 20.0), P(a0 + q * 22.5 * .94, RU, zu - .5), .30, 14, 'frame_white'); b.sphere(.55, P(a0 + q * 22.5 * .94, RU, zu - .6), 14, 'steel')
    with b.at(at_(a0, 23.8, 20.2)): b.box((1.6, 2.2, .7), (0, 0, 0), 'hull_dark', .1)
    b.rod(P(a0, 23.8, 20.2), P(a0, 24.6, 14.6), .3, 12, 'frame_white')
S.add(b, 'truss', 'truss', ex=(0, 0, 17), t=(.15, .65))

# ------------------------------------------------------------------ 副鏡與支架
b = Builder()
for i in range(4):
    a = 45 + i * 90
    for dz in (0, 2.6): b.beam(P(a, RU - .3, zu - .1 + dz * .1), P(a, 3.0, zu + .4 + dz), .10, .55, 'frame_dark')
    for q in range(5): r = 6 + q * 3.6; b.rod(P(a, r, zu + .3), P(a, r + 1.8, zu + .4 + 2.6 * (1 - (r - 3) / 20)), .05, 5, 'steel')
    b.rod(P(a, RU - 1, zu + .5), P(a, 3.1, zu + 2.0), .06, 6, 'copper')
with b.at(UP):
    b.lathe([(zu - 1.1, 3.55), (zu - .7, 3.7), (zu + 3.6, 3.7), (zu + 4.4, 3.1), (zu + 4.4, 0)], seg=64, mat='D02_white'); b.tube(3.8, 3.6, zu + .2, zu + .8, seg=64, mat='accent'); b.tube(3.55, 3.1, zu - 2.2, zu - 1.1, seg=64, mat='frame_dark')
    b.cyl(1.2, zu + 4.4, zu + 5.2, 28, 'hull_dark', .1); b.torus(2.6, .10, zu + 4.45, seg=48, tube=8, mat='copper')
for i in range(6): b.rod(P(i * 60 + 8, 2.7, zu - 2.2), P(i * 60 + 52, 2.5, zu - 3.7), .13, 10, 'steel')
remap(b, hull_dark='frame_dark'); S.add(b, 'secondary_hub', 'secondary', ex=(0, 0, 30), t=(.05, .55))
b = Builder()
with b.at(UP): f = np.linspace(0, 1, 12); b.lathe(np.stack([zu - 5.0 + .75 * f ** 2, 3.15 * f], 1)[::-1], seg=72, mat='D02_mirror'); b.lathe([(zu - 4.25, 3.15), (zu - 3.6, 3.0), (zu - 3.6, 0)], seg=72, mat='frame', smooth=False)
S.add(b, 'secondary_mirror', 'secondary', ex=(0, 0, 25), t=(.05, .55))

# ------------------------------------------------------------------ 主鏡：六角鏡片，一片一片可換
PT = 2.55; HXG = np.array([[math.sin(rad(60 * k)), math.cos(rad(60 * k))] for k in range(6)])[::-1] * (PT - .06) / math.sqrt(3)
seg_c = [(PT * (q + p / 2), PT * p * math.sqrt(3) / 2) for q in range(-10, 11) for p in range(-10, 11)]; seg_c = [c for c in seg_c if 3.6 < math.hypot(*c) < RM]
seg_c.sort(key=lambda c: math.hypot(c[0] - 9.6, c[1] + 11)); MISS = seg_c[0]; act = seg_c[1:]
def segM(x, y, dz=0.):
    n = np.array([-x / (2 * F), -y / (2 * F), 1]); n /= np.linalg.norm(n); xa = np.array([1, 0, 0]) - n * n[0]; xa /= np.linalg.norm(xa); M = np.eye(4); M[:3, 0] = xa; M[:3, 1] = np.cross(n, xa); M[:3, 2] = n; M[:3, 3] = np.array([x, y, zp(math.hypot(x, y))]) + n * dz; return M
tone = g.random(len(act)) < .3
for mt, sel, nm in (('D02_mirror', ~tone, 'segments_a'), ('D02_mirror2', tone, 'segments_b')):
    u = Builder(); u.prism(HXG * .985, .10, mt, .03, -.10); u.prism(HXG * .97, .14, 'frame_white', 0, -.25); S.inst(u, [segM(*c, g.normal(0, .004)) @ R_('x', g.normal(0, .25)) @ R_('y', g.normal(0, .25)) for c, q in zip(act, sel) if q], nm, 'primary', ex=(0, 0, 9), t=(.25, .75))
u = Builder(); u.prism(HXG * .80, .14, 'frame', 0, -.62)                       # 鏡片底座：三支致動器
for k in range(3): p_ = np.array([.85 * math.cos(rad(120 * k + 30)), .85 * math.sin(rad(120 * k + 30))]); u.rod((*p_, -.5), (*p_, -.22), .07, 8, 'steel'); u.rod((*p_, -1.35), (*p_, -.6), .12, 8, 'copper' if k == 0 else 'frame_dark')
u.box((.5, .4, .3), (0, 0, -.85), 'tech'); u.box((.08, .1, .06), (.27, 0, -.8), 'light_green'); S.inst(u, [segM(*c) for c in act + [MISS]], 'actuators', 'mirror_cell', ex=(0, 0, 4.5), t=(.3, .8))
# 鏡室：放射桁架盤
b = Builder(); zb0, zb1 = 13.6, 15.4
for i in range(24):
    a = i * 15 + 7.5; b.beam(P(a, 3.6, zb0 + .2), P(a, 23.8, zb0 + .2), .3, .4, 'frame_white'); b.beam(P(a, 3.6, zb1), P(a, 23.8, zb1 + 2.0), .26, .3, 'frame_white')
    for q in range(6): r = 3.8 + q * 3.95; zt = lambda r: zb1 + 2.0 * (r - 3.6) / 20.2; b.rod(P(a, r, zb0 + .2), P(a, r, zt(r)), .10, 8, 'frame'); b.rod(P(a, r, zb0 + .2), P(a, min(r + 3.95, 23.7), zt(min(r + 3.95, 23.7))), .09, 8, 'frame')
for r in (3.6, 8.4, 13.2, 18, 22.4): ring(b, r + .16, r - .16, zb1 + 2.0 * (r - 3.6) / 20.2 - .15, zb1 + 2.0 * (r - 3.6) / 20.2 + .15, mat='frame_white')
ring(b, 24.2, 23.4, 13.3, 17.9, mat='D02_white', bv=.1); ring(b, 24.3, 24.1, 15.2, 15.8, mat='accent')
S.add(b, 'cell', 'mirror_cell', ex=(0, 0, 4.5), t=(.3, .8))
b = Builder()                                                                  # 中央遮光錐
with b.at(UP): b.lathe([(14, 3.2), (18.2, 3.2), (32, 1.75), (32, 1.62), (18.2, 3.02), (14, 3.02)], seg=56, mat='D02_black', closed=True, smooth=False); [b.tube(q[1] + .12, q[1], q[0], q[0] + .22, seg=56, mat='frame_white') for q in ((18.3, 3.18), (24.5, 2.52), (31.7, 1.77))]
S.add(b, 'baffle', 'tube', ex=(0, 0, 13), t=(.2, .7))

# ------------------------------------------------------------------ 換鏡片的吊臂：一片正吊在空中
b = Builder(); am = ang(*MISS); base = P(am + 26, 24.9, 19.5); el = P(am + 20, 21.5, 29.5); tip = np.array([*MISS, zp(math.hypot(*MISS)) + 6.6])
ring(b, 25.1, 24.75, 19.4, 19.62, (am - 60, am + 75), 128, 'steel')
with b.at(T(*base)): b.box((2.2, 2.2, .8), (0, 0, .4), 'accent', .15); b.box((1.4, 1.4, 1.2), (0, 0, 1.3), 'hull_dark', .12)
b.beam(base + (0, 0, 1.6), el, .55, .7, 'D02_white', .08); b.beam(el, tip + (0, 0, .9), .42, .55, 'D02_white', .07); b.rod(base + (0, 0, 2.2), base * .45 + el * .55 + (.4, -.3, 0), .14, 10, 'steel')
for q in (base + (0, 0, 1.7), el, tip + (0, 0, .9)): b.sphere(.55, q, 18, 'frame_dark'); b.sphere(.3, q + (0, -.42, 0), 12, 'accent')
b.rod(tip + (0, 0, .9), tip, .14, 12, 'steel')
with b.at(T(*tip)):
    b.box((.9, .9, .2), (0, 0, 0), 'frame', .04)
    for k in range(3): p_ = 1.15 * np.array([math.cos(rad(120 * k)), math.sin(rad(120 * k))]); b.beam((0, 0, 0), (*p_, 0), .16, .12, 'accent'); b.rod((*p_, -.35), (*p_, .05), .16, 12, 'rubber', r2=.08)
    with b.at(T(0, 0, -.38)): b.prism(HXG * .985, .10, 'D02_mirror', .03, 0); b.prism(HXG * .97, .12, 'glass_frost', 0, -.12)
remap(b, frame='frame_dark', hull_dark='frame_dark', glass_frost='D02_white', rubber='frame_dark'); S.add(b, 'arm', 'seg_arm', ex=(10, -14, 11), t=(.1, .6))

# ------------------------------------------------------------------ 走道與樓板
def gallery(b, r0, r1, z, a, rail=(1, 1)):
    ring(b, r1, r0, z - .16, z, a, 128, 'D02_deck'); ring(b, r1, r1 - .14, z - .34, z + .04, a, 128, 'accent'); ring(b, r0 + .14, r0, z - .34, z + .04, a, 128, 'accent')
    n = int((a[1] - a[0]) * rad(1) * (r0 + r1) / 2 / 1.5)
    for r, on in ((r0 + .08, rail[0]), (r1 - .08, rail[1])):
        if not on: continue
        for h in (.55, 1.05):
            with b.at(UP): b.torus(r, .03, z + h, a, 144, 6, 'steel')
        for q in np.linspace(a[0], a[1], n): b.rod(P(q, r, z), P(q, r, z + 1.05), .028, 5, 'steel')
    for q in np.linspace(a[0], a[1], max(3, n // 5)):
        with b.at(at_(q, (r0 + r1) / 2, z - .3)): b.box((r1 - r0, .16, .3), (0, 0, 0), 'frame')
b = Builder(); gallery(b, 23.6, 26.2, 18.9, (KA[0] + 1, KA[1] - 1), (1, 0)); gallery(b, 23.7, 26.0, 18.9, (KA[1] - .5, KA[1] + 26), (1, 1)); gallery(b, 23.7, 26.0, 18.9, (KA[0] - 24, KA[0] + .5), (1, 1))
for a in (KA[0] - 22, KA[0] - 8, KA[1] + 8, KA[1] + 24): b.beam(P(a, 24.2, 14.8), P(a, 25.4, 18.6), .3, .3, 'frame_white')
remap(b, frame='frame_white'); S.add(b, 'gallery_top', 'gallery', ex=(0, 0, 9), t=(.25, .75))
b = Builder(); ring(b, 25.9, 0, .0, .35, seg=128, mat='D02_deck'); ring(b, 26.4, 25.6, -.5, .7, seg=128, mat='frame_white', bv=.08); gallery(b, 21.8, 26.0, 7.3, (KA[0] + 1, KA[1] - 1), (1, 0))
for i in range(12):
    a = i * 30 + 10
    if 200 < a < 300: continue
    b.beam(P(a, 25.2, .3), P(a, 25.2, 13.4), .42, .42, 'frame_white', .05)
for a in np.arange(KA[0] + 14, KA[1] - 6, 26): 
    with b.at(at_(a, 23.8, 7.3)): b.box((1.1, 2.2, 1.9), (-1.2, 0, 0), 'tech_dark', .05, True); b.box((.05, 1.9, 1.5), (-.62, 0, .2), 'data', 0, True)
a = KA[1] - 14                                                                 # 爬梯與升降機 (無重力：抓握梯)
for z in np.arange(.8, 18.6, .55): b.rod(P(a, 25.2, z), P(a + 2.2, 25.2, z), .035, 6, 'paint_yellow')
for q in (0, 2.2): b.rod(P(a + q, 25.2, .4), P(a + q, 25.2, 19.6), .05, 8, 'paint_yellow')
ring(b, 17.6, 17.35, .35, .37, mat='paint_yellow'); ring(b, 7.2, 7.0, .35, .37, mat='paint_yellow')
for a0_, a1_, r in ((2, 14, 23.4), (30, 58, 24), (70, 102, 24), (138, 172, 23.6)):   # 靠牆電子機櫃
    for a in np.arange(a0_, a1_, 3.4):
        with b.at(at_(a, r, .35)): b.box((1.0, 1.25, 2.3), (0, 0, 0), 'tech_dark', .05, True); b.box((.05, 1.05, 1.8), (.52, 0, .3), 'data', 0, True)
for a in (-15, 50, 80, 155): b.beam(P(a, 4.8, .42), P(a, 23, .42), .7, .14, 'frame_dark')
gm = np.random.default_rng(3)
for a, r in ((290, 11), (300, 19), (228, 15.5), (150, 16), (145, 13), (30, 14.5), (75, 12), (5, 17), (12, 14)):
    with b.at(at_(a, r, .35, gm.uniform(0, 90))): b.box((1.5, 1.0, .9), (0, 0, 0), ('paint_blue', 'paint_white')[gm.integers(2)], .06, True); b.box((1.0, .8, .6), (.1, 0, .9), 'paint_white', .05, True)
remap(b, frame='frame_dark'); S.add(b, 'floor_low', 'gallery', ex=(0, 0, 0))
b = Builder()                                                                  # 備用鏡片架
with b.at(T(*P(224, 21.2, .35)), R_('z', 180 - 224 + 78)):
    for x in (-3.1, 3.1): b.box((.16, 2.6, 3.4), (x, 0, 0), 'accent', .03, True)
    b.box((6.3, 2.7, .2), (0, 0, 0), 'frame_dark', .03, True); b.box((6.3, .12, .16), (0, 1.25, 3.2), 'accent', .02, True)
    for i in range(6):
        with b.at(T(-2.4 + i * .95, 0, 1.65), R_('y', 78)): b.prism(HXG * .985, .10, 'D02_mirror', .03); b.prism(HXG * .97, .12, 'frame_white', 0, -.12)
S.add(b, 'spares', 'primary', ex=(16, -16, 0), t=(.35, .85))

# ------------------------------------------------------------------ 儀器艙：中央光學台 + 四具儀器
b = Builder(); zc = 6.2
with b.at(UP):
    b.tube(3.1, 2.8, 9.4, 13.5, seg=48, mat='D02_white'); b.tube(3.3, 3.05, 11.4, 11.9, seg=48, mat='accent'); b.cyl(4.6, 3.2, 4.0, 60, 'hull_dark', .12); b.cyl(3.9, .35, 3.2, 48, 'frame', .1); b.tube(4.7, 4.55, 3.5, 3.7, seg=60, mat='steel')
for i in range(6): b.rod(P(i * 60 + 12, 4.1, 4.0), P(i * 60 + 48, 2.95, 9.5), .14, 10, 'frame_white')
with b.at(T(0, 0, zc), R_('z', 0)):                                            # 轉折鏡：把光分給四具儀器
    b.box((1.9, 1.9, .3), (0, 0, -1.6), 'frame', .05); 
    for k in range(4):
        with b.at(R_('z', 90 * k + 45), T(.55, 0, 0), R_('y', 45)): b.box((1.6, .95, .10), (0, 0, 0), 'D02_mirror', .02); b.box((1.5, .85, .14), (0, 0, -.12), 'frame_dark')
remap(b, frame='frame_dark', hull_dark='frame_dark'); S.add(b, 'bench', 'instruments', ex=(0, 0, 0))
INS = ((245, 'D02_white', '光譜'), (155, 'foil_gold', ''), (65, 'foil_silver', ''), (335, 'D02_white', ''))
for i, (a, m, _) in enumerate(INS):
    b = Builder(); d_ = P(a, 1)
    with b.at(T(*P(a, 11.0, zc)), R_('z', 180 - a)):                              # 局部 +X = 徑向外
        b.beam((-5.6, 0, 0), (-3.4, 0, 0), 1.1, 1.1, 'frame_dark'); b.cyl(2.5, -3.4, 3.4, 40, m, .25)
        for x in (-2.6, 0, 2.6): b.tube(2.62, 2.45, x - .16, x + .16, seg=40, mat='frame_white')
        b.cyl(1.3, 3.4, 4.2, 28, 'frame_dark', .1); b.cyl(.6, 4.2, 5.0, 18, 'copper', .08)
        for x in (-2, 2): b.beam((x, -1.6, -5.85), (x, -1.2, -1.9), .36, .36, 'frame_dark'); b.beam((x, 1.6, -5.85), (x, 1.2, -1.9), .36, .36, 'frame_dark'); b.box((.7, 4.2, .3), (x, 0, -5.75), 'frame_dark', .05)
        b.box((2.2, 1.4, .9), (.3, 0, 2.75), 'tech', .1); b.pipe([(4.6, .5, 0), (5.6, .5, 0), (5.6, .5, -3), (4.5, 1.5, -5.2)], .16, 10, 'copper', bend=1); b.pipe([(1, -.5, 3.1), (1, -.5, 4.6), (4, -.5, 4.6), (6.5, -.5, 4.6)], .11, 8, 'frame_dark', bend=.8)
        if i == 3:                                                             # 剖開的光譜儀：看得到光柵與感光元件
            with b.at(Sc(1, -1, 1)):
                b.box((5.4, .12, 3.0), (0, -2.42, 0), 'paint_dark', .03); b.box((4.9, .05, 2.6), (0, -2.50, 0), 'D02_deck')
                for x, r_, q in ((-1.9, 35, 'D02_mirror'), (-.4, -30, 'D02_mirror'), (.9, 40, 'light_blue')):
                    with b.at(T(x, -2.8, 0), R_('y', r_)): b.box((.12, .5, 1.1), (0, 0, 0), q, .02)
                b.box((.6, .5, 1.1), (2.1, -2.75, 0), 'tech_dark', .04); b.box((.05, .3, .8), (1.78, -2.8, 0), 'data'); 
                for p0, p1, m_ in (((-2.6, -2.8, .1), (-1.9, -2.8, .1), 'light_white'), ((-1.9, -2.8, .1), (-.4, -2.8, .35), 'light_white'), ((-.4, -2.8, .3), (.9, -2.8, -.1), 'light_white'), ((.9, -2.8, -.1), (1.75, -2.8, .3), 'light_red'), ((.9, -2.8, -.1), (1.75, -2.8, 0), 'light_green'), ((.9, -2.8, -.1), (1.75, -2.8, -.3), 'light_blue')): b.rod(p0, p1, .025, 6, m_)
    S.add(b, f'inst_{i}', 'instruments', ex=tuple(P(a, 15, 0)), t=(.45, .95))

# ------------------------------------------------------------------ 低溫系統
b = Builder()
for a, r, s_ in ((20, 19.5, 2.5), (110, 19.5, 2.9), (128, 20.5, 2.0)):
    p = P(a, r, .4 + s_ + .7); b.sphere(s_, p, 36, 'foil_silver'); 
    with b.at(T(*p), UP): b.torus(s_ + .05, .14, 0, seg=40, tube=8, mat='frame_dark'); b.cyl(.5, s_ - .1, s_ + .7, 16, 'steel', .05); b.torus(.5, .06, s_ + .75, seg=20, tube=6, mat='accent')
    for q in range(4): b.rod(p + P(q * 90 + 45, s_ * .8, -s_ * .5), (*(p + P(q * 90 + 45, s_ * .95))[:2], .35), .14, 8, 'frame')
for a in (38, 48, 90):                                                         # 冷凍機
    with b.at(at_(a, 20.5, .35)): b.box((2.6, 2.4, 2.6), (0, 0, 0), 'D02_white', .15, True); b.box((2.0, 1.2, .5), (0, 0, 2.6), 'tech', .06, True); b.box((.06, 1.6, 1.4), (1.33, 0, .7), 'radiator_cold', 0, True); b.box((.05, .3, .2), (1.34, .8, 2.2), 'screen')
with b.at(UP): b.torus(17.2, .22, 12.4, seg=120, tube=10, mat='copper'); b.torus(17.9, .16, 12.7, seg=120, tube=8, mat='frame_white')
for a, r, s_ in ((20, 19.5, 2.5), (110, 19.5, 2.9), (128, 20.5, 2.0)): b.pipe([P(a, r, 2 * s_ + 1.7), P(a, r, 12.4), P(a, 17.2, 12.4)], .18, 10, 'copper', bend=1)
for a, *_ in INS: b.pipe([P(a, 17.2, 12.4), P(a, 15.4, 12.4), P(a, 15.4, 7.6), P(a, 14.6, 6.8)], .15, 10, 'copper', bend=.8)
remap(b, frame='frame_dark'); S.add(b, 'cryo', 'cryo', ex=(-8, 26, -4), t=(.45, .95))

# ------------------------------------------------------------------ 反作用輪 ×4 (最前面那顆剖開)
def wheel(b, cut=False):
    a = (20, 320) if cut else (0, 360); b.lathe([(-1.1, 2.0), (-.7, 2.6), (.7, 2.6), (1.1, 2.0), (1.1, 1.92), (.66, 2.5), (-.66, 2.5), (-1.1, 1.92)], a, 60, 'D02_white', closed=True, smooth=False)
    if not cut: b.lathe([(-1.35, 0), (-1.35, .8), (-1.08, 1.98)], seg=60, mat='hull_dark'); b.lathe([(1.08, 1.98), (1.35, .8), (1.35, 0)], seg=60, mat='hull_dark')
    else: b.lathe([(-1.4, 0), (-1.4, .55)], seg=30, mat='steel')
    b.tube(2.4, 1.75, -.5, .5, seg=60, mat='brass', bevel=.08); b.tube(1.76, .4, -.12, .12, seg=60, mat='steel'); b.cyl(.45, -1.3, 1.3, 24, 'steel', .05); b.tube(.75, .45, -.9, -.45, seg=24, mat='copper'); b.tube(.75, .45, .45, .9, seg=24, mat='copper')
    for i in range(8):
        with b.at(R_('x', i * 45 + 20)): b.box((.5, .3, .3), (0, 0, 2.68), 'frame_dark', .04)
b = Builder()
for i, a in enumerate((205, 285, 178, 312)):
    with b.at(T(*P(a, 20.4, 3.3)), R_('z', 180 - a + (30 if i % 2 else -30)), R_('y', 35 if i % 2 else -35)): wheel(b, i < 2)
    with b.at(at_(a, 20.4, .35)): b.box((3.4, 3.4, .35), (0, 0, 0), 'frame', .06, True); [b.beam((x, y, .3), (x * .75, y * .75, 1.7), .3, .3, 'frame') for x in (-1.4, 1.4) for y in (-1.4, 1.4)]
remap(b, frame='frame_dark', hull_dark='frame_dark'); S.add(b, 'wheels', 'wheels', ex=(0, -20, -5), t=(.4, .9))

# ------------------------------------------------------------------ 觀測室：天文學家值班的小艙
b = Builder(); AC = 247.; CB = T(*P(AC, 20.3, .35)) @ R_('z', 180 - AC + 90)      # 局部 +Y 朝軸心、-Y 朝外 (鏡頭)
with b.at(CB):
    b.box((9.6, 4.6, .2), (0, 0, 0), 'floor', 0, True); b.box((9.6, .18, 3.1), (0, 2.2, .2), 'paint_white', 0, True); b.box((.18, 4.6, 3.1), (-4.72, 0, .2), 'paint_white', 0, True); b.box((.18, 4.6, 1.1), (4.72, 0, .2), 'paint_white', 0, True); b.box((9.8, 2.6, .16), (0, 1.0, 3.3), 'D02_white', .03, True); b.box((9.9, .2, .36), (0, -.36, 3.22), 'accent', .03, True)
    b.box((6.2, .06, 1.7), (.4, 2.06, 1.1), 'paint_dark', .02, True); b.box((6.0, .04, 1.5), (.4, 2.01, 1.2), 'screen', 0, True); b.box((5, .3, .05), (0, .6, 3.24), 'light_warm')
    for x in (-2.6, .2, 3.0):
        b.box((2.2, .8, .06), (x, .55, .95), 'wood', .02, True); [b.box((.06, .7, .75), (x + q, .55, .2), 'paint_grey', 0, True) for q in (-1, 1)]
        for q in (-.5, .5):
            with b.at(T(x + q, .8, 1.02), R_('x', 8), R_('z', -12 * q)): b.box((.85, .05, .5), (0, 0, .3), 'paint_dark', .02); b.box((.79, .02, .44), (0, -.035, .3), 'screen')
        b.box((.5, .5, .08), (x, -.35, .65), 'fabric_blue', .03, True); b.box((.5, .08, .6), (x, -.62, .75), 'fabric_blue', .03, True); b.rod((x, -.35, .2), (x, -.35, .65), .05, 8, 'steel')
    b.box((.9, .5, 2.0), (-4.2, 1.6, .2), 'tech_dark', .03, True); b.box((.8, .02, 1.7), (-4.2, 1.34, .3), 'data', 0, True); b.box((.6, .6, .9), (4.2, 1.6, .2), 'paint_white', .04, True); b.box((.3, .3, .35), (4.2, 1.6, 1.1), 'paint_red', .04, True)
with b.at(CB):                                                                 # 氣閘：外面是真空
    b.box((2.3, 2.5, 2.9), (-6.0, .7, 0), 'D02_white', .22, True); b.box((.3, 2.7, 3.1), (-4.95, .7, -.02), 'accent', .06, True)
    with b.at(T(-6.0, -.55, 1.45), R_('z', -90)): b.cyl(.92, 0, .14, 32, 'steel', .04); b.cyl(.72, .14, .26, 32, 'paint_dark', .05); b.torus(.26, .035, .32, seg=20, tube=6, mat='accent'); b.box((.05, .09, .5), (.31, 0, 0), 'accent')
    b.box((.5, .08, .12), (-6.0, -.58, 2.62), 'light_warm')
remap(b, paint_grey='steel'); S.add(b, 'control', 'control', ex=(4.5, -22, 0), t=(.35, .85))

# ------------------------------------------------------------------ 光路 (半透明示意)
b = Builder()
with b.at(UP):
    b.lathe([(zp(21) + .1, 21), (zu - 4.3, 3.0)], seg=96, mat='D02_beam'); b.lathe([(zu - 4.7, 2.9), (zc + .4, .30)][::-1], seg=48, mat='D02_beam2')
for i in range(12):                                                            # 十二道光線：直直進來 → 主鏡 → 副鏡 → 中央孔
    a, r = i * 30 + 15, 19.5 if i % 2 else 12.5; r2 = r * 3.0 / 21.4; zs = zu - 5 + .75 * (r2 / 3.15) ** 2
    b.rod(P(a, r, 66), P(a, r, zp(r) + .05), .05, 6, 'D02_ray'); b.rod(P(a, r, zp(r) + .05), P(a, r2, zs), .05, 6, 'D02_ray'); b.rod(P(a, r2, zs), P(a, .15, zc + .5), .035, 6, 'D02_ray')
for a, *_ in INS: b.rod(P(a, .6, zc), P(a, 7.4, zc), .16, 12, 'D02_beam2')
S.add(b, 'light_path', 'light_path', ex=(0, 0, 9), t=(.25, .75))

# ------------------------------------------------------------------ 減振腳座
b = Builder()
for i in range(6):
    a = i * 60 + 5
    for q in (-1, 1):
        p0, p1 = P(a, 22, -.4), P(a + q * 9, 20.5, -3.6); m_ = p0 * .5 + p1 * .5; b.rod(p0, m_, .2, 12, 'steel'); b.rod(m_, p1, .34, 14, 'D02_white'); b.sphere(.36, p0, 12, 'frame_dark')
        with b.at(frame(p0, p1)[0], UP):
            for k in range(6): b.torus(.38, .07, .35 + k * .24, seg=18, tube=6, mat='accent')
    with b.at(at_(a, 20.5, -4.0)): b.box((3, 7.4, .6), (0, 0, 0), 'hull_dark', .12)
ring(b, 23, 18.5, -4.6, -4.2, seg=96, mat='frame_white')
remap(b, hull_dark='frame_dark'); S.add(b, 'isolator', 'isolator', ex=(0, 0, -17), t=(.4, 1))

# ------------------------------------------------------------------ 人員
b = Builder(); W = ('fabric_white', 'fabric_blue', 'fabric_warm', 'fabric_blue')
with b.at(CB): S.person(b, (-2.6, -.35, .28), 0, 'sit', 'fabric_warm'); S.person(b, (.2, -.35, .28), 0, 'sit', 'fabric_blue'); S.person(b, (1.6, -.9, .2), 25, 'stand', 'fabric_white'); S.person(b, (3.6, -.7, .2), -160, 'stand', 'fabric_warm')
S.add(b, 'crew_ctrl', 'crew', ex=(4.5, -22, 0), t=(.35, .85))
def astro(b, p, rot=0, pose='stand', band='accent'):                             # 真空區一律穿太空衣，靠磁性鞋底站在地板上
    m = 'fabric_white'
    with b.at(T(*p), R_('z', rot)):
        for s_ in (-1, 1):
            hp, kn, ft = np.array((s_ * .13, 0, .92)), np.array((s_ * .15, .10, .52)), (s_ * .16, 0, .12)
            b.rod(hp, kn, .135, 10, m, r2=.115); b.sphere(.125, kn, 10, m); b.rod(kn, ft, .115, 10, m, r2=.10); b.box((.20, .36, .16), (ft[0], .06, .08), 'paint_dark', .05); b.rod(hp * .55 + kn * .45, hp * .4 + kn * .6, .137, 10, band)
            sh = np.array((s_ * .27, 0, 1.42)); el, ha = (np.array((s_ * .36, .16, 1.17)), np.array((s_ * .34, .30, .98))) if pose == 'stand' else (np.array((s_ * .36, .26, 1.22)), np.array((s_ * .17, .58, 1.24)))
            b.sphere(.125, sh, 10, m); b.rod(sh, el, .105, 10, m, r2=.09); b.sphere(.095, el, 10, m); b.rod(el, ha, .09, 10, m, r2=.07); b.sphere(.08, ha, 8, 'paint_dark')
        b.box((.50, .34, .56), (0, 0, 1.20), m, .12); b.sphere(.2, (0, 0, .93), 12, m); b.box((.30, .10, .22), (0, .19, 1.22), 'paint_dark', .03)
        b.box((.52, .26, .74), (0, -.27, 1.24), m, .07); b.box((.36, .06, .28), (0, -.42, 1.3), band, .02); b.sphere(.205, (0, .02, 1.67), 18, m); b.sphere(.185, (0, .055, 1.675), 16, 'foil_gold', squash=.98); [b.box((.05, .10, .05), (q, .05, 1.76), 'light_white') for q in (-.21, .21)]
b = Builder()
for i, (a, r, z, rot, ps) in enumerate(((300, 14.5, .35, 200, 'work'), (222, 13.8, .35, 30, 'work'), (262, 8.6, .35, 10, 'stand'), (276, 16.5, .35, 70, 'stand'), (140, 22.6, 7.3, 150, 'stand'), (60, 22.4, 7.3, 210, 'work'), (165, 23.0, 7.3, 100, 'stand'))): astro(b, P(a, r, z), rot, ps)
S.add(b, 'crew_low', 'crew')
b = Builder()
for i, (a, r, rot, ps) in enumerate(((150, 24.4, 160, 'stand'), (147.5, 24.9, 200, 'work'), (95, 24.6, 180, 'stand'), (50, 24.4, 230, 'work'), (200, 24.5, 90, 'work'), (-8, 24.6, -60, 'stand'), (-62, 24.7, 0, 'stand'), (206, 24.9, 60, 'stand'))): astro(b, P(a, r, 18.9), rot, ps)
S.add(b, 'crew_top', 'crew', ex=(0, 0, 9), t=(.25, .75))

S.light(P(247, 17.5, 3.1), '#ffdcae', .5, 9); S.light(P(250, 12, 11), '#e6f0ff', .7, 18); S.light((0, -6, 34), '#dfeaff', .8, 34); S.light(P(90, 16, 10), '#ffe6c0', .6, 18)
S.view('hero', target=(0, 0, 29.5), dist=196, az=-66, el=17); S.view('ex', target=(2, 8, 30.5), dist=306, az=-62, el=17, explode=1); S.view('close', target=(1, -12, 6.5), dist=50, az=-72, el=13)
S.view('close2', target=(6, -8, 21), dist=46, az=-52, el=30); S.view('ctrl', target=tuple(float(v) for v in P(247, 19, 1.8)), dist=15, az=-70, el=16)

if os.environ.get('F_DBG'):
    from collections import Counter
    for o in S.ST.objs: c = Counter(o.data.materials[p.material_index].name for p in o.data.polygons); print('EXPORT?', o.name, len(o.data.materials), dict(c))
