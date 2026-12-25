"""M05 生態農業筒「穗野」。先跑過 M05_map.py 產生地圖貼圖與撒點 (M05_map.npz)。"""
import os, math
import numpy as np, bpy, bmesh
import shiplib as S
from shiplib import *

D = np.load(os.path.join(S.ROOT, 'blender', 'modules', 'M05_map.npz')); P = float(D['P']); rng = np.random.default_rng(5)
s2a = lambda s: np.asarray(s) / P * 360 - 110
SPIN = -1
CC, KK = (-110, 10), (10, 250)
SIDES = (('keep', KK, False), ('cut', CC, True))
d_keep = np.array([0, .766, -.643])

# ------------------------------------------------------------- 自訂材質
for k, a0 in enumerate((-110, 10, 130)): S.MATS[f'M05_land{k}'] = dict(color='#ffffff', rough=1, metal=0, tex=f'M05_land{k}', maps='cnr', tile=[54., 2 * math.pi * 29 / 3], off=[24 / 54., -a0 / 120.])
def mat(name, base, **kw): S.MATS['M05_' + name] = {**S.MATS[base], **kw}
FO = dict(tex='M05_foliage', maps='cnr', boost=1, tile=1.2)
for n_, c_, e_ in (('blossom', '#eab0aa', '#1c1010'), ('citrus', '#8fa03c', '#0c0e03'), ('olive', '#95a270', '#0c0d07'), ('leaf', '#739a43', '#0a0f04'), ('pine', '#4b7040', '#060a04'), ('autumn', '#c58c40', '#120b03')): mat(n_, 'leaf', **{**FO, 'color': c_, 'emissive': e_, 'estr': 1.})
mat('fall', 'water', color='#e6f4f6', rough=.7, metal=0, boost=2.2); mat('mist', 'glass', color='#ffffff', rough=1., opacity=.095, emissive='#fff4e0', estr=.35); mat('paddy', 'water', color='#7fb0a8', rough=.45, tile=3, boost=1.4); mat('cropy', 'crop_green', color='#8fb04a', tile=2); mat('cropd', 'crop_green', color='#5d8c3a', tile=2); mat('gold', 'crop_gold', color='#e0b64e', tile=2)
mat('cliff', 'leaf', **{**FO, 'color': '#b59c7a', 'tile': 7}); mat('scrub', 'leaf', **{**FO, 'color': '#6f8f45', 'tile': 5}); mat('stone', 'concrete', color='#d9c5a0', tile=1.2); mat('drain', 'hex_tile', color='#8a765c', tile=5); mat('clay', 'sand', color='#a87f56', tile=5); mat('tank', 'water', color='#3f8fae', rough=.5, tile=7, boost=1.3); mat('shell', 'hull_warm', color='#a99a80', tile=9); mat('warm', 'hull_warm', tile=12); mat('cream', 'hull_white', color='#e6dcc6', tile=14); mat('sun', 'sun_tube', emissive='#ffe2ae', estr=8); mat('glow', 'light_grow', estr=2.2)


# ------------------------------------------------------------- 材質整併：依物件名稱把相近材質併成一種，減少 draw call
import re
MERGE = [
    (r'^armor', dict(frame_dark='hull_dark', tech_dark='hull_dark', hull_black='hull_dark', M05_shell='hull_warm', steel='M05_cream', frame='tech', hull_grey='M05_cream', hull_white='M05_cream')),
    (r'^bulk', dict(tech_dark='hull_dark', tech='hull_dark', frame='hull_warm', M05_shell='hull_warm', hull_grey='hull_warm', frame_white='M05_cream')),
    (r'^cap_aft', dict(M05_leaf='M05_scrub', M05_cropd='M05_scrub', tech='tech_dark', hull_dark='tech_dark', frame='M05_shell', glass_dark='tech_dark', M05_drain='M05_shell', M05_gold='M05_cropy', soil='tech_dark')),
    (r'^cap_fwd', dict(hull_dark='M05_drain', M05_shell='M05_cream', soil='M05_drain')), (r'^cap_house', dict()),
    (r'^under', dict(hull_dark='frame', paint_green='accent_blue', concrete_dark='tech', steel='copper')), (r'^pressure', dict(tech='hull_dark', tech_dark='hull_dark')), (r'^stator', dict(frame_dark='steel')), (r'^coil', dict(tech_dark='copper', light_blue='copper')),
    (r'^water', dict(frame_dark='frame_white', foil_silver='frame_white')), (r'^soil', dict(M05_clay='M05_drain', frame='M05_drain')),
    (r'^fall_aft', dict(M05_paddy='M05_fall')), (r'^tower_twist', dict(concrete='M05_shell', M05_cropd='M05_cropy')), (r'^tower_round', dict(concrete='M05_shell', M05_leaf='M05_cropy', frame='M05_shell', steel='M05_shell')), (r'^tower_', dict(concrete='M05_shell', M05_leaf='M05_cropy', shipwin='M05_shell')), (r'^(packing|lab)', dict(M05_shell='M05_cream', glass_frost='M05_cream')),
    (r'^digest', dict(frame='concrete_dark', M05_shell='M05_cream')), (r'^compost', dict(accent='paint_green')), (r'^(feeder|boat)', dict(accent_blue='M05_cream', accent='fabric_white')), (r'^combine', dict(glass_dark='paint_yellow')), (r'^greenhouse', dict(M05_glow='crop_green')),
    (r'^freight', dict(light_warm='M05_cream')), (r'^sunline', dict(frame='M05_shell')), (r'^mistring', dict(M05_shell='M05_cream', accent_blue='copper')),
]
def remap(b, mp):
    names = []; idx = []
    for n in b.names:
        q = mp.get(n, n)
        if q not in names: names.append(q)
        idx.append(names.index(q))
    b.names = names; b.F = [(f, idx[i], s) for f, i, s in b.F]
_add = S.add
def add_merged(b, name, *a, **k):
    for rx, mp in MERGE:
        if re.match(rx, name): remap(b, mp); break
    return _add(b, name, *a, **k)
S.add = add_merged


# ------------------------------------------------------------- 小工具
gx, gs, gh = D['gx'], D['gs'], D['h']
def hgt(x, s):
    u = np.clip((np.asarray(x) - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1.001); v = np.clip((np.asarray(s) % P) / (gs[1] - gs[0]), 0, len(gs) - 1.001); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j
    return (gh[j, i] * (1 - f) + gh[j, i + 1] * f) * (1 - g) + (gh[j + 1, i] * (1 - f) + gh[j + 1, i + 1] * f) * g
def put(x, s, rot=0, sc=1., sink=0.): x = np.atleast_1d(x); s = np.atleast_1d(s); return polar(s2a(s), R0 - hgt(x, s) + sink, x, True) @ xf(np.zeros((len(x), 3)), rot, sc)
R0 = 29.
SL = [(-24., -3.5, 'fields', -23.), (-3.5, 10., 'lake', 0.), (10., 19., 'orchard', 19.), (19., 30., 'forest', 38.)]     # 四個環帶：x 範圍、零件、拆解位移
LAND_T = (.55, 1.)
def land_ex(k, cut): return (SL[k][3], 0, 44 if cut else 0)
def up(z): return np.array([0, 0, 1.]) * z
def scatter(proto, x, s, name, part=None, rot=None, sc=1., sink=.01, zones=(0, 1, 2, 3), cutside=True):
    """依環帶與剖面切口分組撒實例"""
    x = np.asarray(x, float); s = np.asarray(s, float) % P; n = len(x); rot = rng.uniform(0, 360, n) if rot is None else np.broadcast_to(rot, n); sc = np.broadcast_to(sc, n) if np.ndim(sc) < 2 else sc; cu = s < P / 3
    for k in zones:
        z = SL[k]; m = (x >= z[0]) & (x < z[1])
        for c in (False, True):
            q = m & (cu == c)
            if c and not cutside: continue
            if c and len(q) > 3000: q = q & (rng.random(n) < .5)          # 切口側的樹只在拆解時看得到，減半
            if q.sum(): S.inst(proto() if callable(proto) else proto, put(x[q], s[q], rot[q], sc[q], sink), f'{name}_{k}{"c" if c else "k"}', part or z[2], ex=land_ex(k, c), t=LAND_T, cut=c, spin=SPIN)
UPX = R('y', -90)       # lathe 的 X 軸轉成朝上
def lz(b, prof, seg, m, **k):
    with b.at(UPX): b.lathe(prof, seg=seg, mat=m, **k)
def face(a, r, x, sg): return polar(a, r, x) @ R('y', 90 * sg)      # 端面座標：+Z 朝 ±X，-X/+X 沿半徑


def hull_text(b, txt, x, a, size, r, mat, th=.05):
    """把文字彎到圓筒外殼上 (x=起點)，往 +a 為字的上方"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.resolution_u = 3; cu.extrude = 0
    try: cu.font = bpy.data.fonts.load('C:/Windows/Fonts/msjhbd.ttc', check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me)
    for k in np.arange(-size, size * 1.5, .6): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, k, 0), plane_no=(0, 1, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); V = np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); bpy.data.objects.remove(o)
    A = np.radians(a) + V[:, 1] / r; b.mesh(np.stack([x + V[:, 0], (r + th) * np.sin(A), (r + th) * np.cos(A)], 1), F, mat)


# ============================================================= 脊柱、對接環
S.spine(-35, 35); S.collar(-35, ex=(-78, 0, 0), t=(0, .5)); S.collar(35, ex=(92, 0, 0), t=(0, .5))

# ============================================================= 1. 靜態裝甲環 (ext)
BANDS = [(-33.6, -21.9), (-20.1, -7.9), (-6.1, 6.1), (7.9, 20.1), (21.9, 33.6)]; GAPS = [-21., -7., 7., 21.]
CARGO = [(-45, 0), (-45, 1), (60, 0), (150, 1), (215, 0)]     # 收成貨運港 (角度, 第幾帶偏移)
def armor(name, A, cut):
    b = Builder(); n = int((A[1] - A[0]) / 7.5); E = dict(part='armor', ex=(0, -6, 122) if cut else tuple(d_keep * 66), t=(0, .45), cut=cut, ext=True)
    for i, (x0, x1) in enumerate(BANDS):
        b.tube(33.05, 32.7, x0, x1, A, 128, 'hull_dark', .06)
        b.panels(33.05, x0 + .1, x1 - .1, A, nx=5, na=n, gap=.12, t=.34, jitter=.45, mats=('M05_cream', 'M05_cream', 'hull_warm', 'M05_shell', 'M05_cream', 'hull_warm') if i % 2 == 0 else ('hull_warm', 'M05_cream', 'M05_shell', 'hull_warm'), skip=.035, seed=11 + i + 50 * cut, bevel=.06)
        for x in (x0, x1): b.tube(33.75, 32.7, x - .22, x + .22, A, 128, 'frame_dark', .08)
    for x in GAPS:         # 帶間溝：窗光、環管、支撐
        b.tube(32.55, 32.2, x - .95, x + .95, A, 128, 'shipwin')
        for dx, m in ((-.5, 'copper'), (.5, 'steel')): b.torus(32.85, .13, x + dx, A, 128, 6, m)
        aa = np.arange(A[0] + 3.75, A[1], 7.5); b.boxes(polar(aa, 32.5, x), (1.9, .35, .95), 'frame'); b.boxes(polar(aa + 3.75, 32.5, x)[:-1], (.7, .9, .55), 'tech')
    # 縱向補給幹管槽 (水、養液、CO2) 與龍骨
    for a in (-95, -65, -20, 25, 70, 115, 160, 205, 240):
        if not (A[0] < a < A[1]): continue
        b.boxes(polar(np.array([a]), 33.2, 0), (67.4, 1.5, .42), 'hull_dark'); p = polar(np.array([a - .95, a, a + .95]), 33.78, 0)[:, :3, 3]
        for q, m in zip(p, ('accent_blue', 'steel', 'copper')): b.rod((-33.4, q[1], q[2]), (33.4, q[1], q[2]), .17, 8, m)
        b.boxes(polar(np.full(20, a), 33.6, np.linspace(-32, 32, 20)), (.35, 1.75, .42), 'frame')
    # 收成貨運港：大門、警示框、導引燈
    for a, k in CARGO:
        if not (A[0] < a < A[1]): continue
        x = (-14., 0.)[k]
        with b.at(polar(a, 33.35, x)):
            b.box((6.2, 5.2, .5), (0, 0, .05), 'frame_dark', .12); b.box((5.3, 4.3, .5), (0, 0, .13), 'caution', .05); b.box((4.7, 3.7, .5), (0, 0, .2), 'hull_grey', .05)
            for i in range(6): b.box((.7, 3.6, .08), (-1.95 + i * .78, 0, .47), 'hull_white' if i % 2 else 'M05_shell', .02)
            for x_ in (-2.85, 2.85): b.box((.12, 3.4, .1), (x_, 0, .34), 'light_warm')
            for y_ in (-2.5, 2.5): b.box((4.8, .25, .35), (0, y_, .4), 'accent', .05); b.greeble_plane(6, .3, 14, (.1, .35), (.3, .6), seed=3)
    # 端帶的機電、小天線
    for x0, x1, sd in ((-33.3, -31.2, 1), (31.2, 33.3, 2), (-22.4, -21.95, 3), (21.95, 22.4, 4), (-8.4, -7.95, 5), (7.95, 8.4, 6)): b.greeble(33.3, x0, x1, (A[0] + .5, A[1] - .5), int(1.1 * (A[1] - A[0])), (.15, .7), (.12, .42), ('tech', 'tech_dark', 'frame', 'M05_shell'), sd + 9 * cut)
    if cut:
        b.tube(33.7, 33.2, -5.8, 5.8, (-80, -67.3), 200, 'M05_cream', .05); hull_text(b, '穗野', -5.5, -78, 5.6, 33.7, 'hull_black'); b.tube(33.66, 33.2, 8.3, 19.6, (-59.4, -55.2), 200, 'M05_cream', .05); hull_text(b, 'M05  SUIYE', 8.8, -58.4, 1.9, 33.66, 'hull_black'); b.boxes(polar(np.array([-61.]), 33.52, 14.1), (10., .3, .14), 'accent')
    S.add(b, 'armor_' + name, **E)
    # 端面隔板：徑向肋、環樑、窗帶、管線
    for sg in (-1, 1):
        b = Builder(); x = 33.9 * sg; b.tube(33.0, 9.9, min(x, x + .5 * sg), max(x, x + .5 * sg), A, 128, 'hull_dark'); X = x + .5 * sg
        for r, w, m in ((32.4, 1.1, 'M05_cream'), (24.5, .7, 'frame'), (17, .7, 'frame'), (10.9, 1.2, 'M05_shell')): b.tube(r + w / 2, r - w / 2, min(X, X + .45 * sg), max(X, X + .45 * sg), A, 128, m, .06)
        aa = np.arange(A[0] + 7.5, A[1], 15.); b.boxes(face(aa, 21.6, X, sg), (21.2, .5, .5), 'frame_white')
        for r0, r1, m, sd in ((11.8, 16.4, 'hull_grey', 0), (17.7, 23.9, 'M05_shell', 1), (25.2, 31.6, 'M05_cream', 2)):
            for j, a in enumerate(aa - 3.75 + 0):
                for q in (0, 1):
                    a_ = a + q * 7.5
                    if not A[0] < a_ < A[1]: continue
                    rm = (r0 + r1) / 2; w = math.radians(7.5) * rm - .9; k = (j * 5 + q * 3 + sd * 7) % 8
                    with b.at(face(a_, rm, X, sg)):
                        if k == 0: b.box((r1 - r0 - .5, w, .3), (0, 0, .1), 'shipwin', .05)
                        elif k == 1: b.box((r1 - r0 - .5, w, .1), (0, 0, .05), 'tech_dark'); b.greeble_plane(r1 - r0 - .8, w - .2, 14, (.3, 1.1), (.15, .5), seed=j * 3 + sd)
                        else: b.box((r1 - r0 - .4, w, .22), (0, 0, .11), m, .06)
        for r in (13.4, 20.4, 28): b.torus(r, .16, X + .5 * sg, A, 128, 6, 'copper')
        S.add(b, f'bulk_{name}_{sg}', 'armor', ex=(sg * 66 + (7 if sg > 0 else 0), 0, 0), t=(0, .4), cut=cut, ext=True)
for nm, A, c in SIDES: armor(nm, A, c)

# ============================================================= 2. 輻射屏蔽水層
for nm, A, c in SIDES:
    b = Builder(); b.tube(32.1, 31.98, -33.4, 33.4, A, 128, 'frame_dark'); n = int((A[1] - A[0]) / 10)
    b.panels(32.1, -33.3, 33.3, A, nx=14, na=n, gap=.34, t=.42, jitter=.05, mats=('M05_tank',) * 5 + ('foil_silver',), seed=3 + c, bevel=.1)
    for x in np.linspace(-33.3, 33.3, 15): b.tube(32.6, 32.05, x - .13, x + .13, A, 128, 'frame_white')
    b.boxes(polar(np.linspace(A[0], A[1], n + 1)[1:-1], 32.05, 0), (66.6, .22, .5), 'frame_white')
    for x in (-26.2, -11.9, 11.9, 26.2): b.torus(32.66, .11, x, A, 128, 6, 'copper')
    S.add(b, 'water_' + nm, 'water_shield', ex=(0, -5, 106) if c else tuple(d_keep * 50), t=(.08, .55), cut=c)

# ============================================================= 3. 磁浮軸承環
BX = (-28, -14, 0, 14, 28)
coil = Builder(); coil.box((1.5, 1.7, .4), (0, 0, .2), 'copper', .08); coil.box((.5, 1.9, .5), (0, 0, .22), 'tech_dark', .05); coil.box((.2, .2, .56), (.55, 0, .25), 'light_blue')
for nm, A, c in SIDES:
    E = dict(ex=(0, -4, 91) if c else tuple(d_keep * 35), t=(.18, .65), cut=c); b = Builder()
    for x in BX:
        for dx in (-1., 1.): b.tube(31.92, 31.42, x + dx - .14, x + dx + .14, A, 128, 'steel', .04)
        b.tube(31.95, 31.86, x - 1, x + 1, A, 128, 'frame_dark')
    b.boxes(polar(np.linspace(A[0], A[1], int((A[1] - A[0]) / 15) + 1)[1:-1], 31.8, 0), (57, .3, .14), 'frame_dark'); S.add(b, 'stator_' + nm, 'bearing', **E)
    aa = np.arange(A[0] + 2, A[1], 4.); S.inst(coil, np.concatenate([polar(aa, 31.42, x) for x in BX]) @ Sc(1, 1, .95), 'coil_' + nm, 'bearing', **E)

# ============================================================= 4. 旋轉壓力殼
for nm, A, c in SIDES:
    b = Builder(); b.shell([(-33.4, 30.9), (33.4, 30.9)], .5, A, 128, 'M05_shell', 'hull_dark'); E = dict(ex=(0, -3, 76) if c else tuple(d_keep * 21), t=(.3, .75), cut=c, spin=SPIN)
    for x in np.arange(-31.5, 32, 3.5): b.tube(31.3, 30.85, x - .16, x + .16, A, 128, 'frame' if round(x / 3.5 * 2) % 4 else 'accent')
    aa = np.arange(A[0] + 5, A[1], 10.); b.boxes(polar(aa, 30.85, 0), (66.6, .3, .33), 'frame'); b.greeble(30.88, -33, 33, A, int((A[1] - A[0]) * 2.2), (.25, 1.2), (.08, .3), ('tech', 'tech_dark'), 4 + c)
    S.add(b, 'pressure_' + nm, 'pressure', **E)

# ============================================================= 5. 地下根系層與貨運管廊  r 29.6..30.35
car = Builder(); car.box((.34, 1.5, .3), (0, 0, .15), 'M05_cream', .06); car.box((.36, 1.2, .07), (0, 0, .2), 'light_warm')
for nm, A, c in SIDES:
    b = Builder(); E = dict(ex=(0, -1, 59) if c else tuple(d_keep * 9), t=(.42, .85), cut=c, spin=SPIN); [b.tube(30.36, 30.24, x - .1, x + .1, A, 120, 'frame') for x in np.arange(-32, 31.5, 2.)]; b.boxes(polar(np.arange(A[0] + 3, A[1], 6.), 30.22, -.4), (62.5, .14, .12), 'hull_dark')
    for i, a in enumerate(np.arange(A[0] + 1.5, A[1], 3.)):
        p = polar(a, 29.86 if i % 2 else 30.05, 0)[:3, 3]; b.rod((-31, p[1], p[2]), (30.6, p[1], p[2]), (.11, .16, .09, .2)[i % 4], 6, ('steel', 'copper', 'accent_blue', 'paint_green')[i % 4])
    for x in np.arange(-22.5, 30, 5.): b.torus(29.78, .13, x, A, 120, 6, 'accent_blue' if int(x) % 2 else 'copper')
    TN = (-19.6, -5.4, 8.2, 22.)
    for x in TN:       # 環狀貨運隧道
        b.tube(30.26, 30.14, x - .55, x + .55, A, 120, 'frame'); b.tube(30.26, 29.66, x - .6, x - .5, A, 120, 'concrete_dark'); b.tube(30.26, 29.66, x + .5, x + .6, A, 120, 'concrete_dark'); b.torus(29.72, .04, x - .42, A, 120, 5, 'light_warm')
    b.greeble(30.3, -32, 30, A, int((A[1] - A[0]) * 3), (.3, 1.4), (.2, .55), ('tech', 'concrete_dark', 'frame'), 8 + c, inward=True); S.add(b, 'under_' + nm, 'underground', **E)
    aa = np.concatenate([np.arange(A[0] + 3 + j * 1.7, A[1] - 3, 17 + j * 3) for j in range(4)]); xx = np.concatenate([np.full(len(np.arange(A[0] + 3 + j * 1.7, A[1] - 3, 17 + j * 3)), x) for j, x in enumerate(TN)]); tr = [polar(aa + k * 3.15, 30.12, xx, True) for k in range(3)]; tr = np.concatenate(tr); ok = np.concatenate([aa + k * 3.15 for k in range(3)]) < A[1] - 2; S.inst(car, tr[ok], 'freight_' + nm, 'underground', **E)

# ============================================================= 6. 地景：四個環帶 (地圖貼圖 + 起伏)
def surf(b, X, S_, H, m, base=R0):
    """X (nx,), S_ (ns,), H (ns,nx) → 朝軸心的曲面"""
    a = np.radians(s2a(S_)); r = base - H; V = np.stack([np.broadcast_to(X, H.shape), r * np.sin(a)[:, None], r * np.cos(a)[:, None]], -1).reshape(-1, 3); ns, nx = H.shape; i, j = np.meshgrid(np.arange(ns - 1), np.arange(nx - 1), indexing='ij'); o = (i * nx + j).ravel()
    b.mesh(V, np.stack([o, o + nx, o + nx + 1, o + 1], 1)[:, ::-1], m, True)
Xg, Sg, Hg = gx[::2], gs[::2], gh[::2, ::2]; third = (len(Sg) - 1) // 3
for k, (x0, x1, part, dx) in enumerate(SL):
    ix = np.where((Xg >= x0 - 1e-3) & (Xg <= x1 + 1e-3))[0]
    for nm, A, c in SIDES:
        b = Builder(); b.cyl_uv = R0; E = dict(ex=land_ex(k, c), t=LAND_T, cut=c, spin=SPIN)
        for q in ((0,) if c else (1, 2)): js = np.arange(q * third, (q + 1) * third + 1); surf(b, Xg[ix], Sg[js], Hg[np.ix_(js, ix)], f'M05_land{q}')
        S.add(b, f'land_{part}_{nm}', part, **E)
        b = Builder(); XX = Xg[ix]
        for j, sg in ((0, 1), (third, -1)) if c else ((third, 1), (3 * third, -1)):         # 剖面：表土 / 黏土隔水層
            a = math.radians(s2a(Sg[j])); r0 = R0 - Hg[j, ix]; n = len(ix)
            for ra, rb, m in ((r0, np.full(n, 29.28), 'soil'), (np.full(n, 29.28), np.full(n, 29.56), 'M05_clay')):
                V = np.concatenate([np.stack([XX, r * math.sin(a), r * math.cos(a)], 1) for r in (ra, rb)]); o = np.arange(n - 1); f = np.stack([o, o + 1, o + n + 1, o + n], 1); b.mesh(V, f if sg < 0 else f[:, ::-1], m)
        for x_, ii, sg in ((x0, ix[0], -1), (x1, ix[-1], 1)):       # 環帶側面
            js = np.arange(0, third + 1) if c else np.arange(third, 3 * third + 1); a = np.radians(s2a(Sg[js])); n = len(js)
            for ra, rb, m in ((R0 - Hg[js, ii], np.full(n, 29.28), 'soil'), (np.full(n, 29.28), np.full(n, 29.56), 'M05_clay')):
                V = np.concatenate([np.stack([np.full(n, x_), r * np.sin(a), r * np.cos(a)], 1) for r in (ra, rb)]); o = np.arange(n - 1); f = np.stack([o, o + 1, o + n + 1, o + n], 1); b.mesh(V, f if sg > 0 else f[:, ::-1], m)
        b.tube(29.58, 29.55, x0, x1, A, 120, 'M05_drain'); [b.tube(29.64, 29.55, x_ - .06, x_ + .06, A, 120, 'frame') for x_ in np.arange(x0 + .2, x1, 1.5)]; S.add(b, f'soil_{part}_{nm}', part, **E)

# ------------------------------------------------------------- 樹
def blob(m, w=.36, z0=.12, seg=6, h=1.):
    b = Builder(); lz(b, [(z0 * .2, .05), (z0 + .24 * h, w), (z0 + .56 * h, w * .8), (z0 + .86 * h, 0)], seg, m, sharp=None); return b
def bush(m, w=.42, h=.85):
    b = Builder(); lz(b, [(.0, .10), (.38 * h, w), (.95 * h, 0)], 6, m, sharp=None); return b
def pine(m):
    b = Builder(); lz(b, [(.06, .24), (.5, .1), (.46, .19), (1., 0)], 6, m, sharp=80); return b
q = D['forest']; n = len(q); k = rng.random(n); mixn = np.sin(q[:, 0] * .5) + np.sin(q[:, 1] * .21) + rng.normal(0, .7, n); sc = rng.uniform(.30, .50, n)
keep_ = q[:, 0] >= 19.; EDGE = q[~keep_]; q, n, k, mixn, sc = q[keep_], int(keep_.sum()), k[keep_], mixn[keep_], sc[keep_]
kinds = np.where(mixn > .55, 0, np.where(k < .82, 1, 2))
for i, (pr, nm) in enumerate(((lambda: pine('M05_pine'), 'pine'), (lambda: blob('M05_leaf'), 'broad'), (lambda: blob('M05_autumn', .33), 'autumn'))): m = kinds == i; scatter(pr, q[m, 0], q[m, 1], nm, 'forest', sc=sc[m] * (1.25 if i == 0 else 1), zones=(3,))
q = np.concatenate([D['hedge'], EDGE]); scatter(lambda: bush('M05_leaf', .36, 1.), q[:, 0], q[:, 1], 'hedge', sc=rng.uniform(.13, .24, len(q)))
q = D['orchard']; f = rng.random(len(q)) < .97; q = q[f]
for i, m in enumerate(('M05_citrus', 'M05_blossom', 'M05_olive')): g = np.isin(q[:, 2], ((0, 3), (1,), (2, 4))[i]); scatter(lambda: bush(m, .46), q[g, 0], q[g, 1], f'fruit{i}', 'orchard', sc=rng.uniform(.105, .14, g.sum()), zones=(2,))

# ------------------------------------------------------------- 農舍 (穀倉、住宅、圓筒倉)
def gable(b, L, W, H, Rf, loc, wall, roof, rot=0):
    with b.at(T(*loc), R('z', rot)):
        b.box((L, W, H), (0, 0, 0), wall, base=True); b.mesh([(-L / 2, -W / 2, H), (-L / 2, W / 2, H), (-L / 2, 0, H + Rf), (L / 2, -W / 2, H), (L / 2, W / 2, H), (L / 2, 0, H + Rf)], [np.array([[0, 2, 1], [3, 4, 5]])], wall)
        e = .012; b.mesh([(-L / 2 - e, -W / 2 - e, H - .01), (L / 2 + e, -W / 2 - e, H - .01), (L / 2 + e, 0, H + Rf + .008), (-L / 2 - e, 0, H + Rf + .008), (-L / 2 - e, W / 2 + e, H - .01), (L / 2 + e, W / 2 + e, H - .01)], np.array([[0, 1, 2, 3], [3, 2, 5, 4]]), roof)
def farm(kind):
    b = Builder()
    if kind == 0: gable(b, .30, .17, .11, .08, (0, 0, 0), 'paint_red', 'M05_cream'); gable(b, .15, .11, .07, .05, (.10, -.26, 0), 'M05_cream', 'paint_red', 90); [lz(b, [(0, .045), (.24, .045), (.28, .02), (.285, 0)], 8, 'M05_cream') if False else None for _ in ()]
    else: gable(b, .22, .13, .09, .06, (0, 0, 0), 'M05_cream', 'paint_red'); gable(b, .30, .12, .06, .04, (.02, .24, 0), 'M05_cream', 'paint_red')
    for x, y in ((-.24, .06), (-.24, -.06)):
        with b.at(T(x, y, 0)): lz(b, [(0, .05), (.25, .05), (.29, .02), (.295, 0)], 8, 'M05_cream')
    return b
F = D['farm']; g = rng.random(len(F)) < .5
for i in (0, 1): m = (g == bool(i)) | (F[:, 0] >= SL[0][1]); scatter(lambda: farm(i), F[m, 0], F[m, 1], f'farm{i}', rot=F[m, 2], sc=rng.uniform(1.0, 1.4, m.sum()), zones=((0, 1) if i == 0 else (0, 2)))
q = D['bale']; b = Builder(); b.cyl(.022, -.018, .018, 8, 'M05_gold'); scatter(b if False else (lambda: (lambda b: (b.cyl(.026, -.022, .022, 6, 'M05_gold'), b)[1])(Builder())), q[:, 0], q[:, 1], 'bale', sink=-.024, zones=(0,), cutside=False)
def combine():
    b = Builder(); b.box((.10, .05, .05), (0, 0, .015), 'paint_yellow', .008, True); b.box((.03, .045, .025), (.03, 0, .065), 'glass_dark', base=True); b.box((.02, .11, .02), (.065, 0, .004), 'paint_yellow', base=True); return b
q = D['harvester']; scatter(combine, q[:, 0], q[:, 1], 'combine', rot=q[:, 2] * 90 + 90, sc=1.7, zones=(0,), cutside=False)
q = D['cow']; cow = lambda: (lambda b: (b.box((.026, .010, .012), (0, 0, .008), 'fabric_white', base=True), b.box((.008, .007, .008), (.016, 0, .016), 'fabric_white', base=True), b)[2])(Builder()); scatter(cow, q[:, 0], q[:, 1], 'cow', sc=1.6, zones=(2,), cutside=False)

# ------------------------------------------------------------- 溫室
def ghouse():
    b = Builder(); L = .76; r = .075
    with b.at(Sc(1, 1, .85)):
        b.lathe([(-L / 2, r), (L / 2, r)], (-90, 90), 16, 'glass_frost'); b.box((L, .10, .024), (0, 0, 0), 'crop_green', base=True)
        for x in np.linspace(-L / 2 + .01, L / 2 - .01, 5): b.lathe([(x - .008, r + .003), (x + .008, r + .003)], (-90, 90), 16, 'frame_white')
    return b
q = D['green']; scatter(ghouse, q[:, 0], q[:, 1], 'greenhouse', 'orchard', rot=0, zones=(1,))

# ============================================================= 7. 垂直農場塔群
def tower_round(h=3.7, r=.40, fl=21):
    b = Builder(); dz = h / fl
    with b.at(UPX):
        b.cyl(r * 1.45, 0, .09, 24, 'concrete', .03); b.cyl(r * .5, 0, h + .25, 14, 'M05_shell')
        for i in range(fl):
            z = .12 + i * dz; k = r * (1 + .10 * math.sin(i / fl * math.pi)) * (1 if i % 7 != 6 else .86); b.lathe([(z, r * .5), (z, k), (z + dz * .24, k), (z + dz * .24, k * .8)], seg=22, mat='M05_cream', sharp=30)
            if i % 7 != 6: b.lathe([(z + dz * .24, k * .97), (z + dz * .55, k * .93), (z + dz * .62, k * .74)], seg=18, mat='M05_cropy' if i % 3 else 'M05_leaf'); b.lathe([(z + dz * .92, k * .80), (z + dz * .92, k * .93)], seg=18, mat='M05_glow')
            else: b.lathe([(z + dz * .24, k * .8), (z + dz, k * .8)], seg=18, mat='shipwin')
        b.cyl(r * .62, h + .12, h + .34, 16, 'M05_cream', .04); b.cyl(.02, h + .3, h + 1., 6, 'frame'); b.torus(r * .8, .02, h + .2, seg=20, tube=5, mat='steel')
    return b
def tower_twist(h=4.6, w=.62, fl=26):
    b = Builder(); dz = h / fl; b.box((1.15, 1.15, .08), mat='concrete', base=True); lz(b, [(0, .19), (h + .3, .19), (h + .3, 0)], 12, 'M05_shell')
    for i in range(fl):
        z = .1 + i * dz; k = w * (1.05 - .35 * i / fl)
        with b.at(T(0, 0, z), R('z', i * 5.5)):
            b.box((k, k, dz * .22), mat='M05_cream', base=True); b.box((k * .97, k * .97, dz * .4), (0, 0, dz * .2), 'M05_cropy' if (i // 3) % 2 else 'M05_cropd', base=True); b.box((k * .9, k * .9, dz * .06), (0, 0, dz * .9), 'M05_glow', base=True)
    b.box((.46, .46, .05), (0, 0, h + .1), 'M05_cream', base=True)
    with b.at(T(0, 0, h + .14)): lz(b, [(0, .2), (.1, .2), (.16, .08), (.9, .012), (.9, 0)], 14, 'M05_cream')
    return b
def tower_slab(h=3.0, fl=17):
    b = Builder(); dz = h / fl; b.box((1.2, 1.0, .07), mat='concrete', base=True)
    for y, hh in ((-.27, fl), (.27, fl - 4)):
        b.box((.12, .26, hh * dz + .25), (0, y, .05), 'M05_shell', base=True)
        for i in range(hh):
            z = .1 + i * dz; b.box((.92, .3, dz * .2), (0, y, z), 'M05_cream', base=True); b.box((.9, .29, dz * .42), (0, y, z + dz * .2), ('M05_cropd', 'M05_cropy', 'M05_leaf')[(i + int(y > 0)) % 3], base=True); b.box((.86, .24, dz * .06), (0, y, z + dz * .9), 'M05_glow', base=True)
    for i in (4, 9): b.box((.16, .3, .1), (.2, 0, .1 + i * dz), 'shipwin', base=True); b.box((.16, .3, .1), (-.25, 0, .1 + (i + 2) * dz), 'shipwin', base=True)
    b.box((.94, .32, .05), (0, -.27, h + .1), 'M05_cream', base=True); b.box((.94, .32, .05), (0, .27, h - 4 * dz + .1), 'M05_cream', base=True); b.box((.5, .22, .2), (0, -.27, h + .1), 'M05_cream', .03, True); b.box((.4, .2, .12), (0, .27, h - 4 * dz + .1), 'M05_cream', .03, True); return b
q = D['tower']; ctr = np.hypot((q[:, 0] - 3.5) / 6.5, ((q[:, 1] / P * 360 - 110) - 176) / 26.); area = np.minimum(q[:, 2], q[:, 3]); big = (area > 1.12) & (rng.random(len(q)) < 1.05 - .35 * ctr); order = rng.integers(3, size=len(q)); hs = np.clip(1.35 - .65 * ctr + rng.normal(0, .13, len(q)), .45, 1.5)
for i, (f, nm) in enumerate(((tower_round, 'round'), (tower_twist, 'twist'), (tower_slab, 'slab'))):
    m = big & (order == i); sc = np.c_[np.ones(m.sum()) * 1.0, np.ones(m.sum()) * 1.0, hs[m]]; scatter(f, q[m, 0], q[m, 1], 'tower_' + nm, 'farm_towers', rot=rng.integers(4, size=m.sum()) * 90, sc=sc, zones=(1,))
def packing():
    b = Builder(); b.box((.62, .42, .13), mat='M05_cream', base=True, bevel=.015)
    for i in range(4): b.box((.13, .40, .035), (-.23 + i * .155, 0, .13), 'M05_shell', base=True)
    b.box((.60, .04, .05), (0, -.22, .03), 'light_warm', base=True); b.box((.2, .16, .22), (.2, .1, .1), 'M05_cream', base=True); return b
m = ~big; scatter(packing, q[m, 0], q[m, 1], 'packing', 'farm_towers', rot=rng.integers(4, size=m.sum()) * 90, sc=1.0, zones=(1,))
R_ = D['rese']; r_ = R_[(R_[:, 2] * R_[:, 3] > .42)]
def lab():
    b = Builder(); b.box((.44, .16, .07), (0, -.14, 0), 'M05_cream', base=True); b.box((.16, .40, .10), (-.14, 0, 0), 'M05_cream', base=True); b.box((.42, .02, .03), (0, -.225, .03), 'light_warm', base=True)
    with b.at(T(.12, .1, .03)): b.lathe([(-.1, .09), (.1, .09)], (-90, 90), 10, 'glass_frost')
    return b
rr = r_[rng.permutation(len(r_))[:70]]; scatter(lab, rr[:, 0], rr[:, 1], 'lab', 'farm_towers', rot=rng.integers(4, size=len(rr)) * 90, sc=rng.uniform(1, 1.5, len(rr)), zones=(1,), cutside=False)

# ============================================================= 8. 養分循環廠：消化球、堆肥棚、氣體塔
def digest():
    b = Builder(); b.box((1.25, 1.2, .05), mat='concrete_dark', base=True)
    for x, y in ((-.32, -.3), (-.32, .3), (.28, .3)):
        b.sphere(.25, (x, y, .30), 18, 'M05_cream', squash=1.15 if False else 1.); 
        with b.at(T(x, y, 0)): lz(b, [(0, .2), (.16, .2)], 14, 'frame'); lz(b, [(.28, .256), (.33, .256)], 18, 'accent')
    b.pipe([(-.32, -.3, .56), (-.32, 0, .66), (-.32, .3, .56)], .025, 6, 'steel'); b.pipe([(-.32, .3, .5), (.28, .3, .5), (.28, -.3, .5), (.28, -.3, .1)], .025, 6, 'steel', bend=.1)
    with b.at(T(.28, -.32, 0)): lz(b, [(0, .15), (.5, .13), (.9, .06), (.95, .05), (1.25, .05)], 14, 'M05_shell'); lz(b, [(1.18, .053), (1.24, .053)], 10, 'accent')
    return b
def compost():
    b = Builder(); b.box((1.3, 1.1, .04), mat='concrete_dark', base=True)
    for i in range(4):
        with b.at(T(0, -.39 + i * .26, .03)): b.lathe([(-.56, .11), (.56, .11)], (-90, 90), 12, 'M05_cream' if i % 2 else 'paint_green'); b.box((1.1, .17, .06), mat='soil', base=True); b.box((.1, .05, .03), (.2 * i - .3, 0, .11), 'accent', base=True)
    return b
q = D['nutr']; m = np.arange(len(q)) % 2 == 0
for f, nm, g in ((digest, 'digest', m), (compost, 'compost', ~m)):
    aa = q[g]; aa = np.concatenate([aa + (dx, ds, 0, 0) for dx, ds in ((-.75, 0), (.75, .1))]) if len(aa) < 14 else aa; aa = aa[(aa[:, 0] > -3.2) & (aa[:, 0] < 9.7)]; scatter(f, aa[:, 0], aa[:, 1], nm, 'nutrient', rot=0, sc=1.05, zones=(1,))

# ============================================================= 9. 湖上：養殖網箱、船；魚池餵食塔
def cage():
    b = Builder()
    with b.at(UPX): b.torus(.17, .012, .012, seg=20, tube=6, mat='M05_cream'); b.lathe([(.006, 0), (.006, .165)][::-1], seg=20, mat='accent_blue')
    b.box((.02, .34, .012), (0, 0, .006), 'M05_cream', base=True); return b
q = D['cage']; q = q[rng.random(len(q)) < .5]; scatter(cage, q[:, 0], q[:, 1], 'cage', sc=1.15, sink=-.10 + .02, zones=(1,)); q = D['boat']
boat = lambda: (lambda b: (b.prism([(-.09, -.03), (.05, -.03), (.1, 0), (.05, .03), (-.09, .03)], .03, 'fabric_white'), b.box((.06, .035, .03), (-.02, 0, .03), 'accent', base=True), b)[2])(Builder())
scatter(boat, q[:, 0], q[:, 1], 'boat', sc=1.3, sink=-.09, zones=(1,), cutside=False)
q = D['pond']; q = q[rng.random(len(q)) < .5]
def feeder():
    b = Builder(); b.box((.12, .10, .08), mat='M05_cream', base=True); b.box((.13, .11, .02), (0, 0, .08), 'accent_blue', base=True)
    with b.at(T(.09, 0, 0)): lz(b, [(0, .03), (.16, .03), (.19, 0)], 8, 'M05_cream')
    return b
scatter(feeder, q[:, 0] + q[:, 2] * .5 * .92, q[:, 1], 'feeder', rot=0, sc=1.3, zones=(1,))

# ============================================================= 10. 中央光軸 (環繞脊柱、不自轉)
b = Builder(); SEG = [(-30.5, -16), (-14.8, -.6), (.6, 14.8), (16, 30.5)]
for i in range(12):
    a = i * 30 + 15; p = polar(a, 4.55)[:3, 3]
    for x0, x1 in SEG:
        b.rod((x0 + .5, p[1], p[2]), (x1 - .5, p[1], p[2]), .21, 10, 'M05_sun')
        for x in (x0 + .28, x1 - .28): b.rod((x - .28, p[1], p[2]), (x + .28, p[1], p[2]), .29, 10, 'M05_cream')
        with b.at(polar(a, 0)): # 反射槽
            f = np.radians(np.linspace(-78, 78, 7)); Y = np.sin(f) * .72; Z = 4.62 - np.cos(f) * .56; V = np.array([[x, y, z] for x in (x0 + .5, x1 - .5) for y, z in zip(Y, Z)]); o = np.arange(6); F_ = np.stack([o, o + 1, o + 8, o + 7], 1); b.mesh(V, F_, 'M05_cream', True); b.mesh(V - (0, 0, 0.03), F_[:, ::-1], 'M05_shell', True)
for x in sorted({v for s in SEG for v in s} | {-23.2, -7.7, 7.7, 23.2}):
    b.tube(4.1, 3.85, x - .2, x + .2, seg=60, mat='frame', bevel=.05); b.boxes(polar(np.arange(0, 360, 30.), 3.3, x), (.2, .16, 1.62), 'frame'); b.torus(4.95, .06, x, seg=60, tube=6, mat='M05_cream')
S.add(b, 'sunline', 'sunline', ex=(0, -50, -40), t=(.35, .95))

# ============================================================= 11. 氣候：空氣塔 + 雲霧環
WX = (-9.6, 14.4); WA = np.arange(5, 365, 45.); RT = 14.2
def airtower(h):
    b = Builder()
    with b.at(UPX):
        b.lathe([(-.3, .75), (.15, .7), (.5, .42), (1.4, .30), (h * .6, .21), (h - .2, .17)], seg=16, mat='M05_cream'); 
        for z in (1.0, 1.35, 1.7): b.lathe([(z, .38), (z + .06, .5), (z + .18, .5), (z + .24, .36)], seg=16, mat='M05_shell')
        for z in np.linspace(3.2, h - 1.6, 5): b.cyl(.27, z, z + .16, 14, 'frame', .03)
        for z in (h * .45, h * .8): b.cyl(.225, z, z + .05, 12, 'light_warm')
        b.lathe([(h - .9, .2), (h - .3, .52), (h + .1, .52)], seg=18, mat='M05_cream')
    for g in range(4):
        with b.at(R('z', g * 90 + 45)): b.rod((.8, 0, .05), (.2, 0, 4.4), .025, 5, 'frame', caps=False)
    return b
for i, x in enumerate(WX):
    for nm, A, c in SIDES:
        aa = np.array([a for a in ((WA + 110) % 360 - 110) if A[0] < a < A[1]]); E = dict(ex=(-23 if i == 0 else 19, 0, 0) if not c else (-23 if i == 0 else 19, 0, 44), t=LAND_T, cut=c, spin=SPIN)
        b = Builder(); tw = airtower(R0 - RT); [b.merge(tw, m_) for m_ in polar(aa, R0, x, True)]; b.torus(RT - .1, .24, x, A, 96, 10, 'M05_cream'); b.torus(RT + .55, .07, x + .35, A, 96, 6, 'copper'); b.torus(RT + .55, .07, x - .35, A, 96, 6, 'accent_blue'); m = np.arange(A[0] + 2.5, A[1], 5.); b.boxes(polar(m, RT + .02, x), (.95, .12, .6), 'frame')
        S.add(b, f'mistring{i}_{nm}', 'climate', **E)
# 雲霧：環狀飄帶
r3 = np.random.default_rng(9)
def cloud():
    b = Builder()
    for k in range(7):
        q = (k + .5) / 7 - .5; w = 1 - 2.6 * q * q; c = (r3.uniform(-.4, .4) * w, q * 5.0, r3.uniform(-.2, .2) * w); R_ = (.55 + .5 * w) * r3.uniform(.8, 1.1)
        for f in (1., .8, .56): b.sphere(R_ * f, c, 12, 'M05_mist')
    return b
aa = np.concatenate([np.sort(r3.uniform(14, 246, 15)), np.sort(r3.uniform(14, 246, 13))]); xx = np.r_[WX[0] + r3.uniform(-2.6, 2.6, 15), WX[1] + r3.uniform(-2.6, 2.6, 13)]; rr = r3.uniform(16.5, 20.5, 28); sc = np.c_[r3.uniform(.8, 1.4, 28), r3.uniform(.8, 1.5, 28), r3.uniform(.45, .7, 28)]
S.inst(cloud(), polar(aa, rr, xx, True) @ xf(np.zeros((28, 3)), r3.uniform(-20, 20, 28), sc), 'clouds', 'climate', ex=(-2, 0, 0), t=LAND_T, spin=SPIN)

# ============================================================= 12. 端蓋：船尾側層疊梯田 (x -24..-33)、船頭側崖壁與瀑布 (x 30..33)
NL, RISE, DEP, XA = 17, 1.05, .50, -24.
pn = np.random.default_rng(31); ph = pn.uniform(0, 7, (NL + 2, 4)); FALL = (84, 136, 190, 20, -36)
def ledge(l, a): t = np.radians(a); return XA - l * DEP + (t * 0 if l == 0 else .10 * np.sin(5 * t + ph[l, 0]) + .08 * np.sin(11 * t + ph[l, 1]) + .05 * np.sin(23 * t + ph[l, 2]) + min(1, l / 4) * (.38 * np.sin(3 * t + 1) + .26 * np.sin(7 * t + 2) + .16 * np.sin(13 * t)))
def r_l(l): return R0 - l * RISE
CROPS = ['M05_paddy', 'M05_paddy', 'M05_paddy', 'M05_cropy', 'M05_cropy', 'M05_gold', 'M05_gold', 'M05_cropd', 'M05_leaf']
TT = []      # 梯田上的樹/房
def strip(b, a, x0, r0, x1, r1, m, smooth=True):
    t = np.radians(a); n = len(a); V = np.concatenate([np.stack([np.broadcast_to(x, n), np.broadcast_to(r, n) * np.sin(t), np.broadcast_to(r, n) * np.cos(t)], 1) for x, r in ((x0, r0), (x1, r1))]); o = np.arange(n - 1); b.mesh(V, np.stack([o, o + n, o + n + 1, o + 1], 1), m, smooth)
for nm, A, c in SIDES:
    E = dict(ex=(-46, 0, 0), t=(.3, .9), cut=c, spin=SPIN); b = Builder(); a = np.arange(A[0], A[1] + .01, 1.25)
    for l in range(NL + 1):
        r = r_l(l); xf0 = ledge(l, a); xb = ledge(l + 1, a) if l < NL else np.full(len(a), -33.4)
        # 田面：分段不同作物
        i = 0
        while i < len(a) - 1:
            j = min(len(a) - 1, i + int(pn.integers(3, 12))); sl = slice(i, j + 1)
            m = CROPS[pn.integers(len(CROPS))] if l < NL else 'M05_leaf'; strip(b, a[sl], xb[sl], r - .02, xf0[sl] - .07, r - .02, m)
            i = j
        strip(b, a, xf0 - .07, r - .02, xf0 - .07, r - .09, 'M05_cropd'); strip(b, a, xf0 - .07, r - .09, xf0, r - .09, 'M05_cropd')          # 田埂
        if l < NL: strip(b, a, xb, r_l(l + 1) - .09, xb + .03, r_l(l + 1) + .5, 'M05_scrub'); strip(b, a, xb + .03, r_l(l + 1) + .5, xb + .06, r - .02, 'M05_stone')   # 駁坎：上緣植被、下方石砌
    prof = [(XA - l * DEP - .2, r_l(l) + .34) for l in range(NL + 1)]; prof = [(-24., 29.56)] + prof[1:]; b.lathe([(-33.4, 29.9), (-24., 29.56)], A, 120, 'M05_drain'); [b.tube(30.05, 29.6, x_ - .1, x_ + .1, A, 120, 'frame') for x_ in np.arange(-33, -24, 1.8)]; b.tube(29.9, r_l(NL) - .1, -33.75, -33.4, A, 120, 'hull_dark')
    for e, sg in ((A[0], -1), (A[1], 1)):      # 切面：土體與隔板
        t = math.radians(e); pts = [(-33.4, 29.8), (-24., 29.56)]
        for l in range(NL + 1): pts += [(float(ledge(l, np.array([e]))[0]) - (.03 if l else 0), r_l(l)), (float((ledge(l + 1, np.array([e]))[0]) if l < NL else -33.4), r_l(l))]
        Q_ = np.array(pts); tr = S._earclip(Q_); V = np.stack([Q_[:, 0], Q_[:, 1] * math.sin(t), Q_[:, 1] * math.cos(t)], 1); b.mesh(V, tr if sg < 0 else tr[:, ::-1], 'soil')
        for l in range(NL):
            xe = float(ledge(l + 1, np.array([e]))[0]) - .45; rm = (r_l(l) + r_l(l + 1)) / 2; m = ('tech_dark', 'shipwin', 'M05_tank', 'tech', 'shipwin')[l % 5]
            if xe > -33.0:
                b.boxes(polar(np.array([e + sg * .02]), rm - RISE * .36, (-33.4 + xe) / 2), (xe + 33.4, .16, RISE * .72), m); b.boxes(polar(np.array([e]), r_l(l + 1) - .06, (-33.4 + xe) / 2), (xe + 33.5, .3, .12), 'M05_cream')
    # 中央輪轂：軸向碼頭與控制環
    b.tube(r_l(NL) + .1, 7.2, -33.6, -32.7, A, 90, 'M05_shell', .1); b.tube(9.4, 6.6, -32.8, -31.4, A, 90, 'M05_cream', .15); b.tube(9.46, 9.3, -32.4, -31.8, A, 90, 'shipwin'); b.torus(8, .16, -31.35, A, 90, 8, 'M05_sun'); b.boxes(polar(np.arange(A[0] + 10, A[1], 20.), 6.4, -32.1), (.9, .5, 3.), 'frame')
    # 斜坡纜車
    for a_ in (60, 160, 224, -70):
        if A[0] < a_ < A[1]:
            for off in (-.35, .35): p0, p1 = polar(a_ + off * 1.4, 28.6, -24.3)[:3, 3], polar(a_ + off * 3.6, 10.6, -32.6)[:3, 3]; b.beam(p0, p1, .09, .12, 'M05_cream')
            p0, p1 = polar(a_, 28.6, -24.3)[:3, 3], polar(a_, 10.6, -32.6)[:3, 3]
            for f in (.2, .64):
                q_ = p0 + (p1 - p0) * f
                with b.at(S.frame(q_, p1)[0]): b.box((.5, .5, .9), (0, 0, 0), 'accent', .08); b.box((.52, .52, .4), (0, 0, .1), 'glass_dark')
    S.add(b, 'cap_aft_' + nm, 'endcap', **E)
    # 瀑布 (沿梯田逐級跌落)
    b = Builder()
    for a_ in FALL:
        if not A[0] < a_ < A[1]: continue
        for l in range(NL):
            fq = 28 / r_l(l)
            for s_, (o_, w_) in enumerate(((-.62, .34), (.0, .22 + .1 * (l % 2)), (.58, .30))):
                w = w_ * fq * (.75 + .5 * pn.random()); o2 = a_ + (o_ + pn.uniform(-.12, .12)) * fq; aa = np.linspace(o2 - w, o2 + w, 4); jx = ledge(l + 1, aa) + .1; strip(b, aa, jx - .22, r_l(l + 1) - .12, jx + .06, r_l(l + 1) - .02, 'M05_fall'); strip(b, aa, jx + .06, r_l(l + 1) - .02, jx + .14, r_l(l) - .04, 'M05_fall')
            w = 1.05 * fq; aa = np.linspace(a_ - w, a_ + w, 6); jx = ledge(l + 1, aa) + .1; strip(b, aa, jx - .25, r_l(l) - .05, np.maximum(ledge(l, aa), jx) + .06, r_l(l) - .05, 'M05_paddy')
    S.add(b, 'fall_aft_' + nm, 'endcap', **E)
    # 梯田上的樹與小屋
    n = int(8 * (A[1] - A[0])); aa = pn.uniform(A[0] + .6, A[1] - .6, n); L_ = pn.integers(0, NL + 1, n); edge = pn.random(n) < .75; xx = np.array([(ledge(l + 1, np.array([v]))[0] + .10) if (e and l < NL) else ((-33.2 + (ledge(l, np.array([v]))[0] + 33.05) * pn.random()) if l == NL else ledge(l, np.array([v]))[0] - .12) for l, v, e in zip(L_, aa, edge)])
    ok = np.min([np.abs(aa - f) for f in FALL], 0) > 1.8; S.inst(blob('M05_leaf', .36, .1, 6), (polar(aa, r_l(L_) - .02, xx, True) @ xf(np.zeros((n, 3)), pn.uniform(0, 360, n), pn.uniform(.18, .34, n)))[ok], 'cap_tree_' + nm, 'endcap', **E)
    n = int(.75 * (A[1] - A[0])); aa = pn.uniform(A[0] + 1, A[1] - 1, n); L_ = pn.integers(1, NL + 1, n); xx = np.array([(ledge(l, np.array([v]))[0] + (ledge(l + 1, np.array([v]))[0] if l < NL else -33)) / 2 for l, v in zip(L_, aa)]); S.inst(farm(1), polar(aa, r_l(L_) - .02, xx, True) @ xf(np.zeros((n, 3)), 90, 1.15), 'cap_house_' + nm, 'endcap', **E)

    # ---- 船頭側崖壁
    E = dict(ex=(60, 0, 0), t=(.3, .9), cut=c, spin=SPIN); b = Builder(); aa = np.linspace(A[0], A[1], int((A[1] - A[0]) / .45) + 1); vv = np.linspace(0, 1, 56); t = np.radians(aa)[:, None]; v = vv[None]
    def cliff(ad, v):
        t = np.radians(ad); r = 29.5 - 17.5 * v; st = np.floor(v * 4.2 + .35 * np.sin(3 * t + 1)) / 4.2; f = v * 4.2 + .35 * np.sin(3 * t + 1) - st * 4.2; led = (st + np.clip((f - .55) / .45, 0, 1) / 4.2)   # 階地
        nz = .32 * np.sin(17 * t + 9 * v) + .22 * np.sin(31 * t - 13 * v + 1) + .15 * np.sin(53 * t + 21 * v) + .3 * np.sin(7 * t + 4 * v); return 29.9 + 2.9 * (.35 * v + .65 * led) + .45 * nz * (v > 0) * np.clip(v * 8, 0, 1), r
    X, Rr = cliff(aa[:, None] * np.ones_like(v), v); V = np.stack([X, Rr * np.sin(t), Rr * np.cos(t)], -1).reshape(-1, 3); ns, nx = X.shape; i, j = np.meshgrid(np.arange(ns - 1), np.arange(nx - 1), indexing='ij'); o = (i * nx + j).ravel(); Fc = np.stack([o, o + 1, o + nx + 1, o + nx], 1)[:, ::-1]
    slope = np.abs(np.diff(X, axis=1) / np.diff(Rr, axis=1)); slope = slope[:-1].ravel(); gm = (slope > .16); b.mesh(V, Fc[~gm], 'M05_cliff'); b.mesh(V + (-.02, 0, 0), Fc[gm], 'M05_scrub')
    b.tube(30.2, 11.6, 33.4, 33.75, A, 120, 'hull_dark'); b.tube(12.1, 7.2, 32.6, 33.6, A, 90, 'M05_shell', .1); b.tube(9.4, 6.6, 31.4, 32.8, A, 90, 'M05_cream', .15); b.tube(9.46, 9.3, 31.8, 32.4, A, 90, 'shipwin'); b.torus(8, .16, 31.35, A, 90, 8, 'M05_sun'); b.lathe([(30, 29.56), (33.5, 30.1)], A, 120, 'M05_drain')
    for e, sg in ((A[0], -1), (A[1], 1)):
        t_ = math.radians(e); xq, rq = cliff(np.full(56, e), vv); Q_ = np.concatenate([np.stack([xq, rq], 1), [(33.4, rq[-1]), (33.4, 30.0), (30, 29.6)]]); tr = S._earclip(Q_); V = np.stack([Q_[:, 0], Q_[:, 1] * math.sin(t_), Q_[:, 1] * math.cos(t_)], 1); b.mesh(V, tr if sg < 0 else tr[:, ::-1], 'soil')
    S.add(b, 'cap_fwd_' + nm, 'endcap', **E); b = Builder()
    for a_, w in ((98, 2.2), (40, 1.3), (165, 1.3), (-55, 2.), (222, 1.3)):
        if not A[0] < a_ < A[1]: continue
        for vlo, vhi in ((.985, .0),):
            u = np.linspace(vlo, vhi, 30); ad = np.linspace(a_ - w, a_ + w, 6); X_, R_2 = cliff(np.repeat(ad[:, None], 30, 1), np.repeat(u[None], 6, 0)); X_ = np.minimum.accumulate(X_, axis=1) * .5 + X_ * .5 - .16; tt = np.radians(ad * .6 + a_ * .4)[:, None]; V = np.stack([X_, R_2 * np.sin(tt), R_2 * np.cos(tt)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(5), np.arange(29), indexing='ij'); o = (i * 30 + j).ravel(); b.mesh(V, np.stack([o, o + 1, o + 31, o + 30], 1), 'M05_fall', True)
    S.add(b, 'fall_fwd_' + nm, 'endcap', **E)
    n = int(26 * (A[1] - A[0])); ad = pn.uniform(A[0] + .5, A[1] - .5, n); u = pn.uniform(.03, .97, n); x_, r_2 = cliff(ad, u); x2, r2_ = cliff(ad, u + .012); ok = (np.abs((x2 - x_) / (r2_ - r_2)) > .16) & (np.min([np.abs(ad - f) for f in (98, 40, 165, -55, 222)], 0) > 2.4)
    S.inst(pine('M05_pine'), (polar(ad, r_2, x_ + .05, True) @ xf(np.zeros((n, 3)), pn.uniform(0, 360, n), pn.uniform(.28, .55, n)))[ok], 'cliff_tree_' + nm, 'endcap', **E)

# ============================================================= 燈光、標籤、視角
for x in (-20, -4, 11, 25): S.light((x, 6.5, -5.5), '#ffe6bd', power=.95, reach=26)
S.anchor('fields', (-14, 12, -26)); S.anchor('lake', (3, 27, 9)); S.anchor('orchard', (14.5, 16, -24)); S.anchor('forest', (24, 14, -25)); S.anchor('farm_towers', (3.4, 1, -24)); S.anchor('nutrient', (4, -22, -17)); S.anchor('endcap', (-29, 17, -8)); S.anchor('climate', (-9.6, 14, 2)); S.anchor('sunline', (8, 0, 5.8))
S.view('hero', target=(0, 0, 0), dist=205, az=-62, el=20)
S.view('cut', target=(0, 0, -2), dist=158, az=-68, el=24, cut=True)
S.view('ex', target=(7, 0, 36), dist=560, az=-68, el=13, explode=1)
S.view('in1', target=(1, 7, -24), dist=34, az=-80, el=24, cut=True)
S.view('in2', target=(-24, 4, -20), dist=42, az=-48, el=20, cut=True)
S.view('in3', target=(20, 12, -20), dist=38, az=-118, el=28, cut=True)
S.view('in4', target=(-16, 9, -26), dist=12, az=-70, el=35, cut=True)
S.view('edge', target=(-24, -26, -11), dist=26, az=-70, el=24, cut=True)
S.view('end', target=(0, 0, 0), dist=200, az=-20, el=14)
