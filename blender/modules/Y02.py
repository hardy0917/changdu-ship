"""北冥號建造設備 (1u = 150 km)：木衛四、木星背景、拆星站、織船環、拖行船、氫球車"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K
mt = K.mt; rng = np.random.default_rng(2); P = K.P
mt('Y01_jup', '#ffffff', 'Y01_jup', [1, 1], 1., 0.); mt('Y02_cal', '#ffffff', 'Y01_cal', [1, 1], 1., 0.); S.MATS['Y01_jup']['off'] = [.42, 0]; S.MATS['Y02_cal']['boost'] = 2.; mt('Y02_core', '#000000', emissive='#ff8a3c', estr=5)
def ball(b, r, seg, mat, sq=1.):
    th = np.linspace(0, math.pi, seg // 2 + 1); ph = np.linspace(0, TAU, seg + 1); A, B_ = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(A) * np.cos(B_), np.sin(A) * np.sin(B_), np.cos(A)], -1); m = seg + 1; i, j = np.meshgrid(np.arange(seg // 2), np.arange(seg), indexing='ij'); o = (i * m + j).ravel(); b.sph_uv = (0, 0, 0); b.mesh(D.reshape(-1, 3) * r * (1, 1, sq), np.stack([o, o + m, o + m + 1, o + 1], 1), mat, True)
b = Builder(); ball(b, 476.6, 200, 'Y01_jup', .94); S.add(b, 'jupiter', 'jupiter', ext=True)
b = Builder(); ball(b, 16.1, 120, 'Y02_cal'); S.add(b, 'callisto', 'callisto', ext=True)
# ---- 拆衛星的投射軌道：環繞木衛四的環，加上 8 條往外拋料的電磁軌
b = Builder(); b.torus(20.5, .3, 0, seg=120, tube=8, mat='frame_white'); b.torus(21.4, .14, 0, seg=120, tube=6, mat='K_amber')
for i in range(8):
    a = i * 45 + 12
    with b.at(polar(a, 0, 0)): b.truss((0, 0, 15.2), (0, 0, 25), 1.3, 7, .13, 'frame_white'); b.box((2.6, 2.6, 1.2), (0, 0, 20.4), 'hull_white', .25); b.box((2.7, .5, .5), (0, -1.2, 20.4), 'light_warm'); b.tube(.01, 0, 0, .01) if 0 else None; b.box((1.7, 1.7, .5), (0, 0, 25), 'accent', .1); b.box((.6, .6, .8), (0, 0, 25.6), 'molten')
for i in range(3):
    with b.at(R('y', 60 * i)): b.torus(18.2, .1, 0, seg=100, tube=6, mat='copper')
S.add(b, 'callisto_rig', 'callisto', ext=True)
# ---- 拆星站：把岩石燒成碳化矽與奈米碳管，噴流供能
b = Builder(); b.torus(11, 1.3, 0, seg=100, tube=16, mat='hull_grey'); b.tube(12.4, 11.9, -.5, .5, seg=100, mat='shipwin'); b.sphere(4.2, (0, 0, 0), 40, 'Y02_core'); b.torus(5.4, .35, 0, seg=70, tube=8, mat='copper'); b.torus(6.2, .3, 1.4, seg=70, tube=8, mat='K_bronze'); b.torus(6.2, .3, -1.4, seg=70, tube=8, mat='K_bronze')
for i in range(6):
    with b.at(R('x', i * 60 + 15)): b.truss((0, 0, 5.4), (0, 0, 10), 1.0, 4, .1, 'frame_white'); b.cyl(1.5, -3.6, 3.6, 24, 'hull_dark', .3) if 0 else None; b.box((5, 3.2, 2.6), (0, 0, 13), 'hull_white', .4); b.box((5.1, .6, .6), (0, -1.4, 13.2), 'light_warm'); b.rod((-2.5, 0, 13), (-9, 0, 13), .8, 14, 'carbon'); b.rod((-8.8, 0, 13), (-9.4, 0, 13), 1.1, 14, 'accent')
S.add(b, 'forge', 'forge', ext=True)
# ---- 織船環：開口朝鏡頭 (C 形)，24 個織頭
b = Builder(); A = (18, 250)
b.tube(45.5, 43.2, -2.2, -1.2, A, 160, 'hull_grey', .15); b.tube(45.5, 43.2, 1.2, 2.2, A, 160, 'hull_grey', .15); b.tube(45.8, 45.2, -2.4, 2.4, A, 160, 'accent', .1); b.torus(44.3, .16, 2.4, A, 160, 6, 'K_line')
for q in np.arange(A[0] + 2, A[1], 4.): b.rod(P(q, 44.4, -1.4), P(q + 2, 44.4, 1.4), .22, 6, 'frame_white'); b.rod(P(q + 2, 44.4, -1.4), P(q, 44.4, 1.4), .22, 6, 'frame_white')
for q in np.linspace(*A, 7):
    with b.at(polar(q, 46.4)): b.box((6.5, 5, 2.4), (0, 0, 0), 'hull_white', .4); b.box((6.6, 3.6, .7), (0, 0, .4), 'shipwin'); b.box((2, 2, 1.6), (0, 0, 1.2), 'K_bronze', .2, base=True); b.rod((-3.2, 1.2, 0), (-6.6, 1.2, 0), .9, 14, 'carbon'); b.rod((-3.2, -1.2, 0), (-6.6, -1.2, 0), .9, 14, 'carbon')
S.add(b, 'loom', 'loom', ext=True)
b = Builder()                                   # 織頭 (局部 +Z 朝外，原點是針尖)
b.box((1.8, 1.8, 2.2), (0, 0, 5.2), 'accent', .25); b.rod((0, 0, 4.2), (0, 0, .6), .32, 10, 'frame_white', r2=.12); b.rod((0, 0, .7), (0, 0, 0), .12, 8, 'molten', r2=.05); b.cyl(.01, 0, .01) if 0 else None; b.rod((-.9, 0, 6), (.9, 0, 6), .7, 14, 'carbon'); b.rod((0, 0, 6.2), (0, 0, 26), .3, 8, 'steel'); S.add(b, 'needle', 'loom', ext=True)
# ---- 工作站：旋轉居住環
b = Builder(); b.torus(6.5, .9, 0, seg=72, tube=14, mat='hull_white'); b.tube(6.6, 6.3, -.94, .94, seg=72, mat='shipwin'); b.cyl(1.4, -3, 3, 28, 'hull_grey', .3); b.sphere(1.4, (3, 0, 0), 24, 'foil_gold')
for i in range(6):
    with b.at(R('x', i * 60)): b.rod((0, 0, 1.2), (0, 0, 5.8), .3, 10, 'frame_white')
S.add(b, 'wheel', 'wheel', ext=True)
# ---- 運料船、氫球車、重力牽引塊
b = Builder(); b.lathe([(-1.7, .12), (-1.5, .42), (.3, .5), (1.2, .3), (1.6, 0)], seg=18, mat='hull_white'); b.tube(.54, .4, -.5, -.2, seg=18, mat='accent'); [b.box((.9, .5, .4), (-.4, 0, s * .7), 'K_bronze', .06) for s in (-1, 1)]; b.cyl(.3, -1.95, -1.65, 14, 'light_blue'); S.add(b, 'tug', 'tug', ext=True)
b = Builder(); b.sphere(1.5, (0, 0, 0), 28, 'foil_gold'); b.torus(1.56, .1, 0, seg=36, tube=6, mat='steel'); b.box((1.1, .9, .9), (-1.9, 0, 0), 'hull_white', .12); b.cyl(.34, -2.8, -2.4, 14, 'light_blue'); b.rod((1.3, 0, 0), (2.3, 0, 0), .16, 8, 'accent_blue'); S.add(b, 'tanker', 'tanker', ext=True)
b = Builder(); b.box((6, 5, 4.4), (0, 0, 0), 'hull_black', .7); b.box((6.2, .9, 4.6), (0, 0, 0), 'accent', .2); b.box((1.2, 5.2, 4.6), (1.6, 0, 0), 'K_bronze', .2); [b.cyl(.01, 0, .01) if 0 else b.rod((-3, s, 0), (-4.4, s, 0), .7, 14, 'hull_dark') for s in (-1.4, 1.4)]; [b.rod((-4.3, s, 0), (-4.8, s, 0), .6, 14, 'light_blue') for s in (-1.4, 1.4)]; S.add(b, 'tractor', 'tractor', ext=True)
S.view('hero', (0, 0, 0), 400, -70, 15, 34); S.view('ex', (0, 0, 0), 150, -60, 20, 34)
