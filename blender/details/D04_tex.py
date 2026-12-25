"""D04 貼圖：python blender/details/D04_tex.py → D04_pal (色票)、D04_sign (招牌)、D04_room (窗內假室景)"""
import os, sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); OUT = os.path.normpath(os.path.join(H, '..', '..', 'web', 'public', 'tex'))
from D04_pal import COL, SIGN
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def flat(n, v, sz=64): Image.new('RGB', (sz, sz), v).save(f'{OUT}/{n}.jpg', quality=92)
im = Image.new('RGB', (512, 512)); d = ImageDraw.Draw(im)
for i, (k, h) in enumerate(COL.items()): x, y = i % 16 * 32, i // 16 * 32; d.rectangle([x, y, x + 31, y + 31], fill=rgb(h))
im.save(f'{OUT}/D04_pal_c.jpg', quality=96, subsampling=0); flat('D04_pal_n', (128, 128, 255)); flat('D04_pal_r', (165, 165, 165))
# 招牌：8 列 × 每列 256 高 / 2048 寬 → 2048×2048；每格一面招牌
W = 2048; hh = 128; im = Image.new('RGB', (W, 1024), (20, 20, 22)); d = ImageDraw.Draw(im); em = Image.new('RGB', (W, 1024)); de = ImageDraw.Draw(em)
F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('msjhbd.ttc' if b else 'msjh.ttc'), s)
for i, (k, (zh, en, bg, fg, glow)) in enumerate(SIGN.items()):
    x, y = i % 4 * 512, i // 4 * hh; d.rectangle([x, y, x + 511, y + hh - 1], fill=rgb(bg)); f = F(66 if en else 78); w = d.textlength(zh, font=f)
    if w > 470: f = F(int(66 * 470 / w)); w = d.textlength(zh, font=f)
    ty = y + (hh - (92 if en else 76)) / 2 - 12; f2 = F(24, False); w2 = d.textlength(en, font=f2)
    for q, c in ((d, rgb(fg)), (de, rgb(glow) if glow else (0, 0, 0))): q.text((x + 256 - w / 2, ty), zh, font=f, fill=c); q.text((x + 256 - w2 / 2, ty + 80), en, font=f2, fill=c)
    if glow: de.rectangle([x, y, x + 511, y + 1], fill=(0, 0, 0))
im.save(f'{OUT}/D04_sign_c.jpg', quality=92, subsampling=0); em.save(f'{OUT}/D04_sign_e.jpg', quality=92, subsampling=0); flat('D04_sign_n', (128, 128, 255)); flat('D04_sign_r', (120, 120, 120))
# 窗內室景：4×2 格，暖光、窗簾、燈、植物剪影
rng = np.random.default_rng(3); im = Image.new('RGB', (1024, 512)); em = Image.new('RGB', (1024, 512)); 
for i in range(8):
    x, y = i % 4 * 256, i // 4 * 256; t = Image.new('RGB', (256, 256), ((214, 176, 128), (196, 178, 150), (92, 98, 108), (226, 190, 140), (70, 76, 86), (205, 190, 168), (188, 150, 112), (80, 84, 92))[i]); q = ImageDraw.Draw(t); lit = i not in (2, 4, 7)
    q.rectangle([0, 190, 256, 256], fill=(120, 86, 58) if lit else (52, 48, 48)); q.rectangle([150, 60, 230, 120], fill=((120, 150, 160), (170, 110, 80), (70, 80, 90))[i % 3]); q.rectangle([20 + i * 6, 130, 120 + i * 6, 196], fill=((90, 110, 130), (150, 90, 70), (100, 120, 90))[i % 3])
    q.ellipse([170, 150, 215, 200], fill=(70, 100, 60)); q.rectangle([186, 196, 200, 216], fill=(150, 100, 70)); t = t.filter(ImageFilter.GaussianBlur(5)); q = ImageDraw.Draw(t)
    if lit: q.ellipse([112, 20, 144, 50], fill=(255, 236, 200)); t = Image.fromarray(np.clip(np.asarray(t) * (1.25 - .5 * (np.hypot(*np.mgrid[-.3:.7:256j, -.5:.5:256j]))[..., None]), 0, 255).astype(np.uint8))
    cur = ((232, 226, 214), (206, 196, 180), (150, 160, 168), (222, 206, 190))[i % 4]; cw = (46, 30, 100, 24, 40, 110, 34, 60)[i]; q = ImageDraw.Draw(t)
    for sx in (0, 256 - cw):
        for k in range(cw): v = .72 + .28 * np.sin(k * .7); q.line([sx + k, 0, sx + k, 256], fill=tuple(int(c * v * (1 if lit else .5)) for c in cur))
    im.paste(t, (x, y)); em.paste(Image.eval(t, lambda v: int(v * .55)) if lit else Image.new('RGB', (256, 256)), (x, y))
im.save(f'{OUT}/D04_room_c.jpg', quality=90); em.save(f'{OUT}/D04_room_e.jpg', quality=88); flat('D04_room_n', (128, 128, 255)); flat('D04_room_r', (60, 60, 60)); print('ok', len(COL), len(SIGN))
