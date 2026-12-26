"""F07 入境大廳 (1u = 1 m)"""
import kit_n as K; from kit_n import *; from kit_alien import alien, KINDS
rng = np.random.default_rng(7); W, D = 40., 24.
b = Builder(); b.box((W, D, .4), (0, 0, -.2), 'paint_white', .05); [b.box((.06, D - 2, .02), (x, 0, .01), 'N_chrome') for x in np.arange(-18, 19, 4)]; [b.box((W - 2, .06, .02), (0, y, .01), 'N_chrome') for y in np.arange(-10, 11, 4)]
for k, (x, m) in enumerate(((-13, 'N_blue'), (-4.4, 'N_white'), (4.4, 'N_white'), (13, 'N_red'))): b.box((.18, 13, .03), (x, -3.4, .02), m)
S.add(b, 'floor', 'floor', ex=(0, 0, -5))
b = Builder(); b.box((W, .6, 10), (0, D / 2, 5), 'paint_white', .05)
for i in range(5): x = -16 + i * 8; b.pipe([(x - 2.6, D / 2 - .4, 0), (x - 2.6, D / 2 - .4, 4), (x, D / 2 - .4, 6.2), (x + 2.6, D / 2 - .4, 4), (x + 2.6, D / 2 - .4, 0)], .22, 8, 'N_chrome', bend=2.4, bn=8); b.box((4.6, .1, 5), (x, D / 2 - .34, 2.5), 'N_win' if i != 2 else 'field'); b.box((.1, .16, 5), (x, D / 2 - .42, 2.5), 'N_dark')
S.add(b, 'gate', 'gate', ex=(0, 8, 0), t=(0, .8))
b = Builder()                                    # 查驗櫃檯：蛋形，機器和人一起
for i in range(4):
    x = -12.9 + i * 8.6
    with b.at(T(x, 3, 0)): b.prism([(1.9 * math.cos(t), 1.2 * math.sin(t)) for t in np.arange(0, TAU, TAU / 36)], 1.08, 'N_arm', .12); b.prism([(2.05 * math.cos(t), 1.35 * math.sin(t)) for t in np.arange(0, TAU, TAU / 36)], .08, 'N_dark', .02, 1.08); [b.box((.7, .05, .45), (s * .7, .1, 1.45), 'screen') for s in (-1, 1)]; b.pipe([(1.92 * math.cos(t), 1.22 * math.sin(t), .5) for t in np.linspace(0, TAU, 50)], .03, 5, 'N_flow')
S.add(b, 'counter', 'counter', ex=(0, 0, 2.4), t=(.1, 1))
b = Builder()
for i in range(4): x = -12.9 + i * 8.6; b.box((3.4, .16, .8), (x, 3, 4.1), 'N_dark', .04); b.box((3.2, .04, .66), (x, 2.9, 4.1), 'data'); [b.rod((x + s * 1.4, 3, 4.5), (x + s * 1.4, 3, 9.6), .03, 5, 'N_chrome') for s in (-1, 1)]
S.add(b, 'sign', 'sign', ex=(0, 0, 7), t=(0, .7))
b = Builder()                                    # 全身掃描拱門
for i in range(4):
    x = -12.9 + i * 8.6 + 3.2
    with b.at(T(x, -1.2, 0)): b.pipe([(-1.1, 0, 0), (-1.1, 0, 2.7), (1.1, 0, 2.7), (1.1, 0, 0)], .16, 8, 'N_arm', bend=.7, bn=6); b.pipe([(-.95, 0, .1), (-.95, 0, 2.55), (.95, 0, 2.55), (.95, 0, .1)], .04, 5, 'N_flow', bend=.6, bn=6)
S.add(b, 'scan', 'scan', ex=(0, -2, 3), t=(.1, .9))
t = Builder(); k = 0
for i in range(4):
    x = -12.9 + i * 8.6 + 3.2
    for j in range(5):
        kd = KINDS[(k * 3 + i) % 7]; k += 1; alien(t, kd, (x + rng.uniform(-.35, .35), -2.8 - j * 1.75, 0), 90 + rng.uniform(-25, 25), ('N_dark', 'paint_blue', 'paint_orange', 'fabric_warm')[rng.integers(4)])
for x, y, kd in ((-17, -6, 'cone'), (-16.2, -6.6, 'cone'), (17.4, -7, 'crab'), (17.6, 7.6, 'bird'), (-17, 8, 'tank')): alien(t, kd, (x, y, 0), rng.uniform(0, 360), 'paint_blue')
S.add(t, 'traveler', 'traveler', ex=(0, -5, 1), t=(.2, 1))
b = Builder()
for i in range(4): x = -12.9 + i * 8.6; person(b, (x - .2, 3.2, 0), -90, 'work', 'paint_dark', 'paint_dark'); person(b, (x + 5.2, .2, 0), rng.uniform(150, 260), 'stand', 'paint_dark', 'paint_dark') if i < 3 else None
S.add(b, 'officer', 'officer', ex=(0, 2, 5), t=(.2, 1))
b = Builder()
for i in range(16): x, y = -12.9 + (i % 4) * 8.6 + 3.2 + rng.choice((-1, 1)) * rng.uniform(.8, 1.1), -3 - rng.uniform(0, 7); b.box((rng.uniform(.3, .7), rng.uniform(.25, .4), rng.uniform(.3, .8)), (x, y, 0), ('paint_orange', 'paint_blue', 'brass', 'paint_green', 'N_dark')[rng.integers(5)], .05, base=True)
S.add(b, 'luggage', 'luggage', ex=(0, -9, 0), t=(.1, .9))
b = Builder()
for i in range(3):
    x = -8.6 + i * 8.6
    with b.at(T(x, -6, 0)): b.box((1.3, 6.4, .42), (0, 0, 0), 'N_arm', .1, base=True); b.box((1.1, 6.2, .1), (0, 0, .42), 'fabric_grey', .03, base=True); [b.box((1.4, .1, .5), (0, y, .3), 'N_chrome', base=True) for y in (-2, 0, 2)]
S.add(b, 'bench', 'bench', ex=(0, -3, -2), t=(.1, .9))
b = Builder()
for i in range(9): x, y, z = rng.uniform(-16, 16), rng.uniform(-9, 7), rng.uniform(4.6, 7); b.sphere(.24, (x, y, z), 16, 'N_arm'); b.box((.1, .2, .1), (x + .2, y, z), 'N_red' if i % 2 else 'N_blue'); b.torus(.34, .03, 0, seg=20, tube=5, mat='N_dark') if False else b.prism([(x + .42 * math.cos(t), y + .42 * math.sin(t)) for t in np.arange(0, TAU, TAU / 14)], .04, 'N_dark', .005, z)
S.add(b, 'drone', 'drone', ex=(0, 0, 9), t=(0, .8))
b = Builder()                                    # 給水生旅客的水道
b.box((2.6, 20, 2.4), (18.3, 0, 0), 'glass', .1, base=True); b.box((2.4, 19.8, 2.1), (18.3, 0, .1), 'water', .05, base=True); b.box((2.8, 20.2, .2), (18.3, 0, 2.4), 'N_chrome', .05, base=True)
S.add(b, 'canal', 'canal', ex=(8, 0, 0), t=(0, .8))
b = Builder()
for i in range(5):
    x = -16 + i * 8; b.pipe([(x, D / 2 - .6, 9.7), (x, 0, 11.4), (x, -D / 2, 9.7)], .3, 8, 'N_arm', bend=6, bn=8)
for y in (-8, 0, 8): b.box((W - 3, .5, .1), (0, y, 10.1 if abs(y) > 3 else 10.9), 'light_white')
S.add(b, 'roof', 'roof', ex=(0, 0, 12), t=(0, .7))
S.light((-9, -4, 8), '#f4f8ff', 1.4, 24); S.light((9, -4, 8), '#f4f8ff', 1.4, 24)
S.view('hero', (0, -1, 2.4), 56, -68, 24, 36); S.view('ex', (0, 0, 2), 88, -66, 20, 36, explode=1)
