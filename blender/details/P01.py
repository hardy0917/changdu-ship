"""P01 化學火箭：甲烷＋液氧引擎 (1u = 0.25 m)"""
from kit_p import *
glow('plasma_meth', '#ff9d57', 5., .4); glow('plasma_methcore', '#a9c8ff', 6., .5); mt('P_lox', '#6fb4e8', None, 4, .15, 0., opacity=.55); mt('P_ch4', '#d9b45a', None, 4, .15, 0., opacity=.55)
B = bell_prof(7, .6, 2.8); C = [(.35, .72), (.8, .98), (1.2, 1.1), (3., 1.1)]; W = B + C
def bell(b, a):
    b.shell(W, .1, a, 96, 'P_bronze', 'copper'); ribs(b, [(x, r + .03) for x, r in W], a, 84, .055, 'P_bronze')
    for x in (-6.9, -5.4, -4., -2.7, -1.6): b.torus(np.interp(x, [p[0] for p in B], [p[1] for p in B]) + .08, .1 if x > -6 else .2, x, a, 96, 10, 'P_steel')
both(bell, 'bell', 'bell', (-7, 0, 0), (0, .8))
def cham(b, a): b.tube(1.36, 1.14, .9, 3., a, 64, 'P_dark', .05); [b.torus(1.38, .09, x, a, 64, 8, 'P_steel') for x in (1.1, 1.6, 2.1, 2.6)]; b.tube(1.75, 1.14, 2.85, 3.1, a, 64, 'P_steel', .04)
both(cham, 'chamber', 'chamber', (-3.4, 0, 0), (0, .8)); b = Builder(); b.boxes(polar(np.arange(24) * 15, 1.6, 3.12), (.18, .13, .13), 'P_dark'); S.add(b, 'bolts', 'chamber', (-3.4, 0, 0), (0, .8))
b = Builder(); b.cyl(1.12, 3.12, 3.3, 48, 'copper', .03); pts = [(r, i * 360 / n) for r, n in ((.0, 1), (.25, 6), (.48, 12), (.71, 18), (.94, 26)) for i in range(n)]; b.boxes(np.array([polar(a, r, 3.12) for r, a in pts]) @ R('y', 90), (.09, .09, .2), 'P_gold'); b.lathe([(3.3, 1.12), (3.75, .85), (3.95, .5)], seg=48, mat='P_steel'); S.add(b, 'injector', 'injector', (-1.0, 0, 0), (0, .8))
def pump(b, a, r, x0, x1, m): L = x1 - x0; b.lathe([(x0, r * .55), (x0 + L * .08, r), (x0 + L * .3, r), (x0 + L * .36, r * .72), (x0 + L * .5, r * .72), (x0 + L * .56, r * 1.1), (x0 + L * .8, r * 1.1), (x0 + L * .9, r * .62), (x1, r * .55), (x1, r * .45), (x0 + L * .88, r * .52), (x0 + L * .78, r * .98), (x0 + L * .58, r * .98), (x0 + L * .5, r * .6), (x0 + L * .36, r * .6), (x0 + L * .28, r * .88), (x0 + L * .1, r * .88), (x0, r * .45)], a, 48, m, closed=True); [b.torus(r * 1.04, r * .06, x0 + L * q, a, 48, 8, 'P_steel') for q in (.12, .28)]; [b.torus(r * 1.13, r * .06, x0 + L * q, a, 48, 8, 'P_steel') for q in (.58, .78)]
def guts(b, r, x0, x1): L = x1 - x0; b.cyl(r * .13, x0, x1, 16, 'P_steel'); wheel(b, x0 + L * .16, r * .84, 26, L * .06); wheel(b, x0 + L * .24, r * .84, 26, L * .05, pitch=-32); wheel(b, x0 + L * .66, r * .94, 9, L * .14, 'P_gold', pitch=20); b.lathe([(x0 + L * .74, r * .3), (x0 + L * .92, r * .12)], seg=24, mat='P_gold')
E1 = (3.4, 0, 0)
both(lambda b, a: pump(b, a, 1.15, 4., 7.4, 'P_grey'), 'oxpump', 'oxpump', (1.6, 0, 0), (0, .8)); b = Builder(); guts(b, 1.15, 4., 7.4); S.add(b, 'oxpump_in', 'oxpump', (1.6, 0, 3.6), (.3, 1))
F = T(-.4, -2.9, 1.2)
def fp(b, a):
    with b.at(F): pump(b, a, .95, 1.8, 5.6, 'P_white')
both(fp, 'fuelpump', 'fuelpump', (0, -4.6, 1.), (0, .7)); b = Builder()
with b.at(F): guts(b, .95, 1.8, 5.6)
S.add(b, 'fuelpump_in', 'fuelpump', (0, -4.6, 4.2), (.2, 1))
b = Builder()
for p, m in (((3.6, 1.9, -1.1), 'P_orange'), ((3.6, 1.9, 1.3), 'P_dark')):
    with b.at(T(*p)): b.lathe(dome(.62, -1.1, 1.1, .5), seg=32, mat=m); b.torus(.66, .08, 0, seg=32, tube=8, mat='P_steel'); b.cyl(.14, 1., 1.4, 12, 'P_gold')
S.add(b, 'preburner', 'preburner', (0, 5.2, 0), (0, .8))
b = Builder(); b.pipe([(1.7, -2.9, 1.2), (.6, -2.9, 1.2), (.2, -1.7, .9), (.7, -.9, .6)], .24, 14, 'P_steel', bend=.7); b.pipe([(-6.9, -2.2, -2.0), (-4, -2.9, -2.0), (0, -2.9, -.6), (1.4, -2.9, .5)], .17, 12, 'P_steel', bend=.9); b.pipe([(5.2, -2.9, 1.2), (7.2, -2.9, 1.2), (9, -2.2, 1.6), (10.6, -2.2, 1.6)], .34, 16, 'foil_silver', bend=.8); b.pipe([(4.7, 1.9, -1.1), (5.6, 1.6, -1.1), (6., .8, -.7)], .24, 12, 'P_steel', bend=.5); b.pipe([(4.7, 1.9, 1.3), (5.2, 1.2, 1.7), (5.2, -1.8, 1.9), (4.8, -2.7, 1.6)], .18, 12, 'P_steel', bend=.6)
[b.pipe([(3.2, 1.3 * math.sin(q), 1.3 * math.cos(q)), (4.2, 1.9 * math.sin(q), 1.9 * math.cos(q)), (5.6, 1.2 * math.sin(q + .5), 1.2 * math.cos(q + .5))], .06, 8, m, bend=.4) for q, m in ((.4, 'copper'), (1., 'P_steel'), (2.2, 'copper'), (3., 'P_gold'), (5.6, 'P_steel'))]; S.add(b, 'pipes', 'pipes', (0, -2.6, -4.4), (0, .8))
b = Builder(); b.box((.5, 1.1, 1.1), (7.75, 0, 0), 'P_dark', .12); b.sphere(.46, (8.2, 0, 0), 24, 'P_steel'); b.cyl(.85, 8.4, 8.9, 32, 'P_dark', .08)
for q in (20, 110): p, e = polar(q, 1.5, 2.9)[:3, 3], polar(q, 2.6, 8.7)[:3, 3]; m_ = p + (e - p) * .55; b.rod(p, m_, .09, 12, 'P_steel'); b.rod(m_, e, .2, 16, 'P_orange'); b.sphere(.17, p, 12, 'P_steel'); b.sphere(.22, e, 12, 'P_steel')
S.add(b, 'gimbal', 'gimbal', E1, (0, .8))
b = Builder(); [b.rod(polar(i * 30, .8, 8.7)[:3, 3], polar(i * 30 + s * 15, 4.1, 11.1)[:3, 3], .09, 8, 'P_steel') for i in range(12) for s in (-1, 1)]; b.torus(4.1, .16, 11.1, seg=72, tube=10, mat='P_steel'); S.add(b, 'mount', 'gimbal', E1, (0, .8))
def tank(x0, x1, e, part, liq, m):
    both(lambda b, a: (b.shell(dome(4.2, x0, x1, 1.6), .14, a, 96, m, 'P_steel'), [b.torus(4.14, .1, x, a, 96, 8, 'P_grey') for x in np.arange(x0 + 1.8, x1 - 1.4, 1.1)]), part, part, e, (0, .9))
    b = Builder(); b.lathe([p for p in dome(4.02, x0 + .16, x1 - .16, 1.5)], KEEP, 72, liq); S.add(b, part + '_liq', part, e, (0, .9))
    b = Builder(); [b.tube(4., 3.2, x - .05, x + .05, KEEP, 64, 'P_steel') for x in np.arange(x0 + 2.2, x1 - 1.6, 1.3)]; S.add(b, part + '_baffle', part, e, (0, .9))
tank(10.6, 18.6, (6.4, 0, 0), 'lox', 'P_lox', 'P_white'); tank(18.9, 25.2, (10, 0, 0), 'ch4', 'P_ch4', 'P_white')
b = Builder(); plume(b, [(-23, .3), (-18, 2.4), (-12, 3.3), (-8, 3.1), (-6.8, 2.55)], 'plasma_meth'); plume(b, [(-20, .1), (-14, 1.6), (-9, 2.2), (-6.8, 2.2)], 'plasma_meth'); S.add(b, 'flame', 'flame', (-13, 0, 0), (0, .8)); b = Builder()
for i, x in enumerate((-8.2, -10.8, -13.2, -15.4)): k = 1 - i * .2; plume(b, [(x - 1.2 * k, .05), (x, 1.1 * k), (x + 1.2 * k, .05)], 'plasma_methcore', 28)
b.lathe([(-7, 1.7), (-3, 1.), (0, .5), (1.2, .9), (3, .95)], KEEP, 32, 'plasma_methcore'); S.add(b, 'flame_core', 'flame', (-13, 0, 0), (0, .8))
man((1.5, -4.5, -11.5), 160, 4.); S.anchor('bell', (-4.6, 0, 2.5)); S.anchor('flame', (-13, 0, 2.6)); S.anchor('chamber', (2., .3, 1.4)); S.anchor('lox', (14.6, 0, 4.2)); S.anchor('ch4', (22, 0, 4.2)); S.anchor('injector', (3.4, 0, 1.0))
S.light((1.5, -1, 0), '#ffb070', 1.4, 9); S.light((-10, -2, 0), '#ffab66', 1.6, 16); S.light((14, -3, 1), '#e8f0ff', .8, 12); look((2, 0, 0), 56, exat=(1, 0, 0), ex=1.35)
