"""中軸脊柱：取一段 1.8 km 的代表段 (x=-9..9)，中央是轉運站"""
import numpy as np, math
import shiplib as S
from shiplib import *
L = 9.
def pt(a, r, x=0): return polar(a, r, x)[:3, 3]

# ---- 外護板
for A, nm, ex, cut in ((KEEP, 'k', (0, 2.6, -2.2), False), (CUT, 'c', (0, -7.5, 8.5), True)):
    b = Builder(); w = A[1] - A[0]
    for x0, x1 in ((-L, -5.2), (-4.7, -1.9), (1.9, 4.7), (5.2, L)):
        b.panels(3.28, x0, x1, A, nx=max(2, int((x1 - x0) / .9)), na=int(w / 15), gap=.035, t=.1, mats=('hull_white', 'hull_white', 'hull_white', 'hull_grey', 'hull_dark'), seed=int(x0 * 9) & 255, bevel=.02)
        b.tube(3.27, 3.2, x0, x1, A, 96, 'tech_dark'); b.greeble(3.37, x0, x1, A, n=int((x1 - x0) * w / 14), size=(.06, .3), h=(.03, .12), seed=int(x0 * 7) & 255)
    b.tube(3.42, 3.2, -1.9, 1.9, A, 96, 'shipwin', .04)
    for x in (-1.9, 1.9): b.tube(3.55, 3.2, x - .1, x + .1, A, 96, 'accent', .03)
    S.add(b, 'armor_' + nm, 'armor', ex=ex, t=(0, .3), cut=cut, ext=True)

# ---- 骨架
for A, nm, cut, ex in ((KEEP, 'k', False, (0, 7.5, -4.5)), (CUT, 'c', True, (0, -5., 5.4))):
    b = Builder(); inside = lambda a: (A[0] - 1 <= a <= A[1] + 1) or (A[0] - 1 <= a - 360 <= A[1] + 1)
    for x in np.arange(-L, L + .1, 1.5):
        if abs(x) < 1.6: continue
        b.ring_frame(3.18, .16, .36, x, A, 96, 'frame_white', holes=24 if A is KEEP else 12)
    for i in range(12):
        if not inside(i * 30 + 15): continue
        p = pt(i * 30 + 15, 3.0); b.beam((-L, p[1], p[2]), (L, p[1], p[2]), .1, .16, 'frame', .015)
        for k, x in enumerate(np.arange(-L, L - .1, 1.5)):
            if abs(x + .75) < 1.6 or not inside(i * 30 + 45): continue
            a0, a1 = (i * 30 + 15, i * 30 + 45) if (i + k) % 2 else (i * 30 + 45, i * 30 + 15); b.rod(pt(a0, 2.98, x), pt(a1, 2.98, x + 1.5), .028, 6, 'frame')
    if A is KEEP:
        for x in np.arange(-L + .75, L, 1.5):
            if abs(x) < 1.6: continue
            for i in range(8): b.beam(pt(i * 45 + 22.5, 1.12, x), pt(i * 45 + 22.5, 2.85, x), .05, .09, 'frame')
            b.tube(1.22, 1.08, x - .08, x + .08, seg=48, mat='frame_dark')
    S.add(b, 'frame_' + nm, 'frame', ex=ex, t=(.12, .5), cut=cut)

# ---- 中央貨運井
for A, nm, cut in ((KEEP, 'k', False), (CUT, 'c', True)):
    b = Builder(); b.tube(1.05, .98, -L, L, A, 48, 'hull_grey')
    for x in np.arange(-L + .4, L, .8): b.tube(1.09, 1.04, x - .06, x + .06, A, 48, 'steel')
    S.add(b, 'freight_' + nm, 'freight', cut=cut, ex=(0, 0, 0) if not cut else (0, -2.6, 2.2), t=(.55, .9))
b = Builder()
for a in range(0, 360, 60):
    for d in (-9, 9): p = pt(a + d, .93); b.beam((-L, p[1], p[2]), (L, p[1], p[2]), .02, .03, 'steel')
    p = pt(a + 30, .96); b.beam((-L, p[1], p[2]), (L, p[1], p[2]), .02, .02, 'light_white')
S.add(b, 'freight_rail', 'freight')
rng = np.random.default_rng(4)
for m, sd in (('paint_orange', 1), ('paint_blue', 2), ('paint_white', 3), ('hull_warm', 4)):
    c = Builder(); c.box((.36, .15, .14), (0, 0, .02), m, .008, base=True); c.box((.3, .1, .02), (0, 0, 0), 'frame_dark', base=True)
    for q in (-.12, 0, .12): c.box((.012, .156, .146), (q, 0, .017), 'frame', base=True)
    n = 46; S.inst(c, polar(rng.integers(0, 6, n) * 60, .9, rng.uniform(-L + .3, L - .3, n), True), 'cargo_' + m, 'freight')

# ---- 四條列車管 (每條三層軌道)
for i, a in enumerate((0, 90, 180, 270)):
    d = np.array(pt(a, 1.)) ; ex = d * 3.2; near = a in (270, 0)
    fr = polar(a, 1.78)
    b = Builder()
    with b.at(fr):
        b.tube(.46, .43, -L, L, (150, 390) if near else (0, 360), 32, 'frame_white')
        for x in np.arange(-L + .3, L, .6): b.tube(.49, .42, x - .035, x + .035, seg=32, mat='steel')
        if near: b.tube(.455, .445, -L, L, (30, 150), 12, 'glass')
        for z in (-.2, .02, .22):
            b.box((2 * L, .62 if abs(z) < .1 else .5, .015), (0, 0, z), 'paint_dark')
            for y in (-.12, .12): b.box((2 * L, .05, .02), (0, y, z + .016), 'copper'); b.box((2 * L, .008, .008), (0, y * 2, z + .17 if z < .2 else z + .1), 'light_warm')
    S.add(b, f'transit_{i}', 'transit', ex=ex, t=(.3, .75))
    car = Builder()
    for k in range(8):
        with car.at(T(k * .27 - .95)):
            car.box((.25, .075, .075), (0, 0, .045), 'paint_white', .012); car.box((.21, .077, .022), (0, 0, .055), 'glass_dark'); car.box((.25, .078, .01), (0, 0, .022), 'accent'); car.box((.2, .06, .02), (0, 0, .008), 'frame_dark')
    ms = []
    for z in (-.18, .04, .24):
        for y in (-.12, .12):
            for x in np.arange(-L + 1.4, L - 1.2, 3.4) + rng.uniform(-.3, .8): ms.append(fr @ T(min(L - 1.3, x), y, z))
    S.inst(car, np.array(ms), f'trains_{i}', 'transit', ex=ex, t=(.3, .75))

# ---- 電力匯流排 (45/225)、數據
for a in (45, 225):
    b = Builder(); d = pt(a, 1.)
    with b.at(polar(a, 1.9)):
        for q in range(3):
            y, z = .27 * math.cos(q * 2.094 + 1.57), .27 * math.sin(q * 2.094 + 1.57)
            with b.at(T(0, y, z)):
                b.cyl(.19, -L, L, 20, 'foil_silver')
                for x in np.arange(-L + .5, L, 1.): b.tube(.215, .18, x - .05, x + .05, seg=20, mat='accent_blue')
                for s in (-1, 1): b.cyl(.14, s * L, s * (L + .22), 16, 'copper'); b.cyl(.07, s * L, s * (L + .34), 12, 'brass')
        for x in np.arange(-L + 1, L, 2.): b.tube(.6, .54, x - .06, x + .06, seg=36, mat='frame_dark')
    S.add(b, f'power_{a}', 'power', ex=d * 4.6, t=(.3, .75))
b = Builder()
for a in range(10, 370, 45):
    with b.at(polar(a, 2.62)):
        b.box((2 * L, .22, .02), (0, 0, 0), 'frame_dark')
        for k, m in enumerate(('paint_blue', 'paint_green', 'paint_yellow', 'paint_red')): b.box((2 * L, .035, .035), (0, -.08 + k * .053, .03), m)
        for x in np.arange(-L + .6, L, 1.2): b.box((.12, .24, .09), (x, 0, .03), 'data', .01)
S.add(b, 'data', 'data', ex=(0, 0, 6.6), t=(.2, .6))

# ---- 水 / 冷媒 / 燃料
def line(a, r, rr, mat, part, bands, ex, extra=0):
    b = Builder()
    for s in ((-1, 1) if extra else (0,)):
        with b.at(polar(a + s * extra, r)):
            b.cyl(rr, -L, L, 28, mat)
            for x in np.arange(-L + .75, L, 1.5): b.tube(rr * 1.18, rr * .9, x - .07, x + .07, seg=28, mat=bands); 
            for x in (-6.4, 3.6):
                b.tube(rr * 1.35, rr * .9, x - .22, x + .22, seg=28, mat='steel', bevel=.03)
                with b.at(T(x, 0, rr), R('y', -90)): b.cyl(.05, 0, .3, 10, 'steel'); b.torus(.13, .025, .3, seg=20, tube=6, mat='paint_red')
    S.add(b, f'{part}_{a}', part, ex=ex, t=(.25, .7))
line(135, 1.95, .3, 'frame_white', 'water', 'paint_blue', np.array(pt(135, 3.8)))
line(315, 1.75, .26, 'frame_white', 'water', 'paint_blue', np.array(pt(315, 3.8)))
line(157, 2.45, .13, 'copper', 'coolant', 'frame_dark', np.array(pt(157, 5.6)))
line(337, 2.4, .13, 'copper', 'coolant', 'frame_dark', np.array(pt(337, 5.6)), 0)
line(247, 2.42, .16, 'foil_gold', 'fuel', 'paint_orange', np.array(pt(247, 5.4)))
line(67, 2.42, .16, 'foil_gold', 'fuel', 'paint_orange', np.array(pt(67, 5.4)))
line(112, 2.45, .15, 'paint_grey', 'air', 'frame', np.array(pt(112, 5.6)))
line(292, 2.42, .15, 'paint_grey', 'air', 'frame', np.array(pt(292, 5.6)))

# ---- 中央轉運站
for A, nm, cut in ((KEEP, 'k', False), (CUT, 'c', True)):
    b = Builder(); ex = (0, 0, 0) if not cut else (0, -3.6, 3)
    for r in (1.35, 1.75, 2.15, 2.55, 2.95):    # 同心樓層
        b.tube(r, r - .03, -1.75, 1.75, A, 96, 'floor')
        n = int(r * 26 * (A[1] - A[0]) / 360); aa = A[0] + (np.arange(n) + .5) * (A[1] - A[0]) / n
        b.boxes(polar(aa[::3], r + .001, -1.0), (.5, .1, .16), 'paint_white'); b.boxes(polar(aa[::3], r + .001, 1.05), (.4, .12, .14), 'paint_blue'); b.boxes(polar(aa, r + .3, 0), (3.2, .012, .012), 'light_warm')
        b.boxes(polar(aa[1::4], r + .001, 0.), (.2, .2, .1), 'leaf'); b.boxes(polar(aa[2::5], r + .001, .4), (.3, .05, .08), 'wood')
    for x in (-1.8, 1.8): b.tube(3.18, 1.2, x - .05, x + .05, A, 96, 'hull_dark'); b.tube(2.9, 2.6, x - .06, x + .06, A, 96, 'data')
    n = 18 if not cut else 9; b.boxes(polar(np.linspace(A[0] + 6, A[1] - 6, n), 1.3, 0), (.1, .1, 1.8), 'frame_white')
    S.add(b, 'station_' + nm, 'station', cut=cut, ex=ex, t=(.4, .8))
for i, a in enumerate((50, 140, 230)):    # 通往艙段的徑向電梯井
    b = Builder()
    with b.at(polar(a, 1.4)):
        b.box((1.0, .7, 4.4), (0, 0, 0), 'glass', base=True)
        for x in (-.5, .5):
            for y in (-.35, .35): b.box((.07, .07, 4.4), (x, y, 0), 'frame_white', base=True)
        for z in np.arange(.4, 4.3, .55): b.box((1.06, .76, .04), (0, 0, z), 'frame')
        for q, z in enumerate((.7, 1.7, 2.9, 3.7)): b.box((.34, .3, .34), ((-1) ** q * .24, 0, z), 'paint_orange' if q % 2 else 'paint_white', .03); b.box((.3, .31, .05), ((-1) ** q * .24, 0, z + .05), 'light_warm')
        b.box((1.5, 1.2, .3), (0, 0, 4.3), 'hull_grey', .06)
    S.add(b, f'lift_{i}', 'lift', ex=np.array(pt(a, 2.6)), t=(.35, .8), ext=True)

# ---- 伸縮節 & 檢修車
for x in (-4.95, 4.95):
    b = Builder(); q = np.linspace(x - .28, x + .28, 23); P = [(v, 3.25 + .09 * (1 if i % 2 else -1)) for i, v in enumerate(q)]
    b.lathe(P, seg=96, mat='rubber', sharp=None); b.tube(3.42, 3.1, x - .34, x - .27, seg=96, mat='steel'); b.tube(3.42, 3.1, x + .27, x + .34, seg=96, mat='steel')
    for i in range(16):
        with b.at(polar(i * 22.5, 3.45)): b.rod((x - .33, 0, 0), (x + .33, 0, 0), .035, 8, 'steel'); b.box((.12, .12, .1), (x - .36, 0, 0), 'accent', .02); b.box((.12, .12, .1), (x + .36, 0, 0), 'accent', .02)
    S.add(b, f'joint_{x:g}', 'joint', ex=(3.4 * np.sign(x), 0, 0), t=(.05, .45), ext=True)
b = Builder()
for a in (-20, 110):
    for d in (-5, 5): p = pt(a + d, 3.46); b.beam((-L, p[1], p[2]), (L, p[1], p[2]), .04, .05, 'steel')
S.add(b, 'crawl_rail', 'crawler', ex=(0, 0, 5.4), t=(0, .3))
c = Builder(); c.box((.7, .5, .2), (0, 0, .12), 'paint_orange', .04, base=True); c.box((.26, .4, .16), (.2, 0, .3), 'glass_dark', .03, base=True); c.rod((-.2, 0, .3), (-.3, 0, .75), .03, 8, 'steel'); c.rod((-.3, 0, .75), (.0, .3, .95), .025, 8, 'steel'); c.sphere(.05, (0, .3, .95), 10, 'light_white')
for s in (-1, 1):
    for x in (-.25, 0, .25):
        with c.at(T(x, s * .29, .1), R('z', 90)): c.cyl(.08, -.03, .03, 14, 'rubber')
S.inst(c, polar([-20, -20, 110, 110], 3.48, [-3.4, 6.6, -7, 3]), 'crawlers', 'crawler', ex=(0, 0, 5.4), t=(0, .3), ext=True)

S.light((0, -.3, 1.5), '#ffe2b8', .8, 3); S.light((-6, -1, 1), '#dfe9ff', .6, 4); S.light((6, -1, 1), '#dfe9ff', .6, 4)
S.view('hero', (0, 0, 0), 37, -58, 20, 32); S.view('cut', (0, 0, .2), 30, -66, 26, 32, cut=True); S.view('ex', (0, 0, 1.6), 58, -62, 20, 32, explode=1.)
S.view('in1', (0, -.5, .5), 10, -72, 34, 38, cut=True); S.view('in2', (6, -.5, .5), 8, -50, 24, 38, cut=True)
