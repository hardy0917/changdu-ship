"""P03 核分裂熱火箭 (1u = 0.4 m)：反應爐把液氫加熱後噴出"""
from kit_p import *
glow('P_fuel', '#ff6a1f', 3.4); glow('P_fuel2', '#ffa14d', 4.6); glow('plasma_h', '#ff8f7a', 4., .4); glow('plasma_h2', '#ffd9c8', 5., .5); mt('P_lh2', '#a9d6ea', None, 4, .15, 0., opacity=.5); mt('P_be', '#b9bfae', 'brushed', 5, .7, .7)
B = bell_prof(7.4, .55, 3.1, x=-1.)
def bell(b, a):
    b.shell(B + [(-.6, .75), (.1, 1.7), (.6, 2.3)], .11, a, 96, 'P_grey', 'P_dark'); ribs(b, [(x, r + .03) for x, r in B], a, 72, .06, 'P_steel')
    for x in (-8.3, -6.4, -4.7, -3.1): b.torus(np.interp(x, [p[0] for p in B], [p[1] for p in B]) + .08, .11 if x > -8 else .22, x, a, 96, 10, 'P_steel')
both(bell, 'bell', 'bell', (-6, 0, 0), (0, .8))
both(lambda b, a: (b.tube(3.3, 3.12, .4, 6.4, a, 96, 'P_white', .04), b.tube(3.75, 2.4, .3, .62, a, 96, 'P_steel', .05), b.tube(3.75, 3.1, 6.2, 6.5, a, 96, 'P_steel', .05), [b.torus(3.34, .09, x, a, 96, 8, 'P_dark') for x in (1.6, 2.8, 4., 5.2)]), 'vessel', 'vessel', (0, 0, 9.4), (0, .6), exc=(0, -9, 0))
def refl(b, a): [b.tube(3.02, 2.2, .75, 6.05, (q + .4, q + 11.6), 8, 'P_be') for q in np.arange(a[0], a[1], 12.) if (q - 6) % 30 > 11.9 or True]
both(refl, 'reflector', 'reflector', (0, 0, 5.2), (.1, .8), exc=(0, -5, 0))
b = Builder(); bc = Builder()
for i in range(12):
    q = i * 30.
    with (bc if 190 <= q < 350 else b).at(polar(q, 2.62)): w = bc if 190 <= q < 350 else b; w.cyl(.44, .6, 6.2, 28, 'P_steel', .04); w.tube(.47, .4, .7, 6.1, (120, 240), 20, 'P_black'); w.cyl(.14, 6.2, 7.2, 12, 'P_gold'); w.box((.5, .5, .5), (7.3, 0, 0), 'P_orange', .08)
S.add(b, 'drum', 'drum', (0, 0, -6.4), (.05, .85)); S.add(bc, 'drum_c', 'drum', (0, -7, 0), (.05, .85), cut=True)
hexp = lambda s: [(s * math.cos(math.radians(60 * i + 30)), s * math.sin(math.radians(60 * i + 30))) for i in range(6)]
P = [(.262 * (i + .5 * (j % 2)), .227 * j) for i in range(-9, 10) for j in range(-10, 11)]; P = [p for p in P if math.hypot(*p) < 1.98]
def rodset(keep, name, m, ln, cut):
    pb = Builder()
    with pb.at(R('y', 90)): pb.prism(hexp(.135), ln, m, .02)
    A = [T(.8, y, z) for y, z in P if ((-10 <= (math.degrees(math.atan2(y, z)) + 360) % 360 < 190 or (math.degrees(math.atan2(y, z)) + 360) % 360 >= 350) == keep) and ((int(abs(y * 91) + abs(z * 57)) % 6 == 0) == (m == 'P_dark'))]
    S.inst(pb, A, name, 'fuel', None if keep else (0, -4, 0), (0, 1), cut=cut)
for keep in (True, False):
    for m in ('P_fuel', 'P_dark'): rodset(keep, f'fuel_{m}_{int(keep)}', m, 5.3, not keep)
b = Builder(); [b.torus(2.1, .05, x, KEEP, 64, 8, 'P_steel') for x in np.arange(1., 6.2, .8)]; pts = np.array([T(6.13, y, z) @ R('y', 90) for y, z in P]); b.boxes(pts, (.05, .05, .02), 'P_black'); S.add(b, 'band', 'fuel', None)
def shield(b, a): b.tube(2.9, .5, 7.7, 8.2, a, 64, 'P_dark', .05); b.tube(2.7, .5, 8.25, 9.0, a, 64, 'P_white', .05); b.tube(2.5, .5, 9.05, 9.3, a, 64, 'P_dark', .05)
both(shield, 'shield', 'shield', (4, 0, 0), (0, .8)); 
def pump(b, a):
    with b.at(T(9.9, 0, 0)): b.lathe([(0, .5), (.3, 1.25), (1.2, 1.25), (1.5, .8), (2.1, .8), (2.4, 1.2), (3.2, 1.0), (3.5, .5), (3.5, .38), (3.1, .86), (2.4, 1.06), (2.1, .66), (1.5, .66), (1.1, 1.1), (.4, 1.1), (0, .38)], a, 48, 'P_grey', closed=True); [b.torus(1.3, .08, x, a, 48, 8, 'P_steel') for x in (.3, 1.2)]
both(pump, 'pump', 'pump', (7, 0, 0), (0, .8), exc=(7, 0, 0)); b = Builder(); b.cyl(.16, 9.6, 13.5, 16, 'P_steel'); wheel(b, 10.6, 1.05, 24, .3); wheel(b, 11., 1.05, 24, .24, pitch=-32); wheel(b, 12.6, 1.0, 9, .6, 'P_gold', pitch=20); S.add(b, 'pump_in', 'pump', (7, 0, 0), (0, .8))
b = Builder(); [b.pipe([(12.2, .9 * math.sin(q), .9 * math.cos(q)), (11.4, 3.6 * math.sin(q), 3.6 * math.cos(q)), (6, 4.1 * math.sin(q), 4.1 * math.cos(q)), (-1.5, 4. * math.sin(q), 4. * math.cos(q)), (-8.2, 3.3 * math.sin(q), 3.3 * math.cos(q))], .2, 12, 'foil_silver', bend=1.2) for q in (.5, 2.4)]; b.pipe([(6.4, 0, 3.4), (8.2, 0, 3.6), (11.3, 0, 1.4)], .16, 12, 'P_orange', bend=.8); S.add(b, 'loop', 'loop', (0, 6.5, 0), (0, .8))
b = Builder()
for i in range(6): p, e = polar(i * 60 + 30, 3.6, 6.6)[:3, 3], polar(i * 60 + 30, 4.4, 15.2)[:3, 3]; b.rod(p, e, .13, 10, 'P_steel'); b.rod(p, polar(i * 60 + 90, 4.4, 15.2)[:3, 3], .07, 8, 'P_steel'); b.sphere(.2, p, 12, 'P_dark')
b.torus(4.4, .2, 15.2, seg=72, tube=10, mat='P_steel'); S.add(b, 'frame', 'frame', (11, 0, 0), (0, .8))
both(lambda b, a: (b.shell(dome(5.4, 15., 27., 2.4), .2, a, 96, 'P_white', 'P_steel'), [b.torus(5.36, .12, x, a, 96, 8, 'P_grey') for x in np.arange(17.6, 25, 1.6)]), 'tank', 'tank', (13, 0, 0), (0, .9)); b = Builder(); b.lathe(dome(5.15, 15.25, 26.75, 2.2), KEEP, 72, 'P_lh2'); S.add(b, 'lh2', 'tank', (13, 0, 0), (0, .9)); b = Builder(); [b.tube(5.1, 4.1, x - .06, x + .06, KEEP, 64, 'P_steel') for x in (18.6, 21, 23.4)]; b.cyl(.5, 13.3, 15.4, 24, 'P_steel'); S.add(b, 'tank_in', 'tank', (13, 0, 0), (0, .9))
b = Builder(); plume(b, [(-27, 2.6), (-20, 3.5), (-12, 3.6), (-8.4, 2.95)], 'plasma_h'); plume(b, [(-22, .2), (-14, 1.8), (-8.4, 2.3)], 'plasma_h'); plume(b, [(-19, .1), (-12, .9), (-6, .8), (-1, .35), (.2, 1.4)], 'plasma_h2'); S.add(b, 'flame', 'flame', (-11, 0, 0), (0, .8))
man((3.4, -4, -9.2), 160, 2.5); S.anchor('fuel', (3.6, .1, 2.0)); S.anchor('reflector', (2.2, .4, 3.0)); S.anchor('bell', (-6.6, 0, 3)); S.anchor('flame', (-15, 0, 3)); S.anchor('vessel', (4.8, .8, 3.3)); S.anchor('tank', (21, 0, 5.4)); S.anchor('drum', (5.6, 0, 2.9))
S.light((3.4, -2.4, .4), '#ff8a3c', 1.7, 8); S.light((-12, -3, 0), '#ff9d86', 1.4, 16); S.light((20, -4, 1), '#e8f0ff', .8, 14); look((2.5, 0, 0), 60, ex=1.45, exat=(3, 0, 0))
