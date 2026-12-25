"""M04 居住艙筒「晨灣」。先跑一次 python blender/modules/M04_tex.py 產生貼圖。"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(sys.modules['shiplib'].__file__)), 'modules'))
import shiplib as S
from shiplib import *
import M04_city as c
from M04_city import K, TAU, hsh, RX, SB, unwarp, warp, water, height, fields, PROTO, TI, sm, noise
rng = np.random.default_rng(4)
for n, e in (('M04_gk', 1.15), ('M04_gc', 1.15), ('M04_bld', 1.5)): S.MATS[n] = dict(color='#ffffff', rough=1, metal=0, tex=n, tile=1, emissive='#ffffff', estr=e)
S.MATS['M04_water'] = dict(color='#3b8ea0', rough=1, metal=.1, tex='water', tile=3, opacity=.45)
S.MATS['M04_leaf'] = dict(color='#93b650', rough=1, metal=0, tex='forest', tile=.8, boost=5.5); S.MATS['M04_leaf2'] = dict(color='#6b9a4c', rough=1, metal=0, tex='forest', tile=.8, boost=5); S.MATS['M04_leaf3'] = dict(color='#e0a24c', rough=1, metal=0, tex='forest', tile=.8, boost=5.5)
S.MATS['M04_fall'] = dict(color='#dcebf0', rough=4, metal=0, tex='water', tile=.7)
S.MATS['M04_tank'] = dict(color='#4f9fc0', rough=.6, metal=0, tex='water', tile=4, emissive='#1d6d90', estr=.25)
G0, G1 = c.GK; KG = (G0, G1); CG = (G1 - 360, G0)
KU = (13.2, 244.9); CU = (KU[1] - 360, KU[0]); KH = (12, 246.1); CH = (KH[1] - 360, KH[0])      # 公用層、壓力殼：越外層越往切口多露一點
def split(k): m = 130.; return [(k[0], m), (m, k[1])]
RAD = lambda a, d: (0, d * math.sin(rad(a)), d * math.cos(rad(a)))
# 拆解距離 (徑向) 與切口段上抬量
LAY = dict(armor=(27, (0, -22, 84), (0, .34)), shield=(20.5, (0, -16, 74), (.08, .44)), bearing=(15.5, (0, -12, 66), (.18, .54)), hull=(11, (0, -8, 58), (.28, .64)), utility=(5.8, (0, -4, 49), (.4, .76)), ground=(0, (0, 0, 40), (.52, .9)))

# ================================================================ 合集貼圖幾何
class AB:
    """直接指定合集 UV 的小型網格。k = 外牆帶 0..6；roof = 屋頂格 0..7"""
    def __init__(s, seed=0): s.V = []; s.Q = []; s.T = []; s.uq = []; s.ut = []; s.g = np.random.default_rng(seed)
    def q(s, P, U): n = len(s.V); s.V += [tuple(p) for p in P]; s.Q.append((n, n + 1, n + 2, n + 3)); s.uq += [tuple(u) for u in U]
    def t(s, P, U): n = len(s.V); s.V += [tuple(p) for p in P]; s.T.append((n, n + 1, n + 2)); s.ut += [tuple(u) for u in U]
    def wall(s, p0, p1, z0, z1, k, ground=True):
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); u = s.g.integers(48) / 48; z = z0; first = ground
        while z < z1 - 1e-6:
            f0 = 0 if first else 1; h = min(z1 - z, (8 - f0) * .04); f1 = f0 + h / .04; v0, v1 = (k + f0 / 8) / 8 + .0004, (k + f1 / 8) / 8 - .0004; u1 = u + L / 1.92
            s.q([(*p0, z), (*p1, z), (*p1, z + h), (*p0, z + h)], [(u, v0), (u1, v0), (u1, v1), (u, v1)]); z += h; first = False; u += s.g.integers(48) / 48
    def roofuv(s, P, i): P = np.asarray(P)[:, :2]; a, b = P.min(0), P.max(0); w = (P - a) / (b - a + 1e-9); return np.c_[(i + .015 + .97 * w[:, 0]) / 8, (7 + .015 + .97 * w[:, 1]) / 8]
    def cap(s, poly, z, i):
        P = [(*p, z) for p in poly]; U = s.roofuv(P, i)
        if len(P) == 4: s.q(P, U)
        else:
            for j in range(1, len(P) - 1): s.t([P[0], P[j], P[j + 1]], [U[0], U[j], U[j + 1]])
    def solid(s, col): return dict(white=(1.10 / 8, 7.10 / 8), grey=(.05 / 8, 7.5 / 8), green=(2.25 / 8, 7.25 / 8), red=(4.5 / 8, 7.52 / 8), slate=(5.5 / 8, 7.52 / 8), sand=(6.2 / 8, 7.2 / 8), wood=(7.08 / 8, 7.5 / 8), pool=(7.5 / 8, 7.66 / 8))[col]
    def poly(s, pts, z0, z1, k, roof=0, ground=True):
        n = len(pts)
        for i in range(n): s.wall(pts[i], pts[(i + 1) % n], z0, z1, k, ground)
        s.cap(pts, z1, roof)
    def box(s, x, y, w, d, z0, z1, k, roof=0, ground=True): s.poly([(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)], z0, z1, k, roof, ground)
    def bit(s, x, y, z, w, d, h, col='white'):
        u = [s.solid(col)] * 4; P = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
        for i in range(4): a, b = P[i], P[(i + 1) % 4]; s.q([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], u)
        s.q([(*p, z + h) for p in P], u)
    def gable(s, x, y, w, d, z0, z1, h, k, roof=4, along='x', ground=True, eave=.008):
        """斜屋頂房子；屋脊沿 along"""
        P = [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)]
        for i in range(4): s.wall(P[i], P[(i + 1) % 4], z0, z1, k, ground)
        e = eave; a, b = w / 2 + e, d / 2 + e; zt = z1 + h; ze = z1 - e * .6; U = lambda n0, n1: [((roof + .05) / 8, (7.03 + 0) / 8), ((roof + .05 + .9 * n0) / 8, 7.03 / 8), ((roof + .05 + .9 * n0) / 8, (7.03 + n1) / 8), ((roof + .05) / 8, (7.03 + n1) / 8)]
        if along == 'x':
            s.q([(x - a, y - b, ze), (x + a, y - b, ze), (x + a, y, zt), (x - a, y, zt)], U(min(1, w * 3), .5)); s.q([(x + a, y + b, ze), (x - a, y + b, ze), (x - a, y, zt), (x + a, y, zt)], U(min(1, w * 3), .5)); g = [((x + w / 2, y - d / 2, z1), (x + w / 2, y + d / 2, z1), (x + w / 2, y, zt)), ((x - w / 2, y + d / 2, z1), (x - w / 2, y - d / 2, z1), (x - w / 2, y, zt))]
        else:
            s.q([(x + a, y - b, ze), (x + a, y + b, ze), (x, y + b, zt), (x, y - b, zt)], U(min(1, d * 3), .5)); s.q([(x - a, y + b, ze), (x - a, y - b, ze), (x, y - b, zt), (x, y + b, zt)], U(min(1, d * 3), .5)); g = [((x - w / 2, y - d / 2, z1), (x + w / 2, y - d / 2, z1), (x, y - d / 2, zt)), ((x + w / 2, y + d / 2, z1), (x - w / 2, y + d / 2, z1), (x, y + d / 2, zt))]
        for q in g: s.t(q, [((.5) / 48, (k + .97 / 8 + .125) / 8)] * 3)
    def build(s, B=None, *at):
        B = B or Builder(); B.uvs = getattr(B, 'uvs', []); m = np.eye(4)
        for a in at: m = m @ a
        with B.at(m): B.mesh(s.V, [np.array(v, int).reshape(-1, w) for v, w in ((s.Q, 4), (s.T, 3)) if v], 'M04_bld')
        B.uvs.append(np.array(s.uq + s.ut)); return B
def fixuv(o, b, mat='M04_bld'):
    """把合集 UV 寫回物件 (只動指定材質的面)"""
    me = o.data; n = len(me.polygons); mi = np.zeros(n, np.int32); lt = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', mi); me.polygons.foreach_get('loop_total', lt); sel = np.repeat(mi == b.names.index(mat), lt); U = np.concatenate(b.uvs); L = me.uv_layers['UVMap'].data; uv = np.zeros(len(L) * 2, np.float32); L.foreach_get('uv', uv); uv = uv.reshape(-1, 2); assert sel.sum() == len(U), (o.name, sel.sum(), len(U)); uv[sel] = U; L.foreach_set('uv', uv.ravel())
def ngon(n, r, r2=None, off=.5): return [(r * math.cos(TAU * (i + off) / n), (r2 or r) * math.sin(TAU * (i + off) / n)) for i in range(n)]
def chamf(w, d, q): a, b = w / 2, d / 2; return [(-a + q, -b), (a - q, -b), (a, -b + q), (a, b - q), (a - q, b), (-a + q, b), (-a, b - q), (-a, -b + q)]

# ================================================================ 建築原型
def protos():
    P = {}
    def new(n, s=0): P[n] = AB(s); return P[n]
    b = new('twA', 1); b.box(0, 0, .72, .72, 0, .16, 3, 2); b.poly(chamf(.46, .46, .07), .16, 2.1, 2, 0, False); b.poly(chamf(.38, .38, .06), 2.1, 2.9, 2, 0, False); b.poly(chamf(.27, .27, .05), 2.9, 3.2, 5, 0, False); b.bit(0, 0, 3.2, .05, .05, .42); b.bit(0, 0, 3.6, .018, .018, .5, 'red')
    for q in (-1, 1): b.bit(q * .28, .24, .16, .08, .08, .05, 'grey')
    b = new('twB', 2); b.poly(ngon(12, .33), 0, .13, 3, 7); z = .13
    for i, h in enumerate((.62, .62, .62, .5)): b.poly(ngon(12, .215 - i * .012), z, z + h, 5, 2, False); z += h; b.poly(ngon(12, .24 - i * .012), z, z + .05, 2, 2, False); z += .05
    b.poly(ngon(12, .14), z, z + .22, 2, 1, False); b.bit(0, 0, z + .22, .02, .02, .4)
    b = new('twC', 3); b.box(0, 0, .72, .60, 0, .12, 0, 2); b.box(-.19, 0, .24, .44, .12, 2.35, 2, 3, False); b.box(.19, 0, .24, .44, .12, 2.85, 3, 3, False); b.box(0, 0, .16, .15, 1.45, 1.55, 2, 2, False); b.box(0, 0, .16, .15, 2.05, 2.15, 2, 2, False); b.bit(-.19, 0, 2.35, .12, .2, .08, 'grey'); b.bit(.19, 0, 2.85, .12, .2, .10, 'grey'); b.bit(.19, .1, 2.95, .015, .015, .35, 'red')
    b = new('twD', 4)
    for w, z0, z1, r in ((.68, 0, .44, 2), (.52, .44, 1.2, 2), (.40, 1.2, 2.0, 0), (.28, 2.0, 2.6, 0), (.16, 2.6, 2.95, 0)): b.box(0, 0, w, w, z0, z1, 4, r, z0 == 0)
    b.bit(0, 0, 2.95, .07, .07, .2, 'sand'); b.bit(0, 0, 3.15, .02, .02, .55, 'white')
    b = new('twE', 5); b.box(0, 0, .72, .56, 0, .10, 5, 7); lens = [(-.30, 0), (-.2, -.10), (0, -.145), (.2, -.10), (.30, 0), (.2, .10), (0, .145), (-.2, .10)]; b.poly([(x * .98, y) for x, y in lens], .10, 2.1, 2, 2, False); b.poly([(x * .72 + .07, y * .92) for x, y in lens], 2.1, 2.55, 2, 2, False); b.poly([(x * .44 + .13, y * .8) for x, y in lens], 2.55, 2.95, 2, 1, False); b.bit(.13, 0, 2.95, .02, .02, .4)
    b = new('ofA', 6); b.box(0, 0, .37, .35, 0, .72, 3, 0); b.box(.04, .03, .25, .24, .72, .92, 3, 0, False); b.bit(-.1, -.1, .72, .07, .07, .05, 'grey')
    b = new('ofB', 7); b.box(0, 0, .79, .31, 0, .34, 2, 2); b.box(-.1, 0, .54, .27, .34, .60, 2, 3, False); b.bit(.25, 0, .34, .1, .12, .05); b.bit(-.1, 0, .6, .14, .1, .05, 'grey')
    def court(b, k, h, roofs, w=.95, d=.74, t=.18, corner=None):
        for i, (x, y, ww, dd) in enumerate(((0, -d / 2 + t / 2, w, t), (0, d / 2 - t / 2, w, t), (-w / 2 + t / 2, 0, t, d - 2 * t), (w / 2 - t / 2, 0, t, d - 2 * t))): b.box(x, y, ww, dd, 0, h[i], k, roofs[i])
    b = new('ctA', 8); court(b, 0, (.24, .24, .20, .24), (2, 3, 7, 0)); b.box(-.385, -.28, .18, .18, .24, .40, 0, 2, False); b.bit(.2, -.28, .24, .07, .07, .045, 'grey'); b.bit(.2, .28, .24, .06, .06, .045, 'grey'); b.bit(0, 0, 0, .16, .10, .03, 'wood')
    b = new('ctB', 9); d, w, t = .74, .95, .17
    for y in (-1, 1): b.gable(0, y * (d - t) / 2, w, t, 0, .20, .07, 1, 4)
    for x in (-1, 1): b.gable(x * (w - t) / 2, 0, t, d - 2 * t, 0, .20 if x > 0 else .16, .07, 1, 4, 'y')
    b.box(.39, -.29, .17, .17, .20, .36, 1, 0, False)
    b = new('ctC', 10); court(b, 4, (.28, .28, .28, .06), (3, 2, 0, 2)); b.box(-.10, 0, .1, .30, 0, .06, 4, 2); b.bit(-.38, 0, .28, .07, .07, .05); b.bit(.1, .28, .28, .09, .06, .045, 'grey')
    b = new('ctD', 11); b.box(-.14, -.28, .67, .18, 0, .28, 0, 7); b.box(-.39, .02, .17, .42, 0, .44, 3, 3); b.box(.14, .28, .67, .18, 0, .24, 6, 2); b.box(.39, -.02, .17, .42, 0, .36, 0, 0); b.bit(-.39, .02, .44, .07, .07, .05, 'grey')
    b = new('brA', 12); b.box(0, 0, .64, .15, 0, .36, 0, 3); b.bit(-.18, 0, .36, .06, .07, .05); b.bit(.18, 0, .36, .06, .07, .05)
    b = new('brC', 13); b.box(0, 0, .64, .15, 0, .30, 4, 2); b.box(.2, 0, .22, .15, .30, .44, 4, 3, False); b.bit(-.15, 0, .30, .06, .07, .05, 'grey')
    b = new('brB', 14); b.box(0, 0, .52, .17, 0, .52, 1, 0); b.bit(.12, 0, .52, .08, .08, .06); b.bit(-.12, 0, .52, .10, .06, .03, 'grey')
    b = new('ptA', 15); b.poly(chamf(.26, .26, .05), 0, .60, 0, 2); b.bit(0, 0, .60, .10, .10, .06, 'grey')
    b = new('ptB', 16); b.box(0, 0, .24, .24, 0, .40, 1, 7); b.box(.02, .02, .18, .18, .40, .62, 1, 3, False)
    b = new('hsA', 17); g = np.random.default_rng(17)
    for r_ in (-1, 1):
        for i in range(4): x = -.26 + i * .175; w, d = .115 + .02 * g.random(), .10 + .02 * g.random(); b.gable(x, r_ * (.13 + .012 * g.random()), w, d, 0, .055 + .03 * (g.random() > .5), .042, int(g.choice([0, 6, 6, 4])), 4, 'x' if g.random() < .7 else 'y')
    b = new('hsB', 18); g = np.random.default_rng(18)
    for r_ in (-1, 1):
        for i in range(3): x = -.235 + i * .235; b.gable(x, r_ * .135, .13, .105, 0, .08, .045, int(g.choice([0, 1, 6])), 5, 'x'); b.gable(x + .055, r_ * .075, .055, .07, 0, .05, .03, 0, 5, 'y')
    for q, nm in enumerate(('odA', 'odB', 'odC')):
        b = new(nm, 20 + q); g = np.random.default_rng(30 + q); W, D = .66, .52; t = .15
        for y in (-1, 1):
            x = -W / 2
            while x < W / 2 - .02:
                w = min(.10 + .08 * g.random(), W / 2 - x);
                if W / 2 - x - w < .07: w = W / 2 - x
                h = .10 + .04 * g.integers(0, 3); b.gable(x + w / 2, y * (D - t) / 2, w, t * (.92 + .1 * g.random()), 0, h, .05, 6, 4 if g.random() < .8 else 5, 'x' if g.random() < .75 else 'y', eave=.003); x += w
        for x in (-1, 1): b.gable(x * (W - .13) / 2, 0, .13, D - 2 * t, 0, .10 + .04 * g.integers(0, 2), .045, 6, 4, 'y', eave=.003)
        if q == 0: b.box(-.05, .02, .06, .06, 0, .34, 4, 0); b.gable(-.05, .02, .07, .07, .34, .345, .09, 4, 5, 'x', False)
    b = new('cpA', 24); b.box(0, .36, 1.28, .22, 0, .16, 1, 3)
    for x in (-.53, 0, .53): b.gable(x, -.08, .20, .66, 0, .14, .06, 1, 4, 'y')
    b.box(0, .36, .13, .13, .16, .62, 4, 0, False); b.gable(0, .36, .15, .15, .62, .625, .16, 4, 5, 'x', False)
    b = new('cpB', 25); b.poly([(x - .22, y) for x, y in ngon(16, .27)], 0, .13, 2, 1); b.poly([(x - .22, y) for x, y in ngon(16, .16)], .13, .20, 2, 2, False); b.box(.30, .18, .40, .50, 0, .24, 3, 3); b.box(.30, -.30, .40, .28, 0, .12, 0, 2)
    b = new('scA', 26); b.box(-.10, .28, .72, .16, 0, .14, 4, 3); b.box(-.39, -.02, .16, .44, 0, .14, 4, 2); b.box(.34, .22, .24, .28, 0, .11, 0, 1); s_ = b.solid; b.bit(.08, -.16, .0, .56, .34, .006, 'red'); b.bit(.08, -.16, .006, .40, .20, .003, 'green')
    b = new('inA', 27)
    b.box(0, 0, 1.26, .98, 0, .12, 3, 0)
    for i in range(5):
        y = -.39 + i * .195; u = b.solid('grey'); w_ = [((.2) / 8, 7.52 / 8)] * 4; X = .58
        b.q([(-X, y + .07, .12), (X, y + .07, .12), (X, y - .09, .20), (-X, y - .09, .20)][::-1], b.roofuv([(-X, y + .07), (X, y + .07), (X, y - .09), (-X, y - .09)][::-1], 3)); b.wall((-X, y - .09), (X, y - .09), .12, .20, 2, False)
    b = new('inB', 28); b.box(-.2, 0, .82, .96, 0, .14, 5, 3); b.box(.42, .26, .36, .40, 0, .22, 3, 0)
    for y in (-.38, -.16, .02): b.poly([(x + .42, yy + y) for x, yy in ngon(8, .085)], 0, .20, 3, 1, False)
    b = new('ghA', 29)
    for x in (-.24, 0, .24): b.gable(x, 0, .22, .14, 0, .03, .035, 2, 1, 'x', False)
    return P
PR = protos()

# ================================================================ 城市建築
def c_keep(s): return (s / K - G0) % 360 < G1 - G0
PL = c.place()
for a, b_ in (('ptA', 'ptB'), ('brA', 'brC')): A = PL[a]; m = hsh((A[:, 0] * 97).astype(int), (A[:, 1] * 89).astype(int)) > .5; PL[a], PL[b_] = A[m], A[~m]
CS = dict(hsB='hsA', odB='odA', odC='odA', brC='brA', ptB='ptA', cpB='cpA', twE='twC', ctD='ctC', inA='inB')
for a, b_ in CS.items(): k = c_keep(PL[a][:, 1]); PL[b_] = np.vstack([PL[b_], PL[a][~k]]); PL[a] = PL[a][k]
PART = {k: v[0] for k, v in PROTO.items()}; PART.update(ptB='housing', brC='housing', inA='utility', inB='utility', ghA='parks')
def cityx(x, s, rot=0, sc=1, dz=0., h=None):
    """(x, 弧長 s) → 筒內地面的座標系；dz 高度"""
    x, s = np.asarray(x, float), np.asarray(s, float); h = np.zeros(x.shape) if h is None else h; n = len(x); sc = np.asarray(sc, float); sc = np.broadcast_to(sc[:, None] if sc.ndim == 1 and len(sc) == n else sc, (n, 3)); return polar(np.degrees(s / R0_), R0_ - h - dz, x, True) @ xf(np.zeros((n, 3)), -np.degrees(np.broadcast_to(rot, n)), sc)
R0_ = c.R0
def keepmask(s, m=.0): e = (np.asarray(s) / K - G0) % 360; return (e > m / K) & (e < G1 - G0 - m / K)
def cityinst(b, M, s, name, part, uv=None):
    k = keepmask(s)
    for q, tag in ((k, 'k'), (~k, 'c')):
        if not q.any(): continue
        cut = tag == 'c'; o = S.inst(b, M[q], f'{name}_{tag}', part, ex=LAY['ground'][1] if cut else None, t=LAY['ground'][2], cut=cut, spin=1)
        if uv: fixuv(o, b)
nb = 0
for nm, A in PL.items():
    if not len(A): continue
    b = PR[nm].build(); cityinst(b, cityx(A[:, 0], A[:, 1], A[:, 2], A[:, 3:6]), A[:, 1], nm, PART[nm], True); nb += len(A)
print('建築總數', nb)

# ---------------------------------------------------------------- 樹
def blob(b, x, y, z, r, h, mat, seg=5, ph=0.):
    a = np.linspace(0, TAU, seg + 1)[:-1] + ph; ring = lambda q, zz: np.c_[x + np.cos(a) * r * q, y + np.sin(a) * r * q, np.full(seg, z + zz * h)]
    V = np.vstack([ring(.80, .12), ring(1., .48), ring(.62, .82), [[x, y, z + h]]]); i = np.arange(seg); j = (i + 1) % seg
    b.mesh(V, [np.vstack([np.stack([i + k * seg, j + k * seg, j + (k + 1) * seg, i + (k + 1) * seg], 1) for k in (0, 1)]), np.stack([i + 2 * seg, j + 2 * seg, np.full(seg, 3 * seg)], 1)], mat, True)
TR = c.scatter_trees(); g = np.random.default_rng(7)
def cone(b, x, y, z, r, h, mat, seg=5): a = np.linspace(0, TAU, seg + 1)[:-1]; i = np.arange(seg); V = np.vstack([np.c_[x + np.cos(a) * r, y + np.sin(a) * r, np.full(seg, z)], [[x, y, z + h]]]); b.mesh(V, np.stack([i, (i + 1) % seg, np.full(seg, seg)], 1), mat, True)
F1 = Builder(); F2 = Builder()
for i in range(5): blob(F1, g.uniform(-.2, .2), g.uniform(-.2, .2), -.01, g.uniform(.09, .15), g.uniform(.14, .24), ('M04_leaf', 'M04_leaf2')[i % 2], 5, g.random())
for i in range(3): blob(F2, g.uniform(-.2, .2), g.uniform(-.2, .2), -.01, g.uniform(.09, .14), g.uniform(.13, .20), ('M04_leaf2', 'M04_leaf3')[i == 0], 5, g.random())
for i in range(4): cone(F2, g.uniform(-.2, .2), g.uniform(-.2, .2), -.01, .07, g.uniform(.22, .32), 'M04_leaf2')
T1 = Builder(); blob(T1, 0, 0, .0, .055, .14, 'M04_leaf', 5)
T2 = Builder(); blob(T2, 0, 0, .02, .05, .14, 'M04_leaf2', 5); 
def trees(A, B1, B2, nm, f, s0, s1):
    n = len(A); h = height(A[:, 0], A[:, 1]); M = cityx(A[:, 0], A[:, 1], g.uniform(0, 6.3, n), g.uniform(s0, s1, n), 0, h); k = g.random(n) < f
    cityinst(B1, M[k], A[k, 1], nm + 'a', 'parks'); cityinst(B2, M[~k], A[~k, 1], nm + 'b', 'parks')
def edgeok(A): e = (A[:, 1] / K - G0) % 360; e = np.minimum(np.minimum(e, 360 - e), abs(e - (G1 - G0))) * K; return A[e > .28]
trees(edgeok(np.vstack([TR['big'], TR['small']])), F1, F2, 'forest', .62, .8, 1.35); trees(edgeok(np.vstack([TR['street'], TR['yard']])), T1, T2, 'tree', .7, .8, 1.35)

# ================================================================ 地面與水面
def ground(a0, a1, tex, tag):
    nx = 177; s0, s1 = a0 * K, a1 * K; ns = int((s1 - s0) / .44) + 1; xs = np.linspace(-38.05, 38.05, nx); ss = np.linspace(s0, s1, ns); X, Q = np.meshgrid(xs, ss, indexing='ij'); h = height(X.ravel(), Q.ravel()).reshape(X.shape); r = R0_ - h; t = Q / R0_
    V = np.stack([X, r * np.sin(t), r * np.cos(t)], -1).reshape(-1, 3); i, j = [v.ravel() for v in np.meshgrid(np.arange(nx - 1), np.arange(ns - 1), indexing='ij')]; o = i * ns + j; Fq = np.stack([o, o + 1, o + ns + 1, o + ns], 1)
    b = Builder(); b.mesh(V, Fq, tex, True); uv = np.stack([(X + 40) / 80, (Q - s0) / (s1 - s0)], -1).reshape(-1, 2); b.uvs = [uv[Fq.ravel()]]
    # 切面：土層＋混凝土箱型樓板
    for q, ang in ((0, a0), (-1, a1)):
        tt = rad(ang); P0 = np.c_[xs, r[:, q] * math.sin(tt), r[:, q] * math.cos(tt)]; P1 = np.c_[xs, np.full(nx, 29.34 * math.sin(tt)), np.full(nx, 29.34 * math.cos(tt))]; k = np.arange(nx - 1); f = np.stack([k, k + 1, k + 1 + nx, k + nx], 1); b.mesh(np.vstack([P0, P1]), f if q == 0 else f[:, ::-1], 'soil')
    b.tube(29.7, 29.34, -38.3, 38.3, (a0, a1), 150, 'concrete')
    aa = np.arange(math.ceil(a0 / 6) * 6, a1, 6.) ; b.boxes(polar(aa, 29.68, 0), (76.4, .5, .12), 'concrete')
    cut = tag == 'c'; ob = S.add(b, 'ground_' + tag, 'ground', ex=LAY['ground'][1] if cut else None, t=LAY['ground'][2], cut=cut, spin=1); fixuv(ob, b, tex)
    # 水面
    st = .3; xs = np.arange(-38.05, 38.06, st); ss = np.linspace(s0, s1, int((s1 - s0) / st)); X, Q = np.meshgrid(xs, ss, indexing='ij'); w = water(X.ravel(), Q.ravel()).reshape(X.shape) < .02; qd = w[:-1, :-1] | w[1:, :-1] | w[:-1, 1:] | w[1:, 1:]; i, j = np.where(qd); n_ = len(ss); o = i * n_ + j; Fq = np.stack([o, o + 1, o + n_ + 1, o + n_], 1); u, inv = np.unique(Fq, return_inverse=True); t = Q / R0_; V = np.stack([X, 29.035 * np.sin(t), 29.035 * np.cos(t)], -1).reshape(-1, 3)[u]
    b = Builder(); b.cyl_uv = 29.; b.mesh(V, inv.reshape(-1, 4), 'M04_water', True); S.add(b, 'water_' + tag, 'water', ex=LAY['ground'][1] if cut else None, t=LAY['ground'][2], cut=cut, spin=1)
ground(G0, G1, 'M04_gk', 'k'); ground(G1 - 360, G0, 'M04_gc', 'c')

# ================================================================ 橋、電車、船
def surf(x, s, dz=0.): t = np.asarray(s) / R0_; r = R0_ - dz; return np.stack(np.broadcast_arrays(x, r * np.sin(t), r * np.cos(t)), -1)
def strip(b, P, hw, z0, z1, mat, off=0.):
    """沿 (x,s) 折線的板條：半寬 hw，高度 z0..z1 (朝軸心為正)，off = 橫向偏移"""
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; n = np.c_[-d[:, 1], d[:, 0]]; m = len(P); z0 = np.broadcast_to(z0, m); z1 = np.broadcast_to(z1, m)
    A, B_ = P + n * (off + hw), P + n * (off - hw); V = np.vstack([surf(A[:, 0], A[:, 1], z1), surf(B_[:, 0], B_[:, 1], z1), surf(B_[:, 0], B_[:, 1], z0), surf(A[:, 0], A[:, 1], z0)]); k = np.arange(m - 1); F_ = []
    for a in range(4): q = (a + 1) % 4; F_.append(np.stack([a * m + k, q * m + k, q * m + k + 1, a * m + k + 1], 1)[:, ::-1])
    F_.append(np.array([[0, m, 2 * m, 3 * m], [4 * m - 1, 3 * m - 1, 2 * m - 1, m - 1]])); b.mesh(V, np.vstack(F_), mat)
def lines():
    """全部主幹道中心線 (x, s, 半寬)"""
    out = []
    for i in range(6 + 1): v = np.arange(SB[0], SB[0] + c.C, .25); out.append((*unwarp(np.full(len(v), RX[i]), v), c.RINGW, ('ring', i)))
    for j in range(14): v = np.arange(-37.4, 37.5, .25); out.append((*unwarp(v, np.full(len(v), SB[j])), c.MAINW, ('aven', j)))
    v = np.arange(-37, 37, .2); s = c.HEL[1] + c.HEL[0] * v; F = fields(v, s); q = np.where(np.isin(F['ty'], [TI['park'], TI['forest'], TI['sport']]) & (F['w'] > .4), np.nan, s); out.append((v, q, .16, ('hel', 0))); return out
LN = lines(); BR = {'k': Builder(), 'c': Builder()}; big = None; tram = []
for x, s, hw, id_ in LN:
    w = water(x, np.nan_to_num(s)); on = (w < .16) & ~np.isnan(s) & (np.abs(x) < 38); k = 0; n = len(x)
    while k < n:
        if not on[k]: k += 1; continue
        e = k
        while e + 1 < n and on[e + 1]: e += 1
        a, b_ = max(0, k - 1), min(n - 1, e + 1); P = np.c_[x[a:b_ + 1], s[a:b_ + 1]]; k = e + 1
        if len(P) < 3 or np.isnan(P).any(): continue
        ks = keepmask(P[:, 1]); 
        if ks.any() and not ks.all(): continue
        b = BR['k' if ks.all() else 'c']; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = L / L[-1]; arch = .05 + .10 * np.sin(np.pi * q) * min(1, L[-1] / 4); hw2 = hw * .72
        strip(b, P, hw2, arch - .035, arch, 'road'); strip(b, P, hw2 * .12, arch, arch + .012, 'grass')
        for sg in (-1, 1): strip(b, P, .018, arch - .05, arch + .03, 'frame_white', sg * hw2); strip(b, P, .010, arch + .03, arch + .042, 'light_warm', sg * hw2)
        long = id_ == ('ring', 2) and L[-1] > 6; 
        for d in np.arange(.5, L[-1] - .3, .75):
            i = int(np.searchsorted(L, d)); m = polar(math.degrees(P[i, 1] / R0_), 29.1, P[i, 0], True)
            with b.at(m): b.box((.10, hw2 * 1.5, .07 + arch[i]), (0, 0, 0), 'frame_white', base=True)
        if long: big = (P, L, arch, hw2)
if big:   # 晨灣大橋：兩座塔的斜張橋
    P, L, arch, hw2 = big; b = BR['k']
    for f in (.27, .70):
        i = int(np.searchsorted(L, f * L[-1])); top = surf(P[i, 0], P[i, 1], 1.55); 
        for sg in (-1, 1): foot = surf(P[i, 0] + sg * hw2 * 1.25, P[i, 1], -.05); b.beam(foot, surf(P[i, 0] + sg * hw2 * .35, P[i, 1], 1.55), .07, .09, 'frame_white'); 
        b.box((.2, .1, .1), top, 'frame_white')
        for dz in (.5, 1.1): b.beam(surf(P[i, 0] - hw2 * .9, P[i, 1], dz), surf(P[i, 0] + hw2 * .9, P[i, 1], dz), .05, .06, 'frame_white')
        for q in np.r_[-2.4:-.2:.32, .3:2.5:.32]:
            j = int(np.clip(np.searchsorted(L, L[i] + q), 0, len(P) - 1))
            for sg in (-1, 1): b.rod(surf(P[j, 0] + sg * hw2, P[j, 1], arch[j]), surf(P[i, 0] + sg * hw2 * .4, P[i, 1], 1.5 - abs(2.5 - abs(q)) * .22), .008, 3, 'frame_white', caps=False)
for k, b in BR.items():
    if b.V: S.add(b, 'bridges_' + k, 'ground', ex=LAY['ground'][1] if k == 'c' else None, t=LAY['ground'][2], cut=k == 'c', spin=1)
# 電車：跑在大道中央綠帶兩側的軌道
p = Builder(); 
for i in (-1, 0, 1): p.box((.145, .028, .034), (i * .155, 0, .004), 'paint_white', base=True); p.box((.146, .029, .012), (i * .155, 0, .018), 'light_warm', base=True)
Xs, Ss, Rs = [], [], []
for x, s, hw, id_ in LN[:-1]:
    d = np.arctan2(np.gradient(s), np.gradient(x)); k = np.arange(int(g.integers(4, 12)), len(x) - 2, 1); k = k[g.random(len(k)) < .045]; o = np.where(g.random(len(k)) < .5, .032, -.032); w = water(x[k], s[k]); ok = (w > .3) & (np.abs(x[k]) < 37.3); k, o = k[ok], o[ok]; Xs.append(x[k] - np.sin(d[k]) * o); Ss.append(s[k] + np.cos(d[k]) * o); Rs.append(d[k])
Xs, Ss, Rs = map(np.concatenate, (Xs, Ss, Rs)); cityinst(p, cityx(Xs, Ss, Rs, 1, .004), Ss, 'tram', 'ground')
# 湖上船隻
p = Builder(); p.prism([(-.07, -.022), (.045, -.022), (.085, 0), (.045, .022), (-.07, .022)], .022, 'paint_white', .004); p.box((.06, .028, .018), (-.015, 0, .022), 'glass_dark', base=True)
p2 = Builder(); p2.prism([(-.05, -.014), (.03, -.014), (.06, 0), (.03, .014), (-.05, .014)], .014, 'paint_white'); p2.mesh([(-.045, .004, .02), (.03, 0, .02), (-.005, 0, .16), (.03, 0, .02), (.058, 0, .015), (.0, 0, .14)], np.array([[0, 1, 2], [3, 4, 5]]), 'paint_white'); p2.mesh([(-.045, .004, .02), (.03, 0, .02), (-.005, 0, .16)], np.array([[2, 1, 0]]), 'paint_white')
X = g.uniform(-38, 38, 9000); Q = g.uniform(0, c.C, 9000); w = water(X, Q); L_ = np.minimum.reduce([abs(warp(X, Q)[0] - r) for r in RX]); ok = (w < -.28) & (L_ > .5) & ((w < -1) | (g.random(9000) < .5)); X, Q = X[ok][:110], Q[ok][:110]; k = g.random(len(X)) < .4
cityinst(p, cityx(X[k], Q[k], g.uniform(0, 6.3, k.sum()), g.uniform(.9, 1.6, k.sum()), -.04), Q[k], 'boat', 'water'); cityinst(p2, cityx(X[~k], Q[~k], g.uniform(0, 6.3, (~k).sum()), g.uniform(1.0, 1.7, (~k).sum()), -.04), Q[~k], 'sail', 'water')

# ================================================================ 地標
def loc(x, a, rot=0): return polar(a, R0_, x, True) @ R('z', rot)
b = AB(77); B = Builder(); x0, a0 = c.LANDMARK[0][:2]
b.poly(ngon(24, .55), 0, .10, 3, 6); z = .10
for i, (r, h) in enumerate(((.36, .9), (.33, .9), (.295, .9), (.255, .8), (.21, .7), (.16, .5))): b.poly(ngon(8, r, off=.5 * (i % 2)), z, z + h, 2 if i % 2 == 0 else 5, 2, False); z += h; b.poly(ngon(16, r * 1.12), z, z + .05, 3, 2, False); z += .05
b.bit(0, 0, z, .06, .06, .3); b.bit(0, 0, z + .3, .022, .022, .55, 'red'); b.build(B, loc(x0, a0))
with B.at(loc(x0, a0)):
    for i in range(8): a = TAU * i / 8; B.beam((.62 * math.cos(a), .62 * math.sin(a), 0), (.30 * math.cos(a), .30 * math.sin(a), 1.9), .035, .05, 'frame_white')
o = S.add(B, 'dawn_tower', 'downtown', spin=1); fixuv(o, B); S.anchor('downtown', loc(x0, a0)[:3, 3] * [1, .85, .85])
# 音樂廳：湖面平台上的殼形屋頂
B = Builder()
with B.at(loc(-1.55, 129.2, 25), T(0, 0, -.05)):
    with B.at(R('y', -90)): B.cyl(1.05, 0, .09, 40, 'concrete', .02); B.cyl(.98, .09, .10, 40, 'sand')
    for i, (x, r, tilt) in enumerate(((-.55, .30, 34), (-.22, .42, 38), (.18, .52, 42), (.55, .34, -38))):
        with B.at(T(x, 0, .10), R('y', tilt), Sc(.72, .62, 1)): B.sphere(r, (0, 0, 0), 26, 'paint_white', a=(-92, 92), t=.018)
    for i in range(5): B.box((.04, 1.1 - i * .12, .02), (-1.0 + i * .05, 0, .10 + i * .0), 'concrete', base=True)
    B.box((1.4, .5, .07), (0, 0, .10), 'glass_dark', base=True); B.box((1.42, .52, .012), (0, 0, .12), 'light_warm', base=True)
# 碼頭棧橋
for a in np.linspace(121, 142, 60):
    xs = np.arange(2.5, -6, -.05); w = water(xs, np.full(len(xs), a * K)); i = np.where(w < 0)[0]
    if len(i) == 0 or a % 1.4 > .5 or 127 < a < 131.5: continue
    x = xs[i[0]]; B.boxes(polar(np.array([a]), 29.0, np.array([x - .30]), True), (.75, .05, .015), 'wood'); B.boxes(polar(a + np.array([-.2, -.2, .2, .2]), 29.03, x - np.array([.35, .55, .35, .55]), True), (.07, .16, .03), 'paint_white')
WF = B
# 體育場
xs, ss = unwarp(np.array([19.8 + 1.0]), np.array([(SB[5] + SB[6]) / 2 - .4])); B = Builder(); sa = math.degrees(ss[0] / R0_)
with B.at(loc(xs[0], sa, 8)):
    with B.at(R('y', -90)):
        B.cyl(1.75, .002, .012, 56, 'concrete')
    with B.at(Sc(1.28, 1, 1), R('y', -90)):
        B.lathe([(.012, .62), (.05, .62), (.32, .98), (.36, 1.04), (.30, 1.10), (.012, 1.02)], seg=64, mat='concrete', sharp=20)
        for i, r in enumerate(np.linspace(.65, .96, 7)): B.tube(r + .035, r, .05 + (r - .62) * .75, .075 + (r - .62) * .75, seg=48, mat=('paint_blue', 'paint_blue')[i % 2] if i % 3 else 'paint_white')
        B.lathe([(.42, .80), (.47, 1.16), (.455, 1.16), (.405, .80)], seg=64, mat='paint_white', closed=True); B.tube(.815, .80, .385, .40, seg=48, mat='light_white')
        for i in range(32):
            with B.at(R('x', i * 11.25)): B.rod((.02, 0, 1.12), (.46, 0, 1.13), .012, 4, 'paint_white', caps=False)
    B.box((1.15, .74, .01), (0, 0, .012), 'grass', base=True); B.box((1.0, .60, .004), (0, 0, .022), 'grass', base=True)
    for y in (-.30, .30): B.box((1.0, .012, .003), (0, y, .026), 'paint_white', base=True)
    for x in (-.5, 0, .5): B.box((.012, .60, .003), (x, 0, .026), 'paint_white', base=True)
S.add(B, 'stadium', 'campus', spin=1)
# 中央公園的溫室穹頂
B = Builder()
for x, a, r in ((11.2, 78.4, .62), (12.3, 80.0, .45), (10.4, 80.8, .38)):
    with B.at(loc(x, a), T(0, 0, float(height(np.array([x]), np.array([a * K]))[0])), R('y', -90)):
        f = np.linspace(0, 90, 7); prof = [(r * math.sin(rad(q)) * .8, r * math.cos(rad(q))) for q in f]; B.lathe(prof[::-1], seg=20, mat='glass_frost'); B.torus(r, .02, 0, seg=28, tube=6, mat='frame_white'); B.cyl(r * .85, 0, r * .3, 14, 'M04_leaf', r * .1, r * .5)
        for q in range(10):
            with B.at(R('x', q * 36)): B.pipe([(p[0], 0, p[1]) for p in prof], .008, 4, 'frame_white')
        for q in (2, 4): B.torus(prof[q][1], .007, prof[q][0], seg=24, tube=4, mat='frame_white')
S.add(B, 'domes', 'parks', spin=1)

# ================================================================ 端蓋：階梯式山坡社區
NS, TR_, RI = 34, .17, .515
FALL = {1: (97, 300), -1: (117, 300)}
def endcap(sg, a0, a1, tag):
    b = Builder(); q = AB(40 + sg); m0 = Sc(sg, 1, 1); st = 2.; na = int(round((a1 - a0) / st)); A = np.linspace(a0, a1, na + 1); tr = []; X0 = 38.0
    pos = lambda x, r, a: (sg * x, r * math.sin(rad(a)), r * math.cos(rad(a)))
    def face(P, mat, uv=None):
        P = P if sg > 0 else P[::-1]
        if mat == 'M04_bld': uv = uv if sg > 0 else uv[::-1]; q.q(P, uv)
        else: b.mesh(P, np.array([[0, 1, 2, 3]]), mat)
    for k in range(NS):
        r0 = 29. - k * RI; r1 = r0 - RI; x = X0 + k * TR_
        for i in range(na):
            a, a_ = A[i], A[i + 1]; am = (a + a_) / 2; fd = min(abs((am - f + 180) % 360 - 180) for f in FALL[sg]) * r0 / 57.3
            n = float(noise(np.array(k * .55 + (20 if sg > 0 else -20)), np.array(am * K), 7, 81, 2)); L = r0 * rad(a_ - a); road = k % 11 == 10
            P = [pos(x, r0, a), pos(x, r0, a_), pos(x, r1, a_), pos(x, r1, a)][::-1]
            if fd < .62: face(P, 'M04_fall' if sg > 0 or k < 1 else 'forest')
            elif fd < 1.7 or n > .60: face([pos(x - .10, r0, a), pos(x - .10, r0, a_), pos(x, r1, a_), pos(x, r1, a)][::-1], 'grass' if noise(np.array(k * .5 + 33.), np.array(am * K), 3.2, 83, 2) > .52 else 'forest'); tr += [(x + g.uniform(-.02, .12), r1, a + g.random() * st) for _ in range(3 if k < 26 else 1)]
            else:
                sty = [0, 4, 6, 1, 3, 0][int(hsh(np.array([int(am // 14), k // 5, sg + 3]))[0] * 5.99)]; u = (i * 5 % 48) / 48; v0 = (sty + .125) / 8 if k else sty / 8; face(P, 'M04_bld', [(u, v0 + .0004), (u + L / 1.92, v0 + .0004), (u + L / 1.92, (sty + 1) / 8 - .0004), (u, (sty + 1) / 8 - .0004)][::-1] if False else [(u, (sty + 1) / 8 - .0004), (u + L / 1.92, (sty + 1) / 8 - .0004), (u + L / 1.92, v0 + .0004), (u, v0 + .0004)])
                if g.random() < .5: tr.append((x + .11, r1, a + g.random() * st))
            # 平台
            t_ = 'M04_fall' if fd < .5 and sg > 0 else None if road else 'grass'; tp = [pos(x, r1, a), pos(x, r1, a_), pos(x + TR_, r1, a_), pos(x + TR_, r1, a)][::-sg]
            if t_ is None: q.q(tp, [q.solid('grey')] * 4)
            else: b.mesh([pos(x, r1, a), pos(x, r1, a_), pos(x + TR_, r1, a_), pos(x + TR_, r1, a)][::sg], np.array([[0, 1, 2, 3]])[:, ::-1], t_)
            if road: b.boxes(polar(np.array([am]), r1, sg * (x + .01), True), (.012, L * .96, .03), 'light_warm')
    x = X0 + NS * TR_; r = 29 - NS * RI                                       # x=43.78 r=11.49
    with b.at(m0):
        n = 18; prof = [(X0 + .0, 30.3), (X0 + 1.2, 30.0), (x + .25, r + .2)]; b.lathe(prof, (a0, a1), 180, 'hull_grey')
        for w in range(6): f = w / 5; b.tube(30 - f * 18.2 + .2, 30 - f * 18.2 - .45, 38.7 + f * 5.1, 39.0 + f * 5.1, (a0, a1), 120, 'hull_grey')
        b.tube(r + .05, 7.0, x, x + .25, (a0, a1), 96, 'hull_white'); b.tube(r - .5, r - .9, x - .06, x, (a0, a1), 96, 'light_warm'); b.tube(9.9, 9.5, x - .30, x, (a0, a1), 96, 'hull_white', .05); b.tube(8.6, 7.0, x - .55, x, (a0, a1), 72, 'hull_grey', .1); b.tube(7.0, 6.6, x - .9, x + .3, (a0, a1), 72, 'hull_grey', .08)
        for a in np.arange(math.ceil((a0 + 4) / 15) * 15, a1 - 3, 15): b.boxes(polar(np.array([a]), 7.05, x - .32), (.3, .5, 3.6), 'hull_grey')
        for q_, tt in enumerate((a0, a1)):       # 切面
            Pp = [(X0, 29.)]
            for k in range(NS): r1 = 29 - (k + 1) * RI; Pp += [(X0 + k * TR_, r1), (X0 + (k + 1) * TR_, r1)]
            Pp += [(x + .25, r + .2), (X0 + 1.2, 30.), (X0, 30.3)]; Pp = np.array(Pp); f = S._earclip(Pp); V = np.stack([Pp[:, 0], Pp[:, 1] * math.sin(rad(tt)), Pp[:, 1] * math.cos(rad(tt))], 1); b.mesh(V, f if q_ == 0 else f[:, ::-1], 'hull_grey')
        for a in np.arange(math.ceil((a0 + 5) / 30) * 30 + 10, a1 - 5, 30):     # 斜坡纜車軌道
            P0 = polar(a, 28.9, X0 - .12)[:3, 3]; P1 = polar(a, r + .2, x - .12)[:3, 3]; b.beam(P0, P1, .16, .05, 'hull_grey'); b.beam(P0 * [1, .998, .998] - [.03, 0, 0], P1 - [.03, 0, 0], .04, .05, 'light_warm')
            for f in (.25, .62): b.box((.16, .16, .34), P0 + (P1 - P0) * f - [.08, 0, 0], 'paint_orange', .02)
    q.build(b); cut = tag == 'c'; ex = (sg * 13, 0, 0) if not cut else (sg * 13, 0, 40); o = S.add(b, f'endcap_{sg}{tag}', 'endcap', ex=ex, t=(.5, .92), cut=cut, spin=1); fixuv(o, b)
    tr = np.array(tr); tr = tr[(np.minimum(abs(tr[:, 2] - a0), abs(tr[:, 2] - a1)) > .4)]; S.inst(T1, polar(tr[:, 2], tr[:, 1], sg * tr[:, 0], True) @ xf(np.zeros((len(tr), 3)), 0, g.uniform(.9, 1.7, len(tr))), f'endtree_{sg}{tag}', 'endcap', ex=ex, t=(.5, .92), cut=cut, spin=1)
for sg in (1, -1): endcap(sg, *KG, 'k'); endcap(sg, *CG, 'c')
# 下游取水口：河水在船尾端被抽回公用層，再送到船頭端
for a in FALL[-1]:
    cut = a == 300; B = Builder() if cut else WF
    with (B.at(loc(-37.6, a))):
        for y in (-1.25, 1.25): B.box((.9, .35, .55), (0, y, -.1), 'concrete', .04, base=True)
        B.box((.7, 2.6, .16), (0, 0, .40), 'concrete', .03, base=True); B.box((.5, 2.2, .1), (0, 0, .56), 'glass_dark', .02, base=True); cut or B.box((.52, 2.22, .025), (0, 0, .60), 'light_warm', base=True)
        for y in np.linspace(-1, 1, 9): B.box((.08, .03, .5), (.22, y, -.1), 'concrete', base=True)
        B.box((.06, 2.4, .5), (-.1, 0, -.1), 'glass_dark', base=True)
    S.add(B, f'intake_{a}', 'water', ex=LAY['ground'][1] if cut else None, t=LAY['ground'][2], cut=cut, spin=1)

# ================================================================ 中央光軸與輻條電梯
b = Builder(); seg = 6
for i in range(8):
    p = polar(i * 45 + 22.5, 4.95)[:3, 3]
    for k in range(seg): xa = -37 + k * 74 / seg + .35; xb = xa + 74 / seg - .7; b.rod((xa, p[1], p[2]), (xb, p[1], p[2]), .30, 12, 'sun_tube')
S.add(b, 'sun', 'suntube', ex=(0, 0, 0), t=(0, 1))
b = Builder()
for k in range(seg + 1):
    x = -37 + k * 74 / seg; b.tube(5.45, 4.45, x - .25, x + .25, seg=64, mat='frame_white', bevel=.06); b.tube(4.45, 4.2, x - .5, x + .5, seg=48, mat='hull_dark', bevel=.05)
    for a in range(0, 360, 45): b.boxes(polar(np.array([a]), 3.4, x), (.25, .22, .9), 'frame')
for i in range(8):
    a = i * 45; p = polar(a, 5.0)[:3, 3]; b.rod((-37, p[1], p[2]), (37, p[1], p[2]), .10, 8, 'copper'); p = polar(a, 4.5)[:3, 3]; b.rod((-37, p[1], p[2]), (37, p[1], p[2]), .06, 6, 'frame_white')
    with b.at(R('x', -(i * 45 + 22.5))):
        b.mesh([(-36.6, -.55, 4.5), (36.6, -.55, 4.5), (36.6, 0, 4.38), (-36.6, 0, 4.38), (-36.6, .55, 4.5), (36.6, .55, 4.5)], np.array([[0, 1, 2, 3], [3, 2, 5, 4]]), 'foil_silver')
S.add(b, 'sun_frame', 'suntube')
SPK = [(1, (37, 168, 291.5)), (3, (66, 197, 320)), (5, (90.5, 219.5, 346))]
for tag in 'kc':
    b = Builder()
    for i, As in SPK:
        for a in As:
            if (tag == 'k') != bool(keepmask(np.array([a * K]))[0]): continue
            X, Q = unwarp(np.array([RX[i]]), np.array([a * K])); x = float(X[0]); a_ = math.degrees(Q[0] / R0_); m = polar(a_, R0_, x, True)
            with b.at(m):
                L = 29 - 6.5
                with b.at(R('y', -90)): b.cyl(.55, 0, .12, 28, 'hull_white', .02); b.lathe([(.12, .42), (.30, .40), (.55, .20), (.9, .13)], seg=24, mat='frame_white'); b.tube(.43, .40, .16, .22, seg=24, mat='light_warm'); b.lathe([(.9, .10), (L, .10)], seg=10, mat='glass_dark')
                for q in range(3): t = TAU * q / 3; b.rod((.13 * math.cos(t), .13 * math.sin(t), .5), (.13 * math.cos(t), .13 * math.sin(t), L), .028, 5, 'frame_white', caps=False)
                for z in np.arange(1.5, L, 1.5): b.box((.30, .30, .05), (0, 0, z), 'frame_white')
                for z in (4., 9.5, 17.): b.box((.24, .24, .42), (0, 0, z), 'paint_orange', .04)
                b.box((.9, .9, .5), (0, 0, L - .1), 'hull_white', .1)
                for q in range(4):          # 拉索
                    t = TAU * (q + .5) / 4; b.rod((math.cos(t) * 2.2, math.sin(t) * 2.2, .04), (0, 0, 12.), .012, 3, 'frame_white', caps=False)
    S.add(b, 'spokes_' + tag, 'suntube', ex=(0, 0, 0) if tag == 'k' else LAY['ground'][1], t=LAY['ground'][2], cut=tag == 'c', spin=1)
b = Builder()
for i, _ in SPK: x = RX[i]; b.tube(6.75, 6.25, x - .5, x + .5, seg=72, mat='hull_grey', bevel=.08); b.tube(6.82, 6.75, x - .08, x + .08, seg=72, mat='accent'); b.tube(6.2, 5.55, x - .8, x + .8, seg=64, mat='steel', bevel=.05)
S.add(b, 'spoke_ring', 'suntube', spin=1)
S.anchor('suntube', (-8, -3, 5)); 

# ================================================================ 地下公用層 (r 29.75–30.4)
def layer(name, part, ks, fn, mats_ext=False):
    """把一層分成 上/下 兩片保留段 + 一片切口段"""
    d, up, t = LAY[name]
    for i, k in enumerate(split(ks[0])): b = Builder(); fn(b, *k, i); S.add(b, f'{name}_{i}', part, ex=RAD((70, 190)[i], d), t=t, spin=1, ext=mats_ext)
    b = Builder(); fn(b, *ks[1], 2); S.add(b, f'{name}_c', part, ex=up, t=t, spin=1, cut=True, ext=mats_ext)
def util(b, a0, a1, i):
    g = np.random.default_rng(60 + i); sp = a1 - a0
    for x in np.arange(-36, 36.1, 6): b.ring_frame(30.42, .28, .62, x, (a0, a1), 150, 'frame', holes=0)
    aa = np.arange(math.ceil(a0 / 5) * 5, a1 - .3, 5.)
    for n, a in enumerate(aa):               # 縱向主管：清水、回收水、電力、資料、真空垃圾管
        m, r = (('accent_blue', .15), ('copper', .07), ('steel', .11), ('steel', .12), ('copper', .08), ('frame_white', .13))[(n + i) % 6]; p = polar(a + 1.2, 30.08)[:3, 3]; b.rod((-37.4, p[1], p[2]), (37.4, p[1], p[2]), r, 8, m); p = polar(a + 1.75, 30.16)[:3, 3]; b.rod((-37.4, p[1], p[2]), (37.4, p[1], p[2]), .05, 6, ('steel', 'copper')[n % 2])
    for x in RX[[1, 3, 5]]: b.lathe([(x - .19, 30.0), (x - .13, 30.2), (x + .13, 30.2), (x + .19, 30.0), (x + .13, 29.84), (x - .13, 29.84)], (a0 + .05, a1 - .05), 150, 'frame_white', closed=True)     # 環城捷運隧道
    for j in range(14):                      # 縱向捷運
        a = SB[j] / K; a = a if a0 < a < a1 else a - 360
        if a0 + .6 < a < a1 - .6: p = polar(a, 30.04)[:3, 3]; b.rod((-37.2, p[1], p[2]), (37.2, p[1], p[2]), .19, 10, 'frame_white')
        for x in RX:
            if a0 + 1.2 < a < a1 - 1.2: 
                with b.at(polar(a, 29.82, np.clip(x, -36.6, 36.6))): b.box((1.5, 1.1, .5), (0, 0, 0), 'frame_white', base=True); b.box((1.3, 1.14, .07), (0, 0, .28), 'light_warm', base=True)
    n = int(sp * 2.4); a = g.uniform(a0 + 1.5, a1 - 1.5, n); x = g.uniform(-36.5, 36.5, n)                 # 機房、儲槽
    for a_, x_ in zip(a[:n // 2], x[:n // 2]):
        with b.at(polar(a_, 29.75, x_)): w, d = g.uniform(.6, 1.7), g.uniform(.5, 1.1); b.box((w, d, .42), (0, 0, 0), ('tech', 'tech', 'frame_white')[g.integers(3)], base=True); b.box((w * .7, d * .6, .07), (0, 0, .42), 'tech', base=True)
    for a_, x_ in zip(a[n // 2:], x[n // 2:]):
        with b.at(polar(a_, 30.05, x_)):
            for y in (-.3, 0, .3): b.cyl(.13, -.45, .45, 8, ('steel', 'accent_blue', 'frame_white')[int(x_ * 7) % 3], .04) if False else None; b.rod((-.45, y, 0), (.45, y, 0), .13, 8, ('steel', 'accent_blue', 'frame_white')[int(abs(x_) * 7) % 3])
layer('utility', 'utility', (KU, CU), util)

# ================================================================ 旋轉壓力殼、軸承、屏蔽水層
def hull(b, a0, a1, i):
    b.tube(31.05, 30.5, -38.2, 38.2, (a0, a1), 150, 'shipwin')
def hullrib(b, a0, a1, i):
    for x in np.arange(-34, 34.1, 4): b.tube(31.18, 31.0, x - .16, x + .16, (a0, a1), 120, 'hull_dark', .04)
    aa = np.arange(math.ceil(a0 / 10) * 10, a1 - .5, 10.); b.boxes(polar(aa, 31.0, 0), (76, .3, .16), 'hull_dark')
    n = int((a1 - a0) * 1.6); b.greeble(31.02, -37, 37, (a0 + .6, a1 - .6), n, (.3, 1.6), (.06, .16), ('hull_dark',), 70 + i)
layer('hull', 'hull', (KH, CH), hull, True); layer('hull', 'hull', (KH, CH), hullrib)
for o in S.ST.objs:
    if o.name.startswith('hull_1'): o['ext'] = False        # 外觀 draw call 上限 60
BX = (-34, -17, 0, 17, 34)
def bear_s(b, a0, a1, i):
    for x in BX: b.tube(32.15, 31.72, x - .95, x + .95, (a0, a1), 150, 'hull_grey', .06); b.tube(31.74, 31.60, x - .7, x - .1, (a0, a1), 150, 'copper'); b.tube(31.74, 31.60, x + .1, x + .7, (a0, a1), 150, 'copper')
    aa = np.arange(math.ceil((a0 + .6) / 3) * 3, a1 - .5, 3.)
    for x in BX: b.boxes(polar(aa, 32.12, x), (1.5, .9, .13), 'hull_grey')
def bear_r(b, a0, a1, i):
    aa = np.arange(math.ceil((a0 + .6) / 2) * 2, a1 - .5, 2.)
    for x in BX: b.tube(31.42, 31.18, x - .8, x + .8, (a0, a1), 150, 'hull_dark', .04); b.boxes(polar(aa[::2], 31.40, x), (1.3, .7, .10), 'steel'); b.boxes(polar(aa[1::2], 31.40, x), (1.3, .7, .10), 'hull_dark')
d, up, t = LAY['bearing']
for i, k in enumerate(split((12.5, 246.3))): b = Builder(); bear_s(b, *k, i); S.add(b, f'bearing_s{i}', 'bearing', ex=RAD((70, 190)[i], d), t=t); b = Builder(); bear_r(b, *k, i); S.add(b, f'bearing_r{i}', 'bearing', ex=RAD((70, 190)[i], d - 1.4), t=t, spin=1)
b = Builder(); bear_s(b, -113.7, 12.5, 2); S.add(b, 'bearing_sc', 'bearing', ex=up, t=t, cut=True); b = Builder(); bear_r(b, -113.7, 12.5, 2); S.add(b, 'bearing_rc', 'bearing', ex=(up[0], up[1], up[2] - 1.4), t=t, spin=1, cut=True)
GAP = 3.5; PET = [(10 + GAP, 70 - GAP), (70 + GAP, 130 - GAP), (130 + GAP, 190 - GAP), (190 + GAP, 250 - GAP)]; PEC = [(-110 + GAP, -50 - GAP), (-50 + GAP, 10 - GAP)]
def shield(b, a0, a1):
    """水箱：外皮＋一格格水體；切面看得到水"""
    b.tube(33.0, 32.9, -43.4, 43.4, (a0, a1), 150, 'foil_silver'); b.tube(32.45, 32.32, -43.4, 43.4, (a0, a1), 150, 'steel'); nx, da = 14, (a1 - a0) / 6
    for i in range(nx):
        for j in range(6): x0 = -43.3 + i * 86.6 / nx; b.tube(32.9, 32.45, x0 + .12, x0 + 86.6 / nx - .12, (a0 + j * da + (.12 if j else 0), a0 + (j + 1) * da - (.12 if j < 5 else 0)), 150, 'M04_tank')
    for i in range(nx + 1): x = -43.3 + i * 86.6 / nx; b.tube(33.06, 32.32, x - .1, x + .1, (a0, a1), 150, 'steel')
    for j in range(1, 6): p = polar(a0 + j * da, 33.04)[:3, 3]; b.rod((-43, p[1], p[2]), (43, p[1], p[2]), .07, 6, 'steel')
d, up, t = LAY['shield']
for i in range(2): b = Builder(); shield(b, *PET[i * 2]); shield(b, *PET[i * 2 + 1]); S.add(b, f'shield_{i}', 'shield', ex=RAD((70, 190)[i], d), t=t)
b = Builder(); [shield(b, *p) for p in PEC]; S.add(b, 'shield_c', 'shield', ex=up, t=t, cut=True)

# ================================================================ 靜態裝甲殼 (外觀)
def petal(b, a0, a1, seed):
    g = np.random.default_rng(seed); W = ('hull_white',) * 6 + ('hull_grey',); am = (a0 + a1) / 2
    b.shell([(-44.7, 31.2), (-43.6, 32.7), (-41.6, 33.55), (41.6, 33.55), (43.6, 32.7), (44.7, 31.2)], .45, (a0, a1), 150, 'hull_grey')
    bands = [(-41.2, -31.3, 4), (-30.1, -16.6, 5), (-15.4, -1.4, 5), (1.4, 15.4, 5), (16.6, 30.1, 5), (31.3, 41.2, 4)]
    for q, (x0, x1, nx) in enumerate(bands):
        for (u0, u1) in ((a0 + 1.6, am - 4.4), (am + 4.4, a1 - 1.6)): b.panels(33.55, x0, x1, (u0, u1), nx, 3, .10, .26, .45, W, .03, seed * 9 + q, bevel=.05)
        b.panels(33.55, x0, x1, (am - 3.4, am + 3.4), nx, 1, .10, .12, .3, ('hull_grey', 'hull_dark'), 0, seed + q)
    for x in (-30.7, -16, 0, 16, 30.7):       # 環肋：跨過縫隙連到鄰片
        b.tube(34.0, 33.5, x - .42, x + .42, (a0 - GAP, a1 + GAP), 150, 'hull_dark', .10); aa = np.array([a0 + 1, am, a1 - 1]); b.boxes(polar(aa, 33.98, x), (1.1, 1.3, .16), 'hull_grey')
        if abs(x) in (30.7,): b.tube(34.03, 33.9, x - .16, x + .16, (a0, a1), 150, 'accent')
    for s_, a in ((-1, a0), (1, a1)):         # 邊緣導軌與航行燈
        p = polar(a - s_ * .75, 33.8)[:3, 3]; b.beam((-41.4, p[1], p[2]), (41.4, p[1], p[2]), .5, .75, 'hull_dark', .08); xx = np.arange(-39, 39.1, 6.5); b.boxes(polar(np.full(len(xx), a - s_ * .75), 34.12, xx), (.7, .10, .07), 'light_warm')
    n = 46; x = g.uniform(-40, 40, n); M = polar(am + g.uniform(-3, 3, n), 33.66, x); sz = np.c_[g.uniform(.4, 2.2, n), g.uniform(.3, 1.1, n), g.uniform(.15, .55, n)]; k = g.random(n) < .5; b.boxes(M[k], sz[k], 'hull_dark'); b.boxes(M[~k], sz[~k], 'hull_grey')
    for da, r in ((-3.9, .16), (3.9, .12), (3.4, .09)): p = polar(am + da, 33.8)[:3, 3]; b.rod((-40.5, p[1], p[2]), (40.5, p[1], p[2]), r, 8, 'hull_grey')
    for x in (-23.5, 8.2, 23.5):              # 維修氣閘塔與觀測泡
        with b.at(polar(am, 33.6, x)): b.box((2.6, 2.2, .7), (0, 0, 0), 'hull_white', .18, base=True); b.box((1.5, 1.3, .35), (0, 0, .7), 'hull_dark', .1, base=True); b.box((2.0, .10, .16), (0, 1.12, .35), 'light_warm'); b.box((2.0, .10, .16), (0, -1.12, .35), 'light_warm'); b.boxes(xf([(0, 0, 1.05)]), (.8, .8, .10), 'accent')
    for x in (-8.5, 38):
        for da in (-10, 10):
            with b.at(polar(am + da, 33.75, x), R('y', -90)): b.lathe([(0, 1.0), (.25, .95), (.45, .6), (.5, 0)], seg=20, mat='hull_grey'); b.cyl(.10, .5, 1.3, 6, 'hull_dark')
for i, p in enumerate(PET): b = Builder(); petal(b, *p, 11 + i); S.add(b, f'petal_{i}', 'armor', ex=RAD((40, 100, 160, 220)[i], LAY['armor'][0]), t=LAY['armor'][2], ext=True)
for i, p in enumerate(PEC): b = Builder(); petal(b, *p, 21 + i); S.add(b, f'petal_c{i}', 'armor', ex=((0, -30, 76), (0, -14, 88))[i], t=LAY['armor'][2], cut=True, ext=True)
def bulk(b, sg, a0, a1):
    with b.at(Sc(sg, 1, 1)):
        b.lathe([(44.45, 31.1), (45.0, 30.6), (45.0, 10.2), (44.45, 10.2)], (a0, a1), 150, 'hull_dark', closed=True); n = int(round((a1 - a0) / 15))
        for r0, r1, k in ((10.8, 16.6, 1), (17.2, 23.6, 1), (24.2, 30.2, 2)):
            for j in range(n * k): da = (a1 - a0) / n / k; b.tube(r1, r0, 44.98, 45.10 + .05 * ((j * 7) % 3), (a0 + j * da + 14 / r1, a0 + (j + 1) * da - 14 / r1), 150, 'hull_white')
        for j in range(n + 1):
            a = a0 + j * 15
            if a > a1 + .1: break
            if a0 + .5 < a < a1 - .5: b.boxes(polar(np.array([a]), 10.4, 45.05), (.42, .5, 20.), 'hull_dark')
        for r in (16.9, 23.9): b.tube(r + .22, r - .22, 45.0, 45.3, (a0, a1), 150, 'hull_dark')
for sg in (1, -1):
    b = Builder(); bulk(b, sg, 10, 250); S.add(b, f'bulk_{sg}', 'armor', ex=(sg * 30, 0, 0), t=(0, .4), ext=True); b = Builder(); bulk(b, sg, -110, 10); S.add(b, f'bulk_{sg}c', 'armor', ex=(sg * 30, 0, 60), t=(0, .4), ext=True, cut=True)
S.spine(-45, 45); S.collar(-45, ex=(-44, 0, 0), t=(0, .4)); S.collar(45, ex=(44, 0, 0), t=(0, .4))

for x in (-28, -9, 10, 29): S.light((x, 0, 0), '#fff0d6', 2.4, 32)
for p, q in dict(armor=(10, *RAD(100, 34)[1:]), utility=(-20, *RAD(200, 30)[1:]), hull=(20, *RAD(200, 31)[1:]), ground=(18, *RAD(60, 29)[1:]), housing=(18, *RAD(95, 28.5)[1:]), oldtown=(-32, *RAD(104, 28.5)[1:]), campus=(19, *RAD(156, 28.5)[1:]), water=(-12, *RAD(131, 28.5)[1:]), parks=(7, *RAD(80, 28.5)[1:]), endcap=(-40, *RAD(130, 22)[1:])).items(): S.anchor(p, q)
def viewp(name, cam, tgt, fov=50, **k):
    """用相機位置＋目標點定義視角"""
    d = np.subtract(cam, tgt).astype(float); L = np.linalg.norm(d); S.view(name, target=tuple(map(float, tgt)), dist=float(L), az=math.degrees(math.atan2(d[1], d[0])), el=math.degrees(math.asin(d[2] / L)), fov=fov, **k)
S.view('hero', target=(0, 0, 0), dist=246, az=-52, el=16)
S.view('cut', target=(-1, 2, -2), dist=208, az=-70, el=24, cut=True)
S.view('ex', target=(0, 0, 20), dist=500, az=-62, el=16, explode=1)
viewp('in1', (33, 1, -14.5), (-20, 10, -17), 62, cut=True)
viewp('in2', (-14, 7, -13), (-41, 17, -13), 55, cut=True)
viewp('in3', (17, 4, -10), (3, 21, -19), 45, cut=True)
viewp('in4', (24, 10, 0), (42, 25, -5), 50, cut=True)
viewp('in5', (-6, 9, -21), (-3, 12, -26.5), 50, cut=True)
