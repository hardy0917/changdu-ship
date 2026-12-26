"""P02 太陽能電推：離子引擎 (1u = 6 cm)"""
from kit_p import *
glow('plasma_xe', '#6fb6ff', 5., .4); glow('plasma_xecore', '#a99bff', 6., .5); glow('P_hot', '#ffb347', 5.); mt('P_cell', '#1d2f63', 'plate', 2.2, .28, .55); mt('P_xe', '#8fa8ff', None, 4, .1, 0., opacity=.5)
G = 3.
def grid(b, a, x, m, h): perf_ring(b, x, .12, G, 13, 72, a, .06, h, m); b.tube(G + .55, G, x - .09, x + .09, a, 72, 'P_steel', .03)
for i, (x, m, h) in enumerate(((-7.0, 'P_black', .72), (-7.45, 'P_steel', .6), (-7.9, 'P_black', .55))): both(lambda b, a: grid(b, a, x, m, h), f'grid{i}', 'grid', (-3.4 - 2.6 * i, 0, 0), (0, .8))
b = Builder(); [b.box((1.1, .3, .3), polar(q, G + .4, -7.45)[:3, 3], 'P_white', .06) for q in range(0, 360, 60)]; S.add(b, 'insul', 'grid', (-3.4, 0, 0), (0, .8))
def can(b, a): b.shell([(-6.8, 3.25), (-3.6, 3.25), (-2.2, 2.2), (-1.6, 1.3), (-1.6, .5)][::1], .12, a, 72, 'P_steel', 'P_grey')
both(can, 'chamber', 'chamber', (-1.4, 0, 0), (0, .8))
def mag(b, a):
    for x, r in ((-6.4, 3.42), (-5.2, 3.42), (-3.95, 3.42), (-2.5, 2.7)): n = 28; A = [q for q in np.arange(n) * 360 / n if a[0] <= q < a[1] or a[0] <= q - 360 < a[1]]; b.boxes(polar(np.array(A), r, x), (.42, .5, .28), 'P_dark'); b.tube(r + .36, r + .28, x - .26, x + .26, a, 72, 'P_orange')
both(mag, 'magnet', 'magnet', (0, 0, 5.4), (0, .7), exc=(0, -6, 0))
def shell(b, a): b.tube(4.35, 4.22, -6.9, -2., a, 72, 'P_white', .03); perf_ring(b, -2., 1.2, 4.3, 6, 60, a, .06, .6, 'P_steel'); [b.torus(4.36, .08, x, a, 72, 8, 'P_dark') for x in (-6.8, -4.5, -2.1)]
both(shell, 'case', 'case', (0, 0, 9.6), (0, .6), exc=(0, -10, 0))
b = Builder(); b.cyl(.42, -3.4, -.8, 24, 'P_gold', .05); b.tube(.55, .44, -3.6, -2.6, seg=24, mat='P_dark'); b.cyl(.2, -3.62, -3.4, 16, 'P_hot'); [b.torus(.5, .05, x, seg=24, tube=8, mat='copper') for x in np.arange(-2.4, -1.2, .16)]; S.add(b, 'cathode', 'cathode', (2.4, 0, 0), (.1, .9))
b = Builder()
with b.at(T(0, 0, 4.9)): b.cyl(.34, -7.8, -5.4, 20, 'P_gold', .05); b.cyl(.12, -7.95, -7.8, 12, 'P_hot'); b.box((1.2, .5, .5), (-5.9, 0, -.4), 'P_dark', .08); b.pipe([(-5.4, 0, 0), (-3.4, 0, .1), (-2.4, 0, -.6), (-1.4, 0, -.9)], .08, 8, 'copper', bend=.5)
S.add(b, 'neutral', 'neutral', (-4.6, 0, 5.2), (0, .8))
b = Builder()                                    # 衛星本體骨架
X0, X1, H = 0., 14., 5.6
for y in (-H, H):
    for z in (-H, H): b.beam((X0, y, z), (X1, y, z), .4, .4, 'P_steel', .05)
for x in (X0, X1 / 2, X1):
    for s in (-H, H): b.beam((x, -H, s), (x, H, s), .32, .32, 'P_steel', .05); b.beam((x, s, -H), (x, s, H), .32, .32, 'P_steel', .05)
for s in (-H, H): b.rod((X0, s, -H), (X1 / 2, s, H), .1, 8, 'P_steel'); b.rod((X1 / 2, s, H), (X1, s, -H), .1, 8, 'P_steel')
[b.rod(polar(q, 4.2, -2.)[:3, 3], (0, *(np.array([math.sin(math.radians(q)), math.cos(math.radians(q))]) * 7.2).clip(-H, H)), .13, 8, 'P_steel') for q in range(45, 360, 90)]; S.add(b, 'frame', 'frame', None)
b = Builder(); b.box((X1 - .6, .12, 2 * H - .6), ((X0 + X1) / 2, H + .1, 0), 'foil_gold'); b.box((X1 - .6, 2 * H - .6, .12), ((X0 + X1) / 2, 0, -H - .1), 'foil_gold'); b.box((.12, 2 * H - .6, 2 * H - .6), (X1 + .15, 0, 0), 'foil_gold'); S.add(b, 'skin', 'frame', (0, 6, -5), (0, .7)); b = Builder(); b.box((X1 - .6, .12, 2 * H - .6), ((X0 + X1) / 2, -H - .1, 0), 'foil_gold'); b.box((X1 - .6, 2 * H - .6, .12), ((X0 + X1) / 2, 0, H + .1), 'foil_gold'); S.add(b, 'skin_c', 'frame', (0, -8, 6), (0, .7), cut=True)
Q = T(4.8, 0, 0)
def xt(b, a):
    with b.at(Q): b.sphere(4.2, seg=64, mat='P_gold', a=a, t=.2)
both(xt, 'xenon', 'xenon', (0, 0, -12), (0, .8), exc=(0, -5, -12)); b = Builder()
with b.at(Q): b.sphere(3.95, seg=48, mat='P_xe', a=KEEP); b.torus(4.25, .14, 0, seg=64, tube=8, mat='P_steel'); b.cyl(.4, -4.7, -4.1, 16, 'P_steel')
S.add(b, 'xenon_in', 'xenon', (0, 0, -12), (0, .8)); b = Builder(); b.pipe([(.2, 0, 0), (-.9, 0, 0), (-1.2, 1.2, .8), (-2.2, 2.6, 1.6)], .12, 10, 'P_steel', bend=.4); b.box((.8, .8, .8), (-.6, 0, 0), 'P_dark', .1); S.add(b, 'valve', 'xenon', (3.2, 0, -3), (.1, .9))
b = Builder(); b.box((3.6, 8.6, 7.6), (11.6, 0, 0), 'P_dark', .2); [b.box((3.7, 8.7, .14), (11.6, 0, z), 'P_steel') for z in np.linspace(-3.2, 3.2, 9)]
with b.at(T(11.6, -4.35, 0), R('x', 90)): b.greeble_plane(3.2, 6.8, 60, (.2, .9), (.08, .4), ('tech', 'copper', 'P_dark'), 3); b.box((.5, 5., .1), (1., 0, .3), 'N_win')
b.pipe([(9.8, 2, 3), (8, 3, 5), (1, 3, 5), (-2.4, 2.4, 3.2)], .16, 10, 'P_orange', bend=1.); b.pipe([(9.8, 1.4, 3), (8, 2.4, 5), (1, 2.4, 5), (-2.4, 1.6, 3.4)], .16, 10, 'copper', bend=1.); S.add(b, 'ppu', 'ppu', (9, 0, 0), (0, .8))
for s in (-1, 1):                                # 太陽能板：實際更長，只畫兩節
    b = Builder(); b.rod((7, s * 5.6, 0), (7, s * 9, 0), .4, 16, 'P_steel'); b.cyl(.01, 0, .02, 3, 'P_steel')
    for k in range(2):
        y = s * (9 + 10.6 * k + 5.1); b.box((14, 10., .22), (7, y, 0), 'P_grey', .05); [b.boxes(xf(np.array([(.9 + i * 1.36 * 1., y - 4.35 + j * 1.24, .12) for i in range(10) for j in range(8)])), (1.26, 1.14, .05), 'P_cell')]
        [b.rod((x, y + s * 4.9, 0), (x, y + s * 5.8, 0), .16, 8, 'P_dark') for x in (3, 11)]
    S.add(b, f'solar{s}', 'solar', (0, s * 7, 0), (0, .8))
b = Builder(); plume(b, [(-36, 7.2), (-26, 5.2), (-15, 3.6), (-8, 2.9)], 'plasma_xe'); plume(b, [(-32, 4.4), (-20, 3), (-8, 2.2)], 'plasma_xe'); plume(b, [(-30, .4), (-18, 1.5), (-8, 1.6)], 'plasma_xecore'); S.add(b, 'beam', 'beam', (-11, 0, 0), (0, .8)); b = Builder(); b.lathe([(-6.7, 2.8), (-4, 2.7), (-2.6, 1.6)], KEEP, 40, 'plasma_xecore'); S.add(b, 'discharge', 'beam', (-1.4, 0, 0), (0, .8))
b = Builder(); [b.box((4.95, 3.5, .03), (-8 + i * .22, -13 + i * .16, -7 + i * .34), 'paint_white') for i in range(5)]; S.add(b, 'paper', 'paper', (0, -2, -2), (0, .8)); S.anchor('paper', (-7.6, -12.7, -5.6))
S.anchor('beam', (-22, 0, 4)); S.anchor('grid', (-7.4, 0, 3.4)); S.anchor('magnet', (-5.2, .8, 3.6)); S.anchor('case', (-3, 1.4, 4.2)); S.anchor('solar', (7, 18, .3)); S.anchor('chamber', (-4.6, 0, 3.1)); S.anchor('cathode', (-1.4, 0, .5))
S.light((-5, -2, 0), '#8fc0ff', 1.3, 8); S.light((6, -4, 3), '#fff0dc', 1., 14); S.light((-16, -3, 0), '#7fb4ff', 1.2, 16); look((-2, 0, 0), 84, az=-62, el=24, ex=1.35)
