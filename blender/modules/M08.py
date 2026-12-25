"""M08 工業製造段 — 長 30、外徑 48 單位。
殼 r=20.2；殼外是環肋、儲槽、散熱煙囪、管線、貨運軌。
殼內：z=-10.5 是重工大廳 (原料→電弧爐→連鑄→軋製，由左到右)；地板下是原料筒倉；脊柱上方靠後側三區：化工塔 (左)、三層廠房 (中)、列印大廳 (右)。"""
import math
import numpy as np
import shiplib as S
from shiplib import *
import kit_c as K
from kit_c import tiles, wall, robot_arm, yprism, xprism

RNG = np.random.default_rng(8)
def M_(n, base, **k): S.MATS['M08_' + n] = {**S.MATS[base], **k}
M_('white', 'hull_white', tile=3.); M_('grey', 'hull_grey', tile=3.); M_('orange', 'accent', tile=3.); M_('floor', 'concrete', color='#5f6366', tile=3.); M_('clean', 'concrete', color='#d7dbd8', tile=2., rough=.6)
M_('primer', 'hull_grey', color='#8d9862', metal=.15, tile=1.6)
S.MATS['M08_slab'] = dict(color='#2a0e06', rough=1, metal=0, tex=None, tile=4, emissive='#ff5510', estr=2.0)
S.MATS['M08_molten'] = {**S.MATS['molten'], 'estr': 2.6}
S.MATS['M08_warm'] = dict(color='#4a2a20', rough=.9, metal=.3, tex=None, tile=4, emissive='#ff4a14', estr=.7)
M_('inner', 'hull_grey', color='#a3a8aa', metal=.2, tile=5)
W, G, A, FM, CL, HOT, WARM = 'M08_white', 'M08_grey', 'M08_orange', 'M08_floor', 'M08_clean', 'M08_slab', 'M08_warm'
RS, RI = 20.2, 19.6                       # 廠殼外、內半徑
FA, D1 = -10.5, 4.6                       # 重工大廳、上層廠房地面
XB = [-14.2, -7.1, 0., 7.1, 14.2]
SL = R('y', -90)                          # 旋轉體改成直立 (局部 X → +Z)
def ys(z): return max(.6, z * .176 + .35)  # 剖面線後方的起始 y
def yb(z, r=RI): return math.sqrt(max(.01, r * r - z * z))
def add(b, name, part, m=None, **k): return S.add(K.remap(b, {'hull_white': W, 'hull_grey': G, 'accent': A, 'frame_white': W, **(m or {})}), name, part, **k)

S.spine(-15, 15); S.collar(-15, ex=(-20, 0, 0), t=(.05, .5)); S.collar(15, ex=(20, 0, 0), t=(.05, .5))
HALF = ((-15., 0., -1), (0., 15., 1))      # 可拆的一側再分左右兩半

# ================================================================ 廠殼
VENT = [(-150, -138), (-126, -114), (62, 74), (104, 116), (150, 162), (-84, -72), (-48, -36), (-20, -8), (20, 32)]     # 通風/散熱帶的角度
def shell_part(b, a, x0, x1, seed):
    b.tube(RS, RI, x0, x1, a, 120, 'hull_dark')
    ed = [x for x in XB if x0 - .1 <= x <= x1 + .1]; xs = sorted({x0 + .2, *[x for x in ed], x1 - .2}); xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 1]
    for i, (u, v) in enumerate(zip(xs, xs[1:])):
        n = max(1, round((a[1] - a[0]) / 12)); da = (a[1] - a[0]) / n
        for j in range(n):
            c = a[0] + (j + .5) * da; hot = any(p <= ((c + 180) % 360) - 180 <= q for p, q in VENT) and (i + j) % 2 == 0
            if hot: b.panels(RS, u + .75, v - .75, (a[0] + j * da, a[0] + (j + 1) * da), 5, 1, .1, .1, .1, ('radiator',), seed=j)
            else: b.panels(RS, u + .55, v - .55, (a[0] + j * da, a[0] + (j + 1) * da), 2 + (i + j + seed) % 2, 1 + (j + seed) % 2, .1, .3, .4, ('hull_white', 'hull_white', 'hull_white', 'hull_warm', 'hull_grey') if (i * 3 + j + seed) % 7 else ('accent',), seed=seed * 100 + i * 30 + j)
b = Builder(); shell_part(b, KEEP, -14.6, 14.6, 1); b.greeble(RS + .25, -13.6, 13.6, (16, 244), 260, (.25, 1.3), (.15, .6), ('hull_grey', 'hull_dark'), 5); S.add(K.remap(b, {'hull_grey': 'hull_dark'}), 'shell_keep', 'armor', ex=(0, 22, -13), t=(.05, .5), ext=True)
for x0, x1, s in HALF:
    b = Builder(); shell_part(b, CUT, max(x0, -14.6), min(x1, 14.6), 4 + s); b.greeble(RS + .25, max(x0, -13.6) + .4, min(x1, 13.6) - .4, (-104, 4), 90, (.25, 1.3), (.15, .6), ('hull_grey', 'hull_dark'), 9 + s); S.add(K.remap(b, {'hull_grey': 'hull_dark'}), f'shell_cut_{s}', 'armor', ex=(s * 33, -12, 5), t=(.05, .5), cut=True, ext=True)
for s in (-1, 1):                          # 端牆
    x0, x1 = sorted((s * 14.0, s * 14.6))
    for a, nm in ((KEEP, 'keep'), (CUT, 'cut')):
        b = Builder(); b.tube(RI, 10.2, x0, x1, a, 96, 'hull_dark')
        for k in range(int((a[1] - a[0]) / 15)):
            q = (a[0] + k * 15 + .5, a[0] + (k + 1) * 15 - .5); b.tube(19.4, 15.2, *sorted((s * 14.6, s * 14.85)), q, 96, 'hull_white', .05); b.tube(14.9, 10.6, *sorted((s * 14.6, s * 14.78)), q, 96, 'hull_white' if k % 2 else 'hull_dark', .05); b.boxes(polar(np.array([(q[0] + q[1]) / 2]), 15.4, s * 14.7), (.7, 1.6, 1.2), 'hull_dark')
        S.add(b, f'end_{nm}_{s}', 'armor', ex=(s * 11, 0 if nm == 'keep' else -6, 0), t=(.05, .5), cut=nm == 'cut', ext=True)

# ================================================================ 外骨架
def cage(b, a, xs, lo, hi):
    for x in xs: b.ring_frame(24, .95, 1.9, x, a, 96, 'hull_grey'); b.boxes(polar(np.arange(a[0] + 5, a[1] - 3, 10), 22.3, x), (.8, .4, 1.5), 'frame_dark'); b.boxes(polar(np.arange(a[0] + 10, a[1] - 5, 20), RS, x), (.6, 1.2, 2.0), 'frame_dark'); b.tube(RS + .55, RS, x - .5, x + .5, a, 96, 'hull_grey', .08)
    for g in np.arange(15, 375, 30):
        q = (g + 180) % 360 - 180; q = q if a[0] <= q <= a[1] else q + 360
        if not a[0] + 2 <= q <= a[1] - 2: continue
        p = polar(q, 23.3)[:3, 3]; b.beam((lo, p[1], p[2]), (hi, p[1], p[2]), .5, .5, 'hull_grey', .06)
        for u, v in zip(XB, XB[1:]):
            if u < lo - .1 or v > hi + .1: continue
            p2 = polar(q + 15, 23.1)[:3, 3]
            if q + 15 < a[1] - 1: b.rod((u, p[1], p[2]), (v, p2[1], p2[2]), .13, 6, 'frame_dark')
b = Builder(); cage(b, KEEP, XB, -14.2, 14.2); S.add(b, 'cage_keep', 'frame', ex=(0, 30, -18), t=(0, .45), ext=True)
for x0, x1, s in HALF:
    b = Builder(); cage(b, CUT, [x for x in XB if (x < -.1 if s < 0 else x > -.1)], max(x0, -14.2) if s < 0 else 0, 0 if s < 0 else 14.2); S.add(b, f'cage_cut_{s}', 'frame', ex=(s * 43, -22, 8), t=(0, .45), cut=True, ext=True)

# ================================================================ 殼外儲槽、煙囪散熱塔、管線、貨運軌
def capsule(b, a, r, x, L, rr, mat, bands=2):
    with b.at(polar(a, r, x)):
        k = rr; b.lathe([(-L / 2, 0), (-L / 2 + .06 * k, .45 * k), (-L / 2 + .3 * k, .8 * k), (-L / 2 + .7 * k, k), (L / 2 - .7 * k, k), (L / 2 - .3 * k, .8 * k), (L / 2 - .06 * k, .45 * k), (L / 2, 0)], seg=20, mat=mat)
        for u in np.linspace(-L / 2 + rr, L / 2 - rr, bands): b.tube(k * 1.07, k * .97, u - .13, u + .13, seg=20, mat='frame_dark'); b.box((.3, k * 1.5, 1.0), (u, 0, -k * .95), 'frame_dark')
        b.cyl(.16, L / 2 - .1, L / 2 + .5, 8, 'copper'); b.box((L * .7, .22, .16), (0, 0, k + .04), 'frame_dark')
TK = [(j, a, m) for j, ang, m in ((0, (-66, -58, -50, 40, 48, 128, 136, 144), 'hull_white'), (1, (-98, -90, 84, 92, 172, 180), 'foil_gold'), (2, (-66, -58, -50, 40, 48, 56, 128, 136), 'hull_white'), (3, (-98, -90, 84, 92, 172, 180, 188), 'foil_silver')) for a in ang]
def in_cut(a): return CUT[0] < ((a + 180) % 360) - 180 < CUT[1]
def stack(b, a, x, h=4.6, r=.85):
    """煙囪狀散熱器：底座 → 直肋散熱筒 (上段發紅) → 導流罩"""
    with b.at(polar(a, RS + .1, x), SL):
        b.cyl(r * 1.5, 0, .7, 16, 'hull_grey', .12); b.lathe([(.7, r * 1.25), (1.3, r * .8), (h, r * .72)], seg=20, mat='frame_dark'); b.cyl(r * .62, h - .2, h + .25, 20, 'radiator'); b.tube(r * 1.06, r * .84, h - .25, h + .35, seg=20, mat='hull_grey', bevel=.05); b.tube(r * 1.02, r * .7, 1.35, 1.6, seg=20, mat='accent')
        for g in range(16):
            with b.at(R('x', g * 22.5)): b.box((h - 2.1, .07, .5), (1.7 + (h - 2.1) / 2, 0, r * .9), 'radiator' if g % 2 else 'steel')
ST_ = [(a, x) for x in (-9.2, -7.1 + 2.1, -2.0 - .1) for a in (-26, -14)] + [(a, x) for x in (2.1, 5.0, 9.2) for a in (18, 30)] + [(a, x) for x in (-12, -9.5, 9.5, 12) for a in (108, 120)] + [(a, x) for x in (2.2, 5.) for a in (-34,)]
def rail(b, a, x0, x1):
    with b.at(polar(a, RS + .35)):
        L = x1 - x0; c = (x0 + x1) / 2
        for y in (-.5, .5): b.box((L, .16, .2), (c, y, .55), 'steel')
        b.box((L, 1.7, .3), (c, 0, .25), 'frame_dark'); b.boxes(xf([(x, 0, .4) for x in np.arange(x0 + .4, x1, .8)]), (.2, 1.5, .1), 'frame_dark')
def train(b, a, x, n, mats):
    with b.at(polar(a, RS + .35)):
        for i in range(n): b.box((1.5, 1.05, .9), (x + i * 1.75, 0, 1.2), mats[i % len(mats)], .08); b.box((1.3, .8, .16), (x + i * 1.75, 0, .7), 'frame_dark')
def pipes(b, a0, seed, x0, x1):
    r = np.random.default_rng(seed)
    for k in range(5):
        a = a0 + k * 2.4; rr = r.choice([.2, .28, .36]); m = ('steel', 'copper', 'foil_silver', 'steel', 'hull_warm')[k]; rad_ = RS + .75 + (k % 2) * .5; xs = np.linspace(x0, x1, 4); jog = r.choice([-1.4, 0, 1.4]); P = [polar(a, rad_, xs[0])[:3, 3], polar(a, rad_, xs[1])[:3, 3], polar(a + jog, rad_, xs[1] + 1.0)[:3, 3], polar(a + jog, rad_, xs[3])[:3, 3]]; b.pipe(P, rr, 9, m, bend=.5)
    for x in np.arange(x0 + .8, x1, 2.4): b.boxes(polar(np.array([a0 + 4.8]), RS, x), (.22, 5.2, 1.5), 'frame_dark')
def hoop(b, x, a, r, rr, mat): b.torus(r, rr, x, a, 96, 8, mat)
for grp in ('keep', -1, 1):
    b, c, d = Builder(), Builder(), Builder(); cutg = grp != 'keep'; sel = lambda a, x: (in_cut(a) == cutg) and (not cutg or (x < 0) == (grp < 0))
    for j, a, m in TK:
        x = (XB[j] + XB[j + 1]) / 2
        if sel(a, x): capsule(b, a, 22.3, x, 5.3, 1.32, m, 2)
    for a, x in ST_:
        if sel(a, x): stack(c, a, x)
    if cutg:
        x0, x1 = (-13.8, -.6) if grp < 0 else (.6, 13.8); pipes(d, -82, 5 + grp, x0, x1); rail(d, -104, x0, x1); train(d, -104, x0 + 2, 5, ('hull_warm', 'hull_grey', 'accent')); hoop(d, grp * 3.55, (-108, -30), RS + .7, .26, 'copper'); hoop(d, grp * 10.6, (-108, 8), RS + .7, .3, 'steel'); hoop(d, grp * 11.5, (-108, 8), RS + .7, .2, 'copper')
        ex_t, ex_s, ex_p = (grp * 50, -28, -4), (grp * 33, -8, 20), (grp * 38, -20, 2)
    else:
        for a0 in (66, 152, 206): pipes(d, a0, a0, -13.8, 13.8)
        rail(d, 100, -13.8, 13.8); train(d, 100, -12, 7, ('hull_warm', 'hull_grey', 'accent')); rail(d, 222, -13.8, 13.8); train(d, 222, 2, 6, ('hull_grey', 'hull_warm', 'accent'))
        for x, r_, m in ((-3.6, .3, 'steel'), (3.6, .26, 'copper'), (-10.6, .22, 'copper'), (10.7, .3, 'steel')): hoop(d, x, (14, 246), RS + .7, r_, m)
        ex_t, ex_s, ex_p = (0, 34, -16), (0, 24, 16), (0, 26, -15)
    kw = dict(t=(0, .4), cut=cutg)
    S.add(K.remap(b, {'copper': 'frame_dark'}), f'tanks_{grp}', 'tanks', ex=ex_t, ext=True, **kw)
    if c.V: S.add(K.remap(c, {'steel': 'frame_dark', 'hull_grey': 'frame_dark'}), f'stacks_{grp}', 'heat', ex=ex_s, ext=True, **kw)
    S.add(K.remap(d, {'foil_silver': 'steel', 'hull_grey': 'hull_warm', 'accent': 'copper'}), f'pipes_{grp}', 'pipes', ex=ex_p, ext=True, **kw)

# ================================================================ 重工大廳地坪
b = Builder(); yf = yb(FA) - .05
b.box((28, 2 * yf, .5), (0, 0, FA - .25), FM); LY = [-14.2, -11.5, -8.8, -6.1, -3.4]       # 五條平行產線
for y in np.r_[np.array(LY) - 1.35, LY[-1] + 1.35]: b.box((27, .07, .03), (0, y, FA + .015), 'paint_yellow')
for x in np.arange(-13, 13.5, 2.6): b.box((.07, 2.6, .03), (x, 1.2, FA + .015), 'paint_yellow')
for x in np.arange(-13, 14, 5.2): b.box((.5, 2 * yf - .4, .7), (x, 0, FA - .85), 'frame_dark')
for x in (-6.2, 3.6):                      # 支撐上層廠房的柱列
    for y in (4.2, 10., 15.8): b.box((.7, .7, D1 - FA - .4), (x, y, (D1 + FA) / 2 - .2), 'hull_grey', .08)
for x in (-13.6, 13.6):
    for y in (4.2, 10., 15.8): b.box((.6, .7, D1 - FA - .4), (x, y, (D1 + FA) / 2 - .2), 'hull_grey', .08)
add(b, 'hall_floor', 'furnace', ex=(0, 0, 0))

# ---- 原料倉：大廳左端的料槽 + 斜坡輸送帶 + 地板下筒倉
b = Builder()
def heap(b, x, y, w, d, h, mat, seed):
    r = np.random.default_rng(seed); n = 9; u = np.linspace(-1, 1, n); gx, gy = np.meshgrid(u, u, indexing='ij'); z = h * (1 - np.maximum(abs(gx), abs(gy)) ** 1.6) * .8 + r.uniform(0, .28, gx.shape) * h; z[[0, -1], :] = .1; z[:, [0, -1]] = .1
    V = np.stack([x + gx * w / 2, y + gy * d / 2, FA + .3 + z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); o = (i * n + j).ravel(); b.mesh(V, np.stack([o, o + n, o + n + 1, o + 1], 1), mat)
for k, y in enumerate(LY):
    b.box((2.9, .16, 1.5), (-12.3, y - 1.1, FA + .75), 'hull_grey', .03); b.box((.16, 2.2, 1.5), (-13.7, y, FA + .75), 'hull_grey', .03); b.box((.16, 2.2, 1.0), (-10.9, y, FA + .5), 'caution'); heap(b, -12.3, y, 2.6, 2.0, 1.5, ('rock', 'rock', 'hull_warm', 'rock', 'copper')[k], k)
    b.beam((-11.5, y + .5, FA + .35), (-8.9, y + .5, FA + 2.05), .5, .12, 'frame_dark'); b.beam((-11.5, y + .5, FA + .45), (-8.9, y + .5, FA + 2.15), .34, .1, 'rock'); [b.box((.08, .6, z), (x, y + .5, FA + z / 2), 'frame') for x, z in ((-10.4, .95), (-9.5, 1.6))]
b.box((2.9, .16, 1.5), (-12.3, LY[-1] + 1.2, FA + .75), 'hull_grey', .03)
add(b, 'bunkers', 'raw', {'hull_warm': 'copper', 'frame': 'frame_dark'}, ex=(-13, 0, -2), t=(.3, .8))
p = Builder()
with p.at(SL): p.lathe([(-6.2, .25), (-5.0, .5), (-4.2, 1.18), (0, 1.18), (.15, .9)], seg=20, mat='hull_grey'); [p.tube(1.24, 1.14, u - .08, u + .08, seg=20, mat='frame_dark') for u in (-3.9, -2.2, -.5)]
p.box((.6, .6, .5), (0, 0, -6.4), 'accent', .06); p.boxes(xf([(0, -1.2, u) for u in (-3, -1.4)]), (.7, .08, .5), 'hull_warm')
pos = [(x, y, FA - 1.6) for x in np.arange(-12.6, 13, 2.8) for y in np.arange(-11.2, 11.3, 2.8) if yb(FA - 1.6 - 6.8, 19.4) > abs(y) + .7]
pos += [(x, s * 12.6, FA - 1.4) for x in np.arange(-12.6, 13, 2.8) for s in ()]
S.inst(K.remap(p, {'hull_grey': G}), xf(pos), 'silos', 'raw', ex=(0, 0, -12), t=(.3, .8))
b = Builder()
for y in np.arange(-5.6, 5.7, 2.8): b.box((27.4, .8, .16), (0, y, -17.45), 'frame_dark'); b.box((27.4, .5, .12), (0, y, -17.32), 'rock')
for y in (-13.4, 13.4):
    for x in np.arange(-12, 12.5, 4.0): b.box((3.2, 2.2, 1.7), (x, y, FA - 1.9), 'tech', .08); b.box((.8, .05, .1), (x, y - math.copysign(1.12, y) * (1 if y > 0 else -1) * -1, FA - 1.6), 'light_green')
    b.pipe([(-13.6, y * .93, FA - 3.2), (13.6, y * .93, FA - 3.2)], .3, 9, 'copper')
add(b, 'silo_conveyor', 'raw', ex=(0, 0, -12), t=(.3, .8))

# ================================================================ 電弧熔爐群
p = Builder()                               # 一座爐：直徑約 160 m
p.box((1.9, 1.7, .25), (0, 0, .12), 'frame_dark', .04)
for s in (-1, 1): p.prism([(-.7, s * .78 - .09), (.7, s * .78 - .09), (.7, s * .78 + .09), (-.7, s * .78 + .09)], .75, 'accent', 0, .25)
with p.at(T(0, 0, .35), SL):
    p.lathe([(0, .35), (.12, .62), (.3, .78), (1.15, .8), (1.15, .66)], seg=24, mat='hull_dark'); p.tube(.86, .78, .72, .86, seg=24, mat='frame'); p.lathe([(.98, .67), (.98, 0)], seg=24, mat='M08_molten'); p.lathe([(1.18, .72), (1.24, .8), (1.36, .8), (1.62, .42), (1.62, 0)], seg=24, mat='steel'); p.tube(.79, .7, 1.06, 1.24, seg=24, mat=HOT)
for a in (90, 210, 330): p.rod((.24 * math.cos(rad(a)), .24 * math.sin(rad(a)), 1.7), (.24 * math.cos(rad(a)), .24 * math.sin(rad(a)), 3.0), .085, 8, 'carbon'); p.rod((.24 * math.cos(rad(a)), .24 * math.sin(rad(a)), 1.95), (.24 * math.cos(rad(a)), .24 * math.sin(rad(a)), 2.05), .13, 8, 'copper')
p.box((.24, .24, 2.7), (0, .95, 1.6), 'accent', .03); p.box((.16, 1.2, .16), (0, .45, 2.75), 'accent'); p.pipe([(-.35, .25, 1.9), (-.35, .25, 2.5), (-.35, 1.15, 2.5), (-.35, 1.15, 3.5)], .16, 8, 'steel', bend=.25)
p.beam((.75, 0, .95), (1.15, 0, .7), .24, .14, 'frame'); p.box((.1, .1, .5), (1.18, 0, .5), HOT); p.box((.75, .75, .16), (1.3, 0, .1), 'frame_dark')
with p.at(T(1.3, 0, .15), SL): p.lathe([(0, .24), (.38, .3), (.38, .25)], seg=14, mat='hull_grey'); p.lathe([(.33, .26), (.33, 0)], seg=14, mat='M08_molten')
pos = [(x, y, FA) for x in (-8.0, -5.2) for y in LY]
S.inst(K.remap(p, {'hull_grey': 'steel', 'accent': A, 'frame': 'frame_dark', 'hull_dark': 'frame_dark'}), xf(pos), 'furnaces', 'furnace', ex=(0, 0, 0))
b = Builder()                               # 集塵主管：抽走爐氣，接到上方廢熱回收
for x in (-8.35, -5.55):
    b.rod((x, LY[0] + .6, FA + 3.6), (x, 3.2, FA + 3.6), .32, 12, 'foil_silver'); b.pipe([(x, 3.2, FA + 3.6), (x, 5.2, FA + 3.6), (x, 5.2, D1 - .4)], .32, 12, 'foil_silver', bend=.8)
    for y in LY: b.box((.5, .3, .9), (x, y + 1.35, FA + 3.55), 'frame_dark'); b.box((.12, .12, 3.4), (x + .5, y + 1.35, FA + 1.7), 'frame_dark')
add(b, 'offgas', 'heat', {'foil_silver': 'steel'}, ex=(0, 0, 5), t=(.3, .8))

# ================================================================ 連鑄與軋製
p = Builder()                               # 連鑄機：中間包 + 弧形鑄流
for x in (-.55, .35):
    for y in (-.75, .75): p.box((.12, .12, 2.1), (x, y, 1.05), 'accent')
p.box((1.3, 1.8, .12), (-.1, 0, 2.1), 'frame_dark'); p.box((.8, 1.4, .36), (-.1, 0, 2.34), 'hull_grey', .04); p.box((.62, 1.2, .04), (-.1, 0, 2.51), 'M08_molten')
t = np.linspace(0, math.pi / 2, 9)
for y in (-.45, 0, .45):
    P = np.c_[-.1 + 1.55 * (1 - np.cos(t)), np.full(9, y), .35 + 1.6 * (1 - np.sin(t))]; p.pipe(P, .085, 6, HOT)
    for a in t[1:]: q = (-.1 + 1.55 * (1 - math.cos(a)), .35 + 1.6 * (1 - math.sin(a))); p.box((.09, .3, .09), (q[0] - .14 * math.cos(a) , y, q[1] - .14 * math.sin(a)), 'steel')
S.inst(K.remap(p, {'hull_grey': 'steel', 'accent': A}), xf([(-2.6, y, FA) for y in LY]), 'casters', 'rolling', ex=(0, 0, 0))
p = Builder(); p.rod((0, -.75, .3), (0, .75, .3), .055, 7, 'steel', caps=False)
S.inst(p, xf([(x, y, FA) for x in np.arange(-.9, 9.4, .24) for y in LY]), 'rollers', 'rolling')
b = Builder()
for i, y in enumerate(LY):
    b.box((10.6, .06, .34), (4.2, y - .8, FA + .17), 'frame_dark'); b.box((10.6, .06, .34), (4.2, y + .8, FA + .17), 'frame_dark')
    for u in (-.45, 0, .45): b.box((3.2, .17, .15), (.4, y + u, FA + .44), HOT)
    b.box((3.6, 1.15, .07), (4.0, y, FA + .4), HOT); b.box((2.4, 1.25, .04), (7.1, y, FA + .39), WARM); b.box((1.0, 1.28, .03), (8.8, y, FA + .385), 'steel')
    with b.at(T(9.75, y, FA + .62), R('z', 90)): b.tube(.55, .2, -.62, .62, seg=22, mat='steel', bevel=.03); b.cyl(.2, -.85, .85, 12, 'frame_dark')
    for s in (-1, 1): b.box((.7, .2, .8), (9.75, y + s * .85, FA + .4), 'accent', .04)
add(b, 'strip', 'rolling', {'accent': A})
p = Builder()                               # 軋機機架
for s in (-1, 1): p.box((.62, .22, 1.7), (0, s * .86, .85), 'hull_grey', .04); p.box((.3, .24, .5), (0, s * .86, 1.95), 'accent', .03)
p.box((.62, 1.94, .3), (0, 0, 1.68), 'hull_grey', .04); p.rod((0, -.8, .66), (0, .8, .66), .2, 12, 'steel'); p.rod((0, -.8, 1.12), (0, .8, 1.12), .28, 12, 'steel'); p.box((.5, .55, .5), (0, 1.22, .55), 'tech', .04)
S.inst(K.remap(p, {'hull_grey': G, 'accent': A}), xf([(x, y, FA) for x in (2.4, 3.3, 4.2, 5.1, 6.0) for y in LY]), 'mills', 'rolling')
p = Builder(); p.tube(.42, .16, -.5, .5, seg=16, mat='steel', bevel=.03); p.tube(.43, .41, -.08, .08, seg=16, mat='accent')
co = [(x, y + dy, FA + .42 + k * .74, 0) for x in (11.4, 12.6, 13.4) for y in LY for dy, k in ((-.86, 0), (0, 0), (.86, 0), (-.43, 1), (.43, 1), (0, 2)) if RNG.random() < .86]
S.inst(K.remap(p, {'accent': A}), xf(np.array(co)[:, :3]), 'coils', 'rolling', ex=(9, 0, 0), t=(.3, .8))
# 橋式吊車：跨在五條產線上方
b = Builder(); Y = 'paint_yellow'
for y in (-16.0, -.9): b.box((27.2, .4, .5), (0, y, -5.0), 'hull_grey', .05); b.box((27.2, .12, .12), (0, y, -4.7), 'steel')
for x in np.arange(-13.2, 13.5, 4.4): b.box((.36, .5, 5.3), (x, -.9, FA + 2.65), 'hull_grey', .04); b.box((.36, .5, 5.3), (x, -16.0, FA + 2.65), 'hull_grey', .04)
for x, ty in ((-6.6, -10.1), (.6, -5.0), (10.6, -12.)):
    for s in (-1, 1): b.box((.3, 15.3, .6), (x + s * .55, -8.45, -4.3), Y, .04)
    for y in (-16., -.9): b.box((1.9, .6, .5), (x, y, -4.45), 'frame_dark', .05)
    b.box((1.7, 1.3, .5), (x, ty, -3.8), 'frame_dark', .06); [b.rod((x + u, ty + v, -4.0), (x + u, ty + v, -6.2), .025, 4, 'steel') for u in (-.2, .2) for v in (-.2, .2)]; b.box((.7, .7, .25), (x, ty, -6.3), Y, .04)
    if x < 0:
        with b.at(T(x, ty, -7.6), SL): b.lathe([(0, .45), (1.0, .56), (1.0, .46)], seg=18, mat='frame_dark'); b.lathe([(.9, .5), (.9, 0)], seg=18, mat='M08_molten')
        [b.rod((x, ty + s * .6, -6.4), (x, ty + s * .6, -7.0), .05, 5, 'steel') for s in (-1, 1)]
    elif x > 5:
        with b.at(T(x, ty, -7.0)): b.tube(.42, .16, -.5, .5, seg=16, mat='steel')
add(b, 'bridge_cranes', 'rolling', ex=(0, 0, 1.5), t=(.3, .8))

# ================================================================ 回收分解中心 (大廳後半右側)
b = Builder()
for i, x in enumerate((4.9, 8.0, 11.2)):
    b.box((2.2, 2.4, 2.4), (x, 15.0 - .4, FA + 1.2), 'hull_grey', .1); b.prism([(x - 1.0, 13.7), (x + 1.0, 13.7), (x + 1.0, 15.6), (x - 1.0, 15.6)], .9, 'accent', .25, FA + 2.4)
    with b.at(T(x, 11.6, FA + 1.2), R('z', 90)): b.cyl(.9, -1.5, 1.5, 20, 'steel', .08); [b.tube(.98, .88, u - .1, u + .1, seg=20, mat='frame_dark') for u in (-1.1, 0, 1.1)]     # 滾筒篩
    b.box((1.2, 6.5, .16), (x, 7.0, FA + 1.1), 'rubber'); b.box((1.3, 6.5, .3), (x, 7.0, FA + .85), 'frame_dark'); b.boxes(xf([(x + RNG.uniform(-.3, .3), y, FA + 1.18) for y in np.arange(4.0, 10, .45)], RNG.uniform(0, 90, 14)), np.c_[RNG.uniform(.2, .45, (14, 2)), RNG.uniform(.15, .4, 14)], ('copper', 'steel', 'hull_warm')[i])
    for y in (4.4, 7, 9.6): b.box((1.2, .16, .8), (x, y, FA + .4), 'frame_dark')
add(b, 'recycle', 'recycle', ex=(4, 14, 0), t=(.3, .8))
p = Builder(); p.box((.55, .55, .55), (0, 0, .275), 'steel', .03); p.box((.57, .1, .57), (0, 0, .28), 'frame_dark')
q = [(4.2 + i * .62, 1.7 + j * .62, FA + k * .57) for i in range(14) for j in range(2) for k in range(RNG.integers(1, 4))]; S.inst(p, xf(q, RNG.uniform(-3, 3, len(q))), 'bales', 'recycle', ex=(4, 14, 0), t=(.3, .8))
# 後半左側：廢熱鍋爐與氣輪機
b = Builder()
for i, x in enumerate((-12.0, -9.3)):
    b.box((2.1, 5.5, 4.2), (x, 13.2, FA + 2.1), 'hull_grey', .12); b.boxes(xf([(x, 13.2 - 2.8, FA + z) for z in (.8, 1.8, 2.8)]), (1.6, .06, .3), 'radiator'); b.pipe([(x, 12, FA + 4.2), (x, 12, FA + 5.4), (x, 6.6, FA + 5.4), (x, 6.6, FA + 2.2)], .28, 10, 'steel', bend=.6)
    with b.at(T(x, 6.4, FA + 1.3), R('z', 90)): b.lathe([(-2.4, .3), (-2.2, .8), (-1.0, 1.05), (.2, .6), (.6, .6), (.7, .85), (2.6, .85), (2.7, .3)], seg=22, mat='steel'); b.tube(.95, .8, 1.0, 2.2, seg=22, mat='accent')
    b.box((1.4, 5.4, .5), (x, 6.4, FA + .25), 'frame_dark')
add(b, 'boilers', 'heat', ex=(-4, 14, 0), t=(.3, .8))

# ================================================================ 上層廠房：樓板與隔間
ZONES = dict(chem=(-13.9, -6.4), fab=(-6.0, 3.4), prt=(3.8, 13.9))
def slab(b, x0, x1, z, mat, t=.35, trim='hull_white'):
    b.box((x1 - x0, yb(z) - ys(z) - .1, t), ((x0 + x1) / 2, (yb(z) + ys(z)) / 2, z - t / 2), mat); b.box((x1 - x0, .16, t + .06), ((x0 + x1) / 2, ys(z), z - t / 2), trim)
def divider(b, x, z0, z1):                   # 隔牆依圓殼裁形
    zz = np.linspace(z0, z1, 7); P = [(ys(z) + .1, z) for z in zz] + [(yb(z), z) for z in zz[::-1]]; xprism(b, P, x - .1, x + .1, G)

# ---- 化工塔群
b = Builder(); x0, x1 = ZONES['chem']; slab(b, x0, x1, D1, FM)
def column(b, x, y, r, h, mat, plat=1.7, cap='steel'):
    with b.at(T(x, y, D1), SL): b.lathe([(0, r * 1.25), (.35, r * 1.05), (.5, r), (h - r * .8, r), (h - r * .25, r * .72), (h, .1), (h, 0)], seg=22, mat=mat); [b.tube(r * 1.05, r * .96, u - .05, u + .05, seg=22, mat='frame_dark') for u in np.arange(1.2, h - 1, .85)]
    for z in np.arange(1.6, h - .4, plat):
        a = (z * 97) % 360
        with b.at(T(x, y, D1 + z), SL): b.tube(r + .5, r, 0, .07, (a, a + 230), 24, 'frame'); [b.tube(r + .5, r + .46, u, u + .035, (a, a + 230), 24, 'paint_yellow') for u in (.18, .32)]
    b.beam((x + r + .12, y - r * .3, D1), (x + r + .12, y - r * .3, D1 + h - .6), .06, .2, 'paint_yellow'); b.rod((x, y, D1 + h - .1), (x, y, D1 + h + .5), .1, 7, cap)
COLS = [(-12.7, 3.6, .62, 12.3, 'hull_white'), (-10.6, 4.4, .85, 10.2, 'steel'), (-8.5, 3.5, .5, 13.0, 'hull_white'), (-12.4, 7.6, .9, 9.2, 'foil_silver'), (-9.6, 7.8, .6, 11.6, 'hull_white'), (-7.4, 6.4, .7, 8.6, 'steel'), (-11.6, 11., .7, 9.6, 'steel'), (-8.2, 11., .9, 7.6, 'hull_white')]
for q in COLS: column(b, *q)
PT = np.array([(q[0], q[1], D1 + q[3] * .72) for q in COLS])
for i, j, m in ((0, 1, 'copper'), (1, 2, 'steel'), (1, 3, 'copper'), (2, 5, 'copper'), (3, 4, 'steel'), (4, 5, 'copper'), (3, 6, 'steel'), (6, 7, 'copper')):
    p0, p1 = PT[i], PT[j]; zz = min(p0[2], p1[2]) + .4 * (i % 3); b.pipe([(p0[0], p0[1], zz), ((p0[0] + p1[0]) / 2, p0[1], zz), ((p0[0] + p1[0]) / 2, p1[1], zz - .7), (p1[0], p1[1], zz - .7)], .13, 7, m, bend=.3)
for x, y, r in ((-13.0, 1.9, .5), (-11.7, 1.8, .5), (-9.6, 2.0, .62), (-7.2, 2.2, .62)): b.sphere(r, (x, y, D1 + r + .35), 18, 'hull_white'); b.torus(.01, .01) if False else None; [b.rod((x + r * .75 * math.cos(a), y + r * .75 * math.sin(a), D1), (x + r * .75 * math.cos(a), y + r * .75 * math.sin(a), D1 + r + .3), .04, 5, 'frame') for a in (.8, 2.4, 3.9, 5.5)]
for z in (D1 + .5, D1 + .85): b.rod((x0 + .2, 2.9, z), (x1 - .3, 2.9, z), .09, 7, 'copper'); b.rod((x0 + .2, 9.4, z), (x1 - .3, 9.4, z), .11, 7, 'steel')
b.boxes(xf([(x, y, D1) for x in (-10.4, -8.4, -13.4) for y in (1.4, 9.6)]), (.7, .5, .6), 'accent'); b.boxes(xf([(x, 14.2, D1) for x in np.arange(-13, -7, 1.4)]), (1.0, 1.2, 1.8), 'tech')
for q in COLS[::2]: b.sphere(.09, (q[0], q[1], D1 + q[3] + .55), 6, 'light_red')
divider(b, -6.2, D1 - .3, 18.4)
add(b, 'chem', 'chem', {'foil_silver': 'steel', 'frame': 'frame_dark', 'tech': G}, ex=(-7, 0, 14), t=(.3, .85))

# ---- 中央三層：晶圓廠 / 機器人裝配 / 備品庫
x0, x1 = ZONES['fab']; Z = [D1, 9.7, 14.5]
b = Builder(); slab(b, x0, x1, Z[0], CL); r = np.random.default_rng(3)
for i, x in enumerate(np.arange(x0 + .9, x1 - .3, 1.32)):
    for j, y in enumerate(np.arange(2.6, 17, 1.7)):
        s = (.9, 1.1, r.choice([.7, .9, 1.2])); b.box(s, (x, y, Z[0]), 'hull_white', .05, base=True); b.box((.5, .04, .22), (x, y - .56, Z[0] + s[2] * .6), 'light_blue' if (i + j) % 3 else 'screen')
b.boxes(xf([(x, 9.2, Z[1] - .62) for x in np.arange(x0 + 1.5, x1, 1.32)]), (.07, 14, .06), 'light_warm')
b.box((x1 - x0 - .3, .05, Z[1] - Z[0] - .7), ((x0 + x1) / 2, ys(Z[0]) + .35, (Z[0] + Z[1]) / 2 - .15), 'glass'); b.boxes(xf([(x, ys(Z[0]) + .35, Z[0]) for x in np.linspace(x0 + .15, x1 - .15, 9)]), (.08, .1, Z[1] - Z[0] - .4), 'hull_white')
for y in (3.5, 8.6, 13.7): b.box((x1 - x0 - .4, .1, .1), ((x0 + x1) / 2, y, Z[1] - .95), 'steel'); b.boxes(xf([(x, y, Z[1] - 1.25) for x in np.arange(x0 + .8, x1, 1.9)]), (.35, .3, .25), 'accent')
b.boxes(xf([(x, 8.8, Z[1] - .38) for x in np.arange(x0 + .8, x1, 1.2)]), (.9, 14.5, .1), 'hull_white')
add(b, 'fab', 'fab', {'accent': A}, ex=(0, 0, 5), t=(.3, .85))
b = Builder(); slab(b, x0, x1, Z[1], FM); BL = (3.7, 7.6, 11.5)
for y in BL:
    b.box((x1 - x0 - .4, .8, .4), ((x0 + x1) / 2, y, Z[1] + .2), 'frame_dark', .03); b.box((x1 - x0 - .4, .66, .05), ((x0 + x1) / 2, y, Z[1] + .43), 'rubber')
    for k, x in enumerate(np.arange(x0 + .8, x1 - .3, 1.1)):          # 線上的拖船 / 機器人半成品：越往右越完整
        b.box((.55, .46, .3), (x, y, Z[1] + .62), 'frame_dark', .04)
        if k > 1: b.sphere(.22, (x + .1, y, Z[1] + .92), 10, 'paint_yellow')
        if k > 3: b.box((.3, .5, .22), (x - .2, y, Z[1] + .9), G, .03)
        if k > 5: b.box((.08, .3, .14), (x + .3, y, Z[1] + .94), 'glass_dark')
b.boxes(xf([(x, 7.5, Z[2] - .5) for x in np.arange(x0 + 1.2, x1, 1.6)]), (.1, 11, .07), 'light_white')
add(b, 'assembly', 'assembly', ex=(0, 0, 12), t=(.3, .85))
p = Builder(); robot_arm(p, (0, 0, 0), 1.5, 0, (25, 75, 45), ('accent', 'frame_dark'), 8, 'light_blue')
q = [(x, y + s * .95, Z[1], -s * 90) for x in np.arange(x0 + 1.3, x1 - .3, 1.1) for y in BL for s in (-1, 1)]; q = np.array(q)
S.inst(K.remap(p, {'accent': A}), xf(q[:, :3], q[:, 3]), 'asm_bots', 'assembly', ex=(0, 0, 12), t=(.3, .85))
b = Builder(); slab(b, x0, x1, Z[2], FM); b.boxes(xf([(x, 6.5, 18.6) for x in np.arange(x0 + 1.2, x1, 1.6)]), (.1, 5, .07), 'light_white')
for x in np.arange(x0 + 1.15, x1 - .3, 1.75): b.box((.1, 8.5, .08), (x + .55, 7.4, Z[2] + .04), 'steel'); b.box((.14, .4, 3.2), (x + .55, 4.6, Z[2] + 1.6), 'paint_yellow', .02); b.box((.4, .5, .3), (x + .55, 4.4, Z[2] + 1.9), 'accent', .03)
add(b, 'store_floor', 'store', ex=(0, 0, 19), t=(.3, .85))
p = Builder()                               # 高架料架一格
for u in (-.35, .35): p.box((.05, .05, 3.3), (u, -.4, 1.65), 'accent'); p.box((.05, .05, 3.3), (u, .4, 1.65), 'accent')
for z in np.arange(.12, 3.2, .52): p.box((.74, .84, .04), (0, 0, z), 'frame_dark')
q = [(x, y, Z[2]) for x in np.arange(x0 + .7, x1 - .3, 1.75) for y in np.arange(3.6, 12, .84) if yb(Z[2] + 3.3) > y + .45]
S.inst(K.remap(p, {'accent': A}), xf(q), 'racks', 'store', ex=(0, 0, 19), t=(.3, .85))
cr = np.array([(x + dx, y + dy, Z[2] + .14 + k * .52) for x, y, z in q for k in range(6) for dx in (-.17, .17) for dy in (-.2, .2) if RNG.random() < .84]); kk = RNG.integers(0, 3, len(cr))
for i, m in enumerate((W, 'hull_warm', 'paint_blue')): p = Builder(); p.box((.3, .34, .36), (0, 0, .18), m); S.inst(p, xf(cr[kk == i]), f'spares_{i}', 'store', ex=(0, 0, 19), t=(.3, .85))

# ---- 巨型列印大廳
x0, x1 = ZONES['prt']; b = Builder(); slab(b, x0, x1, D1, FM); divider(b, 3.6, D1 - .3, 18.4); XC, ZC = 8.85, D1 + 4.35
sec = K.superel(3.66, 2.93, 2.93, 0, 3.4, 96)
def rloop(b, ids, y, w, k0, k1, mat):
    P0 = sec[ids % 96]; n = np.linalg.norm(P0, axis=1, keepdims=True); P = P0 * (1 - k0 / n); Q = P0 * (1 - k1 / n); m = len(ids); s = np.arange(m - 1); V = np.concatenate([np.c_[A_[:, 0] + XC, np.full(m, yy), A_[:, 1] + ZC] for A_, yy in ((P, y - w / 2), (P, y + w / 2), (Q, y + w / 2), (Q, y - w / 2))]); b.mesh(V, np.concatenate([np.stack([l * m + s, l * m + s + 1, ((l + 1) % 4) * m + s + 1, ((l + 1) % 4) * m + s], 1) for l in range(4)]), mat)
def hullrib(b, y, k0=0., k1=1., mat='M08_primer'):
    """子船肋骨 (與船塢裡那艘同一斷面)：外翼板 + 腹板 + 內翼板；k1 為環向完成比例，由底部兩側往上長"""
    a = int(48 - 48 * k1); ids = np.arange(a, 96 - a + 1); rloop(b, ids, y, .8, 0, .13, mat); rloop(b, ids, y, .16, .1, .72, mat); rloop(b, ids, y, .55, .7, .82, mat)
    for i in range(a + 2, 96 - a - 1, 4): P0 = sec[i % 96]; L = np.linalg.norm(P0); p, q = P0 * (1 - .1 / L), P0 * (1 - .72 / L); b.beam((p[0] + XC, y, p[1] + ZC), (q[0] + XC, y, q[1] + ZC), .5, .07, mat)
    if k1 < 1:
        for i in (ids[0], ids[-1]): P0 = sec[i % 96]; L = np.linalg.norm(P0); c = P0 * (1 - .4 / L); b.box((.86, .82, .1), (c[0] + XC, y, c[1] + ZC + .02), HOT)
    else: b.beam((XC - 3.0, y, ZC - 1.4), (XC + 3.0, y, ZC - 1.4), .5, .22, mat); b.beam((XC - 3.0, y, ZC + .3), (XC + 3.0, y, ZC + .3), .5, .22, mat); [b.beam((XC + s * 1.3, y, ZC - 2.2), (XC + s * 1.3, y, ZC + 2.2), .4, .18, mat) for s in (-1, 1)]
hullrib(b, 4.2, 0, .74)
for y in (9.4, 11.4, 13.4): hullrib(b, y)
for y in (4.2, 9.4, 11.4, 13.4):            # 支撐座
    for s in (-1, 1): b.box((1.0, 1.0, 1.5), (XC + s * 2.0, y, D1 + .72), 'frame_dark', .06)
b.box((9.2, 3.2, .3), (XC, 4.2, D1 + .15), 'steel', .04); b.boxes(xf([(XC + u, 2.55, D1 + .16) for u in np.arange(-4.2, 4.3, 1.4)]), (.9, .1, .12), 'caution')
for s in (-1, 1):                          # 龍門列印架
    for y in (2.6, 5.8): b.truss((XC + s * 4.75, y, D1), (XC + s * 4.75, y, 16.4), .5, 20, .045, 'frame_white', seg=5)
    b.box((.5, 3.7, .5), (XC + s * 4.75, 4.2, ZC + 2.9), 'accent', .05); b.box((.3, 4.0, .4), (XC + s * 4.75, 4.2, 16.5), 'hull_white', .04)
for y in (2.9, 5.5): b.box((9.4, .3, .45), (XC, y, ZC + 2.9), 'hull_white', .04)
b.box((9.6, .3, .4), (XC, 4.2, 16.5), 'hull_white', .04)
c = (sec[int(48 - 48 * .74)] + sec[96 - int(48 - 48 * .74)]) / 2; ez = sec[int(48 - 48 * .74)][1] + ZC; ex_ = abs(sec[int(48 - 48 * .74)][0]) - .1
for s in (-1, 1):                          # 兩具列印頭正在往上堆疊
    b.box((1.0, 3.0, .6), (XC + s * ex_, 4.2, ZC + 3.15), 'frame_dark', .06); b.box((.4, .4, 2.9 - (ez - ZC)), (XC + s * ex_, 4.2, (ZC + 2.9 + ez) / 2 + .2), 'steel'); b.cyl(.01, 0, .01, 3) if False else None
    with b.at(T(XC + s * ex_, 4.2, ez + .22), SL): b.lathe([(0, .08), (.45, .3), (.45, 0)], seg=12, mat='accent')
    b.pipe([(XC + s * ex_, 4.2, ZC + 3.5), (XC + s * ex_, 4.2, 15.2), (XC + s * 4.4, 4.2, 15.6), (XC + s * 4.4, 5.6, D1 + .5)], .1, 7, 'copper', bend=.8)
for x in (4.5, 13.2): b.box((.9, 1.5, 2.2), (x, 7.4, D1), 'tech', .05, base=True); b.box((.05, .8, .4), (x + (.47 if x < 9 else -.47), 7.4, D1 + 1.5), 'screen')
b.boxes(xf([(x, 8.4, 17.0) for x in np.arange(4.8, 13.4, 1.7)]), (.12, 6, .08), 'light_white'); b.box((9.6, .5, .4), (XC, 8.0, 16.9), 'hull_grey', .04)
with b.at(T(XC, 17.2, D1)): b.boxes(xf([(u, -.6, 0) for u in np.arange(-4.4, 4.5, 1.1)]), (.9, .9, 1.5), 'hull_warm')
add(b, 'printer', 'printer', ex=(7, 0, 14), t=(.3, .85))
p = Builder(); robot_arm(p, (0, 0, 0), 2.6, 0, (30, 65, 40), ('accent', 'frame_dark'), 10, 'light_blue')
q = np.array([(XC - 2.6, 7.8, D1, 60), (XC + .2, 7.6, D1, 90), (XC + 2.8, 7.8, D1, 110), (4.7, 10.4, D1, 0), (13.1, 12.2, D1, 180)]); S.inst(K.remap(p, {'accent': A}), xf(q[:, :3], q[:, 3]), 'print_bots', 'printer', ex=(7, 0, 14), t=(.3, .85))

b = Builder(); b.panels(RI, -13.8, 13.8, (14, 74), 9, 12, .12, .12, .3, (W, 'M08_inner', 'M08_inner'), seed=3, inward=True); b.panels(RI, -13.8, 13.8, (74, 110), 9, 7, .12, .12, .3, ('M08_inner',), seed=5, inward=True); b.panels(RI, -13.8, 13.8, (122, 142), 9, 4, .12, .12, .3, ('M08_inner',), seed=6, inward=True)
for g in (30, 46, 60): b.boxes(polar(np.array([g]), RI - .25, 0, True), (26.5, .16, .1), 'light_white')
add(b, 'liner', 'armor', ex=(0, 22, -13), t=(.05, .5))
# ---- 殼內管線廊：沿殼內壁的管束與走道 (後側)
b = Builder()
for a0 in (112, 236):
    for k in range(6): pt = polar(a0 + k * 2.0, 19.0)[:3, 3]; b.rod((-13.8, pt[1], pt[2]), (13.8, pt[1], pt[2]), (.22, .3, .16)[k % 3], 9, ('steel', 'copper', 'hull_white')[k % 3])
    b.boxes(np.concatenate([polar(np.array([a0 + 5.]), 19.55, x, True) for x in np.arange(-13, 13.5, 2.6)]), (.24, 4.4, 1.1), 'frame_dark')
for g in np.arange(16, 248, 12): b.boxes(polar(np.array([g]), RI, 0, True), (27.6, .3, .35), 'frame_dark')
add(b, 'inner_pipes', 'pipes', ex=(0, 16, -8), t=(.1, .55))
tk = Builder(); tk.box((.24, .13, .08), (0, 0, .07), 'paint_yellow'); tk.box((.07, .12, .13), (.13, 0, .08), 'glass_dark')
tp = np.r_[np.c_[RNG.uniform(-9.5, 13, 50), RNG.choice(np.array(LY) + 1.35, 50), np.full(50, FA + .03)], np.c_[RNG.uniform(-13, 13, 30), RNG.uniform(.4, 2.2, 30), np.full(30, FA + .03)]]
S.inst(tk, xf(tp, RNG.choice([0, 180], 80)), 'carts', 'rolling')

b = Builder()                               # 試製線：D08 特寫所在的 50 m 小產線
b.box((.9, .55, .06), (1.0, 1.35, FA + .03), 'hull_white', .02); b.box((.9, .03, .2), (1.0, 1.62, FA + .13), 'hull_white')
with b.at(T(.72, 1.35, FA + .06), SL): b.cyl(.05, 0, .1, 12, 'steel', .01); b.cyl(.035, .1, .11, 12, HOT)
b.box((.34, .03, .012), (1.0, 1.35, FA + .08), HOT); b.box((.05, .2, .15), (1.3, 1.35, FA + .13), 'accent'); b.box((.8, .012, .012), (1.0, 1.58, FA + .22), 'light_white')
add(b, 'pilot_line', 'furnace')
# ---- 燈與鏡頭
S.light((-6, -9, -6.6), '#ff9a4a', 1.0, 15); S.light((8.8, -1, 10), '#f3f6ff', .8, 16); S.light((-9.5, -1.5, 11), '#dfeaff', .7, 14); S.light((5, -8, -3), '#fff0d8', .7, 16)
S.view('hero', (0, 0, .2), 148, -66, 19); S.view('cut', (0, -.5, 1.2), 136, -72, 20, cut=True); S.view('ex', (0, 0, 4), 262, -78, 18, explode=1)
S.view('in1', (-4.5, -9, -8), 27, -66, 27, cut=True); S.view('in2', (8.8, 5, 9.4), 30, -82, 8, cut=True); S.view('in3', (-6.5, 5, 10), 36, -74, 8, cut=True)

