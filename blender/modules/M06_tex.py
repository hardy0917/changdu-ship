"""M06 貼圖：地球儀、典籍牆。python blender/modules/M06_tex.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex'); rng = np.random.default_rng(6)
def flat(n, c, s=64): Image.new('RGB', (s, s), c).save(f'{OUT}/{n}.jpg', quality=92)
W, H = 2048, 1024
L = dict(
 na=[(-168, 66), (-160, 71), (-128, 70), (-95, 72), (-82, 73), (-64, 60), (-56, 52), (-66, 45), (-70, 42), (-76, 35), (-81, 31), (-80, 26), (-83, 30), (-90, 30), (-97, 27), (-97, 21), (-91, 19), (-87, 21), (-88, 16), (-83, 10), (-78, 8), (-85, 11), (-95, 16), (-105, 21), (-110, 28), (-114, 31), (-117, 33), (-124, 41), (-124, 48), (-133, 56), (-150, 60), (-160, 57)],
 sa=[(-78, 8), (-72, 12), (-61, 10), (-51, 4), (-35, -6), (-39, -16), (-48, -26), (-57, -36), (-65, -42), (-68, -52), (-74, -51), (-73, -38), (-70, -20), (-76, -14), (-81, -5)],
 gl=[(-52, 82), (-22, 82), (-20, 72), (-42, 60), (-52, 66), (-60, 76)],
 af=[(-17, 15), (-16, 24), (-8, 33), (10, 37), (20, 32), (32, 31), (37, 20), (43, 12), (51, 12), (40, -3), (40, -16), (33, -26), (26, -34), (18, -34), (12, -18), (9, 1), (4, 6), (-8, 5)],
 eu=[(-9, 37), (-9, 43), (-1, 44), (-4, 48), (3, 51), (8, 54), (10, 58), (6, 60), (14, 68), (26, 71), (42, 67), (60, 69), (80, 73), (105, 77), (140, 73), (170, 70), (178, 66), (163, 60), (156, 52), (142, 58), (136, 54), (140, 48), (130, 42), (127, 35), (122, 40), (118, 38), (122, 30), (110, 21), (106, 18), (109, 11), (100, 9), (103, 2), (98, 9), (95, 17), (88, 22), (80, 14), (77, 8), (72, 20), (66, 25), (57, 26), (56, 24), (59, 22), (52, 16), (43, 13), (35, 28), (36, 36), (27, 37), (23, 36), (19, 41), (13, 45), (18, 40), (16, 38), (9, 44), (3, 42), (0, 38)],
 au=[(114, -22), (122, -17), (131, -12), (136, -12), (141, -17), (143, -11), (153, -26), (150, -37), (141, -38), (131, -32), (116, -35)],
 jp=[(130, 31), (136, 34), (140, 36), (142, 43), (145, 44), (141, 38), (136, 33)], tw=[(120, 22), (121.8, 25), (120.8, 22)], uk=[(-5, 50), (1, 51), (-2, 56), (-5, 58), (-5, 54)], md=[(44, -25), (47, -25), (50, -15), (44, -17)], bo=[(109, 1), (117, 7), (118, 1), (115, -4), (110, -2)], su=[(95, 5), (104, -3), (105, -6), (98, 1)], ng=[(131, -1), (141, -3), (150, -10), (140, -8), (133, -4)], nz=[(173, -35), (178, -38), (168, -46), (171, -41)], ic=[(-24, 65), (-14, 65), (-18, 63)], an=[(-180, -72), (-120, -73), (-60, -66), (0, -70), (60, -67), (120, -66), (180, -72), (180, -90), (-180, -90)])
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
for v in L.values(): d.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in v], fill=255)
def noise(k): a = np.asarray(Image.fromarray((rng.random((k // 2, k)) * 255).astype('u1')).resize((W, H), Image.BICUBIC), float) / 255 - .5; return a
n = noise(24) + noise(60) * .6 + noise(160) * .35; land = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), float) / 255 + n * .22 > .5
m2 = Image.new('L', (W, H), 0); d2 = ImageDraw.Draw(m2); [d2.polygon([((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in L[k]], fill=255) for k in ('tw', 'jp', 'uk', 'su', 'nz')]; land |= np.asarray(m2.filter(ImageFilter.GaussianBlur(2)), float) > 90
lat = np.linspace(90, -90, H)[:, None] * np.ones((1, W)); dry = np.exp(-((np.abs(lat) - 24) / 9) ** 2) + n * .5
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
C = mix(np.array([78, 116, 62.]) * np.ones((H, W, 3)), np.array([203, 173, 116.]), dry * 1.1); C = mix(C, np.array([130, 128, 96.]), (np.abs(lat) - 48) / 25); C = mix(C, np.array([240, 243, 246.]), (np.abs(lat) - 63 + n * 14) / 8); sh = np.asarray(m.filter(ImageFilter.GaussianBlur(22)), float) / 255; O = mix(np.array([22, 62, 104.]) * np.ones((H, W, 3)), np.array([66, 140, 160.]), sh * 1.5); C = np.where(land[..., None], C, O)
Image.fromarray(np.clip(C, 0, 255).astype('u1')).save(f'{OUT}/M06_earth_c.jpg', quality=88); flat('M06_earth_n', (128, 128, 255)); flat('M06_earth_r', (150, 150, 150))
S = 1024; im = Image.new('RGB', (S, S), (62, 44, 32)); d = ImageDraw.Draw(im); em = Image.new('RGB', (S, S), 0); e = ImageDraw.Draw(em); P = ['#7a2f28', '#2f4a63', '#b98a3e', '#e6dcc4', '#3f5a45', '#5a3a52', '#c9b48c', '#8a5a34', '#27303a', '#a8b4b0']
for r in range(16):
    y = r * 64; d.rectangle([0, y + 56, S, y + 63], fill=(116, 82, 54)); e.rectangle([0, y + 1, S, y + 4], fill=(255, 206, 140)); x = 0
    while x < S:
        if x % 128 < 6: d.rectangle([x, y, x + 7, y + 63], fill=(128, 92, 62)); x += 8; continue
        w = int(rng.integers(5, 13)); h = int(rng.integers(30, 50)); rng.random() < .93 and d.rectangle([x, y + 55 - h, x + w - 1, y + 55], fill=P[rng.integers(10)]); x += w
g = np.asarray(im, float); g = g * (.65 + .5 * (1 - (np.arange(S) % 64) / 64))[:, None, None]; im = Image.fromarray(np.clip(g, 0, 255).astype('u1')); im.save(f'{OUT}/M06_books_c.jpg', quality=88); ee = np.maximum(np.asarray(em, float) * .8, g * .16); Image.fromarray(np.clip(ee, 0, 255).astype('u1')).save(f'{OUT}/M06_books_e.jpg', quality=88); flat('M06_books_n', (128, 128, 255)); flat('M06_books_r', (190, 190, 190)); im.save('build/tmp/A/books.png'); print('ok')
