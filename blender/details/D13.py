"""脊柱列車管一節：1u = 1 m"""
import numpy as np, math
import shiplib as S
from shiplib import *
L = 17.; rng = np.random.default_rng(3); Rt = 5.2; Z0 = 3.6      # 管心高度
up = T(0, 0, Z0)
# ---- 管壁三層
layers = [('shell', 5.2, 4.98, 'hull_white', 'tech_dark', 7., (0, .3)), ('mli', 4.94, 4.82, 'foil_gold', 'foil_silver', 4.6, (.08, .42)), ('liner', 4.78, 4.6, 'frame_white', 'paint_white', 2.4, (.16, .55))]
for n, ro, ri, m, mi, d, t in layers:
    for A, k, cut in ((KEEP, 'k', False), (CUT, 'c', True)):
        b = Builder(); dx = {'shell': 0, 'mli': 1.6, 'liner': 3.2}[n]
        a0, a1 = A
        with b.at(up):
            x0, x1 = (-L, L - dx)
            b.shell([(x0, ro), (x1, ro)], ro - ri, A, 72, m, mi)
            if n == 'shell':
                for x in np.arange(-L + 1, L, 4): b.tube(5.42, 5.16, x - .14, x + .14, A, 72, 'hull_dark', .04)
                b.greeble(5.2, -L, L, A, n=int(1.0 * (a1 - a0)), size=(.2, 1.1), h=(.06, .3), seed=3)
            if n == 'liner':
                for x in np.arange(-L + 1, x1, 2): b.tube(4.63, 4.55, x - .05, x + .05, A, 72, 'steel')
        e = (0, -d * .3, d * .75 + 9.) if cut else polar(118, d)[:3, 3]; S.add(b, f'{n}_{k}', n, ex=e, t=t, cut=cut)
# ---- 真空泵與感測
b = Builder()
for x in (-11., 5.):
    with b.at(up, polar(60, 4.5, x, True)): b.box((1.4, .9, .5), (0, 0, 0), 'paint_grey', .06, base=True); b.cyl(.28, -.6, .6, 20, 'steel', .04); b.box((.3, .25, .1), (.4, 0, .5), 'light_green', base=True)
    with b.at(up): b.rod(polar(60, 4.9, x)[:3, 3], polar(60, 6.1, x)[:3, 3], .22, 14, 'steel'); b.rod(polar(60, 6., x)[:3, 3], polar(60, 6.25, x)[:3, 3], .42, 18, 'accent')
for x in np.arange(-15, 16, 5.): 
    with b.at(up, polar(22, 4.5, x, True)): b.box((.3, .3, .16), (0, 0, 0), 'paint_dark', .03, base=True); b.sphere(.09, (0, 0, .2), 14, 'glass_dark')
S.add(b, 'vacuum', 'vacuum', ex=(0, 2.5, 5.5), t=(.1, .5))
# ---- 導軌與線圈
b = Builder(); b.box((2 * L, 2.2, .5), (0, 0, -.35), 'concrete', .05, base=True); b.box((2 * L, 1.2, .55), (0, 0, .15), 'paint_grey', .05, base=True); b.box((2 * L, 2.9, .22), (0, 0, .7), 'steel', .04, base=True)
for s in (-1, 1): b.box((2 * L, .06, .04), (0, s * 1.2, .92), 'copper', base=True)
S.add(b, 'guideway', 'guideway', ex=(0, 0, -1.6), t=(.5, .9))
c = Builder(); c.pipe([(-.42, 0, -.09), (.42, 0, -.09), (.42, 0, .09), (-.42, 0, .09)], .05, 8, 'copper', closed=True); c.box((.62, .1, .1), (0, 0, 0), 'paint_dark', .02)
S.inst(c, xf([(x, s * 1.5, .8) for x in np.arange(-L + .6, L, 1.05) for s in (-1, 1)]), 'coils', 'coil', ex=(0, 0, -.7), t=(.45, .85))
# ---- 車廂 (x -13.5..11.5, 寬 3.4, 底 z 1.35, 頂 4.9)
X0, X1 = -13.5, 11.5; W = 1.75; F0 = 1.62
def section(side):   # 半個車身截面 (y,z) side=+1 遠側
    P = [(1.5, 1.2), (W, 1.6), (W, 3.7), (1.45, 4.5), (.7, 4.92), (0, 5.0)]
    return [(side * y, z) for y, z in P]
bc = (.0, 0)
for side, nm, cut in ((1, 'far', False), (-1, 'near', True)):
    b = Builder(); P = np.array(section(side)); C = np.array([0, 3.]); t = .1
    wins = [x for x in np.arange(X0 + 1.6, X1 - 1, 2.1)]; doors = (-9.2, 6.8)
    for (y0, z0), (y1, z1) in zip(P, P[1:]):
        wall = abs(y0 - y1) < .01
        n = np.array([z1 - z0, -(y1 - y0)]) * side; n = n / np.linalg.norm(n) * t
        def quad(xa, xb, za=0., zb=1., m='paint_white', th=1.):
            A = np.array([y0, z0]) + (np.array([y1, z1]) - (y0, z0)) * za; B = np.array([y0, z0]) + (np.array([y1, z1]) - (y0, z0)) * zb; q = [A, B, B - n * th, A - n * th]
            V = [(x, *p) for x in (xa, xb) for p in q]; b.mesh(V, np.array([[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])[:, ::side], m)
        if not wall: quad(X0, X1); continue
        cuts = [X0]; 
        for d in doors: cuts += [d - .8, d + .8]
        cuts.append(X1)
        for i in range(0, len(cuts), 2):
            quad(cuts[i], cuts[i + 1], 0, .38); quad(cuts[i], cuts[i + 1], .8, 1.); quad(cuts[i], cuts[i + 1], .3, .34, 'accent', 1.25)
            ws = np.arange(cuts[i], cuts[i + 1] + .01, max(1.6, (cuts[i + 1] - cuts[i]) / max(1, round((cuts[i + 1] - cuts[i]) / 2.1))))
            for w in ws: quad(max(cuts[i], w - .14), min(cuts[i + 1], w + .14), .38, .8)
            quad(cuts[i], cuts[i + 1], .38, .8, 'glass_dark', .3)
        for d in doors:
            quad(d - .78, d - .02, 0, 1, 'paint_orange', .8); quad(d + .02, d + .78, 0, 1, 'paint_orange', .8)
            for q in (-.4, .4): quad(d + q - .22, d + q + .22, .45, .85, 'glass_dark', 1.1)
    S.add(b, 'body_' + nm, 'body', ex=(0, 3.4, 1.2) if side > 0 else (0, -2.2, 6.4), t=(.3, .75), cut=cut)
b = Builder(); b.box((X1 - X0, 3.1, .12), (-1, 0, F0 - .12), 'floor', base=True); b.box((X1 - X0, .5, .02), (-1, 0, F0), 'paint_blue', base=True)
b.box((X1 - X0 - .3, 2.9, .2), (-1, 0, F0 - .34), 'frame', .03, base=True)
for x in np.arange(X0 + 1, X1, 1.4): b.box((.12, 3.2, .22), (x, 0, F0 - .36), 'frame_dark', base=True)
for x in (X0, X1): b.prism([(-1.5, 0), (1.5, 0), (W, .4), (W, 2.5), (1.45, 3.3), (.7, 3.72), (-.7, 3.72), (-1.45, 3.3), (-W, 2.5), (-W, .4)], .01, 'paint_dark') if False else None
S.add(b, 'floor', 'floor', ex=(0, 0, .6), t=(.5, .9))
b = Builder()       # 懸浮轉向架
for x in (-11, -5.5, 3.5, 9.):
    for s in (-1, 1):
        b.box((2.6, .42, .5), (x, s * 1.72, .62), 'frame_dark', .06, base=True); b.box((2.4, .3, .16), (x, s * 1.62, 1.12), 'accent_blue', .03, base=True)
        for q in (-.8, 0, .8): b.cyl_ = None; b.rod((x + q, s * 1.62, 1.12), (x + q, s * 1.45, 1.4), .07, 10, 'steel')
        b.box((2.2, .26, .1), (x, s * 1.62, .5), 'copper', .02, base=True)
    b.box((.5, 3.2, .16), (x, 0, 1.12), 'frame', .03, base=True)
S.add(b, 'bogie', 'bogie', ex=(0, 0, -.35), t=(.45, .85))
# 座椅
c = Builder(); c.box((.46, .46, .1), (0, 0, .38), 'fabric_blue', .04, base=True)
with c.at(T(-.22, 0, .44), R('y', -10)): c.box((.1, .46, .66), (0, 0, 0), 'fabric_blue', .04, base=True); c.box((.09, .28, .16), (.01, 0, .68), 'fabric_white', .03, base=True)
c.box((.1, .1, .38), (0, 0, 0), 'steel', base=True); c.box((.36, .04, .04), (0, .24, .6), 'paint_dark', .01); c.box((.36, .04, .04), (0, -.24, .6), 'paint_dark', .01)
seats = [(x, y, F0) for x in np.arange(-7.4, 5.4, .98) for y in (-1.32, -.8, .8, 1.32)] + [(x, y, F0) for x in (-12.6, -11.6, 8.8, 9.8, 10.8) for y in (-1.32, -.8, .8, 1.32)]
S.inst(c, xf(seats), 'seats', 'seat', ex=(0, 0, 1.6), t=(.55, .95))
b = Builder(); tops = ['fabric_blue', 'fabric_warm', 'fabric_green', 'fabric_white', 'paint_orange', 'paint_red', 'paint_yellow']; bots = ['fabric_grey', 'paint_dark', 'wood_dark', 'paint_blue']
for i, (x, y, z) in enumerate(seats):
    if rng.random() < .52: S.person(b, (x - .1, y, z - .02), -90, 'sit', tops[rng.integers(7)], bots[rng.integers(4)], rng.uniform(1.5, 1.8))
for x, y, r in ((-9.4, -.3, 20), (-8.9, .4, 200), (6.6, .2, 90), (7.2, -.5, -60), (-2, 0, -90), (2.4, .05, 80)): S.person(b, (x, y, F0), r, 'stand' if rng.random() < .5 else 'walk', tops[rng.integers(7)], bots[rng.integers(4)], rng.uniform(1.55, 1.85))
S.add(b, 'people', 'passenger', ex=(0, 0, 1.6), t=(.55, .95))
b = Builder()       # 內裝：燈、行李架、扶桿、螢幕、行李
for s in (-1, 1):
    b.box((X1 - X0 - 1, .12, .04), (-1, s * .55, 4.72), 'light_warm'); b.box((12.6, .5, .04), (-1, s * 1.38, 3.72), 'steel')
    for x in np.arange(-7.2, 5.4, .9): 
        if rng.random() < .7: b.box((rng.uniform(.4, .7), .38, rng.uniform(.22, .34)), (x, s * 1.38, 3.75), ['paint_red', 'paint_blue', 'wood_dark', 'paint_green', 'paint_grey'][rng.integers(5)], .05, base=True)
for x in (-9.9, -8.5, 6.1, 7.5): b.rod((x, 0, F0), (x, 0, 4.85), .03, 10, 'paint_yellow')
for x in (-10.5, -7.9, 5.5, 8.1): b.box((.05, 1.5, .5), (x, 0, 4.2), 'paint_dark', .02); b.box((.06, 1.4, .42), (x, 0, 4.2), 'screen')
S.add(b, 'interior', 'interior', ex=(0, 0, 3.6), t=(.5, .95))
# ---- 遠側逃生走道與檢修員
b = Builder(); b.box((2 * L, 1.0, .1), (0, 3.35, 1.7), 'steel', base=True); b.railing([(-L, 2.9, 1.8), (L, 2.9, 1.8)], step=2.)
for x in np.arange(-16, 17, 4.): b.beam((x, 3.3, 1.7), (x, 4.1, .9), .1, .1, 'frame'); b.box((.5, .06, .2), (x, 4.12, 3.6), 'light_green')
S.person(b, (-14.6, 3.35, 1.8), 70, 'walk', 'paint_orange', 'paint_orange'); S.person(b, (14., 3.3, 1.8), 180, 'work', 'paint_orange', 'paint_orange'); b.box((.5, .3, .35), (14.6, 3.4, 1.8), 'paint_yellow', .04, base=True)
S.add(b, 'walkway', 'walkway', ex=(0, 2.4, 1.2), t=(.3, .7))
# ---- 下方管廊
b = Builder()
for y, r, m, bd in ((-1.9, .42, 'frame_white', 'paint_blue'), (-.75, .32, 'foil_gold', 'paint_orange'), (.2, .34, 'copper', 'frame_dark'), (1.15, .4, 'frame_white', 'paint_blue')):
    with b.at(T(0, y, -2.45)):
        b.cyl(r, -L, L - .5, 24, m)
        for x in np.arange(-L + 1.5, L, 3.): b.tube(r * 1.2, r * .9, x - .12, x + .12, seg=24, mat=bd, bevel=.02)
for x in np.arange(-L + 1, L, 3.): b.box((.2, 5.6, .16), (x, 0, -3.05), 'frame', .03); [b.box((.16, .16, 1.7), (x, s * 2.7, -2.2), 'frame') for s in (-1, 1)]
for k in range(4): b.box((2 * L - 1, .5, .04), (0, 2.35, -2.8 + k * .36), 'frame_dark'); [b.rod((-L, 2.18 + q * .11, -2.74 + k * .36), (L - .6, 2.18 + q * .11, -2.74 + k * .36), .045, 7, ['paint_blue', 'paint_yellow', 'paint_red', 'paint_green'][(q + k) % 4]) for q in range(4)]
b.box((2 * L, 6.2, .14), (0, 0, -3.25), 'concrete_dark'); S.person(b, (-4., -2.6 + .1, -3.18), -20, 'work', 'paint_yellow', 'paint_dark')
S.add(b, 'gallery', 'gallery', ex=(0, 0, -4.2), t=(.35, .8))
S.light((-6, -.4, 4.3), '#ffe6c2', .5, 6); S.light((5, -.4, 4.3), '#ffe6c2', .5, 6); S.light((0, -5, -1.5), '#cfe0ff', .35, 6)
S.view('hero', (-.5, 0, 2.2), 44, -62, 20, 34, cut=True); S.view('ex', (0, 0, 5.4), 72, -64, 16, 34, explode=1.); S.view('close', (-6, -.5, 2.6), 13, -68, 16, 40, cut=True)
