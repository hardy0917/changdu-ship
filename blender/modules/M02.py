"""M02 觀測通訊段：中軸塔 + 環形平台 + 桁架臂，臂端長滿天線與望遠鏡。
四具對地球主天線放在上下左右 (a=0/90/180/-90)，剛好從後方散熱翼的 X 形空隙看出去。"""
import numpy as np, math
import shiplib as S
from shiplib import *
R_ = S.R; g = np.random.default_rng(22)
S.MATS['M02_white'] = dict(color='#e4e5e1', rough=.85, metal=.1, tex='hull', tile=18)
S.MATS['M02_mirror'] = dict(color='#f0c968', rough=.24, metal=.85, tex=None, tile=4, emissive='#e8b24a', estr=.16)
S.MATS['M02_deck'] = dict(color='#aeb3b5', rough=1., metal=.25, tex='hull', tile=12)
S.MATS['M02_tr'] = dict(color='#6d7a80', rough=1., metal=.35, tex='hex', tile=3.2)
SEC = ((KEEP, 'k', False), (CUT, 'c', True))
def inA(a, A): return ((np.asarray(a) - A[0]) % 360) < (A[1] - A[0])
def pc(a, r, x=0.): return np.array([x, r * math.sin(rad(a)), r * math.cos(rad(a))])
def split(b, name, part, extm, **k):
    """依材質拆成 ext (遠看) 與 int (細節)"""
    V = np.concatenate(b.V)
    for tag, test in (('', lambda n: n in extm), ('_d', lambda n: n not in extm)):
        q = Builder()
        for f, mi, sm in b.F:
            if not test(b.names[mi]): continue
            u, iv = np.unique(f, return_inverse=True); q.mesh(V[u], iv.reshape(f.shape), b.names[mi], sm)
        if q.V: S.add(q, name + tag, part, ext=(tag == ''), **k)
UP = R_('y', -90)                                                          # 讓 cyl/lathe/dish 的軸變成局部 +Z


# ------------------------------------------------------------------ 中軸塔：外殼
TX0, TX1, TR = -12.2, 11.2, 6.4
for A, k, c in SEC:
    b = Builder(); b.tube(TR, TR - .3, TX0, TX1, A, 72, 'hull_dark')
    b.panels(TR, TX0 + .2, -5.4, A, nx=4, na=int((A[1] - A[0]) / 15), gap=.10, t=.14, mats=('M02_white', 'M02_white', 'hull_grey'), seed=3)
    b.panels(TR, 3.2, TX1 - .2, A, nx=4, na=int((A[1] - A[0]) / 15), gap=.10, t=.14, mats=('M02_white', 'hull_grey'), seed=4)
    for i in range(5): b.tube(TR + .10, TR - .02, -4.95 + i * 1.6, -3.55 + i * 1.6, A, 72, 'shipwin' if i % 2 == 0 else 'M02_white', .04)
    for x in (TX0 + .1, -5.2, 3.0, TX1 - .1): b.ring_frame(TR + .55, .55, .75, x, A, 72, 'frame_white')
    for x in (-8.9, 7.0): b.tube(TR + .28, TR, x - .12, x + .12, A, 72, 'accent')
    b.greeble(TR + .12, -11.5, -6, A, int((A[1] - A[0]) / 6), (.25, .9), (.1, .35), ('tech', 'tech_dark'), 5); b.greeble(TR + .12, 3.8, 10.6, A, int((A[1] - A[0]) / 6), (.25, .9), (.1, .35), ('tech', 'tech_dark'), 6)
    ex_ = (0, 9, -7) if k == 'k' else (0, -14, 11); split(b, f'tower_{k}', 'tower', ('hull_dark', 'M02_white', 'shipwin'), ex=ex_, t=(.35, .85), cut=c)
b = Builder()                                                              # 隔艙端板
for x in (TX0, -5.2, 3.0, TX1): b.tube(TR - .32, 3.5, x - .12, x + .12, seg=64, mat='hull_grey'); b.torus(5.0, .08, x, seg=48, tube=6, mat='accent')
S.add(b, 'bulkheads', 'tower')

# 塔內：資料處理艙
rk = Builder(); rk.box((.62, .34, 1.7), (0, 0, 0), 'tech_dark', 0, True); rk.box((.54, .36, 1.5), (0, 0, .1), 'data', 0, True)
S.inst(rk, polar(np.tile(np.arange(30) * 12 + 6, 6), 4.15, np.repeat(-11.4 + np.arange(6) * 1.08, 30)), 'racks', 'data', ex=(-17, 0, 0), t=(.55, 1))
b = Builder(); b.tube(4.1, 3.95, -12, -5.4, seg=48, mat='hull_dark'); b.tube(4.16, 4.08, -12, -5.4, seg=48, mat='tech')
for i in range(6):
    x = -11.95 + i * 1.08; b.torus(6.0, .07, x + .02, seg=60, tube=6, mat='copper'); b.torus(4.3, .05, x, seg=48, tube=5, mat='light_blue')
    for a in range(0, 360, 30): b.beam(pc(a, 4.1, x), pc(a, 6.05, x), .07, .07, 'frame')
for a in range(0, 360, 45): b.rod(pc(a, 6.0, -12), pc(a, 6.0, -5.4), .09, 8, 'steel')
S.add(b, 'data_core', 'data', ex=(-17, 0, 0), t=(.55, 1))
# 塔內：值班研究站的同心樓板與房間
for A, k, c in SEC:
    b = Builder()
    end = {4.0: 2.8, 4.75: 2.8 if k == 'k' else .3, 5.5: 2.8 if k == 'k' else -2.3}                    # 切口這側做成階梯，三層樓都看得到
    for r in (4.0, 4.75, 5.5): b.tube(r, r - .07, -4.95, end[r], A, 72, 'concrete' if r < 5 else 'floor')
    for a in np.arange(24) * 15 + 10:
        if inA(a + 7.5, A):
            for x0, x1 in ((-4.9, -2.45), (-1.9, .2), (.7, 2.7)):
                for r, h in ((4.0, .66), (4.75, .66), (5.5, .6)):
                    if g.random() < .16 or x1 > end[r]: continue
                    m = polar(a, r, (x0 + x1) / 2); b.boxes(np.array([m]), (x1 - x0, .06, h), 'paint_white')
                    if g.random() < .7: b.boxes(np.array([polar(a + 7, r + h - .06, (x0 + x1) / 2)]), (.9, .12, .04), 'light_warm' if g.random() < .75 else 'light_white')
                    for q in range(2): b.boxes(np.array([polar(a + g.uniform(3, 12), r, g.uniform(x0 + .3, x1 - .3))]), (g.uniform(.2, .6), g.uniform(.15, .4), g.uniform(.08, .3)), ('paint_blue', 'wood', 'paint_grey', 'fabric_warm', 'screen', 'leaf')[g.integers(6)])
    S.add(b, f'rooms_{k}', 'station', cut=False, ex=(0, 0, 0))
# 塔內：低溫冷卻
b = Builder(); b.tube(4.0, 3.85, 3.2, 11, seg=48, mat='hull_dark')
for i in range(10):
    a = i * 36 + 18
    for x in (4.6, 9.2):
        with b.at(polar(a, 5.15, x)): b.sphere(.82, seg=24, mat='foil_gold' if i % 2 else 'foil_silver'); b.torus(.84, .05, 0, seg=24, tube=6, mat='frame_dark'); b.box((1.2, .3, .3), (0, 0, -.8), 'frame')
    with b.at(polar(a + 18, 5.0, 6.9)): b.cyl(.42, -1.0, 1.0, 16, 'steel', .08); b.box((.6, .7, .7), (0, 0, .5), 'tech', .06); b.box((.14, .14, .1), (.0, 0, .9), 'light_blue')
    b.pipe([pc(a, 5.15, 5.3), pc(a, 5.3, 6.1), pc(a + 12, 5.4, 6.5), pc(a + 18, 5.4, 7.0)], .11, 8, 'copper'); b.pipe([pc(a, 5.15, 8.4), pc(a, 4.6, 7.8), pc(a + 18, 4.6, 7.6)], .10, 8, 'frame_white')
for r, m in ((5.95, 'copper'), (4.35, 'steel')): b.torus(r, .13, 6.0, seg=64, tube=8, mat=m); b.torus(r, .13, 7.9, seg=64, tube=8, mat=m)
S.add(b, 'cryo_in', 'cryo', ex=(20, 0, 0), t=(.55, 1))
b = Builder()                                                              # 冷凍機散熱鰭片：塔外前端
for i in range(12):
    a = i * 30 + 15
    if any(abs(((a - q + 180) % 360) - 180) < 12 for q in (-62, 58, 178)): continue
    with b.at(polar(a, 7.0, 7.2)): b.box((5.4, .12, 3.6), (0, 0, .2), 'radiator_cold', .03, True); b.beam((-2.8, 0, 0), (-2.8, 0, 4.0), .2, .2, 'frame'); b.beam((2.8, 0, 0), (2.8, 0, 4.0), .2, .2, 'frame'); b.beam((-2.8, 0, 3.9), (2.8, 0, 3.9), .2, .2, 'frame'); b.rod((-2.6, .14, .3), (2.6, .14, .3), .1, 8, 'copper')
split(b, 'cryo_fins', 'cryo', (), ex=(20, 0, 0), t=(.4, .9))

# ------------------------------------------------------------------ 環形平台與桁架臂
b = Builder(); PLT = ((-7.6, 13.0, 16.2, 48), (1.0, 13.6, 18.4, 60), (9.0, 11.6, 14.4, 48))
for x, r0, r1, n in PLT:
    b.tube(r1, r0, x - .14, x + .14, seg=96, mat='M02_deck'); b.tube(r1 + .22, r1 - .06, x - .55, x + .55, seg=96, mat='frame_white', bevel=.06); b.tube(r0 + .06, r0 - .2, x - .45, x + .45, seg=96, mat='frame_white')
    for i in range(n):
        a = 360 / n * i; b.beam(pc(a, r0, x - .3), pc(a, r1, x - .3), .16, .28, 'frame_white')
        if i % 3 == 0: b.boxes(np.array([polar(a, r1 + .2, x)]), (.22, .22, .16), 'light_warm')
    for i in range(8):
        a = 45 * i + 22.5; b.truss(pc(a, TR + .2, x), pc(a, r0, x), .95, r=.075, mat='frame_white'); 
    b.torus(r1 - .7, .07, x + .34, seg=96, tube=6, mat='steel'); b.torus(r1 - 1.3, .07, x + .34, seg=96, tube=6, mat='steel')
    for i in range(n * 2): b.boxes(np.array([polar(180 / n * i, r1 + .22, x)]), (.05, .05, .32), 'steel')
rg = np.random.default_rng(9)
for x, r0, r1, n in PLT:                                                   # 平台上的機房、管線箱、軌道車
    for i in range(int(n * .9)):
        a, r = rg.uniform(0, 360), rg.uniform(r0 + .5, r1 - 1.7); s_ = 1 if rg.random() < .6 else -1
        with b.at(T(*pc(a, r, x + .14 * s_)), R_('x', -a), R_('y', 90 * s_)): b.box((rg.uniform(.4, 1.5), rg.uniform(.4, 1.3), rg.uniform(.25, .9)), (0, 0, 0), ('hull_white', 'tech', 'hull_grey', 'hull_dark')[rg.integers(4)], .05, True)
    for i in range(3):
        a = rg.uniform(0, 360)
        with b.at(T(*pc(a, r1 - 1.0, x + .4)), R_('x', -a), R_('y', 90)): b.box((.7, 1.6, .55), (0, 0, 0), 'accent', .08, True); b.box((.72, .5, .2), (0, .3, .25), 'shipwin', 0, True)
split(b, 'platforms', 'platform', ('frame_white', 'M02_deck'), ex=(0, 0, 0))

TEL = (-33., 21.5, 3.2); PUL = (-116., 21.5, 5.0)                          # 望遠鏡、脈衝星艙 (a, r, x)
ARR = ((-146, 24.5, 1.5), (44, 24.5, 1.5), (128, 24.5, 1.5)); BOOM = ((-62, 43.2), (58, 43.2), (178, 32.5)); DISH = (0, 90, 180, -90)
arms = [(a, TR, -7.6, 20.6, 1.7) for a in DISH] + [(a, 18.0, 1.0, r - 1.6, 1.5) for a, r, x in ARR] + [(TEL[0], 18.0, 1.6, TEL[1] - 3.6, 1.9), (PUL[0], 17.6, 1.6, PUL[1] - 2.6, 1.3)]
b = Builder()
for a, r0, x, r1, w in arms:
    b.truss(pc(a, r0, x), pc(a, r1, x), w, r=w * .06, mat='frame_white', roll=0)
    if r1 - r0 > 4: b.rod(pc(a, r0, x - w * .2), pc(a, r1, x - w * .2), .14, 8, 'copper'); b.rod(pc(a, r0, x + w * .2), pc(a, r1, x + w * .2), .11, 8, 'steel')
for a in DISH:                                                             # 斜撐索
    for q in (-14, 14): b.rod(pc(a + q, 16.2, -7.6), pc(a, 20.2, -7.6), .08, 6, 'steel')
split(b, 'arms', 'platform', ('frame_white',), ex=(0, 0, 0))

# ------------------------------------------------------------------ 對地球主天線 ×4 (朝 -X)
DR = 7.6
def big_dish(b):
    """局部 +X = 指向 (地球)，碟底在原點"""
    b.dish(DR, 2.3, 'M02_white', 'frame_white', 72, False); D = 2.3
    for r in (2.4, 4.6, 6.4): b.torus(r, .035, D * (r / DR) ** 2 + .02, seg=72, tube=5, mat='hull_dark')
    for i in range(24):
        with b.at(R_('x', i * 15)): b.pipe([(D * t * t + .015, 0, DR * t) for t in np.linspace(.16, 1, 6)], .028, 4, 'hull_dark')
    for i in range(24):                                                    # 碟背放射桁架
        with b.at(R_('x', i * 15)): b.rod((-1.5, 0, 1.6), (D * .72 - .1, 0, DR * .86), .085, 6, 'frame_white'); b.rod((-1.0, 0, 3.2), (D * .3 - .1, 0, DR * .52), .05, 5, 'frame_white'); 
    b.torus(4.7, .10, .15 - .4, seg=60, tube=6, mat='frame_white'); b.torus(1.7, .16, -1.5, seg=40, tube=8, mat='frame_white')
    b.cyl(1.5, -2.3, -.05, 32, 'hull_grey', .15); b.tube(1.62, 1.4, -1.3, -.9, seg=32, mat='accent'); b.cyl(.75, 0, .9, 24, 'hull_dark', .08); b.cyl(.5, .9, 1.7, 20, 'M02_white', r2=.34)
    for i in range(4):
        with b.at(R_('x', 45 + i * 90)): b.rod((D * .55, 0, DR * .74), (6.1, 0, .45), .085, 6, 'frame_white')
    b.cyl(.95, 6.0, 6.35, 28, 'M02_white', .08); b.cyl(.5, 6.3, 6.9, 18, 'tech_dark', .06); b.torus(DR + .05, .10, D, seg=72, tube=6, mat='frame_white')
    for i in range(6):
        with b.at(R_('x', i * 60)): b.box((.18, .18, .25), (D + .05, 0, DR + .1), 'light_red')
for i, a in enumerate(DISH):
    b = Builder()
    with b.at(polar(a, 24.2, -7.4), R_('z', 180)):
        big_dish(b)
        b.box((1.6, 2.2, 1.6), (-2.9, 0, 0), 'hull_dark', .2)
        for q in (-1, 1): b.box((2.6, .5, 1.2), (-2.6, q * 1.75, -.3), 'hull_grey', .12); b.beam((-2.6, q * 1.75, -.6), (-1.6, q * .8, -3.6), .5, .6, 'frame_white', .06)
        b.box((2.0, 2.8, .6), (-1.4, 0, -3.8), 'hull_grey', .12)
    split(b, f'dish_{i}', 'dish', ('M02_white', 'frame_white'), ex=tuple(pc(a, 13, -27)), t=(.0, .55))

# ------------------------------------------------------------------ 主光學望遠鏡：37 支鏡筒合成一具
d = np.array([-.34, -.62, .72]); d /= np.linalg.norm(d); C0 = pc(*TEL); MT, _ = frame(C0, C0 + d); axT = MT[:3, :3]
cam = np.array([.45, -.80, .40]); lc = axT.T @ cam; ac = math.degrees(math.atan2(-lc[1], lc[0]))                          # 朝鏡頭的方向 (鏡筒座標角)
def tel(b): return b.at(MT, R_('z', math.degrees(math.atan2(lc[1], lc[0]))), UP)                                           # lathe 角 a：a=0 → 局部 +Z → …
Rm = 2.55; TK, TC = (90 - 0, 270 + 0), (-90, 90)
exT = tuple(np.array([0, 0, 0]) + pc(TEL[0], 15, 4)); tT = (.05, .6)
# 找出殼層朝鏡頭的 180 度：用數值測試
def shell_dir(a): v = (MT @ R_('z', math.degrees(math.atan2(lc[1], lc[0]))) @ UP)[:3, :3] @ np.array([0, math.sin(rad(a)), math.cos(rad(a))]); return v @ cam
a0 = max(range(0, 360, 5), key=shell_dir); TC = (a0 - 80, a0 + 80); TK = (a0 + 80, a0 + 280)
for A, k, c in ((TK, 'k', False), (TC, 'c', True)):
    b = Builder()
    with tel(b):
        b.lathe([(-3.0, Rm), (4.3, Rm), (4.75, Rm + .18), (4.75, Rm - .02), (4.4, Rm - .10), (-3.0, Rm - .10)], A, 96, 'M02_white', closed=True, smooth=False); b.lathe([(4.4, Rm - .11), (-3.0, Rm - .11)], A, 96, 'hull_black')
        for x in (1.6, 2.4, 3.2, 4.0): b.tube(Rm - .1, Rm - .26, x, x + .05, A, 96, 'hull_black')
        for x in (-2.6, -.6, 1.1, 2.7, 4.1): b.tube(Rm + .16, Rm, x - .1, x + .1, A, 96, 'frame_white' if x != 1.1 else 'accent')
        n = int((A[1] - A[0]) / 20)
        for i in range(n):
            a = A[0] + (i + .5) * (A[1] - A[0]) / n; b.boxes(np.array([polar(a, Rm, 0)]), (6.6, .09, .10), 'hull_grey')
            with b.at(polar(a + 6, Rm, -1.6)): b.box((1.1, .5, .22), (0, 0, 0), 'tech' if i % 2 else 'foil_gold', .04, True)
    split(b, f'tel_shell_{k}', 'telescope', ('M02_white',), ex=tuple(np.array(exT) + (np.zeros(3) if k == 'k' else cam * 9)), t=tT, cut=c)
b = Builder()
with tel(b):
    b.cyl(Rm - .2, -.18, .02, 72, 'tech_dark'); b.tube(Rm - .14, Rm - .34, .55, .72, seg=72, mat='accent')                     # 鏡筒座板與前隔板
    b.lathe([(-3.0, Rm - .1), (-3.6, 2.0), (-4.3, 1.5), (-4.5, 0)][::-1], seg=60, mat='hull_grey'); b.cyl(1.1, -5.0, -4.4, 32, 'hull_dark', .1); b.tube(1.9, 1.6, -4.05, -3.85, seg=48, mat='accent')
    for i in range(12):
        with b.at(polar(i * 30, 1.75, -1.6)): b.cyl(.30, -.9, .8, 14, 'foil_gold' if i % 3 else 'steel', .06)
    b.torus(1.2, .12, -1.0, seg=40, tube=8, mat='copper'); b.torus(1.2, .12, -2.1, seg=40, tube=8, mat='copper'); b.cyl(.85, -2.8, -.6, 28, 'tech', .08); b.tube(.9, .8, -1.7, -1.5, seg=28, mat='light_blue')
    with b.at(T(4.7, 0, 0), R_('x', a0 + 180), T(0, 0, Rm + .15), R_('y', -112)): b.lathe([(0, 0), (0, Rm + .1), (.16, Rm + .1), (.16, 0)][::-1], seg=72, mat='M02_white') if False else None
# 遮光蓋：打開 105 度停在鏡口外側
hinge = MT @ R_('z', math.degrees(math.atan2(lc[1], lc[0]))) @ UP @ R_('x', -(a0 + 180) ) if False else None
def tel_local(a): return MT @ R_('z', math.degrees(math.atan2(lc[1], lc[0]))) @ UP @ polar(a, Rm + .2, 4.75)
with b.at(tel_local(a0 + 170), R_('y', -14), T(0, 0, 0)):
    with b.at(T(Rm + .1, 0, .12), R_('y', 90)): b.cyl(Rm + .12, -.09, .09, 72, 'M02_white', .03); b.torus(Rm * .62, .05, -.12, seg=48, tube=6, mat='frame_white'); b.torus(Rm, .09, -.05, seg=72, tube=6, mat='frame_white'); [b.beam((-.13, 0, 0), (-.13, (Rm - .05) * math.cos(rad(k * 45)), (Rm - .05) * math.sin(rad(k * 45))), .08, .1, 'frame_white') for k in range(8)]
    b.box((.7, 1.6, .4), (-.1, 0, .0), 'hull_dark', .06)
split(b, 'tel_body', 'telescope', ('M02_white', 'hull_grey', 'tech_dark'), ex=exT, t=tT)
u = Builder()                                                              # 單支鏡筒 (直徑 54 m、長 70 m，尺寸與 D02 一致)
u.lathe([(.02, .27), (.70, .27), (.72, .255), (.70, .24), (.02, .24)], seg=24, mat='hull_dark', closed=True, smooth=False); q = np.linspace(0, 1, 6); u.lathe(np.stack([.24 + .03 * q ** 2, .22 * q], 1)[::-1], seg=24, mat='M02_mirror'); u.cyl(.03, .24, .38, 10, 'tech_dark'); u.cyl(.037, .55, .63, 12, 'steel'); u.torus(.262, .012, .72, seg=24, tube=5, mat='brass')
for i in range(3):
    with u.at(R_('x', 120 * i)): u.rod((.58, 0, .03), (.59, 0, .24), .008, 4, 'steel', caps=False)
hx = [(x, y) for q in range(-3, 4) for r in range(-3, 4) for x, y in [(.665 * (q + r / 2), .665 * r * math.sqrt(3) / 2)] if max(abs(q), abs(r), abs(q + r)) <= 3]
S.inst(u, [MT @ R_('z', math.degrees(math.atan2(lc[1], lc[0]))) @ UP @ T(0, x, y) for x, y in hx], 'tel_units', 'telescope', ex=tuple(np.array(exT) + d * 8), t=(.3, .85))
b = Builder(); base = pc(TEL[0], TEL[1] - 3.6, 1.6)                        # 叉式架台
yv = np.cross(d, pc(TEL[0], 1)); yv /= np.linalg.norm(yv); rv = pc(TEL[0], 1)
with b.at(frame(base, base + rv)[0], UP): b.cyl(2.6, -.2, .5, 48, 'hull_grey', .1); b.tube(2.75, 2.4, .1, .35, seg=48, mat='accent'); b.cyl(1.9, .5, 1.0, 40, 'hull_dark', .08)
c0 = base + rv * .9
for s_ in (-1, 1):
    p1, p2 = c0 + yv * s_ * 1.6, C0 + yv * s_ * (Rm + .55); b.beam(p1, p2 - rv * .2, .7, 1.1, 'hull_grey', .12); m, _ = frame(p2, p2 + yv)
    with b.at(m, UP): b.cyl(.75, -.4, .4, 28, 'hull_dark', .08); b.cyl(.45, -.55, .55, 20, 'steel', .05)
b.beam(c0 - yv * 1.9, c0 + yv * 1.9, .9, .7, 'hull_grey', .1)
split(b, 'tel_mount', 'telescope', ('hull_grey',), ex=tuple(np.array(exT) * .55), t=tT)

# ------------------------------------------------------------------ 巡天望遠鏡 (圓頂)
b = Builder(); SV = ((-14, 16.4, 1.0, 1.5), (-98, 12.9, 9.0, 1.25), (22, 12.9, 9.0, 1.05), (103, 12.9, 9.0, 1.25), (212, 12.9, 9.0, 1.05), (-52, 14.5, -7.6, 1.2), (150, 14.5, -7.6, 1.2), (-128, 15.6, 1.0, 1.1))
for a, r, x, s_ in SV:
    sg = 1 if x > 0 else -1
    with b.at(T(*pc(a, r, x + .14 * sg)), R_('x', -a), Sc(s_)):
        with b.at(Sc(sg, 1, 1)):
            b.cyl(1.0, 0, .75, 32, 'hull_grey', .04); b.tube(1.06, .98, .62, .78, seg=32, mat='accent')
            f = np.linspace(0, math.pi / 2, 9); prof = np.stack([.78 + 1.0 * np.sin(f), np.cos(f)], 1); prof[-1, 1] = 0
            with b.at(R_('x', 30 + a)): b.lathe(prof, (14, 346), 32, 'M02_white'); b.lathe(prof * (1, .93) + (.0, 0), (0, 360), 28, 'tech_dark')
            with b.at(R_('x', 30 + a), T(.9, 0, 0), R_('y', -38)): b.tube(.17, .13, .1, 1.35, seg=16, mat='steel'); b.cyl(.125, .3, .9, 14, 'M02_mirror')
split(b, 'survey', 'survey', ('M02_white', 'hull_grey'), ex=(0, 0, 0))

# ------------------------------------------------------------------ 相位陣列板 ×3
tr = Builder(); tr.box((.40, .40, .10), (0, 0, 0), 'M02_tr', .02, True); tr.box((.16, .16, .05), (0, 0, .10), 'brass', 0, True)
for i, (a, r, x) in enumerate(ARR):
    M = polar(a, r, x) @ R_('y', -24 if i != 1 else -12); b = Builder(); W_, H_ = 10.4, 9.2; e = tuple(pc(a, 14, 0)); hx_ = [(-W_ / 2 + 1.4, -H_ / 2), (W_ / 2 - 1.4, -H_ / 2), (W_ / 2, -H_ / 2 + 1.4), (W_ / 2, H_ / 2 - 1.4), (W_ / 2 - 1.4, H_ / 2), (-W_ / 2 + 1.4, H_ / 2), (-W_ / 2, H_ / 2 - 1.4), (-W_ / 2, -H_ / 2 + 1.4)]
    with b.at(M):
        b.prism(hx_, .45, 'hull_grey', .06, 0)
        with b.at(T(0, 0, .44)): b.prism(np.array(hx_) * .945, .06, 'hull_dark')
        for q in np.linspace(-3.9, 3.9, 5): b.beam((q, -H_ / 2 + .3, -.35), (q, H_ / 2 - .3, -.35), .26, .7, 'frame_white')
        for q in np.linspace(-3.4, 3.4, 4): b.beam((-W_ / 2 + .3, q, -.3), (W_ / 2 - .3, q, -.3), .22, .5, 'frame_white')
        b.box((3.0, 2.6, 1.0), (0, 0, -1.2), 'hull_grey', .14); b.box((1.2, 3.2, .6), (0, 0, -1.7), 'hull_dark', .1)
        for q in range(8): b.box((.7, .5, .35), (-3.2 + (q % 4) * 2.1, -2.6 if q < 4 else 2.6, -.4), 'tech', .04)
        for q in hx_[::2]: b.box((.3, .3, .2), (q[0] * .97, q[1] * .97, .5), 'light_white')
    b.beam(pc(a, r - 1.7, x), pc(a, r - 1.0, x), 1.1, 1.1, 'hull_dark', .1)
    split(b, f'array_{i}', 'array', ('hull_grey',), ex=e, t=(.05, .6)); P_ = []
    for u_ in np.arange(-9, 10) * .5:
        for v_ in np.arange(-8, 9) * .5:
            if abs(u_) + abs(v_) < (W_ + H_) / 2 * .945 - 1.4 - .35 and not (abs(u_) < .2 or abs(v_) < .2): P_.append(M @ T(u_, v_, .50))
    S.inst(tr, P_, f'array_tr_{i}', 'array', ex=e, t=(.05, .6))

# ------------------------------------------------------------------ 中微子 / 重力感測環
b = Builder(); RX, RR = 11.2, 31.6
b.torus(RR, .34, RX, seg=144, tube=8, mat='M02_white'); b.torus(RR - 1.1, .10, RX - .7, seg=144, tube=6, mat='frame_white'); b.torus(RR - 1.1, .10, RX + .7, seg=144, tube=6, mat='frame_white')
for i in range(96):
    a = i * 3.75; p = pc(a, RR, RX); q1, q2 = pc(a, RR - 1.1, RX - .7), pc(a, RR - 1.1, RX + .7); b.rod(p, q1, .05, 5, 'frame_white', caps=False); b.rod(p, q2, .05, 5, 'frame_white', caps=False); b.rod(q1, pc(a + 3.75, RR - 1.1, RX + .7), .04, 5, 'frame_white', caps=False)
for i in range(48): b.tube(.44, .3, -.12, .12, seg=8, mat='frame') if False else b.boxes(np.array([polar(i * 7.5 + 2, RR + .3, RX)]), (.5, .35, .2), 'foil_gold' if i % 4 else 'accent')
for i in range(6):
    a = -30 + 60 * i
    with b.at(polar(a, RR, RX)):
        b.sphere(1.45, (0, 0, 0), 32, 'foil_gold'); b.torus(1.5, .12, 0, seg=36, tube=8, mat='hull_dark')
        with b.at(R_('z', 90)): b.torus(1.5, .12, 0, seg=36, tube=8, mat='hull_dark'); b.cyl(.5, -2.1, 2.1, 20, 'hull_grey', .08)
        b.box((1.0, 1.0, .5), (0, 0, 1.4), 'tech', .08); b.box((.2, .2, .2), (0, 0, 1.95), 'light_blue')
    b.truss(pc(a, 14.2, 9.4), pc(a, RR - 1.6, RX), .9, r=.055, mat='frame_white', sides=3)
split(b, 'ring_sensor', 'ring_sensor', ('M02_white', 'frame_white', 'foil_gold'), ex=(42, 0, 0), t=(.0, .6))

# ------------------------------------------------------------------ 雷射測距塔 (潛望式吊臂)
b = Builder(); BX = 13.2
for i, (a, r1) in enumerate(BOOM):
    b.truss(pc(a, 8.4, BX), pc(a, r1 - 11 if r1 > 40 else 24, BX), 1.25, r=.085, mat='frame_white'); rm = r1 - 11 if r1 > 40 else 24; b.beam(pc(a, rm - 2.5, BX), pc(a, r1 - 1.2, BX), .62, .62, 'M02_white', .06)
    with b.at(polar(a, rm, BX)): b.box((1.6, 1.6, .7), (0, 0, 0), 'hull_dark', .1); b.tube(.95, .6, -.95, -.8, seg=20, mat='accent')
    with b.at(polar(a, 8.6, BX)): b.box((2.2, 2.6, 1.6), (0, 0, -.4), 'hull_grey', .15); b.box((1.6, .6, .5), (0, 1.5, -.2), 'tech', .06)
    b.beam(pc(a, 7.0, 10.6), pc(a, 11.5, BX), .4, .4, 'frame_white'); b.beam(pc(a, 14.0, 9.2), pc(a, 14.5, BX), .4, .4, 'frame_white')
    with b.at(polar(a, r1, BX)):                                           # 潛望鏡頭：朝船頭 (+X)
        b.box((1.7, 1.5, 2.3), (-.2, 0, 0), 'hull_grey', .22); b.box((1.0, 1.56, .5), (-.3, 0, -.7), 'accent', .06)
        for zz, rr_ in ((.55, .52), (-.38, .34)): b.tube(rr_, rr_ * .74, .5, 1.25, seg=24, mat='hull_dark', bevel=.04); b.cyl(rr_ * .72, .4, .9, 20, 'light_blue' if rr_ > .4 else 'glass_dark') if False else None
        with b.at(T(0, 0, .5)): b.tube(.55, .40, .5, 1.3, seg=24, mat='hull_dark', bevel=.04); b.cyl(.4, .4, .95, 20, 'M02_mirror'); b.cyl(.13, .95, 1.1, 12, 'light_blue')
        with b.at(T(0, 0, -.55)): b.tube(.36, .26, .5, 1.15, seg=20, mat='hull_dark', bevel=.03); b.cyl(.26, .4, .9, 16, 'light_red')
        b.rod((-.6, .4, 1.1), (-.6, .4, 2.6), .05, 6, 'steel'); b.sphere(.12, (-.6, .4, 2.6), 8, 'light_red')
split(b, 'ranging', 'ranging', ('frame_white', 'M02_white', 'hull_grey'), ex=(55, 0, 0), t=(.0, .55))

# ------------------------------------------------------------------ 脈衝星導航艙 (複眼) + 陀螺
b = Builder(); MP = polar(*PUL); gl = [(math.acos(1 - 2 * (i + .5) / 90), i * 2.39996) for i in range(90)]
with b.at(MP):
    b.sphere(2.0, seg=40, mat='hull_dark'); b.torus(2.12, .16, 0, seg=48, tube=8, mat='hull_grey')
    for th, ph in gl:
        v = np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])
        if v[2] < -.72 or abs(v[0]) < .11: continue
        with b.at(frame(v * 1.9, v * 3)[0], UP): b.tube(.225, .16, 0, .62, seg=14, mat='M02_white', smooth_=0) if False else b.lathe([(0, .225), (.6, .225), (.62, .20), (.6, .165), (.1, .165)], seg=14, mat='M02_white', smooth=False); b.cyl(.165, 0, .2, 10, 'brass')
    b.box((2.4, 2.4, .5), (0, 0, -2.2), 'hull_grey', .1)
    for q in (-1, 1):                                                      # 雷射陀螺盒
        with b.at(T(0, q * 2.7, -1.6)): b.box((1.6, 1.0, 1.2), (0, 0, 0), 'hull_grey', .12); b.torus(.42, .09, .82, seg=24, tube=8, mat='copper'); b.box((.1, .12, .12), (.84, 0, 0), 'light_green')
split(b, 'pulsar', 'pulsar_nav', ('M02_white',), ex=tuple(pc(PUL[0], 12, 3)), t=(.1, .65))

# ------------------------------------------------------------------ 探測器發射架
pr = Builder(); pr.cyl(.18, -.5, .55, 12, 'M02_white'); pr.lathe([(.55, .18), (.78, .10), (.9, 0)], seg=12, mat='accent'); pr.cyl(.19, .1, .2, 12, 'foil_gold'); pr.cyl(.13, -.7, -.5, 10, 'tech_dark')
b = Builder(); PM = []; ep = []
for a, r, x in ((-78, 19.4, 1.0), (152, 19.4, 1.0)):
    M = polar(a, r, x)
    with b.at(M):
        nx, ny = 11, 8; b.box((nx * .62 + .5, ny * .62 + .5, .5), (0, 0, -.7), 'hull_grey', .1); b.box((nx * .62 + .3, .22, 1.7), (0, ny * .31 + .14, 0), 'M02_white', .06); b.box((nx * .62 + .3, .22, 1.7), (0, -ny * .31 - .14, 0), 'M02_white', .06)
        for i in range(nx + 1): b.box((.05, ny * .62, 1.4), ((i - nx / 2) * .62, 0, .1), 'frame_dark')
        for j in range(ny + 1): b.box((nx * .62, .05, 1.4), (0, (j - ny / 2) * .62, .1), 'frame_dark')
        b.box((.4, ny * .62 + .6, 1.8), (nx * .31 + .3, 0, 0), 'accent', .06); b.box((.4, ny * .62 + .6, 1.8), (-nx * .31 - .3, 0, 0), 'hull_grey', .06)
        for q in (-1, 1): b.beam((q * 2.4, 0, -1.6), (q * 2.4, 0, -.9), .5, 2.2, 'frame_white')
        for i in range(nx):
            for j in range(ny):
                if g.random() < .2: continue
                PM.append(M @ T((i - nx / 2 + .5) * .62, (j - ny / 2 + .5) * .62, .15 + (.55 if g.random() < .12 else 0)) @ UP)
        for q, h_ in ((0, 3.6), (1, 6.4), (2, 10.0)): PM.append(M @ T(-1.24 + q * 1.86, .31, h_) @ UP)                       # 剛彈出去的三顆
split(b, 'probe_rack', 'probes', (), ex=tuple(pc(-78, 11)), t=(.1, .65)); S.inst(pr, PM, 'probes', 'probes', ex=tuple(pc(-78, 17)), t=(.1, .7))

# ------------------------------------------------------------------ 低頻天線林
wh = Builder(); wh.lathe([(0, .17), (.12, .15), (.13, .085), (1, .03)], seg=6, mat='frame_white', smooth=False)
lp = Builder(); lp.beam((0, 0, 0), (0, 0, 1), .018, .018, 'frame_white')                                                    # 對數週期天線 (單位長 1)
for i in range(11): z = .16 + .82 * (1 - .84 ** i) / (1 - .84 ** 11); w = .30 * .86 ** i; lp.rod((0, -w, z), (0, w, z), .006, 4, 'steel', caps=False)
W, Lp = [], []; gm = np.random.default_rng(31)
def grove(ac, da, x, rr_, n, l0, l1):
    for i in range(n):
        a = ac + gm.normal(0, da / 2); q = math.exp(-((a - ac) / da) ** 2 * 2); L_ = (l0 + (l1 - l0) * q * gm.uniform(.55, 1)); L_ = min(L_, 33.6 - rr_); M = polar(a, rr_, x + gm.uniform(-.45, .45)) @ R_('x', gm.uniform(-4, 4)) @ R_('y', gm.uniform(-4, 4)); W.append(M @ (R_('y', -90) @ np.diag([L_, 1.1, 1.1, 1])))
grove(14, 13, 1.0, 18.5, 38, 3, 14.8); grove(-168, 12, 1.0, 18.5, 22, 2.5, 12); grove(72, 10, 1.0, 18.5, 16, 2, 9); grove(108, 9, -7.6, 16.3, 12, 2, 8); grove(-30, 11, -7.6, 16.3, 18, 2, 10); grove(-50, 7, 9.0, 14.5, 9, 2, 6); grove(-150, 9, -7.6, 16.3, 12, 2, 7.5); grove(38, 8, 9.0, 14.5, 9, 2, 7)
for a, r, x, L_, t_ in ((-8, 18.5, 1.0, 9.5, -30), (31, 16.4, -7.6, 10, -25), (-122, 16.4, -7.6, 9, -30), (-60, 16.4, -7.6, 8, -35), (166, 18.5, 1.0, 9, 25), (-104, 14.6, 9, 7.5, 25), (84, 14.6, 9, 7, 20), (208, 14.6, 9, 7, 20)): Lp.append(polar(a, r, x) @ R_('y', t_) @ R_('z', 90 * (len(Lp) % 2) + 20) @ Sc(L_, L_, L_))
S.inst(wh, W, 'whips', 'mast', ex=(-6, 0, 0), t=(.2, .7), ext=True); S.inst(lp, Lp, 'logper', 'mast', ex=(-6, 0, 0), t=(.2, .7))
# 格子塔：高低不一，塔頂各有用途 (全向天線、雷達罩、小碟)
b = Builder()
for i, (a, r, x, h, w, top) in enumerate(((22, 18.3, 1.0, 13.2, .85, 'dome'), (6, 18.3, 1.0, 10.4, .7, 'dish'), (-7, 18.3, 1.0, 7.2, .6, 'disc'), (33, 18.3, 1.0, 8.0, .65, 'disc'), (-160, 18.3, 1.0, 11.8, .8, 'dome'), (196, 18.3, 1.0, 7.6, .65, 'dish'), (178, 18.3, 1.0, 5.4, .6, 'disc'), (-52, 18.3, 1.0, 6.8, .6, 'dish'), (-100, 18.3, 1.0, 8.6, .65, 'disc'), (74, 18.3, 1.0, 9.4, .7, 'dome'),
                                           (-26, 16.2, -7.6, 11.5, .75, 'disc'), (-40, 16.2, -7.6, 7.0, .6, 'dome'), (26, 16.2, -7.6, 8.4, .65, 'dish'), (-116, 16.2, -7.6, 9.6, .7, 'dish'), (-155, 16.2, -7.6, 7.2, .6, 'disc'), (140, 16.2, -7.6, 10.5, .75, 'dome'), (-80, 14.4, 9.0, 6.2, .55, 'disc'), (10, 14.4, 9.0, 9.0, .65, 'dome'), (-135, 14.4, 9.0, 8.6, .65, 'dish'))):
    b.truss(pc(a, r, x), pc(a, r + h, x), w, bays=int(h / w / 1.2), r=w * .075, mat='frame_white', sides=3, seg=4)
    with b.at(polar(a, r, x)):
        b.box((w * 2, w * 2, .4), (0, 0, 0), 'M02_deck', .06, True); b.box((w * 1.5, w * 1.5, .5), (0, 0, h * .55), 'M02_white', .06); b.box((w * 1.7, w * 1.7, .12), (0, 0, h), 'M02_deck')
        if top == 'dome': b.sphere(.78, (0, 0, h + .72), 18, 'M02_white')
        elif top == 'dish':
            with b.at(T(0, 0, h + 1.1), R_('z', 180), R_('y', -8)): b.dish(1.35, .4, 'M02_white', 'frame_white', 20)
            b.beam((0, 0, h), (0, 0, h + 1.1), .2, .2, 'hull_dark')
        else:
            for q in range(3): b.tube(1, 1, 0, 1, seg=3) if False else None
            with b.at(T(0, 0, h), UP): [b.cyl(.75 - .16 * q, .25 + q * .38, .33 + q * .38, 20, 'M02_white') for q in range(4)]; b.cyl(.06, 0, 2.6, 6, 'steel')
        b.box((.16, .16, .16), (0, 0, h + (2.6 if top == 'disc' else 1.5 if top == 'dome' else 2.5)), 'light_red')
split(b, 'lattice', 'mast', ('M02_white', 'frame_white'), ex=(-6, 0, 0), t=(.2, .7))
# 小碟群
b = Builder()
for a, r, x, s_, yw, pt in ((8, 16.6, -7.6, 1.5, 180, 0), (-20, 16.6, -7.6, 1.1, 180, 20), (62, 16.6, -7.6, 1.8, 180, -10), (120, 16.6, -7.6, 1.4, 170, 0), (-70, 16.6, -7.6, 1.5, 190, 10), (-140, 16.6, -7.6, 1.9, 180, 0), (205, 16.6, -7.6, 1.2, 180, 0), (-45, 18.8, 1.0, 1.3, 150, 40), (100, 18.8, 1.0, 1.6, 200, 30), (-124, 14.8, 9.0, 1.1, 120, 50), (128, 14.8, 9.0, 1.2, 60, 50), (-20, 14.8, 9.0, 1.3, 100, 55)):
    with b.at(polar(a, r, x)):
        b.beam((0, 0, -.2), (0, 0, s_ * .9), .26, .26, 'hull_grey'); b.box((.6, .6, .3), (0, 0, 0), 'hull_dark', .05)
        with b.at(T(0, 0, s_ * 1.05), R_('z', yw), R_('y', -pt)): b.dish(s_, s_ * .30, 'M02_white', 'frame_white', 24)
split(b, 'small_dishes', 'mast', (), ex=(-6, 0, 0), t=(.2, .7))

# ------------------------------------------------------------------ 值班研究站：環形住艙
HX, HR_, hr = -2.6, 10.0, 1.15
for A, k, c in SEC:
    b = Builder(); f = np.linspace(0, TAU, 25)[:-1]; out = np.stack([HX - np.cos(f) * hr, HR_ + np.sin(f) * hr], 1); 
    b.torus(HR_, hr, HX, A, 120, 20, 'M02_white')
    for q in (-1, 1): b.tube(HR_ + .5, HR_ + .12, HX + q * (hr - .11) - .06, HX + q * (hr - .11) + .06, A, 120, 'shipwin'); b.tube(HR_ - .15, HR_ - .5, HX + q * (hr - .11) - .06, HX + q * (hr - .11) + .06, A, 120, 'shipwin')
    for a in np.arange(24) * 15 + 13:
        if inA(a, A): b.torus(1, 1, 1, seg=3, tube=3) if False else None
    for a in np.arange(12) * 30 + 25:
        if inA(a, A):
            with b.at(T(*pc(a, HR_, HX)), R_('x', -a), R_('z', 90)): b.tube(hr + .1, hr - .05, -.16, .16, seg=24, mat='hull_grey')
    if k == 'k':
        for a in (55, 145, 235): b.beam(pc(a, TR, HX), pc(a, HR_ - 1, HX), 1.0, 1.0, 'hull_grey', .1)
    else: b.beam(pc(-50, TR, HX), pc(-50, HR_ - 1, HX), 1.0, 1.0, 'hull_grey', .1)
    split(b, f'habitat_{k}', 'station', ('M02_white',), cut=c, ex=(0, 5, -4) if k == 'k' else (0, -7, 6), t=(.25, .75))
b = Builder()                                                              # 切面：環艙裡的樓層
for a in (10.4, 249.6):
    with b.at(T(*pc(a, HR_, HX)), R_('x', -a), R_('z', 90)):
        b.cyl(hr - .08, -.02, .02, 24, 'paint_dark')
        for z in (-.55, -.1, .35): 
            w = math.sqrt((hr - .12) ** 2 - z * z); b.box((.14, 2 * w, .06), (.0, 0, z), 'floor'); b.box((.10, w * 1.2, .05), (.0, 0, z + .38), 'light_warm')
S.add(b, 'habitat_decks', 'station')
b = Builder()                                                              # 停靠的接駁船
for a in (-20, 100, 215):
    with b.at(polar(a, HR_ + hr, HX)):
        b.box((.5, .5, .3), (0, 0, 0), 'accent', .04, True)
        with b.at(T(0, 0, .72)): b.box((1.6, .62, .5), (0, 0, 0), 'M02_white', .14); b.box((.3, .5, .2), (.72, 0, .1), 'glass_dark', .05); b.box((.3, .9, .24), (-.75, 0, 0), 'hull_dark', .05)
S.add(b, 'shuttles', 'station', ex=(0, 0, 0))

S.spine(-15, 15); S.collar(-15, ex=(-27, 0, 0), t=(.3, .9)); S.collar(15, ex=(27, 0, 0), t=(.2, .8))
S.light((-8.7, -6.5, 1.2), '#9fd0ff', .7, 8); S.light((-1, -6.6, 1), '#ffdcae', .9, 9); S.light((7, -6.6, 1.2), '#bfe2ff', .7, 8); S.light((C0 + d * 3.4), '#cfe6ff', .5, 6)
S.anchor('dish', pc(-90, 24.2, -9)); S.anchor('telescope', C0 + d * 3)
S.view('hero', target=(0, 0, 1.5), dist=172, az=-122, el=14); S.view('cut', target=(0, -1, 2), dist=108, az=-103, el=33, cut=True)
S.view('ex', target=(15, 0, 1), dist=274, az=-114, el=17, explode=1); S.view('in1', target=(-1.5, -3.5, 2.5), dist=16.5, az=-103, el=38, fov=62, cut=True); S.view('in2', target=tuple(float(v) for v in C0 + d * 1.2), dist=22, az=-62, el=30, cut=True)
S.view('side', target=(0, 0, 0), dist=165, az=-90, el=0); S.view('front', target=(0, 0, 0), dist=172, az=-52, el=16)
import os
if os.environ.get('F_DBG'):
    for o in S.ST.objs: print('EXPORT?', o.name, o['ext'], len(o.data.materials), sum(len(p.vertices) - 2 for p in o.data.polygons), len(S.ST.inst[o['inst']][1]) if 'inst' in o else 1)
