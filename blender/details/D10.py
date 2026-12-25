"""D10 散熱板切片：翼根檢修艙裡的一塊高溫面板樣段，由右往左一層層掀開。1 單位 = 1 m，地板 z=0。"""
import math
import numpy as np
import shiplib as S
from shiplib import *
G = 'M10_gradu'
S.MATS['D10_hot'] = dict(color='#6f6a68', rough=.9, metal=.75, tex=G, tile=[-26, 4], off=[.60, 0], emissive='#ffffff', estr=.62)       # 右熱左冷
S.MATS['D10_skin'] = dict(color='#4a4645', rough=1, metal=.1, tex=G, tile=[-30, 4], off=[.40, 0], emissive='#ffffff', estr=.5)
S.MATS['D10_li'] = dict(color='#2a0f06', rough=.35, metal=.3, tex='soil', tile=1.6, emissive='#ff5210', estr=1.9)
S.MATS['D10_seal'] = dict(color='#8c9a4a', rough=.55, metal=0, tex=None, tile=1)
S.MATS['D10_caps'] = dict(color='#e8b23c', rough=.25, metal=0, tex=None, tile=1)
S.MATS['D10_alu'] = dict(color='#aab2b8', rough=.45, metal=.9, tex=None, tile=1)
rng = np.random.default_rng(3)
Y = 5.4                                   # 樣段半寬
Z0 = 1.30                                 # 下面板底面
X = dict(skin=(-10, 10), hlo=(-10, 8.0), seal=(-10, 3.6), pipe=(-10, 1.2), hup=(-10, -1.4), net=(-10, -3.4), face=(-10, -5.0))
ZL = dict(skin=Z0, hlo=Z0 + .16, ch=Z0 + 1.65, seal=Z0 + 2.38, pipe=Z0 + 2.86, hup=Z0 + 3.12, net=Z0 + 3.98, face=Z0 + 4.02)
CH = [-4.5 + 1.8 * i for i in range(6)]; CR = .62
EX = dict(hlo=1.1, ch=2.5, seal=4.2, pipe=5.6, hup=7.0, net=8.6, face=9.9)
def lift(k): return (0, 0, EX[k])

# ---------------------------------------------------------------- 下面板
b = Builder()
for i in range(10):
    for j in range(6): b.box((1.97, 1.77, .14), (-9 + i * 2, -4.5 + j * 1.8, Z0 + .07), 'carbon', .02)
b.box((20.1, 10.95, .05), (0, 0, Z0 + .13), 'ceramic_black')
S.add(b, 'skin_low', 'face')

# ---------------------------------------------------------------- 蜂巢芯 (實例)
def comb(name, k, h, x0, x1, z, dz):
    s = .46; p = Builder()
    with p.at(R('y', -90), R('x', 90)): p.lathe([(0, s / 2 / .866), (h, s / 2 / .866), (h, s / 2 / .866 - .024), (0, s / 2 / .866 - .024)], (0, 360), 6, 'D10_alu', closed=True, smooth=False)
    P = [(x0 + s / 2 + i * s, -Y + s * .45 + j * s * .866, z) for i in range(int((x1 - x0) / s)) for j in range(int(2 * Y / (s * .866)))]; P = np.array(P); j = np.round((P[:, 1] + Y) / (s * .866) - .45).astype(int); P[:, 0] += (j % 2) * s / 2; P = P[P[:, 0] < x1 + .01]
    S.inst(p, xf(P, 0, 1.), name, k, ex=(0, 0, EX[dz]), t=(.05, .9))
comb('comb_low', 'comb', .82, *X['hlo'], ZL['hlo'], 'hlo'); comb('comb_up', 'comb', .80, *X['hup'], ZL['hup'], 'hup')
b = Builder()                             # 蜂巢上的薄蓋板 + 流道鞍座
b.box((X['hlo'][1] - 1.7 + 10, 2 * Y, .05), ((X['hlo'][1] - 1.7 - 10) / 2, 0, ZL['hlo'] + .85), 'D10_alu')
for y in CH:
    for x in np.arange(-9.4, 6.3, 1.05):
        for s in (-1, 1): b.prism([(x - .12, y + s * .22), (x + .12, y + s * .22), (x + .12, y + s * .8), (x - .12, y + s * .8)], .34, 'frame', 0, ZL['hlo'] + .87)
S.add(b, 'comb_plate', 'comb', ex=lift('hlo'), t=(.05, .9))

# ---------------------------------------------------------------- 液態鋰流道 (6 條，右段剖開)
b = Builder(); f = Builder(); zc = ZL['ch']
for i, y in enumerate(CH):
    with b.at(T(0, y, zc)), f.at(T(0, y, zc)):
        win = {1: (4.4, 7.0), 3: (4.1, 6.4), 0: (4.0, 5.4)}.get(i)
        segs = [(-10, 7.55, (0, 360))] if not win else [(-10, win[0], (0, 360)), (win[1], 7.55, (0, 360)), (win[0], win[1], (80, 280))]
        for x0, x1, a in segs:
            b.tube(CR, CR - .07, x0, x1, a, 40, 'D10_hot'); b.tube(CR + .05, CR, x0, min(x1, X['seal'][1] + .25), a, 40, 'copper') if x0 < 3.6 else None
        if win:                             # 剖窗：螺旋擾流片 + 液面
            n = 40; xx = np.linspace(win[0] - .2, win[1] + .2, n); tt = (xx - win[0]) * 1.15 + .35; V = np.concatenate([np.c_[xx, np.cos(tt) * s * .53, np.sin(tt) * s * .53] for s in (-1, 1)]); k = np.arange(n - 1); dn = np.tile(np.c_[xx * 0, -np.sin(tt), np.cos(tt)], (2, 1)) * .018
            Q = np.stack([k, k + 1, k + n + 1, k + n], 1); f.mesh(V - dn, [Q], 'steel', True); f.mesh(V + dn, [Q[:, ::-1]], 'steel', True)
            f.lathe([(win[0] - .1, .50), (win[1] + .1, .50)], (95, 265), 28, 'D10_hot'); V = np.array([(win[0] - .1, -.52, -.16), (win[1] + .1, -.52, -.16), (win[1] + .1, .52, -.16), (win[0] - .1, .52, -.16)]); f.mesh(V, np.array([[0, 1, 2, 3]]), 'D10_li')
            for x in win: b.tube(CR + .03, CR - .1, x - .03, x + .03, (80, 280) if x == win[0] else (80, 280), 40, 'accent')
        for x in (-7.2, -2.2, 3.05, 7.3): b.torus(CR + .01, .045, x, seg=40, tube=8, mat='brass')      # 環焊縫
        b.tube(CR - .02, .47, -10.05, -9.9, seg=40, mat='steel')
S.add(b, 'channel', 'channel', ex=lift('ch'), t=(.05, .9)); S.add(f, 'channel_in', 'channel', ex=lift('ch'), t=(.05, .9))
b = Builder()                             # 焊縫：流道縱焊道 + 剛焊好的一圈
for i, y in enumerate(CH):
    with b.at(T(0, y, zc)): b.pipe([(x, .035 * math.sin(x * 9), CR + .015) for x in np.linspace(-9.8, 3.9, 60)], .03, 6, 'brass'); b.torus(CR + .02, .06, 7.62, seg=40, tube=8, mat='brass')
with b.at(T(0, CH[4], zc)): b.torus(CR + .03, .05, 5.2, seg=40, tube=8, mat='brass'); b.torus(CR + .035, .035, 5.2, a=(-20, 60), seg=60, tube=8, mat='molten')
S.add(b, 'weld', 'weld', ex=lift('ch'), t=(.05, .9))

# ---------------------------------------------------------------- 微隕石自封層
b = Builder(); x0, x1 = X['seal']; z = ZL['seal']; hx, hy = 2.55, -3.1
b.box((x1 - x0, 2 * Y, .09), ((x0 + x1) / 2, 0, z + .045), 'D10_seal', .015); b.box((x1 - x0 - .3, 2 * Y, .06), ((x0 + x1 - .3) / 2, 0, z + .12), 'fabric_warm'); b.box((x1 - x0 - .15, 2 * Y, .03), ((x0 + x1 - .15) / 2, 0, z + .10), 'foil_silver')
with b.at(T(hx, hy, z + .12), R('y', -90)):     # 被擊穿後自封的一處
    b.lathe([(0, .62), (.05, .5), (.1, .36), (.06, .26), (.0, .2)], seg=28, mat='D10_seal'); b.lathe([(.02, .28), (.10, .2), (.16, .1), (.18, .0)][::-1], seg=22, mat='steel')
for k in range(9): a = k * 40 + 11; b.rod((hx + .4 * math.cos(rad(a)), hy + .4 * math.sin(rad(a)), z + .17), (hx + (.75 + .3 * (k % 3)) * math.cos(rad(a)), hy + (.75 + .3 * (k % 3)) * math.sin(rad(a)), z + .15), .02, 5, 'steel', r2=.004)
S.add(b, 'seal', 'seal', ex=lift('seal'), t=(.05, .9))
p = Builder(); p.sphere(.055, (0, 0, .02), 10, 'D10_caps'); q = np.array([(x, y) for x in np.arange(-9.7, 3.2, .17) for y in np.arange(-5.25, 5.3, .17)]); q = q + rng.uniform(-.05, .05, q.shape); q = q[(np.hypot(q[:, 0] - hx, q[:, 1] - hy) > .68) & (q[:, 0] > .4)]
S.inst(p, xf(np.c_[q, np.full(len(q), z + .15)], 0, rng.uniform(.7, 1.25, len(q))), 'capsules', 'seal', ex=lift('seal'), t=(.05, .9))

# ---------------------------------------------------------------- 熱管 (沿 Y，把熱攤到整片面板)
b = Builder(); z = ZL['pipe']; xs = np.arange(-9.7, 1.1, .56); r = .21
for i, x in enumerate(xs):
    cut = i in (len(xs) - 1, len(xs) - 3)
    with b.at(T(x, 0, z), R('z', 90)):       # 局部 X = 世界 Y
        for y0, y1, a in (((-Y, Y, (0, 360)),) if not cut else ((-Y, -2.6, (0, 360)), (-2.6, 1.8, (100, 260)), (1.8, Y, (0, 360)))):
            b.tube(r, r - .03, y0, y1, a, 18, 'D10_hot'); b.tube(r - .03, r - .07, y0 + .02 if y0 == -Y else y0, y1, a, 18, 'copper')
        for q in np.arange(-Y + .4, Y, 1.8): b.tube(r + .025, r, q, q + .1, seg=18, mat='frame_dark')
for y in np.arange(-4.5, 4.6, 1.8): b.box((X['pipe'][1] + 9.9, .16, .06), ((X['pipe'][1] - 10.1) / 2, y, z - .24), 'copper')
S.add(b, 'heatpipe', 'heatpipe', ex=lift('pipe'), t=(.05, .9))

# ---------------------------------------------------------------- 感測網
b = Builder(); x0, x1 = X['net']; z = ZL['net']
b.box((x1 - x0, 2 * Y, .025), ((x0 + x1) / 2, 0, z - .16 + .0), 'D10_alu')
for y in np.arange(-5.2, 5.3, .65): b.box((x1 - x0 + .5, .025, .02), ((x0 + x1 + .5) / 2, y, z - .12), 'brass')
for x in np.arange(-9.8, x1 + .45, .65): b.box((.025, 2 * Y, .02), (x, 0, z - .10), 'copper')
N = np.array([(x, y, z - .13) for x in np.arange(-9.8, x1 + .45, 1.3) for y in np.arange(-5.2, 5.3, 1.3)]); b.boxes(xf(N), (.13, .13, .06), 'tech_dark'); b.boxes(xf(N + (0, 0, .06)), (.05, .05, .02), 'light_green')
S.add(b, 'net', 'sensor', ex=lift('net'), t=(.05, .9))

# ---------------------------------------------------------------- 上面板：碳/碳瓦 + 輻射翅
b = Builder(); x0, x1 = X['face']; z = ZL['face']
b.box((x1 - x0, 2 * Y, .05), ((x0 + x1) / 2, 0, z - .07), 'ceramic_black')
for i in range(4):
    for j in range(6):
        if i == 3 and j in (0, 3): continue
        cx, cy = x0 + .625 + i * 1.25, -4.5 + j * 1.8; b.box((1.21, 1.76, .12), (cx, cy, z + .02), 'D10_skin', .025)
        for u in np.linspace(-.5, .5, 6): b.box((.045, 1.62, .15), (cx + u * 1.02, cy, z + .15), 'D10_skin')
        for sx in (-.54, .54):
            for sy in (-.8, .8): b.box((.06, .06, .02), (cx + sx, cy + sy, z + .085), 'steel')
S.add(b, 'face', 'face', ex=lift('face'), t=(.05, .9))

# ---------------------------------------------------------------- 集流管與隔離閥
b = Builder(); v = Builder(); hxm = 10.9
with b.at(T(hxm, 0, zc), R('z', 90)):
    b.tube(.95, .84, -4.9, 6.4, seg=56, mat='D10_hot'); b.tube(.95, .84, -6.3, -4.9, (80, 280), 56, 'D10_hot'); b.tube(1.06, .95, -4.9, 6.2, seg=56, mat='foil_gold'); b.tube(1.06, .95, -5.7, -4.9, (80, 280), 56, 'foil_gold'); b.tube(1.12, 1.06, -4.5, 6.0, seg=56, mat='steel'); b.lathe([(-6.28, .83), (-4.7, .83), (-4.7, 0), (-6.28, 0)], (90, 270), 40, 'D10_li', closed=True)
    b.tube(1.3, .84, 6.0, 6.25, seg=56, mat='steel', bevel=.04); b.cyl(1.3, 6.28, 6.5, 56, 'steel', .04)
    for k in range(16):
        with b.at(R('x', k * 22.5)): b.rod((5.9, 0, 1.18), (6.62, 0, 1.18), .055, 6, 'frame_dark')
    for y in (-3.6, -1.8, 0, 1.8, 3.6): b.tube(1.17, 1.06, y - .06, y + .06, seg=56, mat='frame_dark')
for i, y in enumerate(CH):
    with b.at(T(0, y, zc)):
        b.tube(CR, CR - .08, 9.25, 10.05, seg=36, mat='D10_hot'); b.tube(CR + .16, CR, 9.62, 9.92, seg=36, mat='steel', bevel=.04)
    with v.at(T(8.45, y, zc)):               # 閘閥
        for s in (-1, 1): v.tube(.88, .52, s * .72 - .09, s * .72 + .09, seg=36, mat='steel', bevel=.03); v.tube(.86, .52, s * .88 - .06, s * .88 + .06, seg=36, mat='frame', bevel=.02)
        for k in range(10):
            with v.at(R('x', k * 36)): 
                for s in (-1, 1): v.rod((s * .8 - .22, 0, .76), (s * .8 + .22, 0, .76), .04, 6, 'brass')
        v.lathe([(-.65, .62), (-.35, .82), (.35, .82), (.65, .62)], seg=30, mat='paint_grey')
        with v.at(R('y', -90)):
            v.cyl(.5, .6, 1.05, 24, 'paint_grey', .04); v.cyl(.62, 1.05, 1.17, 24, 'steel', .02); v.cyl(.34, 1.17, 1.75, 20, 'paint_blue' if i != 4 else 'paint_red', .04); v.cyl(.1, 1.75, 2.05, 10, 'steel')
        with v.at(T(0, 0, 2.0), R('y', 90)): v.torus(.3, .03, 0, seg=24, tube=6, mat='paint_yellow'); v.rod((0, -.3, 0), (0, .3, 0), .02, 5, 'paint_yellow'); v.rod((0, 0, -.3), (0, 0, .3), .02, 5, 'paint_yellow')
        v.box((.3, .42, .34), (.0, -.5, 1.4), 'paint_dark', .03); v.box((.02, .1, .1), (.0, -.72, 1.45), 'light_green' if i != 4 else 'light_red')
S.add(b, 'header', 'header', ex=(4.2, 0, EX['ch']), t=(.05, .9)); S.add(v, 'valve', 'valve', ex=(2.0, 0, EX['ch']), t=(.05, .9))

# ---------------------------------------------------------------- 托架與地板
b = Builder()
for x in (-8.5, -3, 2.6, 7.4):
    b.box((.35, 11.4, .3), (x, 0, Z0 - .17), 'paint_yellow', .03)
    for y in (-4.6, 0, 4.6): b.box((.7, .7, .12), (x, y, .12), 'frame', .02); b.rod((x, y, .15), (x, y, .75), .2, 14, 'paint_grey'); b.rod((x, y, .7), (x, y, Z0 - .3), .12, 12, 'steel')
    for s in (-1, 1): b.beam((x, s * 4.4, .3), (x, s * .3, Z0 - .35), .1, .1, 'frame')
for y in (-4.6, 4.6): b.box((16.4, .16, .2), (-.5, y, .95), 'frame')
S.add(b, 'cradle', 'platform')
b = Builder(); FX, FY = 15.5, 9.6
b.box((2 * FX, 2 * FY, .5), (0, 0, -.31), 'hull_grey', .1)
for i in range(10):
    for j in range(6): b.box((3.02, 3.12, .06), (-FX + 1.55 + i * 3.1, -FY + 1.6 + j * 3.2, -.03), 'floor' if (i + j) % 5 else 'tech_dark', .01)
for s in (-1, 1):
    b.box((2 * FX - .4, .25, .02), (0, s * 6.75, .01), 'caution')
    b.box((2 * FX - 1, .16, .1), (0, s * 7.45, .05), 'steel', .02)                      # 龍門軌道
b.box((24, .9, .05), (-1, 0, .02), 'frame_dark')
for x in np.arange(-12, 11, 1.2): b.box((.9, .7, .03), (x, 0, .04), 'tech')
# 後牆：框架、管線、窗
W0 = FY - .2
b.box((2 * FX, .3, 8.2), (0, W0, 4.1), 'hull_grey', .05)
for i in range(8): b.box((.45, .5, 8.4), (-FX + .4 + i * 4.31, W0 - .3, 4.2), 'frame', .05)
for i in range(7):
    cx = -FX + 2.55 + i * 4.31
    if i in (2, 3): b.box((3.4, .1, 2.6), (cx, W0 - .18, 4.6), 'glass_dark'); [b.box((3.6, .2, .14), (cx, W0 - .22, q), 'frame_white', .03) for q in (3.25, 5.95)]; [b.box((.14, .2, 2.8), (cx + s * 1.75, W0 - .22, 4.6), 'frame_white', .03) for s in (-1, 1)]
    else:
        with b.at(T(cx, W0 - .15, 3.4), R('x', 90)): b.box((3.5, 4.6, .12), (0, 0, .05), 'hull_white', .04); b.greeble_plane(3.0, 3.8, 26, (.25, 1.3), (.1, .4), ('tech', 'tech_dark', 'hull_grey', 'frame'), i)
    b.box((2.8, .12, .16), (cx, W0 - .5, 7.5), 'light_white')
for k, (zz, m, r) in enumerate(((6.5, 'foil_silver', .2), (6.95, 'copper', .13), (1.0, 'steel', .16), (.6, 'accent_blue', .11))): b.rod((-FX + .2, W0 - .75, zz), (FX - .2, W0 - .75, zz), r, 12, m)
S.add(b, 'bay', 'bay')

# ---------------------------------------------------------------- 龍門焊接機器人
b = Builder(); gx = 4.2; y1 = 7.45
b.box((2.4, .7, .5), (gx, y1, .42), 'paint_orange', .06); b.box((.75, .6, 7.2), (gx, y1, 4.2), 'hull_white', .08); b.box((1.5, .75, .12), (gx, y1, .12), 'caution')
for s in (-1, 1): b.beam((gx + s * 1.0, y1, .6), (gx, y1, 3.2), .18, .18, 'frame')
b.box((.7, 7.4, .7), (gx, 4.1, 7.6), 'hull_white', .08); b.box((.74, 7.0, .1), (gx, 4.1, 7.2), 'steel'); b.box((.73, .08, .74), (gx, .7, 7.6), 'accent'); b.beam((gx, y1 - .2, 5.4), (gx, 5.0, 7.3), .22, .22, 'frame')
for y in np.arange(.8, 7.2, .5): b.box((.12, .3, .16), (gx, y, 8.02), 'rubber')
ay = CH[4] - .3; b.box((1.1, 1.3, .55), (gx, ay, 6.95), 'paint_orange', .08);
J = [(gx, ay, 6.7), (gx, ay, 6.1), (gx + .9, ay + .9, 5.3), (gx + 1.35, ay + .25, 4.35), (gx + 1.05, CH[4] + .0, zc + CR + .42)]
for i, (p, q) in enumerate(zip(J, J[1:])): b.rod(p, q, .19 - .035 * i, 14, 'hull_white' if i else 'paint_grey', r2=.16 - .035 * i); b.sphere(.24 - .035 * i, q, 16, 'paint_orange' if i < 3 else 'steel')
b.rod(J[-1], (5.2, CH[4], zc + CR + .06), .05, 8, 'steel', r2=.02); b.sphere(.07, (5.2, CH[4], zc + CR + .07), 10, 'light_blue'); b.pipe([(gx - .3, ay, 7.0), (gx + .2, ay + .9, 6.0), (gx + 1.0, ay + .9, 5.0), (gx + 1.2, ay + .2, 4.1)], .035, 6, 'rubber')
S.add(b, 'gantry', 'robot', ex=(-16, 0, 0), t=(0, .8))
b = Builder()                             # 面板爬行檢測機器人
with b.at(T(-7.6, -1.2, ZL['face'] + .24), R('z', 24)):
    for s in (-1, 1): b.box((1.7, .28, .34), (0, s * .52, .19), 'rubber', .1); [b.rod((q, s * .67, .19), (q, s * .7, .19), .11, 12, 'steel') for q in (-.6, -.2, .2, .6)]
    b.box((1.45, .8, .38), (0, 0, .42), 'paint_yellow', .07); b.box((.5, .5, .2), (-.35, 0, .7), 'hull_white', .04); b.rod((-.35, 0, .8), (-.35, 0, 1.25), .03, 6, 'steel'); b.sphere(.06, (-.35, 0, 1.28), 8, 'light_red')
    b.pipe([(.35, 0, .6), (.5, 0, 1.15), (1.15, 0, 1.05), (1.4, 0, .4)], .06, 8, 'frame_white', bend=.15); b.box((.24, 1.3, .16), (1.4, 0, .16), 'tech_dark', .03); b.box((.04, 1.2, .04), (1.27, 0, .1), 'light_blue'); b.box((.06, .3, .12), (.74, 0, .45), 'light_white')
S.add(b, 'crawler', 'robot', ex=lift('face'), t=(.05, .9))

# ---------------------------------------------------------------- 檢修平台、工具、技師
b = Builder(); px0, px1, pz = -11.0, 1.5, 3.4
b.box((px1 - px0, 1.6, .1), ((px0 + px1) / 2, 6.35 + .3, pz), 'tech', .02); b.railing([(px0, 7.35, pz), (px1, 7.35, pz)], 1.05, 1.4, 'paint_yellow'); b.railing([(px0, 5.9, pz), (px0, 7.35, pz)], 1.05, 1.2, 'paint_yellow')
for x in np.linspace(px0 + .2, px1 - .2, 5): [b.box((.14, .14, pz), (x, y, pz / 2), 'frame') for y in (6.0, 7.25)]; b.beam((x, 6.0, pz - .1), (x, 7.25, pz - 1.3), .07, .07, 'frame')
n = 14
for i in range(n): b.box((.28, 1.0, .06), (px1 + .15 + i * .27, 6.6, pz - (i + 1) * pz / (n + 1)), 'tech', .01)
for y in (6.08, 7.12): b.beam((px1, y, pz - .05), (px1 + n * .27 + .2, y, .05), .06, .25, 'frame'); b.pipe([(px1, y, pz + 1), (px1 + n * .27 + .1, y, 1.1), (px1 + n * .27 + .1, y, .1)], .03, 6, 'paint_yellow')
S.add(b, 'platform', 'platform')
b = Builder()                             # 工具車、備品架、控制台
with b.at(T(-1.0, -8.0, 0), R('z', 6)):
    b.box((1.7, .8, .1), (0, 0, .9), 'paint_red', .02); b.box((1.6, .75, .6), (0, 0, .5), 'paint_red', .03); [b.box((1.4, .02, .02), (0, -.385, q), 'steel') for q in (.35, .52, .68)]; [b.sphere(.09, (x, y, .1), 10, 'rubber') for x in (-.7, .7) for y in (-.3, .3)]
    b.box((.5, .3, .18), (-.4, .1, 1.04), 'paint_yellow', .03); b.rod((.1, -.2, .98), (.7, .1, .98), .04, 8, 'steel'); b.rod((.2, .2, .98), (.6, -.25, .98), .03, 8, 'copper')
with b.at(T(-13.2, -3.5, 0), R('z', 90)):                    # 備用熱管架
    for x in (-3.6, 0, 3.6): b.box((.12, .9, 2.6), (x, 0, 1.3), 'frame'); [b.box((.1, 1.2, .08), (x, 0, q), 'frame') for q in (.5, 1.2, 1.9, 2.5)]
    for q in (.5, 1.2, 1.9):
        for k in range(5): b.rod((-4.2, -.44 + k * .22, q + .16), (4.2 - .3 * (k % 3), -.44 + k * .22, q + .16), .1, 12, 'copper' if (k + int(q * 10)) % 3 else 'steel')
S.add(b, 'tools', 'bay')
b = Builder()
with b.at(T(12.7, -5.6, 0), R('z', 62)):                     # 通熱試驗控制台 (面向樣段)
    b.box((2.6, .8, .85), (0, 0, .43), 'paint_dark', .04); b.mesh([(-1.25, -.35, .87), (1.25, -.35, .87), (1.25, .25, 1.12), (-1.25, .25, 1.12)], np.array([[0, 1, 2, 3]]), 'screen'); b.box((2.6, .12, .3), (0, .32, 1.0), 'paint_dark', .02)
    for x in (-.85, 0, .85): b.box((.78, .05, .5), (x, .42, 1.55), 'paint_dark', .02); b.box((.72, .01, .44), (x, .388, 1.55), 'screen'); b.rod((x, .42, 1.1), (x, .42, 1.35), .03, 6, 'steel')
    b.box((3.4, .06, 2.4), (0, .95, 1.2), 'glass'); [b.box((.08, .1, 2.45), (x, .95, 1.22), 'frame_white') for x in (-1.7, 1.7)]; b.box((3.5, .1, .08), (0, .95, 2.44), 'frame_white')
S.add(b, 'console', 'console')
b = Builder()
def helmet(p, rot, z=0): 
    with b.at(T(*p), R('z', rot)): b.sphere(.135, (0, .01, 1.7 + z), 14, 'paint_orange', squash=1.); b.box((.2, .05, .1), (0, .125, 1.66 + z), 'glass_dark')
S.person(b, (12.1, -6.55, 0), 62, 'work', 'fabric_white', 'fabric_grey'); S.person(b, (13.4, -6.5, 0), 50, 'stand', 'fabric_blue')
S.person(b, (8.9, -7.05, 0), 5, 'work', 'foil_silver', 'foil_silver', 1.8); helmet((8.9, -7.05, 0), 5, .1)
S.person(b, (-.2, -7.2, 0), 160, 'work', 'paint_yellow', 'fabric_grey'); helmet((-.2, -7.2, 0), 160)
S.person(b, (-4.0, 6.5, pz + .05), 180, 'work', 'paint_yellow', 'fabric_grey'); helmet((-4.0, 6.5, pz + .05), 180); S.person(b, (-6.4, 6.5, pz + .05), 200, 'stand', 'fabric_white', 'fabric_grey', 1.65); S.person(b, (-11.6, -6.6, 0), -60, 'walk', 'paint_yellow', 'fabric_grey'); helmet((-11.6, -6.6, 0), -60)
S.add(b, 'crew', 'crew')

S.light((4, -3, 7), '#fff1dc', .8, 16); S.light((-7, -4, 9), '#e8f0ff', .7, 16); S.light((10.8, -7.5, 3.2), '#ff7a30', .5, 6); S.light((5.2, 2.7, 4.6), '#8fc4ff', .6, 4)
S.view('hero', target=(.6, -.6, 2.6), dist=46, az=-58, el=27)
S.view('ex', target=(1, 0, 7), dist=56, az=-60, el=17, explode=1)
S.view('close', target=(5.2, -2.2, 3.0), dist=15, az=-62, el=26)
S.view('c2', target=(-3.5, -4.5, 3.6), dist=15, az=-72, el=30)
