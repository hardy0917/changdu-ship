"""D05 垂直農場：農場塔底部六層的剖面 (1u = 1 m)。前方 -Y 剖開，左側開放、右側保留完整帷幕。"""
import math
import numpy as np
import shiplib as S
from shiplib import *

import sys, os
sys.path.insert(0, os.path.join(S.ROOT, 'blender', 'modules')); from _palB import pal
rng = np.random.default_rng(55)
_add = S.add
KEEPMAT = {'led': ('light_warm',), 'packline': ('light_white',), 'slab': ('frame',), 'base': ('soil', 'road', 'concrete_dark'), 'coldroom': (), 'nursery': ('wood',), 'facade': ('wood', 'D05_fw'), 'shrubs': (), 'plant': ('D05_lettuce',), 'seedlings': ('D05_lettuce',), 'lift': ('accent',), 'tanks': ('D05_fw',)}
def add(b, name, *a, **k): return pal(_add(b, name, *a, **k), next((v for q, v in KEEPMAT.items() if name.startswith(q) and name != 'lift_crates'), ()))
S.add = add
def mat(name, base, **kw): S.MATS['D05_' + name] = {**S.MATS[base], **kw}
mat('water', 'glass', color='#2f8fa3', opacity=.42, rough=.08); FO = dict(tex='M05_foliage', maps='cnr', boost=1, tile=.7, estr=1.)
for n_, c_, e_ in (('lettuce', '#a2cf55', '#20290d'), ('romaine', '#6da547', '#131f0a'), ('purple', '#a04a68', '#200c13'), ('vine', '#659a43', '#111b09')): mat(n_, 'leaf', **{**FO, 'color': c_, 'emissive': e_})
mat('floor', 'floor', color='#d6d1c4', tile=3)
mat('berry', 'paint_red', color='#d42f2a', rough=.35); mat('tomato', 'paint_red', color='#e0452a', rough=.3); mat('tomatoy', 'paint_yellow', color='#eda52e', rough=.3); mat('flower', 'fabric_white', color='#f4efe4')
mat('grow', 'light_grow', estr=2.4); mat('cut', 'concrete', color='#c9b79a', tile=3); mat('fish', 'steel', color='#c9b9a4', rough=1., metal=.2, tile=.5); mat('koi', 'paint_orange', color='#e08a4a', tile=.5); mat('crate', 'paint_green', color='#7fb27a', tile=1); mat('steel', 'steel', color='#c4c2bb', tile=1.5); mat('fw', 'frame_white', color='#e6e1d4', tile=1.5); mat('foam', 'fabric_white', color='#f2f3ee', tile=.7); mat('label', 'screen', tile=2.4)

X0, X1, Y0, Y1 = -22., 22., -10., 10.
H = [6.2, 4.6, 4.3, 4.3, 4.3, 5.4]; Z = np.r_[0, np.cumsum(H)]        # 每層樓板頂面高度
LIFT = [0, 6., 12., 18., 24., 30., 37.]                       # 拆解時各層上升量
def E(k, dy=0., dz=0., dx=0., t=(0, 1)): return dict(ex=(dx, dy, LIFT[k] + dz), t=t)
UPX = R('y', -90)
def vcyl(b, r, z0, z1, p, m, seg=20, bevel=0., r2=None):
    with b.at(T(p[0], p[1], 0), UPX): b.cyl(r, z0, z1, seg, m, bevel, r2)
def vtube(b, ro, ri, z0, z1, p, m, a=(0, 360), seg=48, bevel=0.):
    with b.at(T(p[0], p[1], 0), UPX): b.tube(ro, ri, z0, z1, a, seg, m, bevel)

# ============================================================ 基座與樓板
b = Builder(); b.box((57, 28, .5), (2.5, -.5, -1.9), 'concrete_dark', .1); b.box((56, 27, 1.2), (2.5, -.5, -1.05), 'soil'); b.box((44.6, 20.6, .75), (0, 0, -.375), 'D05_cut'); b.box((55.6, 26.6, .3), (2.5, -.5, -.6), 'grass'); 
b.box((9.5, 26, .3), (26, -.5, -.42), 'road', .04); b.box((9, .18, .02), (26, 5.2, -.26), 'paint_white'); [b.box((.18, 1.6, .02), (26, y, -.26), 'paint_white') for y in np.arange(-12, 5, 3.)]
b.box((44, 1.6, .22), (0, -11.4, -.42), 'floor', .03)
S.add(b, 'base', 'frame', ex=(0, 0, -5), t=(0, .8))
def slab(k):
    """第 k 層樓板：混凝土、鋼樑、排水邊溝、切面"""
    b = Builder(); z = Z[k]; hole = (15.2, 20.8, 1.2, 8.6)          # 升降井開口
    t = .32
    for x0, x1, y0, y1 in ((X0, hole[0], Y0, Y1), (hole[1], X1, Y0, Y1), (hole[0], hole[1], Y0, hole[2]), (hole[0], hole[1], hole[3], Y1)): b.box((x1 - x0, y1 - y0, t), ((x0 + x1) / 2, (y0 + y1) / 2, z - t / 2), 'D05_floor'); 
    b.box((44.1, .06, t + .04), (0, Y0 - .02, z - t / 2), 'D05_cut'); b.box((.06, 20, t + .04), (X0 - .02, 0, z - t / 2), 'D05_cut')
    if k:
        for x in np.arange(-22, 22.1, 5.5): b.box((.16, 19.8, .34), (min(max(x, -21.8), 21.8), 0, z - t - .17), 'frame'); b.box((.34, 19.8, .04), (min(max(x, -21.8), 21.8), 0, z - t - .35), 'frame')
        for y in (-9.6, -3.3, 3.3, 9.6): b.box((43.6, .14, .26), (0, y, z - t - .15), 'frame')
        for y in np.arange(-8, 9, 2.6): b.rod((-21.6, y, z - t - .28), (14.6, y, z - t - .28), .035, 6, 'copper' if int(y * 10) % 3 else 'paint_red')
    b.box((36.6, .3, .03), (-3.4, -9.4, z + .012), 'frame_dark'); return b
def columns(b, k):
    z0, z1 = Z[k], Z[k + 1]
    for x in (-21.6, -11, 0, 11, 21.6):
        for y in (-3.3, 9.6) if x not in (21.6,) else (-9.6, -3.3, 3.3, 9.6): b.box((.36, .36, z1 - z0 - .3), (x, y, z0), 'D05_fw', .04, True); b.box((.6, .6, .1), (x, y, z0), 'frame', .02, True); b.box((.6, .6, .16), (x, y, z1 - .82), 'frame', .02, True)
import bpy
def text(b, s, size, p, m, th=.015):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.resolution_u = 2
    try: cu.font = bpy.data.fonts.load('C:/Windows/Fonts/msjhbd.ttc', check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:] for v in me.vertices]); me.calc_loop_triangles(); F = np.array([t_.vertices[:] for t_ in me.loop_triangles]); bpy.data.objects.remove(o)
    b.mesh(np.stack([p[0] + V[:, 0], np.full(len(V), p[1] - th), p[2] + V[:, 1]], 1), F, m)
SIGN = ('1F  水產養殖', '2F  分級包裝', '3F  葉菜 A', '4F  葉菜 B', '5F  莓果', '6F  番茄藤架')
def signboard(b, k):
    x, z = 12.2, Z[k + 1] - 1.55; b.box((4.7, .08, .92), (x + 2.35, -9.75, z), 'paint_green', .02, True); b.box((.12, .1, .92), (x + .06, -9.78, z), 'paint_yellow', base=True); text(b, SIGN[k], .58, (x + .35, -9.79, z + .25), 'fabric_white'); [b.rod((x + u, -9.75, z + .9), (x + u, -9.75, Z[k + 1] - .5), .02, 5, 'D05_steel') for u in (.5, 4.2)]
for k in range(6): b = slab(k); columns(b, k); signboard(b, k); b.railing([(X0 + .15, -9.85, Z[k]), (17.4, -9.85, Z[k])], step=1.6) if k else None; b.railing([(X0 + .15, -9.85, Z[k]), (X0 + .15, 9.6, Z[k])], step=1.6) if k else None; S.add(b, f'slab{k}', 'frame', **E(k))
b = slab(6); b.railing([(X0 + .15, -9.85, Z[6]), (X1 - .15, -9.85, Z[6]), (X1 - .15, 9.85, Z[6]), (X0 + .15, 9.85, Z[6]), (X0 + .15, -9.85, Z[6])], step=1.6); S.add(b, 'slab6', 'frame', **E(6))

# ============================================================ 帷幕：背面 + 右側轉角 (含正面最右一跨)
def facade(b, p0, p1, z0, z1, n, fins=True):
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d); a = math.degrees(math.atan2(d[1], d[0]))
    with b.at(T(p0[0], p0[1], z0), R('z', a)):
        h = z1 - z0; b.box((L, .05, h - .9), (L / 2, 0, .45), 'glass', base=True); b.box((L, .05, h - .9), (L / 2, -.7, .45), 'glass', base=True); b.box((L, .85, .12), (L / 2, -.36, h - .42), 'D05_fw', base=True); b.box((L, .22, .5), (L / 2, 0, h - .5), 'D05_fw', base=True); b.box((L, .22, .4), (L / 2, 0, 0), 'D05_fw', base=True)
        for i in range(n + 1): x = L * i / n; b.box((.09, .2, h), (x, 0, 0), 'D05_fw', base=True); b.box((.07, .16, h), (x, -.72, 0), 'D05_fw', base=True)
        for i in range(n * 2 if fins else 0): x = L * (i + .5) / n / 2; b.box((.05, .28, h - 1.2), (x, -.9, .5), 'wood', base=True)
for k in range(6):
    b = Builder(); facade(b, (21.9, 9.95), (-21.9, 9.95), Z[k], Z[k + 1], 16, False); S.add(b, f'facade_b{k}', 'facade', **E(k, dy=13., t=(.1, .8)))
    b = Builder(); facade(b, (17.6, -9.95), (21.9, -9.95), Z[k], Z[k + 1], 2); facade(b, (21.95, -9.9), (21.95, 9.9), Z[k], Z[k + 1], 8) if k else None; S.add(b, f'facade_r{k}', 'facade', **E(k, dx=12., dy=-7, t=(.1, .8)))

# ============================================================ L0 水產養殖
TK = [(-15.6, 1.4), (-5.6, 1.4), (4.4, 1.4)]; TR, TH = 4.3, 3.3
b = Builder(); wt = Builder()
for i, c in enumerate(TK):
    win = (-150, -30)            # 觀察窗開口：朝 -Y (繞 Z 後的角度)
    with b.at(T(*c, 0), UPX):
        pass
    def arc(bb, ro, ri, z0, z1, m, a0, a1, seg=56):
        """繞 Z 的弧形牆，角度以 +X 為 0、逆時針"""
        n = max(2, int(seg * abs(a1 - a0) / 360)); t = np.radians(np.linspace(a0, a1, n + 1)); q = np.stack([np.cos(t), np.sin(t)], 1); V = np.concatenate([np.c_[q * r + c, np.full(n + 1, z)] for r, z in ((ro, z0), (ro, z1), (ri, z1), (ri, z0))]); o = np.arange(n); N = n + 1; F = [np.stack([o + j * N, o + 1 + j * N, o + 1 + (j + 1) % 4 * N, o + (j + 1) % 4 * N], 1) for j in range(4)]; bb.mesh(V, F, m); bb.mesh(V[[0, N, 2 * N, 3 * N]], np.array([[0, 1, 2, 3]]), m); bb.mesh(V[[n, n + N, n + 2 * N, n + 3 * N]], np.array([[3, 2, 1, 0]]), m)
    arc(b, TR, TR - .22, .3, TH, 'D05_fw', -28, 208); arc(b, TR + .08, TR - .24, .3, .75, 'D05_fw', -152, -28, 56); arc(b, TR + .12, TR - .26, TH - .22, TH + .06, 'accent_blue', 0, 360); arc(b, TR + .1, TR - .26, .28, .5, 'frame', 0, 360); arc(wt, TR - .02, TR - .14, .75, TH - .2, 'glass', -152, -28)
    for a in (-152, -121, -90, -59, -28): p = (c[0] + TR * math.cos(rad(a)), c[1] + TR * math.sin(rad(a))); b.box((.16, .16, TH - .5), (*p, .4), 'D05_fw', .02, True)
    for a in range(-20, 210, 23): p = (c[0] + (TR + .06) * math.cos(rad(a)), c[1] + (TR + .06) * math.sin(rad(a))); b.box((.14, .14, TH - .3), (*p, .3), 'frame', base=True)
    vcyl(b, TR - .2, .28, .42, c, 'accent_blue', 40); vcyl(b, .3, .4, TH - .1, c, 'D05_steel', 14); vcyl(wt, TR - .24, .45, TH - .38, c, 'D05_water', 48); vtube(b, .75, .66, TH - .55, TH - .32, c, 'D05_fw', seg=24)
    # 曝氣與餵食臂
    b.beam((c[0] - TR, c[1], TH + .35), (c[0] + TR, c[1], TH + .35), .24, .3, 'D05_fw'); b.box((.8, .7, .8), (c[0] + .6, c[1], TH + .5), 'accent', .06, True); vcyl(b, .32, TH + 1.2, TH + 1.9, (c[0] + .6, c[1]), 'D05_fw', 14, .04); [b.box((.18, .18, .4), (c[0] + s_ * TR, c[1], TH), 'frame', base=True) for s_ in (-1, 1)]
    with b.at(T(*c, TH + .6)): b.railing([(-TR, .5, -.1), (TR, .5, -.1)], h=.9, step=1.4)
S.add(b, 'tanks', 'aqua', ex=(-2, -15, 0), t=(.25, 1)); S.add(wt, 'tank_water', 'aqua', ex=(-2, -15, 0), t=(.25, 1))
def fish(m):
    b = Builder(); f = [(-.2, .012), (-.12, .05), (0, .062), (.1, .045), (.17, .0)]; 
    with b.at(Sc(1, .55, 1.1)): b.lathe(f, seg=7, mat=m)
    b.mesh([(-.18, 0, 0), (-.30, 0, .08), (-.27, 0, 0), (-.30, 0, -.08)], np.array([[0, 1, 2], [0, 2, 3], [2, 1, 0], [3, 2, 0]]), m); b.mesh([(-.06, 0, .06), (.05, 0, .065), (-.08, 0, .12)], np.array([[0, 1, 2], [2, 1, 0]]), m); return b
P_, A_, S_ = [], [], []
for i, c in enumerate(TK):
    n = 110; t = rng.uniform(0, 360, n); r = 1.2 + 2.6 * np.sqrt(rng.random(n)); P_.append(np.c_[c[0] + r * np.cos(np.radians(t)), c[1] + r * np.sin(np.radians(t)), rng.uniform(.7, TH - .65, n)]); A_.append(t + 90 + rng.uniform(-14, 14, n)); S_.append(rng.uniform(1.0, 1.7, n))
P_, A_, S_ = map(np.concatenate, (P_, A_, S_)); kf = rng.random(len(P_)) < .22
for m, q in (('D05_fish', ~kf), ('D05_koi', kf)): S.inst(fish(m), xf(P_[q], A_[q], S_[q]), m[4:], 'aqua', ex=(-2, -15, 0), t=(.25, 1))
# 生物濾床與微篩
b = Builder(); c = (13.2, 3.6)
b.box((2.6, 5., .3), (12.6, 3.2, 0), 'concrete', .04, True)
for y in (1.4, 5.0):
    vcyl(b, 1.1, .3, 3.6, (12.6, y), 'D05_fw', 28, .1); vcyl(b, 1.14, 1.0, 1.12, (12.6, y), 'accent', 28); vcyl(b, 1.14, 2.9, 3.02, (12.6, y), 'accent', 28); vcyl(b, .25, 3.6, 4.1, (12.6, y), 'D05_steel', 14); b.box((.5, .06, 1.1), (12.6, y - 1.1, 1.4), 'glass_dark', .02, True)
with b.at(T(10.6, -4.2, 1.15)): b.cyl(.75, -1.5, 1.5, 28, 'D05_steel', .05); [b.tube(.8, .7, x - .06, x + .06, seg=28, mat='accent_blue') for x in (-1.2, -.4, .4, 1.2)]; b.box((3.6, 1.9, .5), (0, 0, -1.1), 'D05_fw', .05, True); b.box((.5, .5, .5), (1.9, 0, -.2), 'accent', .05)
for x in (7.2, 8.4): vcyl(b, .28, .1, .8, (x, -4.8), 'accent_blue', 14, .03); vcyl(b, .2, .8, 1.15, (x, -4.8), 'frame_dark', 12); b.box((.8, .8, .12), (x, -4.8, 0), 'concrete', base=True)
for i, c in enumerate(TK): b.pipe([(c[0], c[1], .15), (c[0], -6.4, .15), (10, -6.4, .15), (10, -4.9, .6)], .13, 10, 'paint_grey', bend=.4) if i == 0 else b.pipe([(c[0], c[1] - 1, .15), (c[0], -6.4, .15)], .13, 10, 'paint_grey')
b.pipe([(12.1, -4.2, 1.2), (12.6, -4.2, 1.2), (12.6, .2, 1.2)], .12, 10, 'paint_blue', bend=.3); b.pipe([(12.6, 6.2, 3.), (12.6, 8.3, 3.), (12.6, 8.3, 4.6), (-20.6, 8.3, 4.6), (-20.6, 7.4, 4.6), (-20.6, 7.4, 5.6)], .13, 10, 'paint_green', bend=.35)
for c in TK: b.pipe([(c[0], 8.3, 4.6), (c[0], 5.2, 4.6), (c[0], 5.2, 3.2)], .09, 8, 'paint_blue', bend=.3)
S.add(b, 'biofilter', 'aqua', ex=(3, -9, 0), t=(.25, 1))

# ============================================================ L1 包裝線 + 養液調配站
z = Z[1]; b = Builder()
def conveyor(b, x0, x1, y, z, w=.8, h=.95):
    b.box((x1 - x0, w, .1), ((x0 + x1) / 2, y, z + h - .1), 'rubber', base=True); [b.box((x1 - x0, .07, .2), ((x0 + x1) / 2, y + s_ * (w / 2 + .04), z + h - .14), 'D05_steel', base=True) for s_ in (-1, 1)]
    for x in np.arange(x0 + .4, x1, 1.5): [b.box((.08, .08, h - .1), (x, y + s_ * w / 2, z), 'frame', base=True) for s_ in (-1, 1)]; b.box((.06, w, .06), (x, y, z + .3), 'frame', base=True)
conveyor(b, -10, 11.5, -5.4, z); conveyor(b, -10, 2, -1.2, z)
with b.at(T(-7.4, -5.4, z + .95)): b.box((2.8, 1.3, .9), mat='D05_steel', bevel=.06, base=True); b.box((2.2, 1.34, .4), (0, 0, .25), 'glass_dark', base=True); b.box((.3, .3, .5), (.6, 0, .9), 'accent_blue', .03, True)          # 洗滌
with b.at(T(-2.6, -5.4, z + .95)): b.box((1.8, 1.4, 1.0), mat='D05_fw', bevel=.06, base=True); b.box((1.2, .04, .5), (0, -.71, .3), 'D05_label', base=True); b.box((1.6, 1.1, .05), (0, 0, .02), 'light_white', base=True)      # 影像分級
with b.at(T(3.2, -5.4, z)):               # 裝箱並聯機械手
    for s_ in (-1, 1): [b.box((.1, .1, 2.7), (s_ * 1.0, u * .9, 0), 'D05_fw', base=True) for u in (-1, 1)]
    b.box((2.2, 2., .14), (0, 0, 2.7), 'D05_fw', .03, True); vcyl(b, .32, 2.35, 2.7, (0, 0), 'accent', 16); [b.pipe([(.3 * math.cos(q), .3 * math.sin(q), 2.4), (.75 * math.cos(q), .75 * math.sin(q), 2.05), (.08 * math.cos(q), .08 * math.sin(q), 1.35)], .03, 6, 'carbon') for q in (0, 2.09, 4.19)]; vcyl(b, .1, 1.2, 1.36, (0, 0), 'accent', 10)
b.box((2.4, 2.2, 2.6), (9.6, -5.4, z), 'D05_fw', .06, True); b.box((.05, 1.2, 1.1), (8.38, -5.4, z + .9), 'rubber', base=True); b.box((1.4, .04, .7), (9.6, -6.52, z + 1.5), 'D05_label', base=True)    # 封箱冷鏈門
S.add(b, 'packline', 'packing', **E(1, dy=-13, t=(.3, 1)))
cr = Builder(); cr.box((.62, .42, .04), mat='D05_crate', base=True); [cr.box((.62, .03, .26), (0, s_ * .2, 0), 'D05_crate', base=True) for s_ in (-1, 1)]; [cr.box((.03, .42, .26), (s_ * .3, 0, 0), 'D05_crate', base=True) for s_ in (-1, 1)]; cr.box((.56, .36, .14), (0, 0, .1), 'D05_lettuce', base=True)
CR = [(x, -5.4, z + .97) for x in (-5.2, -4.2, .0, 1.2, 2.2, 4.6, 5.7, 6.8)] + [(x, -1.2, z + .97) for x in np.arange(-9.4, 1.8, 1.05)] + [(x, y, z + .16 + .27 * j) for x in (5., 5.7, 6.4, 7.1) for y in (-1.6, -1.15) for j in range(6 if x < 7 else 3)] + [(x, y, z + .16 + .27 * j) for x in (9.2, 9.9, 10.6) for y in (0.2, .65) for j in range(5)]
S.inst(cr, xf(np.array(CR), rng.uniform(-4, 4, len(CR))), 'crates1', 'packing', **E(1, dy=-13, t=(.3, 1)))
b = Builder(); [b.box((2.9, 1.1, .14), (x, y, z), 'wood', base=True) for x, y in ((6.05, -1.38), (9.9, .42))]
b.box((8.4, 5.2, 3.3), (6.2, 6.6, z), 'D05_fw', .05, True); b.box((1.8, .08, 2.5), (4.6, 3.98, z), 'D05_steel', .02, True); b.box((1.8, .08, 2.5), (7.6, 3.98, z), 'D05_steel', .02, True); [b.box((.08, .12, 1.0), (x, 3.92, z + .8), 'accent_blue', base=True) for x in (5.3, 6.9)]; b.box((8.4, .06, .25), (6.2, 3.98, z + 2.8), 'accent_blue', base=True); [b.box((1.6, 1.6, .7), (x, 6.6, z + 3.3), 'tech', .04, True) for x in (4, 7.6)]     # 冷藏庫
S.add(b, 'coldroom', 'packing', **E(1, dy=-6, t=(.3, 1)))
# 養液調配站 (左側) + 全棟立管
b = Builder()
for i, (x, m) in enumerate(((-20.2, 'accent_blue'), (-18.2, 'paint_green'), (-16.2, 'paint_yellow'), (-14.2, 'paint_red'))):
    p = (x, -3.0); vcyl(b, .82, z + .35, z + 2.8, p, 'D05_fw', 26, .12); vcyl(b, .85, z + 2.1, z + 2.35, p, m, 26); vcyl(b, .22, z + 2.8, z + 3.2, p, 'frame_dark', 12, .02); [b.box((.1, .1, .4), (x + u * .55, -3 + v * .55, z), 'frame', base=True) for u in (-1, 1) for v in (-1, 1)]; b.box((.12, .04, 1.4), (x, -3.83, z + .8), 'glass_dark', base=True); b.pipe([(x, -2.9, z + .3), (x, -4.6, z + .3), (x, -4.6, z + .9)], .06, 8, m, bend=.2); vcyl(b, .14, z + .9, z + 1.25, (x, -4.6), 'accent', 10)
b.pipe([(-20.2, -4.6, z + 1.35), (-13.2, -4.6, z + 1.35), (-13.2, -6.2, z + 1.35)], .07, 8, 'D05_steel', bend=.2); b.box((2.2, .6, 1.9), (-13.2, -6.6, z), 'D05_fw', .05, True); b.box((1.8, .04, .9), (-13.2, -6.92, z + .8), 'D05_label', base=True)
vcyl(b, 1.3, z + .2, z + 3.1, (-18.6, 3.6), 'D05_steel', 30, .15); vcyl(b, 1.3, z + .2, z + 3.1, (-15.2, 3.6), 'D05_steel', 30, .15); b.pipe([(-18.6, 3.6, z + 3.1), (-18.6, 3.6, z + 3.6), (-15.2, 3.6, z + 3.6), (-15.2, 3.6, z + 3.1)], .08, 8, 'copper', bend=.2)
S.add(b, 'mixing', 'nutrient', **E(1, dy=-10, t=(.3, 1)))
RZ = [(-20.9, 7.4, 'paint_green', .13), (-20.5, 7.4, 'paint_blue', .13), (-20.1, 7.4, 'paint_grey', .15), (-19.6, 7.4, 'D05_steel', .09)]
for k in range(1, 6):         # 每層立管 + 支管
    b = Builder(); z0, z1 = Z[k], Z[k + 1]
    for x, y, m, r in RZ: vcyl(b, r, z0, z1 - .1, (x, y), m, 10); vcyl(b, r * 1.5, z0 + .5, z0 + .64, (x, y), 'frame', 10)
    b.box((1.7, .16, .1), (-20.3, 7.62, z0 + 2.2), 'frame'); b.box((1.7, .16, .1), (-20.3, 7.62, z0 + 1), 'frame')
    if k > 1:
        for y, m, dz in ((7.1, 'paint_green', 3.45), (6.8, 'paint_blue', 3.6)): b.pipe([(-20.9 if m == 'paint_green' else -20.5, 7.4, z0 + dz), (-20.9 if m == 'paint_green' else -20.5, y - .6, z0 + dz), (-20.9 if m == 'paint_green' else -20.5, -8.6, z0 + dz)], .07, 8, m)
        b.box((.12, .12, z1 - z0 - .4), (-21.2, -8.7, z0), 'D05_fw', base=True); b.box((.5, .3, .8), (-21.2, -8.9, z0 + 1), 'tech', .03, True); b.box((.36, .02, .3), (-21.2, -9.06, z0 + 1.35), 'light_green', base=True)
    S.add(b, f'riser{k}', 'nutrient', **E(k, dx=-6, t=(.3, 1)))

# ============================================================ 植物
def rosette(m, r=.17, h=.13, seg=6, layers=3):
    b = Builder()
    for l in range(layers):
        q = r * (1 - .27 * l); zz = h * (.25 + .38 * l); n = seg * 2; t = np.radians(np.arange(n) * 360 / n + l * 31); rr = np.where(np.arange(n) % 2, q, q * .62); V = np.vstack([[(0, 0, zz * .25)], np.c_[rr * np.cos(t), rr * np.sin(t), np.where(np.arange(n) % 2, zz + .01, zz * 1.25)]]); o = np.arange(n); b.mesh(V, np.stack([np.zeros(n, int), 1 + o, 1 + (o + 1) % n], 1), m, l == layers - 1)
    return b
def rack_mod(L=3., W=1.5, tiers=5, dz=.74):
    """3 m 長栽培架模組：立柱、栽培槽、LED 分開建成兩個 Builder"""
    b, g = Builder(), Builder()
    for x in (-L / 2 + .04, L / 2 - .04):
        for y in (-W / 2, W / 2): b.box((.07, .07, tiers * dz + .18), (x, y, 0), 'D05_fw', base=True)
    for i in range(tiers + 1):
        zz = .16 + i * dz
        if i < tiers: b.box((L, W - .06, .09), (0, 0, zz), 'D05_fw', base=True); [b.box((L, .03, .15), (0, s_ * (W / 2 - .03), zz), 'D05_steel', base=True) for s_ in (-1, 1)]; b.rod((-L / 2, W / 2 - .12, zz + .03), (L / 2, W / 2 - .12, zz + .03), .02, 5, 'paint_blue', caps=False)
        else: b.box((L, .08, .06), (0, -W / 2, zz), 'D05_fw', base=True); b.box((L, .08, .06), (0, W / 2, zz), 'D05_fw', base=True)
        if i: [b.box((L, .10, .04), (0, y, zz - .05), 'frame_dark', base=True) for y in (-.45, 0, .45)]; [g.box((L - .1, .07, .02), (0, y, zz - .07), 'D05_grow', base=True) for y in (-.45, 0, .45)]
    return b, g
LEAF = {2: [(-7.3, -19.6, 4), (-3.7, -19.6, 6), (0, -19.6, 9), (3.7, -19.6, 10), (7.3, -18.6, 10)], 3: [(-7.3, -10.6, 5), (-3.7, -19.6, 8), (0, -19.6, 10), (3.7, -19.6, 11), (7.3, -18.6, 10)]}
for k, rows in LEAF.items():
    M = np.concatenate([xf(np.c_[x0 + 1.5 + 3 * np.arange(n), np.full(n, y), np.full(n, Z[k])]) for y, x0, n in rows]); rk, gl = rack_mod(); S.inst(rk, M, f'rack{k}', 'leafy', **E(k, dy=-9, t=(.35, 1))); S.inst(gl, M, f'led{k}', 'lights', **E(k, dy=-9, dz=2.2, t=(.2, .9)))
    gx, gy = np.meshgrid((np.arange(8) + .5) * .37 - 1.48, (np.arange(4) + .5) * .35 - .7); g = np.c_[gx.ravel(), gy.ravel()]; PT = {'D05_lettuce': [], 'D05_romaine': [], 'D05_purple': []}
    for (y, x0, n) in rows:
        for i in range(n):
            for t in range(5):
                if y > 3 and t < 2: continue               # 被前排完全擋住的底層略過
                m = list(PT)[(i // 2 + t * 2 + int(y)) % 3 if (i + t) % 7 else 0]; age = .55 + .45 * ((i * 3 + t * 5 + k) % 6) / 5; PT[m].append(np.c_[g + rng.uniform(-.02, .02, g.shape) + (x0 + 1.5 + 3 * i, y), np.full(32, Z[k] + .27 + t * .74), np.full(32, age)])
    for m, L in PT.items():
        q = np.concatenate(L); S.inst(rosette(m, h=.2 if m == 'D05_romaine' else .13), xf(q[:, :3], rng.uniform(0, 360, len(q)), q[:, 3] * rng.uniform(.9, 1.15, len(q))), f'plant{k}_{m[4:]}', 'leafy', **E(k, dy=-9, t=(.35, 1)))
# ---- L4 草莓高架槽
k = 4; z = Z[4]; b = Builder(); g = Builder(); BR = [(-8.0, -19.5, -4), (-6.0, -19.5, -1), (-4.0, -19.5, 3), (-1.6, -19.5, 7), (.4, -19.5, 10.5), (2.4, -19.5, 10.5), (4.8, -19.5, 10.5), (6.8, -19.5, 10.5)]
def bead(b, r, p, m, sq=1.):
    with b.at(T(*p), UPX): b.lathe([(-r * sq, 0), (-r * .45 * sq, r * .92), (r * .5 * sq, r * .88), (r * sq, 0)], seg=6, mat=m, sharp=None)
def bush():
    b = Builder(); lf = rosette('D05_vine', .24, .16, 5, 3); b.merge(lf, T(0, 0, .02))
    for i in range(5): a = 60 * i + 20; bead(b, .038, (.21 * math.cos(rad(a)), .24 * math.sin(rad(a)), -.10 - .05 * (i % 2)), 'D05_berry', 1.3)
    for i in range(3): a = 120 * i + 70; bead(b, .03, (.15 * math.cos(rad(a)), .15 * math.sin(rad(a)), .2), 'D05_flower', .5)
    return b
BP = []
for y, x0, x1 in BR:
    b.mesh([(x0, y - .16, z + 1.35), (x1, y - .16, z + 1.35), (x1, y - .1, z + 1.12), (x0, y - .1, z + 1.12), (x0, y + .16, z + 1.35), (x1, y + .16, z + 1.35), (x1, y + .1, z + 1.12), (x0, y + .1, z + 1.12)], np.array([[3, 2, 1, 0], [4, 5, 6, 7], [7, 6, 2, 3], [0, 4, 7, 3], [1, 2, 6, 5]]), 'D05_fw'); b.box((x1 - x0, .28, .03), ((x0 + x1) / 2, y, z + 1.31), 'soil', base=True); b.rod((x0, y - .22, z + 1.2), (x1, y - .22, z + 1.2), .02, 6, 'paint_green')
    for x in np.arange(x0 + .5, x1, 2.6): [b.rod((x, y + s_ * .3, z), (x, y + s_ * .12, z + 1.14), .025, 6, 'D05_steel') for s_ in (-1, 1)]; b.rod((x, y, z + 2.6), (x, y, Z[5] - .5), .012, 4, 'frame', caps=False)
    b.box((x1 - x0, .16, .07), ((x0 + x1) / 2, y, z + 2.55), 'D05_fw', base=True); g.box((x1 - x0 - .2, .1, .02), ((x0 + x1) / 2, y, z + 2.53), 'light_warm' if False else 'D05_grow', base=True); BP.append(np.c_[np.arange(x0 + .2, x1 - .1, .36), np.full(len(np.arange(x0 + .2, x1 - .1, .36)), y), np.full(len(np.arange(x0 + .2, x1 - .1, .36)), z + 1.34)])
S.add(b, 'gutters', 'berries', **E(4, dy=-9, t=(.35, 1))); S.add(g, 'led4', 'lights', **E(4, dy=-9, dz=2.2, t=(.2, .9))); BP = np.concatenate(BP); S.inst(bush(), xf(BP, rng.uniform(0, 360, len(BP)), rng.uniform(.85, 1.15, len(BP))), 'strawberry', 'berries', **E(4, dy=-9, t=(.35, 1)))
# 蜂箱
b = Builder()
for x, y in ((-12, -9.0), (1.5, -5.2)): b.box((.5, .5, .5), (x, y, z), 'frame', base=True); b.box((.52, .44, .3), (x, y, z + .5), 'paint_yellow', .02, True); b.box((.58, .5, .06), (x, y, z + .8), 'D05_fw', .01, True); b.box((.2, .02, .03), (x, y - .23, z + .55), 'paint_dark', base=True)
S.add(b, 'hives', 'berries', **E(4, dy=-9, t=(.35, 1)))
# ---- L5 番茄 / 小黃瓜藤架
k = 5; z = Z[5]; VR = [(-7.6, -19, -7), (-4.4, -19, 1), (-1.2, -19, 6), (2.0, -19, 11), (5.2, -19, 11), (8.2, -19, 11)]; b = Builder(); g = Builder(); VP = []
def vine(m, seed):
    b = Builder(); r = np.random.default_rng(seed); pts = [(.05 * math.sin(i * 1.3), .05 * math.cos(i * 1.7), i * .38) for i in range(10)]; b.pipe(pts, .018, 5, 'D05_vine')
    for i in range(20): h = .35 + i * .165; a = i * 137.5; L = .34 * (1 - .4 * abs(h - 1.6) / 2); c, s = math.cos(rad(a)), math.sin(rad(a)); V = np.array([(0, 0, h), (c * L * .5 - s * .13, s * L * .5 + c * .13, h + .07), (c * L, s * L, h - .10), (c * L * .5 + s * .13, s * L * .5 - c * .13, h + .07), (c * L * .55, s * L * .55, h - .02)]); b.mesh(V, np.array([[0, 3, 1], [1, 3, 2], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]), 'D05_vine')
    for i in range(6):
        h = .65 + i * .45; a = r.uniform(0, 360)
        for j in range(4): bead(b, .06 * (1.1 - .1 * i), (.15 * math.cos(rad(a)) + r.uniform(-.05, .05), .15 * math.sin(rad(a)) + r.uniform(-.05, .05), h - j * .07), m if i < 4 else 'D05_vine')
    return b
for i, (y, x0, x1) in enumerate(VR):
    b.box((x1 - x0, .32, .16), ((x0 + x1) / 2, y, z + .42), 'D05_fw', .02, True); b.box((x1 - x0, .24, .06), ((x0 + x1) / 2, y, z + .56), 'soil', base=True); b.rod((x0, y - .24, z + .5), (x1, y - .24, z + .5), .025, 6, 'paint_green'); b.rod((x0, y, z + 4.5), (x1, y, z + 4.5), .025, 6, 'D05_steel')
    for x in np.arange(x0 + .6, x1, 2.4): b.box((.1, .5, .42), (x, y, z), 'frame', base=True); b.rod((x, y, z + 4.5), (x, y, Z[6] - .5), .015, 4, 'frame', caps=False)
    [b.rod((x0, y + s_ * .55, z + .06), (x1, y + s_ * .55, z + .06), .03, 6, 'D05_steel') for s_ in (-1, 1)]; xs = np.arange(x0 + .3, x1 - .1, .52); VP.append(np.c_[xs, np.full(len(xs), y), np.full(len(xs), z + .6), np.full(len(xs), i % 2)])
    for zz in (4.62,): b.box((x1 - x0, .2, .08), ((x0 + x1) / 2, y + 1.1, z + zz), 'D05_fw', base=True); g.box((x1 - x0 - .2, .14, .02), ((x0 + x1) / 2, y + 1.1, z + zz - .02), 'light_warm', base=True)
S.add(b, 'vine_frame', 'vines', **E(5, dy=-9, t=(.35, 1))); S.add(g, 'led5', 'lights', **E(5, dy=-9, dz=2.2, t=(.2, .9))); VP = np.concatenate(VP)
for i, m in enumerate(('D05_tomato', 'D05_tomatoy')): q = VP[VP[:, 3] == i]; S.inst(vine(m, 4 + i), xf(q[:, :3], rng.uniform(0, 360, len(q)), rng.uniform(.95, 1.08, len(q))), f'vine{i}', 'vines', **E(5, dy=-9, t=(.35, 1)))

# ============================================================ 機器人
def harvester(b, p, rot=0, reach=1.0, h=2.6):
    with b.at(T(*p), R('z', rot)):
        b.box((1.5, .85, .32), (0, 0, .12), 'D05_fw', .07, True); b.box((1.3, .87, .06), (0, 0, .2), 'accent', base=True); [b.box((.34, .16, .26), (x, y, 0), 'rubber', .05, True) for x in (-.5, .5) for y in (-.36, .36)]; b.box((.16, .22, h), (-.35, 0, .44), 'D05_steel', .02, True); b.box((.3, .34, .34), (-.35, 0, h * .62), 'accent', .04, True); zz = h * .62 + .17
        b.pipe([(-.2, .1, zz), (.15, .35, zz + .22), (.15, .35 + reach * .6, zz + .05), (.1, .35 + reach, zz - .08)], .055, 8, 'D05_fw'); b.sphere(.09, (.15, .35, zz + .22), 10, 'accent'); b.sphere(.08, (.15, .35 + reach * .6, zz + .05), 10, 'accent'); [b.rod((.1 + d, .35 + reach, zz - .08), (.1 + d * 1.6, .48 + reach, zz - .1), .015, 5, 'paint_dark') for d in (-.05, .05)]
        b.box((.6, .5, .26), (.38, 0, .44), 'D05_crate', .02, True); b.box((.52, .42, .1), (.38, 0, .66), 'D05_lettuce', .03, True); vcyl(b, .09, .44 + h, .54 + h, (-.35, 0), 'light_blue', 10); b.box((.12, .3, .1), (-.35, 0, h + .3), 'tech_dark', .02, True)
b = Builder(); harvester(b, (-4.8, -6.1, Z[2]), 0, 1.0); harvester(b, (2.2, -2.6, Z[2]), 0, 1.0); S.add(b, 'robot2', 'robots', **E(2, dy=-16, t=(.45, 1)))
b = Builder(); harvester(b, (-13.6, -5.9, Z[3]), 180, 1.); harvester(b, (7.0, -2.4, Z[3]), 0, 1.); S.add(b, 'robot3', 'robots', **E(3, dy=-16, t=(.45, 1)))
b = Builder(); harvester(b, (-4.6, -6.6, Z[5]), 0, .8, 3.4); harvester(b, (4.3, -2.9, Z[5]), 0, .8, 3.4); S.add(b, 'robot5', 'robots', **E(5, dy=-16, t=(.45, 1)))
def drone(b, p):
    with b.at(T(*p)): b.sphere(.09, (0, 0, 0), 10, 'paint_yellow', squash=1.4); b.box((.42, .03, .02), mat='carbon'); b.box((.03, .42, .02), mat='carbon'); [vcyl(b, .1, .02, .035, (x, y), 'glass_frost', 12) for x, y in ((.21, 0), (-.21, 0), (0, .21), (0, -.21))]; b.sphere(.02, (0, -.09, -.03), 6, 'light_blue')
b = Builder(); [drone(b, (x, y, Z[4] + h)) for x, y, h in ((-9.2, -7, 2.05), (-2.2, -5, 2.2), (.8, -7.4, 1.9), (4.6, -2.7, 2.1), (8.2, -.6, 2.2), (-15, -5, 2.))]
def agv(b, p, rot=0, n=4):
    with b.at(T(*p), R('z', rot)): b.box((1.3, .85, .24), (0, 0, .06), 'paint_yellow', .06, True); b.box((1.32, .5, .05), (0, 0, .14), 'light_blue', base=True); [b.box((.62, .42, .24), (x, 0, .31 + .26 * j), 'D05_crate', .02, True) for x in (-.32, .32) for j in range(n)]
S.add(b, 'drones', 'robots', **E(4, dy=-16, t=(.45, 1))); b = Builder(); agv(b, (12.6, -2.8, Z[1]), 90); agv(b, (3.8, 1.2, Z[1]), 0, 2); S.add(b, 'agv', 'robots', **E(1, dy=-16, t=(.45, 1)))

# ============================================================ 升降倉儲豎井
b = Builder(); lx, ly = 18., 4.9
for x in (15.4, 20.6):
    for y in (1.4, 8.4): b.box((.26, .26, Z[6] + 2.8), (x, y, 0), 'accent', .03, True)
for zz in np.arange(2.1, Z[6] + 2.6, 2.15): [b.box((5.2, .12, .14), (lx, y, zz), 'frame') for y in (1.4, 8.4)]; [b.box((.12, 7., .14), (x, ly, zz), 'frame') for x in (15.4, 20.6)]
for i, zz in enumerate(np.arange(0, Z[6], 4.3)): b.rod((15.4, 8.4, zz), (20.6, 8.4, zz + 4.3), .05, 6, 'frame') if i % 2 else b.rod((20.6, 8.4, zz), (15.4, 8.4, zz + 4.3), .05, 6, 'frame')
for x in (17.1, 18.9): b.box((.14, .2, Z[6] + 2.4), (x, 7.9, 0), 'D05_steel', base=True)
b.box((3., 1.4, .9), (lx, 7.2, Z[6] + 2.5), 'tech', .06, True); b.box((5.6, 7.4, .16), (lx, ly, Z[6] + 2.4), 'D05_fw', .03, True); [b.rod((x, 7.4, 2), (x, 7.4, Z[6] + 2.5), .02, 5, 'frame_dark', caps=False) for x in (17.6, 18.4)]
for zz in (1.2, Z[2] + .1, Z[4] + 1.6):
    b.box((4.4, 4.6, .16), (lx, 5., zz), 'D05_steel', .02, True); b.box((4.4, .1, .3), (lx, 2.7, zz), 'caution', base=True); b.box((2.4, .5, 1.6), (lx, 7.6, zz), 'accent', .05, True)
S.add(b, 'lift', 'lift', ex=(14, 0, 8), t=(.2, .9)); CR = [(lx + u, 4 + v, zz + .16 + .27 * j) for zz in (1.2, Z[2] + .1, Z[4] + 1.6) for u in (-1.5, -.8, -.1, .6, 1.3) for v in (0, .5, 1.6, 2.1) for j in range(4)]; S.inst(cr, xf(np.array(CR), 0), 'lift_crates', 'lift', ex=(14, 0, 8), t=(.2, .9))

# ============================================================ 空調、CO2
for k in range(1, 6):
    b = Builder(); z0, z1 = Z[k], Z[k + 1]; y = 9.0
    with b.at(T(0, y, z1 - 1.0)): b.cyl(.38, -19, 13.6, 18, 'D05_steel'); [b.tube(.42, .37, x - .04, x + .04, seg=18, mat='frame') for x in np.arange(-18, 13, 2.2)]
    for x in np.arange(-16, 12, 5.5): b.pipe([(x, y, z1 - 1.0), (x, y - 1.5, z1 - 1.0), (x, -6, z1 - 1.0)], .16, 10, 'fabric_white', bend=.2)
    b.box((1.5, 1.4, z1 - z0 - .4), (14.2, 8.9, z0), 'D05_fw', .04, True); b.greeble_plane(.1, .1, 1); [b.box((1.2, .04, .5), (14.2, 8.18, z0 + .8 + i * .7), 'tech_dark', base=True) for i in range(3)]
    S.add(b, f'duct{k}', 'hvac', **E(k, dy=7, dz=1.5, t=(.15, .9)))
b = Builder(); p = (-25.2, 4.5)                    # CO2 儲槽
b.box((4.2, 4.6, .3), (-24.6, 4.5, -.45), 'concrete', .05, True) if False else None
S.MATS['D05_x'] = S.MATS['D05_fw']
b.box((5.4, 6.4, .5), (25.6, 8.4, -.5), 'concrete', .06, True)
for y in (7., 10.): vcyl(b, 1.15, .6, 7.2, (25.6, y), 'D05_fw', 30, .5); vcyl(b, 1.18, 5.4, 5.9, (25.6, y), 'paint_green', 30); [b.rod((25.6 + .8 * u, y + .8 * v, 0), (25.6 + .75 * u, y + .75 * v, 1.2), .09, 8, 'frame') for u in (-1, 1) for v in (-1, 1)]; b.pipe([(25.6, y, .7), (25.6, y, .25), (23, y, .25), (23, y, 3), (22, y, 3)], .08, 8, 'copper', bend=.2)
S.add(b, 'co2', 'hvac', ex=(10, 6, 0), t=(.15, .9))

# ============================================================ 屋頂育苗溫室與水塔
z = Z[6]; b = Builder(); g = Builder(); pl = Builder()
def house(b, x0, x1, y0, y1, z, h, rf, nx):
    ym = (y0 + y1) / 2; b.box((x1 - x0, .04, h), ((x0 + x1) / 2, y0, z), 'glass', base=True); b.box((x1 - x0, .04, h), ((x0 + x1) / 2, y1, z), 'glass', base=True); L = math.hypot(ym - y0, rf)
    for s_, yy in ((1, y0), (-1, y1)): V = [(x0, yy, z + h), (x1, yy, z + h), (x1, ym, z + h + rf), (x0, ym, z + h + rf)]; b.mesh(V, np.array([[0, 1, 2, 3]] if s_ > 0 else [[3, 2, 1, 0]]), 'glass')
    for i in range(nx + 1): x = x0 + (x1 - x0) * i / nx; b.pipe([(x, y0, z), (x, y0, z + h), (x, ym, z + h + rf), (x, y1, z + h), (x, y1, z)], .045, 6, 'D05_fw')
    for y, zz in ((y0, h), (y1, h), (ym, h + rf), (y0, .5), (y1, .5)): b.beam((x0, y, z + zz), (x1, y, z + zz), .09, .09, 'D05_fw')
house(b, -20.5, -7, -8.6, -1.2, z, 2.4, 1.5, 7); house(b, -20.5, -7, .2, 7.6, z, 2.4, 1.5, 7); SP = []
for y0 in (-8.6, .2):
    for j in range(4): y = y0 + .95 + j * 1.83; b.box((12.4, 1.2, .08), (-13.75, y, z + .85), 'D05_steel', base=True); [b.box((.07, 1., .85), (x, y, z), 'frame', base=True) for x in np.arange(-19.4, -8, 2.8)]; gx, gy = np.meshgrid(np.arange(-19.7, -7.8, .3), (-.42, -.14, .14, .42)); SP.append(np.c_[gx.ravel(), gy.ravel() + y, np.full(gx.size, z + .95)])
SP = np.concatenate(SP); S.inst(rosette('D05_lettuce', .1, .1, 5, 2), xf(SP, rng.uniform(0, 360, len(SP)), rng.uniform(.7, 1.15, len(SP))), 'seedlings', 'nursery', **E(6, t=(.1, 1)))
for x in (-2.6, 1.6): vcyl(b, 1.6, z + .5, z + 4., (x, 3.6), 'wood', 30, .06); vcyl(b, 1.65, z + 4., z + 4.7, (x, 3.6), 'D05_fw', 30, 0, .15); [vcyl(b, 1.63, z + h, z + h + .08, (x, 3.6), 'frame_dark', 30) for h in (1., 2.2, 3.4)]; [b.box((.2, .2, .5), (x + u, 3.6 + v, z), 'frame', base=True) for u in (-1, 1) for v in (-1, 1)]
b.pipe([(-2.6, 3.6, z + .8), (-2.6, .8, z + .8), (1.6, .8, z + .8), (1.6, 3.6, z + .8)], .1, 8, 'paint_blue', bend=.3)
for x in (7, 11): b.box((3., 3.2, 1.6), (x, 5.4, z), 'D05_fw', .08, True); vtube(b, 1.1, .95, z + 1.6, z + 2., (x, 5.4), 'frame_dark', seg=28); [b.box((1.9, .16, .06), (x, 5.4, z + 1.8), 'frame', base=True) if q == 0 else b.box((.16, 1.9, .06), (x, 5.4, z + 1.8), 'frame', base=True) for q in (0, 1)]; [b.box((.04, 2.4, .1), (x - 1.52, 5.4, z + .3 + i * .22), 'tech_dark', base=True) for i in range(5)]
for x in np.arange(-4, 13, 4.2):       # 屋頂花圃 (授粉昆蟲棲地)
    b.box((3.4, 1.8, .5), (x, -7.8, z), 'wood', .04, True); b.box((3.2, 1.6, .06), (x, -7.8, z + .48), 'soil', base=True); q = np.c_[x + rng.uniform(-1.5, 1.5, 46), -7.8 + rng.uniform(-.7, .7, 46), np.full(46, z + .5)]
    for i, m in enumerate(('D05_vine', 'D05_flower', 'D05_tomatoy', 'D05_purple')): [b.sphere((.17, .07, .07, .08)[i], v + (0, 0, (.1, .32, .28, .3)[i]), 6, m, squash=.8) for v in q[i::4]]
b.box((2.2, .06, 1.1), (4, -3.35, z + .9), 'paint_green', base=True); [b.box((.08, .08, 2.0), (4 + u, -3.35, z), 'frame', base=True) for u in (-1.05, 1.05)]; b.box((2.4, .5, .12), (4., -2.9, z + .45), 'wood', .02, True); b.box((2.4, .5, .12), (8., -2.9, z + .45), 'wood', .02, True); [b.box((.1, .45, .45), (x, -2.9, z), 'frame', base=True) for x in (3, 5, 7, 9)]
S.add(b, 'nursery', 'nursery', **E(6, t=(.1, 1)))

# ============================================================ 樓層標示牌 + 各層整備區
STG = []
for k in (2, 3, 4, 5):
    z = Z[k]; b = Builder()
    b.box((2.6, .9, .06), (13.4, -7.6, z + .86), 'D05_steel', base=True); [b.box((.07, .07, .86), (13.4 + u, -7.6 + v, z), 'frame', base=True) for u in (-1.2, 1.2) for v in (-.36, .36)]; b.box((2.5, .8, .04), (13.4, -7.6, z + .3), 'D05_steel', base=True); b.box((.7, .05, .45), (12.9, -7.35, z + 1.05), 'D05_label', base=True); b.box((.5, .4, .3), (14.1, -7.6, z + .92), 'accent', .04, True); STG += [(13.4 + u, -7.6, z + .36) for u in (-.8, 0, .8)]
    b.box((1.5, 1.1, .12), (13.2, -3.6, z), 'wood', base=True); STG += [(13.2 + u, -3.6 + v, z + .13 + .27 * j) for u in (-.35, .35) for v in (-.26, .26) for j in range(3 + (k + int(u > 0)) % 3)]
    b.box((1.1, .8, 1.9), (13.3, .4, z), 'D05_fw', .05, True); b.box((.7, .03, .5), (13.3, -.02, z + 1.15), 'D05_label', base=True); b.box((1.12, .82, .12), (13.3, .4, z + .2), 'accent_blue', base=True)
    S.add(b, f'stage{k}', 'packing', **E(k, dy=-11, t=(.35, 1)))
    q = np.array(STG); S.inst(cr, xf(q, rng.uniform(-3, 3, len(q))), f'stage_crates{k}', 'packing', **E(k, dy=-11, t=(.35, 1))); STG = []

# ============================================================ 戶外：送貨車、樹
b = Builder()
with b.at(T(26, -5.6, -.27), R('z', 90)):
    b.box((6.2, 2.3, 2.5), (-.9, 0, .75), 'D05_fw', .12, True); b.box((6.22, 2.32, .3), (-.9, 0, 1.0), 'paint_green', base=True); b.box((1.7, 2.2, 1.9), (3.2, 0, .55), 'paint_green', .25, True); b.box((.9, 2.0, .8), (3.68, 0, 1.45), 'glass_dark', .1, True); [vcyl_ for vcyl_ in ()]; b.box((8, 1.9, .25), (0, 0, .5), 'frame_dark', base=True)
    for x in (-3, -1.9, 3.1): [(b.at(T(x, s_ * 1.0, .48), R('z', 90)).__enter__(), b.cyl(.48, -.16, .16, 20, 'rubber', .05), b.cyl(.25, -.17, .17, 14, 'D05_steel')) if False else None for s_ in (-1, 1)]
    for x in (-3, -1.9, 3.1):
        for s_ in (-1, 1):
            with b.at(T(x, s_ * 1.0, .48), R('z', 90)): b.cyl(.48, -.17, .17, 20, 'rubber', .05); b.cyl(.25, -.18, .18, 14, 'D05_steel')
    b.box((.05, .5, .15), (4.06, .7, .9), 'light_white', base=True); b.box((.05, .5, .15), (4.06, -.7, .9), 'light_white', base=True)
S.add(b, 'truck', 'packing', ex=(10, -6, 0), t=(.2, .9))
b = Builder(); r = np.random.default_rng(8)
for x in np.arange(-20, 14, 5.5):
    p = np.array([x + r.uniform(-.4, .4), -13., -.45]); hh = r.uniform(.55, .8)
    b.pipe([p, p + (.05, 0, .8 * hh)], .05, 6, 'wood_dark'); [b.sphere(r.uniform(.34, .52) * hh, p + (r.uniform(-.3, .3), r.uniform(-.25, .25), .8 * hh + r.uniform(.0, .5)), 9, 'D05_vine', squash=.8) for _ in range(5)]
S.add(b, 'shrubs', 'frame', ex=(0, 0, -5), t=(0, .8))

# ============================================================ 人員
def crew(name, k, L, dy=-13):
    b = Builder(); [S.person(b, (x, y, Z[k] if zz is None else zz), rot, pose, top, bot, h) for x, y, rot, pose, top, bot, h, zz in L]; S.add(b, name, 'crew', **E(k, dy=dy, t=(.4, 1)))
crew('crew0', 0, [(-10.6, -4.4, 200, 'work', 'fabric_blue', 'fabric_grey', 1.72, 0), (.2, -5.6, 30, 'stand', 'fabric_warm', 'fabric_blue', 1.65, 0), (8.6, -7.4, 160, 'walk', 'fabric_green', 'fabric_grey', 1.78, 0)], -15)
crew('crew1', 1, [(-5., -6.5, 0, 'work', 'fabric_white', 'fabric_blue', 1.66, None), (-.6, -6.5, 0, 'work', 'fabric_white', 'fabric_blue', 1.75, None), (6, -6.6, 0, 'work', 'fabric_white', 'fabric_grey', 1.6, None), (-12, -7.9, 0, 'stand', 'fabric_warm', 'fabric_grey', 1.8, None), (1., .1, 180, 'work', 'fabric_white', 'fabric_blue', 1.7, None)])
crew('crew2', 2, [(2.6, -7.6, 150, 'walk', 'fabric_green', 'fabric_grey', 1.7, None), (-6.6, -5.4, 180, 'work', 'fabric_white', 'fabric_blue', 1.64, None)])
crew('crew3', 3, [(-16.4, -7.2, 10, 'stand', 'fabric_warm', 'fabric_blue', 1.74, None), (9.5, -5.6, 90, 'walk', 'fabric_green', 'fabric_grey', 1.7, None)])
crew('crew4', 4, [(-1.6, -7.0, 180, 'work', 'fabric_warm', 'fabric_grey', 1.68, None), (6.4, -3.0, 0, 'work', 'fabric_green', 'fabric_blue', 1.72, None)])
crew('crew5', 5, [(-9.5, -6., 180, 'work', 'fabric_white', 'fabric_blue', 1.7, None), (8.4, -1.8, 120, 'stand', 'fabric_warm', 'fabric_grey', 1.77, None)])
crew('crew6', 6, [(4.4, -2.9, 0, 'sit', 'fabric_warm', 'fabric_blue', 1.7, None), (3.6, -2.95, 10, 'sit', 'fabric_green', 'fabric_grey', 1.66, None), (-.5, -5.6, 200, 'stand', 'fabric_blue', 'fabric_grey', 1.75, None)], 0)

# ============================================================ 燈光與視角
S.light((-9, -15.5, 5), '#e2f2ff', .85, 20); S.light((6, -16, 13.5), '#fff0dc', 1., 22); S.light((-12, -15.5, 18.5), '#ffd3ea', 1., 22); S.light((0, -15.5, 27.5), '#fff0d6', 1.05, 22)
S.view('hero', target=(2, 0, 15.6), dist=112, az=-70, el=13)
S.view('ex', target=(3, -2, 31.5), dist=212, az=-66, el=12, explode=1)
S.view('close', target=(-3, -5, Z[2] + 2.), dist=20, az=-72, el=10)
S.view('aqua', target=(-4, -2, 2.6), dist=30, az=-76, el=12)
S.view('top', target=(-3, -4, Z[5] + 2.5), dist=30, az=-70, el=16)
S.view('pack', target=(-1, -4, Z[1] + 1.6), dist=26, az=-76, el=14)
