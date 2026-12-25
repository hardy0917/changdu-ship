"""D04 住宅街區「旭光樓」。貼圖先跑 python blender/details/D04_tex.py"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sys.modules['shiplib'].__file__)), 'details'))
import shiplib as S
from shiplib import *
from D04_pal import COL, SIGN
rng = np.random.default_rng(12)
S.MATS['D04_pal'] = dict(color='#ffffff', rough=1, metal=0, tex='D04_pal', tile=1); S.MATS['D04_sign'] = dict(color='#ffffff', rough=1, metal=0, tex='D04_sign', tile=1, emissive='#ffffff', estr=1.6); S.MATS['D04_room'] = dict(color='#ffffff', rough=1, metal=0, tex='D04_room', tile=1, emissive='#ffffff', estr=1.3)
for k, h in COL.items(): S.MATS['p_' + k] = dict(color=h, rough=.65, metal=0, tex=None, tile=1)
for k in SIGN: S.MATS['s_' + k] = dict(color='#ffffff', rough=.5, metal=0, tex=None, tile=1)
for k in range(8): S.MATS[f'r_{k}'] = dict(color='#ffffff', rough=.3, metal=0, tex=None, tile=1)
CI = {('p_' + k): ((i % 16 + .5) / 16, 1 - (i // 16 + .5) / 16) for i, k in enumerate(COL)}
SI = {('s_' + k): (i % 4 / 4, 1 - (i // 4 + 1) / 8, (i % 4 + 1) / 4, 1 - (i // 4) / 8) for i, k in enumerate(SIGN)}
RI = {f'r_{i}': (i % 4 / 4, 1 - (i // 4 + 1) / 2, (i % 4 + 1) / 4, 1 - (i // 4) / 2) for i in range(8)}

class B(Builder):
    """色名直接當材質用；之後 bake() 把所有色票併成一個材質"""
    sub = {}
    def mesh(s, V, F, mat='grey', smooth=False):
        mat = s.sub.get(mat, mat); super().mesh(V, F, 'p_' + mat if mat in COL else mat, smooth)
    lod = 0
    def lathe(s, prof, a=(0, 360), seg=64, mat='hull_grey', **k):
        if s.lod: seg = min(seg, s.lod); k['smooth'] = True
        super().lathe(prof, a, seg, mat, **k)
    def sphere(s, r, loc=(0, 0, 0), seg=48, mat='hull_grey', a=(0, 360), t=0., squash=1.):
        if not s.lod: return super().sphere(r, loc, seg, mat, a, t, squash)
        k = 6 if r > .09 else 4; f = np.linspace(0, math.pi, k + 1); P = np.stack([-np.cos(f) * r * squash, np.sin(f) * r], 1); P[0, 1] = P[-1, 1] = 0
        with s.at(T(*loc)): super().lathe(P, a, 9 if r > .09 else 6, mat, sharp=None)
    def rod(s, p0, p1, r, seg=8, mat='frame', r2=None, caps=True): super().rod(p0, p1, r, min(seg, s.lod or 99), mat, r2, caps and not s.lod)
    def sign(s, k, w, h, loc=(0, 0, 0), rot=0, tilt=0, pre='s_'):
        """面向局部 -Y 的招牌面"""
        with s.at(T(*loc), R('z', rot), R('x', tilt)): super(B, s).mesh([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], np.array([[0, 1, 2, 3]]), pre + str(k))
def bake(o, b):
    if o is None: return
    me = o.data; n = len(me.polygons); mi = np.zeros(n, np.int32); lt = np.zeros(n, np.int32); ls = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', mi); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('loop_start', ls)
    L = me.uv_layers['UVMap'].data; uv = np.zeros(len(L) * 2, np.float32); L.foreach_get('uv', uv); uv = uv.reshape(-1, 2); new = []; mp = {}; lm = np.repeat(mi, lt)
    for i, nm in enumerate(b.names):
        g = 'D04_pal' if nm in CI else 'D04_sign' if nm in SI else 'D04_room' if nm in RI else nm
        if g not in new: new.append(g)
        mp[i] = new.index(g)
        if nm in CI: uv[lm == i] = CI[nm]
        elif nm in SI or nm in RI:
            u0, v0, u1, v1 = (SI.get(nm) or RI[nm]); st = ls[mi == i]
            for k, c in enumerate(((u0, v0), (u1, v0), (u1, v1), (u0, v1))): uv[st + k] = c
    L.foreach_set('uv', uv.ravel()); me.materials.clear(); [me.materials.append(S.material(g)) for g in new]; me.polygons.foreach_set('material_index', np.array([mp[i] for i in mi], np.int32)); me.update()
def add(b, name, part, **k): o = S.add(b, name, part, **k); bake(o, b); return o
def inst(b, M, name, part, **k): o = S.inst(b, M, name, part, **k); bake(o, b); return o

# ================================================================ 小物件
def pick(*a): return a[rng.integers(len(a))]
def cyl(b, r, x, y, z0, z1, mat, seg=12, r2=None, bevel=0.):
    with b.at(T(x, y, z0), R('y', -90)): b.cyl(r, 0, z1 - z0, seg, mat, bevel, r2)
def ball(b, r, x, y, z, mat, sq=1., seg=8):
    f = np.linspace(-90, 90, 5); a = np.linspace(0, TAU, seg + 1)[:-1]; V = np.array([[x + r * math.cos(rad(q)) * math.cos(t), y + r * math.cos(rad(q)) * math.sin(t), z + r * sq * math.sin(rad(q))] for q in f for t in a]); i, j = [v.ravel() for v in np.meshgrid(np.arange(4), np.arange(seg), indexing='ij')]; k = (j + 1) % seg; b.mesh(V, np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], 1), mat, True)
NP = [0]
def person(b, x, y, z=0., rot=0, pose='stand', top=None, bot=None, h=None, bag=False):
    NP[0] += 1
    b.sub = {'skin': pick('skinA', 'skinA', 'skinB', 'skinC'), 'hair': pick('hairA', 'hairA', 'hairB', 'hairC'), 'paint_dark': pick('dark', 'brown', 'white')}; top = top or pick('white', 'red', 'mustard', 'teal', 'blue', 'mint', 'coral', 'cream', 'lilac', 'green', 'navy', 'grey', 'orange', 'wine'); bot = bot or pick('denim', 'dark', 'khaki', 'navy', 'grey', 'brown', 'olive'); h = h or rng.uniform(1.56, 1.82)
    b.lod = 7; S.person(b, (x, y, z), rot, pose, top, bot, h); b.lod = 0; b.sub = {}
    if bag:
        with b.at(T(x, y, z), R('z', rot)): b.box((.28, .16, .40), (0, -.2, h * .70), pick('navy', 'olive', 'brown', 'red'), .05)
def pot(b, x, y, z, s=.5, kind=None):
    k = kind if kind is not None else rng.integers(3); cyl(b, s * .22, x, y, z, z + s * .42, pick('terra', 'white', 'dark', 'cream', 'teal'), 10, s * .28); z += s * .42; c = pick('leafA', 'leafB', 'leafC')
    if k == 0:
        for _ in range(4): ball(b, s * rng.uniform(.2, .32), x + rng.normal() * s * .15, y + rng.normal() * s * .15, z + s * rng.uniform(.15, .6), c, 1.1, 7)
    else:
        for i in range(9): a = rng.random() * TAU; q = rng.uniform(.25, .5) * s; hh = s * rng.uniform(.5, 1.3); d = np.array([math.cos(a), math.sin(a), 0]); e = np.array([-d[1], d[0], 0]) * s * .07; p = np.array([x, y, z]); b.mesh([p, p + d * q * .5 + e + [0, 0, hh * .7], p + d * q + [0, 0, hh], p + d * q * .5 - e + [0, 0, hh * .7]], np.array([[0, 1, 2, 3]]), c)
def sofa(b, x, y, z, rot=0, w=2.0, c='teal'):
    with b.at(T(x, y, z), R('z', rot)):
        b.box((w, .86, .30), (0, 0, .10), c, .05, True); b.box((w, .22, .52), (0, .32, .34), c, .06, True)
        for g in (-1, 1): b.box((.18, .86, .42), (g * (w / 2 - .09), 0, .18), c, .06, True)
        n = max(1, int(w / .75)); q = (w - .4) / n
        for i in range(n): b.box((q - .03, .58, .14), (-w / 2 + .2 + q * (i + .5), -.10, .40), c, .05, True)
        b.box((.38, .12, .34), (-w / 2 + .42, .14, .54), pick('mustard', 'cream', 'coral', 'white'), .05, True)
def chair(b, x, y, z, rot=0, c='oak', s=None):
    with b.at(T(x, y, z), R('z', rot)):
        b.box((.42, .42, .05), (0, 0, .43), s or c, base=True); b.box((.42, .04, .40), (0, .20, .50), c, base=True)
        for u in (-1, 1):
            for v in (-1, 1): b.box((.035, .035, .43), (u * .18, v * .18, 0), c, base=True)
def table(b, x, y, z, w, d, h=.74, c='oak', leg=None):
    b.box((w, d, .045), (x, y, z + h - .045), c, .01, True)
    for u in (-1, 1):
        for v in (-1, 1): b.box((.05, .05, h - .045), (x + u * (w / 2 - .06), y + v * (d / 2 - .06), z), leg or c, base=True)
def lamp(b, x, y, z, top, r=.22, c='cream'):
    b.rod((x, y, z), (x, y, top), .010, 4, 'dark', caps=False)
    with b.at(T(x, y, z), R('y', -90)): b.lathe([(-.02, r), (.16, r * .45), (.18, .02)], seg=12, mat=c); b.cyl(r * .5, -.015, .02, 8, 'light_warm')
def floorlamp(b, x, y, z): cyl(b, .14, x, y, z, z + .03, 'dark', 10); b.rod((x, y, z), (x, y, z + 1.45), .014, 5, 'dark', caps=False); cyl(b, .19, x, y, z + 1.38, z + 1.66, 'light_warm', 12, .13)
def shelf(b, x, y, z, w=1.2, h=2.0, d=.32, c='oak', books=True, rot=0):
    """書櫃，正面朝 -Y"""
    with b.at(T(x, y, z), R('z', rot)):
        n = max(2, int(h / .38)); b.box((w, .02, h), (0, d / 2 - .01, 0), c, base=True)
        for g in (-1, 1): b.box((.03, d, h), (g * (w / 2 - .015), 0, 0), c, base=True)
        for i in range(n + 1): b.box((w, d, .03), (0, 0, i * (h - .03) / n), c, base=True)
        for i in range(n):
            q = -w / 2 + .06; zz = i * (h - .03) / n + .03; H_ = h / n - .06
            while q < w / 2 - .12:
                if books and rng.random() < .86: t = rng.uniform(.05, .11); b.box((t - .006, d * .62, H_ * rng.uniform(.62, .92)), (q + t / 2, -.02, zz), pick('red', 'navy', 'mustard', 'cream', 'teal', 'green', 'white', 'wine', 'brown', 'sky', 'orange'), base=True); q += t
                else: q += rng.uniform(.12, .3); 
        if not books: pot(b, 0, 0, h, .3)
def tv(b, x, y, z, w=1.5):
    b.box((w + .5, .38, .42), (x, y, z), 'walnut', .02, True); b.box((w, .05, w * .56), (x, y + .08, z + .52), 'black', base=True); b.box((w - .06, .01, w * .56 - .06), (x, y + .05, z + .55), 'screen', base=True)
def rug(b, x, y, z, w, d, c='wine', c2='cream'): b.box((w, d, .012), (x, y, z), c, base=True); b.box((w - .25, d - .25, .006), (x, y, z + .012), c2, base=True); b.box((w - .5, d - .5, .006), (x, y, z + .018), c, base=True)
def pic(b, x, y, z, w=.6, h=.45): b.box((w, .03, h), (x, y, z), pick('dark', 'oak', 'white'), base=True); b.box((w - .08, .01, h - .08), (x, y - .018, z + .04), pick('sky', 'coral', 'mint', 'mustard', 'blush', 'teal'), base=True); b.box((w * .4, .008, h * .3), (x - w * .1, y - .026, z + .1), pick('navy', 'red', 'cream', 'green'), base=True)
def bed(b, x, y, z, rot=0, w=1.5, c='sky', who=False):
    """床頭朝 +Y"""
    with b.at(T(x, y, z), R('z', rot)):
        b.box((w + .1, 2.05, .28), (0, 0, 0), 'oak', .02, True); b.box((w + .1, .08, .95), (0, 1.02, 0), 'oak', .02, True); b.box((w, 1.95, .22), (0, 0, .26), 'white', .06, True); b.box((w + .04, 1.35, .10), (0, -.28, .43), c, .04, True)
        for g in ((-1, 1) if w > 1.2 else (0,)): b.box((.55, .36, .13), (g * w * .24, .72, .47), 'paper', .05, True)
        if who: person(b, -w * .2, -.9, .40, 0, 'lie')
def wardrobe(b, x, y, z, w=1.4, c='cream'):
    b.box((w, .58, 2.15), (x, y, z), c, .015, True)
    for i in range(2): b.box((w / 2 - .03, .015, 2.05), (x + (i - .5) * w / 2, y - .295, z + .05), c, base=True); b.box((.02, .03, .3), (x + (i - .5) * .1, y - .31, z + .95), 'brass', base=True)
def desk(b, x, y, z, rot=0, sit=True):
    with b.at(T(x, y, z), R('z', rot)):
        table(b, 0, 0, 0, 1.3, .62, .74, 'oak', 'dark'); b.box((.62, .03, .36), (0, .16, .88), 'black', base=True); b.box((.58, .01, .32), (0, .14, .90), 'screen', base=True); b.box((.05, .05, .14), (0, .18, .74), 'dark', base=True); b.box((.42, .14, .02), (0, -.10, .74), 'dark', base=True); b.box((.2, .28, .1), (.48, .05, .74), pick('red', 'teal', 'mustard'), base=True); chair(b, 0, -.52, 0, 180, 'dark', 'blue')
        if sit: person(b, 0, -.62, .02, 0, 'sit')
def kitchen(b, x, y, z, w, c='mint', top='stone'):
    """一字型廚具，正面朝 -Y，背靠 y"""
    b.box((w, .60, .86), (x, y - .30, z), c, .01, True); b.box((w + .02, .64, .045), (x, y - .31, z + .86), top, base=True); n = max(2, int(w / .6))
    for i in range(n): q = x - w / 2 + w * (i + .5) / n; b.box((w / n - .02, .015, .74), (q, y - .61, z + .08), c, base=True); b.box((w / n * .5, .02, .015), (q, y - .625, z + .74), 'brass', base=True)
    b.box((w * .62, .34, .62), (x - w * .17, y - .17, z + 1.48), c, .01, True); b.box((w, .02, .60), (x, y - .01, z + .90), 'tile', base=True)
    b.box((.52, .40, .02), (x - w * .28, y - .32, z + .905), 'steel', base=True); b.pipe([(x - w * .28, y - .10, z + .9), (x - w * .28, y - .10, z + 1.2), (x - w * .28, y - .28, z + 1.2)], .014, 6, 'chrome', bend=.08)
    q = x + w * .10; b.box((.58, .48, .015), (q, y - .32, z + .905), 'black', base=True); cyl(b, .11, q - .12, y - .28, z + .92, z + 1.04, pick('red', 'steel', 'teal'), 12); cyl(b, .09, q + .15, y - .38, z + .92, z + 1.0, 'steel', 12)
    b.box((.58, .36, .10), (q, y - .18, z + 1.55), 'steel', base=True); b.box((.24, .22, .75), (q, y - .11, z + 1.65), 'steel', base=True); b.box((.66, .66, 1.85), (x + w / 2 - .33, y - .33, z), pick('white', 'coral', 'steel'), .03, True); b.box((.02, .03, .5), (x + w / 2 - .60, y - .68, z + .95), 'dark', base=True)
    for i in range(4): cyl(b, .04, x - w * .05 - i * .1, y - .12, z + .905, z + 1.06, pick('terra', 'white', 'green', 'mustard'), 8)
def dining(b, x, y, z, w=1.6, d=.85, n=2, c='oak', eat=0, top=2.7):
    table(b, x, y, z, w, d, .74, c)
    for i in range(n):
        q = x - w / 2 + w * (i + .5) / n
        for g in (-1, 1):
            chair(b, q, y + g * (d / 2 + .16), z, 0 if g > 0 else 180, c, pick('teal', 'mustard', 'cream')); cyl(b, .11, q, y + g * d * .28, z + .74, z + .76, 'white', 10)
            if eat > 0: person(b, q, y + g * (d / 2 + .22), z + .02, 180 if g > 0 else 0, 'sit'); eat -= 1
    cyl(b, .10, x, y, z + .74, z + .82, 'terra', 10, .14); ball(b, .05, x, y, z + .86, 'tomato'); lamp(b, x, y, z + 1.65, z + top, .26, pick('mustard', 'coral', 'white', 'teal'))
def bath(b, x, y, z, w, d):
    """浴室：x..x+w、y..y+d"""
    b.box((.78, 1.7, .56), (x + w - .5, y + d - .95, z), 'white', .06, True); b.box((.60, 1.48, .02), (x + w - .5, y + d - .95, z + .55), 'water', base=True); b.pipe([(x + w - .5, y + d - .06, z + .7), (x + w - .5, y + d - .06, z + 2.05), (x + w - .5, y + d - .32, z + 2.05)], .014, 6, 'chrome', bend=.1); b.box((.02, 1.0, 1.4), (x + w - .94, y + d - .55, z + .56), 'glass_frost', base=True)
    b.box((.38, .24, .42), (x + .55, y + d - .16, z + .38), 'white', .03, True); b.box((.36, .52, .40), (x + .55, y + d - .44, z), 'white', .08, True); q = x + w * .5; b.box((.9, .46, .75), (q, y + d - .25, z), 'oak', .01, True); b.box((.94, .48, .07), (q, y + d - .25, z + .75), 'white', .02, True); b.box((.80, .02, .85), (q, y + d - .03, z + 1.12), 'sky', base=True); b.box((.80, .05, .05), (q, y + d - .04, z + 2.0), 'light_white', base=True)
def laundry(b, x, y, z):
    for i, c in enumerate(('white', 'cream')):
        b.box((.6, .6, .85), (x + i * .64, y - .3, z), c, .03, True)
        with b.at(T(x + i * .64, y - .61, z + .42), R('z', -90)): b.cyl(.19, 0, .03, 14, 'dark'); b.tube(.23, .19, -.01, .04, seg=14, mat='chrome')
    b.box((.5, .4, .3), (x + .3, y - .3, z + .85), 'mint', .04, True)
def piano(b, x, y, z): b.box((1.5, .6, 1.15), (x, y, z), 'black', .02, True); b.box((1.4, .28, .06), (x, y - .42, z + .68), 'black', base=True); b.box((1.3, .16, .015), (x, y - .46, z + .74), 'paper', base=True); b.box((1.3, .07, .02), (x, y - .42, z + .75), 'black', base=True); b.box((.7, .34, .48), (x, y - .95, z), 'walnut', .03, True)
def easel(b, x, y, z, rot=0, c='coral'):
    with b.at(T(x, y, z), R('z', rot)):
        for g in (-1, 1): b.rod((g * .35, -.1, 0), (0, .06, 1.9), .018, 5, 'oak', caps=False)
        b.rod((0, .5, 0), (0, .06, 1.8), .018, 5, 'oak', caps=False); b.box((.9, .03, .7), (0, -.06, .85), 'paper', base=True); b.box((.5, .01, .3), (-.1, -.08, 1.0), c, base=True); b.box((.3, .01, .4), (.2, -.082, .92), pick('sky', 'mustard'), base=True)
def bunk(b, x, y, z):
    for zz, c in ((.25, 'mustard'), (1.45, 'teal')): b.box((1.0, 2.0, .10), (x, y, z + zz), 'oak', base=True); b.box((.94, 1.94, .14), (x, y, z + zz + .1), 'white', .04, True); b.box((.96, 1.3, .06), (x, y - .3, z + zz + .23), c, .02, True); b.box((.5, .3, .1), (x, y + .75, z + zz + .24), 'paper', .04, True)
    for u in (-1, 1):
        for v in (-1, 1): b.box((.06, .06, 2.05), (x + u * .48, y + v * .98, z), 'oak', base=True)
    for i in range(5): b.box((.04, .36, .04), (x - .52, y - .55, z + .3 + i * .27), 'oak', base=True)
    b.box((.04, 1.4, .05), (x - .48, y + .2, z + 1.95), 'oak', base=True)
def bike(b, x, y, z, rot=0, c='red', rider=False):
    with b.at(T(x, y, z), R('z', rot)):
        for q in (-.52, .52):
            with b.at(T(0, q, .33), R('z', 0)): b.torus(.32, .022, 0, seg=20, tube=5, mat='black'); [b.rod((0, 0, 0), (0, .31 * math.cos(t), .31 * math.sin(t)), .004, 3, 'chrome', caps=False) for t in np.linspace(0, TAU, 9)[:-1]]
        for p, q in (((0, -.52, .33), (0, -.1, .30)), ((0, -.1, .30), (0, -.2, .82)), ((0, -.52, .33), (0, -.2, .72)), ((0, -.2, .74), (0, .36, .80)), ((0, -.1, .30), (0, .36, .74)), ((0, .52, .33), (0, .34, .95))): b.rod(p, q, .018, 6, c, caps=False)
        b.box((.13, .26, .05), (0, -.21, .84), 'black', .02, True); b.rod((-.26, .30, .98), (.26, .30, .98), .014, 5, 'dark'); b.box((.3, .24, .2), (0, .55, .72), 'oak', .01, True)
        if rider: person(b, 0, -.27, .46, 0, 'sit')

# ================================================================ 房間 (局部座標 x 0..w、y 0(前)..d、z 0)
def r_living(b, w, d, h, c1='teal', people=1):
    rug(b, w / 2, d * .42, 0, w * .62, 1.9, pick('wine', 'navy', 'olive'), 'cream'); sofa(b, w * .5, d - .75, 0, 0, min(2.2, w - 1.4), c1); table(b, w * .5, d * .42, 0, 1.0, .55, .40, 'walnut'); cyl(b, .05, w * .5, d * .42, .40, .52, 'white', 8); b.box((.24, .18, .03), (w * .5 + .25, d * .42, .40), 'coral', base=True)
    floorlamp(b, .35, d - .5, 0); shelf(b, w - .45, d - .2, 0, .8, 2.0); pic(b, w * .42, d - .02, 1.45, .8, .55); pic(b, w * .42 + .85, d - .02, 1.55, .4, .4); pot(b, w - .4, .9, 0, .9); lamp(b, w * .5, d * .45, 2.05, h, .3, pick('cream', 'mustard'))
    if people > 0: person(b, w * .5 - .35, d - .92, .04, 180, 'sit')
    if people > 1: person(b, w * .5 + .4, d - .92, .04, 180, 'sit')
    if people > 2: person(b, w * .5 + .1, d * .22, 0, 30, 'stand', h=1.12)
def r_tv(b, w, d, h):
    tv(b, w * .5, d - .28, 0, 1.4); rug(b, w * .5, d * .45, 0, w * .6, 1.8, 'navy', 'sky'); sofa(b, w * .5, .95, 0, 180, 1.8, 'mustard'); pot(b, .4, d - .5, 0, .9); shelf(b, w - .35, d * .45, 0, 1.4, 1.6, rot=90); lamp(b, w * .5, d * .5, 2.1, h, .24, 'coral'); person(b, w * .36, 1.1, .02, 0, 'sit'); pic(b, .9, d - .02, 1.6)
def r_kitchen(b, w, d, h, c='mint', eat=2, cook=True):
    kitchen(b, w * .5, d, 0, w - .5, c); dining(b, w * .5, d * .36, 0, min(1.7, w - 1.8), .85, 2, 'oak', eat, h)
    if cook: person(b, w * .55, d - 1.05, 0, 0, 'work')
    pot(b, .35, .7, 0, .7)
def r_bed(b, w, d, h, c='sky', who=False):
    bed(b, w * .42, d - 1.15, 0, 0, 1.55, c, who); wardrobe(b, w - .78, d - .32, 0, 1.4, pick('cream', 'white', 'mint2')); rug(b, w * .42, d - 2.4, 0, 2.0, 1.1, pick('blush', 'mint', 'sand'), 'paper'); b.box((.42, .38, .5), (w * .42 - 1.08, d - .3, 0), 'oak', .01, True); cyl(b, .11, w * .42 - 1.08, d - .3, .62, .82, 'light_warm', 10, .07); cyl(b, .03, w * .42 - 1.08, d - .3, .5, .62, 'dark', 6); pic(b, w * .42, d - .02, 1.5, 1.0, .5); pot(b, w - .4, .8, 0, .8)
    chair(b, .5, 1.1, 0, 60, 'walnut', 'coral'); lamp(b, w * .45, d * .4, 2.2, h, .28, 'paper')
def r_study(b, w, d, h):
    desk(b, w * .42, d - .45, 0); shelf(b, w - .55, d - .2, 0, 1.0, 2.2); shelf(b, .2, d * .45, 0, 1.6, 2.0, rot=-90); rug(b, w * .5, d * .42, 0, 2.0, 1.4, 'olive', 'sand'); sofa(b, w * .62, 1.0, 0, 200, 1.2, 'brown'); lamp(b, w * .5, d * .5, 2.1, h, .24, 'teal'); pot(b, w - .4, .5, 0, .8); pic(b, w * .3, d - .02, 1.6)
def r_bath(b, w, d, h): bath(b, .1, 0, 0, w - .2, d); laundry(b, .5, d - 2.6 + 2.6 - 2.2, 0) if d > 5 else None; b.box((1.0, .6, .02), (w * .45, d - 1.3, 0), 'mint', base=True); pot(b, .35, d - 1.2, 0, .5); b.box((.5, .3, 1.1), (.35, .8, 0), 'oak', .01, True); b.box((.4, .24, .12), (.35, .8, 1.1), 'white', .03, True); person(b, w * .5, d - 1.0, 0, 0, 'work', 'white')
def r_music(b, w, d, h): piano(b, w * .4, d - .35, 0); person(b, w * .4, d - 1.28, .02, 0, 'sit', 'wine'); shelf(b, w - .5, d - .2, 0, .8, 1.8); rug(b, w * .5, d * .4, 0, 2.6, 1.6, 'plum', 'sand'); chair(b, w * .75, 1.4, 0, 140); person(b, w * .75, 1.3, .03, 140, 'sit'); b.box((.16, .08, .75), (w * .22, 1.3, .1), 'terra', .06, True); b.box((.05, .04, .6), (w * .22, 1.3, .8), 'walnut', base=True); floorlamp(b, .4, d - .6, 0); pic(b, w * .75, d - .02, 1.9, .5, .4); lamp(b, w * .5, d * .5, 2.1, h, .26, 'mustard')
def r_kids(b, w, d, h): bunk(b, .7, d - 1.15, 0); desk(b, w * .62, d - .4, 0, 0, False); shelf(b, w - .3, d * .45, 0, 1.2, 1.2, .3, 'white', rot=90); rug(b, w * .55, d * .42, 0, 2.0, 1.6, 'mustard', 'sky'); [b.box((.16, .16, .16), (w * .5 + rng.uniform(-.6, .6), d * .4 + rng.uniform(-.5, .5), rng.integers(0, 2) * .16), pick('red', 'blue', 'yellow', 'green'), base=True) for _ in range(9)]; person(b, w * .45, d * .3, 0, 20, 'stand', 'yellow', 'denim', 1.05); person(b, w * .7, d * .5, 0, 160, 'stand', 'coral', 'navy', 1.2); lamp(b, w * .5, d * .5, 2.15, h, .3, 'yellow'); pic(b, w * .62, d - .02, 1.6, .7, .5)
def r_studio(b, w, d, h): easel(b, w * .35, d * .55, 0, 10, 'coral'); easel(b, w * .72, d * .68, 0, -20, 'teal'); person(b, w * .35, d * .55 - .75, 0, 0, 'work', 'paper'); table(b, w - .8, 1.3, 0, 1.1, .6, .8, 'walnut'); [cyl(b, .04, w - 1.2 + i * .12, 1.25, .8, .95, pick('red', 'blue', 'yellow', 'green', 'white'), 7) for i in range(7)]; [b.box((rng.uniform(.6, 1.1), .04, rng.uniform(.6, 1.2)), (.6 + i * .75, d - .12 - i * .02, 0), pick('sky', 'coral', 'mustard', 'mint', 'wine'), base=True) for i in range(5)]; rug(b, w * .4, d * .4, 0, 2.2, 1.6, 'paper', 'grey'); shelf(b, w - .5, d - .2, 0, .9, 1.4); lamp(b, w * .5, d * .5, 2.2, h, .34, 'white'); pot(b, .4, .7, 0, 1.0)
def r_gym(b, w, d, h):
    b.box((w - .3, .03, 2.0), (w / 2, d - .03, .3), 'sky', base=True)
    for i, c in enumerate(('teal', 'coral', 'lilac')): b.box((.62, 1.8, .02), (.8 + i * (w - 1.6) / 2, d * .5, 0), c, base=True)
    person(b, .8, d * .5, .02, 0, 'work', 'teal', 'dark'); person(b, w - .8, d * .45, .02, 0, 'walk', 'coral', 'dark'); b.box((.5, 1.2, .1), (w * .5, 1.1, .3), 'dark', .02, True); b.box((.3, .9, .3), (w * .5, 1.1, 0), 'steel', base=True); [ball(b, .28, w - .5, d - .6 - i * .62, .28, c, 1, 10) for i, c in enumerate(('red', 'mustard'))]
def r_common(b, w, d, h):
    kitchen(b, w * .5, d, 0, w - .4, 'white', 'walnut'); table(b, w * .5, d * .36, 0, w - 1.5, 1.0, .76, 'oak'); n = 4
    for i in range(n):
        q = .95 + (w - 1.9) * i / (n - 1)
        for g in (-1, 1): b.box((.34, .34, .44), (q, d * .36 + g * .78, 0), 'walnut', .02, True); (rng.random() < .62) and person(b, q, d * .36 + g * .82, 0, 180 if g > 0 else 0, 'sit')
        cyl(b, .12, q, d * .36 + .2, .76, .80, pick('terra', 'white', 'teal'), 10); lamp(b, q, d * .36, 1.8, h, .18, 'mustard') if i % 2 else None
    person(b, w * .4, d - 1.05, 0, 0, 'work', 'white'); person(b, w * .62, d - 1.1, 0, 10, 'work')
def r_library(b, w, d, h): [shelf(b, .75 + i * 1.12, d - .2, 0, 1.08, 2.4, .32, 'walnut') for i in range(int((w - .3) / 1.12))]; sofa(b, w * .3, 1.5, 0, 160, 1.2, 'dgreen'); sofa(b, w * .75, 1.7, 0, 205, 1.2, 'wine'); table(b, w * .52, 1.6, 0, .6, .6, .42, 'walnut'); person(b, w * .3, 1.62, .03, -20, 'sit'); person(b, w * .6, d - .8, 0, 0, 'work'); rug(b, w * .5, d * .4, 0, w - 1.2, 2.4, 'dgreen', 'sand'); floorlamp(b, w * .92, 2.4, 0); lamp(b, w * .5, d * .5, 2.0, h, .3, 'green')

# ================================================================ 牆面、窗
def bay(b, w, h, z0, wall, win=(1.5, 1.7, .75), frame_='white', thick=.22, room=True, sill=None, glass=True, r=None):
    """一個開間的外牆 (局部 x -w/2..w/2，外面朝 -Y)；win=(寬,高,窗台高)"""
    ww, wh, sh = win; t = thick; e = (w - ww) / 2
    with b.at(T(0, t / 2, z0)):
        b.box((e, t, h), (-w / 2 + e / 2, 0, h / 2), wall); b.box((e, t, h), (w / 2 - e / 2, 0, h / 2), wall)
        if sh > .01: b.box((ww, t, sh), (0, 0, sh / 2), wall)
        b.box((ww, t, h - sh - wh), (0, 0, h - (h - sh - wh) / 2), wall)
        y = -t * .08; f = .06
        for g in (-1, 1): b.box((f, .09, wh), (g * (ww / 2 - f / 2), y, sh + wh / 2), frame_)
        b.box((ww, .09, f), (0, y, sh + f / 2), frame_); b.box((ww, .09, f), (0, y, sh + wh - f / 2), frame_)
        if ww > .9: b.box((f * .8, .08, wh), (0, y, sh + wh / 2), frame_)
        if sill: b.box((ww + .2, .2, .06), (0, -t / 2 - .07, sh - .03), sill)
        if glass: b.box((ww - .05, .015, wh - .05), (0, y, sh + wh / 2), 'glass')
    if room: b.sign(rng.integers(8) if r is None else r, ww + .1, wh + .1, (0, t + .12, z0 + sh - .05), pre='r_')
def facade(b, p0, p1, z0, h, n, wall, **k):
    """沿 p0→p1 的一層外牆，外側在行進方向右手邊；bay 間隔平均"""
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0); a = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])); fn = k.pop('fn', None)
    for i in range(n):
        q = p0 + (p1 - p0) * (i + .5) / n
        with b.at(T(q[0], q[1], 0), R('z', a)): kk = dict(k); kk.update(fn(i) if fn else {}); bay(b, L / n, h, z0, wall, **kk)
def balcony(b, x, y, z, w, d=1.3, rot=0, rail='glass', c='white', stuff=True):
    with b.at(T(x, y, z), R('z', rot)):          # 向 -Y 伸出
        b.box((w, d, .16), (0, -d / 2, -.16), c, .02, True)
        if rail == 'glass':
            for s, l, r_ in (((0, -d + .03), w, 0), ((-w / 2 + .03, -d / 2), d, 90), ((w / 2 - .03, -d / 2), d, 90)):
                with b.at(T(*s, 0), R('z', r_)): b.box((l, .02, .92), (0, 0, .04), 'glass', base=True); b.box((l, .05, .05), (0, 0, .98), 'dark', base=True)
        else:
            P = [(-w / 2 + .03, 0, 0), (-w / 2 + .03, -d + .03, 0), (w / 2 - .03, -d + .03, 0), (w / 2 - .03, 0, 0)]
            for hh in (1.0, .08): b.pipe(np.array(P) + (0, 0, hh), .022, 5, 'dark')
            for q in np.arange(-w / 2 + .1, w / 2, .16): b.rod((q, -d + .03, .08), (q, -d + .03, 1.0), .009, 3, 'dark', caps=False)
        if stuff:
            for _ in range(rng.integers(2, 5)): pot(b, rng.uniform(-w / 2 + .3, w / 2 - .3), rng.uniform(-d + .25, -.9 if d > 1.1 else -.4), 0, rng.uniform(.35, .7))
            if rng.random() < .45: b.box((w * .8, .22, .22), (0, -d - .1, .72), 'terra', .02, True); [ball(b, rng.uniform(.09, .16), q, -d - .1, .98, pick('leafA', 'leafC', 'coral', 'leafA', 'lilac'), 1, 6) for q in np.arange(-w * .36, w * .37, .2)]
            if rng.random() < .4: chair(b, w * .22, -.65, 0, rng.uniform(100, 260), pick('oak', 'white', 'teal'))
            if rng.random() < .22: person(b, -w * .15, -.75, 0, 180, 'stand')

# ================================================================ 旭光樓 (剖開的那一棟)
AX = (-26., -21.2, -16.7, -13.3, -8.6, -4.); Y0, YM, Y1 = -6.5, -.4, 7.5; GH, FH = 4.2, 3.1; ZF = [0, GH] + [GH + FH * i for i in range(1, 6)]
WALLS = ['blush', 'mint2', 'cream', 'sky', 'sand', 'white', 'peach', 'mint', 'paper', 'lilac', 'cream', 'mint2', 'blush', 'sand', 'paper', 'sky', 'cream', 'peach', 'white', 'mint', 'white']
PLAN = [[lambda b, w, d, h: r_living(b, w, d, h, 'teal', 3), lambda b, w, d, h: r_kitchen(b, w, d, h, 'mint', 2), lambda b, w, d, h: r_bed(b, w, d, h, 'coral'), r_bath],
        [r_music, lambda b, w, d, h: r_bed(b, w, d, h, 'mustard', True), r_study, lambda b, w, d, h: r_kitchen(b, w, d, h, 'cream', 1)],
        [lambda b, w, d, h: r_living(b, w, d, h, 'wine', 2), lambda b, w, d, h: r_kitchen(b, w, d, h, 'sky', 3, False), r_kids, r_tv],
        [r_studio, lambda b, w, d, h: r_kitchen(b, w, d, h, 'terra', 0), lambda b, w, d, h: r_bed(b, w, d, h, 'teal'), r_bath],
        [r_common, None, r_library, r_gym]]
def slab(b, z, x0=AX[0], x1=AX[-1], y0=Y0, y1=Y1, t=.28): b.box((x1 - x0, y1 - y0, t), ((x0 + x1) / 2, (y0 + y1) / 2, z - t), 'concrete', .03, True)
def core(b, z, h, up=True, car=False):
    x0 = AX[2]; n = 9; r = h / 2 / n; run = .27
    if up:
        for i in range(n): b.box((.76, run + .02, .16), (x0 + .52, Y0 + .9 + i * run, z + (i + 1) * r - .16), 'stone', base=True); b.box((.76, run + .02, .16), (x0 + 1.32, Y0 + .9 + (n - 1 - i) * run, z + h / 2 + (i + 1) * r - .16), 'stone', base=True)
        b.box((1.6, 1.0, .16), (x0 + .92, Y0 + .9 + n * run + .35, z + h / 2 - .16), 'stone', base=True)
        b.rod((x0 + .92, Y0 + .8, z + .95), (x0 + .92, Y0 + .9 + n * run, z + h / 2 + .95), .022, 5, 'brass'); b.rod((x0 + .94, Y0 + .9 + n * run, z + h / 2 + .95), (x0 + .94, Y0 + .8, z + h + .95), .022, 5, 'brass')
    xe = AX[3] - .9; ye = Y0 + 2.4
    for u in (-1, 1):
        for v in (-1, 1): b.box((.07, .07, h), (xe + u * .78, ye + v * .85, z), 'steel', base=True)
    b.box((.02, 1.6, h - .1), (xe - .78, ye, z), 'glass', base=True); b.box((1.6, .03, h), (xe, ye + .87, z), 'grey', base=True)
    if car: b.box((1.4, 1.55, .08), (xe, ye, z + .02), 'dark', base=True); b.box((1.4, 1.55, .12), (xe, ye, z + 2.3), 'orange', base=True); b.box((1.3, 1.4, .02), (xe, ye, z + 2.27), 'light_warm', base=True); b.box((1.38, .03, 2.2), (xe, ye + .76, z + .1), 'oak', base=True); person(b, xe - .25, ye, z + .1, 180, 'stand'); person(b, xe + .3, ye + .2, z + .1, 200, 'stand')
def shell_floor(b, z, h, k):
    """一層的樓板、隔間牆、背牆 (前面是打開的)"""
    slab(b, z); wx = 3 * k; d = YM - Y0
    for i, (x0, x1) in enumerate(((AX[0], AX[1]), (AX[1], AX[2]), (AX[3], AX[4]), (AX[4], AX[5]))):
        merged = k == 5 and i in (0, 1); wc = WALLS[((k - 1) * 4 + (0 if merged else i)) % 21]; tile_ = (k in (1, 4) and i == 3) or (k == 2 and i == 3)
        b.box((x1 - x0 - .1, Y1 - Y0 - .3, .025), ((x0 + x1) / 2, (Y0 + Y1) / 2, z), 'tile' if tile_ else 'wood', base=True)
        if tile_: [b.box((.02, d - .1, .004), (q, (Y0 + YM) / 2, z + .025), 'grey', base=True) for q in np.arange(x0 + .4, x1, .6)]; [b.box((x1 - x0 - .2, .02, .004), ((x0 + x1) / 2, q, z + .025), 'grey', base=True) for q in np.arange(Y0 + .4, YM, .6)]
        dw = .95; xd = x1 - .62 if i % 2 else x0 + .62; lo, hi = xd - dw / 2, xd + dw / 2; hd = h - .28               # 隔牆留門洞
        for a, c in ((x0, lo), (hi, x1)): c - a > .05 and b.box((c - a, .14, hd), ((a + c) / 2, YM, z), wc, base=True)
        b.box((dw, .14, hd - 2.1), (xd, YM, z + 2.1), wc, base=True); b.box((x1 - x0, .03, .1), ((x0 + x1) / 2, YM - .08, z + .02), 'white', base=True); b.box((.88, .05, 2.08), (xd - .1, YM + .4, z + .02), 'oak', base=True)
    for i, x in enumerate(AX):
        if k == 5 and i == 1: continue
        t = .22 if i in (0, 2, 3, 5) else .13; xx = x + (.11 if i == 0 else -.11 if i == 5 else 0); b.box((t, Y1 - Y0 - .02 if i in (0, 2, 3, 5) else d, h - .28), (xx, (Y0 + Y1) / 2 if i in (0, 2, 3, 5) else (Y0 + YM) / 2, z), WALLS[((k - 1) * 4 + min(i, 3)) % 21] if i not in (0, 5) else 'cream', base=True)
    facade(b, (AX[-1], Y1), (AX[0], Y1), z, h - .28, 7, 'cream', win=(1.6, 1.6, .8), sill='white')
    for x in np.linspace(AX[0] + 1.2, AX[-1] - 1.2, 8):
        if not AX[2] - .3 < x < AX[3] + .3: b.box((.5, .5, .03), (x, (Y0 + YM) / 2 - 1.2, z + h - .32), 'light_warm', base=True)
def back_rooms(b, z, k):
    """後半部房間：從拆開的上方看得到"""
    for i, (x0, x1) in enumerate(((AX[0], AX[1]), (AX[1], AX[2]), (AX[3], AX[4]), (AX[4], AX[5]))):
        x = (x0 + x1) / 2; j = (k + i) % 4
        if j == 0: bed(b, x, 6.2, z, 0, 1.4, pick('sky', 'mustard', 'mint')); wardrobe(b, x0 + 1.0, .1 + 1.0, z, 1.2)
        elif j == 1: desk(b, x, 6.8, z, 0, False); shelf(b, x1 - .35, 3.2, z, 1.4, 1.9, rot=90); rug(b, x, 3.2, z, 2, 1.6, 'olive', 'cream')
        elif j == 2: table(b, x, 4, z, 1.2, .8); chair(b, x - .9, 4, z, 90); chair(b, x + .9, 4, z, -90); pot(b, x1 - .5, 6.6, z, 1.0)
        else: bed(b, x + .6, 6.2, z, 0, 1.0, 'coral'); desk(b, x0 + 1.1, 6.8, z, 0, False)
LIFT = 2.7
for k in range(1, 6):
    b = B(); z, h = ZF[k], FH; shell_floor(b, z, h, k); core(b, z, h, True, k == 3); back_rooms(b, z, k)
    for i, f in enumerate(PLAN[k - 1]):
        if f is None: continue
        x0, x1 = (AX[0], AX[1]) if i == 0 else (AX[1], AX[2]) if i == 1 else (AX[3], AX[4]) if i == 2 else (AX[4], AX[5])
        if k == 5 and i == 0: x1 = AX[2]
        with b.at(T(x0 + .12, Y0 + .1, z + .025)): f(b, x1 - x0 - .24, YM - Y0 - .18, h - .30)
    add(b, f'floor_{k}', 'homes', ex=(0, 0, LIFT * k), t=(.15 + .07 * (5 - k), .60 + .07 * (5 - k)))
# 打開時拿掉的正立面 (剖面關閉時才看得到)
b = B()
for k in range(1, 6):
    facade(b, (AX[0], Y0 - .02), (AX[-1], Y0 - .02), ZF[k] - .28, FH, 8, 'cream' if k < 5 else 'terra', win=(1.7, 2.0, .55), sill='white', room=False)
    for i, x in enumerate(np.linspace(AX[0] + 1.375, AX[-1] - 1.375, 8)):
        if (i + k) % 2 == 0 and i not in (3, 4): balcony(b, x, Y0 - .02, ZF[k] - .02, 2.5, 1.2, rail='bar')
add(b, 'front', 'homes', cut=True, ex=(0, -16, 6), t=(0, .4))

# ---------------------------------------------------------------- 旭光樓一樓：麵包店／門廳／書店
b = B(); z = 0; shop = [(AX[0], AX[2], 'white'), (AX[2], AX[3], 'cream'), (AX[3], AX[5], 'dgreen')]
b.box((AX[-1] - AX[0], Y1 - Y0, .14), ((AX[0] + AX[-1]) / 2, (Y0 + Y1) / 2, .02), 'stone', base=True)
for x0, x1, c in shop: b.box((x1 - x0, .14, GH - .28), ((x0 + x1) / 2, 2.5, .16), c, base=True)
for x in AX[0] + .11, AX[2], AX[3], AX[5] - .11: b.box((.22, Y1 - Y0, GH - .28), (x, (Y0 + Y1) / 2, .02), 'cream', base=True)
facade(b, (AX[-1], Y1), (AX[0], Y1), .02, GH - .28, 7, 'stoned', win=(1.7, 2.1, .9), sill='white')
core(b, .16, GH - .16)
with b.at(T(AX[0] + .2, Y0, .16)):       # 麵包店 9 m 寬
    b.box((8.8, 8.8, .02), (4.5, 4.5, 0), 'tile', base=True)
    b.box((4.6, .75, .95), (5.6, 3.1, 0), 'oak', .02, True); b.box((4.7, .8, .05), (5.6, 3.1, .95), 'white', base=True); b.box((3.0, .6, .42), (6.3, 3.1, 1.0), 'glass', base=True)
    for i in range(16): ball(b, .09, 4.98 + i % 8 * .36, 2.98 + i // 8 * .24, 1.06, pick('tan', 'oak', 'brown'), .7, 7)
    for i in range(3):                   # 麵包架
        b.box((2.0, .5, .04), (1.4, 8.3, .5 + i * .55), 'oak', base=True); [ball(b, .13, .55 + j * .28, 8.25, .62 + i * .55, pick('tan', 'brown', 'oak'), .75, 7) for j in range(7)]
    for g in (-1, 1): b.box((.05, .5, 2.2), (1.4 + g, 8.3, 0), 'walnut', base=True)
    for x in (5.0, 7.0): b.box((1.6, .9, 1.9), (x, 8.3, 0), 'steel', .03, True); [b.box((1.2, .02, .42), (x, 7.84, .3 + j * .55), 'light_warm', base=True) for j in range(3)]
    b.box((2.6, 1.0, .9), (6, 5.7, 0), 'steel', base=True); person(b, 5.5, 4.0, .02, 180, 'work', 'white', 'grey'); person(b, 6.4, 6.6, .02, 180, 'work', 'white', 'dark'); person(b, 5.2, 2.1, .02, 0, 'stand'); person(b, 6.6, 2.0, .02, 10, 'stand'); person(b, 2.2, 7.3, .02, 0, 'stand')
    dining(b, 1.6, 1.6, 0, .8, .8, 1, 'oak', 2, 3.6); dining(b, 1.5, 4.4, 0, .8, .8, 1, 'oak', 1, 3.6); b.sign('bread', 1.9, .48, (6.4, 8.95, 2.6)); [lamp(b, x, 3.1, 2.4, 3.7, .2, 'dark') for x in (4.2, 5.6, 7.0)]; [b.box((1.4, .3, .04), (x, 4.6, 3.68), 'light_warm', base=True) for x in (2, 5, 7.8)]
with b.at(T(AX[2], Y0, .16)): b.box((.5, .3, 1.5), (3.0, 7.5, 0), 'steel', base=True); pot(b, 2.9, .7, 0, 1.0); person(b, 2.4, .9, 0, 180, 'stand', bag=True)
with b.at(T(AX[3] + .12, Y0, .16)):      # 書店
    b.box((9, 8.8, .02), (4.6, 4.5, 0), 'wood', base=True)
    for i in range(7): shelf(b, .75 + i * 1.25, 8.7, 0, 1.2, 2.9, .34, 'walnut')
    for i in range(4): shelf(b, .22, 2.2 + i * 1.5, 0, 1.45, 2.5, .34, 'walnut', rot=90)
    for x, y in ((2.6, 2.3), (5.4, 2.5), (4.0, 5.2), (7.2, 5.6)):
        b.box((1.6, 1.0, .72), (x, y, 0), 'oak', .02, True)
        for i in range(18): b.box((.2, .28, rng.uniform(.03, .16)), (x - .62 + i % 6 * .25, y - .32 + i // 6 * .32, .72), pick('red', 'navy', 'mustard', 'cream', 'teal', 'green', 'sky', 'coral'), base=True)
    b.box((2.0, .7, 1.05), (7.7, 1.5, 0), 'walnut', .02, True); person(b, 7.8, 2.2, .02, 180, 'stand', 'dgreen'); person(b, 2.6, 1.4, .02, 0, 'work'); person(b, 4.1, 6.2, .02, 180, 'work'); person(b, 5.6, 7.9, .02, 0, 'stand', bag=True); person(b, 1.2, 4.6, .02, 90, 'stand', h=1.2); b.sign('newb', 2.4, .6, (4.4, 8.48, 3.05)); [lamp(b, x, y, 2.6, 3.7, .26, 'brass') for x, y in ((2.6, 2.3), (5.4, 2.5), (4, 5.2), (7.2, 5.6))]; sofa(b, 8.2, 7.2, 0, 90, 1.4, 'wine')
add(b, 'shops_a', 'shops')
b = B()                                  # 店面玻璃、招牌、雨遮
for x0, x1, k, c in ((AX[0], AX[2], 'bakery', 'terra'), (AX[2], AX[3], 'lobby', 'dark'), (AX[3], AX[5], 'books', 'dgreen')):
    w = x1 - x0; xm = (x0 + x1) / 2; b.box((w, .12, .75), (xm, Y0 - .08, 3.18), c, .02, True); b.sign(k, min(w * .55, 4.4), min(w * .55, 4.4) / 4, (xm, Y0 - .16, 3.24 if w > 4 else 3.32)); n = max(1, int(w / 1.6))
    for i in range(n + 1): b.box((.08, .1, 3.0), (x0 + w * i / n, Y0 - .02, .16), 'dark', base=True)
    b.box((w, .015, 2.7), (xm, Y0 - .02, .36), 'glass', base=True); b.box((w, .12, .22), (xm, Y0 - .02, .14), 'dark', base=True)
    if k != 'lobby':
        m = B(); pts = [(xm - w / 2 + .2, Y0 - .14, 3.12), (xm + w / 2 - .2, Y0 - .14, 3.12), (xm + w / 2 - .2, Y0 - 1.45, 2.72), (xm - w / 2 + .2, Y0 - 1.45, 2.72)]; ns = int(w / .5); 
        for i in range(ns): xa, xb = pts[0][0] + (w - .4) * i / ns, pts[0][0] + (w - .4) * (i + 1) / ns; b.mesh([(xa, pts[0][1], 3.12), (xb, pts[0][1], 3.12), (xb, pts[2][1], 2.72), (xa, pts[2][1], 2.72), (xa, pts[2][1], 2.5), (xb, pts[2][1], 2.5)], np.array([[0, 3, 2, 1], [3, 4, 5, 2]]), (c, 'paper')[i % 2])
add(b, 'shopfront', 'shops', ex=(0, -9, 2), t=(0, .4))

# ---------------------------------------------------------------- 屋頂菜園
b = B(); z = ZF[5] + FH; slab(b, z)
for x0, x1, y0, y1 in ((AX[0], AX[-1], Y0, Y0 + .2), (AX[0], AX[-1], Y1 - .2, Y1), (AX[0], AX[0] + .2, Y0, Y1), (AX[-1] - .2, AX[-1], Y0, Y1)): b.box((x1 - x0, y1 - y0, .55), ((x0 + x1) / 2, (y0 + y1) / 2, z), 'white', base=True)
b.box((21.4, 13.4, .03), (-15, .5, z), 'terra', base=True)
def bed_(b, x, y, w, d, crop):
    b.box((w, d, .42), (x, y, z + .03), 'oak', .02, True); b.box((w - .1, d - .1, .03), (x, y, z + .44), 'soil', base=True); nx, ny = int(w / .34), max(1, int(d / .36))
    for i in range(nx):
        for j in range(ny):
            px, py = x - w / 2 + w * (i + .5) / nx, y - d / 2 + d * (j + .5) / ny
            if crop == 'tomato': b.rod((px, py, z + .45), (px, py, z + 1.5), .012, 3, 'oak', caps=False); [ball(b, .13, px + rng.normal() * .05, py + rng.normal() * .05, z + .65 + q * .28, 'leafB', 1.2, 6) for q in range(3)]; [ball(b, .045, px + rng.uniform(-.14, .14), py - .1, z + rng.uniform(.6, 1.4), 'tomato', 1, 5) for q in range(3)]
            elif crop == 'lettuce': ball(b, .14, px, py, z + .52, pick('lettuce', 'leafC', 'plum'), .7, 7)
            elif crop == 'flower': ball(b, .11, px, py, z + .58, 'leafA', 1, 6); ball(b, .06, px, py, z + .72, pick('coral', 'lemon', 'lilac', 'paper'), .8, 6)
            else: [b.mesh([(px, py, z + .45), (px + .12 * math.cos(a), py + .12 * math.sin(a), z + .85), (px + .2 * math.cos(a), py + .2 * math.sin(a), z + .7)], np.array([[0, 1, 2]]), 'leafA') for a in np.linspace(0, 5.2, 6)]
for i, (x, y, w, d, c) in enumerate(((-24, -4.6, 2.6, 1.1, 'tomato'), (-20.7, -4.6, 2.8, 1.1, 'lettuce'), (-24, -2.6, 2.6, 1.1, 'corn'), (-20.7, -2.6, 2.8, 1.1, 'tomato'), (-24, -.6, 2.6, 1.1, 'flower'), (-20.7, -.6, 2.8, 1.1, 'lettuce'), (-11.4, -5.2, 2.6, .9, 'flower'), (-7, -5.2, 4.2, .9, 'lettuce'))): bed_(b, x, y, w, d, c)
with b.at(T(-22.4, 4.4, z)):             # 小溫室
    for x in np.linspace(-2.6, 2.6, 6): b.pipe([(x, -1.6, 0), (x, -1.6, 1.7), (x, 0, 2.5), (x, 1.6, 1.7), (x, 1.6, 0)], .035, 5, 'white')
    b.mesh([(-2.6, -1.6, 0), (2.6, -1.6, 0), (2.6, -1.6, 1.7), (-2.6, -1.6, 1.7), (2.6, 0, 2.5), (-2.6, 0, 2.5), (2.6, 1.6, 1.7), (-2.6, 1.6, 1.7), (2.6, 1.6, 0), (-2.6, 1.6, 0)], np.array([[0, 1, 2, 3], [3, 2, 4, 5], [5, 4, 6, 7], [7, 6, 8, 9]]), 'glass'); [pot(b, x, y, .5, .6, k) for x, y, k in ((-2, .9, 1), (-1.2, .9, 0), (-.3, .9, 1), (.6, .9, 1), (1.5, .9, 0), (-1.8, -.9, 1), (-.8, -.9, 0), (.9, -.9, 1), (1.9, -.9, 0))]; [b.box((4.8, .6, .5), (0, y, 0), 'oak', base=True) for y in (-.95, .95)]
for g in (-1.63, 1.63): b.box((.14, 6.0, 2.7), (-15 + g, -3.3, z), 'cream', base=True)
b.box((3.4, .14, 2.7), (-15, -.3, z), 'cream', base=True); b.box((3.7, 6.4, .16), (-15, -3.3, z + 2.7), 'dark', .03, True); b.box((3.1, .02, 2.2), (-15, -6.2, z + .5), 'glass', base=True); [b.box((.07, .07, 2.7), (-15 + g, -6.2, z), 'dark', base=True) for g in (-1.5, 0, 1.5)]
b.box((1.7, 1.8, .9), (-14.2, -4.1, z + 2.86), 'grey', .04, True); b.box((.05, 1.0, 2.1), (-16.72, -1.4, z + .05), 'teal', base=True); b.sign('garden', 2.0, .5, (-15, -6.28, z + 2.15))
for x in (-6.0, -8.2): cyl(b, .95, x, 5.2, z + .5, z + 2.5, 'steel', 18, bevel=.08); [b.box((.1, .1, .5), (x + u * .6, 5.2 + v * .6, z), 'dark', base=True) for u in (-1, 1) for v in (-1, 1)]
b.pipe([(-6, 4.2, z + .7), (-6, 3.2, z + .7), (-6, 3.2, z + .1), (-12, 3.2, z + .1)], .05, 6, 'sky', bend=.2)
for u in (-11.6, -5.0):                  # 棚架與長桌
    for v in (-3.4, .4): b.box((.12, .12, 2.5), (u, v, z), 'white', base=True)
for v in np.linspace(-3.7, .7, 9): b.box((7.2, .06, .14), (-8.3, v, z + 2.5), 'oak', base=True)
for u in (-11.6, -8.3, -5.0): b.box((.1, 4.6, .14), (u, -1.5, z + 2.38), 'white', base=True)
[ball(b, rng.uniform(.18, .34), rng.uniform(-11.6, -5), rng.uniform(-3.6, .6), z + 2.68, pick('leafA', 'leafB', 'leafC'), .6, 6) for _ in range(34)]
table(b, -8.3, -1.5, z, 3.4, 1.0, .74, 'oak'); [chair(b, -9.5 + i * .8, -1.5 + g * .85, z, 0 if g > 0 else 180, 'white') for i in range(4) for g in (-1, 1)]; [person(b, -9.5 + i * .8, -1.5 + g * .9, z, 180 if g > 0 else 0, 'sit') for i, g in ((0, 1), (1, -1), (2, 1), (3, 1), (3, -1))]
person(b, -22.4, -3.6, z, 0, 'work', 'mustard', 'denim'); person(b, -18.6, -1.6, z, 160, 'work', 'white', 'olive'); person(b, -22.0, -1.6, z, 20, 'stand', 'red', h=1.15); [b.rod((x, y, z), (x, y, z + 2.0), .03, 5, 'steel') for x, y in ((-18, 6.6), (-12.6, 6.6))]; b.rod((-18, 6.6, z + 1.9), (-12.6, 6.6, z + 1.9), .01, 3, 'paper', caps=False); [b.box((.7, .02, .8), (-17.4 + i * .82, 6.6, z + 1.1), pick('sky', 'white', 'coral', 'mustard'), base=True) for i in range(6)]
add(b, 'roof_a', 'garden', ex=(0, 0, LIFT * 6 + 1), t=(.10, .55))

# ================================================================ 轉角樓 C 與磚樓 B
CG_, CZ = 4.4, [4.4 + 3.1 * i for i in range(7)]; CP = [(-3.4, -6.5), (7, -6.5), (10, -3.5), (10, 9.5), (-3.4, 9.5)]
b = B(); bc = B()
for k in range(6):
    zz = CZ[k]; b.prism(CP, .30, 'white', .0, zz - .30); W_ = 'brick'
    facade(b, CP[0], CP[1], zz, 2.8, 4, W_, win=(1.7, 1.75, .6), sill='white'); facade(b, CP[1], CP[2], zz, 2.8, 1, 'white', win=(3.4, 2.1, .3), frame_='dark'); facade(b, CP[2], CP[3], zz, 2.8, 5, W_, win=(1.7, 1.75, .6), sill='white'); facade(b, CP[3], CP[4], zz, 2.8, 5, W_, win=(1.5, 1.5, .8), sill='white')
    b.box((.22, 16, 2.8), (CP[4][0] + .11, 1.5, zz), W_, base=True)
    for i in range(4):
        if (i + k) % 2 == 0: balcony(bc, CP[0][0] + 10.4 * (i + .5) / 4, -6.5, zz - .02, 2.3, 1.25, rail='bar', c='white')
    for i in range(5):
        if (i + k) % 2 == 1: balcony(bc, 10, -3.5 + 13 * (i + .5) / 5, zz - .02, 2.3, 1.2, 90, 'glass')
    balcony(bc, 8.5, -5.0, zz - .02, 3.4, 1.0, 45, 'glass')
z = CZ[6]; b.prism(CP, .34, 'white', .0, z - .34)
for p, q in zip(CP, CP[1:] + CP[:1]): b.beam((*p, z + .4), (*q, z + .4), .22, .9, 'white')
for i in range(3):
    for j in range(4):
        with b.at(T(-1.6 + i * 2.6, .2 + j * 2.1, z + .55), R('x', 14)): b.box((2.4, 1.7, .06), (0, 0, 0), 'navy', base=True); b.box((2.3, .02, .01), (0, 0, .06), 'chrome', base=True); [b.box((.02, 1.6, .01), (u, 0, .06), 'chrome', base=True) for u in (-.6, 0, .6)]; b.box((.06, .06, .6), (-1, .6, -.6), 'steel', base=True); b.box((.06, .06, .6), (1, .6, -.6), 'steel', base=True)
b.box((3.0, 2.2, 1.5), (7.6, 7.4, z), 'grey', .05, True); [cyl(b, .55, 7.0 + i * 1.3, 7.4, z + 1.5, z + 1.75, 'dark', 16) for i in range(2)]; b.box((2.6, 2.4, 2.4), (.2, -3.6, z), 'white', .04, True)
for x, y in ((4, -4.8), (6, -4.2), (2.8, -5.2)): pot(b, x, y, z, 1.4)
# 咖啡店
b.box((13.2, 15.8, .14), (3.3, 1.5, .02), 'stone', base=True); b.box((13.3, .2, 4.1), (3.3, 4.2, .02), 'dgreen', base=True); b.box((.22, 16, 4.1), (-3.29, 1.5, .02), 'brick', base=True)
for p, q, n in ((CP[0], CP[1], 5), (CP[1], CP[2], 2), (CP[2], (10, 4.2), 4)):
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); a = math.degrees(math.atan2(d[1], d[0]))
    with b.at(T(*p, 0), R('z', a)):
        for i in range(n + 1): b.box((.12, .14, 3.4), (L * i / n, .06, .14), 'dark', base=True)
        b.box((L, .16, .66), (L / 2, .06, 3.4), 'dark', base=True); b.box((L, .14, .4), (L / 2, .06, .14), 'dark', base=True); b.box((L, .015, 2.9), (L / 2, .08, .5), 'glass', base=True)
        if n != 2: b.sign('cafe', 4.2, 1.05 * .9, (L / 2, -.04, 3.26))
facade(b, (10, 4.2), (10, 9.5), .02, 4.08, 2, 'stoned', win=(1.6, 2.0, 1.0), sill='white'); facade(b, (10, 9.5), (-3.4, 9.5), .02, 4.08, 5, 'stoned', win=(1.5, 1.8, 1.0), sill='white')
with b.at(T(0, 0, .16)):
    b.box((6.4, .8, 1.05), (2.4, 2.4, 0), 'walnut', .02, True); b.box((6.5, .85, .05), (2.4, 2.4, 1.05), 'white', base=True); b.box((1.0, .5, .5), (.6, 2.4, 1.1), 'steel', .03, True); b.box((1.4, .5, .4), (4.4, 2.4, 1.1), 'glass', base=True); person(b, 1.8, 3.2, 0, 180, 'work', 'dgreen'); person(b, 3.4, 3.2, 0, 180, 'stand', 'dgreen'); person(b, 2.6, 1.5, 0, 0, 'stand'); person(b, 3.5, 1.4, 0, 0, 'stand')
    for i in range(3): b.box((6, .28, .04), (2.4, 4.0, 1.5 + i * .5), 'oak', base=True); [cyl(b, .05, -.4 + j * .3, 3.98, 1.54 + i * .5, 1.74 + i * .5, pick('white', 'terra', 'teal', 'mustard', 'cream'), 7) for j in range(19)]
    for x, y, e in ((-1.6, -4.6, 2), (1.4, -4.9, 1), (4.4, -4.8, 2), (7.6, -2.2, 1), (8.2, .8, 2)): dining(b, x, y, 0, .8, .8, 1, 'walnut', e, 3.7)
add(b, 'corner', 'corner'); add(bc, 'balconies', 'corner', ex=(4, -5, 0), t=(0, .4))

BX0, BX1, BY0, BY1 = 22., 30., -6.5, 12.; BZ = [4.0 + 3.1 * i for i in range(4)]
b = B(); b.box((8, 18.5, .14), (26, 2.75, .02), 'stone', base=True)
for k in range(3):
    z = BZ[k]; slab(b, z, BX0, BX1, BY0, BY1); facade(b, (BX0, BY0), (BX1, BY0), z, 2.82, 3, 'mustard', win=(1.4, 1.8, .55), sill='white', frame_='dgreen'); facade(b, (BX0, BY1), (BX0, BY0), z, 2.82, 7, 'mustard', win=(1.3, 1.7, .6), sill='white', frame_='dgreen'); facade(b, (BX1, BY1), (BX0, BY1), z, 2.82, 3, 'mustard', win=(1.3, 1.5, .8), sill='white', frame_='dgreen')
    RM = ((lambda b, w, d, h: r_kitchen(b, w, d, h, 'coral', 2), lambda b, w, d, h: r_living(b, w, d, h, 'dgreen', 2), lambda b, w, d, h: r_bed(b, w, d, h, 'lilac')), (r_study, r_kids, lambda b, w, d, h: r_kitchen(b, w, d, h, 'white', 1)), (lambda b, w, d, h: r_bed(b, w, d, h, 'mint', True), r_music, r_studio))[k]
    for i in range(3):
        y0 = BY0 + .22 + i * 6.05; w = 5.95; b.box((7.6, w, .025), (26.1, y0 + w / 2, z), 'wood', base=True); b.box((.12, w, 2.82), (BX0 + 2.0, y0 + w / 2, z), WALLS[(k * 3 + i + 4) % 21], base=True)
        if i: b.box((5.9, .12, 2.82), (27.0, y0 - .05, z), WALLS[(k * 3 + i) % 21], base=True)
        with b.at(T(BX1 - .05, y0 + .02, z + .025), R('z', 90)): RM[i](b, w - .1, 5.7, 2.78)
z = BZ[3]; slab(b, z, BX0 - .3, BX1, BY0 - .3, BY1 + .3)
for s in (0, 1):                          # 斜屋頂 (脊沿 Y)
    xa, xb = (BX0 - .3, 26.) if s == 0 else (26., BX1); za, zb = (z, z + 2.9) if s == 0 else (z + 2.9, z)
    n = 26; 
    for i in range(n): f0, f1 = i / n, (i + 1) / n; b.mesh([(xa + (xb - xa) * f0, BY0 - .3, za + (zb - za) * f0 + .05 * (s == 1)), (xa + (xb - xa) * f1, BY0 - .3, za + (zb - za) * f1 + .05 * (s == 0)), (xa + (xb - xa) * f1, BY1 + .3, za + (zb - za) * f1 + .05 * (s == 0)), (xa + (xb - xa) * f0, BY1 + .3, za + (zb - za) * f0 + .05 * (s == 1))], np.array([[0, 1, 2, 3]]), ('terra', 'brick')[i % 2])
for y in (BY0, BY1): b.mesh([(BX0, y, z), (BX1, y, z), (26, y, z + 2.8)], np.array([[0, 1, 2]]), 'mustard')
b.box((.9, .9, 2.2), (24.2, 7, z + .8), 'brick', base=True)
# 麵館
for i in range(4): b.box((.12, .14, 3.1), (BX0 + .1 + i * 2.6, BY0 + .06, .14), 'walnut', base=True)
b.box((8, .16, .72), (26, BY0 + .02, 3.0), 'red', base=True); b.sign('noodle', 4.0, .95, (26, BY0 - .08, 2.9)); b.box((8, .015, 2.4), (26, BY0 + .06, .6), 'glass', base=True); b.box((8, .14, .5), (26, BY0 + .06, .14), 'walnut', base=True)
facade(b, (BX0, BY1), (BX0, BY0), .02, 3.7, 7, 'stoned', win=(1.3, 1.9, .9), sill='white', frame_='dgreen'); facade(b, (BX1, BY1), (BX0, BY1), .02, 3.7, 3, 'stoned', win=(1.3, 1.6, 1), sill='white')
with b.at(T(BX1 - .05, BY0 + .3, .16), R('z', 90)):
    b.box((18, .14, 3.5), (9, 5.9, 0), 'cream', base=True); b.box((6, .7, 1.0), (4.2, 3.6, 0), 'oak', .02, True); [b.box((.3, .3, .62), (1.7 + i * .85, 2.8, 0), 'walnut', .02, True) for i in range(6)]; [person(b, 1.7 + i * .85, 2.75, .14, 0, 'sit') for i in (0, 1, 3, 4)]; [cyl(b, .12, 1.7 + i * .85, 3.4, 1.0, 1.1, 'white', 10) for i in range(6)]
    b.box((6, .7, .9), (4.2, 5.4, 0), 'steel', base=True); [cyl(b, .28, 2.4 + i * 1.3, 5.4, .9, 1.35, 'steel', 14) for i in range(3)]; person(b, 3.4, 4.6, 0, 20, 'work', 'white'); person(b, 5.6, 4.6, 0, 180, 'work', 'white'); b.sign('menu', 3.2, .8, (4.2, 5.8, 2.3)); [lamp(b, 1.9 + i * 1.5, 3.4, 2.3, 3.5, .2, 'red') for i in range(4)]
    b.box((.14, 6, 3.5), (8.4, 3, 0), 'cream', base=True); [bike(b, 9.6 + i * .9, 3.4, 0, rng.uniform(-6, 6), pick('teal', 'red', 'mustard', 'dgreen', 'white')) for i in range(5)]; b.box((3.0, .7, .9), (15.6, 5.3, 0), 'oak', .02, True); person(b, 15, 4.4, 0, 0, 'work', 'navy', 'denim'); bike(b, 16.2, 3.0, .35, 80, 'orange'); b.box((3, .06, 1.2), (15.6, 5.78, 1.4), 'tan', base=True); [b.box((.05, .05, rng.uniform(.2, .5)), (14.4 + i * .3, 5.7, 1.6), 'steel', base=True) for i in range(9)]
add(b, 'brick', 'brick', ex=(9, 0, 0), t=(0, .4))

# ================================================================ 街道地面 (右前角切開)
HX0, HX1 = -28.2, -10.5
RECT = [(-30, HX0, -30, -27), (HX1, 14, -30, -27), (-30, 14, -27, -18), (-30, 30, -18, 30)]
def rects(b, z0, z1, mat, R_=RECT): [b.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, base=True) for x0, x1, y0, y1 in R_]
b = B(); rects(b, -.35, 0, 'asphalt')
def patch(b, x0, x1, y0, y1, h, mat, z=0): b.box((x1 - x0, y1 - y0, h), ((x0 + x1) / 2, (y0 + y1) / 2, z), mat, base=True)
patch(b, -30, HX0, -30, -27, .14, 'stone'); patch(b, HX1, 14, -30, -27, .14, 'stone'); patch(b, -30, 14, -27.0, -26.8, .16, 'kerb')
patch(b, -30, 12.5, -11, -6.4, .14, 'stone'); patch(b, 19.5, 30, -11, -6.4, .14, 'stone'); patch(b, 10, 12.5, -6.4, 30, .14, 'stone'); patch(b, 19.5, 22, -6.4, 30, .14, 'stone'); patch(b, 22, 30, 12, 30, .14, 'stone')
patch(b, -30, 12.3, -10.9, -9.3, .15, 'bike'); patch(b, 19.7, 30, -10.9, -9.3, .15, 'bike'); [patch(b, x, x + 1.2, -10.14, -10.06, .155, 'line') for x in np.arange(-29, 12, 3)]
patch(b, -30, 12.5, -11.12, -10.94, .16, 'kerb'); patch(b, 19.5, 30, -11.12, -10.94, .16, 'kerb'); patch(b, 12.42, 12.58, -10.9, 30, .16, 'kerb'); patch(b, 19.42, 19.58, -10.9, 30, .16, 'kerb')
for x in np.arange(-29.2, 12.4, 1.2): patch(b, x, x + .03, -9.3, -6.4, .146, 'stoned')          # 鋪面縫
for y in (-8.3, -7.3): patch(b, -30, 12.4, y, y + .03, .146, 'stoned')
for y in np.arange(-6, 30, 1.2): patch(b, 10.05, 12.4, y, y + .03, .146, 'stoned'); patch(b, 19.6, 22, y, y + .03, .146, 'stoned')
patch(b, -30, 14, -22.2, -18, .06, 'leafA'); patch(b, -30, 30, -18, -15.8, .06, 'leafA')          # 草皮電車軌道
for yc in (-20.5, -17.3):
    xe = 14 if yc < -18 else 30
    for g in (-.72, .72): patch(b, -30, xe, yc + g - .05, yc + g + .05, .13, 'steel')
    for x in np.arange(-29.7, xe, 1.2): patch(b, x, x + .22, yc - 1.05, yc + 1.05, .075, 'stoned')
for x in np.arange(-29, 13, 3.4): patch(b, x, x + 1.6, -24.55, -24.43, .012, 'line')
for x in np.arange(-29, 30, 3.4):
    if not 8 < x < 20: patch(b, x, x + 1.6, -13.45, -13.33, .012, 'line')
for i in range(6): patch(b, 8.0, 11.2, -26.4 + i * .75, -26.0 + i * .75, .014, 'line')            # 斑馬線
for i in range(6): patch(b, 8.0, 11.2, -15.5 + i * .75, -15.1 + i * .75, .014, 'line')
patch(b, 8.0, 11.2, -22.2, -15.8, .10, 'stone')
for i in range(8): patch(b, 13.0 + i * .82, 13.42 + i * .82, -10.6, -7.8, .014, 'line')
for y in np.arange(-5, 29, 3.4): patch(b, 15.95, 16.05, y, y + 1.6, .012, 'line')
patch(b, -30, 10, 9.6, 30, .13, 'leafA'); patch(b, -30, 10, 7.5, 9.6, .14, 'stone')              # 中庭
add(b, 'pave', 'street')

# 中庭：小徑、遊戲場、長椅、花圃
b = B(); m = np.linspace(0, 1, 30); P = np.c_[-29 + 38 * m, 17 + 3.2 * np.sin(m * 7), np.full(30, .15)]; n = np.c_[-np.gradient(P[:, 1]), np.gradient(P[:, 0])]; n /= np.linalg.norm(n, axis=1, keepdims=True)
V = np.vstack([np.c_[P[:, :2] + n, P[:, 2]], np.c_[P[:, :2] - n, P[:, 2]]]); k = np.arange(29); b.mesh(V, np.stack([k + 30, k + 31, k + 1, k], 1), 'sand')
cyl(b, 4.2, -19, 24.5, .13, .17, 'mint2', 32); cyl(b, 3.2, -19, 24.5, .17, .18, 'coral', 32); b.box((1.4, 1.4, .1), (-20, 24.5, 1.6), 'mustard', base=True); [b.box((.1, .1, 2.9), (-20 + u * .65, 24.5 + v * .65, .15), 'teal', base=True) for u in (-1, 1) for v in (-1, 1)]; b.mesh([(-20.75, 23.8, 3.0), (-19.25, 23.8, 3.0), (-20, 24.5, 3.8), (-19.25, 25.2, 3.0), (-20.75, 25.2, 3.0)], [np.array([[0, 1, 2], [1, 3, 2], [3, 4, 2], [4, 0, 2]])], 'red')
b.beam((-19.3, 24.5, 1.65), (-16.6, 24.5, .25), .6, .05, 'yellow'); [b.rod((x, 27 + g * .9, .15), (x, 27, 2.4), .05, 6, 'steel') for x in (-22, -18.4) for g in (-1, 1)]; b.rod((-22, 27, 2.4), (-18.4, 27, 2.4), .05, 6, 'steel'); [(b.rod((x + u, 27, 2.4), (x + u, 27.1, .65), .012, 3, 'dark', caps=False), b.box((.5, .22, .05), (x, 27.1, .62), 'red', base=True)) for x in (-21, -19.4) for u in (-.22, .22)]
person(b, -21, 27.05, .2, 0, 'sit', 'yellow', h=1.15); person(b, -17.6, 23, .16, 100, 'walk', 'coral', h=1.1); person(b, -16, 26, .16, 200, 'stand')
def bench(b, x, y, rot=0, z=.14):
    with b.at(T(x, y, z), R('z', rot)):
        for i in range(4): b.box((1.9, .10, .04), (0, -.2 + i * .13, .43), 'oak', base=True)
        for i in range(3): b.box((1.9, .03, .10), (0, .30, .56 + i * .14), 'oak', base=True)
        for g in (-1, 1): b.box((.06, .5, .43), (g * .75, 0, 0), 'dark', base=True); b.box((.06, .05, .95), (g * .75, .32, 0), 'dark', base=True)
for x, y, r in ((-10, 14.5, 0), (-3, 21.5, 180), (4, 14, 0)): bench(b, x, y, r)
person(b, -10.3, 14.4, .15, 180, 'sit'); person(b, -9.7, 14.4, .15, 170, 'sit'); person(b, 2, 19, .15, 70, 'walk'); person(b, -7, 18.6, .15, 250, 'walk', bag=True)
for cx, cy in ((-6, 26), (4.5, 25)):       # 花圃
    b.box((5.4, 3.0, .35), (cx, cy, .13), 'stoned', .04, True); b.box((5.2, 2.8, .03), (cx, cy, .47), 'soil', base=True)
    for _ in range(46): u, v = rng.uniform(-2.5, 2.5), rng.uniform(-1.3, 1.3); ball(b, rng.uniform(.12, .26), cx + u, cy + v, .58, pick('leafA', 'leafB', 'leafC', 'leafA', 'coral', 'lilac', 'lemon', 'paper'), .9, 6)
add(b, 'court', 'court')

# ---------------------------------------------------------------- 街道家具、行人、車
b = B()
def lampost(b, x, y, rot=0):
    with b.at(T(x, y, .14), R('z', rot)): cyl(b, .11, 0, 0, 0, .7, 'dark', 10); cyl(b, .055, 0, 0, .7, 5.2, 'dark', 8); b.pipe([(0, 0, 5.1), (0, -.3, 5.5), (0, -1.5, 5.6)], .04, 6, 'dark', bend=.3); b.box((.26, .9, .08), (0, -1.5, 5.54), 'dark', .02, True); b.box((.2, .8, .02), (0, -1.5, 5.52), 'light_warm', base=True); b.box((.5, .02, 1.1), (.3, 0, 3.0), pick('teal', 'coral', 'mustard'), base=True); b.box((.6, .03, .03), (.27, 0, 4.1), 'dark', base=True)
for x in (-25, -15.5, -6, 3.5): lampost(b, x, -11.6 + .9, 0)
for x in (26.5,): lampost(b, x, -10.7)
for x in (-7, 6): lampost(b, x, -27.4, 180)
for y in (2, 14, 25): lampost(b, 12.0, y, 90)
for x, y, r in ((-22, -8.9, 180), (-10.8, -8.9, 180), (24, -8.9, 180), (-4, -28.6, 0)): bench(b, x, y, r)
person(b, -22.4, -8.8, .15, 0, 'sit'); person(b, -10.5, -8.8, .15, 0, 'sit', bag=False); person(b, 24.2, -8.8, .15, 0, 'sit'); person(b, -4.4, -28.7, .15, 180, 'sit')
for x in (-1.6, 2.0, 5.4):                # 咖啡外座
    cyl(b, .42, x, -8.0, .84, .88, 'white', 14); cyl(b, .03, x, -8.0, .14, 2.6, 'steel', 6); cyl(b, .3, x, -8.0, .14, .18, 'dark', 12)
    with b.at(T(x, -8.0, 2.35), R('y', -90)): b.lathe([(0, 1.35), (.5, .03)], seg=8, mat=pick('mustard', 'coral', 'cream'), smooth=False)
    chair(b, x - .75, -8.0, .14, 90, 'dark'); chair(b, x + .75, -8.0, .14, -90, 'dark'); person(b, x - .8, -8.0, .15, -90, 'sit'); (x > 0) and person(b, x + .8, -8.0, .15, 90, 'sit')
WALK = [(-27, -7.6, 90), (-24.3, -7.4, -90), (-19, -8.0, 85), (-18.3, -7.6, 88), (-14.8, -7.4, 180), (-12.2, -7.7, -95), (-7.4, -7.5, 90), (9.2, -8.6, 60), (11.3, -5, 0), (11.0, 3, 180), (11.7, 9, 10), (20.8, -7.6, 90), (20.6, 4, 0), (21, 11, 175), (28.4, -7.8, -90), (9.2, -13.6, 180), (10.2, -17.8, 0), (8.8, -21.2, 180), (10, -25, 5), (-8, -28.3, 90), (1, -28.6, -90), (4.6, -28.2, 95), (12.3, -28.4, 20), (14.6, -9.4, 90), (17.6, -8.6, -90), (15.5, 20, 0)]
for i, (x, y, r) in enumerate(WALK): person(b, x, y, .15 if not (-27 < y < -11 or 12.6 < x < 19.4) else .05, r, 'walk', bag=i % 3 == 0)
person(b, -18.7, -7.0, .15, 87, 'walk', 'yellow', 'denim', 1.1); person(b, 10.8, -4.2, .15, 0, 'walk', 'red', h=1.2)
for x, r, c in ((-21, -90, 'teal'), (-3.5, 90, 'red'), (27.6, 90, 'mustard')): bike(b, x, -10.5 if r > 0 else -9.7, .16, r, c, True)
for i in range(6): bike(b, 20.4, 14.5 + i * .8, .14, 90 + rng.uniform(-5, 5), pick('teal', 'red', 'mustard', 'navy', 'white')); b.pipe([(20.1, 14.9 + i * .8, .14), (20.1, 14.9 + i * .8, .9), (20.7, 14.9 + i * .8, .9), (20.7, 14.9 + i * .8, .14)], .025, 5, 'steel')
with b.at(T(-28.6, -9.0, .14)): b.rod((0, 0, 0), (0, 0, 3.2), .04, 6, 'dark'); b.sign('street', 1.6, .4, (.0, -.05, 2.8))
with b.at(T(7, -9.2, .1)): b.box((.55, .75, .55), (0, 0, .16), 'white', .08, True); b.box((.4, .02, .12), (0, -.38, .5), 'light_blue', base=True); [cyl(b, .11, u * .22, v * .25, 0, .22, 'black', 8) for u in (-1, 1) for v in (-1, 1)]        # 送貨機器人
with b.at(T(-5.2, -9.0, .14)): b.rod((0, 0, .1), (0, 0, .55), .16, 7, 'tan'); b.box((.22, .5, .22), (0, 0, .28), 'tan', .06, True); b.box((.16, .2, .18), (0, -.32, .46), 'tan', .05, True); [b.box((.05, .05, .3), (u * .07, v * .18, 0), 'tan', base=True) for u in (-1, 1) for v in (-1, 1)]
# 分類回收筒、消防栓、電箱
for i, c in enumerate(('blue', 'green', 'mustard')): b.box((.5, .5, .95), (-13.9 + i * .56, -9.0, .14), c, .04, True); b.box((.3, .02, .08), (-13.9 + i * .56, -9.26, .85), 'black', base=True)
b.box((1.2, .5, 1.3), (21.2, -10.2 + 1.4, .14), 'grey', .03, True); cyl(b, .12, 12.0, -7, .14, .8, 'red', 10); ball(b, .13, 12.0, -7, .8, 'red')
def van(b, x, y, rot, c='white'):
    with b.at(T(x, y, .02), R('z', rot)):
        b.box((4.6, 1.95, 1.75), (-.3, 0, .32), c, .16, True); b.box((1.5, 1.9, 1.1), (2.3, 0, .32), c, .2, True); b.mesh([(1.98, -.86, 1.42), (1.98, .86, 1.42), (2.75, .80, 1.40), (2.75, -.80, 1.40), (1.98, -.86, 2.0), (1.98, .86, 2.0)], [np.array([[2, 3, 4, 5]]), np.array([[3, 0, 4], [1, 2, 5]])], 'ink'); b.box((3.0, 1.97, .5), (-.6, 0, .9), 'orange', base=True)
        for u in (-1.7, 1.9):
            for v in (-.86, .86):
                with b.at(T(u, v, .36), R('z', 90)): b.cyl(.36, -.12, .12, 16, 'black', .03); b.cyl(.2, -.13, .13, 10, 'steel')
        for v in (-.65, .65): b.box((.03, .3, .14), (3.06, v, .72), 'light_white'); b.box((.03, .2, .16), (-2.62, v, .9), 'light_red')
van(b, 23.8, -13.0, 180); van(b, -13, -24.9, 0, 'mint')
add(b, 'street_life', 'people')

# ---------------------------------------------------------------- 行道樹 (實例)
def tree(seed, h=6.5, r=2.0):
    g = np.random.default_rng(seed); b = Builder(); b.pipe([(0, 0, 0), (.06, .04, h * .22), (-.03, .05, h * .45), (.02, 0, h * .7)], .13, 8, 'wood_dark'); C_ = []
    for i in range(6): a = TAU * i / 6 + g.random(); z0 = h * g.uniform(.32, .5); e = np.array([math.cos(a) * r * .62, math.sin(a) * r * .62, h * g.uniform(.58, .78)]); b.pipe([(0, 0, z0), e * [.5, .5, 0] + [0, 0, (z0 + e[2]) / 2 + .1], e], .05, 5, 'wood_dark'); C_.append((e, r * g.uniform(.42, .56)))
    C_.append((np.array([0, 0, h * .86]), r * .6)); C_.append((np.array([0, 0, h * .66]), r * .6)); Vs, Fs = [], []; k = 0
    for c, q in C_:
        ball(b, q * .80, *c, 'D04_leaf2', .85, 8); m = 95; d = g.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); p = c + d * q * [1, 1, .85] * g.uniform(.82, 1.08, (m, 1)); u = np.cross(d, g.normal(size=(m, 3))); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(d, u) + d * g.uniform(-.7, .7, (m, 1)); s = g.uniform(.13, .24, (m, 1)); V = np.stack([p - u * s, p - w * s * .6, p + u * s, p + w * s * .6], 1).reshape(-1, 3); b.mesh(V, np.arange(m * 4).reshape(-1, 4), 'D04_leaf')
    return b
S.MATS['D04_leaf'] = dict(color='#a9c763', rough=1, metal=0, tex='forest', tile=1.5, boost=5.5); S.MATS['D04_leaf2'] = dict(color='#5f8a3e', rough=1, metal=0, tex='forest', tile=1.5, boost=4.0)
TP = np.array([(-28, -9.9), (-20.3, -9.9), (-10.9, -10.2), (1.2, -9.95), (8.2, -9.6), (28.6, -9.9), (22.4, -9.9), (11.3, 7.5), (11.3, 19), (20.6, 8.0), (20.7, 21), (-26, 13), (-14.5, 21), (-1.5, 14), (7.5, 19.5), (-27, 27), (-10.5, 27.5), (26, 17), (27, 25), (0.5, 28), (-13.5, -28.4 + 20 - 1.6)])[:20]
TP[0:7, 1] = -8.95; k = np.arange(20) % 2 == 0; M = xf(np.c_[TP, np.full(20, .1)], rng.uniform(0, 360, 20), rng.uniform(.75, 1.12, 20)); S.inst(tree(1), M[k], 'tree_a', 'trees'); S.inst(tree(5, 7.4, 1.7), M[~k], 'tree_b', 'trees')
b = B()
for x, y in TP: b.box((1.5, 1.5, .10), (x, y, .1), 'dark', .02, True); b.box((1.3, 1.3, .03), (x, y, .19), 'soil', base=True); [ball(b, .13, x + rng.uniform(-.5, .5), y + rng.uniform(-.5, .5), .26, pick('leafA', 'leafC', 'coral', 'lemon'), .8, 6) for _ in range(7)]
for x in np.arange(-28.6, 8, 2.9):       # 電車道旁花叢
    [ball(b, rng.uniform(.16, .3), x + rng.uniform(-.8, .8), -15.65 + rng.uniform(-.1, .1), .2, pick('leafA', 'leafB', 'leafC'), .8, 6) for _ in range(5)]
add(b, 'planters', 'trees')

# ---------------------------------------------------------------- 電車
b = B()
with b.at(T(-11.5, -20.5, .08)):
    for i, xc in enumerate((-8.1, 0, 8.1)):
        L = 7.7; b.box((L, 2.35, .55), (xc, 0, .30), 'paint_grey' if False else 'mid', .06, True); b.box((L, 2.4, .62), (xc, 0, .55), 'paper', .05, True); b.box((L, 2.42, .16), (xc, 0, 1.0), 'orange', base=True); b.box((L, 2.4, .42), (xc, 0, 2.92), 'paper', .14, True); b.box((L * .7, 1.5, .28), (xc, 0, 3.3), 'grey', .05, True); b.box((L - .3, 2.1, .03), (xc, 0, 1.17), 'mid', base=True); b.box((L - .5, .16, .03), (xc, 0, 2.88), 'light_warm', base=True)
        for g in (-1, 1):
            b.box((L - .1, .02, 1.76), (xc, g * 1.17, 1.18), 'glass', base=True)
            for u in np.linspace(-L / 2 + .06, L / 2 - .06, 6): b.box((.10, .06, 1.78), (xc + u, g * 1.17, 1.16), 'paper', base=True)
            for u in (-1.35, 1.35): b.box((1.25, .05, 2.2), (xc + u, g * 1.185, .60), 'glass', base=True); b.box((.05, .07, 2.25), (xc + u, g * 1.19, .60), 'orange', base=True)
            for u in (-3.1, -.45, .45, 3.1): b.box((.44, .44, .42), (xc + u, g * .82, 1.18), 'blue', .05, True); b.box((.44, .09, .5), (xc + u, g * 1.02, 1.58), 'blue', .04, True)
        for u in (-2.5, 2.5):
            for g in (-.72, .72):
                with b.at(T(xc + u, g, .34), R('z', 90)): b.cyl(.30, -.06, .06, 14, 'steel')
        [b.rod((xc + u, 0, 1.18), (xc + u, 0, 2.9), .02, 5, 'orange', caps=False) for u in (-2, 0, 2)]; [person(b, xc + u, g * .78, 1.20, 0 if g < 0 else 180, 'sit') for u, g in ((-3.1, 1), (.45, -1), (-.45, 1), (3.1, 1)) if rng.random() < .75]; person(b, xc + 1.2, .2, 1.2, 40, 'stand')
    for x in (-4.05, 4.05): b.box((.5, 2.1, 2.4), (x, 0, .7), 'dark', base=True)
    for g in (-1, 1):                    # 車頭
        with b.at(T(g * 11.95, 0, 0), R('z', 0 if g > 0 else 180)): b.mesh([(0, -1.2, .35), (.75, -.95, .35), (.75, .95, .35), (0, 1.2, .35), (0, -1.2, 1.3), (.95, -1.0, 1.3), (.95, 1.0, 1.3), (0, 1.2, 1.3)], np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]]), 'orange'); b.mesh([(0, -1.2, 1.3), (.95, -1.0, 1.3), (.95, 1.0, 1.3), (0, 1.2, 1.3), (0, -1.2, 2.95), (.42, -1.02, 2.95), (.42, 1.02, 2.95), (0, 1.2, 2.95)], np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]]), 'ink'); b.mesh([(0, -1.2, 2.95), (.42, -1.02, 2.95), (.42, 1.02, 2.95), (0, 1.2, 2.95), (0, -1.1, 3.3), (0, 1.1, 3.3)], [np.array([[1, 2, 5, 4]]), np.array([[0, 1, 4], [2, 3, 5]])], 'paper'); [b.box((.05, .3, .12), (.86, v, .9), 'light_white') for v in (-.7, .7)]
    b.sign('tram', 1.5, .375, (12.45, 0, 2.93), 90)
add(b, 'tram', 'tram', ex=(0, -9, 0), t=(.0, .35))
b = B()                                  # 電車站
patch(b, -20, -4, -18.9 - .0, -18.72, .32, 'kerb'); patch(b, -20, -4, -18.72, -18.0, .30, 'stoned')
for x in (-18, -12, -6): b.box((.12, .12, 2.7), (x, -18.3, .3), 'dark', base=True)
b.box((13.6, 1.5, .12), (-12, -18.5, 3.0), 'teal', .03, True); b.box((12.6, .1, .03), (-12, -18.5, 2.97), 'light_warm', base=True); b.sign('stop', 2.8, .7, (-15, -19.27, 2.75)); b.box((12, .02, 1.6), (-12, -18.1, .9), 'glass', base=True); [person(b, x, -18.45, .3, r, 'stand', bag=i % 2 == 0) for i, (x, r) in enumerate(((-17, 180), (-14.4, 150), (-9.6, 190), (-8.9, 170), (-5, 180)))]
add(b, 'stop', 'tram')

# ================================================================ 地面以下
b = B(); b2 = B()
[b.box((x1 - x0, y1 - y0, 1.9), ((x0 + x1) / 2, (y0 + y1) / 2, -2.25), 'soil', base=True) for x0, x1, y0, y1 in RECT]      # 土層 (base 材質 soil)
for x0, x1, y0, y1 in RECT: b.box((x1 - x0 + .02, y1 - y0 + .02, .16), ((x0 + x1) / 2, (y0 + y1) / 2, -.60), 'stoned', base=True)
for _ in range(170):                     # 土層切面的石塊
    s = rng.integers(3); q = rng.uniform(.06, .2); z = rng.uniform(-2.1, -.75); p = (rng.uniform(-10, 14), -30.0) if s == 0 else (30.0, rng.uniform(-17, 29)) if s == 1 else (rng.uniform(14.5, 29.5), -18.0); ball(b, q, *p, z, pick('stoned', 'stone', 'brown'), .7, 6)
for x, y in TP[[5, 6]]: b.box((.02, 2.4, 1.4), (30.01, y, -1.9), 'brown', base=True) if x > 27 else None
add(b, 'soil', 'ground', ex=(0, 0, -3.2), t=(.1, .5))
b = B(); rects(b, -2.65, -2.25, 'concrete'); rects(b, -3.6, -3.35, 'concrete')                     # 箱型樓板
for x0, x1, y0, y1 in RECT[1:]:
    for x in np.arange(x0 + .3, x1, 2.4): b.box((.22, y1 - y0, .7), (x, (y0 + y1) / 2, -3.35), 'concrete', base=True)
    for y in (y0 + .12, y1 - .12): b.box((x1 - x0, .22, .7), ((x0 + x1) / 2, y, -3.35), 'concrete', base=True)
add(b, 'deck', 'ground', ex=(0, 0, -6.4), t=(.1, .5))

# 地下管廊 y -17.6..-8
b = B(); UZ0, UZ1 = -10.6, -3.62; UX0, UX1 = -30, 30
b.box((60, 9.8, .3), (0, -12.9, UZ0 - .3), 'concrete_dark', base=True); b.box((60, .3, UZ1 - UZ0), (0, -8.15, UZ0), 'concrete', base=True); b.box((44, .25, UZ1 - UZ0), (-8, -17.75, UZ0), 'concrete', base=True); b.box((60, 9.6, .2), (0, -12.95, -7.1), 'concrete_dark', base=True)
for x in np.arange(-29, 30, 4.8):
    for y in (-17.4, -13.0): b.box((.28, .28, UZ1 - UZ0), (x, y, UZ0), 'steel', base=True)
    b.box((.2, 9.4, .25), (x, -12.95, UZ1 - .3), 'steel', base=True)
def runp(b, y, z, r, mat, x0=-30, x1=30): b.rod((x0, y, z), (x1, y, z), r, 14, mat); [b.tube(r * 1.18, r * .9, x - .06, x + .06, seg=14, mat='chrome') if False else None for x in ()]
for y, z, r, m_, fl in ((-16.4, -9.6, .62, 'blue', 'navy'), (-14.8, -9.75, .48, 'sky', 'blue'), (-11.6, -9.6, .60, 'teal', 'dgreen'), (-10.0, -9.8, .42, 'green', 'dgreen'), (-13.2, -8.0, .22, 'copper', 'brass'), (-12.5, -7.9, .16, 'orange', 'red'), (-9.0, -8.1, .34, 'mustard', 'brown')):
    runp(b, y, z, r, m_)
    for x in np.arange(-28, 30, 6.0):
        with b.at(T(x, y, z)): b.cyl(r * 1.22, -.09, .09, 14, fl); b.box((.18, r * 1.3, z - r * 0 - UZ0 - r * .4), (1.2, 0, UZ0 - z), 'mid', base=True)
for y, z in ((-16.4, -4.35), (-9.1, -4.4), (-9.1, -4.95), (-9.1, -5.5), (-9.1, -6.05)):     # 電纜橋架
    b.box((60, .9, .05), (0, y, z), 'steel', base=True); [b.rod((-30, y - .34 + i * .17, z + .10), (30, y - .34 + i * .17, z + .10), .055, 6, ('black', 'red', 'dark', 'mustard', 'blue')[(i + int(-z)) % 5], caps=False) for i in range(5)]
for i, x in enumerate(np.arange(16, 30, 2.6)): b.box((1.1, .7, 2.1), (x, -10.6, -6.9), ('mint', 'paper', 'grey')[i % 3], .03, True); b.box((.5, .02, .3), (x, -10.97, -5.7), 'screen', base=True); b.box((.7, .02, .1), (x, -10.98, -6.4), 'light_green' if i % 2 else 'light_warm', base=True)
for x in np.arange(-26, 30, 4.8): b.box((1.6, .2, .06), (x, -14.4, UZ1 - .42), 'light_white', base=True); b.box((1.6, .2, .06), (x, -13.3, -7.2), 'light_white', base=True)
b.sign('util', 1.9, .475, (24, -17.95, -7.12)); person(b, 19.5, -14.8, -6.9, 180, 'work', 'orange', 'navy'); person(b, 25.2, -14.2, -6.9, 90, 'walk', 'orange', 'navy'); person(b, 21.8, -13.4, -10.55, 160, 'work', 'orange', 'dark')
with b.at(T(27.4, -13.4, -10.6)): b.box((1.6, .9, .5), (0, 0, .2), 'orange', .06, True); b.box((.3, .3, .9), (.4, 0, .7), 'dark', .03, True); b.box((.5, .1, .1), (.4, -.2, 1.5), 'light_blue', base=True); [cyl(b, .2, u * .5, v * .4, 0, .3, 'black', 10) for u in (-1, 1) for v in (-1, 1)]
[b.rod((13.99, y, z), (30, y, z), .02, 5, 'orange', caps=False) for y in (-17.5,) for z in (-6.4, -5.9)]; [b.rod((x, -17.5, -6.9), (x, -17.5, -5.9), .02, 5, 'orange', caps=False) for x in np.arange(14.4, 30, 1.6)]
add(b, 'utility', 'utility', ex=(0, 0, -11.5), t=(.15, .65))

# 捷運站 y -30..-18
b = B(); PZ = -9.9; TZ = -11.0
b.box((60, 12, .4), (0, -24, TZ - .5), 'concrete_dark', base=True); b.box((60, 6.6, PZ - TZ + .1), (0, -26.7, TZ - .1), 'concrete', base=True); b.box((60, 6.5, .06), (0, -26.7, PZ), 'tile', base=True); b.box((60, .3, .07), (0, -23.62, PZ), 'mustard', base=True)
b.box((44, .2, 5.6), (-8, -18.15, TZ), 'cream', base=True); [b.box((44, .03, .22), (-8, -18.27, z), 'orange', base=True) for z in (-6.3,)]; b.box((44, .2, 1.8), (-8, -18.15, -5.42), 'white', base=True)
for x in np.arange(-26, 13, 6.5): cyl(b, .32, x, -26.4, PZ, -3.62, 'white', 16); b.box((.9, .9, .3), (x, -26.4, -3.95), 'white', .04, True); b.box((1.6, .5, .45), (x, -26.4, PZ), 'oak', .03, True)
for x in np.arange(-29, 13, 3.25): b.box((2.4, .18, .06), (x, -25.0, -4.1), 'light_white', base=True); b.box((2.4, .18, .06), (x, -28.4, -4.1), 'light_white', base=True)
for x in (-22, -3, 9): b.sign('metro', 4.4, 1.1, (x, -25.6, -5.6)); b.rod((x - 1.8, -25.6, -4.6), (x - 1.8, -25.6, -3.7), .03, 5, 'dark'); b.rod((x + 1.8, -25.6, -4.6), (x + 1.8, -25.6, -3.7), .03, 5, 'dark')
for x in np.arange(-28, 30, 2.9): b.box((2.3, .04, 1.5), (x, -23.45, PZ), 'glass', base=True); b.box((.08, .1, 1.55), (x - 1.2, -23.45, PZ), 'steel', base=True); b.box((2.3, .06, .05), (x, -23.45, PZ + 1.5), 'steel', base=True)
for g in (-.72, .72): b.box((60, .08, .14), (0, -21.4 + g, TZ - .1), 'steel', base=True)
[b.box((.25, 2.4, .1), (x, -21.4, TZ - .12), 'stoned', base=True) for x in np.arange(-29.5, 30, 1.3)]
for i, (x, y, r) in enumerate(((-9.2, -24.6, 0), (-7.4, -24.9, 10), (-5.0, -27.5, 90), (-.8, -24.7, -10), (1.2, -28.2, -90), (3.8, -25.0, 0), (6.4, -27.8, 80), (11, -24.8, 0), (15.6, -25.2, 20), (18.2, -27.6, -90), (22.4, -24.8, 0), (24, -25.0, 10), (27.5, -27.4, 95), (-13, -24.9, 0))): person(b, x, y, PZ + .06, r, 'walk' if abs(r) > 60 else 'stand', bag=i % 2 == 0)
for x in (20.5, 26): bench(b, x, -28.8, 180, PZ + .06)
person(b, 20.2, -28.7, PZ + .07, 0, 'sit'); person(b, 26.4, -28.7, PZ + .07, 0, 'sit')
for i in range(3): b.box((.9, .7, 1.9), (9.2 + i * 1.0, -29.2, PZ + .06), ('red', 'teal', 'cream')[i], .04, True)
# 出入口：樓梯與電扶梯
n = 54; dx = (HX1 - HX0 - .7) / n; dz = -PZ / n
for i in range(n): x = HX0 + .5 + (i + .5) * dx; b.box((dx + .02, 1.5, .34), (x, -28.0, -(i + 1) * dz - .30), 'stone', base=True); b.box((dx + .02, .95, .34), (x, -29.35, -(i + 1) * dz - .30), 'dark', base=True)
for y in (-28.82, -29.9): b.mesh([(HX0 + .5, y, .1), (HX1 - .2, y, PZ + .1), (HX1 - .2, y, PZ + 1.0), (HX0 + .5, y, 1.0)], np.array([[0, 1, 2, 3]]), 'glass'); b.rod((HX0 + .5, y, 1.0), (HX1 - .2, y, PZ + 1.0), .05, 6, 'black')
b.rod((HX0 + .5, -27.25, .95), (HX1 - .2, -27.25, PZ + .95), .03, 6, 'steel')
for f, y, r in ((.12, -29.35, -90), (.3, -29.35, -90), (.36, -29.35, -90), (.62, -29.35, -90), (.22, -28.3, 90), (.52, -27.8, -90), (.8, -28.2, 90)): person(b, HX0 + .5 + f * (HX1 - HX0 - .7), y, PZ * f + .02 - .1, r, 'stand' if y < -29 else 'walk', bag=f > .3)
P = [(HX0 + .2, -26.95), (HX1, -26.95)]; b.box((HX1 - HX0, .06, 1.1), ((HX0 + HX1) / 2, -26.95, .1), 'glass', base=True); b.box((HX1 - HX0, .1, .06), ((HX0 + HX1) / 2, -26.95, 1.2), 'dark', base=True); b.box((.06, 3, 1.1), (HX1 + .05, -28.45, .1), 'glass', base=True)
for x in (HX0 + .1, HX0 + 6.0): [b.box((.12, .12, 2.9), (x, y, .1), 'dark', base=True) for y in (-27.0, -29.8)]
b.box((6.6, 3.4, .14), (HX0 + 3.0, -28.4, 3.0), 'orange', .04, True); b.sign('exit', 2.4, .6, (HX0 + 3.2, -30.12, 2.95 - .55)); b.box((5.5, .2, .04), (HX0 + 3, -28.4, 2.96), 'light_warm', base=True)
add(b, 'metro', 'metro', ex=(0, -7, -12.5), t=(.15, .65))
b = B()                                  # 列車
for i, (x0, x1) in enumerate(((-29.9, -11.4), (-10.8, 7.7), (8.3, 29.9))):
    L = x1 - x0; xc = (x0 + x1) / 2; z = TZ + .25; b.box((L, 2.6, .5), (xc, -21.4, z + .1), 'dark', .04, True); b.box((L, 2.7, .75), (xc, -21.4, z + .6), 'paper', .05, True); b.box((L, 2.72, .14), (xc, -21.4, z + 1.05), 'orange', base=True); b.box((L, 2.7, .45), (xc, -21.4, z + 2.95), 'paper', .16, True); b.box((L - .3, 2.4, .04), (xc, -21.4, z + 1.2), 'mid', base=True); b.box((L - .4, .3, .04), (xc, -21.4, z + 2.9), 'light_white', base=True); b.box((L - .1, .03, 1.65), (xc, -20.08, z + 1.32), 'cream', base=True); b.box((L - .1, .02, 1.65), (xc, -22.72, z + 1.32), 'glass', base=True)
    for u in np.arange(x0 + .1, x1, 1.72): b.box((.14, .06, 1.7), (u, -22.72, z + 1.3), 'paper', base=True)
    for u in np.arange(x0 + 2.6, x1 - 1, 5.16):
        b.box((1.3, .08, 2.15), (u, -22.74, z + .85), 'orange', base=True); b.box((1.1, .1, 1.2), (u, -22.75, z + 1.5), 'ink', base=True); b.box((2.6, .5, .45), (u + 2.6, -20.4, z + 1.22), 'teal', .05, True); b.box((2.6, .1, .55), (u + 2.6, -20.18, z + 1.6), 'teal', .03, True)
        for q in (1.7, 2.7, 3.4):
            if rng.random() < .7: person(b, u + q, -20.55, z + 1.23, 180, 'sit')
        rng.random() < .8 and person(b, u + 1.0, -21.8, z + 1.23, rng.uniform(0, 360), 'stand')
add(b, 'train', 'metro', ex=(0, -13, -12.5), t=(.15, .65))
# 底層結構：旋轉壓力殼
b = B(); b.box((60, 60, .5), (0, 0, -12.6), 'hull_grey', base=True)
for x in np.arange(-28, 30, 4): b.box((.35, 60, .75), (x, 0, -13.3), 'frame', base=True)
for y in np.arange(-28, 30, 8): b.box((60, .4, .9), (0, y, -13.45), 'frame', base=True)
b.box((60, 38, 1.5), (0, 11, -12.1), 'concrete_dark', base=True); b.box((60, 37.9, 7.0), (0, 11.05, -10.6), 'soil' if False else 'concrete_dark', base=True)
for y in np.arange(-5, 30, 5): b.box((.04, .3, 7), (30.0, y, -10.6), 'concrete', base=True)
add(b, 'pressure', 'pressure', ex=(0, 0, -17), t=(.2, .75))

S.light((-15, -19, 15), '#fff1d8', .9, 24); S.light((6, -25, -5), '#fff4e2', 1.0, 9); S.light((21, -14, -4.6), '#eaf4ff', 1.1, 8); S.light((22, -14, -8.0), '#fff0dc', 1.1, 8)
for k, p in dict(homes=(-24, -6.6, 11), garden=(-20, -6, 21.5), shops=(-21, -7, 2.5), street=(-28, -13, .2), people=(9.5, -25, 1.8), tram=(-3, -21.8, 2), trees=(8.2, -9, 6), corner=(9.6, -5, 16), brick=(29, -6, 9), ground=(6, -30, -1.4), metro=(2, -30, -7.5), utility=(24, -17.4, -6), pressure=(10, -30, -12.4), court=(-19, 24, 2)).items(): S.anchor(k, p)
S.view('hero', target=(0, -5, .8), dist=162, az=-62, el=21, cut=True)
S.view('closed', target=(0, -5, .8), dist=162, az=-62, el=21)
S.view('ex', target=(0, -6, 1), dist=244, az=-60, el=17, cut=True, explode=1)
S.view('close', target=(-15, -5, 11.5), dist=27, az=-84, el=9, cut=True, fov=42)
S.view('street', target=(1, -8, 2.5), dist=30, az=-52, el=16, cut=True, fov=42)
S.view('under', target=(18, -18, -6), dist=34, az=-62, el=10, cut=True, fov=42)
S.view('roof', target=(-15, 0, 21), dist=30, az=-70, el=32, cut=True, fov=42)
S.view('court', target=(-8, 18, 2), dist=50, az=110, el=26, cut=True, fov=42)

print('count 人數', NP[0])
