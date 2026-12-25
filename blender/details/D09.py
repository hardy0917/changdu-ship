"""D09 槽壁與低溫泵 — 球槽底部一塊約 25 m 寬的剖面。
x<-6 槽內 (氘漿)；x=-6 壓力內膽；往 +X 依序是發泡層、MLI、蒸氣冷屏、外護片；右側是正在檢修的渦輪泵。"""
import math, numpy as np
import shiplib as S
from shiplib import *
import kit_d as K
from kit_d import rods, sweep, rect, slab, blade, curl, suit

K.custom('D09_slush', color='#bfe6f4', rough=.8, tex='ice', tile=5, emissive='#2f86ad', estr=.18)
K.custom('D09_foam', color='#d08a3e', rough=1, tex='concrete', tile=3)
K.custom('D09_frost', color='#f4f8fb', rough=1, tex=None, emissive='#9fc4dd', estr=.06)
K.custom('D09_foil2', color='#c98a2c', rough=1.05, metal=.95, tex='foil', tile=1.6)
K.custom('D09_gold', color='#e3ab42', rough=1, metal=.95, tex='foil', tile=2.2)
K.custom('D09_silver', color='#d9dde0', rough=1, metal=.95, tex='foil', tile=2.2)
K.custom('D09_cast', color='#8b9298', rough=.85, metal=.55, tex='brushed', tile=7)
K.custom('D09_castw', color='#dcdedb', rough=.6, metal=.1, tex='concrete', tile=9)
rng = np.random.default_rng(909)
Y0, Y1, H = -7.5, 7.5, 13.
PY, PZ = -2.4, 3.1                      # 管軸
KP = (10., 250.)

def plate_hole(b, x0, x1, z1, mat, hr, y0=Y0, y1=Y1, z0=0., seg=28):
    """YZ 平面的板子，在 (PY,PZ) 挖一個圓孔"""
    A = lambda x: None
    ang = np.linspace(0, TAU, seg + 1); ring = np.stack([PY + hr * np.cos(ang), PZ + hr * np.sin(ang)], 1); w = hr * 1.35; k = np.maximum(np.abs(np.cos(ang)), np.abs(np.sin(ang))); sq = np.stack([PY + w * np.cos(ang) / k, PZ + w * np.sin(ang) / k], 1)
    G = lambda x: np.stack([np.c_[np.full(seg + 1, x), ring], np.c_[np.full(seg + 1, x), sq]], 1)
    slab(b, G(x0), G(x1), mat, False)
    for ya, yb, za, zb in ((y0, PY - w, z0, z1), (PY + w, y1, z0, z1), (PY - w, PY + w, z0, PZ - w), (PY - w, PY + w, PZ + w, z1)):
        if yb - ya > .01 and zb - za > .01: b.box((x1 - x0, yb - ya, zb - za), ((x0 + x1) / 2, (ya + yb) / 2, (za + zb) / 2), mat)

# ============================================================ 壓力內膽 + 加強筋
b = Builder(); plate_hole(b, -6.0, -5.7, H, 'steel', 1.02)
for z in np.arange(.8, H, 1.7):
    b.box((1.1, Y1 - Y0, .07), (-6.55, 0, z), 'steel') if abs(z - PZ) > 1.3 else [b.box((1.1, q1 - q0, .07), (-6.55, (q0 + q1) / 2, z), 'steel') for q0, q1 in ((Y0, PY - 1.6), (PY + 1.6, Y1))]
    if abs(z - PZ) > 1.3: b.box((.08, Y1 - Y0, .42), (-7.1, 0, z), 'steel', .02)
    else: [b.box((.08, q1 - q0, .42), (-7.1, (q0 + q1) / 2, z), 'steel', .02) for q0, q1 in ((Y0, PY - 1.6), (PY + 1.6, Y1))]
for y in np.arange(Y0 + .06, Y1 + .1, 1.86):
    if abs(y - PY) < 1.5: b.box((1.0, .07, H - PZ - 1.6), (-6.5, y, (H + PZ + 1.6) / 2), 'steel'); b.box((.08, .4, H - PZ - 1.6), (-7.1, y, (H + PZ + 1.6) / 2), 'steel', .02)
    else: b.box((1.0, .07, H), (-6.5, y, H / 2), 'steel'); b.box((.08, .4, H), (-7.1, y, H / 2), 'steel', .02)
b.box((.34, Y1 - Y0 + .1, .1), (-5.85, 0, H + .02), 'paint_orange', .02)
S.add(b, 'wall', 'wall')

# ============================================================ 氘漿 (y>-4.6 才開始，前面露出加強筋)
FY, FZ = PY, 7.6
b = Builder(); n = 40; m = 26; ys = np.linspace(FY, Y1, n); xs = np.linspace(-12.6, -7.25, m)
gx, gy = np.meshgrid(xs, ys); gz = FZ + .1 * np.sin(gx * 1.7 + gy * .8) + .07 * np.sin(gy * 2.3 - gx) + rng.normal(0, .018, gx.shape); top = np.stack([gx, gy, gz], -1); bot = np.stack([gx, gy, np.zeros_like(gz)], -1); slab(b, top, bot, 'D09_slush', True)
S.add(b, 'slush', 'fuel', ex=(-6.5, 0, 0), t=(.3, .8))
ch = Builder(); ch.sphere(.5, seg=8, mat='D09_slush', squash=.8); k = 260; p = np.c_[rng.uniform(-12.4, -7.5, k), rng.uniform(FY + .1, Y1 - .2, k), np.full(k, FZ + .05)]; S.inst(ch, xf(p, rng.uniform(0, 180, k), np.c_[rng.uniform(.1, .7, k), rng.uniform(.1, .6, k), rng.uniform(.08, .28, k)]), 'floes', 'fuel', ex=(-6.5, 0, 0), t=(.3, .8))

# ============================================================ 防晃隔板 (水平一片，打孔)、集液口
b = Builder()
def perf(b, z, x0, x1, y0, y1, nx, ny, t, hr, mat):
    """水平打孔板"""
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; I, J = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij'); c = np.stack([x0 + (I.ravel() + .5) * dx, y0 + (J.ravel() + .5) * dy], 1); a = np.radians([225, 270, 315, 0, 45, 90, 135, 180]); sq = np.array([(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]) * [dx / 2, dy / 2]; h = np.stack([np.cos(a), np.sin(a)], 1) * hr
    V = np.concatenate([np.concatenate([np.c_[q, np.full(8, zz)] for q, zz in ((sq, z), (h, z), (sq, z + t), (h, z + t))])[None] + np.c_[c, np.zeros(len(c))][:, None]], 1).reshape(-1, 3); k = np.arange(8); k2 = (k + 1) % 8
    F = np.concatenate([np.stack([k, k + 8, k2 + 8, k2], 1), np.stack([k + 16, k2 + 16, k2 + 24, k + 24], 1), np.stack([k + 8, k + 24, k2 + 24, k2 + 8], 1)]); b.mesh(V, (F[None] + (np.arange(len(c)) * 32)[:, None, None]).reshape(-1, 4), mat)
perf(b, 9.3, -12.4, -7.2, Y0, Y1, 7, 20, .1, .24, 'steel')
b.box((.12, Y1 - Y0, .5), (-12.4, 0, 9.35), 'steel', .03); b.box((5.2, .1, .4), (-9.8, Y0, 9.3), 'steel', .02)
for y in (Y0 + .1, -3.8, 0, 3.8, Y1 - .1): b.beam((-7.2, y, 10.9), (-11.6, y, 9.4), .12, .12, 'steel')
S.add(b, 'baffle', 'baffle', ex=(-4, 0, 3.2), t=(.2, .7))
b = Builder()       # 集液口：喇叭口 + 防渦葉片 + 濾網
with b.at(T(0, PY, PZ)):
    b.lathe([(-9.0, 2.05), (-8.2, 1.35), (-7.3, .98), (-5.2, .9), (-5.2, .82), (-7.3, .9), (-8.2, 1.27), (-8.95, 1.95)], KP, 64, 'steel', closed=True)
    for i in range(4):
        with b.at(R('x', i * 45 + 20)): b.box((1.5, .05, 3.0), (-9.1, 0, 0), 'steel')
    b.torus(2.02, .07, -9.0, seg=56, tube=8, mat='copper')
    for r in np.linspace(.5, 1.8, 5): b.torus(r, .022, -9.86, seg=40, tube=5, mat='brass')
    b.torus(1.95, .05, -9.86, seg=48, tube=6, mat='brass'); [b.rod((-9.86, 0, 0), (-9.86, 1.95 * math.sin(q), 1.95 * math.cos(q)), .025, 5, 'brass') for q in np.linspace(0, TAU, 17)[:-1]]
    b.tube(1.5, .9, -5.68, -5.45, seg=48, mat='steel', bevel=.03)
    for i in range(20):
        with b.at(polar(i * 18, 1.28, -5.44)): b.cyl(.07, -.06, .12, 6, 'frame_dark')
S.add(b, 'sump', 'inlet', ex=(-3.2, -3, 0), t=(.4, .9))

# ============================================================ 發泡層 + 玻纖立柱
b = Builder(); plate_hole(b, -5.66, -5.2, 12.1, 'D09_foam', 1.62)
for y in np.linspace(-6.4, 6.4, 6):
    for z in (1.0, 6.0, 8.6, 11.2):
        if abs(y - PY) < 1.9 and abs(z - PZ) < 2.: continue
        zt = min(z, 12)
        L = 3.6 if z < 5 else 2.6 if z < 7 else 1.2 if z < 9 else .5
        with b.at(T(-5.2, y, z)): b.cyl(.06, 0, L, 8, 'paint_green'); b.cyl(.17, 0, .06, 12, 'frame_white')
S.add(b, 'foam', 'foam', ex=(2.0, 0, 0), t=(.35, .85))

# ============================================================ MLI 五層，頂端捲開
st = Builder(); st.cyl(.055, 0, .035, 8, 'frame_white')
for i in range(5):
    x = -4.85 + i * .3; zt = 10.9 - i * 1.15; m = ('D09_silver', 'D09_gold', 'D09_silver', 'D09_foil2', 'D09_gold')[i]; b = Builder()
    yh = PY + 1.2; e = (3.3 + i * 1.3, 0, 0); tt = (.28 - i * .03, .82 - i * .03)
    y1 = Y1 - i * .0
    # 管子兩側與上下分片 (管子從縫中穿出)，上半部整片往上捲
    curl(b, x, Y0, y1, PZ + 1.2, zt, .05, m, .62 - i * .03, 1.15 + .1 * (i % 3))
    b.box((.05, PY - 1.2 - Y0, PZ + 1.2), (x + .025, (Y0 + PY - 1.2) / 2, (PZ + 1.2) / 2), m); b.box((.05, y1 - yh, PZ + 1.2), (x + .025, (y1 + yh) / 2, (PZ + 1.2) / 2), m); b.box((.05, 2.4, PZ - 1.2), (x + .025, PY, (PZ - 1.2) / 2), m)
    if i % 2 == 0: b.box((.05, Y1 - Y0 - .2, .5), (x + .16, 0, 6 - i * .5), 'fabric_white')      # 隔離網
    for y in np.arange(Y0 + 1.5, y1, 3.0):       # 膠帶接縫
        b.box((.012, .12, zt - PZ - 1.3), (x + .056, y, (zt + PZ + 1.2) / 2), 'D09_silver' if 'silver' not in m else 'D09_foil2')
    S.add(b, f'mli_{i}', 'mli', ex=e, t=tt)
    yy, zz = np.meshgrid(np.arange(Y0 + .4, Y1, .75), np.arange(.4, zt - .3, .75)); p = np.c_[np.full(yy.size, x + .055), yy.ravel(), zz.ravel()]; p = p[np.hypot(p[:, 1] - PY, p[:, 2] - PZ) > 1.75]; S.inst(st, xf(p), f'stitch_{i}', 'mli', ex=e, t=tt)

# ============================================================ 蒸氣冷屏
b = Builder(); xv = -3.1; plate_hole(b, xv, xv + .05, 5.4, 'copper', 1.2)
for half in ((Y0 + .3, PY - 1.5), (PY + 1.5, Y1 - .3)):
    pts = []; zs = np.arange(.5, 5.3, .55)
    for i, z in enumerate(zs): pts += [(xv + .13, half[i % 2], z), (xv + .13, half[1 - i % 2], z)]
    b.pipe(pts, .075, 8, 'copper', bend=.26, bn=5)
b.rod((xv + .2, Y0 + .1, .3), (xv + .2, Y1 - .1, .3), .13, 12, 'steel'); b.rod((xv + .2, Y0 + .1, 5.5), (xv + .2, Y1 - .1, 5.5), .13, 12, 'steel')
S.add(b, 'vcs', 'vcs', ex=(9.9, 0, 0), t=(.1, .65))

# ============================================================ 外護片
b = Builder()
for y in np.arange(-6.2, 7, 2.5):
    for z in (1.25, 3.75):
        if y == -6.2 + 2.5 and z > 0 or (abs(y - PY) < 1.3): continue
        if y > 6 and z > 3: continue
        with b.at(T(-1.75, y, z), R('y', 90)):
            b.box((2.36, 2.36, .3), (0, 0, 0), 'hex_tile', .07); b.box((2.2, 2.2, .08), (0, 0, -.19), 'carbon')
        for sy in (-.85, .85):
            for sz in (-.85, .85): b.beam((-2.6, y + sy, z + sz), (-1.95, y + sy, z + sz), .12, .12, 'steel')
for z in (.3, 2.5, 4.7): b.beam((-2.65, Y0 + .1, z), (-2.65, Y1 - .1, z), .14, .2, 'frame_dark') if abs(z - PZ) > 1 else [b.beam((-2.65, q0, z), (-2.65, q1, z), .14, .2, 'frame_dark') for q0, q1 in ((Y0 + .1, PY - 1.3), (PY + 1.3, Y1 - .1))]
for y in np.arange(-7.4, 7.6, 2.5): b.beam((-2.65, y, 0), (-2.65, y, 4.8), .14, .14, 'frame_dark') if abs(y - PY) > 1.2 else None
S.add(b, 'tiles', 'shield', ex=(12., 0, 0), t=(0, .55))

# ============================================================ 吸入管 + 隔離閥
def flange(b, x, r, h=.16, n=16, mat='steel'):
    b.tube(r + .32, r, x - h / 2, x + h / 2, seg=48, mat=mat, bevel=.03)
    for i in range(n):
        with b.at(polar(i * 360 / n, r + .2, x)): b.cyl(.055, -h / 2 - .09, h / 2 + .09, 6, 'frame_dark')
b = Builder()
with b.at(T(0, PY, PZ)):
    b.tube(.9, .82, -5.4, .9, KP, 56, 'steel'); b.tube(1.12, .92, -4.9, -.5, KP, 56, 'D09_silver')
    for x in np.arange(-4.7, -.6, .55): b.tube(1.15, 1.11, x, x + .06, KP, 56, 'D09_foil2')
    for x in np.linspace(-.42, .42, 8): b.torus(1.0, .07, x, KP, 56, 8, 'steel')      # 伸縮囊
    flange(b, .82, .9); b.cyl(.78, -7.2, 1.62, 40, 'D09_slush') if False else b.lathe([(-7.2, .8), (1.58, .8), (1.58, 0), (-7.2, 0)], (16, 244), 48, 'D09_slush', closed=True)
S.add(b, 'suction', 'inlet', ex=(13.2, 0, 0), t=(.15, .7))
b = Builder()
with b.at(T(2.35, PY, PZ)):
    b.shell([(-1.35, .95), (-1.0, 1.05), (-.6, 1.5), (0, 1.62), (.6, 1.5), (1.0, 1.05), (1.35, .95)], .13, KP, 56, 'D09_cast', inner='steel')
    flange(b, -1.3, .9); flange(b, 1.3, .9)
    # 關閉中的球閥：孔道轉 90 度，封住來流
    with b.at(R('z', 90)): b.lathe([(-.95, .75), (-.95, .76), *[(-1.2 * math.cos(q), 1.2 * math.sin(q)) for q in np.linspace(.68, math.pi - .68, 18)], (.95, .75)], (0, 360), 48, 'brass', closed=True)
    for s in (-1, 1): b.torus(.92, .08, s * .85, KP, 48, 8, 'fabric_white')
    b.rod((0, 0, 1.15), (0, 0, 2.5), .14, 14, 'steel'); b.rod((0, 0, 1.5), (0, 0, 1.95), .34, 20, 'D09_cast'); b.box((1.0, .9, .9), (0, 0, 2.9), 'paint_orange', .1); b.box((.5, .5, .24), (0, 0, 3.45), 'tech_dark', .04); b.box((.3, .03, .16), (0, -.47, 2.95), 'light_red')
    with b.at(T(0, .62, 2.9), R('z', 90)): b.torus(.42, .035, 0, seg=28, tube=6, mat='paint_red'); [b.rod((0, 0, 0), (0, .42 * math.sin(q), .42 * math.cos(q)), .025, 5, 'paint_red') for q in np.linspace(0, TAU, 6)[:-1]]
    b.box((1.5, 1.5, .3), (0, 0, -2.95), 'frame_dark', .05); b.beam((0, -.5, -2.9), (0, -.35, -1.45), .22, .4, 'frame'); b.beam((0, .5, -2.9), (0, .35, -1.45), .22, .4, 'frame')
S.add(b, 'valve', 'valve', ex=(14.8, 0, 0), t=(.1, .7))

# ============================================================ 渦輪泵 (局部原點 = 葉輪入口)
PX = 6.0; PM = T(PX, PY, PZ)
hx = np.linspace(0, 1, 18); hub = np.c_[1.15 * (1 - (1 - hx) ** 2.0) ** .9, .38 + 1.32 * hx ** 1.9]; shr = np.c_[.72 * (1 - (1 - hx) ** 2.2), .92 + .78 * hx ** 2.0]
b = Builder()
with b.at(PM):      # 葉輪 + 誘導輪 + 軸
    b.lathe([(-.05, .0), (-.05, .38), *hub[1:], (1.3, 1.7), (1.3, .4), (1.3, 0)], (0, 360), 72, 'brass', sharp=40)
    for i in range(7): blade(b, hub, shr, i * 360 / 7 + 62 * hx ** .9, .055, 'brass')
    for i in range(7): blade(b, hub[7:], shr[7:], (i + .5) * 360 / 7 + 62 * hx[7:] ** .9, .05, 'brass')
    t = np.linspace(0, 1, 34)
    for i in range(3): blade(b, np.c_[-1.35 + 1.15 * t, .2 + .16 * t], np.c_[-1.35 + 1.15 * t, .88 * np.minimum(1, .55 + 1.4 * t)], i * 120 + 330 * t, .045, 'steel', 4)
    b.lathe([(-1.75, 0), (-1.68, .1), (-1.45, .19), (-.05, .37)], seg=32, mat='steel')
def backside(b):      # 背葉片、平衡孔、輪轂台階
    for i in range(14):
        with b.at(R('x', i * 360 / 14)): b.box((.07, .05, .82), (1.33, 0, 1.2), 'brass', .01); 
    b.tube(.74, .4, 1.28, 1.42, seg=48, mat='brass', bevel=.03); b.tube(1.7, 1.62, 1.28, 1.36, seg=72, mat='brass', bevel=.02); b.tube(.4, .2, 1.28, 1.5, seg=36, mat='steel', bevel=.03)
    for i in range(7):
        with b.at(polar(i * 360 / 7 + 12, .57, 1.42)): b.cyl(.075, -.02, .012, 14, 'paint_dark')
with b.at(PM): backside(b)
S.add(b, 'impeller', 'impeller', ex=(20.4, 0, 0), t=(.05, .75))
b = Builder()
with b.at(PM):
    b.rod((1.2, 0, 0), (6.35, 0, 0), .2, 24, 'steel'); b.cyl(.27, 1.55, 1.95, 24, 'steel'); b.cyl(.27, 2.65, 3.05, 24, 'steel')
    b.cyl(.72, 3.45, 5.55, 40, 'frame_dark', .04)
    for i in range(12):
        with b.at(polar(i * 30, .72, 4.5)): b.box((1.9, .2, .05), (0, 0, 0), 'steel', .01)
    for x in (1.75, 2.85):      # 軸承
        b.tube(.36, .27, x - .13, x + .13, seg=36, mat='steel'); b.tube(.66, .56, x - .13, x + .13, KP, 36, 'steel')
        for i in range(12): b.sphere(.095, (x, .46 * math.sin(i * TAU / 12), .46 * math.cos(i * TAU / 12)), 12, 'steel')
S.add(b, 'rotor', 'motor', ex=(21.6, 0, 0), t=(.05, .75))

b = Builder()       # 待換的新葉輪，斜躺在托架上
IM = T(.6, -5.2, 1.5) @ R('z', 122) @ R('y', 48)
with b.at(IM):
    b.lathe([(-.05, .0), (-.05, .38), *hub[1:], (1.3, 1.7), (1.3, .4), (1.3, 0)], (0, 360), 72, 'copper', sharp=40)
    for i in range(7): blade(b, hub, shr, i * 360 / 7 + 62 * hx ** .9, .055, 'copper')
    for i in range(7): blade(b, hub[7:], shr[7:], (i + .5) * 360 / 7 + 62 * hx[7:] ** .9, .05, 'copper')
    b.cyl(.2, -.3, .1, 20, 'steel', .03)
    for q in (-.9, .9): b.box((.14, 2.6, .22), (1.4, 0, q), 'paint_yellow', .03); b.box((.14, .22, 2.6), (1.4, q, 0), 'paint_yellow', .03)
for y, z in ((-.9, 1.2), (.9, 1.2), (-.9, -1.2), (.9, -1.2)):
    v = IM @ np.array([1.4, y, z, 1]); b.beam((v[0], v[1], .1), (v[0], v[1], v[2]), .13, .13, 'paint_yellow')
with b.at(T(.6, -5.2, 0), R('z', 122)): b.box((3.1, 2.4, .12), (1.0, 0, .16), 'paint_yellow', .03); [b.sphere(.1, (x, y, .1), 10, 'rubber') for x in (-.3, 2.3) for y in (-1, 1)]
S.add(b, 'impeller_new', 'impeller', ex=(9, 0, -4.2), t=(0, .5))

def scroll(b, a0, a1, mat='D09_cast', wall=.13, n=70):
    """蝸殼：沿 a 遞減方向截面變大；開口朝內"""
    a = np.linspace(a0, a1, n); u = np.clip((60 - ((a - 60) % -360 + 60)) / 330, 0, 1); rho = .3 + .52 * u; ph = np.radians(np.linspace(38, 322, 26)); xc = .93
    def G(ex):
        r = (rho + ex)[:, None]; Rc = (1.72 + rho * .93)[:, None]; rr = Rc - r * np.cos(ph)[None]; xx = xc + r * np.sin(ph)[None]; aa = np.radians(a)[:, None]; return np.stack([xx, rr * np.sin(aa), rr * np.cos(aa)], -1)
    slab(b, G(wall), G(0.), mat)
def casing(b, ar, mat='D09_cast'):
    b.lathe([(-1.75, .94), (-1.75, 1.06), (-.05, 1.08), (.35, 1.2), (.62, 1.75), (.74, 1.75), (.72, 1.72), *[(q[0] - .03, q[1] + .03) for q in shr[::-3]], (-1.6, .94)], ar, 72, mat, closed=True)
    b.lathe([(1.36, 1.72), (1.52, 1.72), (1.6, .98), (3.1, .84), (3.1, .67), (1.42, .67), (1.36, .8)], ar, 72, mat, closed=True)
b = Builder()
with b.at(PM):
    casing(b, KP); scroll(b, 249.9, 60.5) ; scroll(b, 59.5, 10.1)
    flange(b, -1.7, .92)
    for x in (.62, 1.45): b.tube(2.05, 1.7, x - .05, x + .05, (70, 250), 72, 'steel')
    # 出口管：從蝸殼 a=90 側往上
    yd = 1.72 + .82 * .93
    b.pipe([(.93, yd, -.1), (.93, yd, 6.2), (.93, yd, 7.2), (2.6, yd, 7.2), (9.2, yd, 7.2)], .82, 28, 'D09_cast', bend=1.4, bn=8)
    b.pipe([(.93, yd, 3.0), (.93, yd, 6.2), (.93, yd, 7.2), (2.6, yd, 7.2), (6.5, yd, 7.2)], .98, 28, 'D09_silver', bend=1.4, bn=8)
    with b.at(T(.93, yd, 2.5), R('y', -90)): flange(b, 0, .82)
    with b.at(T(9.1, yd, 7.2)): flange(b, 0, .82)
    b.box((3.4, 2.6, .3), (1.6, 0, -2.95), 'frame_dark', .05)
    for y in (-.8, .8): b.beam((2.3, y, -2.9), (2.3, y * .7, -.75), .28, .5, 'frame')
    b.beam((.6, .4, -2.9), (.6, .3, -2.2), .5, .6, 'frame')
S.add(b, 'casing', 'casing', ex=(17.2, 0, 0), t=(.05, .75))
# 吊起來的泵殼蓋
b = Builder()
with b.at(T(PX + .3, PY - 1.1, 9.0), R('x', 50)):
    casing(b, (-110, 10)); scroll(b, 9.5, -109.5)
S.add(b, 'casing_lid', 'casing', ex=(17.2, -.5, 2.5), t=(.0, .7))
b = Builder()       # 馬達
with b.at(PM):
    b.tube(1.52, 1.4, 3.2, 5.8, KP, 72, 'D09_castw', .02); b.tube(1.5, .5, 3.1, 3.24, KP, 72, 'D09_cast'); b.tube(1.62, .3, 5.76, 6.05, KP, 72, 'D09_cast', .04)
    for x in np.arange(3.5, 5.6, .16): b.tube(1.38, .8, x, x + .11, KP, 64, 'frame_dark')      # 疊片
    for i in range(24):
        q = 12 + i * 10
        for x, s in ((3.44, -1), (5.62, 1)):
            b.pipe([tuple(polar(q, 1.18, x)[:3, 3]), tuple(polar(q + 5, 1.1, x + s * .2)[:3, 3]), tuple(polar(q + 10, .95, x)[:3, 3])], .07, 6, 'copper', bend=.1, bn=3)
    for q in range(20, 245, 15):
        with b.at(polar(q, 1.5, 4.5)): b.box((2.3, .06, .22), (0, 0, .1), 'D09_castw')
    b.box((1.0, .9, .5), (4.6, 0.3, 1.72), 'tech', .05); b.pipe([(4.6, .5, 1.9), (4.6, .5, 2.6), (4.6, 5.2, 2.6), (4.6, 5.2, -2.6)], .09, 8, 'rubber', bend=.4)
    b.box((3.0, 2.6, .3), (4.6, 0, -2.95), 'frame_dark', .05)
    for y in (-.9, .9): b.beam((4.6, y, -2.9), (4.6, y * .8, -1.2), .9, .22, 'frame')
S.add(b, 'motor', 'motor', ex=(25.6, 0, 0), t=(.0, .7))

# ============================================================ 霜
fr = Builder(); fr.sphere(.5, seg=7, mat='D09_frost', squash=.8); M = []
def frost(n, x, r, a, s=(.025, .11)):
    q = rng.uniform(*a, n); M.append(polar(q, r, rng.uniform(*x, n)) @ xf(np.zeros((n, 3)), rng.uniform(0, 180, n), np.c_[rng.uniform(*s, n) * 1.6, rng.uniform(*s, n) * 1.6, rng.uniform(*s, n) * .28]))
def shift(k, p): M[-1] = T(*p) @ M[-1]
frost(900, (.55, 1.1), 1.2, (20, 330)); shift(0, (0, PY, PZ)); frost(1000, (-1.35, .2), 1.35, (15, 245)); shift(0, (2.35, PY, PZ)); frost(260, (-1.45, -1.15), 1.2, (-110, 10)); shift(0, (2.35, PY, PZ)); frost(520, (-1.9, -1.5), 1.2, (15, 330)); shift(0, (PX, PY, PZ))
S.inst(fr, np.concatenate(M), 'frost_valve', 'valve', ex=(14.8, 0, 0), t=(.1, .7))
k = 1500; p = np.c_[-5.45 + rng.uniform(-.22, .22, k), rng.uniform(Y0, Y1, k), np.full(k, 12.1)]; k2 = 1100; p2 = np.c_[np.full(k2, -5.69), rng.uniform(Y0, Y1, k2), 12.1 + .9 * rng.uniform(0, 1, k2) ** 2.2]; sc = np.exp(rng.uniform(math.log(.03), math.log(.2), k + k2))
S.inst(fr, xf(np.r_[p, p2], rng.uniform(0, 180, k + k2), np.c_[sc * np.r_[np.ones(k), .35 * np.ones(k2)], sc * 1.4, sc * np.r_[.35 * np.ones(k), np.ones(k2)]]), 'frost_wall', 'wall')

# ============================================================ 平台、吊車、欄杆
b = Builder()
b.box((15.6, 15.4, .25), (6.0, 0, -.13), 'frame_dark', .04)
gx = np.arange(-1.7, 13.7, .28); rods(b, np.c_[gx, np.full(len(gx), -7.6), np.full(len(gx), .03)], np.c_[gx, np.full(len(gx), 7.6), np.full(len(gx), .03)], .022, 4, 'steel'); gy = np.arange(-7.6, 7.7, .95); rods(b, np.c_[np.full(len(gy), -1.7), gy, np.full(len(gy), .02)], np.c_[np.full(len(gy), 13.7), gy, np.full(len(gy), .02)], .03, 4, 'steel')
b.box((15.8, .16, .5), (6.0, -7.72, -.18), 'caution'); b.box((.16, 15.5, .5), (13.88, 0, -.18), 'caution'); b.box((6.9, 15.4, .3), (-9.2, 0, -.18), 'frame_dark', .04) if False else None
for x in (-1.5, 3.5, 8.5, 13.5): b.beam((x, -7.5, -.55), (x, 7.5, -.55), .3, .5, 'frame')
for y in (-7, 0, 7): b.beam((-1.6, y, -1.0), (13.7, y, -1.0), .35, .4, 'frame')
b.railing([(13.6, -7.5, 0), (13.6, 7.5, 0)], step=1.5); b.railing([(3.2, 7.5, 0), (13.6, 7.5, 0)], step=1.5)
b.box((8.3, 15.2, .7), (-8.7, 0, -.38), 'paint_dark', .06)
S.add(b, 'floor', 'platform', ex=(9, 0, -4.2), t=(0, .5))
b = Builder()       # 單軌吊車：後方立柱伸出懸臂，前面完全淨空
CY = PY - .3; CX = PX + .9
b.truss((13.0, 5.6, 0), (13.0, 5.6, 12.4), .9, r=.06, mat='paint_yellow'); b.box((1.6, 1.6, .2), (13.0, 5.6, .1), 'paint_dark', .04)
b.beam((13.0, 6.2, 12.6), (13.0, CY - .5, 12.6), .4, .55, 'paint_yellow', .03); b.beam((13.0, 5.2, 10.2), (13.0, 1.6, 12.4), .22, .22, 'paint_yellow')
b.beam((-5.6, CY, 12.0), (13.4, CY, 12.0), .3, .5, 'paint_yellow', .03); b.beam((-5.6, CY, 11.74), (13.4, CY, 11.74), .5, .07, 'paint_yellow'); b.box((.5, 1.2, .9), (-5.7, CY, 12.0), 'paint_dark', .06)
b.box((1.3, .8, .6), (CX, CY, 11.4), 'paint_dark', .08); b.box((.7, .9, .35), (CX - .9, CY, 11.45), 'paint_orange', .05)
for dy in (-.12, .12): b.rod((CX, CY + dy, 11.2), (CX, CY + dy, 10.9), .03, 6, 'steel')
b.box((.35, .3, .42), (CX, CY, 10.8), 'paint_orange', .06)
for dx, dy, z in ((-1.7, -.9, 9.35), (1.6, -.9, 9.35), (-1.6, .35, 9.9), (1.6, .35, 9.9)): b.rod((CX, CY, 10.62), (CX - .6 + dx, CY - .5 + dy, z), .025, 5, 'steel')
for x in (0.5, 4., 10.5): b.box((1.7, .24, .08), (x, CY, 11.66), 'light_white')
S.add(b, 'crane', 'platform', ex=(9, 0, 5.5), t=(0, .5))

# ============================================================ 控制櫃、工具車、管線、檢查梯
b = Builder()
for i, x in enumerate(np.arange(5.6, 12.2, 1.25)):
    b.box((1.2, .8, 2.2), (x, 6.6, 0), 'paint_grey', .04, base=True); b.box((1.02, .02, .6), (x, 6.19, 1.55), 'screen' if i % 2 == 0 else 'data'); b.box((1.02, .02, .8), (x, 6.19, .65), 'data' if i % 2 == 0 else 'tech')
b.box((2.6, .9, .08), (8.6, 4.4, .95), 'paint_white', .02); [b.box((.08, .8, .92), (x, 4.4, 0), 'frame_dark', base=True) for x in (7.4, 9.8)]
for i, x in enumerate((8.0, 9.1)):
    with b.at(T(x, 4.65, 1.05), R('x', 14)): b.box((.95, .05, .58), (0, 0, .3), 'paint_dark', .02); b.box((.89, .01, .52), (0, -.032, .3), 'screen')
b.box((1.0, .5, .75), (8.9, -6.4, .14), 'paint_red', .04, base=True); [b.box((.9, .02, .15), (8.9, -6.66, .24 + k * .2), 'frame_dark') for k in range(3)]; [b.sphere(.08, (8.9 + dx, -6.4 + dy, .08), 10, 'rubber') for dx in (-.4, .4) for dy in (-.2, .2)]; b.box((.3, .1, .1), (8.7, -6.4, .94), 'steel', .02); b.rod((9.0, -6.5, .92), (9.3, -6.3, .92), .03, 6, 'paint_orange')
for i in range(4): b.rod((.2 + i * .5, 6.9, 0), (.2 + i * .5, 6.9, 1.5), .19, 14, 'paint_green'); b.sphere(.19, (.2 + i * .5, 6.9, 1.5), 14, 'paint_green'); b.rod((.2 + i * .5, 6.9, 1.65), (.2 + i * .5, 6.9, 1.85), .06, 8, 'brass')
b.pipe([(.2, 6.9, 1.85), (1.7, 6.9, 1.85), (2.35, 6.9, 1.85), (2.35, PY + 1.2, 1.85), (2.35, PY + .9, PZ - .6)], .05, 8, 'copper', bend=.3)
S.add(b, 'console', 'platform', ex=(9, 0, -4.2), t=(0, .5))
b = Builder()       # 捲揚工作梯
for sy in (-.45, .45): b.beam((-1.0, 3.6 + sy, 0), (-2.6 + .0, 3.6 + sy, 0), .01, .01, 'steel') if False else None
with b.at(T(.4, 4.6, 0)):
    b.box((2.2, 1.6, .12), (0, 0, 5.6), 'steel', .03); b.railing([(1.05, -.75, 5.66), (1.05, .75, 5.66)], step=.75); b.railing([(-1.05, .75, 5.66), (1.05, .75, 5.66)], step=1.); b.railing([(-1.05, -.75, 5.66), (1.05, -.75, 5.66)], step=1.)
    for x in (-1, 1):
        for y in (-.7, .7): b.beam((x, y, 0), (x, y, 5.6), .1, .1, 'paint_yellow')
    for z in (1.4, 2.8, 4.2):
        for y in (-.7, .7): b.beam((-1, y, z), (1, y, z), .06, .06, 'paint_yellow'); b.beam((-1, y, z - 1.4), (1, y, z), .05, .05, 'paint_yellow')
    for z in np.arange(.35, 5.5, .32): b.rod((1.06, -.3, z), (1.06, .3, z), .022, 6, 'steel')
    for y in (-.3, .3): b.rod((1.06, y, 0), (1.06, y, 6.6), .03, 6, 'steel')
S.add(b, 'scaffold', 'platform', ex=(9, 0, -4.2), t=(0, .5))

# ============================================================ 爬行檢查機 (槽內筋條上) + 技師
b = Builder()
def crawler(b):
    b.box((.9, .55, .28), (0, 0, .32), 'paint_orange', .06); b.box((.4, .4, .18), (.12, 0, .55), 'D09_castw', .05); b.box((.05, .3, .08), (.47, 0, .36), 'light_white')
    for x in (-.32, .32):
        for y in (-1, 1): b.pipe([(x, y * .25, .34), (x * 1.5, y * .5, .5), (x * 1.7, y * .62, .06)], .045, 6, 'frame_dark', bend=.08); b.sphere(.09, (x * 1.7, y * .62, .05), 10, 'rubber')
    b.pipe([(-.3, 0, .5), (-.5, 0, 1.0), (.1, 0, 1.15), (.55, 0, .75)], .04, 8, 'frame_white', bend=.2); b.rod((.55, 0, .75), (.62, 0, .5), .07, 10, 'steel')
with b.at(T(-9.6, -5.9, 9.42), R('z', 20)): crawler(b)
with b.at(T(-7.15, .6, 10.6), R('y', -90), R('z', 60)): crawler(b)
S.add(b, 'crawlers', 'crew', ex=(-4, 0, 4.2), t=(.2, .7))
b = Builder()
suit(b, (PX + .4, PY - 2.75, 0), 0, 'work'); suit(b, (3.9, -6.2, 0), 70, 'stand', acc='paint_blue'); suit(b, (.2, 4.4, 5.68), 90, 'work'); suit(b, (10.8, -5.0, 0), 10, 'work'); suit(b, (8.6, 3.5, 0), 0, 'work', acc='paint_blue'); suit(b, (12.2, -1.0, 0), 95, 'walk'); suit(b, (-1.1, -6.6, 0), -60, 'work')
S.add(b, 'crew', 'crew', ex=(9, 0, -4.2), t=(0, .5))
b = Builder()       # 手上的檢測儀、地上的燈
b.box((.3, .06, .2), (PX + .4, PY - 2.2, 1.35), 'screen', .01)
for x, y in ((5.2, -6.9), (12.4, -5.6)):
    for q in range(3): b.rod((x, y, 1.6), (x + .5 * math.sin(q * 2.1), y + .5 * math.cos(q * 2.1), 0), .025, 5, 'frame_dark')
    b.box((.5, .12, .34), (x, y, 1.75), 'frame_dark', .03); b.box((.42, .02, .26), (x, y + .07, 1.75), 'light_white')
S.add(b, 'lamps', 'platform', ex=(9, 0, -4.2), t=(0, .5))

S.light((-9.5, -6.5, 5), '#cfeaff', 1.2, 10); S.light((6.5, -6.0, 6.5), '#fff1d8', 1.4, 12); S.light((1.5, 2.0, 8), '#fff1d8', 1.2, 12); S.light((11, 3, 9), '#e8f2ff', 1., 12)
S.view('hero', target=(1.4, 0, 5.4), dist=48, az=-54, el=17)
S.view('ex', target=(9, 0, 5.4), dist=90, az=-64, el=17, explode=1)
S.view('close', target=(6.6, -2.4, 3.3), dist=15, az=-62, el=16)
S.view('layers', target=(-4.2, -5, 6.5), dist=19, az=-42, el=14)
S.view('inside', target=(-8, -2, 5.5), dist=32, az=-122, el=16)
S.view('pump2', target=(6.2, -2.4, 3.3), dist=15, az=-118, el=18)
