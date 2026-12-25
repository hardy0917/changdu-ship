"""K03 氫海：18 顆半徑 1,140 km 的液態氫球槽"""
import kit_k as K; from kit_k import *
h = K.begin('K03'); r0 = 7.5; mt('K03_h2', '#4f93d6', 'water', 7, rough=.35, emissive='#2f7fd0', estr=.5); mt('K03_foil', '#c98f3c', 'foil', 5, 1.1, .95)
K.hull(-h, h, 31, bands=((-h + 1.2, 'K_line'), (h - 1.2, 'K_amber'))); K.spine(-h, h); K.bulk(-h + .8); K.bulk(h - .8)
XS = ((-14.2, 17.4, 5), (0, 16.8, 35), (14.2, 15.6, 5)); T18 = [(x, R0, i * 60 + o) for x, R0, o in XS for i in range(6)]; front = lambda a: -100 < ((a + 180) % 360 - 180) < 0
W = (KEEP, CUT)
for nm, sel in (('f0', lambda x, a: front(a) and x < -5), ('f1', lambda x, a: front(a) and -5 < x < 5), ('f2', lambda x, a: front(a) and x > 5), ('bk', lambda x, a: not front(a) and 80 < a % 360 < 200), ('tp', lambda x, a: not front(a) and not 80 < a % 360 < 200)):
    L = [q for q in T18 if sel(q[0], q[2])]
    if not L: continue
    v = np.mean([P(a, R0, x) for x, R0, a in L], 0); ex = np.array((v[0] * .9, 0, 0)) + np.array((0, v[1], v[2])) / (np.linalg.norm(v[1:]) + .1) * 13
    for a, cut, d in SIDE:
        if cut and nm == 'bk': continue
        s = Builder(); fo = Builder(); aa = a if nm != 'bk' else (0, 360)
        for x, R0, q in L:
            with fo.at(T(P(q, R0, x))): fo.sphere(r0, seg=56, mat='K03_foil', a=aa, t=.12)
            with s.at(T(P(q, R0, x))):
                s.sphere(r0 - .22, seg=56, mat='steel', a=aa, t=.2)
                for u in (-.62, 0, .62): R_ = r0 * math.sqrt(1 - u * u); s.tube(R_ + .22, R_ - .1, u * r0 - .22, u * r0 + .22, aa, 60, 'hull_white' if u else 'accent')
                if not cut: s.cyl(1.0, r0 - .3, r0 + .7, 24, 'hull_grey', .1); s.cyl(1.2, -r0 - .7, -r0 + .3, 24, 'hull_grey', .1)
        t = 'cut' if cut else 'keep'; S.add(fo, f'foil_{nm}_{t}', 'foil', ex=ex + (d * 15 if cut else -d * 0), t=(.4, .95), cut=cut); S.add(s, f'tank_{nm}_{t}', 'tank', ex=ex + (d * 8 if cut else 0), t=(.4, .95), cut=cut)
    if nm != 'bk':
        w = Builder(); ba = Builder()
        for x, R0, q in L:
            with w.at(T(P(q, R0, x))): w.sphere(r0 - .5, seg=52, mat='K03_h2', a=KEEP); r = r0 - .5; [w.mesh(np.concatenate([[[0, 0, 0]], np.stack([r * np.cos(t), np.full(33, 0.), np.full(33, 0.)], 1) * 0 + np.stack([r * np.cos(t), r * np.sin(t) * math.sin(rad(e)), r * np.sin(t) * math.cos(rad(e))], 1)]), np.stack([np.zeros(32, int), np.arange(1, 33), np.arange(2, 34)], 1), 'K03_h2') for e in KEEP for t in [np.linspace(0, math.pi, 33)]]
            with ba.at(T(P(q, R0, x))):
                ba.cyl(.5, -r0 + .4, r0 - .4, 16, 'frame_white')
                for u in (-4.6, -2.3, 0, 2.3, 4.6): R_ = math.sqrt((r0 - .5) ** 2 - u * u); ba.tube(R_ + .06, R_ - .5, u - .07, u + .07, KEEP, 48, 'copper'); ba.tube(1.4, .5, u - .07, u + .07, seg=24, mat='copper'); [ba.rod(P(g_, 1.3, u), P(g_, R_ - .4, u), .06, 5, 'copper', caps=False) for g_ in (20, 70, 120, 170, 220, 240)]
        S.add(w, f'h2_{nm}', 'hydrogen', ex=ex, t=(.4, .95)); S.add(ba, f'baf_{nm}', 'baffle', ex=ex + (0, 0, 0), t=(.4, .95))
# 托架：球與球之間的桁架網，連到軸幹與承力骨架
b = Builder(); p_ = Builder(); m = Builder(); c = Builder()
for x, R0, q in T18:
    for dq in (-30, 30):
        a = q + dq; b.rod(P(a, R0 * .87, x), P(a, float(f(x, 3.7)), x), .24, 7, 'frame_white')
        if -112 < ((a + 180) % 360 - 180) < 12: continue
        b.sphere(.6, P(a, R0 * .87, x), 14, 'K_bronze')
    if x < 14: b.rod(P(q + 30, R0 * .87, x), P(q + 30, 14.6, x + 14.2), .2, 6, 'steel')
    b.rod(P(q, 4.6, x), P(q, R0 - r0, x), .5, 10, 'frame_white')
for x in (-21, -7.1, 7.1, 21):
    m.torus(6.4, .42, x, KEEP, 72, 12, 'accent_blue')
    for i in range(6):
        a = i * 60 + (5 if abs(x) > 10 else 35); p = P(a, 6.4, x); p_.box((1.7, 1.5, 1.5), p, 'hull_white', .2); 
        with p_.at(polar(a, 7.2, x)): p_.cyl(.0001, 0, .001) if 0 else None; p_.box((1.1, 1.0, .7), (0, 0, .2), 'tech', .1); p_.box((.8, .2, .2), (0, -.55, .3), 'light_blue')
for i in range(6): p = P(i * 60 + 20, 5.7); m.rod((-22, p[1], p[2]), (22, p[1], p[2]), .34, 10, 'accent_blue' if i % 2 else 'foil_silver')
for i in range(10):
    a = 24 + i * 24
    for x in (-10, 6):
        with c.at(polar(a, float(f(x, 5.0)), x)): c.box((5.2, 2.6, 1.6), (0, 0, 0), 'hull_white', .3); c.box((4.6, .3, .5), (0, -1.35, 0), 'light_blue'); [c.cyl(.42, -2.2 + k * 1.4, -1.2 + k * 1.4, 14, 'K_bronze') for k in range(4)]
S.add(b, 'cradle', 'cradle', ex=(0, 0, 0)); S.add(p_, 'pump', 'pump', ex=(0, 3, 3), t=(.6, 1)); S.add(m, 'main', 'main', ex=(0, 0, 0)); S.add(c, 'cryo', 'cryo', ex=(0, 15, -12), t=(.35, .85))
# 補氫口：外殼上的六個漏斗
for nm, AA, cu in (('k', (35, 95, 155, 215), False), ('c', (-85, -35), True)):
  b = Builder()
  for a in AA:
    with b.at(polar(a, float(f(-6)), -6), R('y', -90)): b.lathe([(-3.6, .8), (-.4, 1.0), (.2, 1.6), (.9, 2.6), (1.0, 2.6), (.4, 1.5), (-.2, .7)], seg=36, mat='hull_white'); b.tube(2.75, 2.55, .75, 1.0, seg=36, mat='K_line'); b.cyl(.7, -.4, -.2, 24, 'light_blue')
  S.add(b, f'intake_{nm}', 'intake', ex=(D1 * 62 if cu else D2 * 40), t=(0, .4), ext=True, cut=cu)
S.light(P(-55, 14, 0), '#cfe6ff', .8, 18); S.light(P(-20, 22, 14), '#fff1da', .5, 16); S.light(P(-100, 20, -14), '#cfe6ff', .5, 16)
K.views(h, 33, (((0, -16, 8), 50, -62, 22), ((14, -12, 10), 28, -50, 18)))
