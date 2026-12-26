"""P04 核脈衝：獵戶座計畫 (1u = 2 m)。板直徑 41 m、全高約 60 m"""
from kit_p import *
glow('plasma_blast', '#ffb066', 6., .4); glow('plasma_shock', '#8fb8ff', 3.5, .25); glow('plasma_fire', '#fff0d6', 9., .7); glow('P_win', '#ffd9a0', 4.)
rng = np.random.default_rng(4)
b = Builder(); b.lathe([(-15.4, 0), (-15.5, 4), (-15.35, 9.9), (-15.1, 10.3), (-14.7, 10.3), (-14.2, 6), (-13.8, 3), (-13.8, 0)], seg=128, mat='P_grey'); [b.torus(r, .09, x, seg=96, tube=8, mat='P_dark') for r, x in ((9.6, -14.6), (7.5, -14.35), (5.4, -14.1))]; b.boxes(polar(np.arange(36) * 10, 5.6, -14.5), (.5, .14, 4.4), 'P_steel'); S.add(b, 'plate', 'plate', (-8, 0, 0), (0, .8))
def bags(b, a):
    for i in range(6): b.torus(5.6 - .12 * i, .62, -13.1 + i * 1.02, a, 96, 18, 'P_black' if i % 2 else 'rubber'); b.tube(6.4, 4.9, -12.62 + i * 1.02, -12.52 + i * 1.02, a, 96, 'P_steel')
both(bags, 'bags', 'bags', (-4.6, 0, 0), (0, .8)); 
b = Builder(); b.tube(7.6, 1.2, -7.1, -6.5, seg=96, mat='P_steel', bevel=.08)
for i in range(6):
    p = polar(i * 60 + 30, 6.)[:3, 3]; Y = (p[1], p[2]); b.rod((-6.6, *Y), (-1.4, *Y), .34, 20, 'P_steel'); b.rod((-3.6, *Y), (2.2, *Y), .72, 24, 'P_orange'); b.rod((-3.7, *Y), (-3.3, *Y), .86, 24, 'P_dark'); b.rod((2., *Y), (2.4, *Y), .86, 24, 'P_dark')
S.add(b, 'piston', 'piston', (-1.6, 0, 0), (0, .8))
def hull(b, a):
    b.shell([(-2.2, 7.4), (-1.2, 8.6), (10.6, 8.6), (11.6, 7.8)], .22, a, 128, 'P_white', 'P_grey')
    for x in (-.8, 2., 4.8, 7.6, 10.3): b.torus(8.62, .13, x, a, 128, 8, 'P_dark')
    b.panels(8.6, -1., 10.4, a, 8, max(2, int(32 * (a[1] - a[0]) / 360)), .07, .1, .5, ('P_white', 'P_white', 'P_grey'), .1, 4)
both(hull, 'hull', 'hull', (0, 0, 13), (0, .6), exc=(0, -14, 0)); b = Builder(); [b.tube(8.35, .95, x - .1, x + .1, KEEP, 96, 'P_steel') for x in (-1.6, 2.4, 6.4, 10.6)]; S.add(b, 'floor', 'magazine', (1.6, 0, 0), (0, .8))
can = Builder(); can.cyl(.36, -.55, .55, 20, 'P_steel', .1); can.tube(.38, .3, -.3, -.1, seg=20, mat='P_orange'); can.cyl(.2, .55, .7, 14, 'P_gold')
A = [polar(q + k * 3, r, x) for x in (-.7, .55, 1.7, 3.3, 4.55, 5.7, 7.3, 8.55, 9.8) for k, r in enumerate((2.6, 3.6, 4.6, 5.6, 6.6, 7.6)) for q in np.arange(-6, 186, 60. / r)]; S.inst(can, A, 'units', 'magazine', (1.6, 0, 0), (0, .8)); A = [polar(q + k * 3, r, x) for x in (-.7, .55, 1.7, 3.3, 4.55, 5.7, 7.3, 8.55, 9.8) for k, r in enumerate((2.6, 3.6, 4.6, 5.6, 6.6, 7.6)) for q in np.arange(194, 346, 60. / r)]; S.inst(can, A, 'units_c', 'magazine', (1.6, -10, 0), (0, .8), cut=True)
both(lambda b, a: (b.tube(.9, .72, -13.8, 10.4, a, 40, 'P_steel'), [b.torus(.94, .1, x, a, 40, 8, 'copper') for x in np.arange(-6, 10, 1.2)]), 'tube', 'tube', (0, 0, -13.5), (.1, .9), exc=(0, 0, -13.5)); b = Builder()
for x in (-10, -4, 2, 8):
    with b.at(T(x, 0, 0)): b.cyl(.36, -.55, .55, 20, 'P_steel', .1); b.tube(.38, .3, -.3, -.1, seg=20, mat='P_orange')
S.add(b, 'tube_u', 'tube', (0, 0, -13.5), (.1, .9))
def crew(b, a): b.shell([(12.2, 8.), (13., 8.6), (18.4, 8.6), (20., 7.4), (23., 4.6), (25., 2.4), (25.6, 0.02)], .2, a, 128, 'P_white', 'P_grey'); [b.torus(8.64, .12, x, a, 128, 8, 'P_dark') for x in (13.1, 15.7, 18.3)]; Q = np.arange(a[0] + 5, a[1] - 3, 9.); [b.boxes(polar(Q, 8.55, x), (.75, .7, .12), 'P_win') for x in (14.4, 17.)]
both(crew, 'crew', 'crew', (9, 0, 0), (0, .8), exc=(9, -12, 0)); b = Builder()
for x in (12.6, 15.2, 17.8, 20.4): b.tube(np.interp(x, [12, 18.4, 20, 23], [8.2, 8.3, 7.2, 4.3]), .6, x - .1, x + .06, KEEP, 96, 'floor')
b.cyl(.62, 12.4, 22, 28, 'P_steel')
for x in (12.7, 15.3, 17.9):
    for q in np.arange(0, 185, 20.):
        r = rng.uniform(3, 6.8)
        with b.at(polar(q + rng.uniform(-6, 6), r, x), R('y', 90)): b.box((1.1, .8, .5), (0, 0, .3), ('P_dark', 'wood', 'fabric_blue', 'tech')[rng.integers(4)], .06); b.box((.9, .08, .5), (0, .3, .8), 'screen')
    b.torus(5., .06, x + 2.3, KEEP, 64, 6, 'light_warm')
pr = Builder()
with pr.at(R('y', 90), Sc(.5)): person(pr, (0, 0, 0), 0, 'stand', 'paint_orange', 'paint_white')
S.add(b, 'decks', 'crew', (9, 0, 0), (0, .8)); S.inst(pr, [polar(q, r, x + .08) for x in (12.65, 15.25, 17.85) for q, r in zip(rng.uniform(0, 180, 9), rng.uniform(1.6, 7.4, 9))], 'folk', 'crew', (9, 0, 0), (0, .8))
b = Builder(); [(b.rod(polar(i * 60, 8.2, 11.4)[:3, 3], polar(i * 60 + 30, 8.2, 12.6)[:3, 3], .16, 10, 'P_steel'), b.rod(polar(i * 60, 8.2, 11.4)[:3, 3], polar(i * 60 - 30, 8.2, 12.6)[:3, 3], .16, 10, 'P_steel')) for i in range(6)]; S.add(b, 'joint', 'hull', (5, 0, 0), (0, .8))
b = Builder(); b.sphere(2.2, (-36, 0, 0), 32, 'plasma_fire'); b.sphere(4.4, (-36, 0, 0), 40, 'plasma_blast'); plume(b, [(-36, 1.4), (-28, 5.6), (-20, 9.2), (-16, 10.2)], 'plasma_blast', 56); plume(b, [(-34, .6), (-26, 3), (-19, 5.6), (-15.8, 6.5)], 'plasma_blast', 48); b.sphere(8., (-36, 0, 0), 48, 'plasma_shock'); S.add(b, 'blast', 'blast', (-14, 0, 0), (0, .8))
b = Builder()                                    # 雙層巴士：12 m 長、4.4 m 高
with b.at(T(-3, -9, -12)):
    b.box((6, 1.25, 1.9), (0, 0, 1.25), 'paint_red', .12); [b.box((5.5, 1.29, .42), (0, 0, z), 'glass_dark', .03) for z in (.98, 1.75)]; [b.box((.07, 1.31, .42), (x, 0, z), 'paint_red') for z in (.98, 1.75) for x in np.linspace(-2.2, 2.2, 6)]; b.box((.1, 1., .5), (3., 0, 1.7), 'glass_dark')
    for x in (-1.9, 1.9):
        for y in (-.55, .55):
            with b.at(T(x, y, .35), R('z', 90)): b.cyl(.35, -.14, .14, 20, 'rubber', .05); b.cyl(.17, -.16, .16, 14, 'P_steel')
S.add(b, 'bus', 'bus'); S.anchor('bus', (-3, -9, -9.8))
S.anchor('plate', (-14.6, 0, 9.8)); S.anchor('blast', (-36, 0, 4)); S.anchor('hull', (4, 1.2, 8.7)); S.anchor('crew', (19, 0, 8.)); S.anchor('bags', (-10, .2, 6.)); S.anchor('piston', (-2.2, 3, 5.6)); S.anchor('magazine', (6, 0, 5.)); S.anchor('tube', (-8, 0, .9))
S.light((-22, -4, 0), '#ffb878', 2., 26); S.light((5, -5, 2), '#fff0dc', 1.2, 14); S.light((16, -4, 3), '#ffdcae', 1.2, 12); look((-5, 0, 0), 92, az=-52, el=16, ex=1.45, exat=(-2, 0, 0))
