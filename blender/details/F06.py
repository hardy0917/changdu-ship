"""F06 艦橋 (1u = 1 m)"""
import kit_n as K; from kit_n import *; from kit_alien import alien
rng = np.random.default_rng(6); R_ = 13.
A = np.linspace(8, 172, 60); arc = lambda r, A=A: [(r * math.cos(rad(a)), r * math.sin(rad(a))) for a in A]
b = Builder(); b.prism(arc(R_ + 1.2, np.linspace(0, 180, 60)) + [(-R_ - 1.2, -6), (R_ + 1.2, -6)], .5, 'floor', .03, -.5); b.prism(arc(6.6, np.linspace(0, 360, 60)[:-1]), .28, 'N_dark', .06); b.prism(arc(3.4, np.linspace(0, 360, 48)[:-1]), .24, 'N_arm2', .05, .28)
for r, m, z in ((6.4, 'N_flow', .3), (3.3, 'N_white', .53)): b.pipe([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, TAU, 80)], .035, 5, m)
S.add(b, 'floor', 'floor', ex=(0, 0, -5))
b = Builder()                                    # 觀景窗牆
for i in range(12):
    a0, a1 = 8 + i * 13.67, 8 + (i + 1) * 13.67; p0, p1 = np.array(arc(R_, [a0])[0]), np.array(arc(R_, [a1])[0])
    for z, h, m in ((0, 1.1, 'N_arm'), (5.6, 1.2, 'N_arm')): b.beam((*p0, z + h / 2), (*p1, z + h / 2), .5, h, m, .05)
    b.rod((*p0, 0), (p0[0] * .93, p0[1] * .93, 6.8), .16, 8, 'N_chrome'); b.beam((*(p0 * .99), 1.05), (*(p1 * .99), 1.05), .16, .08, 'N_flow')
b.rod((*arc(R_, [172])[0], 0), (*(np.array(arc(R_, [172])[0]) * .93), 6.8), .16, 8, 'N_chrome'); S.add(b, 'wall', 'wall', ex=(0, 9, 0), t=(0, .8))
b = Builder()
for i in range(12): p0, p1 = arc(R_ - .1, [8 + i * 13.67])[0], arc(R_ - .1, [8 + (i + 1) * 13.67])[0]; V = np.array([(*p0, 1.1), (*p1, 1.1), (p1[0] * .945, p1[1] * .945, 5.6), (p0[0] * .945, p0[1] * .945, 5.6)]); b.mesh(V, np.array([[0, 1, 2, 3]]), 'glass'); b.mesh(V, np.array([[3, 2, 1, 0]]), 'glass')
S.add(b, 'window', 'window', ex=(0, 14, 0), t=(0, .8))
b = Builder()                                    # 窗外：甲板與星光
b.prism([(-22, 15), (22, 15), (14, 44), (-14, 44)], .6, 'N_deck', .1, -3); [b.box((.3, 27, .1), (x, 29, -2.3), 'N_flow') for x in (-8, -3, 3, 8)]; [b.box((2.4, 6, 1.2), (x, y, -1.8), 'N_arm', .5) for x, y in ((-5.5, 24), (5.5, 28), (0, 33))]; [b.box((1.4, .3, .5), (x, y - 3.1, -1.7), 'N_win') for x, y in ((-5.5, 24), (5.5, 28), (0, 33))]
S.add(b, 'deck', 'deck', ex=(0, 22, -4), t=(0, .8))
b = Builder(); b.lathe([(0, 1.5), (.18, 1.6), (.9, 1.15), (1.05, 1.5), (1.16, 1.5), (1.16, 0)], seg=48, mat='N_dark') if False else None
with b.at(T(0, 0, .52), R('y', -90)): b.lathe([(0, 1.3), (.15, 1.35), (.75, .9), (.95, 1.55), (1.08, 1.6), (1.08, 0)], seg=48, mat='N_dark'); b.torus(1.5, .04, 1.1, seg=48, tube=6, mat='N_flow')
S.add(b, 'table', 'table', ex=(0, 0, 2.4), t=(.2, 1))
b = Builder()                                    # 全息：縮小的圖南號
with b.at(T(0, 0, 2.5), Sc(.0056)):
    for x0, x1, y0, y1, z0, z1 in ((-225, 220, -30, 30, -26, 14), (-105, 160, 2, 44, 14, 24), (-104, -40, 4, 40, 24, 38), (-190, -122, -58, -44, -5, 12), (-190, -122, 44, 58, -5, 12), (220, 258, -20, -5, -13, 10), (220, 258, 5, 20, -13, 10)): b.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), 'field', 4)
    b.sphere(9, (-202, 0, 0), 16, 'N_flow'); b.rod((-250, 0, 0), (-330, 0, 0), 6, 10, 'plasma', r2=1)
with b.at(T(0, 0, 2.5)): [b.pipe([(r * math.cos(t), r * math.sin(t), 0) for t in np.linspace(0, TAU, 60)], .012, 4, 'N_flow') for r in (1.45, 1.75)]
S.add(b, 'holo', 'holo', ex=(0, 0, 5), t=(.1, .9))
b = Builder()                                    # 十二座控制席
for i in range(12):
    a = 14 + i * 13.8; x, y = arc(9.4, [a])[0]
    with b.at(T(x, y, 0), R('z', a)): b.prism([(-.35, -.8), (.45, -.65), (.45, .65), (-.35, .8)], .82, 'N_arm', .06); ctx = b.at(T(-.05, 0, .92), R('y', -28)); ctx.__enter__(); b.box((.7, 1.4, .06), (0, 0, 0), 'N_dark', .02); b.box((.6, 1.25, .02), (0, 0, .045), 'screen'); ctx.__exit__(None, None, None); b.box((.5, .5, .1), (-1.15, 0, .5), 'fabric_grey', .04); b.box((.1, .5, .7), (-1.4, 0, .85), 'fabric_grey', .04); b.rod((-1.15, 0, 0), (-1.15, 0, .48), .06, 8, 'N_chrome')
S.add(b, 'console', 'console', ex=(0, 3, 3), t=(.1, .9))
b = Builder(); b.box((.8, .9, .16), (0, -4.6, .78), 'fabric_grey', .06); b.box((.16, .9, 1.2), (0, 0, 0), 'fabric_grey') if False else b.box((.9, .16, 1.2), (0, -5.05, 1.35), 'fabric_grey', .06); [b.box((.16, .8, .3), (s * .52, -4.6, 1.02), 'N_arm', .04) for s in (-1, 1)]; b.rod((0, -4.6, .2), (0, -4.6, .74), .14, 12, 'N_chrome'); b.prism([(1.2 * math.cos(t), -4.6 + 1.2 * math.sin(t)) for t in np.arange(0, TAU, TAU / 8)], .24, 'N_dark', .05)
S.add(b, 'chair', 'chair', ex=(0, -4, 1))
b = Builder(); pp = []
for i in range(12):
    a = 14 + i * 13.8; x, y = arc(8.35, [a])[0]
    if i in (2, 5, 9): alien(b, ('tall', 'cube', 'bird')[(2, 5, 9).index(i)], (x, y, 0), a)
    elif i in (1, 4, 6, 8, 11): person(b, (x, y, 0), a, 'sit', ('fabric_blue', 'N_dark', 'fabric_white')[i % 3], 'paint_dark') if False else person(b, (x + .1, y, 0), a, 'work', ('fabric_blue', 'paint_dark', 'fabric_white')[i % 3], 'paint_dark')
person(b, (-1.9, -1.4, .52), 40, 'stand', 'paint_dark', 'paint_dark'); person(b, (1.6, -1.9, .52), 120, 'stand', 'fabric_blue', 'paint_dark'); alien(b, 'tall', (2.2, .6, .52), 195); alien(b, 'crab', (-3.9, 3.0, .28), -35); alien(b, 'blob', (4.6, -2.6, .28), 150)
S.add(b, 'crew', 'crew', ex=(0, 0, 1.6), t=(.2, 1))
b = Builder()                                    # 頂上的警示燈環與狀態幕
for r, z in ((7.2, 7.2),): b.pipe([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, TAU, 70)], .16, 8, 'N_chrome'); [b.box((.9, .5, .18), (r * math.cos(t), r * math.sin(t), z - .2), 'N_red' if k % 2 else 'N_blue', .04) for k, t in enumerate(np.arange(0, TAU, TAU / 14))]; [b.rod((r * math.cos(t), r * math.sin(t), z), (R_ * .93 * math.cos(t), R_ * .93 * math.sin(t), 6.8), .06, 6, 'frame_white') for t in np.radians([20, 60, 90, 120, 160])]
S.add(b, 'siren', 'siren', ex=(0, 0, 8), t=(0, .7))
b = Builder()
for a in (50, 90, 130): x, y = arc(11.2, [a])[0]; ctx = b.at(T(x, y, 5.1), R('z', a - 90), R('x', 14)); ctx.__enter__(); b.box((3.8, .1, 1.5), (0, 0, 0), 'N_dark', .04); b.box((3.6, .04, 1.35), (0, -.07, 0), 'screen'); ctx.__exit__(None, None, None)
S.add(b, 'screen', 'screen', ex=(0, 4, 6), t=(0, .8))
b = Builder()
for s in (-1, 1): b.box((.4, 3, 3.2), (s * (R_ + .2), -4, 1.6), 'N_arm', .1); b.box((.44, 1.6, 2.4), (s * (R_ + .2), -4, 1.2), 'N_dark', .05); b.box((.5, 1.8, .1), (s * (R_ + .2), -4, 2.5), 'N_win')
S.add(b, 'door', 'door', ex=(0, -6, 0), t=(0, .8))
S.light((0, 0, 6), '#dff0ff', 1.4, 16); S.light((-8, 5, 4), '#8fdcff', .8, 12); S.light((8, 5, 4), '#8fdcff', .8, 12)
S.view('hero', (0, 2, 1.8), 34, -78, 24, 38); S.view('ex', (0, 5, 2), 62, -74, 22, 36, explode=1)
