"""E12 船殼維修現場 (1u = 1 m)：散熱皮到冰盾的真實構造"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K, kit_d as KD
rng = np.random.default_rng(12); W, D = 32., 20.; mt = K.mt; mt('E12_rad', '#262a30', 'hex', 3, 1., .35); mt('E12_gap', '#0a0c10', rough=1.)
HOLE = (-9, 5, -20.1, -4)      # 掀開的一塊 (x0,x1,y0,y1)
inh = lambda x, y: HOLE[0] < x < HOLE[1] and y < HOLE[3]
# 第 1 層：散熱面板 4×4 m
p = Builder(); p.box((3.86, 3.86, .16), (0, 0, 0), 'E12_rad', .05); p.box((3.3, 3.3, .03), (0, 0, .09), 'ceramic_black'); [p.box((3.3, .05, .05), (0, y, .11), 'copper') for y in (-1.1, 0, 1.1)]; [p.cyl(.0001, 0, .001) if 0 else p.box((.22, .22, .08), (sx * 1.7, sy * 1.7, .1), 'steel', .03) for sx in (-1, 1) for sy in (-1, 1)]
C_ = [(x, y, 0) for x in np.arange(-30, 31, 4) for y in np.arange(-18, 19, 4) if not inh(x, y)]; S.inst(p, xf(np.array(C_)), 'panels', 'panel', ex=(0, 0, 17), t=(0, .55))
b = Builder()                                    # 正被吊起來的一塊
with b.at(T(9, -11, 7.4), R('y', 14), R('x', -10)): b.merge(p)
S.add(b, 'lifted', 'panel', ex=(0, 0, 17), t=(0, .55))
# 第 2 層：熱管
def tray(b, z, th, m, step=0): 
    x0, x1, y0, y1 = HOLE; x0 += step; x1 -= step; y1 -= step
    for a, c, e, g in ((-W, x0, -D, D), (x1, W, -D, D), (x0, x1, y1, D)): b.box((c - a, g - e, th), ((a + c) / 2, (e + g) / 2, z - th / 2), m)
b = Builder(); tray(b, -.35, .12, 'foil_silver', .6)
for y in np.arange(-19, 20, 2.): b.rod((-W, y, -.2), (W if y > HOLE[3] else HOLE[0] + .6, y, -.2), .13, 8, 'copper'); y < HOLE[3] and b.rod((HOLE[1] - .6, y, -.2), (W, y, -.2), .13, 8, 'copper')
for x in (-W + .6, W - .6): b.rod((x, -D, -.22), (x, D, -.22), .24, 12, 'accent')
S.add(b, 'pipes', 'pipes', ex=(0, 0, 11), t=(.05, .6))
b = Builder(); [tray(b, -.6 - k * .34, .2, ('foil_gold', 'fabric_white', 'foil_gold', 'fabric_white')[k], 1.0 + k * .25) for k in range(4)]; S.add(b, 'dust', 'dust', ex=(0, 0, 6), t=(.1, .65))
b = Builder(); tray(b, -2.1, .5, 'hex_tile', 2.0); S.add(b, 'tile', 'tile', ex=(0, 0, 2), t=(.1, .7))
b = Builder(); b.box((2 * W, 2 * D, 7), (0, 0, -6.3), 'K_ice'); [b.box((2 * W + .05, .1, .08), (0, -D, -4.4 - k * 1.5), 'paint_white') for k in range(4)]
for x in np.arange(-28, 30, 8): b.rod((x, -D - .12, -7.4), (x, D, -7.4), .32, 12, 'accent_blue')
S.add(b, 'ice', 'ice', ex=(0, 0, -5), t=(.1, .8))
b = Builder()
for k in range(9): x = -26 + k * 6.5; b.beam((x, -D - .1, -9.9), (x, D, -9.9), .7, 1.1, 'K_sic', .08)
b.box((2 * W, 2 * D, .3), (0, 0, -10.8), 'hull_dark'); S.add(b, 'base', 'base', ex=(0, 0, -11), t=(.1, .9))
# 檢修井：從船內通上來
b = Builder(); 
with b.at(T(-21, 8, 0), R('y', -90)): b.tube(2.5, 2.1, -10, 1.0, seg=40, mat='hull_white', bevel=.08); b.tube(2.7, 2.1, .7, 1.1, seg=40, mat='accent', bevel=.06); [b.tube(2.12, 2.04, x, x + .1, seg=40, mat='light_white') for x in (-6, -3, 0)]
with b.at(T(-21, 10.7, 1.1), R('x', -62)): b.tube(.01, 0, 0, .01) if 0 else b.cyl(.01, 0, .01) if 0 else None
with b.at(T(-21, 11.2, 2.9), R('x', 68), R('y', -90)): b.cyl(2.45, -.2, .2, 40, 'hull_white', .08); b.tube(1.2, .9, .2, .32, seg=30, mat='caution')
[b.box((.9, .08, .06), (-21, 6.0, z), 'steel') for z in np.arange(-8, 1.2, .4)]; S.add(b, 'hatch', 'hatch', ex=(-9, 6, 12), t=(0, .5))
# 吊臂車
b = Builder(); 
with b.at(T(19, -4, .1), R('z', 200)):
    b.box((8.4, 4.2, 1.2), (0, 0, 1.3), 'accent', .2); b.box((3, 3.4, 2.2), (-2.4, 0, 1.9), 'hull_white', .25, base=True); b.box((.1, 2.8, 1.1), (-3.93, 0, 3.1), 'glass_dark'); b.box((2.4, 3.46, .9), (-2.4, 0, 3.1), 'glass_dark'); b.box((2.4, 2, .3), (-2.4, 0, 4.15), 'light_white')
    for x in (-3, 0, 3):
        for s in (-1, 1): b.box((2.0, .7, .9), (x, s * 2.3, .5), 'rubber', .2); b.box((1.8, .74, .3), (x, s * 2.3, .16), 'steel', .05)
    b.cyl(.01, 0, .01) if 0 else None; b.box((1.8, 1.8, 1), (2.2, 0, 1.9), 'frame_dark', .1, base=True); b.beam((2.2, 0, 2.6), (6.6, 1.6, 10.2), .7, .8, 'hull_white', .1); b.beam((6.6, 1.6, 10.2), (10.6, 3.2, 12.2), .5, .6, 'hull_white', .08); b.sphere(.6, (6.6, 1.6, 10.2), 18, 'accent')
S.add(b, 'truck', 'truck', ex=(12, 0, 24), t=(0, .5))
b = Builder(); [b.rod((9.1, -8.4 + 0, 12.0), (9 + sx * 1.6, -11 + sy * 1.6, 7.6), .04, 5, 'steel') for sx in (-1, 1) for sy in (-1, 1)]; b.box((.7, .7, .7), (9.1, -8.5, 12.1), 'hull_dark', .1); S.add(b, 'cable', 'truck', ex=(0, 0, 20), t=(0, .55))
# 感測柱與軌道
b = Builder(); [b.box((2 * W, .35, .3), (0, y, .3), 'steel') for y in (13.4, 16.4)]; [b.box((.5, 3.6, .16), (x, 14.9, .14), 'frame_dark') for x in np.arange(-31, 32, 2.)]
with b.at(T(6, 14.9, .5)): b.box((11, 3.6, 1), (0, 0, .4), 'frame_dark', .15, base=True); [b.box((3, 3, 2.6), (x, 0, 1.4), m, .1, base=True) for x, m in ((-3.6, 'accent_blue'), (0, 'hull_white'), (3.6, 'accent'))]
S.add(b, 'rail', 'rail', ex=(0, 9, 24), t=(0, .5))
b = Builder()
for x, y in ((-14, 0), (26, 9), (-28, -12)): b.rod((x, y, 0), (x, y, 5), .12, 8, 'frame_white'); b.box((.7, .7, .5), (x, y, 5.1), 'hull_white', .08); b.sphere(.16, (x, y, 5.5), 10, 'light_red'); b.box((1.6, .06, .9), (x, y, 3.8), 'radiator_cold')
S.add(b, 'sensor', 'sensor', ex=(0, 0, 24), t=(0, .5))
b = Builder()
for x, y, z, r, a in ((-3, -9, -2.75, 30, 'paint_orange'), (1.5, -12, -2.75, 200, 'paint_blue'), (-5.5, -14.5, -2.75, 100, 'paint_orange'), (13.6, -13, .1, 140, 'paint_yellow'), (-12, -8, .1, 320, 'paint_blue'), (-17, 6, .1, 20, 'paint_orange'), (24, -13, .1, 250, 'paint_blue')): KD.suit(b, (x, y, z), r, 'stand', 'fabric_white', a, 1.95)
b.rod((-3, -9, -1.8), (-12, -5, .4), .03, 5, 'paint_yellow'); b.rod((1.5, -12, -1.8), (6, -3, .4), .03, 5, 'paint_yellow'); b.box((1.4, .9, .8), (-1, -16, -2.75), 'accent', .06, base=True); b.box((.8, .5, .5), (-11, -10, .1), 'hull_grey', .05, base=True)
S.add(b, 'crew', 'crew', ex=(0, -6, 27), t=(0, .5)); S.light((-2, -13, 6), '#fff1da', .9, 14); S.light((18, -14, 9), '#dfe9ff', .7, 18)
S.view('hero', (0, -2, -1), 82, -64, 24, 34); S.view('ex', (0, 0, 6), 150, -62, 14, 34, explode=1); S.view('close', (-1, -11, 0), 26, -78, 24, 38)
