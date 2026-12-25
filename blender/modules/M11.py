"""M11 反應爐區 — 6 座托卡馬克環繞脊柱 (環軸平行船軸：推力方向就是「下」，偏濾器在 -X 端)。
前方 (+X) 是陰影屏蔽盤；後方 (-X) 是氦氣輪機、超級電容環、主變電。反應爐中心 a=-80,-20,40,100,160,220；r=16；x=+1.2。"""
import math, numpy as np
import shiplib as S
from shiplib import *
import kit_d as K
from kit_d import rods, pol, tor_blocks, dband, dshape, dshell, dring, dcoil, helix

K.custom('M11_plasma', color='#0a0410', emissive='#a050ff', estr=1.5)
K.custom('M11_plasma2', color='#0a0410', emissive='#cf62f2', estr=1.8)
K.custom('M11_plasma4', color='#0a0410', emissive='#ffb0ea', estr=3.4)
K.custom('M11_coil', color='#d3d7da', rough=.8, metal=.35, tex='brushed', tile=6)
K.custom('M11_plasma_mid', color='#0a0410', emissive='#ff7fd8', estr=2.6)
K.custom('M11_plasma_hot', color='#0a0410', emissive='#ffe6ff', estr=5.)
K.custom('M11_plasma_veil', color='#1a0a2a', emissive='#a968ff', estr=.9, opacity=.2, rough=.4)
K.custom('M11_tungsten', color='#55535a', rough=.8, metal=.9, tex='brushed', tile=5)
K.custom('M11_wall', color='#3b3d42', rough=.75, metal=.7, tex='plate', tile=2)
K.custom('M11_boron', color='#c7b48e', rough=1., metal=0., tex='concrete', tile=5)
K.custom('M11_water', color='#3f8fb0', rough=.7, metal=0., tex='ice', tile=6, emissive='#1d5f80', estr=.25)

ANG = [-80, -20, 40, 100, 160, 220]; MID = [-50, 10, 70, 130, 190, 250]
RC, X0 = 16., 1.2
at = lambda a: T(*pol(a, RC, X0))
KP = (10., 250.); CT = (-110., 10.)
R0, AP, KA, DE = 3.25, .95, 1.72, .36            # 電漿：大半徑、小半徑、拉長比、三角度

S.spine(-14, 14); S.collar(-14); S.collar(14)
OUT = {-20: np.array([-1.5, -1.0, 9.]), -80: np.array([-1.5, -1.5, -9.])}       # 前面兩座整座外移
LIFT = {-20: np.array([-8.2, -3.0, 6.8]), -80: np.array([-8.2, -3.5, -7.4])}   # 每一層再多走的距離

# ============================================================ 陰影屏蔽盤 (由反應爐側往船頭：鎢、水、含硼、護板)
def shield(ar, cut):
    L = [('tung', 9.0, 9.9, 25.0, 'M11_tungsten', 12), ('water', 10.15, 11.75, 25.35, 'M11_water', 20), ('boron', 11.95, 12.75, 25.6, 'M11_boron', 29)]
    s0, s1 = ar
    for i, (nm, x0, x1, r, m, dx) in enumerate(L):
        e = i * 3.0 if not cut else 0; A = (s0 - (0 if cut else 6 - e / 1.5), s1 + (0 if cut else 6 - e / 1.5)) if not cut else (s0 + 6 - i * 2, s1 - 6 + i * 2); b = Builder()
        if nm == 'water':
            b.tube(r, 4.2, x0, x0 + .14, A, 96, 'hull_dark'); [b.tube(q + .22, q - .22, x1 - .16, x1 + .04, A, 96, 'hull_dark') for q in (4.45, 11.2, 18, 25.1)]; b.tube(r, r - .16, x0 + .14, x1 - .14, A, 96, 'hull_dark'); b.tube(r - .16, 4.3, x0 + .14, x1 - .14, (A[0] + .4, A[1] - .4), 96, m)
            for q in np.arange(math.ceil(A[0] / 15) * 15, A[1], 15): b.beam(pol(q, 4.3, (x0 + x1) / 2), pol(q, r, (x0 + x1) / 2), x1 - x0 + .04, .2, 'hull_dark')
        else:
            rr = np.linspace(4.2, r, 6)
            for k in range(5): n = max(3, int(round((A[1] - A[0]) / (30 if k < 2 else 15)))); g = math.degrees(.1 / rr[k + 1]); tor_blocks(b, [(x0, rr[k + 1] - .05), (x1, rr[k + 1] - .05), (x1, rr[k] + .05), (x0, rr[k] + .05)], A[0], A[1], n, g, m, 5 if k < 2 else 3)
        S.add(b, f'shield_{nm}{int(cut)}', 'shield', ex=(dx, 0, 0), t=(.05 * (2 - i), .55 + .05 * (2 - i)), cut=cut, ext=nm == 'tung')
    b = Builder(); A = (s0 + 6, s1 - 6) if cut else (s0 - 6, s1 + 6); rng = np.random.default_rng(3); rr = [10.4, 13.4, 16.6, 19.8, 22.9, 25.9]
    for k in range(5):
        n = int(round((A[1] - A[0]) / (18 if k < 2 else 12))); g = math.degrees(.14 / rr[k + 1]); pick = rng.random(n) < .2
        P = [(12.95, rr[k + 1] - .06), (13.25, rr[k + 1] - .06), (13.38, rr[k + 1] - .2), (13.38, rr[k] + .2), (13.25, rr[k] + .06), (12.95, rr[k] + .06)]
        tor_blocks(b, P, A[0], A[1], n, g, 'hull_white', 3, skip=lambda j: pick[j]); tor_blocks(b, P, A[0], A[1], n, g, 'hull_grey', 3, skip=lambda j: not pick[j])
    b.tube(26, 25.5, 8.8, 13.3, A, 120, 'hull_dark', .12)
    for x in (10.02, 11.85, 12.85): b.tube(26.1, 25.9, x - .05, x + .05, A, 120, 'hull_grey')
    S.add(b, f'shield_front{int(cut)}', 'shield', ex=(39, 0, 0), t=(0, .5), cut=cut, ext=True)
    b = Builder()       # 護板上的冷卻環管與檢修口
    for r in (13.4, 19.8): b.torus(r, .16, 13.45, A, 120, 8, 'copper')
    for q in (np.arange(15, 241, 22.5) if not cut else np.arange(-97.5, 0, 22.5)):
        b.rod(pol(q, 10.2, 13.45), pol(q, 24.6, 13.45), .13, 8, 'copper')
        with b.at(T(*pol(q + 6, 21.35, 13.38))): b.cyl(.85, 0, .22, 20, 'hull_dark', .06); b.cyl(.55, .22, .34, 20, 'accent', .04)
    S.add(b, f'shield_pipe{int(cut)}', 'shield', ex=(43, 0, 0), t=(0, .5), cut=cut)
shield(KP, False); shield(CT, True)

# ============================================================ 外框 + 裝甲
def frame_(b, ar, mids):
    for x in (-13.3, -5.6, 8.2): b.ring_frame(25.3, .7, 1.5, x, ar, 120, 'frame_white', holes=int((ar[1] - ar[0]) / 7.5))
    for x in (-9.4, 1.2): b.ring_frame(25.2, .4, .8, x, ar, 120, 'frame_white')
    for q in mids:
        for d in (-9, 9): K.btruss(b, pol(q + d, 24.7, -13.3), pol(q + d, 24.7, 8.4), 1.1, 18, .12, 'frame_white', roll=q)
        for x in (-5.6, 8.2): K.btruss(b, pol(q, 4, x), pol(q, 24.3, x), .8, 24, .07, 'frame_white')
def armor(b, ar, mids, seed):
    b.panels(25.35, -13.3, -5.7, ar, nx=3, na=int((ar[1] - ar[0]) / 7.5), t=.16, mats=('hull_white',) * 5 + ('hull_grey',), seed=seed, skip=.02)
    for q in mids: b.panels(25.35, -5.4, 8.0, (q - 8.4, q + 8.4), nx=5, na=3, t=.16, mats=('hull_white',) * 5 + ('hull_grey',), seed=seed + q + 60)
b = Builder(); frame_(b, KP, (70, 130, 190)); 
for q, d in ((10, 9), (250, -9)): K.btruss(b, pol(q + d, 24.7, -13.3), pol(q + d, 24.7, 8.4), 1.1, 18, .12, 'frame_white', roll=q)
for q in (10, 250): [K.btruss(b, pol(q, 4, x), pol(q, 24.3, x), .8, 24, .07, 'frame_white') for x in (-5.6, 8.2)]
S.add(b, 'frame_keep', 'frame', ext=True)
b = Builder(); frame_(b, CT, (-50,))
for q, d in ((10, -9), (250, 9)): K.btruss(b, pol(q + d, 24.7, -13.3), pol(q + d, 24.7, 8.4), 1.1, 18, .12, 'frame_white', roll=q)
S.add(b, 'frame_cut', 'frame', ex=(-47, 0, 0), t=(.05, .6), cut=True, ext=True)
b = Builder(); armor(b, KP, (70, 130, 190), 1)
for q in (10, 250): b.panels(25.35, -5.4, 8.0, (q, q + 8.4) if q == 10 else (q - 8.4, q), nx=5, na=2, t=.16, mats=('hull_white', 'hull_grey'), seed=5)
S.add(b, 'armor_keep', 'frame', ex=(0, 22, -4), t=(0, .4), ext=True)
b = Builder(); armor(b, CT, (-50,), 2)
for q in (10, 250): b.panels(25.35, -5.4, 8.0, (q - 8.4, q) if q == 10 else (q, q + 8.4), nx=5, na=2, t=.16, mats=('hull_white', 'hull_grey'), seed=6)
S.add(b, 'armor_cut', 'frame', ex=(-52, -13, 6), t=(0, .5), cut=True, ext=True)

# ============================================================ 托卡馬克
CP = [(-5.6, 0), (-5.6, 3.4), (-5.25, 5.5), (-4.5, 6.6), (-3.7, 7.0), (3.7, 7.0), (4.5, 6.6), (5.25, 5.5), (5.6, 3.4), (5.6, 0)]
def cryostat(b, ar, inner=True, seg=72, det=True):
    if inner: b.shell(CP, .28, ar, seg, 'hull_grey', inner='foil_silver')
    else: b.lathe(CP, ar, seg, 'hull_grey')
    for x in (-3.7, -1.5, 1.5, 3.7): b.tube(7.22, 6.95, x - .16, x + .16, ar, seg, 'hull_dark')
    for x, r in ((5.62, 3.4), (-5.62, 3.4)): b.tube(r, r - .4, min(x, x + math.copysign(.2, x)), max(x, x + math.copysign(.2, x)), ar, seg, 'hull_dark')
    n = 18; qs = [q for q in np.arange(0, 360, 360 / n) + 10 if ar[0] + 4 < ((q - ar[0]) % 360 + ar[0]) < ar[1] - 4]
    for q in qs:        # 赤道窗口、上端窗口、頂蓋徑向肋
        with b.at(polar(q, 7.0, 0)): b.box((1.7, 1.15, .7), (0, 0, .2), 'hull_white', .1); b.box((1.1, .7, .12), (0, 0, .58), 'hull_dark')
        if det:
            b.beam(pol(q, 1.0, 5.7), pol(q, 5.2, 5.38), .16, .4, 'hull_dark'); b.beam(pol(q, 1.0, -5.7), pol(q, 5.2, -5.38), .16, .4, 'hull_dark')
def magnets(b, ar, half=False):
    P = dshape(3.52, 2.32, 1.55, .42, 56)
    qs = [q for q in np.arange(11.25, 371, 22.5) if ar[0] - .1 <= ((q - ar[0]) % 360 + ar[0]) <= ar[1] + .1]
    for q in qs:
        dcoil(b, P, q, .5, .42, 'M11_coil', .08); dcoil(b, P, q, .24, .44, 'copper'); dcoil(b, dshape(3.52, 2.32 + .27, 1.55 * .985, .42, 40), q, .1, .2, 'steel')
        with b.at(polar(q, 6.02, 0)): b.box((1.0, .62, .3), (0, 0, .1), 'hull_dark', .06)      # 外側受力座
    for x, r in ((4.35, 2.15), (-4.35, 2.15), (3.85, 4.7), (-3.85, 4.7), (1.75, 6.42), (-1.75, 6.42)):
        b.tube(r + .24, r - .24, x - .26, x + .26, ar, 96, 'copper', .05)
        qq = np.arange(math.ceil(ar[0] / 22.5) * 22.5, ar[1], 22.5); b.boxes(polar(qq, r - .3, x), (.62, .3, .6), 'steel')
def vessel(b, ar):
    dshell(b, dshape(R0, AP + .72, KA * .96, DE, 60), dshape(R0, AP + .56, KA * .96, DE, 60), ar, 108, 'steel')
    for q in np.arange(math.ceil((ar[0] + 1) / 22.5) * 22.5, ar[1], 22.5):         # 真空室外肋 (在線圈之間) + 赤道窗口頸
        dcoil(b, dshape(R0, AP + .74, KA * .96, DE, 40), q, .1, .07, 'steel')
        with b.at(polar(q, R0 + AP + .7, 0)): b.box((1.1, .6, 1.5), (0, 0, .6), 'steel', .05)
NP = 16
def blanket(b, ar, nt):
    for i in range(NP):
        t0 = i * 360 / NP + 3; t1 = t0 + 360 / NP - 1.8; tm = (t0 + t1) / 2
        if abs(tm - 270) < 34: continue        # 底部留給偏濾器
        tor_blocks(b, dband(R0, AP + .2, AP + .5, KA * .97, DE, t0, t1, 4), *ar, nt, 1.1, 'brass')
        tor_blocks(b, dband(R0, AP + .12, AP + .18, KA * .97, DE, t0 + .4, t1 - .4, 4), *ar, nt * 2, .7, 'M11_wall', 1)
def divertor(b, ar, nt):
    bx = -KA * AP - .16
    for P, m in (([(bx - .62, 3.95), (bx - .3, 4.02), (bx - .42, 3.1), (bx - .42, 2.75), (bx - .3, 1.85), (bx - .62, 1.95)], 'hull_dark'), ([(bx - .28, 4.0), (bx + .14, 3.86), (bx + .1, 3.72), (bx - .38, 3.42)], 'M11_tungsten'), ([(bx - .38, 2.4), (bx + .1, 2.1), (bx + .14, 1.96), (bx - .28, 1.88)], 'M11_tungsten'), ([(bx - .42, 3.16), (bx + .02, 2.94), (bx + .02, 2.84), (bx - .42, 2.62)], 'M11_tungsten')):
        tor_blocks(b, P, *ar, nt, .8, m)
    b.torus(3.4, .1, bx - .78, ar, 80, 8, 'copper'); b.torus(2.4, .1, bx - .78, ar, 64, 8, 'copper')
def plasma(b, ar):
    lay = [(.95, 'M11_plasma'), (.78, 'M11_plasma2'), (.6, 'M11_plasma_mid'), (.42, 'M11_plasma4'), (.24, 'M11_plasma_hot')]; N = 48; ds = [dshape(R0 + .012 * i, AP * q, KA - .05 * i, DE * (1 - .15 * i), N, x0=.02) for i, (q, _) in enumerate(lay)]
    b.lathe(np.vstack([ds[0], ds[0][:1]]), ar, 108, lay[0][1], sharp=None)
    for q in ar:       # 切面：由外到內三層溫度
        s, c = math.sin(rad(q)), math.cos(rad(q)); g = -1 if q == ar[0] else 1; e = np.array([0, c, -s]) * g; W = lambda P: np.stack([P[:, 0], P[:, 1] * s, P[:, 1] * c], 1) + e * .01
        for i in range(5):
            A = W(ds[i]); m = lay[i][1]
            if i < 4: V = np.vstack([A, W(ds[i + 1])]); k = np.arange(N); k2 = (k + 1) % N; F = np.stack([k, k2, k2 + N, k + N], 1)
            else: V = A; F = np.arange(N)[None]
            nn = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][-1]] - V[F[0][0]]); b.mesh(V, F if nn @ e > 0 else F[:, ::-1], m)
def solenoid(b):
    for i in range(6):
        x = -3.3 + i * 1.12; b.tube(.86, .36, x, x + .98, seg=40, mat='copper', bevel=.05)
        for z in (.2, .5, .8): b.tube(.89, .8, x + z - .02, x + z + .02, seg=40, mat='steel')
    b.cyl(.3, -3.9, 4.0, 20, 'steel'); b.cyl(1.0, 3.45, 3.75, 32, 'hull_dark', .05); b.cyl(1.0, -3.7, -3.42, 32, 'hull_dark', .05)

for a in (-20, -80):
    M = at(a); o = OUT[a]; u = LIFT[a]; nm = str(a)
    def put(fn, part, name, ex=o, t=(.1, .6), **k):
        b = Builder()
        with b.at(M): fn(b)
        S.add(b, name + nm, part, ex=ex, t=t, **k)
    put(lambda b: cryostat(b, KP), 'cryostat', 'cryo', ext=True)
    put(lambda b: cryostat(b, CT), 'cryostat', 'cryo_w', ex=o + u * 3, t=(0, .5), cut=True, ext=True)
    put(lambda b: magnets(b, (11, 249)), 'magnet', 'mag')
    put(lambda b: magnets(b, (-109, 9.9)), 'magnet', 'mag_w', ex=o + u * 2, t=(.1, .65), cut=True)
    put(lambda b: vessel(b, KP), 'vessel', 'vv')
    put(lambda b: vessel(b, (-109.8, 9.8)), 'vessel', 'vv_w', ex=o + u * 1.05, t=(.2, .8), cut=True)
    put(lambda b: blanket(b, KP, 20), 'blanket', 'blk')
    put(lambda b: blanket(b, (-109.6, 9.6), 10), 'blanket', 'blk_w', ex=o + u * 1.05, t=(.2, .8), cut=True)
    put(lambda b: divertor(b, KP, 30), 'divertor', 'div'); put(lambda b: divertor(b, (-109.6, 9.6), 15), 'divertor', 'div_w', ex=o + u * 1.05, t=(.2, .8), cut=True)
    put(lambda b: plasma(b, (13, 247)), 'plasma', 'pla')
    def veil(b):        # 切口裡的電漿：半透明薄殼 + 磁力線
        D = dshape(R0, AP * .95, KA, DE, 40, x0=.02); b.lathe(np.vstack([D, D[:1]]), (-112, 12), 96, 'M11_plasma_veil', sharp=None)
    put(veil, 'plasma', 'veil')
    def lines(b):
        for i in range(5): b.pipe(helix(R0, AP * .97, KA, DE, 2.6, 300, 1, i * TAU / 5, arc=(-107, 247)), .022, 5, 'M11_plasma_mid' if i % 2 else 'M11_plasma_hot')
    put(lines, 'plasma', 'lines')
    put(solenoid, 'magnet', 'cs', ex=o + (11, 0, 0), t=(.4, .95))
b = Builder()       # 後面四座：封閉外觀
for a in ANG[2:]:
    with b.at(at(a)): cryostat(b, (0, 360), False, 60)
S.add(b, 'cryo_back', 'cryostat', ex=(0, 7, 0), t=(.1, .6), ext=True)

# ============================================================ 中性束加熱 + 燃料注入
def nbi():
    """中性束注入器：局部 +X = 射束方向，長 6.2"""
    b = Builder(); b.box((2.6, 1.9, 1.9), (-1.6, 0, 0), 'hull_white', .16); b.box((.3, 2.1, 2.1), (-.35, 0, 0), 'hull_dark', .08); b.cyl(.95, -4.6, -2.9, 24, 'foil_gold', .1); b.cyl(1.1, -4.7, -4.45, 24, 'hull_dark', .05); b.cyl(1.1, -3.1, -2.85, 24, 'hull_dark', .05)
    b.lathe([(-.2, .8), (1.6, .42), (3.1, .42)], seg=20, mat='steel'); [b.torus(.46, .06, .9 + .28 * i, seg=20, tube=6, mat='steel') for i in range(6)]
    for i in range(4): b.sphere(.3, (-5.0, .5 * (1 if i % 2 else -1), .5 * (1 if i < 2 else -1)), 14, 'copper')
    for i in range(5): b.box((.18, 2.0, .12), (-2.6 + i * .5, 0, .98), 'hull_dark')
    b.box((1.4, .5, .3), (-1.6, 0, 1.1), 'accent', .06); return b
N_ = nbi(); Mk, Mc = [], []
for q in MID:
    for sd in (-1, 1):       # 每個空隙兩支，切線方向射進左右兩座
        a = q + 30 * sd; c = pol(a, RC, X0); src = pol(q, 21.6, X0 + sd * 2.6); tgt = c + (0, 0, 0); d = tgt - src; d /= np.linalg.norm(d); tan = np.cross(d, [1, 0, 0]); aim = c - d * 6.9 - tan * sd * 1.9
        f, L = S.frame(src, aim); m = f @ R('y', -90); m = T(*(aim - (m[:3, 0] * 3.0))) @ np.block([[m[:3, :3], np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]]) @ Sc(.8); (Mc if q == -50 else Mk).append(m)
S.inst(N_, np.array(Mk), 'nbi_back', 'nbi', ex=(0, 12, 0), t=(.1, .6)); S.inst(N_, np.array(Mc), 'nbi_front', 'nbi', ex=(-47, 0, 0), t=(.05, .6), cut=True)
b = Builder()
for a in ANG:
    o = pol(a, RC, X0); inr = pol(a, 1, 0)
    for sd in (-1, 1):      # 彈丸注入管：由脊柱主管 → 注入箱 → 低溫恆溫器頂端
        p = o + (5.9, 0, 0) + inr * -2.6 + np.cross([1, 0, 0], inr) * sd * 1.1
        with b.at(T(*p)): b.box((.9, .9, .9), (.35, 0, 0), 'hull_white', .08); b.cyl(.2, -1.0, .1, 12, 'steel')
        b.pipe([p + (.6, 0, 0), p + (1.3, 0, 0), pol(a + sd * 14, 5.6, X0 + 6.6), pol(a + sd * 14, 3.2, X0 + 6.6)], .12, 8, 'accent_blue', bend=.7)
b.torus(5.4, .22, X0 + 6.6, seg=72, tube=10, mat='foil_silver'); b.torus(6.2, .14, X0 + 6.6, seg=72, tube=8, mat='accent_blue')
S.add(b, 'pellet', 'nbi', ex=(6, 0, 0), t=(.2, .7))

# ============================================================ 氦氣輪機發電機組 (每座爐後方一組)
def turbo(b, ar, seg=48, inner=True):
    """局部 X：0 (熱端) → -7 (發電機端)"""
    P = [(-6.9, 1.35), (-4.55, 1.4), (-4.4, 1.0), (-4.05, 1.0), (-3.85, 1.95), (-.9, 1.35), (-.5, 1.6), (0, 1.6)]
    if inner: b.shell(P, .16, ar, seg, 'hull_grey', inner='steel')
    else: b.lathe([(-6.9, 0)] + P + [(0, 0)], ar, seg, 'hull_grey')
    for x, r in ((-6.6, 1.5), (-5.7, 1.5), (-4.8, 1.5), (-3.6, 2.0), (-2.4, 1.78), (-1.2, 1.52), (-.1, 1.75)): b.tube(r + .06, r - .2, x - .09, x + .09, ar, seg, 'hull_dark')
    b.torus(1.45, .3, -.3, ar, seg, 10, 'copper'); b.torus(1.75, .28, -4.2, ar, seg, 10, 'foil_silver')
def rotor(b, seg=36):
    b.cyl(.22, -7.1, .2, 16, 'steel'); b.cyl(.85, -6.6, -4.7, seg, 'frame_dark', .05); b.boxes(polar(np.arange(0, 360, 30.), .85, -5.65), (1.7, .24, .06), 'copper')
    for i in range(9):
        x = -1.05 - i * .32; r1 = 1.1 + .052 * i; b.cyl(.62, x - .07, x + .07, 28, 'steel'); n = 30; b.boxes(polar(np.arange(n) * 360 / n, .6, x) @ R('z', 32), (.18, .035, r1 - .6), 'steel')
        if i < 8: b.boxes(polar(np.arange(15, 246, 9.6), .7, x - .16) @ R('z', -32), (.12, .03, r1 - .66), 'brass')
    b.cyl(.68, -3.9, -.9, 28, 'frame_dark')
def stator(b, ar): 
    for x in np.arange(-6.55, -4.7, .2): b.tube(1.2, .92, x, x + .13, ar, 40, 'copper' if abs(x + 5.6) > .85 else 'frame_dark')
TX = -5.3
def pipes(b, a):
    o = pol(a, RC, 0); t = np.cross([1, 0, 0], pol(a, 1, 0)); u = pol(a, 1, 0)
    for sd in (-1, 1):
        b.pipe([o + t * sd * 3.6 + (X0 - 5.2, 0, 0), o + t * sd * 3.6 + (TX - .3, 0, 0), o + t * sd * 1.5 + (TX - .3, 0, 0)], .34, 12, 'copper', bend=.8); b.pipe([o + t * sd * 1.6 + (TX - 4.2, 0, 0), o + t * sd * 5.0 + (TX - 4.2, 0, 0), o + t * sd * 5.0 + (X0 - 4.6, 0, 0)], .34, 12, 'foil_silver', bend=.9)
for a in (-20, -80):
    M = T(*pol(a, RC, TX)); eo = np.array([-15., 0, 0])
    b = Builder(); 
    with b.at(M): turbo(b, KP); stator(b, KP); rotor(b)
    pipes(b, a); S.add(b, f'turb{a}', 'turbine', ex=eo, t=(.15, .7))
    b = Builder()
    with b.at(M): turbo(b, CT)
    S.add(b, f'turb_w{a}', 'turbine', ex=eo + LIFT[a] * .9, t=(.05, .6), cut=True)
b = Builder()
for a in ANG[2:]:
    with b.at(T(*pol(a, RC, TX))): turbo(b, (0, 360), 40, False)
    pipes(b, a)
S.add(b, 'turb_back', 'turbine', ex=(-15, 5, 0), t=(.15, .7))

# ============================================================ 超級電容環
cap = Builder(); cap.cyl(.44, 0, 2.3, 14, 'hull_white', .06); cap.tube(.46, .4, .3, .5, seg=14, mat='accent_blue'); cap.cyl(.16, 2.3, 2.55, 10, 'brass'); cap.cyl(.3, 2.3, 2.38, 12, 'frame_dark')
def caps(lo, hi): 
    M = []
    for r, st in ((21.5, 3.), (22.55, 3.), (23.6, 3.)): q = np.arange(lo + 1.5, hi, st); M.append(polar(q, r, -13.0))
    return np.concatenate(M)
def capframe(b, ar):
    for x in (-13.15, -10.95): b.tube(24.3, 20.8, x, x + .16, ar, 120, 'hull_dark')
    for r in (21.5, 22.55, 23.6): b.torus(r, .1, -10.4, ar, 120, 8, 'copper')
    b.torus(20.6, .34, -10.4, ar, 120, 10, 'copper')
    for q in np.arange(math.ceil((ar[0] + 2) / 15) * 15, ar[1], 15): b.beam(pol(q, 20.6, -10.35), pol(q, 23.8, -10.35), .3, .12, 'copper'); b.beam(pol(q, 20.8, -12), pol(q, 24.3, -12), .14, 2.2, 'frame')
S.inst(cap, caps(10, 250), 'caps', 'capacitor', ex=(-26, 0, 0), t=(.0, .55)); S.inst(cap, caps(-110, 10), 'caps_cut', 'capacitor', ex=(-26, 0, 0), t=(.0, .55), cut=True)
b = Builder(); capframe(b, KP); S.add(b, 'capframe', 'capacitor', ex=(-26, 0, 0), t=(.0, .55)); b = Builder(); capframe(b, CT); S.add(b, 'capframe_cut', 'capacitor', ex=(-26, 0, 0), t=(.0, .55), cut=True)

# ============================================================ 主變電與匯流排
def trafo():
    """局部 +Z 朝外"""
    b = Builder(); b.box((3.0, 2.2, 1.7), (0, 0, 0), 'hull_grey', .12, base=True); b.boxes(np.array([T(x, y, .2) for x in np.linspace(-1.3, 1.3, 12) for y in (-1.3, 1.3)]), (.1, .45, 1.3), 'hull_dark')
    for x in (-.9, 0, .9):
        with b.at(T(x, 0, 1.7), R('y', -90)):
            b.cyl(.1, 0, 1.25, 10, 'copper'); [b.cyl(.24 - .015 * k, .1 + k * .18, .2 + k * .18, 14, 'M11_boron') for k in range(6)]
    b.box((.8, .6, .5), (1.0, -.7, 1.7), 'accent', .06, base=True); return b
S.inst(trafo(), np.array([polar(q, 5.6, x) for q in MID for x in (-8.4,)]), 'trafos', 'bus')
b = Builder()
for x, r in ((-9.3, 8.7), (-8.4, 8.7), (-7.5, 8.7)): b.torus(r, .16, x, seg=96, tube=8, mat='copper')
for q in ANG:
    b.beam(pol(q, 8.7, -10.6), pol(q, 20.6, -10.4), .5, .18, 'copper'); b.beam(pol(q, 8.7, -9.3), pol(q, 8.7, -10.7), .5, .18, 'copper')
    for r in np.arange(10, 20, 1.6): 
        with b.at(polar(q, r, -10.5)): b.box((.5, .7, .3), mat='M11_boron', bevel=.05)
for i in range(6): q = MID[i] + 12; b.pipe([pol(q, 8.7, -9.3), pol(q, 8.7, -11.2), pol(q, 4.6, -11.6), pol(q, 4.4, -13.9)], .24, 10, 'copper', bend=.8)
S.add(b, 'busbars', 'bus')

# ============================================================ 巡航小爐 (12 座，直徑約 40 m) — D11 的本尊在這裡
p = Builder(); p.cyl(.42, -.45, .45, 24, 'hull_white', .1); p.tube(.46, .4, -.1, .1, seg=24, mat='accent'); p.cyl(.3, .45, .6, 20, 'hull_dark', .04); p.cyl(.3, -.6, -.45, 20, 'hull_dark', .04); p.box((1.3, .5, .12), (0, 0, -.52), 'frame_dark'); p.box((.5, .3, .25), (-.85, 0, -.3), 'shipwin', .03)
for y in (-.3, .3): p.pipe([(.55, y, 0), (.8, y, 0), (.8, y, -.5)], .05, 6, 'copper', bend=.12)
S.inst(p, polar(np.arange(12) * 30 - 65, 10.2, -5.0), 'cruise', 'cruise', ex=(-4, 0, 0), t=(.2, .7))
b = Builder(); b.tube(9.75, 9.35, -5.9, -4.1, seg=96, mat='hull_dark', bevel=.08); b.torus(9.1, .12, -4.4, seg=96, tube=8, mat='copper'); [b.beam(pol(q, 3.3, -5), pol(q, 9.4, -5), .4, .25, 'frame_dark') for q in range(-50, 310, 60)]
S.add(b, 'cruise_ring', 'cruise', ex=(-4, 0, 0), t=(.2, .7))

# ============================================================ 控制艙 + 維修機械臂
b = Builder(); b.tube(8.4, 6.2, 3.2, 5.6, seg=72, mat='shipwin', bevel=.18); b.tube(8.5, 8.3, 4.25, 4.55, seg=72, mat='hull_white'); b.tube(8.2, 6.4, 5.6, 5.8, seg=72, mat='hull_white', bevel=.06); b.tube(8.2, 6.4, 3.0, 3.2, seg=72, mat='hull_white', bevel=.06)
for q in range(-50, 310, 60): b.beam(pol(q, 3.2, 4.4), pol(q, 6.4, 4.4), .9, .7, 'hull_grey', .06)
for q in range(-80, 280, 60):
    with b.at(polar(q, 8.4, 4.4)): b.box((1.5, 1.5, .5), (0, 0, 0), 'hull_white', .08, base=True); b.box((.9, .9, .2), (0, 0, .5), 'accent', .04, base=True)
S.add(b, 'control', 'control', ex=(3, 0, 0), t=(.2, .7))
def arm():
    """局部：底座在原點，沿 +Z 伸出"""
    b = Builder(); b.box((2.2, 1.2, .5), (0, 0, .1), 'hull_dark', .08)
    with b.at(R('y', -90)): b.cyl(.5, .3, .9, 20, 'accent', .06)
    pt = [(0, 0, .9), (1.7, .3, 2.6), (.2, .9, 4.6), (1.4, .4, 5.9)]
    for i, (p, q) in enumerate(zip(pt, pt[1:])): b.rod(p, q, .28 - .05 * i, 12, 'hull_white'); b.sphere(.4 - .06 * i, p, 16, 'accent')
    b.sphere(.24, pt[-1], 14, 'accent'); b.box((.7, .5, .12), (1.5, .4, 6.05), 'steel', .03)
    for g in (-1, 1): b.beam((1.5 + g * .28, .4, 6.1), (1.5 + g * .2, .4, 6.6), .1, .24, 'steel')
    return b
A_ = arm(); Ma = lambda qs: np.array([polar(q, 23.9, x, True) @ R('z', y) @ Sc(.62) for q, x, y in qs])
S.inst(A_, Ma([(q + d, x, y) for q in (70, 130, 190) for d, x, y in ((-6, 5.6, 0), (6, -3.6, 180))] + [(14, 5, 0), (246, -3, 180)]), 'arms', 'control'); S.inst(A_, Ma([(-56, 5.6, 200), (-44, -3.6, 20)]), 'arms_cut', 'control', ex=(-47, 0, 0), t=(.05, .6), cut=True)

for a in (-20, -80): S.light(pol(a, RC + .0, X0) + (0, -3.2, 1.2), '#c79bff', 1.4, 14)
S.light(pol(-50, 12.5, -7.5), '#ffe2bd', 1.6, 16); S.light(pol(-50, 11.5, 6.5), '#dfeaff', 1.4, 14)
V = lambda p: tuple(float(v) for v in p)
S.anchor('cruise', pol(-65, 10.6, -5))
S.view('hero', target=(0, 0, 0), dist=150, az=-64, el=18)
S.view('cut', target=(1, -4, 0), dist=146, az=-68, el=20, cut=True)
S.view('ex', target=(-7, 0, 5), dist=268, az=-70, el=16, explode=1)
S.view('in1', target=V(pol(-20, RC, X0)), dist=34, az=-68, el=22, cut=True)
S.view('in2', target=V(pol(-60, 13, -7)), dist=36, az=-96, el=22, cut=True)
S.view('back', target=(0, 0, 0), dist=150, az=-130, el=20)
