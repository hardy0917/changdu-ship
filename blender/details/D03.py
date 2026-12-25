"""D03 艦橋 (1u = 1 m)：圓形大廳沿 y=-10 切開。中央全息船模，前方弧形主螢幕，兩翼階梯操作席，後方艦長台；左為會議室，右為備援機房與撤離艙，下方是減振地板。"""
import math, os, sys
import numpy as np
import shiplib as S
from shiplib import *
sys.path.insert(0, os.path.join(S.ROOT, 'blender', 'modules')); from _palB import pal, PAL
rng = np.random.default_rng(33); UPX = R('y', -90); YC = -10.; PI = math.pi
for n_, c_, r_ in PAL: S.MATS.setdefault(n_, dict(color=c_, rough=r_, metal=0., tex=None, tile=1, estr=0, emissive=None, opacity=1))
def mat(name, base, **kw): S.MATS['D03_' + name] = {**S.MATS[base], **kw}
scr = dict(color='#ffffff', rough=1., metal=0, tile=1, maps='cnre', emissive='#ffffff', estr=2.1); S.MATS['D03_main'] = {**scr, 'tex': 'D03_main'}; S.MATS['D03_side'] = {**scr, 'tex': 'D03_side'}
mat('carpet', 'fabric_blue', color='#3a4658', tile=1.2); mat('deck', 'concrete', color='#aab0b4', tile=2); mat('wall', 'concrete', color='#d6d8d6', tile=6); mat('metal', 'hull_white', color='#d3d8da', tile=9); mat('led', 'light_white', emissive='#cfe8ff', estr=3); mat('warm', 'light_warm', estr=3.2); mat('blue', 'light_blue', estr=3.2); mat('con', 'screen', tile=.9, estr=2.2)
mat('holo', 'glass', color='#58b8ff', opacity=.42, emissive='#2c93e6', estr=1.5); mat('beam', 'glass', color='#6cc4ff', opacity=.07, emissive='#2c93e6', estr=.5)
KEEP = {'floor': (), 'racks': (), 'meeting': ('wood',), 'escape': ('caution',)}
_add = S.add
def add(b, name, *a, **k): return pal(_add(b, name, *a, **k), next((v for q, v in KEEP.items() if name.startswith(q)), ()))
S.add = add
def cs(p, r): return r * math.cos(rad(p)), r * math.sin(rad(p))
def sector(b, ro, ri, z0, z1, m, p0, p1, seg=96, bevel=0.):
    """站立的弧形牆/環，角度用一般數學角 (+X=0, +Y=90)"""
    with b.at(UPX): b.tube(ro, ri, z0, z1, (180 - p1, 180 - p0), int(seg * 1.5), m, bevel)
def at(p, r, z, inward=False): x, y = cs(p, r); return T(x, y, z) @ R('z', p - 90 + (180 if inward else 0))
def vcyl(b, r, z0, z1, p, m, seg=16, bevel=0., r2=None):
    with b.at(T(p[0], p[1], 0), UPX): b.cyl(r, z0, z1, seg, m, bevel, r2)
def vtor(b, Rr, r, z, m, p=(0, 0), seg=48, tube=8):
    with b.at(T(p[0], p[1], 0), UPX): b.torus(Rr, r, z, seg=seg, tube=tube, mat=m)
def arc(r, p0, p1, n=48): return [cs(p, r) for p in np.linspace(p0, p1, n)]
def setuv(o, m, fn):
    me = o.data; k = [q.name for q in me.materials].index(m); ul = me.uv_layers[0].data
    for f in me.polygons:
        if f.material_index == k:
            for li in f.loop_indices: ul[li].uv = fn(*me.vertices[me.loops[li].vertex_index].co)
PC = lambda r: math.degrees(math.asin(10 / r)) if r > 10 else 90            # 半徑 r 的圓與切面 y=-10 的交角

# ================================================================ 地板與階梯
Z1, Z2 = .6, 1.2; RW = 16.5
b = Builder(); q = PC(RW)
pit = arc(RW, -q, 180 + q, 90); b.prism(pit, .22, 'frame_dark', z=-.26); b.prism([(x * .998, y * .998) for x, y in pit], .04, 'D03_deck', z=-.04)
t1 = arc(RW - .02, 152, 180 + q, 34) + arc(RW - .02, -q, 28, 34) + arc(7.6, 28, -208, 80); b.prism(t1, Z1 - .04, 'hull_grey', z=0); b.prism(t1, .04, 'D03_carpet', z=Z1 - .04)
q2 = PC(12.2)
for sg in (1, -1):
    P = arc(RW - .04, 160, 180 + q, 30) + arc(12.2, 180 + q2, 160, 30); P = P if sg > 0 else [(-x, y) for x, y in P][::-1]; b.prism(P, Z2 - Z1 - .04, 'hull_grey', z=Z1); b.prism(P, .04, 'D03_deck', z=Z2 - .04)
    a0, a1 = (160, 180 + q2) if sg > 0 else (-q2, 20); sector(b, 12.24, 12.17, Z2 - .1, Z2 - .04, 'D03_led', a0, a1)
sector(b, 7.64, 7.57, Z1 - .1, Z1 - .04, 'D03_led', 152, 388)
for p in (152, 28): x, y = cs(p, 7.6); X, Y = cs(p, RW); b.beam((x, y, Z1 - .07), (X, Y, Z1 - .07), .05, .05, 'D03_led')
for p in (161, 19, 218, -38):                                                  # 上階梯的踏步
    with b.at(at(p, 7.0, 0)): [b.box((1.7, .32, .2 * (i + 1)), (0, .16 + .3 * i - .3, 0), 'paint_grey', base=True) for i in range(2)]; b.box((1.7, .03, .03), (0, -.31, .17), 'D03_led', base=True)
    with b.at(at(p, 11.6, Z1)): [b.box((1.7, .32, .2 * (i + 1)), (0, .16 + .3 * i - .3, 0), 'paint_grey', base=True) for i in range(2)]
for p in [*np.arange(-33, -26, 5.4), *np.arange(-10, 20, 5.4), *np.arange(200.5, 214, 5.4)]:
    with b.at(at(p, 16.1, Z2, True)): b.box((1.42, .6, .86), mat='hull_white', bevel=.03, base=True); [b.box((.66, .02, .72), (s * .35, .305, .07), 'paint_white', base=True) for s in (-1, 1)]; [b.box((.2, .03, .03), (s * .35, .32, .66), 'accent' if (int(p) % 3 == 0) else 'frame', base=True) for s in (-1, 1)]; b.box((1.44, .62, .03), (0, 0, .86), 'paint_dark', base=True)
for p in (3, 210):
    with b.at(at(p, 13.9, Z2)): b.box((2.2, .55, .08), (0, 0, .4), 'wood', .02, True); [b.box((.08, .5, .4), (s * .9, 0, 0), 'frame', base=True) for s in (-1, 1)]
# 坑區地板圖案：方位刻度
for r, w, m in ((5.4, .05, 'brass'), (7.2, .03, 'paint_white'), (12.6, .05, 'brass')): sector(b, r + w, r - w, 0, .012, m, 0 if r < 8 else 30, 360 if r < 8 else 150, 120)
for i in range(72):
    p = i * 5; L = .5 if i % 6 == 0 else .22
    with b.at(at(p, 5.62, 0)): b.box((.04, L, .012), (0, L / 2, 0), 'paint_white' if i % 6 else 'accent', base=True)
S.add(b, 'floor', 'floor', ex=(0, 0, 0), t=(0, 1))

# ================================================================ 地板下：管線、隔震座
b = Builder(); W0, W1 = -28.2, 26.7
base = [(W0, YC), (W1, YC), (W1, 4.8), (17.0, 4.8)] + arc(17.7, 15.8, 164.2, 50) + [(-17.0, 4.8), (W0, 4.8)]
b.prism(base, .5, 'hull_grey', z=-3.6); b.box((W1 - W0, .3, 2.5), ((W0 + W1) / 2, -5.2, -3.1), 'hull_black', base=True)
for x in np.arange(-26, 26, 4.):                                               # 隔震座：油壓筒＋鋼簧
    for y in (-9.2, -6.6):
        vcyl(b, .42, -3.1, -2.95, (x, y), 'frame', 18, .03); vcyl(b, .17, -2.95, -1.7, (x, y), 'accent_blue', 16); vcyl(b, .1, -1.7, -.55, (x, y), 'steel', 12); vcyl(b, .4, -.6, -.46, (x, y), 'frame', 18, .03); [vtor(b, .3, .045, z, 'accent', (x, y), 20, 6) for z in np.linspace(-2.75, -.75, 9)]
b.box((W1 - W0 - .4, .16, .22), ((W0 + W1) / 2, -9.75, -.48), 'frame', base=True); b.box((W1 - W0 - .4, .16, .22), ((W0 + W1) / 2, -6.0, -.48), 'frame', base=True)
for x in np.arange(-24, 25, 4.): b.box((.14, 4.4, .2), (x, -7.8, -.48), 'frame_dark', base=True)
for y, z, r, m in ((-7.9, -2.35, .36, 'paint_white'), (-9.45, -2.75, .11, 'copper'), (-9.45, -2.45, .11, 'accent_blue'), (-8.75, -2.8, .16, 'steel')):
    b.rod((W0 + .3, y, z), (W1 - .3, y, z), r, 16, m); [b.box((.08, r * 2 + .1, r * 2 + .1), (x, y, z - r - .05), 'frame_dark', base=True) for x in np.arange(-25, 26, 3.)]
for y in (-8.5, -7.2):
    b.box((W1 - W0 - .6, .6, .04), ((W0 + W1) / 2, y, -1.35), 'steel', base=True); [b.box((W1 - W0 - .6, .03, .12), ((W0 + W1) / 2, y + s * .3, -1.35), 'steel', base=True) for s in (-1, 1)]
    for i, m in enumerate(('accent_blue', 'paint_dark', 'accent', 'paint_dark', 'paint_yellow', 'paint_dark', 'teal')): b.rod((W0 + .4, y - .23 + i * .075, -1.27), (W1 - .4, y - .23 + i * .075, -1.27), .034, 6, m)
    [b.rod((x, y + s * .28, -1.35), (x, y + s * .28, -.45), .015, 5, 'steel') for x in np.arange(-25.5, 26, 3.) for s in (-1, 1)]
for x in (-13, -5, 3, 11): b.pipe([(x, -7.9, -2.35), (x + .9, -7.9, -2.35), (x + .9, -7.9, -.5)], .2, 12, 'paint_white', bend=.35)
b.box((W1 - W0, .1, .06), ((W0 + W1) / 2, -9.95, -3.16), 'D03_warm', base=True)
S.add(b, 'underfloor', 'underfloor', ex=(0, 0, -8), t=(.1, .8))

# ================================================================ 艙殼：防護牆、拱肋、內襯
b = Builder(); zt = 9.6
def wall(p0, p1, z0, z1):
    sector(b, 17.6, 17.0, z0, z1, 'hull_grey', p0, p1); sector(b, 17.0, 16.72, z0, z1, 'hull_dark', p0, p1); sector(b, 16.72, RW, z0, z1, 'D03_wall', p0, p1)
wall(24, 176, -3.1, zt); wall(176, 180 + PC(17.0) - .3, -3.1, Z2 + .3); wall(-PC(17.0) + .3, 24, -3.1, Z2 + .3)
sector(b, 17.4, RW, 4.5, 4.86, 'frame_white', 176, 180 + PC(17.0) - .3); sector(b, 17.0, RW - .06, 4.42, 4.5, 'D03_warm', 176, 214)
for p in (176.6, 184, 197, 205, 214.5): x, y = cs(p, 16.8); b.beam((x, y, Z2 + .2), (x, y, 4.6), .16, .4, 'frame_white', .02)
for p in [*np.arange(24.5, 153, 12.85), 153.2]:                                           # 拱肋
    with b.at(at(p, 16.35, 0, True)): b.box((.42, .5, zt - .1), (0, 0, 0), 'frame_white', .05, True); b.box((.1, .06, zt - 2.4), (0, .26, 1.6), 'D03_warm' if not 28 < p < 152 else 'frame', base=True); b.box((.6, .7, .5), (0, .05, 0), 'frame_dark', .06, True)
for p in np.arange(158, 174, 4.): 
    with b.at(at(p, 16.4, 0, True)): b.box((1.02, .14, 1.0), (0, 0, Z2 + .35), 'navy', .05, True)
sector(b, 16.9, 16.3, zt - .1, zt + .3, 'frame_dark', 24, 176)
for z in (Z2 + .02, 5.1, 6.6, 8.1): sector(b, RW + .01, RW - .015, z, z + .045, 'paint_dark', 24, 176)
for p in np.arange(155, 176, 3.4): x, y = cs(p, RW - .005); b.box((.03, .03, 4.5), (x, y, 5.1), 'paint_dark', base=True)
for p in np.arange(156.7, 175, 3.4):
    with b.at(at(p, RW - .02, 5.3, True)): b.box((.78, .07, 1.15), mat='navy', bevel=.03, base=True); b.box((.78, .07, 1.3), (0, 0, 1.45), 'fabric_grey', .03, True)
for p in (24, 176): 
    with b.at(at(p, 17.05, 0)): b.box((.1, 1.1, zt + 3.1), (0, 0, -3.1), 'hull_grey', base=True)
S.add(b, 'shell', 'shell', ex=(0, 15, 1), t=(0, .8))
g = Builder(); [sector(g, 16.82, 16.78, Z2 + .3, 4.42, 'glass', *q_) for q_ in ((197, 214.5), (176.6, 184))]; S.add(g, 'shell_glass', 'shell', ex=(0, 15, 1), t=(0, .8))

# ================================================================ 天花：半圓穹頂＋光環
b = Builder()
with b.at(UPX): b.shell([(9.7, 17.3), (11.0, 16.6), (13.0, 12.6), (14.1, 6.5), (14.4, .4)], .3, (6, 174), 60, 'hull_grey', 'hull_dark')
for p in np.arange(8, 173, 13.6):
    Q = [(*cs(p, r), z) for r, z in ((16.4, 9.9), (15.6, 11.0), (12.0, 12.55), (6.2, 13.65), (1.2, 13.95))]; [b.beam(u, v, .24, .34, 'frame_white', .03) for u, v in zip(Q, Q[1:])]
for r, z, w, m in ((12.4, 10.6, .3, 'D03_led'), (8.2, 11.6, .26, 'D03_warm'), (4.2, 12.3, .22, 'D03_led')):
    sector(b, r + w, r - w, z, z + .22, 'paint_dark', 8, 172, 120, .03); sector(b, r + w * .6, r - w * .6, z - .05, z, m, 9, 171, 120)
    for p in np.arange(15, 170, 25): x, y = cs(p, r); b.rod((x, y, z + .2), (x, y, z + 1.9), .025, 5, 'steel')
for p in (40, 65, 90, 115, 140):                                               # 投影機與出風口
    with b.at(at(p, 10.3, 11.6)): b.box((.7, .9, .4), mat='paint_dark', bevel=.06); b.box((.34, .1, .2), (0, -.46, -.05), 'D03_blue')
    with b.at(at(p + 12, 14.2, 11.1)): b.box((1.5, .5, .24), mat='paint_grey', bevel=.03); [b.box((1.3, .04, .06), (0, -.2 + .1 * i, -.14), 'paint_dark') for i in range(5)]
b.pipe([(*cs(p, 14.6), 10.75) for p in np.linspace(10, 170, 30)], .22, 10, 'paint_white')
PR = np.array([(17.35, 9.75), (16.65, 11.05), (12.65, 13.05), (6.5, 14.15), (.6, 14.45)]); zo = lambda r: float(np.interp(r, PR[::-1, 0], PR[::-1, 1]))
for p in np.arange(12, 170, 13.): Q = [(*cs(p, r), z + .04) for r, z in PR]; [b.beam(u, v, .2, .2, 'frame_white', .02) for u, v in zip(Q, Q[1:])]
for r, w, m in ((15.2, .16, 'copper'), (14.6, .16, 'accent_blue'), (10., .28, 'paint_white'), (5., .12, 'steel')): b.pipe([(*cs(p, r), zo(r) + .28) for p in np.linspace(9, 171, 40)], w, 8, m)
for i in range(46):
    p, r = rng.uniform(12, 168), rng.choice([13.4, 12.2, 8.4, 7.2]); s = rng.uniform(.5, 1.5)
    with b.at(at(p, r, zo(r) - .1)): b.box((s, rng.uniform(.5, .9), rng.uniform(.35, .7)), (0, 0, 0), ('paint_white', 'paint_grey', 'hull_dark', 'tech', 'accent')[int(rng.choice([0, 0, 1, 1, 2, 3, 3, 4]))], .05, True)

S.add(b, 'ceiling', 'ceiling', ex=(0, 5, 13), t=(0, .7))

# ================================================================ 主螢幕牆
RS, P0, P1, SZ0, SZ1 = 14.7, 27., 153., 1.55, 7.9
b = Builder(); sector(b, RS + .35, RS + .03, SZ0 - .1, SZ1 + .1, 'paint_dark', P0, P1); sector(b, RS + .4, RS - .2, SZ0 - .32, SZ0 - .1, 'hull_white', P0 - .5, P1 + .5, bevel=.04); sector(b, RS + .4, RS - .3, SZ1 + .1, SZ1 + .4, 'hull_white', P0 - .5, P1 + .5, bevel=.05); sector(b, RS - .1, RS - .2, SZ1 + .02, SZ1 + .1, 'D03_led', P0, P1)
sector(b, RS + .1, RS - .55, .02, .5, 'hull_dark', P0, P1, bevel=.05); sector(b, RS - .5, RS - .56, .2, .26, 'D03_blue', P0, P1); sector(b, RS + .3, RS + .1, .5, SZ0 - .3, 'tech_dark', P0, P1)
for p in np.linspace(P0, P1, 9): x, y = cs(p, RS - .02); b.beam((x, y, SZ0 - .1), (x, y, SZ1 + .1), .05, .06, 'paint_dark')
for p in np.linspace(P0 + 4, P1 - 4, 9):
    x, y = cs(p, RS + .5); X, Y = cs(p, RS + 1.35); b.beam((x, y, .1), (x, y, SZ1 + .2), .14, .3, 'frame'); b.rod((x, y, 6.6), (X, Y, 7.4), .06, 8, 'steel'); b.rod((x, y, 2.6), (X, Y, 3.4), .06, 8, 'steel')
S.add(b, 'screen_frame', 'screen', ex=(0, 8, 5.5), t=(.1, .85))
b = Builder(); n = 72; ph = np.linspace(P1, P0, n + 1); V = np.array([(*cs(p, RS), z) for p in ph for z in (SZ0, SZ1)]); i = np.arange(n) * 2; b.mesh(V, np.stack([i, i + 1, i + 3, i + 2], 1), 'D03_main')
o = S.add(b, 'screen_image', 'screen', ex=(0, 8, 5.5), t=(.1, .85)); setuv(o, 'D03_main', lambda x, y, z: ((P1 - math.degrees(math.atan2(y, x))) / (P1 - P0), (z - SZ0) / (SZ1 - SZ0)))

# ================================================================ 損管看板 (左牆)
SP0, SP1, z0, z1 = 154.8, 175.4, 2.75, 4.75
b = Builder(); sector(b, 16.45, 16.3, z0 - .12, z1 + .12, 'paint_dark', SP0 - .5, SP1 + .5); n = 16; ph = np.linspace(SP1, SP0, n + 1); V = np.array([(*cs(p, 16.27), z) for p in ph for z in (z0, z1)]); i = np.arange(n) * 2; b.mesh(V, np.stack([i, i + 1, i + 3, i + 2], 1), 'D03_side')
sector(b, 16.45, 15.7, Z2 + .85, Z2 + .95, 'paint_white', SP0, SP1, bevel=.02)
for p in np.arange(SP0 + 2, SP1, 4.2):
    with b.at(at(p, 15.95, Z2)): b.box((.9, .3, .85), (0, .2, 0), 'hull_dark', .03, True); b.box((.7, .3, .02), (0, 0, .95), 'D03_con', base=True)
o = S.add(b, 'status', 'status', ex=(-9, 10, 6), t=(.15, .85)); setuv(o, 'D03_side', lambda x, y, z: ((SP1 - math.degrees(math.atan2(y, x)) % 360) / (SP1 - SP0), (z - z0) / (z1 - z0)))

# ================================================================ 全息船模台
b = Builder(); HC = (0, 1.2)
cap = lambda L, w, n=14: [(HC[0] + L + w * math.cos(q), HC[1] + w * math.sin(q)) for q in np.linspace(-PI / 2, PI / 2, n)] + [(HC[0] - L - w * math.cos(q), HC[1] - w * math.sin(q)) for q in np.linspace(-PI / 2, PI / 2, n)]
b.prism(cap(2.7, 1.45), .12, 'paint_dark', .03, 0); b.prism(cap(2.7, 1.05), .62, 'hull_dark', 0, .12); b.prism(cap(2.7, 1.4), .16, 'paint_white', .05, .74); b.prism(cap(2.7, 1.12), .03, 'glass_dark', 0, .9); b.prism(cap(2.72, 1.2), .012, 'D03_blue', 0, .9)
b.prism(cap(2.7, 1.13), .02, 'screen_dark', 0, .912)
for x in np.arange(-2.4, 2.5, .8): [b.box((.5, .02, .3), (HC[0] + x, HC[1] + s * 1.06, .3), 'tech', base=True) for s in (-1, 1)]; [b.box((.46, .2, .015), (HC[0] + x, HC[1] + s * 1.24, .9), 'D03_con', base=True) for s in (-1, 1)]
for x in (-2.4, -.8, .8, 2.4): vcyl(b, .13, .93, .98, (HC[0] + x, HC[1]), 'D03_blue', 18)
S.add(b, 'holotable', 'holo', ex=(0, 0, 4.5), t=(.3, .95))
b = Builder(); k = 6.4 / 500; ZH = 2.35                                        # 船模：尺寸取自艙段表 (1 單位 = 100 m → 1.28 cm)
MOD = [(235, 30, 42), (205, 30, 34), (178, 24, 20), (121, 90, 34), (39, 70, 34), (-9, 26, 22), (-44, 44, 26), (-81, 30, 24), (-202, 28, 26)]
with b.at(T(HC[0], HC[1], ZH), Sc(k)):
    b.cyl(5, -218, 220, 10, 'D03_holo')
    for x, L, r in MOD:
        if x == 235: b.lathe([(x - 12, 6), (x - 12, r * .8), (x + 6, r), (x + 14, r * .55), (x + 15, 0)], seg=30, mat='D03_holo')
        elif x == -44: b.box((L - 3, r * 2, r * 2), (x, 0, 0), 'D03_holo')
        elif x == 205: b.cyl(9, x - 14, x + 14, 14, 'D03_holo'); [b.rod((x + 6 * (i % 2) - 3, 0, 0), (x + 6 * (i % 2) - 3, r * math.sin(i * PI / 4), r * math.cos(i * PI / 4)), 1.4, 5, 'D03_blue') for i in range(8)]
        else: b.cyl(r, x - L / 2 + 1.5, x + L / 2 - 1.5, 30, 'D03_holo', r * .08)
    for x in (-140, -122, -104):
        for a in range(0, 360, 60): b.sphere(8.4, (x, 27 * math.sin(rad(a)), 27 * math.cos(rad(a))), 12, 'D03_holo')
    for s in (-1, 1): b.box((34, 2, 72), (-168, 0, s * 43), 'D03_holo'); [b.box((34, 1.2, 1.2), (-168, 0, s * z), 'D03_blue') for z in (20, 43, 66)]
    b.lathe([(-218, 9), (-226, 13), (-250, 32)], seg=30, mat='D03_holo')
    for x, r in ((76.5, 34.5), (121, 34.5), (165.5, 34.5), (4.5, 34.5), (73.5, 34.5), (-250, 32.5), (236, 42.5), (166.5, 20.5), (189, 20.5), (-22, 22.5), (4, 22.5)): b.torus(r, .8, x, seg=36, tube=5, mat='D03_blue')
S.add(b, 'holoship', 'holo', ex=(0, 0, 7.5), t=(.3, .95))
b = Builder(); b.box((5.8, .02, 1.05), (HC[0], HC[1], .96), 'D03_beam', base=True)
for x in (-2.4, -.8, .8, 2.4): vcyl(b, .12, .97, 2.0, (HC[0] + x, HC[1]), 'D03_beam', 16, 0, .62)
S.add(b, 'holobeam', 'holo', ex=(0, 0, 4.5), t=(.3, .95))

# ================================================================ 操作席：桌台＋座椅 (操作員面向 +Y，桌緣在 y=0)
def console(kind):
    b = Builder(); ac = {'nav': 'accent', 'ops': 'accent_blue'}[kind]
    b.prism([(-1.15, .02), (-.95, -.12), (.95, -.12), (1.15, .02), (1.0, .72), (-1.0, .72)], .07, 'paint_white', .02, .7); b.prism([(-.95, .3), (.95, .3), (.92, .68), (-.92, .68)], .7, 'hull_dark', 0, 0); b.box((1.95, .05, .1), (0, .27, .28), ac, base=True); b.box((1.7, .03, .04), (0, .27, .64), 'D03_led', base=True)
    for s in (-1, 1): b.box((.08, .75, .7), (s * 1.0, .32, 0), 'hull_grey', .02, True)
    b.box((1.25, .3, .012), (0, .1, .77), 'D03_con', base=True); [b.box((.03, .03, .03), (-.72 + .07 * i, .08 + .08 * j, .77), ('light_red', 'light_green', 'light_blue')[(i + j) % 3] if (i * 7 + j) % 4 == 0 else 'paint_grey', base=True) for i in range(2) for j in range(3)]; b.rod((.76, .1, .77), (.76, .06, .9), .018, 8, 'rubber'); b.sphere(.034, (.76, .06, .91), 8, ac)
    for x, rz in ((-.74, 24), (0, 0), (.74, -24)):
        with b.at(T(x, .52 - abs(x) * .22, .98), R('z', rz), R('x', -10)): b.box((.7, .035, .44), (0, .02, .2), 'paint_dark', .012); b.box((.66, .004, .4), (0, -.001, .2), 'D03_con'); b.box((.08, .04, .24), (0, .05, -.1), 'frame')
    b.box((1.5, .2, .06), (0, .6, .77), 'tech_dark', base=True); b.box((1.8, .03, .5), (0, .7, .1), 'tech', base=True); [b.box((.22, .02, .3), (-.66 + .44 * i, .72, .18), 'tech_dark', base=True) for i in range(4)]
    return b
def chair(b, big=False, col='navy'):
    vcyl(b, .035, .1, .36, (0, 0), 'steel', 10); [b.rod((0, 0, .1), (.27 * math.cos(q), .27 * math.sin(q), .05), .024, 6, 'frame_dark') for q in np.arange(0, TAU, TAU / 5)]; w = .5 if not big else .62
    b.box((w, .5, .1), (0, 0, .41), col, .03); b.box((w - .08, .07, .02), (0, .14, .465), 'accent' if big else 'paint_grey', base=True)
    with b.at(T(0, -.24, .46), R('x', 8)): b.box((w - .02, .09, .62), (0, 0, .32), col, .035); b.box((w * .62, .09, .18), (0, .01, .74), col, .035); b.box((w * .5, .1, .3), (0, -.045, .3), 'frame_dark', .02); [b.box((.05, .012, .5), (s * .12, .05, .33), 'accent') for s in (-1, 1)]
    for s in (-1, 1): b.box((.06, .3, .035), (s * (w / 2 + .03), .02, .66), 'paint_dark', .012); b.rod((s * (w / 2 + .03), -.05, .42), (s * (w / 2 + .03), 0, .65), .018, 6, 'frame')
def seat(): b = Builder(); chair(b); return b
NAV = [40, 57, 74, 106, 123, 140]; NR = 10.6
OPS = [168.5, 187, 205.5, 224, 11.5, -7, -25.5, -44]; OR = 9.7
nm = [at(p, NR, 0) for p in NAV]; S.inst(console('nav'), nm, 'nav_desks', 'nav', ex=(0, 3.5, 2.6), t=(.25, .9)); S.inst(seat(), [m @ T(0, -.62, 0) for m in nm], 'nav_seats', 'nav', ex=(0, 3.5, 2.6), t=(.25, .9))
for sd, L in (('l', OPS[:4]), ('r', OPS[4:])):
    e = dict(ex=(-5.5 if sd == 'l' else 5.5, 0, 3.4), t=(.25, .9)); om = [at(p, OR, Z1, True) for p in L]; S.inst(console('ops'), om, 'ops_desks_' + sd, 'ops', **e); S.inst(seat(), [m @ T(0, -.62, 0) for m in om], 'ops_seats_' + sd, 'ops', **e)

# ================================================================ 艦長台
b = Builder(); D = [(-3.9, YC), (3.9, YC), (3.9, -7.2)] + [(3.9 * math.cos(q), -7.2 + 2.1 * math.sin(q)) for q in np.linspace(.12, PI - .12, 22)] + [(-3.9, -7.2)]
b.prism(D, .55, 'hull_grey', z=Z1); b.prism([(x * .985, min(y, y + .0) - (.03 if y > -7.3 else 0)) for x, y in D], .05, 'D03_carpet', z=Z2 - .05)
E_ = np.array([(3.93 * math.cos(q), -7.2 + 2.13 * math.sin(q), Z2 - .1) for q in np.linspace(.05, PI - .05, 30)]); b.pipe(E_, .03, 6, 'D03_led')
CZ = Z2; CY_ = -7.9
vcyl(b, 1.05, CZ, CZ + .12, (0, CY_), 'paint_dark', 40, .03); vtor(b, 1.06, .02, CZ + .08, 'brass', (0, CY_)); 
with b.at(T(0, CY_, CZ + .12)):
    chair(b, True, 'wine')
    for s in (-1, 1):
        b.rod((s * .52, -.1, 0), (s * .52, .1, .72), .035, 8, 'frame')
        with b.at(T(s * .55, .28, .78), R('z', s * 14), R('x', 24)): b.box((.36, .5, .04), mat='paint_white', bevel=.012); b.box((.32, .44, .006), (0, 0, .024), 'D03_con')
for sx, rot in ((-2.5, -12), (2.5, 12)):                                       # 副長與值班官站台
    with b.at(T(sx, -6.75, CZ), R('z', rot)): b.box((.5, .3, .95), mat='hull_dark', base=True, bevel=.03); b.box((.3, .02, .5), (0, -.16, .2), 'brass', base=True)
    with b.at(T(sx, -6.75, CZ + 1.0), R('z', rot), R('x', 14)): b.box((1.15, .56, .05), mat='paint_white', bevel=.02); b.box((1.05, .46, .008), (0, 0, .029), 'D03_con')
rl = [(3.75 * math.cos(q), -7.2 + 1.95 * math.sin(q), CZ) for q in np.linspace(.1, PI * .36, 6)]; b.railing(rl, .95, .8, 'steel', .022); b.railing([(-x, y, z) for x, y, z in rl], .95, .8, 'steel', .022)
with b.at(T(0, -4.25, 0)): [b.box((1.9, .3, .3 * (i + 1)), (0, -.3 * i, 0), 'paint_grey', base=True) for i in range(3)]; [b.box((1.9, .03, .03), (0, .15 - .3 * i, .3 * (i + 1) - .05), 'D03_led', base=True) for i in range(3)]
S.add(b, 'captain', 'captain', ex=(0, -6, 4.6), t=(.3, .95))

# ================================================================ 會議室 (左翼)
b = Builder(); X0, X1 = -28., -17.; YB = 4.6
ln = [(X0, YC)] + [cs(p, 17.62) for p in np.linspace(180 + PC(17.62) - .1, 180 - 14.8, 24)] + [(X0, 4.5)]
b.prism(ln, .3, 'frame_dark', z=Z2 - .34); b.prism(ln, .04, 'wood', z=Z2 - .04)
b.box((.3, YB - YC, 4.1), (X0 - .02, (YB + YC) / 2, Z2 - .3), 'D03_wall', base=True); b.box((10.9, .3, 4.1), (X0 + 5.45, YB, Z2 - .3), 'D03_wall', base=True); b.box((.34, YB - YC, .12), (X0 - .02, (YB + YC) / 2, Z2 + 3.8), 'frame_dark', base=True); b.box((10.9, .34, .12), (X0 + 5.45, YB, Z2 + 3.8), 'frame_dark', base=True)
b.box((4.6, .1, 2.3), (-23.2, YB - .2, Z2 + .9), 'paint_dark', .02, True); b.box((4.4, .02, 1.6), (-23.2, YB - .26, Z2 + 1.25), 'D03_side', base=True)
for y in np.arange(-9, 4, 1.6): b.box((.08, 1.35, 1.6), (X0 + .18, y, Z2 + 1.1), ('navy', 'teal', 'fabric_grey')[int((y + 9) / 1.6) % 3], .03, True)
b.box((.06, 13, .06), (X0 + .2, -2.8, Z2 + .15), 'D03_warm', base=True)
for x in np.arange(X0 + .6, X0 + 10.6, .28): b.box((.09, .1, 3.7), (x, YB - .18, Z2), 'wood', base=True) if not -25.7 < x < -20.7 else b.box((.09, .1, .82), (x, YB - .18, Z2), 'wood', base=True)
b.box((.06, 14.3, .22), (X0 + .16, (YB + YC) / 2, Z2), 'paint_dark', base=True)
TC = (-22.6, -3.6); tb = [(TC[0] + (1.15 + .28 * math.sin(PI * (v + 3.2) / 6.4)) * s, TC[1] + v) for s, L in ((1, np.linspace(-3.2, 3.2, 14)), (-1, np.linspace(3.2, -3.2, 14))) for v in L]
b.prism(tb, .07, 'wood_dark', .02, Z2 + .7); b.prism([(TC[0] + (x - TC[0]) * .34, TC[1] + (y - TC[1]) * .8) for x, y in tb], .7, 'hull_dark', 0, Z2); b.box((.36, 4.4, .012), (*TC, Z2 + .772), 'D03_con', base=True)
CH = [(TC[0] + s * 1.95, TC[1] + y, 90 * s) for s in (-1, 1) for y in (-2.3, -.8, .8, 2.3)] + [(TC[0], TC[1] + 3.95, 180), (TC[0], TC[1] - 3.95, 0)]
for x, y, r in CH:
    with b.at(T(x, y, Z2), R('z', r)): chair(b, False, 'fabric_grey')
for y in (-2.1, .2, 1.9): b.box((.24, .32, .012), (TC[0] + .8, TC[1] + y, Z2 + .772), 'paper', base=True); vcyl(b, .04, Z2 + .77, Z2 + .86, (TC[0] - .75, TC[1] + y * .9), 'plastic_cream', 12)
b.box((.55, 4.2, .85), (X0 + .5, 1.6, Z2), 'wood', .02, True); [vcyl(b, .09, Z2 + .85, Z2 + 1.15, (X0 + .5, .4 + i * .3), ('steel', 'paint_white', 'copper')[i], 14) for i in range(3)]; b.box((.4, .5, .42), (X0 + .5, 2.8, Z2 + .85), 'paint_dark', .03, True)
for p in ((X0 + 9.2, 3.5), (X0 + .75, -9.2)): vcyl(b, .3, Z2, Z2 + .5, p, 'plastic_cream', 20, .03, .36); vcyl(b, .3, Z2 + .46, Z2 + .5, p, 'soil', 18); [b.mesh(np.array([p + (Z2 + .5,), (p[0] + .32 * math.cos(q - .3), p[1] + .32 * math.sin(q - .3), Z2 + h * .7), (p[0] + .62 * math.cos(q), p[1] + .62 * math.sin(q), Z2 + h), (p[0] + .32 * math.cos(q + .3), p[1] + .32 * math.sin(q + .3), Z2 + h * .72)]), np.array([[0, 1, 2, 3]]), 'leafy' if j % 2 else 'leafy2') for j, (q, h) in enumerate(zip(np.arange(0, 13, .72), 1.0 + .8 * rng.random(19)))]
for dx in (-.9, .9): b.box((.12, 6.4, .08), (TC[0] + dx, TC[1], Z2 + 3.1), 'paint_dark', base=True); b.box((.08, 6.3, .02), (TC[0] + dx, TC[1], Z2 + 3.08), 'D03_warm', base=True); [b.rod((TC[0] + dx, TC[1] + y, Z2 + 3.18), (TC[0] + dx, TC[1] + y, Z2 + 3.75), .012, 5, 'steel') for y in (-3, 3)]
for y in (-3, 3): b.beam((X0, TC[1] + y, Z2 + 3.8), (-17.2 + (1.6 if y < 0 else 0), TC[1] + y, Z2 + 3.8), .1, .16, 'frame_white')
o = S.add(b, 'meeting', 'meeting', ex=(-9, 0, 1.5), t=(.1, .8)); setuv(o, 'D03_side', lambda x, y, z: ((x + 25.4) / 4.4, (z - Z2 - 1.25) / 1.6))

# ================================================================ 備援機房 (右翼後段) ＋ 撤離艙 (右翼前段)
b = Builder(); XR = 26.5; ln = [(XR, YC), (XR, 4.5)] + [cs(p, 17.62) for p in np.linspace(14.8, -PC(17.62) + .1, 24)]
b.prism(ln, .3, 'frame_dark', z=Z2 - .34); b.prism(ln, .04, 'D03_deck', z=Z2 - .04)
b.box((9.4, .3, 4.1), (XR - 4.7, YB, Z2 - .3), 'D03_metal', base=True); b.box((.3, YB + 3.7, 4.1), (XR, (YB - 3.7) / 2, Z2 - .3), 'D03_metal', base=True); b.box((9.4, .34, .12), (XR - 4.7, YB, Z2 + 3.8), 'frame_dark', base=True)
b.box((8.0, .16, 1.0), (XR - 4.0, -3.7, Z2), 'D03_metal', base=True); b.box((8.0, .2, .06), (XR - 4.0, -3.7, Z2 + 1.0), 'accent', base=True)
for y in (3.6, .7, -2.0):
    for i in range(7):
        x = 19.3 + i * .95; h = 2.25
        b.box((.9, 1.0, h), (x, y, Z2), 'paint_dark', .02, True); b.box((.8, .02, h - .2), (x, y - .51, Z2 + .1), 'data', base=True); b.box((.8, .02, h - .2), (x, y + .51, Z2 + .1), 'tech_dark', base=True); b.box((.82, .02, .05), (x, y - .515, Z2 + h - .08), 'D03_blue' if i % 3 else 'light_green', base=True)
    b.box((6.8, .5, .05), (22.15, y, Z2 + 2.75), 'steel', base=True); [b.rod((18.8, y - .18 + .09 * j, Z2 + 2.84), (25.5, y - .18 + .09 * j, Z2 + 2.84), .035, 6, m) for j, m in enumerate(('accent_blue', 'paint_yellow', 'paint_dark', 'accent', 'paint_dark'))]; [b.rod((x, y, Z2 + 2.25), (x, y, Z2 + 2.75), .03, 6, 'steel') for x in np.arange(19.3, 25.5, 1.9)]
b.pipe([(25.9, 4.2, Z2 + .3), (25.9, -3.2, Z2 + .3)], .11, 10, 'copper'); b.pipe([(25.9, 4.2, Z2 + .62), (25.9, -3.2, Z2 + .62)], .11, 10, 'accent_blue'); [b.pipe([(25.9, y, Z2 + .3 + .32 * j), (25.4, y, Z2 + .3 + .32 * j)], .05, 8, m) for y in (3.6, .7, -2.) for j, m in ((0, 'copper'), (1, 'accent_blue'))]
S.add(b, 'racks', 'backup', ex=(9, 2, 1.5), t=(.1, .8))
b = Builder()
for i, y in enumerate((-5.6, -8.3)):                                           # 撤離艙：橫躺膠囊
    with b.at(T(22.9, y, Z2 + 1.25)):
        b.lathe([(-1.9, .0), (-1.9, .95), (-1.75, 1.08), (1.3, 1.08), (2.2, .82), (2.75, .3), (2.8, 0)], seg=36, mat='paint_white'); b.tube(1.12, 1.05, -1.2, -.95, seg=36, mat='accent'); b.tube(1.12, 1.05, 1.0, 1.2, seg=36, mat='accent'); b.tube(1.1, .82, -2.02, -1.88, seg=36, mat='frame', bevel=.03); b.cyl(.8, -1.98, -1.9, 32, 'hull_grey', .02); b.tube(.34, .26, -2.05, -1.96, seg=24, mat='steel'); b.cyl(.27, -2.0, -1.97, 20, 'glass_dark'); b.box((.05, .5, .07), (-2.03, 0, -.52), 'D03_led'); [b.box((.05, .06, .3), (-2.02, s * .66, 0), 'light_green') for s in (-1, 1)]
        for x in (-.3, .3): b.box((.42, .02, .3), (x, -1.07, .22), 'glass_dark', .01)
        for s in (-1, 1): b.beam((-1.3, s * .72, -1.18), (1.7, s * .72, -1.18), .16, .2, 'frame_dark')
        for x in (-1.1, 0., 1.1): b.box((.16, 1.9, .55), (x, 0, -1.25), 'frame', base=True)
b.box((7.6, 5.4, .012), (22.6, -7.1, Z2), 'paint_grey', base=True); [b.box((7.4, .12, .016), (22.6, y, Z2), 'paint_yellow', base=True) for y in (-9.65, -6.95, -4.4)]; [b.box((.7, .22, .02), (19.6, y, Z2), 'accent', base=True) for y in (-5.6, -8.3)]
for sy in (-6.1,):                                  # 裝甲門 (開啟)：門框＋推開的門扇
    with b.at(T(16.35, sy, Z2), R('z', 90 - 20)): [b.box((.45, .75, 3.0), (s * 1.3, 0, 0), 'hull_grey', .06, True) for s in (-1, 1)]; b.box((3.05, .75, .45), (0, 0, 2.85), 'hull_grey', .06, True); b.box((2.2, .1, .05), (0, 0, 2.82), 'D03_warm', base=True); [b.box((.1, .8, 2.7), (s * 1.04, 0, .05), 'caution', base=True) for s in (-1, 1)]; b.box((.36, .02, .16), (0, .39, 3.0), 'light_green', base=True)
    with b.at(T(16.35, sy, Z2), R('z', 90 - 20), T(1.3, -.4, 0), R('z', 78)): b.box((2.0, .32, 2.7), (-1.05, 0, .05), 'paint_white', .06, True); b.box((1.5, .06, .5), (-1.05, -.17, 1.9), 'accent', base=True); vcyl(b, .02, 0, .01, (0, 0), 'steel', 6); [b.box((.24, .1, .1), (-2.05, 0, z), 'steel') for z in (.5, 1.3, 2.1)]; b.box((.5, .1, .12), (-1.05, -.2, 1.2), 'steel')
S.add(b, 'escape', 'escape', ex=(10, -6, 1), t=(.15, .85))

# ================================================================ 值班人員 (14 人)
UN, UB, UO, UW = 'navy', 'teal', 'accent', 'fabric_white'
def person_at(b, M, rot, pose, top, bot='paint_dark', h=1.7):
    with b.at(M): S.person(b, (0, 0, 0), rot, pose, top, bot, h)
b = Builder()
for i in (0, 2, 3, 5): person_at(b, at(NAV[i], NR, 0) @ T(0, -.68, 0), 0, 'sit', UN, h=1.68 + .02 * i)
S.person(b, (-1.9, -1.0, 0), 5, 'work', UN, 'paint_dark', 1.74); S.person(b, (4.9, .4, 0), 75, 'stand', UW, 'paint_dark', 1.66)
S.add(b, 'crew_pit', 'crew', ex=(0, 2.6, 2.6), t=(.25, .9))
for sd, L in (('l', (OPS[0], OPS[2])), ('r', (OPS[4], OPS[6]))):
    b = Builder(); [person_at(b, at(p, OR, Z1, True) @ T(0, -.68, 0), 0, 'sit', UB, h=1.7) for p in L]; S.person(b, (-14.2, 1.6, Z2), 60, 'stand', UO, 'paint_dark', 1.76) if sd == 'l' else None; S.add(b, 'crew_ops_' + sd, 'crew', ex=(-5.5 if sd == 'l' else 5.5, 0, 3.4), t=(.25, .9))
b = Builder(); person_at(b, T(0, CY_ - .04, CZ + .12), 0, 'sit', 'wine', 'paint_dark', 1.75); S.person(b, (-2.6, -7.35, CZ), -12, 'work', UN, 'paint_dark', 1.7); S.add(b, 'crew_captain', 'crew', ex=(0, -6, 4.6), t=(.3, .95))
b = Builder(); [person_at(b, T(CH[i][0], CH[i][1], Z2) @ R('z', CH[i][2]), 0, 'sit', c, 'paint_dark', 1.7) for i, c in ((1, UW), (2, UN), (6, UB))] ; S.add(b, 'crew_meeting', 'crew', ex=(-9, 0, 1.5), t=(.1, .8))
b = Builder(); S.person(b, (21.6, -.55, Z2), 0, 'work', UO, 'paint_dark', 1.72); S.add(b, 'crew_racks', 'crew', ex=(9, 2, 1.5), t=(.1, .8))

# ================================================================ 燈光、標籤、視角
S.light((0, 1, 3.4), '#74c4ff', .9, 11); S.light((0, -5, 9), '#eef4ff', 1.35, 26); S.light((-22.6, -5, 4.4), '#ffdcae', .85, 12); S.light((21.5, -6, 5.0), '#eaf3ff', .85, 13)
S.anchor('holo', (0, 1.2, 3.1)); S.anchor('screen', (3, 13.8, 6.2)); S.anchor('captain', (0, -7.9, 2.7)); S.anchor('shell', (15, 9, 8.6)); S.anchor('ops', (-9.6, -2.4, 2.0)); S.anchor('nav', (6, 8.6, 1.7)); S.anchor('floor', (6, -4.6, .3)); S.anchor('escape', (22.9, -8.3, 3.4)); S.anchor('underfloor', (6, -9.8, -1.8)); S.anchor('status', (-15.6, 4.2, 4.6))
S.view('hero', target=(-.8, 0, 2.4), dist=91, az=-80, el=27)
S.view('ex', target=(0, 1, 5), dist=138, az=-74, el=22, explode=1)
S.view('close', target=(0, 1.0, 2.4), dist=25, az=-97, el=17)
S.view('meet', target=(-22.8, -2.4, 2.3), dist=20, az=-66, el=24)
S.view('right', target=(21.5, -4, 2.3), dist=20, az=-104, el=30)
S.view('ops', target=(9.0, -1.4, 1.9), dist=15, az=-35, el=22)
