"""D06 介面與標牌圖集 (4 欄 × 4 列)。python blender/details/D06_tex.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex'); rng = np.random.default_rng(3); W, H = 2048, 1536; CW, CH = 512, 384
im = Image.new('RGB', (W, H), '#0c1218'); d = ImageDraw.Draw(im); F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('msjhbd.ttc' if b else 'msjh.ttc'), s)
def tile(i): return (i % 4) * CW, (i // 4) * CH
def wave(x, y, w, h, kind, c, seed=0):
    g = np.random.default_rng(seed); t = np.linspace(0, 1, 240); v = {'eeg': sum(np.sin(t * f * 6.28 + g.random() * 6) * a for f, a in ((3, .5), (9, .25), (17, .15))), 'ecg': np.exp(-((t * 3 % 1 - .3) / .018) ** 2) - .25 * np.exp(-((t * 3 % 1 - .35) / .02) ** 2) + .18 * np.exp(-((t * 3 % 1 - .55) / .05) ** 2), 'sin': np.sin(t * 12.6) * .6, 'up': t ** 1.6 * 1.6 - .8}[kind]
    d.line([(x + a * w, y + h / 2 - b * h / 2) for a, b in zip(t, v)], fill=c, width=4)
def vital(i, title, warm, seed):
    x, y = tile(i); c = '#ffb45a' if warm else '#6fd0ff'; d.rectangle([x + 4, y + 4, x + CW - 5, y + CH - 5], fill='#0d1922', outline='#24404f', width=3); d.text((x + 22, y + 16), title, font=F(34), fill='#e8f2f6'); d.rectangle([x + 380, y + 22, x + 488, y + 58], fill=c); d.text((x + 392, y + 24), '回溫中' if warm else '沉睡', font=F(28), fill='#0c1218')
    for k, (n, v, kd, cc) in enumerate((('心跳', '31 次/分' if warm else '4 次/分', 'ecg', '#7dffb0'), ('腦波', '深睡' if warm else '平緩', 'eeg', c), ('體溫', '24.6 °C' if warm else '5.0 °C', 'up' if warm else 'sin', '#ff9d7a' if warm else '#9fb8ff'))):
        yy = y + 78 + k * 100; d.line([x + 20, yy, x + CW - 20, yy], fill='#24404f', width=2); d.text((x + 22, yy + 10), n, font=F(24, False), fill='#8fa6b2'); d.text((x + 22, yy + 40), v, font=F(32), fill='#ffffff'); wave(x + 210, yy + 14, 280, 72, kd, cc, seed + k)
vital(0, '艙位 1', False, 1); vital(1, '艙位 2', False, 5); vital(2, '艙位 3', True, 9); vital(3, '艙位 4', False, 14); vital(4, '艙位 5', False, 21)
x, y = tile(5); d.rectangle([x + 4, y + 4, x + CW - 5, y + CH - 5], fill='#0d1922', outline='#24404f', width=3); d.text((x + 22, y + 14), '蜂巢區段 7', font=F(34), fill='#e8f2f6')
for r in range(8):
    for c in range(14):
        cx, cy = x + 40 + c * 33 + (r % 2) * 16, y + 90 + r * 33; a = np.radians(np.arange(6) * 60 + 30); cc = '#ffb45a' if (r - 3) ** 2 + (c - 9) ** 2 < 4 else '#2d3a44' if rng.random() < .08 else '#3f9bd0'; (r, c) == (3, 9) and None; d.polygon([(cx + 15 * np.cos(q), cy + 15 * np.sin(q)) for q in a], fill='#ffffff' if (r, c) == (3, 9) else cc)
x, y = tile(6); d.rectangle([x + 4, y + 4, x + CW - 5, y + CH - 5], fill='#0d1922', outline='#24404f', width=3); d.text((x + 22, y + 14), '回溫曲線　第 2 天', font=F(34), fill='#e8f2f6'); [d.line([x + 40, y + 90 + k * 62, x + 490, y + 90 + k * 62], fill='#24404f', width=2) for k in range(5)]; d.line([(x + 40 + t * 440, y + 338 - 230 * t ** 1.3) for t in np.linspace(0, 1, 50)], fill='#3c5a6b', width=5); d.line([(x + 40 + t * 440, y + 338 - 230 * t ** 1.3) for t in np.linspace(0, .56, 30)], fill='#ffb45a', width=8); [d.text((x + 440, y + 66 + k * 62), s, font=F(22, False), fill='#8fa6b2') for k, s in enumerate(('37°', '29°', '21°', '13°', '5°'))]
x, y = tile(7); d.rectangle([x + 4, y + 4, x + CW - 5, y + CH - 5], fill='#0d1922', outline='#24404f', width=3); d.text((x + 22, y + 14), '循環幫浦', font=F(34), fill='#e8f2f6')
for k, (n, v, c) in enumerate((('流量', .42, '#ff7d6b'), ('血氧', .97, '#7dffb0'), ('抗凍劑', .66, '#ffb45a'), ('冷媒', .8, '#6fd0ff'))): yy = y + 88 + k * 70; d.text((x + 22, yy), n, font=F(28, False), fill='#c7d6de'); d.rectangle([x + 150, yy + 6, x + 480, yy + 34], fill='#1a2b36'); d.rectangle([x + 150, yy + 6, x + 150 + int(330 * v), yy + 34], fill=c)
def plate(i, a, b, bg, fg):
    x, y = tile(i); d.rectangle([x, y, x + CW, y + CH], fill=bg); d.text((x + CW / 2, y + 150), a, font=F(190 if len(a) < 2 else 110 if len(a) < 5 else 78 if len(a) < 7 else 58), fill=fg, anchor='mm'); d.text((x + CW / 2, y + 275), b, font=F(40, False), fill=fg, anchor='mm')
for k in range(5): plate(8 + k, str(k + 1), ('沉睡 6 年', '沉睡 2 年', '今年輪班', '沉睡 9 年', '轉送中')[k], '#dd6a26' if k == 2 else '#2f5f7d', '#ffffff')
plate(13, '冬眠間 7-0214', '五人一間', '#24303a', '#e8ebec'); plate(14, '低溫注意', '進入夾層請戴手套', '#e2b43e', '#22262a'); plate(15, '方舟庫', '第 7 區段', '#e8ebec', '#dd6a26')
im.save(f'{OUT}/D06_ui_c.jpg', quality=92, subsampling=0); em = np.asarray(im, float); em[768:] *= .12; Image.fromarray(em.astype('u1')).save(f'{OUT}/D06_ui_e.jpg', quality=92, subsampling=0)
for n, c in (('n', (128, 128, 255)), ('r', (110, 110, 110))): Image.new('RGB', (64, 64), c).save(f'{OUT}/D06_ui_{n}.jpg')
im.resize((1024, 768)).save('build/tmp/A/ui.png'); print('ok')
