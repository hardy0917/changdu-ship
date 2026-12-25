"""產生全部可無縫拼接的貼圖。python tools/textures.py [name ...]
每組輸出 web/public/tex/<name>_c.jpg (顏色) _n.jpg (法線) _r.jpg (粗糙度,灰) 以及需要時 _e.jpg (自發光)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'public', 'tex')
os.makedirs(OUT, exist_ok=True)
N = 1024


def noise(n, cells, seed, octaves=4, gain=.5):
    """tileable value noise 0..1"""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > n // 2: break
        g = rng.random((c, c), np.float32)
        x = np.arange(n) * c / n
        i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
        i1 = (i + 1) % c
        a = g[np.ix_(i, i)]; b = g[np.ix_(i, i1)]; d = g[np.ix_(i1, i)]; e = g[np.ix_(i1, i1)]
        fx = f[None, :]; fy = f[:, None]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy)
        tot += amp; amp *= gain
    return out / tot


def blur(a, r):
    if r <= 0: return a
    n = a.shape[0]
    k = np.exp(-(np.minimum(np.arange(n), n - np.arange(n)) ** 2) / (2 * r * r)); k /= k.sum()
    K = np.fft.fft(k)
    F = np.fft.fft2(a)
    return np.real(np.fft.ifft2(F * K[None, :] * K[:, None])).astype(np.float32)


def normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    v = np.dstack([-dx, dy, np.ones_like(h)])
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return v * .5 + .5


def save(name, kind, a, q=88):
    a = np.clip(a, 0, 1)
    im = Image.fromarray((a * 255 + .5).astype(np.uint8))
    im.save(os.path.join(OUT, f'{name}_{kind}.jpg'), quality=q, subsampling=0 if kind == 'n' else 2)


def out(name, c, h, r, ns=4., e=None):
    if c.ndim == 2: c = np.dstack([c] * 3)
    save(name, 'c', c); save(name, 'n', normal(h, ns), 90); save(name, 'r', r)
    if e is not None: save(name, 'e', e)
    print('tex', name)


def split(rng, x0, y0, x1, y1, mn, res, p=.9, ratio=2.6):
    w, h = x1 - x0, y1 - y0
    if (w <= 2 * mn and h <= 2 * mn) or (rng.random() > p and w < N / 3 and h < N / 3 and max(w, h) / min(w, h) < ratio):
        res.append((x0, y0, x1, y1)); return
    vert = w > h if abs(w - h) > mn * .5 else rng.random() < .5
    if vert and w > 2 * mn:
        s = x0 + int(rng.choice([.5, .5, .33, .66, .25]) * w); s = max(x0 + mn, min(x1 - mn, s))
        split(rng, x0, y0, s, y1, mn, res, p, ratio); split(rng, s, y0, x1, y1, mn, res, p, ratio)
    elif h > 2 * mn:
        s = y0 + int(rng.choice([.5, .5, .33, .66, .25]) * h); s = max(y0 + mn, min(y1 - mn, s))
        split(rng, x0, y0, x1, s, mn, res, p, ratio); split(rng, x0, s, x1, y1, mn, res, p, ratio)
    else: res.append((x0, y0, x1, y1))


def panels(name, seed, mn, p, var, gap=2, rivets=True, detail=.25, ns=5, rough=.55, base=.86):
    rng = np.random.default_rng(seed); R = []
    split(rng, 0, 0, N, N, mn, R, p)
    h = np.zeros((N, N), np.float32); c = np.ones((N, N), np.float32) * base; r = np.ones((N, N), np.float32) * rough
    for (x0, y0, x1, y1) in R:
        lv = rng.random(); s = (slice(y0 + gap, y1 - gap), slice(x0 + gap, x1 - gap))
        h[s] = .55 + .35 * lv
        c[s] = base + (rng.random() - .5) * var
        r[s] = rough + (rng.random() - .5) * .22
        w, hh = x1 - x0, y1 - y0
        k = rng.random()
        if k < detail and min(w, hh) > 40:      # 散熱槽
            n = rng.integers(4, 9); m = 10
            for i in range(n):
                yy = y0 + m + int((hh - 2 * m) * (i + .5) / n)
                h[yy - 2:yy + 2, x0 + m:x1 - m] = .1; c[yy - 2:yy + 2, x0 + m:x1 - m] *= .55
        elif k < detail * 1.8 and min(w, hh) > 36:  # 檢修蓋
            m = int(min(w, hh) * .24)
            h[y0 + m:y1 - m, x0 + m:x1 - m] += .22
            h[y0 + m + 3:y1 - m - 3, x0 + m + 3:x1 - m - 3] -= .12
            c[y0 + m:y1 - m, x0 + m:x1 - m] *= .93
        if rivets and min(w, hh) > 48:
            for xx in range(x0 + 8, x1 - 6, 16):
                for yy in (y0 + 7, y1 - 8): h[yy - 1:yy + 2, xx - 1:xx + 2] += .18
            for yy in range(y0 + 8, y1 - 6, 16):
                for xx in (x0 + 7, x1 - 8): h[yy - 1:yy + 2, xx - 1:xx + 2] += .18
    line = (h < .05)
    c[line] *= .42
    g = noise(N, 4, seed + 5, 6); g2 = noise(N, 32, seed + 6, 4)
    occ = blur(line.astype(np.float32), 5)
    c = c * (.86 + .2 * g) * (1 - .55 * np.clip(occ, 0, .6)) * (.95 + .08 * g2)
    # 縱向刮痕流痕
    st = noise(N, 64, seed + 8, 3); st = blur(st, 0); st = np.repeat(st[:1], N, 0) * noise(N, 3, seed + 9, 3)
    c *= .92 + .16 * st
    r = r + (g - .5) * .25 + occ * .3
    out(name, c, blur(h, .7) + g2 * .03, r, ns)


def make_metal():
    n = noise(N, 256, 2, 2); s = np.real(np.fft.ifft2(np.fft.fft2(n) * np.exp(-(np.fft.fftfreq(N)[None, :] * 260) ** 2)))
    s = (s - s.min()) / (s.max() - s.min()); g = noise(N, 5, 7, 5)
    out('brushed', .8 + .12 * (s - .5) + .1 * (g - .5), s * .3, .36 + .25 * (s - .5) + .25 * (g - .5), 1.4)


def make_foil():
    a = np.abs(noise(N, 14, 31, 4) - .5) * 2; b = np.abs(noise(N, 26, 32, 3) - .5) * 2
    h = 1 - np.minimum(a, b) ** .6
    q = (np.arange(N) % 256 < 3).astype(np.float32); seam = np.maximum(q[None], q[:, None])
    out('foil', .82 + .18 * noise(N, 8, 33, 4) - seam * .35, h * 1.2 - seam, .28 + .18 * noise(N, 20, 34, 3), 7)


def make_facade(name, seed, cols, rows, lit, wall, band=False):
    rng = np.random.default_rng(seed)
    c = np.ones((N, N, 3), np.float32) * np.array(wall, np.float32); e = np.zeros((N, N, 3), np.float32)
    h = np.ones((N, N), np.float32) * .6; r = np.ones((N, N), np.float32) * .75
    cw, rh = N / cols, N / rows
    warm = np.array([[1., .78, .48], [1., .86, .62], [.95, .93, .86], [.78, .88, 1.]], np.float32)
    for j in range(rows):
        y0 = int(j * rh); y1 = int((j + 1) * rh)
        if band: c[y0:y0 + 2] *= .7; h[y0:y0 + 2] = .3
        rowlit = rng.random()
        for i in range(cols):
            x0 = int(i * cw); x1 = int((i + 1) * cw)
            m = max(1, int(cw * (.08 if band else .2))); t = max(1, int(rh * .24)); bt = max(1, int(rh * .2))
            s = (slice(y0 + t, y1 - bt), slice(x0 + m, x1 - m))
            g = .1 + .1 * rng.random()
            c[s] = np.array([g * .8, g, g * 1.2]); h[s] = .15; r[s] = .12
            if rng.random() < lit * (.4 + 1.2 * rowlit):
                e[s] = warm[rng.integers(4)] * (.45 + .55 * rng.random())
            if not band and rng.random() < .3:
                h[y1 - bt:y1 - bt + 3, x0 + 2:x1 - 2] = 1.; c[y1 - bt:y1 - bt + 3, x0 + 2:x1 - 2] *= 1.1
    g = noise(N, 6, seed + 3, 5)[..., None]
    out(name, c * (.86 + .24 * g), h, r, 2.2, e)


def make_shipwin():
    """船殼小窗：深色底、成排小亮窗"""
    rng = np.random.default_rng(77)
    c = np.ones((N, N), np.float32) * .5; e = np.zeros((N, N, 3), np.float32); h = np.ones((N, N), np.float32) * .5
    r = np.ones((N, N), np.float32) * .5
    rows = 32; rh = N // rows
    for j in range(rows):
        y = j * rh; c[y:y + 2] *= .5; h[y:y + 2] = .1
        if rng.random() < .25: continue
        x = 0
        while x < N:
            run = int(rng.integers(3, 26)); on = rng.random() < .62
            for k in range(run):
                xx = x + k * 10
                if xx + 6 >= N: break
                c[y + 11:y + 20, xx + 2:xx + 8] = .08; h[y + 11:y + 20, xx + 2:xx + 8] = .2
                if on and rng.random() < .8:
                    e[y + 12:y + 19, xx + 3:xx + 7] = np.array([1., .82, .55]) * (.5 + .5 * rng.random()) if rng.random() < .75 else np.array([.75, .88, 1.]) * .8
            x += run * 10 + int(rng.integers(1, 6)) * 20
    out('shipwin', c * (.85 + .2 * noise(N, 6, 78, 5)), h, r, 3, e)


def make_ground():
    g = noise(N, 6, 41, 7, .6); f = noise(N, 90, 42, 3)
    d = np.array([.16, .25, .08]); l = np.array([.36, .43, .17])
    t = np.clip(g * .7 + f * .4 - .05, 0, 1)[..., None]
    out('grass', d * (1 - t) + l * t, f * .6 + g * .3, .9 + 0 * g, 3)
    g = noise(N, 40, 51, 4); b = noise(N, 80, 52, 2); h = np.clip((g - .35) * 2.2, 0, 1)
    t = h[..., None]
    out('forest', np.array([.05, .1, .035]) * (1 - t) + np.array([.2, .31, .1]) * t * (.7 + .5 * b[..., None]), h, .95 + 0 * g, 9)
    g = noise(N, 8, 61, 7, .62)[..., None]
    out('soil', np.array([.2, .13, .08]) * (.55 + .9 * g), g[..., 0], .95 + 0 * g[..., 0], 5)
    g = noise(N, 5, 71, 7, .55); s = noise(N, 200, 72, 2)
    j = (np.arange(N) % 256 < 3).astype(np.float32); j = np.maximum(j[None], j[:, None])
    out('concrete', (.66 + .22 * (g - .5) + .08 * (s - .5)) * (1 - .4 * j), g * .3 + s * .12 - j * .6, .82 + .1 * (g - .5), 3)
    # 作物行
    x = np.arange(N) / N * 32; row = .5 + .5 * np.cos(2 * np.pi * x)[None, :]; k = noise(N, 128, 81, 2)
    hh = np.clip(row * 1.3 - .35 + (k - .5) * .8, 0, 1); t = hh[..., None]
    out('crop', np.array([.2, .14, .08]) * (1 - t) + np.array([.95, .95, .95]) * t * (.6 + .5 * k[..., None]), hh, .92 + 0 * hh, 6)
    # 水
    a = noise(N, 12, 91, 5); b = np.roll(noise(N, 20, 92, 4), 100, 0)
    out('water', np.ones((N, N)) * .9, a * .6 + b * .5, .06 + 0 * a, 5)
    # 冰
    g = noise(N, 5, 101, 6); cr = 1 - np.clip(np.abs(noise(N, 7, 102, 5) - .5) * 26, 0, 1); cr2 = 1 - np.clip(np.abs(noise(N, 15, 103, 4) - .5) * 30, 0, 1)
    ck = np.maximum(cr, cr2 * .5); t = (.55 + .5 * g)[..., None]
    out('ice', np.array([.72, .86, .95]) * t + ck[..., None] * .22, g * .4 - ck * .4, .22 + .35 * g, 4)
    # 布
    x = np.arange(N); w = (np.sin(x * 2 * np.pi / 8)[None, :] * np.sin(x * 2 * np.pi / 8)[:, None]) * .5 + .5; g = noise(N, 6, 111, 5)
    out('fabric', .78 + .18 * (w - .5) + .22 * (g - .5), w, .95 + 0 * w, 1.6)
    # 木
    y = noise(N, 3, 121, 3); gr = noise(N, 256, 122, 1); gr = np.real(np.fft.ifft2(np.fft.fft2(gr) * np.exp(-(np.fft.fftfreq(N)[None, :] * 120) ** 2)))
    gr = (gr - gr.min()) / (gr.max() - gr.min()); pl = (np.arange(N) % 128 < 2)[:, None].astype(np.float32)
    v = np.repeat(np.random.default_rng(5).random(8), 128)[:, None]
    t = (.55 + .5 * (gr - .5) + .25 * (y - .5) + .25 * (v - .5)) * (1 - .6 * pl)
    out('wood', np.dstack([t * 1.05, t * .74, t * .46]), gr * .3 - pl * .6, .55 + .2 * (gr - .5), 2)


def make_hex():
    """六角陶瓷瓦"""
    s = 64.; w = N / 16.; hgt = N / 18.
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    best = np.full((N, N), 1e9, np.float32); sec = best.copy(); idx = np.zeros((N, N), int)
    for j in range(-1, 20):
        for i in range(-1, 18):
            cx = (i + (.5 if j % 2 else 0)) * w; cy = j * hgt
            dx = np.abs(xx - cx); dy = np.abs(yy - cy) * (w / hgt * .8660254)
            d = np.maximum(dx, dx * .5 + dy * .8660254)
            m = d < best; sec = np.where(m, best, np.minimum(sec, d)); idx = np.where(m, (j % 18) * 16 + i % 16, idx); best = np.where(m, d, best)
    edge = np.clip((sec - best) / 5, 0, 1)
    v = np.random.default_rng(9).random(18 * 16 + 40)[idx]; g = noise(N, 5, 131, 6)
    out('hex', (.72 + .22 * (v - .5) + .25 * (g - .5)) * (.35 + .65 * edge), edge * .7 + v * .25, .6 + .25 * (v - .5) + .2 * (g - .5), 4)


def make_radiator():
    x = np.arange(N)[None, :] / N; y = np.arange(N)[:, None] / N
    fin = (np.abs(((y * 48) % 1) - .5) * 2); fin = np.clip(fin * 1.6 - .2, 0, 1) * np.ones((N, N))
    pipe = np.clip(1 - np.abs(((x * 8) % 1) - .5) * 14, 0, 1) * np.ones((N, N)); g = noise(N, 4, 141, 6)
    c = .5 + .3 * fin + .2 * pipe
    e = (.35 + .45 * pipe + .35 * (1 - fin)) * (.6 + .7 * g)
    out('radiator', c * (.8 + .3 * g), np.maximum(fin * .6, pipe), .7 + .2 * (g - .5), 4, np.dstack([e] * 3))


def make_screen():
    """操作台螢幕：幾何圖表，無文字"""
    S = 4; rng = np.random.default_rng(12); im = Image.new('RGB', (N, N), (4, 9, 14)); d = ImageDraw.Draw(im)
    cell = N // S
    pal = [(110, 200, 235), (235, 170, 90), (120, 215, 160), (225, 232, 240)]
    for j in range(S):
        for i in range(S):
            x, y = i * cell, j * cell; col = pal[rng.integers(4)]; dim = tuple(int(v * .3) for v in col)
            d.rectangle([x + 5, y + 5, x + cell - 6, y + cell - 6], outline=dim, fill=(7, 15, 22))
            d.rectangle([x + 12, y + 12, x + 90, y + 20], fill=col)
            for q in range(4): d.rectangle([x + cell - 80 + q * 17, y + 12, x + cell - 70 + q * 17, y + 20], fill=dim)
            k = rng.integers(5); bx, by, bw, bh = x + 16, y + 36, cell - 32, cell - 56
            if k == 0:
                for q in range(18):
                    hh = int(bh * (.15 + .8 * rng.random())); d.rectangle([bx + q * bw // 18, by + bh - hh, bx + q * bw // 18 + bw // 26, by + bh], fill=col if q % 3 else pal[1])
            elif k == 1:
                for m in range(3):
                    v = np.cumsum(rng.normal(size=40)); v = (v - v.min()) / (np.ptp(v) + 1e-6)
                    d.line([(bx + q * bw / 39, by + bh - v[q] * bh) for q in range(40)], fill=pal[(m + i) % 4], width=3)
                for q in range(5): d.line([bx, by + q * bh / 4, bx + bw, by + q * bh / 4], fill=dim)
            elif k == 2:
                cx, cy = bx + bw / 2, by + bh / 2
                for q in range(4): rr = bh * .12 * (q + 1); d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col if q == 2 else dim, width=2)
                a = rng.random() * 6; d.line([cx, cy, cx + np.cos(a) * bh * .48, cy + np.sin(a) * bh * .48], fill=pal[1], width=4)
                for q in range(9): px, py = cx + rng.normal() * bh * .2, cy + rng.normal() * bh * .2; d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=pal[3])
            elif k == 3:
                for q in range(9):
                    yy = by + q * bh // 9; ww = int(bw * (.3 + .6 * rng.random())); d.rectangle([bx, yy, bx + 12, yy + 10], fill=pal[rng.integers(4)]); d.rectangle([bx + 22, yy, bx + 22 + ww * .75, yy + 8], fill=dim)
            else:  # 船剖面
                cy = by + bh / 2; d.line([bx, cy, bx + bw, cy], fill=dim, width=3)
                for (a, b, r) in [(0, .06, .3), (.18, .42, .42), (.45, .62, .42), (.66, .74, .22), (.78, .9, .34)]:
                    d.rectangle([bx + a * bw, cy - r * bh, bx + b * bw, cy + r * bh], outline=col, width=3)
    a = np.asarray(im, np.float32) / 255; g = np.zeros((N, N), np.float32)
    out('screen', a * .4, g, g + .15, 1, a)


def make_data():
    rng = np.random.default_rng(15); c = np.ones((N, N), np.float32) * .2; h = np.zeros((N, N), np.float32); e = np.zeros((N, N, 3), np.float32)
    for j in range(32):
        for i in range(8):
            x, y = i * 128, j * 32
            c[y + 2:y + 30, x + 3:x + 125] = .32 + .1 * rng.random(); h[y + 2:y + 30, x + 3:x + 125] = .6
            for k in range(rng.integers(3, 14)):
                xx = x + 10 + k * 8
                if xx > x + 118: break
                e[y + 13:y + 19, xx:xx + 4] = [[.4, .85, 1.], [.5, 1., .7], [1., .7, .35]][rng.choice(3, p=[.6, .25, .15])]
    out('data', c, h, c * 0 + .4, 3, e)


def make_caution():
    x = np.arange(N); s = ((x[None, :] + x[:, None]) % 256 < 128).astype(np.float32); g = noise(N, 8, 161, 6)
    t = s[..., None]; c = np.array([.9, .55, .08]) * t + np.array([.05, .05, .055]) * (1 - t)
    out('caution', c * (.75 + .35 * g[..., None]), g * .1, .55 + .2 * (g - .5), 1.5)


ALL = {
    'hull': lambda: panels('hull', 1, 56, .82, .13, ns=4.5),
    'plate': lambda: panels('plate', 2, 26, .93, .22, gap=2, rivets=False, detail=.35, ns=5, rough=.5),
    'tech': lambda: panels('tech', 3, 14, .97, .34, gap=1, rivets=False, detail=.1, ns=6, rough=.5, base=.8),
    'brushed': make_metal, 'foil': make_foil, 'shipwin': make_shipwin, 'ground': make_ground, 'hex': make_hex,
    'radiator': make_radiator, 'screen': make_screen, 'data': make_data, 'caution': make_caution,
    'facade_a': lambda: make_facade('facade_a', 21, 32, 25, .4, (.82, .8, .76)),
    'facade_b': lambda: make_facade('facade_b', 22, 24, 25, .45, (.4, .44, .48), True),
    'facade_c': lambda: make_facade('facade_c', 23, 28, 25, .35, (.68, .52, .42)),
}
if __name__ == '__main__':
    for k in (sys.argv[1:] or ALL): ALL[k]()
