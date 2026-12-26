"""R07 檢查水母 (1u = 1 m)：貼著船殼慢慢飄的檢查員"""
from kit_r import *
ax = R('y', -90)     # 讓旋轉體的 +X 朝上
b = Builder()
with b.at(ax): b.lathe([(0, 3.4), (.8, 3.3), (1.7, 2.7), (2.4, 1.7), (2.75, .5), (2.8, 0)], seg=64, mat='glass'); b.lathe([(-.02, 3.25), (.8, 3.15), (1.6, 2.6), (2.3, 1.6), (2.62, .5), (2.66, 0)], seg=64, mat='glass_frost')
S.add(b, 'bell', 'bell', ex=(0, 0, 4.2), t=(0, .7))
b = Builder()
for i in range(16): a = rad(i * 22.5); b.pipe([(r * math.cos(a), r * math.sin(a), z) for r, z in ((3.42, 0), (3.3, .82), (2.72, 1.72), (1.72, 2.42), (.5, 2.78))], .05, 6, 'N_arm' if i % 2 else 'N_flow', bend=.3)
S.add(b, 'rib', 'rib', ex=(0, 0, 6.8), t=(0, .7))
b = Builder()
with b.at(ax): b.torus(3.45, .22, -.05, seg=80, tube=10, mat='N_arm'); b.torus(3.45, .06, -.3, seg=80, tube=6, mat='N_win'); [b.box((.3, .5, .3), polar(a, 3.5, -.15)[:3, 3], 'N_dark', .05) for a in range(0, 360, 20)]
S.add(b, 'sonar', 'sonar', ex=(0, 0, 1.5), t=(.1, .8))
b = Builder(); b.sphere(.85, (0, 0, .9), 36, 'N_white', squash=1); b.sphere(1.15, (0, 0, .9), 32, 'glass'); [b.pipe([(1.15 * math.cos(a), 1.15 * math.sin(a), .9), (2.2 * math.cos(a), 2.2 * math.sin(a), .6), (3.3 * math.cos(a), 3.3 * math.sin(a), 0)], .05, 6, 'N_chrome', bend=.3) for a in np.arange(0, TAU, TAU / 8)]; S.add(b, 'core', 'core', ex=(0, 0, 0))
b = Builder()
for i in range(12):
    a = i * TAU / 12; c, s = math.cos(a), math.sin(a); L = 6 + (i % 3) * 1.1; P = [(r * c - s * w, r * s + c * w, z) for r, w, z in ((3.2, 0, -.2), (3.0, .4, -L * .25), (3.5, -.4, -L * .5), (3.0, .5, -L * .75), (3.3, 0, -L))]; b.pipe(P, .06, 6, 'glass_frost', bend=1.); [b.sphere(.1, np.array(P[k]) * (1, 1, 1), 10, 'N_blue') for k in (1, 2, 3)]; b.sphere(.14, P[-1], 12, 'N_win')
S.add(b, 'tentacle', 'tentacle', ex=(0, 0, -3), t=(.1, .9))
b = Builder()
for a in (45, 165, 285): c, s = math.cos(rad(a)), math.sin(rad(a)); limb(b, [(.9 * c, .9 * s, .1), (1.9 * c, 1.9 * s, -1.8), (1.2 * c, 1.2 * s, -3.6)], .14); q = np.array((1.2 * c, 1.2 * s, -3.6)); [b.rod(q, q + (.14 * math.cos(t), .14 * math.sin(t), -.4), .04, 6, 'N_chrome', r2=.015) for t in (0, 2, 4)]
S.add(b, 'hand', 'hand', ex=(0, 0, -1.4), t=(.1, .9))
b = Builder(); [b.box((.62, .62, .12), (.75 * math.cos(a), .75 * math.sin(a), -.9 - (i % 3) * .16), ('carbon', 'foil_gold', 'steel')[i % 3], .02) for i, a in enumerate(np.arange(0, TAU, TAU / 9))]; b.rod((0, 0, -.6), (0, 0, -1.5), .3, 14, 'N_dark'); S.add(b, 'patch', 'patch', ex=(0, 0, -5.4), t=(0, .8))
b = Builder()
for a in range(0, 360, 60):
    with b.at(T(2.4 * math.cos(rad(a)), 2.4 * math.sin(rad(a)), -.1), R('y', -90)): nozzle(b, .26, .5)
S.add(b, 'jet', 'jet', ex=(0, 0, -7.6), t=(0, .8))
b = Builder(); 
with b.at(T(0, 0, -1.75), R('y', 90)): eye(b, .5)
S.add(b, 'camera', 'camera', ex=(0, 0, -9.4), t=(0, .8))
b = Builder()
with b.at(ax): b.torus(1.7, .16, .5, seg=48, tube=8, mat='foil_silver'); [b.box((.34, .5, .34), polar(a, 1.7, .5)[:3, 3], 'N_blue', .05) for a in range(0, 360, 45)]
S.add(b, 'battery', 'battery', ex=(0, 0, 2.7), t=(.1, .9))
b = Builder(); person(b, (5.4, -2.2, -7.6), 150, 'stand', 'paint_orange', 'paint_white'); S.add(b, 'human', 'human')
b = Builder(); [b.box((3.4, 3.4, .3), (x, y, -8), ('N_arm', 'N_arm2', 'N_dark')[(i + j) % 3], .06) for i, x in enumerate((-5.3, -1.8, 1.7, 5.2)) for j, y in enumerate((-3.6, 0, 3.6))]; b.box((2.2, .06, .05), (.4, -1.4, -7.83), 'molten'); S.add(b, 'hull', 'hull', ex=(0, 0, -11.5), t=(0, .8))
S.light((0, 0, .9), '#9fe0ff', 1.6, 14); S.light((0, -6, -4), '#fff2dc', .8, 16); views((0, 0, -2.4), 26, -56, 14)
