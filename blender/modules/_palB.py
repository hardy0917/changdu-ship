"""色票材質 (建模者 B 用)：把一堆小零件的純色材質併成一張 8x8 色票貼圖，大幅減少 draw call。
系統 python 執行本檔 → 產生 web/public/tex/D05_pal_{c,n,r}.jpg；Blender 端用 pal(obj, keep=...)。"""
import os
PAL = [  # 名稱, 顏色, 粗糙度
    ('paint_white', '#e4e2da', .5), ('paint_grey', '#8b8f93', .55), ('paint_dark', '#24272c', .55), ('paint_orange', '#d2662a', .5), ('paint_yellow', '#dcac3c', .5), ('paint_blue', '#3b678f', .5), ('paint_green', '#4f7f58', .55), ('paint_red', '#a93c2f', .5),
    ('fabric_blue', '#45658a', .95), ('fabric_warm', '#c07d53', .95), ('fabric_grey', '#7f8187', .95), ('fabric_white', '#dedbd2', .9), ('fabric_green', '#607a55', .95), ('skin', '#c98f6b', .7), ('hair', '#2a1f1a', .8), ('rubber', '#17181a', .95),
    ('frame', '#5a6067', .5), ('frame_dark', '#2a2d32', .55), ('frame_white', '#cfcec8', .5), ('steel', '#b4b8bb', .35), ('hull_dark', '#33373d', .6), ('hull_grey', '#7d8388', .6), ('hull_white', '#d6d4cc', .6), ('hull_black', '#1c1e21', .6),
    ('accent', '#cf5422', .5), ('accent_blue', '#33618c', .5), ('copper', '#b4704a', .4), ('brass', '#bd9a55', .4), ('tech', '#666c73', .6), ('tech_dark', '#2d3136', .6), ('carbon', '#1f2226', .6), ('concrete', '#a3a19b', .9),
    ('concrete_dark', '#55575a', .9), ('road', '#45474b', .95), ('soil', '#4a3424', 1.), ('sand', '#c4b08a', .95), ('D05_crate', '#6fa06c', .6), ('D05_lettuce', '#9cc654', .8), ('D05_berry', '#cc2f28', .35), ('D05_tomato', '#dc452b', .3),
    ('D05_tomatoy', '#e8a231', .3), ('D05_flower', '#f1ede2', .9), ('D05_fw', '#dcd7ca', .5), ('D05_steel', '#b3b3ad', .35), ('light_blue', '#8fd0ff', .3), ('light_green', '#93f5ae', .3), ('light_white', '#ffffff', .3), ('light_red', '#ff5a40', .3),
    ('glass_dark', '#16222b', .1), ('caution', '#e0a12e', .6), ('wood', '#8f6844', .75), ('wood_dark', '#5b4433', .75), ('plastic_cream', '#e9e0cc', .45), ('navy', '#22324a', .8), ('teal', '#3f7f86', .6), ('wine', '#6d2f3a', .9),
    ('gold', '#c9a24a', .35), ('leafy', '#5f8f43', .9), ('leafy2', '#7fae54', .9), ('paper', '#efece2', .9), ('light_warm', '#ffe2b0', .3), ('screen_dark', '#0c1a24', .2), ('olive', '#77794f', .8), ('black', '#0d0e10', .5)]
IDX = {n: i for i, (n, _, _) in enumerate(PAL)}


def pal(o, keep=(), only=None):
    """把物件 o 裡屬於色票的材質全部換成 D05_pal。keep=要保留貼圖的材質名"""
    import numpy as np, shiplib as S
    if o is None: return o
    S.MATS.setdefault('D05_pal', dict(color='#ffffff', rough=1., metal=.05, tex='D05_pal', maps='cr', tile=1))
    me = o.data; names = [m.name for m in me.materials]; use = [n in IDX and n not in keep and (only is None or n in only) for n in names]
    if not any(use): return o
    n = len(me.polygons); mi = np.zeros(n, np.int32); me.polygons.foreach_get('material_index', mi); lt = np.zeros(n, np.int32); me.polygons.foreach_get('loop_total', lt); lm = np.repeat(mi, lt)
    uv = np.zeros(len(me.loops) * 2, np.float32); ul = me.uv_layers[0].data; ul.foreach_get('uv', uv); uv = uv.reshape(-1, 2); rest = [i for i, u in enumerate(use) if not u]; new = {i: k + 1 for k, i in enumerate(rest)}
    for i, u in enumerate(use):
        if u: c = IDX[names[i]]; q = lm == i; uv[q] = ((c % 8 + .5) / 8, 1 - (c // 8 + .5) / 8); new[i] = 0
    ul.foreach_set('uv', uv.ravel()); mats = [me.materials[i] for i in rest]; me.materials.clear(); me.materials.append(S.material('D05_pal')); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', np.array([new[i] for i in range(len(names))], np.int32)[mi]); me.update(); return o


if __name__ == '__main__':
    import numpy as np
    from PIL import Image
    T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'public', 'tex'); c = np.zeros((512, 512, 3), np.uint8); r = np.zeros((512, 512), np.uint8); print(len(PAL))
    for i, (_, h, ro) in enumerate(PAL): y, x = i // 8 * 64, i % 8 * 64; c[y:y + 64, x:x + 64] = [int(h[k:k + 2], 16) for k in (1, 3, 5)]; r[y:y + 64, x:x + 64] = int(ro * 255)
    Image.fromarray(c).save(os.path.join(T, 'D05_pal_c.jpg'), quality=95, subsampling=0); Image.fromarray(r).save(os.path.join(T, 'D05_pal_r.jpg'), quality=92); Image.fromarray(np.full((16, 16, 3), (128, 128, 255), np.uint8)).save(os.path.join(T, 'D05_pal_n.jpg'))
