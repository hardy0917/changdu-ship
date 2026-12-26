"""N01 雙叉艦艏：兩支艦艏夾著護衛光束的出口"""
import kit_n as K; from kit_n import *
h = K.begin('N01'); X1 = -6.; K.hull(-h, X1, 11, track=False, dors=False); K.spine(-h, X1); K.bulk(-h + .8); K.bulk(X1 - 1)
rng = np.random.default_rng(1)
# 兩支艦艏：每支是一條削尖的裝甲艇身
XS = [-9., 2, 14, 24, 32]; PW = [9.2, 8.2, 6.8, 5., 1.6]; PT = [10.5, 9.6, 7.6, 5.2, 2.6]; PB = [-14, -12.5, -9.5, -6.2, -1.5]
def prong(s): b = Builder(); K.dart(b, XS, PW, PT, PB, s * 12., rng, 'N_red' if s > 0 else 'N_blue', (4., 15.)); b.sphere(.55, (32.6, s * 12, .6), 14, 'N_red'); [b.box((3.4, .5, .4), (22.5, s * 12 + q, 6.2), 'N_dark', .1) for q in (-2.5, 0, 2.5)]; return b
S.add(prong(1), 'prow_k', 'prow', ex=(30, 22, -6), t=(0, .5), ext=True); S.add(prong(-1), 'prow_c', 'prow', ex=(30, -30, 6), t=(0, .5), cut=True, ext=True)
b = Builder(); [b.tube(3.3 - i * .12, 2.3 - i * .1, -4 + i * 5, -2.2 + i * 5, seg=60, mat='N_chrome' if i % 2 else 'copper', bevel=.12) for i in range(6)]; [b.torus(3.4 - i * .12, .13, -3 + i * 5, seg=60, tube=6, mat='N_flow') for i in range(6)]
for a in (45, 135, 225, 315): p = polar(a, 3.4)[:3, 3]; b.rod((-5, p[1], p[2]), (23, p[1] * .85, p[2] * .85), .24, 6, 'frame_white')
S.add(b, 'lens', 'lens', ex=(26, 0, 0), t=(.1, .7), ext=True)
b = Builder(); b.cyl(1.0, -h, 27, 28, 'plasma'); b.cyl(.45, -h, 44, 18, 'plasma_core', r2=.16); S.add(b, 'beam', 'beam', ext=True)
b = Builder()
for i in range(4):
    a = 45 + i * 90
    with b.at(polar(a, 9.5, -13), R('y', 28)): b.cyl(3.6, -.3, .3, 6, 'N_chrome', .1); b.cyl(3.2, .3, .5, 6, 'glass_dark'); b.torus(3.6, .18, .3, seg=6, tube=6, mat='N_orange'); b.truss((-.4, 0, 0), (-4, 0, 0), 1.2, 4, .1, 'frame_white')
S.add(b, 'mirror', 'mirror', ex=(-4, 14, 10), t=(.4, .95))
b = Builder()
for x in (0, 10, 20):
    r = 5.4 - x * .04
    for s in (-1, 1):
        with b.at(T(x, s * (12 - np.interp(x, XS, PW) - .3), -1.5)): b.box((3.4, 1.4, 5), (0, 0, 0), 'N_dark', .3); b.box((3.5, .4, 3.6), (0, -s * .6, 0), 'N_flow'); b.box((1, 1.6, 5.6), (0, 0, 0), 'N_orange', .1)
S.add(b, 'dust', 'dust', ex=(40, 0, 12), t=(0, .5), ext=True)
b = Builder()
for i, (y, z) in enumerate(((-11, 4), (-11, -6), (11, 4), (11, -6), (0, 8.5))):
    with b.at(T(-19, y, z)): b.box((4.4, 3.2, 2.4), (0, 0, 0), 'N_dark', .3); b.box((4.5, .4, .3), (0, -1.5, .4), 'N_white')
    with b.at(T(-16, y, z)): b.dish(1.9, .8, 'N_arm')
S.add(b, 'sensor', 'sensor', ex=(-4, 12, -10), t=(.3, .8))
b = Builder()
for i in range(5):
    a = 95 + i * 42
    with b.at(polar(a, 10.4, -12)): b.cyl(1.4, -4, 4, 20, 'foil_gold' if i % 2 else 'hull_white', .3); [b.tube(1.55, 1.3, x - .2, x + .2, seg=20, mat='copper') for x in (-3, 0, 3)]
S.add(b, 'cap', 'cap', ex=(-8, 6, -20), t=(.35, .9))
S.light((-14, -10, 4), '#dff0ff', 1., 18); S.light((10, 0, 0), '#9fc8ff', 1.4, 22)
S.view('hero', (4, 0, -2), 120, -40, 24, 34); S.view('cut', (0, 0, -2), 110, -62, 20, 34, cut=True); S.view('ex', (10, -4, 2), 230, -56, 20, 34, explode=1)
