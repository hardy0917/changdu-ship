"""D01 貼圖：冰磚頂面 (俯視 34×34 m) 與冰的剖面 (34×34 m：震裂紋、融凝帶、結霜層)。系統 python 執行。"""
import numpy as np, math, os
from PIL import Image
N = 2048; SP = 34.; g = np.random.default_rng(21); out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex')
CR = [(4.4, 0., 5.0), (.4, 9.2, 1.7), (9.9, 7.9, 1.2), (-5.2, 5.6, .9), (-1.3, 3.6, .7), (12.6, 3.2, .8), (5.9, 11.6, .8), (-3.9, 10.6, .55), (8.0, 4.9, .5)]      # 坑 (x,y,半徑)，D01.py 也用同一份
P = 4.4                                                                                                                                                          # 子磚對邊寬
def vn(c, n=N):
    a = g.random((c + 3, c + 3)).astype(np.float32); s = n / c; m = int(s * (c + 3)); return np.asarray(Image.fromarray(a).resize((m, m), Image.BICUBIC))[int(s):int(s) + n, int(s):int(s) + n]
def fbm(c, o=5):
    v = 0; t = 0
    for i in range(o):
        if c * 2 ** i > N // 2: break
        v = v + vn(c * 2 ** i) * .5 ** i; t += .5 ** i
    return v / t
def nrm(H, k, name): dx = np.gradient(H, axis=1) * N / SP * k; dy = -np.gradient(H, axis=0) * N / SP * k; v = np.stack([-dx, -dy, np.ones_like(dx)], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True); Image.fromarray(((v * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(out, name), quality=82)
def save(c, name, q=88): Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, name), quality=q)


def main():
    px = (np.arange(N) + .5) / N * SP - SP / 2; X, Y = np.meshgrid(px, -px)
    big, mid, fine, mic = fbm(5), fbm(24), fbm(130, 4), fbm(420, 2)
    # ---- 頂面
    q = (X - Y / math.sqrt(3)) / P; p = 2 * Y / math.sqrt(3) / P; s = -q - p; rq, rp, rs = np.round(q), np.round(p), np.round(s); a, b, c_ = abs(rq - q), abs(rp - p), abs(rs - s); m1 = (a > b) & (a > c_); m2 = ~m1 & (b > c_); rq = np.where(m1, -rp - rs, rq); rp = np.where(m2, -rq - rs, rp)
    tone = np.random.default_rng(4).random((40, 40))[rq.astype(int) + 20, rp.astype(int) + 20]; t = np.clip(.15 + tone * .5 + (mid - .5) * 1.1 + (big - .5) * .6, 0, 1)[..., None]
    c = np.array([.82, .90, .95]) * (1 - t) + np.array([.52, .505, .48]) * t; c = c * (.84 + .32 * fine[..., None]); H = (mid - .5) * .25 + (fine - .5) * .14 + (mic - .5) * .05; rg = .5 + .25 * t[..., 0]
    for k, w, st in ((9, .012, .22), (26, .016, .14)): r = abs(fbm(k, 5) - .5); l = np.clip(1 - r / w, 0, 1) * (vn(6) > .4); c += st * l[..., None] * np.array([.9, 1, 1.05]); H -= l * .06
    def stamp(x0, y0, R, soot, big_):
        dx, dy = X - x0, Y - y0; th = np.arctan2(dy, dx); f = g.uniform(0, 6.28, 5); wob = 1 + .06 * np.sin(3 * th + f[0]) + .05 * np.sin(7 * th + f[1]) + .03 * np.sin(13 * th + f[2]); d = np.hypot(dx, dy) / R / wob
        ray = np.clip(.45 + .5 * np.sin(17 * th + f[3]) * np.sin(11 * th + f[4]) + (mid - .5) * 1.8, 0, 1); ej = np.clip(1 - (d - .95) / 1.3, 0, 1) * (d > .95)
        c[:] = c * (1 - soot * ej * ray)[..., None]; k = np.clip(1.5 - 1.5 * d ** 3, 0, 1) * (.8 + .2 * np.clip(1 - d, 0, 1)) * (d < 1.05); br = np.array([.10, .088, .08]); c[:] = c * (1 - .92 * k[..., None] * (.55 + .45 * mid[..., None])) + br * .8 * k[..., None]
        rim = np.exp(-((d - 1.0) / .07) ** 2) * (.4 + .6 * (fine > .45)); c[:] += .30 * rim[..., None] * np.array([.75, .95, 1.1]); rg[:] += .3 * ej * ray
        if big_:                                                    # 坑壁再凝結的藍冰與放射裂隙
            gl = np.exp(-((d - .62) / .12) ** 2) * (mid > .48); c[:] += gl[..., None] * np.array([.06, .22, .34]) * 1.5
            jag = (vn(60) - .5) * .30 + (vn(150) - .5) * .12
            for i in range(17):
                a0 = i / 17 * 6.283 + g.uniform(-.16, .16); L = g.uniform(1.15, 2.1); dd = np.abs((th - a0 + math.pi) % 6.283 - math.pi) * d * R + 0; dd = np.abs(((th - a0 + math.pi) % 6.283 - math.pi) * d * R + jag * 1.6); l = np.clip(1 - dd / (.05 * np.clip(1.1 - d / L, .15, 1)), 0, 1) * (d > .8) * (d < L); c[:] = c * (1 - .75 * l[..., None]); H[:] -= l * .15
    for i, (x0, y0, R) in enumerate(CR): stamp(x0, y0, R, .85 if i == 0 else .55, i == 0)
    n = 900; Rr = np.minimum(.03 * g.random(n) ** -.55, .3); xx, yy = g.uniform(-17, 17, n), g.uniform(-17, 17, n)
    for x0, y0, r in zip(xx, yy, Rr):
        i0, i1 = int((x0 - r * 2 + SP / 2) / SP * N), int((x0 + r * 2 + SP / 2) / SP * N) + 2; j0, j1 = int((-y0 - r * 2 + SP / 2) / SP * N), int((-y0 + r * 2 + SP / 2) / SP * N) + 2; i0, j0 = max(i0, 0), max(j0, 0); sl = np.s_[j0:j1, i0:i1]
        d = np.hypot(X[sl] - x0, Y[sl] - y0) / r; c[sl] *= (1 - .55 * np.clip(1.2 - d, 0, 1))[..., None]; c[sl] += (.14 * np.exp(-((d - 1.1) / .25) ** 2))[..., None]; H[sl] -= r * .5 * np.clip(1 - d ** 2, 0, 1)
    save(c, 'D01_top_c.jpg'); nrm(H, .3, 'D01_top_n.jpg'); save(rg, 'D01_top_r.jpg', 80)
    # ---- 剖面：u = x (或 y)，v = z 0..34
    Z = SP / 2 - px[:, None] * 1. + 0 * X; c = np.array([.60, .755, .85]) * (.72 + .56 * mid[..., None]); band = .5 + .5 * np.sin(Z * 5.2 + (big - .5) * 9 + (mid - .5) * 4); c = c * (.88 + .18 * band[..., None]) * (.88 + .24 * fine[..., None]); H = (mid - .5) * .3 + (fine - .5) * .1
    bub = np.clip((vn(700) - .80) * 6, 0, 1); c += bub[..., None] * .16                                     # 氣泡 (發泡冰)
    r = abs(fbm(12, 5) - .5); l = np.clip(1 - r / .012, 0, 1); c += .25 * l[..., None]
    x0, z0 = 4.4, 24.6; dx, dz = X - x0, Z - z0; d = np.hypot(dx, dz); th = np.arctan2(dz, dx)                 # 撞擊點往下的震裂紋
    c *= (1 - .45 * np.exp(-((d - 3.4) / .9) ** 2) * (Z < 25.2))[..., None]; c += (np.exp(-((d - 4.5) / .5) ** 2) * .16 * (Z > 20))[..., None]
    jag = (vn(50) - .5) * .5 + (vn(140) - .5) * .2
    for i in range(20):
        a0 = math.pi + (i + .5) / 20 * math.pi + g.uniform(-.05, .05); L = g.uniform(5, 9.5); dd = np.abs((th % 6.283 - a0) * d + jag * 1.5); l = np.clip(1 - dd / (.06 * np.clip(1.1 - d / L, .2, 1)), 0, 1) * (d > 2.6) * (d < L) * (Z > 20.4); c = c * (1 - .55 * l[..., None]) + l[..., None] * .12; H -= l * .2
    save(c, 'D01_sec_c.jpg'); nrm(H, .3, 'D01_sec_n.jpg'); save(.45 + .3 * mid, 'D01_sec_r.jpg', 80)


if __name__ == '__main__': main()
