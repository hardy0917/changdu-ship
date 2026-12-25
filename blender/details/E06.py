"""E06 小船泊位 (1u = 100 m)：50 公里的長渡號停在北冥號最小號的碼頭"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K, kit_c as KC
rng = np.random.default_rng(6)
# ---- 碼頭：1,000 單位長的平台切一段出來
b = Builder(); b.box((760, 150, 16), (0, 110, -96), 'hull_grey', 2.); b.box((764, 154, 5), (0, 110, -108), 'K_bronze', 1.); b.greeble_plane(2, 2, 1) if 0 else None
for x in np.arange(-360, 361, 40): b.box((6, 152, 2), (x, 110, -87.5), 'hull_dark', .4)
for y in (40, 180): b.box((750, 1.6, 1.4), (0, y, -87.2), 'light_warm')
S.add(b, 'deck', 'deck', ex=(0, 0, -90), t=(.3, .9))
b = Builder(); n = 900; x = rng.uniform(-370, 370, n); y = rng.uniform(100, 176, n); b_ = np.exp(rng.uniform(math.log(1.2), math.log(16), n)); w = rng.uniform(4, 12, n); d = rng.uniform(4, 10, n); k = rng.integers(4, size=n)
for i, m in enumerate(('facade_a', 'facade_b', 'facade_c', 'hull_white')): q = k == i; b.boxes(xf(np.c_[x, y, np.full(n, -88.)][q]), np.c_[w, d, b_][q], m)
S.add(b, 'town', 'town', ex=(0, 60, -40), t=(.2, .8))
# ---- 倉儲：整齊的貨櫃山
p = Builder(); p.box((9, 4, 4), (0, 0, 0), 'hull_warm', .3, base=True); p.box((9.1, .5, 4.05), (0, 0, 0), 'accent', base=True); q = [(x, y, -88 + z * 4.2) for x in np.arange(-350, 351, 11) for y in (52, 58, 64, 70) for z in range(int(rng.integers(1, 6)))]; S.inst(p, xf(np.array(q, float)), 'boxes', 'cargo', ex=(0, 20, -60), t=(.2, .8))
# ---- 接駁塔臂：四座塔伸出橫臂抱住船身
for j, x in enumerate((-172, -60, 60, 172)):
    b = Builder(); y0 = 46
    b.truss((x, y0, -88), (x, y0, 34), 13, 9, .8, 'frame_white'); b.box((20, 18, 10), (x, y0, 38), 'hull_white', 1.5); b.box((20.4, 14, 3), (x, y0, 38), 'shipwin'); b.box((4, 4, 8), (x, y0, 47), 'accent', .6); b.sphere(1.6, (x, y0, 53), 14, 'light_red')
    for z in (-8, 14): b.truss((x, y0 - 6, z), (x, 38 if abs(z) else 0, z * .5), 6, 3, .4, 'accent')
    for a in (-60, -20, 20, 60): 
        with b.at(T(x, 0, 0), R('x', -90 + a)): b.box((9, 7, 2.4), (0, 0, 40), 'rubber', .5); b.box((11, 8, 1.6), (0, 0, 42), 'hull_dark', .4)
    b.ring_frame(46, 6, 3, x, (6, 176), 60, 'K_bronze'); b.rod((x, 44, -30), (x, 44, -88), 1.6, 12, 'accent_blue')
    S.add(b, f'arm{j}', 'arm', ex=(0, 70, 0), t=(.05, .6))
# ---- 長渡號（簡化外形，尺寸照第一艘船）
L = Builder(); f_ = lambda *a: L.lathe(a[0], seg=64, mat=a[1])
f_([(-248, 0), (-250, 30), (-237, 19), (-225, 14), (-216, 14)], 'hull_dark'); L.tube(31, 29, -250, -247, seg=64, mat='K_bronze'); f_([(-216, 20), (-194, 20), (-192, 26), (-188, 26)], 'hull_grey'); L.cyl(12, -188, -148, 40, 'hull_grey')
for a in (45, 135, 225, 315):
    with L.at(R('x', a)): L.prism([(-188, 12), (-152, 12), (-165, 80), (-197, 80)], .01, 'radiator') if 0 else L.box((34, 3, 66), (-172, 0, 45), 'radiator', .5)
for x in (-135, -109):
    for a in range(0, 360, 60): L.sphere(12, P0 := tuple(polar(a, 24, x)[:3, 3]), 28, 'foil_gold')
L.cyl(8, -148, -96, 24, 'frame_white'); L.tube(24, 4, -94, -68, seg=48, mat='hull_warm'); L.box((44, 50, 50), (-44, 0, 0), 'hull_white', 2.5); L.box((32, 1, 30), (-44, -25.2, 0), 'light_warm'); L.box((45, 51, 4), (-44, 0, 14), 'accent', .5)
f_([(-22, 10), (-20, 22), (2, 22), (4, 10)], 'hull_white')
for x0, x1 in ((4, 74), (76, 166)): f_([(x0, 10), (x0 + 4, 33.2), (x1 - 4, 33.2), (x1, 10)], 'hull_dark'); L.panels(33.4, x0 + 4.5, x1 - 4.5, (0, 360), int((x1 - x0) / 7), 30, .3, .5, .6, ('hull_white', 'hull_white', 'hull_grey', 'hull_warm'), .02, x0); [L.tube(34.3, 33, x, x + 1.2, seg=72, mat='accent') for x in np.arange(x0 + 16, x1 - 8, 18)]
f_([(166, 10), (169, 20), (187, 20), (190, 10)], 'hull_grey'); L.cyl(4, 190, 222, 20, 'frame_white')
for x, r in ((198, 26), (205, 33), (213, 20)): L.torus(r, .8, x, seg=64, tube=8, mat='hull_white'); [L.rod((x, 0, 0), tuple(polar(a, r, x)[:3, 3]), .5, 6, 'frame_white') for a in range(0, 360, 60)]
f_([(220, 0), (222, 40), (233, 41), (242, 30), (250, 0)], 'ice'); L.panels(41.2, 223, 232, (0, 360), 2, 40, .4, .5, .5, ('K_ice', 'ice'), 0, 3); L.cyl(4, 246, 253, 20, 'hull_white', .5)
S.add(L, 'ship', 'ship', ex=(0, -60, 20), t=(0, .5))
# ---- 登船管、加料管
b = Builder()
for x in (-10, 40, 120): b.pipe([(x, 100, -80), (x, 74, -40), (x, 52, -4), (x, 35, 0)], 2.4, 16, 'glass_frost', bend=8); [b.torus(2.6, .3, 0) if 0 else None]
b.box((14, 12, 8), (40, 100, -84), 'hull_white', 1); S.add(b, 'gangway', 'gangway', ex=(0, 40, 20), t=(.05, .6))
b = Builder()
for x in (-135, -109): b.pipe([(x, 92, -84), (x, 66, -60), (x, 40, -22)], 1.6, 14, 'accent_blue', bend=8); b.sphere(13, (x + 6, 122, -74), 30, 'foil_gold')
b.pipe([(228, 96, -84), (228, 70, -50), (228, 40, -14)], 1.8, 14, 'K_ice', bend=8); S.add(b, 'supply', 'supply', ex=(0, 40, -20), t=(.05, .6))
# ---- 引船光、接駁船、牽引船
b = Builder(); [b.box((3, 3, 1.4), (x, -52, -87 + 0), 'light_green') for x in np.arange(-360, 361, 24)] if 0 else None
for x in np.arange(-360, 361, 30):
    for s, m in ((-70, 'light_green'), (-120, 'light_red')): b.sphere(1.0, (x, s, -70), 10, m); b.rod((x, s, -71), (x, s, -84), .3, 6, 'frame'); b.box((3, 3, 2), (x, s, -85), 'hull_dark', .3)
S.add(b, 'lane', 'lane', ex=(0, -60, -60), t=(.2, .8))
sh = KC.shuttle(5.2); pts = np.c_[rng.uniform(-300, 300, 46), rng.uniform(-130, -48, 46), rng.uniform(-50, 70, 46)]; S.inst(sh, xf(pts, rng.choice((0, 180, 170, 12, 90), 46)), 'shuttles', 'shuttle', ex=(0, -90, 0), t=(0, .5))
b = Builder()
for x, s in ((-262, 1), (268, -1)):
    for y in (-26, 20):
        with b.at(T(x, y, 34), R('z', 0 if s > 0 else 180)): b.box((22, 9, 8), (0, 0, 0), 'accent', 1.4); b.box((7, 7, 4), (3, 0, 5), 'hull_white', .8); b.box((6.4, 7.2, 1.6), (4, 0, 5.4), 'glass_dark', .2); [b.cyl(2.2, -14, -10, 18, 'light_blue') if t == 0 else b.tube(3, 2.2, -13, -10, seg=18, mat='hull_dark') for t in (0, 1)]
S.add(b, 'tug', 'tug', ex=(0, -30, 50), t=(0, .5))
# ---- 隔壁泊位的中型船 (只露出一截)：直徑 45 km
b = Builder(); 
with b.at(T(0, 470, 170)): b.lathe([(-430, 30), (-410, 190), (430, 215)], (120, 330), 120, 'hull_dark'); b.panels(216, -400, 420, (150, 325), 22, 30, 1.6, 2.6, .7, ('hull_grey', 'hull_dark', 'hull_warm', 'hull_grey'), .03, 8); [b.tube(222, 214, x, x + 7, (140, 325), 90, 'K_bronze') for x in (-250, 0, 250)]; b.greeble(219, -400, 420, (160, 300), 300, (4, 26), (1, 7), ('tech', 'hull_white', 'frame'), 5)
S.add(b, 'neighbour', 'neighbour', ex=(0, 160, 60), t=(.1, .7))
S.light((0, -60, 60), '#fff1da', 1., 200); S.light((-200, 80, -20), '#dfe9ff', .8, 130); S.light((200, 80, -20), '#fff1da', .8, 130)
S.view('hero', (0, 20, -20), 760, -62, 17, 34); S.view('ex', (0, 40, -30), 1080, -60, 18, 34, explode=1); S.view('close', (100, 0, 0), 250, -52, 12, 38)
