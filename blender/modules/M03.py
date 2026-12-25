"""M03 指揮核心：裝甲鼓形艙，R=20、長 24。裝甲 → 屏蔽層 → 緩衝結構 → 壓力殼 → 同心甲板 (向外為下) → 中庭與懸吊模組。"""
import math, re, sys, os
import numpy as np, bpy, bmesh
import shiplib as S
from shiplib import *
sys.path.insert(0, os.path.join(S.ROOT, 'blender', 'modules')); from _palB import pal, PAL

rng = np.random.default_rng(3)
for n_, c_, r_ in PAL: S.MATS.setdefault(n_, dict(color=c_, rough=r_, metal=0., tex=None, tile=1, estr=0, emissive=None, opacity=1))
CC, KK = (-110, 10), (10, 250); SIDES = (('keep', KK, False), ('cut', CC, True)); dk = np.array([0, .766, -.643])
def mat(name, base, **kw): S.MATS['M03_' + name] = {**S.MATS[base], **kw}
mat('cer', 'hull_white', color='#d9dcdc', tile=10); mat('grey', 'hull_grey', color='#878e96', tile=9); mat('gra', 'hull_dark', color='#3f454d', tile=6); mat('boron', 'hex_dark', color='#4a4f58', tile=5); mat('tung', 'hull_dark', color='#5d5f63', metal=.8, tile=4); mat('hull', 'hull_white', color='#c3ccd2', tile=6); mat('deck', 'concrete', color='#cfd2d0', tile=1.6); mat('pave', 'concrete', color='#d8d2c4', tile=1.2); mat('leaf', 'leaf', tex='M05_foliage', maps='cnr', boost=1, color='#6d9a45', tile=1.2, emissive='#0a0f04', estr=1.); mat('seat', 'fabric_warm', color='#8e3d3a', tile=.6); mat('blue', 'field', color='#5fb2ff'); mat('lawn', 'grass', tile=3); mat('pool', 'water', color='#3b8fa8', rough=.4, tile=2); mat('holo', 'glass', color='#69c4ff', tex=None, opacity=.35, emissive='#2f9be8', estr=1.2); mat('amber', 'light_warm', estr=3.2); mat('cool', 'light_white', emissive='#cfe6ff', estr=3.); mat('blueglow', 'light_blue', estr=3.2)

MERGE = [(r'^armor', dict(hull_dark='M03_gra', frame='M03_gra', frame_dark='M03_gra', tech='M03_grey', tech_dark='M03_gra', steel='M03_grey', hull_white='M03_cer', light_white='light_warm')),
         (r'^comms', dict(frame='M03_gra', frame_dark='M03_gra', tech='M03_grey', tech_dark='M03_gra', steel='M03_cer', hull_white='M03_cer', light_white='light_warm', copper='M03_grey'))]
_add = S.add
def remap(b, mp):
    names, idx = [], []
    for n in b.names:
        q = mp.get(n, n); names.append(q) if q not in names else None; idx.append(names.index(q))
    b.names = names; b.F = [(f, idx[i], s) for f, i, s in b.F]
PALOBJ = re.compile(r'^(bridge|reactor|council|shelter|life|transit|rooms|ai|office|tram|consoles|buffer_dev)')
def add(b, name, *a, **k):
    for rx, mp in MERGE:
        if re.match(rx, name): remap(b, mp); break
    o = _add(b, name, *a, **k)
    return pal(o, keep=('concrete',)) if PALOBJ.match(name) else o
S.add = add
UPX = R('y', -90)
def lz(b, prof, seg, m, **k):
    with b.at(UPX): b.lathe(prof, seg=seg, mat=m, **k)
def vcyl(b, r, z0, z1, p, m, seg=16, bevel=0., r2=None):
    with b.at(T(p[0], p[1], 0), UPX): b.cyl(r, z0, z1, seg, m, bevel, r2)
def ring(b, ro, ri, z0, z1, m, a=(0, 360), seg=40, bevel=0., p=(0, 0)):
    with b.at(T(p[0], p[1], 0), UPX): b.tube(ro, ri, z0, z1, a, seg, m, bevel)
def face(a, r, x, sg): return polar(a, r, x) @ R('y', 90 * sg)
def patch(b, x0, x1, a0, a1, r, m, h=.03, seg=160): b.tube(r, r - h, x0, x1, (a0, a1), seg, m)


def cone_panels(b, p0, p1, A, nx, na, gap=.1, t=.4, jitter=.3, mats=('M03_cer',), skip=0., seed=0, bevel=.07, stagger=False, inner=0.):
    """沿任意圓錐/圓柱面 (p0=(x,r) → p1) 鋪厚裝甲板"""
    r_ = np.random.default_rng(seed); p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]]); da = (A[1] - A[0]) / na
    for i in range(nx):
        off = da / 2 if stagger and i % 2 else 0
        for j in range(-1 if off else 0, na):
            a0, a1 = max(A[0], A[0] + off + j * da), min(A[1], A[0] + off + (j + 1) * da)
            if a1 - a0 < .4 or r_.random() < skip: continue
            u0, u1 = L * i / nx + gap / 2, L * (i + 1) / nx - gap / 2; h = t * (1 + jitter * (r_.random() * 2 - 1)); m = mats[r_.integers(len(mats))]; sub = max(1, int(math.ceil((a1 - a0) / 5))); V = []
            for off_, bv in ((inner, 0), (h - bevel, 0), (h, bevel)):
                for u in (u0 + bv, u1 - bv):
                    x, r = p0 + d * u + n * off_; ga = math.degrees((gap / 2 + bv) / max(r, 1)); q = np.radians(np.linspace(a0 + ga, a1 - ga, sub + 1)); V.append(np.stack([np.full(sub + 1, x), r * np.sin(q), r * np.cos(q)], 1))
            V = np.concatenate(V); k = sub + 1; q = np.arange(sub); F = [np.stack([4 * k + q, 5 * k + q, 5 * k + q + 1, 4 * k + q + 1], 1)]
            for l in (0, 1):
                b0, b1 = l * 2 * k, (l + 1) * 2 * k; F += [np.stack([b0 + q, b1 + q, b1 + q + 1, b0 + q + 1], 1), np.stack([b0 + k + q, b0 + k + q + 1, b1 + k + q + 1, b1 + k + q], 1), np.array([[b0, b0 + k, b1 + k, b1]]), np.array([[b0 + sub, b1 + sub, b1 + k + sub, b0 + k + sub]])]
            b.mesh(V, np.concatenate(F), m)


def hull_text(b, txt, x, a, size, r, m, th=.03):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.resolution_u = 3
    try: cu.font = bpy.data.fonts.load('C:/Windows/Fonts/msjhbd.ttc', check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me)
    for k in np.arange(-size, size * 1.5, .5): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, k, 0), plane_no=(0, 1, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); V = np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); bpy.data.objects.remove(o)
    A = np.radians(a) + V[:, 1] / r; b.mesh(np.stack([x + V[:, 0], (r + th) * np.sin(A), (r + th) * np.cos(A)], 1), F, m)


# ============================================================= 脊柱、對接環
S.spine(-12, 12); S.collar(-12, ex=(-34, 0, 0), t=(0, .5)); S.collar(12, ex=(34, 0, 0), t=(0, .5))

# ============================================================= 1. 外層裝甲 (ext)：鼓身 + 兩側斜肩
PROF = [(-11.4, 10.6), (-10.9, 13.2), (-7.6, 19.1), (7.6, 19.1), (10.9, 13.2), (11.4, 10.6)]
GUN = [(-88, -5.4), (-32, 5.4), (30, -5.4), (90, 5.4), (150, -5.4), (210, 5.4)]
for nm, A, c in SIDES:
    b = Builder(); b.cyl_uv = 19.; E = dict(ex=(0, 0, 50) if c else tuple(dk * 38), t=(0, .4), cut=c, ext=True); k = (A[1] - A[0]) / 360
    b.shell(PROF, .35, A, 120, 'hull_dark')
    M1 = ('M03_cer', 'M03_cer', 'M03_grey', 'M03_cer', 'M03_grey')
    # 鼓身：兩道厚裝甲帶 + 中央裝備溝
    for x0, x1, sd in ((-7.5, -1.15, 1), (1.15, 7.5, 2)): cone_panels(b, (x0, 19.15), (x1, 19.15), A, 3, int(36 * k), .12, .62, .18, M1, .02, sd + 10 * c, .1, True)
    for x0, x1, sd in ((-7.2, -1.5, 3), (1.5, 7.2, 4)): cone_panels(b, (x0, 19.72), (x1, 19.72), A, 2, int(18 * k), 1.0, .22, .2, ('M03_grey', 'M03_gra', 'M03_cer'), .45, sd + 10 * c, .07)
    # 斜肩
    for sg in (-1, 1):
        P, Q_ = [(-10.95, 13.3), (-7.7, 19.15)], [(7.7, 19.15), (10.95, 13.3)]; p, q = P if sg < 0 else Q_
        cone_panels(b, p, q, A, 3, int(30 * k), .14, .5, .2, M1, .03, 7 + sg + 10 * c, .09, True); p, q = ((-11.45, 10.7), (-10.98, 13.1)) if sg < 0 else ((10.98, 13.1), (11.45, 10.7)); cone_panels(b, p, q, A, 1, int(24 * k), .16, .3, .2, ('M03_grey', 'M03_gra'), .1, 17 + sg, .06)
        b.torus(19.35, .16, 7.62 * sg, A, 120, 6, 'M03_gra'); b.torus(13.25, .2, 11.05 * sg, A, 100, 8, 'accent')
        for a in np.arange(A[0] + 6, A[1], 12.):       # 肩部加強肋
            p0, p1 = polar(a, 13.5, 11.1 * sg)[:3, 3], polar(a, 19.6, 7.9 * sg)[:3, 3]; b.beam(p0, p1, .32, .42, 'M03_gra', .05)
            with b.at(face(a, 12., 11.55 * sg, sg)): b.box((.9, .5, .3), mat='M03_grey', bevel=.06); b.cyl(.1, -.55, .55, 8, 'steel')
    # 中央裝備溝：觀察窗、環管、貨梯門
    b.tube(18.95, 18.7, -1.05, 1.05, A, 120, 'shipwin'); b.torus(19.15, .15, -.78, A, 120, 8, 'copper'); b.torus(19.15, .15, .78, A, 120, 8, 'M03_cer'); aa = np.arange(A[0] + 5, A[1], 10.); b.boxes(polar(aa, 18.9, 0), (2.2, .4, .8), 'M03_gra'); b.boxes(polar(aa + 5, 18.9, 0)[:-1], (.5, 1.1, .5), 'M03_grey')
    for A2 in (((-110, -82), (-69, 10)) if c else (A,)): b.greeble(19.75, -7.3, 7.3, A2, int(300 * (A2[1] - A2[0]) / 360), (.15, .6), (.08, .3), ('M03_gra', 'M03_grey'), 5 + c); b.greeble(19.0, -1, 1, A, int(120 * k), (.12, .4), (.1, .4), ('tech', 'tech_dark'), 8 + c)
    # 氣閘
    for a, x in ((-60, 4.6), (-60, -4.6), (60, 0), (130, 4.6), (190, -4.6)):
        if A[0] < a < A[1]:
            with b.at(polar(a, 19.75, x)): b.box((2., 2., .4), (0, 0, .1), 'M03_gra', .1); ring(b, .78, .55, .2, .5, 'accent', bevel=.06); vcyl(b, .55, .1, .36, (0, 0), 'M03_grey', 24); b.box((.06, .9, .06), (0, 0, .36), 'M03_gra'); [b.box((.2, .2, .12), (x_ * .82, y_ * .82, .3), 'light_warm') for x_ in (-1, 1) for y_ in (-1, 1)]
    if c: b.tube(20.02, 19.2, -7.2, -1.6, (-60.4, -45.2) if False else (-81, -70), 160, 'M03_cer', .05); hull_text(b, '指揮核心', -7.05, -78.2, 1.32, 20.02, 'M03_gra'); b.tube(20.02, 19.2, 1.7, 7.2, (-81, -70), 160, 'M03_cer', .05); hull_text(b, 'M03 COMMAND', 1.95, -77.2, .72, 20.02, 'M03_gra')
    S.add(b, 'armor_' + nm, 'armor', **E)
    # 通訊與防護設備 (外露)：相位陣列、短桅、除塵雷射砲塔
    b = Builder(); E2 = {**E, 'ex': (0, 0, 59) if c else tuple(dk * 46)}
    for a, x in GUN:
        if not A[0] < a < A[1]: continue
        with b.at(polar(a, 19.75, x)):
            vcyl(b, .95, 0, .3, (0, 0), 'M03_gra', 28, .08); vcyl(b, .72, .3, .62, (0, 0), 'M03_cer', 24, .1)
            with b.at(R('z', 25), T(0, 0, .72), R('y', -18)): b.box((1.0, .9, .46), mat='M03_cer', bevel=.12); [b.cyl(.09, .3, 1.7, 10, 'steel') if False else None]; [(b.rod((.4, y, 0), (1.75, y, 0), .085, 10, 'M03_gra'), b.rod((1.6, y, 0), (1.8, y, 0), .12, 10, 'accent')) for y in (-.24, .24)]
    for a, x, w in ((-100, 4.6, 11), (-15, -4.6, 11), (75, -4.6, 12), (110, 4.6, 12), (170, 4.6, 12), (232, -4.6, 11)):
        if not A[0] + w / 2 < a < A[1] - w / 2: continue
        b.tube(20.25, 19.6, x - 2., x + 2., (a - w / 2, a + w / 2), 160, 'M03_gra', .08); cone_panels(b, (x - 1.85, 20.25), (x + 1.85, 20.25), (a - w / 2 + .4, a + w / 2 - .4), 8, 8, .06, .07, 0, ('M03_boron',), 0, 1, .015)
    for a, sg in ((-70, 1), (-20, -1), (45, 1), (100, -1), (155, 1), (205, -1), (240, 1)):
        if not A[0] < a < A[1]: continue
        p0 = polar(a, 16.6, 9.6 * sg)[:3, 3]; p1 = polar(a, 18.9, 11.2 * sg)[:3, 3]; b.rod(p0, p1, .09, 8, 'steel', r2=.05); b.sphere(.13, p1, 10, 'accent'); mid = p0 + (p1 - p0) * .72; b.torus(.01, .01, 0, tube=3, seg=3) if False else None
        with b.at(S.frame(mid, p1)[0], UPX): b.cyl(.34, -.05, .05, 18, 'M03_cer', .02); b.cyl(.24, .3, .38, 16, 'M03_cer', .02)
    S.add(b, 'comms_' + nm, 'comms', **E2)

# ============================================================= 2. 屏蔽層 (鎢 + 硼)  3. 緩衝結構  4. 壓力殼
IN1 = [(-10.5, 10.6), (-10.1, 12.8), (-7.0, 18.35), (7.0, 18.35), (10.1, 12.8), (10.5, 10.6)]
IN3 = [(-9.9, 10.6), (-9.6, 12.3), (-6.7, 16.95), (6.7, 16.95), (9.6, 12.3), (9.9, 10.6)]
for nm, A, c in SIDES:
    k = (A[1] - A[0]) / 360; b = Builder(); b.shell(IN1, .28, A, 120, 'M03_tung')
    cone_panels(b, (-7, 18.36), (7, 18.36), A, 6, int(48 * k), .09, .13, 0, ('M03_boron',), 0, 1, .03); cone_panels(b, (-10.05, 12.95), (-7.1, 18.3), A, 3, int(36 * k), .09, .13, 0, ('M03_boron',), 0, 2, .03); cone_panels(b, (7.1, 18.3), (10.05, 12.95), A, 3, int(36 * k), .09, .13, 0, ('M03_boron',), 0, 3, .03)
    for x in (-4.7, 0, 4.7): b.torus(18.55, .1, x, A, 120, 6, 'copper')
    S.add(b, 'shield_' + nm, 'shield', ex=(0, 0, 41) if c else tuple(dk * 28), t=(.1, .5), cut=c)
    b = Builder()
    for x in (-6.6, -3.3, 0, 3.3, 6.6): b.tube(18.02, 17.86, x - .14, x + .14, A, 120, 'frame'); b.tube(17.14, 17., x - .14, x + .14, A, 120, 'frame')
    S.add(b, 'buffer_' + nm, 'buffer', ex=(0, 0, 32.5) if c else tuple(dk * 19), t=(.18, .6), cut=c)
    d = Builder()                 # 減振支柱：油壓筒 + 交叉彈簧桿
    with d.at(UPX): d.cyl(.13, 0, .5, 12, 'accent_blue', .02); d.cyl(.075, .45, .88, 10, 'steel'); d.cyl(.19, -.02, .07, 12, 'frame'); d.cyl(.19, .8, .88, 12, 'frame')
    for s_ in (-1, 1): d.rod((s_ * .85, 0, .03), (0, 0, .84), .045, 6, 'accent'); d.rod((0, s_ * .85, .03), (0, 0, .84), .045, 6, 'frame')
    aa, xx = np.meshgrid(np.arange(A[0] + 3, A[1], 6.), (-5, -1.65, 1.65, 5)); S.inst(d, polar(aa.ravel(), 17.05, xx.ravel()), 'buffer_dev_' + nm, 'buffer', ex=(0, 0, 32.5) if c else tuple(dk * 19), t=(.18, .6), cut=c)
    b = Builder(); b.shell(IN3, .22, A, 120, 'M03_hull', 'hull_dark')
    for x in np.arange(-6, 6.1, 1.5): b.tube(17.02, 16.9, x - .07, x + .07, A, 120, 'frame')
    aa = np.arange(A[0] + 5, A[1], 10.); b.boxes(polar(aa, 16.92, 0), (13.4, .12, .1), 'frame')
    S.add(b, 'hull_' + nm, 'hull', ex=(0, 0, 24) if c else tuple(dk * 10), t=(.26, .68), cut=c, spin=1)

# ============================================================= 5. 同心甲板 r 10.5 → 16.5 (外=下)
FL = [16.5, 15.35, 14.2, 13.05, 11.9, 10.62]           # 每層地板半徑
XE = [6.45, 7.05, 7.7, 8.4, 9.0, 9.3]
def deck_ex(c): return dict(ex=(0, 0, 14) if c else (0, 0, 0), t=(.35, .8), cut=c, spin=1)
for nm, A, c in SIDES:
    b = Builder()
    for i, (r, xe) in enumerate(zip(FL, XE)): b.tube(r, r - .1, -xe, xe, A, 120, 'M03_deck'); b.tube(r + .06, r, -xe, xe, A, 120, 'frame_dark') if i else None
    for i in range(5):              # 端牆窗帶
        for sg in (-1, 1): r0, r1 = FL[i], FL[i + 1]; b.tube(r0 - .1, r1 + .06, *sorted((sg * XE[i], sg * (XE[i] - .12))), A, 120, 'shipwin'); b.tube(r1 + .05, r1 - .02, *sorted((sg * XE[i], sg * (XE[i + 1]))), A, 120, 'M03_deck')
    for x in np.arange(-6, 6.1, 3): b.tube(16.68, 16.5, x - .08, x + .08, A, 120, 'frame')
    S.add(b, 'decks_' + nm, 'decks', **deck_ex(c))

# ---- 切面房間：a=10 與 a=250 兩個剖面
TREE = Builder(); lz(TREE, [(.02, .06), (.34, .36), (.66, .3), (.95, 0)], 7, 'M03_leaf', sharp=None)
tr_m = []; b = Builder(); q3 = np.random.default_rng(12)
def room(side, lev, x0, x1, kind):
    a = KK[0] if side > 0 else KK[1]; r = FL[lev] - .1; h = FL[lev] - FL[lev + 1] - .17; w = x1 - x0; dp = 1.15; xc = (x0 + x1) / 2; M = polar(a, r, xc, True) @ (Sc(1, -1, 1) if side > 0 else np.eye(4))         # 局部 +Y = 往內深處、+Z = 往軸心
    with b.at(M):
        wall = {'office': 'paint_white', 'park': 'paint_blue', 'mech': 'tech_dark', 'store': 'paint_grey', 'resid': 'fabric_warm', 'hall': 'navy', 'server': 'paint_dark', 'med': 'paint_white', 'mess': 'wood', 'school': 'teal'}[kind]
        b.box((w, .05, h), (0, dp, 0), wall, base=True); b.box((.06, dp, h), (-w / 2, dp / 2, 0), 'M03_deck', base=True); b.box((w - .1, .05, .04), (0, .3, h - .05), 'M03_amber' if kind in ('resid', 'mess', 'park', 'hall') else 'M03_cool', base=True)
        fl = lambda m, z=.02: b.box((w - .06, dp, z), (0, dp / 2, 0), m, base=True)
        if kind in ('office', 'resid', 'school', 'med'):
            n = max(1, int(w / .62)); mt = {'office': 'facade_b', 'resid': 'facade_c', 'school': 'facade_a', 'med': 'facade_a'}[kind]; fl('M03_pave')
            for i in range(n):
                bw = w / n - .14; xx = -w / 2 + w / n * (i + .5); hh = h * q3.uniform(.45, .82); b.box((bw, .5, hh), (xx, .62, 0), mt, base=True); b.box((bw * .7, .3, .05), (xx, .66, hh), 'tech', base=True)
                if q3.random() < .6: b.box((bw * .75, .3, hh * .5), (xx, .3, 0), mt, base=True); b.box((bw * .75, .3, .015), (xx, .3, hh * .5), 'leafy', base=True)
            [tr_m.append(M @ T(x, q3.uniform(.05, .2), .02) @ R('z', q3.uniform(0, 360)) @ Sc(q3.uniform(.12, .2))) for x in np.arange(-w / 2 + .15, w / 2 - .1, .24)]
        elif kind == 'park':
            fl('M03_lawn', .05); b.box((w * .5, .35, .02), (w * .1, .5, .05), 'M03_pool', base=True); b.pipe([(-w / 2 + .1, .12, .06), (-w * .2, .2, .06), (w * .1, .14, .06), (w / 2 - .1, .24, .06)], .03, 5, 'M03_pave'); [tr_m.append(M @ T(q3.uniform(-w / 2 + .15, w / 2 - .15), q3.uniform(.1, dp - .15), .04) @ R('z', q3.uniform(0, 360)) @ Sc(q3.uniform(.25, .55))) for _ in range(int(w * 11))]
        elif kind == 'mech':
            fl('tech_dark'); n = max(1, int(w / .55))
            for i in range(n):
                xx = -w / 2 + w / n * (i + .5); vcyl(b, .19, .05, h * .62, (xx, .6), ('steel', 'paint_white', 'copper')[i % 3], 14, .05); vcyl(b, .2, h * .3, h * .36, (xx, .6), 'accent', 14); b.box((.24, .24, .2), (xx, .22, 0), ('accent_blue', 'accent', 'tech')[i % 3], .03, True)
            for zz, m in ((.72, 'copper'), (.82, 'steel'), (.9, 'accent_blue')): b.rod((-w / 2, .5, h * zz), (w / 2, .5, h * zz), .035, 7, m)
        elif kind == 'store':
            fl('concrete_dark')
            for i, xx in enumerate(np.arange(-w / 2 + .16, w / 2 - .1, .2)): [b.box((.17, .42, .13), (xx, y, .02 + j * .14), ('accent', 'paint_blue', 'paint_grey', 'paint_green', 'paint_yellow')[int(q3.integers(5))], base=True) for y in (.3, .8) for j in range(int(q3.integers(2, 6)))]
            b.box((w - .1, .06, .06), (0, .1, h - .16), 'caution'); b.box((.16, .3, .12), (q3.uniform(-w / 4, w / 4), .16, h - .28), 'accent')
        elif kind == 'hall':
            fl('wood'); b.box((w * .7, .03, h * .55), (0, dp - .06, h * .28), 'screen', base=True); [b.box((w * .75, .1, .05 + .05 * i), (0, .75 - .17 * i, .02), 'wine', base=True) for i in range(4)]; [vcyl(b, .04, 0, h, (s * w * .44, .2), 'brass', 8) for s in (-1, 1)]
        elif kind == 'server':
            fl('tech_dark'); [b.box((.2, .7, h * .8), (xx, .62, .02), 'data', base=True) for xx in np.arange(-w / 2 + .22, w / 2 - .1, .34)]; b.box((w - .1, .5, .05), (0, .6, h * .9), 'steel')
        elif kind == 'mess':
            fl('wood'); [(vcyl(b, .075, .06, .08, (xx, y), 'paint_white', 10), vcyl(b, .015, 0, .07, (xx, y), 'frame', 6), [b.box((.03, .03, .035), (xx + .11 * u, y + .11 * v, 0), 'accent', base=True) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))]) for xx in np.arange(-w / 2 + .25, w / 2 - .15, .36) for y in (.25, .6)]; b.box((w * .8, .14, .14), (0, 1.0, 0), 'steel', base=True); b.box((w * .8, .02, .25), (0, dp - .05, .3), 'screen', base=True)
LAY = [['mech', 'store', 'mech', 'server', 'store', 'mech', 'mech', 'store'], ['office', 'med', 'hall', 'office', 'mech', 'mess', 'office'], ['resid', 'park', 'resid', 'school', 'office', 'park', 'resid', 'resid'], ['office', 'server', 'hall', 'park', 'office', 'med', 'server', 'office'], ['park', 'resid', 'mess', 'office', 'hall', 'resid', 'school', 'park', 'resid']]
for side in (1, -1):
    for lev in range(5):
        kinds = LAY[lev] if side > 0 else LAY[lev][::-1][2:] + LAY[lev][::-1][:2]; wd = q3.uniform(.7, 1.4, len(kinds)); wd = np.cumsum(np.r_[0, wd / wd.sum()]) * 2 * (XE[lev] - .15) - XE[lev] + .15
        for i, kd in enumerate(kinds): room(side, lev, wd[i], wd[i + 1], kd)
S.add(b, 'rooms', 'decks', ex=(0, 0, 0), t=(.35, .8), spin=1)

# ============================================================= 6. 中庭地面 (r=10.52)：廣場、草地、水景、行政大樓
G = 10.52; b = Builder(); q4 = np.random.default_rng(8)
patch(b, -9.2, 9.2, 10, 250, G, 'M03_pave', .02)
RES = [(5.6, 52, 3.0), (-6.4, 80, 2.9), (-6.6, 132, 2.7), (-1., 160, 1.9), (6.3, 212, 2.2), (-7.2, 212, 2.2)]       # 主要設施佔地 (x, a, 半徑)
def clear(x, a, m=0.): return all(math.hypot(x - q[0], rad(a - q[1]) * G) > q[2] + m for q in RES)
BL = {k: [] for k in 'abc'}
aw = 9.
for a0 in np.arange(12, 241, aw):
    for x0, x1 in ((-9, -6.2), (-6.0, -2.3), (.0, 2.1), (2.3, 5.8), (6.0, 9.)):
        xc = (x0 + x1) / 2; ac = a0 + aw / 2
        if not clear(xc, ac, -.4): continue
        t = q4.random(); a1 = a0 + aw - 1.1
        if t < .42 or a0 > 226: patch(b, x0, x1, a0, a1, G - .02, 'M03_lawn', .03); tr_m += [polar(q4.uniform(a0 + .6, a1 - .6), G - .05, q4.uniform(x0 + .1, x1 - .1), True) @ Sc(q4.uniform(.28, .55)) for _ in range(12)]
        elif t < .52: patch(b, x0, x1, a0, a1, G - .02, 'M03_deck', .05); patch(b, x0 + .15, x1 - .15, a0 + .9, a1 - .9, G - .06, 'M03_pool', .02); tr_m += [polar(v, G - .07, x, True) @ Sc(.26) for v in np.arange(a0 + .5, a1, 1.5) for x in (x0 + .08, x1 - .08)]
        else:
            patch(b, x0, x1, a0, a1, G - .02, 'M03_deck', .02)
            for x in np.arange(x0 + .45, x1 - .3, .85):
                for a in (a0 + 2.0, a0 + 5.8): BL['abc'[int(q4.integers(3))]].append(polar(a, G - .03, x, True) @ R('z', 90 * q4.integers(4)) @ Sc(1, 1, q4.uniform(.6, 1.5) * (1.5 if q4.random() < .12 else 1)))
            tr_m += [polar(v, G - .03, x, True) @ Sc(.24) for v in np.arange(a0 + .3, a1, 1.7) for x in (x0 + .04, x1 - .04)]
patch(b, -9.2, 9.2, 10, 10.4, G - .02, 'M03_deck', .12); patch(b, -9.2, 9.2, 249.6, 250, G - .02, 'M03_deck', .12); tr_m += [polar(247.6, G - .03, x, True) @ Sc(.3) for x in np.arange(-8.9, 9, .7)]
S.add(b, 'plaza', 'decks', ex=(0, 0, 0), t=(.35, .8), spin=1)
for key, (mt, w, d, h) in zip('abc', (('facade_b', .55, .5, .9), ('facade_a', .6, .42, .65), ('facade_c', .5, .5, .5))):
    p = Builder(); p.box((w, d, h), mat=mt, base=True); p.box((w + .04, d + .04, .03), (0, 0, h), 'paint_white', base=True); p.box((w * .6, d * .6, h * .25), (0, 0, h + .03), mt, base=True); p.box((w * .4, d * .3, .05), (0, 0, h * 1.25 + .03), 'tech', base=True); p.box((w + .16, d + .14, h * .2), mat=mt, base=True)
    S.inst(p, np.array(BL[key]), 'office_' + key, 'decks', ex=(0, 0, 0), t=(.35, .8), spin=1)
S.inst(TREE, np.array(tr_m), 'trees', 'decks', ex=(0, 0, 0), t=(.35, .8), spin=1)

# ============================================================= 7. 議會廳：露天圓形會場
b = Builder()
with b.at(polar(52, G - .02, 5.6, True)):
    ring(b, 3.0, 0, 0, .06, 'M03_pave', seg=64); prof = []
    for i in range(9):
        r = .95 + i * .19; z = .08 + i * .11; ring(b, r + .19, r, 0, z, 'paint_white' if i % 3 == 2 else 'plastic_cream', (0, 360), 64)
        n = int(TAU * r * .72 / .085)
        for k, q in enumerate(np.linspace(-128, 128, n)):
            if min(abs(q - v) for v in (-90, -45, 0, 45, 90)) * rad(1) * r < .06: continue
            with b.at(R('z', 90 - q + 90 - 90)): b.box((.06, .05, .055), (r + .12, 0, z), 'wine' if i % 3 else 'navy', base=True); b.box((.02, .07, .035), (r + .04, 0, z), 'wood', base=True)
        for v in (-90, -45, 0, 45, 90):
            with b.at(R('z', 90 - v)): b.box((.19, .07, .012), (r + .095, 0, z), 'brass', base=True)
    ring(b, 2.85, 2.68, 0, 1.5, 'paint_white', seg=64, bevel=.03); ring(b, 2.95, 2.5, 1.6, 1.68, 'paint_white', (0, 360), 64, .03); ring(b, 2.56, 2.5, 1.54, 1.6, 'M03_amber', seg=64)
    for a in range(0, 360, 15): p = (2.92 * math.cos(rad(a)), 2.92 * math.sin(rad(a))); vcyl(b, .045, 0, 1.62, p, 'brass', 8)
    vcyl(b, .62, .06, .16, (0, 0), 'wood', 32, .03); vcyl(b, .3, .16, .26, (0, 0), 'brass', 24, .02); ring(b, .92, .85, .06, .2, 'brass', seg=48); b.box((1.9, .06, 1.1), (0, 0, 0), 'screen') if False else None
    with b.at(R('z', 180)): ring(b, 2.62, 2.56, .95, 1.5, 'screen', (-42, 42), 64)
S.add(b, 'council', 'council', ex=(13, 6, 11), t=(.5, 1), spin=1)

# ============================================================= 8. 緊急避難區：裝甲穹頂
b = Builder()
with b.at(polar(80, G - .02, -6.4, True)):
    b.box((5.2, 4.8, .1), mat='concrete_dark', base=True, bevel=.04)
    for i, x in enumerate((-1.55, 0, 1.55)):
        for y in (-1.15, 1.15):
            with b.at(T(x, y, .1)):
                lz(b, [(0, .72), (.28, .72), (.5, .62), (.66, .4), (.72, 0)], 28, 'hull_dark'); lz(b, [(.06, .735), (.16, .735)], 28, 'caution'); lz(b, [(.7, .2), (.8, .2), (.8, 0)], 14, 'accent'); [b.box((.12, .18, .5), (.66 * math.cos(q), .66 * math.sin(q), 0), 'hull_grey', .03, True) for q in np.arange(0, TAU, TAU / 8)]
                b.box((.3, .3, .3), (0, -.72 if y < 0 else .72, 0), 'hull_grey', .04, True); b.box((.18, .32, .2), (0, -.72 if y < 0 else .72, .02), 'light_green', base=True)
    b.box((4.8, .5, .03), (0, 0, .1), 'paint_white', base=True); [b.box((.3, .06, .005), (x, 0, .13), 'accent', base=True) for x in np.arange(-2, 2.1, .6)]
S.add(b, 'shelter', 'shelter', ex=(-9, 11, 9), t=(.5, 1), spin=1)

# ============================================================= 9. 生命維持：空氣再生、水處理
b = Builder()
with b.at(polar(132, G - .02, -6.6, True)):
    b.box((5., 4.6, .1), mat='concrete_dark', base=True, bevel=.04)
    for x in (-1.8, -.9, 0): vcyl(b, .36, .1, 1.5, (x, 1.5), 'paint_white', 22, .1); vcyl(b, .37, 1.05, 1.15, (x, 1.5), 'accent_blue', 22); vcyl(b, .1, 1.5, 1.75, (x, 1.5), 'steel', 10)
    b.pipe([(-1.8, 1.5, 1.7), (0, 1.5, 1.7), (1.2, 1.5, 1.7), (1.2, 1.5, .4)], .07, 8, 'copper', bend=.2)
    for x in (-1.6, -.4):          # 除碳塔風扇
        with b.at(T(x, -1.1, .1)): b.box((1., 1., .9), mat='paint_white', base=True, bevel=.06); ring(b, .42, .36, .9, 1.02, 'frame', seg=28); [b.box((.74, .1, .02), (0, 0, .95), 'frame_dark') if q == 0 else b.box((.1, .74, .02), (0, 0, .95), 'frame_dark') for q in (0, 1)]; [b.box((.8, .02, .06), (0, -.51, .15 + j * .13), 'tech_dark', base=True) for j in range(5)]
    for y in (-1.5, -.5, .5): b.sphere(.42, (1.5, y, .62), 20, 'steel'); ring(b, .3, .25, .1, .4, 'frame', seg=16, p=(1.5, y))
    b.pipe([(1.5, -1.5, 1.08), (1.5, .5, 1.08), (1.5, 1.1, 1.08), (.2, 1.1, 1.08)], .06, 8, 'accent_blue', bend=.15); b.box((1.4, .7, .5), (-1.0, .25, .1), 'paint_green', .05, True); [vcyl(b, .1, .6, .7, (-1.45 + i * .3, .25), 'leafy2', 10) for i in range(4)]
S.add(b, 'life', 'life', ex=(-9, 15, -5), t=(.5, 1), spin=1)

# ============================================================= 10. 交通轉運：環形電車、輻條電梯、車站
def lift(b, a, x): 
    for dx in (-.32, .32): p0, p1 = polar(a, 3.5, x + dx)[:3, 3], polar(a, G, x + dx)[:3, 3]; b.rod(p0, p1, .2, 12, 'paint_white'); 
    for r in np.arange(4.4, 10.3, 1.): b.boxes(polar(np.array([a]), r, x), (1.2, .56, .1), 'frame')
    for r, dx in ((6.1, -.32), (8.4, .32)): b.boxes(polar(np.array([a]), r, x + dx), (.46, .46, .5), 'accent')
    b.boxes(polar(np.array([a]), 3.4, x), (1.4, 1.1, .5), 'paint_grey')
    with b.at(polar(a, G - .02, x, True)): b.box((1.5, 1.2, .3), mat='paint_white', base=True, bevel=.05); b.box((1.52, 1.0, .12), (0, 0, .1), 'M03_amber', base=True)
for nm, A, c in SIDES:
    b = Builder(); E = dict(ex=(0, 0, 14) if c else (0, 0, 0), t=(.35, .8), cut=c, spin=1); x = -1.15
    for dx in (-.16, .16): b.tube(G - .36, G - .44, x + dx - .05, x + dx + .05, A, 120, 'steel')
    b.tube(G - .3, G - .36, x - .3, x + .3, A, 120, 'paint_white'); aa = np.arange(A[0] + 3, A[1], 6.); b.boxes(polar(aa, G, x, True), (.12, .12, .34), 'paint_grey')
    if not c:
        for a in (42, 128, 238): lift(b, a, x + 1.0 if a == 128 else x)
        with b.at(polar(160, G - .02, -1.15, True)):
            b.box((2.6, 3., .06), mat='M03_pave', base=True); b.box((.5, 2.6, .36), (.66, 0, 0), 'paint_white', base=True); b.box((.5, 2.6, .36), (-.66, 0, 0), 'paint_white', base=True)
            for i in range(7):
                yy = -1.2 + i * .4; b.pipe([(-1.1, yy, 0), (-1.0, yy, .75), (0, yy, 1.05), (1.0, yy, .75), (1.1, yy, 0)], .04, 6, 'paint_white', bend=.3)
            for s_ in (-1, 1): V = [(s_ * 1.0, -1.3, .75), (s_ * 1.0, 1.3, .75), (0, 1.3, 1.05), (0, -1.3, 1.05)]; b.mesh(V, np.array([[0, 1, 2, 3]]), 'glass'); b.box((.05, 2.5, .04), (s_ * .5, 0, .72), 'M03_amber')
    S.add(b, 'transit_' + nm, 'transit', **E)
car = Builder(); car.box((.3, .95, .24), mat='paint_white', base=True, bevel=.05); car.box((.31, .8, .08), (0, 0, .1), 'glass_dark', base=True); car.box((.3, .9, .03), (0, 0, .03), 'accent', base=True)
aa = np.concatenate([a0 + np.arange(4) * 5.5 for a0 in (20, 66, 102, 151, 196)]); S.inst(car, polar(aa, G - .45, -1.15, True), 'tram', 'transit', ex=(0, 0, 0), t=(.35, .8), spin=1)

# ============================================================= 11. 資料核心：環繞脊柱的伺服器葉片
bl = Builder(); bl.box((5.6, .34, 3.5), (0, 0, 0), 'data', base=True); [bl.box((.12, .44, 3.6), (x, 0, -.02), 'frame_dark', base=True) for x in (-2.8, -1.4, 0, 1.4, 2.8)]; bl.box((5.8, .42, .14), (0, 0, 3.48), 'frame_white', base=True); bl.box((5.8, .42, .12), (0, 0, -.06), 'frame_white', base=True); bl.box((5.4, .07, .05), (0, 0, 3.62), 'M03_blueglow', base=True); [bl.rod((-2.75, s_ * .24, z), (2.75, s_ * .24, z), .035, 6, 'copper') for s_ in (-1, 1) for z in (.5, 1.75, 3.)]
for nm, A, c in SIDES:
    E = dict(ex=(0, -2, 24) if c else (0, 0, 0), t=(.55, .95), cut=c); aa = np.arange(A[0] + 6, A[1], 12.); S.inst(bl, polar(aa, 4.55, -1.6 + 3.0, False) @ np.eye(4), 'datacore_' + nm, 'datacore', **E)
    b = Builder()
    for x in (-1.45, 1.4, 4.25): b.tube(4.5, 3.75, x - .12, x + .12, A, 72, 'frame_white', .03); b.tube(8.35, 8.2, x - .1, x + .1, A, 96, 'frame_white')
    b.torus(8.42, .07, -.02, A, 96, 6, 'copper'); b.torus(8.42, .07, 2.82, A, 96, 6, 'accent_blue'); S.add(b, 'datarack_' + nm, 'datacore', **E)

# ============================================================= 12. AI 中樞：脊柱上的環形運算核心 + 光纖
b = Builder(); x = -3.6; b.cyl_uv = 5.4
for i in range(24):
    a = i * 15 + 2.5; b.torus(5.4, .42, x, (a + 1.1, a + 13.9), 6, 18, 'M03_cer')
b.torus(5.4, .33, x, seg=96, tube=14, mat='paint_dark')
for i in range(12):
    a = i * 30 + 10
    with b.at(R('x', a)):
        b.box((1.05, .62, 1.05), (x, 0, 4.88), 'M03_gra', .12, True); [b.box((.04, .34, .1), (x + .53 * s_, 0, 5.12 + .2 * k), 'M03_blueglow', base=True) for s_ in (-1, 1) for k in range(3)]; b.box((.5, .36, .14), (x, 0, 5.9), 'accent' if i % 3 == 0 else 'M03_grey', .04, True)
        for s_ in (-1, 1): b.rod((x + .3 * s_, 0, 3.5), (x + .12 * s_, 0, 4.95), .075, 8, 'steel'); b.box((.3, .3, .2), (x + .3 * s_, 0, 3.5), 'M03_gra', .04, True)
        b.rod((x, .1, 4.2), (x, 2.05, 4.35), .035, 6, 'copper')
    if 10 < a < 250:
        with b.at(R('x', a)): [b.pipe([(x + .5, v, 5.3 + v), (x + 1.3, v, 5.3 + v), (x + 2.35, v, 6.1 + v)], .035, 6, m, bend=.4) for v, m in ((-.16, 'copper'), (0, 'accent_blue'), (.16, 'copper'))]
for dx in (-.62, .62): b.torus(5.02, .035, x + dx, seg=72, tube=6, mat='M03_blueglow'); b.torus(4.35, .06, x + dx * .55, seg=60, tube=8, mat='steel')
S.add(b, 'ai', 'ai', ex=(-7, -9, 5), t=(.6, 1))

# ============================================================= 13. 艦橋球艙 (x=6.3, a=212)
def strut(b, ctr, R_, a, x):
    """球艙塔架：由中庭地面撐起，上端接脊柱"""
    n = ctr / np.linalg.norm(ctr); base = np.array([x, *(n[1:] / np.linalg.norm(n[1:]) * G)])
BA, BX, BR_ = 212, 6.3, 7.0; bc = polar(BA, BR_, BX)[:3, 3]; bf = polar(BA, BR_, BX, True)
bs = Builder(); bq = Builder(); RS = 2.35
with bs.at(T(*bc)):
    bs.sphere(RS, seg=56, mat='paint_white', a=(10, 250), t=.16); bs.sphere(RS - .17, seg=56, mat='paint_grey', a=(10, 250), t=.04)
    for x in (-1.5, -.75, .75, 1.5): r = math.sqrt(RS ** 2 - x * x); bs.tube(r + .06, r - .1, x - .06, x + .06, (10, 250), 56, 'frame')
    bs.tube(RS + .03, RS - .1, -.34, .34, (10, 250), 56, 'shipwin'); 
with bq.at(T(*bc)):
    bq.sphere(RS, seg=56, mat='paint_white', a=(-110, 10), t=.16)
    for x in (-1.5, -.75, .75, 1.5): r = math.sqrt(RS ** 2 - x * x); bq.tube(r + .06, r - .1, x - .06, x + .06, (-110, 10), 56, 'frame')
    bq.tube(RS + .03, RS - .1, -.34, .34, (-110, 10), 56, 'shipwin')
bs2 = Builder(); q5 = np.random.default_rng(31); RI = RS - .22; HB = -.32                 # 內部：下=朝外 (沿 BA 方向)
def disc(z, m='M03_deck', hole=0., th=.05): r = math.sqrt(RI ** 2 - z * z); ring(bs2, r, hole, z - th, z, m, seg=56); return r
with bs2.at(bf):
    for k, z in enumerate((-1.95, -1.6, -1.27, -.95, HB, 1.12, 1.45, 1.78)):
        r = disc(z)
        if z in (HB,): continue
        zt = {-.95: .5}.get(z, .27); mt = ('data', 'facade_b', 'data', 'facade_a', 0, 'facade_b', 'facade_a', 'data')[k]; rr = min(r, math.sqrt(max(.1, RI ** 2 - (z + zt) ** 2))) - .32
        if rr > .3: ring(bs2, rr, 0, z, z + zt - .02, mt, seg=40); ring(bs2, rr + .06, rr - .04, z + zt - .03, z + zt, 'M03_amber' if k % 2 else 'M03_cool', seg=40); [bs2.box((.1, .05, .09), polar(0, 0)[:3, 3] + np.array([(rr + .16) * math.cos(q), (rr + .16) * math.sin(q), z]), ('accent_blue', 'paint_white', 'accent')[int(q5.integers(3))], base=True) for q in np.arange(0, TAU, .22 / max(rr, .4))]
    z = HB                       # 艦橋大廳：兩層樓高
    for i in range(4): ring(bs2, .8 + .3 * i, .56 + .3 * i, z, z + .05 + .06 * i, 'navy', (-150, 150), 48); [bs2.box((.13, .07, .09), ((.7 + .3 * i) * math.cos(q), (.7 + .3 * i) * math.sin(q), z + .05 + .06 * i), 'paint_white' if j_ % 4 else 'accent', base=True) for j_, q in enumerate(np.arange(rad(38), rad(323), .17 / (.7 + .3 * i)))]
    vcyl(bs2, .3, z, z + .1, (0, 0), 'paint_dark', 28, .02); ring(bs2, .31, .26, z + .1, z + .12, 'M03_blueglow', seg=28); bs2.sphere(.27, (0, 0, z + .52), 24, 'M03_holo'); ring(bs2, .42, .405, z + .5, z + .52, 'M03_blueglow', seg=32)
    r = math.sqrt(RI ** 2 - .8 ** 2) - .12; ring(bs2, r, r - .05, z + .35, z + 1.12, 'screen', (40, 230), 60); ring(bs2, r + .02, r - .09, z + 1.12, z + 1.17, 'paint_dark', (38, 232), 60); ring(bs2, r + .02, r - .09, z + .3, z + .35, 'paint_dark', (38, 232), 60); ring(bs2, 1.5, 1.42, 1.02, 1.06, 'M03_cool', seg=56); ring(bs2, .95, .9, 1.02, 1.06, 'M03_amber', seg=48)
    vcyl(bs2, .16, -2.1, 2.1, (0, 0), 'steel', 14) if False else None
with bs.at(bf):          # 塔架
    b0 = -(G - BR_)
    for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)): bs.beam((u * 1.5, v * 1.5, b0), (u * .95, v * .95, -1.75), .24, .24, 'frame_white', .04)
    for z, w in ((-3.0, 1.38), (-2.35, 1.15)): [bs.beam((u * w, -w, z), (u * w, w, z), .1, .1, 'frame') for u in (-1, 1)]; [bs.beam((-w, u * w, z), (w, u * w, z), .1, .1, 'frame') for u in (-1, 1)]
    vcyl(bs, .42, b0, -2.2, (0, 0), 'paint_white', 20); [ring(bs, .46, .4, z, z + .08, 'accent', seg=20) for z in (-3.2, -2.7)]; vcyl(bs, .34, 2.2, 3.7, (0, 0), 'paint_white', 18); ring(bs, .5, .32, 2.25, 2.4, 'accent', seg=20); vcyl(bs, .5, 3.4, 3.62, (0, 0), 'frame', 18); bs.box((3.6, 3.6, .1), (0, 0, b0), 'concrete_dark', .03, True)
S.add(bs, 'bridge_keep', 'bridge', ex=(9, -13, -10), t=(.55, 1), spin=1); S.add(bs2, 'bridge_in', 'bridge', ex=(9, -13, -10), t=(.55, 1), spin=1); S.add(bq, 'bridge_cap', 'bridge', ex=(9, -21, -4), t=(.55, 1), cut=True, spin=1)

# ============================================================= 14. 備援反應爐 (x=-7.2, a=212)
RA, RX, RRr = 212, -6.9, 7.0; rc = polar(RA, RRr, RX)[:3, 3]; rf = polar(RA, RRr, RX, True); RV = 2.05
b = Builder(); bc2 = Builder()
for bb, A in ((b, (10, 250)), (bc2, (-110, 10))):
    with bb.at(T(*rc)):
        bb.sphere(RV, seg=52, mat='steel', a=A, t=.14); bb.tube(RV + .12, RV - .12, -.2, .2, A, 52, 'accent'); [bb.tube(math.sqrt(RV ** 2 - x * x) + .06, math.sqrt(RV ** 2 - x * x) - .08, x - .07, x + .07, A, 52, 'frame') for x in (-1.2, 1.2)]
with b.at(T(*rc)):
    b.torus(1.0, .3, 0, seg=52, tube=16, mat='plasma'); b.torus(1.0, .13, 0, seg=52, tube=10, mat='plasma_core')
    for i in range(14):
        a = i * 360 / 14
        with b.at(R('x', a), T(0, 0, 1.0), R('y', 90), R('z', 0)): pass
        if 10 < (a % 360) < 250:
            with b.at(R('x', a), T(0, 0, 1.0), R('z', 90)): b.torus(.52, .075, 0, seg=20, tube=8, mat='copper')
    b.cyl(.26, -1.5, 1.5, 18, 'paint_white', .04); [b.cyl(.34, x - .05, x + .05, 18, 'accent_blue') for x in (-1.1, -.6, .6, 1.1)]
with b.at(rf):
    b0 = -(G - RRr); b.box((3.8, 3.6, .12), (0, 0, b0), 'concrete_dark', .03, True); [b.beam((u * 1.4, v * 1.4, b0), (u * .95, v * .95, -1.4), .22, .22, 'frame', .03) for u in (-1, 1) for v in (-1, 1)]; vcyl(b, .5, b0, -1.8, (0, 0), 'hull_grey', 20)
    for y in (-1.35, 1.35): b.box((1.1, .7, .8), (1.5 if y > 0 else -1.5, y, b0 + .1), 'paint_white', .06, True) ; b.pipe([(1.5 if y > 0 else -1.5, y, b0 + .8), (1.5 if y > 0 else -1.5, y, -1.6), (.8 if y > 0 else -.8, y * .5, -1.2)], .12, 10, 'copper', bend=.4)
    vcyl(b, .28, 1.9, 3.7, (0, 0), 'copper', 16); [ring(b, .36, .26, z, z + .1, 'frame', seg=16) for z in (2.2, 2.8, 3.4)]
S.add(b, 'reactor_keep', 'reactor', ex=(-13, -14, -10), t=(.55, 1), spin=1); S.add(bc2, 'reactor_cap', 'reactor', ex=(-13, -21, -4), t=(.55, 1), cut=True, spin=1)

# ============================================================= 燈光、標籤、視角
S.light((-6.5, -1.5, -1.8), '#ffe9cc', .9, 13); S.light((6.2, 5.6, 4.0), '#fff1dc', .8, 11); S.light((6.3, -5.6, -4.2), '#dfeaff', .8, 7); S.light((-4, 5.0, 4.0), '#fff1dc', .55, 13)
S.anchor('council', (5.6, 7.2, 5.6)); S.anchor('shelter', (-6.4, 9.4, 1.6)); S.anchor('life', (-6.6, 7., -6.3)); S.anchor('transit', (-1.1, 3.3, -9.2)); S.anchor('bridge', tuple(bc)); S.anchor('reactor', tuple(rc)); S.anchor('decks', (0, 2.6, 13.4)); S.anchor('datacore', (1.4, 6, 3))
S.view('hero', target=(0, 0, 0), dist=118, az=-60, el=18)
S.view('cut', target=(0, 0, -.5), dist=110, az=-68, el=22, cut=True)
S.view('ex', target=(0, 3, 19), dist=275, az=-60, el=14, explode=1)
S.view('in1', target=(6.2, -3.9, -5.6), dist=13, az=-68, el=22, cut=True)
S.view('in2', target=(1.5, -12.6, -4.6), dist=16, az=-82, el=50, cut=True)
S.view('in3', target=(-1.2, 0, -.8), dist=27, az=-70, el=24, cut=True)
S.view('in4', target=(-6.9, -3.7, -6), dist=15, az=-58, el=24, cut=True)
S.view('in5', target=(5.6, 8.0, 6.2), dist=10.5, az=-72, el=0, cut=True)
