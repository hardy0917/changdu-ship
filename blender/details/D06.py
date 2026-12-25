"""D06 冬眠艙間：一格六角艙 (五具冬眠艙)，中央那具打開、剖開。貼圖先跑 python blender/details/D06_tex.py"""
import math, numpy as np
import shiplib as S
from shiplib import *
rng = np.random.default_rng(6)
S.MATS['D06_ui'] = dict(color='#ffffff', rough=.4, metal=0, tex='D06_ui', tile=1, emissive='#ffffff', estr=2.0)
for k in range(16): S.MATS[f'u_{k}'] = dict(color='#ffffff', rough=.4, metal=0, tex=None, tile=1)
def mt(k, **d): S.MATS['D06_' + k] = {**dict(rough=.6, metal=0, tex=None, tile=1), **d}
mt('shell', color='#eceeea', rough=.35); mt('gel', color='#7fb3cf', rough=.45); mt('gel2', color='#c9dde6', rough=.5); mt('suit', color='#dfe5e6', rough=.8, tex='fabric', tile=.25); mt('suit2', color='#4a7f9c', rough=.8, tex='fabric', tile=.25); mt('blood', color='#a3201c', rough=.25, emissive='#a3201c', estr=.35); mt('vein', color='#37508f', rough=.25, emissive='#37508f', estr=.3); mt('frost', color='#e6f2f7', rough=1, tex='ice', tile=1.2); mt('warmglow', color='#2a1608', emissive='#ffb765', estr=3.0); mt('coldglow', color='#0a1a26', emissive='#5fb8ff', estr=2.6); mt('window', color='#bfe2f2', rough=.12, opacity=.32); mt('cutface', color='#dd6a26', rough=.6); mt('foam', color='#e3c46a', rough=1)

class B(Builder):
    def ui(s, k, w, h, loc=(0, 0, 0), rot=0, tilt=0):
        with s.at(T(*loc), R('z', rot), R('x', tilt)): s.mesh([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], np.array([[0, 1, 2, 3]]), f'u_{k}')
    def zcyl(s, r, x, y, z0, z1, mat, seg=20, bevel=0., r2=None):
        with s.at(T(x, y, z0), R('y', -90)): s.cyl(r, 0, z1 - z0, seg, mat, bevel, r2)
    def screen(s, k, w, h, loc, rot=0, tilt=-12):
        with s.at(T(*loc), R('z', rot), R('x', tilt)): s.box((w + .05, .045, h + .05), (0, .03, -.025), 'paint_dark', .012, True); s.ui(k, w, h, (0, .004, 0))
def fix(o, b):
    """把 u_k 假材質換成同一張 UI 圖集"""
    if o is None or not any(n.startswith('u_') for n in b.names): return o
    me = o.data; n = len(me.polygons); mi = np.zeros(n, np.int32); ls = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', mi); me.polygons.foreach_get('loop_start', ls); L = me.uv_layers['UVMap'].data; uv = np.zeros(len(L) * 2, np.float32); L.foreach_get('uv', uv); uv = uv.reshape(-1, 2); new = []; mp = {}
    for i, nm in enumerate(b.names):
        g = 'D06_ui' if nm.startswith('u_') else nm; g in new or new.append(g); mp[i] = new.index(g)
        if nm.startswith('u_'):
            k = int(nm[2:]); u0, v1 = k % 4 / 4 + .003, 1 - k // 4 / 4 - .003; u1, v0 = u0 + .244, v1 - .244
            for q, c in enumerate(((u0, v0), (u1, v0), (u1, v1), (u0, v1))): uv[ls[mi == i] + q] = c
    L.foreach_set('uv', uv.ravel()); me.materials.clear(); [me.materials.append(S.material(g)) for g in new]; me.polygons.foreach_set('material_index', np.array([mp[i] for i in mi], np.int32)); me.update(); return o
def add(b, name, part, **k): return fix(S.add(b, name, part, **k), b)
def inst(b, M, name, part, **k): return fix(S.inst(b, M, name, part, **k), b)

# ---------------------------------------------------------------- 超橢球殼 (艙體)
def sp(v, e): return np.sign(v) * np.abs(v) ** e
def sup(a, b_, c, e1, e2, et, om): return np.stack([a * sp(np.cos(et), e1) * sp(np.cos(om), e2), b_ * sp(np.cos(et), e1) * sp(np.sin(om), e2), c * sp(np.sin(et), e1)], -1)
def tub(b, dim, t, mat, up=False, om=(0, 360), ne=9, no=64, inner=None, cut='D06_cutface', e=(.55, .36), lim=90):
    a, l, c = dim; s = 1 if up else -1; et = np.radians(np.linspace(0, lim, ne)) * s; no = max(6, int(no * (om[1] - om[0]) / 360)); oo = np.radians(np.linspace(*om, no + 1)); E_, O = np.meshgrid(et, oo, indexing='ij'); P0 = sup(a, l, c, *e, E_, O).reshape(-1, 3); P1 = sup(a - t, l - t, c - t, *e, E_, O).reshape(-1, 3); n = no + 1; i, j = [v.ravel() for v in np.meshgrid(np.arange(ne - 1), np.arange(no), indexing='ij')]; q = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], 1); q = q if up else q[:, ::-1]
    b.mesh(P0, q, mat, True); b.mesh(P1, q[:, ::-1], inner or mat, True); j = np.arange(no); N = len(P0); V = np.vstack([P0, P1]); r = np.stack([j, j + N, j + N + 1, j + 1], 1); b.mesh(V, r if up else r[:, ::-1], 'steel')
    if om[1] - om[0] < 359.9:
        k = np.arange(ne - 1)
        for jj, f in ((0, 1), (no, -1)): r = np.stack([k * n + jj, (k + 1) * n + jj, (k + 1) * n + jj + N, k * n + jj + N], 1); b.mesh(V, r[:, ::f], cut)
A, Lh, Zr = .64, 1.46, 1.02          # 半寬、半長、艙緣高
NOTCH = (-1, 279)                    # 保留的角度；剖開的是靠鏡頭那一側 (腳端右側)

# ---------------------------------------------------------------- 睡眠者
def ell(b, p, r, mat, seg=20):
    f = np.linspace(-90, 90, seg // 2 + 1); a = np.linspace(0, TAU, seg + 1)[:-1]; V = np.array([[p[0] + r[0] * math.cos(rad(q)) * math.cos(t), p[1] + r[1] * math.cos(rad(q)) * math.sin(t), p[2] + r[2] * math.sin(rad(q))] for q in f for t in a]); m = len(f) - 1; i, j = [v.ravel() for v in np.meshgrid(np.arange(m), np.arange(seg), indexing='ij')]; k = (j + 1) % seg; b.mesh(V, np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], 1), mat, True)
def limb(b, P, Rr, mat, seg=14):
    """沿點列、逐點半徑的平滑肢體"""
    P = np.array(P, float); Rr = np.array(Rr, float); t = np.linspace(0, len(P) - 1, (len(P) - 1) * 4 + 1); C = np.stack([np.interp(t, np.arange(len(P)), P[:, k]) for k in range(3)], 1); C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4; rr = np.interp(t, np.arange(len(P)), Rr); rr[1:-1] = (rr[:-2] + 2 * rr[1:-1] + rr[2:]) / 4; V = []; a = np.linspace(0, TAU, seg + 1)[:-1]
    for i in range(len(C)): d = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); V.append(C[i] + rr[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    i, j = [v.ravel() for v in np.meshgrid(np.arange(len(C) - 1), np.arange(seg), indexing='ij')]; k = (j + 1) % seg; b.mesh(np.vstack(V), np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], 1), mat, True); ell(b, C[0], (rr[0],) * 3, mat, 12); ell(b, C[-1], (rr[-1],) * 3, mat, 12)
def sleeper(b):
    """仰臥，頭在 +Y，背貼 z=0"""
    ell(b, (0, .36, .125), (.185, .27, .125), 'D06_suit', 26); ell(b, (0, .10, .115), (.155, .24, .108), 'D06_suit', 24); ell(b, (0, -.10, .115), (.175, .17, .115), 'D06_suit', 24)
    for g in (-1, 1):
        limb(b, [(g * .09, -.12, .115), (g * .105, -.36, .12), (g * .11, -.56, .115)], [.088, .078, .058], 'D06_suit'); limb(b, [(g * .11, -.56, .115), (g * .115, -.72, .098), (g * .115, -.96, .075)], [.056, .058, .038], 'D06_suit'); limb(b, [(g * .115, -.98, .06), (g * .125, -1.01, .14), (g * .135, -1.02, .22)], [.042, .042, .030], 'D06_suit2'); ell(b, (g * .11, -.55, .125), (.062, .075, .062), 'D06_suit2', 14)
        ell(b, (g * .185, .50, .125), (.078, .085, .078), 'D06_suit2', 16); limb(b, [(g * .20, .49, .12), (g * .245, .30, .085), (g * .26, .20, .08)], [.058, .050, .042], 'D06_suit'); limb(b, [(g * .26, .20, .08), (g * .265, .05, .075), (g * .25, -.06, .075)], [.042, .040, .028], 'D06_suit'); ell(b, (g * .245, -.13, .075), (.038, .075, .022), 'skin', 14); [limb(b, [(g * (.222 + q * .017), -.17, .075), (g * (.222 + q * .017), -.225, .07)], [.0095, .007], 'skin', 6) for q in range(4)]
        limb(b, [(g * .05, .56, .215), (g * .12, .40, .238), (g * .12, .16, .22)], [.012, .012, .012], 'D06_suit2', 8)
    limb(b, [(0, .56, .115), (0, .68, .115)], [.062, .055], 'skin'); ell(b, (0, .80, .125), (.078, .112, .098), 'skin', 24); ell(b, (0, .845, .108), (.088, .100, .098), 'D06_suit2', 24); ell(b, (0, .765, .218), (.013, .020, .020), 'skin', 10); [ell(b, (g * .030, .805, .213), (.018, .008, .006), 'hair', 10) for g in (-1, 1)]; [ell(b, (g * .080, .79, .115), (.012, .024, .022), 'skin', 10) for g in (-1, 1)]
    ell(b, (0, .725, .212), (.040, .042, .026), 'D06_gel2', 16); limb(b, [(0, .72, .24), (0, .66, .29), (.10, .58, .27), (.30, .55, .16)], [.016, .016, .016, .016], 'D06_gel2', 8)
    b.box((.13, .10, .022), (0, .40, .245), 'paint_dark', .008); b.box((.09, .02, .006), (0, .40, .259), 'D06_warmglow'); b.box((.30, .055, .012), (0, .02, .218), 'fabric_blue', .004); b.box((.05, .07, .02), (0, .02, .226), 'steel', .005)

# ================================================================ 中央：打開的 3 號艙 (各零件都以艙心為原點)
CP = T(0, -2.4, 0); XP = dict(backframe=(0, 0, 0), cooling=(0, 0, .95), liner=(0, 0, 1.95), sleeper=(0, 0, 2.65), circulation=(0, -1.5, .5), monitor=(0, 0, 3.55), lid=(0, 0, 3.9))
def frame_(b):
    for g in (-1, 1):
        b.box((.12, 2.9, .14), (g * .42, 0, .22), 'frame_white', .02); b.box((.06, 2.5, .05), (g * .42, 0, .315), 'steel')
        for y in (-1.1, -.36, .36, 1.1):
            b.zcyl(.05, g * .42, y, .30, .52, 'steel', 14); [b.torus for _ in ()]
            for q in range(4):
                with b.at(T(g * .42, y, .33 + q * .045), R('y', 90)): b.torus(.075, .012, 0, seg=20, tube=6, mat='paint_orange')
            b.box((.18, .16, .03), (g * .42, y, .535), 'steel', .008)
        for y in (-1.2, 1.2):
            with b.at(T(g * .56, y, .11)): b.cyl(.11, -.05, .05, 20, 'rubber', .015); b.cyl(.06, -.06, .06, 14, 'steel', .01)
            b.box((.05, .10, .16), (g * .49, y, .17), 'paint_dark', .01)
    for y in (-1.3, -.72, 0, .72, 1.3): b.box((.84, .10, .10), (0, y, .22), 'frame_white', .02)
    b.box((.50, .62, .16), (0, .98, .24), 'paint_dark', .02); b.box((.30, .40, .02), (0, .98, .33), 'copper', .004); b.box((.56, .06, .30), (0, 1.48, .34), 'paint_dark', .02); [(b.zcyl(.001, 0, 0, 0, .001, 'steel', 3), b.rod((x, 1.50, z), (x, 1.62, z), .035, 14, m)) for x, z, m in ((-.18, .40, 'D06_blood'), (-.06, .40, 'D06_vein'), (.06, .40, 'copper'), (.18, .40, 'foil_silver'), (-.12, .28, 'steel'), (.12, .28, 'steel'))]
    for g in (-1, 1): b.pipe([(g * .30, -1.44, .22), (g * .30, -1.60, .22), (g * .30, -1.60, .42), (-g * .30, -1.60, .42)] if g > 0 else [(g * .30, -1.44, .22), (g * .30, -1.60, .22), (g * .30, -1.60, .42)], .022, 8, 'paint_orange', bend=.08)
b = B()
with b.at(CP): frame_(b)
add(b, 'c_frame', 'backframe', ex=XP['backframe'])

def coils(b, om, mat='copper'):
    for q, e in enumerate((-8, -20, -33, -47)):
        oo = np.radians(np.linspace(*om, 90)); P = sup(.585, 1.40, .455, .55, .36, np.full(90, rad(e)), oo); b.pipe(P, .017, 8, mat)
    for o in np.arange(om[0] + 8, om[1], 24.): b.pipe(sup(.590, 1.405, .46, .55, .36, np.radians(np.linspace(-8, -47, 7)), np.full(7, rad(o))), .011, 6, mat)
def cooling_(b, om):
    with b.at(T(0, 0, Zr)):
        tub(b, (A, Lh, .50), .030, 'D06_shell', om=om); coils(b, (om[0] + (1 if om[1] - om[0] < 350 else 0), 360 if om[1] - om[0] < 350 else 360)); tub(b, (.560, 1.375, .435), .016, 'steel', om=(0, 360) if om[1] - om[0] > 350 else (-1, 286))
        if om[1] - om[0] < 350: tub(b, (.606, 1.426, .478), .010, 'D06_foam', om=(om[0], om[1] - 1), lim=60)
        for o in np.arange(om[0] + 14, om[1] - 5, 30.): p = sup(A + .012, Lh + .012, .5, .55, .36, np.array(0.), np.array(rad(o))); b.box((.07, .07, .05), p - [0, 0, .035], 'steel', .012)
b = B()
with b.at(CP): cooling_(b, NOTCH); b.box((.34, .10, .16), (-.0, 1.50, .86), 'D06_shell', .03); b.box((.20, .02, .05), (0, 1.555, .88), 'D06_warmglow')
add(b, 'c_tub', 'cooling', ex=XP['cooling'], t=(.05, .8))
b = B()
with b.at(CP, T(0, 0, Zr)): tub(b, (A, Lh, .50), .030, 'D06_shell', om=(279.3, 358.7), cut='D06_shell')
add(b, 'c_tubcut', 'cooling', ex=(1.5, -.8, .95), t=(.0, .7), cut=True)

def liner_(b, seg=1):
    for i in range(8):
        y = -1.06 + i * .285; w = .80 if 0 < i < 7 else .66; b.box((w, .270, .10), (0, y, .72), ('D06_gel', 'D06_gel2')[i % 2], .035)
        for g in (-1, 1):
            if g > 0 and i < 3 and seg: continue
            b.box((.10, .270, .20), (g * .435, y, .84), ('D06_gel', 'D06_gel2')[i % 2], .035)
    with b.at(T(0, .84, .84)): [b.box((.09, .30, .13), (g * .165, 0, 0), 'D06_gel', .035) for g in (-1, 1)]; b.box((.42, .09, .13), (0, .18, 0), 'D06_gel', .035)
    for g in (-1, 1): b.pipe([(g * .30, -1.10, .665), (g * .30, 1.0, .665), (g * .12, 1.16, .665)], .014, 6, 'D06_vein', bend=.1)
b = B()
with b.at(CP): liner_(b)
add(b, 'c_liner', 'liner', ex=XP['liner'], t=(.12, .85))
b = B()
with b.at(CP, T(0, .0, .775)): sleeper(b)
add(b, 'c_body', 'sleeper', ex=XP['sleeper'], t=(.2, .9))

b = B()                                                        # 循環機組 (腳端)
with b.at(CP, T(0, -2.02, 0)):
    b.box((.96, .50, .52), (0, 0, .16), 'D06_shell', .05, True); b.box((.90, .02, .36), (0, -.252, .24), 'paint_dark', base=True); [b.zcyl(.05, x, y, .02, .17, 'rubber', 12) for x in (-.38, .38) for y in (-.17, .17)]
    for x, m in ((-.27, 'D06_blood'), (.02, 'D06_vein')):       # 滾輪幫浦
        with b.at(T(x, -.262, .43), R('z', -90)): b.cyl(.125, 0, .05, 30, 'steel', .008); b.torus(.10, .014, .052, seg=30, tube=8, mat=m); [b.rod((.05, .07 * math.cos(t), .07 * math.sin(t)), (.085, .07 * math.cos(t), .07 * math.sin(t)), .024, 12, 'paint_white') for t in np.linspace(0, TAU, 4)[:-1]]; b.cyl(.03, .05, .09, 12, 'paint_orange', .006)
    b.screen(7, .20, .15, (.31, -.27, .36), 0, 0)
    for x, m, h in ((-.33, 'D06_blood', .36), (-.12, 'foil_silver', .42), (.10, 'D06_vein', .36), (.31, 'D06_foam', .30)): b.zcyl(.075, x, .04, .68, .68 + h, 'D06_window', 22, .01); b.zcyl(.052, x, .04, .69, .67 + h * .8, m, 18, .01); b.zcyl(.082, x, .04, .68, .71, 'steel', 22, .006); b.zcyl(.082, x, .04, .66 + h, .69 + h, 'steel', 22, .006); b.zcyl(.02, x, .04, .69 + h, .74 + h, 'steel', 10)
    for x, m, tx in ((-.33, 'D06_blood', -.10), (.10, 'D06_vein', .10)): z = 1.10; b.pipe([(x, .04, z - .02), (x, .04, z + .14), (x * .6, .30, 1.32), (tx, .60, 1.22), (tx, .95, 1.02), (tx, 1.72, 1.03), (tx * 1.1, 1.92, .96)], .017, 10, m, bend=.12)
add(b, 'c_loop', 'circulation', ex=XP['circulation'], t=(.1, .8))
b = B()                                                        # 監測環
with b.at(CP):
    for y, r in ((.36, .46), (-.10, .44)):
        t = np.linspace(-.12, math.pi + .12, 34); b.pipe([(r * math.cos(q), y, .93 + .40 * math.sin(q)) for q in t], .026, 10, 'D06_shell')
        for q in np.linspace(.5, math.pi - .5, 5): c = np.array([r * math.cos(q), y, .93 + .40 * math.sin(q)]); d = np.array([-math.cos(q), 0, -math.sin(q)]); b.rod(c, c + d * .07, .022, 12, 'steel'); b.rod(c + d * .07, c + d * .078, .026, 12, 'D06_warmglow')
        for g in (-1, 1): b.box((.05, .09, .09), (g * r, y, .90), 'steel', .01)
    b.box((.05, .50, .03), (0, .13, 1.345), 'D06_shell', .01); b.pipe([(.44, .36, 1.0), (.66, .55, 1.05), (.80, .86, 1.10), (.80, .92, 1.40)], .018, 8, 'frame_white', bend=.12); b.screen(2, .52, .39, (.80, .90, 1.34), 24, -10)
    t = np.linspace(.35, math.pi - .35, 20); b.pipe([(.135 * math.cos(q), .86, .885 + .175 * math.sin(q)) for q in t], .012, 8, 'D06_shell'); [b.pipe([(.12 * math.cos(q), .86, .885 + .165 * math.sin(q)), (.16 * math.cos(q), 1.0, 1.10), (.30, 1.10, 1.06), (.60, .92, 1.06)], .0045, 5, 'paint_yellow', bend=.05) for q in np.linspace(.6, 2.5, 7)]
add(b, 'c_monitor', 'monitor', ex=XP['monitor'], t=(.28, .95))
def lid_(b, glow):
    tub(b, (A, Lh, .44), .030, 'D06_shell', True, ne=9, inner='D06_gel2')
    for y0, y1, w in ((.42, 1.06, .33), (-.98, .16, .20)):       # 觀察窗
        n = 14; V = []
        for y in np.linspace(y0, y1, n):
            for x in np.linspace(-w, w, 9): e = max(0, 1 - (abs(x) / A) ** 3.4 - (abs(y) / Lh) ** 5) ** .42; V.append((x, y, .44 * e + .012))
        i, j = [v.ravel() for v in np.meshgrid(np.arange(n - 1), np.arange(8), indexing='ij')]; b.mesh(V, np.stack([i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j], 1), 'glass_dark', True); V = np.array(V).reshape(n, 9, 3); b.pipe(np.vstack([V[0], V[1:, -1], V[-1, ::-1][1:], V[::-1, 0][1:]]), .016, 6, 'steel', closed=False)
    b.box((.34, .05, .02), (0, .28, .452), glow, .005); [b.box((.05, .22, .05), (g * (A + .02), y, .03), 'steel', .012) for g in (-1, 1) for y in (-.8, 0, .8)]
    oo = np.radians(np.linspace(0, 360, 80)); b.pipe(sup(A - .015, Lh - .015, .44, .55, .36, np.zeros(80), oo)[:-1] - [0, 0, .008], .014, 6, 'rubber', closed=True)
b = B()
with b.at(CP, T(-A - .02, 0, Zr + .03), R('y', -104), T(A + .02, 0, 0)): lid_(b, 'D06_warmglow'); [b.box((.10, .5, .01), (x, y, .16), 'D06_warmglow') for x, y in ()]
with b.at(CP):
    for y in (-.9, .9): b.rod((-.60, y, .82), (-.88, y, 1.18), .022, 10, 'steel'); b.rod((-.88, y, 1.18), (-1.0, y, 1.34), .013, 8, 'chrome' if 'chrome' in S.MATS else 'steel'); b.box((.07, .12, .10), (-.66, y, 1.0), 'paint_dark', .015)
add(b, 'c_lid', 'lid', ex=XP['lid'], t=(.35, 1))

# ================================================================ 其餘四具 (闔上)
def closed():
    b = B(); frame_(b); cooling_(b, (0, 360))
    with b.at(T(0, 0, Zr + .012)): lid_(b, 'D06_coldglow')
    with b.at(T(0, .55, Zr + .16)): ell(b, (0, .22, .03), (.07, .10, .09), 'skin', 16); ell(b, (0, .26, .01), (.08, .09, .09), 'D06_suit2', 14)
    b.box((.74, .05, .22), (0, -1.50, .74), 'D06_shell', .02); b.box((.60, .012, .03), (0, -1.53, .66), 'D06_coldglow'); b.box((.42, .40, .20), (0, -1.66, .24), 'paint_dark', .03); return b
HM = T(7.6, -.7, 2.35) @ R('z', 62) @ R('x', -7); PC = closed(); DX = (-8.4, -4.2, 0, 4.2, 8.4); inst(PC, np.concatenate([xf([(DX[0], 2.25, .0), (DX[1], 2.25, .0), (DX[3], 2.25, .0)]), HM[None]]), 'pods', 'pods')
b = B()
for i, x in enumerate(DX):
    if i in (0, 1, 3): b.ui(8 + i, .56, .42 * .42 / .42, (x, .70 - .0, .30 + .30 - .22)) if False else None
# ---------------------------------------------------------------- 接駁牆：五個艙位
b = B()
for i, x in enumerate(DX):
    b.box((3.0, .34, 3.2), (x, 4.30, .0), 'paint_white', .06, True); b.box((1.7, .10, 1.7), (x, 4.10, .10), 'paint_dark', .04, True); gl = ('D06_coldglow', 'D06_warmglow')[i == 2]
    with b.at(T(x, 4.04, Zr), R('z', -90)): b.tube(.86, .80, -.04, .02, seg=48, mat=gl); b.tube(.98, .87, -.06, .06, seg=48, mat='steel', bevel=.015)
    for u, z, m in ((-.18, .40, 'D06_blood'), (-.06, .40, 'D06_vein'), (.06, .40, 'copper'), (.18, .40, 'foil_silver'), (-.12, .28, 'steel'), (.12, .28, 'steel')): b.rod((x + u, 3.92, z), (x + u, 4.10, z), .045, 14, m)
    b.screen(i, .92, .69, (x + .42, 4.08, 2.12), 0, 0); b.ui(8 + i, .62, .465, (x - .62, 4.115, 2.24)); b.box((2.6, .06, .05), (x, 4.11, 3.02), 'light_white')
    for u in (-1.2, 1.2): b.pipe([(x + u, 4.16, .05), (x + u, 4.16, 1.6), (x + u * .8, 4.16, 1.9), (x + u * .8, 4.16, 3.2)], .045, 8, ('foil_silver', 'copper')[u > 0], bend=.15)
    if i < 4: b.box((1.06, .22, 3.4), (x + 2.1, 4.34, 0), 'frame_white', .04, True); b.box((.62, .05, 1.1), (x + 2.1, 4.21, .9), 'tech', base=True); b.box((.30, .04, .06), (x + 2.1, 4.20, 2.3), 'light_blue'); [b.box((.10, .05, .10), (x + 2.1 + q * .2, 4.20, 2.6), 'steel', .01) for q in (-1, 0, 1)]
add(b, 'dockwall', 'dock', ex=(0, 3.4, 0), t=(0, .6))

# ================================================================ 搬運臂 (天花軌道)
b = B(); GZ = 5.75
for y in (-1.3, .1): b.box((22.6, .22, .10), (0, y, GZ + .30), 'steel'); b.box((22.6, .06, .30), (0, y, GZ + .10), 'frame_white'); b.box((22.6, .22, .08), (0, y, GZ - .08), 'steel', .01)
with b.at(T(4.6, -.6, GZ - .12)):
    b.box((1.5, 2.1, .34), (0, 0, -.10), 'paint_orange', .06); [b.zcyl(.10, u, v, .02, .20, 'rubber', 16) for u in (-.55, .55) for v in (-.7, .7)]; b.box((.9, .5, .24), (0, .3, -.36), 'paint_dark', .04); b.zcyl(.34, 0, 0, -.62, -.26, 'D06_shell', 32, .04)
    P = [np.array(p) for p in ((0, 0, -.72), (1.25, -.25, -1.05), (2.45, -.05, -.62), (2.9, -.10, -1.10))]; RR = (.27, .24, .20, .16)
    for i in range(3): b.beam(P[i], P[i + 1], .30 - i * .05, .26 - i * .04, 'D06_shell', .05); d = P[i + 1] - P[i]; b.rod(P[i] + d * .2 + [0, 0, .19 - i * .03], P[i] + d * .8 + [0, 0, .19 - i * .03], .025, 8, 'rubber')
    for p, r in zip(P, RR):
        with b.at(T(*p), R('z', 90)): b.cyl(r, -r * .9, r * .9, 28, 'paint_dark', .03); b.cyl(r * .55, -r * 1.02, r * 1.02, 24, 'paint_orange', .02)
with b.at(HM):                                                 # 抓具
    b.box((.30, 1.9, .16), (0, .05, 1.88), 'paint_dark', .04); b.zcyl(.13, 0, .05, 1.92, 2.18, 'steel', 20, .02)
    for y in (-.72, .82):
        b.box((1.46, .14, .10), (0, y, 1.80), 'steel', .02)
        for g in (-1, 1): b.pipe([(g * .70, y, 1.80), (g * .82, y, 1.55), (g * .80, y, .95), (g * .52, y, .50)], .045, 8, 'steel', bend=.12); b.box((.16, .20, .10), (g * .60, y, .60), 'paint_orange', .02)
add(b, 'arm', 'arm', ex=(0, 0, 2.2), t=(0, .6))

# ================================================================ 醫護操作台
b = B(); CX = -6.6
with b.at(T(CX, -2.7, 0), R('z', 0)):
    a = np.radians(np.linspace(-150, -30, 25)); ri, ro = 1.05, 1.75; [b.mesh([(ri * math.cos(p), ri * math.sin(p) + .9, .92), (ro * math.cos(p), ro * math.sin(p) + .9, .92), (ro * math.cos(q), ro * math.sin(q) + .9, .92), (ri * math.cos(q), ri * math.sin(q) + .9, .92), (ri * math.cos(p), ri * math.sin(p) + .9, .86), (ro * math.cos(p), ro * math.sin(p) + .9, .86), (ro * math.cos(q), ro * math.sin(q) + .9, .86), (ri * math.cos(q), ri * math.sin(q) + .9, .86)], np.array([[0, 1, 2, 3], [7, 6, 5, 4], [1, 5, 6, 2], [4, 0, 3, 7]]), 'paint_white') for p, q in zip(a[:-1], a[1:])]
    b.tube(1, .99, 0, .001, (0, 1), 3, 'steel') if False else None
    for p, q in zip(a[:-1], a[1:]): b.mesh([(1.62 * math.cos(p), 1.62 * math.sin(p) + .9, .0), (1.62 * math.cos(q), 1.62 * math.sin(q) + .9, .0), (1.62 * math.cos(q), 1.62 * math.sin(q) + .9, .86), (1.62 * math.cos(p), 1.62 * math.sin(p) + .9, .86)], np.array([[0, 1, 2, 3]]), 'D06_shell'); b.mesh([(1.625 * math.cos(p), 1.625 * math.sin(p) + .9, .60), (1.625 * math.cos(q), 1.625 * math.sin(q) + .9, .60), (1.625 * math.cos(q), 1.625 * math.sin(q) + .9, .64), (1.625 * math.cos(p), 1.625 * math.sin(p) + .9, .64)], np.array([[0, 1, 2, 3]]), 'D06_coldglow')
    for an, k in ((-138, 5), (-90, 6), (-42, 2)): p = (1.46 * math.cos(rad(an)), 1.46 * math.sin(rad(an)) + .9); b.zcyl(.03, *p, .92, 1.06, 'steel', 10); b.screen(k, .72, .54, (p[0], p[1], 1.06), an + 90 + 180, -12)
    for an in (-114, -66): p = (1.28 * math.cos(rad(an)), 1.28 * math.sin(rad(an)) + .9); b.at; b.box((.42, .16, .02), (*p, .935), 'paint_dark', .005); b.zcyl(.035, p[0] + .3, p[1], .92, 1.02, 'paint_orange', 14)
    b.zcyl(.26, 0, .95, .0, .05, 'steel', 24, .01); b.zcyl(.04, 0, .95, .05, .46, 'steel', 12); b.box((.48, .46, .08), (0, .95, .46), 'fabric_blue', .03, True); b.box((.44, .07, .46), (0, 1.19, .62), 'fabric_blue', .03, True)
add(b, 'console', 'console', ex=(-3.4, -1.0, 0), t=(0, .6))

# ---------------------------------------------------------------- 醫護
def medic(b, x, y, rot, pose, top='fabric_white', bot='fabric_blue', tab=True):
    S.person(b, (x, y, 0), rot, pose, top, bot, 1.74)
    with b.at(T(x, y, 0), R('z', rot)):
        z = 1.40 if pose != 'sit' else .98; b.box((.10, .012, .06), (.08, .152, z - .10), 'paint_orange', .003); b.box((.30, .10, .20), (0, -.17, z - .18), 'paint_dark', .03)
        if tab: b.box((.30, .22, .018), (0, .50, z - .20), 'paint_dark', .006); b.box((.27, .19, .004), (0, .50, z - .188), 'screen')
b = B(); medic(b, CX, -1.62, 180, 'sit', tab=False); medic(b, 1.55, -2.0, 66, 'work', 'fabric_white', 'fabric_green'); medic(b, -2.05, -.62, 214, 'stand', 'fabric_warm', 'fabric_grey', False) if False else None
add(b, 'staff', 'staff')

# ================================================================ 補給車與藥櫃
b = B()
with b.at(T(2.9, -3.9, 0), R('z', -18)):
    b.box((.9, .5, .05), (0, 0, .16), 'steel', .01); [b.box((.86, .46, .22), (0, 0, .32 + i * .25), ('D06_shell', 'paint_orange', 'D06_shell')[i], .02) for i in range(3)]; [b.box((.24, .02, .03), (0, -.24, .34 + i * .25), 'steel') for i in range(3)]; b.box((.9, .5, .03), (0, 0, .98), 'steel', .01); [b.zcyl(.05, x, y, .02, .12, 'rubber', 12) for x in (-.38, .38) for y in (-.2, .2)]; [b.zcyl(.04, -.32 + i * .13, .08, 1.0, 1.16, ('D06_foam', 'D06_blood', 'D06_gel', 'D06_window')[i % 4], 12, .008) for i in range(5)]; b.box((.30, .22, .10), (.18, -.08, 1.04), 'paint_white', .02)
    b.rod((.40, .20, .98), (.40, .20, 2.05), .012, 8, 'steel'); b.rod((.22, .20, 2.0), (.58, .20, 2.0), .010, 6, 'steel'); [(b.box((.13, .05, .22), (.40 + g * .16, .20, 1.82), m, .02), b.pipe([(.40 + g * .16, .20, 1.70), (.40 + g * .1, .15, 1.45), (.2, .0, 1.1)], .006, 5, 'D06_gel2', bend=.08)) for g, m in ((-1, 'D06_foam'), (1, 'D06_gel'))]
with b.at(T(10.0, 2.2, 0), R('z', -90)):
    b.box((3.0, .60, 2.3), (0, 0, 0), 'D06_shell', .04, True)
    for i in range(5):
        for j in range(4): b.box((.54, .02, .48), (-1.18 + i * .59, -.31, .14 + j * .53), 'glass_frost' if (i + j) % 3 else 'paint_white', .006, True); b.box((.14, .03, .02), (-1.18 + i * .59, -.325, .54 + j * .53), 'steel'); (i + j) % 3 and [b.box((.08, .10, .16), (-1.36 + i * .59 + q * .12, -.24, .16 + j * .53), ('D06_foam', 'D06_gel', 'paint_orange', 'D06_gel2')[(i + q + j) % 4], base=True) for q in range(4)]
add(b, 'supplies', 'console', ex=(2.6, -.6, 0), t=(0, .6))

# ================================================================ 房間：六角艙格的下半截
def wallx(z): return 10.7 + z * math.tan(rad(30))               # 側牆往外斜 30°
YF, YB = -5.4, 4.5; b = B()
b.box((21.4, YB - YF, .10), (0, (YF + YB) / 2, -.10), 'floor', base=True)
for x in np.arange(-10.2, 10.3, 1.7): b.box((.03, YB - YF, .012), (x, (YF + YB) / 2, 0), 'paint_dark', base=True)
for y in np.arange(YF + .9, YB, 1.8): b.box((21.4, .03, .012), (0, y, 0), 'paint_dark', base=True)
for g in (-1, 1): b.box((21.0, .07, .02), (0, -2.4 + g * 2.55 if g < 0 else .55, 0), 'paint_orange', base=True)
for g in (-.42, .42): b.box((.08, 5.4, .035), (g + .0, .4, 0), 'paint_orange', base=True)            # 艙車軌
for x in (-3.2, -1.7, 1.7, 3.2): b.pipe([(x - .3, -4.7, 0), (x - .3, -4.7, .10), (x + .3, -4.7, .10), (x + .3, -4.7, 0)], .022, 8, 'steel', bend=.05)                            # 腳扣桿
add(b, 'floor', 'room'); b = B()
def slab(b, x0, z0, x1, z1, y0, y1, t, mat, inn=None):
    d = np.array([x1 - x0, z1 - z0]); L = np.linalg.norm(d); n = np.array([-d[1], d[0]]) / L * t; V = [(x0, y, z0) if k == 0 else (x1, y, z1) if k == 1 else (x1 + n[0], y, z1 + n[1]) if k == 2 else (x0 + n[0], y, z0 + n[1]) for y in (y0, y1) for k in range(4)]; b.mesh(V, np.array([[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]), mat)
HT = 6.4
for g in (-1, 1):
    with b.at(*([] if g > 0 else [Sc(-1, 1, 1)])):
        slab(b, wallx(0), 0, wallx(HT), HT, YF, YB, -.10, 'paint_white'); slab(b, wallx(0) + .14, 0, wallx(HT) + .14, HT, YF, YB, -.42, 'foil_gold'); slab(b, wallx(0) + .62, 0, wallx(HT) + .62, HT, YF, YB, -.14, 'hull_white')
        for y in (YF + .16, -2.1, 1.2, YB - .16): slab(b, wallx(0) - .20, 0, wallx(HT) - .20, HT, y - .14, y + .14, -.24, 'frame_white')
        for z in (1.6, 3.6, 5.5): b.box((.05, YB - YF - .8, .07), (wallx(z) - .06, (YF + YB) / 2, z), 'light_white'); 
        for y in (-3.7, -.4): 
            with b.at(T(wallx(2.6) - .04, y, 2.6), R('y', 30)): b.box((.05, 2.0, 1.2), (0, 0, 0), 'tech_dark', .01); b.box((.06, .4, .5), (-.01, -.5, 0), 'data'); b.box((.08, .3, .3), (0, .5, .1), 'steel', .02)
w0, w1 = wallx(0) + .05, wallx(HT) + .05; b.mesh([(sx * w, y, z) for y in (YB - .02, YB + .24) for sx, w, z in ((-1, w0, 0), (1, w0, 0), (1, w1, HT), (-1, w1, HT))], np.array([[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [2, 6, 7, 3], [1, 5, 6, 2], [3, 7, 4, 0]]), 'paint_grey')
for x in (-8.4, -4.2, 0, 4.2, 8.4): b.box((3.3, .06, 1.9), (x, YB - .10, 3.62), 'paint_dark', .02, True); [b.box((3.2, .10, .05), (x, YB - .16, 3.75 + q * .2), 'paint_grey', base=True) for q in range(4)]; b.box((2.6, .05, .06), (x, YB - .19, 5.85), 'light_white')
b.ui(13, 1.36, 1.02, (-2.1, YB - .20, 4.66)); b.ui(15, 1.36, 1.02, (2.1, YB - .20, 4.66))
b.box((26.4, .5, .34), (0, YB - .1, HT - .04), 'frame_white', .05); [b.box((.22, YB - YF - .3, .30), (x, (YF + YB) / 2, HT + .02), 'frame_white', .04) for x in (-10.4, 10.4)]
add(b, 'room', 'room', ex=(0, 5.6, 0), t=(0, .6))
b = B()                                                        # 切開的前牆與艙門
b.box((25.4, .26, 6.2), (0, YF - .25, 0), 'paint_white', .04, True); [b.box((3.2, .10, 4.6), (x, YF - .42, .7), 'hull_white', .06, True) for x in (-9.0, -5.2, 5.2, 9.0)]
with b.at(T(0, YF - .5, 2.6), R('z', 90)): b.tube(2.45, 2.05, -.25, .18, seg=6, mat='hull_grey', bevel=.05); b.tube(2.05, 1.98, -.10, -.02, seg=6, mat='D06_coldglow'); b.cyl(2.0, -.05, .06, 6, 'hull_white', .04)
add(b, 'frontwall', 'room', ex=(0, -7, 0), t=(0, .5), cut=True)

# ================================================================ 地板夾層：低溫供應
b = B(); Z0 = -2.5; b.box((21.4, 9.9, .16), (0, (YF + YB) / 2, Z0 - .16), 'hull_dark', base=True)
for x in np.arange(-10.4, 10.5, 2.6): b.box((.16, 9.7, .30), (x, (YF + YB) / 2, -.42), 'frame', base=True); [b.box((.14, .14, 2.1), (x, y, Z0), 'frame', base=True) for y in (YF + .2, -1.6, YB - .4)]
for y, z, r, m in ((-4.6, -1.85, .26, 'D06_frost'), (-4.0, -1.9, .20, 'D06_frost'), (-3.35, -1.95, .16, 'copper'), (-4.75, -.80, .09, 'copper'), (-4.45, -.80, .09, 'foil_silver'), (-4.15, -.80, .07, 'D06_vein'), (-3.9, -.80, .07, 'D06_blood')):
    b.rod((-10.7, y, z), (10.7, y, z), r, 20, m); [b.box((.10, r * 2.6, r * 2.6), (x, y, z), 'steel', .02) for x in np.arange(-9.1, 10, 2.6)]
for i, x in enumerate((-8.2, -2.6, 3.0, 8.4)):                    # 冷凍機與幫浦
    with b.at(T(x, -2.0, Z0)):
        b.box((1.9, 1.3, .12), (0, 0, 0), 'paint_dark', .02, True)
        with b.at(T(-.85, 0, .62)): b.cyl(.42, 0, 1.05, 30, 'D06_shell', .06); b.cyl(.30, 1.05, 1.45, 24, 'paint_orange', .04); [b.tube(.45, .40, q, q + .05, seg=30, mat='steel') for q in (.15, .5, .85)]; b.cyl(.12, 1.45, 1.62, 16, 'steel', .02)
        b.pipe([(-.3, 0, 1.02), (-.3, 0, 1.45), (-.3, -1.9, 1.45), (-.3, -1.9, .90)], .08, 12, 'D06_frost', bend=.2); b.pipe([(.25, 0, 1.02), (.25, 0, 1.25), (.25, -1.3, 1.25), (.25, -1.3, .6)], .055, 10, 'copper', bend=.2)
        with b.at(T(-.3, -1.0, 1.45)): b.zcyl(.05, 0, 0, .05, .30, 'steel', 12); [b.rod((0, 0, .30), (.17 * math.cos(t), .17 * math.sin(t), .30), .012, 6, 'paint_red') for t in np.linspace(0, TAU, 6)[:-1]]; b.at; b.box((.22, .22, .20), (0, 0, 0), 'steel', .04)
        with b.at(T(-.3, -1.0, 1.75), R('y', 90)): b.torus(.17, .018, 0, seg=24, tube=8, mat='paint_red')
for i, x in enumerate((-5.4, .2, 5.7)): b.zcyl(.52, x, -2.1, Z0, Z0 + 1.75, 'foil_silver', 32, .16); b.zcyl(.12, x, -2.1, Z0 + 1.75, Z0 + 1.95, 'steel', 16, .02); [b.zcyl(.545, x, -2.1, Z0 + q, Z0 + q + .06, 'paint_dark', 32) for q in (.35, 1.25)]; b.pipe([(x, -2.1, Z0 + 1.9), (x, -2.1, -.45), (x, -3.9, -.45), (x, -3.9, -.75)], .05, 10, 'D06_frost', bend=.12)
for x in DX[:1] + DX[1:]: b.pipe([(x + .06, 3.6, -.1), (x + .06, 3.6, -.9), (x + .06, -4.45, -.9)], .05, 8, 'foil_silver', bend=.2)
b.ui(14, .9, .675, (-6.7, YF + .02, -1.3)); b.box((.96, .03, .72), (-6.7, YF + .05, -1.32), 'steel', base=True); [b.box((3.0, .06, .05), (x, YF + .4, -.36), 'light_blue') for x in (-7.8, -1.3, 5.2)]
add(b, 'coldplant', 'coldplant', ex=(0, 0, -3.4), t=(0, .6))

S.light((.6, -4.2, 4.2), '#ffe2ba', 1.0, 9); S.light((-6, 1.0, 4.6), '#d5ebff', 1.0, 13); S.light((6.5, 1.0, 4.8), '#d5ebff', 1.0, 13); S.light((0, -4.2, -1.3), '#9fd0ff', .8, 9)
for k, p in dict(lid=(-1.4, -2.4, 2.0), monitor=(.3, -2.0, 1.45), sleeper=(0, -1.6, 1.02), liner=(.4, -3.2, .95), circulation=(0, -4.7, .7), cooling=(.5, -3.4, .7), backframe=(.5, -2.0, .25), pods=(-4.2, 1.6, 1.4), dock=(0, 4.0, 2.4), arm=(5.8, -.8, 4.8), console=(-7.6, -3.3, 1.2), staff=(1.55, -2.0, 1.75), coldplant=(4, -5.2, -1.4), room=(10.8, -4, 4)).items(): S.anchor(k, p)
S.view('hero', target=(0, -.6, 1.5), dist=54, az=-72, el=19, cut=True)
S.view('ex', target=(0, .6, 2.1), dist=60, az=-66, el=19, cut=True, explode=1)
S.view('close', target=(.0, -2.7, 1.0), dist=7.6, az=-50, el=30, cut=True)
S.view('podex', target=(0, -2.8, 3.0), dist=16, az=-58, el=16, cut=True, explode=1)
S.view('under', target=(1, -4.5, -1.0), dist=14, az=-70, el=10, cut=True)
S.view('closed', target=(0, -.6, 1.5), dist=54, az=-72, el=19)
