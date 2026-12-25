"""M01 前導護盾的「臉」：冰磚排列表 + 貼圖產生器。
 - layout() / craters() 由 M01.py 匯入，貼圖與幾何用同一份排列，所以每塊冰磚的老化、焦痕、坑洞都對得上。
 - 直接用系統 python 執行會重畫 web/public/tex/M01_face_{c,n,r}.jpg 與 M01_foam_{c,n,r}.jpg"""
import numpy as np, math, os
W = 1.7                    # 冰磚對邊寬 (170 m)
RING = 14                  # 六角環軌所在的格數
SPAN = 84.                 # 貼圖涵蓋的寬度 (單位)
RIM = 40.3                 # 冰磚鋪到的半徑
CH = 30.                   # 徑向軌道的角度 (a = 30+60k)
E1 = W * np.array([math.sin(math.radians(CH)), math.cos(math.radians(CH))]); E2 = W * np.array([math.sin(math.radians(CH + 60)), math.cos(math.radians(CH + 60))])


def pol(a, r): return r * math.sin(math.radians(a)), r * math.cos(math.radians(a))


def craters():
    """大坑 [y, z, 半徑, 深]；前 9 個手排，其餘亂數"""
    L = []
    for a, r, R, D in ((-62, 14.5, 3.5, 1.15), (74, 31, 2.7, .75), (196, 13.5, 2.1, .55), (-128, 31.5, 3.0, .85), (-12, 33, 2.0, .5), (132, 33.5, 1.8, .45), (8, 13, 1.35, .33), (-96, 27.5, 1.5, .38), (48, 15.5, 1.2, .3)): L.append((*pol(a, r), R, D))
    g = np.random.default_rng(12)
    for i in range(46):
        r = 6.5 + 32 * math.sqrt(g.random()); R = .35 + .75 * g.random() ** 2.4; L.append((*pol(g.uniform(0, 360), r), R, R * .2))
    return np.array(L)


def layout():
    """dict(y,z,dist,age 0新..1舊,state 0在/1缺/2待更換,seed)"""
    n = int(RIM / W / .85) + 2; q, p = np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1), indexing='ij'); q, p = q.ravel(), p.ravel()
    y = q * E1[0] + p * E2[0]; z = q * E1[1] + p * E2[1]; d = np.maximum(np.maximum(abs(q), abs(p)), abs(q + p)); r = np.hypot(y, z)
    ok = (r < RIM + W * .45) & (d > 3) & (q != 0) & (p != 0) & (q + p != 0) & (d != RING)
    y, z, d, r = y[ok], z[ok], d[ok], r[ok]; g = np.random.default_rng(5); n = len(y)
    age = .42 + .22 * np.sin(y * .13 + 1.3) * np.cos(z * .11 - .4) + .2 * np.sin(y * .05 - z * .09) + g.normal(0, .13, n)
    for a, rr, R in ((205, 28, 7.5), (20, 27, 5.5), (-75, 34, 4.5), (110, 17, 4.)):      # 最近整區換新
        cy, cz = pol(a, rr); m = np.hypot(y - cy, z - cz) < R + g.normal(0, .7, n); age[m] = g.uniform(0, .1, m.sum())
    age = np.clip(age, 0, 1); st = np.zeros(n, int); C = craters()
    for cy, cz, R, D in C[:9]:
        dd = np.hypot(y - cy, z - cz); age[dd < R * 1.7] = np.maximum(age[dd < R * 1.7], .75); st[(dd < R * 1.45) & (dd > R * .6) & (g.random(n) < .45)] = 2
    cy, cz = C[0][:2]; dd = np.hypot(y - cy, z - cz); st[np.argsort(dd)[:2]] = 1       # 最大坑打穿
    for a, rr, k in ((205, 21.2, 3), (77, 24.5, 5), (-101, 15.5, 4), (-38, 31, 5), (158, 24, 3), (22, 34.5, 3), (-140, 21.5, 2)):   # 正在換磚的空格 (靠軌道)
        cy, cz = pol(a, rr); st[np.argsort(np.hypot(y - cy, z - cz))[:k]] = 1
    return dict(y=y, z=z, dist=d, r=r, age=age, state=st, seed=g.random(n))


# ---------------------------------------------------------------- 貼圖
def main():
    from PIL import Image
    N = 4096; g = np.random.default_rng(3); out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex')
    def vn(c, n=N, seed=None):
        q = np.random.default_rng(seed if seed is not None else g.integers(1 << 30)); a = q.random((c + 3, c + 3)).astype(np.float32); s = n / c
        return np.asarray(Image.fromarray(a).resize((int(s * (c + 3)), int(s * (c + 3))), Image.BICUBIC))[int(s):int(s) + n, int(s):int(s) + n]
    def fbm(c, o=5, n=N):
        v = 0; t = 0
        for i in range(o):
            if c * 2 ** i > n // 2: break
            v = v + vn(c * 2 ** i, n) * .5 ** i; t += .5 ** i
        return v / t
    px = (np.arange(N) + .5) / N * SPAN - SPAN / 2; Y, Z = np.meshgrid(px, -px); Y = Y.astype(np.float32); Z = Z.astype(np.float32)
    Mi = np.linalg.inv(np.stack([E1, E2], 1)); q = Mi[0, 0] * Y + Mi[0, 1] * Z; p = Mi[1, 0] * Y + Mi[1, 1] * Z; s = -q - p
    rq, rp, rs = np.round(q), np.round(p), np.round(s); dq, dp, ds = abs(rq - q), abs(rp - p), abs(rs - s)
    m1 = (dq > dp) & (dq > ds); m2 = ~m1 & (dp > ds); rq = np.where(m1, -rp - rs, rq); rp = np.where(m2, -rq - rs, rp)
    L = layout(); o = 60; A = np.full((121, 121), .5, np.float32); Sd = np.random.default_rng(8).random((121, 121)).astype(np.float32); St = np.zeros((121, 121), np.int8)
    bq = np.round(Mi[0, 0] * L['y'] + Mi[0, 1] * L['z']).astype(int); bp = np.round(Mi[1, 0] * L['y'] + Mi[1, 1] * L['z']).astype(int); A[bq + o, bp + o] = L['age']; St[bq + o, bp + o] = L['state']
    iq = (rq.astype(int) + o).clip(0, 120); ip = (rp.astype(int) + o).clip(0, 120); age = A[iq, ip]; sd = Sd[iq, ip]; st = St[iq, ip]
    cy = rq * E1[0] + rp * E2[0]; cz = rq * E1[1] + rp * E2[1]; ly, lz = Y - cy, Z - cz      # 磚內座標
    edge = np.zeros_like(Y)
    for k in range(3):
        a = math.radians(CH + 60 * k); edge = np.maximum(edge, abs(ly * math.sin(a) + lz * math.cos(a)))
    edge = (W / 2 - edge)                                        # 到磚邊的距離
    big = fbm(5, 6); mid = fbm(40, 5); fine = fbm(260, 4); H = (fine - .5) * .10 + (mid - .5) * .12
    # 顏色：新冰 → 舊冰 (蒙塵、輻射變暗)
    new = np.array([.80, .88, .93]); oldc = np.array([.47, .445, .41]); t = np.clip(age * .95 + (mid - .5) * .9 + (big - .5) * .5, 0, 1)[..., None]
    col = new * (1 - t) + oldc * t; col = col * (.86 + .2 * sd[..., None]) * (.86 + .28 * fine[..., None])
    # 冰裂紋
    for c, w_, k in ((22, .010, .20), (55, .013, .13)):
        r_ = abs(fbm(c, 4) - .5); ln = np.clip(1 - r_ / w_, 0, 1) * (vn(9) > .42); col += k * ln[..., None] * np.array([.9, 1, 1.05]); H -= ln * .05
    # 磚緣磨圓、變色
    e = np.clip(1 - edge / .16, 0, 1); col *= (1 - .34 * e ** 1.5)[..., None]; H -= e ** 2 * .12
    # 小坑
    rgh = .42 + .3 * t[..., 0] + .15 * (fine - .5); np_ = 9000; R = .045 * (g.random(np_) ** -.42); R = np.minimum(R, .62); cyp = g.uniform(-41, 41, np_); czp = g.uniform(-41, 41, np_)
    def stamp(cy_, cz_, r_, soot, bright, rays, depth):
        k = 3.2 if rays else 1.9; x0 = int((cy_ - r_ * k + SPAN / 2) / SPAN * N); x1 = int((cy_ + r_ * k + SPAN / 2) / SPAN * N) + 2; y0 = int((-cz_ - r_ * k + SPAN / 2) / SPAN * N); y1 = int((-cz_ + r_ * k + SPAN / 2) / SPAN * N) + 2
        x0, y0 = max(x0, 0), max(y0, 0)
        if x1 <= x0 or y1 <= y0: return
        sl = np.s_[y0:y1, x0:x1]; dy, dz = Y[sl] - cy_, Z[sl] - cz_
        if dy.size == 0: return
        th = np.arctan2(dz, dy); ph = g.uniform(0, 6.28, 5); wob = 1 + .10 * np.sin(3 * th + ph[0]) + .07 * np.sin(5 * th + ph[1]) + .05 * np.sin(9 * th + ph[2]); d = np.hypot(dy, dz) / r_ / wob
        c = col[sl]; hole = np.clip(1.25 - d * 1.25, 0, 1); rim = np.exp(-((d - 1.05) / .16) ** 2); ej = np.clip(1 - (d - 1) / (k - 1), 0, 1) * (d > .9)
        ray = np.clip(.5 + .5 * np.sin(7 * th + ph[3]) * np.sin(11 * th + ph[4]) + (fine[sl] - .5) * 1.6, 0, 1) if rays else .35
        c *= (1 - soot * ej * ray)[..., None]; c *= (1 - .55 * np.sqrt(hole))[..., None]; c += (bright * rim)[..., None] * np.array([.8, .95, 1.])
        H[sl] += -depth * np.clip(1 - d ** 2, 0, 1) + depth * .35 * rim; rgh[sl] += .25 * ej * ray
    for i in np.argsort(-R): stamp(cyp[i], czp[i], R[i], .35, .16, R[i] > .22, R[i] * .55)
    for i, (y0, z0, R0, D) in enumerate(craters()):
        stamp(y0, z0, R0, .78 if R0 > 1 else .6, .10, True, .02); dd = np.hypot(Y - y0, Z - z0) / R0
        if R0 > 1: k = np.clip(1.15 - dd, 0, 1)[..., None] * (.45 + .55 * mid[..., None]); col[:] = col * (1 - .75 * k) + np.array([.10, .085, .075]) * .75 * k; ring = np.exp(-((dd - .82) / .12) ** 2) * (mid > .5); col += .16 * ring[..., None] * np.array([.7, .95, 1.1])
    # 待更換標記：橘色六角噴漆 + 對角線
    mk = (st == 2) & (((edge > .20) & (edge < .265)) | ((abs(ly * .5 - lz * .866) < .035) & (edge > .26))) & (mid > .33); col[mk] = col[mk] * .25 + np.array([.80, .27, .06]) * .75
    col = np.clip(col, 0, 1); Image.fromarray((col * 255).astype(np.uint8)).save(os.path.join(out, 'M01_face_c.jpg'), quality=86, subsampling=0)
    def nrm(H, upp, k, name, n):
        dx = np.gradient(H, axis=1) / upp * k; dy = -np.gradient(H, axis=0) / upp * k; v = np.stack([-dx, -dy, np.ones_like(dx)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS).save(os.path.join(out, name), quality=78)
    nrm(H, SPAN / N, .55, 'M01_face_n.jpg', 3072)
    Image.fromarray((np.clip(rgh, .2, 1) * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS).save(os.path.join(out, 'M01_face_r.jpg'), quality=85)
    # ---- 石墨泡棉的正面：大六角塊 + 穿透下來的碎片在上面炸開的灰白痕
    n2 = 2048; p2 = (np.arange(n2) + .5) / n2 * SPAN - SPAN / 2; y2, z2 = np.meshgrid(p2, -p2); w2 = W * 3; e1, e2 = E1 * 3, E2 * 3; I2 = np.linalg.inv(np.stack([e1, e2], 1)); q = I2[0, 0] * y2 + I2[0, 1] * z2; p = I2[1, 0] * y2 + I2[1, 1] * z2; s = -q - p
    rq, rp, rs = np.round(q), np.round(p), np.round(s); dq, dp, ds = abs(rq - q), abs(rp - p), abs(rs - s); m1 = (dq > dp) & (dq > ds); m2 = ~m1 & (dp > ds); rq = np.where(m1, -rp - rs, rq); rp = np.where(m2, -rq - rs, rp)
    ly = y2 - (rq * e1[0] + rp * e2[0]); lz = z2 - (rq * e1[1] + rp * e2[1]); ed = np.zeros_like(y2)
    for k in range(3): a = math.radians(CH + 60 * k); ed = np.maximum(ed, abs(ly * math.sin(a) + lz * math.cos(a)))
    ed = w2 / 2 - ed; tn = np.random.default_rng(6).random((60, 60))[rq.astype(int) + 30, rp.astype(int) + 30]; nz = fbm(180, 4, n2); lo = fbm(10, 5, n2)
    v = (.17 + .10 * tn + .10 * (lo - .5)) * (.62 + .76 * nz); h2 = nz * .25; k = np.clip(1 - ed / .13, 0, 1); v *= 1 - .7 * k; h2 -= k * .3; c = v[..., None] * np.array([1, 1.02, 1.07])
    for i, (y0, z0, R0, D) in enumerate(craters()):
        if R0 < .55: continue
        r_ = R0 * 1.0; dy, dz = y2 - y0, z2 - z0; th = np.arctan2(dz, dy); f_ = g.uniform(0, 6.28, 3); d = np.hypot(dy, dz) / r_ / (1 + .10 * np.sin(5 * th + f_[0]) + .08 * np.sin(8 * th + f_[1])); ray = np.clip(.45 + .55 * np.sin(13 * th + f_[2]) * np.sin(9 * th) + (lo - .5) * 2, 0, 1); ash = np.clip(1 - (d - .4) / 1.7, 0, 1) * (d > .35) * (.35 + .65 * ray)
        c += ash[..., None] * np.array([.36, .35, .33]) * min(1, R0 / 1.6); hole = np.clip(1.6 - d * 3, 0, 1); c *= (1 - .85 * hole)[..., None]; h2 -= .8 * np.clip(1 - (d / .6) ** 2, 0, 1); gl = np.exp(-((d - .5) / .09) ** 2); c += gl[..., None] * np.array([.30, .17, .09]) * (R0 > 1)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'M01_foamface_c.jpg'), quality=86); nrm(h2, SPAN / n2, .35, 'M01_foamface_n.jpg', n2); Image.fromarray((255 * np.clip(.7 + .25 * nz, 0, 1)).astype(np.uint8)).resize((1024, 1024)).save(os.path.join(out, 'M01_foamface_r.jpg'), quality=80)
    # ---- 石墨泡棉：可拼接的多孔貼圖
    n = 1024; X_, Y_ = np.meshgrid(np.arange(n), np.arange(n)); h = np.ones((n, n), np.float32); m = 1700; P = g.random((m, 2)) * n; Rr = 5 + 26 * g.random(m) ** 3
    for (a, b), r in zip(P, Rr):
        k = int(r + 2); xs = (np.arange(int(a) - k, int(a) + k + 1)); ys = np.arange(int(b) - k, int(b) + k + 1); dx, dy = np.meshgrid(xs - a, ys - b); d = np.hypot(dx, dy) / r; v = 1 - .85 * np.sqrt(np.clip(1 - d ** 2, 0, 1)); ix = np.ix_(ys % n, xs % n); h[ix] = np.minimum(h[ix], v)
    c = (.10 + .20 * h + .03 * g.random((n, n)))[..., None] * np.array([1, 1.02, 1.06]); Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'M01_foam_c.jpg'), quality=88)
    nrm(np.tile(h, (1, 1)) * 9, 1, .6, 'M01_foam_n.jpg', n); Image.fromarray((255 * (.65 + .3 * h)).clip(0, 255).astype(np.uint8)).save(os.path.join(out, 'M01_foam_r.jpg'), quality=85)
    for f in ('face_c', 'face_n', 'face_r', 'foam_c', 'foam_n', 'foam_r', 'foamface_c', 'foamface_n'): print(f, round(os.path.getsize(os.path.join(out, f'M01_{f}.jpg')) / 1e6, 2), 'MB')


if __name__ == '__main__': main()
