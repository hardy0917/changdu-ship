"""R03 焊接蜂 (1u = 5 cm)：40 公分長"""
from kit_r import *
b = Builder(); loft(b, [(-1.3, .7, .7, 0), (-.7, 1.05, 1., 0), (.5, 1.1, 1.05, 0), (1.2, .7, .7, 0)], 'N_dark', 32); [b.torus(1.08, .05, x, seg=36, tube=6, mat='N_chrome') for x in (-.5, .1)]; S.add(b, 'body', 'body', ex=(0, 0, 0))
b = Builder(); loft(b, [(-1.2, .8, .8, .04), (-.7, 1.2, 1.15, .04), (.5, 1.25, 1.2, .04), (1.15, .8, .8, .04)], 'N_orange', 30, (-80, 80), .08); [plate(b, lambda x, v: np.array([x, 1.22 * math.sin((v - .5) * 1.6), .06 + 1.19 * math.cos((v - .5) * 1.6)]), [(x, .3), (x + .22, .3), (x + .22, .7), (x, .7)], .05, 'N_dark', np.zeros(3), .02) for x in (-.6, -.1, .3)]; S.add(b, 'shell', 'shell', ex=(0, 0, 3), t=(0, .7))
b = Builder(); b.sphere(.85, (1.85, 0, .1), 32, 'N_arm')
for s in (-1, 1):
    with b.at(T(2.2, s * .52, .34), R('z', s * 42), R('y', -12)): eye(b, .44)
b.rod((1.1, 0, 0), (1.4, 0, 0), .4, 16, 'N_chrome'); [b.pipe([(2.1, s * .2, .8), (2.4, s * .4, 1.4), (2.9, s * .5, 1.7)], .04, 6, 'N_dark', bend=.2) for s in (-1, 1)]; [b.sphere(.08, (2.9, s * .5, 1.7), 10, 'N_blue') for s in (-1, 1)]; S.add(b, 'head', 'head', ex=(2.6, 0, .6), t=(0, .8))
b = Builder()
for s in (-1, 1):
    for k, (x, L, a) in enumerate(((.5, 4.6, 14), (-.3, 3.6, -16))):
        with b.at(T(x, s * .7, 1.), R('z', s * a), R('x', s * 14)): P = [(-.2, 0), (.3, 0), (.75, s * L * .5), (.5, s * L * .92), (0, s * L), (-.6, s * L * .75), (-.65, s * L * .35)]; b.prism(P if s > 0 else P[::-1], .05, 'N_dark', .01); [b.box((.9, .04, .03), (0, s * L * q, .05), 'N_win' if i % 2 else 'N_chrome') for i, q in enumerate((.3, .45, .6, .75))]; b.rod((.05, 0, .03), (.05, s * L * .95, .03), .06, 8, 'N_chrome')
S.add(b, 'wing', 'wing', ex=(0, 0, 5), t=(0, .7))
b = Builder(); b.rod((-1.4, 0, 0), (-1.9, 0, 0), .32, 16, 'N_chrome')
for i in range(5): x = -2.1 - i * .5; r = (.75, .95, .9, .7, .45)[i]; loft(b, [(x - .24, r * .92, r * .92, -.04 * i * i), (x + .22, r, r, -.04 * i * i)], 'N_orange' if i % 2 == 0 else 'N_dark', 28)
S.add(b, 'tank', 'tank', ex=(-2.6, 0, 0), t=(0, .8))
b = Builder(); b.rod((-4.3, 0, -.75), (-4.9, 0, -.95), .24, 16, 'N_chrome', r2=.12); b.rod((-4.9, 0, -.95), (-5.6, 0, -1.2), .1, 12, 'copper', r2=.02); b.sphere(.09, (-5.65, 0, -1.22), 12, 'molten'); [b.torus(.2, .04, 0, seg=20, tube=5, mat='N_flow') if False else b.sphere(.05, (-4.6, s * .22, -.85), 8, 'N_red') for s in (-1, 1)]; S.add(b, 'laser', 'laser', ex=(-5.4, 0, -.8), t=(0, .8))
b = Builder()
with b.at(T(-.2, 0, -1.35), R('z', 90)): b.cyl(.5, -.4, .4, 28, 'copper'); [b.cyl(.62, u - .04, u + .04, 28, 'N_arm', .02) for u in (-.45, .45)]
b.pipe([(-.7, 0, -1.4), (-2.4, 0, -1.9), (-4.4, 0, -1.4), (-5.3, 0, -1.2)], .035, 6, 'copper', bend=.6); S.add(b, 'wire', 'wire', ex=(-1, 0, -3), t=(0, .8))
b = Builder()
for s in (-1, 1):
    for i, x in enumerate((.8, .1, -.6)): limb(b, [(x, s * .8, -.6), (x + (.5, 0, -.5)[i], s * 1.7, -1.3), (x + (.9, .1, -.8)[i], s * 1.4, -2.4)], .12); q = np.array((x + (.9, .1, -.8)[i], s * 1.4, -2.4)); [b.rod(q, q + (d, 0, -.28), .04, 6, 'N_chrome', r2=.015) for d in (-.12, .12)]
S.add(b, 'leg', 'leg', ex=(0, 0, -1.7), t=(.1, .9))
b = Builder()
for x, y, z, ry, rz in ((.9, .95, .5, 0, 90), (.9, -.95, .5, 0, -90), (-1., .9, .5, 0, 90), (-1., -.9, .5, 0, -90)):
    with b.at(T(x, y * 1.12, z), R('z', rz), R('y', 180)): nozzle(b, .2, .4)
S.add(b, 'jet', 'jet', ex=(0, 0, 1.4), t=(.1, .9))
b = Builder(); b.box((1., .9, .5), (-.2, 0, .1), 'foil_silver', .06); [b.box((.2, .92, .1), (x, 0, .3), 'N_blue') for x in (-.5, -.1, .3)]; S.add(b, 'battery', 'battery', ex=(0, 0, 1.9), t=(.3, 1)); b = Builder(); b.box((.3, .8, .7), (.75, 0, .1), 'N_win', .04); S.add(b, 'chip', 'chip', ex=(1.2, 0, 1.9), t=(.3, 1))
b = Builder(); b.box((5.6, 3.6, .3), (-5.4, 0, -3.0), 'steel', .04) if False else [b.box((3, 2.7, .3), (-5.6, s * 1.42, -1.6), 'steel', .04) for s in (-1, 1)]; b.box((1.6, .12, .1), (-4.9, 0, -1.42), 'N_orange'); b.box((.5, .12, .1), (-5.7, 0, -1.4), 'molten'); S.add(b, 'seam', 'seam', ex=(-4.4, 0, -4), t=(0, .8))
S.light((-5.6, 0, 0), '#ffb070', 1.4, 8); S.light((0, -5, 4), '#fff2dc', .8, 14); views((-1.2, 0, 0), 16, -48, 24)
