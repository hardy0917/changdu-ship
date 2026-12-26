"""能源演變各代引擎共用零件。軸向 = X，噴流往 -X。CUT = 剖面模式拿掉的那一側（朝鏡頭）"""
from kit_r import *
from kit_d import perf_ring, rods
KEEP, CUT = (-10, 190), (190, 350)
def glow(name, c, k, op=.5): mt(name, '#000000', None, 4, 1., 0., emissive=c, estr=k, **({'opacity': op} if name.startswith('plasma') else {})); return name
mt('P_white', '#eceef0', 'hull', 14, .8, .1); mt('P_grey', '#9aa1a9', 'hull', 12, .85, .3); mt('P_dark', '#33383f', 'plate', 6, .8, .5); mt('P_bronze', '#b07d50', 'brushed', 5, .5, 1.); mt('P_steel', '#c9ced4', 'brushed', 6, .42, 1.); mt('P_orange', '#e0601c', 'hull', 8, .9, .1); mt('P_black', '#17191d', 'plate', 5, .95, .1); mt('P_gold', '#d8a441', 'brushed', 3, .35, 1.)
def both(fn, name, part, ex=None, t=(0, 1), exc=None, **k):
    """同一個殼分成兩半：KEEP 留著，CUT 在剖面模式消失"""
    for a, c in ((KEEP, False), (CUT, True)): b = Builder(); fn(b, a); S.add(b, name + ('_c' if c else ''), part, (exc if c and exc is not None else ex), t, cut=c, **k)
def bell_prof(L, rt, re, n=22, x=0., p=2.1): s = np.linspace(1, 0, n); return [(x - L * u, rt + (re - rt) * (1 - (1 - u) ** p)) for u in s]
def ribs(b, prof, a, n, r, mat, seg=5):
    P = np.array(prof)
    for q in np.linspace(a[0], a[1], max(2, int(n * abs(a[1] - a[0]) / 360)), endpoint=abs(a[1] - a[0]) < 359): t = math.radians(q); b.pipe(np.stack([P[:, 0], P[:, 1] * math.sin(t), P[:, 1] * math.cos(t)], 1), r, seg, mat)
def wheel(b, x, r, n, w, mat='P_steel', hub='P_dark', pitch=32):
    b.cyl(r * .55, x - w / 2, x + w / 2, 28, hub, w * .15); b.boxes(polar(np.arange(n) * 360 / n, r * .5, x) @ R('z', pitch), (w * 1.05, r * .07, r * .5), mat)
def dome(r, x0, x1, h, n=10):
    """兩端橢圓封頭的桶：外輪廓"""
    f = np.linspace(0, math.pi / 2, n); return [(x0 + h - h * math.cos(q), r * math.sin(q)) for q in f] + [(x1 - h + h * math.sin(q), r * math.cos(q)) for q in f]
def plume(b, P, mat, seg=48):
    P = np.array(P, float); u = np.linspace(0, len(P) - 1, 49); i = np.arange(len(P)); Q = np.stack([np.interp(u, i, P[:, k]) for k in (0, 1)], 1); K = np.hanning(15)[1:-1]; K /= K.sum(); Z = np.concatenate([np.repeat(2 * Q[:1], 6, 0) - Q[6:0:-1], Q, np.repeat(2 * Q[-1:], 6, 0) - Q[-2:-8:-1]]); b.lathe(np.maximum(np.stack([np.convolve(Z[:, k], K, 'valid') for k in (0, 1)], 1), (-1e9, .01)), seg=seg, mat=mat)
def man(p, rot=0, k=1., pose='stand'):
    b = Builder()
    with b.at(T(*p), R('z', rot), Sc(k)): person(b, (0, 0, 0), 0, pose, 'paint_orange', 'paint_white')
    S.add(b, 'human', 'human'); S.anchor('human', (p[0], p[1], p[2] + 1.8 * k))
def look(t, d, az=-56, el=16, ex=1.7, exat=None): S.view('hero', t, d, az, el, 34, cut=True); S.view('full', t, d, az, el, 34); S.view('ex', exat or t, d * ex, az, el, 34, cut=True, explode=1)
