"""Y01 比大小 (1u = 150 km)：木星、地球、月球、長渡號，跟北冥號同一個比例"""
import numpy as np, math
import shiplib as S
from shiplib import *
import kit_k as K
mt = K.mt
for n, t, r in (('Y01_jup', 'Y01_jup', 1.), ('Y01_earth', 'M06_earth', .8), ('Y01_moon', 'Y01_cal', 1.)): mt(n, '#ffffff', t, [1, 1], r, 0.)
S.MATS['Y01_moon']['boost'] = 1.7
def globe(name, r, c, mat, seg=160, rot=0., tilt=0.):
    b = Builder(); V = []; th = np.linspace(0, math.pi, seg // 2 + 1); ph = np.linspace(0, TAU, seg + 1); A, B_ = np.meshgrid(th, ph, indexing='ij'); D = np.stack([np.sin(A) * np.cos(B_), np.sin(A) * np.sin(B_), np.cos(A)], -1).reshape(-1, 3); m = seg + 1; i, j = np.meshgrid(np.arange(seg // 2), np.arange(seg), indexing='ij'); o = (i * m + j).ravel()
    S.MATS[mat]['off'] = [rot / 360, 0]; b.sph_uv = c; b.mesh(D * r * (1, 1, .94 if name == 'jupiter' else 1) + np.array(c), np.stack([o, o + m, o + m + 1, o + 1], 1), mat, True); S.add(b, name, name, ext=True); S.anchor(name, (c[0] - r * .3, c[1] - r * .75, c[2] + r * .55))
globe('jupiter', 476.6, (-20, 330, -560), 'Y01_jup', 220, 205)
globe('earth', 42.5, (-150, -30, 96), 'Y01_earth', 120, 60)
globe('moon', 11.6, (-72, -40, 72), 'Y01_moon', 80, 20)
# 長渡號：0.33 單位長的小點，用瞄準框標出來
b = Builder(); c = np.array((40., -60., 70.)); b.lathe([(-.166, .02), (.1, .025), (.166, 0)], seg=12, mat='light_white'); 
with b.at(T(*c)): b.box((.5, .16, .16), (0, 0, 0), 'light_white')
with b.at(T(*c), R('z', 90)): b.torus(5, .16, 0, seg=64, tube=6, mat='K_amber'); [b.box((.3, .3, 3.2), tuple(np.array((0, math.cos(rad(a)), math.sin(rad(a)))) * 6.4), 'K_amber') if a % 180 else b.box((.3, 3.2, .3), tuple(np.array((0, math.cos(rad(a)), math.sin(rad(a)))) * 6.4), 'K_amber') for a in (0, 90, 180, 270)]
S.add(b, 'changdu', 'changdu', ext=True); S.anchor('changdu', tuple(c + (0, 0, 5)))
S.view('hero', (0, 100, -260), 2300, -76, 9, 34); S.view('ex', (0, 100, -260), 2300, -76, 9, 34)
