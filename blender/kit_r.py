"""施工機器共用零件：關節腿、機械臂、噴嘴、眼睛、裝甲片"""
from kit_n import *
import kit_n as K
def loft(b, secs, mat, n=24, a=(0, 360), t=0., caps=True):
    """secs = [(x, ry, rz, cz)]：橢圓截面沿 X 放樣"""
    A = np.radians(np.linspace(a[0], a[1], n + 1)); S_ = np.array(secs, float); m = n + 1; V = np.concatenate([np.stack([np.full(m, x), ry * np.sin(A), cz + rz * np.cos(A)], 1) for x, ry, rz, cz in S_]); i, j = np.meshgrid(np.arange(len(S_) - 1), np.arange(n), indexing='ij'); o = (i * m + j).ravel(); F = np.stack([o, o + 1, o + m + 1, o + m], 1); b.mesh(V, F, mat, True)
    if t:
        C = np.repeat(S_, m, 0); W = V.copy(); W[:, 1] *= 1 - t / np.maximum(C[:, 1], t * 2); W[:, 2] = C[:, 3] + (V[:, 2] - C[:, 3]) * (1 - t / np.maximum(C[:, 2], t * 2)); b.mesh(W, F[:, ::-1], 'hull_dark', True); k = len(S_)
        for e in (0, n): I = np.arange(k - 1) * m + e; Q = np.stack([I, I + m, I + m + len(V), I + len(V)], 1); VV = np.concatenate([V, W]); b.mesh(VV, Q, mat); b.mesh(VV, Q[:, ::-1], mat)
        for e in (0, k - 1): I = e * m + np.arange(n); Q = np.stack([I, I + 1, I + 1 + len(V), I + len(V)], 1); VV = np.concatenate([V, W]); b.mesh(VV, Q, mat); b.mesh(VV, Q[:, ::-1], mat)
    elif caps:
        for e, f in ((0, 1), (len(S_) - 1, -1)): P = V[e * m:(e + 1) * m - 1]; b.mesh(P, np.arange(n)[None, ::f], 'hull_dark'); b.mesh(P, np.arange(n)[None, ::-f], 'hull_dark')
def limb(b, P, r, mat='N_arm', joint='N_dark', glow=None):
    """一節一節的機械腿：每節是外殼 + 裡面的桿子，關節是圓球"""
    P = [np.array(p, float) for p in P]
    for k, (p, q) in enumerate(zip(P, P[1:])): rr = r * (1 - .18 * k); d = q - p; b.rod(p, q, rr * .45, 10, 'N_chrome'); b.rod(p + d * .16, p + d * .84, rr, 12, mat, r2=rr * .72); b.rod(p + d * .3, p + d * .36, rr * 1.08, 12, 'N_orange'); glow and b.rod(p + d * .6, p + d * .63, rr * 1., 12, glow)
    for k, p in enumerate(P[:-1]): b.sphere(r * 1.12 * (1 - .15 * k), p, 14, joint)
def nozzle(b, r, L, glow='N_win'): b.lathe([(-L, r), (-L * .5, r * .72), (0, r * .42), (0, r * .34), (-L * .5, r * .62), (-L, r * .9)], seg=28, mat='N_dark', closed=True); b.cyl(r * .5, -L * .55, -L * .5, 20, glow); b.torus(r * .98, r * .06, -L, seg=28, tube=6, mat='N_chrome')
def eye(b, r): b.sphere(r, (0, 0, 0), 28, 'glass_dark'); b.torus(r * .98, r * .16, 0, seg=32, tube=8, mat='N_arm'); b.torus(r * .5, r * .06, r * .84, seg=24, tube=6, mat='N_win')
def bolts(b, r, x, n, s, mat='N_chrome'): [b.box((s, s, s), polar(i * 360 / n, r, x)[:3, 3], mat, s * .2) for i in range(n)]
def person_at(p, rot=0): b = Builder(); person(b, p, rot, 'stand', 'paint_orange', 'paint_white'); S.add(b, 'human', 'human'); S.anchor('human', (p[0], p[1], p[2] + 1.9))
def views(t, d, az=-52, el=20): S.view('hero', t, d * 1.16, az, el, 34); S.view('ex', t, d * 1.8, az, el, 34, explode=1)
