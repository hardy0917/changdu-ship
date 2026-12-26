"""P07 反物質引擎 (1u = 1 m)"""
from kit_p import *
glow('plasma_gam', '#ff7bd0', 5., .4); glow('plasma_gamcore', '#fff0fb', 9., .7); glow('P_anti', '#ff6ad5', 6.); glow('P_rad', '#ff3d16', 1.25); mt('P_w', '#5b5f63', 'brushed', 5, .55, 1.); mt('P_h2', '#a9d6ea', None, 4, .15, 0., opacity=.5); glow('P_coil', '#c48bff', 3.)
XA = -13.
def noz(b, a):
    for i, (x, r) in enumerate(((-15., 3.2), (-18, 4.6), (-21.5, 6.2), (-25.5, 8.), (-30., 10.))): k = .62 + i * .1; b.tube(r + k, r, x - k * .75, x + k * .75, a, 96, 'P_white', .1); b.tube(r + k * .8, r - .12, x - k * .3, x + k * .3, a, 96, 'copper'); b.torus(r + k + .04, .08, x, a, 96, 8, 'P_coil')
both(noz, 'coil', 'coil', (-9, 0, 0), (0, .8)); b = Builder()
for q in range(0, 360, 45):
    P = [polar(q, r, x)[:3, 3] for x, r in ((-11, 3.6), (-15., 4.), (-18, 5.5), (-21.5, 7.2), (-25.5, 9.1), (-30., 11.2))]
    if not 190 <= q < 350: b.pipe(P, .16, 10, 'P_steel')
S.add(b, 'coil_rib', 'coil', (-9, 0, 0), (0, .8)); b = Builder(); [b.pipe([polar(q, r, x)[:3, 3] for x, r in ((-11, 3.6), (-15., 4.), (-18, 5.5), (-21.5, 7.2), (-25.5, 9.1), (-30., 11.2))], .16, 10, 'P_steel') for q in (225, 270, 315)]; S.add(b, 'coil_rib_c', 'coil', (-9, 0, 0), (0, .8), cut=True)
both(lambda b, a: (b.sphere(3.4, (XA + 1.6, 0, 0), 64, 'P_w', a=a, t=.5), b.torus(3.4, .22, XA + 1.6, a, 72, 10, 'P_steel')) if False else (b.lathe([(-14.4, 2.4), (-13, 3.3), (-11.2, 3.5), (-9.6, 2.9), (-9., 1.2), (-9., .5), (-9.5, .5), (-9.6, 1.1), (-10., 2.4), (-11.3, 2.95), (-12.9, 2.75), (-14.2, 2.)], a, 72, 'P_w', closed=True), [b.torus(3.5, .16, x, a, 72, 8, 'P_steel') for x in (-11.2, -12.6)]), 'chamber', 'chamber', (-4, 0, 0), (0, .8))
b = Builder(); b.sphere(.9, (XA, 0, 0), 32, 'plasma_gamcore'); b.sphere(1.6, (XA, 0, 0), 32, 'plasma_gam'); plume(b, [(-46, 13.5), (-36, 10.4), (-26, 6.6), (-19, 3.6), (-14, 1.2)], 'plasma_gam', 64); plume(b, [(-42, 7.), (-28, 4.), (-19, 2.), (-14, .7)], 'plasma_gam', 48); plume(b, [(-40, .2), (-28, 1.3), (-14, .4)], 'plasma_gamcore', 32); S.add(b, 'plume', 'plume', (-19, 0, 0), (0, .8))
both(lambda b, a: (b.lathe([(-7.4, 4.6), (-7., 5.), (-5.6, 5.2), (-5.2, 4.8), (-5.2, .6), (-7.4, .6)], a, 96, 'P_w', closed=True), b.tube(5.0, .6, -5.15, -4.3, a, 96, 'P_white', .06), b.tube(4.8, .6, -4.25, -3.9, a, 96, 'P_dark', .04)), 'shield', 'shield', (0, 0, 0), (0, .8))
b = Builder(); b.truss((-3.9, 0, 0), (14, 0, 0), 2.6, 12, .12, 'P_steel'); b.truss((22, 0, 0), (33, 0, 0), 2.6, 7, .12, 'P_steel'); S.add(b, 'truss', 'truss', (0, 0, 0))
b = Builder(); rad = Builder()
for s in (-1, 1):
    for k in range(4): x = -1.6 + k * 3.7; rad.box((3.4, .22, 11.4), (x, 0, s * 8.6), 'P_rad', .04); [b.rod((x + d, .0, s * 2.7), (x + d, .0, s * 14.4), .11, 8, 'P_dark') for d in (-1.72, 1.72)]; [b.box((3.5, .3, .16), (x, 0, s * z), 'P_dark') for z in (2.9, 6., 9., 12., 14.35)]
    b.rod((-3.6, 0, s * 2.6), (11.6, 0, s * 2.6), .24, 12, 'P_steel'); b.rod((-3.6, 0, s * 14.5), (11.6, 0, s * 14.5), .16, 12, 'P_steel')
S.add(rad, 'radiator', 'radiator', (0, 9, 0), (0, .7)); S.add(b, 'radiator_f', 'radiator', (0, 9, 0), (0, .7))
CEN = (17.8, 0, 0)
def trap(b, a, y):
    with b.at(T(14.2, y, 0)): b.shell([(0, .7), (.3, 1.75), (6.7, 1.75), (7, .7)], .14, a, 48, 'P_white', 'P_gold'); [b.torus(1.8, .1, x, a, 48, 8, 'P_dark') for x in (.5, 2.4, 4.6, 6.5)]
def trap_in(b, y):
    with b.at(T(14.2, y, 0)):
        for x in np.linspace(.9, 6.1, 9): b.tube(1.42, 1.0, x - .2, x + .2, KEEP, 40, 'copper', .04)
        for x in np.linspace(1.2, 5.8, 8): b.tube(.92, .72, x - .14, x + .14, KEEP, 40, 'P_gold')
Y = (-4.2, 0, 4.2)
for i, y in enumerate(Y):
    e = (3, (y or .01) * 1.1, 0) if y else (3, 0, 0); both(lambda b, a: trap(b, a, y), f'trap{i}', 'trap', e, (0, .8), exc=(3, y * 1.1 - 3, 5)); b = Builder(); trap_in(b, y); S.add(b, f'trap_in{i}', 'trap', e, (0, .8)); b = Builder(); [b.sphere(.2 + .05 * (k % 2), (14.2 + x, y, 0), 16, 'P_anti') for k, x in enumerate(np.linspace(1.2, 5.8, 8))]; b.rod((15.2, y, 0), (20.2, y, 0), .03, 8, 'P_anti'); S.add(b, f'pellet{i}', 'pellet', (3, y * 1.1, 0), (0, .8))
b = Builder(); [b.beam((14, -5.6, z), (14, 5.6, z), .24, .24, 'P_steel') for z in (-1.9, 1.9)]; [b.beam((21.4, -5.6, z), (21.4, 5.6, z), .24, .24, 'P_steel') for z in (-1.9, 1.9)]; [b.rod((14, y, -1.9), (21.4, y, -1.9), .12, 8, 'P_steel') for y in (-5.6, -2.1, 2.1, 5.6)]; S.add(b, 'rack', 'trap', (3, 0, -5), (0, .8))
b = Builder(); b.tube(.42, .3, -10, 13.6, KEEP, 28, 'P_steel'); [b.torus(.46, .09, x, seg=28, tube=8, mat='copper') for x in np.arange(-9, 13.4, .9)]; b.box((1.6, 1.4, 1.4), (13., 0, 0), 'P_dark', .15); [b.pipe([(13.4, 0, 0), (13.7, y * .6, 0), (14.3, y, 0)], .2, 10, 'P_steel', bend=.4) for y in Y if y]; [b.sphere(.13, (x, 0, 0), 10, 'P_anti') for x in np.arange(-11, 12, 3.2)]; S.add(b, 'feed', 'feed', (0, -5.5, -5), (.1, .9))
def h2(b, a): b.sphere(4.3, (27.4, 0, 0), 72, 'P_white', a=a, t=.2); b.torus(4.35, .16, 27.4, a, 96, 8, 'P_orange')
both(h2, 'hydrogen', 'hydrogen', (9, 0, 0), (0, .8), exc=(9, -7, 0)); b = Builder(); b.sphere(4.02, (27.4, 0, 0), 56, 'P_h2', a=KEEP); b.pipe([(23.2, .8, 1.2), (21, 2.2, 3), (14, 2.2, 3), (2, 1.8, 1.8), (-8, 1.8, 1.8), (-10.4, .8, 2.2)], .16, 10, 'foil_silver', bend=1.5); S.add(b, 'h2_in', 'hydrogen', (9, 0, 0), (0, .8))
b = Builder(); b.tube(4.5, 3.9, -2.9, -1.7, KEEP, 72, 'copper', .08); [b.box((1.5, .7, .6), polar(q, 4.6, -2.3)[:3, 3], 'P_dark', .08) for q in range(0, 190, 24)]; b.pipe([(-2.3, 3.2, -2.6), (4, 2.6, -2.4), (12, 2.6, -2.4), (14, 3.4, -2.)], .16, 10, 'P_orange', bend=1.); S.add(b, 'generator', 'generator', (0, 6.5, -7), (0, .8))
b = Builder()
with b.at(T(36.6, 0, 0)): b.lathe([(-3.4, 1.4), (-3, 2.6), (1.6, 2.6), (3.2, 1.6), (4., .02)], seg=64, mat='P_white'); [b.torus(2.62, .1, x, seg=64, tube=8, mat='P_dark') for x in (-2.6, -.6, 1.4)]; b.boxes(polar(np.arange(0, 360, 30), 2.55, .4), (.7, .5, .12), 'light_warm'); b.boxes(polar(np.arange(15, 360, 30), 2.55, -1.6), (.7, .5, .12), 'light_warm')
with b.at(T(33.6, 0, 3.4), R('y', -40)): b.dish(1.5, .5, 'P_white', 'P_dark')
S.add(b, 'cabin', 'cabin', (13, 0, 0), (0, .8)); man((18, -9.4, -3.6), 160)
S.anchor('coil', (-25.5, 0, 9)); S.anchor('plume', (-38, 0, 11)); S.anchor('trap', (17.6, 4.2, 1.8)); S.anchor('pellet', (17.6, -4.2, .2)); S.anchor('radiator', (3, 0, 14)); S.anchor('shield', (-6.4, .4, 5.1)); S.anchor('chamber', (-11.4, .4, 3.5)); S.anchor('feed', (6, 0, .5)); S.anchor('generator', (-2.3, 1.6, 4.2)); S.anchor('hydrogen', (27.4, .5, 4.3)); S.anchor('cabin', (36.6, 0, 2.6))
S.light((-15, -3, 0), '#ff9ae0', 1.9, 16); S.light((17, -5, 3), '#ffe8f6', 1.1, 11); S.light((3, -6, 0), '#ff7a48', 1.2, 14); S.light((28, -7, 3), '#e8f0ff', .8, 12); look((-1, 0, 0), 108, az=-60, el=18, ex=1.35)
