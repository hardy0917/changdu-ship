"""P06 戴森群：成千上萬片集光板繞著太陽 (示意，比例誇大)"""
from kit_p import *
glow('P_sun', '#ffb347', 7.); glow('plasma_corona', '#ffa64d', 3.2, .25); glow('plasma_laser', '#7dff9e', 5., .4); mt('P_sail', '#e6ecf2', 'brushed', 9, .18, 1.); mt('P_cell', '#1d2f63', 'plate', 2.2, .28, .55); glow('P_green', '#7dff9e', 5.); mt('P_merc', '#a89a8c', 'soil', 5, 1., 0.); glow('P_line', '#7fc4ff', 2.2)
rng = np.random.default_rng(6)
b = Builder(); b.sphere(6.4, seg=96, mat='P_sun'); S.add(b, 'sun', 'sun'); b = Builder(); [b.sphere(r, seg=64, mat='plasma_corona') for r in (6.9, 7.8)]
for i in range(9): q = rng.uniform(0, TAU); h = rng.uniform(1.4, 2.6); w = rng.uniform(.12, .3); b.pipe([(math.cos(t) * .0 + (6.3 + h * math.sin(u)) * math.sin(q + w * math.cos(u) * 1.4), (6.3 + h * math.sin(u)) * math.cos(q + w * math.cos(u) * 1.4) * math.cos(i), (6.3 + h * math.sin(u)) * math.cos(q + w * math.cos(u) * 1.4) * math.sin(i)) for u in np.linspace(0, math.pi, 14) for t in (0,)], .13, 8, 'plasma_corona')
S.add(b, 'corona', 'sun')
hexa = lambda s: [(s * math.cos(math.radians(60 * i)), s * math.sin(math.radians(60 * i))) for i in range(6)]
pr = Builder(); pr.prism(hexa(.4), .03, 'P_sail', 0, .02); pr.prism(hexa(.38), .02, 'P_cell'); pr.box((.1, .1, .12), (0, 0, -.06), 'P_gold')
def orbit(r, inc, node, n, j, wid):
    u = np.arange(n) * 360 / n + rng.uniform(-.25, .25, n) * 360 / n; O = []
    for k, q in enumerate(u):
        rr = r + rng.uniform(-j, j); M = R('z', node) @ R('x', inc) @ R('z', q) @ T(rr, 0, rng.uniform(-wid, wid)); p = M[:3, 3]; z = p / np.linalg.norm(p); m, _ = frame(p, p + z); O.append(m @ R('z', rng.uniform(0, 60)))
    return O
BND = [(11, 8, 0, 520, .5, 1.1), (13, 62, 20, 640, .5, 1.2), (13.4, -58, 60, 640, .5, 1.2), (15.5, 28, 100, 800, .6, 1.4), (16.5, 88, 140, 800, .6, 1.3), (18.4, -24, 30, 950, .7, 1.5)]
EX = [(0, 0, 0), (0, 0, 9), (0, 0, -9), (0, 17, 5), (0, -17, -5), (0, 0, 21)]
for i, q in enumerate(BND): S.inst(pr, orbit(*q), f'swarm{i}', 'swarm', EX[i] if i else None, (0, .9))
for i, (r, inc, node, *_) in enumerate(BND):
    b = Builder()
    with b.at(R('z', node), R('x', inc), R('y', 90)): b.torus(r, .025, 0, seg=160, tube=5, mat='P_line')
    S.add(b, f'orbit{i}', 'orbit', EX[i] if i else None, (0, .9))
def mirror(b, k):
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i + j) > 2: continue
            with b.at(T(1.52 * i * k, (1.755 * (j + i / 2)) * k, .06 * (i * i + j * j + i * j) * k)): b.prism(hexa(.97 * k), .06 * k, 'P_sail', .01, .05); b.prism(hexa(.94 * k), .05 * k, 'P_cell')
    b.truss((-4 * k, 0, -.5 * k), (4 * k, 0, -.5 * k), .5 * k, 14, mat='P_steel'); b.truss((-2 * k, -3.4 * k, -.5 * k), (2 * k, 3.4 * k, -.5 * k), .4 * k, 14, mat='P_steel'); b.truss((2 * k, -3.4 * k, -.5 * k), (-2 * k, 3.4 * k, -.5 * k), .4 * k, 14, mat='P_steel'); b.box((1.2 * k, 1.2 * k, .8 * k), (0, 0, -1. * k), 'P_gold', .1); b.rod((0, 0, 0), (0, 0, 2.6 * k), .06 * k, 8, 'P_steel'); b.sphere(.3 * k, (0, 0, 2.6 * k), 16, 'P_orange'); [b.rod((3 * k * math.cos(t), 3 * k * math.sin(t), .3 * k), (0, 0, 2.6 * k), .03 * k, 6, 'P_steel') for t in (0, 2.1, 4.2)]
MP = np.array((-9., -21., -8.)); b = Builder(); m, _ = frame(MP, (0, 0, 0))
with b.at(m): mirror(b, .95)
S.add(b, 'mirror', 'mirror', (-5, -7, -4), (0, .8)); S.anchor('mirror', MP + (0, 0, 3.2))
ME = np.array((-25., -4., -6.)); b = Builder()
with b.at(T(*ME)):
    b.sphere(3.4, seg=72, mat='P_merc', a=(0, 360))
    for _ in range(70): v = rng.normal(size=3); v /= np.linalg.norm(v); r = rng.uniform(.12, .5); m, _l = frame(v * 3.38, v * 4); 
    for v, r in [(lambda w: w / np.linalg.norm(w))(rng.normal(size=3)) * 1. for _ in range(0)]: pass
    for _ in range(80):
        v = rng.normal(size=3); v /= np.linalg.norm(v); r = rng.uniform(.12, .55); m, _l = frame(v * 3.37, v * 4)
        with b.at(m, R('y', -90)): b.torus(r, r * .16, 0, seg=20, tube=6, mat='P_merc')
S.add(b, 'mercury', 'mine', (-8, 0, -3), (0, .8)); b = Builder()
with b.at(T(*ME)):
    p0, p1 = np.array((.5, -2.2, 2.7)), np.array((3.6, -3.2, 4.6)); b.truss(p0, p1, .3, 14, mat='P_steel'); b.rod(p0, p1, .08, 10, 'N_flow'); [b.sphere(.13, p1 + (p1 - p0) * (.12 + i * .16) + (0, 0, .02 * i * i), 10, 'P_gold') for i in range(9)]
    for t in range(14): v = np.array((rng.uniform(-1, 1.6), -2.4, 2.2)) + rng.normal(size=3) * .5; v *= 3.38 / np.linalg.norm(v); m, _l = frame(v, v * 2); 
    for t in range(18):
        v = np.array((rng.uniform(-1, 1.6), -2.4, 2.2)) + rng.normal(size=3) * .55; v *= 3.36 / np.linalg.norm(v); m, _l = frame(v, v * 2)
        with b.at(m): b.box((.3, .3, rng.uniform(.12, .4)), (0, 0, .1), ('P_white', 'P_orange', 'P_dark')[t % 3], .03)
S.add(b, 'mine', 'mine', (-8, 0, -3), (0, .8)); S.anchor('mine', ME + (0, -1, 3.5))
LX = np.array((23., 0., 0.)); b = Builder()
for i in range(24):
    q = i * 15.
    with b.at(T(*LX), polar(q, 3.6), R('y', 0)): b.cyl(.3, -1.6, 1.4, 16, 'P_white', .06); b.cyl(.24, 1.4, 1.55, 16, 'P_green'); b.tube(.34, .29, -.9, -.6, seg=16, mat='P_orange')
b.torus(3.6, .22, 22.4, seg=80, tube=8, mat='P_dark'); b.torus(3.6, .22, 23.8, seg=80, tube=8, mat='P_dark'); [b.rod((23, 0, 0), polar(q, 3.4, 23)[:3, 3], .1, 8, 'P_steel') for q in range(0, 360, 30)]; b.cyl(1.1, 21.6, 24.2, 32, 'P_dark', .1); [b.box((.2, 3.6, 6), (21.8, s * 6.6, 0), 'P_cell', .04) for s in (-1, 1)]; [b.rod((21.8, s * 3.6, 0), (21.8, s * 5, 0), .12, 8, 'P_steel') for s in (-1, 1)]; S.add(b, 'laser', 'laser', (6, 0, 0), (0, .8)); S.anchor('laser', (23, 0, 4))
b = Builder(); perf_ring(b, 36, .8, 5., 7, 64, (0, 360), .06, .3, 'P_steel'); [b.torus(r, .05, 36, seg=96, tube=6, mat='glass') for r in np.linspace(1, 4.8, 7)]; b.torus(5.1, .16, 36, seg=96, tube=8, mat='P_white'); S.add(b, 'lens', 'lens', (12, 0, 0), (0, .8)); S.anchor('lens', (36, 0, 5.1))
b = Builder(); plume(b, [(24.6, 3.7), (36, 4.9)], 'plasma_laser', 56); plume(b, [(36, 4.8), (53.5, 5.6)], 'plasma_laser', 56); plume(b, [(24.6, 1.6), (36, 2.2), (53.5, 2.6)], 'plasma_laser', 40); S.add(b, 'beam', 'beam', (13, 0, 0), (0, .8)); S.anchor('beam', (30, 0, 4.2))
b = Builder(); q = np.linspace(0, 1, 12); b.shell([(54 - 1.6 * (1 - v ** 2) + 1.6, 6.4 * v + .01) for v in q][::-1], .05, seg=96, mat='P_sail'); b.torus(6.4, .1, 55.6, seg=96, tube=6, mat='P_gold'); S.add(b, 'sail', 'sail', (18, 0, 0), (0, .8)); S.anchor('sail', (55, 0, 6.3))
b = Builder(); [b.rod(polar(i * 30, 6.4, 55.6)[:3, 3], (63, 0, 0), .035, 6, 'P_steel') for i in range(12)]
with b.at(T(64.6, 0, 0)): b.lathe(dome(1.0, -1.8, 1.8, .9), seg=40, mat='P_white'); [b.torus(1.02, .06, x, seg=40, tube=6, mat='P_orange') for x in (-.7, .7)]; b.boxes(polar(np.arange(0, 360, 45), 1., 0.), (.4, .3, .06), 'light_warm'); b.dish(.8, .3, 'P_white', 'P_dark')
S.add(b, 'ship', 'ship', (23, 0, 0), (0, .8)); S.anchor('ship', (64.6, 0, 1.1)); S.anchor('sun', (0, 0, 7)); S.anchor('swarm', (-8, -8, 13)); S.anchor('orbit', (0, 0, 16.5))
S.light((0, 0, 0), '#ffb866', 2.6, 30); S.light((23, -6, 4), '#eaf4ff', .8, 10); S.light((-16, -14, -4), '#ffc27a', 1.4, 16); look((17, 0, -1), 122, az=-66, el=20, ex=1.3, exat=(22, 0, 0))
