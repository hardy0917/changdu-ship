"""R02 織甲蟻 (1u = 0.5 m)：3 公尺長的六腳織布機"""
from kit_r import *
b = Builder(); loft(b, [(-.9, .5, .45, 0), (-.5, .75, .6, 0), (.4, .8, .62, 0), (.9, .5, .42, 0)], 'N_dark'); b.rod((.8, 0, 0), (1.5, 0, .1), .22, 14, 'N_chrome'); b.rod((-1.4, 0, 0), (-.8, 0, 0), .2, 14, 'N_chrome'); [b.torus(.78, .05, x, seg=32, tube=6, mat='N_orange') for x in (-.3, .3)]; S.add(b, 'body', 'body', ex=(0, 0, 0))
b = Builder(); loft(b, [(-1., .5, .3, .52), (-.5, .92, .5, .42), (.4, .95, .52, .42), (1., .55, .3, .5)], 'N_arm', a=(-88, 88), t=.07); plate(b, lambda x, v: np.array([x, -.35 + .7 * v, .97]), [(-.4, 0), (.3, 0), (.5, .5), (.3, 1), (-.4, 1)][:4], .06, 'N_orange', np.zeros(3), .03); S.add(b, 'shell', 'shell', ex=(0, 0, 2.6), t=(0, .7))
b = Builder(); loft(b, [(1.4, .4, .34, .15), (1.8, .66, .5, .15), (2.4, .6, .46, .1), (2.8, .3, .24, .02)], 'N_arm'); b.pipe([(1.9, -.3, .5), (2.3, -.5, 1.0), (2.9, -.55, 1.25)], .035, 6, 'N_dark', bend=.2); b.pipe([(1.9, .3, .5), (2.3, .5, 1.0), (2.9, .55, 1.25)], .035, 6, 'N_dark', bend=.2); [b.sphere(.07, (2.9, s * .55, 1.25), 10, 'N_red') for s in (-1, 1)]; S.add(b, 'head', 'head', ex=(2.2, 0, .8), t=(0, .8))
b = Builder()
for s in (-1, 1):
    with b.at(T(2.25, s * .5, .28), R('z', s * 38)): eye(b, .24)
S.add(b, 'eye', 'eye', ex=(3.4, 0, 1.9), t=(0, .8))
b = Builder()
for s in (-1, 1):
    for i, x in enumerate((.55, 0, -.55)): d = (.9, 0, -.9)[i]; limb(b, [(x, s * .7, -.05), (x + d * .9, s * 2.0, 1.0), (x + d * 1.9, s * 2.9, -1.35)], .15)
S.add(b, 'leg', 'leg', ex=(0, 0, -1.8), t=(.1, .9))
b = Builder()
for s in (-1, 1):
    for i, x in enumerate((.55, 0, -.55)):
        d = (.9, 0, -.9)[i]
        with b.at(T(x + d * 1.9, s * 2.9, -1.5), R('y', 90)): b.cyl(.3, -.08, .1, 20, 'N_dark', .03); b.torus(.24, .05, .1, seg=20, tube=6, mat='N_win'); b.cyl(.14, -.2, -.08, 12, 'N_chrome')
S.add(b, 'foot', 'foot', ex=(0, 0, -3.4), t=(0, .8))
b = Builder()
for k, (x, y, m) in enumerate(((-1.75, -.52, 'carbon'), (-1.75, .52, 'steel'), (-2.6, 0, 'foil_gold'))):
    with b.at(T(x, y, .2), R('z', 90)): b.cyl(.42, -.32, .32, 30, m); [b.cyl(.52, u - .04, u + .04, 30, 'N_arm', .02) for u in (-.36, .36)]; b.cyl(.12, -.44, .44, 14, 'N_orange')
S.add(b, 'spool', 'spool', ex=(-1.6, 0, 2.6), t=(.1, .8))
b = Builder(); loft(b, [(-3.6, .3, .26, -.05), (-3.1, .62, .5, 0), (-2.2, .95, .66, 0), (-1.4, .5, .4, 0)], 'N_arm2', a=(80, 280), t=.08); [b.box((2.2, .06, .5), (-2.4, s * .98, .02), 'N_dark', .02) for s in (-1, 1)]; S.add(b, 'cradle', 'cradle', ex=(-1.6, 0, -.6), t=(.1, .8))
b = Builder(); b.box((.3, 1.9, .24), (-3.75, 0, -.4), 'N_dark', .05); [b.rod((-3.75, y, -.5), (-3.95, y, -1.3), .05, 8, 'N_chrome', r2=.02) for y in np.linspace(-.85, .85, 14)]; b.box((.1, 1.8, .04), (-3.97, 0, -1.32), 'molten'); S.add(b, 'loom', 'loom', ex=(-3.6, 0, -.6), t=(0, .7))
b = Builder(); b.box((1.6, 1.86, .05), (-4.8, 0, -1.5), 'carbon'); [b.box((1.6, .03, .02), (-4.8, y, -1.46), 'foil_gold') for y in np.linspace(-.9, .9, 10)]; [b.box((.03, 1.86, .02), (x, 0, -1.455), 'steel') for x in np.linspace(-5.55, -4.05, 9)]; S.add(b, 'cloth', 'cloth', ex=(-4.8, 0, -1.9), t=(0, .7))
b = Builder(); limb(b, [(2.5, 0, -.15), (3.3, 0, .1), (3.7, 0, -.9)], .11); b.rod((3.7, 0, -.9), (3.72, 0, -1.25), .06, 10, 'N_dark', r2=.02); b.sphere(.05, (3.72, 0, -1.28), 8, 'molten'); S.add(b, 'welder', 'welder', ex=(3.6, 0, -.7), t=(0, .8))
b = Builder(); [b.box((.5, .24, .4), (x, y, .06), 'N_blue' if (i % 2) else 'foil_silver', .04) for i, (x, y) in enumerate(((-.3, -.3), (-.3, 0), (-.3, .3)))]; b.box((.5, .8, .36), (.36, 0, .06), 'N_win', .04); S.add(b, 'core', 'core', ex=(0, 0, 1.25), t=(.3, 1))
b = Builder(); person_at_ = b.at(T(-1., -5.4, -1.62), Sc(2)); person_at_.__enter__(); person(b, (0, 0, 0), 60, 'stand', 'paint_orange', 'paint_white'); person_at_.__exit__(None, None, None); S.add(b, 'human', 'human')
S.light((0, -4, 4), '#fff2dc', 1., 14); views((-.6, -.6, 0), 15, -50, 22)
