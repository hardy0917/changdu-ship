"""D03 艦橋螢幕內容 (系統 python 執行)：D03_main 主螢幕牆 4096x800、D03_side 損管看板 2048x640。發光圖放 _e，其他三張是小圖。"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex'); g = np.random.default_rng(3)
def F(s, bold=True): return ImageFont.truetype('C:/Windows/Fonts/' + ('msjhbd.ttc' if bold else 'msjh.ttc'), s)
CY, AM, GR, WH, DM, RD = (110, 205, 235), (240, 180, 95), (130, 225, 160), (225, 236, 240), (52, 88, 108), (235, 95, 70)
MOD = [('護盾', 0, 3.0, 42), ('觀測', 3, 6, 34), ('指揮', 6, 8.4, 20), ('晨灣', 8.4, 17.4, 34), ('穗野', 17.6, 24.6, 34), ('方舟', 24.6, 27.2, 22), ('船塢', 27.2, 31.6, 26), ('工業', 31.6, 34.6, 24), ('燃料', 34.6, 39.8, 38), ('散熱', 39.8, 43.8, 80), ('反應爐', 43.8, 46.6, 26), ('引擎', 46.6, 50, 32)]
def ship(d, x0, y0, W, k, fs, hot=()):
    """側面剖影：船頭朝右"""
    X = lambda q: x0 + W * (1 - q / 50)
    d.rectangle([X(47), y0 - 3.4 * k, X(3), y0 + 3.4 * k], outline=DM, width=2)
    for i, (n, a, b, r) in enumerate(MOD):
        c = AM if n in hot else CY; xa, xb = X(b), X(a); h = r * k
        if n == '散熱': [d.polygon([(xa + 4, y0 + s * 5 * k), (xb - 4, y0 + s * 5 * k), (xb - 14, y0 + s * h), (xa + 14, y0 + s * h)], outline=c, fill=(16, 40, 52), width=3) for s in (-1, 1)]
        elif n == '護盾': d.polygon([(xa, y0 - h * .8), (xb - 6, y0 - h), (xb, y0 - h * .5), (xb, y0 + h * .5), (xb - 6, y0 + h), (xa, y0 + h * .8)], outline=c, fill=(16, 40, 52), width=3)
        elif n == '引擎': d.polygon([(xb, y0 - h * .45), (xa, y0 - h), (xa, y0 + h), (xb, y0 + h * .45)], outline=c, fill=(16, 40, 52), width=3)
        elif n == '燃料':
            m = (xb - xa) / 3; [d.ellipse([xa + m * j + 2, y0 + s * h * .5 - h * .46, xa + m * (j + 1) - 2, y0 + s * h * .5 + h * .46], outline=c, fill=(16, 40, 52), width=3) for j in range(3) for s in (-1, 1)]
        else: d.rectangle([xa + 3, y0 - h, xb - 3, y0 + h], outline=c, fill=(16, 40, 52), width=3); [d.line([xa + 3, y0 + h * v, xb - 3, y0 + h * v], fill=DM, width=1) for v in (-.6, -.3, .3, .6)]
        if n in ('晨灣', '穗野'): [d.line([X(a + (b - a) * j / 8), y0 - h, X(a + (b - a) * j / 8), y0 + h], fill=DM, width=1) for j in range(1, 8)]
        yy = y0 + (max(h, 34 * k) + 14 if i % 2 else -max(h, 34 * k) - 14 - fs * 1.25) if n != '散熱' else y0 + h + 12
        d.text(((xa + xb) / 2, yy), n, font=F(fs), fill=c, anchor='ma')
def base(W, H):
    im = Image.new('RGB', (W, H), (4, 9, 14)); d = ImageDraw.Draw(im); [d.line([x, 0, x, H], fill=(9, 19, 27)) for x in range(0, W, 40)]; [d.line([0, y, W, y], fill=(9, 19, 27)) for y in range(0, H, 40)]; return im, d
def title(d, x, y, zh, en, w): d.rectangle([x, y, x + 10, y + 44], fill=AM); d.text((x + 26, y - 6), zh, font=F(42), fill=WH); L = d.textlength(zh, F(42)); d.text((x + 44 + L, y + 14), en, font=F(24, False), fill=(120, 150, 165)); d.line([x, y + 58, x + w, y + 58], fill=DM, width=3)
def save(im, name, gl=7):
    b = im.filter(ImageFilter.GaussianBlur(gl)); im = ImageChops.add(im, Image.eval(b, lambda v: int(v * .55))); p = lambda k: os.path.join(OUT, f'{name}_{k}.jpg'); im.save(p('e'), quality=88)
    Image.new('RGB', (16, 16), (8, 12, 17)).save(p('c')); Image.new('RGB', (16, 16), (128, 128, 255)).save(p('n')); Image.new('L', (16, 16), 245).save(p('r'))

# ============ 主螢幕
W, H = 4096, 800; im, d = base(W, H)
# 左：全船狀態
title(d, 50, 36, '全船狀態', 'SHIP STATUS', 1200); ship(d, 60, 330, 1180, 1.9, 24)
for i, (n, v, c) in enumerate((('主電網', .72, CY), ('冷卻迴路', .64, CY), ('艙壓', .99, GR), ('推進劑', .58, AM), ('護盾冰體', .86, GR), ('水循環', .93, GR))):
    x = 60 + (i % 3) * 400; y = 610 + (i // 3) * 82; d.text((x, y), n, font=F(28), fill=WH); d.text((x + 350, y), f'{int(v * 100)}%', font=F(28), fill=c, anchor='ra'); d.rectangle([x, y + 42, x + 350, y + 54], outline=DM, width=2); d.rectangle([x, y + 42, x + 350 * v, y + 54], fill=c)
# 中：前方視野
x0, x1 = 1320, 2776; d.rectangle([x0, 24, x1, H - 24], fill=(2, 4, 9), outline=DM, width=3); cx, cy = 2048, 392
bw = np.zeros((H - 60, x1 - x0 - 12, 3), np.float32); n = 2600; yy = g.integers(0, bw.shape[0], n); xx = g.integers(0, bw.shape[1], n); band = np.exp(-((yy - bw.shape[0] * .5 - (xx - bw.shape[1] / 2) * .22) / 120.) ** 2); mag = g.random(n) ** 7 * 1.3 + .09 + band * .12
for c, t in enumerate(((1, .86, .7), (.95, .95, .95), (.8, .92, 1.1))): bw[yy, xx, c] = mag * np.array(t)[g.integers(0, 3, n)] * 255
st = Image.fromarray(np.clip(bw, 0, 255).astype(np.uint8)); st = ImageChops.add(st, Image.eval(st.filter(ImageFilter.GaussianBlur(1.6)), lambda v: min(255, v * 3))); Y_, X_ = np.mgrid[0:bw.shape[0], 0:bw.shape[1]]; mw = np.exp(-((Y_ - bw.shape[0] * .5 - (X_ - bw.shape[1] / 2) * .22) / 105.) ** 2) * (18 + 7 * np.sin(X_ / 83.) * np.cos(Y_ / 41. + X_ / 130.)); st = ImageChops.add(st, Image.fromarray(np.clip(np.stack([mw * .8, mw * .85, mw * 1.15], 2), 0, 255).astype(np.uint8))); im.paste(st, (x0 + 6, 30))
gl = np.hypot(X_ + x0 + 6 - cx, Y_ + 30 - cy); gm = 255 * np.exp(-(gl / 16) ** 2) + 120 * np.exp(-gl / 42) ; im.paste(ImageChops.add(im.crop((x0 + 6, 30, x1 - 6, H - 30)), Image.fromarray(np.clip(np.stack([gm, gm * .86, gm * .58], 2), 0, 255).astype(np.uint8))), (x0 + 6, 30)); d = ImageDraw.Draw(im)
for r, w in ((70, 3), (150, 2), (270, 2)): d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=CY if r < 200 else DM, width=w)
for k in range(36): a = k * math.pi / 18; r = 270; L = 18 if k % 3 == 0 else 8; d.line([cx + r * math.cos(a), cy + r * math.sin(a), cx + (r + L) * math.cos(a), cy + (r + L) * math.sin(a)], fill=CY, width=3)
for s in (-1, 1): d.line([cx + s * 86, cy, cx + s * 560, cy], fill=CY, width=2); d.line([cx, cy + s * 86, cx, cy + s * 330], fill=CY, width=2); [d.line([cx + s * v, cy - (12 if v % 100 == 0 else 6), cx + s * v, cy + (12 if v % 100 == 0 else 6)], fill=CY, width=2) for v in range(100, 561, 20)]
d.line([cx + 52, cy - 52, cx + 150, cy - 150, cx + 470, cy - 150], fill=AM, width=3); d.text((cx + 160, cy - 208), '天倉五  TAU CETI', font=F(40), fill=AM); d.text((cx + 160, cy - 140), '全程 11.9 光年・巡航 3% 光速', font=F(26), fill=WH)
d.text((x0 + 34, 44), '前方視野', font=F(38), fill=WH); d.text((x0 + 206, 58), 'FORWARD VIEW', font=F(22, False), fill=(120, 150, 165)); d.text((x1 - 34, 48), '航向偏差 0.002″', font=F(28), fill=GR, anchor='ra')
for a, b, s in ((-430, 130, '塵埃團 0.4 g'), (330, 190, '探測器 07')): d.rectangle([cx + a - 22, cy + b - 22, cx + a + 22, cy + b + 22], outline=RD if '塵' in s else GR, width=3); d.text((cx + a + 34, cy + b - 16), s, font=F(24), fill=RD if '塵' in s else GR)
d.text((x0 + 34, H - 74), '前方塵埃密度', font=F(24), fill=WH); pts = [(x0 + 220 + i * 5, H - 44 - 26 * abs(math.sin(i * .21) * math.cos(i * .047)) - g.random() * 7) for i in range(200)]; d.line(pts, fill=CY, width=2)
# 右：航程與系統清單
X0 = 2846; title(d, X0, 36, '航程計畫', 'FLIGHT PLAN', 1190); a0, a1, b0, b1 = X0 + 20, X0 + 1170, 388, 178; d.line([a0, b0, a1, b0], fill=DM, width=3); P = [(a0, b0), (a0 + 130, b1), (a1 - 170, b1), (a1, b0)]; d.line(P, fill=CY, width=6, joint='curve'); d.polygon([(a0, b0), (a0 + 130, b1), (a0 + 640, b1), (a0 + 640, b0)], fill=(14, 44, 58)); d.line(P, fill=CY, width=6, joint='curve'); d.line([a0 + 640, b1 - 26, a0 + 640, b0 + 8], fill=AM, width=5); d.ellipse([a0 + 626, b1 - 14, a0 + 654, b1 + 14], fill=AM); d.text((a0 + 640, b1 - 66), '目前位置', font=F(26), fill=AM, anchor='ma')
for x, s in ((a0, '太陽系'), (a0 + 190, '加速'), (a0 + 640, '巡航'), (a1 - 170, '減速'), (a1, '天倉五')): d.text((x, b0 + 14), s, font=F(28), fill=WH, anchor='la' if x == a0 else ('ra' if x == a1 else 'ma'))
for i, (n, s, c) in enumerate((('前導護盾', '正常', GR), ('感測器林', '正常', GR), ('居住艙自轉', '0.555 rpm', CY), ('生態艙自轉', '0.555 rpm', CY), ('船塢艙門', '部分開啟', AM), ('熔煉廠', '運轉中', GR), ('燃料槽溫度', '正常', GR), ('主反應爐', '巡航供電', CY), ('主引擎', '待機', DM), ('冬眠艙', '4 萬／穩定', GR))):
    x = X0 + (i % 2) * 610; y = 470 + (i // 2) * 58; d.ellipse([x + 4, y + 10, x + 24, y + 30], fill=c); d.text((x + 42, y), n, font=F(29), fill=WH); d.text((x + 560, y), s, font=F(29), fill=c if c != DM else (130, 160, 175), anchor='ra'); d.line([x, y + 47, x + 562, y + 47], fill=(20, 40, 52), width=2)
save(im, 'D03_main')
# ============ 損管看板
W, H = 2048, 640; im, d = base(W, H); title(d, 40, 28, '損害管制', 'DAMAGE CONTROL', 1960); ship(d, 60, 330, 1900, 2.35, 30, ('船塢',)); d.text((40, 582), '隔艙門 1,204／1,204 可用', font=F(30), fill=GR); d.text((700, 582), '維修隊 6 組待命', font=F(30), fill=CY); d.text((1210, 582), '船塢：外門 2 號密封圈更換中', font=F(30), fill=AM); save(im, 'D03_side', 5)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'tmp', 'B', 'side.png'))
