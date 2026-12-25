"""M04 貼圖產生器 (系統 python + PIL)：python blender/modules/M04_tex.py [map|atlas]
map  : M04_gk / M04_gc 展開地圖 (保留段 / 剖面切口段)，_c 顏色 _e 街燈 _r 粗糙 _n 法線
atlas: M04_bld 建築外牆與屋頂合集"""
import sys, os, time, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import M04_city as c
from M04_city import *
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'web', 'public', 'tex'))
XW = 80.0                                   # 貼圖涵蓋 x = -40..40
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def save(n, a, q=88, sub=2): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, n + '.jpg'), quality=q, subsampling=sub, optimize=True); print(n, os.path.getsize(os.path.join(OUT, n + '.jpg')) // 1000, 'KB')

def paint(x, s):
    F = fields(x, s); ty = F['ty']; N = x.shape; px = XW / 4096
    n0 = noise(x, s, 9, 21, 3); n1 = noise(x, s, 1.6, 22, 3); n2 = noise(x, s, .35, 23, 2); hb = hsh(F['cell'], F['m'], F['n']); hb2 = hsh(F['m'], F['cell'], F['n']); hc = hsh(F['cell'], F['cell'] * 0 + 3)
    col = np.zeros(N + (3,), np.float32); E = np.zeros(N + (3,), np.float32); rough = np.full(N, .92, np.float32); hgt = n2 * .25
    def mix(m, cc, k=1.):
        nonlocal col
        m = np.clip(np.asarray(m, np.float32) * k, 0, 1)[..., None]; col = col * (1 - m) + np.asarray(cc, np.float32) * m
    aa = lambda d, w=px * .8: np.clip(.5 - d / (2 * w), 0, 1)         # d<0 = 內
    is_ = lambda *k: np.isin(ty, [TI[v] for v in k])
    # ---- 底色：每種分區的地坪
    grass = (rgb('#5f7a35') * (1 - n0[..., None]) + rgb('#8b9a4c') * n0[..., None]) * (.84 + .3 * n1[..., None]) * (.93 + .14 * n2[..., None])
    stone = np.array([.70, .68, .63]) * (.90 + .16 * hb[..., None]) * (.96 + .08 * n2[..., None]); col[:] = stone
    mix(is_('mid'), np.array([.69, .66, .60]) * (.88 + .18 * hb[..., None])); mix(is_('old'), np.array([.72, .62, .50]) * (.85 + .22 * hb[..., None])); mix(is_('cbd'), np.array([.72, .72, .70]) * (.86 + .2 * hb[..., None])); mix(is_('indus'), np.array([.57, .57, .56]) * (.85 + .25 * hb[..., None]))
    mix(is_('bar', 'sub', 'campus', 'park', 'forest', 'sport'), grass)
    lp, lq, de = F['lp'], F['lq'], F['de']; iw, ih = F['bx'] / 2 - F['sw'] / 2, F['by'] / 2 - F['sw'] / 2
    # 中密度：天井綠地；空地 = 口袋公園
    cy = is_('mid') & (de > .20); mix(cy * aa(.22 - de), grass * 1.02); mix(is_('mid') & (hb < 0), grass)
    mix(cy & (hb2 > .55) & (np.hypot(lp - .08, lq) < .055), [.35, .62, .68])                          # 中庭水池
    # 巷道與步道
    mix(is_('bar') & (np.abs(lq) < .035), [.72, .70, .64]); mix(is_('bar') & (np.abs(lp) < .03), [.66, .65, .60]); mix(is_('bar') & (np.hypot(lp, lq) < .10), [.78, .56, .40])
    pr = is_('sub') & (np.abs(lp) < .02); mix(pr, [.62, .60, .55]); mix(is_('sub') & (np.abs(np.abs(lq) - .10) < .012), [.70, .68, .62]); gd = is_('sub') & (np.abs(lq) > .17) & (hsh(np.floor(lp / .15), F['m'], F['n']) > .6); mix(gd, [.47, .50, .24])
    mix(is_('campus') & ((np.abs(lp - lq * (hb - .5) * 3) < .028) | (np.abs(lq + lp * (hb2 - .5) * 1.6 - .2) < .028)), [.78, .73, .62])
    # 農園色塊
    if is_('farm').any():
        pal = np.array([rgb(v) for v in ('#6f8f3a', '#93a24a', '#c9ac4e', '#4d7a3c', '#8d6f8f', '#a9b45c', '#7a5b3c', '#5d8f58')]); k = (hb * 7.99).astype(int); row = .5 + .5 * np.sin((np.where(hb2 > .5, lp, lq)) * TAU / .055); mix(is_('farm'), pal[k] * (.80 + .22 * row[..., None]) * (.9 + .2 * n1[..., None]))
    # 運動園區
    sp = is_('sport')
    if sp.any():
        big = 1.33; kind = np.select([hb < .22, hb < .40, hb < .50, hb < .80], [0, 2, 3, 4], 5); L_, W_ = .95, .46                       # 田徑場 / 球場群 / 泳池 / 球場
        sd = np.hypot(np.maximum(np.abs(lp) - (L_ - W_), 0), lq) - W_ if True else 0; q = sp & (kind == 0)
        mix(q * aa(sd - .16), [.70, .33, .22]); ln = q & (sd < .16) & (sd > 0) & (np.abs((sd / .032) % 1 - .5) > .38); mix(ln, [.93, .86, .8]); mix(q * aa(sd), rgb('#5d8c3a') * (.92 + .16 * ((np.floor(lp / .1) % 2)))[..., None])
        r = np.maximum(np.abs(lp) - .53, np.abs(lq) - .34); mix(q & (np.abs(r) < .011), [.95, .95, .92]); mix(q & (r < 0) & ((np.abs(lp) < .01) | (np.abs(np.hypot(lp, lq) - .09) < .01)), [.95, .95, .92])
        q = sp & (kind == 2); gx, gy = (lp + 9) % .46 - .23, (lq + 9) % .66 - .33; r = np.maximum(np.abs(gx) - .16, np.abs(gy) - .26); cc = np.where((hsh(np.floor((lp + 9) / .46), np.floor((lq + 9) / .66)) > .45)[..., None], rgb('#3f6f96'), rgb('#4c8a5c')); ins = q & (de > .1); mix(ins & (r < .05), [.66, .42, .30]); mix(ins & (r < 0), cc); mix(ins & (np.abs(r + .02) < .009), [.95, .95, .95]); mix(ins & (r < 0) & (np.abs(gy) < .008), [.95, .95, .95])
        q = sp & (kind == 3); r = np.maximum(np.abs(lp) - .5, np.abs(lq) - .25); mix(q & (r < .22), [.82, .80, .74]); mix(q & (r < 0), [.22, .60, .70]); mix(q & (r < -.02) & (np.abs((lq / .06) % 1 - .5) > .42), [.85, .95, .97]); r = np.hypot(lp - .2, lq - .85) - .3; mix(q & (r < .1), [.82, .80, .74]); mix(q & (r < 0), [.26, .66, .72]); rough = np.where(q & (r < 0), .1, rough)
        q = sp & (kind == 4); gx, gy = np.abs(lp) - .70, lq; r = np.maximum(np.abs(gx) - .52, np.abs(gy) - .82); stripe = (.90 + .2 * (np.floor((lq + 9) / .13) % 2))[..., None]; mix(q & (r < 0), rgb('#62923c') * stripe); mix(q & (np.abs(r + .04) < .010), [.95, .95, .92]); mix(q & (r < -.04) & ((np.abs(gy) < .010) | (np.abs(np.hypot(gx, gy) - .14) < .010)), [.95, .95, .92])
        q = sp & (kind == 5); r = np.hypot(lp + .5, lq + .8); an = np.arctan2(lq + .8, lp + .5); mix(q & (r < 1.25) & (an > .05) & (an < 1.52), rgb('#6d9a42')); mix(q & (r < .62) & (an > .05) & (an < 1.52), [.70, .47, .30]); r2 = np.maximum(np.abs(lp + .2), np.abs(lq + .5)); mix(q & (r2 < .2), rgb('#6d9a42'))
        E += (sp & (de > 0) & (kind != 3) & (kind != 5))[..., None] * np.array([.10, .11, .12])
    # 公園：步道、草坡、林地
    pk = is_('park', 'forest'); tm = treemask(x, s, F); d = path(x, s, F)
    mix(is_('park') & (n1 > .62) & (tm < .2), rgb('#a5ad58') * (.9 + .2 * n2[..., None])); fl = is_('park') & (noise(x, s, 1.1, 90, 1) > .80) & (tm < .3); mix(fl, np.where((hsh(np.floor(x / 1.5), np.floor(s / 1.5)) > .5)[..., None], rgb('#c98a9c'), rgb('#d7b75a')) * (.8 + .4 * n2[..., None]), .75)
    tree = (rgb('#2f4a22') * (1 - n2[..., None]) + rgb('#5a7436') * n2[..., None]) * (.75 + .5 * n1[..., None]); mix(sm(.25, .7, tm) * .9, tree)
    mix(is_('park') * aa(d - .045), [.80, .72, .56]); mix(is_('forest') * aa(d - .025), [.66, .56, .42])
    # ---- 街道
    urb = ~is_('park', 'forest', 'farm'); st = -de; w_ = F['sw'] / 2
    mix(urb * aa(st + .035) * 0, stone); mix(urb * aa(de - .035), np.array([.74, .72, .67]))                  # 人行道 (街緣)
    rd = urb * aa(de); rc = np.where(is_('old')[..., None], np.array([.52, .46, .40]), np.array([.27, .28, .30])); mix(rd, rc * (.92 + .16 * n2[..., None]))
    mix(is_('farm') * aa(de), [.55, .48, .36])
    car = (hsh(np.floor(lp / .05), np.floor(lq / .024), F['cell']) > .90) & (rd > .9) & ~is_('old'); mix(car & (np.abs(de + w_ * .55) < .014), np.stack([.5 + .5 * hb2] * 3, -1), .8)
    # ---- 幹道
    cl = F['coll'] * 0 + F['coll']; mix(aa(cl - .05), [.72, .70, .65]); mix(aa(cl), [.25, .26, .28]); X, S = F['X'], F['S']
    dash = lambda t, a, b: ((t / a) % 1) < b
    mix((cl < 0) & (np.abs(F['dc']) < .007) & dash(x + s, .11, .55), [.86, .84, .76])
    he = F['hel']; mix(aa(he - .09), [.74, .66, .52]); mix(aa(he), [.30, .28, .28]); mix((np.abs(F['hl'] - 0) < .05), rgb('#6d8440')); mix(np.abs(F['hl'] - .11) < .008, [.75, .45, .3])
    for d_, hw, t in ((F['dv'], MAINW, x), (F['dr'], RINGW, s)):
        mix(aa(d_ - hw - .10), np.array([.73, .71, .66])); mix((np.abs(d_ - hw - .055) < .035) * .9, rgb('#5c7434'))                       # 人行道＋植生帶
        mix(aa(d_ - hw), np.array([.23, .24, .26]) * (.93 + .14 * n2[..., None])); mix(d_ < .062, rgb('#64803a') * (.85 + .3 * n1[..., None])); mix(np.abs(d_ - .032) < .012, [.60, .57, .52])   # 中央綠帶與電車軌
        for k in (.42, .66, .85): mix((np.abs(d_ - .062 - (hw - .062) * k) < .007) & dash(t, .10, .5) & (k != .85), [.88, .88, .84])
        mix(np.abs(d_ - hw + .012) < .006, [.85, .85, .80]); v = (np.abs(((d_ - .062) / (hw - .062) * 3) % 1 - .5) < .22) & (d_ > .062) & (d_ < hw) & (hsh(np.floor(t / .05), np.floor((d_ - .062) / (hw - .062) * 3)) > .90) & (((t / .05) % 1) < .75); mix(v, np.stack([hsh(np.floor(t / .05), np.floor(d_ * 99))] * 3, -1) * .9, .9)
    # 路口圓環
    co = np.hypot(F['dv'], F['dr']); mix(aa(co - .62), [.74, .72, .67]); mix(aa(co - .56), [.24, .25, .27]); mix(aa(co - .28), rgb('#6c8a3e') * (.85 + .3 * n1[..., None])); mix(np.abs(co - .17) < .02, [.80, .72, .56]); mix(co < .075, [.35, .62, .68])
    mix((np.abs(co - .42) < .008) & dash(np.arctan2(F['X'] - np.round(F['X']), S), .1, .5), [.85, .85, .8])
    # 底環路外的坡腳綠帶
    mix(F['out'] & (F['dr'] > RINGW + .1), tree)
    # 曙光廣場
    r = np.hypot(x - LANDMARK[0][0], wrap(s - LANDMARK[0][1] * K)); an = np.arctan2(wrap(s - LANDMARK[0][1] * K), x - LANDMARK[0][0]); mix(aa(r - 1.18), np.array([.80, .77, .70]) * (.92 + .1 * ((np.floor(r / .09) + np.floor(an / TAU * 24)) % 2))[..., None]); mix((np.abs(r - .95) < .06) & (np.abs((an / TAU * 12) % 1 - .5) < .36), [.38, .64, .70]); mix((np.abs(r - .72) < .08) & (np.abs((an / TAU * 12 + .5) % 1 - .5) < .38), rgb('#6c8a3e'))
    # ---- 水岸與水面
    w = F['w']; built = is_('cbd', 'mid', 'old', 'bar'); road_ = np.minimum(np.minimum(F['ring'], F['aven']), F['coll']) < 0; land = ~road_
    mix(land * built * aa(w - .30), np.array([.80, .75, .66]) * (.94 + .1 * (np.floor((x + s) / .1) % 2))[..., None]); mix(land * built * (np.abs(w - .22) < .035), rgb('#5d7a38')); mix(land * (~built) * aa(w - .17), rgb('#7d8f4a')); mix(land * (~built) * aa(w - .07), [.80, .73, .55])
    dp = sm(0, 1.6, -w); wc = rgb('#4d9aa0') * (1 - dp[..., None]) + rgb('#1f5873') * dp[..., None]; mix(aa(w), wc * (.94 + .12 * n1[..., None])); mix(np.abs(w + .02) < .02, [.70, .80, .76], .6); rough = np.where(w < 0, .10, rough)
    # ---- 街燈
    warm = np.array([1., .74, .42]); cool = np.array([.95, .93, .85]); L_ = np.zeros(N, np.float32); g = lambda d2, r: np.exp(-d2 / (r * r))
    for d_, hw, t in ((F['dv'], MAINW, x), (F['dr'], RINGW, s)): u = ((t / .30) % 1 - .5) * .30; L_ = np.maximum(L_, g((d_ - hw - .02) ** 2 + u * u, .045)); L_ = np.maximum(L_, .20 * (d_ < hw) * (1 + .3 * np.sin(t * 9)))
    u = (((x + s) / .28) % 1 - .5) * .28; L_ = np.maximum(L_, .8 * g((np.abs(F['dc']) - MIDW - .01) ** 2 + u * u * .5, .035)); L_ = np.maximum(L_, .13 * (cl < 0)); L_ = np.maximum(L_, .8 * g((F['hl'] - .18) ** 2 + u * u * .5, .04))
    lit = is_('mid', 'cbd', 'old', 'bar', 'sub', 'campus'); u = (((lp + 50) / .30) % 1 - .5) * .30; v = (((lq + 50) / .30) % 1 - .5) * .30; k = np.where(iw - np.abs(lp) < ih - np.abs(lq), v, u); L_ = np.maximum(L_, lit * (.42 + .25 * is_('cbd', 'old')) * g((de + .012) ** 2 + k * k, .03)); L_ = np.maximum(L_, .07 * lit * (de < 0))
    L_ = np.maximum(L_, is_('park') * .55 * g((d - .06) ** 2 * .6 + (((x * 1.3 + s) / .5) % 1 - .5) ** 2 * .25, .035)); land_l = w > .02; L_ = L_ * np.where(road_, 1, land_l); L_ = np.maximum(L_, built * land * .9 * g((w - .10) ** 2 + ((((x - s) / .22) % 1 - .5) * .22) ** 2 * .5, .032))
    E += L_[..., None] * warm; E += (is_('cbd') * (n1 > .5) * (de < .05) * .10)[..., None] * cool; r_ = r < 1.18; E += (r_ * .12)[..., None] * warm; mask = (w > 0) | road_; E *= mask[..., None]
    hgt = hgt + tm * n2 * 1.3 + (de > 0) * .25 - (w < 0) * .3 + (w < 0) * (noise(x, s, .5, 61, 2) * .5) - road_ * .1
    return np.clip(col, 0, 1).astype(np.float32), np.clip(E, 0, 1).astype(np.float32), rough, hgt.astype(np.float32)

def footprints(a0, a1, W, H):
    """建築腳印遮罩 → 環境遮蔽"""
    P = place(); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); sa, sb = a0 * K, a1 * K
    for nm, A in P.items():
        w, h = PROTO[nm][1:]
        for x, s, r, sx, sy, sz in A:
            for k in (-1, 0, 1):
                q = s + k * C
                if not sa - 1 < q < sb + 1: continue
                cr, sr = math.cos(r), math.sin(r); u, v = w * sx / 2, h * sy / 2
                d.polygon([((x + a * u * cr - b * v * sr + XW / 2) / XW * W, (q + a * u * sr + b * v * cr - sa) / (sb - sa) * H) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], fill=255)
    return im

def normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.dstack([-dx, dy, np.ones_like(h)]); return v / np.linalg.norm(v, axis=2, keepdims=True) * .5 + .5

def build_map(name, a0, a1, W, H, q):
    t = time.time(); col = np.zeros((H, W, 3), np.float32); em = np.zeros_like(col); ro = np.zeros((H, W), np.float32); hh = np.zeros((H, W), np.float32); xs = -XW / 2 + XW * (np.arange(W) + .5) / W; ss = K * (a0 + (a1 - a0) * (np.arange(H) + .5) / H)
    for k in range(0, H, 256): X, S_ = np.meshgrid(xs, ss[k:k + 256]); col[k:k + 256], em[k:k + 256], ro[k:k + 256], hh[k:k + 256] = paint(X, S_)
    fp = footprints(a0, a1, W, H); r = W / XW; ao = np.asarray(fp.filter(ImageFilter.BoxBlur((.075 * r, .075 * r * H / W * XW / ((a1 - a0) * K)))).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255; col *= (1 - .50 * ao)[..., None]; em *= (1 - .3 * ao)[..., None]
    # 影像列 0 = v 最大 (UV 由下往上)，所以上下翻轉
    save(name + '_c', col[::-1], q); half = lambda a, k: np.asarray(Image.fromarray((np.clip(a[::-1], 0, 1) * 255).astype(np.uint8)).resize((W // k, H // k), Image.LANCZOS), np.float32) / 255
    save(name + '_e', half(em, 2), 86); save(name + '_r', half(ro, 4), 82); hs = np.asarray(Image.fromarray(hh[::-1]).resize((W // 2, H // 2), Image.BILINEAR)); save(name + '_n', normal(hs, 1.6), 84); print(name, f'{time.time()-t:.0f}s')

# ================================================================ 建築合集貼圖
# 8 條橫帶 (每條 8 層 × 48 開間，u 方向可無限重複，1 u = 192 m)：0 白色集合住宅 1 磚紅 2 玻璃帷幕 3 灰色辦公帶窗 4 砂岩 5 深色高塔 6 老街彩牆 7 屋頂 8 格
AT = 2048
def atlas():
    rng = np.random.default_rng(8); C_ = np.zeros((AT, AT, 3), np.float32); E = np.zeros_like(C_); H = np.full((AT, AT), .5, np.float32); Ro = np.full((AT, AT), .8, np.float32); B = AT / 48; warm = np.array([[1., .76, .46], [1., .86, .62], [1., .94, .82], [.80, .90, 1.]])
    yy = lambda k, f0, f1: slice(int(AT - (k * 256 + f1 * 32)), int(AT - (k * 256 + f0 * 32)))         # 樓層 → 影像列
    walls = ['#e2ddd0', '#b5694c', '#5f7f90', '#a9aeb0', '#d3b27c', '#34383e', '#d9c3a0']
    old = ['#d98f6f', '#e6cf9a', '#c9d3c0', '#a8bcc4', '#e3b7a0', '#d8cdbb', '#c47a5e', '#e8dcc2']
    for k in range(7):
        C_[yy(k, 0, 8)] = rgb(walls[k]); lit = [.34, .30, .52, .5, .3, .46, .36][k]
        for i in range(48):
            x0, x1 = int(i * B), int((i + 1) * B); X = lambda a, b: slice(int(x0 + a * B), max(int(x0 + a * B) + 1, int(x0 + b * B)))
            if k == 6: C_[yy(k, 0, 8), x0:x1] = rgb(old[(i // 3 * 5 + 3) % 8])
            for f in range(8):
                Y = lambda a, b: yy(k, f + a, f + b); on = rng.random() < lit; w = warm[rng.integers(4)] * (.40 + .6 * rng.random()); gl = rgb('#1c2630') * (.8 + .7 * rng.random())
                def win(ax, bx, ay, by, c=gl, lit_=on, ww=w):
                    s = (Y(ay, by), X(ax, bx)); C_[s] = c; H[s] = .2; Ro[s] = .18
                    if lit_: E[s] = ww; C_[s] = C_[s] * .4 + ww * .35
                if f == 0:                                            # 一樓：店面
                    sh = rng.random() < .72; win(.06, .94, .06, .74, rgb('#26303a'), sh, warm[rng.integers(3)] * (.55 + .45 * rng.random())); s = (Y(.78, .98), X(0, 1)); C_[s] = C_[s] * .6 if rng.random() < .6 else rgb(['#a33b2a', '#2f5f73', '#c98a2f', '#3f6b48', '#e8e4da'][rng.integers(5)]); H[s] = .9; continue
                if k in (0, 1, 4):
                    win(.10, .42, .22, .82); win(.56, .90, .06 if k == 0 else .22, .82, lit_=on and rng.random() < .7)
                    if k == 0: s = (Y(.0, .10), X(.48, .98)); C_[s] *= 1.10; H[s] = 1.; s = (Y(.10, .36), X(.50, .96)); C_[s] = C_[s] * .55 + rgb('#8fa3a8') * .45; H[s] = .8                    # 陽台
                    if k == 1: C_[Y(.0, .07), x0:x1] = rgb('#d8c9b4') * .92; H[Y(.0, .07), x0:x1] = .8
                    if k == 4: C_[Y(.82, .90), X(.06, .94)] *= .86; C_[Y(.0, .05), x0:x1] *= .8
                    if rng.random() < .10: C_[Y(.12, .5), X(.5, .95)] = rgb('#5d7c3a'); E[Y(.12, .5), X(.5, .95)] = 0                      # 陽台盆栽
                elif k == 2:
                    g = rgb('#6f93a5') * (.72 + .5 * rng.random()); s = (Y(.16, .98), X(.04, .96)); C_[s] = g; Ro[s] = .1; H[s] = .4
                    if on: E[s] = w * .75; C_[s] = g * .5 + w * .3
                    C_[Y(0, .14), x0:x1] = rgb('#3f515c'); C_[Y(0, 1), X(0, .05)] = rgb('#c7d0d4'); H[Y(0, 1), X(0, .05)] = 1.
                elif k == 3:
                    win(0, 1, .34, .86); C_[Y(.34, .86), X(.48, .53)] = rgb('#7d8386'); E[Y(.34, .86), X(.48, .53)] = 0; C_[Y(.0, .06), x0:x1] *= .72
                elif k == 5:
                    win(.22, .78, .10, .94, rgb('#1a222b')); C_[Y(0, 1), X(0, .16)] = rgb('#8b7a5c'); H[Y(0, 1), X(0, .16)] = 1.
                elif k == 6:
                    win(.18, .46, .20, .80); win(.58, .86, .20, .80, lit_=on and rng.random() < .5); C_[Y(.18, .82), X(.12, .18)] = C_[Y(.18, .82), X(.46, .52)] = rgb(['#4f6b57', '#5f4632', '#39566b'][(i // 3) % 3]); C_[Y(0, .05), x0:x1] *= .8
        C_[yy(k, 7.94, 8)] *= .75
    # 屋頂 8 格 256×256
    def tile(i): return slice(0, 256), slice(i * 256, (i + 1) * 256)
    q = np.linspace(-1, 1, 256); gx, gy = np.meshgrid(q, q); nz = rng.random((256, 256)); par = np.maximum(abs(gx), abs(gy)) > .93
    def bx(T_, x, y, w, h, c, hh=.9): s = (slice(int(T_[0].start + y * 256), int(T_[0].start + (y + h) * 256)), slice(int(T_[1].start + x * 256), int(T_[1].start + (x + w) * 256))); C_[s] = c; H[s] = hh; return s
    for i, cc in enumerate(['#9d9a92', '#dcdcd6', '#6d8a3c', '#8f9294', '#b0563a', '#4b5158', '#cbbf9f', '#a5754a']):
        T_ = tile(i); C_[T_] = rgb(cc) * (.90 + .16 * nz[..., None]); H[T_] = .4 + nz * .1; Ro[T_] = .85
        if i == 0:
            for _ in range(16): bx(T_, .1 + .7 * rng.random(), .1 + .7 * rng.random(), .05 + .10 * rng.random(), .05 + .08 * rng.random(), rgb('#c3c6c6') * (.7 + .4 * rng.random()))
        if i == 1:
            for u in range(4):
                for v in range(3): s = bx(T_, .14 + u * .2, .18 + v * .26, .12, .10, rgb('#3e5a68')); Ro[s] = .1; E[s] = np.array([1., .9, .7]) * .25
        if i == 2:
            for _ in range(60): bx(T_, .06 + .82 * rng.random(), .06 + .82 * rng.random(), .03, .03, rgb('#3f6128') * (.8 + .5 * rng.random()))
            bx(T_, .08, .46, .84, .05, rgb('#cfc3a4'), .4); bx(T_, .46, .08, .05, .84, rgb('#cfc3a4'), .4)
        if i == 3:
            for u in range(5):
                for v in range(6): s = bx(T_, .08 + u * .17, .08 + v * .145, .15, .095, rgb('#1e3352') * (.85 + .4 * rng.random())); Ro[s] = .15
        if i in (4, 5): ln = (np.arange(256) % 16 < 3)[:, None] & np.ones((1, 256), bool); a = C_[T_]; a[ln] *= .72; H[T_] = np.where(ln, .2, .7)
        if i == 6:
            a = C_[T_]; ln = (np.arange(256) % 32 < 2); a[ln] *= .8; a[:, ln] *= .8; bx(T_, .3, .3, .4, .4, rgb('#6d8a3c'))
        if i == 7: s = bx(T_, .15, .2, .7, .32, rgb('#3fa3b5')); Ro[s] = .06; E[s] = np.array([.3, .7, .8]) * .35; bx(T_, .15, .62, .7, .25, rgb('#6d8a3c'))
        if i not in (4, 5): a = C_[T_]; a[par] = rgb('#d5d3cb') * .92; H[T_] = np.where(par, 1., H[T_])
    save('M04_bld_c', C_, 90); sm_ = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
    save('M04_bld_e', sm_(E), 88); save('M04_bld_r', sm_(Ro), 85); save('M04_bld_n', normal(sm_(H), 1.5), 86)

if __name__ == '__main__':
    A = sys.argv[1:] or ['map', 'atlas']
    if 'draft' in A: build_map('../../../build/tmp/A/draft', GK[0], GK[1], 2048, 2048, 90)
    if 'map' in A: build_map('M04_gk', GK[0], GK[1], 4096, 4096, 80); build_map('M04_gc', GK[1], GK[0] + 360, 4096, 2048, 78)
    if 'atlas' in A: atlas()
