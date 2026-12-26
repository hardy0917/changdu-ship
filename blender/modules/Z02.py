"""Z02 圖南號的工地：中子星、原恆星、棕矮星、放大的施工機器"""
from kit_r import *
rng = np.random.default_rng(2)
mt('Z_ps', '#000000', emissive='#d8ecff', estr=9.); mt('Z_ha', '#9fd0ff', opacity=.18, rough=1., emissive='#5fb0ff', estr=1.4); mt('Z_pr', '#000000', emissive='#ffb870', estr=6.); mt('Z_ph', '#ffc890', opacity=.18, rough=1., emissive='#ff9a50', estr=.9); mt('Z_bd', '#8a3a2c', 'Y01_jup', [1, 1], 1., 0., emissive='#ff5a30', estr=.8); mt('Z_vi', '#000000', emissive='#9a7bff', estr=4.); mt('Z_bm', '#bfa8ff', opacity=.13, rough=1., emissive='#a98cff', estr=2.)
b = Builder(); ball(b, 2.6, mat='Z_ps', seg=48); ball(b, 3.7, mat='Z_ha', seg=36)
for k in range(8):
    L = 11 if k % 2 else 16; t0 = math.asin(math.sqrt(2.7 / L)); b.pipe([(L * math.sin(t) ** 2 * math.cos(t), L * math.sin(t) ** 3 * math.sin(rad(k * 45)), L * math.sin(t) ** 3 * math.cos(rad(k * 45))) for t in np.linspace(t0, math.pi - t0, 22)], .11, 5, 'Z_vi' if k % 2 else 'N_flow')
S.add(b, 'pulsar', 'pulsar', ext=True)
b = Builder(); [b.lathe([(s * 2.4, .3), (s * 90, 5.)][::s], seg=28, mat='Z_bm', caps=False) for s in (1, -1)]; [b.rod((s * 2.4, 0, 0), (s * 120, 0, 0), .25, 10, 'plasma_core', r2=.05) for s in (-1, 1)]; S.add(b, 'lighthouse', 'pulsar', ext=True)
b = Builder(); ball(b, 5, mat='Z_pr', seg=48); ball(b, 7, mat='Z_ph', seg=36); [b.torus(9 + k * 1.6, .3 - k * .08, 0, seg=80, tube=6, mat='copper') for k in range(3)]; S.add(b, 'proto', 'proto', ext=True)
b = Builder(); ball(b, 4.6, mat='Z_bd', seg=48, sq=.97); S.add(b, 'dwarf', 'dwarf', ext=True)
# 放大的母機：原點在中心，朝 +X，約 10 單位長
b = Builder(); [b.torus(1.9, .14, x, seg=6, tube=6, mat='frame_white') for x in (-4, -2, 0, 2)]; [b.rod((-4.2, *polar(i * 60, 1.9)[1:3, 3]), (3, *polar(i * 60, 1.9)[1:3, 3]), .1, 6, 'N_chrome') for i in range(6)]; b.sphere(1., (2, 0, 0), 20, 'molten'); [b.tube(1.5, 1.15, x - .16, x + .16, seg=24, mat='copper') for x in (1.3, 2., 2.7)]; b.torus(2.2, .14, 4, seg=28, tube=6, mat='copper'); b.torus(3, .14, 5.2, seg=28, tube=6, mat='N_flow'); [b.rod(polar(a, 1.4, 3)[:3, 3], polar(a, 3, 5.2)[:3, 3], .08, 6, 'N_arm') for a in range(0, 360, 60)]
[b.box((2.6, 1.7, .16), polar(i * 60 + 30, 1.85, -2.6)[:3, 3] * (1, 1, 1), 'N_arm') if False else None for i in range(6)]
for i in (0, 1, 5):
    with b.at(polar(i * 60 + 30, 1.8, -2)): b.box((3.6, 1.7, .2), (0, 0, 0), 'N_arm' if i else 'N_orange', .05)
for s in (-1, 1): [limb(b, [(x, s * 1.8, -.5), (x + d, s * 4, .6), (x + d * 2, s * 5, -1.8)], .22) for x, d in ((2, .6), (-2.6, -.6))]
b.cyl(1.2, -5, -4.3, 20, 'N_dark'); b.cyl(.9, -5.2, -4.95, 20, 'N_win'); S.add(b, 'seed', 'seed', ext=True)
b = Builder(); f = lambda r: 3.4 * (r / 10) ** 2
for a in range(0, 360, 30): b.pipe([(f(r), *polar(a, r)[1:3, 3]) for r in (.6, 4, 7, 10)], .07, 4, 'frame_white')
[b.torus(r, .05, f(r), seg=36, tube=4, mat='N_flow') for r in (3.4, 6.6)]; b.torus(10, .26, 3.4, seg=48, tube=6, mat='copper'); b.lathe([(f(r) - .05, r) for r in (.8, 3, 5.4, 7.8, 9.9)], seg=36, mat='field', caps=False); b.cyl(1., -2.4, 0, 16, 'N_arm'); [b.sphere(.7, polar(a, 1.2, -2.6)[:3, 3], 12, 'N_orange') for a in (0, 120, 240)]; b.cyl(.6, -4, -2.6, 12, 'N_dark'); b.cyl(.5, -4.2, -3.98, 12, 'N_win'); S.add(b, 'sail', 'sail', ext=True)
b = Builder(); loft(b, [(-1.7, .4, .4, 0), (-1, .85, .8, 0), (.6, .85, .8, 0), (1.1, .5, .5, 0)], 'N_arm', 14); b.sphere(.45, (1.4, 0, 0), 12, 'N_arm2'); b.box((.2, .7, .16), (1.75, 0, .12), 'N_win'); b.box((1.2, .9, .3), (-.3, 0, .8), 'N_orange', .06); b.cyl(.34, -2.05, -1.7, 12, 'N_win'); S.add(b, 'beetle', 'beetle', ext=True)
b = Builder(); loft(b, [(-.7, .1, .1, 0), (-.3, .3, .3, 0), (.3, .32, .32, 0), (.8, .1, .1, 0)], 'N_orange', 10); [b.prism(P if s > 0 else P[::-1], .05, 'N_blue', 0, .3) for s in (-1, 1) for P in ([(.2, 0), (.1, s * 1.5), (-.4, s * 1.2), (-.2, 0)],)]; b.sphere(.13, (-.8, 0, 0), 8, 'molten'); S.add(b, 'bee', 'bee', ext=True)
# 織骨架的巨型蜘蛛：騎在船軸上，腳伸到船殼；環形身體
b = Builder(); b.torus(12, 1.1, 0, seg=60, tube=12, mat='N_arm'); b.torus(12, .3, 1.2, seg=60, tube=6, mat='N_flow'); b.tube(9.5, 8.4, -.8, .8, seg=48, mat='copper', bevel=.1)
for i in range(8): a = i * 45 + 22; [b.rod(polar(a + d, 9, 0)[:3, 3], polar(a, 12, 0)[:3, 3], .3, 8, 'N_chrome') for d in (-8, 8)]; ctx = b.at(polar(a, 13.4, 0)); ctx.__enter__(); b.box((4, 3, 2), (0, 0, 0), 'N_dark', .3); b.box((4.1, .5, 2.1), (0, 0, 0), 'N_orange', .05); b.box((.3, 2, .5), (2, 0, .3), 'N_win'); ctx.__exit__(None, None, None)
S.add(b, 'spider', 'spider', ext=True)
b = Builder(); limb(b, [(0, 0, 0), (0, 5, 9), (0, 0, 20)], .9); b.box((1.6, 1.6, 1.4), (0, 0, 20.4), 'N_orange', .2); b.sphere(.5, (0, 0, 21.4), 10, 'molten'); S.add(b, 'leg', 'spider', ext=True)
b = Builder(); b.sphere(1.6, (0, 0, 0), 24, 'rock'); b.tube(1.95, 1.7, -.3, .3, seg=32, mat='N_orange'); [b.box((3.6, 1.2, .3), polar(a, 2, 0)[:3, 3], 'N_arm', .05) if a % 180 else b.box((3.6, .3, 1.2), polar(a, 2, 0)[:3, 3], 'N_arm', .05) for a in ()]
for a in (0, 90, 180, 270):
    with b.at(polar(a, 2.1, 0)): b.box((4, 1.6, .4), (0, 0, 0), 'N_arm', .08)
    with b.at(polar(a + 45, 2, -2.6), R('y', 28)): nozzle(b, .8, 1.6)
b.lathe([(2.6, 2.4), (3.2, 1.6), (3.4, 0)], seg=8, mat='foil_gold'); S.add(b, 'tug', 'tug', ext=True)
b = Builder(); b.lathe([(-2.4, .3), (-2, .55), (0, .7), (1.6, .5), (2.4, 0)], seg=16, mat='N_arm'); b.tube(.72, .6, -.3, .1, seg=16, mat='N_red'); b.tube(.72, .6, .3, .7, seg=16, mat='N_blue'); b.cyl(.34, -2.7, -2.38, 12, 'N_white'); b.box((1.2, 2, .12), (-1.2, 0, 0), 'N_dark'); S.add(b, 'rescue', 'rescue', ext=True)
# 投影在工地的導軌：把中子星、骨架、材料集散場連起來
b = Builder(); b.torus(24, .7, 0, seg=90, tube=8, mat='N_arm2'); b.torus(24, .2, .8, seg=90, tube=6, mat='N_orange')
for i in range(8):
    with b.at(polar(i * 45, 24, 0)): b.box((5, 4, 2.6), (0, 0, 0), 'N_arm' if i % 2 else 'N_dark', .3); b.box((5.1, .7, .6), (0, 0, .6), 'N_win')
    b.rod(polar(i * 45, 11, 0)[:3, 3], polar(i * 45, 23, 0)[:3, 3], .3, 8, 'frame_white')
b.sphere(7, (0, 0, 0), 36, 'molten'); [b.torus(9.5, .6, x, seg=60, tube=8, mat='copper') for x in (-2.4, 0, 2.4)]; S.add(b, 'hub', 'hub', ext=True)
S.view('hero', (0, 0, 0), 120, -60, 20, 34); S.view('ex', (0, 0, 0), 120, -60, 20, 34)
