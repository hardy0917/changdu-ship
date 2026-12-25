"""北冥號的貼圖：船皮、筒內大地、海洋、木星、衛星。 python tools/textures_k.py"""
import numpy as np, os
from PIL import Image, ImageFilter
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'public', 'tex')
def save(n, a, q=86): Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(f'{O}/{n}.jpg', quality=q); print(n, a.shape, os.path.getsize(f'{O}/{n}.jpg') // 1024, 'KB')
def noise(h, w, fy, fx, sd):
    """可接縫的值雜訊"""
    t = np.random.default_rng(sd).random((fy, fx)); y = np.arange(h) / h * fy; x = np.arange(w) / w * fx; i = y.astype(int); j = x.astype(int); f = y - i; g = x - j; f = f ** 3 * (f * (f * 6 - 15) + 10); g = g ** 3 * (g * (g * 6 - 15) + 10)
    a = t[i % fy][:, j % fx] * (1 - g) + t[i % fy][:, (j + 1) % fx] * g; b = t[(i + 1) % fy][:, j % fx] * (1 - g) + t[(i + 1) % fy][:, (j + 1) % fx] * g; return a * (1 - f[:, None]) + b * f[:, None]
def fbm(h, w, fy, fx, sd, o=6, g=.5):
    s = 0; k = 1; n = 0
    for i in range(o): s = s + noise(h, w, fy * 2 ** i, fx * 2 ** i, sd + i * 17) * k; n += k; k *= g
    return s / n
def warp(a, dx, dy): h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; return a[(y + dy).astype(int) % h, (x + dx).astype(int) % w]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * k[..., None]
C = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
def normal(H, k):
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k; dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); return np.stack([-dx / l, dy / l, 1 / l], -1) * 127.5 + 127.5
grey = lambda a: np.repeat(a[..., None], 3, 2) * 255

def skin():      # 船皮：行星尺度的夜燈、鐵道與板塊
    n = 2048; rng = np.random.default_rng(3); H = np.full((n, n), .5); T = np.full((n, n), .5); E = np.zeros((n, n))
    def split(x, y, w, h, d):
        if d == 0 or (d < 4 and rng.random() < .16) or min(w, h) < 40:
            v = rng.random(); H[y:y + h, x:x + w] = .45 + .18 * v; T[y:y + h, x:x + w] = v; H[y:y + 3, x:x + w] = .2; H[y:y + h, x:x + 3] = .2; T[y:y + 3, x:x + w] = 0; T[y:y + h, x:x + 3] = 0; return
        if w >= h: k = int(w * rng.choice([.5, .33, .66])); split(x, y, k, h, d - 1); split(x + k, y, w - k, h, d - 1)
        else: k = int(h * rng.choice([.5, .33, .66])); split(x, y, w, k, d - 1); split(x, y + k, w, h - k, d - 1)
    split(0, 0, n, n, 9); L = fbm(n, n, 5, 5, 40, 5); city = ss(.54, .74, L); dots = rng.random((n, n)); E += (dots > 1 - .05 * city ** 1.6) * rng.random((n, n))
    for k in range(0, n, 128): m = ss(.35, .6, np.roll(L, 200, 0)[k]); E[k:k + 2] += m * .5
    for k in range(0, n, 256): m = ss(.35, .6, L[:, k]); E[:, k:k + 2] += m[:, None] * .5
    core = np.asarray(Image.fromarray((np.clip(E, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(5)), float) / 255; E = np.clip(E * 1.0 + core * 1.1, 0, 1); g = fbm(n, n, 24, 24, 9, 4)
    save('K00_skin_c', np.stack([110 + 95 * T + 40 * (g - .5)] * 3, -1)); save('K00_skin_n', normal(H * 1.0 + g * .04, 5)); save('K00_skin_r', grey(np.clip(.62 - .28 * T + .3 * g, 0, 1))); hue = ss(.4, .6, fbm(n, n, 8, 8, 77, 3)); save('K00_skin_e', mix(np.array([255, 190, 110.]), np.array([170, 215, 255.]), hue) * E[..., None])

def land(k, sea, dry, cold, sd):      # 筒內展開地圖：u 沿軸 9,000 km、v 繞一圈 5,090 km
    w, h = 2560, 1440; q = fbm(h, w, 3, 5, sd, 9, .55); a = fbm(h, w, 4, 7, sd + 5, 4) - .5; b = fbm(h, w, 4, 7, sd + 9, 4) - .5; q = warp(q, a * 260, b * 260); q = (q - q.min()) / (q.max() - q.min()); s = np.quantile(q, sea); e = np.where(q > s, (q - s) / (1 - s), (q - s) / s)
    rd = 1 - np.abs(warp(fbm(h, w, 6, 10, sd + 31, 7, .55), a * 160, b * 160) * 2 - 1); m = ss(.86, .99, rd) * ss(.02, .22, e); wet = fbm(h, w, 5, 8, sd + 60, 5); g = fbm(h, w, 40, 70, sd + 70, 4)
    c = mix(C('#0c2f4e'), C('#1f7d92'), ss(-.35, -.01, e)); gl = mix(C('#3f6b2c'), C('#24471f'), ss(.4, .62, wet)); gl = mix(gl, C('#8d9a4c'), ss(.5, .32, wet) * .8); gl = mix(gl, C('#c9a468'), ss(dry + .06, dry - .08, wet)); gl = mix(gl, C('#7a6a55'), m * .85); gl = mix(gl, C('#eef2f5'), ss(.45, .8, m + e * .3 + cold)); gl = gl * (.78 + .44 * g)[..., None]
    c = mix(c, gl, ss(-.004, .004, e)); c = mix(c, C('#e8d9b0'), np.exp(-(e / .008) ** 2) * .5); rv = ss(.965, .995, 1 - np.abs(warp(fbm(h, w, 5, 9, sd + 90, 6), b * 200, a * 200) * 2 - 1)) * (e > .01) * (m < .3); c = mix(c, C('#2f7f95'), rv * .8)
    ct = ss(.60, .72, fbm(h, w, 14, 24, sd + 111, 4)) * (e > .005) * (e < .35) * (m < .2); grid = ((np.mgrid[:h, :w][0] % 9 < 2) | (np.mgrid[:h, :w][1] % 9 < 2)); c = mix(c, C('#b9b4aa'), ct * (.35 + .5 * grid))
    cl = warp(fbm(h, w, 5, 8, sd + 200, 8, .58), a * 520, b * 300); cl = ss(.53, .74, cl); c = mix(c, C('#f6f8fa'), cl * .86)
    save(f'K04_land{k}_c', c, 84); save(f'K04_land{k}_n', normal(np.where(e > 0, e * .4 + m * .5, 0) + cl * .25, 14), 80); save(f'K04_land{k}_r', grey(np.clip(np.where(e > 0, .92, .3) + cl * .6, 0, 1)), 80)

def sea():
    w, h = 2560, 1536; a = fbm(h, w, 3, 3, 5, 4) - .5; b = fbm(h, w, 3, 3, 15, 4) - .5; q = warp(fbm(h, w, 6, 5, 21, 9, .55), a * 420, b * 420); c = mix(C('#07243f'), C('#1a6f8c'), ss(.36, .66, q)); i = warp(fbm(h, w, 9, 8, 71, 7, .5), b * 240, a * 240); t = np.quantile(i, .955); c = mix(c, C('#3fc0b8'), ss(t - .035, t, i) * .85); c = mix(c, C('#e9dcae'), ss(t - .002, t + .001, i)); c = mix(c, C('#3d7a35'), ss(t + .006, t + .012, i)); c = mix(c, C('#7d7565'), ss(t + .05, t + .09, i))
    cl = warp(fbm(h, w, 5, 5, 51, 8, .6), a * 900, b * 700); cl = ss(.55, .74, cl)
    y, x = np.mgrid[:h, :w]
    for cx, cy, r, s in ((.27, .34, 170, 1), (.71, .7, 210, -1), (.52, .12, 110, 1)):      # 颱風眼
        dx = (x - cx * w + w / 2) % w - w / 2; dy = (y - cy * h + h / 2) % h - h / 2; d = np.hypot(dx, dy) / r; an = np.arctan2(dy, dx) * s; sp = .5 + .5 * np.sin(an * 3 + np.log(d + .05) * 7.5 + 6 * (q - .5)); cl = np.maximum(cl * ss(.7, 1.5, d), ss(.25, .8, sp) * np.exp(-d ** 2 * .9) * ss(.06, .14, d) * 1.15)
    c = mix(c, C('#f4f7fa'), np.clip(cl, 0, 1) * .9); save('K05_sea_c', c, 84); save('K05_sea_n', normal(cl * .3 + fbm(h, w, 90, 90, 8, 3) * .06, 10), 78); save('K05_sea_r', grey(np.clip(.24 + cl * .7 + (i > t) * .5, 0, 1)), 78)

def jupiter():
    w, h = 2048, 1024; y = np.linspace(-1, 1, h)[:, None] * np.ones(w); a = fbm(h, w, 14, 5, 3, 7, .6) - .5; b = fbm(h, w, 40, 7, 13, 5, .6) - .5; yy = y + a * .07 + b * .035; cols = [(-1, '#7d8896'), (-.8, '#94939a'), (-.62, '#c8bba8'), (-.5, '#a98a6d'), (-.42, '#ddd0ba'), (-.33, '#d6c3a4'), (-.27, '#a2623f'), (-.12, '#b27450'), (-.08, '#e6dac4'), (.06, '#efe6d4'), (.1, '#b98a62'), (.2, '#9c5f3e'), (.25, '#dccbb0'), (.4, '#cdb898'), (.46, '#b79a7a'), (.56, '#cfc1ad'), (.7, '#a29a97'), (1, '#76808d')]
    c = np.stack([np.interp(yy, [q[0] for q in cols], [C(q[1])[k] for q in cols]) for k in range(3)], -1); x = np.mgrid[:h, :w][1] / w
    d = np.hypot((x - .62) * 2 * w / h / .30, (y - .38) / .115); sw = .5 + .5 * np.sin(np.arctan2(y - .38, (x - .62) * 2) * 2 + d * 9 + a * 6); c = mix(c, C('#ede0cb'), np.exp(-(d - 1.15) ** 2 * 14) * .8); c = mix(c, C('#b4492c') * .92 + 18 * sw[..., None], ss(1.05, .82, d)); c *= (.9 + .24 * (fbm(h, w, 60, 16, 23, 4) - .2))[..., None]; save('Y01_jup_c', c, 88)

def moon():      # 木衛四：滿布隕石坑
    w, h = 2048, 1024; H = fbm(h, w, 8, 16, 3, 7, .6) * .6; rng = np.random.default_rng(5); y, x = np.mgrid[:h, :w]; br = np.zeros((h, w))
    for _ in range(620):
        r = min(80, 4 / rng.random() ** .62); cx, cy = rng.random() * w, h * (.5 + np.arcsin(rng.uniform(-.97, .97)) / np.pi); st = 1 / max(.25, np.cos((cy / h - .5) * np.pi)); R = int(r * 2.6); y0, y1 = max(0, int(cy) - R), min(h, int(cy) + R); xs = np.arange(int(cx - R * st), int(cx + R * st)); Y, X = np.meshgrid(np.arange(y0, y1), xs, indexing='ij'); d = np.hypot((X - cx) / st, Y - cy) / r
        H[Y, X % w] += np.where(d < 1, (d ** 2 - 1) * .16 + .05, .05 * np.exp(-(d - 1) * 5)) * min(1, r / 14 + .35); br[Y, X % w] = np.maximum(br[Y, X % w], np.exp(-np.maximum(0, d - .7) * 2.4) * (rng.random() < .34))
    t = np.clip(H * 1.1 + .1, 0, 1); save('Y01_cal_c', mix(mix(C('#3d352e'), C('#8c8074'), ss(.1, .8, t)), C('#d9d8d4'), br * .75), 86); save('Y01_cal_n', normal(H, 12), 82); save('Y01_cal_r', grey(np.full((64, 64), .95)), 80)
if __name__ == '__main__':
    skin(); land(0, .42, .36, 0., 101); land(1, .55, .44, -.02, 202); land(2, .34, .5, .12, 303); sea(); jupiter(); moon()
    for n in ('Y01_jup',): save(f'{n}_n', np.full((8, 8, 3), (128, 128, 255.))); save(f'{n}_r', np.full((8, 8, 3), 235.))
