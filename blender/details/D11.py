"""D11 反應爐核心 — 巡航小爐的 25 m 爐心，公尺尺度。環軸直立 (局部 X → 世界 +Z)。
局部方位角 a：a=0 → 世界 -X、a=-90 → 世界 -Y (鏡頭側)、a=180 → +X。切口 = -172.5..-60，正對預設鏡頭。"""
import math, numpy as np
import shiplib as S
from shiplib import *
import kit_d as K
from kit_d import rods, pol, tor_blocks, dband, dshape, dshell, dcoil, helix, rect, sweep, suit

def _mix(t):      # 電漿溫度漸層：邊緣深紫 → 中心近白
    C = [(0, (0x8c, 0x3c, 0xff), 1.25), (.35, (0xd0, 0x62, 0xf2), 1.8), (.65, (0xff, 0x8a, 0xd8), 2.8), (1, (0xff, 0xea, 0xff), 5.)]
    for (a, c0, s0), (b_, c1, s1) in zip(C, C[1:]):
        if t <= b_: u = (t - a) / (b_ - a); return '#%02x%02x%02x' % tuple(int(x + (y - x) * u) for x, y in zip(c0, c1)), s0 + (s1 - s0) * u
NL = 9
for n in range(NL): K.custom(f'D11_plasma{n + 1}', color='#0a0410', emissive=_mix(n / (NL - 1))[0], estr=round(_mix(n / (NL - 1))[1], 2))
K.custom('D11_veil', color='#1a0a2a', emissive='#a968ff', estr=.9, opacity=.18, rough=.4)
K.custom('D11_coil', color='#c3c9ce', rough=.75, metal=.55, tex='brushed', tile=5)
K.custom('D11_wall', color='#2f3136', rough=.7, metal=.75, tex='brushed', tile=1.5)
K.custom('D11_blanket', color='#b48a4e', rough=.9, metal=.8, tex='brushed', tile=3)
K.custom('D11_vv', color='#9aa3aa', rough=.8, metal=.85, tex='brushed', tile=4)
K.custom('D11_tung', color='#5d5b62', rough=.7, metal=.9, tex='brushed', tile=1.5)
AX = R('y', -90)
R0, AP, KA, DE = 5.5, 1.62, 1.74, .36
KP = (-60., 187.5); CT = (-172.5, -60.)
W = lambda a, r, z=0.: np.array([-r * math.cos(rad(a)), r * math.sin(rad(a)), z])       # 局部方位角 → 世界座標
def wp(a, r, z=0.):
    """世界座標系的圓周座標框：局部 +X=環向、+Y=朝外、+Z=上"""
    m = np.eye(4); o = W(a, 1); m[:3, 1] = o; m[:3, 2] = (0, 0, 1); m[:3, 0] = np.cross(o, [0, 0, 1]); m[:3, 3] = W(a, r, z); return m
EX = dict(cryo=(-46, 0, 0), coil=(-22, 0, 0), core=(0, 0, 0), blk=(19, 0, 0), vv=(39, 0, 0), cs=(0, 0, 17), div=(0, 0, -8), nbi=(17, -5, -13), ec=(-19, 0, -13), base=(0, 0, -13))

# ============================================================ 電漿
b = Builder(); N = 56; ang = (KP[0] + 21, KP[1] - 21)       # 往內縮 21 度，讓第一壁露出來
with b.at(AX):
    ds = [dshape(R0 + .1 * t, AP * (.95 - .78 * t), KA - .22 * t, DE * (1 - .6 * t), N) for t in np.linspace(0, 1, NL)]; b.lathe(np.vstack([ds[0], ds[0][:1]]), ang, 140, 'D11_plasma1', sharp=None)
    for q in ang:
        s, c = math.sin(rad(q)), math.cos(rad(q)); e = np.array([0, c, -s]) * (-1 if q == ang[0] else 1); P3 = lambda P: np.stack([P[:, 0], P[:, 1] * s, P[:, 1] * c], 1) + e * .01
        for i in range(NL):
            A = P3(ds[i]); V, F = (np.vstack([A, P3(ds[i + 1])]), np.stack([np.arange(N), (np.arange(N) + 1) % N, (np.arange(N) + 1) % N + N, np.arange(N) + N], 1)) if i < NL - 1 else (A, np.arange(N)[None])
            nn = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][-1]] - V[F[0][0]]); b.mesh(V, F if nn @ e > 0 else F[:, ::-1], f'D11_plasma{i + 1}')
S.add(b, 'plasma', 'plasma', ex=EX['core'])
b = Builder()
with b.at(AX): D = dshape(R0, AP * .95, KA, DE, 44); b.lathe(np.vstack([D, D[:1]]), (ang[1] - 360, ang[0]), 130, 'D11_veil', sharp=None)
S.add(b, 'veil', 'plasma', ex=EX['core'])
b = Builder()
with b.at(AX):
    for i in range(6): b.pipe(helix(R0, AP * .97, KA, DE, 2.6, 320, 1, i * TAU / 6, arc=(-172, 187)), .022, 6, 'D11_plasma9' if i % 2 else 'D11_plasma6')
S.add(b, 'lines', 'plasma', ex=EX['core'])

# ============================================================ 第一壁 + 包層 (每塊模組：鎢面板格 / 鋰包層 / 屏蔽塊)
NP, NT = 18, 22; SK = {(3, 12), (3, 13), (4, 13), (2, 5)}
b = Builder(); fw = Builder()
with b.at(AX), fw.at(AX):
    for i in range(NP):
        t0 = i * 360 / NP + 2; t1 = t0 + 360 / NP - 1.4; tm = (t0 + t1) / 2
        if abs(tm - 270) < 33: continue
        sk = lambda j, i=i: (i, j) in SK
        tor_blocks(b, dband(R0, AP + .26, AP + .5, KA * .97, DE, t0, t1, 4), *KP, NT, .9, 'D11_blanket', 2, skip=sk)
        tor_blocks(b, dband(R0, AP + .52, AP + .76, KA * .965, DE, t0 + .6, t1 - .6, 4), *KP, NT, 1.4, 'D11_vv', 2, skip=sk)
        for k in range(4):
            w = (t1 - t0) / 4; tor_blocks(fw, dband(R0, AP + .14, AP + .235, KA * .975, DE, t0 + k * w + .18, t0 + (k + 1) * w - .18, 2), *KP, NT * 4, .3, 'D11_wall', 1, skip=lambda j, i=i: (i, j // 4) in SK)
S.add(b, 'blanket', 'blanket', ex=EX['blk'], t=(.35, .9)); S.add(fw, 'firstwall', 'firstwall', ex=(EX['blk'][0] + 3, 0, 11.5), t=(.4, .95))
b = Builder()       # 包層後方的冷卻總管
with b.at(AX):
    for q in np.arange(KP[0] + 1.2, KP[1], 7.5):
        t = np.radians(np.linspace(-52, 232, 40)); aa = AP + .84; P = np.stack([KA * .96 * aa * np.sin(t), R0 + aa * np.cos(t + DE * np.sin(t))], 1); s, c = math.sin(rad(q)), math.cos(rad(q)); b.pipe(np.stack([P[:, 0], P[:, 1] * s, P[:, 1] * c], 1), .042, 6, 'copper')
S.add(b, 'blk_pipes', 'blanket', ex=(EX['blk'][0] + 1.5, 0, 0), t=(.35, .9))

# ============================================================ 真空室 (雙層殼 + 隔板 + 窗口頸)
b = Builder(); a1, a2, a3, a4 = AP + .92, AP + .98, AP + 1.24, AP + 1.3; kv = KA * .955
with b.at(AX):
    dshell(b, dshape(R0, a4, kv, DE, 64), dshape(R0, a3, kv, DE, 64), KP, 128, 'D11_vv'); dshell(b, dshape(R0, a2, kv, DE, 64), dshape(R0, a1, kv, DE, 64), KP, 128, 'D11_vv')
    for i in range(28): t = i * 360 / 28 + 3; b.lathe(dband(R0, a2 - .01, a3 + .01, kv, DE, t - .55, t + .55, 2), KP, 60, 'D11_vv', closed=True, smooth=False)
    for q in np.arange(KP[0] + 11.25, KP[1], 22.5):
        dcoil(b, dshape(R0, a4 + .05, kv, DE, 48), q, .12, .1, 'steel')
PQ = np.arange(KP[0] + 11.25, KP[1], 22.5)
def duct(b, a, r0, r1, z, w, h, t=.09, mat='D11_vv', tilt=0.):
    with b.at(wp(a, r0, z), R('x', tilt)):
        L = r1 - r0
        for sx in (-1, 1): b.box((t, L, h), (sx * (w - t) / 2, L / 2, 0), mat); 
        for sz in (-1, 1): b.box((w, L, t), (0, L / 2, sz * (h - t) / 2), mat)
        for y in np.linspace(.35, L - .15, 4): 
            for sx in (-1, 1): b.box((.1, .1, h + .24), (sx * (w / 2 + .05), y, 0), 'steel')
            for sz in (-1, 1): b.box((w + .24, .1, .1), (0, y, sz * (h / 2 + .05)), 'steel')
for i, a in enumerate(PQ): duct(b, a, R0 + a4 - .05, 11.55, 0, 1.7, 2.0)
for a in PQ: duct(b, a, R0 + .9, 11.4, 4.35, 1.15, .9, tilt=8)
S.add(b, 'vessel', 'vessel', ex=EX['vv'], t=(.25, .85))

# ============================================================ 偏濾器
b = Builder(); bx = -KA * AP - .1; DT = 33
with b.at(AX):
    tor_blocks(b, [(bx - .95, 6.85), (bx - .5, 6.95), (bx - .62, 5.6), (bx - .62, 4.6), (bx - .5, 3.15), (bx - .95, 3.3)], *KP, DT, .8, 'hull_dark', 2)
    for k in range(6):      # 外靶、內靶、圓頂：各切成小鎢塊
        f = lambda A, B_, C, D_, k0, k1: [tuple(np.array(A) * (1 - k1) + np.array(B_) * k1), tuple(np.array(A) * (1 - k0) + np.array(B_) * k0), tuple(np.array(D_) * (1 - k0) + np.array(C) * k0), tuple(np.array(D_) * (1 - k1) + np.array(C) * k1)]
        u0, u1 = k / 6 + .01, (k + 1) / 6 - .01
        tor_blocks(b, f((bx - .5, 6.1), (bx + .42, 6.92), (bx + .42, 7.06), (bx - .5, 6.26), u0, u1), *KP, DT * 6, .16, 'D11_tung', 1)
        tor_blocks(b, f((bx + .42, 3.02), (bx - .5, 3.7), (bx - .5, 3.88), (bx + .42, 3.2), u0, u1), *KP, DT * 4, .2, 'D11_tung', 1)
    tor_blocks(b, [(bx - .6, 5.7), (bx - .02, 5.3), (bx - .02, 4.8), (bx - .6, 4.4)], *KP, DT * 2, .4, 'D11_tung', 1)
    for r in (3.7, 4.3, 5.7, 6.4): b.torus(r, .075, bx - 1.06, KP, 110, 8, 'copper')
    for q in np.arange(KP[0] + 2, KP[1], 7.5): b.rod(pol(q, 6.4, bx - 1.06), pol(q, 6.4, bx - .9), .05, 6, 'copper'); b.rod(pol(q, 4.3, bx - 1.06), pol(q, 4.3, bx - .9), .05, 6, 'copper')
S.add(b, 'divertor', 'divertor', ex=EX['div'], t=(.3, .8))

# ============================================================ D 形線圈 (兩端各一個剖開，看得到導體)
TC, TA, TK, TD = 5.98, 3.93, 1.56, .42; P = dshape(TC, TA, TK, TD, 72); b = Builder(); g = Builder()
off = lambda d, n=72: dshape(TC, TA + d, (TK * TA + d) / (TA + d), TD, n)
with b.at(AX), g.at(AX):
    for i in range(12):
        q = KP[0] + 22.5 * i; e = 1 if i == 0 else -1 if i == 11 else 0
        if e:       # 剖半：外殼只剩背半邊，導體束露出來
            for d in (-.36, .36): dcoil(b, off(d), q + e * 1.6, .1, .55, 'D11_coil')
            dcoil(b, off(0), q + e * 3.2, .82, .1, 'D11_coil')
            for j in range(6):
                dcoil(b, off(-.26 + j * .104), q + e * 1.6, .078, .5 - .03 * (j % 2), 'copper')
        else:
            dcoil(b, P, q, .82, .72, 'D11_coil', .1); dcoil(b, off(.44), q, .1, .4, 'steel')
        for z in (-3.0, -1.0, 1.0, 3.0):       # 線圈間抗扭剪力板
            if i < 11: 
                r = TC + TA * math.cos(math.asin(min(1, abs(z) / (TK * TA))) * 1.0) + .12
                with b.at(polar(q + 11.25, r, z)): b.box((.5, 2 * r * math.sin(rad(11.25)) - .6, .22), mat='steel', bevel=.03)
        with g.at(polar(q, 9.0 if not e else 8.9, -7.55)): g.box((2.6, .5, .8), (0, 0, 0), 'steel', .05); g.box((.3, 1.0, 1.2), (-1.3, 0, 0), 'hull_dark', .05); [g.box((2.0, .04, .9), (0, y, 0), 'D11_vv') for y in (-.36, .36)]      # 重力支撐
S.add(b, 'tf', 'tfcoil', ex=EX['coil'], t=(.1, .65)); S.add(g, 'gravity', 'support', ex=EX['base'], t=(0, .5))

# ============================================================ 水平線圈 (PF)
def pf(b, x, r, w=.46, h=.5):
    with b.at(AX):
        b.tube(r + w, r - w, x - h, x + h, KP, 128, 'D11_coil', .06)
        for q, sg in ((KP[0], -1), (KP[1], 1)):       # 切面上的導體格
            s, c = math.sin(rad(q)), math.cos(rad(q)); t = np.array([0, c, -s]) * sg
            for i in range(5):
                for j in range(5):
                    rr = r - w * .74 + i * w * 1.48 / 4; xx = x - h * .74 + j * h * 1.48 / 4; p = np.array([xx, rr * s, rr * c]); b.beam(p, p + t * .025, .13, .13, 'copper')
        for q in np.arange(KP[0], KP[1] + 1, 22.5):
            with b.at(polar(min(max(q, KP[0] + 1.6), KP[1] - 1.6), r, x)): b.box((h * 2 + .2, .5, .1), (0, 0, w + .03), 'steel', .02); b.box((h * 2 + .2, .5, .1), (0, 0, -w - .03), 'steel', .02); [b.box((.08, .5, 2 * w + .1), (sx * (h + .06), 0, 0), 'steel', .02) for sx in (-1, 1)]
for nm, sg in (('up', 1), ('dn', -1)):
    b = Builder(); [pf(b, sg * x, r) for x, r in ((7.35, 3.5), (6.35, 7.7), (2.9, 10.65))]; S.add(b, f'pf_{nm}', 'pfcoil', ex=(EX['coil'][0], 0, 9 * sg), t=(.05, .6))

# ============================================================ 中央螺線管
b = Builder()
with b.at(AX):
    for i in range(6):
        x = -5.55 + i * 1.87; cut = i in (2, 3); ar = KP if cut else (0, 360)
        for k in range(5): b.tube(.58 + (k + 1) * .17, .58 + k * .17 + .03, x, x + 1.72, ar, 56, 'copper')
        for z in np.arange(.14, 1.7, .24): b.tube(1.455, 1.42, x + z, x + z + .03, ar, 56, 'steel')
        for z in (-.05, 1.72): b.tube(1.46, .55, x + z, x + z + .05, ar, 56, 'paint_dark')
    for q in range(0, 360, 40): b.rod(pol(q, .42, -6.6), pol(q, .42, 6.7), .08, 8, 'steel')
    for x0, x1 in ((5.75, 6.1), (-6.1, -5.75)): b.tube(1.62, .3, x0, x1, seg=48, mat='D11_coil', bevel=.05)
    for q in range(0, 360, 60): b.pipe([pol(q, 1.2, 6.1), pol(q, 1.2, 7.0), pol(q, 2.0, 7.6), pol(q, 2.0, 8.3)], .11, 8, 'copper', bend=.4)
S.add(b, 'cs', 'solenoid', ex=EX['cs'], t=(.3, .85))

# ============================================================ 低溫恆溫器 (筒身、頂蓋、底座)
CK = (-49., 176.5)
b = Builder()
with b.at(AX):
    b.shell([(-8.7, 11.9), (8.0, 11.9)], .14, CK, 128, 'paint_white', inner='foil_silver')
    for x in (-8.55, -5.6, -2.0, 2.0, 5.6, 7.9): b.tube(12.18, 11.88, x - .09, x + .09, CK, 128, 'paint_white')
    for q in np.arange(CK[0] + 2.75, CK[1], 11.25 / 2):
        if min(abs(q - PQ)) < 5: 
            for x0, x1 in ((-8.5, -1.4), (5.1, 7.9)): b.beam(pol(q, 12.02, x0), pol(q, 12.02, x1), .24, .1, 'paint_white')
        else: b.beam(pol(q, 12.02, -8.5), pol(q, 12.02, 7.9), .24, .1, 'paint_white')
    for q in PQ:
        if not CK[0] + 5 < q < CK[1] - 5: continue
        with b.at(polar(q, 12.0, 0)): b.box((2.7, 2.4, .5), (0, 0, .1), 'D11_vv', .06); b.box((2.0, 1.7, .2), (0, 0, .38), 'paint_grey', .04); [b.box((.09, .09, .1), (sx * 1.2, y, .38), 'hull_dark') for sx in (-1, 1) for y in np.linspace(-1, 1, 7)]
        with b.at(polar(q, 12.0, 4.9)): b.box((1.3, 1.5, .5), (0, 0, .1), 'D11_vv', .05); b.box((.9, 1.1, .2), (0, 0, .38), 'paint_grey', .04)
S.add(b, 'cryostat', 'cryostat', ex=EX['cryo'], t=(0, .5))
b = Builder()
with b.at(AX):
    b.shell([(8.02, 11.9), (8.35, 11.9), (9.1, 10.6), (9.75, 7.6), (10.0, 4.2), (10.05, 2.6)], .14, CK, 128, 'paint_white', inner='foil_silver'); b.tube(12.3, 11.7, 8.0, 8.2, CK, 128, 'D11_vv', .03)
    for q in np.arange(CK[0] + 1, CK[1], 3.75): b.rod(pol(q, 12.12, 7.86), pol(q, 12.12, 8.36), .055, 6, 'hull_dark')
    for q in np.arange(CK[0] + 5, CK[1], 15): b.pipe([pol(q, 11.75, 8.55), pol(q, 10.6, 9.25), pol(q, 7.6, 9.9), pol(q, 4.2, 10.15), pol(q, 2.8, 10.2)], .12, 6, 'paint_white')
    b.tube(2.9, 2.5, 9.9, 10.3, seg=56, mat='D11_vv', bevel=.04)
S.add(b, 'lid', 'cryostat', ex=(EX['cryo'][0], 0, 7), t=(0, .5))

# ============================================================ 底座
b = Builder()
with b.at(AX):
    b.tube(12.6, 2.0, -9.6, -8.75, (-60, 187.5), 128, 'concrete', .06); b.tube(12.6, 2.0, -9.6, -9.25, CT, 90, 'concrete', .04); b.tube(19.2, 0, -10.3, -9.6, seg=120, mat='concrete_dark', bevel=.08)
    b.tube(12.95, 12.75, -9.6, -9.57, seg=120, mat='caution'); b.tube(9.9, 8.1, -8.75, -8.6, KP, 100, 'steel')
S.add(b, 'base', 'support', ex=EX['base'], t=(0, .5))
b = Builder()       # 生物屏蔽牆 (後方，切開)
with b.at(AX):
    b.tube(17.0, 15.4, -9.6, 1.0, (48, 128), 140, 'concrete'); b.tube(17.0, 15.4, 1.0, 5.2, (66, 112), 140, 'concrete')
    for x in np.arange(-9, 1, .55): b.torus(15.38, .03, x, (48.4, 127.6), 100, 5, 'steel')
S.add(b, 'bioshield', 'support', ex=(0, 16, -13), t=(0, .5))

# ============================================================ 走道 (三層) + 樓梯
b = Builder(); LV = (-4.6, 1.75, 6.9); GA = (-44., 171.)
for z, (g0, g1) in zip(LV, (GA, (-44, 171), (0, 150))):
    with b.at(AX): b.tube(14.0, 12.5, z - .16, z - .04, (g0, g1), 120, 'frame_dark'); b.tube(14.06, 13.96, z - .2, z + .12, (g0, g1), 120, 'paint_yellow'); b.tube(12.52, 12.44, z - .2, z + .08, (g0, g1), 120, 'paint_yellow')
    q = np.arange(g0, g1 + .01, 1.0); rods(b, [W(a, 12.52, z) for a in q], [W(a, 13.95, z) for a in q], .018, 4, 'steel')
    q = np.linspace(g0, g1, int((g1 - g0) / 5) + 1)
    for h in (.55, 1.08): b.pipe([W(a, 13.98, z + h) for a in np.linspace(g0, g1, 90)], .026, 6, 'paint_yellow')
    rods(b, [W(a, 13.98, z) for a in q], [W(a, 13.98, z + 1.08) for a in q], .024, 5, 'paint_yellow')
    for a in (g0, g1): b.railing([W(a, 12.6, z), W(a, 13.95, z)], h=1.08, step=.7, mat='paint_yellow')
for a in np.arange(-40, 172, 22): b.beam(W(a, 13.9, -9.6), W(a, 13.9, 1.6 if a < 0 or a > 150 else 6.75), .22, .22, 'frame')
def stair(b, a0, a1, z0, z1, r=14.6, n=30):
    for i in range(n):
        q = a0 + (a1 - a0) * (i + .5) / n; z = z0 + (z1 - z0) * (i + 1) / n
        with b.at(wp(q, r, z)): b.box((.3, .95, .05), (0, 0, 0), 'steel')
    for rr in (r - .5, r + .5):
        P = [W(a0 + (a1 - a0) * t, rr, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 16)]; b.pipe(P, .06, 6, 'paint_yellow'); b.pipe(np.array(P) + (0, 0, 1.0), .026, 6, 'paint_yellow'); rods(b, P[::2], np.array(P[::2]) + (0, 0, 1.0), .022, 5, 'paint_yellow')
stair(b, 136, 168, -9.6, -4.6); stair(b, 168, 128, -4.6, 1.75); stair(b, -6, -40, -9.6, -4.6); stair(b, -40, 0, -4.6, 1.75); stair(b, 112, 148, 1.75, 6.9)
S.add(b, 'walkway', 'walkway', ex=EX['base'], t=(0, .5))

# ============================================================ 中性束注入器 (右側)
b = Builder(); NA = PQ[-1]
with b.at(wp(NA, 12.2, 0), R('z', 90)):       # 局部 +X = 朝外
    b.box((.5, 2.3, 2.6), (.1, 0, 0), 'steel', .05); b.cyl(.62, .3, 1.6, 28, 'D11_vv'); [b.torus(.68, .06, .55 + i * .16, seg=28, tube=6, mat='steel') for i in range(6)]
    b.tube(1.5, 1.36, 1.6, 6.4, (-100, 200), 56, 'paint_white'); [b.tube(1.62, 1.48, x - .07, x + .07, (-100, 200), 56, 'D11_vv') for x in (1.65, 3.2, 4.8, 6.35)]; b.tube(1.5, .6, 1.6, 1.7, seg=48, mat='paint_white')
    for y in np.linspace(-.8, .8, 7): b.box((1.6, .05, 1.7), (2.8, y, 0), 'copper')        # 中和器／離子回收板
    for i in range(5): b.box((.06, 1.9 - .1 * i, 1.9 - .1 * i), (4.3 + i * .22, 0, 0), 'steel')      # 加速電極
    b.cyl(1.15, 5.5, 6.9, 36, 'paint_orange', .1); b.cyl(.6, 6.9, 7.5, 24, 'hull_dark', .05)
    for i in range(6): b.torus(.7 - .02 * i, .07, 7.6 + i * .16, seg=28, tube=8, mat='D11_blanket')
    b.cyl(.35, 7.5, 8.7, 20, 'copper', .05)
    for x in (2.2, 5.6): 
        for y in (-.9, .9): b.beam((x, y, -9.55), (x, y * .8, -1.35), .26, .26, 'frame')
        b.beam((x, -.9, -5), (x, .9, -5), .18, .18, 'frame')
    b.beam((2.2, -.9, -9), (5.6, -.9, -2), .14, .14, 'frame'); b.beam((2.2, .9, -9), (5.6, .9, -2), .14, .14, 'frame')
    b.lathe([(-5.6, .2), (3.6, .3), (3.6, 0), (-5.6, 0)], seg=16, mat='D11_veil')
S.add(b, 'nbi', 'heating', ex=EX['nbi'], t=(.05, .6))

# ============================================================ 微波加熱 (左側) + 彈丸注入
b = Builder(); EA = PQ[1]
for i in range(8):
    y = (-.6 + .4 * (i % 4)); z = .35 if i < 4 else -.35; m = wp(EA, 0, 0); f = lambda *p: (m @ np.array([*p, 1]))[:3]
    gx = -2.4 + 1.6 * (i % 4); gy = 16.2 if i < 4 else 14.8 + 0; gz = -6.2
    b.pipe([f(y, 11.3, z), f(y, 13.0 + .28 * (i // 4), z), f(y, 14.35 + .3 * (i // 4), z), f(gx, 15.6, 1.0 + .45 * (i // 4) - 1.2), f(gx, 15.6 + (.0 if i < 4 else 1.0), -3.2)], .11, 10, 'brass', bend=.6)
for i in range(4):
    for k in (0, 1):
        with b.at(wp(EA, 15.6 + k * 1.0, -9.6), T(-2.4 + 1.6 * i, 0, 0), R('y', -90)):
            b.cyl(.36, 0, .5, 18, 'hull_dark'); b.cyl(.2, .5, 2.2, 16, 'D11_blanket'); b.cyl(.42, 2.2, 3.9, 22, 'steel', .06); [b.torus(.42, .05, 2.4 + j * .26, seg=22, tube=6, mat='copper') for j in range(6)]; b.cyl(.26, 3.9, 5.2, 18, 'paint_white', .05); b.cyl(.16, 5.2, 6.4, 14, 'brass')
with b.at(wp(EA, 16.1, -9.6)): b.box((7.2, 2.4, .3), (0, 0, .0), 'paint_dark', .05, base=True)
S.add(b, 'ech', 'heating', ex=EX['ec'], t=(0, .5))
b = Builder(); QA = 63.75
with b.at(wp(QA, 13.2, 8.0)): b.box((1.5, 1.1, 1.3), (0, 0, 0), 'paint_white', .06); b.box((1.0, .05, .5), (0, .56, .2), 'screen'); b.sphere(.42, (0, -.1, 1.0), 20, 'steel')
b.pipe([W(QA, 12.7, 8.2), W(QA, 11.9, 8.9), W(QA, 9.0, 8.2), W(QA, R0 + 1.2, 5.4), W(QA, R0 + .5, 3.0)], .07, 8, 'accent_blue', bend=1.2); b.pipe([W(QA + 1.5, 12.7, 8.2), W(QA + 1.5, 11.9, 8.9), W(QA + 1.5, 9.0, 8.2), W(QA + 1.5, R0 + 1.2, 5.4), W(QA + 1.5, R0 + .5, 3.0)], .07, 8, 'accent_blue', bend=1.2)
S.add(b, 'pellet', 'heating', ex=(9, 8, 9), t=(0, .5))

# ============================================================ 冷卻環管
b = Builder()
with b.at(AX):
    for r, x, m, w in ((13.0, -7.9, 'foil_silver', .3), (13.0, -6.9, 'copper', .3), (11.1, 7.2, 'foil_silver', .2)): b.torus(r, w, x, (-46, 174), 130, 12, m)
for i, a in enumerate(PQ):
    if not -44 < a < 172: continue
    b.pipe([W(a - 2.5, 13.0, -7.9), W(a - 2.5, 12.6, -5.8), W(a - 2.5, 12.45, -1.0)], .14, 8, 'foil_silver', bend=.4); b.pipe([W(a + 2.5, 13.0, -6.9), W(a + 2.5, 12.6, -5.4), W(a + 2.5, 12.45, -1.0)], .14, 8, 'copper', bend=.4)
for a, x, m in ((95, -7.9, 'foil_silver'), (85, -6.9, 'copper')): b.pipe([W(a, 13.0, x), W(a, 14.8, x), W(a, 14.8, 7.5), W(a, 18.5, 8.2)], .34, 14, m, bend=1.)
S.add(b, 'cooling', 'cooling', ex=(0, 8, -13), t=(0, .5))

# ============================================================ 遙控搬運車：夾著一塊包層模組
b = Builder(); RM = T(11.6, -8.6, -9.6) @ R('z', 160)
with b.at(RM):
    b.box((3.4, 1.9, .5), (0, 0, .35), 'paint_dark', .08, base=True); b.box((3.5, .3, .62), (0, .98, .08), 'rubber', .1, base=True); b.box((3.5, .3, .62), (0, -.98, .08), 'rubber', .1, base=True); b.box((1.1, 1.5, .7), (-1.0, 0, .85), 'paint_orange', .1, base=True)
    for y in (-.5, .5): b.box((.1, .3, .16), (1.72, y, .6), 'light_white')
    b.rod((.5, 0, .8), (.5, 0, 1.5), .62, 24, 'paint_orange'); J = [(.5, 0, 1.6), (-.6, 0, 4.0), (2.0, 0, 5.6), (3.6, 0, 5.0)]
    for i, (p, q) in enumerate(zip(J, J[1:])): 
        for y in (-.22, .22): b.beam(np.array(p) + (0, y, 0), np.array(q) + (0, y, 0), .16, .5 - .1 * i, 'paint_white', .03)
        b.rod(np.array(p) + (0, -.42, 0), np.array(p) + (0, .42, 0), .36 - .05 * i, 20, 'paint_orange')
    b.rod((3.6, -.3, 5.0), (3.6, .3, 5.0), .24, 18, 'paint_orange'); b.rod((.3, .0, 2.4), (.6, 0, 4.7), .09, 10, 'steel'); b.pipe([(.4, .35, 1.8), (-.9, .4, 4.0), (.6, .42, 5.2), (2.0, .36, 6.0), (3.4, .3, 5.2)], .05, 6, 'rubber', bend=.5)
    b.box((.3, .9, .9), (3.95, 0, 5.0), 'steel', .05)
    with b.at(T(4.42, 0, 5.0)):
        b.box((.5, 1.6, 1.15), (0, 0, 0), 'D11_blanket', .05); [b.box((.1, .17, .2), (.3, -.7 + j * .2, -.45 + k * .225), 'D11_wall', .01) for j in range(8) for k in range(5)]
S.add(b, 'handler', 'robot', ex=(3, -7, -13), t=(0, .5))

# ============================================================ 工程師、控制台
b = Builder()
suit(b, W(-22, 13.2, -4.6), 200, 'stand', acc='paint_blue'); suit(b, W(-34, 13.3, 1.75), 160, 'work'); suit(b, W(-30, 13.4, 1.75), 210, 'work', acc='paint_blue'); suit(b, W(160, 13.2, 1.75), 0, 'walk'); suit(b, W(166, 13.3, -4.6), 40, 'stand'); suit(b, W(62, 13.6, 6.9), 180, 'work'); suit(b, W(100, 13.3, 6.9), 120, 'walk', acc='paint_blue')
suit(b, (5.6, -12.2, -9.6), -30, 'work'); suit(b, (-2.6, -14.0, -9.6), 10, 'stand', acc='paint_blue'); suit(b, (-3.8, -13.7, -9.6), -20, 'work')
suit(b, (2.2, -6.6, -9.25), 30, 'work'); suit(b, (-7.6, -12.6, -9.6), 35, 'walk')
S.add(b, 'crew', 'walkway', ex=EX['base'], t=(0, .5))
b = Builder()
with b.at(T(4.9, -13.4, -9.6), R('z', 150)):
    b.box((2.4, .8, .95), (0, 0, 0), 'paint_grey', .05, base=True)
    for x in (-.75, 0, .75):
        with b.at(T(x, .12, 1.0), R('x', -14)): b.box((.7, .05, .5), (0, 0, .28), 'paint_dark', .02); b.box((.64, .01, .44), (0, -.032, .28), 'screen'); b.box((.64, .01, .44), (0, .032, .28), 'screen')
for x, y in ((-3.2, -12.6), (-2.0, -12.9)): b.box((1.0, .7, .8), (x, y, -9.6), 'paint_orange' if x < -3 else 'paint_blue', .05, base=True)
S.add(b, 'console', 'walkway', ex=EX['base'], t=(0, .5))

S.light((3.2, -8.6, .3), '#c79bff', 1.2, 13); S.light((1.5, -13, 6), '#fff0dc', 1.2, 18); S.light((-14, -9, -1), '#e6efff', .9, 16); S.light((13, -8, -4), '#ffe9cc', .9, 15)
S.view('hero', target=(.4, 0, -1.2), dist=76, az=-62, el=17)
S.view('ex', target=(0, 0, 1), dist=176, az=-74, el=14, explode=1)
S.view('close', target=(3.0, -4.2, .2), dist=22, az=-60, el=14)
S.view('low', target=(1, -8, -4), dist=34, az=-75, el=6)
S.view('back', target=(0, 0, -1), dist=74, az=70, el=20)
