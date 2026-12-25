"""M05 穗野：產生筒內壁展開地圖 (3 張 120° 扇區貼圖) + 地形高度 + 撒點清單。
用系統 python 執行：python blender/modules/M05_map.py  → web/public/tex/M05_land{0,1,2}_{c,n,r}.jpg、blender/modules/M05_map.npz
座標：x = 艙段 x (-24..30)，s = 弧長 (u)，s=0 對應 a=-110°，一圈 P=2π·29。扇區 0 = 剖面切口，1、2 = 保留部分。
"""
import os, sys, math
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, '..', '..', 'web', 'public', 'tex')
X0, X1 = -24., 30.; R0 = 29.; P = math.tau * R0; A0 = -110.
Q = 1 if '--fast' not in sys.argv else 4
W, H3 = 3072 // Q, 3456 // Q; H = H3 * 3; PX = W / (X1 - X0)
rng = np.random.default_rng(505)
a2s = lambda a: ((np.asarray(a, float) - A0) % 360) / 360 * P
s2a = lambda s: np.asarray(s) / P * 360 + A0


class Noise:
    """x 方向自由、s 方向週期"""
    def __init__(s, wl, seed, oct=3, gain=.5):
        r = np.random.default_rng(seed); s.g = []
        for o in range(oct):
            w = wl / 2 ** o; cx = int(math.ceil((X1 - X0) / w)) + 6; cs = max(3, int(round(P / w))); s.g.append((r.random((cs, cx), np.float32), w, cs, gain ** o))
        s.t = sum(g[3] for g in s.g)

    def __call__(s, x, y):
        """x, y 同形狀 (逐點)；或 x 1D、y 1D 且 grid=True 用 .grid"""
        out = 0
        for g, w, cs, amp in s.g:
            u = (x - X0) / w + 2; v = (y / P * cs) % cs; i = np.clip(np.floor(u).astype(np.int32), 0, g.shape[1] - 2); j = np.floor(v).astype(np.int32) % cs
            f = (u - i).astype(np.float32); h = (v - np.floor(v)).astype(np.float32); f = f * f * (3 - 2 * f); h = h * h * (3 - 2 * h); j1 = (j + 1) % cs
            out = out + amp * ((g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - h) + (g[j1, i] * (1 - f) + g[j1, i + 1] * f) * h)
        return out / s.t


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
dsw = lambda s, s0: (s - s0 + P / 2) % P - P / 2
nWx, nWs = Noise(11, 1, 2), Noise(11, 2, 2); nP = Noise(3.4, 3, 2); nB = Noise(7, 4, 3); nLow = Noise(4, 5, 4); nMid = Noise(1.1, 6, 3); nFine = Noise(.28, 7, 2); nHill = Noise(6.5, 8, 4); nLk = Noise(4.6, 9, 4, .55); nWet = Noise(.7, 10, 3); nR = Noise(5, 11, 2)

RING = [-15.2, -3.6, 10.2]                                     # 環狀道路 (warp 座標)
LONG = [a2s(a) for a in (-92, -50, -12, 28, 66, 108, 151, 176, 203, 229)]          # 縱向道路
NOCROSS = [a2s(a) for a in (66, 108, -50)]                             # 這幾條不穿過湖區
RIV = [(a2s(98), 9, 30, 1.7, .30), (a2s(40), -3.6, 30, 1.3, .17), (a2s(165), 6, 30, 1.2, .16), (a2s(-55), 8, 30, 1.8, .26), (a2s(222), -3.6, 30, 1.2, .16),
       (a2s(84), -24, -1, .9, .20), (a2s(136), -24, -1, .9, .20), (a2s(-36), -24, 0, 1.0, .2), (a2s(190), -24, -3.6, .8, .13), (a2s(20), -24, -3.6, .8, .13)]     # 河/主渠 (s0, x0, x1, 蜿蜒, 半寬)


def warp(x, s):
    wx = (nWx(x, s) - .5) * 1.5; wsf = (nWs(x, s) - .5) * 1.5; pw = 1 - ss(-16.5, -14.2, x); return x + wx + pw * (nP(x, s) - .5) * 1.7, s + wsf


def unwarp(x, s):
    x = np.asarray(x, float); s = np.asarray(s, float); a, b = x.copy(), s.copy()
    for _ in range(4): u, v = warp(a, b); a, b = a - (u - x), b - (v - s)
    return a, b % P


def river_d(x, s):
    """到最近河道的距離 - 半寬 (負=水)"""
    d = np.full(x.shape, 9., np.float32); wm = np.full(x.shape, .2, np.float32)
    for k, (s0, xa, xb, me, hw) in enumerate(RIV):
        c = s0 + me * (np.sin(x * .55 + k * 1.7) * .6 + np.sin(x * .23 + k) * .9 + np.sin(x * 1.31 + k * 2.2) * .22); q = np.abs(dsw(s, c)) / 1.12 + np.maximum(0, np.maximum(xa - x, x - xb)) - hw * (1 + .25 * np.sin(x * 2.1 + k))
        d = np.minimum(d, q)
    return d


LAKES = [(3.6, a2s(112), 5.4, 19.5), (5.2, a2s(80), 4.0, 9.), (.8, a2s(137), 3.2, 8.), (3.4, a2s(-52), 5.2, 13.), (13.5, a2s(116), 3.4, 5.)]
ISL = [(4.6, a2s(118), 1.5, 2.4), (1.6, a2s(100), .7, 1.3), (6.3, a2s(92), .8, 1.0), (2.4, a2s(-45), 1.0, 1.6)]


def lake_f(x, s):
    """>0 水域，越大越深"""
    f = np.full(x.shape, -9., np.float32)
    for (cx, cs, rx, rs) in LAKES: f = np.maximum(f, 1 - np.sqrt(((x - cx) / rx) ** 2 + (dsw(s, cs) / rs) ** 2))
    f = f + (nLk(x, s) - .5) * 1.15
    for (cx, cs, rx, rs) in ISL: f = np.minimum(f, np.sqrt(((x - cx) / rx) ** 2 + (dsw(s, cs) / rs) ** 2) - 1 + (nB(x, s) - .5) * .9)
    return f


def forest_f(x, s): return x + (nB(x, s) - .5) * 5.5 - 19.6 + 1.6 * np.sin(s / P * math.tau * 3 + 1)


def height(x, s):
    lk = lake_f(x, s); rv = river_d(x, s); ff = ss(-.5, 5.5, forest_f(x, s)); n = nHill(x, s)
    h = ff * (n ** 1.6) * 3.6 + ss(-15, -10, x) * (1 - ss(-6, -3.5, x)) * (nB(x, s) - .35) * .55 + ss(10.5, 13, x) * (nB(x, s) - .3) * .5
    h = h * ss(.05, 1.1, rv) * ss(-.02, -.35, lk) if False else h * ss(.0, 1.3, rv) * (1 - ss(-.3, -.03, lk))
    return h - .10 * ss(-.05, .1, lk) - .05 * (rv < 0) + .0


# ---------------------------------------------------------------- 地塊分割 (warp 座標)
PAD, GRAIN, ORCH, PAST, TOWER, POND, NUTR, RESE, GREEN, MIX, TOWN = range(1, 12)
MINSZ = {PAD: (.42, 1.1), GRAIN: (1.15, 1.35), ORCH: (1.2, 1.3), PAST: (1.9, 2.0), TOWER: (1.15, 1.15), POND: (.62, 1.0), NUTR: (1.4, 1.5), RESE: (.42, .42), GREEN: (1.5, .9), MIX: (.9, 1.0), TOWN: (.5, .5)}
rects = []


def split(x0, s0, x1, s1, z, p):
    w, h = x1 - x0, s1 - s0; mx, ms = MINSZ[z]; cx, cs = w > 2 * mx, h > 2 * ms
    if (not cx and not cs) or (rng.random() > p and w < 5 * mx and h < 5 * ms and .33 < w / h < 3): rects.append((x0, s0, x1, s1, z)); return
    if cx and (not cs or w / mx > h / ms): c = x0 + w * rng.choice([.5, .5, .4, .6, .33, .67]); c = min(max(c, x0 + mx), x1 - mx); split(x0, s0, c, s1, z, p); split(c, s0, x1, s1, z, p)
    else: c = s0 + h * rng.choice([.5, .5, .4, .6, .33, .67]); c = min(max(c, s0 + ms), s1 - ms); split(x0, s0, x1, c, z, p); split(x0, c, x1, s1, z, p)


def zone_of(xm, sm):
    a = (s2a(sm) + 180) % 360 - 180; a = a + 360 if a < -110 else a
    if xm < RING[0]: return PAD
    if xm < RING[1]: return GRAIN
    if xm < RING[2]:
        for lo, hi, z in ((-111, -92, GREEN), (-92, -12, MIX), (-12, 28, RESE), (28, 66, GREEN), (66, 151, MIX), (151, 203, TOWER), (203, 229, POND), (229, 251, NUTR)):
            if lo <= a < hi: return z
        return MIX
    return ORCH if (int((a + 110) // 40) % 2 == 0) else PAST


cs_ = sorted(set([0.] + [float(v) for v in LONG] + [float(a2s(a)) for a in (10, 85, 130, -30, -72)] + [P])); cx_ = [X0 - 4] + RING + [X1 + 4]
for i in range(len(cx_) - 1):
    for j in range(len(cs_) - 1): split(cx_[i], cs_[j], cx_[i + 1], cs_[j + 1], (z := zone_of((cx_[i] + cx_[i + 1]) / 2, (cs_[j] + cs_[j + 1]) / 2)), .93 if z in (PAD, RESE, POND) else .82)
RC = np.array(rects); NR = len(RC); zt = RC[:, 4].astype(int)
C = lambda *v: np.array(v, np.float32)
GR = [(C(.83, .67, .31), 6), (C(.76, .59, .27), 5), (C(.86, .73, .40), 5), (C(.90, .80, .52), 3), (C(.46, .60, .24), 4), (C(.35, .51, .21), 4), (C(.26, .41, .17), 4), (C(.90, .77, .17), 2.6), (C(.47, .33, .21), 2.5), (C(.56, .42, .28), 2), (C(.54, .44, .64), .9), (C(.66, .31, .22), 1.1), (C(.62, .66, .32), 3)]
PD = [(C(.40, .60, .24), 5), (C(.52, .68, .27), 5), (C(.31, .50, .22), 3), (C(.76, .69, .29), 4), (C(.84, .72, .34), 3), (C(.29, .46, .48), 5), (C(.40, .55, .56), 3)]      # 後兩種 = 灌水鏡面
def pick(T, n): p = np.array([t[1] for t in T], float); k = rng.choice(len(T), n, p=p / p.sum()); return np.array([T[i][0] for i in k]), k
col = np.zeros((NR, 3), np.float32); kind = np.zeros(NR, np.int8); gc, gk = pick(GR, NR); pc, pk = pick(PD, NR)
for z, c in ((ORCH, C(.44, .53, .25)), (PAST, C(.47, .57, .28)), (TOWER, C(.60, .58, .52)), (POND, C(.24, .43, .42)), (NUTR, C(.55, .52, .46)), (GREEN, C(.50, .54, .38)), (MIX, C(.42, .55, .26))): col[zt == z] = c
col[zt == GRAIN] = gc[zt == GRAIN]; col[zt == PAD] = pc[zt == PAD]; col[zt == RESE] = gc[zt == RESE]; m = (zt == MIX) & (rng.random(NR) < .55); col[m] = gc[m]
wetp = (zt == PAD) & (pk >= 5); om = np.where(zt == ORCH)[0]; oc, _ = pick([(C(.44, .53, .25), 5), (C(.56, .57, .28), 3), (C(.62, .52, .33), 2.5), (C(.36, .50, .24), 3), (C(.60, .47, .40), 1.6)], len(om)); col[om] = oc; col *= (1 + rng.normal(0, .05, (NR, 1))).astype(np.float32); col += rng.normal(0, .012, (NR, 3)).astype(np.float32)
sz = np.c_[RC[:, 2] - RC[:, 0], RC[:, 3] - RC[:, 1]]; pivot = (zt == GRAIN) & (sz.min(1) > 1.75) & (sz.max(1) / sz.min(1) < 1.5) & (rng.random(NR) < .75)
rdir = np.where(zt == PAD, 1, (rng.random(NR) < .5).astype(int)); rsp = rng.uniform(.085, .15, NR).astype(np.float32); ramp = np.where(zt == PAD, .05, rng.uniform(.05, .13, NR)).astype(np.float32); harv = np.where((zt == GRAIN) & ~pivot & (gk < 4) & (rng.random(NR) < .4), rng.uniform(.25, .7, NR), 0).astype(np.float32)
ID = np.zeros((int((P + 8) * PX) + 2, int((X1 - X0 + 8) * PX) + 2), np.int16)
for i, (x0, s0, x1, s1, _) in enumerate(RC): ID[int(round((s0 + 4) * PX)):int(round((s1 + 4) * PX)), int(round((x0 - X0 + 4) * PX)):int(round((x1 - X0 + 4) * PX))] = i
print('地塊', NR, {int(z): int((zt == z).sum()) for z in np.unique(zt)}, '圓形灌溉', pivot.sum())


def lookup(xw, sw): return ID[np.clip(((sw % P + 4) * PX).astype(np.int32), 0, ID.shape[0] - 1), np.clip(((xw - X0 + 4) * PX).astype(np.int32), 0, ID.shape[1] - 1)]


def road_d(xw, sw, lk):
    d = np.full(xw.shape, 9., np.float32); big = np.full(xw.shape, .075, np.float32)
    for r in RING: d = np.minimum(d, np.abs(xw - r) - .085)
    for s0 in LONG:
        q = np.abs(dsw(sw, s0)) - .06; q = np.where(xw > 19.5, 9, q)
        if any(abs(s0 - n) < .01 for n in NOCROSS): q = np.where((xw > RING[1]) & (xw < RING[2]), 9, q)
        d = np.minimum(d, q)
    return d


CLS = dict(paddy=1, grain=2, lake=3, wet=4, orchard=5, pasture=6, forest=7, tower=8, pond=9, nutr=10, rese=11, green=12, road=13, river=14, mix=15, shore=16)


def shade(x, s, full=True):
    """回傳 rgb, rough, relief, cls"""
    xw, sw = warp(x, s); i = lookup(xw, sw); r = RC[i].astype(np.float32); swm = sw % P; z = zt[i]
    dx0, dx1, ds0, ds1 = xw - r[..., 0], r[..., 2] - xw, swm - r[..., 1], r[..., 3] - swm; e = np.minimum(np.minimum(dx0, dx1), np.minimum(ds0, ds1))
    lk = lake_f(x, s); rv = river_d(x, s); rd = road_d(xw, sw, lk); ff = forest_f(x, s); low = nLow(x, s); mid = nMid(x, s); fin = nFine(x, s); gr = rng.random(x.shape, np.float32)
    cls = np.select([z == PAD, z == GRAIN, z == ORCH, z == PAST, z == TOWER, z == POND, z == NUTR, z == RESE, z == GREEN], [1, 2, 5, 6, 8, 9, 10, 11, 12], 15).astype(np.int8)
    c = col[i].copy(); rough = np.full(x.shape, .92, np.float32); rel = np.zeros(x.shape, np.float32)
    def mix(mask, colr, k=1.):
        w = np.clip(mask * k, 0, 1)[..., None].astype(np.float32); c[...] = c * (1 - w) + np.asarray(colr, np.float32) * w
    # --- 作物行紋
    t = np.where(rdir[i] == 1, dx0, ds0); u = np.where(rdir[i] == 1, ds0, dx0); fld = (cls <= 2) | (cls == 11) | (cls == 15)
    st = np.sin(t / rsp[i] * math.tau) * ramp[i]; band = (np.floor(t / (rsp[i] * 5)).astype(int) % 2) * .06 - .03
    pv = pivot[i]; cx, cs = (r[..., 0] + r[..., 2]) / 2, (r[..., 1] + r[..., 3]) / 2; rr = np.hypot(xw - cx, swm - cs); pr = np.minimum(r[..., 2] - r[..., 0], r[..., 3] - r[..., 1]) / 2 - .1; ang = np.arctan2(swm - cs, xw - cx)
    st = np.where(pv, np.sin(rr / .1 * math.tau) * .06, st); band = np.where(pv, ((np.floor((ang + i % 7) / (math.tau / 6)).astype(int) % 3) - 1) * .09, band)
    c *= np.where(fld, 1 + st + band, 1)[..., None]
    hv = fld & (u / np.where(rdir[i] == 1, r[..., 3] - r[..., 1], r[..., 2] - r[..., 0]) < harv[i]); mix(hv, C(.80, .70, .47), .75); rel += np.where(fld, st * .5 + np.where(hv, -.03, 0), 0)
    tram = fld & (cls == 2) & ~pv & (np.abs((t % .62) - .31) < .014); mix(tram, C(.50, .40, .26), .45)
    out = pv & (rr > pr); mix(out, C(.55, .55, .30), .9); mix(pv & (np.abs(rr - pr) < .025), C(.62, .52, .36), .8)
    arm = pv & (rr < pr) & (np.abs(np.sin(ang - i * 1.3)) * rr < .02) & (np.cos(ang - i * 1.3) > 0); mix(arm, C(.92, .92, .9))
    # --- 灌水稻田
    wp = wetp[i] & (e > .035); rough[wp] = .28; mix(wp, C(.36, .52, .55), .35 * low); mix(wp & (np.sin(t / .1 * math.tau) > .5), C(.40, .60, .27), .45)
    # --- 牧場、果園、混合區
    past = cls == 6; mix(past, C(.60, .60, .33), ss(.45, .75, mid) * .55); mix(past, C(.33, .47, .20), ss(.55, .3, mid) * 0 + (mid < .4) * .3)
    orc = cls == 5; g1 = .17; ox, os_ = (dx0 - .12) / g1, (ds0 - .12) / g1; od = np.hypot(ox - np.round(ox), os_ - np.round(os_)); mix(orc & (e > .1) & (od < .34), C(.20, .30, .12), .85); mix(orc & (np.abs(os_ - np.round(os_)) > .38), C(.62, .58, .36), .28)
    mx = cls == 15; mix(mx, C(.40, .53, .25), mid * .5)
    # --- 農場塔區、養分廠、研究站、溫室、魚池
    tw = cls == 8; mix(tw & (e > .22), C(.45, .56, .28), .9); mix(tw & (e > .34) & (i % 4 != 0), C(.68, .65, .57), .9); mix(tw & (np.abs(e - .24) < .03), C(.30, .42, .18), .8)
    nu = cls == 10; mix(nu & (np.sin(ds0 / .16 * math.tau) > .1) & (i % 3 == 0) & (e > .15), C(.30, .20, .12), .9)
    re = cls == 11; gn = cls == 12; mix(gn, C(.70, .69, .62), (e < .12) * .8)
    po = cls == 9; pin = po & (e > .07); hue = ((i * 37) % 10 / 10.)[..., None]; c[pin] = (C(.13, .34, .36) * (1 - hue) + C(.30, .46, .30) * hue)[pin]; rough[pin] = .25; mix(po & ~pin, C(.66, .60, .44)); foam = pin & (np.hypot((ds0 % .5) - .25, dx0 - (r[..., 2] - r[..., 0]) / 2) < .035); mix(foam, C(.92, .95, .95), .85)
    # --- 地塊邊界 / 田埂 / 樹籬
    bw = np.where(cls == 1, .032, .036); hedge = ((i * 7919) % 5 < 2) & ((cls == 2) | (cls == 6) | (cls == 15)); mix((e < bw) & ((cls <= 2) | (cls == 6) | (cls == 15) | (cls == 11) | orc), np.where(cls[..., None] == 1, C(.60, .62, .36), C(.63, .54, .37)), .85); mix(hedge & (e > .035) & (e < .085), C(.18, .28, .11), .8)
    # --- 森林
    fo = ff > 0; w = ss(-.35, .25, ff + (mid - .5) * 1.4); mix(w, C(.13, .215, .085) * (.7 + .8 * mid[..., None])); clr = fo & (nB(x + 3, s) > .69); mix(clr, C(.40, .50, .23), .85); trail = fo & (np.abs(np.sin(s * .42 + 2.6 * nR(x, s) * 3)) < .012); mix(trail, C(.60, .50, .34), .8); cls[fo & (w > .5)] = 7; cls[clr] = 6
    # --- 道路
    ro = (rd < 0) & ~(w > .9); mix(np.clip(.06 - rd, 0, .06) / .06 * (1 - w), C(.56, .55, .38), .8); mix(ro, C(.46, .45, .43)); mix(ro & (rd < -.077), C(.92, .88, .72), .7); cls[ro] = 13; rough[ro] = .8; rel[ro] += .02
    # --- 濕地、湖岸、湖、河
    we = (lk > -.24) & (lk < 0) & (w < .8); wk = ss(-.24, -.14, lk + (mid - .5) * .12) * (1 - w); mix(we * wk, C(.42, .47, .22) * (.75 + .5 * mid[..., None])); wb = we & (wk > .35) & (nWet(x, s) > .585); mix(wb, C(.18, .37, .37)); rough[wb] = .1; mix(we & (wk > .35) & (nWet(x, s) < .36), C(.63, .57, .30), .75); cls[we & (wk > .4)] = 4
    sh = (lk > -.035) & (lk < .012); mix(sh, C(.82, .74, .54), .9); cls[sh] = 16
    la = lk > 0; dp = ss(0, .42, lk)[..., None]; wc = C(.20, .47, .46) * (1 - dp) + C(.045, .20, .27) * dp; wc = wc * (1 + (nMid(x * .4, s) - .5)[..., None] * .25); c[la] = wc[la]; mix(la & (lk < .035), C(.46, .62, .52), .7); rough[la] = .24; cls[la] = 3; rel[la] = 0
    cha = ~la & (z == PAD) & (np.abs(np.abs(xw - RING[0] + .28) - 0) < .07); mix(cha, C(.16, .38, .42)); rough[cha] = .1
    rb = (rv < .11) & ~la; mix(rb, C(.45, .47, .26), .7); mix((rv < .035) & ~la, C(.74, .68, .50), .8); rw = (rv < 0) & ~la; c[rw] = C(.13, .36, .40); rough[rw] = .25; cls[rw] = 14; rel[rw] = -.05
    br = ro & (rv < .05) & ~la; mix(br, C(.80, .78, .72)); rough[br] = .8; cls[br] = 13
    # --- 細紋理
    v = 1 + (low - .5) * .20 + (mid - .5) * .16 + (fin - .5) * .16 + (gr - .5) * .07; wt = la | rw | wb; c *= np.where(wt, 1 + (fin - .5) * .06, v)[..., None]; rel += np.where(wt, 0, (fin - .5) * .10) + np.where(fo, (mid - .5) * .25, 0)
    return np.clip(c, 0, 1), rough, rel, cls


def save(im, name, q, lim=None):
    p = os.path.join(TEX, name)
    while True:
        im.save(p, quality=q, subsampling=2)
        if lim is None or os.path.getsize(p) < lim or q < 50: break
        q -= 5
    print(name, im.size, f'{os.path.getsize(p) / 1e6:.2f} MB q={q}')


if __name__ == '__main__':
    xs = (X0 + (np.arange(W) + .5) / PX).astype(np.float32); cl = []; prev = []
    for k in range(3):
        sv = ((np.arange(H3) + .5 + k * H3) / H * P).astype(np.float32); X, S = np.meshgrid(xs, sv); c, ro, rel, cs = shade(X, S); cl.append(cs[::8 // Q if Q < 8 else 1, ::8 // Q if Q < 8 else 1])
        im = Image.fromarray((c[::-1] * 255).astype(np.uint8)); save(im, f'M05_land{k}_c.jpg', 86, 3.4e6); prev.append(im.resize((768, 864)))
        nx = -np.gradient(rel, axis=1) * PX * .35; ny = np.gradient(rel, axis=0) * PX * .35 * 1.; v = np.dstack([nx, -ny, np.ones_like(nx)])[::-1]; v /= np.linalg.norm(v, axis=2, keepdims=True)
        save(Image.fromarray(((v * .5 + .5) * 255).astype(np.uint8)).resize((1536, 1728), Image.LANCZOS), f'M05_land{k}_n.jpg', 84, 1.6e6); save(Image.fromarray((ro[::-1] * 255).astype(np.uint8)).resize((1024, 1152), Image.LANCZOS), f'M05_land{k}_r.jpg', 82)
    # 預覽：s 往上，從下到上 = 扇區 0,1,2
    pv = Image.new('RGB', (768 * 3 + 20, 864)); [pv.paste(p, (k * 778, 0)) for k, p in enumerate(prev)]; pv.save(os.path.join(HERE, '..', '..', 'build', 'tmp', 'B', 'map.png'))
    cl = np.concatenate(cl); ch, cw = cl.shape
    def cls_at(x, s): return cl[np.clip((np.asarray(s) % P / P * ch).astype(int), 0, ch - 1), np.clip(((np.asarray(x) - X0) / (X1 - X0) * cw).astype(int), 0, cw - 1)]
    out = {}
    # 高度格點
    gx = np.linspace(X0, X1, 217).astype(np.float32); gs = np.linspace(0, P, 721).astype(np.float32); GX, GS = np.meshgrid(gx, gs); hh = height(GX, GS); hh[-1] = hh[0]; out.update(gx=gx, gs=gs, h=hh)
    r2 = np.random.default_rng(77)
    def grid(sp, x0=X0, x1=X1, j=.45):
        nx, ns = int((x1 - x0) / sp), int(P / sp); a, b = np.meshgrid((np.arange(nx) + .5) * sp + x0, (np.arange(ns) + .5) * P / ns); q = np.c_[a.ravel(), b.ravel()]; return q + r2.uniform(-j, j, q.shape) * sp
    near = lambda q, d: river_d(q[:, 0], q[:, 1]) > d
    # 森林
    q = grid(.29, 13); q = q[(cls_at(q[:, 0], q[:, 1]) == 7) & (q[:, 0] < 29.7)]; q = q[near(q, .08)]; out['forest'] = q
    # 樹籬、河岸、濕地零散樹
    q = grid(.16); xw, sw = warp(q[:, 0], q[:, 1]); i = lookup(xw, sw); r = RC[i]; e = np.minimum(np.minimum(xw - r[:, 0], r[:, 2] - xw), np.minimum(sw % P - r[:, 1], r[:, 3] - sw % P)); k = cls_at(q[:, 0], q[:, 1]); hd = ((i * 7919) % 5 < 2) & (e < .1) & (e > .02) & np.isin(k, (2, 6, 15)); rv = river_d(q[:, 0], q[:, 1]); bank = (rv > .06) & (rv < .3) & np.isin(k, (1, 2, 5, 6, 15, 8)) & (r2.random(len(q)) < .5)
    isl = (k == 4) & (r2.random(len(q)) < .10); lone = (k == 6) & (r2.random(len(q)) < .012); avenue = np.zeros(len(q), bool); rd = road_d(xw, sw, None); avenue = (rd > .03) & (rd < .13) & np.isin(k, (8, 11, 12, 15, 2, 5)) & (r2.random(len(q)) < .55); lfi = lake_f(q[:, 0], q[:, 1]); onisl = (lfi < -.02) & (k != 3) & np.any([((q[:, 0] - a) / b) ** 2 + (dsw(q[:, 1], c) / d) ** 2 < 1.6 for a, c, b, d in ISL], 0) & (r2.random(len(q)) < .5)
    plaza = (k == 8) & (e > .17) & (e < .27) & (r2.random(len(q)) < .5); park = (k == 8) & (i % 4 == 0) & (e > .3) & (r2.random(len(q)) < .12); out['hedge'] = q[hd | bank | isl | lone | avenue | onisl | plaza | park]
    # 果樹 (對齊貼圖上的格點)
    L = []; 
    for ri in np.where(zt == ORCH)[0]:
        x0, s0, x1, s1, _ = RC[ri]; a, b = np.meshgrid(np.arange(x0 + .12, x1 - .1, .17), np.arange(s0 + .12, s1 - .1, .17)); a, b = a.ravel(), b.ravel(); keep = (a - x0 > .1) & (x1 - a > .1) & (b - s0 > .1) & (s1 - b > .1); a, b = unwarp(a[keep], b[keep]); L.append(np.c_[a, b, np.full(len(a), ri % 5)])
    q = np.concatenate(L); q = q[(cls_at(q[:, 0], q[:, 1]) == 5) & (q[:, 0] < X1)]; out['orchard'] = q
    # 農舍群：麥田/牧場/稻田地塊角落
    L = []
    for ri in np.where(np.isin(zt, (GRAIN, PAST, PAD, MIX, ORCH)))[0]:
        if r2.random() > {GRAIN: .55, PAST: .7, PAD: .10, MIX: .5, ORCH: .3}[zt[ri]]: continue
        x0, s0, x1, s1, z = RC[ri]; a = r2.choice([x0 + .28, x1 - .28]); b = r2.choice([s0 + .3, s1 - .3]); a, b = unwarp(np.array([a]), np.array([b])); 
        if X0 + .5 < a[0] < 21 and cls_at(a, b)[0] in (1, 2, 5, 6, 15) and river_d(a.astype(np.float32), b.astype(np.float32))[0] > .3 and lake_f(a.astype(np.float32), b.astype(np.float32))[0] < -.2: L.append((a[0], b[0], r2.integers(4) * 90, z))
    out['farm'] = np.array(L)
    # 溫室：綠屋區地塊內成排
    L = []
    for ri in np.where(zt == GREEN)[0]:
        x0, s0, x1, s1, _ = RC[ri]; 
        for b in np.arange(s0 + .24, s1 - .18, .20):
            for a in np.arange(x0 + .55, x1 - .4, .86): L.append((a, b))
    q = np.array(L); a, b = unwarp(q[:, 0], q[:, 1]); q = np.c_[a, b]; f = (cls_at(a, b) == 12) & (lake_f(a.astype(np.float32), b.astype(np.float32)) < -.2) & (river_d(a.astype(np.float32), b.astype(np.float32)) > .35); out['green'] = q[f]
    for nm, z in (('tower', TOWER), ('nutr', NUTR), ('rese', RESE), ('pond', POND)):
        k = zt == z; a, b = unwarp((RC[k, 0] + RC[k, 2]) / 2, (RC[k, 1] + RC[k, 3]) / 2); f = (lake_f(a.astype(np.float32), b.astype(np.float32)) < -.12) & (river_d(a.astype(np.float32), b.astype(np.float32)) > .4); out[nm] = np.c_[a, b, sz[k]][f]
    # 湖上：網箱、船；牛、草捆、農機
    q = grid(.55, -3, 10); f = lake_f(q[:, 0].astype(np.float32), q[:, 1].astype(np.float32)); cage = (f > .16) & (np.abs(dsw(q[:, 1], a2s(136))) < 5) ; out['cage'] = q[cage]; out['boat'] = q[(f > .12) & ~cage & (r2.random(len(q)) < .10)]
    q = grid(.22); k = cls_at(q[:, 0], q[:, 1]); out['cow'] = q[(k == 6) & (nB(q[:, 0].astype(np.float32), q[:, 1].astype(np.float32)) > .5) & (r2.random(len(q)) < .22) & (q[:, 0] < 20)]
    q = grid(.2); xw, sw = warp(q[:, 0], q[:, 1]); i = lookup(xw, sw); r = RC[i]; u = np.where(rdir[i] == 1, (sw % P - r[:, 1]) / (r[:, 3] - r[:, 1]), (xw - r[:, 0]) / (r[:, 2] - r[:, 0])); k = cls_at(q[:, 0], q[:, 1]); out['bale'] = np.c_[q, rdir[i]][(k == 2) & (harv[i] > 0) & (u < harv[i] - .05) & (u > .05) & (r2.random(len(q)) < .5)]
    L = [(x0 + (x1 - x0) * (h if d == 0 else r2.uniform(.2, .8)), s0 + (s1 - s0) * (h if d == 1 else r2.uniform(.2, .8)), d) for (x0, s0, x1, s1, _), h, d in zip(RC, harv, rdir) if h > 0]; q = np.array(L); a, b = unwarp(q[:, 0], q[:, 1]); f = cls_at(a, b) == 2; out['harvester'] = np.c_[a, b, q[:, 2]][f]
    for k, v in out.items(): print(k, v.shape)
    np.savez_compressed(os.path.join(HERE, 'M05_map.npz'), P=P, X0=X0, X1=X1, **out)
