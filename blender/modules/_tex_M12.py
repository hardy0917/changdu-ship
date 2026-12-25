"""M12 羽流漸層貼圖：u = 沿軸 (左=噴口外、右=靶心)，v = 圓周一圈。系統 python 執行。"""
import os, numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex'); W, H = 1024, 512; rng = np.random.default_rng(12)
u = np.arange(W) / W; x = u * 27 - 22; v = np.arange(H) / H
s = np.zeros(H)
for k in range(1, 40): s += np.cos(2 * np.pi * (k * v + rng.random())) * rng.random() / k ** .55
s = (s - s.min()) / (s.max() - s.min())
g = np.zeros((H, W))
for k in range(1, 22): kx = rng.integers(0, 5); g += np.cos(2 * np.pi * (k * v[:, None] + kx * u[None] * 1.7 + rng.random())) * rng.random() / k ** .6
g = (g - g.min()) / (g.max() - g.min())
f = np.clip((x + 16.2) / 15.5, 0, 1) ** .95                       # 越往外越稀薄
I = (.30 + .55 * s[:, None] + .45 * g) * f[None] ; T = np.clip(f[None] * (.55 + .6 * s[:, None]), 0, 1)
K = [0, .35, .7, 1.]; C = np.array([[.03, .05, .30], [.16, .13, .75], [.55, .30, 1.], [1., .78, 1.]])
e = np.stack([np.interp(T, K, C[:, i]) for i in range(3)], -1) * np.clip(I, 0, 1.2)[..., None]
Image.fromarray((np.clip(e, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(OUT, 'M12_plume_e.jpg'), quality=90)
for k, c in (('c', (6, 5, 12)), ('r', (255, 255, 255)), ('n', (128, 128, 255))): Image.new('RGB', (64, 64), c).save(os.path.join(OUT, f'M12_plume_{k}.jpg'), quality=90)
