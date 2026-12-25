"""M07 船塢 — 52×52×44 單位 (5.2×5.2×4.4 km) 的方形乾塢。
內部分成：下層補給艙 (z<-18.6)、主船塢塢底 (z=-18, 前半)、舾裝碼頭台地 (z=-14, 後半)、背牆機庫 (y>15)、屋頂飛行甲板。"""
import math
import numpy as np
import shiplib as S
from shiplib import *
import kit_c as K
from kit_c import Loft, wall, minus, mondrian, tiles, xprism, yprism, bell, digits, robot_arm

RNG = np.random.default_rng(7)
def M_(n, base, **k): S.MATS['M07_' + n] = {**S.MATS[base], **k}
M_('white', 'hull_white', tile=2.4); M_('grey', 'hull_grey', tile=2.0); M_('orange', 'accent', tile=2.0)
M_('primer', 'hull_grey', color='#8d9862', metal=.15, tile=1.6); M_('inner', 'hull_grey', color='#a3a8aa', metal=.2, tile=5)
M_('deck', 'concrete', color='#6f7376', tile=4); M_('deckline', 'paint_yellow', tile=2)
S.MATS['M07_glow'] = dict(color='#b9b2a2', rough=1, metal=0, tex=None, tile=4, emissive='#ffdcae', estr=.45)
W, G, A, P, IN, DK = 'M07_white', 'M07_grey', 'M07_orange', 'M07_primer', 'M07_inner', 'M07_deck'
SH = (W, G, A)
FL, TR = -18., -14.                       # 塢底、台地
RIB = [-20.6, -12.36, -4.12, 4.12, 12.36, 20.6]
OX, OZ0, OZ1 = 17., -16.6, 11.4           # 正面大開口
Y0 = 4.6                                  # 屋頂剖面線

S.spine(-22, 22)
S.collar(-22, ex=(-30, 0, 0), t=(.05, .5)); S.collar(22, ex=(30, 0, 0), t=(.05, .5))


EXT = {IN: 'hull_dark', W: 'hull_white', G: 'hull_grey', 'frame_dark': 'hull_dark', 'frame': 'hull_dark', 'frame_white': 'hull_white', A: 'accent', 'hull_black': 'hull_dark', 'light_white': 'light_warm'}
INT = {'hull_white': W, 'hull_grey': G, 'accent': A, 'ceramic_black': 'hull_black', 'frame_white': W}
SHIPM = {'hull_white': W, 'hull_grey': G, 'accent': A, 'frame': 'hull_black', 'frame_white': W, 'steel': 'hull_black', 'hull_dark': 'hull_black', 'frame_dark': 'hull_black', 'ceramic_black': 'hull_black', 'caution': A}
def ADD(b, name, part, m=None, **k):
    """加入物件前先合併近似材質，減少 draw call"""
    d = dict(EXT if k.get('ext') else INT); d.update(m or {}); return S.add(K.remap(b, d), name, part, **k)

# ================================================================ 外骨架
def ring_path(h, c, which, z_front_low=None):
    """八角環路徑 (y,z)；which: keep / top (正面開口上方+屋頂前半) / low (開口下緣)"""
    zc = -h + c
    def zfl(z): return -h if z > zc else -h + (zc - z)      # 正面在高度 z 的 y (含倒角)
    if which == 'keep': return [(Y0, h), (h - c, h), (h, h - c), (h, -h + c), (h - c, -h), (-h + c, -h), (zfl(FL - .6), FL - .6)]
    if which == 'top': return [(-h, z_front_low), (-h, h - c), (-h + c, h), (Y0, h)]
    if which == 'low': return [(zfl(FL - .6), FL - .6), (-h, zc) if FL - .6 < zc else (-h, FL - .6), (-h, OZ0)]
def ring(b, x, which, zl=None):
    o, i = ring_path(26, 6.2, which, zl), ring_path(23.1, 5.3, which, zl); o1, i1 = ring_path(25.5, 6.0, which, zl), ring_path(23.6, 5.45, which, zl)
    xprism(b, o + o1[::-1], x - .85, x + .85, 'hull_grey', .08); xprism(b, i1 + i[::-1], x - .7, x + .7, 'frame'); xprism(b, o1 + i1[::-1], x - .3, x + .3, 'frame_dark')
    for (p, q) in zip(o1, o1[1:]):                         # 腹板加強肋
        p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); n = int(L / 2.4); d = (q - p) / L; nr = np.array([d[1], -d[0]]); nr = nr if nr @ p < 0 else -nr
        for k in range(n):
            c = p + d * (k + .5) * L / n
            b.beam((x, *c), (x, *(c + nr * 1.9)), .9, .22, 'frame')
b = Builder()
for x in RIB: ring(b, x, 'keep')
ADD(b, 'ribs_keep', 'frame', {'frame': 'frame_dark', 'frame_dark': 'frame_dark'}, ext=True)
b = Builder()
for i, x in enumerate(RIB):
    ring(b, x, 'top', OZ0 if i in (0, 5) else OZ1 + .6)
    if i in (0, 5): ring(b, x, 'low')
for z in (OZ0 - .35, OZ1 + .35): b.box((2 * OX + 5.6, 2.4, .9), (0, -24.8, z), 'hull_grey', .12)
for s in (-1, 1): b.box((.9, 2.4, OZ1 - OZ0 + 1.4), (s * (OX + .4), -24.8, (OZ0 + OZ1) / 2), 'hull_grey', .12)
ADD(b, 'ribs_cut', 'frame', {'frame': 'frame_dark', 'frame_dark': 'frame_dark'}, cut=True, ext=True)
b = Builder()                                              # 牆內縱樑 (拆掉裝甲才看得到)
for y, z in ((18.4, 24.2), (24.2, 18.4), (24.4, 0), (24.4, 10), (24.4, -10), (24.2, -18.4), (18.4, -24.2), (0, -24.4), (10, -24.4), (-10, -24.4), (8, 24.2)): b.truss((-20.6, y, z), (20.6, y, z), 1.25, 20, .1, 'frame', seg=4)
ADD(b, 'longerons', 'frame')
b = Builder()
for y, z in ((-24.2, 13.4), (-24.1, 18.2), (-18.2, 24.1), (-9, 24.2)): b.truss((-20.6, y, z), (20.6, y, z), 1.25, 20, .1, 'frame', seg=4)
ADD(b, 'longerons_cut', 'frame', cut=True)

# ================================================================ 裝甲外殼
HB, CB = 25.0, 5.75; FLT = HB - CB; DCH = (HB + FLT) / math.sqrt(2); WCH = CB * math.sqrt(2)
def side(ang, off=0.): return R('x', -ang) @ T(0, 0, (HB if ang % 90 == 0 else DCH) + off)
def bays(): return [(a + .95, c - .95) for a, c in zip(RIB, RIB[1:])]
def armour(b, ang, y0, y1, holes=(), seed=0, mats=('hull_white',) * 6 + (W, W, 'hull_grey'), lo=1.7, hi=3.9, skin=True, h=.34, liner=IN):
    with b.at(side(ang)):
        for r in minus((-21.4, y0, 21.4, y1), holes):
            if skin: b.box((r[2] - r[0], r[3] - r[1], .3), ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, -.15), 'hull_dark'); b.box((r[2] - r[0], r[3] - r[1], .25), ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, -2.0), liner)
        for i, (a, c) in enumerate(bays()): wall(b, (a, y0 + .1, c, y1 - .1), holes, lo, hi, h, .1, mats, seed * 10 + i)

ports = [(x, z) for x in np.arange(-18, 18.1, 3.0) if min(abs(x - r) for r in RIB) > 1.6 for z in (-5.6, -2.6, 9.4, 12.4)]
b = Builder(); hol = [(-x - .95, z - .7, -x + .95, z + .7) for x, z in ports]
hol = [(a, -d, c, -e) for a, e, c, d in hol]               # 後牆局部 Y = -z
armour(b, 90, -FLT, FLT, hol, 1); armour(b, 45, -WCH / 2, WCH / 2, seed=2, lo=2, hi=5); armour(b, 135, -WCH / 2, WCH / 2, seed=3, lo=2, hi=5)
with b.at(side(90)):
    for a, e, c, d in hol: b.box((1.9, 1.4, .1), ((a + c) / 2, (d + e) / 2, .02), 'hull_dark'); b.box((1.5, .12, .1), ((a + c) / 2, d - .3, .1), 'light_warm')
ADD(b, 'armor_back', 'armor', ex=(0, 30, 0), t=(0, .4), ext=True)
b = Builder(); hol = [(-15, -8, -5, 8), (5, -8, 15, 8)]; armour(b, 180, -FLT, FLT, hol, 4)
with b.at(side(180)):                                      # 船底大型貨運艙門
    for a, e, c, d in hol:
        m = (a + c) / 2; b.box((c - a, d - e, .2), (m, 0, -.1), 'hull_dark')
        for s in (-1, 1):
            wall(b, (m + min(0, s * 4.85), e + .2, m + max(0, s * 4.85), d - .2), (), 2.4, 5, .3, .12, ('hull_grey',), int(m + 50 + s)); b.box((.3, d - e - .4, .5), (m + s * .3, 0, .2), 'caution')
ADD(b, 'armor_bottom', 'armor', ex=(0, 0, -26), t=(0, .4), ext=True)
b = Builder(); armour(b, 225, -WCH / 2, WCH / 2, seed=5, lo=2, hi=5); ADD(b, 'armor_lowfront', 'armor', ex=(0, -16, -20), t=(0, .4), cut=True, ext=True)

# 屋頂：後半是飛行甲板 (保留)，前半可拆
b = Builder(); armour(b, 0, Y0, FLT, seed=6, mats=('hull_grey', DK, DK), lo=2, hi=4.2, h=.16)
with b.at(T(0, 0, 0)): b.box((42.8, .5, 2.4), (0, Y0 + .25, 24), 'frame_dark')
for y in (9, 14):
    for x in np.arange(-18, 19, 4.): b.box((2.4, .5, .12), (x, y, 22.8), 'light_white')
ADD(b, 'roof_keep', 'armor', {}, ex=(0, 4, 21), t=(0, .4), ext=True)
b = Builder(); hol = [(-9, -13, 9, -1)]; armour(b, 0, -FLT, Y0, hol, 7); armour(b, 315, -WCH / 2, WCH / 2, seed=8, lo=2, hi=5)
with b.at(side(0)):                                        # 屋頂吊裝口
    b.box((18, 12, .2), (0, -7, -.2), 'hull_dark')
    for s in (-1, 1): wall(b, (min(0, s * 8.7), -12.7, max(0, s * 8.7), -1.3), (), 2.5, 5, .3, .12, ('hull_grey', G), 40 + s); b.box((.35, 11.6, .55), (s * .32, -7, .2), 'caution')
ADD(b, 'roof_cut', 'armor', ex=(0, -10, 21), t=(0, .4), cut=True, ext=True)

# 正面牆：上段 / 左右側柱
b = Builder(); hol = [(-18.6, 15.2, -13.6, 16.6), (-11.2, 15.2, -5.4, 16.6), (5.4, 15.2, 11.2, 16.6)]; armour(b, 270, OZ1 + .8, FLT, hol, 9, lo=1.2, hi=3.2)
with b.at(side(270)):
    for a, e, c, d in hol: b.box((c - a, d - e, .25), ((a + c) / 2, (d + e) / 2, .0), 'shipwin'); b.box((c - a, .18, .4), ((a + c) / 2, d, .15), 'frame_white')
    with b.at(T(13.6, 13.0, .3)): digits(b, '07', 4.6, 'accent', .3)
with b.at(side(270)):
    for s in (-1, 1):
        a, c = sorted((s * (OX + .8), s * 21.4)); b.box((c - a, OZ1 - OZ0, .3), ((a + c) / 2, (OZ0 + OZ1) / 2, -.15), 'hull_dark'); wall(b, (min(s * 18, s * 19.6), OZ0, max(s * 18, s * 19.6), OZ1), (), 1.2, 3, .34, .1, (W, 'hull_grey'), 60 + s)
ADD(b, 'front', 'armor', ex=(0, -20, 0), t=(0, .4), cut=True, ext=True)


# ================================================================ 端牆 (中央留 r=10 給對接環)
RH = 10.15
def arc(a0, a1, n): return [(RH * math.sin(rad(a)), RH * math.cos(rad(a))) for a in np.linspace(a0, a1, n)]
aT = math.degrees(math.asin(4.6 / RH))
keep = [(4.6, 24.9), (19.2, 24.9), (24.9, 19.2), (24.9, -19.2), (19.2, -24.9), (-19.2, -24.9), (-24.9, -19.2), (-24.9, -18.6), (-10.2, -18.6)] + arc(225, aT, 25)
cut = [(-10.2, -18.6), (-24.9, -18.6), (-24.9, 19.2), (-19.2, 24.9), (4.6, 24.9)] + arc(aT, -135, 22)
def in_cut(y, z): return y < 4.6 and z > -18.6 and not (y > -10.2 + (z + 18.6) * .26 and z < 0)
def end_tiles(b, s, cutpart, inside=False):
    rects = [r for r in mondrian(-24.6, -24.6, 24.6, 24.6, 1.6, 4.2, np.random.default_rng(3 if s > 0 else 4))]; ok = []
    for r in rects:
        cy, cz = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2; w = max(abs(r[0]), abs(r[2])); h = max(abs(r[1]), abs(r[3])); q = math.hypot(max(0, r[0], -r[2]), max(0, r[1], -r[3])); yy = cy * s
        if w + h < 24.6 + 19.2 and q > 11.0 and in_cut(yy, cz) == cutpart and not (abs(cy * s - 4.6) < (r[2] - r[0]) / 2 and cz > 0 and False): ok.append(r)
    with b.at(K.face('px' if s > 0 else 'nx', 21.2)): tiles(b, ok, .3, .1, .06, ('hull_white',), np.random.default_rng(5))
def ring_seg(b, s, a0, a1):
    n = max(1, round((a1 - a0) / 15)); e = np.linspace(a0, a1, n + 1); xa, xb = sorted((s * 21.2, s * 21.9))
    for i in range(n): b.tube(13.4, 10.5, xa, xb, (e[i] + .4, e[i + 1] - .4), 72, 'hull_grey' if i % 2 else 'hull_white', .06)
for s in (-1, 1):
    x0, x1 = sorted((s * 20.0, s * 21.2)); xi = s * 20.0
    b = Builder(); xprism(b, keep, x0, x1, 'hull_dark'); end_tiles(b, s, False); ring_seg(b, s, 28, 228); ADD(b, f'end_keep_{s}', 'armor', {'hull_grey': 'hull_dark'}, ex=(s * 25, 0, 0), t=(.05, .5), ext=True)
    b = Builder(); xprism(b, cut, x0, x1, 'hull_dark'); end_tiles(b, s, True); ring_seg(b, s, -130, 26); ADD(b, f'end_cut_{s}', 'armor', {'hull_grey': 'hull_dark'}, ex=(s * 25, -8, 0), t=(.05, .5), cut=True, ext=True)
    b = Builder()                                          # 端牆內側：設備面板與投光燈
    with b.at(K.face('nx' if s > 0 else 'px', -20.0)):
        r = [q for q in mondrian(-22, -13.6, 22, 21, 1.5, 4.5, np.random.default_rng(9 + s)) if math.hypot(max(0, q[0], -q[2]), max(0, q[1], -q[3])) > RH + .2 and (-s * (q[0] + q[2]) / 2) > 5.2 and max(abs(q[0]), abs(q[2])) + max(abs(q[1]), abs(q[3])) < 41]
        tiles(b, r, .25, .12, .05, (IN, 'tech', IN), np.random.default_rng(2)); b.boxes(xf([((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, .3) for q in r[::3]]), (1.0, .14, .08), 'light_white')
    b.tube(RH + .5, RH - .35, *sorted((s * 19.7, s * 20.1)), (18, 220), 48, 'frame_white')
    ADD(b, f'end_in_{s}', 'armor', ex=(s * 25, 0, 0), t=(.05, .5))

# ================================================================ 滑動艙門 (左右各三片伸縮)
for s in (-1, 1):
    b = Builder(); H = OZ1 - OZ0 + .2; zc = (OZ0 + OZ1) / 2
    lv = [(17.4, 12.8, -25.9), (13.6, 10.0, -26.6), (10.8, 7.4, -27.3)] if s > 0 else [(17.4, 14.4, -25.9), (15.2, 12.4, -26.6), (13.2, 10.4, -27.3)]
    for i, (xa, xb, y) in enumerate(lv):
        w = xa - xb; cx = s * (xa + xb) / 2; b.box((w, .45, H), (cx, y, zc), 'hull_dark', .05)
        with b.at(T(cx, y - .22, zc) @ K.XZ):
            wall(b, (-w / 2 + .1, -H / 2 + .1, w / 2 - .1, H / 2 - .1), (), 1.4, 3.4, .16, .12, (W, 'hull_grey', W), 70 + i + s, bevel=.05)
            for z in np.linspace(-H / 2 + 2, H / 2 - 2, 6): b.box((w - .1, .3, .3), (0, z, .22), 'frame', .05)
        e = s * xb; b.box((.35, .62, H), (e + s * .17, y - .02, zc), 'caution', .05); b.boxes(xf([(e + s * .55, y - .42, z) for z in np.arange(-15, 11, 2.6)]), (.14, .1, .9), 'light_white')
    for z in (OZ0 - .1, OZ1 + .1): b.box((14.5, 2.2, .35), (s * 14, -26.4, z - .1), 'frame', .05)
    b.boxes(xf([(s * x, -27.2, z) for x in np.arange(8, 21, 2.2) for z in (OZ0 - .75, OZ1 + .35)]), (.5, .5, .5), 'accent')
    ADD(b, f'door_{s}', 'doors', {'light_white': 'accent'}, ex=(s * 35, -14, -4), t=(0, .35), cut=True, ext=True)

# ================================================================ 對接臂與停靠船
CV = K.remap(K.corvette(9., mats=SH), dict(glass_dark='hull_black', ceramic_black='hull_black', hull_dark='hull_black', frame_dark='hull_black', steel='frame', hull_warm=G, radiator_cold=G, shipwin=W))
CV7 = K.remap(K.corvette(7.6, mats=SH), dict(hull_dark='hull_black', glass_dark='hull_black', ceramic_black='hull_black', frame_dark='hull_black', steel='frame', hull_white=W, radiator_cold='frame'))
def dockarm(b, p, d, n=3.4, w=.8):
    """自艦體伸出的伸縮對接臂：底座 → 桁架 → 登船筒 → 環形接頭"""
    p = np.array(p, float); d = np.array(d, float); b.beam(p, p + d * .5, 1.9, 1.9, 'hull_grey', .15); b.truss(p + d * .4, p + d * (n - .5), w, 4, .06, 'frame_white', seg=5); b.rod(p, p + d * (n - .3), .24, 12, W); b.rod(p + d * (n * .55), p + d * (n * .55 + .4), .34, 12, 'accent'); b.rod(p + d * (n - .5), p + d * n, .42, 14, 'frame', r2=.34); b.rod(p + d * (n - .1), p + d * (n + .05), .5, 14, 'accent')
b = Builder(); b.merge(CV, T(-9.5, -31.2, 16.2), R('z', 180)); b.box((9, .7, 1.6), (-9.5, -25.7, 18.3), 'hull_grey', .1)
for x in (-12.2, -6.9): dockarm(b, (x, -25.6, 16.2), (0, -1, 0), 4.6)
ADD(b, 'moor_front', 'dockarm', {**{x: x for x in EXT}, **SHIPM}, ex=(0, -30, 13), t=(0, .45), cut=True, ext=True)
b = Builder(); b.merge(CV, T(8, 30.8, -12.5)); b.merge(K.remap(K.shuttle(2.4, SH), dict(glass_dark='hull_black', ceramic_black='hull_black', hull_dark='hull_black', frame_dark='hull_black', steel='frame')), T(-9, 29.6, -13), R('z', 180))
for x in (5.4, 10.6): dockarm(b, (x, 25.3, -12.5), (0, 1, 0), 4.4)
dockarm(b, (-9, 25.3, -13), (0, 1, 0), 3.4)
ADD(b, 'moor_back', 'dockarm', {**{x: x for x in EXT}, **SHIPM}, ex=(0, 40, 0), t=(0, .45))
b = Builder(); b.merge(CV, T(0, -14.5, -30.6), R('x', 180))
for x in (-2.8, 2.6): dockarm(b, (x, -14.5, -25.3), (0, 0, -1), 4.2)
ADD(b, 'moor_low', 'dockarm', {**{x: x for x in EXT}, **SHIPM}, ex=(0, -6, -34), t=(0, .45))

# ================================================================ 屋頂：彈射軌 + 塔台
b = Builder(); ZR = 25.25
for x in (-16.4, -8.2, 0.):
    for s in (-1, 1): b.beam((x + s * .75, 6.4, ZR + .5), (x + s * .75, 31.5, ZR + .5), .28, .34, 'steel'); b.beam((x + s * .75, 6.4, ZR + .15), (x + s * .75, 25, ZR + .15), .7, .3, 'frame_dark')
    for y in np.arange(7.2, 31.6, 1.5):
        for q in (((x - 1.15, ZR + .2), (x - 1.15, ZR + 1.9)), ((x - 1.15, ZR + 1.9), (x + 1.15, ZR + 1.9)), ((x + 1.15, ZR + 1.9), (x + 1.15, ZR + .2))): b.beam((q[0][0], y, q[0][1]), (q[1][0], y, q[1][1]), .3, .3, 'copper' if int(y / 1.5) % 4 else 'accent', .05)
    b.truss((x, 19, ZR - 1.2), (x, 31.5, ZR + .1), .9, 9, .07, 'frame', seg=5); b.box((2.9, .5, 2.6), (x, 6.2, ZR + 1.2), 'hull_grey', .15); b.box((2.3, .2, 1.9), (x, 5.95, ZR + 1.2), 'caution')
    b.box((1.9, 1.4, 1.1), (x + 2.6, 9, ZR + .55), 'frame', .1); b.box((1.9, 1.4, 1.1), (x + 2.6, 12, ZR + .55), 'hull_grey', .1)
    b.pipe([(x + 2.6, 9.6, ZR + .6), (x + 2.6, 24, ZR + .6)], .18, 6, 'copper')
for x, y in ((-16.4, 10.5), (-8.2, 26.5), (0., 14)): b.merge(K.remap(K.shuttle(1.5, SH), dict(glass_dark='hull_dark', ceramic_black='hull_dark', hull_dark='hull_dark', frame_dark='hull_dark', steel='frame')), T(x, y, ZR + 1.1), R('z', 90))
ADD(b, 'catapult', 'catapult', {'steel': 'hull_white', 'light_blue': 'hull_dark'}, ex=(0, 6, 28), t=(0, .4), ext=True)

b = Builder(); tx, ty = 9.4, 13.                           # 屋頂塔台
b.prism([(tx - 2.6, ty - 2.2), (tx + 2.6, ty - 2.2), (tx + 2.6, ty + 2.4), (tx - 2.6, ty + 2.4)], 1.4, 'hull_grey', .3, ZR); b.prism([(tx - 1.5, ty - 1.3), (tx + 1.5, ty - 1.3), (tx + 1.5, ty + 1.5), (tx - 1.5, ty + 1.5)], 4.4, W, .15, ZR + 1.3); b.box((.5, 3.0, 4.2), (tx + 1.6, ty + .1, ZR + 3.4), 'accent', .05); b.box((1.6, .1, 3.2), (tx - .4, ty - 1.33, ZR + 3.6), 'shipwin')
def octa(r, k=8): return [(tx + r * math.cos(TAU * (i + .5) / k), ty + r * math.sin(TAU * (i + .5) / k)) for i in range(k)]
b.prism(octa(2.2), .4, 'hull_grey', .1, ZR + 5.6); V = np.array([(*p, ZR + 6.0) for p in octa(2.0)] + [(*p, ZR + 7.0) for p in octa(2.5)]); i = np.arange(8); b.mesh(V, np.stack([i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8], 1), 'glass_dark'); b.prism(octa(1.7), .9, 'light_warm', 0, ZR + 6.0); b.prism(octa(2.7), .45, W, .15, ZR + 7.0)
for p, q in zip(octa(2.02), octa(2.52)): b.rod((*p, ZR + 6), (*q, ZR + 7), .06, 5, 'frame')
b.rod((tx, ty, ZR + 7.4), (tx, ty, ZR + 10.6), .1, 6, 'frame'); b.rod((tx + .8, ty, ZR + 7.4), (tx + .8, ty, ZR + 9.2), .06, 5, 'frame'); b.box((2.2, .14, .5), (tx, ty, ZR + 9.4), W); b.sphere(.13, (tx, ty, ZR + 10.7), 8, 'light_red')
with b.at(T(tx - 1.2, ty + 1.2, ZR + 7.8), R('y', -35)): b.dish(1.0, .35, 'M07_white', 'frame', 18, feed=False)
ADD(b, 'tower_roof', 'tower', {'glass_dark': 'hull_dark', 'light_red': 'accent'}, ex=(0, 4, 28), t=(0, .4), ext=True)

# 內部塢控室：掛在機庫牆上
b = Builder(); q = [(-4.6, 12.0), (4.6, 12.0), (6.2, 15), (-6.2, 15)]; b.prism(q, .5, 'hull_grey', .1, 13.6); b.prism([(-4.9, 11.6), (4.9, 11.6), (6.4, 15), (-6.4, 15)], .6, W, .15, 16.2)
b.box((12, .3, 2.2), (0, 14.9, 15.1), IN); b.box((8.6, .1, .12), (0, 12.6, 16.1), 'light_warm')
for x in np.linspace(-4.5, 4.5, 9): b.rod((x, 12.05, 14.1), (x * 1.05, 11.75, 16.2), .05, 5, 'frame_white')
b.box((9.0, .05, 2.0), (0, 11.95, 15.15), 'glass'); b.boxes(xf([(x, 12.9, 14.1) for x in np.arange(-4, 4.1, .8)]), (.5, .3, .35), 'frame_dark'); b.boxes(xf([(x, 13.05, 14.4) for x in np.arange(-4, 4.1, .8)]), (.45, .05, .28), 'screen'); b.beam((0, 15, 12.8), (0, 12.4, 13.7), .6, .4, 'frame')
ADD(b, 'tower_in', 'tower', {IN: W, 'frame_dark': 'frame'}, ex=(0, 6, 22), t=(.3, .8))

# ================================================================ 塢底、台地 (part=workshop：廠區地坪)
b = Builder(); b.box((40, 18.9, .6), (0, -13.2, FL - .3), DK); b.box((40, 19.0, .6), (0, 5.5, TR - .3), DK); b.box((40, .4, 3.4), (0, -3.8, FL + 1.7), IN)
for y in (-21.6, -20.7, -5.0): b.box((39.4, .16, .1), (0, y, FL + .04), 'steel')
for y in (-19.4, -6.2): b.box((39, .1, .05), (0, y, FL + .02), 'M07_deckline')
for y in (-2.4, 7.6, 12.6): b.box((39, .1, .05), (0, y, TR + .02), 'M07_deckline')
b.box((39.6, .5, .3), (0, -3.9, TR + .12), 'caution'); [b.box((.08, 2.4, .05), (x, 10.4, TR + .02), 'M07_deckline') for x in np.arange(-14.45, .5, 1.7)]; b.boxes(xf([(x, -13.2, FL) for x in np.arange(-15, 4, 1.1)]), (.12, 7.5, .03), 'M07_deckline')
for x in np.arange(-18.5, 19, 3.7):                         # 台地正面：維修工坊車間 (亮燈的開口)
    b.box((3.2, .14, 2.7), (x, -4.05, FL + 1.5), 'hull_dark'); b.box((2.8, .1, 2.2), (x, -4.12, FL + 1.35), 'M07_lit' if 'M07_lit' in S.MATS else 'light_warm') if False else None
    b.box((2.7, .1, .12), (x, -4.2, FL + 2.6), 'light_warm'); b.boxes(xf([(x + u, -4.2, FL) for u in (-.95, -.2, .7)]), [(.6, .35, 1.1), (.5, .3, .7), (.8, .35, 1.4)], 'tech')
for x in (-19.6, 19.6): b.box((.3, 18.6, .25), (x, 5.6, TR + .1), 'caution')
ADD(b, 'deck', 'workshop', {'hull_dark': 'tech'}, ex=(0, 0, -5), t=(.35, .9))

b = Builder()                                               # 台地右側：鈑金預製廠 (鋸齒屋頂) ；左側：零件塔庫
for x0 in (12.2, 15.8):
    for y in np.arange(-1.5, 7.0, 2.1): b.box((.18, .18, 4.4), (x0, y, TR + 2.2), 'frame_white'); b.box((.18, .18, 4.4), (x0 + 3.4, y, TR + 2.2), 'frame_white'); yprism(b, [(x0 - .1, TR + 4.4), (x0 + 3.5, TR + 4.4), (x0 + 3.5, TR + 4.7), (x0 + .4, TR + 5.7), (x0 - .1, TR + 5.7)], y - .02, y + 1.9, 'hull_grey'); b.box((.06, 1.7, .8), (x0 - .1, y + .95, TR + 5.0), 'light_warm')
    b.box((3.4, .15, 4.2), (x0 + 1.7, 7.1, TR + 2.1), IN); b.boxes(xf([(x0 + 1.0, y, TR) for y in np.arange(-1, 7, 1.3)], [0, 5, -4, 0, 3, 0, 0]), (1.5, .8, .5), 'tech'); b.boxes(xf([(x0 + 2.5, y, TR) for y in np.arange(-1, 7, 1.0)]), (.7, .6, 1.0), A); b.box((3.2, .3, .25), (x0 + 1.7, 2.4, TR + 3.7), A)
for x in (-18.6, -16.2):
    b.box((1.9, 5, 5.6), (x, 5.4, TR + 2.8), 'data' if False else 'hull_grey', .1)
    for z in np.arange(.6, 5.2, .8): b.box((2.0, 4.6, .1), (x, 5.4, TR + z), 'frame_dark'); b.boxes(xf([(x, y, TR + z + .05) for y in np.arange(3.4, 7.6, .7)]), (1.95, .45, .5), (A, 'paint_yellow', W, 'hull_warm')[int(z * 2) % 4])
b.truss((-17.4, 2.4, TR), (-17.4, 2.4, TR + 6), .5, 10, .05, 'frame_white', seg=5); b.box((1.2, .8, .5), (-17.4, 2.2, TR + 3.4), 'paint_yellow', .06)
ADD(b, 'plants', 'workshop', {IN: W, 'hull_warm': W, 'light_warm': 'light_white'}, ex=(0, 0, -5), t=(.35, .9))
# 貨櫃場 (主塢右側) — 60 m 級貨艙模組
cp = []
for bx in range(5):
    for by in range(4):
        for ix in range(3):
            for iy in range(6):
                for iz in range(RNG.integers(0, 6) if (bx + by) % 5 else RNG.integers(2, 6)): cp.append((7.6 + bx * 2.4 + ix * .66, -19.6 + by * 3.3 + iy * .36, FL + .02 + iz * .29))
cp = np.array(cp); k = RNG.integers(0, 4, len(cp))
for i, m in enumerate((W, A, 'paint_blue', 'hull_warm')):
    p = Builder(); p.box((.62, .31, .27), (0, 0, .14), m, .015); p.boxes(xf([(x, 0, 0) for x in (-.29, 0, .29)]), (.03, .325, .285), 'frame_dark'); S.inst(p, xf(cp[k == i]), f'cargo_{i}', 'workshop', ex=(3, 0, -5), t=(.35, .9))
b = Builder()
for x in (8.3, 15.5):
    for y in (-20.2, -7.0): b.beam((x - 1.1, y, FL), (x - 1.1, y, FL + 3.4), .16, .2, 'paint_yellow'); b.beam((x + 1.1, y, FL), (x + 1.1, y, FL + 3.4), .16, .2, 'paint_yellow'); b.beam((x - 1.3, y, FL + 3.4), (x + 1.3, y, FL + 3.4), .2, .24, 'paint_yellow'); b.box((2.7, .3, .2), (x, y, FL + .12), 'frame_dark')
    for u in (-.5, .5): b.beam((x + u, -20.4, FL + 3.6), (x + u, -6.8, FL + 3.6), .2, .28, 'paint_yellow')
    b.box((1.4, .9, .35), (x, -13 + x * .2, FL + 3.75), 'frame_dark', .05); b.rod((x, -13 + x * .2, FL + 3.6), (x, -13 + x * .2, FL + 2.2), .03, 4, 'steel'); b.box((.62, .31, .27), (x, -13 + x * .2, FL + 2.05), A)
ADD(b, 'yard_crane', 'workshop', ex=(3, 0, -5), t=(.35, .9))
tk = Builder(); tk.box((.16, .09, .05), (0, 0, .05), 'paint_yellow'); tk.box((.05, .085, .09), (.09, 0, .055), 'glass_dark'); tk.box((.2, .08, .03), (0, 0, .015), 'rubber')
tp = np.r_[np.c_[RNG.uniform(-19, 6, 70), RNG.choice([-19.7, -19.2, -6.4, -5.9], 70), np.full(70, FL + .02)], np.c_[RNG.uniform(-14, 11, 60), RNG.choice([-2.7, -2.1, 7.4, 7.9, 12.3, 12.9], 60), np.full(60, TR + .02)]]
S.inst(tk, xf(tp, RNG.choice([0, 180], len(tp)), np.full((len(tp), 3), 1.5)), 'trucks', 'workshop', ex=(0, 0, -5), t=(.35, .9))

# ================================================================ 主船塢：建造中的子船
SX, SY = 1.12, 1.22                                     # 子船放大：全長約 2 km、寬 730 m
SC = np.array([-6., -12.3, FL + 1.2 + 2.4 * SY]); SHIP = (T(*SC), Sc(SX, SY, SY))
H = Loft.ell([(-9, 1.7, 1.5, 1.5, 0, 4), (-8.3, 2.3, 2.0, 2.0, 0, 4), (-5, 2.9, 2.35, 2.35, 0, 3.6), (0, 3.0, 2.4, 2.4, 0, 3.4), (4, 2.9, 2.3, 2.3, 0, 3.2), (6.4, 2.2, 1.65, 1.9, -.1, 2.8), (8.2, 1.1, .75, 1.1, -.35, 2.4), (9, .25, .2, .3, -.55, 2)], 64)
VE = np.linspace(0, 1, 21) + .025
b = Builder()
with b.at(*SHIP):                                          # 船艉：已鋪好外殼
    H.skin(b, -9, -3.4, nx=8, nv=48, mat='hull_dark', thick=.08); H.cap(b, -9, 'hull_dark', end=-1)
    H.plates(b, np.linspace(-8.9, -3.4, 10), VE, .07, .05, (W, W, W, G), seed=1); H.plates(b, [-7.7, -7.1], [.02, .98], .1, 0, (A,), sub=(1, 48))
    H.plates(b, np.linspace(-3.4, 1.4, 9), VE, .06, .05, (P, P, G), seed=2, keep=lambda x, v, r: r.random() < (.95 - (x + 3.4) * .2) * (1.0 if .3 < v < .7 else .62 if v < .5 else .42))
    H.plates(b, np.linspace(1.4, 4.0, 5), VE, .06, .05, (P,), seed=3, keep=lambda x, v, r: .36 < v < .64 and r.random() < .8)
    for v in (.17, .22, .78, .83):
        X = np.linspace(-8, -3.8, 8); Q = H.pt(X, np.full(8, v)) + H.nrm(X, np.full(8, v)) * .09
        for q0, q1 in zip(Q, Q[1:]): b.beam(q0, q1, .1, .06, 'shipwin')
    for y, z in ((-.85, .75), (.85, .75), (-.85, -.75), (.85, -.75)): bell(b, -9, .72, 1.9, y, z, 24)
    b.box((4.4, 1.7, .7), (-5.8, 0, 2.55), G, .15); b.box((2.6, 1.2, .55), (-5.4, 0, 3.1), W, .12); b.box((.1, 1.0, .22), (-4.08, 0, 3.15), 'shipwin'); b.box((1.2, .9, .5), (-7.4, 0, 3.0), 'frame_dark', .05)
    b.rod((-5.9, .3, 3.3), (-6.1, .3, 4.3), .03, 5, 'steel'); b.rod((-5.2, -.3, 3.3), (-5.2, -.3, 4.0), .025, 5, 'steel')
    for s in (-1, 1):
        b.box((3.2, .7, 1.2), (-6.2, s * 3.05, -.2), G, .2); b.boxes(xf([(-7.4 + i * .6, s * 3.42, -.35) for i in range(5)]), (.35, .06, .3), 'hull_black')
        with b.at(T(-8.2, s * 2.2, 0), R('x', 90 - s * 90 + (-8 if s > 0 else 8))): b.prism([(-1.0, 0), (1.5, 0), (.2, 2.3) if s < 0 else (.2, 2.3), (-1.0, 2.3)], .12, 'radiator_cold')
ADD(b, 'ship_hull', 'ship', {'frame_dark': 'hull_dark', 'hull_black': 'hull_dark', 'ceramic_black': 'hull_dark'}, ex=(0, -24, 7), t=(.3, .8))
b = Builder()
with b.at(*SHIP):                                          # 骨架、樓板、內部設備
    for x in np.arange(-3.4, 4.05, .46): H.rib(b, x, depth=.22, w=.07, mat=P, nv=36, off=-.02)
    for v in np.linspace(0, 1, 17)[:-1]: H.stringer(b, v, -3.4, 4.1, 12, .1, .05, P, -.02)
    for z, m in ((-1.55, 'hull_grey'), (-.75, 'hull_warm'), (.1, 'hull_warm'), (.95, 'hull_warm')): H.slab(b, z, -3.4, 3.4 if z < 0 else 2.2 if z < .9 else .8, .05, 12, .26, m)
    for x in (-3.3, -1.1, 1.3, 3.4):
        q = H.pt(np.full(40, x), np.arange(40) / 40)[:, 1:] * .92; q = q[q[:, 1] < (1.7 if x < 1 else .8)]; xprism(b, q, x - .04, x + .04, G)
    b.box((7.6, .5, .35), (.4, 0, -2.2), 'frame'); b.rod((-3.4, 0, -.35), (3.6, 0, -.35), .26, 12, 'steel')
    for s in (-1, 1):
        for x in (-2.2, .1, 2.35):
            with b.at(T(x, s * 1.45, -1.12)): b.lathe([(-.85, 0), (-.8, .2), (-.65, .33), (.65, .33), (.8, .2), (.85, 0)], seg=14, mat='foil_gold')
    r = np.random.default_rng(4)
    for z, x1 in ((-.75, 3.2), (.1, 2.), (.95, .6)):
        n = 46; b.boxes(xf(np.c_[r.uniform(-3.1, x1, n), r.uniform(-2.3, 2.3, n), np.full(n, z)]), np.c_[r.uniform(.12, .5, (n, 2)), r.uniform(.15, .6, n)], 'tech'); b.boxes(xf([(x, y, z + .74) for x in np.arange(-3, x1, .9) for y in (-1.6, 1.6)]), (.4, .06, .03), 'light_warm')
    b.pipe([(-3.3, 1.9, .5), (0, 1.9, .5), (0, 1.9, -.4), (3.2, 1.9, -.4)], .06, 6, 'copper', bend=.2); b.pipe([(-3.3, -1.9, .6), (1.6, -1.9, .6), (1.6, -1.9, -.4), (3.2, -1.9, -.4)], .06, 6, 'copper', bend=.2)
ADD(b, 'ship_ribs', 'ship', {'frame': G, 'steel': G}, ex=(0, -15, 1), t=(.4, .9))
BOW = np.array([1.9, 0, 3.9])
b = Builder()
with b.at(T(*(SC + BOW)), Sc(SX, SY, SY)):                                  # 船艏分段：吊裝中
    H.skin(b, 4.2, 9, nx=9, nv=48, mat='hull_dark', thick=.1); H.cap(b, 9, W)
    H.plates(b, [4.2, 4.9, 5.6, 6.3, 7, 7.6, 8.2, 8.7], VE, .07, .05, (W, W, G), seed=6, keep=lambda x, v, r: not (6.3 < x < 7 and (v < .13 or v > .87)))
    H.plates(b, [6.34, 6.96], [-.125, -.075, -.025, .025, .075, .125], .05, .06, ('glass_dark',), sub=(1, 2)); H.plates(b, [5.0, 5.5], [.02, .98], .1, 0, (A,), sub=(1, 40))
    for x in (4.5, 5.0): H.rib(b, x, depth=.3, w=.08, mat=P)
    for z in (-1.0, -.1, .8): H.slab(b, z, 4.25, 6.4, .05, 6, .2, 'hull_warm')
    b.boxes(xf([(4.6, y, z) for y in (-1.6, -.8, 0, .8, 1.6) for z in (-.95, -.05)]), (.3, .45, .5), 'tech'); b.boxes(xf([(4.7, y, z) for y in (-1.2, 0, 1.2) for z in (-.2, .7)]), (.5, .06, .03), 'light_warm')
ADD(b, 'ship_bow', 'ship', ex=(9, -20, 6), t=(.3, .8))

# ---- 固定架與塢座
b = Builder()
for x in np.arange(-14.4, -.5, 2.2):
    lx = (x - SC[0]) / SX; hw = H.pt(np.array([lx]), np.array([.25]))[0, 1] * SY; c = SC
    b.box((.7, 5.4, .5), (x, c[1], FL + .25), 'frame', .06); b.box((.5, 1.1, .75), (x, c[1], FL + .75), 'rubber', .05)
    for s in (-1, 1): b.beam((x, c[1] + s * (hw + .5), FL), (x, c[1] + s * (hw + .5), c[2] - .3), .45, .5, 'frame', .06); b.beam((x, c[1] + s * (hw + .5), c[2] - .5), (x, c[1] + s * (hw + .08), c[2] - .5), .3, .3, 'accent'); b.box((.5, .16, .8), (x, c[1] + s * (hw + .1), c[2] - .5), 'rubber'); b.beam((x, c[1] + s * (hw + 1.7), FL), (x, c[1] + s * (hw + .55), c[2] - .9), .2, .2, 'frame')
ADD(b, 'cradle', 'scaffold', ex=(0, -9, -6), t=(.35, .9))
# ---- 鷹架 (實例)
p = Builder(); w, d, h = 1.5, .9, 1.35
for x in (-w / 2, w / 2):
    for y in (-d / 2, d / 2): p.box((.06, .06, h), (x, y, h / 2), 'paint_yellow')
    p.beam((x, -d / 2, .05), (x, d / 2, h - .05), .035, .035, 'frame')
p.box((w, d, .05), (0, 0, h - .03), 'frame'); p.beam((-w / 2, d / 2, .05), (w / 2, d / 2, h - .05), .035, .035, 'frame')
for z in (.16, .3): p.box((w, .025, .025), (0, -d / 2, h + z), 'paint_yellow'); p.box((w, .025, .025), (0, d / 2, h + z), 'paint_yellow')
p.box((.3, .06, .05), (0, -d / 2 + .05, h - .1), 'light_white')
m = [(x, SC[1] + 4.75 + (.0 if k < 3 else -.35), FL + k * h) for x in np.arange(-15.6, 0, w) for k in range(5)]
S.inst(p, xf(m, 180), 'scaf_far', 'scaffold', ex=(0, -3, 0), t=(.35, .9))
m = [(x, SC[1] - 4.8, FL + k * h) for x in np.arange(-15.6, 0, w) for k in range(1 if -11 < x < -3 else 2)]
S.inst(p, xf(m), 'scaf_near', 'scaffold', ex=(0, -33, -4), t=(.3, .8))
q = Builder(); robot_arm(q, (0, 0, 0), 1.7, 0, (30, 60, 35), ('paint_yellow', 'frame_dark'), 8, 'light_blue')
m = [(x, SC[1] + 4.35, FL + 5 * h, -90) for x in np.arange(-14.8, 0, 2.2)] + [(x, SC[1] - 4.75, FL + 2 * h, 90) for x in (-14.8, -12.4, -1.6)] + [(x, SC[1] - 4.75, FL + 1 * h, 90) for x in (-9.0, -6.6, -4.6)]
m = np.array(m); S.inst(q, xf(m[:, :3], m[:, 3]), 'weld_bots', 'scaffold', ex=(0, -3, 6), t=(.35, .9))

# ================================================================ 龍門吊
def gantry(b, x, load=None, ty=-12.2, hook=-6., cab=1):
    zt, yf, yb = 11.2, -21.15, 14.2; Y = 'paint_yellow'
    for s in (-1, 1): b.truss((x + s * .95, yf - .5, zt + .8), (x + s * .95, yb, zt + .8), 1.0, 24, .06, Y, seg=4); b.box((.22, yb - yf + .6, .16), (x + s * .95, (yf + yb) / 2, zt + 1.5), 'steel')
    for y in np.linspace(yf, yb, 9): b.box((2.4, .3, .4), (x, y, zt + .1), Y, .04)
    for s in (-1, 1): b.truss((x + s * 3.0, yf, FL + .7), (x + s * .95, yf, zt), .55, 30, .045, Y, seg=4); b.box((1.6, 1.0, .5), (x + s * 3.0, yf, FL + .45), 'frame_dark', .08); b.beam((x - 2.2, yf, FL + 12), (x + 2.2, yf, FL + 12), .22, .3, Y) if s > 0 else None
    b.box((4.4, 1.2, .8), (x, yb + .1, zt - .1), 'frame_dark', .1)
    b.box((2.6, 2.0, .7), (x, ty, zt + 1.95), 'hull_grey', .1); b.box((1.2, 1.0, .6), (x, ty, zt + 2.5), 'accent', .08); b.box((1.0, 1.0, .9), (x + 1.9, ty + 1.2, zt - .3), W, .1); b.box((1.02, .8, .4), (x + 1.9, ty + 1.2, zt - .35), 'glass_dark')
    for u in (-.5, .5):
        for v in (-.3, .3): b.rod((x + u, ty + v, zt + 1.8), (x + u * 2.2, ty + v * 3, hook + .3), .025, 4, 'steel')
    b.beam((x - 1.5, ty, hook + .2), (x + 1.5, ty, hook + .2), .4, .5, A, .05); b.beam((x, ty - 1.2, hook), (x, ty + 1.2, hook), .3, .4, A, .05)
    if load == 'panel':
        for u in (-1.2, 1.2): b.rod((x + u, ty, hook), (x + u, ty, hook - .9), .025, 4, 'steel')
        with b.at(T(x, ty, hook - 2.3), R('z', 12)): b.box((3.2, .16, 2.6), (0, 0, 0), P, .04); b.boxes(xf([(u, .16, -1.2) for u in (-1.2, -.4, .4, 1.2)]), (.1, .16, 2.4), 'frame')
    if load == 'bow':
        for u, v in ((-1.3, -1.1), (-1.3, 1.1), (1.0, -.8), (1.0, .8)): b.rod((x + u, ty + v * .4, hook), (x + u, ty + v, hook - 1.5), .035, 5, 'steel')
bowx = SC[0] + BOW[0] + 5.9 * SX; bowtop = SC[2] + BOW[2] + 2.0 * SY
b = Builder(); gantry(b, bowx, 'bow', SC[1], bowtop + 1.4); gantry(b, -14.6, 'panel', SC[1] + 1, -3.6); gantry(b, 14.5, None, -4.5, 4.5)
for z in (11.0,): b.box((39.6, 1.6, .5), (0, 14.4, z - .85), 'hull_grey', .08); b.box((39.6, .16, .14), (0, 14.2, z - .52), 'steel')
b.boxes(xf([(x, 14.6, 9.0) for x in np.arange(-19, 19.5, 2.0)]), (.3, 1.0, 1.2), 'frame')
ADD(b, 'gantry', 'crane', {'frame': 'frame_dark', 'glass_dark': 'frame_dark'}, ex=(0, 0, 23), t=(.2, .7))

# ================================================================ 舾裝碼頭 (台地上兩艘接近完工的探勘船) + 氣閘廊橋
m = np.array([(-8.6, 1.6, TR + 2.0, 0), (4.4, 1.6, TR + 2.0, 0)] + [(x, 18.9, TR + 1.9, -90) for x in (-16., 0., 8.)])
S.inst(CV7, xf(m[:, :3], m[:, 3], np.repeat(np.array([1.4, 1.4, .84, .84, .84])[:, None], 3, 1)), 'corvettes', 'corvette', ex=(0, 6, -1), t=(.4, .9))
b = Builder()
for x0 in (-8.6, 4.4):
    for u in (-3.7, .9, 3.6): b.box((.5, 2.4, .95), (x0 + u, 1.6, TR + .48), 'frame', .05); b.box((.55, 1.5, .22), (x0 + u, 1.6, TR + 1.02), 'rubber')
    for u in (2.0, 3.6):                                    # 登船筒：機庫牆 → 船側
        b.pipe([(x0 + u, 15.2, TR + 1.7), (x0 + u, 2.9, TR + 1.7)], .34, 14, W); b.torus(.4, .07, seg=14, tube=5, mat='frame') if False else None
        for y in np.arange(3.2, 15, 1.3): b.beam((x0 + u, y, TR + 1.7), (x0 + u, y + .14, TR + 1.7), .84, .84, 'frame', .1)
        b.box((1.0, .5, 1.0), (x0 + u, 2.9, TR + 1.7), 'accent', .12); b.box((1.5, 1.6, 1.7), (x0 + u, 11.4, TR + .85 + .3), 'hull_grey', .12); b.box((1.0, .1, .16), (x0 + u, 10.56, TR + 1.7), 'light_green'); b.box((1.1, .1, 1.0), (x0 + u, 10.55, TR + .7), 'caution')
        for y in (5, 8): b.beam((x0 + u, y, TR), (x0 + u, y, TR + 1.5), .16, .2, 'frame')
    b.pipe([(x0 - 1.4, -3.4, TR), (x0 - 1.4, -3.4, TR + .5), (x0 - 1.4, .2, TR + .5), (x0 - 1.4, .7, TR + 1.2)], .1, 7, 'copper', bend=.4); b.pipe([(x0 - 1.8, -3.4, TR), (x0 - 1.8, -3.4, TR + .5), (x0 - 1.8, .2, TR + .5), (x0 - 1.8, .7, TR + 1.2)], .1, 7, 'foil_silver', bend=.4); b.box((1.4, .7, .6), (x0 - 1.6, -3.3, TR + .3), 'tech', .05)
ADD(b, 'gangway', 'corvette', {'frame': 'frame_dark', 'rubber': 'frame_dark', 'foil_silver': W}, ex=(0, 6, -1), t=(.4, .9))

# ================================================================ 背牆機庫
CW, CH, Y1 = 2.1, 2.0, 15.2
rows = [-8, -6, -4, -2, 0, 2, 4, 6, 8, 13, 15, 17, 19]; colsx = [(i - 9) * CW for i in range(19)]; SHAFT = (5, 13)
p = Builder(); dy = 5.4; yc = Y1 + dy / 2                    # 一格機庫：樓板、隔牆、發亮的後牆與閘門、檢修設備
p.box((CW, dy, .13), (0, yc, .065), 'hull_grey'); p.box((.1, dy, CH), (-CW / 2, yc, CH / 2), IN); p.box((CW, .1, CH), (0, Y1 + dy, CH / 2), 'M07_glow'); p.box((1.1, .06, 1.25), (0, Y1 + dy - .08, .8), 'hull_dark')
p.box((CW, .16, .16), (0, Y1 - .02, .08), 'caution'); p.box((1.5, .12, .06), (0, Y1 + .5, CH - .04), 'light_white'); p.box((1.5, .12, .06), (0, Y1 + 3.2, CH - .04), 'light_white'); p.box((.4, 1.4, .6), (.78, Y1 + 4.4, .43), 'hull_dark'); p.box((.3, .3, 1.1), (-.82, Y1 + 5.1, .6), 'accent')
cells = [(x, z, c, r) for r, z in enumerate(rows) for c, x in enumerate(colsx) if c not in SHAFT]
K.remap(p, INT); S.inst(p, xf([(x, 0, z) for x, z, c, r in cells]), 'cells', 'hangar', ex=(0, 22, 0), t=(.3, .85))
b = Builder()                                               # 大型機庫 (第一層) + 升降井 + 塢邊走廊
for i in range(6):
    x = -20 + i * 8.0; b.box((.4, 7.4, 6), (x, Y1 + 3.7, TR + 3), IN) if abs(x) <= 20 else None
b.box((40, 7.6, .5), (0, Y1 + 3.6, TR - .25), DK); b.box((40, 7.4, .3), (0, Y1 + 3.7, TR + 5.9), 'hull_grey'); b.boxes(xf([(x + o, 18.8, TR) for x in (-16., 0., 8.) for o in (-.6, .6)]), (.4, 3.0, .9), 'frame_white'); b.box((40, .2, 6), (0, Y1 + 7.3, TR + 3), 'tech'); b.box((40, .3, .35), (0, Y1 - .02, TR + 5.85), 'caution')
for i in range(5):
    x = -16 + i * 8.
    b.box((6.4, .3, .12), (x, Y1 + 1.2, TR + 5.68), 'light_white'); b.box((6.4, .3, .12), (x, Y1 + 4.4, TR + 5.68), 'light_white')
    if i in (1, 4):                                         # 關上的加壓艙門
        for j in range(4): b.box((7.5, .3, 1.32), (x, Y1 + .4 + j * .02, TR + .72 + j * 1.38), W if j % 2 else 'hull_grey', .08)
        b.box((1.2, .1, 1.2), (x, Y1 + .2, TR + 2.8), 'accent'); b.box((2.6, .1, .14), (x, Y1 + .18, TR + 4.1), 'light_red')
b.box((40, 3.0, 2.5), (0, 17.6, 11.4), 'hull_grey'); b.box((39.4, .12, 1.1), (0, 16.05, 11.6), 'shipwin'); b.box((40, .25, .3), (0, 15.9, 12.8), 'accent')
for c in SHAFT:
    x = colsx[c]
    for s in (-1, 1): b.truss((x + s * .9, Y1 + .3, -8), (x + s * .9, Y1 + .3, 22), .22, 50, .03, 'frame_white', seg=4, diag=False); b.box((.12, dy, 30), (x + s * CW / 2, yc, 7), IN)
    b.box((CW, .1, 30), (x, Y1 + dy, 7), 'tech_dark'); b.boxes(xf([(x, Y1 + dy - .1, z) for z in np.arange(-7, 22, 1.5)]), (1.2, .06, .08), 'light_blue')
    for z in ((-3.0, 15) if c == SHAFT[0] else (3.4,)): b.box((CW - .3, 4.8, .25), (x, yc, z), 'paint_yellow', .05); b.box((CW - .4, .1, .3), (x, Y1 + .3, z), 'caution')
b.box((41, 7.6, .3), (0, Y1 + 3.6, 22.2), 'hull_grey')
ADD(b, 'hangar_struct', 'hangar', {'tech_dark': 'tech', 'light_red': A, 'light_blue': 'light_white'}, ex=(0, 22, 0), t=(.3, .85))
# ---- 機庫裡的船
s15, s10 = [], []; ld = []
for x, z, c, r in cells:
    if r in (3, 8): ld += [(x - .6 + i * .6, Y1 + .45 + j * .8, z + .24) for i in range(3) for j in range(3) if RNG.random() < .85]
    elif r % 2: s10 += [(x + o, Y1 + .75 + k * 1.5, z + .42) for o in (-.45, .45) for k in range(2) if RNG.random() < .85]
    else: s15 += [(x, Y1 + .95 + k * 2.1, z + .52) for k in range(2) if RNG.random() < .9]
for x, z in ((colsx[SHAFT[0]], -2.87), (colsx[SHAFT[1]], 3.53)): s15.append((x, Y1 + 1.6, z + .42))
APR = [(x, 10.4, TR + .5) for x in np.arange(-13.6, 0, 1.7)]; s15ap = np.array(APR)      # 台地維修坪上一排接駁船
SHp = K.remap(K.shuttle(1.7, SH), dict(ceramic_black='hull_black', hull_dark='hull_black', frame_dark='hull_black', steel='frame'))
SHq = K.remap(K.shuttle(1.25, ('hull_warm', G, 'accent_blue')), dict(ceramic_black='hull_black', hull_dark='hull_black', frame_dark='hull_black', steel='frame'))
S.inst(SHq, xf(s10, -90), 'shuttle_b', 'shuttle', ex=(0, 11, 0), t=(.35, .9))
LDp = K.remap(K.lander_mini(.01, SH), dict(hull_dark='hull_black', ceramic_black='hull_black', steel='frame', frame_dark='hull_black')); S.inst(LDp, xf(ld, -90), 'landers', 'shuttle', ex=(0, 11, 0), t=(.35, .9))
fly = np.array([(-17.5, 1, 9.2, -70), (-3, -8, 6.6, 200), (9, 6, 6.2, 150), (17, -4, -3.5, 100), (-14.5, 9, -7.6, 20), (8.6, -15, 2.5, -60)]); sa = np.r_[np.c_[np.array(s15), np.full(len(s15), -90)], np.c_[s15ap[[0, 1, 2, 4, 5, 7]], np.full(6, -90)], fly]; S.inst(SHp, xf(sa[:, :3], sa[:, 3]), 'shuttle_a', 'shuttle', ex=(0, 11, 0), t=(.35, .9)); print('COUNT 接駁船', len(sa) + len(s10), '登陸艇', len(ld), '機庫格', len(cells), '貨艙', len(cp))
TG = K.tug(.42); n = 26; tp = np.c_[RNG.uniform(-15, 6, n), RNG.uniform(-18, -6, n), RNG.uniform(-11.0, -6.5, n)]; S.inst(TG, xf(tp, RNG.uniform(0, 360, n)), 'tugs', 'shuttle', ex=(0, -16, 12), t=(.35, .9))

# ================================================================ 下層補給艙
b = Builder(); zt = -20.65
for i, y in enumerate((-16.6, -12.6, -8.6)):
    for x in (-14.4, -4.8, 4.8, 14.4):
        m = ('foil_gold', 'foil_silver', 'foil_gold')[i]
        with b.at(T(x, y, zt)): b.lathe([(-4.3, 0), (-4.2, .7), (-3.7, 1.3), (-3.1, 1.6), (3.1, 1.6), (3.7, 1.3), (4.2, .7), (4.3, 0)], seg=24, mat=m); [b.tube(1.68, 1.5, u - .12, u + .12, seg=24, mat='frame') for u in (-2.4, 0, 2.4)]
        for u in (-2.4, 2.4): b.box((.5, 2.0, .5), (x + u, y, -22.35), 'frame_dark')
for y in (-18.7, -14.6, -10.6): b.pipe([(-19.6, y, -19.2), (19.6, y, -19.2)], .2, 8, 'copper' if y > -15 else 'steel'); b.pipe([(-19.6, y, -21.8), (19.6, y, -21.8)], .14, 7, 'foil_silver')
for x in np.arange(-19.2, 19.5, 4.8): b.box((.25, 26, .3), (x, -6, -18.85), 'frame'); b.box((.35, .35, 3.8), (x, -18.9, -20.5), 'frame'); b.box((.6, .5, .8), (x + 1.2, -18.8, -19.6), 'tech', .05); b.box((.4, .06, .08), (x + 1.2, -19.08, -19.4), 'light_warm')
for x in (-9.6, 0, 9.6):                                    # 泵與閥組
    b.box((1.2, 2.2, 1.6), (x, -17, -21.6), 'accent', .15)
    with b.at(T(x, -17, -20.4), R('y', 90)): b.cyl(.55, -.6, .5, 14, 'steel', .08); b.torus(.6, .1, -.3, seg=16, tube=6, mat='frame')
b.box((40, 26, .3), (0, -6, -22.75), 'hull_dark'); b.box((40, 14, 3.6), (0, 6.5, -20.7), 'hull_dark')
ADD(b, 'fuel', 'fuel', {'steel': 'foil_silver', 'frame': 'frame_dark'}, ex=(0, 0, -14), t=(.3, .8))

# ================================================================ 中軸接駁：脊柱到台地 / 機庫的升降塔與走廊
b = Builder()
for x in (-15.6, 0., 15.6):
    b.tube(4.7, 3.55, x - 1.3, x + 1.3, seg=32, mat='hull_grey', bevel=.12); b.tube(4.78, 4.6, x - .45, x + .45, seg=32, mat='shipwin'); b.tube(4.85, 4.6, x - 1.32, x - 1.1, seg=32, mat='accent')
    b.box((1.3, 10.6, 1.0), (x, 9.8, 0), W, .12); b.box((1.32, 9.6, .22), (x, 9.8, .12), 'shipwin'); b.truss((x, 2.6, TR), (x, 2.6, -3.8), 1.0, 8, .07, 'frame_white', seg=5); b.box((.7, .7, 1.0), (x, 2.6, -8 + x * .1), 'paint_yellow', .06)
ADD(b, 'hub', 'spine')

# ---- 燈與鏡頭
S.light((-4, -19, 4), '#fff1dc', 1.0, 26); S.light((9, 9, -2), '#dfe9ff', .9, 22); S.light((-12, 6, 9), '#ffe6c2', .8, 22); S.light((0, -14, -19.4), '#ffcf96', .35, 12)
S.view('hero', (0, -3, 1.0), 188, -67, 19)
S.view('cut', (0, -3, -1.0), 176, -70, 23, cut=True)
S.view('ex', (3, -6, -1), 285, -68, 18, explode=1)
S.view('in1', (-5, -12, -13), 38, -62, 27, cut=True)
S.view('in2', (4, 15, 5), 40, -96, 14, cut=True)
S.view('in3', (3, 3, -11), 36, -72, 28, cut=True)
S.view('back', (0, 2, 0), 150, 125, 28)
