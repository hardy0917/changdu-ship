"""D07 登陸艇 — 45 m 行星登陸艇，停在機庫格裡做行前整備。1 單位 = 1 m，機頭 +X，地板 z=0。"""
import math
import numpy as np
import shiplib as S
from shiplib import *
import kit_c as K
from kit_c import Loft, bell, tiles, wall, xprism, yprism, mondrian

RNG = np.random.default_rng(17)
S.MATS['D07_tile'] = {**S.MATS['ceramic_black'], 'color': '#1d1e21', 'tex': 'plate', 'tile': 2.2}
S.MATS['D07_blanket'] = {**S.MATS['hull_white'], 'color': '#e4e2db', 'tex': 'fabric', 'tile': 1.6, 'metal': 0}
S.MATS['D07_primer'] = {**S.MATS['frame'], 'color': '#9aa56a', 'metal': .25}
S.MATS['D07_liner'] = {**S.MATS['paint_white'], 'color': '#d9d6cc'}
S.MATS['D07_glow'] = dict(color='#b9b2a2', rough=1, metal=0, tex=None, tile=4, emissive='#ffdcae', estr=.7)
BL, TL, PR, LN = 'D07_blanket', 'D07_tile', 'D07_primer', 'D07_liner'
RM = dict(                                  # 合併近似材質，減少 draw call
    ground={'hull_dark': 'frame_dark', 'paint_grey': 'steel', 'paint_red': 'paint_orange', 'fabric_white': 'paint_white', 'fabric_warm': 'paint_orange', 'fabric_green': 'fabric_blue', 'D07_tile': 'paint_dark', 'tech': 'frame', 'accent': 'paint_orange', 'paint_blue': 'fabric_blue'},
    cabin={'frame': 'frame_dark', 'accent': 'fabric_warm', 'tech_dark': 'tech', 'paint_blue': 'fabric_blue', 'light_green': 'light_blue', 'paint_grey': 'D07_liner', 'glass_dark': 'paint_dark', 'fabric_green': 'fabric_white', 'foil_silver': 'steel'},
    wall={'paint_grey': 'hull_grey', 'glass_dark': 'frame_dark', 'frame': 'frame_dark', 'paint_dark': 'frame_dark', 'paint_red': 'accent', 'paint_orange': 'accent', 'hull_dark': 'frame_dark'},
    cockpit={'frame': 'frame_dark', 'light_white': 'light_warm', 'rubber': 'frame_dark', 'tech_dark': 'tech', 'paint_dark': 'frame_dark'},
    cargo={'paint_dark': 'frame_dark', 'accent': 'paint_orange', 'radiator_cold': 'steel', 'glass_dark': 'frame_dark'},
    lift_deck={'paint_dark': 'frame_dark', 'radiator_cold': 'steel', 'glass_dark': 'frame_dark', 'frame_white': 'steel'},
    engine={'ceramic_black': 'hull_dark', 'tech_dark': 'tech', 'frame': 'hull_dark', 'light_red': 'light_blue'}, thruster={'ceramic_black': 'hull_dark'},
    wing_near={'hull_white': 'D07_blanket', 'frame_dark': 'steel', 'foil_silver': 'steel'}, wing_far={'hull_white': 'D07_blanket'}, floor={'frame': 'frame_dark', 'steel': 'foil_silver'}, gear={'frame_white': 'hull_white'})
def ADD(b, name, part, **k): return S.add(K.remap(b, RM.get(name, {})), name, part, **k)
ZC = 5.9                                    # 機身中心高
H = Loft.ell(K.LANDER, 96)
V0, V1 = .045, .62                          # 保留的外殼範圍 (v)；其餘朝鏡頭側可拆
UP = T(0, 0, ZC)


def clip(poly, y0):
    """多邊形裁掉 y<y0 的部分"""
    out = []; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]; ia, ib = a[0] >= y0, b[0] >= y0
        if ia: out.append(a)
        if ia != ib: t = (y0 - a[0]) / (b[0] - a[0]); out.append((y0, a[1] + (b[1] - a[1]) * t))
    return np.array(out)


# ================================================================ 機身蒙皮
XK, XT = 18.7, -20.7                        # 機鼻、機尾維持整圈
BAY = (-3.4, 2.6)                           # 腹部升降台開口
WIN = (15.3, 17.5)
def skin(b, x0, x1, va, vb, mat='hull_grey', thick=.16, inner=None, nx=None): H.skin(b, x0, x1, va, vb, nx or max(2, int((x1 - x0) / 1.1)), max(3, int(96 * (vb - va))), mat, thick=thick, inner=inner)
b = Builder()
with b.at(UP):
    skin(b, -22, XT, 0, 1, inner='hull_dark'); H.cap(b, -21.95, 'hull_dark', end=-1)
    for x0, x1, rs in ((XT, BAY[0], [(V0, V1)]), (*BAY, [(V0, .41), (.59, V1)]), (BAY[1], WIN[0], [(V0, V1)]), (*WIN, [(.135, V1)]), (WIN[1], XK, [(V0, V1)])):
        for r in rs: skin(b, x0, x1, *r, inner=PR if x0 < 3 else LN)
    skin(b, XK, 22.6, 0, 1, nx=12); skin(b, *WIN, V0, .135, 'glass', .06)
    for v in (V0 + .003, .09, .135): H.stringer(b, v, *WIN, 6, .16, .12, 'frame_dark', .03)
    for x in WIN: H.rib(b, x, V0, .14, 12, .16, .14, 'frame_dark', .03)
    # 白色隔熱毯 (上半)
    XE = np.r_[np.linspace(-21.9, XT, 2), np.linspace(XT, WIN[0], 19)[1:], WIN[1], XK, 20, 21.2, 22.2]
    H.plates(b, XE, np.linspace(V0, .32, 7), .07, .035, (BL, BL, BL, 'hull_white'), seed=1, sub=(2, 2), keep=lambda x, v, r: not (WIN[0] < x < WIN[1] and v < .13)); H.plates(b, [e for e in XE if e >= XK - .01 or e <= XT + .01], np.linspace(.68, 1 + V0, 8), .07, .035, (BL,), seed=2, keep=lambda x, v, r: x > XK or x < XT)
    H.plates(b, [-19.2, -17.4], [V0, .3], .1, .02, ('accent',), sub=(1, 10)); H.plates(b, [9.0, 9.5], [V0, .315], .09, .02, ('accent',), sub=(1, 10))
ADD(b, 'hull_keep', 'hull', ex=(0, 12, 20), t=(0, .4))
b = Builder()
with b.at(UP):
    c0, c1 = V1, 1 + V0
    for x0, x1, rs in ((XT, BAY[0], [(c0, c1)]), (*BAY, [(c0, c1)]), (BAY[1], WIN[0], [(c0, c1)]), (*WIN, [(c0, .865)]), (WIN[1], XK, [(c0, c1)])):
        for r in rs: skin(b, x0, x1, *r, inner=PR if x0 < 3 else LN)
    skin(b, *WIN, .865, c1, 'glass', .06)
    for v in (.865, .91, .955, 1.0, c1 - .003): H.stringer(b, v, *WIN, 6, .16, .12, 'frame_dark', .03)
    H.plates(b, np.r_[np.linspace(XT, WIN[0], 19), WIN[1], XK], np.linspace(.68, c1, 9), .07, .035, (BL, BL, BL, 'hull_white'), seed=3, keep=lambda x, v, r: not (WIN[0] < x < WIN[1] and (v > .86 or v < .05)))
    H.plates(b, [9.0, 9.5], [.69, c1], .09, .02, ('accent',), sub=(1, 12)); H.plates(b, [-19.2, -17.4], [.7, c1], .1, .02, ('accent',), sub=(1, 12))
    H.plates(b, [11.1, 12.5], [.70, .80], .13, 0, ('hull_grey',), sub=(1, 6)); H.plates(b, [-4.6, -2.4], [.72, .84], .12, .06, ('hull_grey',), sub=(2, 6)); H.plates(b, list(np.arange(4.9, 10.9, .95)), [.765, .795], .1, .5, ('glass_dark',), sub=(1, 1))
ADD(b, 'hull_cut', 'hull', ex=(0, -6, 14.5), t=(0, .4), cut=True)

# ================================================================ 隔熱瓦 (腹部)
def tile_keep(x, v, r): return not (BAY[0] - .05 < x < BAY[1] + .05 and .41 < v < .59) and not (abs(x - 13) < 1.0 and .455 < v < .545)
XB = np.r_[np.linspace(-21.9, BAY[0], 19), np.linspace(BAY[0], BAY[1], 7)[1:], np.linspace(BAY[1], 21, 20)[1:], 22.1]
b = Builder()
with b.at(UP):
    H.plates(b, XB, np.linspace(.32, V1, 12), .11, .03, (TL,), seed=4, sub=(1, 1), keep=tile_keep, bevel=.02, jitter=.05); H.plates(b, [e for e in XB if e > XK - .6 or e < XT + .3], [V1, .65, .68], .11, .03, (TL,), seed=5, sub=(1, 1), bevel=.02, jitter=.05)
    H.plates(b, [20.0, 21.2, 22.2], np.linspace(0, 1, 13), .1, .03, ('hull_grey',), sub=(1, 2), keep=lambda x, v, r: .3 < v < .7)
ADD(b, 'tps_keep', 'tps', ex=(0, 0, -3.6), t=(.05, .45))
b = Builder()
with b.at(UP): H.plates(b, [e for e in XB if XT < e < XK], [V1, .65, .68], .11, .03, (TL,), seed=6, sub=(1, 1), bevel=.02, jitter=.05)
ADD(b, 'tps_cut', 'tps', ex=(0, -9, 1), t=(.05, .45), cut=True)

# ================================================================ 骨架、隔艙、樓板
BH = (-14.4, -8.0, 4.3, 13.3)
b = Builder()
with b.at(UP):
    for x in np.r_[np.arange(-20.4, BH[2], 1.25)]:
        if BAY[0] < x < BAY[1]: H.rib(b, x, V0, .41, 40, .24, .1, PR, -.16); H.rib(b, x, .59, V1, 6, .24, .1, PR, -.16)
        else: H.rib(b, x, V0, V1, 48, .24, .1, PR, -.16)
    for v in np.linspace(V0 + .02, .4, 11): H.stringer(b, v, XT, BH[2], 20, .12, .07, PR, -.16)
    for x in BH:
        q = H.pt(np.full(64, x), np.arange(64) / 64)[:, 1:] * .965; xprism(b, clip(q, -.35), x - .06, x + .06, LN); xprism(b, clip(q, -.37)[:0], 0, 1, LN) if False else None
        for z in (-.6, .6, 1.8): b.box((.2, 7.0, .14), (x + .1, 3.0, z), 'frame') if z < 1 else None
    H.slab(b, -1.05, XT, BH[1], .12, 12, .3, 'frame'); H.slab(b, -1.05, BAY[1] + .15, 18.4, .12, 16, .3, 'frame'); H.slab(b, -1.05, BH[1], BAY[0] - .15, .12, 5, .3, 'frame')
    for s in (-1, 1):                                       # 升降口兩側的走道
        b.box((BAY[1] - BAY[0] + .3, 1.55, .12), ((BAY[0] + BAY[1]) / 2, s * 3.75, -1.11), 'frame'); b.box((BAY[1] - BAY[0], .12, .06), ((BAY[0] + BAY[1]) / 2, s * 3.02, -1.0), 'caution')
    H.slab(b, 1.0, BH[2] + .1, BH[3], .14, 14, .28, LN); b.box((BH[3] - BH[2] - .2, 7.3, .02), ((BH[2] + BH[3]) / 2, 0, 1.01), 'fabric_blue')
    b.beam((-20.5, 0, -1.35), (18, 0, -1.3), .3, .36, PR)
    for x in np.arange(BH[1] + .6, BH[2], 1.0):             # 貨艙地板繫固環
        for y in (-3.9, 3.9): b.box((.16, .16, .05), (x, y, -1.02), 'accent')
ADD(b, 'frame', 'frame')
b = Builder()
with b.at(UP):
    for x in BH:
        q = H.pt(np.full(64, x), np.arange(64) / 64)[:, 1:] * .965; m = q.copy(); m[:, 0] *= -1; c = clip(m, .37); c[:, 0] *= -1; xprism(b, c, x - .06, x + .06, LN)
    for x in np.arange(-20.4, BH[2], 1.25): H.rib(b, x, V1, 1 + V0, 36, .24, .1, PR, -.16)
ADD(b, 'frame_cut', 'frame', ex=(0, -6, 14.5), t=(0, .4), cut=True)

# ================================================================ 駕駛艙
def seat(b, w=.5, mat='fabric_grey', hi=.75):
    """面向 +X 的座椅，原點在地板"""
    b.box((.42, w * .7, .1), (0, 0, .2), 'frame_dark', .02); b.box((.12, w * .5, .3), (-.05, 0, .25), 'frame'); b.box((.48, w, .13), (.02, 0, .44), mat, .04)
    with b.at(T(-.22, 0, .46), R('y', -12)): b.box((.12, w, hi), (0, 0, hi / 2), mat, .045); b.box((.13, w * .55, .2), (0, 0, hi + .12), mat, .04)
    for s in (-1, 1): b.box((.36, .05, .05), (.02, s * (w / 2 + .03), .66), 'frame_dark', .015)
b = Builder()
with b.at(UP):
    H.slab(b, -.25, BH[3] + .1, 18.3, .1, 10, .25, 'floor')
    for y in (-.85, .85):
        with b.at(T(16.1, y, -.25)): seat(b, .56, 'fabric_warm', .8)
        with b.at(T(14.4, y * 1.25, -.25)): seat(b, .56, 'fabric_warm', .8)
    b.box((.5, 3.4, .62), (17.35, 0, .05), 'paint_dark', .08)
    with b.at(T(17.12, 0, .52), R('y', 28)): b.box((.08, 3.3, .5), (0, 0, 0), 'paint_dark', .03); b.boxes(xf([(-.05, y, -.2) for y in (-1.25, -.42, .42, 1.25)]), (.02, .72, .4), 'screen')
    b.box((1.2, .36, .5), (16.4, 0, .0), 'paint_dark', .06); b.boxes(xf([(16.0 + i * .22, y, .25) for i in range(4) for y in (-.09, .09)]), (.05, .05, .09), 'light_white')
    for y in (-.85, .85): b.rod((16.65, y, -.2), (16.6, y, .35), .03, 6, 'frame'); b.rod((16.6, y - .12, .37), (16.6, y + .12, .37), .025, 6, 'rubber')
    b.box((1.4, .5, 1.5), (13.75 + .5, 2.35, .5), 'tech', .04); b.box((.06, .06, 1.1), (13.45, -.3, .3), 'frame'); b.box((.5, 1.6, .16), (15.0, 0, 2.15), 'paint_dark', .04); b.boxes(xf([(15.0 + dx, y, 2.05) for dx in (-.12, .12) for y in np.arange(-.65, .7, .16)]), (.05, .05, .03), 'light_warm')
    S.person(b, (16.02, -.85, -.28), -90, 'sit', 'fabric_white', 'fabric_blue'); S.person(b, (16.02, .85, -.28), -90, 'sit', 'fabric_white', 'fabric_blue'); S.person(b, (14.32, 1.06, -.28), -90, 'sit', 'fabric_warm', 'fabric_grey')
    b.sphere(.75, (19.3, 0, -.45), 16, 'tech_dark'); b.box((1.0, 1.4, .7), (19.0, 0, -.7), 'tech', .05); b.rod((20.4, 0, -.4), (23.8, 0, -.42), .05, 8, 'steel', r2=.02)       # 機鼻雷達與空速管
ADD(b, 'cockpit', 'cockpit', ex=(8, 0, 1.5), t=(.35, .85))

# ================================================================ 客艙
b = Builder()
with b.at(UP):
    p = Builder(); seat(p, .5, 'fabric_blue'); rows = np.arange(5.2, 12.9, .98)
    for x in rows:
        for y in (-2.95, -2.35, -1.75, 1.15, 1.75, 2.35) if False else (-2.55, -1.95, -1.35, 1.35, 1.95, 2.55): b.merge(p, T(x, y, 1.02))
    for s in (-1, 1):
        if s > 0: b.box((7.6, .45, .34), (8.8, 2.75, 2.75), LN, .08); b.box((7.5, .04, .03), (8.8, 2.5, 2.62), 'light_warm'); b.boxes(xf([(x, 2.52, 2.72) for x in np.arange(5.4, 12.6, 1.2)]), (1.1, .03, .24), 'paint_grey')
    b.box((.9, 1.3, 2.0), (12.75, 2.2, 2.05), LN, .06); b.box((.5, .06, .3), (12.7, 1.53, 2.3), 'screen')
    b.boxes(xf([(x, 3.62, 1.9) for x in np.arange(5.4, 12.6, .98)]), (.42, .06, .5), 'light_blue' if False else 'glass_dark')
    r = np.random.default_rng(3); cols_ = [('fabric_warm', 'fabric_grey'), ('fabric_green', 'fabric_blue'), ('fabric_white', 'fabric_grey'), ('fabric_blue', 'paint_dark')]
    for x in rows:
        for y in (-2.55, -1.95, -1.35, 1.35, 1.95):
            if r.random() < .34: a, c = cols_[r.integers(4)]; S.person(b, (x - .06, y, 1.0), -90, 'sit', a, c, r.uniform(1.6, 1.78))
    S.person(b, (12.0, -.1, 1.02), 90, 'stand', 'accent', 'paint_dark', 1.68)
    for x in np.arange(5.0, 12.6, 1.3): b.box((1.15, 1.9, 1.45), (x, 1.7, -.22), ('tech', 'paint_grey', 'tech_dark')[int(x * 2) % 3], .05); b.box((1.0, .04, .08), (x, .73, .3), 'light_green' if int(x) % 2 else 'light_blue')
    for x in np.arange(5.2, 12.4, 1.55):
        with b.at(T(x, -2.6, -.42)): b.lathe([(-.62, 0), (-.58, .3), (-.42, .48), (.42, .48), (.58, .3), (.62, 0)], seg=16, mat='steel' if int(x) % 2 else 'paint_blue')
    b.pipe([(4.6, -1.8, .55), (12.9, -1.8, .55)], .07, 7, 'copper'); b.pipe([(4.6, -1.5, .6), (12.9, -1.5, .6)], .05, 6, 'steel'); b.pipe([(4.6, .3, .7), (12.9, .3, .7)], .12, 8, 'foil_silver')
ADD(b, 'cabin', 'cabin', ex=(3, 0, 2.6), t=(.35, .85))

# ================================================================ 貨艙：探測車、貨箱、腹部升降台
def rover(b, body='paint_white', acc='paint_orange'):
    """六輪加壓探測車：長 5.6 m、寬 2.6 m，車頭 +X"""
    b.box((3.9, 1.7, .3), (0, 0, .75), 'frame_dark', .06); b.prism([(-2.5, -1.05), (1.5, -1.05), (2.45, -.7), (2.45, .7), (1.5, 1.05), (-2.5, 1.05)], 1.5, body, .28, .9)
    b.box((.06, 1.25, .62), (2.44, 0, 1.78), 'glass_dark', .02)
    for s in (-1, 1):
        b.box((1.0, .06, .55), (1.35, s * .93, 1.75), 'glass_dark') if False else None; b.box((.9, .05, .5), (.55, s * 1.06, 1.75), 'glass_dark', .01); b.box((1.0, .05, 1.2), (-1.3, s * 1.06, 1.55), acc, .01); b.box((3.7, .1, .12), (-.4, s * 1.08, 1.02), acc, .02)
        for x in (-1.75, 0, 1.75):
            with b.at(T(x, s * 1.22, .48), R('z', 90)): b.cyl(.48, -.2, .2, 18, 'rubber', .07); b.cyl(.26, -.23, .23, 12, 'steel', .03); b.boxes(np.array([R('x', a) @ T(0, 0, .47) for a in np.arange(0, 360, 24)]), (.38, .07, .05), 'rubber')
            b.beam((x, s * .8, .75), (x, s * 1.05, .5), .12, .16, 'steel')
        b.sphere(.11, (2.42, s * .82, 1.15), 8, 'light_white')
    b.box((1.7, 1.5, .08), (-1.2, 0, 2.44), 'radiator_cold', .02); b.rod((.6, .5, 2.4), (.6, .5, 3.0), .04, 6, 'steel'); b.box((.22, .4, .18), (.6, .5, 3.05), 'paint_dark', .03); b.rod((-2.1, -.6, 2.4), (-2.3, -.6, 3.2), .02, 5, 'steel')
b = Builder()
with b.at(UP, T(-5.9 + .1, -.2, -1.05), R('z', 90)): pass
with b.at(UP, T(-5.4, .4, -1.05), R('z', 0), Sc(.82)): rover(b, 'paint_white', 'paint_blue')
with b.at(UP):
    for (x, y, z, sx, sy, sz, m) in ((-2.4, 3.75, -1.05, 1.3, 1.1, 1.2, 'paint_orange'), (-1.0, 3.75, -1.05, 1.2, 1.1, 1.0, 'paint_grey'), (.4, 3.75, -1.05, 1.3, 1.1, 1.4, 'hull_warm'), (1.8, 3.75, -1.05, 1.2, 1.1, 1.1, 'paint_blue'), (-2.3, 3.7, .17, 1.2, 1.0, .8, 'paint_grey'), (3.4, 2.6, -1.05, 1.1, 1.4, 1.6, 'paint_orange'), (3.4, 1.0, -1.05, 1.1, 1.3, 1.1, 'paint_grey'), (3.4, 1.0, .07, 1.0, 1.2, .8, 'hull_warm'), (1.6, -3.9, -1.05, 1.2, .8, .8, 'paint_grey')):
        b.box((sx, sy, sz), (x, y, z), m, .05, base=True); b.box((sx * 1.01, .05, sz * 1.01), (x, y - sy * .3, z), 'frame_dark', base=True); b.box((sx * 1.01, .05, sz * 1.01), (x, y + sy * .3, z), 'frame_dark', base=True)
    for y in (-1.6, 1.6): b.beam((BH[1] + .2, y, 3.0), (BH[2] - .2, y, 3.0), .14, .22, 'paint_yellow')
    b.box((.5, 3.6, .3), (-.4, 0, 2.8), 'paint_yellow', .04); b.box((.5, .5, .34), (-.4, .3, 2.55), 'frame_dark', .04); b.rod((-.4, .3, 2.4), (-.4, .3, 1.5), .02, 5, 'steel'); b.box((.16, .16, .2), (-.4, .3, 1.4), 'accent', .03)
    for x in np.arange(-7, 4, 2.2): b.box((1.3, .12, .05), (x, 2.4, 3.05), 'light_white')
S.person(b, (1.0, 2.6, ZC - 1.05), 200, 'work', 'paint_orange', 'paint_dark'); S.person(b, (-3.0, -3.7, ZC - 1.05), -60, 'stand', 'paint_orange', 'paint_dark')
ADD(b, 'cargo', 'cargo', ex=(0, 0, 0))
b = Builder(); PZ = .95                                     # 升降台 (下降中)
b.box((BAY[1] - BAY[0] - .3, 5.6, .2), ((BAY[0] + BAY[1]) / 2, 0, PZ - .1), 'frame', .04)
for y in (-2.7, 2.7): b.box((BAY[1] - BAY[0] - .3, .16, .08), ((BAY[0] + BAY[1]) / 2, y, PZ + .03), 'caution')
for x in (BAY[0] + .4, BAY[1] - .4):
    for y in (-2.65, 2.65): b.rod((x, y, PZ), (x, y, ZC - 1.1), .035, 6, 'steel'); b.rod((x, y, ZC - 2.6), (x, y, ZC - 1.1), .08, 8, 'frame_white')
b.beam((BAY[1] - .3, 0, PZ - .1), (BAY[1] + 1.9, 0, .06), 2.8, .08, 'frame')
with b.at(T(-.5, 0, PZ)): rover(b)
ADD(b, 'lift_deck', 'cargo', ex=(0, 0, -5), t=(.3, .8))

# ================================================================ 燃料槽
b = Builder()
with b.at(UP):
    for s, m in ((-1, 'foil_silver'), (1, 'foil_gold')):
        cut = s < 0
        with b.at(T(-11.2, s * 2.15, .75)):
            P = [(-2.75, 0), (-2.68, .75), (-2.4, 1.4), (-1.95, 1.82), (-1.4, 2.0), (1.4, 2.0), (1.95, 1.82), (2.4, 1.4), (2.68, .75), (2.75, 0)]
            if cut: b.shell(P, .16, (15, 262), 48, m, 'steel'); b.lathe([(-2.45, 0), (-2.3, 1.1), (-1.7, 1.75), (1.7, 1.75), (2.3, 1.1), (2.45, 0)], (92, 262), 40, 'water', closed=False); [b.tube(1.8, 1.25, x - .03, x + .03, (15, 262), 40, 'steel') for x in (-1.3, 0, 1.3)]; b.box((4.3, 3.5, .04), (0, 0, -.06), 'field')
            else: b.lathe(P, seg=48, mat=m)
            for x in (-1.75, 1.75): b.tube(2.09, 1.98, x - .1, x + .1, (15, 262) if cut else (0, 360), 48, 'frame')
            b.cyl(.28, 2.6, 2.95, 14, 'steel', .04); b.cyl(.28, -3.1, -2.6, 14, 'steel', .04)
    for y in (-3.6, 3.6): b.sphere(.52, (-8.9, y * .92, -.45), 18, 'brass'); b.sphere(.52, (-13.4, y * .92, -.45), 18, 'brass')
    b.pipe([(-13.9, -2.15, .75), (-14.9, -2.15, .75), (-14.9, -1.9, .2), (-16, -1.9, .2)], .2, 10, 'steel', bend=.3); b.pipe([(-13.9, 2.15, .75), (-15.1, 2.15, .75), (-15.1, 1.9, .9), (-16, 1.9, .9)], .2, 10, 'foil_gold', bend=.3)
ADD(b, 'tank', 'tank', ex=(-1.5, 0, 3), t=(.35, .85))

# ================================================================ 主引擎
b = Builder()
with b.at(UP):
    for y in (-1.9, 1.9):
        with b.at(T(0, y, .35)):
            bell(b, -21.9, 1.5, 3.6, 0, 0, 40, 'hull_dark', 'light_blue')
            b.lathe([(-21.9, .62), (-21.2, .5), (-20.7, .78), (-19.6, .82), (-19.0, .6), (-18.7, .3), (-18.7, 0)], seg=28, mat='copper'); b.tube(.98, .82, -20.4, -20.15, seg=28, mat='steel', bevel=.03); b.tube(1.0, .8, -19.4, -19.15, seg=28, mat='steel', bevel=.03)
            for a in np.arange(0, 360, 30): b.rod(*[(x, .96 * math.sin(rad(a)), .96 * math.cos(rad(a))) for x in (-20.3, -19.3)], .035, 5, 'steel')
            with b.at(T(-18.0, .0, 1.15)): b.cyl(.42, -.7, .5, 18, 'steel', .08); b.cyl(.55, -.35, -.05, 18, 'frame', .05); b.cyl(.3, .5, .95, 14, 'copper', .05)
            with b.at(T(-18.0, .0, -.85)): b.cyl(.36, -.6, .5, 18, 'steel', .08); b.cyl(.48, -.3, 0, 18, 'frame', .05)
            b.pipe([(-17.2, 0, 1.15), (-16.4, 0, 1.15), (-16.2, 0, .3)], .16, 9, 'copper', bend=.3); b.pipe([(-18.4, 0, 1.0), (-19.2, .5, 1.0), (-19.2, .7, .3)], .11, 8, 'steel', bend=.25); b.pipe([(-18.5, 0, -.8), (-19.8, .1, -1.05), (-20.9, .1, -.75)], .1, 8, 'copper', bend=.3)
            for s in (-1, 1): b.rod((-16.4, s * .9, -.9), (-19.3, s * .5, -.5), .08, 8, 'frame_white'); b.rod((-16.4, s * .9, 1.0), (-19.3, s * .5, .5), .08, 8, 'frame_white')
    b.box((.3, 7.2, .3), (-16.3, 0, -.95), 'frame', .04); b.box((.3, 7.2, .3), (-16.3, 0, 1.6), 'frame', .04)
    for y in (-3.4, -.35, .35, 3.4): b.box((.28, .22, 2.7), (-16.3, y, .3), 'frame', .03)
    b.box((1.2, .9, .8), (-15.2, 3.3, -.55), 'tech', .05); b.box((1.0, .7, 1.2), (-15.3, 0, -.4), 'tech_dark', .05); b.box((.06, .5, .1), (-14.78, 0, .0), 'light_red')
ADD(b, 'engine', 'engine', ex=(-11, 0, 2), t=(.3, .8))

# ================================================================ 垂直起降推進器與姿態噴口
b = Builder()
with b.at(UP):
    for x in (-15.6, 7.4):
        for s in (-1, 1):
            yy = s * (4.55 if x < 0 else 3.6)
            with b.at(T(x, yy, -.35), R('y', -90)): b.tube(1.02, .78, -.95, .35, seg=28, mat='hull_grey', bevel=.05); bell(b, -.1, .74, .95, seg=20, mat='hull_dark', glow='light_blue')
    for s in (-1, 1): b.box((1.1, .3, .6), (19.4, s * 2.0, .2), 'hull_grey', .06); [b.cyl(.1, 0, 0.01, 6, 'hull_black') if False else None for _ in ()]
    for s in (-1, 1):
        for dx in (-.3, .1, .5):
            with b.at(T(19.3 + dx, s * 2.16, .25), R('z', s * 90)): b.tube(.1, .06, 0, .12, seg=12, mat='steel')
        for dz in (-.3, .3):
            with b.at(T(-20.8, s * 4.42, .6 + dz), R('z', s * 90)): b.tube(.14, .08, 0, .2, seg=12, mat='steel')
ADD(b, 'thruster', 'thruster', ex=(0, 0, -5.5), t=(.2, .7))

# ================================================================ 機翼
LEY, LEX = np.array([4.0, 10.4, 14.2]), np.array([2.6, -8.2, -15.0]); TE = -19.4; HINGE = 10.4
def tw(y): return np.interp(y, [4, 14.2], [1.05, .32])
def foil(u, y):
    """弦向 0..1 (前→後)，回傳上、下表面 z (相對翼中面)"""
    t = tw(y); f = 2.6 * (np.sqrt(np.maximum(u, 0)) * (1 - u) + .06 * (1 - u)); f = f / 1.05; return t * .62 * f + .03, -t * .38 * f - .03
def surf(b, y0, y1, u0, u1, top, mat, s, thick=.05, nu=10, ny=8, flip=False):
    U, Y = np.meshgrid(np.linspace(u0, u1, nu + 1), np.linspace(y0, y1, ny + 1), indexing='ij'); le = np.interp(Y, LEY, LEX); X = le + (TE - le) * U; zu, zl = foil(U, Y); Z = zu if top else zl
    P = np.stack([X, s * Y, Z], -1).reshape(-1, 3); w = ny + 1; i, j = np.meshgrid(np.arange(nu), np.arange(ny), indexing='ij'); i, j = i.ravel(), j.ravel(); f = np.stack([i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1], 1)
    up = (s < 0) == top                                    # 朝外的繞向
    b.mesh(P, f if up else f[:, ::-1], mat, True)
    if thick:
        Q = P + (0, 0, -thick if top else thick); b.mesh(Q, f[:, ::-1] if up else f, 'D07_primer', True); g = np.arange(len(P)).reshape(nu + 1, ny + 1)
        for e, fl in ((g[0], 0), (g[-1], 1), (g[:, 0], 1), (g[:, -1], 0)): k = np.stack([e[:-1], e[1:], e[1:] + len(P), e[:-1] + len(P)], 1); b.mesh(np.r_[P, Q], k if (fl == 1) == up else k[:, ::-1], mat)
def ribs(b, y0, y1, ys, s):
    for y in ys:
        u = np.linspace(.02, .9, 16); le = np.interp(y, LEY, LEX); x = le + (TE - le) * u; zu, zl = foil(u, y); P = [(a, c * .86 - .07) for a, c in zip(x, zu)] + [(a, c * .86 + .07) for a, c in zip(x[::-1], zl[::-1])]
        yprism(b, P, s * y - .04, s * y + .04, PR)
    for u in (.12, .4, .68):
        a, c = [(np.interp(y, LEY, LEX) + (TE - np.interp(y, LEY, LEX)) * u, s * y, .06) for y in (y0, y1)]; h = tw(y1) * .62; b.beam(a, c, .1, h, PR)
def skins(b, y0, y1, s, top=True, edge=True):
    if top: surf(b, y0, y1, 0, .86, True, BL, s)
    surf(b, y0, y1, 0, .86, False, TL, s); surf(b, y0, y1, 0, .07, True, TL, s, .03, 3) if edge else None
def elevon(b, ys, s, tilt=6):
    for y0, y1 in zip(ys, ys[1:]):
        le = np.interp((y0 + y1) / 2, LEY, LEX); xh = le + (TE - le) * .87
        with b.at(T(xh, s * (y0 + y1) / 2, 0), R('y', -tilt)): yprism(b, [(0, .13), (-.1, .16), (TE - xh - .3, .02), (TE - xh - .3, -.02), (-.1, -.12), (0, -.1)], -(y1 - y0) / 2 + .06, (y1 - y0) / 2 - .06, 'hull_white')
        with b.at(T(xh + .02, s * y0, 0), R('z', 90)): b.cyl(.09, *(sorted((s * .2, s * (y1 - y0 - .2)))), 8, 'steel')
def winglet(b, s):
    with b.at(T(0, s * 14.15, .02), R('x', s * -12 + 0), T(0, 0, 0)):
        yprism(b, [(-14.9, 0), (-19.3, 0), (-20.6, 4.6), (-18.9, 4.6)], -.11, .11, BL); yprism(b, [(-18.0, 3.2), (-19.95, 3.2), (-20.65, 4.7), (-18.85, 4.7)], -.14, .14, 'accent'); b.sphere(.09, (-19.8, 0, 4.8), 8, 'light_red' if s < 0 else 'light_green')
WM = T(0, 0, ZC - 1.0)
for s, nm in ((-1, 'near'), (1, 'far')):
    b = Builder()
    with b.at(WM):
        ribs(b, 4.0, HINGE - .15, np.arange(4.6, HINGE, 1.13), s); skins(b, 3.9, HINGE - .1, s, top=s > 0); elevon(b, [4.8, 7.4, 10.1], s); b.box((9.5, .3, .7), (-13.6, s * (HINGE - .2), .05), 'steel', .05)
        if s < 0: surf(b, 3.9, 6.2, 0, .86, True, BL, s, ny=4); surf(b, 6.2, HINGE - .1, .55, .86, True, BL, s, ny=5)
        for x in (-10.2, -13.4, -16.8):
            with b.at(T(x, s * HINGE, .22)): b.cyl(.2, -.55, .55, 14, 'steel', .03); b.cyl(.24, -.12, .12, 14, 'accent')
        if s < 0:
            with b.at(T(-15.6, s * 8.6, .15)): b.box((.4, 1.3, .16), (0, 0, -.06), 'frame_dark', .04)
            b.pipe([(-15.6, -4.4, .1), (-15.6, -7.8, .1)], .06, 7, 'copper'); b.pipe([(-12.0, -4.4, .05), (-12.0, -9.6, .05)], .08, 7, 'foil_silver')
        with b.at(T(0, s * HINGE, .22), R('x', s * 98 if s > 0 else 0), T(0, -s * HINGE, -.22)):      # 外翼：遠側摺起
            ribs(b, HINGE + .15, 14.1, (HINGE + .3, 11.6, 12.8, 13.9), s); skins(b, HINGE + .1, 14.2, s, top=True); elevon(b, [10.7, 13.8], s); winglet(b, s)
    ADD(b, f'wing_{nm}', 'wing', ex=(0, -9, -1) if s < 0 else (0, 11, -1), t=(.1, .55))
b = Builder()
with b.at(WM): surf(b, 6.2, HINGE - .1, 0, .55, True, BL, -1, ny=5)
ADD(b, 'wing_cut', 'wing', ex=(0, -9, 4), t=(0, .4), cut=True)

# ================================================================ 起落架
b = Builder()
def leg(b, x, y, zt, nw=2, r=.62):
    b.rod((x, y, r), (x, y, zt), .17, 14, 'steel'); b.rod((x, y, zt - 1.6), (x, y, zt + .2), .25, 14, 'hull_white'); b.torus(.2, .05, 0, seg=12, tube=6) if False else None
    b.rod((x, y, r + .7), (x + 1.7, y, zt), .09, 10, 'frame_white'); b.rod((x, y, r + .5), (x - .55, y, r + 1.0), .05, 8, 'steel'); b.rod((x - .55, y, r + 1.0), (x, y, zt - 1.5), .05, 8, 'steel'); b.pipe([(x - .2, y, zt), (x - .24, y, 1.6), (x - .1, y, r + .1)], .025, 5, 'rubber')
    for dx in ((-.75, .75) if nw == 4 else (0,)):
        b.rod((x + dx, y - .55, r), (x + dx, y + .55, r), .1, 10, 'steel')
        for s in (-1, 1):
            with b.at(T(x + dx, y + s * .42, r), R('z', 90)): b.lathe([(-.19, .3), (-.21, .5), (-.14, r - .02), (0, r), (.14, r - .02), (.21, .5), (.19, .3)], seg=28, mat='rubber'); b.cyl(.31, -.15, .15, 18, 'hull_white', .03); b.cyl(.12, -.2, .2, 10, 'steel', .02)
    if nw == 4: b.beam((x - .85, y, r), (x + .85, y, r), .2, .22, 'steel', .03)
leg(b, 13.0, 0, ZC - 1.4)
for s in (-1, 1):
    leg(b, -9.6, s * 3.6, ZC - 1.5, 4); b.box((3.0, .08, 1.3), (-9.6, s * 4.55, ZC - 2.35), TL, .02); b.box((2.0, .07, .9), (13.0, s * .75, ZC - 2.2), TL, .02)
ADD(b, 'gear', 'gear', ex=(0, 0, -5.5), t=(.2, .7))

# ================================================================ 地勤：梯車、加注車、電源車、人員
b = Builder()
SX, DH = 11.8, ZC + 1.0                                     # 梯車對準客艙門
with b.at(T(SX, -5.0, 0)):                                   # 局部 -Y 往外下樓
    n = 26; run, rise = .29, (DH - .45) / 26
    b.box((1.7, 1.6, .1), (0, .1, DH - .05), 'steel'); b.box((1.7, .25, .12), (0, .85, DH - .04), 'rubber')
    for i in range(n): b.box((1.35, run + .03, .05), (0, -.75 - run * i, DH - rise * (i + 1)), 'steel'); b.box((1.35, .03, .04), (0, -.9 - run * i, DH - rise * (i + 1) + .03), 'paint_yellow')
    ye, ze = -.7 - run * n, .45
    for s in (-1, 1):
        b.beam((s * .74, -.6, DH - .2), (s * .74, ye, ze - .1), .08, .3, 'paint_white'); b.railing([(s * .8, .8, DH), (s * .8, -.65, DH)], 1.05, .8, 'paint_yellow', .025)
        for hh in (1.0, .55): b.rod((s * .78, -.7, DH + hh), (s * .78, ye, ze + hh), .024, 6, 'paint_yellow')
        for t in np.linspace(0, 1, 8): y = -.7 + (ye + .7) * t; z = DH + (ze - DH) * t; b.rod((s * .78, y, z - .05), (s * .78, y, z + 1.0), .02, 5, 'paint_yellow')
        b.rod((s * .6, -.1, DH - .1), (s * .6, -3.4, .8), .09, 8, 'steel'); b.rod((s * .6, -.3, .8), (s * .6, -3.6, 3.7), .07, 8, 'steel')
    b.box((1.9, 6.4, .35), (0, -3.6, .72), 'paint_white', .06); b.box((1.8, 1.5, 1.5), (0, -7.6 + .3, 1.5) if False else (0, -.9, 1.35), 'paint_white', .12); b.box((1.6, .05, .6), (0, -1.67, 1.7), 'glass_dark'); b.box((.05, 1.0, .6), (.91, -.9, 1.7), 'glass_dark'); b.box((1.92, 6.3, .1), (0, -3.6, .56), 'accent', .02)
    for y in (-1.3, -5.6):
        for s in (-1, 1):
            with b.at(T(s * .85, y, .42), R('z', 0)): b.cyl(.42, -.15, .15, 18, 'rubber', .06); b.cyl(.2, -.17, .17, 12, 'steel', .02)
def cart(b, x, y, rot, L=4.2, W=2.0, tank='foil_silver', cab='paint_yellow'):
    with b.at(T(x, y, 0), R('z', rot)):
        b.box((L, W, .3), (0, 0, .7), 'frame_dark', .05); b.box((1.0, W * .95, 1.3), (L / 2 - .3, 0, 1.45), cab, .12); b.box((.05, W * .75, .55), (L / 2 + .21, 0, 1.75), 'glass_dark')
        if tank:
            with b.at(T(-.6, 0, 1.7)): b.lathe([(-1.45, 0), (-1.38, .5), (-1.15, .82), (1.15, .82), (1.38, .5), (1.45, 0)], seg=24, mat=tank); [b.tube(.87, .8, u - .06, u + .06, seg=24, mat='frame') for u in (-.8, .8)]
        else: b.box((2.6, W * .9, 1.1), (-.6, 0, 1.4), 'paint_grey', .06); b.boxes(xf([(-1.5 + i * .3, -W * .46, 1.1) for i in range(6)]), (.16, .04, .6), 'hull_dark'); b.box((.5, .05, .3), (.4, -W * .46, 1.6), 'screen')
        b.box((.5, W * .9, .8), (-L / 2 + .15, 0, 1.2), 'tech', .04)
        for u in (-L / 2 + .7, L / 2 - .7):
            for s in (-1, 1):
                with b.at(T(u, s * W * .46, .42), R('z', 90)): b.cyl(.42, -.14, .14, 18, 'rubber', .06); b.cyl(.2, -.16, .16, 12, 'steel', .02)
cart(b, -18.0, -16.4, 8, 5.4, 2.2); cart(b, -24.8, -13.2, -62, 5.4, 2.2, 'foil_gold'); cart(b, 22.5, -8.0, 160, 3.6, 1.8, None)
b.pipe([(-20.6, -16.7, 1.2), (-21.8, -15.8, .3), (-19.0, -12.4, .12), (-14.4, -9.4, .12), (-12.6, -6.4, .3), (-12.4, -4.9, 3.0), (-12.4, -4.3, ZC - 1.2)], .11, 9, 'foil_silver', bend=1.2, bn=8)
b.pipe([(-23.6, -11.0, 1.2), (-22.4, -9.2, .3), (-17.6, -8.2, .12), (-14.2, -6.2, .3), (-13.6, -4.9, 3.0), (-13.6, -4.3, ZC - 1.2)], .11, 9, 'copper', bend=1.2, bn=8)
b.pipe([(21.0, -7.6, 1.2), (19.8, -6.6, .1), (16.2, -4.0, .1), (14.6, -1.2, .3), (14.4, -.8, ZC - 1.9)], .06, 7, 'rubber', bend=.9, bn=6)
# 工作台、工具櫃、錐桶
for x, y, m in ((-6.4, -14.6, 'paint_red'), (-5.2, -14.6, 'paint_red'), (6.6, 14.6, 'paint_blue')): b.box((1.0, .6, 1.0), (x, y, .62), m, .03); b.boxes(xf([(x, y - .31, .2 + i * .22) for i in range(4)]), (.9, .02, .17), 'steel'); b.box((1.04, .64, .04), (x, y, 1.14), 'rubber')
for x, y in ((-20.5, -7.6), (-26.4, -3.0), (-26.4, 3.0), (15.6, -11.4), (8.4, -13.6), (-1.0, -15.0), (24.2, -2.4)): b.box((.36, .36, .04), (x, y, .02), 'rubber'); b.rod((x, y, .04), (x, y, .62), .15, 12, 'paint_orange', r2=.03); b.rod((x, y, .28), (x, y, .4), .097, 12, 'paint_white', r2=.072)
with b.at(T(5.0, -7.6, 0)):                                   # 換瓦工作台
    b.box((2.6, 1.6, .1), (0, 0, 1.55), 'steel'); b.railing([(-1.25, .75, 1.6), (-1.25, -.75, 1.6), (1.25, -.75, 1.6), (1.25, .75, 1.6)], 1.0, 1.0, 'paint_yellow', .022); b.box((2.5, 1.5, .2), (0, 0, .35), 'paint_yellow', .04)
    for s in (-1, 1): b.beam((-1.1, s * .65, .42), (1.1, s * .65, 1.5), .06, .1, 'frame'); b.beam((1.1, s * .65, .42), (-1.1, s * .65, 1.5), .06, .1, 'frame')
    for x in (-1, 1):
        for y in (-.6, .6):
            with b.at(T(x, y, .16), R('z', 90)): b.cyl(.16, -.06, .06, 12, 'rubber')
    b.boxes(xf([(-.7, .3, 1.6), (-.7, .3, 1.72), (-.7, .3, 1.84)], [0, 6, -4]), (.8, .7, .1), TL)
P_ = [((5.3, -7.7, 1.6), 0, 'work', 'paint_orange', 'paint_dark'), ((3.2, -8.8, 0), -40, 'stand', 'paint_orange', 'paint_dark'), ((-12.9, -7.6, 0), 0, 'work', 'fabric_white', 'fabric_white'), ((-21.5, -14.2, 0), 150, 'work', 'paint_yellow', 'paint_dark'), ((-8.0, -13.6, 0), 200, 'stand', 'fabric_blue', 'fabric_grey'), ((-7.0, -13.0, 0), 60, 'walk', 'paint_orange', 'paint_dark'), ((17.4, -9.2, 0), 60, 'walk', 'paint_yellow', 'paint_dark'), ((19.6, -5.4, 0), 40, 'work', 'paint_yellow', 'paint_dark'), ((SX - .3, -13.6, 0), 0, 'walk', 'fabric_green', 'fabric_blue'), ((SX + .5, -14.8, 0), 0, 'walk', 'fabric_warm', 'fabric_grey'), ((SX - .2, -15.9, 0), 8, 'walk', 'fabric_white', 'fabric_blue'), ((3.9, -2.2, 0), 100, 'work', 'paint_orange', 'paint_dark'), ((-4.4, -4.6, 0), -90, 'stand', 'paint_orange', 'paint_dark'), ((SX, -5.1, DH), 0, 'walk', 'fabric_blue', 'fabric_grey')]
for p, r, po, t, c in P_: S.person(b, p, r, po, t, c, RNG.uniform(1.6, 1.8))
i = 9; y = -5.0 - .9 - .29 * i; S.person(b, (SX + .1, y, DH - rise * (i + 1) + .03), 0, 'walk', 'fabric_warm', 'paint_dark')
ADD(b, 'ground', 'ground', ex=(0, -7, -9), t=(.15, .6))

# ================================================================ 機庫格：地板、後牆、供應管線
b = Builder(); X0, X1, Y0, Y1 = -30, 28, -19, 16
b.box((X1 - X0, Y1 - Y0, .5), ((X0 + X1) / 2, (Y0 + Y1) / 2, -.25), 'floor'); b.box((X1 - X0, Y1 - Y0, .9), ((X0 + X1) / 2, (Y0 + Y1) / 2, -1.4), 'frame_dark'); b.boxes(xf([(x, (Y0 + Y1) / 2, -.95) for x in np.arange(X0 + .4, X1, 3.56)]), (.35, Y1 - Y0 - .1, .46), 'frame')
for y, m in ((-18.4, 'copper'), (-17.8, 'foil_silver'), (-17.3, 'steel')): b.pipe([(X0 + .1, y, -.72), (X1 - .1, y, -.72)], .16, 8, m)
for y0 in (-6.6, 6.6): b.box((52, .14, .02), (-1, y0, .01), 'paint_yellow')
b.box((.14, 13.2, .02), (25, 0, .01), 'paint_yellow'); b.box((.14, 13.2, .02), (-27, 0, .01), 'paint_yellow'); b.boxes(xf([(x, 0, .0) for x in np.arange(15, 24.5, 1.6)]), (.9, .16, .02), 'paint_yellow'); b.box((X1 - X0, .7, .02), ((X0 + X1) / 2, Y0 + .5, .01), 'caution')
b.box((6.6, 6.2, .03), ((BAY[0] + BAY[1]) / 2, 0, .012), 'paint_dark'); [b.box((6.6, .2, .035), (-.4, y, .015), 'caution') for y in (-3.1, 3.1)]
b.boxes(xf([(x, y, 0) for x in np.arange(-28, 27, 4.) for y in (-15.6, -10.2, 10.2, 14.4)]), (.3, .3, .03), 'steel')           # 磁靴固定點
ADD(b, 'floor', 'bay', ex=(0, 0, -11), t=(.15, .6))
b = Builder(); WH = 13.5
b.box((X1 - X0, .5, WH), ((X0 + X1) / 2, Y1 + .1, WH / 2), 'hull_dark')
with b.at(T(0, Y1 - .15, 0) @ K.XZ):
    hol = [(-9, 0, 9, 8.4), (-27.6, 6.4, -19.6, 9.2), (13.4, 0, 17, 3.0)]; wall(b, (X0 + .1, .3, X1 - .1, WH - .1), hol, 1.8, 4.4, .16, .06, ('hull_white', 'hull_white', 'hull_white', 'paint_grey'), 11, .03)
    for i in range(5): b.box((17.6, 1.6, .16), (0, .85 + i * 1.68, .06), 'hull_grey', .05); b.box((17.6, .14, .22), (0, 1.62 + i * 1.68, .08), 'frame_dark')
    b.box((18.4, .3, .3), (0, 8.55, .12), 'caution'); b.box((.3, 8.4, .3), (-9.1, 4.2, .12), 'caution'); b.box((.3, 8.4, .3), (9.1, 4.2, .12), 'caution'); K.digits(b, '07', 2.6, 'accent', .06) if False else None
    b.box((8, 2.8, .05), (-23.6, 7.8, -.02), 'D07_glow'); b.boxes(xf([(x, 6.9, .02) for x in np.arange(-26.6, -20, 1.55)]), (1.0, .5, .1), 'paint_dark'); b.boxes(xf([(x, 7.45, .02) for x in np.arange(-26.6, -20, 1.55)]), (.7, .42, .06), 'screen'); b.box((8, 2.8, .06), (-23.6, 7.8, .1), 'glass'); b.boxes(xf([(x, 7.8, .08) for x in np.arange(-27.4, -19.4, 1.55)]), (.12, 2.8, .16), 'frame_dark'); b.box((3.4, 3.0, .1), (15.2, 1.5, .0), 'accent', .02); b.box((.9, .5, .06), (15.2, 2.2, .06), 'glass_dark')
    with b.at(T(19.6, 7.4, .16)): K.digits(b, '3-07', 2.0, 'accent', .05)
for i, (z, m, r) in enumerate(((11.6, 'copper', .2), (11.0, 'foil_silver', .26), (10.4, 'steel', .16))): b.pipe([(X0 + .2, Y1 - .55, z), (X1 - .2, Y1 - .55, z)], r, 10, m)
for x in np.arange(X0 + 2, X1, 6): b.box((.2, .7, 1.9), (x, Y1 - .5, 11.0), 'frame', .02); b.box((2.6, .3, .14), (x + 3, Y1 - .5, 12.9), 'light_white')
for x in (-13.5, 11.4): b.box((1.5, .8, 2.2), (x, Y1 - .6, 1.1), 'tech', .04); b.box((.9, .05, .5), (x, Y1 - 1.02, 1.6), 'screen'); b.pipe([(x, Y1 - .6, 2.2), (x, Y1 - .6, 10.3)], .1, 7, 'steel')
b.box((1.6, .7, 2.0), (21.4, Y1 - .6, 1.0), 'paint_red', .04); b.boxes(xf([(20 + i * 1.0, Y1 - 1.6, 0) for i in (3.2, 4.4)]), (1.0, 1.0, 1.0), 'paint_orange')
ADD(b, 'wall', 'bay', ex=(0, 16, 0), t=(0, .45))

S.light((8.5, -2.5, ZC + 2.4), '#fff0d8', .55, 9); S.light((-2, -4, ZC + 2.8), '#fff4e2', .7, 12); S.light((-17, -5, ZC + 1.5), '#cfe2ff', .5, 10); S.light((2, 6, 12), '#eaf0ff', .8, 18)
S.view('hero', (-.6, -2.5, 4.2), 81, -72, 19, 36, cut=True); S.view('ex', (-1, 0, 8.5), 134, -70, 17, 36, explode=1); S.view('close', (8.6, -1.6, 6.4), 21, -66, 18, 38, cut=True)
S.view('rear', (-14, -2, 5.6), 24, -78, 20, 38, cut=True); S.view('full', (-1.5, 0, 4.6), 76, -48, 20, 36)
